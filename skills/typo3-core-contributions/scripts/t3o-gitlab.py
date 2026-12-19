#!/usr/bin/env -S uv run --script
# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Lufox Digital GmbH
#
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""
git.typo3.org GitLab helper for t3o site repositories.

Covers the operations that are easy to get wrong by hand: reading your real
access level before planning, writing issues and merge requests with a
read-back check (GitLab answers 200 and silently drops fields you may not set),
keeping an open merge request current (title, description, labels, draft
state), reading its merge gate and awaiting its pipeline, listing merge
requests and reading their review comments, naming what a failed pipeline's
jobs failed on, and fingerprinting a live response from a site behind the
Anubis bot wall.

Not for TYPO3 Core patches - those go to Gerrit, see references/gerrit-workflow.md.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, NoReturn

HOST = "https://git.typo3.org"
API = f"{HOST}/api/v4"
TOKEN_FILE = "~/.secrets/git.typo3.org"
TOKEN_ENV = "GIT_TYPO3_ORG_TOKEN"

# A browser-shaped agent is what trips the bot wall; the plain one reaches the
# origin. Keeping both here is the whole point of the `probe` subcommand.
BROWSER_UA = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36"
)
PLAIN_UA = "curl/8"
# Markers unique to the challenge page. Deliberately NOT "anubis": the project
# page of the anubis repository itself carries that word 107 times and would be
# misread as a wall.
WALL_MARKERS = ("techaro", "within.website", "making sure you")

ACCESS_LEVELS = {
    0: ("no membership", "read, create issues, edit your own issue descriptions"),
    10: ("Guest", "+ be linked across projects"),
    20: ("Reporter", "+ set labels, link issues"),
    30: ("Developer", "+ push branches, open merge requests"),
    40: ("Maintainer", "+ merge (but t3o rules still forbid merging your own MR)"),
    50: ("Owner", "everything"),
}


def token() -> str:
    """The PAT, from the environment first, then the token file.

    Not everyone keeps the token on disk: where it lives in a secret store it is
    exported for the call instead, and requiring the file turns a working setup
    into "No token at ~/.secrets/git.typo3.org".
    """
    value = os.environ.get(TOKEN_ENV, "").strip()
    if value:
        return value
    path = Path(TOKEN_FILE).expanduser()
    if not path.is_file():
        sys.exit(
            f"No token: set ${TOKEN_ENV} or create {TOKEN_FILE} "
            "with a git.typo3.org PAT."
        )
    value = path.read_text(encoding="utf-8").strip()
    if not value:
        sys.exit(f"{TOKEN_FILE} is empty.")
    return value


def https_request(
    url: str,
    *,
    data: bytes | None = None,
    headers: dict[str, str] | None = None,
    method: str | None = None,
) -> urllib.request.Request:
    """Build a Request, refusing anything urllib would open besides http(s).

    urllib honours `file://`, so a url that reached here from an argument could
    otherwise read local files.
    """
    scheme = urllib.parse.urlsplit(url).scheme
    if scheme not in ("http", "https"):
        sys.exit(f"Refusing non-http(s) url: {url}")
    return urllib.request.Request(url, data=data, headers=headers or {}, method=method)


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """Refuse every redirect: urllib copies a request's headers, the token
    included, to whatever host a Location header names."""

    def redirect_request(self, *args: object, **kwargs: object) -> None:
        return None


_NO_REDIRECT = urllib.request.build_opener(_NoRedirect)


def open_checked(
    request: urllib.request.Request,
    timeout: float | None = None,
    follow_redirects: bool = True,
):
    """Open a Request whose scheme https_request() has already validated.

    The single place this script reaches the network, so the `file://` concern
    behind the urllib audit rule is answered once, in https_request().

    `timeout` is what keeps a wait bounded: without it a stalled connection
    blocks past any deadline the caller thinks it has.

    A request that carries the token passes `follow_redirects=False`: a 3xx
    then raises HTTPError instead of sending the token on.
    """
    if not follow_redirects:
        return _NO_REDIRECT.open(  # nosemgrep: dynamic-urllib-use-detected
            request, timeout=timeout
        )
    return urllib.request.urlopen(  # nosemgrep: dynamic-urllib-use-detected
        request, timeout=timeout
    )


# What the proxy in front of git.typo3.org answers while GitLab restarts or is
# overloaded. They say nothing about the request, so a wait retries them.
TRANSIENT_HTTP = (502, 503, 504)


class TransientHTTPError(Exception):
    """A gateway error a caller that polls should retry, not die on."""


def html_title(text: str) -> str:
    lowered = text.lower()
    start = lowered.find("<title>")
    if start == -1:
        return ""
    return text[start + 7 : lowered.find("</title>", start)].strip()


def error_detail(error: urllib.error.HTTPError) -> str:
    """The body of an error response, unless it is a proxy's HTML page.

    A 502 from the proxy is a full HTML document; printed verbatim it buries
    the one fact that matters - the status - under markup.
    """
    text = error.read().decode(errors="replace")
    content_type = (
        error.headers.get("Content-Type", "") if error.headers else ""
    ) or ""
    if "html" in content_type.lower() or text.lstrip().startswith("<"):
        title = html_title(text)
        named = f", title {title[:80]!r}" if title else ""
        return f"(an HTML page of {len(text)} bytes{named} - not an API answer)"
    return text[:400]


def call(
    path: str,
    method: str = "GET",
    body: dict | None = None,
    timeout: float | None = None,
    retry_transient: bool = False,
    raw: bool = False,
) -> Any:
    """One API request. `retry_transient` makes a 502/503/504 raise
    TransientHTTPError for a polling caller to absorb; otherwise every HTTP
    error ends the run with its status and a readable detail. `raw` returns
    the body as text, for the endpoints that answer plain text (a job trace)."""
    if not path.startswith("/") or "://" in path:
        sys.exit(f"Refusing suspicious API path: {path}")
    request = https_request(
        f"{API}{path}",
        method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"PRIVATE-TOKEN": token(), "Content-Type": "application/json"},
    )
    try:
        with open_checked(request, timeout, follow_redirects=False) as response:
            if raw:
                return response.read().decode(errors="replace")
            return json.load(response)
    except urllib.error.HTTPError as error:
        detail = error_detail(error)
        if retry_transient and error.code in TRANSIENT_HTTP:
            raise TransientHTTPError(f"HTTP {error.code} {detail}") from error
        if error.code == 403 and "Guest role in both projects" in detail:
            detail += (
                "\nHint: cross-project links need Guest in BOTH projects. "
                "Use a full-path textual reference instead."
            )
        if error.code == 409 and "personal namespace" in detail:
            detail += (
                "\nHint: forking is disabled for your namespace. File an issue "
                "containing the ready diff instead of opening a merge request."
            )
        sys.exit(f"HTTP {error.code} on {method} {path}\n{detail}")


def encoded(project: str) -> str:
    return urllib.parse.quote(project, safe="")


def positive_int(value: str) -> int:
    """An argparse type: seconds, and seconds are positive.

    `--interval -1` otherwise reaches time.sleep(-1) as a traceback, and 0
    turns the poll into a tight loop against the API.
    """
    if not value.isascii() or not value.isdecimal() or int(value) < 1:
        raise argparse.ArgumentTypeError(f"expected a positive number: {value!r}")
    return int(value)


def numeric(value: Any, what: str) -> int:
    """An iid or id as an int, before it is put into a path.

    Both ends need this: an argument is whatever the caller typed, and an id
    read back from a response is remote input. Without it either can carry
    `../` and address an endpoint this script never meant to call. Returning
    an int rather than the validated string is what makes that impossible —
    there is no string left to smuggle a path separator in.
    """
    text = str(value)
    # isdigit() is true for "²" (int() then raises) and for "١٢٣" (int() gives
    # 123, an id the caller never typed). Only ASCII decimals are an id here.
    if not text.isascii() or not text.isdecimal():
        sys.exit(f"Not a numeric {what}: {text!r}")
    return int(text)


def read_text_arg(value: str | None, file_arg: str | None) -> str | None:
    """Prefer --*-file over the inline value so long markdown stays readable."""
    if file_arg:
        path = Path(file_arg).expanduser()
        if not path.is_file():
            sys.exit(f"Not a readable file: {file_arg}")
        return path.read_text(encoding="utf-8")
    return value


def report_labels(applied: list[str], wanted: list[str]) -> None:
    """GitLab returns 200 for a label write you are not allowed to make."""
    if not wanted:
        return
    missing = [label for label in wanted if label not in applied]
    if missing:
        print(
            f"  WARNING labels not applied: {', '.join(missing)}\n"
            "  The API answered 200 and dropped them - you need at least "
            "Reporter in this project.",
            file=sys.stderr,
        )
    else:
        print(f"  labels applied: {', '.join(applied)}")


def cmd_access(args: argparse.Namespace) -> None:
    project = call(f"/projects/{encoded(args.project)}?with_permissions=1")
    permissions = project.get("permissions") or {}
    level = 0
    for key in ("project_access", "group_access"):
        entry = permissions.get(key) or {}
        level = max(level, entry.get("access_level") or 0)
    name, can = ACCESS_LEVELS.get(level, (f"level {level}", "unknown"))

    print(f"{project['path_with_namespace']}")
    print(f"  default branch  : {project.get('default_branch')}")
    print(f"  visibility      : {project.get('visibility')}")
    print(f"  access          : {name} ({level}) - {can}")
    print(f"  issues enabled  : {project.get('issues_access_level')}")
    print(f"  builds enabled  : {project.get('builds_access_level')}")
    if project.get("builds_access_level") == "disabled":
        print(
            "  NOTE CI is disabled for this project - no pipeline will run on "
            "your merge request. Reproduce the gates locally instead."
        )
    if level < 30:
        print(
            "  NOTE you cannot push a branch here; an issue with a ready diff "
            "is the deliverable."
        )
    if level < 20:
        print(
            "  NOTE you cannot set labels here; writes will report 200 and drop them."
        )


def cmd_issue_create(args: argparse.Namespace) -> None:
    labels = [label for label in (args.label or []) if label]
    body = {
        "title": args.title,
        "description": read_text_arg(args.description, args.description_file) or "",
    }
    if labels:
        body["labels"] = ",".join(labels)
    issue = call(f"/projects/{encoded(args.project)}/issues", "POST", body)
    print(f"#{issue['iid']} {issue['web_url']}")
    report_labels(issue.get("labels") or [], labels)


def cmd_issue_update(args: argparse.Namespace) -> None:
    labels = [label for label in (args.label or []) if label]
    body: dict = {}
    if args.title:
        body["title"] = args.title
    description = read_text_arg(args.description, args.description_file)
    if description is not None:
        body["description"] = description
    if labels:
        body["labels"] = ",".join(labels)
    if not body:
        sys.exit("Nothing to update - pass --title, --description[-file] or --label.")
    issue = call(
        f"/projects/{encoded(args.project)}/issues/{numeric(args.iid, 'issue iid')}",
        "PUT",
        body,
    )
    print(f"#{issue['iid']} updated - {issue['web_url']}")
    report_labels(issue.get("labels") or [], labels)


def cmd_note(args: argparse.Namespace) -> None:
    text = read_text_arg(args.body, args.body_file)
    if not text:
        sys.exit("Pass --body or --body-file.")
    if bool(args.issue) == bool(args.merge_request):
        sys.exit("Pass exactly one of --issue or --merge-request.")
    kind = "merge_requests" if args.merge_request else "issues"
    iid = args.merge_request or args.issue
    note = call(
        f"/projects/{encoded(args.project)}/{kind}/{numeric(iid, 'iid')}/notes",
        "POST",
        {"body": text},
    )
    print(f"note {note['id']} added to {kind[:-1]} {iid}")


def cmd_mr_create(args: argparse.Namespace) -> None:
    if args.target == "main":
        sys.exit("t3o sites take merge requests against 'develop', never 'main'.")
    title = args.title
    if args.draft and not title.lower().startswith(DRAFT_MARKER):
        title = f"Draft: {title}"
    description = read_text_arg(args.description, args.description_file) or ""
    if "testing" not in description.lower():
        print(
            "WARNING the t3o workflow requires the description to state the "
            "testing done; no 'Testing' section found.",
            file=sys.stderr,
        )
    labels = [label for label in (args.label or []) if label]
    if not labels:
        # Labelling our MRs is our convention, not a t3o rule: an MR opened
        # without labels was only labelled after someone asked for it.
        print(
            "WARNING no --label given; our t3o MRs carry an area, a 'Skill::' "
            "and a 'Type::' label (see t3o-gitlab-workflow.md).",
            file=sys.stderr,
        )
    merge_request = call(
        f"/projects/{encoded(args.project)}/merge_requests",
        "POST",
        mr_create_body(args.source, args.target, title, description, labels),
    )
    print(
        f"!{merge_request['iid']} {merge_request['web_url']} "
        f"(draft={merge_request['draft']})"
    )
    report_labels(merge_request.get("labels") or [], labels)


def mr_create_body(
    source: str, target: str, title: str, description: str, labels: list[str]
) -> dict:
    body = {
        "source_branch": source,
        "target_branch": target,
        "title": title,
        "description": description,
    }
    if labels:
        body["labels"] = ",".join(labels)
    return body


DRAFT_PREFIX = "Draft: "
DRAFT_MARKER = "draft:"
# GitLab derives `draft` from the title prefix; there is no boolean to set.
# It matches case-insensitively and without the space, so the marker and the
# prefix we write are not the same string.
TERMINAL_PIPELINE_STATUS = ("success", "failed", "canceled", "skipped", "manual")


def mr_path(project: str, iid: str) -> str:
    return f"/projects/{encoded(project)}/merge_requests/{numeric(iid, 'MR iid')}"


def strip_draft(title: str) -> str:
    # DRAFT_PREFIX has a trailing space the title may not, and slicing by its
    # length ate the first letter of "Draft:fix".
    if not title.lower().startswith(DRAFT_MARKER):
        return title
    return title[len(DRAFT_MARKER) :].lstrip()


def cmd_mr_update(args: argparse.Namespace) -> None:
    """Change title, description, labels or draft state of an existing MR.

    Without this the only way to take an MR out of draft, add a label or
    refresh a description after a review round is a hand-rolled curl carrying
    the token on the command line - dozens of times in a single session.
    """
    labels = [label for label in (args.label or []) if label]
    body: dict = {}
    title = args.title
    draft = args.draft
    if draft is None and title is not None:
        # A new title alone keeps the current state: GitLab derives `draft`
        # from the title, so sending it without the prefix would ready a draft.
        # A prefix the caller typed is a request for a draft and stays.
        draft = strip_draft(title) != title or bool(
            call(mr_path(args.project, args.iid)).get("draft")
        )
    elif draft is not None and title is None:
        title = strip_draft(str(call(mr_path(args.project, args.iid))["title"]))
    if title is not None:
        if draft:
            title = f"{DRAFT_PREFIX}{strip_draft(title)}"
        else:
            title = strip_draft(title)
        body["title"] = title
    description = read_text_arg(args.description, args.description_file)
    if description is not None:
        body["description"] = description
    if labels:
        body["add_labels"] = ",".join(labels)
    if not body:
        sys.exit(
            "Nothing to update - pass --title, --description[-file], --label, "
            "--draft or --ready."
        )
    merge_request = call(mr_path(args.project, args.iid), "PUT", body)
    print(
        f"!{merge_request['iid']} updated - draft={merge_request['draft']} "
        f"{merge_request['web_url']}"
    )
    report_labels(merge_request.get("labels") or [], labels)


def cmd_mr_show(args: argparse.Namespace) -> None:
    """The merge gate in one call: state, draft, why it cannot merge, threads."""
    merge_request = call(mr_path(args.project, args.iid))
    pipeline = merge_request.get("head_pipeline") or {}
    print(
        f"!{merge_request['iid']} {merge_request['state']} "
        f"draft={merge_request['draft']} sha={str(merge_request['sha'])[:8]}"
    )
    # detailed_merge_status names the reason; merge_status only says "cannot".
    print(f"  merge status: {merge_request.get('detailed_merge_status')}")
    print(f"  pipeline: {pipeline.get('status', 'none')} (id {pipeline.get('id')})")
    # Not "threads": the flag is the merge gate, and a project that allows
    # merging with open threads reports True while threads remain open.
    blocking = not merge_request.get("blocking_discussions_resolved", True)
    print(f"  blocking discussions unresolved: {blocking}")
    print(f"  {merge_request['web_url']}")


PAGE_SIZE = 100
# A colour code as a job trace carries it: removed whole, so its parameters do
# not survive as text once the escape character itself is dropped.
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


def printable(text: str) -> str:
    """Remote text made safe to print to a terminal.

    A note, a title or a job trace is written by someone else, and an escape
    sequence in it would drive the reader's terminal. Colour codes go whole;
    every other control or format character is dropped one code point at a
    time - a regex over a character class misses the ones nobody listed.
    """
    text = ANSI.sub("", text)
    return "".join(
        char
        for char in text
        if char == "\t" or not unicodedata.category(char).startswith("C")
    )


def warn_if_truncated(items: list, what: str) -> None:
    """A full page is a truncation tell, not a count."""
    if len(items) >= PAGE_SIZE:
        print(
            f"  WARNING {len(items)} {what} is a full page - there may be more.",
            file=sys.stderr,
        )


def cmd_mr_list(args: argparse.Namespace) -> None:
    """Merge requests of a project, one line each, with the merge gate field.

    `detailed_merge_status` is lazy: `unchecked` or `checking` right after a
    push or a target-branch move means GitLab has not recomputed it yet, not
    that something blocks the merge.
    """
    query = {"state": args.state, "per_page": str(PAGE_SIZE)}
    if args.author:
        query["author_username"] = args.author
    path = (
        f"/projects/{encoded(args.project)}/merge_requests?"
        f"{urllib.parse.urlencode(query)}"
    )
    merge_requests = call(path)
    merge_requests = merge_requests if isinstance(merge_requests, list) else []
    for merge_request in merge_requests:
        print(
            f"!{merge_request['iid']} {merge_request['state']} "
            f"draft={merge_request['draft']} "
            f"sha={str(merge_request['sha'])[:8]} "
            f"{merge_request.get('detailed_merge_status')} "
            f"{printable(str(merge_request['source_branch']))} - "
            f"{printable(str(merge_request['title']))}"
        )
    if not merge_requests:
        print(f"no {args.state} merge requests")
    warn_if_truncated(merge_requests, "merge requests")


def note_author(note: dict) -> str:
    return (note.get("author") or {}).get("username", "?")


def note_line(note: dict) -> str:
    """One note as a line: author, time, thread state, diff position, body."""
    position = note.get("position") or {}
    # A note on a removed line carries only old_path and old_line.
    if position.get("new_line"):
        where = f"{position.get('new_path') or ''}:{position['new_line']}"
    elif position.get("old_line"):
        where = f"{position.get('old_path') or ''}:{position['old_line']}"
    else:
        where = position.get("new_path") or position.get("old_path") or ""
    state = ""
    if note.get("resolvable"):
        state = " resolved" if note.get("resolved") else " UNRESOLVED"
    body = " ".join(str(note.get("body", "")).split())
    return printable(
        f"{note_author(note)} {str(note.get('created_at', ''))[:16]}{state}"
        f"{' ' + where if where else ''}: {body[:300]}"
    )


def note_lines(discussions: list, exclude_author: str | None) -> list[str]:
    """The human notes of a discussion list, system notes left out.

    `--exclude-author` drops your own notes, so "did anyone else say
    anything?" is answered by an empty list instead of a scroll through your
    own status comments.
    """
    notes = (
        note
        for discussion in discussions
        for note in discussion.get("notes") or []
        if not note.get("system")
    )
    return [
        note_line(note)
        for note in notes
        if not (exclude_author and note_author(note) == exclude_author)
    ]


def cmd_mr_discussions(args: argparse.Namespace) -> None:
    """Review comments of an MR. Anonymous reads of this endpoint answer 401,
    so it always goes through the token."""
    discussions = call(
        f"{mr_path(args.project, args.iid)}/discussions?per_page={PAGE_SIZE}"
    )
    discussions = discussions if isinstance(discussions, list) else []
    lines = note_lines(discussions, args.exclude_author)
    for line in lines:
        print(line)
    if not lines:
        who = f" from anyone but {args.exclude_author}" if args.exclude_author else ""
        print(f"no notes{who} on !{args.iid}")
    warn_if_truncated(discussions, "discussions")


def time_left(deadline: float | None) -> float | None:
    """What a request may still take, measured when it is about to be issued.

    None is "nothing is bounding this" - `pipeline status` has no deadline.
    A budget that is gone ends the run here instead of spending one more
    request past the deadline the caller asked for.
    """
    if deadline is None:
        return None
    left = deadline - time.monotonic()
    if left <= 0:
        sys.exit(
            "The --timeout budget ran out while reading the pipeline - "
            "this is not a result."
        )
    return left


def pipeline_by_id(
    project: str,
    pipeline_id: Any,
    deadline: float | None = None,
    retry_transient: bool = False,
) -> dict:
    return call(
        f"/projects/{encoded(project)}/pipelines/{numeric(pipeline_id, 'pipeline id')}",
        timeout=time_left(deadline),
        retry_transient=retry_transient,
    )


def mr_pipeline(
    project: str,
    iid: str,
    deadline: float | None = None,
    retry_transient: bool = False,
) -> tuple[str, dict | None, dict | None]:
    """The MR's current sha, its newest pipeline for exactly that sha, and
    its newest pipeline of any sha.

    "Newest pipeline of the MR" is the wrong question right after a push:
    GitLab creates the new pipeline a few seconds later, and until then the
    newest one is the previous commit's - often green. Matching on the sha the
    MR points at now is what tells "not created yet" apart from "done".
    """
    # The list first, the MR second, so the sha is the last thing observed.
    # In the other order a push between the two requests pairs the old sha
    # with a list that still holds the old commit's finished pipeline, and
    # that pipeline is returned as the state of a commit the MR left. This
    # way round the same push leaves the new sha without a match - "not
    # created yet" - and the next poll finds it.
    # Every call re-reads the budget: the lookup takes two requests, and the
    # first one may have spent what the second was going to use.
    pipelines = call(
        f"{mr_path(project, iid)}/pipelines",
        timeout=time_left(deadline),
        retry_transient=retry_transient,
    )
    merge_request = call(
        mr_path(project, iid),
        timeout=time_left(deadline),
        retry_transient=retry_transient,
    )
    sha = str(merge_request["sha"])
    pipelines = [p for p in pipelines if isinstance(p, dict)] if pipelines else []
    newest = max(pipelines, key=lambda p: int(p["id"]), default=None)
    current = max(
        (p for p in pipelines if p.get("sha") == sha),
        key=lambda p: int(p["id"]),
        default=None,
    )
    return sha, current, newest


NO_PIPELINE_HINT = (
    "Unauthenticated reads answer 200 with an empty array, so check the token "
    "before reading this as 'none ran'."
)


def failed_jobs(project: str, pipeline_id: Any) -> list[dict]:
    """The failed jobs of a pipeline, filtered by GitLab before it pages.

    Filtering one page of all jobs here would miss a failed job on page two
    and report a red pipeline as having none.
    """
    jobs = call(
        f"/projects/{encoded(project)}/pipelines/"
        f"{numeric(pipeline_id, 'pipeline id')}/jobs?scope=failed&per_page={PAGE_SIZE}"
    )
    failed = [
        job
        for job in (jobs if isinstance(jobs, list) else [])
        if job.get("status") == "failed"
    ]
    warn_if_truncated(failed, "failed jobs")
    return failed


def print_failed_jobs(project: str, pipeline_id: Any) -> None:
    for job in failed_jobs(project, pipeline_id):
        print(printable(f"  failed: {job['name']} {job['web_url']}"))


def cmd_pipeline_status(args: argparse.Namespace) -> None:
    if args.id:
        pipeline = pipeline_by_id(args.project, args.id)
    else:
        sha, current, newest = mr_pipeline(args.project, args.merge_request)
        if current is None:
            # Same contract as below: a green pipeline of an older commit must
            # not reach a caller as the state of this one.
            if newest is None:
                sys.exit(f"No pipeline on !{args.merge_request}. {NO_PIPELINE_HINT}")
            sys.exit(
                f"No pipeline yet for sha={sha[:8]}, the commit !{args.merge_request} "
                f"points at. The newest one, {newest['id']} ({newest['status']}), "
                f"is for sha={str(newest['sha'])[:8]} - an older push."
            )
        pipeline = current
    print(
        f"pipeline {pipeline['id']} {pipeline['status']} "
        f"sha={str(pipeline['sha'])[:8]} {pipeline['web_url']}"
    )
    if pipeline["status"] == "failed":
        print_failed_jobs(args.project, pipeline["id"])
    # Same contract as `wait`: a caller chaining on this must not read a failed
    # or canceled pipeline as green.
    if pipeline["status"] in ("failed", "canceled"):
        sys.exit(1)


# A GitLab job trace prefixes every line with a timestamp and a stream id
# ("2026-10-20T12:50:20.698079Z 01O ") and colours it with ANSI codes.
TRACE_PREFIX = re.compile(r"^\d{4}-\d\d-\d\dT[\d:.]+Z \d+[OE]\+? ?")
# What a failing PHP gate says about itself: PHPUnit's numbered defects and
# its summary, PHPStan's file headers and count. Infection runs PHPUnit
# first and prints its output indented, hence the leading whitespace; it also
# wraps at about 80 columns, which splits a test name over several lines, so
# there the count line is what names the failure.
TRACE_SIGNALS = re.compile(
    r"^\s*\d+\) \S+::\S+"
    r"|^\s*There (was|were) \d+ (errors?|failures?):$"
    r"|^\s*(FAILURES|ERRORS)!$"
    r"|^\s*Tests: \d+.*(Errors|Failures): \d+"
    r"|^\s*Line\s+\S+\.php\s*$"
    r"|\[ERROR\] Found \d+ errors?"
)
TRACE_TAIL = 15


def trace_summary(trace: str) -> list[str]:
    """The lines of a job trace that name what failed, else its last lines.

    Reading a 1000-line trace to find one failing test is what this is for;
    the tail fallback keeps a failure of another kind (a crashed install, a
    lint) from coming back as an empty answer.
    """
    lines = []
    for line in trace.splitlines():
        line = printable(TRACE_PREFIX.sub("", line)).rstrip()
        if line.startswith("section_"):
            continue
        lines.append(line)
    signals = [line.strip() for line in lines if TRACE_SIGNALS.search(line)]
    if signals:
        # A defect is printed in the list and again in the detail block.
        return list(dict.fromkeys(signals))
    return [line for line in lines if line.strip()][-TRACE_TAIL:]


def cmd_pipeline_failures(args: argparse.Namespace) -> None:
    """Each failed job of a pipeline with the lines of its trace that say why."""
    failed = failed_jobs(args.project, args.id)
    if not failed:
        print(f"no failed jobs in pipeline {args.id}")
        return
    for job in failed:
        # A job name is whatever the project's CI configuration says.
        print(printable(f"{job['name']} {job['web_url']}"))
        trace = call(
            f"/projects/{encoded(args.project)}/jobs/{numeric(job['id'], 'job id')}/trace",
            raw=True,
        )
        for line in trace_summary(trace):
            print(f"  {line}")


def probe_pipeline(
    args: argparse.Namespace, deadline: float, last_sha: str | None
) -> tuple[bool, str | None, dict | None]:
    """One poll of `pipeline wait`: (read, sha, pipeline).

    `read` is False when the probe failed; the caller then keeps the state it
    had. With --merge-request the pipeline is the one for `sha`, the commit
    the MR points at now, or None while that commit has none.
    """
    try:
        if args.id:
            return True, None, pipeline_by_id(args.project, args.id, deadline, True)
        sha, current, _ = mr_pipeline(args.project, args.merge_request, deadline, True)
    except (TransientHTTPError, urllib.error.URLError, TimeoutError) as error:
        # DNS, TLS, a dropped connection or a gateway error: keep the last
        # state and poll again. call() ends the run on any other HTTP error,
        # so without this the loop dies on a hiccup instead of waiting, which
        # is what it is for.
        reason = getattr(error, "reason", None) or error
        print(f"  probe failed ({reason}), still waiting", file=sys.stderr)
        return False, last_sha, None
    if sha != last_sha:
        moved = " (the merge request moved)" if last_sha else ""
        missing = "" if current else " - no pipeline for it yet"
        print(f"waiting on !{args.merge_request} sha={sha[:8]}{moved}{missing}")
    return True, sha, current


def report_finished_pipeline(project: str, pipeline: dict) -> None:
    status, pipeline_id = pipeline["status"], pipeline["id"]
    print(
        f"pipeline {pipeline_id} {status} "
        f"sha={str(pipeline.get('sha'))[:8]} {pipeline['web_url']}"
    )
    if status == "failed":
        print_failed_jobs(project, pipeline_id)
    # A canceled pipeline is not a passed one: a caller chaining on this must
    # not read "canceled" as green.
    if status in ("failed", "canceled"):
        sys.exit(1)


def wait_ran_out(timeout: int, pipeline: dict | None, sha: str | None) -> NoReturn:
    if pipeline is not None:
        sys.exit(
            f"pipeline {pipeline['id']} still {pipeline['status']} after "
            f"{timeout}s - the wait ran out, this is not a result."
        )
    if sha is None:
        sys.exit(
            f"nothing could be read within {timeout}s - "
            "the wait ran out, this is not a result."
        )
    sys.exit(
        f"no pipeline for sha={sha[:8]} appeared within {timeout}s - "
        f"the wait ran out, this is not a result. {NO_PIPELINE_HINT}"
    )


def cmd_pipeline_wait(args: argparse.Namespace) -> None:
    """Poll until the pipeline reaches a terminal status.

    With --merge-request, the pipeline waited on is the one for the sha the
    MR points at, re-read on every poll: right after a push the newest
    pipeline is still the previous commit's, and reporting it would hand the
    caller an old result as the new one. A push during the wait moves the
    target with it.

    A failed probe is not a state: a transport error or a 502/503/504 from
    the proxy leaves the last state standing and the loop keeps waiting
    rather than reporting a result it never read.
    """
    # Before the first request: a slow lookup spends the caller's budget too.
    deadline = time.monotonic() + args.timeout
    pipeline: dict | None = None
    sha: str | None = None
    while True:
        read, seen, current = probe_pipeline(args, deadline, sha)
        if read:
            # Replaced even by None: once the MR moved, the old commit's
            # pipeline is no longer an answer, whatever its status.
            sha, pipeline = seen, current
        if pipeline is not None and pipeline["status"] in TERMINAL_PIPELINE_STATUS:
            report_finished_pipeline(args.project, pipeline)
            return
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            wait_ran_out(args.timeout, pipeline, sha)
        time.sleep(min(args.interval, remaining))
        if time.monotonic() >= deadline:
            # Issuing the request now would run past the deadline only to
            # report the same timeout.
            wait_ran_out(args.timeout, pipeline, sha)


def cmd_link(args: argparse.Namespace) -> None:
    target_project, _, target_iid = args.to.rpartition("#")
    # isascii() as in numeric(): isdigit() alone accepts "²" and "١٢٣".
    if not target_project or not (target_iid.isascii() and target_iid.isdecimal()):
        sys.exit("--to must look like services/group/project#123")
    # Checked before the first request, like every other iid put into a path.
    iid = numeric(args.iid, "issue iid")
    target = call(f"/projects/{encoded(target_project)}")
    call(
        f"/projects/{encoded(args.project)}/issues/{iid}/links",
        "POST",
        {
            "target_project_id": str(target["id"]),
            "target_issue_iid": target_iid,
            "link_type": args.type,
        },
    )
    print(f"linked #{args.iid} {args.type} {args.to}")


def fetch(url: str, agent: str) -> tuple[int, str, int, str, bool]:
    request = https_request(url, headers={"User-Agent": agent})
    try:
        with open_checked(request) as response:
            raw = response.read()
            status = response.status
            content_type = response.headers.get("Content-Type", "")
    except urllib.error.HTTPError as error:
        raw = error.read()
        status = error.code
        content_type = error.headers.get("Content-Type", "")
    except urllib.error.URLError as error:
        # DNS failure, refused connection, TLS error. A probe exists to diagnose
        # a host, so it reports the reason instead of raising a traceback.
        return 0, "", 0, f"unreachable: {error.reason}", False
    text = raw.decode("utf-8", errors="replace")
    title = html_title(text)
    walled = any(marker in text.lower() for marker in WALL_MARKERS)
    return status, content_type, len(raw), title, walled


def cmd_probe(args: argparse.Namespace) -> None:
    """Fingerprint a live URL so a bot-wall page is never mistaken for content."""
    print(f"{args.url}")
    verdicts = {}
    reached = {}
    for label, agent in (("plain", PLAIN_UA), ("browser", BROWSER_UA)):
        status, content_type, size, title, walled = fetch(args.url, agent)
        verdicts[label] = walled
        reached[label] = status != 0
        flag = "unreachable" if status == 0 else ("BOT WALL" if walled else "origin")
        print(
            f"  {label:<7} : {status} {content_type.split(';')[0]:<24} "
            f"{size:>8}B  [{flag}]  {title[:60]}"
        )
    if not any(reached.values()):
        print(
            "  -> Nothing was reached; the verdicts above say nothing about the site."
        )
        return
    if verdicts.get("browser") and not verdicts.get("plain"):
        print(
            "  -> A browser user agent gets the challenge page here. Anything "
            "you concluded from a browser-UA probe of this host is about the "
            "wall, not the site."
        )
    elif verdicts.get("plain") and verdicts.get("browser"):
        print("  -> Both agents hit the wall; no origin response was observed.")
    else:
        print("  -> Origin response for both agents.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="git.typo3.org helper for t3o site repositories",
        epilog="Project paths are full, e.g. services/t3o-sites/common/t3olayout",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    access = subparsers.add_parser("access", help="show your real access level")
    access.add_argument("project")
    access.set_defaults(func=cmd_access)

    issue = subparsers.add_parser("issue", help="create or update an issue")
    issue_sub = issue.add_subparsers(dest="issue_command", required=True)

    create = issue_sub.add_parser("create")
    create.add_argument("project")
    create.add_argument("--title", required=True)
    create.add_argument("--description")
    create.add_argument("--description-file")
    create.add_argument("--label", action="append")
    create.set_defaults(func=cmd_issue_create)

    update = issue_sub.add_parser("update")
    update.add_argument("project")
    update.add_argument("iid")
    update.add_argument("--title")
    update.add_argument("--description")
    update.add_argument("--description-file")
    update.add_argument("--label", action="append")
    update.set_defaults(func=cmd_issue_update)

    note = subparsers.add_parser("note", help="add a comment")
    note.add_argument("project")
    note.add_argument("--issue")
    note.add_argument("--merge-request")
    note.add_argument("--body")
    note.add_argument("--body-file")
    note.set_defaults(func=cmd_note)

    merge_request = subparsers.add_parser("mr", help="merge request operations")
    mr_sub = merge_request.add_subparsers(dest="mr_command", required=True)
    mr_create = mr_sub.add_parser("create")
    mr_create.add_argument("project")
    mr_create.add_argument("--source", required=True)
    mr_create.add_argument("--target", default="develop")
    mr_create.add_argument("--title", required=True)
    mr_create.add_argument("--description")
    mr_create.add_argument("--description-file")
    mr_create.add_argument("--draft", action="store_true", default=True)
    mr_create.add_argument("--no-draft", dest="draft", action="store_false")
    mr_create.add_argument("--label", action="append")
    mr_create.set_defaults(func=cmd_mr_create)

    mr_update = mr_sub.add_parser("update")
    mr_update.add_argument("project")
    mr_update.add_argument("iid")
    mr_update.add_argument("--title")
    mr_update.add_argument("--description")
    mr_update.add_argument("--description-file")
    mr_update.add_argument("--label", action="append")
    draft_state = mr_update.add_mutually_exclusive_group()
    draft_state.add_argument("--draft", action="store_true", default=None)
    draft_state.add_argument("--ready", dest="draft", action="store_false")
    mr_update.set_defaults(func=cmd_mr_update)

    mr_show = mr_sub.add_parser(
        "show", help="state, draft, merge status, blocking discussions"
    )
    mr_show.add_argument("project")
    mr_show.add_argument("iid")
    mr_show.set_defaults(func=cmd_mr_show)

    mr_list = mr_sub.add_parser("list", help="merge requests, one line each")
    mr_list.add_argument("project")
    mr_list.add_argument("--author", help="a username, e.g. your own")
    mr_list.add_argument(
        "--state", default="opened", choices=["opened", "merged", "closed", "all"]
    )
    mr_list.set_defaults(func=cmd_mr_list)

    mr_discussions = mr_sub.add_parser(
        "discussions", help="review comments, system notes left out"
    )
    mr_discussions.add_argument("project")
    mr_discussions.add_argument("iid")
    mr_discussions.add_argument(
        "--exclude-author", help="drop this user's notes, e.g. your own"
    )
    mr_discussions.set_defaults(func=cmd_mr_discussions)

    pipeline = subparsers.add_parser("pipeline", help="read or await a pipeline")
    pipeline_sub = pipeline.add_subparsers(dest="pipeline_command", required=True)
    for name, func in (("status", cmd_pipeline_status), ("wait", cmd_pipeline_wait)):
        sub = pipeline_sub.add_parser(name)
        sub.add_argument("project")
        # Exactly one selector: neither asked for pipeline "None", both
        # silently ignored --merge-request.
        selector = sub.add_mutually_exclusive_group(required=True)
        selector.add_argument(
            "--merge-request",
            help="the pipeline for the sha this MR points at now, never an "
            "older push's",
        )
        selector.add_argument("--id", help="a pipeline id, instead of --merge-request")
        if name == "wait":
            sub.add_argument("--interval", type=positive_int, default=60)
            sub.add_argument("--timeout", type=positive_int, default=3600)
        sub.set_defaults(func=func)
    failures = pipeline_sub.add_parser(
        "failures", help="failed jobs and the trace lines that name the failure"
    )
    failures.add_argument("project")
    failures.add_argument("--id", required=True, help="a pipeline id")
    failures.set_defaults(func=cmd_pipeline_failures)

    link = subparsers.add_parser("link", help="relate two issues")
    link.add_argument("project")
    link.add_argument("iid")
    link.add_argument("--to", required=True, help="project/path#iid")
    link.add_argument(
        "--type",
        default="relates_to",
        choices=["relates_to", "blocks", "is_blocked_by"],
    )
    link.set_defaults(func=cmd_link)

    probe = subparsers.add_parser(
        "probe", help="fingerprint a live URL against the Anubis bot wall"
    )
    probe.add_argument("url")
    probe.set_defaults(func=cmd_probe)

    return parser


def main() -> int:
    args = build_parser().parse_args()
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())

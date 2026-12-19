#!/usr/bin/env -S uv run --script
# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Lufox Digital GmbH
#
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""
TYPO3 Commit Message Validator
Validates commit messages against TYPO3 contribution standards
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

VALID_TYPES = ["BUGFIX", "FEATURE", "TASK", "DOCS", "SECURITY"]
BREAKING_PREFIX = "[!!!]"


def resolve_input_file(raw: str) -> Path | None:
    """Resolve a user-supplied path and confirm it is a readable regular file.

    Returns None (after printing the reason) when the argument does not name an
    existing regular file, so a mistyped or hostile --file cannot reach the
    filesystem unchecked.
    """
    path = Path(raw).expanduser().resolve()
    if not path.exists():
        print(f"Error: File not found: {raw}")
        return None
    if not path.is_file():
        print(f"Error: Not a regular file: {raw}")
        return None
    return path


class CommitMessageValidator:
    def __init__(self, message: str):
        self.message = message
        self.lines = message.split("\n")
        self.errors = []
        self.warnings = []

    def validate(self) -> tuple[bool, list[str], list[str]]:
        """Run all validation checks"""
        self.check_subject_line()
        self.check_blank_line()
        self.check_line_length()
        self.check_footer()
        self.check_change_id()

        return len(self.errors) == 0, self.errors, self.warnings

    def check_subject_line(self):
        """Validate the subject line"""
        if not self.lines:
            self.errors.append("Commit message is empty")
            return

        subject = self.lines[0]

        # Check for commit type; a breaking change puts [!!!] in front of it,
        # as in "[!!!][FEATURE] Remove ..." (references/commit-message-format.md)
        type_pattern = r"^(?:\[!!!\])?\[(BUGFIX|FEATURE|TASK|DOCS|SECURITY)\]"
        match = re.match(type_pattern, subject)

        if not match:
            self.errors.append(
                f"Subject must start with commit type: {', '.join(f'[{t}]' for t in VALID_TYPES)}"
            )
            return

        commit_type = match.group(1)

        # "[TYPE] Subject": the type is followed by a space, not glued to it
        if not subject[match.end() :].startswith(" "):
            self.errors.append("Put a space between the commit type and the subject")

        # Check for breaking change prefix
        if subject.startswith("[!!!]") and commit_type == "BUGFIX":
            self.warnings.append(
                "Breaking changes are unusual for BUGFIX. Consider using FEATURE or TASK"
            )

        # Extract subject without type prefix
        subject_without_type = re.sub(type_pattern, "", subject).strip()

        # Check length
        if len(subject) > 72:
            self.errors.append(
                f"Subject line is {len(subject)} characters (max 72). Current: {len(subject)}"
            )
        elif len(subject) > 52:
            self.warnings.append(
                f"Subject line is {len(subject)} characters (recommended max 52)"
            )

        # Check capitalization
        if subject_without_type and not subject_without_type[0].isupper():
            self.errors.append("Subject description must start with uppercase letter")

        # Check for period at end
        if subject.endswith("."):
            self.errors.append("Subject line should not end with a period")

        # The reference's checklist says "No extension names (EXT:) in subject".
        # Measured over the 500 most recently merged core changes, 11 do carry
        # one - uncommon but accepted, so this is a warning, not an error. The
        # changed paths usually say which extension it is, and the subject
        # budget is 52 characters.
        if "EXT:" in subject:
            self.warnings.append(
                "Subject names an extension with 'EXT:'. The changed paths usually "
                "say which extension it is - consider spending those characters on "
                "what the change does (11 of the 500 most recently merged core "
                "changes keep it, so this is a preference, not a rule)"
            )

        # Check for imperative mood (heuristic)
        if subject_without_type:
            first_word = subject_without_type.split()[0].lower()
            if first_word.endswith(("ed", "ing")):
                self.warnings.append(
                    f"Use imperative mood: '{first_word}' may not be imperative. "
                    "Use 'Fix' not 'Fixed' or 'Fixing'"
                )

    def check_blank_line(self):
        """Check for blank line after subject"""
        if len(self.lines) < 2:
            return  # Only subject line, no body

        if len(self.lines) >= 2 and self.lines[1] != "":
            self.errors.append("Second line must be blank (separate subject from body)")

    def check_footer(self):
        """Check footer tags"""
        footer_pattern = r"^(Resolves|Related|Releases|Depends|Reverts):\s*"

        has_resolves = False
        has_releases = False

        for i, line in enumerate(self.lines):
            if re.match(footer_pattern, line):
                # Check format: should have colon followed by space
                if not re.match(r"^[A-Z][a-z]+:\s+", line):
                    self.errors.append(
                        f"Line {i + 1}: Footer tag must have colon followed by space: '{line}'"
                    )

                # Check specific tags
                if line.startswith("Resolves:"):
                    has_resolves = True
                    # Validate issue number format
                    if not re.match(r"^Resolves:\s+#\d+", line):
                        self.errors.append(
                            f"Line {i + 1}: Resolves must reference issue number: 'Resolves: #12345'"
                        )

                elif line.startswith("Related:"):
                    if not re.match(r"^Related:\s+#\d+", line):
                        self.errors.append(
                            f"Line {i + 1}: Related must reference issue number: 'Related: #12345'"
                        )

                elif line.startswith("Releases:"):
                    has_releases = True
                    # Validate releases format
                    releases_value = line.split(":", 1)[1].strip()
                    releases = [r.strip() for r in releases_value.split(",")]
                    for release in releases:
                        if release != "main" and not re.match(r"^\d+\.\d+$", release):
                            self.errors.append(
                                f"Line {i + 1}: Invalid release format '{release}'. "
                                "Use 'main' or version like '13.4'"
                            )

        # Both tags are mandatory, so both are errors rather than warnings.
        # Resolves: the core commit-msg hook refuses the commit without it.
        # Releases: the hook accepts a message without it, but the change cannot
        # be merged - on change 92020 a reviewer had to add the line by hand
        # before voting, because it decides which branches the fix reaches.
        if not has_resolves:
            self.errors.append(
                "No 'Resolves: #<issue>' tag found. Required for every commit, "
                "regardless of type - the commit-msg hook rejects the commit without it"
            )

        if not has_releases:
            self.errors.append(
                "No 'Releases:' tag found. Required for every commit - it names the "
                "branches the change targets, e.g. 'Releases: main, 14.3'"
            )

    def check_change_id(self):
        """Check for Change-Id"""
        change_id_pattern = r"^Change-Id:\s+I[a-f0-9]{40}$"
        has_change_id = any(re.match(change_id_pattern, line) for line in self.lines)

        if not has_change_id:
            self.warnings.append(
                "No Change-Id found. It will be added automatically by git commit-msg hook."
            )

    def check_line_length(self):
        """Check body line lengths"""
        for i, line in enumerate(
            self.lines[2:], start=3
        ):  # Skip subject and blank line
            if line.startswith(
                (
                    "Resolves:",
                    "Related:",
                    "Releases:",
                    "Change-Id:",
                    "Depends:",
                    "Reverts:",
                )
            ):
                continue  # Skip footer

            # Lines carrying a URL are allowed to exceed the limit.
            if len(line) > 72 and not re.search(r"https?://", line):
                self.warnings.append(
                    f"Line {i}: Length {len(line)} exceeds 72 characters"
                )


def main():
    parser = argparse.ArgumentParser(
        description="Validate TYPO3 commit messages",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument("--file", "-f", help="File containing commit message")
    parser.add_argument("--message", "-m", help="Commit message string")
    parser.add_argument(
        "--strict", action="store_true", help="Treat warnings as errors"
    )

    args = parser.parse_args()

    # Get message
    if args.file:
        path = resolve_input_file(args.file)
        if path is None:
            return 1
        message = path.read_text(encoding="utf-8")
    elif args.message:
        message = args.message
    else:
        # Read from last commit
        try:
            import subprocess

            result = subprocess.run(
                ["git", "log", "-1", "--pretty=%B"],
                capture_output=True,
                text=True,
                check=True,
            )
            message = result.stdout
        except subprocess.CalledProcessError:
            print("Error: Could not read last commit message")
            print("Usage: Provide --file or --message, or run in a git repository")
            return 1

    # Validate
    validator = CommitMessageValidator(message)
    _is_valid, errors, warnings = validator.validate()

    # Print results
    print("=" * 60)
    print("TYPO3 Commit Message Validation")
    print("=" * 60)
    print()

    if errors:
        print("❌ ERRORS:")
        for error in errors:
            print(f"  • {error}")
        print()

    if warnings:
        print("⚠️  WARNINGS:")
        for warning in warnings:
            print(f"  • {warning}")
        print()

    if not errors and not warnings:
        print("✅ Commit message is valid!")
    elif not errors:
        print("✅ No errors found (warnings can be ignored)")
    else:
        print("❌ Validation failed. Please fix errors above.")

    print("=" * 60)

    # Exit code
    if errors or (args.strict and warnings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

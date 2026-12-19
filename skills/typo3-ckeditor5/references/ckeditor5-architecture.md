<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: Lufox Digital GmbH -->

# CKEditor 5 Architecture Gotchas

The public CKEditor 5 docs cover MVC architecture, schema syntax, conversion,
commands, events, widgets, and the data pipeline in full -- consult the
[official CKEditor 5 framework docs](https://ckeditor.com/docs/ckeditor5/latest/framework/architecture/intro.html)
for that reference material. This file only covers behavior that diverges
from what those docs suggest, found while building TYPO3 CKE5 plugins.

## Contents

- [figcaption: Keep Inline Content on Upcast](#figcaption-keep-inline-content-on-upcast)
- [Widget Layout Belongs to CKEditor](#widget-layout-belongs-to-ckeditor)
- [Your Own State Indicator Replaces CKEditor's](#your-own-state-indicator-replaces-ckeditors)
- [Pitfall: View Elements Are Not DOM Elements](#pitfall-view-elements-are-not-dom-elements)

## figcaption: Keep Inline Content on Upcast

CKEditor 5 allows `<br>` in a caption. `ImageCaption` registers `caption` with
`allowContentOf: '$block'`, and `ShiftEnter` registers `softBreak` (the model of
`<br>`) with `allowWhere: '$text'`, so a soft break is allowed wherever text is
(checked in the sources at tags v41.0.0 and v47.0.0 and in the 49.1.0 build).

A plugin with its own caption element loses `<br>`, bold and links when its
upcast copies only the text nodes; with several text nodes it also reverses the
caption. Convert the children instead (rte_ckeditor_image [a9203aad](https://github.com/lufox-digital/t3x-rte_ckeditor_image/commit/a9203aad721e9bd49ebf79b6eedf37111939f047)):

```javascript
const caption = writer.createElement('myImageCaption');
writer.append(caption, modelImage);
conversionApi.convertChildren(viewFigcaption, caption);
```

Test a load/save round trip with `Line1<br>Line2` and `<strong>` in the caption.
A frontend template that prints only the caption text drops the same markup on
output, so check the rendered page too.

### Constrain the Figure to the Image Width

A long caption makes the `<figure>` wider than its image. Set `max-width` from
the image width on the figure wherever it is rendered:

- Editing downcast: `writer.setStyle('max-width', width + 'px', figure)` when the model has a
  width; list `width` in the converter's attributes so the limit follows a
  resize ([30af67b1](https://github.com/lufox-digital/t3x-rte_ckeditor_image/commit/30af67b1226c2fb41b0506555410e2cf8a1a2311), [61386ba3](https://github.com/lufox-digital/t3x-rte_ckeditor_image/commit/61386ba3a505d2a84102cc9a3dbe3aea8cb3793c))
- Frontend template: `style="max-width: {image.width}px"` on the figure, only
  when the width is above 0 ([2ada4d48](https://github.com/lufox-digital/t3x-rte_ckeditor_image/commit/2ada4d48760d56b23c9e44bda631951e3c89133e))
- `overflow-wrap: break-word` on the figcaption for long words and URLs

Leave the editing figure's `display` to CKEditor; see
[Widget Layout Belongs to CKEditor](#widget-layout-belongs-to-ckeditor).

**CSS scoping:** Use `figure.image figcaption` (not bare `figure figcaption`) to target only CKEditor-generated figures and avoid affecting other `<figcaption>` elements on the page.

## Widget Layout Belongs to CKEditor

Do not change the `display` or `vertical-align` of an inline widget through
contentsCss (`inline-block`, `inline-table`, `vertical-align: middle`).
rte_ckeditor_image had such rules when typing before or after an inline image
failed, and the failure went away when they were removed
([184a4321](https://github.com/lufox-digital/t3x-rte_ckeditor_image/commit/184a4321dd39f5d99084f86013c60ff8eafda8d6), [3c87890f](https://github.com/lufox-digital/t3x-rte_ckeditor_image/commit/3c87890faaa9ce9d9cdf63e8d9fc38d33cbf44e9)). Each commit removed several rules at
once, so neither isolates the property; treat this as the likely cause, not a
proven one.

- CKEditor already sets `position: relative` on every `.ck-widget`
  (`ckeditor5-widget/theme/widget.css`) and `display: table` on a block
  `.image` (`ckeditor5-image/theme/image.css`, both at v47.0.0); an overlay
  needs no extra positioning. Do not restate the figure's `display`: CKEditor
  switches a resized image to `display: block` (`.image.image_resized` in
  `imageresize.css`), and a prefixed contentsCss rule would override that.
- What CKEditor's own `ckeditor5-image/theme/imagestyle.css` sets on style
  classes (`float`, `clear`, `margin`, `max-width`) is safe on the widget
  element too.
- After any widget CSS change, put the caret before and after a block and an
  inline widget and type.

## Your Own State Indicator Replaces CKEditor's

CKEditor's link styles draw a `::after` link icon on a linked image in the
editing view (`figure.image > a` and `a span.image-inline`, positioned in
`ckeditor5-link/theme/linkimage.css` and drawn by
`ckeditor5-theme-lark/theme/ckeditor5-link/linkimage.css`, tags v41.0.0 and v47.0.0). A plugin that
adds its own link badge then shows two icons (rte_ckeditor_image
[655e0897](https://github.com/lufox-digital/t3x-rte_ckeditor_image/commit/655e08973dadd01b077443cfb08ab44de00e61f8), [30af67b1](https://github.com/lufox-digital/t3x-rte_ckeditor_image/commit/30af67b1226c2fb41b0506555410e2cf8a1a2311)). Show one:

- In the editing downcast, do not wrap the image in `<a>`; keep the link in the
  model and the data downcast, and render the badge instead.
- Hide the native icon with the selectors of the `ckeditor5-link` CSS your
  version ships, read there instead of copied from another plugin. In
  contentsCss drop their `.ck.ck-editor__editable` start, which never matches
  after TYPO3's prefixing (typo3-integration.md, "contentsCss Selectors Are
  Prefixed"): `figure.image > a::after, a span.image-inline::after { display: none; }`.
  The prefixed ID selector outranks CKEditor's rule.

## Pitfall: View Elements Are Not DOM Elements

Inside upcast/downcast converter callbacks, the element you receive is a
**CKEditor 5 view element**, not a DOM element. View elements expose a
`getAttribute(key)` method that *mirrors the DOM API by name only* — it
reads from an internal attribute map. Crucially, view elements have:

- `getAttribute(key)` / `hasAttribute(key)` (returns strings / booleans)
- NO `.dataset` property
- NO `.classList` (use `hasClass()` / `getClasses()`, or use the
  view writer's `addClass` / `removeClass` for downcast)

Do NOT apply DOM-targeted lint rules (e.g. SonarCloud's
`javascript:S7761` "prefer `.dataset` over `getAttribute('data-*')`")
to converter callbacks. The auto-suggested transformation will silently
return `undefined` and drop every `data-*` attribute on upcast — the
failure is invisible to tests that mock the view tree.

### Identifying view-element callsites

When reviewing `getAttribute('data-*')` calls, look at sibling calls in
the same block:

| Sibling call | Context |
|---|---|
| `consumable.consume(el, { name: true })` | Upcast converter |
| `el.is('element', 'img')` | View tree pattern matching |
| `el.getChildren()` / `getChild(i)` | View tree traversal |
| `writer.setAttribute(...)` (with view writer) | Downcast converter |
| `editor.conversion.for('upcast')...` | Definitely view |

If any of these appear nearby, you're operating on a view element —
keep `getAttribute()`, do not introduce `.dataset`.

### When `.dataset` IS appropriate

Only convert when the receiver is a real DOM element. Examples in a
plugin context:

- `targetDoc.createElement('input')` then setting attributes
- `editor.editing.view.getDomRoot()` followed by DOM access
- Anything inside `editor.ui.componentFactory` callbacks that touches
  `<button>`, `<input>`, etc. directly via `domConverter.viewToDom(...)`

### Real-world case

In the t3x-rte_ckeditor_image SonarCloud evaluation (2026-05, PR #813),
53 of 54 `javascript:S7761` instances on `typo3image.js` were exactly
this false-positive class. The single true-DOM call (`hiddenInput` from
`createElement('input')`) was converted; the rest were left and bulk
marked won't-fix.

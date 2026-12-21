# TYPO3 v14 Icon Design Notes

## Table of contents

- [Core visual rules](#core-visual-rules)
- [Light and dark mode](#light-and-dark-mode)
- [Match the Core icon family](#match-the-core-icon-family)
- [Module icon rules](#module-icon-rules)
- [Measure sidebar icons](#measure-sidebar-icons)
- [Small icon rules](#small-icon-rules)
- [Common mistakes](#common-mistakes)

## Core visual rules

- No background rectangle or full-canvas fill.
- Use `currentColor` for the primary geometry.
- Use `var(--icon-color-accent, #ff8700)` for accent geometry.
- Keep SVG markup minimal.
- Preserve the icon's meaning even when the drawing changes.

## Light and dark mode

TYPO3 v14 backend supports auto / light / dark color schemes. The same SVG must work
in both. The TYPO3.Icons package defines the tokens on `:root` as:

```css
--icon-color-primary: currentColor;
--icon-color-accent: #ff8700;
```

Guidance:

- `currentColor` inherits the surrounding text color, so the silhouette flips with
  the scheme automatically — this is why you must never hardcode black or white.
- `#ff8700` (TYPO3 orange) stays the same in both schemes. Orange has sufficient
  contrast against the light and dark backend surfaces. Do not introduce a second
  scheme-specific accent hex; theme authors override the CSS variable if they want
  a different color.
- Opacity-based depth layered on top of `currentColor` is safe.
- Do not rely on `prefers-color-scheme` media queries inside the SVG; the Core
  drives the scheme via an attribute on the root element, and manual switches from
  User Settings would be missed.

## Match the Core icon family

Use the installed backend as the visual reference for image generation. Compare
neighboring module glyphs before prompting GPT Image 2.5 or Nano Banana. The current
backend theme supplies the accent (a purple or blue primary token in 14.3) through
`--icon-color-accent`; the orange fallback in SVG source is not a reason to hardcode
any colour. Keep the image
reference and authored SVG consistent in geometry, optical size and stroke weight.


Pick references from the Core family that matches the job:

| Situation | Prefer this family |
|-----------|--------------------|
| Backend module navigation | `module` |
| Inline action or toolbar control | `actions` |
| Content/plugin metaphor | `content`, `default`, `apps` |
| Record or TCA metaphor | `default`, `apps`, `mimetypes`, `overlay`, `status` |

Custom extension icons should feel native to TYPO3 v14, but they should still represent the
extension's own concepts. Do not copy a Core icon verbatim unless the extension is intentionally
reusing the exact same meaning.

## Module icon rules

Module icons render large in source SVG terms but small in the backend menu. Keep them simple:

- `viewBox="0 0 64 64"`
- strong silhouette
- 4px stroke width on the 64x64 canvas when using outlined shapes (renders 2px at 32x32)
- `.4` opacity for depth fills when needed
- one clear accent strategy, not several competing accents

Accent strategies that work well:

1. background companion shape
2. inner detail
3. outer ring or border

## Measure sidebar icons

1. Resolve the identifier used in the active backend. Inspect the SVG that TYPO3 renders.
2. Run the optional local measurement from a project with Playwright and Chromium installed.
   Set `ICON_SKILL` to the directory containing this skill's `SKILL.md`.

   ```sh
   node "$ICON_SKILL/scripts/measure-module-icons.mjs" \
     vendor/typo3/cms-core/Resources/Public/Icons/T3Icons/svgs/module/module-viewpage.svg \
     path/to/module-example.svg
   ```

3. Inspect the long side on a normalized 64-unit canvas. In TYPO3 14.3.14, Preview
   paints 36 × 40 units and Page paints 32 × 40. The script flags spans outside 36–44
   for visual review. This range is a heuristic. A 44-unit rectangle with a 5-unit stroke
   paints 49 units. A gauge spanning 22 units needs enlarging even with the right viewBox.
4. Center the artwork, accounting for half the stroke on each edge. At 32 CSS pixels,
   a 40-unit span paints 20 pixels. Compare weight and alignment in both backend themes.
   If measurement tools are unavailable, compare menu screenshots at equal zoom.
   Keep the separate extension logo and toolbar controls intact.

## Small icon rules

Plugin, record, and action icons usually render at 16px.

- Keep the `viewBox` consistent with the Core icon family you are matching.
- Remove tiny decorative details.
- Prefer one primary metaphor plus one accent at most.
- Avoid module-style multi-layer compositions in 16x16 icons.

## Common mistakes

| Mistake | Fix |
|---------|-----|
| `fill="#fff"` or `fill="white"` | Replace with `currentColor` (vanishes in light mode) |
| `fill="#000"` or `fill="#333"` | Replace with `currentColor` (vanishes in dark mode) |
| Solid colored background block | Remove it completely (breaks both schemes) |
| Hardcoded accent hex everywhere | Use `var(--icon-color-accent, #ff8700)` |
| Scheme-specific accent hex via `prefers-color-scheme` | Keep a single accent; Core switches schemes programmatically |
| Registering icons in `ext_localconf.php` | Move to `Configuration/Icons.php` |
| Treating every icon like a module icon | Respect the icon type and render size |
| Too many details in 16x16 icons | Simplify until the icon is still readable at 16px |

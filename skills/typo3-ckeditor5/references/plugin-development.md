<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: Lufox Digital GmbH -->

# CKEditor 5 Plugin Development for TYPO3

For plugin scaffolding (class structure, schema, converters, commands,
toolbar UI), see the
[CKEditor 5 plugin development guide](https://ckeditor.com/docs/ckeditor5/latest/framework/plugins/plugins.html)
or the Quick Reference in [SKILL.md](../SKILL.md). Before writing upcast/downcast
converters, also read [ckeditor5-architecture.md](ckeditor5-architecture.md#pitfall-view-elements-are-not-dom-elements)
("Pitfall: View Elements Are Not DOM Elements") -- SonarCloud's `javascript:S7761` is a
false positive on `getAttribute('data-*')` calls inside converter
callbacks. This file covers TYPO3-specific plugin wiring and other
gotchas found building CKE5 plugins for TYPO3.

## Contents

- [TYPO3 Integration](#typo3-integration)
- [Consumable API - Preventing Duplicate Processing](#consumable-api---preventing-duplicate-processing)
- [Native DOM Patterns for CKEditor Plugin Dialogs](#native-dom-patterns-for-ckeditor-plugin-dialogs)
- [User-Visible Labels](#user-visible-labels)
- [Dialogs: Every Entry Point, Every Value](#dialogs-every-entry-point-every-value)
- [Content Replaced Inside a Modal](#content-replaced-inside-a-modal)

## TYPO3 Integration

### Bundle for TYPO3

```javascript
// Resources/Public/JavaScript/Ckeditor/my-plugin-bundle.js
import MyPlugin from './Plugins/MyPlugin.js';
import MyPluginEditing from './Plugins/MyPluginEditing.js';
import MyPluginUI from './Plugins/MyPluginUI.js';
import MyPluginCommand from './Plugins/MyPluginCommand.js';

// Export all components
export { MyPlugin, MyPluginEditing, MyPluginUI, MyPluginCommand };

// Default export for TYPO3 import
export default { MyPlugin };
```

### Registration in ext_localconf.php

```php
<?php
// ext_localconf.php

defined('TYPO3') or die();

// Register CKEditor 5 plugin
$GLOBALS['TYPO3_CONF_VARS']['RTE']['CKEditor5']['plugins']['my-plugin'] = [
    'entryPoint' => 'EXT:my_extension/Resources/Public/JavaScript/Ckeditor/my-plugin-bundle.js',
    'stylesheets' => [
        'EXT:my_extension/Resources/Public/Css/Ckeditor/my-plugin.css',
    ],
];
```

### YAML Configuration

```yaml
# Configuration/RTE/Default.yaml
editor:
  config:
    toolbar:
      items:
        - heading
        - '|'
        - bold
        - italic
        - '|'
        - myPluginBox      # Button
        - myPluginDropdown # Dropdown
        - myPluginHighlight

    importModules:
      - '@vendor/my_extension/ckeditor/my-plugin-bundle.js'

processing:
  allowTags:
    - div
    - mark
    # ... other tags

  allowAttributes:
    - { attribute: 'class', elements: ['div', 'mark'] }
    - { attribute: 'data-type', elements: 'div' }
    - { attribute: 'data-title', elements: 'div' }
```

## Consumable API - Preventing Duplicate Processing

**Critical pattern for upcast converters** that need to prevent other converters (like GHS - General HTML Support) from processing the same element.

### The Problem: Duplicate Elements

When multiple converters can handle the same HTML element, you get duplicate output:

```html
<!-- Input: linked image -->
<a href="/page"><img src="image.jpg"></a>

<!-- Bug: GHS preserves <a> because your converter didn't consume it -->
<a href="/page"><a href="/page"><img src="image.jpg"></a></a>
```

### The Solution: test() Before consume()

**Always use `consumable.test()` before `consumable.consume()`** to prevent regressions:

```javascript
// ❌ BAD: Consume without testing - may silently fail
conversion.for('upcast').add(dispatcher => {
    dispatcher.on('element:a', (evt, data, conversionApi) => {
        const { consumable, writer } = conversionApi;
        const viewElement = data.viewItem;

        // This might fail if another converter already consumed it!
        consumable.consume(viewElement, { name: true });
        // ... rest of conversion
    });
});

// ✅ GOOD: Test first, then consume - prevents race conditions
conversion.for('upcast').add(dispatcher => {
    dispatcher.on('element:a', (evt, data, conversionApi) => {
        const { consumable, writer } = conversionApi;
        const viewElement = data.viewItem;

        // Test if element is available for conversion
        if (!consumable.test(viewElement, { name: true })) {
            return; // Another converter already handled this
        }

        // Now safe to consume
        consumable.consume(viewElement, { name: true });
        // ... rest of conversion
    });
});
```

### Why test() Matters

1. **Prevents silent failures**: `consume()` returns false if already consumed, but you might not check
2. **Enables proper converter chaining**: Multiple converters can cooperate without conflicts
3. **Avoids duplicate elements**: GHS and other catch-all converters won't process consumed elements
4. **Race condition prevention**: Between `test()` and `consume()`, another converter could consume attributes (but not name)

### Real-World Bug (Issue #565)

```javascript
// Bug: Early return without consuming caused GHS to create duplicate <a>
if (!imgElement) {
    return null; // <a> was NOT consumed - GHS preserves it!
}

// Fix: Always consume the element before returning
if (!consumable.test(viewElement, { name: true }) ||
    !consumable.test(imgElement, { name: true })) {
    return null;
}
consumable.consume(viewElement, { name: true });
consumable.consume(imgElement, { name: true });
```

### Testing for Pre-Consumed Elements

Always test that your converter correctly handles pre-consumed elements:

```javascript
it('returns null when anchor is pre-consumed', () => {
    const { anchor, img } = createLinkedImageView('https://example.com', {});

    // Simulate another converter consuming the element first
    conversionApi.consumable.consume(anchor, { name: true });

    const result = linkedImageUpcastConverter(anchor, conversionApi);

    expect(result).toBeNull();
});
```

## Native DOM Patterns for CKEditor Plugin Dialogs

CKEditor 5 plugins that open TYPO3 backend dialogs (e.g., image manipulation, link browser) must use native DOM -- never jQuery. TYPO3's `rte_ckeditor` sysext already has zero jQuery, and backend JS can drop jQuery without deprecation notice.

### Dialog Element Access

```javascript
// jQuery (old)
const $dialog = dialog.$el;
$dialog.find('.my-class');

// Native DOM (new)
const dialogEl = dialog.el; // HTMLElement, not jQuery object
dialogEl.querySelector('.my-class');
```

### DOM Builder Helper Pattern

Replace jQuery DOM construction with a small helper:

```javascript
import { getBackendLabel } from './backend-label.js'; // see "User-Visible Labels"

/**
 * Create an element, set className, optionally append to parent.
 */
function h(tag, className, parent) {
    const el = document.createElement(tag);
    if (className) el.className = className;
    if (parent) parent.appendChild(el);
    return el;
}

// Usage
const wrapper = h('div', 'image-manipulation');
const row     = h('div', 'row', wrapper);
const label   = h('label', 'form-label', row);
label.textContent = getBackendLabel('my_extension.width', 'Width'); // XLIFF label, English fallback ("User-Visible Labels")
```

**Security:** Never use `insertAdjacentHTML` with interpolated values -- this triggers CodeQL `js/xss-through-dom` alerts. Always use `createElement` + `textContent` for user-visible strings.

### Promise Instead of $.Deferred

```javascript
// jQuery (old)
const deferred = $.Deferred();
// ... later
deferred.resolve(result);
return deferred.promise();

// Native (new) -- extract resolve/reject for later use
let resolveFn, rejectFn;
const promise = new Promise((resolve, reject) => {
    resolveFn = resolve;
    rejectFn  = reject;
});

// ... later, in a callback or async operation:
if (operationSuccessful) {
    resolveFn(result);
} else {
    rejectFn(error);
}

return promise;
```

### fetch() Instead of $.getJSON

```javascript
// jQuery (old)
$.getJSON(url).done(data => { ... }).fail(err => { ... });

// Native (new)
try {
    const response = await fetch(url);
    if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
    }
    const data = await response.json();
    // ... do something with data
} catch (error) {
    // ... handle network errors and other issues
}
```

### Event Listeners

```javascript
// jQuery (old)
$element.on('click', handler);
$element.off('click', handler);

// Native (new)
element.addEventListener('click', handler);
element.removeEventListener('click', handler);
```

### Cross-Iframe DOM Access

CKEditor image plugins often interact with iframes (e.g., image manipulation previews):

```javascript
// jQuery (old)
const $iframe = dialog.$el.find('iframe');
const $img = $iframe.contents().find('img');
$img.data('crop-data');

// Native (new)
const iframe = dialogEl.querySelector('iframe');
const iframeDoc = iframe.contentDocument || iframe.contentWindow.document;
const img = iframeDoc.querySelector('img');
img.dataset.cropData; // .data('crop-data') → dataset.cropData (camelCase)
```

**Note:** jQuery `.data('foo-bar')` maps to `dataset.fooBar` -- jQuery auto-converts kebab-case to camelCase via the `dataset` API.

### Mousewheel Event

```javascript
// jQuery (old)
$element.on('mousewheel', function(e) {
    e.preventDefault();
    const delta = e.originalEvent.wheelDelta;
    zoom += delta > 0 ? 0.1 : -0.1;
});

// Native (new) -- 'wheel' event with inverted deltaY
element.addEventListener('wheel', (e) => {
    e.preventDefault();
    // deltaY is POSITIVE for scroll-down (opposite of old wheelDelta)
    zoom += e.deltaY < 0 ? 0.1 : -0.1;
}, { passive: false }); // passive: false required to allow preventDefault()
```

## User-Visible Labels

Every string the editor sees comes from XLIFF: button labels, tooltips,
`ariaLabel`s, dialog field labels, modal titles, status and error texts. Never
type them into the JS (rte_ckeditor_image [6f783da7](https://github.com/lufox-digital/t3x-rte_ckeditor_image/commit/6f783da7d44ae44eafb917623ab0968f08c2b586), [fd4968d3](https://github.com/lufox-digital/t3x-rte_ckeditor_image/commit/fd4968d3ccae5ad3881401fa26c047c33aabc957),
[c062738f](https://github.com/lufox-digital/t3x-rte_ckeditor_image/commit/c062738f8dc502f4968ab7973db890baf4c20c9f), [428fb329](https://github.com/lufox-digital/t3x-rte_ckeditor_image/commit/428fb329521aaebbfbe318b44d8b2fe4882e4570), [0db1f537](https://github.com/lufox-digital/t3x-rte_ckeditor_image/commit/0db1f537bb17a22821c2c0dc39e1a08189796c36)).

- Deliver the labels from the backend, fetched once and cached: the
  `getTranslations()` of rte_ckeditor_image reads them as `lang` from its own
  backend route. Where the extension registers its labels in `TYPO3.lang`,
  read them with `getBackendLabel()` below.
- Read every label with an English fallback (`labels.width || 'Width'`), so a
  missing key or a failed request shows English, never `undefined`.
- A label lookup never throws. Keep the cache where every caller can reach it: a
  module-level function that read a class-scoped cache threw a TypeError
  ([bdb6ecac](https://github.com/lufox-digital/t3x-rte_ckeditor_image/commit/bdb6ecacd675d019b53d7433ef9004b7af1fc76b)). Do not index `TYPO3.lang` directly: in the content frame
  it can be undefined, the lookup threw before `Modal.advanced()`, and
  "Browse..." did nothing ([cdf38d4e](https://github.com/lufox-digital/t3x-rte_ckeditor_image/commit/cdf38d4ea8c2c3271b1196c390041242eafe13af)). Guard each scope.
  Save this helper as `backend-label.js` next to your plugin; the examples in
  this skill import it from there. It is not a TYPO3 API: TYPO3's `lll()` from
  `@typo3/core/lit-helper.js` does a similar lookup but returns `''` and takes
  no fallback.

```javascript
export function getBackendLabel(key, fallback = '') {
    for (const scope of [() => globalThis, () => globalThis.top]) {
        try {
            const label = scope()?.TYPO3?.lang?.[key];
            if (typeof label === 'string' && label !== '') {
                return label;
            }
        } catch {
            // cross-origin top frame: keep looking
        }
    }
    return fallback;
}
```

## Dialogs: Every Entry Point, Every Value

A plugin dialog is often reachable from the toolbar, a balloon toolbar,
double-click and the context menu. Build the dialog input from the selected model
element in one function and call it from every entry point. The toolbar button of
rte_ckeditor_image passed no caption while balloon and double-click did, so
saving without a change deleted the caption ([a9a23507](https://github.com/lufox-digital/t3x-rte_ckeditor_image/commit/a9a2350749ef58bc4d62f929eaedc0017a1f0d5c)).

- Read the attribute names the model really uses: reading `dataCaption` while
  the model stored `htmlDataCaption` lost every caption typed in the dialog
  ([c67990de](https://github.com/lufox-digital/t3x-rte_ckeditor_image/commit/c67990de5770ccf0019d61ff7076728ae0d58f3e)).
- Write every control back on save, the "off" state included: an unchecked
  checkbox removes its attribute ([31613889](https://github.com/lufox-digital/t3x-rte_ckeditor_image/commit/316138897f27fb81da4a0b23b4974c1ce5dd97f7)).
- Test per entry point: open, save without a change, reopen; then change each
  control, save, reopen.

## Content Replaced Inside a Modal

Listeners bound once to elements inside a modal or iframe stop working when that
content is replaced. In the image browser of rte_ckeditor_image, clicking a file
did nothing after a folder change, because the handlers were bound to the first
file list only ([838610a6](https://github.com/lufox-digital/t3x-rte_ckeditor_image/commit/838610a67a8f3962eb4b77dcb6d39389b8b03f66)). Delegate from a container that survives the
change, or re-bind when a `MutationObserver` on that container reports
`childList` mutations. When an iframe navigates, its whole document is
replaced: re-bind to the new `contentDocument` in the iframe's `load` handler.

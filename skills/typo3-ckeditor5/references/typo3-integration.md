<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: Lufox Digital GmbH -->

# CKEditor 5 TYPO3 Integration

## Overview

TYPO3 v12+ uses CKEditor 5 as the default Rich Text Editor. Integration is handled through:
- YAML-based RTE presets
- Custom module bundling
- PHP configuration hooks
- Processing rules for HTML sanitization

## Configuration Structure

### Directory Layout

```
EXT:my_extension/
├── Configuration/
│   └── RTE/
│       ├── Default.yaml         # Default preset
│       ├── Minimal.yaml         # Minimal preset
│       └── Full.yaml            # Full-featured preset
├── Resources/
│   └── Public/
│       └── JavaScript/
│           └── Ckeditor/
│               ├── Plugins/
│               │   └── MyPlugin.js
│               └── my-plugin-bundle.js
└── ext_localconf.php
```

### YAML Configuration

```yaml
# Configuration/RTE/MyPreset.yaml
editor:
  config:
    # Toolbar configuration
    toolbar:
      items:
        - heading
        - '|'
        - bold
        - italic
        - strikethrough
        - subscript
        - superscript
        - '|'
        - link
        - '|'
        - bulletedList
        - numberedList
        - '|'
        - blockQuote
        - insertTable
        - '|'
        - sourceEditing
        - '|'
        - undo
        - redo

    # Heading configuration
    heading:
      options:
        - { model: 'paragraph', title: 'Paragraph', class: 'ck-heading_paragraph' }
        - { model: 'heading1', view: 'h1', title: 'Heading 1', class: 'ck-heading_heading1' }
        - { model: 'heading2', view: 'h2', title: 'Heading 2', class: 'ck-heading_heading2' }
        - { model: 'heading3', view: 'h3', title: 'Heading 3', class: 'ck-heading_heading3' }
        - { model: 'heading4', view: 'h4', title: 'Heading 4', class: 'ck-heading_heading4' }

    # Table configuration
    table:
      contentToolbar:
        - tableColumn
        - tableRow
        - mergeTableCells
        - tableProperties
        - tableCellProperties

    # Link configuration
    link:
      allowCreatingEmptyLinks: false
      defaultProtocol: 'https://'
      decorators:
        openInNewTab:
          mode: manual
          label: 'Open in a new tab'
          defaultValue: false
          attributes:
            target: '_blank'
            rel: 'noopener noreferrer'

    # Style definitions
    style:
      definitions:
        - { name: 'Lead paragraph', element: 'p', classes: ['lead'] }
        - { name: 'Info box', element: 'div', classes: ['info-box'] }
        - { name: 'Warning box', element: 'div', classes: ['warning-box'] }

    # Import custom modules
    importModules:
      - '@typo3/rte-ckeditor/plugin/typo3-link.js'
      - '@typo3/rte-ckeditor/plugin/typo3-image.js'
      - '@vendor/my_extension/ckeditor/my-plugin-bundle.js'

# Processing configuration (HTML sanitization)
processing:
  mode: default
  allowTags:
    - a
    - abbr
    - b
    - blockquote
    - br
    - caption
    - cite
    - code
    - col
    - colgroup
    - dd
    - del
    - dfn
    - div
    - dl
    - dt
    - em
    - figcaption
    - figure
    - h1
    - h2
    - h3
    - h4
    - h5
    - h6
    - hr
    - i
    - img
    - ins
    - kbd
    - li
    - mark
    - ol
    - p
    - pre
    - q
    - s
    - samp
    - small
    - span
    - strong
    - sub
    - sup
    - table
    - tbody
    - td
    - tfoot
    - th
    - thead
    - tr
    - u
    - ul
    - var

  allowAttributes:
    # Global attributes
    - { attribute: 'class', elements: '*' }
    - { attribute: 'id', elements: '*' }
    - { attribute: 'title', elements: '*' }
    - { attribute: 'lang', elements: '*' }
    - { attribute: 'dir', elements: '*' }

    # Link attributes
    - { attribute: 'href', elements: 'a' }
    - { attribute: 'target', elements: 'a' }
    - { attribute: 'rel', elements: 'a' }
    - { attribute: 'download', elements: 'a' }

    # Image attributes
    - { attribute: 'src', elements: 'img' }
    - { attribute: 'alt', elements: 'img' }
    - { attribute: 'width', elements: 'img' }
    - { attribute: 'height', elements: 'img' }
    - { attribute: 'loading', elements: 'img' }

    # Table attributes
    - { attribute: 'colspan', elements: ['td', 'th'] }
    - { attribute: 'rowspan', elements: ['td', 'th'] }
    - { attribute: 'scope', elements: 'th' }

  # Transform tags
  transformTags:
    b: strong
    i: em

  # Deny tags explicitly
  denyTags:
    - script
    - style
    - iframe
    - object
    - embed
```

### Preset Pitfalls

**Do not import the core `Default.yaml` into a custom preset.** YAML imports
merge lists by appending (`ArrayUtility::replaceAndAppendScalarValuesRecursive`),
so your `toolbar.items`, `heading.options` and `style.definitions` are added to
the core ones instead of replacing them. Import the building blocks the core
`Default.yaml` itself uses and define the lists yourself:

```yaml
imports:
  - { resource: 'EXT:rte_ckeditor/Configuration/RTE/Processing.yaml' }
  - { resource: 'EXT:rte_ckeditor/Configuration/RTE/Editor/Base.yaml' }
  - { resource: 'EXT:rte_ckeditor/Configuration/RTE/Editor/Plugins.yaml' }
```

**The alignment dropdown always offers justify.** `CKEditor5Migrator::handleAlignmentPlugin()`
rebuilds `alignment.options` with all four entries (left, center, right,
justify); a custom `options` list only changes the class names. To offer fewer
alignments, use single buttons instead of the `alignment` dropdown:

```yaml
editor:
  config:
    toolbar:
      items:
        - alignment:left
        - alignment:center
        - alignment:right
    alignment:
      options:
        - { name: 'left', className: 'text-start' }
        - { name: 'center', className: 'text-center' }
        - { name: 'right', className: 'text-end' }
```

### contentsCss Selectors Are Prefixed

TYPO3 rewrites every selector of a `contentsCss` file to
`#<editor-id> .ck-content <selector>`, plus `.ck-fullscreen__editable .ck-content <selector>`
when the toolbar has `fullscreen`; a leading `:root`, `html` or `body` is replaced
by the prefix instead (`:root` becomes `#<editor-id> .ck-content`) (`prefixContentsCss()` in
`rte_ckeditor/Resources/Public/JavaScript/ckeditor5.js`, v13.4.41 and v14.3.13).
`.ck-content` is the editable root, the same element that carries
`.ck-editor__editable` (`EditableUIView` sets both, CKEditor v41.0.0 and v47.0.0), so a selector starting with `.ck-editor__editable` never
matches the editable root; it can still match a nested editable such as an image
caption, which carries the class too (rte_ckeditor_image [f476cc45](https://github.com/lufox-digital/t3x-rte_ckeditor_image/commit/f476cc4540762030f16441cad0385819bbd0beff); [3c87890f](https://github.com/lufox-digital/t3x-rte_ckeditor_image/commit/3c87890faaa9ce9d9cdf63e8d9fc38d33cbf44e9) found the old
rules had been dead code all along).

- Write selectors relative to the content: `figure.image`, not
  `.ck-editor__editable figure.image`.
- Prove that a rule applies: in the running editor, read `getComputedStyle()` of
  the target element. A rule that never matches looks like a rule with no effect.

## PHP Registration

### Preset Registration

```php
<?php
// ext_localconf.php

defined('TYPO3') or die();

// Register RTE presets
$GLOBALS['TYPO3_CONF_VARS']['RTE']['Presets']['my_extension_default'] =
    'EXT:my_extension/Configuration/RTE/Default.yaml';
$GLOBALS['TYPO3_CONF_VARS']['RTE']['Presets']['my_extension_minimal'] =
    'EXT:my_extension/Configuration/RTE/Minimal.yaml';
$GLOBALS['TYPO3_CONF_VARS']['RTE']['Presets']['my_extension_full'] =
    'EXT:my_extension/Configuration/RTE/Full.yaml';
```

### Custom Plugin Registration

```php
<?php
// ext_localconf.php

// Register CKEditor 5 plugin with stylesheets
$GLOBALS['TYPO3_CONF_VARS']['RTE']['CKEditor5']['plugins']['my-plugin'] = [
    'entryPoint' => 'EXT:my_extension/Resources/Public/JavaScript/Ckeditor/my-plugin-bundle.js',
    'stylesheets' => [
        'EXT:my_extension/Resources/Public/Css/Ckeditor/my-plugin.css',
    ],
];

// Alternative: Register via PageTsConfig for specific pages
\TYPO3\CMS\Core\Utility\ExtensionManagementUtility::addPageTSConfig('
    RTE.default.preset = my_extension_default
');
```

## TCA Configuration

### RTE in TCA

```php
<?php
// Configuration/TCA/Overrides/tt_content.php

$GLOBALS['TCA']['tt_content']['columns']['bodytext']['config'] = [
    'type' => 'text',
    'enableRichtext' => true,
    'richtextConfiguration' => 'my_extension_default',
];

// Conditional RTE configuration
$GLOBALS['TCA']['tt_content']['types']['textmedia']['columnsOverrides'] = [
    'bodytext' => [
        'config' => [
            'enableRichtext' => true,
            'richtextConfiguration' => 'my_extension_full',
        ],
    ],
];
```

### Custom Content Elements

```php
<?php
// Configuration/TCA/tx_myextension_content.php

return [
    'ctrl' => [
        'title' => 'LLL:EXT:my_extension/Resources/Private/Language/locallang_db.xlf:tx_myextension_content',
        'label' => 'title',
        // ... other ctrl settings
    ],
    'columns' => [
        'content' => [
            'label' => 'Content',
            'config' => [
                'type' => 'text',
                'enableRichtext' => true,
                'richtextConfiguration' => 'my_extension_default',
                'rows' => 15,
            ],
        ],
    ],
];
```

## JavaScript Module System

### ES Module Structure

```javascript
// Resources/Public/JavaScript/Ckeditor/Plugins/MyPlugin.js
import { Plugin } from '@ckeditor/ckeditor5-core';
import { ButtonView } from '@ckeditor/ckeditor5-ui';
import { getBackendLabel } from './backend-label.js';

export default class MyPlugin extends Plugin {
    static get pluginName() {
        return 'MyPlugin';
    }

    init() {
        const editor = this.editor;

        // Add toolbar button
        editor.ui.componentFactory.add('myPluginButton', locale => {
            const buttonView = new ButtonView(locale);

            buttonView.set({
                // XLIFF label with English fallback (plugin-development.md, "User-Visible Labels")
                label: getBackendLabel('my_extension.myPlugin', 'My Plugin'),
                tooltip: true,
                withText: true
            });

            buttonView.on('execute', () => {
                // Plugin action
                console.log('My plugin executed');
            });

            return buttonView;
        });
    }
}
```

### Bundle Entry Point

```javascript
// Resources/Public/JavaScript/Ckeditor/my-plugin-bundle.js
import MyPlugin from './Plugins/MyPlugin.js';

// Export for TYPO3 to register
export default {
    MyPlugin
};

// Or export individual plugins
export { MyPlugin };
```

### Import Map Configuration

```yaml
# Configuration/RTE/MyPreset.yaml
editor:
  config:
    importModules:
      # TYPO3 core modules use @ prefix
      - '@typo3/rte-ckeditor/plugin/typo3-link.js'

      # Custom modules use vendor prefix
      - '@vendor/my_extension/ckeditor/my-plugin-bundle.js'
```

## Processing Pipeline

### Understanding RTE Processing

```
User Input (Browser)
        ↓
   CKEditor 5 Model
        ↓
   CKEditor 5 View (HTML)
        ↓
   TYPO3 Processing (HTMLParser)
        ↓
   Database Storage
        ↓
   TYPO3 Processing (Frontend)
        ↓
   Frontend Output
```

### Custom Processing

```yaml
# Advanced processing configuration
processing:
  mode: default

  # Allow specific data attributes
  allowAttributes:
    - { attribute: 'data-*', elements: '*' }

  HTMLparser_rte:
    # Settings applied when loading into RTE
    stripEmptyTags: 1

  # Last pass before the content is stored: strip table sizes pasted from Word
  exitHTMLparser_db:
    keepNonMatchedTags: 1   # keep every tag not listed under tags
    tags:
      table:
        fixAttrib:
          style: { unset: 1 }
          width: { unset: 1 }
          height: { unset: 1 }
      td:
        fixAttrib:
          style: { unset: 1 }
          width: { unset: 1 }
      th:
        fixAttrib:
          style: { unset: 1 }
          width: { unset: 1 }
```

Which parser sees which tag (verified on TYPO3 v14 with the core `Processing.yaml`):

- `HTMLparser_db` runs inside `TS_transform_db` on the content *between* block
  elements only. `<table>`, `<ul>`, `<blockquote>` and other block elements pass
  through untouched, so `HTMLparser_db.tags.table.fixAttrib` never fires.
- `exitHTMLparser_db` runs on the whole document. Use it for attribute cleanup
  that has to reach block elements.
- `keepNonMatchedTags: 0` removes every tag that is not listed under `tags`.
  Without a `tags` list it turns `<p>Hi <strong>x</strong></p>` into `Hi x`,
  i.e. it strips all markup on save. Use `keepNonMatchedTags: 1` unless you list
  every allowed tag.
- No extra switch is needed: the YAML-to-TypoScript conversion in `Richtext`
  sets `exitHTMLparser_db = 1` for every array key it converts.

In the editor, `htmlSupport.disallow` keeps pasted styles out of the model; the
`exitHTMLparser_db` rule is the safety net for content saved through source
editing or imports.

### PHP Processing Hook

```php
<?php
// Classes/EventListener/RteProcessingListener.php

namespace Vendor\MyExtension\EventListener;

use TYPO3\CMS\Core\Html\Event\BrokenLinkAnalysisEvent;

final class RteProcessingListener
{
    public function __invoke(BrokenLinkAnalysisEvent $event): void
    {
        // Custom link processing
        $content = $event->getContent();

        // Modify content
        $modifiedContent = $this->processContent($content);

        $event->setContent($modifiedContent);
    }

    private function processContent(string $content): string
    {
        // Custom processing logic
        return $content;
    }
}
```

### TypoScript parseFunc externalBlocks

**Critical:** `externalBlocks` requires a TWO-part configuration:

1. `externalBlocks = tag1, tag2` — comma-separated list of tag names to split on
2. `externalBlocks.tag1 { ... }` — per-tag processing configuration

Sub-properties for tags NOT in the list are **silently ignored** (common source of dead code).

TYPO3 core default list: `article, aside, blockquote, div, dd, dl, footer, header, nav, ol, section, table, ul, pre, figure, figcaption`

**`a` tags must NOT be in externalBlocks** — `externalBlocks` splits content by regex, so extracting `<a>` from inside `<p>` produces invalid HTML fragments. Use `tags.a` instead, which leverages depth-first processing: inner `tags.img` fires before outer `tags.a`, so the image is already processed when the link handler runs.

### PHP DOMDocument::loadHTML() and UTF-8

`DOMDocument::loadHTML()` defaults to **ISO-8859-1**, silently corrupting multi-byte UTF-8 characters (German umlauts ä/ö/ü/ß, French accents, etc.).

```php
// WRONG — corrupts UTF-8
$dom->loadHTML('<div>' . $html . '</div>');

// CORRECT — preserves UTF-8
$dom->loadHTML(
    '<?xml encoding="UTF-8"><div>' . $html . '</div>',
    LIBXML_NONET | LIBXML_HTML_NOIMPLIED | LIBXML_HTML_NODEFDTD,
);
```

This affects any CKEditor image extension parsing RTE HTML content (figcaptions, alt text, link titles). PHP 8.4+ offers `Dom\HTMLDocument::createFromString()` as a modern alternative.

## Link Browser Integration

### TypoLink Format

**Critical:** TYPO3's TypoLink format has a specific parameter order:

```
url target class "title" additionalParams
```

Example: `t3://page?uid=1 _blank link-class "Link Title" &L=1&type=123`

| Position | Parameter | Description |
|----------|-----------|-------------|
| 1 | URL | Link target (t3://page, https://, file:...) |
| 2 | Target | Window target (`_blank`, `_self`, `_top`, `_parent`) |
| 3 | Class | CSS class for the link element |
| 4 | Title | Link title (must be quoted if contains spaces) |
| 5 | Params | Additional URL parameters (&L=1&type=123) |

### TYPO3 Link Handler

```yaml
# Configuration/RTE/Default.yaml
editor:
  config:
    typo3link:
      routeType: page
      additionalAttributes:
        - 'data-link-type'

    # Configure which link types are available
    typo3LinkConfig:
      allowedTypes:
        - page
        - file
        - folder
        - url
        - email
        - telephone
```

### FormEngine Link Browser (Not RTE-Specific)

When building link browser URLs for custom image dialogs, use FormEngine-style parameters
instead of RTE-specific adapters:

```php
// Generate link browser URL for image linking
$linkBrowserUrl = $this->uriBuilder->buildUriFromRoute(
    'wizard_link',
    [
        'P' => [
            'table'                 => 'tt_content',
            'uid'                   => 0, // No specific record; page context via pid
            'pid'                   => $pid,
            'field'                 => 'bodytext',
            'formName'              => 'typo3image_linkform',
            'itemName'              => 'typo3image_link',
            'currentValue'          => $currentValue,
            'currentSelectedValues' => $currentValue,
            'params'                => [
                'blindLinkOptions' => '',
                'blindLinkFields'  => '',
            ],
        ],
    ],
);
```

### URL Parameter Handling

When appending additional parameters to URLs, handle query strings and fragments correctly:

```php
/**
 * Append params to URL, handling existing query strings and fragments.
 *
 * @param string $url    Base URL (may have query string and/or fragment)
 * @param string $params Additional parameters (&L=1 or ?L=1 or L=1)
 */
public function getUrlWithParams(string $url, ?string $params): string
{
    if ($params === null || $params === '') {
        return $url;
    }

    $fragment = '';

    // Extract fragment if present (params go before fragment)
    $fragmentPos = strpos($url, '#');
    if ($fragmentPos !== false) {
        $fragment = substr($url, $fragmentPos);
        $url      = substr($url, 0, $fragmentPos);
    }

    // Normalize params based on existing query string
    if (str_contains($url, '?')) {
        // URL has query - ensure params start with &
        if (str_starts_with($params, '?')) {
            $params = '&' . substr($params, 1);
        } elseif (!str_starts_with($params, '&')) {
            $params = '&' . $params;
        }
    } else {
        // URL has no query - ensure params start with ?
        if (str_starts_with($params, '&')) {
            $params = '?' . substr($params, 1);
        } elseif (!str_starts_with($params, '?')) {
            $params = '?' . $params;
        }
    }

    return $url . $params . $fragment;
}
```

### Custom Link Handler

```php
<?php
// Classes/LinkHandler/MyLinkHandler.php

namespace Vendor\MyExtension\LinkHandler;

use TYPO3\CMS\Recordlist\LinkHandler\AbstractLinkHandler;

final class MyLinkHandler extends AbstractLinkHandler
{
    protected $linkAttributes = ['data-my-attr'];

    public function canHandleLink(array $linkParts): bool
    {
        return isset($linkParts['type']) && $linkParts['type'] === 'mylink';
    }

    public function formatCurrentUrl(): string
    {
        return 'My Link: ' . $this->linkParts['url'];
    }

    public function render(ServerRequestInterface $request): string
    {
        // Render link browser tab content
        return '<div>Custom link selection interface</div>';
    }
}
```

## Image Integration

### Image Plugin Configuration

```yaml
# Configuration/RTE/Default.yaml
editor:
  config:
    # TYPO3 image integration
    typo3image:
      routeType: image

    image:
      # Image toolbar
      toolbar:
        - imageTextAlternative
        - toggleImageCaption
        - '|'
        - imageStyle:block
        - imageStyle:side
        - '|'
        - linkImage

      # Image styles
      styles:
        options:
          - { name: 'block', title: 'Centered', icon: 'objectCenter', modelElements: ['imageBlock'] }
          - { name: 'side', title: 'Side', icon: 'objectRight', modelElements: ['imageBlock'], className: 'image-style-side' }

      # Resize options
      resizeOptions:
        - { name: 'imageResize:original', value: null, label: 'Original' }
        - { name: 'imageResize:50', value: '50', label: '50%' }
        - { name: 'imageResize:75', value: '75', label: '75%' }
```

### Image Style Variants

Offer each image style in every toolbar that shows its siblings, and style it
for every element it can be applied to. A balloon toolbar listed left, center and
right but not inline (rte_ckeditor_image [f05c9278](https://github.com/lufox-digital/t3x-rte_ckeditor_image/commit/f05c9278ef73b9b400c6cc92065704624625d761)), and
`figure.image-inline` had no CSS rule ([9840c21a](https://github.com/lufox-digital/t3x-rte_ckeditor_image/commit/9840c21a5837f9481f1238b7db0154a034929140)). Write these rules
against the output classes (`figure.image-inline`, `img.image-inline`), never
against `.ck-widget` (see ckeditor5-architecture.md, "Widget Layout Belongs to
CKEditor"). If your editing view puts the style class on the widget element
itself (CKEditor's native image does), that rule applies to the class: in
contentsCss set what CKEditor's `imagestyle.css` sets on style classes
(`float`, `clear`, `margin`, `max-width`), and put `display` and
`vertical-align` in the frontend CSS only. The native inline image is
`inline-flex` in the editor, so the same properties on its inner `img` have no
effect. rte_ckeditor_image could set them on `figure.image-inline` because that
class never reaches its editing view.

## PageTSConfig Integration

### Per-Page Configuration

```typoscript
# Page TSConfig
RTE {
    default {
        preset = my_extension_default
    }

    # Table-specific configuration
    config.tx_news_domain_model_news {
        bodytext {
            preset = my_extension_minimal
        }
    }

    # Field-specific configuration
    config.tt_content.bodytext {
        types {
            text {
                preset = my_extension_default
            }
            textmedia {
                preset = my_extension_full
            }
        }
    }
}
```

## Debugging

### Enable Debug Mode

```php
<?php
// In AdditionalConfiguration.php
$GLOBALS['TYPO3_CONF_VARS']['BE']['debug'] = true;

// Check RTE configuration
// Access: /typo3/module/tools/configuration
// Look under: $GLOBALS['TYPO3_CONF_VARS']['RTE']
```

### Inspecting the Effective Configuration

Imports, list merging and the `CKEditor5Migrator` change the preset before it
reaches the browser. To see what the editor really gets, run a small CLI script
inside the project (e.g. in the PHP container) after bootstrapping TYPO3. The
database must be reachable, because the preset is resolved via Page TSconfig:

```php
<?php
// var/rte-debug.php - delete after use
use TYPO3\CMS\Core\Core\Bootstrap;
use TYPO3\CMS\Core\Core\SystemEnvironmentBuilder;
use Psr\EventDispatcher\EventDispatcherInterface;
use Psr\Log\NullLogger;
use TYPO3\CMS\Core\Cache\CacheManager;
use TYPO3\CMS\Core\Configuration\Loader\YamlFileLoader;
use TYPO3\CMS\Core\Configuration\Richtext;
use TYPO3\CMS\Core\TypoScript\TypoScriptService;
use TYPO3\CMS\RteCKEditor\Configuration\CKEditor5Migrator;

$classLoader = require __DIR__ . '/../vendor/autoload.php';
SystemEnvironmentBuilder::run(0, SystemEnvironmentBuilder::REQUESTTYPE_CLI);
$container = Bootstrap::init($classLoader);

// Richtext is a private service, so build it by hand. It resolves imports
// and converts the YAML preset as the FormEngine does.
$richtext = new Richtext(
    $container->get(EventDispatcherInterface::class),
    $container->get(CacheManager::class)->getCache('runtime'),
    new YamlFileLoader(new NullLogger()),
    new TypoScriptService(),
);
$conf = $richtext->getConfiguration('tt_content', 'bodytext', 1, 'text', [
    'richtextConfiguration' => 'my_preset',
]);

// Applies the same migrations as the backend before rendering the editor
$conf = (new CKEditor5Migrator($conf))->get();
print_r($conf['editor']['config']['toolbar']['items']);
print_r($conf['editor']['config']['alignment'] ?? null);
```

To test processing rules, pass the converted `proc.` configuration to
`RteHtmlParser::transformTextForPersistence($html, $procConfig)` and compare the
stored HTML with your input.

### JavaScript Debugging

```javascript
// In browser console
// Access CKEditor instance
const editors = CKEDITOR.instances;
console.log(editors);

// Or find by element
const editor = CKEDITOR.instances['bodytext'];
console.log(editor.config);
console.log(editor.plugins.getAll());
```

## Best Practices

### Performance

1. **Minimal Presets**: Create minimal presets for simple text fields
2. **Lazy Loading**: Use importModules only when needed
3. **Bundle Optimization**: Bundle related plugins together

### Maintainability

1. **Preset Inheritance**: Create base presets and extend them
2. **Consistent Naming**: Use clear naming for presets and plugins
3. **Documentation**: Document custom plugins and configurations

### Security

1. **Strict Processing**: Configure processing rules carefully
2. **Attribute Whitelist**: Only allow necessary attributes
3. **Content Sanitization**: Always sanitize on output

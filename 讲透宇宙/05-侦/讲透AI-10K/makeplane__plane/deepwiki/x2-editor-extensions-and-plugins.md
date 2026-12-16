<!-- source: DeepWiki mcp.deepwiki.com · repo makeplane/plane · extra page Editor Extensions and Plugins · fetched 2026-11-19 -->

# Editor Extensions and Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/editor/src/styles/drag-drop.css](packages/editor/src/styles/drag-drop.css)
- [packages/editor/src/styles/editor.css](packages/editor/src/styles/editor.css)
- [packages/editor/src/styles/table.css](packages/editor/src/styles/table.css)
- [packages/editor/src/styles/variables.css](packages/editor/src/styles/variables.css)

</details>



This page documents the Tiptap extensions, custom plugins, menus, drag-and-drop mechanisms, and CSS styling infrastructure that power the rich text editing experience within the `@plane/editor` package. For details on the underlying editor hooks and type definitions, see [Editor Core and Types](#3.4.1). For real-time synchronization, see [Real-time Collaboration](#3.5).

## Extension Architecture

The editor is built on Tiptap, which extends ProseMirror with a modular extension system. Each extension adds specific functionality to the editor, such as text formatting, lists, tables, or custom behaviors. Extensions are composed together to create different editor variants (Lite, Rich Text, Document, Collaborative).

The following diagram maps the logical extension taxonomy to code entities defined within the package workspace:

```mermaid
graph TB
    subgraph "Code Entity Space"
        EXT_WITHOUT_PROPS["CoreEditorExtensionsWithoutProps<br/>packages/editor/src/core/extensions/core-without-props.ts"]
        STARTER_KIT["CustomStarterKitExtension<br/>starter-kit.ts"]
        EMOJI_EXT["EmojiExtension<br/>emoji/extension.ts"]
        QUOTE_EXT["CustomQuoteExtension<br/>quote.ts"]
        LINK_EXT["CustomLinkExtension<br/>custom-link.ts"]
        CODE_BLOCK["CustomCodeBlockExtension<br/>code/without-props.ts"]
        MENTION_EXT["CustomMentionExtension<br/>mentions/extension-config.ts"]
        COLOR_EXT["CustomColorExtension<br/>custom-color.ts"]
        CALLOUT_EXT["CustomCalloutExtension<br/>callout/extension-config.ts"]
    end
    
    EXT_WITHOUT_PROPS --> STARTER_KIT
    EXT_WITHOUT_PROPS --> EmoExt["EmojiExtension"]
    EXT_WITHOUT_PROPS --> QUOTE_EXT
    EXT_WITHOUT_PROPS --> LINK_EXT
    EXT_WITHOUT_PROPS --> CODE_BLOCK
    EXT_WITHOUT_PROPS --> MENTION_EXT
    EXT_WITHOUT_PROPS --> COLOR_EXT
    EXT_WITHOUT_PROPS --> CALLOUT_EXT
```

Sources: [packages/editor/src/core/extensions/core-without-props.ts:30-64](), [packages/editor/src/core/extensions/index.ts:1-30]()

## Core Extensions

The primary extension factory is `CoreEditorExtensions` in the extension entry points, which accepts runtime props (file handler, mention handler, provider, etc.) and returns the full extension array used by all editor variants via the `useEditor` hook.

A static variant, `CoreEditorExtensionsWithoutProps`, exists in [packages/editor/src/core/extensions/core-without-props.ts]() for contexts where a full editor instance is not initialized (e.g., server-side content parsing or lite previews).

### Extension Configuration Table

| Extension | Source | Type | Purpose |
|-----------|--------|------|---------|
| `CustomStarterKitExtension` | `starter-kit.ts` | Meta | Bundles document, paragraph, text, bold, italic, strike, code, history [packages/editor/src/core/extensions/core-without-props.ts:31-33]() |
| `EmojiExtension` | `emoji/extension.ts` | Node | Emoji picker with `:` autocomplete trigger [packages/editor/src/core/extensions/core-without-props.ts:34-34]() |
| `CustomQuoteExtension` | `quote.ts` | Node | Block quotes with custom border styling [packages/editor/src/core/extensions/core-without-props.ts:35-35]() |
| `CustomHorizontalRule` | `horizontal-rule.ts` | Node | Horizontal dividers (`---`) [packages/editor/src/core/extensions/core-without-props.ts:36-36]() |
| `CustomLinkExtension` | `custom-link.ts` | Mark | Hyperlinks with click-to-edit and URL validation [packages/editor/src/core/extensions/core-without-props.ts:37-37]() |
| `Underline` | `@tiptap/extension-underline` | Mark | Underline formatting [packages/editor/src/core/extensions/core-without-props.ts:40-40]() |
| `TextStyle` | `@tiptap/extension-text-style` | Mark | Inline styling wrapper (required for color) [packages/editor/src/core/extensions/core-without-props.ts:41-41]() |
| `TaskList` / `TaskItem` | `@tiptap/extension-task-*` | Node | To-do lists with nested checkbox items [packages/editor/src/core/extensions/core-without-props.ts:42-52]() |
| `CustomCodeBlockExtension` | `code/without-props.ts` | Node | Code blocks with syntax highlighting [packages/editor/src/core/extensions/core-without-props.ts:54-54]() |
| `CustomCodeInlineExtension` | `code-inline.ts` | Mark | Inline code spans [packages/editor/src/core/extensions/core-without-props.ts:53-53]() |
| `Table` / `TableHeader` / `TableCell` / `TableRow` | `table/index.ts` | Node | Tables with cell selection and drag handles [packages/editor/src/core/extensions/core-without-props.ts:55-58]() |
| `CustomMentionExtension` | `mentions/extension-config.ts` | Node | `@user` autocomplete with custom render [packages/editor/src/core/extensions/core-without-props.ts:59-59]() |
| `CustomColorExtension` | `custom-color.ts` | Mark | Text and background color marks (8 colors) [packages/editor/src/core/extensions/core-without-props.ts:62-62]() |
| `CustomTextAlignExtension` | `text-align.ts` | Extension | Left, center, right text alignment [packages/editor/src/core/extensions/core-without-props.ts:60-60]() |
| `CustomCalloutExtension` | `callout/extension-config.ts` | Node | Highlighted callout blocks [packages/editor/src/core/extensions/core-without-props.ts:61-61]() |
| `WorkItemEmbedExtensionConfig` | `work-item-embed/extension-config.ts` | Node | Embeds Plane work items (issues) inline [packages/editor/src/core/extensions/core-without-props.ts:66-66]() |

Sources: [packages/editor/src/core/extensions/core-without-props.ts:1-67]()

## Editor Commands

Commands are the primary interface for interacting with extensions. Each extension exposes commands that can be invoked programmatically or via keyboard shortcuts.

### Command Architecture

This diagram demonstrates how UI triggers route into underlying command execution chains:

```mermaid
graph LR
    subgraph "Code Entity Space"
        HELPER["editorCommands<br/>packages/editor/src/core/helpers/editor-commands.ts"]
        CHAIN["editor.chain()"]
        FOCUS["focus()"]
        RUN["run()"]
    end
    
    USER["User Action / Menu Click"] --> HELPER
    HELPER --> CHAIN
    CHAIN --> FOCUS
    FOCUS --> RUN
```

Sources: [packages/editor/src/core/helpers/editor-commands.ts:1-195]()

## DragHandlePlugin and Drag-Drop Styling

The `DragHandlePlugin` enables drag-and-drop reordering of content blocks. It renders a drag handle button in the side menu that appears when hovering over content blocks.

### Draggable Element Selection

The plugin uses a general selector to identify draggable elements [packages/editor/src/core/plugins/drag-handle.ts:19-33]():

```typescript
const generalSelectors = [
  "li",
  "p.editor-paragraph-block:not(:first-child)",
  ".code-block",
  "blockquote",
  "h1.editor-heading-block, h2.editor-heading-block, ...",
  "[data-type=horizontalRule]",
  "table:not(.table-drag-preview)",
  ".issue-embed",
  ".image-component",
  ".image-upload-component",
  ".editor-callout-component",
  ".editor-embed-component",
  ".editor-drawio-component",
].join(", ");
```

Styling for drag states, side menus, and drag handles is handled via [packages/editor/src/styles/drag-drop.css]() and [packages/editor/src/styles/editor.css](). Selected nodes display a custom background highlight overlay (`--background-color-accent-primary`) and grab cursors unless explicitly disabled [packages/editor/src/styles/drag-drop.css:38-72]().

Sources: [packages/editor/src/core/plugins/drag-handle.ts:1-203](), [packages/editor/src/styles/drag-drop.css:1-117]()

## Suggestion Systems (Emoji & Mentions)

Plane uses Tiptap's `Suggestion` utility for both emojis and mentions, providing dropdown menus that respond to character triggers.

### Emoji Suggestion Architecture

The `EmojiExtension` uses a trigger (`:`) to show the `EmojisListDropdown`.

- **Default Emojis**: Shows `+1`, `-1`, `smile`, `orange_heart`, `eyes` when query is empty [packages/editor/src/core/extensions/emoji/suggestion.ts:21-34]().
- **Filtering**: Matches query against `shortcodes` and `tags` [packages/editor/src/core/extensions/emoji/suggestion.ts:35-43]().
- **Positioning**: Uses `updateFloatingUIFloaterPosition` to align the dropdown with the cursor [packages/editor/src/core/extensions/emoji/suggestion.ts:79-89]().

Sources: [packages/editor/src/core/extensions/emoji/suggestion.ts:1-111](), [packages/editor/src/core/extensions/emoji/components/emojis-list.tsx:1-183]()

### Mentions Suggestion Architecture

Mentions use the `@` trigger and support sectioned results (e.g., Users, Issues).

- **Debounced Search**: Uses a 300ms debounce for the `searchCallback` to avoid excessive API calls [packages/editor/src/core/extensions/mentions/mentions-list-dropdown.tsx:86-100]().
- **Keyboard Navigation**: Implements `onKeyDown` to handle `ArrowUp`, `ArrowDown`, and `Enter` via `getNextValidIndex` [packages/editor/src/core/extensions/mentions/mentions-list-dropdown.tsx:56-75]().
- **Backdrop**: Uses `FloatingOverlay` to lock scroll while the dropdown is active [packages/editor/src/core/extensions/mentions/mentions-list-dropdown.tsx:141-146]().

Sources: [packages/editor/src/core/extensions/mentions/mentions-list-dropdown.tsx:1-211]()

## Slash Commands

The `SlashCommands` extension provides a menu triggered by `/` to insert blocks or execute formatting commands.

- **Exclusion**: The menu is disabled inside `codeBlock` nodes [packages/editor/src/core/extensions/slash-commands/root.tsx:48-50]().
- **Filtering**: Items are filtered based on `disabledExtensions` and `flaggedExtensions` [packages/editor/src/core/extensions/slash-commands/root.tsx:126-136]().
- **Rendering**: Uses `ReactRenderer` to mount the `SlashCommandsMenu` component [packages/editor/src/core/extensions/slash-commands/root.tsx:77-84]().

Sources: [packages/editor/src/core/extensions/slash-commands/root.tsx:1-137]()

## Styling System

The editor styling architecture is organized across dedicated stylesheets under `packages/editor/src/styles/`:
- [packages/editor/src/styles/variables.css](): Defines theme variables, typography scales, font styles, and block spacing rules.
- [packages/editor/src/styles/editor.css](): Core ProseMirror layout, blockquotes, code blocks, task lists, and image hover states.
- [packages/editor/src/styles/table.css](): Comprehensive table wrapper layout, cell selection highlights, column resizers, and insert buttons.
- [packages/editor/src/styles/drag-drop.css](): Side menu, drag handle positioning, and node selection visual overlays.

### Font Size Configurations

Three font size presets are available via class names on `.editor-container` [packages/editor/src/styles/variables.css:45-112]():

| Class | Headings (h1-h6) | Regular Text | Code | Line Height (Regular) |
|-------|------------------|--------------|------|-----------------------|
| `.large-font` | 1.75rem - 1rem | 1rem | 0.85rem | 1.5rem |
| `.small-font` | 1.4rem - 0.8rem | 0.8rem | 0.8rem | 1.2rem |
| `.mobile-font` | 1.75rem - 1rem | 0.95rem | 0.85rem | 1.5rem |

Sources: [packages/editor/src/styles/variables.css:1-112](), [packages/editor/src/styles/editor.css:1-252](), [packages/editor/src/styles/table.css:1-215](), [packages/editor/src/styles/drag-drop.css:1-117]()

## Content Validation

To ensure security and data integrity, Plane validates content on the backend using `content_validator.py`.

- **HTML Sanitization**: Uses `nh3` to sanitize HTML content against a whitelist of `ALLOWED_TAGS` and `ATTRIBUTES` [apps/api/plane/utils/content_validator.py:71-157]().
- **Binary Validation**: Validates base64 data to prevent malicious patterns like `<script` or `javascript:` in binary streams [apps/api/plane/utils/content_validator.py:19-26]().
- **Size Limits**: Enforces a 10MB limit on both HTML content and binary data [apps/api/plane/utils/content_validator.py:16](), [apps/api/plane/utils/content_validator.py:53]().

Sources: [apps/api/plane/utils/content_validator.py:1-235]()

---


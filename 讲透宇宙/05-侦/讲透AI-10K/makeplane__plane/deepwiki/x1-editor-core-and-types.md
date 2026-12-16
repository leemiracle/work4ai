<!-- source: DeepWiki mcp.deepwiki.com · repo makeplane/plane · extra page Editor Core and Types · fetched 2026-11-19 -->

# Editor Core and Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/editor/src/hooks/__tests__/use-yjs-setup.test.ts](packages/editor/src/hooks/__tests__/use-yjs-setup.test.ts)
- [packages/editor/src/hooks/use-yjs-setup.ts](packages/editor/src/hooks/use-yjs-setup.ts)
- [packages/editor/src/index.ts](packages/editor/src/index.ts)

</details>



This page documents the foundational TypeScript types, core React hooks, and base component primitives that make up `@plane/editor`. It covers `IEditorProps`, `EditorRefApi`, `TEditorCommands`, the `useEditor`, `useCollaborativeEditor`, `useTitleEditor`, and `useYjsSetup` hooks, the base rendering component stack, and the CSS variable system.

For the extension and plugin layer built on top of this core, see [Editor Extensions and Plugins](#3.4.2). For real-time collaboration infrastructure (`HocuspocusProvider`, Yjs), see [Real-time Collaboration](#3.5). For the overall editor architecture and editor variants, see [Rich Text Editor](#3.4).

---

## Type System Overview

All shared types are defined in `packages/editor/src/core/types/editor.ts` and hook-specific types in `packages/editor/src/core/types/hook.ts`. These are re-exported from the package root at `packages/editor/src/index.ts`.

Title to Code Entity Mapping:
```mermaid
graph TD
  IEditorProps["IEditorProps"]
  IRichTextEditorProps["IRichTextEditorProps"]
  ILiteTextEditorProps["ILiteTextEditorProps"]
  ICollaborativeDocumentEditorProps["ICollaborativeDocumentEditorProps"]
  IDocumentEditorProps["IDocumentEditorProps"]
  TEditorHookProps["TEditorHookProps"]
  TCollaborativeEditorHookProps["TCollaborativeEditorHookProps"]
  CoreEditorRefApi["CoreEditorRefApi"]
  EditorRefApi["EditorRefApi"]
  EditorTitleRefApi["EditorTitleRefApi"]
  TEditorCommands["TEditorCommands"]

  IEditorProps --> IRichTextEditorProps
  IEditorProps --> ILiteTextEditorProps
  IEditorProps --> ICollaborativeDocumentEditorProps
  IEditorProps --> IDocumentEditorProps

  IEditorProps --> TEditorHookProps
  ICollaborativeDocumentEditorProps --> TCollaborativeEditorHookProps

  CoreEditorRefApi --> EditorRefApi
  EditorRefApi --> EditorTitleRefApi

  TEditorCommands --> IEditorProps
```
Sources: [packages/editor/src/core/types/editor.ts:40-232](), [packages/editor/src/core/types/hook.ts:1-69]()

---

## `TEditorCommands`

`TEditorCommands` is a string union that enumerates every command the editor can execute. It is the shared vocabulary between toolbars, bubble menus, and the `EditorRefApi`.

[packages/editor/src/core/types/editor.ts:40-69]()

| Command | Description |
|---|---|
| `text`, `h1`…`h6` | Block type switching |
| `bold`, `italic`, `underline`, `strikethrough` | Inline marks |
| `bulleted-list`, `numbered-list`, `to-do-list` | List blocks |
| `quote`, `code` | Block quote and code |
| `table`, `image`, `divider`, `link` | Rich block elements |
| `text-color`, `background-color`, `text-align` | Text styling |
| `callout`, `attachment`, `emoji`, `external-embed`, `issue-embed` | Extended blocks |

Commands that require additional parameters (e.g. a color value, a URL, an alignment direction) declare their required props in `TCommandExtraProps`, keyed by command name. The utility type `TCommandWithProps<T>` resolves the extra-props type for any given `T extends TEditorCommands`.

[packages/editor/src/core/types/editor.ts:71-96]()

Sources: [packages/editor/src/core/types/editor.ts:40-96]()

---

## `IEditorProps`

`IEditorProps` is the primary props interface consumed by all editor variants. All variant-specific props types (`IRichTextEditorProps`, `ILiteTextEditorProps`, etc.) extend or are aliased from it.

[packages/editor/src/core/types/editor.ts:155-211]()

Key fields:

| Prop | Type | Purpose |
|---|---|---|
| `id` | `string` | Stable editor identifier; also used for SWR sync |
| `initialValue` | `string` | Initial HTML or JSON content |
| `value` | `string \| null` | Live-synced external value (SWR pattern) |
| `editable` | `boolean` | Toggles between editable and read-only |
| `fileHandler` | `TFileHandler` | Upload, duplicate, delete, and asset-status callbacks |
| `mentionHandler` | `TMentionHandler` | Search callback and render component for `@mentions` |
| `disabledExtensions` | `TExtensions[]` | Extensions to exclude at runtime |
| `flaggedExtensions` | `TExtensions[]` | Extensions treated as feature-flagged |
| `forwardedRef` | `MutableRefObject<EditorRefApi \| null>` | Imperative handle ref |
| `onChange` | `(json, html, opts?) => void` | Called on every editor update |
| `getEditorMetaData` | `(html) => TCustomComponentsMetaData` | Extracts embedded entity metadata from HTML |
| `extendedEditorProps` | `IEditorPropsExtended` | Edition-specific (CE/EE) extended props |
| `displayConfig` | `TDisplayConfig` | Font size, font style, wide/narrow layout |

`ICollaborativeDocumentEditorProps` omits `initialValue`, `onEnterKeyPress`, and `value` (content is sourced from the Yjs document), and adds `realtimeConfig`, `user`, `serverHandler`, `titleRef`, and `updatePageProperties`.

Sources: [packages/editor/src/core/types/editor.ts:155-232]()

---

## `EditorRefApi` / `CoreEditorRefApi`

`EditorRefApi` is the imperative handle exposed via `React.forwardRef`. Consumers hold a `React.MutableRefObject<EditorRefApi | null>` and call methods on it from outside the editor.

`CoreEditorRefApi` defines the base methods; `EditorRefApi` extends it with `TExtendedEditorRefApi` (edition-level additions). `EditorTitleRefApi` is aliased to `EditorRefApi` and is used for the separate title editor in collaborative documents.

[packages/editor/src/core/types/editor.ts:108-152]()

**Selected methods:**

| Method | Purpose |
|---|---|
| `executeMenuItemCommand({ itemKey, ...extraProps })` | Dispatch any `TEditorCommands` command |
| `isMenuItemActive({ itemKey, ...extraProps })` | Query active state of a command |
| `getDocument()` | Returns `{ binary, html, json }` snapshot |
| `getDocumentInfo()` | Returns `{ characters, paragraphs, words }` |
| `getHeadings()` | Returns `IMarking[]` (heading list for TOC) |
| `getMarkDown()` | Serializes current content to Markdown |
| `setEditorValue(content, emitUpdate?)` | Programmatic content replace |
| `insertText(html, insertOnNextLine?)` | Insert HTML at cursor |
| `focus(position)` | Focus editor at given position |
| `blur()` | Remove focus |
| `undo()` / `redo()` | History navigation |
| `scrollSummary(marking)` | Scroll to heading by `IMarking` |
| `onHeadingChange(cb)` | Subscribe to heading list changes |
| `onStateChange(cb)` | Subscribe to transaction events |
| `onDocumentInfoChange(cb)` | Subscribe to word/paragraph/character count changes |
| `setProviderDocument(value)` | Load Yjs binary state (fallback sync) |
| `emitRealTimeUpdate(action)` | Broadcast a server-side action event |
| `listenToRealTimeUpdate()` | Subscribe to server-side action events |

Sources: [packages/editor/src/core/types/editor.ts:108-152]()

---

## Hook Types: `TEditorHookProps` and `TCollaborativeEditorHookProps`

These types decouple the public component props from the internal hook interface.

`TEditorHookProps` is a subset of `IEditorProps` plus:
- `enableHistory: boolean` — whether to register the Tiptap history extension
- `initialValue?: Content` — typed as Tiptap `Content` internally
- `provider?: HocuspocusProvider` — optional; wired in for collaborative mode

`TCollaborativeEditorHookProps` additionally picks `dragDropEnabled`, `realtimeConfig`, `serverHandler`, `user`, `titleRef`, and `updatePageProperties`.

Sources: [packages/editor/src/core/types/hook.ts:1-69]()

---

## Core Hooks

### `useEditor`

`useEditor` is the primary internal hook. It wraps Tiptap's `useEditor`, assembles `CoreEditorExtensions`, wires up external lifecycle callbacks, and exposes the imperative `EditorRefApi` via `useImperativeHandle`.

[packages/editor/src/core/hooks/use-editor.ts:25-163]()

**Initialization flow:**

```mermaid
sequenceDiagram
  participant Component as "Component"
  participant useEditor as "useEditor"
  participant useTiptapEditor as "useTiptapEditor"
  participant CoreEditorExtensions as "CoreEditorExtensions"
  participant getEditorRefHelpers as "getEditorRefHelpers"

  Component->>useEditor: "props (TEditorHookProps)"
  useEditor->>CoreEditorExtensions: "disabledExtensions, fileHandler, mentionHandler"
  CoreEditorExtensions-->>useEditor: "Extensions[]"
  useEditor->>useTiptapEditor: "extensions, content, editorProps, callbacks"
  useTiptapEditor-->>useEditor: "Editor instance"
  useEditor->>getEditorRefHelpers: "editor, getEditorMetaData, provider"
  getEditorRefHelpers-->>useEditor: "EditorRefApi impl"
  useEditor->>Component: "Editor instance or null"
```

Key behaviours inside `useEditor`:

- **SWR sync**: A `useEffect` on `[editor, value, id]` calls `editor.commands.setContent(value)` when `value` prop changes, preserving the selection position. It skips the update if an upload is in progress (`editor.storage.utility.uploadInProgress`) [packages/editor/src/core/hooks/use-editor.ts:103-124]().
- **Asset sync**: A `useEditorState` selector tracks `editor.storage.utility.assetsList`; changes trigger the `onAssetChange` callback [packages/editor/src/core/hooks/use-editor.ts:134-145]().
- **History**: `enableHistory` is forwarded to `CoreEditorExtensions` and controls whether the StarterKit history extension is registered. Collaborative editors pass `enableHistory: false` since Yjs manages history [packages/editor/src/core/hooks/use-collaborative-editor.ts:119-119]().
- **Migration detection**: The `onUpdate` handler reads `transaction.getMeta("uniqueIdOnlyChange")` to distinguish migration-only transactions and passes the flag to `onChange` [packages/editor/src/core/hooks/use-editor.ts:91-95]().

Sources: [packages/editor/src/core/hooks/use-editor.ts:1-163]()

---

### `useCollaborativeEditor`

`useCollaborativeEditor` builds on `useEditor` by composing collaboration-specific extensions and wiring up a separate title editor.

[packages/editor/src/core/hooks/use-collaborative-editor.ts:40-213]()

```mermaid
graph TD
  useCollaborativeEditor["useCollaborativeEditor"]
  useEditor["useEditor"]
  useTitleEditor["useTitleEditor"]
  useEditorNavigation["useEditorNavigation"]
  Collaboration["Collaboration Extension"]
  SideMenuExtension["SideMenuExtension"]
  HeadingListExtension["HeadingListExtension"]
  DocumentEditorAdditionalExtensions["DocumentEditorAdditionalExtensions"]

  useCollaborativeEditor --> useEditor
  useCollaborativeEditor --> useTitleEditor
  useCollaborativeEditor --> useEditorNavigation
  useEditor --> Collaboration
  useEditor --> SideMenuExtension
  useEditor --> HeadingListExtension
  useEditor --> DocumentEditorAdditionalExtensions
```

Notable details:
- The Tiptap `Collaboration` extension is configured twice: once with `field: "default"` for the body editor [packages/editor/src/core/hooks/use-collaborative-editor.ts:80-83](), once with `field: "title"` for the title editor [packages/editor/src/core/hooks/use-collaborative-editor.ts:167-170](). Both operate on `provider.document` (same Yjs `Y.Doc`).
- Extensions are memoized via `useMemo` to prevent unnecessary Tiptap re-instantiation [packages/editor/src/core/hooks/use-collaborative-editor.ts:73-108]().
- `useEditorNavigation` wires keyboard navigation between the title editor and the body editor (e.g. pressing `Enter` in the title moves focus to the body) [packages/editor/src/core/hooks/use-collaborative-editor.ts:70-70]().
- The hook returns `{ editor, titleEditor }` [packages/editor/src/core/hooks/use-collaborative-editor.ts:208-211]().

Sources: [packages/editor/src/core/hooks/use-collaborative-editor.ts:1-213]()

---

### `useTitleEditor`

`useTitleEditor` creates a minimal single-paragraph Tiptap editor for the document title, backed by the same Yjs document as the body editor but via a separate field.

[packages/editor/src/core/hooks/use-title-editor.ts:40-97]()

- Uses `TitleExtensions` (a restricted extension set) plus a `Placeholder` configured to display `"Untitled"`.
- Exposes `EditorTitleRefApi` via `useImperativeHandle`, including a `clearEditor` override that sets the skip-file-deletion meta before clearing [packages/editor/src/core/hooks/use-title-editor.ts:78-83]().
- The `onUpdate` callback calls `updatePageProperties` on every keystroke, enabling server-side title sync [packages/editor/src/core/hooks/use-title-editor.ts:63-68]().

Sources: [packages/editor/src/core/hooks/use-title-editor.ts:1-97]()

---

### `useYjsSetup`

`useYjsSetup` manages the lower-level WebSocket and IndexedDB synchronization state through `HocuspocusProvider`.

[packages/editor/src/hooks/use-yjs-setup.ts:36-182]()

- Manages connection lifecycle stages: `initial`, `connecting`, `reconnecting`, `awaiting-sync`, `synced`, and `disconnected`.
- Listens to stateless server payloads to intercept custom signals such as `force_close` (e.g., `document_too_large` or `admin_request`), terminating reconnection loops when explicit close codes apply [packages/editor/src/hooks/use-yjs-setup.ts:132-169]().

Sources: [packages/editor/src/hooks/use-yjs-setup.ts:1-382]()

---

## Component Hierarchy

All public editor components are thin React wrappers around the hooks. They share a common rendering stack.

Component Tree to Code Entity Space:
```mermaid
graph TD
  CollaborativeDocumentEditorWithRef["CollaborativeDocumentEditorWithRef"]
  DocumentEditorWithRef["DocumentEditorWithRef"]
  LiteTextEditorWithRef["LiteTextEditorWithRef"]

  CollaborationProvider["CollaborationProvider"]
  CollaborativeDocumentEditorInner["CollaborativeDocumentEditorInner"]
  PageRenderer["PageRenderer"]
  EditorContainer["EditorContainer"]
  EditorContentWrapper["EditorContentWrapper"]
  EditorContent["EditorContent"]
  EditorBubbleMenu["EditorBubbleMenu"]
  BlockMenu["BlockMenu"]

  CollaborativeDocumentEditorWithRef --> CollaborationProvider
  CollaborationProvider --> CollaborativeDocumentEditorInner
  CollaborativeDocumentEditorInner --> PageRenderer

  DocumentEditorWithRef --> PageRenderer
  PageRenderer --> EditorContainer
  EditorContainer --> EditorContentWrapper
  EditorContentWrapper --> EditorContent

  LiteTextEditorWithRef --> EditorContainer
  EditorContainer --> EditorContentWrapper

  PageRenderer --> EditorBubbleMenu
  PageRenderer --> BlockMenu
```
Sources: [packages/editor/src/core/components/editors/editor-container.tsx:1-185](), [packages/editor/src/core/components/editors/document/collaborative-editor.tsx:1-169](), [packages/editor/src/core/components/editors/document/editor.tsx:1-120](), [packages/editor/src/core/components/editors/document/page-renderer.tsx:1-122]()

---

### `EditorContainer`

[packages/editor/src/core/components/editors/editor-container.tsx:35-185]()

The outermost DOM wrapper. Responsibilities:
- Applies display config classes (font size, font style, line spacing) as CSS class names on the container `div` [packages/editor/src/core/components/editors/editor-container.tsx:171-178]().
- Handles click-outside-to-focus: clicking the container below any content inserts a trailing paragraph if the last node is not one [packages/editor/src/core/components/editors/editor-container.tsx:111-154]().
- Handles `mouseLeave` to hide the side drag menu [packages/editor/src/core/components/editors/editor-container.tsx:156-161]().
- Scrolls to a URL fragment (`#nodeId`) on mount, waiting for the provider to sync if in collaborative mode [packages/editor/src/core/components/editors/editor-container.tsx:81-109]().

Sources: [packages/editor/src/core/components/editors/editor-container.tsx:35-185]()

---

### `PageRenderer`

[packages/editor/src/core/components/editors/document/page-renderer.tsx:44-122]()

Used exclusively by the document editor variants. It renders:
1. **Title editor** (if `titleEditor` is provided): wrapped in an `EditorContainer` with class `page-title-editor` [packages/editor/src/core/components/editors/document/page-renderer.tsx:72-89]().
2. **Body editor**: `EditorContainer` → `EditorContentWrapper` [packages/editor/src/core/components/editors/document/page-renderer.tsx:90-117]().
3. **`EditorBubbleMenu`** and **`BlockMenu`**: conditionally rendered when editable and not a touch device [packages/editor/src/core/components/editors/document/page-renderer.tsx:102-116]().

Sources: [packages/editor/src/core/components/editors/document/page-renderer.tsx:44-122]()

---

### `CollaborativeDocumentEditorWithRef`

[packages/editor/src/core/components/editors/document/collaborative-editor.tsx:141-169]()

The outermost collaborative editor component. It:
1. Memoizes the `user` token as JSON for the `CollaborationProvider` [packages/editor/src/core/components/editors/document/collaborative-editor.tsx:144-144]().
2. Wraps `CollaborativeDocumentEditorInner` inside `CollaborationProvider` [packages/editor/src/core/components/editors/document/collaborative-editor.tsx:147-154]().
3. `CollaborativeDocumentEditorInner` reads the provider from context via `useCollaboration()` and calls `useCollaborativeEditor` [packages/editor/src/core/components/editors/document/collaborative-editor.tsx:60-90]().
4. Manages loading states: shows a skeleton while doc is not ready, and shows sync loader while waiting for server sync [packages/editor/src/core/components/editors/document/collaborative-editor.tsx:98-101]().

Sources: [packages/editor/src/core/components/editors/document/collaborative-editor.tsx:141-169]()

---

## `CoreEditorExtensions`

`CoreEditorExtensions` is the factory function that assembles the full Tiptap extension list for any editor instance.

[packages/editor/src/core/extensions/extensions.ts:65-156]()

It receives a subset of `IEditorProps` plus `enableHistory` and `provider`, and returns an `Extensions[]`. Key decisions made here:

- The `image` extension is only added when `"image"` is **not** in `disabledExtensions` [packages/editor/src/core/extensions/extensions.ts:143-153]().
- `UtilityExtension` receives `disabledExtensions`, `flaggedExtensions`, `fileHandler`, `getEditorMetaData`, `isEditable`, and `isTouchDevice` for runtime-aware behaviour [packages/editor/src/core/extensions/extensions.ts:124-131]().
- `UniqueID.configure({ provider })` assigns stable IDs to nodes; it uses the provider to coordinate IDs across collaborators [packages/editor/src/core/extensions/extensions.ts:138-140]().

**Extensions registered by default:**

| Extension | Purpose |
|---|---|
| `CustomStarterKitExtension` | Heading, paragraph, bold, italic, code, lists, history [packages/editor/src/core/extensions/extensions.ts:83-85]() |
| `EmojiExtension` | Emoji picker and inline emoji node [packages/editor/src/core/extensions/extensions.ts:86-86]() |
| `TaskList`, `TaskItem` | Checkbox list [packages/editor/src/core/extensions/extensions.ts:95-105]() |
| `Markdown` | Paste/copy markdown transform [packages/editor/src/core/extensions/extensions.ts:108-113]() |
| `CustomMentionExtension` | `@mention` node [packages/editor/src/core/extensions/extensions.ts:118-118]() |
| `UtilityExtension` | Asset tracking, upload state, meta commands [packages/editor/src/core/extensions/utility.ts:64-141]() |

Sources: [packages/editor/src/core/extensions/extensions.ts:65-156](), [packages/editor/src/core/extensions/utility.ts:1-141]()

---

## `BlockMenu`

The `BlockMenu` provides a floating UI for node-level operations like deletion and duplication, triggered by the drag handle.

[packages/editor/src/core/components/menus/block-menu.tsx:44-205]()

- Uses `@floating-ui/react` with a virtual reference element to position the menu relative to the drag handle [packages/editor/src/core/components/menus/block-menu.tsx:54-60]().
- **Delete**: Executes `editor.chain().deleteSelection().focus().run()` [packages/editor/src/core/components/menus/block-menu.tsx:158-158]().
- **Duplicate**: Extracts the first child of the current selection and inserts it at `selection.to` [packages/editor/src/core/components/menus/block-menu.tsx:168-202]().
- **Node Options**: Includes dynamic options from `getNodeOptions(editor)` [packages/editor/src/core/components/menus/block-menu.tsx:204-204]().

Sources: [packages/editor/src/core/components/menus/block-menu.tsx:1-205]()

---


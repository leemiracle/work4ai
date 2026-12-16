<!-- source: DeepWiki mcp.deepwiki.com · repo Zettlr/Zettlr · page 4 Markdown Editor · fetched 2026-11-12 -->

# Markdown Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/app/service-providers/config/get-config-template.ts
- source/common/modules/markdown-editor/autocomplete/snippets.ts
- source/common/modules/markdown-editor/commands/lists.ts
- source/common/modules/markdown-editor/commands/markdown.ts
- source/common/modules/markdown-editor/commands/transforms/curl-quotes.ts
- source/common/modules/markdown-editor/context-menu/transform-items.ts
- source/common/modules/markdown-editor/editor-extension-sets.ts
- source/common/modules/markdown-editor/index.ts
- source/common/modules/markdown-editor/keymaps/default.ts
- source/common/modules/markdown-editor/renderers/render-pandoc-div-span.ts
- source/common/modules/markdown-editor/util/configuration.ts
- source/common/modules/markdown-utils/plain-link-highlighter.ts
- source/common/modules/markdown-utils/snippets-syntax-extension.ts
- source/common/vue/CodeEditor.vue
- source/win-main/App.vue
- source/win-main/GlobalSearch.vue
- source/win-main/MainEditor.vue
- test/transform-selected-text/curl-quotes.spec.ts

</details>



The Zettlr Markdown Editor is built on **CodeMirror 6**, replacing the previous CodeMirror 5 implementation with a modern, modular, and high-performance editing engine. It is designed to handle complex Markdown structures, including Zettelkasten links, citations, and advanced Pandoc elements, while maintaining a clean, distraction-free writing environment.

The editor is encapsulated in the `MarkdownEditor` class [source/common/modules/markdown-editor/index.ts:184-184](), which manages the CodeMirror instance, its state, and its integration with Zettlr's service providers.

## Architecture & Integration

The editor architecture follows a "View-Module" pattern where the Vue components act as containers for the heavy-lifting TypeScript modules.

*   **`MainEditor.vue`**: The primary Vue wrapper used in the main window. It handles lifecycle events (mounting/unmounting), IPC listeners for file saves/reloads, and font size scaling [source/win-main/MainEditor.vue:1-17]().
*   **`MarkdownEditor` Class**: The core logic engine. It initializes the `EditorView`, manages configuration updates via `StateFields`, and provides an API for commands like "Copy as HTML" or "Toggle Search" [source/common/modules/markdown-editor/index.ts:184-230]().
*   **`CodeEditor.vue`**: A lightweight version of the editor used in secondary UIs (like the Assets Manager or Snippets editor) for editing CSS, YAML, or Lua [source/common/vue/CodeEditor.vue:7-22]().

### Editor Data Flow

The following diagram illustrates how the editor interacts with the rest of the application:

**Editor Integration Flow**
```mermaid
graph TD
    subgraph "Renderer Process"
        MEV["MainEditor.vue"] --> ME["MarkdownEditor Class"]
        ME --> CM["CodeMirror 6 Instance"]
        ME --> CF["configField (StateField)"]
        PS["Pinia Stores"] -.-> MEV
    end

    subgraph "Main Process"
        DP["DocumentProvider"]
        CP["CiteprocProvider"]
        FSAL["FSAL"]
    end

    MEV -- "IPC: documents-provider" --> DP
    MEV -- "IPC: fsal" --> FSAL
    ME -- "IPC: citeproc-api" --> CP
```
Sources: [source/win-main/MainEditor.vue:113-116](), [source/common/modules/markdown-editor/index.ts:184-208](), [source/common/modules/markdown-editor/util/configuration.ts:158-158]()

## Extension Sets

Zettlr organizes CodeMirror extensions into "logical units" to simplify the management of the editor's feature-rich environment. These are defined in `editor-extension-sets.ts`.

| Extension Set | Purpose | Key Components |
| :--- | :--- | :--- |
| **Core** | Essential functionality for all editors | Keymaps, History, Search, Configuration, Dark Mode [source/common/modules/markdown-editor/editor-extension-sets.ts:152-177]() |
| **Markdown** | Markdown-specific features | `markdownParser`, Syntax Highlighting, Renderers, Linters [source/common/modules/markdown-editor/editor-extension-sets.ts:205-250]() |
| **JSON/YAML/TeX** | Language-specific sets | `json()`, `yaml()`, `stex()` modes [source/common/modules/markdown-editor/editor-extension-sets.ts:261-300]() |

Sources: [source/common/modules/markdown-editor/editor-extension-sets.ts:62-62](), [source/common/modules/markdown-editor/editor-extension-sets.ts:152-177]()

## Subsystems

The editor is divided into several specialized subsystems, each documented in detail on its own child page.

### [Parser & AST](#4.1)
The editor uses a custom **Lezer-based** parser. It extends the standard Markdown parser to support Zettlr-specific syntax like `[[ZknLinks]]`, `@citations`, and Pandoc-style attributes.
*   **Key Entity**: `markdownParser` [source/common/modules/markdown-editor/parser/markdown-parser.ts]()
*   For details, see [Parser & AST](#4.1).

### [Renderers & Visual Plugins](#4.2)
Zettlr implements a "hybrid" editing experience where Markdown syntax is rendered into visual widgets (images, math, tasks) when the cursor is not adjacent.
*   **Key Entity**: `renderers` [source/common/modules/markdown-editor/renderers/index.ts]()
*   For details, see [Renderers & Visual Plugins](#4.2).

### [Autocomplete & Snippets](#4.3)
A robust autocompletion system provides suggestions for tags, citations, file links, and emojis. It also includes a custom snippet engine that supports Textmate-style tabstops.
*   **Key Entity**: `snippetsUpdateField` [source/common/modules/markdown-editor/autocomplete/snippets.ts:139-139]()
*   For details, see [Autocomplete & Snippets](#4.3).

### [Linters & Spellcheck](#4.4)
The editor integrates multiple diagnostic layers, including a native spellchecker, Markdown linting, and LanguageTool for advanced grammar checking.
*   **Key Entity**: `spellcheck`, `mdLint`, `languageTool` [source/common/modules/markdown-editor/editor-extension-sets.ts:42-56]()
*   For details, see [Linters & Spellcheck](#4.4).

### [Table Editor](#4.5)
A specialized subsystem for managing Markdown tables (Pipe and Grid). It provides a spreadsheet-like experience with keyboard navigation and alignment controls.
*   **Key Entity**: `TableEditor` [source/common/modules/markdown-editor/table-editor/]()
*   For details, see [Table Editor](#4.5).

### [Editor Commands, Keymaps & Statusbar](#4.6)
Custom commands handle everything from basic bold/italic formatting to complex list manipulation and "Magic Quotes" autocorrection.
*   **Key Entity**: `defaultKeymap` [source/common/modules/markdown-editor/keymaps/default.ts:79-79]()
*   For details, see [Editor Commands, Keymaps & Statusbar](#4.6).

## Configuration Management

The editor state is highly reactive to user settings. Configuration is managed via the `configField` StateField, which is updated through `configUpdateEffect` transactions [source/common/modules/markdown-editor/util/configuration.ts:157-158]().

**Configuration Mapping**
```mermaid
graph LR
    subgraph "Code Entity Space"
        CS["ConfigStore (Pinia)"]
        CF["configField (CM6 StateField)"]
        CE["EditorConfiguration (Interface)"]
    end

    subgraph "Natural Language Space"
        US["User Settings"]
        EP["Editor Preferences"]
    end

    US --> CS
    CS -- "dispatch(configUpdateEffect)" --> CF
    CF -- "defines" --> CE
    EP -- "maps to" --> CE
```
Sources: [source/common/modules/markdown-editor/util/configuration.ts:31-86](), [source/win-main/MainEditor.vue:86-86](), [source/common/vue/CodeEditor.vue:165-172]()

---


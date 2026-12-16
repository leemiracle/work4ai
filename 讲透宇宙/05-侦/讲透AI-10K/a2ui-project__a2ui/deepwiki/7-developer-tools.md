<!-- source: DeepWiki mcp.deepwiki.com · repo a2ui-project/a2ui · page 7 Developer Tools · fetched 2026-11-19 -->

# Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/build_catalog/README.md](tools/build_catalog/README.md)
- [tools/build_catalog/assemble_catalog.py](tools/build_catalog/assemble_catalog.py)
- [tools/build_catalog/tests/fixtures/v0_8_custom_catalog.json](tools/build_catalog/tests/fixtures/v0_8_custom_catalog.json)
- [tools/build_catalog/tests/fixtures/v0_8_standard_catalog_definition.json](tools/build_catalog/tests/fixtures/v0_8_standard_catalog_definition.json)
- [tools/build_catalog/tests/test_assemble_catalog.py](tools/build_catalog/tests/test_assemble_catalog.py)
- [tools/build_catalog/tests/test_assemble_catalog_v08.py](tools/build_catalog/tests/test_assemble_catalog_v08.py)
- [tools/composer/.gitignore](tools/composer/.gitignore)
- [tools/composer/next.config.ts](tools/composer/next.config.ts)
- [tools/composer/package.json](tools/composer/package.json)
- [tools/composer/src/app/api/copilotkit/[[...slug]]/route.ts](tools/composer/src/app/api/copilotkit/[[...slug]]/route.ts)
- [tools/composer/src/app/theater/page.tsx](tools/composer/src/app/theater/page.tsx)
- [tools/composer/src/app/widget/[id]/page.tsx](tools/composer/src/app/widget/[id]/page.tsx)
- [tools/composer/src/components/editor/data-panel.test.tsx](tools/composer/src/components/editor/data-panel.test.tsx)
- [tools/composer/src/components/editor/editor-header.test.tsx](tools/composer/src/components/editor/editor-header.test.tsx)
- [tools/composer/src/components/editor/widget-editor.test.tsx](tools/composer/src/components/editor/widget-editor.test.tsx)
- [tools/composer/src/components/editor/widget-editor.tsx](tools/composer/src/components/editor/widget-editor.tsx)
- [tools/composer/src/components/layout/app-shell.tsx](tools/composer/src/components/layout/app-shell.tsx)
- [tools/composer/src/components/layout/sidebar-nav.tsx](tools/composer/src/components/layout/sidebar-nav.tsx)
- [tools/composer/src/components/main/create-widget.tsx](tools/composer/src/components/main/create-widget.tsx)
- [tools/composer/src/components/theater/useA2UISurface.ts](tools/composer/src/components/theater/useA2UISurface.ts)
- [tools/composer/src/contexts/widgets-context.test.tsx](tools/composer/src/contexts/widgets-context.test.tsx)
- [tools/composer/src/lib/storage.test.ts](tools/composer/src/lib/storage.test.ts)

</details>



This section provides an overview of the internal tools designed to accelerate the development, debugging, and assembly of A2UI-powered applications. These tools bridge the gap between raw JSON protocol specifications and functional user interfaces.

The developer toolset is categorized into three main areas:

1.  **Visual Authoring & Debugging**: Tools for creating and inspecting A2UI messages in real-time.
2.  **Cross-Framework Simulation**: Environments for testing A2UI streaming across different web renderers (Lit, React, Angular).
3.  **Protocol Tooling**: Utilities for managing component catalogs and validating specifications.

### Toolset Architecture Overview

The diagram below illustrates how the developer tools interact with the core renderers and the A2UI specification.

**A2UI Developer Tooling Ecosystem**
```mermaid
graph TD
    subgraph "Specification_&_Logic"
        SPEC_JSON["A2UI JSON Schema"] -- "Defines" --> BASIC_CATALOG["Basic Catalog"]
        WEB_CORE["@a2ui/web_core"] -- "Implements" --> MessageProcessor["MessageProcessor"]
    end

    subgraph "Visual_Tools"
        EDITOR["@a2ui/editor"] -- "Generates" --> JSON_Payload["A2UI JSON Payload"]
        INSPECTOR["@a2ui/inspector"] -- "Analyzes" --> DataModel["DataModel"]
        COMPOSER["Composer (Next.js App)"] -- "Uses" --> useA2UISurface["useA2UISurface hook"]
    end

    subgraph "Build_Utilities"
        BUILD_CATALOG["build_catalog"] -- "Runs" --> assemble_catalog_py["assemble_catalog.py"]
    end

    assemble_catalog_py -- "Bundles" --> SPEC_JSON
    SPEC_JSON -- "Validates" --> WEB_CORE
    WEB_CORE -- "Powers" --> EDITOR
    WEB_CORE -- "Powers" --> INSPECTOR
    COMPOSER -- "Simulates" --> R_LIT["Lit (Web Components)"]
    COMPOSER -- "Simulates" --> R_REACT["React"]
    COMPOSER -- "Simulates" --> R_ANGULAR["Angular"]
```
Sources: [tools/build_catalog/README.md:7-10](), [tools/composer/package.json:23-24](), [tools/composer/src/app/theater/page.tsx:41-42]()

---

## 7.1 Editor & Inspector

The **Editor** and **Inspector** are specialized utilities built on top of the Lit renderer to assist in the creation and debugging of A2UI surfaces.

*   **@a2ui/editor**: A Lit-based interface that leverages LLMs (via Gemini) to help developers generate A2UI JSON snippets. It provides a side-by-side view of the code and the rendered output, ensuring that the generated JSON adheres to the `BasicCatalog` specification.
*   **@a2ui/inspector**: A diagnostic tool used to monitor the state of an A2UI session. It allows developers to visualize the message stream, inspect the current `DataModel`, and verify component hierarchies within a surface.

Both tools depend on `@a2ui/web_core` for protocol logic and `@a2ui/lit` for the rendering layer.

For details, see [Editor & Inspector](#7.1).

---

## 7.2 Composer (Visual UI Builder)

The **Composer** (located in `tools/composer`) is a Next.js application designed for high-level UI composition, framework-parity testing, and AI-assisted widget creation. It utilizes `@copilotkit/runtime` to provide an agentic interface for UI generation [tools/composer/package.json:25-27]().

### Key Features
| Feature | Description | Code Pointer |
| :--- | :--- | :--- |
| **Theater Mode** | A specialized environment for stepping through streaming A2UI scenarios with playback controls. | [tools/composer/src/app/theater/page.tsx:69-73]() |
| **Cross-Renderer Testing** | Visualizes A2UI messages across `Lit (Web Components)`, `React`, and `Angular` implementations. | [tools/composer/src/app/theater/page.tsx:41-42]() |
| **Widget Editor** | A Monaco-based environment for live-editing components with AI `editWidget` tool support. | [tools/composer/src/components/editor/widget-editor.tsx:129-132]() |
| **CopilotKit Integration** | Uses `CopilotRuntime` to provide Gemini-powered assistance for UI generation. | [tools/composer/src/app/api/copilotkit/[[...slug]]/route.ts:62-69]() |
| **Reactivity Hook** | Uses `useA2UISurface` to manage surface lifecycle and message accumulation. | [tools/composer/src/components/theater/useA2UISurface.ts]() |

For details, see [Composer (Visual UI Builder)](#7.2).

**Sources:**
- Project dependencies: [tools/composer/package.json:22-45]()
- Theater playback logic: [tools/composer/src/app/theater/page.tsx:85-100]()
- AI Prompting: [tools/composer/src/app/api/copilotkit/[[...slug]]/route.ts:26-27]()

---

## 7.3 build_catalog & CLI Tools

The **build_catalog** tool is a Python-based utility centered around `assemble_catalog.py`. It manages the modular nature of A2UI component definitions by bundling disparate JSON Schema files into freestanding catalogs. Additionally, the `dart/a2ui_cli` package provides command-line interface tools for catalog analysis and code generation.

### Functionality
*   **Reference Resolution**: Automatically fetches external HTTP refs and resolves local paths for `basic_catalog.json` and `common_types.json` via the `INTERCEPT_MAP` [tools/build_catalog/assemble_catalog.py:81-97]().
*   **Catalog Synthesis**: Flattens modular schema fragments into a single file, ensuring they are freestanding as required by A2UI v0.9+ [tools/build_catalog/README.md:12-14]().
*   **Version Support**: Supports assembly for v0.8, v0.9, and v1.0 specifications using versioned remote URLs defined in `BASIC_CATALOG_URLS` and `COMMON_TYPES_URLS` [tools/build_catalog/assemble_catalog.py:54-73]().

For details, see [build_catalog & CLI Tools](#7.3).

**Sources:**
- Tool features: [tools/build_catalog/README.md:16-35]()
- Assembly logic: [tools/build_catalog/assemble_catalog.py:76-114]()
- Unit tests: [tools/build_catalog/tests/test_assemble_catalog.py:28-43]()

---

## Tool-to-Code Entity Mapping

The following diagrams and tables bridge natural language tool concepts to their specific implementation entities in the codebase.

**Composer Runtime & Data Flow**
```mermaid
graph TD
    subgraph "Next.js App (tools/composer)"
        TheaterPage["tools/composer/src/app/theater/page.tsx"] -- "uses" --> useStreamingPlayer["useStreamingPlayer hook"]
        TheaterPage -- "uses" --> useA2UISurface["useA2UISurface hook"]
        WidgetEditor["tools/composer/src/components/editor/widget-editor.tsx"] -- "registers" --> editWidget_tool["editWidget (CopilotKit tool)"]
        AppShell["tools/composer/src/components/layout/app-shell.tsx"] -- "provides" --> CopilotKitProvider["CopilotKitProvider"]
    end

    subgraph "CopilotKit Backend (tools/composer/src/app/api/copilotkit)"
        CopilotKitRoute["[[...slug]]/route.ts"] -- "exports" --> GET_POST["GET/POST handlers"]
        GET_POST -- "uses" --> CopilotRuntime["CopilotRuntime"]
        CopilotRuntime -- "manages" --> agentV08["BuiltInAgent (v08)"]
        CopilotRuntime -- "manages" --> agentV09["BuiltInAgent (v09)"]
        agentV08 -- "uses" --> A2UI_V08_PROMPT["A2UI_V08_PROMPT"]
    end

    useStreamingPlayer -- "processes" --> scenarios_data["scenarios data"]
    editWidget_tool -- "calls" --> handleUpdateDataState["handleUpdateDataState function"]
    CopilotKitProvider -- "configures" --> CopilotKitRoute
```
Sources: [tools/composer/src/app/theater/page.tsx:34-35](), [tools/composer/src/app/api/copilotkit/[[...slug]]/route.ts:50-69](), [tools/composer/src/components/editor/widget-editor.tsx:129-165](), [tools/composer/src/components/layout/app-shell.tsx:19-31]()

**Catalog Assembly Logic**
```mermaid
graph TD
    subgraph "Catalog Assembler (tools/build_catalog)"
        CatalogAssembler["CatalogAssembler class"] -- "reads" --> INTERCEPT_MAP["INTERCEPT_MAP constant"]
        CatalogAssembler -- "calls" --> fetch_json["fetch_json method"]
        CatalogAssembler -- "calls" --> resolve_json_pointer["resolve_json_pointer method"]
        assemble_catalog_py["assemble_catalog.py script"] -- "instantiates" --> CatalogAssembler
    end

    fetch_json -- "checks" --> file_cache["file_cache dictionary"]
    INTERCEPT_MAP -- "targets" --> BASIC_CATALOG_URLS["BASIC_CATALOG_URLS constant"]
    INTERCEPT_MAP -- "targets" --> COMMON_TYPES_URLS["COMMON_TYPES_URLS constant"]
    BASIC_CATALOG_URLS -- "defines" --> "v0.8 URL"
    BASIC_CATALOG_URLS -- "defines" --> "v0.9 URL"
    BASIC_CATALOG_URLS -- "defines" --> "v1.0 URL"
```
Sources: [tools/build_catalog/assemble_catalog.py:76-114](), [tools/build_catalog/assemble_catalog.py:54-73](), [tools/build_catalog/assemble_catalog.py:81-97]()

### Entity Reference Table

| Tool Concept | Code Entity / Path | Primary Technology |
| :--- | :--- | :--- |
| **Catalog Assembly** | `CatalogAssembler` | [tools/build_catalog/assemble_catalog.py:76]() |
| **Streaming Simulation** | `useStreamingPlayer` | [tools/composer/src/app/theater/page.tsx:34]() |
| **Surface Reactivity** | `useA2UISurface` | [tools/composer/src/components/theater/useA2UISurface.ts]() |
| **AI Widget Tool** | `editWidget` | [tools/composer/src/components/editor/widget-editor.tsx:130]() |
| **Catalog Interception** | `INTERCEPT_MAP` | [tools/build_catalog/assemble_catalog.py:81]() |

**Sources:**
- Assembler Class: [tools/build_catalog/assemble_catalog.py:76-100]()
- Theater Hooks: [tools/composer/src/app/theater/page.tsx:34-35]()
- Composer Editor: [tools/composer/src/components/editor/widget-editor.tsx:129-135]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo imartinez/privateGPT · page 8 Workbench UI · fetched 2026-11-24 -->

# 8. Workbench UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fern/docs/assets/claude_cowork_privategpt.png](fern/docs/assets/claude_cowork_privategpt.png)
- [fern/docs/assets/ms_excel_claude_privategpt.png](fern/docs/assets/ms_excel_claude_privategpt.png)
- [fern/docs/assets/ms_word_claude_privategpt.png](fern/docs/assets/ms_word_claude_privategpt.png)
- [fern/docs/assets/n8n_privategpt.png](fern/docs/assets/n8n_privategpt.png)
- [fern/docs/assets/opencode_privategpt.png](fern/docs/assets/opencode_privategpt.png)
- [fern/docs/assets/privategpt_banner.png](fern/docs/assets/privategpt_banner.png)
- [fern/docs/assets/privategpt_workbench.png](fern/docs/assets/privategpt_workbench.png)
- [fern/docs/assets/ui.png](fern/docs/assets/ui.png)
- [fern/docs/assets/zylon_banner.png](fern/docs/assets/zylon_banner.png)
- [fern/docs/pages/index.mdx](fern/docs/pages/index.mdx)
- [ui/docs/SOURCE_OF_TRUTH.md](ui/docs/SOURCE_OF_TRUTH.md)
- [ui/favicon.ico](ui/favicon.ico)
- [ui/index.html](ui/index.html)
- [ui/references/logo-privategpt-wordmark-dark-transparent.svg](ui/references/logo-privategpt-wordmark-dark-transparent.svg)
- [ui/references/logo-privategpt-wordmark-white-transparent.svg](ui/references/logo-privategpt-wordmark-white-transparent.svg)

</details>



The built-in workbench UI serves as a single-page interface for interacting with PrivateGPT's REST endpoints, testing agentic RAG, code execution, tools, and model discovery. It is delivered directly from the backend via the `/ui` route and relies on `ui/index.html` [ui/docs/SOURCE_OF_TRUTH.md:5-7](). 

This page is a parent overview. For deep technical details on layout, state management, and endpoint contracts, refer to the child pages:
- [UI Architecture & Source of Truth](#8.1)
- [UI ↔ API Contract](#8.2)

---

## Architecture and Big Picture

The workbench operates entirely in the browser as a single-page application built directly in `ui/index.html` [ui/docs/SOURCE_OF_TRUTH.md:5-7](). It communicates with the FastAPI application layer by issuing requests to the Claude-compatible `/v1` endpoints and file handling services. All product requirements, visual styling rules, and state conventions are governed by documentation located under `ui/docs/` [ui/docs/SOURCE_OF_TRUTH.md:34-43]().

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["User Interaction"] --> B["Workbench Interface"]
    B --> C["Chat & Tool Execution"]
    C --> D["Code Sandbox & Files"]
  end

  subgraph "Code Entity Space"
    B --> E["ui/index.html"]
    C --> F["POST /v1/messages"]
    D --> G["POST /v1/files"]
    E --> H["ui/docs/SOURCE_OF_TRUTH.md"]
  end

  style E fill:#fff,stroke:#000,stroke-width:1px
  style F fill:#fff,stroke:#000,stroke-width:1px
  style G fill:#fff,stroke:#000,stroke-width:1px
  style H fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Workbench UI mapping from user interaction space to runtime files and API route entities.*

Sources: `ui/docs/SOURCE_OF_TRUTH.md:5-43()`, `ui/index.html:1-50()`

---

## 8.1 UI Architecture & Source of Truth

For detailed documentation on the DOM layout, CSS custom properties, reactive state containers, and documentation rules, see [UI Architecture & Source of Truth](#8.1).

The runtime implementation of the workbench is restricted to a single file, `ui/index.html` [ui/docs/SOURCE_OF_TRUTH.md:5-7](). State handling manages onboarding flows (`state.onboarding`), runtime appearance variables (`state.uiAppearance`), collection scoping via settings (`state.context.documents.defaultCollection`), and URL hash synchronization (`syncHash()` / `restoreFromHash()`) [ui/docs/SOURCE_OF_TRUTH.md:48-57](). Authoritative schema definitions are derived directly from the Fern-generated OpenAPI specification at `fern/openapi/openapi.json` rather than a local duplicate [ui/docs/SOURCE_OF_TRUTH.md:24-32]().

```mermaid
graph LR
  subgraph "State & Layout Space"
    U["Hash Navigation"] --> S["state.uiAppearance"]
    S --> O["state.onboarding"]
    O --> C["state.context.documents.defaultCollection"]
  end

  subgraph "Code Entity Space"
    U --> I["ui/index.html"]
    S --> I
    O --> I
    C --> T["ui/docs/SOURCE_OF_TRUTH.md"]
  end

  style I fill:#fff,stroke:#000,stroke-width:1px
  style T fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Runtime state variables mapped to `ui/index.html` and `SOURCE_OF_TRUTH.md`.*

Sources: `ui/docs/SOURCE_OF_TRUTH.md:5-57()`, `ui/index.html:135-170()`

---

## 8.2 UI ↔ API Contract

For detailed endpoint inspection, request payloads, streaming Server-Sent Events (SSE), and tool execution schemas, see [UI ↔ API Contract](#8.2).

The workbench connects directly to PrivateGPT's REST surface, interacting with model discovery, message streams, artifact collections, and code execution sandboxes. When code execution is enabled, chat histories include the `container` field to maintain session continuity, and files are uploaded via multipart form data to `POST /v1/files` [ui/docs/SOURCE_OF_TRUTH.md:61-64]().

```mermaid
graph TD
  subgraph "Operation Space"
    M["Model Selection"] --> PM["POST /v1/messages"]
    T["Tool Execution"] --> FS["POST /v1/files"]
    D["File Downloads"] --> GC["GET /v1/files/{file_id}/content"]
  end

  subgraph "API Contract Space"
    PM --> API["fern/openapi/openapi.json"]
    FS --> API
    GC --> API
  end

  style API fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 3: Workbench operations mapped to OpenAPI endpoints.*

Sources: `ui/docs/SOURCE_OF_TRUTH.md:24-32()`, `ui/docs/SOURCE_OF_TRUTH.md:61-64()`

---


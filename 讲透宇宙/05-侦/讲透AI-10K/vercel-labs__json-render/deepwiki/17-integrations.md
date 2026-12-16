<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/json-render · page 17 Integrations · fetched 2026-11-19 -->

# Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/web/app/api/docs-chat/route.ts](apps/web/app/api/docs-chat/route.ts)
- [apps/web/lib/docs-navigation.ts](apps/web/lib/docs-navigation.ts)
- [apps/web/lib/page-titles.ts](apps/web/lib/page-titles.ts)

</details>



The purpose of this page is to provide a high-level overview of how `json-render` integrates with external AI ecosystems, streaming protocols, and UI standards. Because the core engine is schema-agnostic, it can be adapted to process and render various external protocols by defining matching catalogs, registries, and streaming transforms. 

For deep technical details, implementations, and advanced usage, refer to the child pages:
- For Vercel AI SDK hooks and streaming pipelines, see [Vercel AI SDK Integration](#17.1).
- For third-party UI standards and protocols, see [Protocol Integrations](#17.2).

---

## Vercel AI SDK

The primary streaming integration for `json-render` is with the **Vercel AI SDK**. This integration enables seamless streaming of Generative UI directly from Large Language Models (LLMs) to the browser or edge runtime.

`json-render` supports two distinct generation modes when used with the AI SDK:

*   **Standalone Mode**: The AI outputs only JSONL patches (RFC 6902). The entire response is a structured UI specification with no prose. This is ideal for full-page generators and dashboard builders [apps/web/app/(main)/docs/page.mdx:94-94]().
*   **Inline Mode**: The AI responds conversationally and includes JSONL patches inline within text fences. This is designed for chatbots and copilots where UI components are embedded inside a conversational flow [apps/web/app/(main)/docs/page.mdx:94-94]().

Key utilities like `useUIStream`, `pipeJsonRender`, `useJsonRenderMessage`, and `createJsonRenderTransform` handle stream parsing, chunking, and incremental compilation on both client and server. For complete code examples and architecture, see [Vercel AI SDK Integration](#17.1).

### AI SDK Pipeline Architecture

The following diagram illustrates how natural language prompts map to code entities in the Vercel AI SDK and `json-render` pipeline.

```mermaid
graph TD
  subgraph "Natural Language Space"
    Prompt["User Intent (Natural Language)"]
    SystemPrompt["System Instructions"]
  end

  subgraph "Code Entity Space (Vercel AI SDK + json-render)"
    Catalog["catalog.prompt()"]
    StreamText["streamText() (ai)"]
    Pipe["pipeJsonRender()"]
    UIStream["useUIStream()"]
    Renderer["Renderer component"]
  end

  Prompt --> StreamText
  Catalog -- "Generates" --> SystemPrompt
  SystemPrompt --> StreamText
  StreamText -- "Raw Stream" --> Pipe
  Pipe -- "JSONL Patches" --> UIStream
  UIStream -- "Compiled Spec" --> Renderer
```
Sources: [apps/web/app/(main)/docs/page.mdx:29-42](), [apps/web/app/(main)/docs/page.mdx:75-83]()

---

## Protocol Integrations

`json-render` can serve as a unified rendering engine for several external UI protocols and standards. By mapping a protocol's data structure or event stream to a `Catalog` and `Registry`, `json-render` provides a type-safe way to render these formats across multiple targets (Web, Mobile, PDF, etc.).

*   **AG-UI (CopilotKit)**: An open protocol for connecting AI agents to user interfaces. `json-render` integrates by defining schemas for event types like `TOOL_CALL_ARGS` and `STATE_DELTA`, allowing agent-driven state updates to be rendered natively [apps/web/app/(main)/docs/ag-ui/page.mdx:16-18]().
*   **Adaptive Cards (Microsoft)**: A platform-agnostic snippet format supported by mirroring Adaptive Card elements like `TextBlock`, `Image`, and `ColumnSet` inside a catalog [apps/web/app/(main)/docs/adaptive-cards/page.mdx:113-116]().
*   **A2UI**: Uses an adjacency list model for UI components. Supported natively because `@json-render/core` is schema-agnostic and allows custom traversal of flat lists [apps/web/app/(main)/docs/a2ui/page.mdx:14-16]().
*   **OpenAPI**: Dynamically generates forms and interfaces from OpenAPI/Swagger specifications by walking `components/schemas` to enforce API contracts [apps/web/app/(main)/docs/openapi/page.mdx:97-106]().

For detailed catalog definitions and protocol translation workflows, see [Protocol Integrations](#17.2).

### Protocol Mapping Diagram

This diagram shows how external protocol definitions are bridged into the `json-render` execution environment via `SchemaBuilder` and catalog contracts.

```mermaid
graph LR
  subgraph "External Protocols"
    AdaptiveJSON["Adaptive Card JSON"]
    OpenAPISchema["OpenAPI Spec"]
    AGUIEvents["AG-UI Event Stream"]
    A2UIMessage["A2UI Message"]
  end

  subgraph "Code Entity Space"
    SB["SchemaBuilder"]
    DC["defineCatalog()"]
    DR["defineRegistry()"]
    Spec["UI Spec (RFC 6902)"]
  end

  AdaptiveJSON --> DC
  OpenAPISchema --> DC
  AGUIEvents --> Spec
  A2UIMessage --> Spec
  
  DC -- "Defines Contract" --> SB
  DR -- "Implements" --> DC
  Spec -- "Renders via" --> DR
```
Sources: [apps/web/app/(main)/docs/adaptive-cards/page.mdx:113-134](), [apps/web/app/(main)/docs/openapi/page.mdx:102-106](), [apps/web/app/(main)/docs/a2ui/page.mdx:69-88](), [apps/web/app/(main)/docs/ag-ui/page.mdx:157-225](), [apps/web/app/(main)/docs/page.mdx:29-42]()

---

## Summary Table

| Integration | Primary Package | Use Case |
| :--- | :--- | :--- |
| **Vercel AI SDK** | `@json-render/core`, `@json-render/react` | Real-time streaming of AI-generated UI in React/Next.js apps. |
| **AG-UI** | `@json-render/core` | Standardized agent-to-UI communication for Copilots. |
| **Adaptive Cards** | `@json-render/core` | Rendering Microsoft-style portable UI snippets. |
| **A2UI** | `@json-render/core` | High-performance adjacency-list based UI updates. |
| **OpenAPI** | `@json-render/core` | Auto-generating forms from backend API definitions. |

Sources: [apps/web/app/(main)/docs/page.mdx:6-8](), [apps/web/app/(main)/docs/ag-ui/page.mdx:6-7](), [apps/web/app/(main)/docs/adaptive-cards/page.mdx:4-6](), [apps/web/app/(main)/docs/a2ui/page.mdx:4-6](), [apps/web/app/(main)/docs/openapi/page.mdx:4-6]()

---


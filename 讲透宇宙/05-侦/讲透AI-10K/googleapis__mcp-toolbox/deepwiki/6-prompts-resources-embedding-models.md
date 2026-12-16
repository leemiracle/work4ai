<!-- source: DeepWiki mcp.deepwiki.com · repo googleapis/mcp-toolbox · page 6 Prompts, Resources & Embedding Models · fetched 2026-11-19 -->

# Prompts, Resources & Embedding Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/documentation/configuration/embedding-models/_index.md](docs/en/documentation/configuration/embedding-models/_index.md)
- [docs/en/documentation/configuration/embedding-models/gemini.md](docs/en/documentation/configuration/embedding-models/gemini.md)
- [docs/en/documentation/configuration/groups/_index.md](docs/en/documentation/configuration/groups/_index.md)
- [docs/en/documentation/configuration/prompts/_index.md](docs/en/documentation/configuration/prompts/_index.md)
- [docs/en/documentation/configuration/sources/_index.md](docs/en/documentation/configuration/sources/_index.md)
- [docs/en/documentation/configuration/toolsets/_index.md](docs/en/documentation/configuration/toolsets/_index.md)
- [internal/embeddingmodels/gemini/gemini.go](internal/embeddingmodels/gemini/gemini.go)
- [internal/embeddingmodels/gemini/gemini_test.go](internal/embeddingmodels/gemini/gemini_test.go)
- [internal/server/mcp/mcp.go](internal/server/mcp/mcp.go)
- [internal/server/mcp/util/util.go](internal/server/mcp/util/util.go)
- [internal/server/mcp/v20260728/extensions.go](internal/server/mcp/v20260728/extensions.go)
- [internal/server/mcp/v20260728/extensions_test.go](internal/server/mcp/v20260728/extensions_test.go)
- [internal/server/mcp/v20260728/manifests.go](internal/server/mcp/v20260728/manifests.go)
- [internal/server/mcp/v20260728/manifests_test.go](internal/server/mcp/v20260728/manifests_test.go)
- [internal/server/mcp/v20260728/method.go](internal/server/mcp/v20260728/method.go)
- [internal/server/mcp/v20260728/method_test.go](internal/server/mcp/v20260728/method_test.go)
- [internal/server/mcp/v20260728/types.go](internal/server/mcp/v20260728/types.go)
- [internal/server/primitives/primitives.go](internal/server/primitives/primitives.go)

</details>



This section provides a high-level overview of three important non-tool primitives exposed and managed by the MCP Toolbox server: **Prompts**, **Resources (and Resource Templates)**, and **Embedding Models**. These primitives extend the server’s capabilities beyond just tools, facilitating expressive and reusable LLM interactions, parameter embedding for semantic tasks, and flexible resource management.

We provide foundational context and relationships here, and link out to detailed child pages for in-depth technical and configuration details:

- [Prompts & Promptsets](#6.1)
- [Resources & Resource Templates](#6.2)
- [Embedding Models](#6.3)

---

## 6. Overview of Non-Tool Primitives

Within the MCP protocol, Toolbox manages several kinds of “primitive” entities beyond traditional executable tools. These primitives are exposed through MCP methods, and are scoped by Groups (or Toolsets) to allow organized discovery and invocation.

The **PrimitiveManager** is the core data structure that holds all registered primitives in the server, including:

- **Prompts** (`prompts` map)
- **Resources** (`resources` map)
- **Resource Templates** (`resourceTemplates` map)
- **Embedding Models** (`embeddingModels` map)

These primitives interact with each other and with tools during request processing, enabling advanced capabilities such as prompting strategies, resource resolution, and semantic parameter embedding.

```mermaid
flowchart TB
    subgraph Code_Entity_Space
        PM[PrimitiveManager (internal/server/primitives/primitives.go)]
        PM --> Prompts["prompts map (prompts.Prompt)"]
        PM --> Resources["resources map (resources.Resource)"]
        PM --> ResourceTemplates["resourceTemplates map (resources.ResourceTemplate)"]
        PM --> EmbeddingModels["embeddingModels map (embeddingmodels.EmbeddingModel)"]
    end

    subgraph Natural_Language_Space
        LLMClients[LLM / Agents / Clients]
        MCPProtocol[MCP JSON-RPC Protocol]
    end

    LLMClients -- "MCP Requests (prompts/list, resources/read, tools/call)" --> MCPProtocol
    MCPProtocol -- "Uses Primitives managed by PrimitiveManager" --> PM
```

**Sources:**  
- `[internal/server/primitives/primitives.go:33-71]()`

---

## 6.1 Prompts & Promptsets

**Prompts** constitute reusable templates or instructions shaped specifically for LLM interactions. They standardize how inputs and context are provided to language models for various tasks.

- Each prompt is represented by the `Prompt` interface and can be defined declaratively through a `PromptConfig`.
- Prompts are grouped into **Promptsets**, analogous to toolsets or groups, which aggregate related prompts under a common manifest.
- The Toolbox server exposes MCP methods `prompts/list` and `prompts/get` to enumerate and retrieve prompts within a group.

The prompt system integrates tightly with MCP’s JSON-RPC handlers. For example, handling a `prompts/list` method call enumerates all prompts registered in the group, generating a manifest describing their parameters and metadata.

This mechanism allows clients to discover and invoke LLM prompt templates programmatically, facilitating structured prompt usage across different agents and tools.

```mermaid
graph TD
    subgraph "Code Entity Space"
        RM["ResourceManager"]
        RM --> PS["Promptset (prompts.Promptset)"]
        PS --> P1["Prompt (prompts.Prompt)"]
        PS --> P2["Prompt"]
        P1 --> M1["Prompt Manifest (MCP)"]
        P2 --> M2["Prompt Manifest (MCP)"]
    end

    subgraph "Natural Language Space"
        MCPClient["MCP Client (LLM / Agent)"]
        MCPClient -->|prompts/list| PS
        MCPClient -->|prompts/get| P1
        M1 --> MCPClient
        M2 --> MCPClient
    end
```

For details, see the child page [Prompts & Promptsets](#6.1).

**Sources:**  
- `[internal/server/mcp/v20260728/method.go:59-62]()`  
- `[internal/server/mcp/v20260728/manifests.go:186-200]()`  
- `[internal/server/primitives/primitives.go:101-106]()`

---

## 6.2 Resources & Resource Templates

**Resources** are structured or unstructured pieces of data that can be exposed via MCP, typically serving as reference content or data assets for tools and prompts. Resources may be files, text blobs, or UI-related assets.

- The `internal/resources` package manages resource and resource template abstractions.
- **Resource Templates** provide URI templating to dynamically resolve resources based on parameters.
- UI-specific resources and templates provide the basis for MCP Apps integration, supporting rich user interfaces.
- MCP methods exposed include `resources/list`, `resources/templates/list`, and `resources/read`.

Groups scope resources alongside prompts and tools, facilitating modularity and access control.

```mermaid
flowchart LR
    subgraph Code_Entity_Space
        PM["PrimitiveManager"]
        PM --> R["Resource (resources.Resource)"]
        PM --> RT["ResourceTemplate"]
        R --> RHandler["resourcesReadHandler"]
    end
    subgraph Natural_Language_Space
        MCPClient["MCP Client"]
        MCPClient -->|resources/list| R
        MCPClient -->|resources/templates/list| RT
        MCPClient -->|resources/read| RHandler
    end
```

For a deep dive, see the child page [Resources & Resource Templates](#6.2).

**Sources:**  
- `[internal/server/mcp/v20260728/method.go:53-58]()`  
- `[internal/server/primitives/primitives.go:108-122]()`  
- `[docs/en/documentation/configuration/groups/_index.md]()`  

---

## 6.3 Embedding Models

**Embedding Models** are services that transform input text into vector embeddings—numerical multi-dimensional representations suitable for semantic similarity searches and machine learning workflows.

### Role in Toolbox

Embedding Models enable **semantic tasks** by embedding strings during tool invocation:

- Tools mark string parameters with an `embeddedBy` field that names an embedding model.
- Parameters with `valueFromParam` allow hidden vector parameters to derive values from visible text parameters and embed them automatically.
- Embeddings are produced before the tool’s main action, making semantic similarity queries and vector ingestion workflows possible.

### Gemini Embedding Model

The MCP Toolbox includes native support for the **Gemini** embedding model implementation.

Key config fields:

| Field       | Description                                        |
|-------------|--------------------------------------------------|
| `name`      | Unique model name referenced in `embeddedBy`     |
| `type`      | Model type, e.g., `"gemini"`                      |
| `model`     | Specific Gemini model name, e.g., `"gemini-embedding-001"` |
| `apiKey`    | API key for Google AI backend authentication      |
| `project`   | GCP Project for Vertex AI backend                 |
| `location`  | GCP Cloud location for Vertex AI                  |
| `dimension` | Output vector dimension if specified              |

The model config supports automatic fallback to environment variables and both **Google AI API** and **Vertex AI** authentication flows.

### Vector Formatting

Embedding outputs are formatted for target databases such as PostgreSQL with pgvector or ClickHouse.

- `FormatVectorForPgvector` produces PostgreSQL vector literal strings in the form `[x, y, z]`.
- `FormatVectorForClickHouse` returns the raw `[]float32` slice for direct binding.

### Embedding Flow During Tool Invocation

```mermaid
graph LR
    subgraph Natural_Language_Space
        UserInput["User Input / Agent"]
        UserInput --> MCPCall["Tool.Invoke() with params"]
    end

    subgraph Code_Entity_Space
        ToolInvoke["Tool.Invoke() (internal/tools/tool.go)"]
        ToolInvoke --> EmbedParams["EmbedParams() (internal/util/parameters/parameters.go)"]
        EmbedParams --> EmbeddingModel["EmbedParameters() (internal/embeddingmodels/gemini/gemini.go)"]
        EmbeddingModel --> GoogleGenAI["Google GenAI API client (genai)"]
        GoogleGenAI --> EmbeddingVectors["[]float32 Vectors"]

        EmbeddingVectors --> VectorFormat["VectorFormatter (internal/embeddingmodels/embeddingmodels.go)"]
        VectorFormat --> DataSource["Source.RunSQL() or equivalent"]
    end

    MCPCall --> ToolInvoke
```

For more information, see the child page [Embedding Models](#6.3).

**Sources:**  
- `[internal/embeddingmodels/gemini/gemini.go:33-172]()`
- `[internal/embeddingmodels/embeddingmodels.go:35-70]()`
- `[docs/en/documentation/configuration/embedding-models/_index.md]()`  
- `[internal/tools/clickhouse/clickhousesql/clickhousesql.go:131-132]()`

---

# Summary

The MCP Toolbox manages a broad set of reusable, composable non-tool primitives that enrich the MCP protocol beyond executing database and service tools:

| Primitive Type             | Description                               | MCP Methods                                  | Configuration & Implementation                                                    |
|----------------------------|-------------------------------------------|----------------------------------------------|------------------------------------------------------------------------------------|
| **Prompts & Promptsets**   | Templates for LLM task and context shaping | `prompts/list`, `prompts/get`                | `Prompt`, `PromptConfig`, `Promptset` interfaces (see Prompts & Promptsets #6.1)  |
| **Resources & Templates**  | Data assets, reference materials, UI assets | `resources/list`, `resources/templates/list`, `resources/read` | `resources.Resource`, `resources.ResourceTemplate` (see Resources & Resource Templates #6.2) |
| **Embedding Models**       | Text-to-vector semantic embedding services | Used during tool invocation parameter processing | `embeddingmodels.EmbeddingModel` interface and Gemini implementation (see Embedding Models #6.3) |

Each primitive type is scoped by **Groups**, enabling modular and secure access control and discovery. The Toolbox server uses the `PrimitiveManager` to hold and serve all primitives, exposing them over MCP JSON-RPC methods.

These features collectively empower rich LLM-based data workflows, combining prompt engineering, data resource lookup, and semantic search embedding in unified MCP endpoints.

---

# Child Pages for Details

- [Prompts & Promptsets](#6.1)  
  Detailed discussion of prompt abstractions, promptsets, prompt implementations, and MCP prompt endpoints.

- [Resources & Resource Templates](#6.2)  
  In-depth coverage of resource kinds, UI resources, resource templates, and resource MCP methods.

- [Embedding Models](#6.3)  
  Deep dive on embedding model abstraction, Gemini model, embedding of parameters, and vector formatting integration.

---

# Appendix: MCP v20260728 Method Routing for Non-Tool Primitives

The MCP server implementation dispatches requests for these primitives to dedicated handlers via `ProcessMethod` in `internal/server/mcp/v20260728/method.go`:

```go
switch method {
    // ...
    case PROMPTS_LIST:
        return promptsListHandler(ctx, id, primitiveMgr, g, body, header)
    case PROMPTS_GET:
        return promptsGetHandler(ctx, id, g, primitiveMgr, body, header)
    case RESOURCES_LIST:
        return resourcesListHandler(ctx, id, primitiveMgr, g, body, header)
    case RESOURCES_TEMPLATES_LIST:
        return resourceTemplatesListHandler(ctx, id, primitiveMgr, g, body, header)
    case RESOURCES_READ:
        return resourcesReadHandler(ctx, id, primitiveMgr, g, body, header)
    // ...
}
```

This architecture cleanly separates primitive-specific logic while enabling seamless integration of prompts, resources, and embedding into MCP client-server workflows.

**Source:** `[internal/server/mcp/v20260728/method.go:44-71]()`

---


<!-- source: DeepWiki mcp.deepwiki.com · repo googleapis/mcp-toolbox · page 8 Client SDKs & Integrations · fetched 2026-11-19 -->

# Client SDKs & Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/documentation/configuration/tools/_index.md](docs/en/documentation/configuration/tools/_index.md)
- [docs/en/documentation/configuration/tools/url_parameter_binding.md](docs/en/documentation/configuration/tools/url_parameter_binding.md)
- [docs/en/documentation/connect-to/ides/looker_mcp.md](docs/en/documentation/connect-to/ides/looker_mcp.md)
- [docs/en/documentation/connect-to/ides/mssql_mcp.md](docs/en/documentation/connect-to/ides/mssql_mcp.md)
- [docs/en/documentation/connect-to/ides/mysql_mcp.md](docs/en/documentation/connect-to/ides/mysql_mcp.md)
- [docs/en/documentation/connect-to/ides/neo4j_mcp.md](docs/en/documentation/connect-to/ides/neo4j_mcp.md)
- [docs/en/documentation/connect-to/ides/oracle_mcp.md](docs/en/documentation/connect-to/ides/oracle_mcp.md)
- [docs/en/documentation/connect-to/ides/postgres_mcp.md](docs/en/documentation/connect-to/ides/postgres_mcp.md)
- [docs/en/documentation/connect-to/ides/sqlite_mcp.md](docs/en/documentation/connect-to/ides/sqlite_mcp.md)
- [docs/en/documentation/connect-to/mcp-client/_index.md](docs/en/documentation/connect-to/mcp-client/_index.md)
- [docs/en/documentation/connect-to/toolbox-sdks/_index.md](docs/en/documentation/connect-to/toolbox-sdks/_index.md)
- [docs/en/documentation/connect-to/toolbox-sdks/go-sdk/_index.md](docs/en/documentation/connect-to/toolbox-sdks/go-sdk/_index.md)
- [docs/en/documentation/connect-to/toolbox-sdks/go-sdk/tbgenkit/_index.md](docs/en/documentation/connect-to/toolbox-sdks/go-sdk/tbgenkit/_index.md)
- [docs/en/documentation/connect-to/toolbox-sdks/javascript-sdk/_index.md](docs/en/documentation/connect-to/toolbox-sdks/javascript-sdk/_index.md)
- [docs/en/documentation/connect-to/toolbox-sdks/python-sdk/_index.md](docs/en/documentation/connect-to/toolbox-sdks/python-sdk/_index.md)
- [docs/en/documentation/getting-started/mcp_quickstart/_index.md](docs/en/documentation/getting-started/mcp_quickstart/_index.md)
- [docs/en/documentation/getting-started/quickstart/shared/configure_toolbox.md](docs/en/documentation/getting-started/quickstart/shared/configure_toolbox.md)
- [docs/en/documentation/introduction/_index.md](docs/en/documentation/introduction/_index.md)
- [docs/en/reference/sdk-api-reference.md](docs/en/reference/sdk-api-reference.md)

</details>



The MCP Toolbox for Databases provides a multi-language SDK ecosystem and extensive IDE integrations to bridge the gap between AI orchestration frameworks and your database resources. While the Toolbox server runs independently as an MCP (Model Context Protocol) server, these SDKs empower developers to embed native database tool access within their custom AI workflows with minimal overhead and boilerplate [docs/en/documentation/connect-to/toolbox-sdks/_index.md:9-12]().

---

## SDK Ecosystem Overview

Toolbox offers native SDKs for Python, JavaScript/TypeScript, and Go, each designed to interface seamlessly with the server’s toolsets and to support modern AI orchestration frameworks. These client SDKs abstract the complexities of communicating over the MCP or REST protocols, provide idiomatic idioms for invoking tools, and integrate with popular AI frameworks, ensuring a smooth developer experience [docs/en/documentation/connect-to/toolbox-sdks/_index.md:13-17]().

| Language    | Core SDK Package       | Framework Integrations              | Reference                                |
|-------------|-----------------------|-----------------------------------|-----------------------------------------|
| **Python**  | `toolbox-core`        | LangChain, LlamaIndex, Google ADK | [py.mcp-toolbox.dev]()                  |
| **JavaScript** | `@toolbox-sdk/core`   | LangChain, Genkit, Google ADK, GenAI | [js.mcp-toolbox.dev]()                   |
| **Go**      | `core`                | Google ADK (tbadk), Genkit (tbgenkit) | [go.mcp-toolbox.dev]()                   |

---

### Integration Flow: Natural Language to Code

The following diagram illustrates how a natural language user request gets translated through the SDK layer into a specific database operation by the Toolbox server:

**Natural Language to Code Entity Mapping**

```mermaid
graph TD
    User["User ('Show me the latest orders')"] -- "Input" --> Agent["AI Agent (LangChain/ADK)"]
    
    subgraph "SDK Layer (e.g., toolbox-core)"
        Agent -- "calls" --> TClient["ToolboxClient / ToolboxToolset"]
        TClient -- "load_tool()" --> TEntity["Tool (Python/JS/Go Object)"]
    end

    subgraph "Toolbox Server"
        TEntity -- "Invoke(args)" --> Router["/api/tool/{name}/invoke"]
        Router -- "executes" --> SQL["SQL / NoSQL / HTTP Command"]
    end

    SQL -- "Result" --> DB[("Database Source")]
```

This end-to-end workflow demonstrates the bridging role the SDKs serve, from AI orchestration frameworks to actual data source interaction mediated by Toolbox tools.

---

## Python SDKs

The Python SDK ecosystem is centered on the `toolbox-core` package. It provides asynchronous clients (`ToolboxClient`) managing connection lifecycles and protocol negotiations with the MCP Toolbox server. Supplementary specialized packages like `toolbox-langchain` and `toolbox-llamaindex` enable direct integration with LangChain and LlamaIndex frameworks by wrapping Toolbox tools as native framework-compatible `BaseTool` instances [docs/en/documentation/connect-to/toolbox-sdks/python-sdk/_index.md:31-57]().

**Key Points:**

- `toolbox-core`: Framework-agnostic client for general Python applications.
- `toolbox-langchain`: Adaptors that expose Toolbox tools as LangChain tools.
- `toolbox-llamaindex`: Integration package for LlamaIndex users.
- `toolbox-adk`: Designed for Google’s Agent Development Kit (ADK) ecosystem with support for auth propagation and header management.

For full details and usage, see [Python SDKs (toolbox-core, LangChain, LlamaIndex, ADK)](#8.1).

---

## JavaScript & Go SDKs

The JavaScript SDK (`@toolbox-sdk/core`) and Go SDK converge around cloud-native and web environments, facilitating rich integration with agent toolkits and frameworks like Genkit and Google ADK.

**Highlights:**

- **JavaScript SDK:**
  - Ships as an npm package with support for ES Modules and CommonJS.
  - Provides strong TypeScript typings and integration points for LangChain, Genkit, and GenAI workflows.
- **Go SDK:**
  - Multi-module design for core functionality (`core`) and integrations (`tbgenkit`).
  - Supports context-based invocations and configurable HTTP clients, fitting nicely in Go 1.20+ environments.

For more on these ecosystems, see [JavaScript/Go SDKs & IDE Integrations](#8.2).

---

### System Integration: Binary Distribution & IDE Clients

The MCP Toolbox server is often consumed in developer environments through binary wrapper packages and direct IDE/CLI integrations, facilitating ergonomic usage in coding sessions and workflows.

```mermaid
graph LR
    subgraph "Client Environment"
        IDE["IDE / CLI Client"] -- "spawns" --> Wrapper["npx @toolbox-sdk/server OR uvx toolbox-server"]
    end

    subgraph "Package Wrapper"
        Wrapper -- "downloads/runs" --> Binary["toolbox binary (OS-specific)"]
    end

    subgraph "Toolbox Server Process"
        Binary -- "--stdio" --> MCP["MCP Protocol Layer"]
        Binary -- "--config" --> YAML["tools.yaml"]
    end
```

**Key Components:**

- **Binary Distribution:**
  - `npm @toolbox-sdk/server` (JS) and `uvx toolbox-server` (various OS).
  - PyPI package `toolbox-server` for Python.
- **IDE/Client Integrations:**
  - **Claude Desktop & Claude Code:** Supports configuring MCP Toolbox servers for database querying.
  - **Gemini CLI:** Enables schema introspection and natural language access to database tools.
  - **MCP Inspector:** Provides MCP server debugging and tooling inspection.
  - Other IDEs like Visual Studio Code, Cline, Windsurf (Codium), and Cursor integrate via MCP configs.

This architecture simplifies setup while allowing seamless interaction with Toolbox-managed tools from within your favorite coding environments.

---

## Summary & Further Reading

The MCP Toolbox ecosystem offers comprehensive client SDKs for Python, JavaScript, and Go, designed for smooth integration with AI orchestration frameworks and development IDEs. By leveraging these SDKs and the binary distribution model, developers can rapidly build intelligent applications empowered by live database tooling.

- For extensive details on Python SDKs including `toolbox-core` and framework-specific integrations, see [Python SDKs (toolbox-core, LangChain, LlamaIndex, ADK)](#8.1).
- For insights into JavaScript and Go SDKs, the binary npm packages, and IDE integrations, see [JavaScript/Go SDKs & IDE Integrations](#8.2).

---

**Sources:**

- [docs/en/documentation/connect-to/toolbox-sdks/_index.md:9-22]()
- [docs/en/documentation/connect-to/toolbox-sdks/python-sdk/_index.md:31-60]()
- [docs/en/documentation/connect-to/toolbox-sdks/python-sdk/core/index.md:100-113]()
- [docs/en/documentation/connect-to/toolbox-sdks/javascript-sdk/_index.md:30-45]()
- [docs/en/documentation/connect-to/toolbox-sdks/javascript-sdk/core/index.md:13-20,63-72]()
- [docs/en/documentation/connect-to/toolbox-sdks/go-sdk/core/_index.md:26-30,46-62,83-85]()

---


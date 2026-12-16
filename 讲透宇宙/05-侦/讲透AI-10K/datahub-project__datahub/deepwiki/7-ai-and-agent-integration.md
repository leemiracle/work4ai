<!-- source: DeepWiki mcp.deepwiki.com · repo datahub-project/datahub · page 7 AI and Agent Integration · fetched 2026-11-19 -->

# AI and Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datahub-agent-context/examples/databricks/.gitignore](datahub-agent-context/examples/databricks/.gitignore)
- [datahub-agent-context/examples/databricks/agent.py](datahub-agent-context/examples/databricks/agent.py)
- [docs/dev-guides/agent-context/agent-context.md](docs/dev-guides/agent-context/agent-context.md)
- [docs/dev-guides/agent-context/claude.md](docs/dev-guides/agent-context/claude.md)
- [docs/dev-guides/agent-context/copilot-studio.md](docs/dev-guides/agent-context/copilot-studio.md)
- [docs/dev-guides/agent-context/cursor.md](docs/dev-guides/agent-context/cursor.md)
- [docs/dev-guides/agent-context/databricks-agent-bricks.md](docs/dev-guides/agent-context/databricks-agent-bricks.md)
- [docs/dev-guides/agent-context/databricks-genie-code.md](docs/dev-guides/agent-context/databricks-genie-code.md)
- [docs/dev-guides/agent-context/gemini-cli.md](docs/dev-guides/agent-context/gemini-cli.md)
- [docs/dev-guides/agent-context/google-adk.md](docs/dev-guides/agent-context/google-adk.md)
- [docs/dev-guides/agent-context/google-vertex-ai.md](docs/dev-guides/agent-context/google-vertex-ai.md)
- [docs/dev-guides/agent-context/langchain.md](docs/dev-guides/agent-context/langchain.md)
- [docs/dev-guides/agent-context/snowflake-cortex-code.md](docs/dev-guides/agent-context/snowflake-cortex-code.md)
- [docs/dev-guides/agent-context/snowflake.md](docs/dev-guides/agent-context/snowflake.md)
- [docs/features/feature-guides/mcp.md](docs/features/feature-guides/mcp.md)

</details>



DataHub provides a robust suite of capabilities to bridge the gap between **Natural Language Space** (LLMs and AI Agents) and **Code/Metadata Entity Space**. These integrations allow AI agents to discover, understand, and even modify metadata using the same context available to human users in the DataHub UI.

The integration ecosystem is built on three pillars: the **Model Context Protocol (MCP) Server**, the **Agent Context Library** for programmatic Python integrations, and built-in **AI Documentation** features.

### Architecture Overview: Natural Language to Metadata

The following diagram illustrates how AI Agents interact with DataHub's internal entities through the integration layer.

**AI Integration Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["AI Agent / LLM"]
        B["Coding Assistant (Cursor/Claude)"]
    end

    subgraph "Integration Layer"
        MCP["MCP Server (Model Context Protocol)"]
        SDK["datahub-agent-context (Python SDK)"]
    end

    subgraph "Code Entity Space (GMS)"
        GMS["DataHub GMS"]
        ES["EntityService"]
        Search["SearchService"]
        Lineage["LineageService"]
    end

    A --> SDK
    B --> MCP
    SDK --> GMS
    MCP --> GMS
    GMS --> ES
    GMS --> Search
    GMS --> Lineage
```
**Sources:** [docs/features/feature-guides/mcp.md:5-9](), [docs/dev-guides/agent-context/agent-context.md:1-4]()

---

## MCP Server

The **DataHub MCP Server** implements the [Model Context Protocol](https://modelcontextprotocol.io/introduction), a standardized way for AI applications to consume external data. It exposes DataHub's metadata as a set of "tools" that agents can call dynamically.

### Key Capabilities
- **Search & Discovery**: Find datasets, dashboards, and users using natural language queries [docs/features/feature-guides/mcp.md:18-19]().
- **Lineage Analysis**: Trace data flow at the table and column level to understand dependencies [docs/features/feature-guides/mcp.md:24-25]().
- **SQL Context**: Retrieve real SQL queries associated with datasets to help agents draft accurate new queries [docs/features/feature-guides/mcp.md:77-83]().
- **Metadata Mutations**: Add tags, glossary terms, owners, and descriptions directly from the agent [docs/features/feature-guides/mcp.md:105-115]().

### Deployment
The MCP server is available as a managed service in DataHub Cloud or as a self-hosted component for DataHub Core [docs/features/feature-guides/mcp.md:11-14](). It integrates natively with:
*   **Coding Assistants**: Cursor, Claude Desktop, and Windsurf [docs/dev-guides/agent-context/cursor.md:1-4](), [docs/dev-guides/agent-context/claude.md:1-4]().
*   **Enterprise Platforms**: Snowflake Cortex Agents and Databricks Genie [docs/dev-guides/agent-context/snowflake.md:1-5](), [docs/dev-guides/agent-context/databricks-genie-code.md:1-3]().

For details, see [MCP Server](#7.1).

---

## Agent Context Library

The `datahub-agent-context` is a Python-based library designed for developers building custom autonomous agents using frameworks like **LangChain**, **Google ADK**, or **Databricks Agent Bricks** [docs/dev-guides/agent-context/agent-context.md:47-54]().

### Integration Components
*   **DataHubContext**: A context manager that handles authentication and connection state for agents [docs/dev-guides/agent-context/agent-context.md:77-80]().
*   **Framework Adapters**:
    *   `build_langchain_tools`: Converts DataHub tools into LangChain-compatible objects [docs/dev-guides/agent-context/langchain.md:22-28]().
    *   `build_google_adk_tools`: Integrates metadata discovery into Google's Agent Development Kit [docs/dev-guides/agent-context/google-adk.md:25-33]().
*   **Tool Registry**: Provides standardized Python functions for `search`, `get_lineage`, `get_entities`, and `list_schema_fields` [docs/dev-guides/agent-context/agent-context.md:86-98]().

**Agent Tool Mapping**
```mermaid
graph LR
    subgraph "Agent Framework"
        LC["LangChain Agent"]
        ADK["Google ADK Agent"]
    end

    subgraph "datahub-agent-context"
        LT["langchain_tools.py"]
        GT["google_adk_tools.py"]
        Base["DataHubClient (SDK V2)"]
    end

    subgraph "DataHub Backend"
        GMS_API["/api/gms/v1/entities"]
    end

    LC --> LT
    ADK --> GT
    LT --> Base
    GT --> Base
    Base --> GMS_API
```
**Sources:** [docs/dev-guides/agent-context/langchain.md:20-28](), [docs/dev-guides/agent-context/google-adk.md:25-33](), [docs/dev-guides/agent-context/agent-context.md:77-80]()

For details, see [Agent Context Library](#7.2).

---

## AI Documentation Generation

DataHub includes features to automatically generate documentation and descriptions for data assets using LLMs. This feature leverages the metadata already present (schemas, sample queries, and lineage) to provide human-readable summaries for datasets and columns.

### Capabilities
*   **Description Suggestion**: Generates markdown-formatted descriptions for tables and columns [docs/features/feature-guides/mcp.md:113-114]().
*   **Knowledge Base Authoring**: Allows agents to save standalone documents, FAQs, and decision logs to DataHub's internal knowledge base via the `save_document` tool [docs/features/feature-guides/mcp.md:119-120]().

**Sources:** [docs/features/feature-guides/mcp.md:113-120]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo strukto-ai/mirage · page 4 Agent Framework Integrations · fetched 2026-11-16 -->

# Agent Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integ/runtime/cli.sh](integ/runtime/cli.sh)
- [integ/runtime/local.json](integ/runtime/local.json)
- [integ/runtime/monty.json](integ/runtime/monty.json)
- [integ/runtime/pyodide.json](integ/runtime/pyodide.json)
- [integ/runtime/quickjs.json](integ/runtime/quickjs.json)
- [integ/runtime/run.py](integ/runtime/run.py)
- [integ/runtime/run.ts](integ/runtime/run.ts)
- [integ/runtime/wasi.json](integ/runtime/wasi.json)
- [python/mirage/__init__.py](python/mirage/__init__.py)
- [typescript/packages/core/src/index.ts](typescript/packages/core/src/index.ts)
- [typescript/packages/core/src/runtime/python/pyodide/execution.test.ts](typescript/packages/core/src/runtime/python/pyodide/execution.test.ts)
- [typescript/packages/core/src/runtime/python/pyodide/py/execution.py](typescript/packages/core/src/runtime/python/pyodide/py/execution.py)
- [typescript/packages/node/src/workspace/pyodide_streams.test.ts](typescript/packages/node/src/workspace/pyodide_streams.test.ts)

</details>



The purpose of Mirage's integration layer is to bridge the gap between AI agent reasoning and heterogeneous data sources. By providing a unified Virtual Filesystem (VFS) and a POSIX-like toolset, Mirage allows agents to interact with cloud storage, databases, and productivity tools using standard bash commands like `ls`, `grep`, and `cat`.

Mirage provides native adapters for the most popular AI frameworks in both Python and TypeScript, ensuring that agents can use the `Workspace` as a sandbox or a tool layer with minimal configuration.

### Framework Compatibility Matrix

| Framework | Language | Integration Type | Dependency Extra / Package |
| :--- | :--- | :--- | :--- |
| **OpenAI Agents SDK** | Python | Sandbox / Tool | `mirage-ai[openai]` [python/pyproject.toml:134-135]() |
| **LangChain** | Python / TS | Toolset | `mirage-ai[deepagents]` [python/pyproject.toml:143-146]() |
| **Vercel AI SDK** | TypeScript | Toolset | `ai` [typescript/packages/agents/package.json:97]() |
| **Pydantic AI** | Python | Toolset | `mirage-ai[pydantic-ai]` [python/pyproject.toml:137-141]() |
| **Mastra** | TypeScript | Toolset | `@mastra/core` [typescript/packages/agents/package.json:94]() |
| **Agno** | Python | Toolkit | `mirage-ai[agno]` [python/pyproject.toml:154-157]() |
| **OpenHands** | Python | Sandbox | `mirage-ai[openhands]` [python/pyproject.toml:148-152]() |
| **CAMEL** | Python | Toolkit | `mirage-ai[camel]` [python/pyproject.toml:164-168]() |

### Bridging Natural Language to Code Entity Space

The following diagram illustrates how an agent's natural language intent (e.g., "Find the latest invoice in S3") is translated through framework-specific adapters into Mirage code entities.

**Agent to VFS Execution Flow**
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["Agent Intent"]
  end

  subgraph "FrameworkAdapterLayer"
    B1["MirageRunner (Python)"]
    B2["mirageTools (TypeScript)"]
  end

  subgraph "CodeEntitySpace (mirage-core)"
    C["WorkspaceRunner"]
    D["ShellParser"]
    E["CommandRegistry"]
    F["Workspace"]
  end

  A --> B1
  A --> B2
  B1 --> C
  B2 --> C
  C --> D
  D --> E
  E --> F
```
Sources: [typescript/packages/core/src/index.ts:113](), [python/mirage/__init__.py:23]()

---

## Python Agent Integrations

The Python implementation of Mirage focuses on deep integration with the OpenAI ecosystem and heavy-duty agentic frameworks like LangChain, Pydantic AI, and OpenHands. It supports complex tool-calling patterns through specialized adapters.

### Key Components
*   **`WorkspaceRunner`**: The primary orchestrator that wraps a `Workspace` to provide high-level execution methods suitable for tool-calling [python/mirage/__init__.py:23]().
*   **Framework Adapters**: Specific implementations for `agno` [python/pyproject.toml:154-157](), `camel-ai` [python/pyproject.toml:164-168](), and `pydantic-ai` [python/pyproject.toml:137-141]().
*   **System Prompt Helpers**: Standardized instructions that inform the LLM how to use the Mirage VFS, including resource-specific prompts.

For details, see [Python Agent Integrations](#4.1).

**Sources:** [python/pyproject.toml:134-168](), [python/mirage/__init__.py:23]()

---

## TypeScript Agent Integrations

The TypeScript integrations are primarily housed in the `@struktoai/mirage-agents` package. They are designed to be runtime-agnostic, supporting Node.js, Edge functions, and Browser environments.

### Key Components
*   **Vercel AI SDK**: Provides `mirageTools()` helper functions to generate a compatible toolset for the `ai` package.
*   **Mastra**: An adapter that maps Mirage commands to Mastra's tool definition format.
*   **OpenAI Agents**: Integration with `@openai/agents` for TypeScript-based agent workflows.
*   **Pi Coding Agent**: Specialized extension for `@earendil-works/pi-coding-agent`.

For details, see [TypeScript Agent Integrations](#4.2).

**Sources:** [typescript/packages/core/src/index.ts:113]()

---

## MCP & Coding Agent Plugins

Mirage implements the **Model Context Protocol (MCP)** to allow any MCP-compatible client (like Claude Desktop or Cursor) to access the virtual filesystem. It also provides native plugins for coding-specific agents.

### Key Components
*   **MCP Server**: Built using the `@modelcontextprotocol/sdk`, exposing Mirage as a set of tools and resources.
*   **DeepSeek Harness (DSH)**: A specialized plugin architecture (`@struktoai/mirage-dsh`) that integrates `MirageFileSystem` and `MirageShellExecutor` directly into the Cordis-based DSH environment.
*   **OpenCode**: Native plugin support for the OpenCode AI ecosystem.

For details, see [MCP & Coding Agent Plugins (Codex, Claude Code, DSH)](#4.3).

**Sources:** [typescript/packages/core/src/index.ts:113]()

---

## Unified Execution Model

Regardless of the framework used, Mirage follows a consistent execution pipeline. The framework adapter passes a command string to the `WorkspaceRunner`, which handles the lifecycle of the command within the `Workspace`.

**Internal Dispatch Mapping**
```mermaid
graph LR
  subgraph "FrameworkToolCall"
    TC["SystemPrompt / ToolSpec"]
  end

  subgraph "mirage-core Dispatcher"
    WR[WorkspaceRunner]
    SP[ShellParser]
    CR[CommandRegistry]
  end

  subgraph "FilesystemOps"
    VFS[Workspace]
  end

  TC --> WR
  WR --> SP
  SP --> CR
  CR --> VFS
```

### Usage Pattern
1.  **Provision**: Define a `Workspace` with various mounts (e.g., S3, GitHub, Slack) [typescript/packages/core/src/index.ts:113-114]().
2.  **Bind**: Attach the `Workspace` to an agent framework using the appropriate adapter.
3.  **Prompt**: Include framework-specific prompts to teach the agent about available filesystem paths and enhanced command capabilities.
4.  **Execute**: The agent calls tools, which Mirage executes against the virtualized resources via `OpsRegistry` [typescript/packages/core/src/index.ts:50]().

**Sources:** [typescript/packages/core/src/index.ts:50-114](), [python/mirage/__init__.py:23-25]()

---


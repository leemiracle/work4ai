<!-- source: DeepWiki mcp.deepwiki.com · repo modelcontextprotocol/servers · page 6 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/typescript.yml](.github/workflows/typescript.yml)
- [ADDITIONAL.md](ADDITIONAL.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [RELEASING.md](RELEASING.md)
- [SECURITY.md](SECURITY.md)
- [scripts/release.py](scripts/release.py)
- [src/everything/docs/architecture.md](src/everything/docs/architecture.md)
- [src/everything/tools/index.ts](src/everything/tools/index.ts)
- [src/filesystem/__tests__/startup-validation.test.ts](src/filesystem/__tests__/startup-validation.test.ts)
- [src/filesystem/index.ts](src/filesystem/index.ts)
- [src/filesystem/tsconfig.json](src/filesystem/tsconfig.json)
- [src/memory/__tests__/atomic-save.test.ts](src/memory/__tests__/atomic-save.test.ts)
- [src/memory/__tests__/delete-reporting.test.ts](src/memory/__tests__/delete-reporting.test.ts)
- [src/memory/__tests__/file-path.test.ts](src/memory/__tests__/file-path.test.ts)
- [src/memory/__tests__/knowledge-graph.test.ts](src/memory/__tests__/knowledge-graph.test.ts)
- [src/memory/__tests__/search-nodes-schema.test.ts](src/memory/__tests__/search-nodes-schema.test.ts)
- [src/memory/index.ts](src/memory/index.ts)
- [src/memory/tsconfig.json](src/memory/tsconfig.json)
- [src/memory/vitest.config.ts](src/memory/vitest.config.ts)

</details>



This glossary defines the core primitives, technical jargon, and infrastructure concepts used throughout the Model Context Protocol (MCP) reference implementations. It serves as a technical reference for engineers onboarding to the codebase.

## MCP Primitives

The building blocks of the protocol that allow servers to expose capabilities to Large Language Models.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Tools** | Executable functions that the LLM can call to perform actions or retrieve data. Tools have a defined JSON Schema for arguments. | [src/filesystem/index.ts:213-228]() |
| **Resources** | Data sources that can be read by the LLM (e.g., files, API responses). They are identified by URIs and can be static or dynamic. | [src/everything/docs/features.md:41-44]() |
| **Prompts** | Pre-defined templates that guide the LLM's behavior or provide context for specific tasks. | [src/everything/docs/features.md:32-38]() |
| **Roots** | A client-side capability that informs the server about the directories or workspaces the user has authorized for access. | [src/filesystem/index.ts:7-8]() |

**Sources:** [src/filesystem/index.ts](), [src/everything/docs/features.md]()

---

## Transport Types

Mechanisms for communication between the MCP Client (e.g., Claude Desktop) and the MCP Server.

### Data Flow: Transport to Server Logic

This diagram illustrates how different transport implementations converge on the `McpServer` class within the TypeScript ecosystem.

```mermaid
graph TD
    subgraph "Transport Layer"
        STDIO["StdioServerTransport"]
        SSE["SSEServerTransport"]
        HTTP["Streamable HTTP"]
    end

    subgraph "Code Entity Space"
        SERVER["McpServer Class"]
        REG_TOOL["registerTool()"]
        REG_PROMPT["registerPrompt()"]
        REG_RES["registerResource()"]
    end

    STDIO -->|"connect()"| SERVER
    SSE -->|"connect()"| SERVER
    HTTP -->|"connect()"| SERVER

    SERVER --> REG_TOOL
    SERVER --> REG_PROMPT
    SERVER --> REG_RES
```

*   **stdio**: The standard input/output transport, typically used for local processes where the client spawns the server as a child process [src/filesystem/index.ts:4-5]().
*   **SSE (Server-Sent Events)**: A transport for web-based communication where the server pushes updates to the client over HTTP [src/everything/docs/architecture.md:17-17]().
*   **Streamable HTTP**: A high-performance transport implementation demonstrated in the Everything server [src/everything/docs/architecture.md:17-17]().

**Sources:** [src/filesystem/index.ts](), [src/everything/docs/architecture.md]()

---

## Server-Specific Concepts

### Knowledge Graph (Memory Server)
The `mcp-server-memory` uses a graph structure to persist information [src/memory/index.ts:50-50]().
*   **Entity**: A node in the graph representing a person, place, or concept [src/memory/index.ts:68-72]().
*   **Relation**: A directed edge between two entities (e.g., "Alice" -> "works at" -> "Company") [src/memory/index.ts:74-78]().
*   **Observation**: A textual snippet attached to an entity providing context or history [src/memory/index.ts:71-71]().

### Sequential Thinking
A pattern implemented in the `sequential-thinking` server where the LLM breaks down complex problems into a series of "thoughts," allowing for **branching** (exploring alternatives) and **revision** (correcting previous thoughts) [README.md:34-34]().

### Security and Validation
*   **Allowed Directories**: A whitelist of filesystem paths that the `filesystem` server is permitted to access. These are resolved via `fs.realpath` during startup to handle symlinks (e.g., macOS `/tmp` to `/private/tmp`) [src/filesystem/index.ts:45-53]().
*   **Flag Injection Protection**: A security pattern used in the `git` server to prevent malicious input from being interpreted as CLI flags by prefixing arguments with `--` or validating that they do not start with `-` [src/git/src/mcp_server_git/server.py:123-126]().
*   **validate_repo_path**: A critical security function in the Git server ensuring operations are confined to valid Git repositories [src/git/src/mcp_server_git/server.py:18-18]().

### Tasks API (SEP-1686)
Experimental capability for long-running operations with status tracking [src/everything/docs/features.md:59-65]().
*   **InMemoryTaskStore**: Manages the lifecycle and state of tasks [src/everything/docs/features.md:64-64]().
*   **InMemoryTaskMessageQueue**: Handles task-related messaging [src/everything/docs/features.md:65-65]().
*   **Bidirectional Tasks**: Workflow where the server sends a request (like sampling) that the client executes as a background task [src/everything/docs/features.md:52-54]().

### Elicitation Concepts
Mechanisms for the server to request additional information from the user via the client.
*   **UrlElicitationRequiredError**: MCP error code `-32042` thrown when a client must perform a URL-based elicitation before a request can proceed [src/everything/docs/features.md:26-26]().
*   **elicitationId**: A unique identifier for tracking a specific elicitation request [src/everything/docs/features.md:26-26]().

**Sources:** [src/memory/index.ts](), [src/filesystem/index.ts](), [src/git/src/mcp_server_git/server.py](), [src/everything/docs/features.md](), [README.md]()

---

## Infrastructure and Tooling

### Project Management
*   **npm workspaces**: Used to manage multiple TypeScript packages within the `src/` directory [.github/workflows/typescript.yml:20-25]().
*   **uv / uvx**: The primary tool for Python dependency management and execution. `uvx` is recommended for running Python-based MCP servers without manual environment setup [README.md:65-70]().
*   **pyproject.toml**: The standard configuration file for Python projects, defining dependencies and build systems for servers like `git` and `fetch` [.github/workflows/python.yml:25-25]().
*   **hatchling**: The build backend used for Python packages [.github/workflows/release.yml:148-150]().

### Testing and CI/CD
*   **vitest**: The recommended testing framework for TypeScript servers, providing better ESM support and faster execution [CONTRIBUTING.md:27-28]().
*   **pyright**: A static type checker for Python used in the release pipeline to ensure type safety [.github/workflows/release.yml:135-137]().
*   **ruff**: A fast Python linter used for code quality.
*   **Trusted Publishing (OIDC)**: A security feature in GitHub Actions using OpenID Connect to publish packages to npm and PyPI without long-lived secrets [.github/workflows/release.yml:116-116](), [.github/workflows/release.yml:169-169]().
*   **CalVer (Calendar Versioning)**: The repository uses a `YYYY.MM.DD` versioning scheme managed by `scripts/release.py` [.github/workflows/release.yml:33-35]().
*   **Double-publish guard**: A check in the release workflow to prevent re-publishing an existing version to npm [.github/workflows/release.yml:190-197]().

**Sources:** [README.md](), [CONTRIBUTING.md](), [.github/workflows/release.yml](), [.github/workflows/typescript.yml](), [.github/workflows/python.yml]()

---

## Ecosystem Terms

*   **MCP Registry**: The central discovery service for community and official MCP servers [README.md:6-6]().
*   **Inspector**: A debugging tool used to test server capabilities in an interactive web UI.
*   **mcpServers config**: The JSON configuration block used by clients (like Claude Desktop) to define which servers to launch and their environment variables [README.md:82-91]().

### Natural Language to Code Mapping

This diagram maps common user/LLM concepts to the specific Python and TypeScript implementations in the codebase.

```mermaid
graph LR
    subgraph "Natural Language Space"
        FETCH_REQ["'Fetch this website'"]
        WRITE_REQ["'Save this file'"]
        GIT_REQ["'Check git status'"]
    end

    subgraph "Code Entity Space"
        FETCH_FUNC["mcp_server_fetch.server.fetch_url()"]
        WRITE_FUNC["src/filesystem/lib.ts:writeFileContent()"]
        GIT_FUNC["mcp_server_git.server.git_status()"]
    end

    FETCH_REQ -->|"Triggers Tool"| FETCH_FUNC
    WRITE_REQ -->|"Triggers Tool"| WRITE_FUNC
    GIT_REQ -->|"Triggers Tool"| GIT_FUNC
```

**Sources:** [src/filesystem/index.ts](), [src/git/src/mcp_server_git/server.py]()
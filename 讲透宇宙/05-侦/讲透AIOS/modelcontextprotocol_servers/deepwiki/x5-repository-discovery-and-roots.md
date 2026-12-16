<!-- source: DeepWiki mcp.deepwiki.com · repo modelcontextprotocol/servers · extra page Repository Discovery and Roots · fetched 2026-11-16 -->

# Repository Discovery and Roots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/git/.gitignore](src/git/.gitignore)
- [src/git/.python-version](src/git/.python-version)
- [src/git/LICENSE](src/git/LICENSE)
- [src/git/src/mcp_server_git/__init__.py](src/git/src/mcp_server_git/__init__.py)
- [src/git/src/mcp_server_git/__main__.py](src/git/src/mcp_server_git/__main__.py)
- [src/git/src/mcp_server_git/server.py](src/git/src/mcp_server_git/server.py)
- [src/git/tests/test_server.py](src/git/tests/test_server.py)

</details>



The Git MCP server implements a dual-mode repository discovery strategy to balance security with flexibility. It can operate on a specific repository path provided at startup or dynamically discover repositories through the MCP Roots protocol.

## Discovery Mechanisms

The server determines which Git repositories it can interact with using two primary methods: command-line arguments and client-provided roots.

### 1. Command-line Initialization
When the server starts via the `main` entry point defined in `src/mcp_server_git/__init__.py`, it accepts an optional `--repository` (or `-r`) argument [src/git/src/mcp_server_git/__init__.py:7-10](). If provided, this path is passed to the `serve()` function and stored in the server instance to be used as the primary target for Git operations [src/git/src/mcp_server_git/__init__.py:21-21]().

### 2. MCP Roots Protocol Integration
The server leverages the MCP Roots capability to support dynamic workspaces. This allows the server to interact with repositories that the client (e.g., an IDE like VS Code or the Claude Desktop app) has explicitly granted access to.

*   **Capability Declaration:** The server imports `RootsCapability` and `ListRootsResult` from `mcp.types` to handle these interactions [src/git/src/mcp_server_git/server.py:11-12]().
*   **Dynamic Listing:** During tool execution, the server checks if the client supports roots. If so, it calls `session.list_roots()` to retrieve the current set of allowed workspace paths [src/git/src/mcp_server_git/server.py:509]().

**Sources:** [src/git/src/mcp_server_git/__init__.py:7-21](), [src/git/src/mcp_server_git/server.py:11-12](), [src/git/src/mcp_server_git/server.py:509]()

## Path Validation and Security

To prevent unauthorized filesystem access, every tool invocation that specifies a `repo_path` undergoes strict validation via the `validate_repo_path` function [src/git/src/mcp_server_git/server.py:499]().

### Validation Workflow
1.  **Normalization:** The input path is converted to an absolute, resolved `Path` object to handle symlinks and relative paths [src/git/src/mcp_server_git/server.py:500]().
2.  **Root Checking:** The path must either:
    *   Match the repository path provided at server startup via the `--repository` flag [src/git/src/mcp_server_git/server.py:503-504]().
    *   Be contained within one of the directories returned by the client via the `list_roots()` call [src/git/src/mcp_server_git/server.py:508-514]().
3.  **Git Verification:** Even if the path is within an allowed root, the server verifies it is a valid Git repository by attempting to initialize a `git.Repo` object. If the path is not a repository, `git.exc.InvalidGitRepositoryError` is raised [src/git/src/mcp_server_git/server.py:516-518]().

### Bridge: Natural Language to Code Entities (Discovery)

```mermaid
graph TD
    subgraph "Natural Language Space"
        USER_REQ["User: 'Show status of /project/repo'"]
    end

    subgraph "Code Entity Space"
        TOOL_CALL["git_status(repo: git.Repo)"]
        VAL_FUNC["validate_repo_path(path: str, session: ServerSession)"]
        LIST_ROOTS["session.list_roots()"]
        STARTUP_PATH["self.repository (from CLI main)"]
        GIT_REPO["git.Repo(path)"]
    end

    USER_REQ --> TOOL_CALL
    TOOL_CALL --> VAL_FUNC
    VAL_FUNC -- "Check CLI Arg" --> STARTUP_PATH
    VAL_FUNC -- "Check MCP Protocol" --> LIST_ROOTS
    VAL_FUNC -- "Verify .git exists" --> GIT_REPO
```

**Sources:** [src/git/src/mcp_server_git/server.py:499-518](), [src/git/src/mcp_server_git/server.py:111-112](), [src/git/src/mcp_server_git/__init__.py:21-21]()

## Data Flow: Tool Dispatch with Roots

The following diagram illustrates how a tool request flows from the client, through the root validation logic, into the underlying `GitPython` library.

### Bridge: Natural Language to Code Entities (Data Flow)

```mermaid
sequenceDiagram
    participant Client
    participant Server as "mcp_server_git.server"
    participant MCP as "mcp.server.session.ServerSession"
    participant Git as "git.Repo"

    Client->>Server: Call "git_status" {repo_path: "/work/repo"}
    Server->>Server: validate_repo_path("/work/repo", session)
    
    alt Is Startup Repository
        Server->>Server: Path Matches CLI Arg (self.repository)
    else Is in Client Roots
        Server->>MCP: list_roots()
        MCP-->>Server: ListRootsResult(roots=[Root(uri="file:///work")])
        Note over Server: Verify path is sub-directory of root
    end

    Server->>Git: Repo("/work/repo")
    Git-->>Server: repo_instance
    Server->>Server: git_status(repo_instance)
    Server->>Git: repo.git.status()
    Git-->>Server: "On branch main..."
    Server-->>Client: ToolResponse("On branch main...")
```

**Sources:** [src/git/src/mcp_server_git/server.py:499-518](), [src/git/src/mcp_server_git/server.py:111-112](), [src/git/src/mcp_server_git/__init__.py:21-21]()

## Implementation Details

### Key Classes and Functions

| Entity | Role |
| :--- | :--- |
| `validate_repo_path` | The central security gatekeeper. It resolves paths and ensures the requested path is within the allowed boundary (either the CLI-defined path or a Client Root) [src/git/src/mcp_server_git/server.py:499-518](). |
| `ListRootsResult` | The MCP type returned by the client containing allowed workspace URIs [src/git/src/mcp_server_git/server.py:11-12](). |
| `git.Repo` | The GitPython class used to wrap the validated path and perform operations [src/git/src/mcp_server_git/server.py:16-16](). |
| `GitStatus`, `GitLog`, etc. | Pydantic models that require a `repo_path` string, which is then passed to validation [src/git/src/mcp_server_git/server.py:23-60](). |

**Sources:** [src/git/src/mcp_server_git/server.py:11-518]()

### Workspace Handling
If a client provides multiple roots, the Git server treats all of them as valid parent directories. This allows a single MCP Git server instance to manage multiple repositories across different workspace folders (e.g., in a multi-root VS Code workspace). The server iterates through all roots returned by the client to find a match for the requested repository path [src/git/src/mcp_server_git/server.py:508-514]().

**Sources:** [src/git/src/mcp_server_git/server.py:508-514]()

---


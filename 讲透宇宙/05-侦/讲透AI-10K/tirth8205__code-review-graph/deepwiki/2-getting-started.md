<!-- source: DeepWiki mcp.deepwiki.com · repo tirth8205/code-review-graph · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [code_review_graph/__init__.py](code_review_graph/__init__.py)
- [docs/COMMANDS.md](docs/COMMANDS.md)
- [docs/FEATURES.md](docs/FEATURES.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/USAGE.md](docs/USAGE.md)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page guides new users through installing `code-review-graph`, verifying the installation, and taking the first steps toward token-efficient code reviews. It covers prerequisites, installation methods, initial graph building, and next steps.

For detailed installation instructions and troubleshooting, see [Installation](#2.1). For a step-by-step walkthrough of building your first graph and running your first review, see [Quick Start Guide](#2.2). For configuration options like ignore patterns and MCP settings, see [Configuration](#2.3).

## Prerequisites

`code-review-graph` requires:

- **Python 3.10 or higher**: The system uses modern Python features. A version check is performed at the CLI entry point [code_review_graph/cli.py:33-38]().
- **uv or uvx**: Highly recommended for portable MCP server execution. The configuration will prioritize `uvx` if available [README.md:91-91](), [code_review_graph/skills.py:191-207]().
- **Git**: Required for incremental update detection and `review-delta` / `review-pr` workflows [README.md:121-124](), [docs/USAGE.md:59-68]().

The system installs its own dependencies including `mcp`, `fastmcp`, `tree-sitter`, `networkx`, and `watchdog` [pyproject.toml:27-39](). Optional semantic search requires `sentence-transformers` via the `[embeddings]` extra [docs/USAGE.md:86-88](), [pyproject.toml:53-56]().

**Installation Flow Diagram**

```mermaid
flowchart TD
    Start["User starts installation"]
    CheckPython["Check Python 3.10+"]
    CheckUV["Check uv/uvx (optional but recommended)"]
    
    MethodChoice{"Installation method?"}
    
    PipMethod["pip / pipx install"]
    
    PipInstall["pip install code-review-graph"]
    MCPSetup["code-review-graph install"]
    
    FilesCreated["Files created/updated:<br/>.mcp.json<br/>.cursor/mcp.json<br/>.claude/settings.json<br/>CLAUDE.md"]
    
    RestartClaude["Restart AI Tool (Claude Code/Cursor)"]
    
    Verify["Verify installation:<br/>code-review-graph status"]
    
    Ready["Ready to build graph"]
    
    Start --> CheckPython
    CheckPython --> CheckUV
    CheckUV --> MethodChoice
    
    MethodChoice -->|"Manual"| PipMethod
    PipMethod --> PipInstall
    PipInstall --> MCPSetup
    MCPSetup --> FilesCreated
    
    FilesCreated --> RestartClaude
    RestartClaude --> Verify
    Verify --> Ready
```

Sources: [README.md:57-91](), [docs/USAGE.md:7-13](), [code_review_graph/cli.py:33-38](), [pyproject.toml:27-39]()

## Installation Methods

`code-review-graph` is primarily installed via `pip` or `pipx`. Once installed, it provides a unified command to configure various AI coding environments.

### Manual pip Installation

The manual method provides control over the Python environment and is supported for over 15 platforms including Cursor, Windsurf, Zed, and GitHub Copilot [README.md:67-89](), [docs/USAGE.md:24-43]().

```bash
pip install code-review-graph
code-review-graph install
```

The `install` command auto-detects supported AI coding platforms and writes the correct MCP configuration for each [code_review_graph/cli.py:197-200](), [code_review_graph/skills.py:44-165](). It also generates Claude Code "skills" and hook configurations by default [code_review_graph/skills.py:1-7]().

**Configuration Files Created/Updated**

| File | Purpose | Platform |
|------|---------|----------|
| `.mcp.json` | MCP server registration | Claude Code / CodeBuddy [code_review_graph/skills.py:53-56](), [code_review_graph/skills.py:157-160]() |
| `.cursor/mcp.json` | MCP server registration | Cursor [code_review_graph/skills.py:61-64]() |
| `~/.codeium/windsurf/mcp_config.json` | MCP server registration | Windsurf [code_review_graph/skills.py:69-72]() |
| `settings.json` (OS-specific) | Context server registration | Zed [code_review_graph/skills.py:77-80]() |
| `opencode.jsonc` | MCP configuration | OpenCode [code_review_graph/skills.py:93-96]() |
| `CLAUDE.md` | Contextual instructions | Claude Code [code_review_graph/cli.py:153-160]() |

Sources: [README.md:57-89](), [code_review_graph/cli.py:119-138](), [code_review_graph/skills.py:44-165]()

## First Graph Build

After installation, you must build the structural map of your code. This parses the repository into an AST with Tree-sitter and stores it in a SQLite graph [README.md:123-124]().

### Build Initiation

**Via AI Assistant:**
Once the MCP server is registered, you can simply ask:
```
Build the code review graph for this project
```

**Via CLI:**
```bash
code-review-graph build
```

The build process iterates through files, skipping those matching default patterns or custom patterns in `.code-review-graphignore`. It extracts nodes (functions, classes, imports) and edges (calls, inheritance) using Tree-sitter [README.md:123-124]().

**Build Process State Machine**

```mermaid
stateDiagram-v2
    [*] --> CollectingFiles: "code-review-graph build"
    
    CollectingFiles --> ApplyingIgnores: "Match against .code-review-graphignore"
    ApplyingIgnores --> ParsingFiles: "Tree-sitter AST Traversal"
    
    ParsingFiles --> ExtractingNodes: "Kind: File, Class, Function, Test"
    ExtractingNodes --> ExtractingEdges: "Kind: CALLS, IMPORTS_FROM, INHERITS"
    
    ExtractingEdges --> SQLiteStorage: "Upsert into nodes/edges tables"
    SQLiteStorage --> BuildComplete: "Update metadata & stats"
    
    BuildComplete --> [*]: "Graph ready (~10s for 500 files)"
    
    note right of ParsingFiles
        40+ Languages Supported:
        Python, TS/JS, Go, Rust, Java, etc.
    end note
    
    note right of ExtractingNodes
        Uses 'qualified_name' as unique ID
    end note
```

Sources: [README.md:57-63](), [README.md:115-124](), [docs/USAGE.md:53-57](), [docs/FEATURES.md:40-40]()

## Verification Steps

### Check Graph Status
Run the following to see the current state of your knowledge graph:
```bash
code-review-graph status
```
This displays statistics including total nodes, edges, and indexed file inventory [code_review_graph/cli.py:125-131](), [CHANGELOG.md:45-47]().

### Verify MCP Server
In your AI tool (e.g., Claude Code), check if the tools are available. You can run a test command like:
```
/code-review-graph:review-delta
```
If the tool executes and analyzes your recent changes, the MCP server is correctly connected [docs/USAGE.md:59-63](), [docs/COMMANDS.md:12-17]().

### Inspect Database
The graph is stored locally in your project. You can verify the presence of the data:
```bash
ls -a .code-review-graph/
```

Sources: [code_review_graph/cli.py:125](), [docs/USAGE.md:59-63](), [README.md:118-124]()

## Post-Installation System State

Once setup is complete, the system maintains a persistent link between your code and the AI assistant.

**System Architecture Bridge**

```mermaid
graph LR
    subgraph "Natural Language Space (AI Tool)"
        UserPrompt["'Review my changes'"]
        ClaudeSkill["Skill: review-delta"]
    end

    subgraph "Code Entity Space (CRG Core)"
        MCPServer["code-review-graph serve"]
        GraphStore["SQLite nodes table"]
        TreeSitter["Tree-sitter Parser"]
    end

    subgraph "Filesystem"
        SourceFiles["*.py, *.ts, *.go"]
        DBFile[".code-review-graph/graph.db"]
    end

    UserPrompt --> ClaudeSkill
    ClaudeSkill -- "Invokes Tool" --> MCPServer
    MCPServer -- "Queries" --> GraphStore
    GraphStore -- "Reads/Writes" --> DBFile
    TreeSitter -- "Analyzes" --> SourceFiles
    TreeSitter -- "Populates" --> GraphStore
```

Sources: [README.md:118-124](), [docs/USAGE.md:51-63](), [code_review_graph/cli.py:135]()

### System Modes

1.  **CLI Mode**: Manual control for building, updating, and visualizing [code_review_graph/cli.py:119-135]().
2.  **Watch Mode**: Continuous background updates on file save [code_review_graph/cli.py:124](), [docs/USAGE.md:71-75]().
3.  **MCP/Agent Mode**: Claude Code or Cursor proactively using tools like `detect_changes_tool` to find minimal context [docs/USAGE.md:108-113](), [docs/COMMANDS.md:214-224]().

## Next Steps

- **Build your first graph**: Run `code-review-graph build`.
- **Run a review**: Try `/code-review-graph:review-delta` in Claude Code [docs/USAGE.md:59-63]().
- **Visualize**: Run `code-review-graph visualize` to see your code structure in a browser [docs/USAGE.md:77-82]().
- **Register Repos**: For multi-repo setups, use `code-review-graph register <path>` [docs/USAGE.md:127-130]().

Sources: [README.md:49-53](), [docs/USAGE.md:51-82](), [docs/COMMANDS.md:1-24]()

---


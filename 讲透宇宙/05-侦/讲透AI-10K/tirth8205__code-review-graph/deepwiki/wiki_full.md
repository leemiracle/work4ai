# Page: Overview

# Overview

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



## Purpose and Scope

This document introduces **code-review-graph**, a persistent, incrementally-updated knowledge graph designed to optimize LLM-assisted development. By building a structural map of a codebase using Tree-sitter, the system reduces LLM token consumption by **6.8x to 49x** (with peaks up to 528x) during code reviews and architectural analysis [README.md:49-53](). Instead of forcing an AI assistant to re-read entire files, **code-review-graph** provides precise structural context—such as blast radius, call chains, and test coverage—via the Model Context Protocol (MCP) [README.md:121-124]().

This overview covers the core value proposition, system architecture, and high-level data flow for version **2.3.7** [pyproject.toml:7-7]().

Sources: [README.md:1-53](), [pyproject.toml:5-15](), [CHANGELOG.md:78-84](), [code_review_graph/__init__.py:1-21]()

---

## The Problem: Token Waste in LLM Coding

AI coding tools typically operate by scanning entire codebases or large file chunks to understand context. In large repositories, this leads to significant "token burn":
- **Redundant Reading**: The LLM re-reads unchanged files to understand dependencies [README.md:49-50]().
- **Monorepo Noise**: In a large project, a small change still requires the LLM to understand the global structure, often leading to context window exhaustion [README.md:121-124]().
- **Statelessness**: Without a persistent graph, the LLM must re-derive the "blast radius" (affected callers and dependents) every time [README.md:121-124]().

**code-review-graph** achieves a median **82x per-question reduction** in tokens by filtering context to only what is structurally relevant [docs/USAGE.md:63-63]().

Sources: [README.md:49-53](), [docs/USAGE.md:63-63](), [docs/USAGE.md:132-141]()

---

## The Solution: Graph-Based Code Analysis

The system transforms raw source code into a directed knowledge graph stored in a local SQLite database [README.md:124-124]().

- **Nodes**: Represent code entities: `File`, `Class`, `Function`, `Type`, and `Test` [docs/COMMANDS.md:96-96]().
- **Edges**: Represent relationships: `CALLS`, `IMPORTS_FROM`, `INHERITS`, `IMPLEMENTS`, `CONTAINS`, `TESTED_BY`, and `DEPENDS_ON` [CHANGELOG.md:31-34]().

### Blast-Radius Analysis
When a file is modified, the system traces every caller, dependent, and test that could be affected [docs/COMMANDS.md:12-16](). This is the "blast radius" of the change. The AI assistant reads only these relevant snippets and structural metadata instead of scanning the whole project [README.md:121-124]().

Sources: [README.md:121-124](), [docs/COMMANDS.md:12-16](), [docs/COMMANDS.md:53-61]()

---

## System Architecture

The system follows a three-tier design: an **Integration Layer** (MCP/CLI), a **Core Engine** (Parsing/Analysis), and a **Storage Layer** (SQLite/Vector).

"High-Level Architecture and Data Flow"
```mermaid
graph TB
    subgraph UserLayer["User Layer"]
        Developer["Developer (CLI)"]
        AI_Assistant["Claude Code / Cursor / Zed / Windsurf / Copilot"]
    end
    
    subgraph IntegrationLayer["Integration Layer (MCP)"]
        FastMCP["FastMCP Server<br/>'code_review_graph/mcp_server.py'"]
        Tools["30+ MCP Tools<br/>'detect_changes_tool', 'query_graph_tool', etc."]
        Prompts["5 MCP Prompts<br/>'review_changes', 'architecture_map', etc."]
    end
    
    subgraph CoreEngine["Core Engine"]
        CLIMain["'code_review_graph/cli.py'"]
        CodeParser["'code_review_graph/parser.py'<br/>Tree-sitter AST Parser"]
        Incremental["'code_review_graph/incremental.py'<br/>SHA-256 Change Detection"]
        Flows["'code_review_graph/flows.py'<br/>Execution Tracing"]
        Communities["'code_review_graph/communities.py'<br/>Leiden Clustering"]
    end
    
    subgraph StorageLayer["Storage Layer"]
        SQLiteDB[".code-review-graph/graph.db<br/>Nodes, Edges, FTS5 Search"]
        NetworkX["NetworkX DiGraph<br/>In-memory Cache"]
        EmbedStore["'code_review_graph/embeddings.py'<br/>Vector Store"]
    end
    
    Developer --> CLIMain
    AI_Assistant --> FastMCP
    FastMCP --> Tools
    Tools --> CodeParser
    CLIMain --> CodeParser
    CodeParser --> SQLiteDB
    Tools --> SQLiteDB
    SQLiteDB <--> NetworkX
    Tools --> EmbedStore
```
Sources: [README.md:121-124](), [pyproject.toml:27-39](), [pyproject.toml:48-50](), [docs/ROADMAP.md:53-70]()

---

## Data Flow: From Source to Context

This diagram bridges raw code files to the natural language context used by LLMs, emphasizing the transformation from file-system paths to Qualified Names (`QName`).

"Natural Language Space to Code Entity Space Mapping"
```mermaid
flowchart LR
    subgraph CodeSpace["Code Entity Space"]
        Files["Files (.py, .ts, .go, .rs, .c, .sol, .ipynb)"]
        TS_Pack["tree-sitter-language-pack"]
        QName["Qualified Name<br/>'Module.Class.method'"]
    end

    subgraph Processing["Analysis Pipeline"]
        Parser["CodeParser.parse_file()"]
        Hash["SHA-256 Hash Check"]
        BFS["BFS Impact Analysis"]
    end

    subgraph GraphSpace["Knowledge Graph (SQLite)"]
        Nodes["Nodes: Function, Class, Test"]
        Edges["Edges: CALLS, TESTED_BY"]
        FTS["FTS5 Keyword Search"]
    end

    subgraph NLSpace["Natural Language Space (LLM)"]
        Summary["Structural Summaries"]
        Savings["Token Savings Panel"]
        Context["Minimal Review Context"]
    end

    Files --> Parser
    Parser --> TS_Pack
    Parser --> QName
    QName --> Nodes
    Hash --> Nodes
    Nodes --> Edges
    Edges --> BFS
    BFS --> Savings
    Nodes --> FTS
    Savings --> Context
    Summary --> Context
    FTS --> Summary
```
Sources: [README.md:121-124](), [docs/USAGE.md:142-147](), [docs/ROADMAP.md:17-25](), [CHANGELOG.md:38-41]()

---

## Key Capabilities

### 1. Broad Language Parsing
Supports over 30 languages and formats, including Python, JavaScript, TypeScript/TSX, Go, Rust, Java, C/C++, C#, VB.NET, Ruby, Kotlin, Swift, PHP, Scala, Solidity, Dart, R, Perl, Lua/Luau, Objective-C, shell scripts, Elixir, Zig, PowerShell, Julia, ReScript, GDScript, Nix, Verilog/SystemVerilog, and SQL [docs/USAGE.md:142-145](). It also supports specialized formats like **Jupyter/Databricks Notebooks** (`.ipynb`), **Svelte/Vue SFCs**, and **Ansible playbooks** [docs/USAGE.md:144-145](). Users can add custom languages via `languages.toml` [docs/FEATURES.md:5-5]().

### 2. Incremental Updates
Uses SHA-256 hash checks to detect changes [docs/COMMANDS.md:10-10](). The system re-parses only changed files and their dependents, allowing for high-performance updates even in large projects [docs/USAGE.md:57-57](). A `code-review-graph forget` command is also available to prune specific paths without a full rebuild [CHANGELOG.md:12-18]().

### 3. Token Savings Visualization
The CLI provides a boxed **Token Savings** panel on `detect-changes --brief` and `update --brief` calls [docs/USAGE.md:140-141](). This panel compares the full-context baseline against the graph context, and can be verified against the `cl100k_base` (GPT-4) tokenizer using the `--verify` flag [docs/USAGE.md:140-141]().

### 4. Hybrid Search & Embeddings
Combines SQLite **FTS5** keyword search with optional **Vector Embeddings** (via `sentence-transformers`, OpenAI, Google Gemini, or Voyage AI) [docs/USAGE.md:84-90](), [CHANGELOG.md:7-11](). Search is identifier-aware, boosting matches for dotted names or CamelCase tokens by 2.0x [docs/FEATURES.md:26-26]().

---

## Value Proposition: Benchmark Summary

Data from the automated evaluation suite (`code-review-graph eval`) across repositories like FastAPI, HTTPX, and Next.js [docs/USAGE.md:134-138]():

| Metric | Naive Approach | Graph-Based | Improvement |
|--------|----------------|-------------|-------------|
| **Token Usage (Avg)** | Full file dumps | Structural context | **82x (Median Reduction)** |
| **Monorepo Scaling** | Scales linearly | O(Impact Radius) | **Up to 528x** |
| **Update Speed** | Full re-scan | Hash-based incremental | **Fast (<2s for delta)** |
| **Search Accuracy** | Keyword only | Hybrid (FTS5 + Vector) | **0.909 (Multi-hop)** |

Sources: [docs/USAGE.md:63-63](), [docs/USAGE.md:134-141](), [docs/ROADMAP.md:21-22](), [README.md:49-53]()

---

# Page: Getting Started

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

# Page: Installation

# Installation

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



This document provides detailed installation instructions for `code-review-graph`, covering standard package installation, platform-specific integration, and requirements for high-performance execution via `uv`.

---

## Purpose and Scope

The installation process sets up a persistent incremental knowledge graph that reduces LLM token usage by 6.8x-49x (with peaks up to 528x) through structural code analysis [README.md:49-52](), [docs/USAGE.md:63-63](). This page details:

- System requirements (Python 3.10+, `uv`/`uvx`).
- Installation via `pip` and the `code-review-graph install` command.
- Integration with Claude Code and 14+ other MCP-compatible platforms [README.md:67-89](), [docs/USAGE.md:24-43]().
- Configuration for 30+ supported languages and specialized formats like Jupyter Notebooks [docs/USAGE.md:142-147]().
- Optional dependency installation for semantic search, community detection, and architectural analysis [pyproject.toml:52-79]().

---

## Prerequisites

The system requires the following components before installation:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| **Python** | 3.10 or higher | Core runtime for the package [pyproject.toml:11](). |
| **uv** | Latest version | **Highly Recommended**. Used for portable MCP config and `uvx` execution [README.md:91](). |
| **Git** | Standard install | Required for change detection, `review-delta` workflows, and `git ls-files` indexing [README.md:49-50](). |

**Sources:** [README.md:91](), [pyproject.toml:11]()

---

## Installation Methods

`code-review-graph` can be installed as a standard Python package or run as an ephemeral tool via `uvx`.

### Natural Language to Code Entity Space: Installation Flow
The following diagram maps high-level installation actions to the underlying code entry points and configuration outputs.

```mermaid
graph TD
    subgraph "User_Actions_(Natural_Language_Space)"
        U1["'pip install code-review-graph'"]
        U2["'code-review-graph install'"]
        U3["'code-review-graph install --platform claude-code'"]
    end

    subgraph "Code_Entities_(Code_Space)"
        CLI["code_review_graph.cli:main"]
        INSTALL_CMD["cli.py: install_command"]
        UVX["uvx_execution_wrapper"]
    end

    subgraph "Configuration_Artifacts"
        MCP_JSON[".mcp.json (Claude Code)"]
        CURSOR_JSON[".cursor/mcp.json (Cursor)"]
        WIND_JSON["windsurf/mcp_config.json"]
        QWEN_JSON["~/.qwen/settings.json"]
        CODEBUDDY_SKILL["SKILL.md (CodeBuddy)"]
    end

    U1 --> CLI
    U2 --> INSTALL_CMD
    U3 --> INSTALL_CMD
    
    INSTALL_CMD --> UVX
    UVX --> MCP_JSON
    UVX --> CURSOR_JSON
    UVX --> WIND_JSON
    UVX --> QWEN_JSON
    UVX --> CODEBUDDY_SKILL

    style CLI stroke-dasharray: 5 5
    style INSTALL_CMD stroke-dasharray: 5 5
```
**Sources:** [pyproject.toml:49](), [README.md:59-89](), [docs/USAGE.md:26-43](), [CHANGELOG.md:102-103]()

### Method 1: CLI Installation (Standard)

The primary way to install and configure the tool across different environments is via `pip` (or `pipx`) followed by the `install` command [README.md:59-61]().

```bash
pip install code-review-graph
code-review-graph install
```

The `install` command performs the following:
1. **Auto-detection**: Scans for installed AI tools (Claude Code, Cursor, Windsurf, Zed, etc.) [README.md:65-69]().
2. **MCP Configuration**: Generates the appropriate JSON configuration for each platform [docs/USAGE.md:13-14]().
3. **Portability**: Uses `uvx` in the generated config if `uv` is available, ensuring the server runs in an isolated environment without manual path management [README.md:91]().
4. **Rule Injection**: Injects graph-aware instructions into platform rules [README.md:65-66]().

To target a specific platform:
```bash
code-review-graph install --platform claude-code
code-review-graph install --platform codebuddy
```

**Sources:** [README.md:59-91](), [docs/USAGE.md:7-22]()

### Method 2: uvx (No-Install)

If you have `uv` installed, you can skip the global `pip install` and run the tool directly. This is the cleanest method for maintaining an isolated environment.

```bash
uvx code-review-graph install
uvx code-review-graph build
```

**Sources:** [README.md:91]()

---

## Supported Platforms and Configurations

The `install` command detects and writes configuration files to the following locations [docs/USAGE.md:26-43]():

| Platform | Config File Path |
|----------|------------------|
| **Codex** | `~/.codex/config.toml` + `~/.codex/hooks.json` |
| **Claude Code** | `.mcp.json` + `.claude/settings.json` |
| **CodeBuddy Code** | `.mcp.json` + `CODEBUDDY.md` + `.codebuddy/skills/SKILL.md` |
| **Cursor** | `.cursor/mcp.json` |
| **Windsurf** | `~/.codeium/windsurf/mcp_config.json` |
| **Zed** | `~/Library/Application Support/Zed/settings.json` (macOS) |
| **Continue** | `~/.continue/config.json` |
| **GitHub Copilot** | `.vscode/mcp.json` |

**Sources:** [docs/USAGE.md:26-43](), [CHANGELOG.md:69-70]()

---

## Optional Dependencies

`code-review-graph` uses optional extras for advanced features like semantic search, community detection, and automated wiki generation [pyproject.toml:52-79]().

| Extra | Installation Command | Purpose |
|-------|----------------------|---------|
| **Embeddings** | `pip install "code-review-graph[embeddings]"` | Enables local `sentence-transformers` (all-MiniLM-L6-v2) for semantic search [pyproject.toml:53-56](). |
| **Communities** | `pip install "code-review-graph[communities]"` | Enables `igraph` for Leiden algorithm clustering [pyproject.toml:60-62](). |
| **Wiki** | `pip install "code-review-graph[wiki]"` | Enables `ollama` integration for automated documentation generation [pyproject.toml:67-69](). |
| **Eval** | `pip install "code-review-graph[eval]"` | Enables the benchmarking suite with matplotlib reporting [pyproject.toml:63-66](). |
| **All** | `pip install "code-review-graph[all]"` | Installs all optional features including enrichment via `jedi` [pyproject.toml:70-79](). |

**Sources:** [pyproject.toml:52-79](), [docs/USAGE.md:86-88]()

---

## Post-Installation Verification

After installation, verify the setup by checking the CLI and the MCP tools.

### 1. Verify CLI
```bash
code-review-graph --help
```
This should list core commands such as `install`, `build`, `update`, `watch`, `visualize`, `serve`, `wiki`, `detect-changes`, and `register` [pyproject.toml:49-50](), [docs/USAGE.md:53-130]().

### 2. Verify Token Savings (v2.3.5+)
You can verify the token estimation accuracy (which stays within ~1% of real GPT-4 tokens) using the `--verify` flag [docs/USAGE.md:140-141]().
```bash
code-review-graph update --brief --verify
```

### System Mapping: MCP Server to Code Tools
The following diagram bridges the high-level MCP tool names (Natural Language Space) to the internal implementation logic (Code Space).

```mermaid
graph LR
    subgraph "MCP_Tool_Name_(Natural_Language)"
        T1["build_or_update_graph_tool"]
        T2["get_impact_radius_tool"]
        T3["get_architecture_overview_tool"]
        T4["semantic_search_nodes_tool"]
        T5["detect_changes_tool"]
    end

    subgraph "Core_Implementation_(Code_Space)"
        C1["CodeParser.parse_file()"]
        C2["GraphStore.get_impact_radius()"]
        C3["Leiden_Algorithm_/_igraph"]
        C4["EmbeddingStore.search()"]
        C5["GraphStore.detect_changes()"]
    end

    T1 --> C1
    T2 --> C2
    T3 --> C3
    T4 --> C4
    T5 --> C5
```
**Sources:** [docs/USAGE.md:53-120](), [docs/COMMANDS.md:28-223](), [CHANGELOG.md:86-101]()

---

## Next Steps

1. **Build the Graph**: Run `code-review-graph build` to parse your codebase for the first time [docs/USAGE.md:53-57]().
2. **Review Changes**: Use `review-delta` or ask your assistant to "Review my recent changes" to experience structural token reduction [docs/USAGE.md:59-63]().
3. **Configure Ignore Patterns**: Use a `.code-review-graphignore` or standard git ignore mechanisms to exclude large generated files [README.md:49-50]().

**Sources:** [docs/USAGE.md:53-63](), [README.md:49-50]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [code_review_graph/cli.py](code_review_graph/cli.py)
- [code_review_graph/skills.py](code_review_graph/skills.py)
- [docs/COMMANDS.md](docs/COMMANDS.md)
- [docs/FEATURES.md](docs/FEATURES.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/USAGE.md](docs/USAGE.md)
- [tests/test_cli_reconciliation.py](tests/test_cli_reconciliation.py)
- [tests/test_skills.py](tests/test_skills.py)

</details>



**Purpose**: This guide walks you through building your first knowledge graph, running your first code review, and understanding the basic development workflow with `code-review-graph`. By the end, you will have a working graph that automatically updates as you code and provides token-optimized context to AI agents.

**Scope**: Assumes you have already installed `code-review-graph` (see [Installation](2.1)). Advanced configuration options are covered in [Configuration](2.3). For detailed command reference, see [CLI Commands](4.1) and [Claude Code Integration](4.2).

---

## Prerequisites Check

Before building your first graph, verify your environment:

```bash
# Check Python version (3.10+ required)
python3 --version

# Check that code-review-graph is installed
code-review-graph --version

# Check that uv is available (preferred for MCP config)
uv --version
```

If any of these fail, return to [Installation](2.1).

Sources: [README.md:31-31](), [README.md:91-91](), [code_review_graph/cli.py:34-39]()

---

## First-Time Setup Workflow

The following diagram shows the complete setup sequence from a fresh repository to a working graph:

**First-Time Setup: From Fresh Repository to Working Graph**

```mermaid
flowchart TD
    Start["Fresh Repository<br/>(no .code-review-graph/)"]
    
    CheckInstall{"code-review-graph<br/>installed?"}
    Install["pip install code-review-graph"]
    
    CheckMCP{"AI Platform<br/>integration?"}
    RunInstall["code-review-graph install<br/>(configures MCP)"]
    
    RestartTool["Restart AI Tool<br/>(Claude Code/Cursor/etc)"]
    
    BuildGraph["Build Initial Graph<br/>CLI: code-review-graph build<br/>OR AI: 'Build the graph'"]
    
    subgraph "Build Process"
        Scan["Scan repository<br/>apply .code-review-graphignore"]
        Parse["Tree-sitter parse<br/>~10s per 500 files"]
        Store["Store in GraphStore<br/>.code-review-graph/graph.db"]
    end
    
    GraphReady["Graph Ready<br/>Auto-updates on edit/commit"]
    
    UseGraph["Use in AI Assistant<br/>/review-delta<br/>/review-pr"]
    
    Start --> CheckInstall
    CheckInstall -->|No| Install
    CheckInstall -->|Yes| CheckMCP
    Install --> CheckMCP
    
    CheckMCP -->|Yes| RunInstall
    CheckMCP -->|No| BuildGraph
    RunInstall --> RestartTool
    RestartTool --> BuildGraph
    
    BuildGraph --> Scan
    Scan --> Parse
    Parse --> Store
    Store --> GraphReady
    
    GraphReady --> UseGraph
```

Sources: [README.md:59-65](), [docs/USAGE.md:8-13](), [docs/USAGE.md:53-57](), [code_review_graph/cli.py:122-124]()

---

## Step 1: Build Your First Graph

### Option A: Using Claude Code (Recommended)

If you have configured the MCP server:

1. Open your project in Claude Code.
2. In the chat, type:

```
Build the code review graph for this project
```

Claude will invoke the `build_or_update_graph_tool(full_rebuild=True)` for first-time setup.

### Option B: Using CLI

If you prefer the command line:

```bash
# Navigate to your project root
cd /path/to/your/project

# Build the graph
code-review-graph build
```

**Expected Output:**
The CLI will display progress information. Initial builds take approximately 10 seconds for a 500-file project.

This creates `.code-review-graph/graph.db` in your repository root. The location is determined by the `GraphStore` which ensures the directory and a `.gitignore` are present.

**What Happens During Build:**

```mermaid
flowchart LR
    subgraph "Input: Your Codebase"
        Files["Source Files<br/>.py, .ts, .js, .go, etc."]
        Ignore[".code-review-graphignore<br/>DEFAULT_IGNORE_PATTERNS"]
    end
    
    subgraph "build command"
        Collect["get_all_tracked_files()<br/>git ls-files"]
        FilterIgnore["_should_ignore()<br/>apply ignore patterns"]
        ParseFile["CodeParser.parse_file()<br/>Tree-sitter AST extraction"]
        Extract["Node/Edge extraction<br/>File, Class, Function"]
    end
    
    subgraph "GraphStore Output"
        NodesTable["nodes table<br/>qualified_name, kind,<br/>file_path, line_range"]
        EdgesTable["edges table<br/>source, target, kind<br/>(CALLS, IMPORTS)"]
        Meta["metadata table<br/>last_updated,<br/>schema_version"]
    end
    
    Files --> Collect
    Ignore --> FilterIgnore
    Collect --> FilterIgnore
    FilterIgnore --> ParseFile
    ParseFile --> Extract
    Extract --> NodesTable
    Extract --> EdgesTable
    Extract --> Meta
```

Sources: [README.md:62-63](), [README.md:115-115](), [docs/USAGE.md:53-57](), [code_review_graph/cli.py:124-124](), [docs/COMMANDS.md:28-35]()

---

## Step 2: Run Your First Code Review

After building the graph, make some changes to your code.

### Using Claude Code

In Claude Code chat, use the slash command:

```
/code-review-graph:review-delta
```

This invokes the review workflow, which:
1. Calls `build_or_update_graph_tool()` to ensure the graph is current.
2. Calls `detect_changes_tool()` or `get_review_context_tool()` to extract changed files and their blast radius.
3. Returns a compact review context with `context_savings` metadata.

**Sample Review Context Components:**
- **Changed files**: Detected via `git diff` using `get_changed_files()`.
- **Impacted nodes**: Blast radius (callers, dependents, tests) calculated via `get_impact_radius_tool`.
- **Risk Scoring**: High/Medium/Low priority items surfaced by `detect_changes_tool`.
- **Token Savings**: Estimated tokens saved compared to full context, reported in a "Token Savings" panel.

### Using CLI

To see the impact analysis with risk scoring without an AI chat:

```bash
# Analyze changes since last commit with brief summary
code-review-graph detect-changes --brief
```

**Review Workflow Diagram:**

```mermaid
sequenceDiagram
    participant User as Developer
    participant Claude as Claude Code
    participant Tool1 as get_review_context_tool
    participant Tool2 as build_or_update_graph_tool
    participant DB as GraphStore<br/>graph.db
    
    User->>Claude: /review-delta
    Claude->>Tool2: build_or_update_graph_tool()
    Tool2->>DB: Update changed nodes
    DB-->>Tool2: Success
    
    Claude->>Tool1: get_review_context_tool()
    Tool1->>DB: query nodes/edges
    DB-->>Tool1: node metadata & relationships
    
    Tool1-->>Claude: source snippets<br/>+ context_savings
    
    Claude-->>User: AI-generated review
```

Sources: [docs/USAGE.md:61-63](), [docs/USAGE.md:108-112](), [docs/USAGE.md:134-141](), [docs/COMMANDS.md:12-16](), [docs/COMMANDS.md:214-224](), [code_review_graph/cli.py:130-130]()

---

## Step 3: Understanding Auto-Updates

The graph keeps itself current through manual updates or automatic hooks.

### Mechanism 1: Manual Incremental Updates

```bash
# Update changed files only
code-review-graph update --brief
```

### Mechanism 2: Automatic Hooks

If you installed via `code-review-graph install`, hooks are configured to trigger updates automatically.

| Hook Event | Action | Trigger |
|------------|--------|---------|
| `SessionStart` | `code-review-graph status` | AI session starts |
| `PostEdit` | `code-review-graph update` | After file edits (Claude Code/Cursor) |
| `PostGit` | `code-review-graph update` | After git operations |

**Incremental Update Process:**

```mermaid
flowchart TD
    Trigger["File Edit or Git Commit"]
    
    subgraph "Incremental Logic"
        GitDiff["get_changed_files()<br/>git diff --name-only"]
        HashCheck["SHA-256 check<br/>detect actual content change"]
        ParseChanged["CodeParser.parse_file()<br/>only changed files"]
        UpdateDB["Atomic SQLite update<br/>find_dependents cascade"]
    end
    
    GraphCurrent["graph.db updated<br/><2 seconds"]
    
    Trigger --> GitDiff
    GitDiff --> HashCheck
    HashCheck --> ParseChanged
    ParseChanged --> UpdateDB
    UpdateDB --> GraphCurrent
```

Sources: [README.md:115-115](), [docs/USAGE.md:13-13](), [docs/FEATURES.md:18-21](), [code_review_graph/cli.py:125-126]()

---

## Step 4: Verify Graph Status

Check that your graph is populated and healthy:

```bash
# List graph statistics
code-review-graph status
```

**Expected Output:**
The status command displays node/edge counts, languages detected, and the last update time.

Sources: [code_review_graph/cli.py:127-127](), [docs/USAGE.md:51-57](), [tests/test_cli_reconciliation.py:58-93]()

---

## Step 5: Explore Optional Features

### Visualization
Generate an interactive HTML graph to explore your codebase structure visually:
```bash
code-review-graph visualize
open .code-review-graph/graph.html
```
Sources: [docs/USAGE.md:77-82](), [code_review_graph/cli.py:128-128]()

### Watch Mode
Keep the graph updated in real-time as you save files:
```bash
code-review-graph watch
```
Sources: [docs/USAGE.md:71-75](), [code_review_graph/cli.py:126-126]()

### Semantic Search
Enable vector-based search (requires `embeddings` extra):
```bash
pip install "code-review-graph[embeddings]"
# Then use embed_graph_tool to compute vectors
code-review-graph build --embedding-provider local --embedding-model all-MiniLM-L6-v2
```
Sources: [docs/USAGE.md:84-101](), [code_review_graph/cli.py:124-124](), [docs/COMMANDS.md:104-110]()

---

## Troubleshooting First Build

| Issue | Potential Cause | Solution |
|-------|-----------------|----------|
| **0 files parsed** | Ignore patterns | Check your `.gitignore` or custom `.code-review-graphignore` file. |
| **MCP server not found** | Tool configuration | Restart your editor/AI tool after running `install`. [README.md:65-65]() |
| **Missing Nodes** | Unsupported language | Verify your language is in the supported list (30+). [docs/USAGE.md:144-147]() |
| **DB Lock** | Concurrent builds | SQLite WAL mode handles most, but only one full build should run at a time. |

Sources: [README.md:65-65](), [docs/USAGE.md:144-147](), [docs/FEATURES.md:40-41]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code_review_graph/cli.py](code_review_graph/cli.py)
- [code_review_graph/incremental.py](code_review_graph/incremental.py)
- [code_review_graph/skills.py](code_review_graph/skills.py)
- [tests/test_cli_reconciliation.py](tests/test_cli_reconciliation.py)
- [tests/test_incremental.py](tests/test_incremental.py)
- [tests/test_skills.py](tests/test_skills.py)

</details>



This page explains all configuration files used by code-review-graph, including `.mcp.json`, `.code-review-graphignore`, ignore patterns, and customization options via automated hooks and skills.

---

## Configuration Files Overview

`code-review-graph` uses several configuration files to manage MCP server registration, file indexing, and automated workflows. The system is designed to be "zero-config" by default, auto-detecting project roots and version control systems.

### System Configuration Flow

The following diagram illustrates how configuration files and environment variables influence the system components like `CodeParser` and `GraphStore`.

```mermaid
graph TB
    subgraph "Natural Language Space (User Intent)"
        ConfigIntent["User Configuration<br/>(CLI / Env Vars)"]
        IgnoreIntent["Exclusion Rules<br/>(.gitignore / .crgignore)"]
    end

    subgraph "Code Entity Space (System Implementation)"
        [".mcp.json"] -- "Defines Server" --> FastMCP["FastMCP Server Instance"]
        [".code-review-graphignore"] -- "Parsed by" --> LoadIgnore["_load_ignore_patterns"]
        ["CRG_DATA_DIR"] -- "Overrides" --> GetDataDir["get_data_dir"]
        ["CRG_PARSE_WORKERS"] -- "Configures" --> Incr["incremental.py"]
    end

    subgraph "Storage & Execution"
        GetDataDir --> GraphDB["GraphStore (SQLite)"]
        LoadIgnore --> ShouldIgnore["_should_ignore"]
        Incr --> WorkerPool["ProcessPoolExecutor / ThreadPoolExecutor"]
    end

    ConfigIntent --> [".mcp.json"]
    ConfigIntent --> ["CRG_DATA_DIR"]
    IgnoreIntent --> [".code-review-graphignore"]
```

**Sources:** [code_review_graph/skills.py:130-210](), [code_review_graph/incremental.py:25-71](), [code_review_graph/cli.py:55-59]()

---

## MCP Server Configuration

The MCP (Model Context Protocol) configuration allows AI tools like Claude Code, Cursor, and Windsurf to communicate with the graph engine.

### Platform Support Matrix

The `install_platform_configs` function detects and configures various IDEs and agents using the `PLATFORMS` registry [code_review_graph/skills.py:130-210]().

| Platform | Config File Path | Key | Format |
| :--- | :--- | :--- | :--- |
| **Claude Code** | `.mcp.json` | `mcpServers` | Object |
| **Cursor** | `.cursor/mcp.json` | `mcpServers` | Object |
| **Windsurf** | `~/.codeium/windsurf/mcp_config.json` | `mcpServers` | Object |
| **Zed** | `~/Library/Application Support/Zed/settings.json` | `context_servers` | Object |
| **Continue** | `~/.continue/config.json` | `mcpServers` | Array |
| **OpenCode** | `opencode.jsonc` | `mcp` | Object |

**Sources:** [code_review_graph/skills.py:130-210]()

### Server Launch Detection

The `_detect_serve_command` function determines how to invoke the server based on the environment [code_review_graph/skills.py:263-300]():
1. **Poetry**: If `POETRY_ACTIVE` is set or `VIRTUAL_ENV` contains "pypoetry", it uses `poetry run code-review-graph serve` [code_review_graph/skills.py:222-243]().
2. **uv project**: If `uv.lock` is found in an ancestor directory of the interpreter, it uses `uv run code-review-graph serve` [code_review_graph/skills.py:245-260]().
3. **uvx**: If `uv` is on PATH, it defaults to the global tool runner `uvx code-review-graph serve` [code_review_graph/skills.py:277-279]().
4. **Python**: Absolute fallback using `sys.executable -m code_review_graph serve` [code_review_graph/skills.py:284-293]().

---

## Ignore Patterns Configuration

`code-review-graph` filters files during the indexing process to prevent bloat and improve performance. Binary files, generated files, and patterns in `.code-review-graphignore` are skipped.

### Default Ignore Patterns

The system includes a robust list of `DEFAULT_IGNORE_PATTERNS` [code_review_graph/incremental.py:161-210](). These cover:
- **Environment**: `node_modules`, `.venv`, `venv`, `__pycache__`.
- **Build Artifacts**: `/dist/**`, `/build/**`, `/target/**`, `/bin/**`, `/obj/**`.
- **Language Specific**: `.gradle`, `.pub-cache`, `vendor/` (PHP), `cdk.out`.
- **VCS**: `.git`, `.svn`.

### Custom Ignore Patterns (`.code-review-graphignore`)

The `_load_ignore_patterns` function looks for a `.code-review-graphignore` file in the repository root [code_review_graph/incremental.py:213-230](). If found, these patterns are appended to the default list and used by `_should_ignore` to filter the file list during `full_build` or `incremental_update` [code_review_graph/incremental.py:233-265]().

---

## Claude Code Integration Configuration

Running `code-review-graph install` (or `init`) sets up specific integration points for Claude Code [code_review_graph/cli.py:4-5]().

### 1. Agent Skills
The system generates markdown files in `.claude/skills/` that define agent behaviors for structural analysis [code_review_graph/skills.py:303-316]().
- **debug-issue**: Guides the agent to use the graph to trace bugs [code_review_graph/skills.py:309-309]().
- **explore-codebase**: Instructions for high-level architectural discovery [code_review_graph/skills.py:310-310]().
- **refactor-safely**: Uses impact analysis to validate changes [code_review_graph/skills.py:311-311]().
- **review-changes**: Defines a token-efficient workflow using `get_review_context_tool` [code_review_graph/skills.py:312-312]().

### 2. Automated Hooks
The configuration system supports generating hooks for platforms like Codex and Cursor to maintain graph state [code_review_graph/skills.py:397-445]().

```mermaid
graph TD
    subgraph "CLI Execution"
        Install["code-review-graph install"]
        Update["code-review-graph update"]
    end

    subgraph "Automation Entities"
        GitHook["post-commit / post-checkout / post-merge"]
        CodexHooks["generate_codex_hooks_config"]
        CursorHooks["generate_cursor_hooks_config"]
    end

    subgraph "Triggers"
        FSWatch["watchdog.Observer"]
    end

    Install --> GitHook
    Install --> CodexHooks
    Install --> CursorHooks
    Update --> FSWatch
```

**Sources:** [code_review_graph/skills.py:397-445](), [code_review_graph/incremental.py:1085-1120]()

- **Git Hooks**: `install_git_hook` sets up shell scripts in `.git/hooks/` to trigger `code-review-graph update` on checkout, commit, and merge events [code_review_graph/skills.py:476-512]().
- **Watch Mode**: `code-review-graph watch` uses `watchdog` to monitor the filesystem and trigger `incremental_update` after a debounce period [code_review_graph/incremental.py:1123-1165]().

### 3. Documentation Injection
The `inject_claude_md` function modifies `CLAUDE.md` to include instructions for the agent to prefer graph-powered tools over manual file scanning, specifically adding a "Code Review Graph" section [code_review_graph/skills.py:343-376]().

---

## CLI Customization Options

The CLI supports several flags for customizing runtime behavior [code_review_graph/cli.py:4-27]().

| Command | Option | Purpose |
| :--- | :--- | :--- |
| `serve` | `--http` | Starts the MCP server on a local HTTP port (default 5555) instead of stdio [code_review_graph/cli.py:12-12](). |
| `build` / `update` | `--base <ref>` | Specifies the git base (e.g., `main`) for calculating diffs and impact [code_review_graph/cli.py:7-8](). |
| `daemon` | `start` | Manages the multi-repo watch daemon in the background [code_review_graph/cli.py:20-20](). |
| `forget` | `PATH` | Manually removes specific files or directories from the graph [code_review_graph/cli.py:9-9](). |

**Sources:** [code_review_graph/cli.py:1-140]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [code_review_graph/graph.py](code_review_graph/graph.py)
- [code_review_graph/parser.py](code_review_graph/parser.py)
- [docs/COMMANDS.md](docs/COMMANDS.md)
- [docs/FEATURES.md](docs/FEATURES.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/USAGE.md](docs/USAGE.md)
- [tests/fixtures/sample.swift](tests/fixtures/sample.swift)
- [tests/test_graph.py](tests/test_graph.py)
- [tests/test_multilang.py](tests/test_multilang.py)
- [tests/test_parser.py](tests/test_parser.py)

</details>



This page explains the fundamental concepts behind `code-review-graph`: how it represents code as a structural knowledge graph, achieves significant token reduction through targeted impact analysis, and parses 30+ languages into a unified schema.

For detailed information about the graph schema and qualified names, see [Knowledge Graph Architecture](#3.1). For benchmark data and optimization techniques, see [Token Optimization Strategy](#3.2). For language-specific parsing details and Tree-sitter integration, see [Multi-Language Support](#3.3).

---

## Knowledge Graph Fundamentals

`code-review-graph` transforms source code into a directed graph where nodes represent code entities and edges represent relationships. This structure enables querying specific subsets of a codebase rather than reading entire files.

### Node Types

The system extracts primary types of nodes, defined in the `NodeInfo` dataclass [code_review_graph/parser.py:21-21]():

| Node Type | Description | Example `qualified_name` |
|-----------|-------------|--------------------------|
| `File` | Source file container | `src/auth/login.py` |
| `Class` | Class, interface, or struct | `src/auth/login.py::AuthService` |
| `Function` | Function, method, or procedure | `src/auth/login.py::AuthService.authenticate` |
| `Type` | Type alias or interface | `src/types.ts::UserCredentials` |
| `Test` | Test function or test class | `tests/test_auth.py::test_login_success` |

Each node is identified by a unique `qualified_name` that combines the file path with the entity's hierarchy. Stored identities always use forward slashes for cross-platform consistency [code_review_graph/graph.py:57-67]().

**Sources:** [code_review_graph/parser.py:21-21](), [code_review_graph/graph.py:75-92](), [code_review_graph/graph.py:57-67]()

### Edge Types

Relationships between nodes are captured as edges, defined in the `EdgeInfo` dataclass:

| Edge Type | Description | Example |
|-----------|-------------|---------|
| `CALLS` | Function or method invocation | `login()` → `validate_password()` |
| `IMPORTS_FROM` | Module or file import | `auth.py` → `crypto.py` |
| `INHERITS` | Class inheritance or implementation | `AdminUser` → `BaseUser` |
| `IMPLEMENTS` | Interface implementation | `InMemoryRepo` → `UserRepository` |
| `CONTAINS` | Parent-child containment | `AuthService` → `authenticate()` |
| `TESTED_BY` | Test coverage relationship | `login()` → `test_login()` |
| `REFERENCES` | Bare identifier reference | `executor.submit(callback)` |

**Sources:** [code_review_graph/graph.py:3-5](), [code_review_graph/graph.py:94-105](), [tests/test_multilang.py:34-45](), [tests/test_multilang.py:65-84]()

### Graph Storage Schema

The storage layer uses SQLite in WAL mode for performance [code_review_graph/graph.py:196-196]().

Title: SQLite Knowledge Graph Schema
```mermaid
erDiagram
    "nodes" {
        integer id PK
        text kind "File, Class, Function, Type, Test"
        text name
        text qualified_name UK "Unique identifier"
        text file_path
        integer line_start
        integer line_end
        text language
        text parent_name
        text params
        text return_type
        text modifiers
        integer is_test
        text file_hash "SHA-256 for incremental updates"
        text extra "JSON metadata"
    }
    
    "edges" {
        integer id PK
        text kind "CALLS, IMPORTS_FROM, etc."
        text source_qualified FK "References nodes.qualified_name"
        text target_qualified FK "References nodes.qualified_name"
        text file_path
        integer line
        text extra "JSON metadata"
    }
    
    "metadata" {
        text key PK
        text value
    }
    
    "nodes" ||--o{ "edges" : "source_qualified"
    "nodes" ||--o{ "edges" : "target_qualified"
```

**Sources:** [code_review_graph/graph.py:74-121](), [code_review_graph/graph.py:196-196]()

---

## Token Optimization Through Graph Queries

The core value proposition is replacing "read all files" with "query the graph for the blast radius."

### The Blast Radius Concept

When a file changes, the graph traces every caller, dependent, and test that could be affected. This is the "blast radius". The system uses a Breadth-First Search (BFS) traversal via `NetworkX` to compute this radius [code_review_graph/graph.py:21-36]().

Title: Natural Language to Graph Traversal Mapping
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        UQ["User: Review recent changes to sample_go.go"]
    end

    subgraph "Code_Entity_Space"
        direction TB
        F1["Node: File(sample_go.go)"]
        F1 -- "CONTAINS" --> FN1["Node: Function(CreateUser)"]
        FN1 -- "CALLS" --> FN2["Node: Function(NewInMemoryRepo)"]
        T1["Node: Test(test_finds_functions)"] -- "CALLS" --> FN1
    end

    UQ --> F1
    F1 -.-> FN1
    FN1 -.-> T1
    FN1 -- "Include in Context" --> LLM["LLM Prompt"]
    T1 -- "Include in Context" --> LLM
```

**Sources:** [code_review_graph/graph.py:21-36](), [tests/test_multilang.py:15-32](), [docs/USAGE.md:60-63]()

### Structural Summaries

Instead of sending full source code for every related file, the system generates a compact structural summary. This summary includes entity signatures and dependency chains, achieving significant context reduction.

**Benchmark Data (Reduction):**
*   **Median:** 65x fewer tokens per question [docs/USAGE.md:63-63]()
*   **Range:** 6.8x–49x reduction reported for large frameworks like FastAPI and Next.js [README.md:49-52]()

**Sources:** [README.md:49-52](), [docs/USAGE.md:63-63](), [docs/ROADMAP.md:80-81]()

---

## Parsing Architecture and Language Support

The system uses `Tree-sitter` to extract code entities from 30+ programming languages and specialized formats [docs/USAGE.md:142-147]().

### Tree-sitter Integration

The `CodeParser` class handles multi-language detection and AST traversal [code_review_graph/parser.py:1-5](). It maps file extensions to languages and handles complex scenarios like shebang detection for extension-less scripts [tests/test_parser.py:26-39]().

Title: Parsing Pipeline from Source to Graph
```mermaid
graph TD
    subgraph "Input_Source_Files"
        S1["sample_rust.rs"]
        S2["sample_go.go"]
        S3["SampleJava.java"]
    end

    subgraph "code_review_graph/parser.py"
        direction TB
        DET["CodeParser.detect_language()"]
        EXT["CodeParser.parse_file()"]
    end

    subgraph "Unified_Graph_Nodes"
        N1["NodeInfo(kind='File')"]
        N2["NodeInfo(kind='Class')"]
        N3["NodeInfo(kind='Function')"]
    end

    S1 --> DET
    S2 --> DET
    S3 --> DET
    DET --> EXT
    EXT --> N1
    EXT --> N2
    EXT --> N3
```

**Sources:** [code_review_graph/parser.py:1-5](), [tests/test_parser.py:17-25](), [tests/test_multilang.py:86-107]()

### Supported Languages and Formats

*   **30+ Languages:** Python, JS/TS/JSX/TSX, Go, Rust, Java, C/C++, C#, VB.NET, Ruby, Kotlin, Swift, PHP, Scala, Solidity, Vue, Dart, R, Perl, Lua, Luau, Zig, PowerShell, Julia, Svelte, Elixir, GDScript, Nix, Verilog, SQL, Terraform, Ansible [docs/USAGE.md:142-144]().
*   **Notebooks:** Support for `.ipynb` (Jupyter) and Databricks notebooks, including cell indexing [code_review_graph/parser.py:46-50]().
*   **Specialized:** Extension-less scripts are detected via shebang analysis for common interpreters like bash, Node, and Python [tests/test_parser.py:34-71]().

**Sources:** [docs/USAGE.md:142-147](), [code_review_graph/parser.py:46-50](), [tests/test_parser.py:34-71]()

---

# Page: Knowledge Graph Architecture

# Knowledge Graph Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code_review_graph/graph.py](code_review_graph/graph.py)
- [docs/architecture.md](docs/architecture.md)
- [docs/schema.md](docs/schema.md)
- [tests/test_graph.py](tests/test_graph.py)

</details>



This document describes the core data model of the `code-review-graph` system: the graph schema, node types, edge types, qualified name conventions, and storage implementation. This architecture enables token-efficient code analysis by representing code structure as a queryable graph rather than raw text files.

---

## Graph Schema Overview

The knowledge graph represents code structure using a directed graph with typed nodes and edges. Each node represents a code entity (file, class, function, etc.), and each edge represents a relationship between entities (calls, imports, inheritance, etc.).

**Schema Design - Entity-Relationship View**

```mermaid
erDiagram
    "File" ||--o{ "Class" : "CONTAINS"
    "File" ||--o{ "Function" : "CONTAINS"
    "Class" ||--o{ "Function" : "CONTAINS"
    "Class" ||--o{ "Class" : "CONTAINS (nested)"
    "Function" ||--o{ "Function" : "CALLS"
    "Class" ||--o{ "Class" : "INHERITS"
    "Class" ||--o{ "Class" : "IMPLEMENTS"
    "File" ||--o{ "File" : "IMPORTS_FROM"
    "Function" ||--o{ "Test" : "TESTED_BY"
    "Class" ||--o{ "Test" : "TESTED_BY"
    "Endpoint" ||--o{ "Function" : "HANDLES"
    "ConfigProperty" ||--o{ "Class" : "DEPENDS_ON_CONFIG"
    
    "File" {
        string qualified_name PK
        string file_path
        int line_start
        int line_end
        string language
        string file_hash
    }
    
    "Class" {
        string qualified_name PK
        string name
        string file_path
        int line_start
        int line_end
        string language
        string parent_name
    }
    
    "Function" {
        string qualified_name PK
        string name
        string file_path
        int line_start
        int line_end
        string language
        string parent_name
        string params
        string return_type
        bool is_test
    }
```

**Sources:** [code_review_graph/graph.py:74-105](), [docs/schema.md:5-116](), [docs/schema.md:62-70]()

---

## Node Types

The graph recognizes fundamental node types, each representing a distinct code entity. All nodes are stored in the `nodes` table and identified by a unique `qualified_name`.

### Node Type Definitions

| Kind | Description | Qualified Name Pattern | Example |
|------|-------------|------------------------|---------|
| `File` | A source code file | `{file_path}` | `src/auth/login.py` |
| `Class` | Class, interface, struct, or enum declaration | `{file_path}::{class_name}` | `src/auth/login.py::LoginHandler` |
| `Function` | Function or method (non-test) | `{file_path}::{class}.{method}` or `{file_path}::{function}` | `src/auth/login.py::LoginHandler.validate` |
| `Type` | Type alias or interface (language-specific) | `{file_path}::{type_name}` | `src/types.ts::UserConfig` |
| `Test` | Test function or method | `{file_path}::{class}.{test_method}` or `{file_path}::{test_function}` | `tests/test_auth.py::test_login_success` |
| `Endpoint` | Routed entry point (Spring mappings) | Synthesized QName | `/api/v1/login` |
| `ConfigProperty` | Externalized configuration key | Property Key | `spring.datasource.url` |

### Node Attributes

The `GraphNode` dataclass and corresponding `nodes` table store these attributes:

```mermaid
classDiagram
    class GraphNode {
        +int id
        +str kind
        +str name
        +str qualified_name
        +str file_path
        +int line_start
        +int line_end
        +str language
        +Optional~str~ parent_name
        +Optional~str~ params
        +Optional~str~ return_type
        +bool is_test
        +Optional~str~ file_hash
        +dict extra
    }
    
    class NodeInfo {
        +str kind
        +str name
        +str file_path
        +int line_start
        +int line_end
        +str language
        +Optional~str~ parent_name
        +Optional~str~ params
        +Optional~str~ return_type
        +Optional~str~ modifiers
        +bool is_test
        +dict extra
    }
    
    NodeInfo --|> GraphNode : "parsed then stored as"
```

**Attribute Details:**

- **`id`**: Auto-incrementing integer primary key [code_review_graph/graph.py:76]()
- **`kind`**: Entity type (File, Class, Function, Type, Test, Endpoint, etc.) [code_review_graph/graph.py:77]()
- **`name`**: Simple identifier name [code_review_graph/graph.py:78]()
- **`qualified_name`**: Unique identifier following standard patterns [code_review_graph/graph.py:79]()
- **`file_path`**: Path to the source file [code_review_graph/graph.py:80]()
- **`line_start`**, **`line_end`**: Location in source file [code_review_graph/graph.py:81-82]()
- **`language`**: Source language (e.g., `python`, `typescript`) [code_review_graph/graph.py:83]()
- **`parent_name`**: Enclosing scope (e.g., Class for a method) [code_review_graph/graph.py:84]()
- **`is_test`**: Boolean flag for test entities [code_review_graph/graph.py:88]()
- **`file_hash`**: SHA-256 hash used for incremental update detection [code_review_graph/graph.py:89]()

**Sources:** [code_review_graph/graph.py:74-92](), [code_review_graph/graph.py:125-139](), [docs/schema.md:5-61]()

---

## Edge Types

Edges represent directed relationships between nodes. All edges are stored in the `edges` table with `source_qualified` and `target_qualified` identifiers.

### Edge Type Catalog

| Edge Kind | Source → Target | Description |
|-----------|----------------|-------------|
| `CONTAINS` | File/Class → Class/Function | Structural containment |
| `CALLS` | Function → Function | Function invocation |
| `IMPORTS_FROM` | File → File/Module | Import dependency |
| `INHERITS` | Class → Class | Class inheritance |
| `IMPLEMENTS` | Class → Interface | Interface implementation |
| `TESTED_BY` | Function/Class → Test | Relationship between code and its tests |
| `DEPENDS_ON` | Node → Node | Generic dependency |
| `REFERENCES` | Node → Node | Symbolic reference |
| `INJECTS` | Node → Node | Dependency injection (Spring) |
| `HANDLES` | Endpoint → Function | Web request routing |
| `TRIGGERS` | Scheduler → Function | Scheduled task invocation |

**Sources:** [code_review_graph/graph.py:94-105](), [docs/schema.md:71-153]()

---

## Qualified Names

Qualified names (QNames) serve as the primary key for nodes and the foreign key for edges. They uniquely identify code entities across the entire codebase.

### Qualification Logic

The system generates qualified names to ensure uniqueness across files and nested structures. Stored identities use POSIX-normalized forward slashes even on Windows [code_review_graph/graph.py:57-67]().

```mermaid
flowchart TD
    "NodeInfo" --> "CheckKind"{"Node kind?"}
    
    "CheckKind" -->|"File"| "FileQN"["qualified_name = file_path"]
    
    "CheckKind" -->|"Other"| "HasParent"{"Has parent_name?"}
    
    "HasParent" -->|"Yes (method/nested)"| "MethodQN"["qualified_name = file_path::parent_name.name"]
    
    "HasParent" -->|"No (top-level)"| "TopLevelQN"["qualified_name = file_path::name"]
    
    "FileQN" --> "Store"["Store in nodes table"]
    "MethodQN" --> "Store"
    "TopLevelQN" --> "Store"
```

**Code Entity Space Examples:**

| Entity Type | Code Identifier | Qualified Name (Identifier) |
|-------------|-----------------|-----------------------------|
| File | `auth.py` | `src/auth.py` |
| Class | `class AuthService` | `src/auth.py::AuthService` |
| Method | `def login(self)` | `src/auth.py::AuthService.login` |
| Function | `def main()`| `src/main.py::main` |

**Sources:** [code_review_graph/graph.py:57-67](), [docs/schema.md:155-171](), [tests/test_graph.py:76-95]()

---

## Storage Schema

The graph is persisted in a SQLite database. The system uses Write-Ahead Logging (WAL) mode to allow concurrent read access during background updates [code_review_graph/graph.py:196]().

### Database Schema

**Tables and Indexes**

```mermaid
erDiagram
    "nodes" ||--o{ "edges" : "source_qualified"
    "nodes" ||--o{ "edges" : "target_qualified"
    
    "nodes" {
        INTEGER id PK
        TEXT kind
        TEXT name
        TEXT qualified_name UNIQUE
        TEXT file_path
        INTEGER line_start
        INTEGER line_end
        TEXT language
        TEXT parent_name
        TEXT params
        TEXT return_type
        INTEGER is_test
        TEXT file_hash
        REAL updated_at
    }
    
    "edges" {
        INTEGER id PK
        TEXT kind
        TEXT source_qualified
        TEXT target_qualified
        TEXT file_path
        INTEGER line
        REAL updated_at
    }
```

**Sources:** [code_review_graph/graph.py:74-121](), [docs/schema.md:173-205]()

---

## Graph Traversal and Impact Analysis

The `GraphStore` maintains an in-memory NetworkX `DiGraph` cache for high-performance graph algorithms [code_review_graph/graph.py:208]().

### Impact Radius Algorithm

The impact radius analysis identifies the "blast radius" of a change by traversing edges.

1.  **Seed Nodes**: Identify nodes modified in the current change (e.g., a function in `auth.py`).
2.  **Expansion**: BFS outward from seeds following forward and reverse edges.
3.  **Scoring**: Uses weighted best-path scores per node (kind weight × depth decay) [docs/architecture.md:65-67]().
4.  **Depth Control**: Traversal stops at `MAX_IMPACT_DEPTH` (default 2) [code_review_graph/graph.py:34]().

**Bridge: Natural Language to Code Entity Space**

```mermaid
flowchart LR
    subgraph "Natural Language (User Intent)"
    "Q1"["Which tests cover the AuthService login logic?"]
    end

    subgraph "Code Entity Space (Graph Store)"
    "N1"["src/auth.py::AuthService.login"]
    "N2"["src/controllers/auth_controller.py::login_handler"]
    "N3"["tests/test_auth.py::test_login_success"]
    
    "N2" -- "CALLS" --> "N1"
    "N1" -- "TESTED_BY" --> "N3"
    end

    "Q1" --> "N1"
    "N1" --> "N3"
    "N3" --> "Impact Result"
```

**Sources:** [code_review_graph/graph.py:21-36](), [docs/architecture.md:111-122](), [docs/schema.md:118-125]()

---

# Page: Token Optimization Strategy

# Token Optimization Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [code_review_graph/tools/query.py](code_review_graph/tools/query.py)
- [diagrams/diagram1_before_vs_after.png](diagrams/diagram1_before_vs_after.png)
- [diagrams/diagram3_blast_radius.png](diagrams/diagram3_blast_radius.png)
- [diagrams/diagram4_incremental_update.png](diagrams/diagram4_incremental_update.png)
- [diagrams/diagram5_benchmark_board.png](diagrams/diagram5_benchmark_board.png)
- [diagrams/diagram6_monorepo_funnel.png](diagrams/diagram6_monorepo_funnel.png)
- [docs/COMMANDS.md](docs/COMMANDS.md)
- [docs/FEATURES.md](docs/FEATURES.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/USAGE.md](docs/USAGE.md)
- [tests/test_agent_transparency.py](tests/test_agent_transparency.py)
- [tests/test_tools.py](tests/test_tools.py)

</details>



## Purpose and Scope

This page explains how `code-review-graph` achieves **6.8x to 49x token reduction** (and up to **528x** in specific benchmarks) compared to traditional code review and AI-assisted coding approaches. It documents the blast-radius analysis algorithm, structural summary generation, and benchmarked performance across real-world repositories like `httpx`, `FastAPI`, and `Next.js`.

For implementation details of the MCP tools that expose this functionality, see [5. MCP Tools Reference](). For usage patterns in code review workflows, see [4.3. Code Review Workflows](). For the underlying graph schema that enables these optimizations, see [3.1. Knowledge Graph Architecture]().

**Sources:** [README.md:49-53](), [README.md:120-125](), [docs/USAGE.md:63-65]()

---

## The Core Problem: Token Waste

Traditional AI-assisted code review follows a wasteful pattern where tools re-read large parts of the codebase on review tasks [README.md:49-50]().

| Approach | Strategy | Token Usage | Limitation |
|----------|----------|-------------|------------|
| **Naive** | Read all changed files + git diff | 5,000-20,000 tokens per review | Misses dependencies and callers |
| **Conservative** | Read all changed files + all imported files | 50,000-700,000 tokens per review | Exceeds context windows, slow, expensive |
| **Graph-Based** | BFS traversal to 2-hop neighbors + structural summary | 450-4,500 tokens per review | Requires graph infrastructure |

The graph-based approach replaces **reading entire source files** with **querying relationships** and **generating structural summaries** [README.md:124-125]().

**Sources:** [README.md:49-53](), [README.md:120-125](), [docs/USAGE.md:63-65]()

---

## Blast-Radius Analysis: The Core Technique

### Algorithm Overview

Blast-radius analysis identifies the **minimal subgraph** of code entities affected by a change using bidirectional breadth-first search (BFS). When a file changes, the graph traces every caller, dependent, and test that could be affected [README.md:124-125]().

Title: Bidirectional BFS Traversal for Impact Radius
```mermaid
graph TB
    subgraph "Input: Changed Files"
        CF1["auth.py::login()"]
        CF2["auth.py::validate_token()"]
    end
    
    subgraph "BFS Traversal - Depth 1"
        D1F["Forward Edges<br/>CALLS, CONTAINS"]
        D1B["Backward Edges<br/>CALLED_BY, IMPORTS_FROM"]
        
        D1F1["api.py::authenticate()"]
        D1F2["session.py::create_session()"]
        D1B1["middleware.py::auth_middleware()"]
        D1B2["test_auth.py::test_login()"]
    end
    
    subgraph "BFS Traversal - Depth 2"
        D2F["Forward Edges"]
        D2B["Backward Edges"]
        
        D2F1["routes.py::protected_route()"]
        D2F2["db.py::save_session()"]
        D2B1["app.py::init_middleware()"]
        D2B2["test_integration.py::test_auth_flow()"]
    end
    
    subgraph "Output: Impact Radius"
        IR["Impact Radius Subgraph<br/>12 nodes, 18 edges<br/>Changed: 2<br/>Depth-1 Impacted: 4<br/>Depth-2 Impacted: 4<br/>Tests: 2"]
    end
    
    CF1 --> D1F
    CF2 --> D1F
    CF1 --> D1B
    CF2 --> D1B
    
    D1F --> D1F1
    D1F --> D1F2
    D1B --> D1B1
    D1B --> D1B2
    
    D1F1 --> D2F
    D1F2 --> D2F
    D1B1 --> D2B
    D1B2 --> D2B
    
    D2F --> D2F1
    D2F --> D2F2
    D2B --> D2B1
    D2B --> D2B2
    
    D2F1 --> IR
    D2F2 --> IR
    D2B1 --> IR
    D2B2 --> IR
    D1F1 --> IR
    D1F2 --> IR
    D1B1 --> IR
    D1B2 --> IR
    CF1 --> IR
    CF2 --> IR
```

The algorithm, implemented in `get_impact_radius`, traverses both **forward edges** (what this code calls or imports) and **backward edges** (what calls or imports this code) [code_review_graph/tools/query.py:107-129](). This captures:
- **Direct dependencies**: Functions this code calls.
- **Reverse dependencies**: Functions that call this code.
- **Test coverage**: Tests detected via `tests_for` patterns [code_review_graph/tools/query.py:33-33]().
- **Transitive impact**: Second-order effects through intermediate nodes via `max_depth` parameter [code_review_graph/tools/query.py:109-109]().

**Sources:** [code_review_graph/tools/query.py:107-169](), [docs/USAGE.md:63-65]()

### Implementation Mapping

Title: Token Optimization Flow from User Command to Code Entities
```mermaid
graph TB
    subgraph "User Action"
        UserCommand["/code-review-graph:review-delta or<br/>/code-review-graph:review-pr"]
    end
    
    subgraph "MCP Tool Layer"
        GetImpact["get_impact_radius_tool<br/>- repo_root<br/>- max_depth: int"]
        
        GetContext["get_review_context_tool<br/>- max_lines_per_file: int"]
    end
    
    subgraph "Graph Store Layer"
        GraphDB["GraphStore<br/>SQLite Storage<br/>Nodes & Edges Tables"]
    end
    
    subgraph "Impact Analysis Engine"
        BFS["Recursive BFS<br/>Impact analysis logic"]
        
        AnalyzeChanges["detect_changes_tool<br/>Risk Scoring & Test Gaps"]
    end
    
    subgraph "Context Generation"
        SourceSnippet["Source Code Extraction<br/>Tree-sitter line extraction"]
        
        StructuralSummary["Token Savings Panel<br/>Boxed summary for CLI/MCP"]
    end
    
    subgraph "Output"
        TokenOptimized["Token-Optimized Context<br/>Target: ≤800 tokens for delta<br/>Typical: 450-4,500 tokens for PR"]
    end
    
    UserCommand --> GetImpact
    UserCommand --> GetContext
    
    GetImpact --> GraphDB
    GetContext --> GraphDB
    
    GraphDB --> BFS
    
    BFS --> AnalyzeChanges
    AnalyzeChanges --> SourceSnippet
    AnalyzeChanges --> StructuralSummary
    
    SourceSnippet --> TokenOptimized
    StructuralSummary --> TokenOptimized
```

The system uses `estimate_file_tokens` to calculate savings [code_review_graph/tools/query.py:11-11](). For higher accuracy, the `--verify` flag uses OpenAI's `cl100k_base` tokenizer via `tiktoken` [docs/USAGE.md:140-141]().

**Sources:** [code_review_graph/tools/query.py:152-156](), [docs/USAGE.md:132-141](), [docs/FEATURES.md:19-21]()

---

## Structural Summaries vs. Full Source Code

### Token Comparison

Instead of including full source files in the LLM context, `code-review-graph` generates **structural summaries** and risk-scored change reports [README.md:124-125]().

| Content Type | Example | Token Count | Use Case |
|--------------|---------|-------------|----------|
| **Full Source File** | `auth.py` with complete implementation | 2,500-5,000 tokens | When user explicitly requests source |
| **Structural Summary** | Dependency chains, test gaps, blast radius table | ~150-250 tokens | Code review, impact analysis |
| **Minimal Context** | `detail_level="minimal"` community list | ~100 tokens | Initial task orientation [docs/COMMANDS.md:178-180]() |

### Summary Content: The Token Savings Panel

Since v2.3.5, the CLI surfaces a boxed **Token Savings** panel on `detect-changes --brief` and `update --brief` [docs/USAGE.md:140-141]().

1. **Full context baseline**: Estimated tokens if all changed files were read.
2. **Graph context used**: Actual tokens in the graph response.
3. **Saved Tokens**: Absolute count and percentage.
4. **Breakdown**: Per-category attribution (Functions, Tests, Risk, Other) [docs/FEATURES.md:19-20]().

**Sources:** [docs/USAGE.md:132-141](), [docs/FEATURES.md:19-21]()

---

## Benchmark Results

### Code Review Token Reduction

The following data is derived from the canonical benchmarks across 6 real repositories [docs/USAGE.md:63-65]().

| Repo | Median Reduction | Range |
|------|-----------------:|------:|
| **General Repos** | **82x** | 36x–376x |
| **httpx** | ~6.9x | — |
| **FastAPI** | ~8.1x | — |
| **Next.js** | ~49x | — |

**Note on Monorepos:** In large monorepos, the graph can filter out tens of thousands of irrelevant files, leading to significant reduction ratios [README.md:52-53](), [docs/USAGE.md:63-65]().

**Sources:** [README.md:52-53](), [docs/USAGE.md:63-65](), [code_review_graph/tools/query.py:171-175]()

---

## Performance Characteristics

### Query and Build Performance

The system is optimized for real-time developer workflows.

| Operation | Performance Metric | Typical Duration |
|-----------|--------------------|------------------|
| **Initial Build** | 500-file project | ~10 seconds [README.md:115-115]() |
| **Incremental Update** | 2,900-file project | < 2 seconds [docs/FEATURES.md:121-123]() |
| **Semantic Search** | Hybrid (Vector + FTS) | High precision [docs/FEATURES.md:25-27]() |

### Incremental Logic

Title: Incremental Update Pipeline Minimizes Re-parsing
```mermaid
graph TB
    subgraph "File Change Detection"
        FileEdit["File saved or<br/>Git commit"]
        HashCompare["SHA-256 hash check<br/>Finds modified files"]
    end
    
    subgraph "Dependency Cascade"
        FindDeps["find_dependents()<br/>Traces graph edges"]
        AffectedFiles["Minimal set of files<br/>to re-parse"]
    end
    
    subgraph "Selective Re-parsing"
        ParseChanged["Tree-sitter Parser<br/>Re-indexes affected files"]
        UpdateGraph["Atomic SQLite Update<br/>Updates Nodes/Edges"]
    end
    
    FileEdit --> HashCompare
    HashCompare --> FindDeps
    FindDeps --> AffectedFiles
    AffectedFiles --> ParseChanged
    ParseChanged --> UpdateGraph
```

Incremental updates use SHA-256 hash checks to skip unchanged files [docs/FEATURES.md:21-23](). The `update --brief` command combines incremental re-parsing with the risk + Token Savings panel in a single operation [docs/FEATURES.md:19-21]().

**Sources:** [docs/FEATURES.md:19-23](), [docs/USAGE.md:140-141]()

---

## Summary of Optimization Techniques

1. **Deterministic BFS**: Limits traversal depth via `max_depth` to prevent context explosion [code_review_graph/tools/query.py:109-109]().
2. **Minimal Detail Level**: Tools support `detail_level="minimal"` to return only critical summaries [docs/COMMANDS.md:59-59]().
3. **Identifier-Aware Boosting**: Hybrid search boosts matching qualified-names by 2.0x, improving retrieval accuracy without increasing token count [docs/FEATURES.md:25-26]().
4. **Token Savings Calibration**: The `--verify` flag allows developers to confirm reduction ratios against real GPT-4 tokenizers [docs/USAGE.md:140-141]().

**Sources:** [docs/FEATURES.md:25-26](), [docs/USAGE.md:132-141](), [code_review_graph/tools/query.py:107-129]()

---

# Page: Multi-Language Support

# Multi-Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code_review_graph/custom_languages.py](code_review_graph/custom_languages.py)
- [code_review_graph/parser.py](code_review_graph/parser.py)
- [docs/CUSTOM_LANGUAGES.md](docs/CUSTOM_LANGUAGES.md)
- [tests/fixtures/cpp_qt_headers/MyWidget.cpp](tests/fixtures/cpp_qt_headers/MyWidget.cpp)
- [tests/fixtures/cpp_qt_headers/MyWidget.h](tests/fixtures/cpp_qt_headers/MyWidget.h)
- [tests/fixtures/cpp_qt_headers/MyWidgetPlain.cpp](tests/fixtures/cpp_qt_headers/MyWidgetPlain.cpp)
- [tests/fixtures/cpp_qt_headers/MyWidgetPlain.h](tests/fixtures/cpp_qt_headers/MyWidgetPlain.h)
- [tests/fixtures/sample.swift](tests/fixtures/sample.swift)
- [tests/test_cpp_qt_headers.py](tests/test_cpp_qt_headers.py)
- [tests/test_custom_languages.py](tests/test_custom_languages.py)
- [tests/test_multilang.py](tests/test_multilang.py)
- [tests/test_parser.py](tests/test_parser.py)

</details>



This document describes the multi-language parsing architecture in `code-review-graph`, which uses Tree-sitter to extract structural entities from 35+ programming languages and formats. The system provides a unified graph schema that works identically across all supported languages, enabling cross-language dependency analysis and consistent token optimization.

For information about the graph schema produced by the parser, see [3.1 Knowledge Graph Architecture](). For details on how the parser integrates into the build pipeline, see [7.2 Parser System]().

---

## Supported Languages and Formats

`code-review-graph` supports 35+ programming languages and specialized formats through Tree-sitter grammar integration via the `tree-sitter-language-pack` dependency. Each language produces the same canonical node types (`File`, `Class`, `Function`, `Type`, `Test`) and edge types (`CALLS`, `IMPORTS_FROM`, `INHERITS`, etc.).

### General Purpose Languages

| Language | Extensions | Class Support | Function Support | Import Support |
|----------|-----------|---------------|------------------|----------------|
| **Python** | `.py` | ✓ | ✓ | ✓ |
| **TypeScript** | `.ts`, `.astro` | ✓ | ✓ | ✓ |
| **JavaScript** | `.js`, `.jsx`, `.mjs` | ✓ | ✓ | ✓ |
| **TSX** | `.tsx` | ✓ | ✓ | ✓ |
| **Go** | `.go` | ✓ (structs/interfaces) | ✓ | ✓ |
| **Rust** | `.rs` | ✓ (struct/impl/trait) | ✓ | ✓ |
| **Java** | `.java` | ✓ | ✓ | ✓ |
| **C#** | `.cs` | ✓ | ✓ | ✓ |
| **Ruby** | `.rb` | ✓ | ✓ | ✓ |
| **Kotlin** | `.kt` | ✓ | ✓ | ✓ |
| **Swift** | `.swift` | ✓ | ✓ | ✓ |
| **PHP** | `.php` | ✓ | ✓ | ✓ |
| **C** | `.c`, `.h` | ✓ (structs) | ✓ | ✓ |
| **C++** | `.cpp`, `.cc`, `.hpp` | ✓ | ✓ | ✓ |
| **Scala** | `.scala` | ✓ | ✓ | ✓ |
| **Dart** | `.dart` | ✓ | ✓ | ✓ |
| **Lua** | `.lua` | ✓ | ✓ | ✓ |

**Sources:** [code_review_graph/parser.py:1-5](), [tests/test_multilang.py:1-1](), [docs/CUSTOM_LANGUAGES.md:3-8]()

### Specialized Formats

| Format | Extension | Specialized Handling |
|--------|-----------|----------------------|
| **Vue SFC** | `.vue` | Parses `<script>` blocks and templates |
| **Solidity** | `.sol` | Contracts, Interfaces, Libraries, Events, Modifiers |
| **Jupyter** | `.ipynb` | Cell-based parsing with language detection per cell |
| **Databricks** | `.py` | Magic commands (`%sql`) and cell delimiters |
| **Bash** | extension-less | Shebang-based detection for Unix scripts |

**Sources:** [code_review_graph/parser.py:46-51](), [tests/test_multilang.py:1-1](), [tests/test_parser.py:136-162]()

---

## Language Detection System

### Extension-to-Language Mapping

The `CodeParser` uses the `EXTENSION_TO_LANGUAGE` dictionary to map file extensions to Tree-sitter grammar names. Language detection is deterministic and happens before parsing.

Title: Language Detection Flow
```mermaid
flowchart LR
    FilePath["File Path<br/>(e.g., src/api.ts)"]
    ExtractExt["Extract Extension<br/>Path.suffix.lower()"]
    Lookup["EXTENSION_TO_LANGUAGE<br/>Dictionary Lookup"]
    Grammar["Tree-sitter Grammar<br/>(e.g., 'typescript')"]
    Parser["tslp.get_parser(language)"]
    
    FilePath --> ExtractExt
    ExtractExt --> Lookup
    Lookup --> Grammar
    Grammar --> Parser
```

**Sources:** [code_review_graph/parser.py:214-216](), [tests/test_parser.py:17-25]()

### Shebang Detection

For extension-less Unix scripts, the `CodeParser` uses shebang detection to identify the language. This allows the system to parse files like `deploy` or `runner` by reading the first line of the file. Common interpreters like `bash`, `python`, and `node` are handled.

*   `#!/bin/bash` or `#!/usr/bin/env bash` maps to `bash` [tests/test_parser.py:34-52]().
*   `#!/usr/bin/env node` maps to `javascript` [tests/test_parser.py:66-71]().
*   `#!/usr/bin/python3` maps to `python` [tests/test_parser.py:60-65]().

**Sources:** [tests/test_parser.py:26-99](), [tests/test_parser.py:136-162]()

---

## Tree-sitter Parser Architecture

### Parser Lifecycle

The `CodeParser` class manages the lifecycle of parsing, utilizing a lazy-initialized cache for Tree-sitter parsers to optimize performance across multiple files.

Title: CodeParser Execution Logic
```mermaid
flowchart TD
    subgraph "Initialization"
        CodeParser["CodeParser()<br/>code_review_graph/parser.py"]
        ParserCache["_parsers: dict[str, object]<br/>Lazy-initialized cache"]
    end
    
    subgraph "Per-File Parsing"
        DetectLang["detect_language(path)<br/>Extension or Shebang"]
        GetParser["_get_parser(language)<br/>tslp.get_parser() with caching"]
        ReadSource["path.read_bytes()<br/>Source code snapshot"]
        ParseTree["parser.parse(source)<br/>Tree-sitter AST"]
    end
    
    subgraph "AST Traversal"
        RootNode["tree.root_node<br/>AST root"]
        ExtractTree["_extract_from_tree()<br/>Recursive traversal"]
        NodeTypes["Node Type Classification<br/>(Class, Function, etc.)"]
        CreateEntities["Create NodeInfo and EdgeInfo<br/>Qualified names, metadata"]
    end
    
    subgraph "Output"
        NodeList["list[NodeInfo]<br/>Classes, Functions, Tests"]
        EdgeList["list[EdgeInfo]<br/>CALLS, IMPORTS_FROM, etc."]
    end
    
    CodeParser --> ParserCache
    CodeParser --> DetectLang
    DetectLang --> GetParser
    GetParser --> ParserCache
    GetParser --> ReadSource
    ReadSource --> ParseTree
    ParseTree --> RootNode
    RootNode --> ExtractTree
    ExtractTree --> NodeTypes
    NodeTypes --> CreateEntities
    CreateEntities --> NodeList
    CreateEntities --> EdgeList
```

**Sources:** [code_review_graph/parser.py:13-24](), [tests/test_parser.py:13-16]()

---

## Node Type Mapping System

### Language-Specific AST Node Types

Each programming language has its own AST node type names in Tree-sitter. The mapping system translates these into semantic categories.

#### Class Type Mappings
| Language | AST Node Types |
|----------|----------------|
| **Rust** | `struct_item`, `enum_item`, `trait_item`, `impl_item` |
| **Go** | `type_declaration` (structs and interfaces) |
| **Java** | `class_declaration`, `interface_declaration`, `enum_declaration` |
| **Swift** | `protocol_declaration`, `struct_declaration`, `class_declaration`, `enum_declaration`, `actor_declaration` |

**Sources:** [tests/test_multilang.py:20-26](), [tests/test_multilang.py:94-99](), [tests/test_multilang.py:145-152](), [tests/fixtures/sample.swift:3-52]()

#### Function Type Mappings
| Language | AST Node Types |
|----------|----------------|
| **Go** | `function_declaration`, `method_declaration` |
| **Java** | `method_declaration`, `constructor_declaration` |
| **Rust** | `function_item` |
| **Swift** | `function_declaration`, `initializer_declaration`, `deinitializer_declaration` |

**Sources:** [tests/test_multilang.py:27-32](), [tests/test_multilang.py:100-107](), [tests/test_multilang.py:153-159](), [tests/fixtures/sample.swift:74-78]()

---

## Custom Language Support (BYOL)

Users can extend the parser without modifying the codebase by creating a `.code-review-graph/languages.toml` file. This allows mapping any grammar bundled in `tree-sitter-language-pack` to custom extensions and node types.

### Configuration Schema
A custom language definition specifies which AST node types correspond to semantic entities.

```toml
[languages.erlang]
extensions = [".erl"]
grammar = "erlang"
function_node_types = ["function_clause"]
class_node_types = ["record_decl"]
import_node_types = ["import_attribute"]
call_node_types = ["call"]
```

### Loading Mechanism
The `load_custom_languages` function reads this configuration, ensuring custom definitions do not shadow built-in languages or collide with existing extensions. A hard cap of `MAX_CUSTOM_LANGUAGES` (20) is enforced.

**Sources:** [code_review_graph/custom_languages.py:6-22](), [code_review_graph/custom_languages.py:48-51](), [code_review_graph/custom_languages.py:110-127](), [docs/CUSTOM_LANGUAGES.md:12-23]()

---

## Specialized Resolution Systems

### Notebook and Cell Parsing
The parser supports Jupyter Notebooks (`.ipynb`) and Databricks Python exports. It treats each cell as a virtual file segment, maintaining line number mapping back to the original file via `cell_index`.

- **Jupyter**: Extracts `source` and `language` from cell metadata using `CellInfo`.
- **SQL Detection**: Uses `_SQL_TABLE_RE` to extract table names from SQL strings or Databricks `%sql` cells, creating `IMPORTS_FROM` edges to database tables.
- **dbt Support**: Uses `_DBT_REF_RE` to extract dependencies from `{{ ref('model') }}` calls.

**Sources:** [code_review_graph/parser.py:46-67](), [tests/test_parser.py:163-172]()

### C++ and Qt Header Handling
To handle C++ headers correctly, the parser includes a `_mask_cpp_qt_macros` utility that shields structural Qt macros (like `Q_OBJECT`, `Q_SLOTS`) during AST generation to prevent them from being misidentified as functions or hiding class members.

**Sources:** [tests/test_cpp_qt_headers.py:12-35](), [tests/test_cpp_qt_headers.py:195-209]()

---

## Qualified Name Generation

All nodes use qualified names as unique identifiers. The format is `file_path::ClassName.method_name` or `file_path::function_name`.

Title: Qualified Name Space Mapping
```mermaid
graph TD
    subgraph "Natural Language / Code Space"
        FuncCode["func (r *InMemoryRepo) FindByID(...)"]
        ClassCode["type InMemoryRepo struct"]
        FileCode["sample_go.go"]
    end

    subgraph "Code Entity Space (Qualified Names)"
        FileNode["sample_go.go::File"]
        ClassNode["sample_go.go::InMemoryRepo"]
        MethodNode["sample_go.go::InMemoryRepo.FindByID"]
    end

    FuncCode --> MethodNode
    ClassCode --> ClassNode
    FileCode --> FileNode
    
    ClassNode -- "CONTAINS" --> MethodNode
    FileNode -- "CONTAINS" --> ClassNode
```

**Sources:** [tests/test_multilang.py:47-84](), [tests/test_parser.py:163-181]()

---

## Adding New Language Support

To add support for a new language, follow these steps in `code_review_graph/parser.py`:

1.  **Map Extension**: Add the file extension to `EXTENSION_TO_LANGUAGE`.
2.  **Define Node Types**: Add entries to internal dictionaries for `Class`, `Function`, `Import`, and `Call` types.
3.  **Handle Language Specifics**: Update logic in `_get_name()` for unique identifier nodes (e.g., Java requires specific handling to distinguish method names from return types).
4.  **Add Fixtures**: Create a sample file in `tests/fixtures/` and add a test class in `tests/test_multilang.py`.

**Sources:** [code_review_graph/parser.py:1-5](), [tests/test_multilang.py:160-175]()

---

# Page: User Guides

# User Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [code_review_graph/cli.py](code_review_graph/cli.py)
- [code_review_graph/skills.py](code_review_graph/skills.py)
- [docs/COMMANDS.md](docs/COMMANDS.md)
- [docs/FEATURES.md](docs/FEATURES.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/USAGE.md](docs/USAGE.md)
- [tests/test_cli_reconciliation.py](tests/test_cli_reconciliation.py)
- [tests/test_skills.py](tests/test_skills.py)

</details>



This section provides comprehensive guides for using code-review-graph in your daily development workflow. It covers all interaction methods: command-line interface (CLI), Claude Code integration, and various code review workflows.

**Scope**: This page introduces the different ways to use code-review-graph and common usage patterns. For detailed command references, see [CLI Commands](#4.1). For Claude Code-specific features, see [Claude Code Integration](#4.2). For step-by-step review workflows, see [Code Review Workflows](#4.3).

**Related pages**: For installation instructions, see [Installation](#2.1). For the underlying graph concepts, see [Core Concepts](#3). For the complete MCP tools API, see [MCP Tools Reference](#5).

---

## Usage Modes

code-review-graph supports three primary usage modes, each suited to different development workflows:

**Usage Modes and System Entry Points**

```mermaid
graph TB
    subgraph "User Interaction Layer"
        Developer["Developer"]
        ClaudeCode["Claude Code IDE"]
    end
    
    subgraph "CLI Mode - Direct Commands"
        InstallCmd["code-review-graph install"]
        BuildCmd["code-review-graph build"]
        UpdateCmd["code-review-graph update"]
        WatchCmd["code-review-graph watch"]
        StatusCmd["code-review-graph status"]
        VisualizeCmd["code-review-graph visualize"]
        WikiCmd["code-review-graph wiki"]
        DetectCmd["code-review-graph detect-changes"]
        EmbedCmd["code-review-graph embed"]
    end
    
    subgraph "MCP Server Mode - Claude Integration"
        McpJson[".mcp.json<br/>uvx code-review-graph serve"]
        McpServer["FastMCP Server<br/>stdio transport"]
        SlashCommands["/build-graph<br/>/review-delta<br/>/review-pr"]
    end
    
    subgraph "Auto-Update Mode - Background"
        HooksJson["hooks/hooks.json"]
        SessionStart["SessionStart hook"]
        PostToolUse["PostToolUse hook"]
    end
    
    subgraph "Core System"
        FullBuild["build_or_update_graph_tool(full_rebuild=True)"]
        IncrementalUpdate["build_or_update_graph_tool()"]
        WatchFunc["watch() loop"]
        GraphStore["GraphStore<br/>.code-review-graph/graph.db"]
    end
    
    subgraph "Output"
        Stats["list_graph_stats_tool"]
        Html["graph.html visualization"]
        ReviewContext["get_review_context_tool"]
        WikiDocs["Markdown Wiki Pages"]
        RiskScore["detect_changes_tool"]
        TokenSavings["Token Savings Panel"]
    end
    
    Developer --> InstallCmd
    Developer --> BuildCmd
    Developer --> UpdateCmd
    Developer --> WatchCmd
    Developer --> StatusCmd
    Developer --> VisualizeCmd
    Developer --> WikiCmd
    Developer --> DetectCmd
    Developer --> EmbedCmd
    
    Developer --> ClaudeCode
    ClaudeCode --> SlashCommands
    
    InstallCmd --> McpJson
    McpJson --> McpServer
    SlashCommands --> McpServer
    
    ClaudeCode --> HooksJson
    HooksJson --> SessionStart
    HooksJson --> PostToolUse
    
    BuildCmd --> FullBuild
    UpdateCmd --> IncrementalUpdate
    WatchCmd --> WatchFunc
    WikiCmd --> WikiDocs
    DetectCmd --> RiskScore
    EmbedCmd --> GraphStore
    
    McpServer --> FullBuild
    McpServer --> IncrementalUpdate
    
    SessionStart --> Stats
    PostToolUse --> IncrementalUpdate
    
    FullBuild --> GraphStore
    IncrementalUpdate --> GraphStore
    WatchFunc --> GraphStore
    
    StatusCmd --> Stats
    VisualizeCmd --> Html
    McpServer --> ReviewContext
    McpServer --> RiskScore
    
    GraphStore --> Stats
    GraphStore --> Html
    GraphStore --> ReviewContext
    
    DetectCmd --> TokenSavings
    UpdateCmd --> TokenSavings
```

Sources: [code_review_graph/cli.py:114-140](), [code_review_graph/skills.py:130-202](), [docs/USAGE.md:51-131](), [docs/FEATURES.md:18-21]()

---

## Quick Reference

### Common Tasks

| Task | CLI Command | Claude Code Skill | Typical Use Case |
|------|-------------|-------------------|------------------|
| Initial setup | `code-review-graph install` | N/A | First-time project setup [code_review_graph/cli.py:122]() |
| Build graph | `code-review-graph build` | `/code-review-graph:build-graph` | Parse entire codebase (~10s/500 files) [code_review_graph/cli.py:124]() |
| Update graph | `code-review-graph update` | `/code-review-graph:review-delta` | After making changes (<2s) [code_review_graph/cli.py:125]() |
| Review changes | `code-review-graph detect-changes` | `/code-review-graph:review-delta` | Daily code review workflow [code_review_graph/cli.py:130]() |
| Review PR | N/A | `/code-review-graph:review-pr` | Branch diff analysis [docs/USAGE.md:65-69]() |
| Auto-update | `code-review-graph watch` | Hooks enabled | Continuous development [code_review_graph/cli.py:126]() |
| Check status | `code-review-graph status` | `list_graph_stats_tool` | Verify graph health [code_review_graph/cli.py:127]() |
| Visualize | `code-review-graph visualize` | N/A | Explore dependencies [code_review_graph/cli.py:128]() |
| Generate Wiki | `code-review-graph wiki` | `generate_wiki_tool` | Architectural documentation [code_review_graph/cli.py:129]() |
| Vector Search | `code-review-graph embed` | `semantic_search_nodes_tool` | AI-assisted code navigation [docs/USAGE.md:84-90]() |

### Command Equivalents

**Command and Tool Equivalence Mapping**

```mermaid
graph LR
    subgraph "CLI Commands"
        CliBuild["code-review-graph build"]
        CliUpdate["code-review-graph update"]
        CliStatus["code-review-graph status"]
        CliWatch["code-review-graph watch"]
        CliDetect["code-review-graph detect-changes"]
        CliEmbed["code-review-graph embed"]
    end
    
    subgraph "MCP Tools"
        BuildTool["build_or_update_graph_tool<br/>full_rebuild=true"]
        UpdateTool["build_or_update_graph_tool<br/>full_rebuild=false"]
        StatsTool["list_graph_stats_tool"]
        DetectTool["detect_changes_tool"]
        WatchFS["File System Watch<br/>watchdog.observers"]
        EmbedTool["embed_graph_tool"]
    end
    
    subgraph "Skills"
        BuildSkill["/build-graph"]
        DeltaSkill["/review-delta"]
        PRSkill["/review-pr"]
    end
    
    subgraph "Core Implementation"
        FullBuildFunc["CodeParser.parse_file()"]
        IncrementalFunc["find_dependents()"]
        GetStats["GraphStore SQLite queries"]
        WatchLoop["watch() entry point"]
        VectorGen["EmbeddingStore.refresh()"]
    end
    
    CliBuild --> FullBuildFunc
    CliUpdate --> IncrementalFunc
    CliStatus --> GetStats
    CliWatch --> WatchLoop
    CliDetect --> DetectTool
    CliEmbed --> VectorGen
    
    BuildTool --> FullBuildFunc
    UpdateTool --> IncrementalFunc
    StatsTool --> GetStats
    WatchFS --> IncrementalFunc
    DetectTool --> IncrementalFunc
    EmbedTool --> VectorGen
    
    BuildSkill --> BuildTool
    DeltaSkill --> UpdateTool
    PRSkill --> DetectTool
```

Sources: [code_review_graph/cli.py:114-140](), [docs/USAGE.md:51-118](), [docs/COMMANDS.md:28-110]()

---

## Workflow Decision Tree

Use this decision tree to determine which command or skill to use:

**Usage Workflow Decision Tree**

```mermaid
flowchart TD
    Start["Starting with code-review-graph"]
    
    HasGraph{"Does .code-review-graph/<br/>graph.db exist?"}
    UseCase{"What do you<br/>want to do?"}
    
    InstallMcp["Run:<br/>code-review-graph install"]
    FirstBuild["Run:<br/>code-review-graph build<br/>or /build-graph"]
    
    ReviewChanges["Review local changes"]
    ReviewPR["Review PR/branch"]
    Explore["Explore dependencies"]
    ContinuousDev["Continuous development"]
    Documentation["Generate documentation"]
    SemanticSearch["Semantic code search"]
    
    ReviewDelta["Use:<br/>/review-delta skill"]
    ReviewPRSkill["Use:<br/>/review-pr skill"]
    Visualize["Run:<br/>code-review-graph visualize"]
    WatchMode["Run:<br/>code-review-graph watch"]
    WikiGen["Run:<br/>code-review-graph wiki"]
    EmbedSearch["Run:<br/>code-review-graph embed"]
    
    IncrementalUpdate["Run:<br/>code-review-graph update"]
    CheckStats["Run:<br/>code-review-graph status"]
    
    Start --> HasGraph
    HasGraph -->|No| InstallMcp
    InstallMcp --> FirstBuild
    FirstBuild --> UseCase
    
    HasGraph -->|Yes| UseCase
    
    UseCase --> ReviewChanges
    UseCase --> ReviewPR
    UseCase --> Explore
    UseCase --> ContinuousDev
    UseCase --> Documentation
    UseCase --> SemanticSearch
    
    ReviewChanges --> ReviewDelta
    ReviewPR --> ReviewPRSkill
    Explore --> Visualize
    ContinuousDev --> WatchMode
    Documentation --> WikiGen
    SemanticSearch --> EmbedSearch
    
    ReviewDelta -.auto-triggers.-> IncrementalUpdate
    WatchMode -.auto-triggers.-> IncrementalUpdate
    
    UseCase --> CheckStats
```

Sources: [code_review_graph/cli.py:114-140](), [docs/USAGE.md:51-131]()

---

## Configuration Files

code-review-graph uses several configuration files in your repository:

### `.mcp.json` - MCP Server Configuration

Created by `code-review-graph install` at repository root for Claude Code and CodeBuddy integration [code_review_graph/skills.py:141-146](). It configures the server command to use `uvx` if available for portable execution [README.md:91]().

### `.code-review-graphignore` - Ignore Patterns

Optional file at repository root. Uses `.gitignore` syntax to exclude files from parsing. Common directories like `node_modules`, `.git`, and `__pycache__` are ignored by default [docs/FAQ.md]().

### `hooks.json` - Auto-Update Hooks

Configures AI coding platforms to trigger graph updates and status checks automatically. For example, Codex uses `~/.codex/hooks.json` [docs/USAGE.md:28]() and Claude Code integrates via `.claude/settings.json` [docs/USAGE.md:29]().

### `.code-review-graph/languages.toml` - Custom Languages

Allows indexing languages not natively supported by mapping extensions and node types to Tree-sitter grammars [docs/FEATURES.md:5-6]().

---

## Performance Characteristics

| Operation | Duration | When to Use | Implementation |
|-----------|----------|-------------|----------------|
| Full build | ~10s per 500 files | Initial setup, major refactor | `code-review-graph build` [README.md:115]() |
| Incremental update | <2 seconds | After edits, commits | `code-review-graph update` [docs/USAGE.md:63]() |
| Watch mode update | <2 seconds | Continuous development | `code-review-graph watch` [docs/USAGE.md:73-75]() |
| Query operations | Milliseconds | All review workflows | SQLite indexed queries with WAL mode [docs/USAGE.md:63]() |

Sources: [README.md:115](), [docs/USAGE.md:53-75](), [docs/FEATURES.md:14-15]()

---

## Next Steps

Explore the detailed subsections:

1. **[CLI Commands](#4.1)**: Complete reference for `build`, `update`, `watch`, `status`, `visualize`, `wiki`, `detect-changes`, and `embed` [code_review_graph/cli.py:122-137]().
2. **[Claude Code Integration](#4.2)**: MCP server setup, slash commands, and skill files [code_review_graph/skills.py:130-202]().
3. **[Code Review Workflows](#4.3)**: Step-by-step guides for `review-delta` and `review-pr` including risk scoring and token savings analysis [docs/USAGE.md:59-70](), [docs/FEATURES.md:19-21]().
4. **[Watch Mode](#4.4)**: Continuous updates via file system monitoring [docs/USAGE.md:71-75]().
5. **[Graph Visualization](#4.5)**: Interactive D3.js explorer with search and filtering [docs/USAGE.md:77-82]().
6. **[VS Code Extension](#4.6)**: Native editor integration with tree views and decorations.

Sources: [code_review_graph/cli.py:114-140](), [docs/USAGE.md:5-131](), [docs/FEATURES.md:18-21]()

---

# Page: CLI Commands

# CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [code_review_graph/__init__.py](code_review_graph/__init__.py)
- [code_review_graph/cli.py](code_review_graph/cli.py)
- [code_review_graph/context_savings.py](code_review_graph/context_savings.py)
- [code_review_graph/skills.py](code_review_graph/skills.py)
- [code_review_graph/tools/community_tools.py](code_review_graph/tools/community_tools.py)
- [code_review_graph/tools/flows_tools.py](code_review_graph/tools/flows_tools.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_cli_reconciliation.py](tests/test_cli_reconciliation.py)
- [tests/test_context_savings.py](tests/test_context_savings.py)
- [tests/test_skills.py](tests/test_skills.py)
- [uv.lock](uv.lock)

</details>



This page provides a complete reference for all `code-review-graph` command-line interface commands. These commands manage the knowledge graph lifecycle: installation, building, updating, monitoring, and visualization. For MCP tools invoked programmatically from Claude Code, see [MCP Tools Reference]().

## Overview

The `code-review-graph` CLI, defined in [code_review_graph/cli.py:1-27](), serves as the primary management interface for the structural knowledge graph. The CLI supports cross-platform MCP configuration, incremental graph updates with hash-based change detection, and automated file system monitoring. It requires Python 3.10 or higher [code_review_graph/cli.py:34-39]().

**Sources:** [code_review_graph/cli.py:1-39]()

## Command Summary Table

| Command | Purpose | Git Required | Database Required | Typical Duration |
|---------|---------|:------------:|:-----------------:|------------------|
| `install` | Register MCP server with AI platforms | No | No | <1s |
| `init` | Alias for `install` | No | No | <1s |
| `build` | Full graph build (parse all files) | No | No | ~10s / 500 files |
| `update` | Incremental update (changed files) | Yes | Yes | <2s |
| `watch` | Auto-update on file changes | No | Yes | Continuous |
| `status` | Show graph statistics | No | Yes | <1s |
| `visualize` | Generate interactive HTML graph | No | Yes | 1-3s |
| `detect-changes`| Risk-scored change analysis | Yes | Yes | 1-5s |
| `wiki` | Generate markdown wiki from communities | No | Yes | 5-30s |
| `forget` | Drop specific files from graph | No | Yes | <2s |
| `daemon` | Multi-repo watch management | No | Yes | Continuous |
| `serve` | Start MCP server (stdio/HTTP) | No | No | Continuous |

**Sources:** [code_review_graph/cli.py:122-137](), [CHANGELOG.md:12-18]()

## Command Reference

### install / init

Registers the MCP server with detected AI coding platforms (Claude Code, Cursor, Windsurf, Zed, etc.) by creating or updating platform-specific configuration files.

**Syntax:**
```bash
code-review-graph install [--repo PATH] [--platform NAME] [--dry-run] [--yes]
```

**Parameters:**
- `--repo PATH`: Repository root (auto-detected via `find_repo_root()`).
- `--platform NAME`: Target platform (e.g., `codex`, `claude-code`, `cursor`, `zed`, `all`) [code_review_graph/cli.py:55-59]().
- `--dry-run`: Preview changes without writing files [code_review_graph/cli.py:149-150]().
- `--yes`: Auto-confirm all prompts (useful for non-interactive environments) [code_review_graph/cli.py:186-197]().

**Behavior:**
1. Calls `install_platform_configs()` to write to files like `.mcp.json` or platform-specific global configs [code_review_graph/skills.py:42-130]().
2. Injects instructions into `CLAUDE.md` and platform-specific rule files [code_review_graph/cli.py:143-175]().
3. Generates agent skill files in `.claude/skills/` (e.g., `review-changes`, `explore-codebase`) [tests/test_skills.py:116-129]().

**Sources:** [code_review_graph/cli.py:53-175](), [code_review_graph/skills.py:42-130](), [tests/test_skills.py:116-129]()

---

### build

Performs a full graph build by parsing every parseable file in the repository.

**Syntax:**
```bash
code-review-graph build [--base BASE] [--skip-postprocess]
```

**Behavior:**
1. Discovers all files while respecting ignore patterns.
2. Uses Tree-sitter to extract structural nodes: Files, Classes, Functions, Types, and Tests.
3. Identifies edges such as `CALLS`, `IMPORTS_FROM`, and `TESTED_BY`.
4. Passing `--skip-postprocess` prevents running flows, communities, and FTS indexing after the build [tests/test_cli.py:139-172]().

**Sources:** [code_review_graph/cli.py:124](), [tests/test_cli.py:139-172]()

---

### update

Performs an incremental update, parsing only changed files and their immediate dependents.

**Syntax:**
```bash
code-review-graph update [--base BASE] [--brief] [--skip-flows]
```

**Behavior:**
1. Identifies changed files using git diff against the base ref (default `HEAD~1`).
2. Re-parses only the affected files using hash-based change detection.
3. If `--brief` is used, surfaces a "Token Savings" panel showing estimated context reduction [code_review_graph/context_savings.py:85-102]().
4. Updates typically complete in under 2 seconds.

**Sources:** [code_review_graph/cli.py:125](), [code_review_graph/context_savings.py:85-102](), [tests/test_cli.py:175-200]()

---

### watch

Monitors the file system for real-time graph updates.

**Syntax:**
```bash
code-review-graph watch [--repo PATH]
```

**Behavior:**
1. Uses the `watchdog` library to monitor file system events.
2. Automatically triggers an incremental update when file changes are saved.
3. Will exit with code 1 if another watcher is already running for the repository [tests/test_cli.py:89-103]().

**Sources:** [code_review_graph/cli.py:126](), [tests/test_cli.py:89-103]()

---

### status

Displays the current state and statistics of the knowledge graph.

**Syntax:**
```bash
code-review-graph status [--json] [--quiet]
```

**Behavior:**
- Summary of graph nodes, edges, and languages.
- Using `--json` outputs a single-line JSON payload including current Git SHA and branch info [tests/test_cli_reconciliation.py:58-108]().
- Exits with error if no graph is found in the specified data directory [tests/test_cli_reconciliation.py:134-151]().

**Sources:** [code_review_graph/cli.py:127](), [tests/test_cli_reconciliation.py:58-151]()

---

### visualize

Generates a self-contained interactive D3.js force-directed graph.

**Syntax:**
```bash
code-review-graph visualize [--format json|html]
```

**Behavior:**
1. Default produces an HTML file (typically `.code-review-graph/graph.html`).
2. The `--format json` flag exports the raw graph data to a local file instead of opening a browser [tests/test_cli.py:105-136]().
3. The visualization auto-aggregates into communities when edge/node counts exceed performance budgets [CHANGELOG.md:48-51]().

**Sources:** [code_review_graph/cli.py:128](), [tests/test_cli.py:105-136](), [CHANGELOG.md:48-51]()

---

### detect-changes

Analyzes the impact of code changes with risk scoring.

**Syntax:**
```bash
code-review-graph detect-changes [--base BASE] [--brief]
```

**Behavior:**
1. Maps changed files to affected functions, execution flows, and communities.
2. Identifies test gaps and provides prioritized review items.
3. Provides a "Token Savings" panel with category breakdowns (Functions, Tests, Risk, etc.) [code_review_graph/context_savings.py:123-149]().

**Sources:** [code_review_graph/cli.py:130](), [code_review_graph/context_savings.py:123-149]()

---

### forget

Drops specific files or directories from the graph without a full rebuild.

**Syntax:**
```bash
code-review-graph forget PATH [PATH ...] [--dry-run]
```

**Behavior:**
1. Paths can be absolute, relative, or glob patterns [CHANGELOG.md:12-18]().
2. Re-parses surviving referrers to ensure no edges point to deleted nodes.
3. Repairs flows, communities, FTS index, and embeddings after removal [CHANGELOG.md:16-18]().

**Sources:** [code_review_graph/cli.py:9](), [CHANGELOG.md:12-18]()

---

### serve / mcp

Starts the MCP (Model Context Protocol) server.

**Syntax:**
```bash
code-review-graph serve [--auto-watch] [--http] [--host ADDR] [--port PORT]
```

**Behavior:**
1. Default transport is `stdio` for direct integration with AI clients like Claude Code [code_review_graph/cli.py:137]().
2. Specifying `--http` starts a streamable HTTP transport on the specified host/port.
3. Passing `--auto-watch` starts the file system monitor alongside the server [tests/test_cli.py:53-70]().

**Sources:** [code_review_graph/cli.py:12](), [tests/test_cli.py:53-70]()

## Command Implementation Architecture

The following diagram maps CLI commands to their underlying code entities and data flow.

```mermaid
graph TD
    subgraph "Natural Language Space (CLI)"
        CLI_CMD["code-review-graph"]
        INSTALL["install / init"]
        BUILD["build"]
        UPDATE["update"]
        WATCH["watch"]
        SERVE["serve / mcp"]
        FORGET["forget"]
        DETECT["detect-changes"]
    end

    subgraph "Code Entity Space"
        CLI_PY["code_review_graph/cli.py"]
        SKILLS_PY["code_review_graph/skills.py"]
        
        INSTALL_FUNC["install_platform_configs()"]
        GEN_SKILLS["generate_skills()"]
        FASTMCP["FastMCP Server"]
        SAVINGS["attach_context_savings()"]
    end

    subgraph "Storage & Config"
        SQLITE["SQLite (graph.db)"]
        CONFIGS[".mcp.json / settings.json"]
        WIKI_DIR[".code-review-graph/wiki/"]
    end

    CLI_CMD --> CLI_PY
    INSTALL --> INSTALL_FUNC
    INSTALL --> GEN_SKILLS
    SERVE --> FASTMCP
    UPDATE --> SAVINGS
    DETECT --> SAVINGS
    
    INSTALL_FUNC --> CONFIGS
    BUILD --> SQLITE
    UPDATE --> SQLITE
    WATCH --> SQLITE
    FORGET --> SQLITE
    FASTMCP --> SQLITE
    DETECT --> SQLITE
    
    CLI_PY -->|"wiki command"| WIKI_DIR
```

**Sources:** [code_review_graph/cli.py:1-137](), [code_review_graph/skills.py:42-130](), [code_review_graph/context_savings.py:85-102]()

## CLI Argument Routing

The CLI utilizes `argparse` to route commands to specialized handler functions.

```mermaid
flowchart TD
    subgraph "ArgumentParser (cli.py)"
        MAIN_PARSE["main()"]
        SUB_PARSE["add_subparsers()"]
    end

    subgraph "Command Handlers"
        H_INIT["_handle_init()"]
        H_DAEMON["daemon subcommand group"]
        H_REGISTER["register subcommand"]
        H_FORGET["_handle_forget()"]
    end

    MAIN_PARSE --> SUB_PARSE
    SUB_PARSE -->|"install / init"| H_INIT
    SUB_PARSE -->|"daemon"| H_DAEMON
    SUB_PARSE -->|"register"| H_REGISTER
    SUB_PARSE -->|"forget"| H_FORGET

    H_INIT -->|"calls"| SKILLS_MOD["code_review_graph.skills.install_platform_configs"]
    H_DAEMON -->|"manages"| WATCH_PROC["code-review-graph watch processes"]
```

**Sources:** [code_review_graph/cli.py:119-137](), [code_review_graph/skills.py:42-165]()

## Multi-Repo Registry and Daemon Commands

These commands manage a global registry of repositories and a background watcher daemon.

| Command | Usage | Description |
|---------|-------|-------------|
| `register` | `code-review-graph register <path> [--alias name]` | Adds a repository to the global registry [code_review_graph/cli.py:17](). |
| `unregister`| `code-review-graph unregister <path_or_alias>` | Removes a repository from the registry [code_review_graph/cli.py:18](). |
| `repos` | `code-review-graph repos` | Lists all registered repositories [code_review_graph/cli.py:19](). |
| `daemon` | `code-review-graph daemon start` | Starts the multi-repo watch daemon [code_review_graph/cli.py:20](). |
| `daemon logs`| `code-review-graph daemon logs [--follow]` | Streams logs from the daemon or specific repo watchers [code_review_graph/cli.py:24](). |

**Sources:** [code_review_graph/cli.py:17-26]()

---

# Page: Claude Code Integration

# Claude Code Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/code-review-graph.instruction.md](.github/code-review-graph.instruction.md)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [AGENTS.md](AGENTS.md)
- [GEMINI.md](GEMINI.md)
- [code_review_graph/cli.py](code_review_graph/cli.py)
- [code_review_graph/skills.py](code_review_graph/skills.py)
- [hooks/hooks.json](hooks/hooks.json)
- [hooks/session-start.sh](hooks/session-start.sh)
- [skills/build-graph/SKILL.md](skills/build-graph/SKILL.md)
- [skills/debug-issue/SKILL.md](skills/debug-issue/SKILL.md)
- [skills/explore-codebase/SKILL.md](skills/explore-codebase/SKILL.md)
- [skills/refactor-safely/SKILL.md](skills/refactor-safely/SKILL.md)
- [skills/review-changes/SKILL.md](skills/review-changes/SKILL.md)
- [skills/review-delta/SKILL.md](skills/review-delta/SKILL.md)
- [skills/review-pr/SKILL.md](skills/review-pr/SKILL.md)
- [tests/test_cli_reconciliation.py](tests/test_cli_reconciliation.py)
- [tests/test_skills.py](tests/test_skills.py)

</details>



This page explains how to use `code-review-graph` within Claude Code, covering installation, MCP server setup, slash commands, skills, and auto-update hooks. The integration reduces LLM token usage by 6.8x-49x through graph-based code analysis rather than full-file scanning.

## Overview

`code-review-graph` integrates with Claude Code through the Model Context Protocol (MCP), exposing a `FastMCP` server that provides tools and skills. The integration operates by providing token-efficient context in the background while you interact with Claude Code.

### Architecture Components

| Component | Purpose | Location |
|-----------|---------|----------|
| MCP Server Entry | Specifies `uvx`, `uv run`, or `poetry run` command for execution | [code_review_graph/skills.py:231-249]() |
| Skills | Pre-built markdown workflows for common tasks | [code_review_graph/skills.py:115-196]() |
| Hooks | Auto-update triggers on edit and session start | [hooks/hooks.json:1-35]() |
| Session Start | Guidance script for tool preference | [hooks/session-start.sh:1-25]() |

Sources: [code_review_graph/skills.py:1-249](), [hooks/hooks.json:1-35](), [hooks/session-start.sh:1-25]()

---

## Installation and Setup

### Automatic Installation (CLI)

The primary way to set up the integration is via the CLI `install` (or `init`) command [code_review_graph/cli.py:4-5]().

```bash
code-review-graph install
```

This command performs the following actions:
1. **MCP Config**: Detects AI platforms and writes configuration files (e.g., `.mcp.json` for Claude) [code_review_graph/skills.py:449-456]().
2. **Skills Generation**: Creates the `.claude/skills/` directory containing markdown-based agent instructions [code_review_graph/skills.py:115-117]().
3. **Hook Installation**: Configures `PostToolUse` and `SessionStart` hooks [code_review_graph/skills.py:417-422]().
4. **CLAUDE.md**: Injects graph-specific instructions into the project's `CLAUDE.md` file [code_review_graph/skills.py:340-342]().

### Platform Support

The `PLATFORMS` registry supports multiple environments [code_review_graph/skills.py:130-229]():

| Platform | Config File | Key |
|----------|-------------|-----|
| Claude Code | `.mcp.json` | `mcpServers` |
| Cursor | `.cursor/mcp.json` | `mcpServers` |
| Zed | `settings.json` | `context_servers` |
| Continue | `~/.continue/config.json` | `mcpServers` |
| Windsurf | `mcp_config.json` | `mcpServers` |

Sources: [code_review_graph/cli.py:122-123](), [code_review_graph/skills.py:130-229]()

---

## MCP Server Implementation

The integration uses a `FastMCP` server launched via the `serve` or `mcp` command [code_review_graph/cli.py:12-13](). The system automatically detects the environment to use the most stable execution command (e.g., `uv run`, `poetry run`, or `uvx`) [code_review_graph/skills.py:231-249]().

### Data Flow Diagram

The following diagram illustrates how Claude Code interacts with the underlying graph entities through the MCP layer.

**Natural Language to Code Entity Mapping**

```mermaid
sequenceDiagram
    participant U as "User (Natural Language)"
    participant CC as "Claude Code"
    participant MCP as "FastMCP Server"
    participant GS as "GraphStore (SQLite)"

    U->>CC: "What functions call process_data?"
    CC->>MCP: "call tool: query_graph_tool(pattern='callers_of', target='process_data')"
    MCP->>GS: "SELECT source FROM edges WHERE target = 'process_data' AND kind = 'CALLS'"
    GS-->>MCP: "[NodeInfo(name='main', file='app.py')]"
    MCP-->>CC: "The function 'process_data' is called by 'main' in app.py"
    CC-->>U: "It's called by main() in app.py."
```

Sources: [code_review_graph/skills.py:231-249](), [hooks/session-start.sh:11-22]()

---

## Skills and Slash Commands

Skills are markdown files that guide Claude's reasoning. When installed, they appear as slash commands in Claude Code.

### 1. build-graph
**Command**: `/code-review-graph:build-graph`
**Purpose**: Initializes or updates the persistent SQLite database (`.code-review-graph/graph.db`) [skills/build-graph/SKILL.md:36-36]().
**Implementation**:
- Calls `list_graph_stats_tool` to check status [skills/build-graph/SKILL.md:13-13]().
- Calls `build_or_update_graph_tool(full_rebuild=True)` for first-time setup [skills/build-graph/SKILL.md:18-18]().

### 2. review-delta
**Command**: `/code-review-graph:review-delta`
**Purpose**: Reviews only changes since the last commit using blast-radius detection [skills/review-delta/SKILL.md:3-4]().
**Implementation**:
- Uses `get_review_context_tool()` to identify changed files and impacted nodes [skills/review-delta/SKILL.md:17-21]().
- Uses `query_graph_tool(pattern="tests_for")` to flag untested changes [skills/review-delta/SKILL.md:31-32]().

### 3. review-pr
**Command**: `/code-review-graph:review-pr`
**Purpose**: Comprehensive PR review comparing a branch against a base (e.g., `main`) [skills/review-pr/SKILL.md:3-4]().
**Implementation**:
- Calls `build_or_update_graph_tool(base="main")` [skills/review-pr/SKILL.md:19-19]().
- Calls `get_impact_radius_tool(base="main")` to score risks [skills/review-pr/SKILL.md:25-28]().

Sources: [skills/build-graph/SKILL.md:1-39](), [skills/review-delta/SKILL.md:1-47](), [skills/review-pr/SKILL.md:1-66]()

---

## Auto-Update Hooks

Hooks ensure the graph remains synchronized with the code without manual intervention.

### Hook Execution Logic

```mermaid
graph TD
    subgraph "Claude_Code_Session"
        SS["SessionStart"] -->|Trigger| SH["session-start.sh"]
        SH -->|Output| UI["Show_Graph_Status_to_User"]
    end

    subgraph "File_System_Events"
        Edit["User_Edits_File"] -->|Trigger| PTU["PostToolUse_Hook"]
        PTU -->|Command| UPD["code-review-graph update --skip-flows"]
        UPD -->|Parse| TS["Tree-sitter_Parser"]
        TS -->|Upsert| DB["graph.db (SQLite)"]
    end

    UI -.-> Edit
```

### Hook Definitions
- **SessionStart**: Runs `session-start.sh` to output guidance for Claude on using MCP tools instead of file scanning [hooks/session-start.sh:1-25]().
- **PostToolUse**: Triggered by `Write`, `Edit`, or `Bash` tools. It executes `code-review-graph update` to incrementally refresh the graph [hooks/hooks.json:25-33]().

Sources: [hooks/hooks.json:1-35](), [hooks/session-start.sh:1-25]()

---

## Key Functions and Classes

### `install_platform_configs`
Located in `code_review_graph/skills.py` [code_review_graph/skills.py:441-441](), this function handles the idempotent injection of MCP server entries into various platform JSON configs. It uses `_detect_serve_command` to decide between `uv`, `poetry`, or `uvx` based on the project environment [code_review_graph/skills.py:231-249]().

### `generate_skills`
Generates the standard set of markdown skill files into the `.claude/skills` directory [code_review_graph/skills.py:115-117](). The built-in skill templates include:
- `debug-issue`: Systematically debug issues using graph-powered code navigation [skills/debug-issue/SKILL.md:1-28]().
- `refactor-safely`: Plan and execute safe refactoring using dependency analysis [skills/refactor-safely/SKILL.md:1-29]().

### `_handle_init`
The CLI handler for the `install` command [code_review_graph/cli.py:330-330](). It orchestrates the installation of platform configs, skill generation, and hook setup.

Sources: [code_review_graph/skills.py:115-441](), [code_review_graph/cli.py:330-338]()

---

# Page: Code Review Workflows

# Code Review Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/code-review-graph.instruction.md](.github/code-review-graph.instruction.md)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [AGENTS.md](AGENTS.md)
- [GEMINI.md](GEMINI.md)
- [code_review_graph/changes.py](code_review_graph/changes.py)
- [code_review_graph/tools/_common.py](code_review_graph/tools/_common.py)
- [code_review_graph/tools/context.py](code_review_graph/tools/context.py)
- [code_review_graph/tools/review.py](code_review_graph/tools/review.py)
- [hooks/hooks.json](hooks/hooks.json)
- [hooks/session-start.sh](hooks/session-start.sh)
- [skills/build-graph/SKILL.md](skills/build-graph/SKILL.md)
- [skills/debug-issue/SKILL.md](skills/debug-issue/SKILL.md)
- [skills/explore-codebase/SKILL.md](skills/explore-codebase/SKILL.md)
- [skills/refactor-safely/SKILL.md](skills/refactor-safely/SKILL.md)
- [skills/review-changes/SKILL.md](skills/review-changes/SKILL.md)
- [skills/review-delta/SKILL.md](skills/review-delta/SKILL.md)
- [skills/review-pr/SKILL.md](skills/review-pr/SKILL.md)
- [tests/test_changes.py](tests/test_changes.py)

</details>



This document explains the two primary code review workflows provided by `code-review-graph`: `review-delta` for incremental reviews of recent changes, and `review-pr` for comprehensive pull request analysis. Both workflows leverage graph-based impact analysis and structural context to achieve significant token reduction (6.8x–49x) compared to traditional file-reading approaches.

---

## Workflow Overview

`code-review-graph` provides two distinct review workflows optimized for different scenarios:

| Workflow | Tool/Skill | Use Case | Implementation | Typical Reduction |
|----------|---------|----------|--------------|-------------------|
| **review-delta** | `get_review_context` | Daily development, incremental changes since last commit | [code_review_graph/tools/review.py:26-54]() | 6.8x - 26.2x |
| **review-pr** | `detect_changes` | Full PR/branch reviews, risk-scored assessment | [code_review_graph/changes.py:1-5]() | 6.0x - 8.1x |

Both workflows follow a similar pattern but differ in scope and output format:

### Workflow Data Flow
```mermaid
graph TB
    User["User Request"]
    
    subgraph "review-delta Workflow (get_review_context)"
        D1["get_changed_files (git diff HEAD~1)"]
        D2["get_impact_radius (max_depth=2)"]
        D3["_extract_relevant_lines (Snippets)"]
        D4["_generate_review_guidance"]
    end
    
    subgraph "review-pr Workflow (detect_changes)"
        P1["parse_diff_ranges (git diff --unified=0)"]
        P2["map_changes_to_nodes (Node Overlap)"]
        P3["get_affected_flows (Business Logic)"]
        P4["analyze_changes (Risk Scoring)"]
    end
    
    User --> D1
    User --> P1
    
    D1 --> D2
    D2 --> D3
    D3 --> D4
    
    P1 --> P2
    P2 --> P3
    P3 --> P4
```

**Sources:** [code_review_graph/tools/review.py:26-184](), [code_review_graph/changes.py:114-134](), [code_review_graph/changes.py:17-17]()

---

## review-delta: Incremental Review Workflow

### When to Use

The `review-delta` workflow, powered by the `get_review_context` tool, is optimized for reviewing small, incremental changes during active development:

- Reviewing uncommitted changes before commit.
- Quick sanity checks after editing specific functions.
- Identifying immediate test coverage gaps using `TESTED_BY` edges [code_review_graph/tools/review.py:92-99]().

**Sources:** [code_review_graph/tools/review.py:34-54](), [code_review_graph/tools/review.py:87-99](), [skills/review-delta/SKILL.md:7-9]()

### How It Works

The workflow executes a sequence of operations to minimize token usage while maintaining review quality:

### review-delta Execution Sequence
```mermaid
sequenceDiagram
    participant User
    participant Tool as "get_review_context"
    participant VCS as "VCS (Git/SVN)"
    participant Store as "GraphStore (SQLite)"
    
    User->>Tool: Request context for HEAD~1
    Tool->>VCS: get_changed_files(base='HEAD~1')
    VCS-->>Tool: List of changed relative paths
    
    Tool->>Store: get_impact_radius(files, max_depth=2)
    Note over Store: BFS traversal of CALLS, IMPORTS, INHERITS
    Store-->>Tool: {changed_nodes, impacted_nodes, edges}
    
    Tool->>Tool: _extract_relevant_lines()
    Note over Tool: Snippets only for changed line ranges
    
    Tool->>User: Structured review + guidance + snippets
```

**Sources:** [code_review_graph/tools/review.py:55-72](), [code_review_graph/tools/review.py:141-165](), [code_review_graph/tools/review.py:168-169]()

---

## review-pr: Full PR Review Workflow

### When to Use

The `review-pr` workflow, implemented via the `detect_changes` tool and the `analyze_changes` function, is designed for comprehensive PR analysis:

- Pre-merge code reviews for pull requests or feature branches.
- Feature branch impact assessment across the entire repository.
- Validation of business logic via affected execution flows.

**Sources:** [code_review_graph/changes.py:1-5](), [skills/review-pr/SKILL.md:7-9]()

### Step-by-Step Execution

1. **Identify Changes**: `parse_diff_ranges` runs `git diff --unified=0` or `svn diff` to identify specific changed line ranges per file [code_review_graph/changes.py:114-134]().
2. **Map to Nodes**: `map_changes_to_nodes` finds graph nodes (functions, classes) whose line ranges overlap with the diff [tests/test_changes.py:172-180]().
3. **Analyze Flows**: `get_affected_flows` identifies which high-level execution flows (e.g., API endpoints) are triggered by these changes [code_review_graph/changes.py:17-17]().
4. **Risk Scoring**: `analyze_changes` calculates a risk score based on blast radius, security keywords, and flow criticality [code_review_graph/changes.py:1-5]().

**Sources:** [code_review_graph/changes.py:114-204](), [code_review_graph/tools/review.py:9-11]()

---

## Token Optimization Strategy

Both workflows leverage specific mechanisms to reduce token consumption:

| Technique | Description | Implementation |
|-----------|-------------|----------------|
| **`detail_level="minimal"`** | Returns risk score and key entities only (~100 tokens). | [code_review_graph/tools/review.py:74-123]() |
| **Snippet Extraction** | Extracts only relevant code blocks overlapping changed line ranges. | [code_review_graph/tools/review.py:150-157]() |
| **Blast-Radius Capping** | Limits analysis to a specific depth (usually `max_depth=2`). | [code_review_graph/tools/review.py:28-28]() |
| **Context Savings** | Calculates and displays estimated tokens saved vs full file context. | [code_review_graph/tools/review.py:122-122]() |

### Context Savings Visualization
```mermaid
graph LR
    subgraph "Natural Language Space"
        Agent["Claude Agent"]
        Panel["Token Savings Panel"]
    end
    
    subgraph "Code Entity Space"
        Files["Changed Files (Raw)"]
        GraphStore["GraphStore (SQLite)"]
        Savings["estimate_file_tokens"]
    end
    
    Files -- "Baseline Tokens" --> Savings
    GraphStore -- "Optimized Context" --> Savings
    Savings -- "attach_context_savings" --> Agent
    Agent -- "summary" --> Panel
```

**Sources:** [code_review_graph/tools/review.py:150-157](), [code_review_graph/tools/review.py:74-123](), [code_review_graph/tools/review.py:122-122](), [code_review_graph/context_savings.py:10-10]()

---

## Minimal Context and Agents

For agentic workflows (e.g., Claude Code), a ultra-compact `get_minimal_context` tool is provided to orient the agent at the start of a task.

- **Risk Score**: Quickly assesses if changes are `low`, `medium`, or `high` risk [code_review_graph/tools/context.py:116-120]().
- **Tool Suggestions**: Suggests specific next tools (e.g., `detect_changes`, `get_affected_flows`) based on task keywords like "review" or "debug" [code_review_graph/tools/context.py:153-169]().
- **Stale Detection**: Warns the agent if the graph was built at a different Git commit [code_review_graph/tools/context.py:90-95]().

**Sources:** [code_review_graph/tools/context.py:49-180](), [skills/debug-issue/SKILL.md:25-27]()

---

## Best Practices

1. **Start Minimal**: Use `detail_level="minimal"` initially. Only escalate to "standard" when the summary is insufficient [code_review_graph/tools/review.py:74-123]().
2. **Verify Tests**: Always check `test_gaps` in the review context to identify functions that lack coverage [code_review_graph/tools/review.py:87-99]().
3. **Security Awareness**: Pay attention to "high risk" flags, which are often triggered by `SECURITY_KEYWORDS` (e.g., `password`, `token`, `eval`) in the diff [code_review_graph/changes.py:16-16]().
4. **Follow Flows**: Use `get_affected_flows` to ensure no critical paths are broken by the changes [code_review_graph/tools/review.py:11-11]().
5. **Session Start**: Always run `get_minimal_context` at the beginning of a new session to ensure the graph is ready and relevant [skills/debug-issue/SKILL.md:25-25]().

**Sources:** [code_review_graph/tools/review.py:87-99](), [code_review_graph/changes.py:16-16](), [code_review_graph/tools/review.py:11-11](), [code_review_graph/tools/context.py:49-70]()

---

# Page: Watch Mode

# Watch Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code_review_graph/constants.py](code_review_graph/constants.py)
- [code_review_graph/daemon.py](code_review_graph/daemon.py)
- [code_review_graph/daemon_cli.py](code_review_graph/daemon_cli.py)
- [code_review_graph/incremental.py](code_review_graph/incremental.py)
- [code_review_graph/registry.py](code_review_graph/registry.py)
- [code_review_graph/tools/registry_tools.py](code_review_graph/tools/registry_tools.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_daemon.py](tests/test_daemon.py)
- [tests/test_incremental.py](tests/test_incremental.py)
- [tests/test_registry.py](tests/test_registry.py)

</details>



Watch mode provides continuous, automatic graph updates by monitoring the file system for changes. When enabled, watch mode detects file modifications, creations, and deletions in real-time and incrementally updates the graph database without manual intervention.

For manual graph updates, see [CLI Commands](#4.1). For integration with Claude Code's auto-update hooks, see [6.3 Auto-Update Hooks](). For the underlying incremental update logic, see [6.1 Incremental Update System]().

## Overview

Watch mode runs a background file system observer that triggers incremental graph updates whenever source files change. It uses a debouncing strategy to batch rapid successive changes into single update operations, minimizing parsing overhead during active development sessions.

**Key characteristics:**
- **Near real-time updates**: 300ms debounce window batches changes [code_review_graph/incremental.py:382-382]().
- **Incremental parsing**: Only changed files are re-parsed [code_review_graph/incremental.py:462-482]().
- **Respects ignore patterns**: Honors `.code-review-graphignore` and default exclusions [code_review_graph/incremental.py:161-202]().
- **Language-aware**: Only monitors files with recognized extensions [code_review_graph/incremental.py:410-412]().

Sources: [code_review_graph/incremental.py:161-202](), [code_review_graph/incremental.py:382-482]()

## Watch Mode Lifecycle

The lifecycle of watch mode begins with the `watch` function, which initializes the `watchdog` observer and enters a blocking loop until interrupted.

Title: Watch Mode State Machine
```mermaid
stateDiagram-v2
    [*] --> Idle: "code-review-graph watch"
    
    Idle --> Monitoring: "watch(repo_root, store)"
    
    state Monitoring {
        [*] --> Observing: "observer.start()"
        Observing --> DebounceWindow: "File event detected"
        DebounceWindow --> PendingQueue: "Add to _pending set"
        PendingQueue --> DebounceWindow: "Reset 300ms timer"
        DebounceWindow --> BatchUpdate: "Timer expires (_flush)"
        
        state BatchUpdate {
            [*] --> HashCheck: "file_hash(path)"
            HashCheck --> ParseFile: "Hash changed"
            HashCheck --> Skip: "Hash unchanged"
            ParseFile --> StoreNodes: "store_file_nodes_edges"
            StoreNodes --> StoreEdges
            StoreEdges --> CommitDB: "store.commit()"
            CommitDB --> [*]
            Skip --> [*]
        }
        
        BatchUpdate --> Observing: "Continue monitoring"
    }
    
    Monitoring --> Shutdown: "KeyboardInterrupt (Ctrl+C)"
    Shutdown --> [*]: "observer.stop(), observer.join()"
```

**Lifecycle stages:**

| Stage | Description | Implementation |
|-------|-------------|----------------|
| Initialization | Load ignore patterns, create observer | [code_review_graph/incremental.py:385-397]() |
| Monitoring | Recursive file system watch on `repo_root` | [code_review_graph/incremental.py:485-487]() |
| Event Detection | Capture `on_modified`, `on_created`, `on_deleted` | [code_review_graph/incremental.py:415-439]() |
| Debouncing | 300ms window collects pending changes | [code_review_graph/incremental.py:441-450]() |
| Batch Update | Process all pending files atomically | [code_review_graph/incremental.py:452-461]() |
| Shutdown | Clean observer stop on interrupt | [code_review_graph/incremental.py:494-497]() |

Sources: [code_review_graph/incremental.py:385-498]()

## Event Handling

Watch mode uses the `watchdog` library's `Observer` pattern with a custom `GraphUpdateHandler` subclass [code_review_graph/incremental.py:398-398](). The handler filters events through ignore patterns and language detection before queuing updates.

### Event Flow Diagram

This diagram bridges the natural language event concepts to the specific methods and classes used in the `incremental.py` module.

Title: GraphUpdateHandler Event Flow
```mermaid
flowchart TD
    FS["File System Event<br/>(modified/created/deleted)"] --> IsDir{"event.is_directory?"}
    IsDir -->|Yes| Discard1["Discard"]
    IsDir -->|No| RelPath["Compute relative path"]
    
    RelPath --> Ignore{"_should_ignore(rel, patterns)"}
    Ignore -->|Yes| Discard2["Discard"]
    Ignore -->|No| LangDetect{"parser.detect_language?"}
    
    LangDetect -->|No| Discard3["Discard"]
    LangDetect -->|Yes| EventType{"Event type"}
    
    EventType -->|modified/created| Schedule["_schedule(abs_path)"]
    EventType -->|deleted| RemoveDB["store.remove_file_data(rel)"]
    
    Schedule --> AddPending["Add to _pending set"]
    AddPending --> CancelTimer{"_timer is not None?"}
    CancelTimer -->|Yes| Cancel["_timer.cancel()"]
    CancelTimer -->|No| CreateTimer["Create new Timer"]
    Cancel --> CreateTimer
    CreateTimer --> SetTimer["threading.Timer(0.3, _flush)"]
    
    RemoveDB --> CommitImmediate["store.commit()"]
    CommitImmediate --> LogRemoved["Log removal"]
    
    SetTimer --> WaitDebounce["Wait 300ms"]
    WaitDebounce --> Flush["_flush()"]
    Flush --> CopyPending["Copy _pending, clear set"]
    CopyPending --> IterateFiles["For each file"]
    IterateFiles --> UpdateFile["_update_file(path)"]
    
    UpdateFile --> CheckExists{"path.exists()?"}
    CheckExists -->|No| SkipUpdate["Skip"]
    CheckExists -->|Yes| BinaryCheck{"_is_binary(path)?"}
    BinaryCheck -->|Yes| SkipBinary["Skip"]
    BinaryCheck -->|No| ComputeHash["file_hash(path)"]
    
    ComputeHash --> Parse["parser.parse_file(path)"]
    Parse --> Store["store.store_file_nodes_edges(...)"]
    Store --> SetMeta["Update metadata timestamp"]
    SetMeta --> CommitBatch["store.commit()"]
    CommitBatch --> LogUpdate["Log update"]
```

Sources: [code_review_graph/incremental.py:304-315](), [code_review_graph/incremental.py:398-483]()

### Event Handler Methods

The `GraphUpdateHandler` class implements three event callbacks:

**`on_modified(self, event)`** ([code_review_graph/incremental.py:415-419]())
- Triggered when a file is modified.
- Filters through `_should_handle()` check.
- Schedules file for debounced update via `_schedule()`.

**`on_created(self, event)`** ([code_review_graph/incremental.py:421-425]())
- Triggered when a new file is created.
- Same filtering and scheduling as `on_modified`.

**`on_deleted(self, event)`** ([code_review_graph/incremental.py:427-439]())
- Triggered when a file is deleted.
- Bypasses debouncing for immediate removal.
- Calls `store.remove_file_data()` directly to purge nodes and edges associated with the file [code_review_graph/incremental.py:435-435]().

Sources: [code_review_graph/incremental.py:398-439]()

## Debouncing Mechanism

Watch mode uses a sliding window debouncer to prevent excessive parsing during rapid-fire saves. The `_DEBOUNCE_SECONDS = 0.3` constant defines the batch window [code_review_graph/incremental.py:382-382]().

Title: Debounce Sequence Diagram
```mermaid
sequenceDiagram
    participant FS as "File System"
    participant Handler as "GraphUpdateHandler"
    participant Timer as "threading.Timer"
    participant Pending as "_pending set"
    participant Parser as "CodeParser"
    participant Store as "GraphStore"

    Note over FS,Store: Rapid save scenario (5 edits in 1 second)
    
    FS->>Handler: "on_modified(file_a.py)"
    Handler->>Handler: "_should_handle() → True"
    Handler->>Pending: "Add file_a.py"
    Handler->>Timer: "Create Timer(0.3s)"
    activate Timer
    
    Note over Timer: 100ms pass
    
    FS->>Handler: "on_modified(file_a.py)"
    Handler->>Pending: "file_a.py already in set"
    Handler->>Timer: "_timer.cancel()"
    deactivate Timer
    Handler->>Timer: "Create new Timer(0.3s)"
    activate Timer
    
    Note over Timer: 150ms pass
    
    FS->>Handler: "on_modified(file_b.ts)"
    Handler->>Pending: "Add file_b.ts"
    Handler->>Timer: "_timer.cancel()"
    deactivate Timer
    Handler->>Timer: "Create new Timer(0.3s)"
    activate Timer
    
    Note over Timer: 300ms pass (no new events)
    
    Timer->>Handler: "_flush()"
    deactivate Timer
    Handler->>Pending: "Copy [file_a.py, file_b.ts]"
    Handler->>Pending: "Clear set"
    
    loop For each file
        Handler->>Parser: "parse_file()"
        Parser-->>Handler: "nodes, edges"
        Handler->>Store: "store_file_nodes_edges()"
    end
    
    Handler->>Store: "commit()"
```

**Debouncing implementation:**

| Component | Role | Code Reference |
|-----------|------|----------------|
| `_pending` | Set of absolute file paths awaiting update | [code_review_graph/incremental.py:400-400]() |
| `_lock` | `threading.Lock()` for thread-safe access to pending set | [code_review_graph/incremental.py:401-401]() |
| `_timer` | Current active `threading.Timer` or `None` | [code_review_graph/incremental.py:402-402]() |
| `_schedule()` | Adds file to pending, resets timer | [code_review_graph/incremental.py:441-450]() |
| `_flush()` | Processes batch after timer expires | [code_review_graph/incremental.py:452-460]() |

Sources: [code_review_graph/incremental.py:382-483]()

## Multi-Repo Watch Daemon

For developers working across multiple repositories, `code-review-graph` provides a background daemon (`crg-daemon`) that orchestrates multiple watch processes.

### Daemon Architecture

The daemon reads from a global configuration file (`~/.code-review-graph/watch.toml`) and spawns child processes for each registered repository.

Title: Multi-Repo Watcher Architecture
```mermaid
graph TD
    CLI["crg-daemon start"] --> Daemon["WatchDaemon Class"]
    Config["~/.code-review-graph/watch.toml"] --> Daemon
    
    Daemon --> Child1["Subprocess: code-review-graph watch (Repo A)"]
    Daemon --> Child2["Subprocess: code-review-graph watch (Repo B)"]
    Daemon --> Child3["Subprocess: code-review-graph watch (Repo C)"]
    
    Child1 --> Log1["logs/repo-a.log"]
    Child2 --> Log2["logs/repo-b.log"]
    Child3 --> Log3["logs/repo-c.log"]
    
    Daemon --> Health["Health Check Loop"]
    Health -.->|Restart if dead| Child1
```

**Key Daemon Components:**
- **`WatchDaemon`**: Orchestrates child processes, manages PIDs, and monitors `watch.toml` for live configuration changes [code_review_graph/daemon.py:255-255]().
- **`DaemonConfig`**: Dataclass representing the global daemon settings, including poll intervals and log directories [code_review_graph/daemon.py:119-133]().
- **`WatchRepo`**: Represents a single repository root and its alias [code_review_graph/daemon.py:107-116]().

Sources: [code_review_graph/daemon.py:107-255](), [code_review_graph/daemon_cli.py:31-46]()

### Configuration (`watch.toml`)

The daemon configuration is stored in `~/.code-review-graph/watch.toml` [code_review_graph/daemon.py:43-45]().

```toml
[daemon]
session_name = "crg-watch"
log_dir = "/home/user/.code-review-graph/logs"
poll_interval = 2

[[repos]]
path = "/path/to/project-a"
alias = "alpha"

[[repos]]
path = "/path/to/project-b"
alias = "beta"
```

Sources: [code_review_graph/daemon.py:111-159](), [code_review_graph/daemon.py:167-185]()

## Usage

### Starting Watch Mode

```bash
code-review-graph watch
```

The command:
1. Detects project root via `find_project_root()` [code_review_graph/incremental.py:204-211]().
2. Opens existing graph database at `.code-review-graph/graph.db` via `get_db_path()` [code_review_graph/incremental.py:256-291]().
3. Loads ignore patterns from `.code-review-graphignore` [code_review_graph/incremental.py:304-315]().
4. Starts recursive file system observer via `watch()` [code_review_graph/incremental.py:485-487]().

Sources: [code_review_graph/incremental.py:204-490]()

### Stopping Watch Mode

Press `Ctrl+C` to trigger a `KeyboardInterrupt`. The observer cleanly shuts down:

```python
except KeyboardInterrupt:
    observer.stop()
observer.join()
logger.info("Watch stopped.")
```

Sources: [code_review_graph/incremental.py:494-497]()

## Performance and Resource Usage

### Resource Management
Watch mode maintains:
- One `watchdog.observers.Observer` thread per repository.
- One `threading.Timer` thread during debounce window (destroyed after flush).
- Shared SQLite connection pool via `GraphStore`.

### Efficiency
- **Hash comparison**: `_update_file` computes a `file_hash` and compares it against the stored hash in the database. If they match, parsing is skipped [code_review_graph/incremental.py:470-471]().
- **Binary detection**: Heuristic check `_is_binary` skips non-text files to avoid parser errors [code_review_graph/incremental.py:326-335]().

Sources: [code_review_graph/incremental.py:326-335](), [code_review_graph/incremental.py:462-482]()

## Thread Safety

Watch mode is designed for thread-safe operation within the `watchdog` framework:

**1. Lock-Protected Debouncer**
- `threading.Lock()` guards the `_pending` set and `_timer` access to prevent race conditions during concurrent file events [code_review_graph/incremental.py:401-401](), [code_review_graph/incremental.py:443-450]().

**2. Isolated Parsing**
- Each `_update_file` call uses the shared `CodeParser` and `GraphStore` but operates on a single file context before committing the batch [code_review_graph/incremental.py:462-482]().

Sources: [code_review_graph/incremental.py:401-482]()

## Ignore Patterns

Watch mode respects both default and custom ignore patterns to avoid monitoring irrelevant files like build artifacts.

### Default Patterns
Defined in `DEFAULT_IGNORE_PATTERNS` [code_review_graph/incremental.py:161-202]():
- `.code-review-graph/**`
- `node_modules/**`
- `.git/**`
- `__pycache__/**`
- `.venv/**`, `venv/**`
- `dist/**`, `build/**`, `.next/**`, `target/**`
- PHP/Ruby/Java specific directories (e.g., `vendor/`, `.bundle/`, `.gradle/`)

### Custom Patterns
Custom patterns are loaded from `.code-review-graphignore` in the repository root [code_review_graph/incremental.py:304-315](). Patterns are applied using `fnmatch.fnmatch` via `_should_ignore` [code_review_graph/incremental.py:345-356]().

Sources: [code_review_graph/incremental.py:161-202](), [code_review_graph/incremental.py:304-356]()

---

# Page: Graph Visualization

# Graph Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [code_review_graph/assets/d3.v7.min.js](code_review_graph/assets/d3.v7.min.js)
- [code_review_graph/visualization.py](code_review_graph/visualization.py)
- [diagrams/diagram2_architecture_pipeline.png](diagrams/diagram2_architecture_pipeline.png)
- [diagrams/diagram7_mcp_integration_flow.png](diagrams/diagram7_mcp_integration_flow.png)
- [diagrams/diagram8_supported_platforms.png](diagrams/diagram8_supported_platforms.png)
- [diagrams/diagram9_language_coverage.png](diagrams/diagram9_language_coverage.png)
- [tests/test_visualization.py](tests/test_visualization.py)

</details>



## Purpose and Scope

This page describes the interactive D3.js-based graph visualization feature of `code-review-graph`. The visualization provides a visual exploration interface for your codebase's knowledge graph, showing nodes (Files, Classes, Functions, Types, Tests) and edges (CALLS, IMPORTS_FROM, INHERITS, IMPLEMENTS, CONTAINS, TESTED_BY, DEPENDS_ON) as an interactive force-directed layout [code_review_graph/visualization.py:1-14]().

The visualization is designed to handle large codebases by starting in a collapsed state and providing tools for filtering, selective expansion, and community-level aggregation [code_review_graph/visualization.py:7-14](). It uses a dark theme and includes a legend, tooltips, and a stats bar for technical analysis [code_review_graph/visualization.py:4-5]().

**Sources:** [code_review_graph/visualization.py:1-14]()

---

## Generating the Visualization

The visualization is generated via the CLI and saved as a self-contained HTML file.

```bash
code-review-graph visualize
```

The underlying implementation in `code_review_graph/visualization.py` performs the following steps:
1.  **Data Extraction**: Queries the `GraphStore` (SQLite) for all nodes and edges via `export_graph_data` [code_review_graph/visualization.py:172-184]().
2.  **Name Resolution**: Resolves unqualified edge targets (common in C/C++ bare includes or Python imports) to full `qualified_name` identifiers using a suffix-based index [code_review_graph/visualization.py:98-132]().
3.  **Asset Bundling**: Copies a vendored `d3.v7.min.js` next to the HTML to ensure offline support, verified by a pinned SRI hash [code_review_graph/visualization.py:32-38](), [code_review_graph/visualization.py:56-84]().
4.  **HTML Generation**: Injects the serialized JSON data into a D3.js template using `generate_html` [code_review_graph/visualization.py:216-219]().

**Workflow: Data Flow to Browser**

```mermaid
flowchart TD
    subgraph "Backend_Python_Space"
        GS["GraphStore_SQLite"]
        EX["export_graph_data"]
        RI["_build_name_index"]
        RT["_resolve_target"]
        WA["_write_d3_asset"]
    end

    subgraph "Frontend_Browser_Space"
        D3["d3.v7.min.js"]
        FS["D3_Force_Simulation"]
        SVG["SVG_Rendering"]
        AGG["Community_Aggregation"]
    end

    GS -- "get_nodes_by_file" --> EX
    EX -- "Node_Names" --> RI
    RI -- "Suffix_Map" --> RT
    RT -- "Resolved_QN" --> EX
    WA -- "SRI_Verified_JS" --> D3
    EX -- "JSON_Payload" --> FS
    D3 --> FS
    FS -- "Node_Count_Threshold" --> AGG
    AGG --> SVG
    FS --> SVG
```

**Sources:** [code_review_graph/visualization.py:32-84](), [code_review_graph/visualization.py:98-132](), [code_review_graph/visualization.py:172-185](), [tests/test_visualization.py:215-228]()

---

## Implementation Details

### Qualified Name Resolution
Because parsers may emit bare filenames or module paths, the visualization engine builds a `name_index` to map these short names to absolute `qualified_name` paths [code_review_graph/visualization.py:98-105](). 

The `_resolve_target` function uses heuristics to disambiguate multiple candidates:
1.  **Direct Match**: Checks if the target is already a known `qualified_name` [code_review_graph/visualization.py:146-147]().
2.  **Same File**: Prefers a target in the same file as the source by splitting the qualified name at `::` [code_review_graph/visualization.py:157-160]().
3.  **Same Directory**: Prefers a target in the same directory using path suffix matching [code_review_graph/visualization.py:162-166]().
4.  **Fallback**: Picks the first match to avoid dropping the edge [code_review_graph/visualization.py:169]().

### Large Graph Rendering Modes
To prevent browser performance degradation, the visualization switches modes based on thresholds (`DEFAULT_MAX_FULL_NODES` = 3000) [code_review_graph/visualization.py:94-95]().
-   **full**: Renders every node (default behavior for small graphs) [code_review_graph/visualization.py:8]().
-   **community**: Aggregates by community; nodes with the same `community_id` are grouped into super-nodes [code_review_graph/visualization.py:9](), [code_review_graph/visualization.py:182]().
-   **file**: Aggregates by file; each file is a node regardless of internal functions/classes [code_review_graph/visualization.py:10]().
-   **auto**: Automatically chooses community or file aggregation if node or edge counts exceed thresholds [code_review_graph/visualization.py:11-13]().

**Sources:** [code_review_graph/visualization.py:7-14](), [code_review_graph/visualization.py:94-95](), [code_review_graph/visualization.py:146-169]()

---

## Interactive Features

### Selective Exploration
The visualization starts in a manageable state where complex structures can be navigated:
-   **Drill-down**: In community mode, users can double-click a super-node to drill down into its members [code_review_graph/visualization.py:9]().
-   **Stats Bar**: Displays the total count of nodes and edges currently in the view [code_review_graph/visualization.py:5]().
-   **Legend**: Allows toggling visibility of node types (e.g., File vs Function) and edge types [code_review_graph/visualization.py:5]().

### Search Functionality
The `_build_name_index` creates multiple searchable keys for every node [code_review_graph/visualization.py:107-132]():
-   Bare name (e.g., `login`).
-   File suffix (e.g., `auth.py::login`).
-   Module-style path (e.g., `src.auth.login`).
-   C/C++ style include suffixes (e.g., `trading/Foo.hpp`).

**Entity to Visual Mapping**

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        F["NodeInfo_Kind_File"]
        C["NodeInfo_Kind_Class"]
        FN["NodeInfo_Kind_Function"]
        E["EdgeInfo_Kind_CALLS"]
    end

    subgraph "Visualization_Engine"
        ND["node_to_dict"]
        ED["edge_to_dict"]
        JS["D3_Force_Layout"]
    end

    F -- "qualified_name" --> ND
    C -- "parent_name" --> ND
    FN -- "params" --> ND
    E -- "source/target" --> ED
    
    ND --> JS
    ED --> JS
    
    JS -- "O(N log N) force" --> SVG["SVG_Circle_Element"]
    JS -- "O(E) link force" --> LINE["SVG_Line_Element"]

    click SVG "Toggle_Collapse_State"
```

**Sources:** [code_review_graph/visualization.py:28](), [code_review_graph/visualization.py:86-95](), [code_review_graph/visualization.py:107-132](), [tests/test_visualization.py:60-154]()

---

## Security and Assets

The visualization is designed for secure, offline use in enterprise environments:
-   **Offline Readiness**: D3.js is bundled locally [code_review_graph/visualization.py:32-35]().
-   **SRI Protection**: Both the local file and CDN fallback use Subresource Integrity (`sha384-CjloA8...`) to prevent tampering [code_review_graph/visualization.py:38](), [SECURITY.md:46-47]().
-   **XSS Mitigation**: The generator uses `escH()` for HTML entity escaping and escapes `</script>` tags within the JSON payload [SECURITY.md:43]().
-   **Asset Verification**: The `_write_d3_asset` function calculates a SHA384 digest of the bundled file and refuses to write it if the hash does not match the pinned SRI [code_review_graph/visualization.py:71-78]().

**Sources:** [code_review_graph/visualization.py:32-84](), [SECURITY.md:43-53]()

---

# Page: VS Code Extension

# VS Code Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code-review-graph-vscode/CHANGELOG.md](code-review-graph-vscode/CHANGELOG.md)
- [code-review-graph-vscode/LICENSE](code-review-graph-vscode/LICENSE)
- [code-review-graph-vscode/README.md](code-review-graph-vscode/README.md)
- [code-review-graph-vscode/media/icons/icon.png](code-review-graph-vscode/media/icons/icon.png)
- [code-review-graph-vscode/package-lock.json](code-review-graph-vscode/package-lock.json)
- [code-review-graph-vscode/package.json](code-review-graph-vscode/package.json)
- [code-review-graph-vscode/src/backend/cli.ts](code-review-graph-vscode/src/backend/cli.ts)
- [code-review-graph-vscode/src/backend/sqlite.ts](code-review-graph-vscode/src/backend/sqlite.ts)
- [code-review-graph-vscode/src/extension.ts](code-review-graph-vscode/src/extension.ts)
- [code-review-graph-vscode/src/features/scmDecorations.ts](code-review-graph-vscode/src/features/scmDecorations.ts)
- [code-review-graph-vscode/src/views/graphWebview.ts](code-review-graph-vscode/src/views/graphWebview.ts)
- [code-review-graph-vscode/src/webview/graph.ts](code-review-graph-vscode/src/webview/graph.ts)
- [code_review_graph/migrations.py](code_review_graph/migrations.py)
- [tests/test_migrations.py](tests/test_migrations.py)

</details>



The `code-review-graph` VS Code extension provides a visual and interactive interface for exploring code dependencies, analyzing blast radius, and performing context-aware code reviews. It bridges the gap between the local source code and the structural metadata stored in the graph database.

## Overview and Installation

The extension acts as a frontend to the `code-review-graph` Python CLI. It requires the CLI to be installed on the host system to perform graph builds and updates.

### Requirements
- **VS Code**: 1.85+ [[code-review-graph-vscode/package.json:22-24]]()
- **Python**: 3.10+ (for the backend CLI) [[code-review-graph-vscode/README.md:39-39]]()
- **Backend**: `code-review-graph` package installed via `pip`, `pipx`, or `uv` [[code-review-graph-vscode/README.md:30-37]]().

### Installation Data Flow
The extension includes an `Installer` class and a `CliWrapper` to manage the backend lifecycle.

1. **Detection**: `CliWrapper.isInstalled()` checks for the `code-review-graph` binary by running `--version` [[code-review-graph-vscode/src/backend/cli.ts:26-37]]().
2. **Auto-Installation**: If missing, `CliWrapper.detectPythonInstaller()` identifies available package managers in preference order: `uv`, `pipx`, then `pip` [[code-review-graph-vscode/src/backend/cli.ts:107-124]]().
3. **Execution**: `CliWrapper.installBackend()` invokes the chosen installer to fetch the CLI [[code-review-graph-vscode/src/backend/cli.ts:129-155]]().

Sources: [[code-review-graph-vscode/package.json:1-30]](), [[code-review-graph-vscode/src/backend/cli.ts:1-155]](), [[code-review-graph-vscode/README.md:26-40]]()

## Architecture and Data Flow

The extension follows a three-tier architecture: the VS Code Extension Host (TypeScript), the Interactive Webview (D3.js), and the SQLite database (created by the Python CLI).

### Component Interaction

| Component | Responsibility | Technology |
| :--- | :--- | :--- |
| `SqliteReader` | Read-only access to `graph.db` with WAL support | `better-sqlite3` [[code-review-graph-vscode/src/backend/sqlite.ts:1-9]]() |
| `CliWrapper` | Invokes Python CLI for writes/updates | `child_process.execFile` [[code-review-graph-vscode/src/backend/cli.ts:1-5]]() |
| `TreeProviders` | Populates the "Code Graph" and "Blast Radius" sidebars | `vscode.TreeDataProvider` [[code-review-graph-vscode/src/extension.ts:8-12]]() |
| `GraphWebviewPanel` | Interactive force-directed visualization | D3.js [[code-review-graph-vscode/src/views/graphWebview.ts:1-7]]() |

### System Integration Diagram

Title: VS Code Extension Data Flow
```mermaid
graph TD
    subgraph "VS_Code_Extension_Host"
        ["extension.ts"] --> ["SqliteReader"]
        ["extension.ts"] --> ["CliWrapper"]
        ["extension.ts"] --> ["CodeGraphTreeProvider"]
    end

    subgraph "Filesystem"
        ["graph.db"] -- "Read Queries" --> ["SqliteReader"]
        ["Source Code"] -- "Parsed by" --> ["Python CLI"]
        ["Python CLI"] -- "Writes" --> ["graph.db"]
    end

    subgraph "UI_Layer"
        ["CodeGraphTreeProvider"] -- "Renders" --> ["Sidebar Tree View"]
        ["extension.ts"] -- "postMessage" --> ["GraphWebviewPanel"]
        ["GraphWebviewPanel"] -- "D3.js" --> ["Interactive Graph"]
    end

    ["CliWrapper"] -- "spawn" --> ["Python CLI"]
```
Sources: [[code-review-graph-vscode/src/extension.ts:1-21]](), [[code-review-graph-vscode/src/backend/sqlite.ts:156-185]](), [[code-review-graph-vscode/src/views/graphWebview.ts:156-173]]()

## Core Features

### Tree Views and Navigation
The extension contributes three primary views to the `codeReviewGraph` container in the Activity Bar [[code-review-graph-vscode/package.json:39-63]]():
1. **Code Graph**: A hierarchical view of the project's `File`, `Class`, `Function`, `Type`, and `Test` nodes [[code-review-graph-vscode/src/backend/sqlite.ts:43-43]]().
2. **Blast Radius**: Shows the results of impact analysis for the currently selected symbol.
3. **Stats**: Displays graph metadata such as node/edge counts and last update time [[code-review-graph-vscode/src/backend/sqlite.ts:80-89]]().

**Navigation**: Clicking a node in any tree view triggers `navigateToNode`, which opens the corresponding file and scrolls to the `lineStart` defined in the database [[code-review-graph-vscode/src/extension.ts:64-75]]().

### Blast Radius and Review Commands
The extension provides specialized commands for tracing code impact:
- **Show Blast Radius**: Computes the impact radius for a symbol at a specific depth (default 2, max 10) [[code-review-graph-vscode/src/extension.ts:138-187]]() [[code-review-graph-vscode/package.json:181-186]]().
- **Find Callers/Callees**: Traces incoming and outgoing function calls using `getEdgesByTarget` and `getEdgesBySource` [[code-review-graph-vscode/src/extension.ts:191-230]]().
- **Review Changes**: Integrates with Git to analyze modified files and visualize the downstream impact via `reviewChanges` command [[code-review-graph-vscode/package.json:106-109]]().
- **Query Graph**: Offers 8 patterns including `callers_of`, `callees_of`, `imports_of`, and `tests_for` [[code-review-graph-vscode/package.json:59-59]]() [[code-review-graph-vscode/CHANGELOG.md:16-16]]().

### Cursor-Aware Resolution
Commands are cursor-aware, resolving symbols based on the current editor's file and line position. If an exact match is not found, the extension employs a fuzzy fallback search to identify the closest node in the graph [[code-review-graph-vscode/CHANGELOG.md:21-22]]().

Sources: [[code-review-graph-vscode/package.json:38-130]](), [[code-review-graph-vscode/src/extension.ts:64-75]](), [[code-review-graph-vscode/CHANGELOG.md:8-23]]()

## Interactive Graph Webview

The `GraphWebviewPanel` provides a D3.js-powered force-directed graph. It supports bidirectional synchronization: clicking a node in the graph reveals it in the VS Code editor and the sidebar tree view via the `nodeClicked` message [[code-review-graph-vscode/src/views/graphWebview.ts:127-139]]().

### Webview Data Flow Diagram

Title: Webview Communication (Natural Language to Code Entity)
```mermaid
sequenceDiagram
    participant U as "User"
    participant W as "Webview (graph.ts)"
    participant E as "GraphWebviewPanel (Extension)"
    participant DB as "SqliteReader"

    U->>W: "Click Node (e.g. auth_service.login)"
    W->>E: "postMessage({command: 'nodeClicked', qualifiedName: '...'})"
    E->>DB: "getNode('auth_service.login')"
    DB-->>E: "returns GraphNode { filePath: 'auth.py', lineStart: 42 }"
    E->>U: "vscode.window.showTextDocument('auth.py', line: 42)"
```
Sources: [[code-review-graph-vscode/src/views/graphWebview.ts:118-149]](), [[code-review-graph-vscode/src/backend/sqlite.ts:250-264]](), [[code-review-graph-vscode/src/webview/graph.ts:1-7]]()

### Implementation Details
- **Data Serialization**: The webview receives data via `sendGraphData()`. If an `ImpactRadius` is provided, it filters the graph to only show the affected subgraph [[code-review-graph-vscode/src/views/graphWebview.ts:156-165]]().
- **Performance**: To prevent UI lag, the extension enforces a `graph.maxNodes` limit (default 500). If nodes exceed this, the list is sliced and related edges are filtered [[code-review-graph-vscode/src/views/graphWebview.ts:174-186]]().
- **Visual Mapping**: `graph.ts` maps `NodeKind` to specific shapes and colors [[code-review-graph-vscode/src/webview/graph.ts:72-102]]():
    - `File`: Circle (`#58a6ff`) [[code-review-graph-vscode/src/webview/graph.ts:81]]()
    - `Class`: Square (`#f0883e`) [[code-review-graph-vscode/src/webview/graph.ts:82]]()
    - `Function`: Triangle (`#3fb950`) [[code-review-graph-vscode/src/webview/graph.ts:83]]()
    - `Test`: Diamond (`#d2a8ff`) [[code-review-graph-vscode/src/webview/graph.ts:84]]()
    - `Type`: Cross (`#8b949e`) [[code-review-graph-vscode/src/webview/graph.ts:85]]()
- **Theming**: The webview listens for theme changes via `onDidChangeActiveColorTheme` and propagates `setTheme` messages to D3 [[code-review-graph-vscode/src/views/graphWebview.ts:48-60]]().

Sources: [[code-review-graph-vscode/src/views/graphWebview.ts:156-218]](), [[code-review-graph-vscode/src/webview/graph.ts:17-112]]()

## Configuration and Settings

Users can customize the extension behavior through `settings.json` [[code-review-graph-vscode/package.json:167-250]]():

| Key | Default | Description |
| :--- | :--- | :--- |
| `codeReviewGraph.cliPath` | `""` | Path to the `code-review-graph` binary [[code-review-graph-vscode/package.json:170]](). |
| `codeReviewGraph.autoUpdate` | `true` | Automatically run `update` on file save [[code-review-graph-vscode/package.json:176]](). |
| `codeReviewGraph.blastRadiusDepth` | `2` | Traversal depth for impact analysis [[code-review-graph-vscode/package.json:181]](). |
| `codeReviewGraph.graph.maxNodes` | `500` | Max nodes to render in the D3 visualization [[code-review-graph-vscode/package.json:254]](). |
| `codeReviewGraph.graph.defaultEdges` | `[...]` | List of edge types (CALLS, IMPORTS_FROM, etc.) shown by default [[code-review-graph-vscode/package.json:223-232]](). |

### Incremental Updates and Schema Compatibility
When `autoUpdate` is enabled, the extension monitors file saves and triggers `CliWrapper.updateGraph()`. The `SqliteReader` maintains a read-only connection to the database using `WAL` (Write-Ahead Logging) mode and a `busy_timeout` of 5000ms to ensure compatibility with the Python backend's concurrent write operations [[code-review-graph-vscode/src/backend/sqlite.ts:186-187]](). 

The extension also performs schema compatibility checks via `checkSchemaCompatibility()`, verifying that the `metadata` table's `schema_version` does not exceed the supported version (currently v9) [[code-review-graph-vscode/src/backend/sqlite.ts:194-226]]() [[code-review-graph-vscode/src/backend/sqlite.ts:215]]() [[code_review_graph/migrations.py:215]]().

Sources: [[code-review-graph-vscode/package.json:167-250]](), [[code-review-graph-vscode/src/backend/sqlite.ts:180-226]](), [[code-review-graph-vscode/src/backend/cli.ts:78-80]](), [[code_review_graph/migrations.py:215-215]]()

---

# Page: MCP Tools Reference

# MCP Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code_review_graph/http_origin_guard.py](code_review_graph/http_origin_guard.py)
- [code_review_graph/main.py](code_review_graph/main.py)
- [code_review_graph/tools/query.py](code_review_graph/tools/query.py)
- [tests/test_agent_transparency.py](tests/test_agent_transparency.py)
- [tests/test_http_origin_guard.py](tests/test_http_origin_guard.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_tools.py](tests/test_tools.py)

</details>



This page provides a complete reference for the MCP (Model Context Protocol) tools exposed by `code-review-graph`. These tools enable Claude Code and other MCP clients to query and manipulate the code knowledge graph through a standardized JSON-RPC interface.

For detailed usage examples within Claude Code workflows, see [Claude Code Integration](#4.2). For implementation details of the MCP server, see [MCP Server Implementation](#7.4). For the sub-categories of tools:
- Graph management: see [Graph Management Tools](#5.1)
- Querying: see [Query Tools](#5.2)
- Impact analysis: see [Impact Analysis Tools](#5.3)
- Review context: see [Review Context Tools](#5.4)
- Semantic search: see [Semantic Search Tools](#5.5)
- Utility & Advanced tools: see [Utility Tools](#5.6) and [Advanced Analysis Tools](#5.7)

---

## Tool Ecosystem Overview

The MCP server exposes **30 tools** that form a cohesive API for graph-based code analysis [code_review_graph/main.py:99-640](). These tools are registered with the `FastMCP` server to provide structural context to LLMs while minimizing token usage [code_review_graph/main.py:89-96]().

| Tool Name | Category | Primary Purpose | File Reference |
|-----------|----------|-----------------|----------------|
| `get_minimal_context_tool` | Context | Ultra-compact (~100 tokens) task entry point | [code_review_graph/main.py:191-220]() |
| `build_or_update_graph_tool` | Management | Parse codebase and construct/update graph | [code_review_graph/main.py:99-148]() |
| `run_postprocess_tool` | Management | Run flows, communities, and FTS indexing | [code_review_graph/main.py:151-188]() |
| `get_impact_radius_tool` | Analysis | Calculate blast radius of changes via BFS | [code_review_graph/main.py:246-278]() |
| `query_graph_tool` | Query | Execute predefined graph traversal patterns | [code_review_graph/main.py:281-314]() |
| `get_review_context_tool` | Review | Generate review-optimized context snippets | [code_review_graph/main.py:339-368]() |
| `detect_changes_tool` | Review | Risk-scored change impact analysis | [code_review_graph/main.py:598-618]() |
| `semantic_search_nodes_tool` | Search | Find nodes by semantic similarity or keywords | [code_review_graph/main.py:317-336]() |
| `list_flows_tool` | Advanced | List execution flows sorted by criticality | [code_review_graph/main.py:441-452]() |
| `list_communities_tool` | Advanced | List detected code communities (Leiden algorithm) | [code_review_graph/main.py:491-502]() |

Sources: [code_review_graph/main.py:32-64](), [code_review_graph/main.py:99-640]()

---

## MCP Protocol Integration

### Tool Invocation via FastMCP Server

```mermaid
graph TB
    subgraph "Natural Language Space (Claude Code)"
        User["User Input<br/>'Review my changes'"]
        ClaudeSkill["Skill Orchestration<br/>review-delta / review-pr"]
        MinContext["get_minimal_context_tool<br/>(Task Routing)"]
    end
    
    subgraph "MCP Protocol Layer"
        StdIO["stdio Transport<br/>JSON-RPC 2.0"]
        MCPConfig[".mcp.json<br/>uvx code-review-graph serve"]
    end
    
    subgraph "Code Entity Space (FastMCP Server)"
        ToolRegistry["Tool Registry<br/>30 Registered Tools"]
        ToolDispatcher["Tool Dispatcher<br/>Parameter Validation"]
        
        subgraph "Logic Implementations"
            T_Build["build_or_update_graph"]
            T_Impact["get_impact_radius"]
            T_Query["query_graph"]
            T_Flows["list_flows / get_flow"]
        end
    end
    
    subgraph "Storage & Parsing"
        GraphStore["GraphStore<br/>.code-review-graph/graph.db"]
        SQLiteWAL["SQLite WAL Mode<br/>(High Concurrency)"]
        TreeSitter["CodeParser<br/>Tree-sitter AST"]
    end
    
    User --> ClaudeSkill
    ClaudeSkill --> MinContext
    MinContext --> StdIO
    StdIO --> ToolRegistry
    ToolRegistry --> ToolDispatcher
    
    ToolDispatcher --> T_Build & T_Impact & T_Query & T_Flows
    
    T_Build --> TreeSitter
    TreeSitter --> GraphStore
    T_Impact --> GraphStore
    GraphStore --> SQLiteWAL
```

**MCP Protocol Integration Architecture**

The server is implemented using `FastMCP` and communicates via `stdio` transport by default [code_review_graph/main.py:1-9](), [code_review_graph/main.py:89-96](). The server process manages a `GraphStore` which uses a SQLite database in WAL mode for persistent storage [code_review_graph/graph.py:50-58](). Long-running tools like `build_or_update_graph_tool` and `run_postprocess_tool` are executed in background threads via `asyncio.to_thread` to keep the MCP event loop responsive, particularly on Windows [code_review_graph/main.py:148-148](), [tests/test_main.py:150-172]().

Sources: [code_review_graph/main.py:1-188](), [code_review_graph/graph.py:50-80](), [tests/test_main.py:150-181]()

---

## Common Parameter Patterns

All tools follow consistent parameter conventions to ensure interoperability and token efficiency:

### Token Optimization Parameters
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `detail_level` | `str` | `"standard"` | Use `"minimal"` for compact output to reduce token usage [code_review_graph/tools/query.py:124-124](). |
| `task` | `str` | `""` | Natural language task description for tool routing in `get_minimal_context` [code_review_graph/main.py:193-193](). |

### Repository & Git Parameters
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `repo_root` | `str \| None` | `None` | Auto-detected; explicit path wins over CLI flag [code_review_graph/main.py:73-86](). |
| `base` | `str` | `"HEAD~1"` | Git ref for diffing and incremental updates [code_review_graph/main.py:103-103](). |
| `postprocess` | `str` | `"full"` | `"full"`, `"minimal"`, or `"none"` to control build speed [code_review_graph/main.py:104-104](). |

Sources: [code_review_graph/main.py:73-137](), [code_review_graph/tools/query.py:107-124](), [tests/test_main.py:34-64]()

---

## Response Structure Patterns

### Node Schema
All tools returning code entities use a structure derived from the graph schema [code_review_graph/graph.py:158-181]():

```json
{
  "kind": "Function",          // File, Class, Function, Type, Test, etc.
  "name": "login",
  "qualified_name": "/repo/auth.py::AuthService.login",
  "file_path": "/repo/auth.py",
  "line_start": 10,
  "line_end": 20,
  "language": "python"
}
```

### Edge Schema
Relationships represent the structural dependencies between nodes [code_review_graph/graph.py:184-197]():

```json
{
  "kind": "CALLS",             // CALLS, IMPORTS_FROM, INHERITS, CONTAINS
  "source": "/repo/main.py::process",
  "target": "/repo/auth.py::AuthService.login",
  "line": 10
}
```

Sources: [code_review_graph/graph.py:158-197](), [tests/test_tools.py:45-90]()

---

## Tool Composition Patterns

### Workflow: Task Initialization to Review

```mermaid
graph LR
    subgraph "Natural Language Input"
        Task["Task: 'Review PR'"]
    end
    
    subgraph "Context Strategy"
        MinCtx["get_minimal_context_tool<br/>(~100 tokens)"]
    end
    
    subgraph "Entity Analysis"
        Detect["detect_changes_tool<br/>(Risk Scoring)"]
        Flows["get_affected_flows_tool<br/>(Impact Tracing)"]
    end
    
    subgraph "Source Context"
        Review["get_review_context_tool<br/>(Focused Snippets)"]
    end
    
    Task --> MinCtx
    MinCtx -- "Suggests" --> Detect
    Detect --> Flows
    Flows --> Review
```

**Tool Composition for Token-Efficient Reviews**
The recommended entry point is `get_minimal_context_tool`, which analyzes the task and returns graph stats, risk scores, and suggested next tools in a single compact response [code_review_graph/main.py:191-220](). For reviews, agents should follow the sequence from change detection to affected flow analysis before requesting source snippets [code_review_graph/tools/review.py:15-50]().

Sources: [code_review_graph/main.py:191-220](), [code_review_graph/tools/review.py:15-80]()

---

## Query Patterns Quick Reference

The `query_graph_tool` implements multiple predefined traversal patterns [code_review_graph/tools/query.py:26-43]():

| Pattern | Description | Use Case |
|---------|-------------|----------|
| `callers_of` | Find functions calling the target | Find breaking changes in API consumers |
| `callees_of` | Find functions called by target | Understand implementation dependencies |
| `imports_of` | Find what the target imports | Analyze module dependencies |
| `importers_of` | Find files importing the target | Map internal library usage |
| `children_of` | Find nodes in a file or class | Structural exploration |
| `tests_for` | Find tests for the target | Verify test coverage for a change |
| `inheritors_of` | Find classes inheriting from target | Analyze polymorphism impact |
| `file_summary` | Get all nodes in a file | High-level file overview |

Sources: [code_review_graph/tools/query.py:26-43](), [code_review_graph/main.py:281-314]()

---

## Complete Tool Listing

### 1. Graph Management Tools
**Purpose:** Initialize or refresh the graph. Performs incremental updates by default using file hashes.
- `build_or_update_graph_tool`: Primary build entry point [code_review_graph/main.py:99-148]().
- `run_postprocess_tool`: Independent execution of flows, communities, and FTS [code_review_graph/main.py:151-188]().
**For details, see [Graph Management Tools](#5.1)**

### 2. Query & Analysis Tools
**Purpose:** Structural exploration and dependency analysis.
- `get_minimal_context_tool`: Ultra-compact task entry point [code_review_graph/main.py:191-220]().
- `get_impact_radius_tool`: BFS-based dependency analysis [code_review_graph/main.py:246-278]().
- `query_graph_tool`: Relationship traversal patterns [code_review_graph/main.py:281-314]().
**For details, see [Query Tools](#5.2) and [Impact Analysis Tools](#5.3)**

### 3. Review & Search Tools
**Purpose:** Focused context generation and semantic retrieval.
- `get_review_context_tool`: Focused source snippets for reviews [code_review_graph/main.py:339-368]().
- `semantic_search_nodes_tool`: Hybrid keyword + vector search [code_review_graph/main.py:317-336]().
- `embed_graph_tool`: Vector generation for search [code_review_graph/main.py:371-389]().
**For details, see [Review Context Tools](#5.4) and [Semantic Search Tools](#5.5)**

### 4. Advanced Analysis Tools
**Purpose:** Architectural insights, flows, and community detection.
- `list_flows_tool` / `get_flow_tool`: Execution flow tracing [code_review_graph/main.py:441-463]().
- `list_communities_tool` / `get_community_tool`: Module clustering [code_review_graph/main.py:491-513]().
- `get_architecture_overview_tool`: High-level community-based overview [code_review_graph/main.py:516-525]().
- `detect_changes_tool`: Risk-scored change impact analysis [code_review_graph/main.py:598-618]().
- `refactor_tool`: Rename preview and dead code analysis [code_review_graph/main.py:621-640]().
**For details, see [Advanced Analysis Tools](#5.7)**

Sources: [code_review_graph/main.py:32-64](), [code_review_graph/main.py:99-640]()

---

# Page: Graph Management Tools

# Graph Management Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code_review_graph/http_origin_guard.py](code_review_graph/http_origin_guard.py)
- [code_review_graph/main.py](code_review_graph/main.py)
- [code_review_graph/postprocessing.py](code_review_graph/postprocessing.py)
- [code_review_graph/tools/build.py](code_review_graph/tools/build.py)
- [tests/test_http_origin_guard.py](tests/test_http_origin_guard.py)
- [tests/test_integration_git.py](tests/test_integration_git.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_postprocessing.py](tests/test_postprocessing.py)

</details>



This document covers the `build_or_update_graph_tool`, the primary MCP tool for creating and maintaining the code knowledge graph. This tool is the entry point for all graph construction operations, whether building a graph from scratch or incrementally updating it after code changes.

For querying the graph after it's built, see [5.2 Query Tools](). For analyzing the impact of changes, see [5.3 Impact Analysis Tools]().

---

## Overview

The `build_or_update_graph_tool` is an MCP tool that parses source code using Tree-sitter, extracts structural information (classes, functions, imports, calls), and stores it in a SQLite-backed graph database. The tool operates in two modes:

1.  **Full Build Mode**: Parses all files in the repository and creates a complete graph from scratch. [code_review_graph/tools/build.py:11]()
2.  **Incremental Update Mode**: Parses only changed files and their dependents, typically completing in under 2 seconds. [code_review_graph/tools/build.py:12-13]()

The tool automatically detects which files have changed using git, computes file hashes to avoid redundant parsing, and maintains referential integrity by updating dependent files.

**Build Mode Decision Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Invoke["User calls 'build_or_update_graph_tool'"]
        CheckParam{"Check 'full_rebuild' parameter"}
    end

    subgraph "Code Entity Space"
        BuildFunc["build_or_update_graph()"]
        FullBuild["full_build()"]
        IncrUpdate["incremental_update()"]
        GitDiff["get_changed_files()"]
        Store["GraphStore.upsert_node()"]
        FTS["rebuild_fts_index()"]
        Flows["trace_flows()"]
    end

    Invoke --> BuildFunc
    BuildFunc --> CheckParam
    CheckParam -->|True| FullBuild
    CheckParam -->|False| IncrUpdate
    
    FullBuild --> Store
    IncrUpdate --> GitDiff
    GitDiff --> Store
    
    Store --> FTS
    FTS --> Flows
    Flows --> Response["Return build_result dict"]
```

Sources: [code_review_graph/main.py:100-148](), [code_review_graph/tools/build.py:10-15](), [code_review_graph/postprocessing.py:1-18]()

---

## Tool Invocation

The tool is registered as an MCP tool via `FastMCP` and is implemented as an `async` coroutine to prevent blocking the MCP event loop during long-running builds. [code_review_graph/main.py:89-96](), [code_review_graph/main.py:100-148](), [tests/test_main.py:150-181]()

### Direct MCP Tool Call

```json
{
  "name": "build_or_update_graph_tool",
  "arguments": {
    "full_rebuild": false,
    "repo_root": null,
    "base": "HEAD~1",
    "postprocess": "full",
    "recurse_submodules": null,
    "embedding_provider": "openai",
    "embedding_model": "text-embedding-3-small"
  }
}
```

### CLI Equivalent

The CLI commands map directly to these underlying functions:
*   `code-review-graph build`: Triggers `full_rebuild=True`.
*   `code-review-graph update`: Triggers `incremental_update` with `base=HEAD~1`.

Sources: [code_review_graph/main.py:1-9](), [code_review_graph/main.py:100-148]()

---

## Parameters Reference

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `full_rebuild` | `bool` | `False` | When `True`, re-parses every file. When `False`, performs an incremental update. |
| `repo_root` | `str \| None` | `None` | Repository root path. Auto-detected if omitted. |
| `base` | `str \| None` | `None` | Git ref to diff against for incremental updates. |
| `postprocess` | `str` | `"full"` | Post-processing level: `"full"`, `"minimal"`, or `"none"`. |
| `recurse_submodules` | `bool \| None` | `None` | If True, include git submodules. Falls back to env var. |
| `embedding_provider` | `str \| None` | `None` | Provider for explicit post-build embedding refresh. |
| `embedding_model` | `str \| None` | `None` | Model for explicit post-build embedding refresh. |

### Parameter Details

**`full_rebuild`**
Controls whether the tool performs a complete re-parse or an incremental update. The tool calls `full_build()` if this is true, otherwise it calls `incremental_update()`. [code_review_graph/main.py:123-124]()

**`repo_root`**
Resolution follows a specific precedence: 1) Explicit tool argument, 2) `--repo` CLI flag (captured in `_default_repo_root`), 3) Auto-detection from `cwd`. [code_review_graph/main.py:73-86]()

**`postprocess`**
Controls the depth of analysis in `_run_postprocess`:
*   `"none"`: Skips all post-processing except requested embedding refreshes. [code_review_graph/tools/build.py:74-82]()
*   `"minimal"`: Runs signatures and FTS indexing only. [code_review_graph/tools/build.py:145-154]()
*   `"full"`: Adds flow detection, community clustering, and summary table population. [code_review_graph/tools/build.py:156-205]()

Sources: [code_review_graph/main.py:100-148](), [code_review_graph/tools/build.py:50-210]()

---

## Build Process and Data Flow

The `build_or_update_graph_tool` coordinates the parsing and enrichment process, offloading the blocking work to a background thread via `asyncio.to_thread`. [code_review_graph/main.py:148](), [tests/test_main.py:150-181]()

**System Architecture: Parsing to Storage**

```mermaid
graph LR
    subgraph "Input Layer"
        FS["File System"]
        Git["Git Diff (base)"]
    end

    subgraph "Processing Layer (postprocessing.py)"
        Parser["CodeParser.parse_file()"]
        Store["GraphStore.upsert_node()"]
        Signatures["_compute_signatures()"]
        FTS["_rebuild_fts_index()"]
        Flows["_trace_flows()"]
        Comms["_detect_communities()"]
        Embed["_refresh_embeddings()"]
    end

    subgraph "Storage Layer (graph.py)"
        DB[("SQLite (graph.db)")]
        Nodes["nodes table"]
        Edges["edges table"]
        Meta["metadata table"]
    end

    FS --> Parser
    Git --> Parser
    Parser --> Store
    Store --> Nodes
    Store --> Edges
    Nodes --> Signatures
    Signatures --> Nodes
    Nodes --> FTS
    Edges --> Flows
    Nodes --> Comms
    Nodes --> Embed
    Meta --> DB
```

### Enrichment Steps

After the primary parsing phase, `_run_postprocess` (and the shared `run_post_processing` pipeline) performs several post-build steps:

1.  **Bare Endpoint Resolution**: Qualifies bare `CALLS` or `TESTED_BY` endpoints using `resolve_bare_call_targets` before derived graph steps run. [code_review_graph/postprocessing.py:73-91]()
2.  **Signature Computation**: Computes human-readable signatures (e.g., `def handle(request) -> Response`) for Functions, Classes, and Tests. [code_review_graph/postprocessing.py:93-123]()
3.  **FTS Indexing**: Rebuilds the SQLite FTS5 index for fast keyword searching using `rebuild_fts_index`. [code_review_graph/postprocessing.py:125-139]()
4.  **Flow Detection**: Traces execution flows through the call graph. Supports `incremental_trace_flows` for faster updates when `full_rebuild` is False. [code_review_graph/tools/build.py:161-178]()
5.  **Community Detection**: Clusters related nodes using the Leiden algorithm. Supports `incremental_detect_communities`. [code_review_graph/tools/build.py:180-202]()
6.  **Embedding Refresh**: Optionally updates vector embeddings if `embedding_provider` and `embedding_model` are supplied. [code_review_graph/postprocessing.py:175-204]()

Sources: [code_review_graph/postprocessing.py:31-67](), [code_review_graph/tools/build.py:50-210]()

---

## Related Tools: run_postprocess_tool

In addition to the main build tool, the `run_postprocess_tool` allows independent execution of enrichment steps. This is useful for refreshing flows or communities without re-parsing files. [code_review_graph/main.py:151-188]()

**Parameters for run_postprocess_tool:**
*   `flows` (bool): Run flow detection. Default: `True`.
*   `communities` (bool): Run community detection. Default: `True`.
*   `fts` (bool): Rebuild FTS index. Default: `True`.
*   `repo_root` (str): Repository root path.
*   `embedding_provider` / `embedding_model`: Optional embedding refresh.

Sources: [code_review_graph/main.py:151-188]()

---

## Response Schema

The tool returns a dictionary summarizing the operation results, wrapped with provenance metadata via `with_provenance`. [code_review_graph/main.py:141-146]()

| Field | Type | Description |
|-------|------|-------------|
| `status` | `str` | `"ok"` on success. |
| `build_type` | `str` | `"full"` or `"incremental"`. |
| `postprocess_level`| `str` | Level of enrichment performed. |
| `total_nodes` | `int` | Count of nodes in the graph. |
| `total_edges` | `int` | Count of edges in the graph. |
| `fts_indexed` | `int` | Number of nodes added to the FTS index. |
| `flows_detected` | `int` | Number of execution flows identified. |
| `communities_detected` | `int` | Number of code communities clustered. |
| `signatures_updated` | `bool` | Whether node signatures were computed. |
| `warnings` | `list[str]` | List of non-fatal enrichment errors. |

Sources: [code_review_graph/tools/build.py:50-210](), [code_review_graph/main.py:141-146]()

---

## Error Handling

The tool distinguishes between fatal errors and enrichment warnings:

*   **Fatal Errors**: If the repository root is invalid or the primary build (`full_build` or `incremental_update`) fails, the tool raises an exception.
*   **Enrichment Warnings**: Failures in signature computation, FTS indexing, flow detection, or community detection are caught and returned in the `warnings` field. [code_review_graph/postprocessing.py:39-48](), [code_review_graph/tools/build.py:122-124](), [code_review_graph/tools/build.py:137-139](), [code_review_graph/tools/build.py:172-174]()

Sources: [code_review_graph/postprocessing.py:31-67](), [code_review_graph/tools/build.py:50-210]()

---

# Page: Query Tools

# Query Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code_review_graph/http_origin_guard.py](code_review_graph/http_origin_guard.py)
- [code_review_graph/main.py](code_review_graph/main.py)
- [code_review_graph/tools/query.py](code_review_graph/tools/query.py)
- [tests/test_agent_transparency.py](tests/test_agent_transparency.py)
- [tests/test_http_origin_guard.py](tests/test_http_origin_guard.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_tools.py](tests/test_tools.py)

</details>



This page documents the `query_graph_tool`, which provides predefined query patterns for traversing and analyzing the code knowledge graph. These patterns enable efficient lookup of relationships such as function callers, class inheritance hierarchies, import dependencies, and test coverage.

For graph building operations, see **5.1 Graph Management Tools**. For blast-radius analysis, see **5.3 Impact Analysis Tools**. For extracting review context, see **5.4 Review Context Tools**.

**Sources:** [code_review_graph/tools/query.py:26-43](), [code_review_graph/tools/query.py:215-228]()

---

## Overview

The `query_graph_tool` is a core MCP tool exposed by the `code-review-graph` server. It provides type-safe, predefined queries that traverse the graph to answer common structural questions about the codebase. Unlike free-form graph traversal, these patterns are optimized for the most frequent code review and navigation scenarios.

To avoid noise in large codebases, the tool includes a specialized filter for `callers_of` that skips common built-in function names (e.g., `map`, `filter`, `then`) unless a qualified name is provided.

**Tool Function:** `query_graph` at [code_review_graph/tools/query.py:215-455]()  
**Pattern Definitions:** `_QUERY_PATTERNS` at [code_review_graph/tools/query.py:26-43]()  
**Builtin Filter:** `_BUILTIN_CALL_NAMES` at [code_review_graph/tools/_common.py:137-173]()

**Sources:** [code_review_graph/tools/query.py:215-455](), [code_review_graph/tools/query.py:270-280]()

---

## Supported Query Patterns

The tool supports several query patterns (with 8 primary ones frequently used by LLM agents), each designed to answer a specific structural question:

| Pattern | Description | Use Case |
|---------|-------------|----------|
| `callers_of` | Find all functions that call a given function | Impact analysis when refactoring function signatures |
| `callees_of` | Find all functions called by a given function | Understanding dependencies and call chains |
| `imports_of` | Find all imports of a given file or module | Analyzing module dependencies |
| `importers_of` | Find all files that import a given file or module | Finding usage sites when modifying exports |
| `children_of` | Find all nodes contained in a file or class | Exploring file/class structure |
| `tests_for` | Find all tests for a given function or class | Assessing test coverage |
| `inheritors_of` | Find all classes that inherit from a given class | Understanding class hierarchies |
| `file_summary` | Get a summary of all nodes in a file | Quick file overview |

**Sources:** [code_review_graph/tools/query.py:26-43]()

---

## Parameters

### Input Parameters

The tool is registered as an MCP tool with the following signature:

```python
def query_graph(
    pattern: str,
    target: str,
    repo_root: str | None = None,
    detail_level: str = "standard",
    max_results: int = 50,
) -> dict[str, Any]:
```

The `target` parameter is flexible and accepts four formats:
1. **Qualified name**: e.g., `src/auth.py::login` or `src/auth.py::AuthService.login` [code_review_graph/tools/query.py:288-295]()
2. **Simple name**: e.g., `login` (resolved via search) [code_review_graph/tools/query.py:328-335]()
3. **File path**: e.g., `src/auth.py` (for file-level queries) [code_review_graph/tools/query.py:308-320]()
4. **Java FQN**: Specialized logic handles `com.package.Class.method` patterns for Java projects. [code_review_graph/tools/query.py:49-84]()

**Sources:** [code_review_graph/tools/query.py:215-228](), [code_review_graph/tools/query.py:49-84]()

---

## Target Resolution Process

The tool uses a multi-stage resolution strategy to find the target node within the `GraphStore`.

### Target Resolution Flow

```mermaid
flowchart TD
    Start["Input: target string"] --> JavaCheck["Check Java FQN Pattern<br/>_looks_like_java_method_fqn"]
    JavaCheck -->|Match| JavaResolve["Resolve via Java evidence<br/>_java_fqn_candidates"]
    JavaCheck -->|No Match| TryExact["Stage 1: Try exact match<br/>GraphStore.get_node(target)"]
    
    JavaResolve --> UseNode["Use found node(s)"]
    TryExact --> ExactFound{Found?}
    ExactFound -->|Yes| UseNode
    ExactFound -->|No| TryAbsolute["Stage 2: Try as file path<br/>abs_target = root / target<br/>GraphStore.get_node(abs_target)"]
    
    TryAbsolute --> AbsFound{Found?}
    AbsFound -->|Yes| UseNode
    AbsFound -->|No| Search["Stage 3: Search by name<br/>GraphStore.search_nodes(target)"]
    
    Search --> SearchResults{Results?}
    SearchResults -->|1 match| UseNode
    SearchResults -->|Multiple| Ambiguous["Return ambiguous error<br/>with ranked candidates"]
    SearchResults -->|None| NotFound["Return not_found error"]
    
    UseNode --> Execute["Execute pattern query"]
```

**Sources:** [code_review_graph/tools/query.py:288-343](), [code_review_graph/tools/query.py:61-84]()

### Ambiguous Target Handling

When multiple candidates match a simple name, the tool returns an `ambiguous` status. Candidates are ranked based on how closely their qualified name matches the target string (e.g., exact match vs. substring).

**Sources:** [code_review_graph/tools/query.py:87-105](), [code_review_graph/tools/query.py:330-340]()

---

## Query Pattern Implementation

Each pattern executes a specific graph traversal using the `GraphStore` and filters results based on edge types.

### Pattern Execution Logic

```mermaid
graph TB
    subgraph "callers_of Pattern"
        CallersInput["Target: function qualified_name"]
        CallersQuery["Query: GraphStore.get_edges_by_target(qn)<br/>Filter: kind == 'CALLS'"]
        CallersFilter["Filter: _BUILTIN_CALL_NAMES<br/>(if target is not qualified)"]
        CallersResult["Return: source nodes of CALLS edges"]
        CallersInput --> CallersQuery --> CallersFilter --> CallersResult
    end
    
    subgraph "callees_of Pattern"
        CalleesInput["Target: function qualified_name"]
        CalleesQuery["Query: GraphStore.get_edges_by_source(qn)<br/>Filter: kind == 'CALLS'"]
        CalleesResult["Return: target nodes of CALLS edges"]
        CalleesInput --> CalleesQuery --> CalleesResult
    end
    
    subgraph "tests_for Pattern"
        TestsInput["Target: function or class name"]
        TestsQuery1["Query 1: GraphStore.get_edges_by_target(qn)<br/>Filter: kind == 'TESTED_BY'"]
        TestsQuery2["Query 2: Search for 'test_' prefix"]
        TestsResult["Return: test nodes (deduplicated)"]
        TestsInput --> TestsQuery1 --> TestsResult
        TestsInput --> TestsQuery2 --> TestsResult
    end
```

**Sources:** [code_review_graph/tools/query.py:378-438](), [code_review_graph/tools/_common.py:137-173]()

### Pattern-Specific Implementation Details

#### callers_of
Finds functions that call the target function by querying incoming `CALLS` edges. It intentionally filters out common JavaScript/TypeScript built-ins (e.g., `map`, `filter`, `then`) to reduce noise when searching by simple names.
**Sources:** [code_review_graph/tools/query.py:378-385](), [code_review_graph/tools/_common.py:137-173]()

#### callees_of
Finds functions called by the target function by querying outgoing `CALLS` edges from the source node.
**Sources:** [code_review_graph/tools/query.py:387-394]()

#### imports_of / importers_of
Navigates `IMPORTS_FROM` edges. `imports_of` looks at outgoing edges (what does this file depend on?), while `importers_of` looks at incoming edges (who depends on this file?).
**Sources:** [code_review_graph/tools/query.py:396-406]()

#### tests_for
Combines explicit `TESTED_BY` edges with naming convention searches. It checks for nodes that explicitly reference the target via a test edge and also searches for nodes with names like `test_[target]`.
**Sources:** [code_review_graph/tools/query.py:417-430]()

#### file_summary
Returns all nodes defined within a specific file by resolving the file path and querying the store for all associated nodes via `store.get_nodes_by_file`.
**Sources:** [code_review_graph/tools/query.py:440-444]()

---

## Response Schema

All query patterns return a consistent response structure.

### Success Response
The response includes the pattern name, target, a human-readable summary, and lists of `results` (nodes) and `edges`.

```json
{
  "status": "ok",
  "pattern": "callers_of",
  "target": "auth.py::login",
  "summary": "Found 1 result(s) for callers_of('auth.py::login')",
  "results": [...],
  "edges": [...],
  "result_count": 1,
  "results_omitted": 0
}
```

**Sources:** [code_review_graph/tools/query.py:448-455](), [tests/test_agent_transparency.py:187-192]()

---

## Integration with GraphStore

The query tool delegates all database operations to the `GraphStore` class, which manages the SQLite connection and schema.

### GraphStore Query Methods Used

```mermaid
graph LR
    QueryTool["query_graph"] --> GetNode["GraphStore.get_node(qualified_name)"]
    QueryTool --> SearchNodes["GraphStore.search_nodes(name)"]
    QueryTool --> GetEdgesBySource["GraphStore.get_edges_by_source(qn)"]
    QueryTool --> GetEdgesByTarget["GraphStore.get_edges_by_target(qn)"]
    QueryTool --> GetNodesByFile["GraphStore.get_nodes_by_file(file_path)"]
    
    GetNode --> SQLite[("SQLite Database<br/>graph.db")]
    SearchNodes --> SQLite
    GetEdgesBySource --> SQLite
    GetEdgesByTarget --> SQLite
    GetNodesByFile --> SQLite
```

**Sources:** [code_review_graph/tools/query.py:288-444](), [code_review_graph/graph.py:69-78]()

---

## Limitations and Considerations

### Static Analysis Constraints
- **Dynamic Resolution**: Patterns like `callers_of` and `callees_of` only capture statically analyzable calls. Dynamic calls via reflection or runtime strings are not tracked.
- **Builtin Filtering**: Bare names matching common built-ins are ignored in `callers_of` to prevent returning hundreds of irrelevant results (e.g., filtering `map`, `filter`, `log`).

**Sources:** [code_review_graph/tools/query.py:270-280](), [code_review_graph/tools/_common.py:137-173]()

### Performance and Freshness
- **Stale Data**: Results reflect the state of the graph at the last build. Users should run `build_or_update_graph_tool` after major code changes.
- **Result Capping**: The `max_results` parameter defaults to 50 to prevent LLM context overflow. If more results exist, the `results_omitted` field will be greater than zero.

**Sources:** [code_review_graph/tools/query.py:221](), [tests/test_agent_transparency.py:187-192]()

---

# Page: Impact Analysis Tools

# Impact Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code_review_graph/graph.py](code_review_graph/graph.py)
- [code_review_graph/tools/query.py](code_review_graph/tools/query.py)
- [tests/test_agent_transparency.py](tests/test_agent_transparency.py)
- [tests/test_graph.py](tests/test_graph.py)
- [tests/test_tools.py](tests/test_tools.py)

</details>



This page documents the `get_impact_radius_tool`, the primary MCP tool for computing blast radius and impact analysis. This tool performs graph traversal to identify all code entities affected by changes within a configurable depth. For tools that build the graph, see [5.1 Graph Management Tools](). For tools that generate review context from impact analysis, see [5.4 Review Context Tools]().

## Overview

The `get_impact_radius_tool` analyzes the blast radius of changed files by traversing dependency edges in the graph to find all impacted nodes. This is the core mechanism that enables token-efficient code reviews by identifying precisely which code entities need to be examined, rather than reading entire files or the entire codebase.

The tool operates in three primary phases:
1.  **Change Detection**: Identifies modified files using `git diff` or explicit input [code_review_graph/tools/query.py:135-138]().
2.  **Path Resolution**: Maps user-facing relative paths to the absolute file paths stored in the graph database [code_review_graph/tools/query.py:153-153]().
3.  **Graph Traversal**: Executes a traversal in the `GraphStore` to find nodes within `max_depth` hops [code_review_graph/tools/query.py:154-156]().

**Sources:** [code_review_graph/tools/query.py:107-156](), [code_review_graph/graph.py:380-450]()

## Tool Definition and Parameters

### MCP Tool Signature

The tool is exposed via the FastMCP server implementation. It is registered as a tool using the `@mcp.tool()` decorator in the server entry point [code_review_graph/main.py:214]().

```python
def get_impact_radius(
    changed_files: list[str] | None = None,
    max_depth: int = 2,
    max_results: int = 500,
    repo_root: str | None = None,
    base: str = "HEAD~1",
    detail_level: str = "standard",
) -> dict[str, Any]:
```

**Sources:** [code_review_graph/tools/query.py:107-114]()

### Parameters

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `changed_files` | `list[str] \| None` | `None` | List of file paths relative to repo root. Auto-detected from `git diff` if omitted. |
| `max_depth` | `int` | `2` | Number of hops to traverse in dependency graph. |
| `max_results` | `int` | `500` | Maximum number of impacted nodes to return to prevent response bloat. |
| `repo_root` | `str \| None` | `None` | Repository root path. Auto-detected if omitted. |
| `base` | `str` | `"HEAD~1"` | Git reference for auto-detecting changes (e.g., `"origin/main"`). |
| `detail_level` | `str` | `"standard"` | `"standard"` for full output, `"minimal"` for summary only. |

**Sources:** [code_review_graph/tools/query.py:117-124](), [code_review_graph/constants.py:42-43]()

### Parameter Behavior

-   **Auto-detection**: If `changed_files` is `None`, the tool utilizes `get_changed_files` to detect modified files since the `base` ref [code_review_graph/tools/query.py:136-137](). If no changes are found in the history, it falls back to `get_staged_and_unstaged` [code_review_graph/tools/query.py:138]().
-   **Token Optimization**: The tool calculates potential token savings by comparing the size of the impact radius against the original size of the changed files via `estimate_file_tokens` [code_review_graph/tools/query.py:152]().
-   **Validation**: `max_results` must be an integer $\ge 1$ [code_review_graph/tools/query.py:130-131]().

**Sources:** [code_review_graph/tools/query.py:130-138](), [code_review_graph/tools/query.py:152]()

## Traversal Algorithm

### Algorithm Overview

The impact radius calculation is implemented in `GraphStore.get_impact_radius()`. It supports two engines: a bounded SQLite-based relaxation (`"sql"`) or a NetworkX-based in-memory traversal (`"networkx"`) [code_review_graph/constants.py:48]().

Title: Impact Radius Calculation Workflow
```mermaid
graph TB
    subgraph "Phase 1: Input Resolution"
        A["changed_files"] --> B["get_changed_files()"]
        B --> C["_resolve_graph_file_paths()"]
        C --> D["Seed Files"]
    end
    
    subgraph "Phase 2: Graph Expansion"
        D --> E["Identify Nodes in Files"]
        E --> F["BFS/SQL Traversal"]
        F --> G["Traverse CALLS/IMPORTS/INHERITS"]
        G --> H["Depth Limit Check"]
    end
    
    subgraph "Phase 3: Scoring & Assembly"
        H --> I["Calculate Impact Scores"]
        I --> J["node_to_dict()"]
        J --> K["Final Response Dict"]
    end
```

**Sources:** [code_review_graph/tools/query.py:133-156](), [code_review_graph/graph.py:380-450](), [code_review_graph/constants.py:48]()

### Implementation Details

**Seed Collection**:
The algorithm identifies "seed" nodes by finding all nodes associated with the `changed_files` in the SQLite `nodes` table [code_review_graph/graph.py:395-400]().

**Bidirectional Traversal**:
The engine traverses edges in both directions to capture the complete blast radius. This includes `CALLS`, `IMPORTS_FROM`, `INHERITS`, and `REFERENCES` edges [code_review_graph/constants.py:56-66]().

Title: Bidirectional Code Entity Mapping
```mermaid
graph LR
    subgraph "Example: auth.py changed"
        N1["auth.py::AuthService.login"] -- "CALLS" --> N2["db.py::query"]
        N3["main.py::handle_request"] -- "CALLS" --> N1
    end
```

**Scoring**:
Impact scores are calculated based on edge weights and depth decay. Each hop multiplies the score by `IMPACT_DEPTH_DECAY` (default 0.6) [code_review_graph/constants.py:68-70](). The score is clamped at `IMPACT_SCORE_FLOOR` [code_review_graph/constants.py:72]().

**Sources:** [code_review_graph/graph.py:380-450](), [code_review_graph/constants.py:56-72](), [code_review_graph/tools/query.py:163-165]()

## Response Schema

### Response Structure

The tool returns a dictionary containing metadata about the changed and impacted regions of the graph [code_review_graph/tools/query.py:179-189]().

```json
{
  "status": "ok",
  "summary": "Blast radius for 2 changed file(s)...",
  "changed_nodes": [...],
  "impacted_nodes": [...],
  "impacted_files": [...],
  "edges": [...],
  "truncated": false,
  "total_impacted": 12,
  "context_savings": {
    "original_tokens": 5000,
    "optimized_tokens": 450,
    "reduction_factor": 11.1
  }
}
```

**Sources:** [code_review_graph/tools/query.py:159-189]()

### Field Definitions

| Field | Type | Description |
| :--- | :--- | :--- |
| `changed_nodes` | `list[dict]` | Nodes directly residing in the modified files [code_review_graph/tools/query.py:159](). |
| `impacted_nodes` | `list[dict]` | Nodes discovered via traversal, including an `impact_score` [code_review_graph/tools/query.py:163-165](). |
| `impacted_files` | `list[str]` | Unique file paths containing impacted nodes [code_review_graph/tools/query.py:127](). |
| `edges` | `list[dict]` | Edges connecting the identified nodes [code_review_graph/tools/query.py:167](). |
| `truncated` | `bool` | True if the results exceeded `max_results` [code_review_graph/tools/query.py:168](). |
| `context_savings`| `dict` | Token reduction statistics calculated by `attach_context_savings` [code_review_graph/tools/query.py:188](). |

**Sources:** [code_review_graph/tools/query.py:159-189](), [code_review_graph/graph.py:560-584]()

## Performance & Caching

### BFS Engines
-   **SQL Engine**: Uses recursive Common Table Expressions (CTEs) in SQLite for fast, bounded traversal directly in the database [code_review_graph/constants.py:48]().
-   **NetworkX Engine**: Builds an in-memory `DiGraph` for complex traversals. The graph is lazily built and cached in `GraphStore._nxg_cache` [code_review_graph/graph.py:208]().

### Cache Invalidation
The in-memory graph cache is invalidated whenever the underlying data changes via `_invalidate_cache()`, which is called during node or edge upserts [code_review_graph/graph.py:221-224]().

**Sources:** [code_review_graph/graph.py:208-224](), [code_review_graph/constants.py:48]()

## Usage Examples

### Pattern 1: Automatic Change Detection
When called without `changed_files`, the tool identifies changes from the Git history.
```python
# MCP call
get_impact_radius(max_depth=2, base="HEAD~1")
```

### Pattern 2: Manual Impact Analysis
Analyze the impact of specific files before committing changes.
```python
# MCP call
get_impact_radius(
    changed_files=["src/auth/service.py"],
    max_depth=3,
    detail_level="minimal"
)
```

**Sources:** [code_review_graph/tools/query.py:107-129]()

---

# Page: Review Context Tools

# Review Context Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code_review_graph/changes.py](code_review_graph/changes.py)
- [code_review_graph/http_origin_guard.py](code_review_graph/http_origin_guard.py)
- [code_review_graph/main.py](code_review_graph/main.py)
- [code_review_graph/tools/_common.py](code_review_graph/tools/_common.py)
- [code_review_graph/tools/context.py](code_review_graph/tools/context.py)
- [code_review_graph/tools/review.py](code_review_graph/tools/review.py)
- [tests/test_changes.py](tests/test_changes.py)
- [tests/test_http_origin_guard.py](tests/test_http_origin_guard.py)
- [tests/test_main.py](tests/test_main.py)

</details>



This page documents the `get_review_context_tool`, which generates token-optimized review contexts for code reviews by combining impact analysis with source code snippets and automated guidance. This tool is the primary mechanism for achieving the 6.8x-49x token reduction that `code-review-graph` provides.

For impact radius calculation without source code, see **5.3 Impact Analysis Tools**. For general graph queries, see **5.2 Query Tools**.

---

## Purpose and Scope

The `get_review_context_tool` (implemented via `get_review_context` in `code_review_graph/tools/review.py`) constructs a comprehensive yet compact review package containing:
- **Structural graph data** from the impact radius analysis.
- **Source code snippets** extracted from changed files, focused on modified nodes.
- **Automated review guidance** based on graph patterns (test coverage, blast radius).
- **Detail levels** allowing for ultra-compact "minimal" responses or full "standard" context.
- **Token savings metadata** estimating the reduction in context size compared to sending full files.

This tool targets the token budget used by the `review-delta` and `review-pr` workflows. It achieves dramatic token reduction by including only the relevant portions of changed files rather than their full contents.

Sources: [code_review_graph/tools/review.py:26-54](), [code_review_graph/tools/review.py:126-169](), [code_review_graph/context_savings.py:85-102]()

---

## Core Functionality

The tool orchestrates operations in sequence, starting with change detection and ending with a structured context object.

### Review Context Generation Pipeline
Title: "Review Context Generation Pipeline"
```mermaid
flowchart TD
    Input["Input: changed_files list<br/>(or auto-detect via git)"]
    DetectChanges["get_changed_files()<br/>via git diff base"]
    ImpactRadius["store.get_impact_radius()<br/>BFS traversal, max_depth=2"]
    DetailCheck{"Detail Level?"}
    Minimal["Return Risk Summary<br/>+ Key Entities"]
    ExtractSnippets["_extract_relevant_lines()<br/>Merge line ranges around nodes"]
    GenerateGuidance["_generate_review_guidance()<br/>Pattern-based heuristics"]
    Savings["attach_context_savings()<br/>Calculate token reduction"]
    BuildContext["Assemble context dict"]
    Output["Output: context with graph,<br/>snippets, and guidance"]
    
    Input --> DetectChanges
    DetectChanges --> ImpactRadius
    ImpactRadius --> DetailCheck
    DetailCheck -- "minimal" --> Minimal
    DetailCheck -- "standard" --> ExtractSnippets
    ImpactRadius --> GenerateGuidance
    ExtractSnippets --> BuildContext
    GenerateGuidance --> BuildContext
    BuildContext --> Savings
    Savings --> Output
```

**Detailed Implementation Steps:**

1.  **Change Detection**: If `changed_files` is not provided, the tool calls `get_changed_files(root, base)` to detect changes from git, falling back to `get_staged_and_unstaged(root)` for uncommitted changes [code_review_graph/tools/review.py:58-61]().
2.  **Impact Analysis**: Delegates to `store.get_impact_radius(graph_files, max_depth)` to compute the blast radius of the changes [code_review_graph/tools/review.py:72]().
3.  **Detail Level Handling**: If `detail_level="minimal"`, it returns a high-level risk score, impacted file counts, and test gap counts without source snippets [code_review_graph/tools/review.py:74-123]().
4.  **Snippet Extraction**: For "standard" detail, it reads the source and calls `_extract_relevant_lines()` to isolate code around the changed `GraphNode` objects [code_review_graph/tools/review.py:141-165]().
5.  **Guidance Generation**: Analyzes the `impact` result via `_generate_review_guidance()` to identify test gaps and architectural risks [code_review_graph/tools/review.py:168-169]().
6.  **Context Savings Calculation**: Estimates the original file sizes using `estimate_file_tokens` and compares them against the returned context size to calculate `saved_tokens` and `saved_percent` [code_review_graph/context_savings.py:54-82]().

Sources: [code_review_graph/tools/review.py:55-183](), [code_review_graph/context_savings.py:35-51]()

---

## Tool Parameters

### Function Signature
[code_review_graph/tools/review.py:26-34]()
```python
def get_review_context(
    changed_files: list[str] | None = None,
    max_depth: int = 2,
    include_source: bool = True,
    max_lines_per_file: int = 200,
    repo_root: str | None = None,
    base: str = "HEAD~1",
    detail_level: str = "standard",
) -> dict[str, Any]:
```

### Parameter Reference

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `changed_files` | `list[str] \| None` | `None` | Explicit list of relative file paths. Auto-detected from git if omitted. |
| `max_depth` | `int` | `2` | Number of hops for impact analysis. |
| `include_source` | `bool` | `True` | Whether to include line-numbered source snippets. |
| `max_lines_per_file` | `int` | `200` | Threshold to trigger intelligent extraction. |
| `repo_root` | `str \| None` | `None` | Repository root path. Auto-detected if omitted. |
| `base` | `str` | `"HEAD~1"` | Git ref for diffing (e.g., `main`, `HEAD~1`). |
| `detail_level` | `str` | `"standard"` | `"standard"` for full context; `"minimal"` for risk summary only. |

Sources: [code_review_graph/tools/review.py:35-49](), [code_review_graph/tools/review.py:26-34]()

---

## Response Schema

### Structure
The tool returns a dictionary with the following structure for `detail_level="standard"`:

```json
{
  "status": "ok",
  "summary": "Review context for 1 changed file(s):...",
  "context": {
    "changed_files": ["app.py"],
    "impacted_files": ["tests/test_app.py"],
    "graph": {
      "changed_nodes": [ { "qualified_name": "app.py::main", "kind": "Function", ... } ],
      "impacted_nodes": [ { "qualified_name": "tests/test_app.py::test_main", ... } ],
      "edges": [ { "source": "tests/test_app.py::test_main", "target": "app.py::main", "kind": "TESTED_BY" } ]
    },
    "source_snippets": {
      "app.py": "10: def main():\n11:     print('hello')"
    },
    "review_guidance": "- Wide blast radius detected..."
  },
  "context_savings": {
    "estimated": true,
    "saved_tokens": 12159,
    "saved_percent": 94
  }
}
```

### Field Descriptions

| Field | Description |
| :--- | :--- |
| `summary` | A multi-line string summarizing node counts and guidance [code_review_graph/tools/review.py:171-179](). |
| `graph` | Contains `changed_nodes`, `impacted_nodes`, and `edges` connecting them [code_review_graph/tools/review.py:129-138](). |
| `source_snippets` | Map of file paths to extracted line-numbered code strings [code_review_graph/tools/review.py:165](). |
| `review_guidance` | Heuristic insights (e.g., "lack test coverage") [code_review_graph/tools/review.py:169](). |
| `context_savings` | Metadata about token optimization efficiency [code_review_graph/context_savings.py:78-82](). |

Sources: [code_review_graph/tools/review.py:126-185](), [code_review_graph/context_savings.py:85-102]()

---

## Token Optimization Strategy

### 1. Intelligent Line Extraction
When a file exceeds `max_lines_per_file`, `_extract_relevant_lines` reduces token usage by only including lines surrounding the changed nodes.

**Algorithm Logic:**
1.  **Windowing**: For every node, it captures a window: `(node.line_start - 3)` to `(node.line_end + 2)` [code_review_graph/tools/review.py:193-195]().
2.  **Merging**: It sorts and merges overlapping windows to avoid duplicate code blocks [code_review_graph/tools/review.py:204-210]().
3.  **Formatting**: It joins blocks with `...` separators and adds line numbers [code_review_graph/tools/review.py:213-219]().

### 2. Token Estimation
The system uses a conservative approximation of **4 characters per token** to estimate context size without requiring model-specific heavy tokenizers [code_review_graph/context_savings.py:13-17]().

### 3. Guidance Heuristics
Instead of requiring the LLM to calculate risks, the tool pre-calculates them using graph metadata, saving reasoning tokens.

| Pattern | Logic | Guidance Output |
| :--- | :--- | :--- |
| **Test Coverage** | Checks if `Function` nodes lack `TESTED_BY` edges [code_review_graph/tools/review.py:229-238](). | `"- X changed function(s) lack test coverage"` |
| **Blast Radius** | Checks if `impacted_nodes > 20` [code_review_graph/tools/review.py:246-251](). | `"- Wide blast radius: X nodes impacted"` |
| **Inheritance** | Checks for `INHERITS` or `IMPLEMENTS` edges [code_review_graph/tools/review.py:254-259](). | `"- X inheritance relationship(s) affected"` |

Sources: [code_review_graph/tools/review.py:186-270](), [code_review_graph/context_savings.py:13-32]()

---

## Code Entity Mapping

The following diagram illustrates how the `get_review_context` tool bridges the gap between the file system (Source Space) and the knowledge graph (Entity Space).

### Entity-to-Source Mapping
Title: "Mapping Code Entities to Source Snippets"
```mermaid
graph LR
    subgraph "Source Space (File System)"
        F1["auth.py"]
        F2["test_auth.py"]
    end

    subgraph "Entity Space (GraphStore)"
        N1["GraphNode: auth.py::AuthService.login<br/>(line 10-20)"]
        N2["GraphNode: test_auth.py::test_login<br/>(line 1-10)"]
        E1["Edge: TESTED_BY"]
    end

    F1 -- "contains" --> N1
    F2 -- "contains" --> N2
    N2 -- "E1" --> N1

    subgraph "Review Context Tool Logic"
        Tool["get_review_context_tool"]
        Extract["_extract_relevant_lines()"]
    end

    N1 -- "provides coordinates" --> Extract
    F1 -- "provides text" --> Extract
    Extract -- "produces" --> Snippet["Source Snippet (lines 7-22)"]
```

Sources: [code_review_graph/tools/review.py:186-219](), [code_review_graph/graph.py:18]()

---

## Implementation Details: Risk Scoring

While `get_review_context` provides guidance, it utilizes logic similar to `analyze_changes` found in the changes analysis module. This scoring considers:
- **Flow participation**: Membership in critical execution flows [code_review_graph/tools/context.py:104-114]().
- **Community crossing**: Membership in top communities [code_review_graph/tools/context.py:132-138]().
- **Test coverage**: Existence of `TESTED_BY` edges [code_review_graph/tools/review.py:92-95]().

### Risk Scoring Data Flow
Title: "Risk Analysis Data Sources"
```mermaid
flowchart LR
    Node["GraphNode (e.g. AuthService.login)"] --> Flow["get_affected_flows()"]
    Node --> Community["get_community()"]
    Node --> Edges["query_graph(pattern='tests_for')"]
    
    Flow -- "Criticality Score" --> Score["Risk Score (0.0 - 1.0)"]
    Community -- "Cohesion/Coupling" --> Score
    Edges -- "Test Gap Count" --> Score
```

Sources: [code_review_graph/tools/context.py:102-125](), [code_review_graph/tools/review.py:87-99]()

---

## Usage Examples

### Incremental Review (review-delta)
When called without `changed_files`, the tool identifies local changes:
```python
# Tool call by MCP
get_review_context(base="HEAD~1", detail_level="minimal")
```
This triggers `get_changed_files` to find modified files and `store.get_impact_radius` to identify the specific `GraphNode` entities affected [code_review_graph/tools/review.py:58-72]().

### Full PR Review (review-pr)
For a broader review against a main branch:
```python
get_review_context(base="origin/main", max_depth=3, include_source=True)
```
This expands the BFS traversal to `max_depth=3`, capturing a larger set of `impacted_nodes` across the repository and providing full source snippets [code_review_graph/tools/review.py:26-34]().

Sources: [code_review_graph/tools/review.py:26-49](), [code_review_graph/tools/review.py:58-72]()

---

# Page: Semantic Search Tools

# Semantic Search Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code_review_graph/embeddings.py](code_review_graph/embeddings.py)
- [code_review_graph/tools/docs.py](code_review_graph/tools/docs.py)
- [code_review_graph/tools/query.py](code_review_graph/tools/query.py)
- [docs/LEGAL.md](docs/LEGAL.md)
- [tests/test_agent_transparency.py](tests/test_agent_transparency.py)
- [tests/test_embeddings.py](tests/test_embeddings.py)
- [tests/test_tools.py](tests/test_tools.py)

</details>



## Purpose and Scope

This page documents the two MCP tools that enable semantic and keyword-based search within the knowledge graph: `semantic_search_nodes_tool` and `embed_graph_tool`. These tools allow searching for code entities by natural language queries or semantic similarity using vector embeddings. The system supports multiple embedding providers, including local models and cloud APIs (Google Gemini, MiniMax, OpenAI-compatible, and Voyage AI).

For information about other query capabilities, see [Query Tools (5.2)](). For graph building operations, see [Graph Management Tools (5.1)]().

**Sources:** [code_review_graph/embeddings.py:1-10](), [code_review_graph/search.py:1-6](), [code_review_graph/tools/docs.py:20-55]()

---

## Overview

The semantic search system provides a hybrid approach to code discovery:

1.  **Semantic Search (Vector-Based)**: By default, uses the `all-MiniLM-L6-v2` sentence transformer model to compute 384-dimensional embeddings for each graph node [code_review_graph/embeddings.py:68-68](), [code_review_graph/embeddings.py:171-175](). It also supports high-dimensional cloud embeddings (up to 1536-dim) via providers like MiniMax or OpenAI [code_review_graph/embeddings.py:228-232](), [code_review_graph/embeddings.py:284-288]().
2.  **Full-Text Search (FTS5)**: Uses SQLite's FTS5 engine with a `porter unicode61` tokenizer to provide BM25-ranked keyword matching across names, qualified names, file paths, and signatures [code_review_graph/search.py:48-54]().
3.  **Hybrid Ranking**: Results from vector search and FTS5 are merged using **Reciprocal Rank Fusion (RRF)** to ensure high relevance across both semantic and exact-match queries [code_review_graph/search.py:150-173]().
4.  **Keyword Fallback**: If the FTS5 index is unavailable or the embedding provider is not configured, the system falls back to standard SQL `LIKE` matching or FTS-only search to ensure search availability [code_review_graph/search.py:214-231](), [tests/test_tools.py:155-174]().

**Sources:** [code_review_graph/embeddings.py:1-288](), [code_review_graph/search.py:48-231](), [tests/test_tools.py:155-174]()

---

## Installation Requirements

Semantic search functionality depends on the chosen provider and optional dependency groups:

### Local Embeddings (Default)
Requires the `embeddings` dependency group:
```bash
pip install code-review-graph[embeddings]
```
This installs `sentence-transformers`, which is lazy-loaded upon the first embedding or search request [code_review_graph/embeddings.py:118-160](). To prevent deadlocks on Windows, the system includes a `prewarm_local_embeddings` hook that loads the model on the main thread before the MCP server starts [code_review_graph/embeddings.py:86-111]().

### Cloud Embeddings
- **Google Gemini**: Requires `google-genai` and a `CRG_GOOGLE_API_KEY` [code_review_graph/embeddings.py:182-186]().
- **MiniMax**: Requires `MINIMAX_API_KEY` environment variable. Uses the `embo-01` model [code_review_graph/embeddings.py:228-232]().
- **OpenAI-Compatible**: Requires `CRG_OPENAI_API_KEY`. Works with any endpoint speaking the OpenAI `/v1/embeddings` protocol (Azure, Ollama, vLLM, etc.) [code_review_graph/embeddings.py:284-301]().
- **Voyage AI**: Requires `VOYAGE_API_KEY` and supports models like `voyage-code-3` [code_review_graph/embeddings.py:343-349]().

**Sources:** [code_review_graph/embeddings.py:86-111](), [code_review_graph/embeddings.py:118-160](), [code_review_graph/embeddings.py:182-186](), [code_review_graph/embeddings.py:228-232](), [code_review_graph/embeddings.py:284-301](), [code_review_graph/embeddings.py:343-349]()

---

## Architecture

### Semantic Search Data Flow

The following diagram bridges the **Natural Language Space** (User Queries) to the **Code Entity Space** (Nodes in the Graph).

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserQuery["'Find user authentication logic'"]
        SearchTool["semantic_search_nodes_tool"]
    end
    
    subgraph "Search Engine - search.py"
        RRF["rrf_merge()<br/>Reciprocal Rank Fusion"]
        FTS["_fts_search()<br/>BM25 Ranking"]
        VecSearch["_embedding_search()<br/>Cosine Similarity"]
        Boost["detect_query_kind_boost()<br/>Heuristic Multipliers"]
    end

    subgraph "Code Entity Space - GraphStore"
        Node1["Function: login<br/>/repo/auth.py"]
        Node2["Class: Database<br/>/repo/db.py"]
        Node3["File: /repo/api.py"]
    end

    subgraph "Vector Space - EmbeddingStore"
        Vec1["[0.12, -0.05, ... 384-dim]"]
        Vec2["[0.88, 0.21, ... 384-dim]"]
    end

    UserQuery --> SearchTool
    SearchTool --> FTS
    SearchTool --> VecSearch
    
    FTS -.->|Matches names| Node1
    VecSearch -.->|Matches semantics| Vec1
    
    FTS --> RRF
    VecSearch --> RRF
    RRF --> Boost
    Boost --> FinalResults["Ranked Code Entities"]
```

**Sources:** [code_review_graph/search.py:150-173](), [code_review_graph/search.py:181-211](), [code_review_graph/search.py:241-273]()

---

## Tool 1: semantic_search_nodes_tool

This tool performs a hybrid search across the codebase using the `hybrid_search` engine [code_review_graph/search.py:241-247](). It is a key interface for LLMs to locate relevant code by intent rather than just exact symbol names.

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `query` | `str` | (req) | Search string (e.g., "how are users created?") |
| `kind` | `str \| None` | `None` | Filter by `File`, `Class`, `Function`, `Type`, or `Test` |
| `limit` | `int` | `20` | Max results to return |
| `repo_root` | `str \| None` | `None` | Repository root path |

### Search Logic & Heuristics
The engine applies query-aware boosting to prioritize certain node types based on query syntax [code_review_graph/search.py:101-142]():
- **PascalCase** (e.g., `AuthService`): Boosts `Class` and `Type` nodes by **1.5x** [code_review_graph/search.py:125-127]().
- **snake_case** (e.g., `process_login`): Boosts `Function` nodes by **1.5x** [code_review_graph/search.py:130-131]().
- **Dotted Paths** (e.g., `auth.login`): Boosts qualified name matches by **2.0x** [code_review_graph/search.py:134-135]().
- **Identifiers**: Extracting tokens like `AuthService.login` boosts nodes whose qualified name contains those specific identifiers [code_review_graph/search.py:138-142]().

**Sources:** [code_review_graph/search.py:101-142](), [code_review_graph/search.py:241-293](), [tests/test_tools.py:92-102]()

---

## Tool 2: embed_graph_tool

This tool populates the vector database by computing embeddings for nodes in the graph [code_review_graph/tools/docs.py:20-55]().

### Text Representation Logic
The system transforms structured `GraphNode` attributes into natural language descriptions for the embedding model [tests/test_embeddings.py:76-112]():

```mermaid
graph LR
    subgraph "GraphNode Attributes"
        Name["name: 'login'"]
        Kind["kind: 'Function'"]
        Params["params: '(user, pwd)'"]
        Ret["return_type: 'bool'"]
        Lang["language: 'python'"]
        File["file_path: 'auth.py'"]
    end

    subgraph "Embedding Input String"
        Output["'python function login in auth.py (user, pwd) returns bool'"]
    end

    Name --> Output
    Kind --> Output
    Params --> Output
    Ret --> Output
    Lang --> Output
    File --> Output
```

### Incremental Updates
The `EmbeddingStore` tracks a `last_hash` for every node to avoid redundant computations [code_review_graph/embeddings.py:441-445](). During embedding execution:
1. It retrieves all nodes from the `GraphStore`.
2. It compares the current `file_hash` with the `last_hash` in the `embeddings` table [code_review_graph/embeddings.py:483-495]().
3. Only new or modified nodes are sent to the embedding provider, significantly reducing API costs and local CPU usage [code_review_graph/embeddings.py:498-510]().

**Sources:** [code_review_graph/embeddings.py:441-445](), [code_review_graph/embeddings.py:483-510](), [code_review_graph/tools/docs.py:84-96](), [tests/test_embeddings.py:76-112]()

---

## Storage Schema

### EmbeddingStore (SQLite)
The embeddings are stored in a dedicated table within the graph database [code_review_graph/embeddings.py:307-322]().

| Column | Type | Description |
|--------|------|-------------|
| `qualified_name` | `TEXT (PK)` | Unique identifier (e.g., `/repo/auth.py::AuthService.login`) |
| `embedding` | `BLOB` | IEEE 754 4-byte float array [code_review_graph/embeddings.py:734-738]() |
| `last_hash` | `TEXT` | File hash at time of embedding [code_review_graph/embeddings.py:441-445]() |
| `model` | `TEXT` | Name of the provider/model used |

**Sources:** [code_review_graph/embeddings.py:307-322](), [code_review_graph/embeddings.py:734-738](), [code_review_graph/embeddings.py:441-445]()

---

## Performance Considerations

### Vector Encoding
Vectors are stored as binary BLOBs using Python's `struct` module for efficiency [code_review_graph/embeddings.py:734-738](). A 384-dimensional vector occupies exactly 1536 bytes (384 * 4).

### Search Latency
- **FTS5**: Extremely fast (<10ms) even on large graphs [code_review_graph/search.py:65-67]().
- **Local Embedding**: Query encoding takes ~50-100ms on CPU using `sentence-transformers` [code_review_graph/embeddings.py:162-165]().
- **Vector Search**: Linear scan with `_cosine_similarity` in Python is used for simplicity [code_review_graph/embeddings.py:751-768]().
- **Concurrency**: Process-wide locks (`_MODEL_INIT_LOCK`) ensure that model initialization does not deadlock during concurrent MCP requests [code_review_graph/embeddings.py:83-83](), [code_review_graph/embeddings.py:130-160]().

**Sources:** [code_review_graph/embeddings.py:83-83](), [code_review_graph/embeddings.py:130-165](), [code_review_graph/embeddings.py:734-738](), [code_review_graph/embeddings.py:751-768](), [code_review_graph/search.py:65-67]()

---

# Page: Utility Tools

# Utility Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code_review_graph/docs/LLM-OPTIMIZED-REFERENCE.md](code_review_graph/docs/LLM-OPTIMIZED-REFERENCE.md)
- [code_review_graph/embeddings.py](code_review_graph/embeddings.py)
- [code_review_graph/tools/docs.py](code_review_graph/tools/docs.py)
- [docs/INDEX.md](docs/INDEX.md)
- [docs/LEGAL.md](docs/LEGAL.md)
- [tests/test_documentation.py](tests/test_documentation.py)
- [tests/test_embeddings.py](tests/test_embeddings.py)

</details>



This page documents auxiliary MCP tools that provide metadata and documentation access: `list_graph_stats_tool` and `get_docs_section_tool`. These tools enable introspection of the knowledge graph state and just-in-time documentation retrieval to minimize token usage.

For tools that build or update the graph, see [5.1 Graph Management Tools](). For tools that query graph structure, see [5.2 Query Tools]().

## Overview

The utility tools serve two distinct purposes:

1.  **`list_graph_stats_tool`**: Returns aggregate statistics about the current graph state (node counts, edge counts, language breakdown, and file count) [code_review_graph/tools/query.py:86-120]().
2.  **`get_docs_section_tool`**: Retrieves specific documentation sections on-demand from `LLM-OPTIMIZED-REFERENCE.md` to avoid loading unnecessary context into the LLM's prompt [code_review_graph/tools/docs.py:108-188]().

Both tools are stateless read operations that do not modify the graph.

**Sources:** [code_review_graph/tools/docs.py:108-115](), [code_review_graph/tools/query.py:86-90]()

## list_graph_stats_tool

### Purpose

The `list_graph_stats` function provides a comprehensive snapshot of the knowledge graph's current state. It returns node and edge counts broken down by kind, languages present in the codebase, and total file count [code_review_graph/tools/query.py:86-120]().

**Sources:** [code_review_graph/tools/query.py:86-120]()

### Parameters

The tool is typically exposed via an MCP server wrapper.

| Parameter | Type | Required | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `repo_root` | `str \| None` | No | Auto-detected | Path to repository root. Auto-detects if omitted via `_get_store` [code_review_graph/tools/_common.py:28-40](). |

**Sources:** [code_review_graph/tools/query.py:86](), [code_review_graph/tools/_common.py:28-40]()

### Response Schema

The tool returns a dictionary containing a summary and detailed counts retrieved from the `GraphStore`.

```json
{
  "status": "ok",
  "summary": "Graph statistics for code-review-graph:\n  Files: 42\n  Total nodes: 856\n  ...",
  "total_nodes": 856,
  "total_edges": 1240,
  "nodes_by_kind": {
    "File": 42,
    "Function": 612,
    "Class": 84,
    "Type": 118
  },
  "edges_by_kind": {
    "CALLS": 750,
    "CONTAINS": 400,
    "IMPORTS_FROM": 90
  },
  "languages": ["python", "typescript"],
  "files_count": 42
}
```

**Sources:** [code_review_graph/tools/query.py:100-120]()

### Implementation Details

Title: "list_graph_stats_tool Execution Flow"
```mermaid
flowchart TD
    Start["list_graph_stats_tool(repo_root)"]
    GetStore["_get_store(repo_root)"]
    FetchStats["GraphStore.get_stats()"]
    FormatSummary["Format summary string"]
    BuildResponse["Construct response dict"]
    Close["GraphStore.close()"]
    Return["Return response"]
    
    Start --> GetStore
    GetStore --> FetchStats
    FetchStats --> FormatSummary
    FormatSummary --> BuildResponse
    BuildResponse --> Close
    Close --> Return
```

**Sources:** [code_review_graph/tools/query.py:86-120](), [code_review_graph/tools/_common.py:28-40]()

#### Key Operations

1.  **Store Resolution**: Resolves the repository root and opens the `GraphStore` connection via `_get_store` [code_review_graph/tools/_common.py:28-40]().
2.  **Statistics Aggregation**: The `GraphStore` queries the underlying SQLite tables to count nodes and edges by kind [code_review_graph/tools/query.py:92-93]().
3.  **Summary Formatting**: Builds a multi-line string representation showing aggregate counts and language breakdown for human/LLM readability [code_review_graph/tools/query.py:101-109]().

**Sources:** [code_review_graph/tools/_common.py:28-40](), [code_review_graph/tools/query.py:86-120]()

## get_docs_section_tool

### Purpose

The `get_docs_section` function implements token-efficient documentation retrieval by returning only the specific section requested. This achieves significant token savings (90%+) compared to loading full documentation into the LLM context. It targets the `LLM-OPTIMIZED-REFERENCE.md` file [code_review_graph/tools/docs.py:108-115]().

**Sources:** [code_review_graph/tools/docs.py:108-115]()

### Parameters

```python
def get_docs_section(
    section_name: str, repo_root: str | None = None
) -> dict[str, Any]:
```

| Parameter | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `section_name` | `str` | Yes | Exact section name identifier in the reference file (e.g., 'usage', 'commands') [code_review_graph/tools/docs.py:117-120](). |
| `repo_root` | `str \| None` | No | Repository root path [code_review_graph/tools/docs.py:121-122](). |

**Sources:** [code_review_graph/tools/docs.py:108-125]()

### Available Sections

The following section names are supported and validated by the tool:

| Section Name | Content Description |
| :--- | :--- |
| `usage` | Quick install and first-run instructions [code_review_graph/tools/docs.py:117]() |
| `review-delta` | Guidance for incremental reviews and token targets [code_review_graph/tools/docs.py:117]() |
| `review-pr` | Workflow for PR reviews and flow analysis [code_review_graph/tools/docs.py:118]() |
| `commands` | List of all MCP tools and CLI commands [code_review_graph/tools/docs.py:118]() |
| `legal` | License and database location [code_review_graph/tools/docs.py:118]() |
| `watch` | Watch mode and auto-update hook details [code_review_graph/tools/docs.py:118]() |
| `embeddings` | Setup for semantic search and vector providers [code_review_graph/tools/docs.py:118]() |
| `languages` | List of supported languages [code_review_graph/tools/docs.py:119]() |
| `troubleshooting` | Common issues like DB locks or missing nodes [code_review_graph/tools/docs.py:119]() |

**Sources:** [code_review_graph/tools/docs.py:117-120](), [code_review_graph/tools/docs.py:179-182]()

### Response Schema

**Success Response:**
```json
{
  "status": "ok",
  "section": "usage",
  "content": "Quick install: pip install code-review-graph\nThen: code-review-graph install && code-review-graph build"
}
```

**Sources:** [code_review_graph/tools/docs.py:173-177]()

### Implementation Details

Title: "get_docs_section_tool Retrieval Logic"
```mermaid
flowchart TD
    Start["get_docs_section(section_name)"]
    FindFile["Locate LLM-OPTIMIZED-REFERENCE.md"]
    SearchRepo["Search in repo_root/docs/"]
    SearchPkg["Search in code_review_graph/docs/"]
    ReadFile["Read file content"]
    RegexMatch["Regex: <section name='...'>...</section>"]
    MatchFound{"Match found?"}
    ReturnContent["Return section content"]
    ReturnError["Return available sections"]

    Start --> FindFile
    FindFile --> SearchRepo
    SearchRepo --> SearchPkg
    SearchPkg --> ReadFile
    ReadFile --> RegexMatch
    RegexMatch --> MatchFound
    MatchFound -->|Yes| ReturnContent
    MatchFound -->|No| ReturnError
```

**Sources:** [code_review_graph/tools/docs.py:128-188]()

#### Section Extraction Logic

The tool uses a regular expression with the `DOTALL` flag to capture multi-line content between XML-style tags:

```python
# [code_review_graph/tools/docs.py:166-171]
match = _re.search(
    rf'<section name="{_re.escape(section_name)}">'
    r"(.*?)</section>",
    content,
    _re.DOTALL | _re.IGNORECASE,
)
```

This ensures that the LLM only receives the precise context requested, adhering to the strategy of minimizing token bloat during agentic workflows.

**Sources:** [code_review_graph/tools/docs.py:166-171]()

### Search Path Strategy

The tool attempts to find the reference file in multiple locations to support both development and installed (uvx/pip) environments:
1.  **Package Directory (Wheel install)**: The `docs/` folder inside the `code_review_graph` package [code_review_graph/tools/docs.py:131-135]().
2.  **Explicit/Auto-detected Root**: The root found by `find_project_root()` or provided via `repo_root` [code_review_graph/tools/docs.py:136-150]().
3.  **Source Tree Fallback**: The `docs/` folder next to the `code_review_graph/` package directory (one level up) [code_review_graph/tools/docs.py:152-156]().

**Sources:** [code_review_graph/tools/docs.py:128-161]()

## Usage Patterns

### Entry Point Context
AI coding agents are instructed to always start with `get_minimal_context_tool` (often documented in the `usage` section) to get a compact summary of the project state before proceeding to specific analysis tools [code_review_graph/docs/LLM-OPTIMIZED-REFERENCE.md:10]().

### Claude Code Integration
Claude Code is instructed to use `get_docs_section` to load only the exact documentation section needed for specific tasks like `review-delta` or `review-pr`, keeping the prompt context focused and reducing cost [code_review_graph/docs/LLM-OPTIMIZED-REFERENCE.md:66-72]().

**Sources:** [code_review_graph/docs/LLM-OPTIMIZED-REFERENCE.md:10](), [code_review_graph/docs/LLM-OPTIMIZED-REFERENCE.md:66-72]()

---

# Page: Advanced Analysis Tools

# Advanced Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code_review_graph/communities.py](code_review_graph/communities.py)
- [code_review_graph/constants.py](code_review_graph/constants.py)
- [code_review_graph/daemon.py](code_review_graph/daemon.py)
- [code_review_graph/daemon_cli.py](code_review_graph/daemon_cli.py)
- [code_review_graph/flows.py](code_review_graph/flows.py)
- [code_review_graph/jedi_resolver.py](code_review_graph/jedi_resolver.py)
- [code_review_graph/refactor.py](code_review_graph/refactor.py)
- [code_review_graph/registry.py](code_review_graph/registry.py)
- [code_review_graph/search.py](code_review_graph/search.py)
- [code_review_graph/tools/refactor_tools.py](code_review_graph/tools/refactor_tools.py)
- [code_review_graph/tools/registry_tools.py](code_review_graph/tools/registry_tools.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/fixtures/sample.ex](tests/fixtures/sample.ex)
- [tests/fixtures/sample.sv](tests/fixtures/sample.sv)
- [tests/test_communities.py](tests/test_communities.py)
- [tests/test_daemon.py](tests/test_daemon.py)
- [tests/test_flows.py](tests/test_flows.py)
- [tests/test_integration_v2.py](tests/test_integration_v2.py)
- [tests/test_refactor.py](tests/test_refactor.py)
- [tests/test_registry.py](tests/test_registry.py)
- [tests/test_search.py](tests/test_search.py)

</details>



The Advanced Analysis Tools in `code-review-graph` provide high-level insights into codebase architecture, execution patterns, and refactoring safety. While core tools focus on individual nodes and edges, these tools aggregate graph data to detect complex execution flows, cluster code into logical communities, and facilitate safe symbol renaming across the entire project.

## Execution Flow Tools

Execution flows represent the runtime paths through the codebase. The system identifies "entry points" (e.g., API handlers, CLI commands) and traces their execution through `CALLS` edges using a forward Breadth-First Search (BFS) [code_review_graph/flows.py:1-7]().

### Flow Detection and Scoring
The system automatically detects entry points by looking for functions with no incoming `CALLS` edges (excluding file-level script sources), functions decorated with framework-specific patterns, or functions matching conventional names [code_review_graph/flows.py:165-183]().

*   **Framework Decorators**: Matches patterns like `@app.get`, `@router.post`, `@task`, `@pytest.fixture`, `@receiver`, and Java annotations like `@KafkaListener` or `@WorkflowMethod` [code_review_graph/flows.py:28-72]().
*   **Conventional Names**: Matches names like `main`, `__main__`, `test_*`, `handler`, `upgrade`, and `lifespan`. It also includes language-specific patterns, such as PHP's `__invoke` or `boot` [code_review_graph/flows.py:75-122]().

Each flow is assigned a **criticality score** (0.0 to 1.0) based on:
1.  **Complexity**: The number of nodes and unique files involved in the trace [code_review_graph/flows.py:257-268]().
2.  **Security Sensitivity**: Presence of security-related keywords (defined in `SECURITY_KEYWORDS`) such as "auth", "password", "encrypt", or "token" within the function names of the flow [code_review_graph/constants.py:33-38](), [code_review_graph/flows.py:246-255]().

### Flow Toolset
*   `list_flows`: Returns a list of all detected flows, typically sorted by criticality. It supports filtering by entry point kind (e.g., "Test", "Function") and detail levels [code_review_graph/flows.py:432-455]().
*   `get_flow`: Provides a step-by-step trace of a specific flow, including file paths and line numbers. It can optionally include source code snippets for every function in the chain by reading from the local filesystem [code_review_graph/flows.py:480-505]().
*   `get_affected_flows`: Identifies which execution flows are impacted by changes in specific files, allowing reviewers to understand the runtime consequences of a PR [code_review_graph/flows.py:348-364]().

**Data Flow: Flow Tracing**
Detailed tracing from entry point to leaf functions.

| Component | Role |
| :--- | :--- |
| `detect_entry_points` | Scans `GraphStore` for roots or decorated handlers [code_review_graph/flows.py:165](). |
| `_trace_single_flow` | Performs BFS traversal through `CALLS` edges [code_review_graph/flows.py:218-243](). |
| `compute_criticality` | Weights flows by node count and security keywords [code_review_graph/flows.py:246-268](). |

**Sources:** [code_review_graph/flows.py:1-122](), [code_review_graph/flows.py:165-268](), [code_review_graph/constants.py:33-38](), [tests/test_flows.py:70-187]()

---

## Code Communities and Architecture

Code communities are clusters of highly interrelated nodes (functions and classes). These clusters represent logical modules, even if they span multiple files.

### Community Detection
The system uses the **Leiden algorithm** (via `igraph`) to detect communities by maximizing modularity based on weighted edges [code_review_graph/communities.py:3-5](). If `igraph` is unavailable, it falls back to a file-based grouping strategy using directory and file stem heuristics [code_review_graph/communities.py:33-39](), [code_review_graph/communities.py:365-385]().

**Edge Weights for Clustering:**
| Edge Type | Weight | Description |
| :--- | :--- | :--- |
| `CALLS` | 1.0 | Strongest indicator of functional relationship [code_review_graph/communities.py:46](). |
| `INHERITS` | 0.8 | Strong structural relationship [code_review_graph/communities.py:48](). |
| `IMPLEMENTS` | 0.7 | Interface/Contract relationship [code_review_graph/communities.py:49](). |
| `DEPENDS_ON` | 0.6 | General dependency [code_review_graph/communities.py:52](). |
| `IMPORTS_FROM`| 0.5 | Logical dependency [code_review_graph/communities.py:47](). |

### Architecture Overview
The `get_architecture_overview` tool analyzes relationships *between* communities. It identifies "cross-community edges" and flags potential architectural issues, such as high coupling between clusters, while ignoring noise like `TESTED_BY` edges [code_review_graph/communities.py:469-501]().

**Code Entity to Architecture Mapping**
This diagram shows how code entities defined in the `GraphStore` are grouped into high-level Architecture Communities.

```mermaid
graph TD
    subgraph "Community: auth-manager"
        A["GraphNode: auth.py::login_user"]
        B["GraphNode: auth.py::AuthProvider"]
        C["GraphNode: auth.py::check_token"]
    end

    subgraph "Community: db-service"
        D["GraphNode: db.py::DatabaseClient"]
        E["GraphNode: db.py::execute_query"]
    end

    A -- "CALLS" --> E
    B -- "DEPENDS_ON" --> D
    C -- "CALLS" --> E
```

**Sources:** [code_review_graph/communities.py:45-53](), [code_review_graph/communities.py:365-385](), [code_review_graph/communities.py:469-501](), [tests/test_communities.py:82-157](), [tests/test_communities.py:203-215]()

---

## Refactoring Tools

The refactoring suite provides safety-checked operations for modifying the codebase. It uses a **Preview-then-Apply** workflow with a 10-minute expiry to prevent accidental corruption [code_review_graph/refactor.py:51-65]().

### Rename Operations
The `rename_preview` function performs a global impact analysis for a symbol. It identifies:
1.  The definition site [code_review_graph/refactor.py:102-109]().
2.  All call sites (via `CALLS` edges and bare name searches) [code_review_graph/refactor.py:112-141]().
3.  All import sites (via `IMPORTS_FROM` edges) [code_review_graph/refactor.py:143-156]().

It returns a `refactor_id` and a list of proposed edits. Changes are only written to disk when `apply_refactor` is called with a valid ID [code_review_graph/refactor.py:270-305]().

### Dead Code Detection
The `find_dead_code` tool identifies functions and classes that are unreferenced. It specifically excludes:
*   Intended entry points (framework handlers like `on_message`, `main`) [code_review_graph/refactor.py:189-201]().
*   Framework-managed classes (e.g., `BaseModel`, `Construct`, `DeclarativeBase`) [code_review_graph/refactor.py:28-33]().
*   Test-specific mock identifiers (e.g., `s3ClientMock`, `dbStub`) [code_review_graph/refactor.py:41-45]().

### Refactoring Suggestions
The `suggest_refactorings` tool analyzes community cohesion and size to identify candidates for extraction or consolidation [code_review_graph/refactor.py:328-350]().

**Sources:** [code_review_graph/refactor.py:28-181](), [code_review_graph/refactor.py:189-201](), [code_review_graph/refactor.py:328-350](), [tests/test_refactor.py:21-106]()

---

## Multi-Repo Registry Tools

For large projects, `code-review-graph` supports managing multiple repositories through a central registry, allowing for discovery across separate codebases.

### Cross-Repo Search
The `Registry` class manages a `registry.json` file that tracks repository paths and aliases [code_review_graph/registry.py:29-41](). The search engine can merge results from multiple `GraphStore` instances using BM25 and vector embeddings [code_review_graph/search.py:1-6]().

**Multi-Repo Architecture**
Mapping the Registry to individual Code Entities across different projects.

```mermaid
graph LR
    subgraph "Registry (~/.code-review-graph/registry.json)"
        R["Registry: Registry"]
    end

    subgraph "Repo: Frontend"
        DB1["GraphStore: frontend.db"]
        N1["GraphNode: AuthService.ts"]
    end

    subgraph "Repo: Backend"
        DB2["GraphStore: backend.db"]
        N2["GraphNode: auth_handler.py"]
    end

    R -- "tracks path" --> DB1
    R -- "tracks path" --> DB2
    DB1 -- "indexes" --> N1
    DB2 -- "indexes" --> N2
    
    N1 -. "Semantic Match" .-> N2
```

**Key Registry Functions:**
*   `list_repos`: Returns all registered repositories with their paths and aliases [code_review_graph/registry.py:141-149]().
*   `register`: Adds a new repository to the registry after validating the presence of `.git` or `.code-review-graph` markers [code_review_graph/registry.py:64-117]().

**Sources:** [code_review_graph/registry.py:29-149](), [code_review_graph/search.py:1-6](), [tests/test_registry.py:30-40]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code_review_graph/embeddings.py](code_review_graph/embeddings.py)
- [code_review_graph/incremental.py](code_review_graph/incremental.py)
- [code_review_graph/tools/docs.py](code_review_graph/tools/docs.py)
- [docs/LEGAL.md](docs/LEGAL.md)
- [tests/test_embeddings.py](tests/test_embeddings.py)
- [tests/test_incremental.py](tests/test_incremental.py)

</details>



This section covers advanced features and internal mechanisms designed for power users and contributors who need deeper understanding of code-review-graph's optimization strategies, execution flow detection, and extensibility points.

**Scope**: This page provides architectural context for advanced subsystems including incremental updates ([Incremental Update System](#6.1)), semantic search ([Semantic Search and Embeddings](#6.2)), auto-update hooks ([Auto-Update Hooks](#6.3)), performance optimizations ([Performance Optimization](#6.4)), execution flows and communities ([Execution Flows and Communities](#6.5)), and special format support ([Notebook and Special Format Support](#6.6)).

**Audience**: Users implementing custom workflows, contributors adding features, or teams optimizing graph build performance for large codebases.

---

## Overview of Advanced Subsystems

The advanced features in code-review-graph are designed around a single principle: **minimize parse time while maximizing graph intelligence**. The system achieves this through interconnected mechanisms:

| Subsystem | Primary Function | Performance Target | Key Technology |
|-----------|------------------|-------------------|----------------|
| **Incremental Updates** | Detect and re-parse only changed files + dependents | <2 seconds for typical updates | SHA-256 hash comparison, dependency cascade |
| **Semantic Search** | Enable natural language queries over graph nodes | ~100ms per query | RRF merging, FTS5, and vector embeddings |
| **Execution Flows** | Trace logic paths from entry points (APIs, CLI) | O(V+E) BFS traversal | `detect_entry_points` + `trace_flows` |
| **Communities** | Cluster related code into logical modules | High cohesion (0.0-1.0) | Leiden algorithm (igraph) or file-grouping |
| **Performance** | Cache structures and batch database operations | Millisecond-level queries | NetworkX DiGraph cache, SQLite WAL mode |

These subsystems combine to transform a static code graph into a dynamic, searchable, and structurally aware knowledge base.

**Sources**: [code_review_graph/incremental.py:1-5](), [code_review_graph/embeddings.py:1-10]()

---

## Subsystem Interaction Architecture

The following diagram shows how the advanced subsystems coordinate during typical development and analysis workflows:

```mermaid
graph TB
    subgraph "DeveloperActions"
        [FileEdit] --> "File Edit in IDE"
        [GitCommit] --> "Git Commit"
        [CodeReview] --> "Code Review Request"
    end
    
    subgraph "TriggerLayer"
        [PostEditHook] --> "PostEdit Hook"
        [WatchdogFS] --> "start_watch_thread()"
        [CLIUpdate] --> "code-review-graph update"
    end
    
    subgraph "IncrementalUpdateEngine"
        [GitDiff] --> "get_changed_files()"
        [HashCompare] --> "file_hash comparison"
        [FindDeps] --> "find_dependents()"
        [ParseChanged] --> "CodeParser.parse_file()"
    end
    
    subgraph "StructuralAnalysis"
        [FlowTracer] --> "trace_flows()"
        [CommunityDetector] --> "detect_communities()"
        [EntryPoints] --> "detect_entry_points()"
    end
    
    subgraph "PerformanceLayer"
        [NXCache] --> "NetworkX DiGraph Cache"
        [WALMode] --> "SQLite WAL Mode"
        [ExecutorSelection] --> "_select_executor_kind()"
    end
    
    subgraph "StorageLayer"
        [GraphDB] --> "GraphStore(graph.db)"
        [EmbedStore] --> "EmbeddingStore"
    end
    
    [FileEdit] --> [PostEditHook]
    [FileEdit] --> [WatchdogFS]
    [GitCommit] --> [CLIUpdate]
    
    [PostEditHook] --> [FindDeps]
    [WatchdogFS] --> [HashCompare]
    [CLIUpdate] --> [GitDiff]
    
    [GitDiff] --> [FindDeps]
    [FindDeps] --> [HashCompare]
    [HashCompare] --> [ParseChanged]
    
    [ParseChanged] --> [GraphDB]
    [ParseChanged] --> [NXCache]
    
    [GraphDB] --> [EntryPoints]
    [EntryPoints] --> [FlowTracer]
    [GraphDB] --> [CommunityDetector]
    
    [FlowTracer] --> [GraphDB]
    [CommunityDetector] --> [GraphDB]
    
    [CodeReview] --> [FlowTracer]
    [CodeReview] --> [EmbedStore]
```

**Key Interactions**:
1. **Edit Triggers → Incremental Updates**: Edits trigger `incremental_update` [code_review_graph/incremental.py:30-30]() which calls `get_changed_files` [code_review_graph/incremental.py:27-27]() and `find_dependents` [code_review_graph/incremental.py:22-22]() to cascade updates to impacted files.
2. **Analysis Cascade**: Post-processing triggers flow tracing and community detection to update structural metadata.
3. **Safety Selection**: The system uses `_select_executor_kind` [code_review_graph/incremental.py:40-64]() to choose between processes and threads, ensuring that the MCP stdio transport does not deadlock during parallel builds.
4. **Storage**: `get_db_path` [code_review_graph/incremental.py:28-28]() ensures the graph is stored in a hidden `.code-review-graph` directory within the repository.

**Sources**: [code_review_graph/incremental.py:1-71](), [tests/test_incremental.py:36-64]()

---

## Code Entity Mapping

This diagram maps high-level advanced subsystems to specific Python modules and functions:

```mermaid
graph LR
    subgraph "IncrementalSystem"
        [IncMod] --> "incremental.py"
        [IncUpdate] --> "incremental_update()"
        [FindRepo] --> "find_repo_root()"
        [FindProj] --> "find_project_root()"
        [SelectExec] --> "_select_executor_kind()"
    end
    
    subgraph "SpecialResolvers"
        [PythonRes] --> "resolve_python_imports()"
        [SpringRes] --> "resolve_spring_di_calls()"
        [TemporalRes] --> "resolve_temporal_calls()"
        [HCLRes] --> "resolve_hcl_module_references()"
    end
    
    subgraph "SemanticInterface"
        [EmbMod] --> "embeddings.py"
        [EmbTool] --> "embed_graph()"
        [EmbStoreClass] --> "EmbeddingStore"
        [ProviderFactory] --> "get_provider()"
    end
    
    subgraph "Infrastructure"
        [GraphStoreClass] --> "GraphStore"
        [DbPath] --> "get_db_path()"
    end
    
    [IncUpdate] --> [PythonRes]
    [IncUpdate] --> [SpringRes]
    [IncUpdate] --> [TemporalRes]
    [EmbTool] --> [EmbStoreClass]
    [EmbStoreClass] --> [ProviderFactory]
    [IncUpdate] --> [DbPath]
    [IncUpdate] --> [SelectExec]
```

**Module Responsibilities**:
- **`incremental.py`**: Orchestrates hash-based updates and repository root detection via `find_repo_root` [code_review_graph/incremental.py:24-24]() and `find_project_root` [code_review_graph/incremental.py:23-23](). It manages parallel parsing execution strategy [code_review_graph/incremental.py:40-71]().
- **`embeddings.py`**: Manages vector embedding lifecycle via `EmbeddingStore` [code_review_graph/embeddings.py:113-113]() and multiple providers like `LocalEmbeddingProvider` [code_review_graph/embeddings.py:113-113]() or `GoogleEmbeddingProvider` [code_review_graph/embeddings.py:182-182]().
- **`tools/docs.py`**: Exposes the `embed_graph` [code_review_graph/tools/docs.py:20-55]() tool to MCP clients, facilitating semantic search activation.
- **`incremental.py` (Resolvers)**: Contains best-effort post-passes for specific ecosystems like `resolve_spring_di_calls` [code_review_graph/incremental.py:101-110]() and `resolve_temporal_calls` [code_review_graph/incremental.py:123-132]().

**Sources**: [code_review_graph/incremental.py:40-142](), [code_review_graph/embeddings.py:47-200](), [code_review_graph/tools/docs.py:20-98]()

---

## Incremental Update System

The incremental system ensures <2s update performance for typical changes. It uses hash-based change detection to skip re-parsing unchanged files. The system automatically finds the project root and manages the `.code-review-graph` data directory [code_review_graph/incremental.py:22-28](). It uses a configurable parallel-parse executor that switches between processes and threads to avoid deadlocks when the MCP stdio transport is active [code_review_graph/incremental.py:40-71]().

For details, see [Incremental Update System](#6.1).

**Sources**: [code_review_graph/incremental.py:22-71](), [tests/test_incremental.py:36-121]()

---

## Semantic Search and Embeddings

The system supports semantic code search by generating vector embeddings for graph nodes. The `embed_graph` tool [code_review_graph/tools/docs.py:20-55]() allows users to specify embedding providers and models. The integration supports local models (defaulting to `all-MiniLM-L6-v2` [code_review_graph/embeddings.py:68-68]()) as well as cloud providers like OpenAI, Google Gemini, and Voyage AI [code_review_graph/embeddings.py:3-10]().

For details, see [Semantic Search and Embeddings](#6.2).

**Sources**: [code_review_graph/embeddings.py:1-182](), [code_review_graph/tools/docs.py:20-98]()

---

## Auto-Update Hooks

The hooks system allows `code-review-graph` to integrate with IDE and Git lifecycle events. This is supported by `incremental.py` logic which detects repository roots [code_review_graph/incremental.py:24-24]() and handles project root resolution to ensure hooks target the correct database. The `start_watch_thread` function [tests/test_incremental.py:31-31]() enables continuous monitoring of filesystem changes.

For details, see [Auto-Update Hooks](#6.3).

**Sources**: [code_review_graph/incremental.py:23-25](), [tests/test_incremental.py:13-33]()

---

## Performance Optimization

Key optimizations include:
- **Parallel Parsing**: Uses `ProcessPoolExecutor` by default for speed, falling back to `ThreadPoolExecutor` when standard I/O pipes might be blocked [code_review_graph/incremental.py:69-71]().
- **Thread-Local State**: Uses `threading.local()` to avoid rebuilding `CodeParser` state for every file in a parallel build [code_review_graph/incremental.py:37-37]().
- **Ignore Patterns**: Uses a comprehensive list of `DEFAULT_IGNORE_PATTERNS` [code_review_graph/incremental.py:161-196]() to skip node_modules, build artifacts, and virtual environments.

For details, see [Performance Optimization](#6.4).

**Sources**: [code_review_graph/incremental.py:37-71](), [code_review_graph/incremental.py:161-196]()

---

## Execution Flows and Communities

The system traces logic from entry points and clusters code into communities. This analysis is powered by graph traversals and clustering algorithms. The system identifies execution flows starting from detected entry points like API handlers or CLI commands.

For details, see [Execution Flows and Communities](#6.5).

**Sources**: [code_review_graph/incremental.py:1-5]()

---

## Notebook and Special Format Support

Beyond standard source files, the system handles complex formats via specialized resolvers. These resolvers handle cross-module logic and dependency injection for specific frameworks:
- **Python Imports**: `resolve_python_imports` [code_review_graph/incremental.py:79-86]().
- **Spring Framework**: `resolve_spring_di_calls` [code_review_graph/incremental.py:101-110]() and `resolve_spring_events` [code_review_graph/incremental.py:113-121]().
- **Temporal**: `resolve_temporal_calls` [code_review_graph/incremental.py:123-132]().
- **Terraform/HCL**: `resolve_hcl_module_references` [code_review_graph/incremental.py:135-143]().

For details, see [Notebook and Special Format Support](#6.6).

**Sources**: [code_review_graph/incremental.py:79-143]()

---

# Page: Incremental Update System

# Incremental Update System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code_review_graph/graph.py](code_review_graph/graph.py)
- [code_review_graph/incremental.py](code_review_graph/incremental.py)
- [tests/test_graph.py](tests/test_graph.py)
- [tests/test_incremental.py](tests/test_incremental.py)

</details>



The incremental update system provides fast graph synchronization by parsing only changed files and their dependents, achieving <2s update times compared to ~10s for full rebuilds. This system uses hash-based change detection, dependency cascade logic, and integration with git and file system watchers.

---

## Overview

The incremental update system operates in three modes: **manual updates** triggered by CLI commands or MCP tools, **hook-driven updates** triggered by PostEdit/PostGit events, and **watch mode** with debounced file system monitoring. All modes use the same core logic: detect changed files, find their dependents, and re-parse only the affected subset.

### Incremental Update Data Flow

```mermaid
flowchart TD
    [TriggerEvent] --> [GitDiff]
    
    subgraph "Trigger Sources"
        [CLI] -- "code-review-graph update" --> [TriggerEvent]
        [MCP] -- "build_or_update_graph_tool" --> [TriggerEvent]
        [Hook] -- "PostEdit / PostGit" --> [TriggerEvent]
        [Watch] -- "FileSystemEventHandler" --> [TriggerEvent]
    end
    
    [GitDiff] -- "get_changed_files()" --> [Filter]
    [TriggerEvent] -- "Direct file list (watch mode)" --> [Filter]
    
    [Filter] -- "_should_ignore()" --> [FindDeps]
    
    [FindDeps] -- "find_dependents()" --> [HashCheck]
    
    [HashCheck] -- "file_hash() SHA-256" --> [Parse]
    
    [Parse] -- "CodeParser.parse_file()" --> [Store]
    
    [Store] -- "store_file_nodes_edges()" --> [Metadata]
    
    [Metadata] -- "Update metadata table" --> [Result]
    
    [Result] -- "Return stats" --> [Done]
```

**Sources:** [code_review_graph/incremental.py:381-470](), [code_review_graph/incremental.py:481-610](), [code_review_graph/graph.py:74-121]()

---

## Change Detection Strategies

The system supports two strategies for detecting changed files: **git-based detection** for versioned repositories and **direct file paths** for watch mode or non-git environments.

### Git-Based Detection

The `get_changed_files()` function uses `git diff` to identify files modified since a base commit (default: `HEAD~1`). If the base comparison fails (e.g., initial commit), it falls back to `git diff --cached` for staged files [code_review_graph/incremental.py:239-268]().

```mermaid
stateDiagram-v2
    [*] --> GitDiff
    
    GitDiff: "git diff --name-only HEAD~1"
    FallbackCached: "git diff --name-only --cached"
    Success: "Return changed files"
    Empty: "Return empty list"
    
    GitDiff --> Success: "Exit code 0"
    GitDiff --> FallbackCached: "Exit code != 0"
    FallbackCached --> Success: "Initial commit"
    GitDiff --> Empty: "FileNotFoundError / Timeout"
    FallbackCached --> Empty: "FileNotFoundError / Timeout"
    
    Success --> [*]
    Empty --> [*]
    
    note right of GitDiff
        Timeout: 30 seconds
        Subprocess call with cwd=repo_root
    end note
```

The `get_staged_and_unstaged()` function uses `git status --porcelain` to capture all working tree changes, including untracked files [code_review_graph/incremental.py:271-297]().

| Function | Command | Use Case | Timeout |
|----------|---------|----------|---------|
| `get_changed_files()` | `git diff --name-only <base>` | Incremental updates | 30s |
| `get_staged_and_unstaged()` | `git status --porcelain` | Hook triggers | 30s |
| `get_all_tracked_files()` | `git ls-files` | Full build candidate list | 30s |

**Sources:** [code_review_graph/incremental.py:239-268](), [code_review_graph/incremental.py:271-297](), [code_review_graph/incremental.py:299-317]()

---

## Hash-Based Change Detection

Each node in the graph stores a `file_hash` column containing the SHA-256 hash of the source file [code_review_graph/graph.py:89-89](). During incremental updates, the system compares the current file hash against the stored hash to skip unchanged files [code_review_graph/incremental.py:437-442]().

```mermaid
flowchart LR
    [File] -- "Changed File" --> [ComputeHash]
    [ComputeHash] -- "file_hash(path)" --> [QueryDB]
    [QueryDB] -- "store.get_nodes_by_file()" --> [Compare]
    [Compare] -- "existing_nodes[0].file_hash == current" --> [Decision]
    
    [Decision] -- "True" --> [Skip]
    [Decision] -- "False" --> [Parse]
    [Decision] -- "No nodes" --> [Parse]
    
    [Parse] -- "CodeParser.parse_file()" --> [Update]
```

The `file_hash()` function reads the file in binary mode and computes a SHA-256 digest [code_review_graph/incremental.py:375-380](). This hash is stored in the `nodes` table's `file_hash` column for all nodes belonging to that file [code_review_graph/graph.py:185-216]().

**Sources:** [code_review_graph/incremental.py:375-380](), [code_review_graph/incremental.py:437-442](), [code_review_graph/graph.py:89-89]()

---

## Dependency Cascade System

The `find_dependents()` function identifies files that transitively depend on a changed file by querying edges in the graph [code_review_graph/incremental.py:320-348]().

### Dependency Query Algorithm

```mermaid
flowchart TD
    [Input] -- "file_path" --> [InitSet]
    
    [InitSet] -- "dependents = set()" --> [QueryTarget]
    
    [QueryTarget] -- "store.get_edges_by_target(file_path)" --> [FilterImports]
    
    [FilterImports] -- "edge.kind == 'IMPORTS_FROM'" --> [QueryNodes]
    
    [QueryNodes] -- "store.get_nodes_by_file(file_path)" --> [LoopNodes]
    
    [LoopNodes] -- "For each node" --> [QueryNodeEdges]
    
    [QueryNodeEdges] -- "store.get_edges_by_target(qn)" --> [FilterEdgeKinds]
    
    [FilterEdgeKinds] -- "CALLS, IMPORTS_FROM, INHERITS" --> [AddDependent]
    
    [AddDependent] -- "Add edge.file_path" --> [LoopNodes]
    
    [LoopNodes] -- "Done" --> [RemoveSelf]
    
    [RemoveSelf] -- "dependents.discard(file_path)" --> [Return]
```

The algorithm operates in two phases:
1. **File-level dependencies**: Query `IMPORTS_FROM` edges where the target is the file path itself [code_review_graph/incremental.py:323-325]().
2. **Node-level dependencies**: For each node in the changed file, query all edges targeting that node's `qualified_name` [code_review_graph/incremental.py:327-346]().

**Sources:** [code_review_graph/incremental.py:320-348]()

---

## Incremental Update Function

The `incremental_update()` function orchestrates the entire update process, combining git detection, dependency cascade, and selective parsing [code_review_graph/incremental.py:381-470]().

### Parallel Execution
Incremental updates utilize a parallel executor. The system auto-switches between `ProcessPoolExecutor` and `ThreadPoolExecutor` based on the environment. Specifically, if the FastMCP server is active using `stdio` transport (detected via `_MCP_STDIO_ACTIVE`), it uses `ThreadPoolExecutor` to prevent workers from inheriting transport pipes and causing EOF shutdowns [code_review_graph/incremental.py:31-64]().

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `repo_root` | `Path` | Required | Repository root directory |
| `store` | `GraphStore` | Required | Open graph database connection |
| `base` | `str` | `"HEAD~1"` | Git base commit for diff |
| `changed_files` | `list[str] \| None` | `None` | Override automatic git detection |

**Sources:** [code_review_graph/incremental.py:381-386](), [code_review_graph/incremental.py:31-64]()

---

## Ignore Pattern System

The system respects ignore patterns to avoid parsing generated files. Patterns are loaded from `DEFAULT_IGNORE_PATTERNS` and optionally extended by `.code-review-graphignore` [code_review_graph/incremental.py:161-207]().

### Default Patterns
```python
DEFAULT_IGNORE_PATTERNS = [
    "**/.code-review-graph/**",
    "**/node_modules/**",
    "**/.git/**",
    "**/.svn/**",
    "**/__pycache__/**",
    "*.pyc",
    "**/.venv/**",
    "**/venv/**",
    "/dist/**",
    "/build/**",
    "/.next/**",
    "/.nuxt/**",
    "/target/**",
    "/bin/**",
    "/obj/**",
    "**/vendor/**",
    "/storage/**",
    "/bootstrap/cache/**",
    "/public/build/**",
    "**/.bundle/**",
    "**/.gradle/**",
    "*.jar",
    "**/.dart_tool/**",
    "**/.pub-cache/**",
    "**/cdk.out/**",
    "/coverage/**",
    "**/.cache/**",
    "/.tmp/**",
    "/tmp/**"
]
```

**Sources:** [code_review_graph/incremental.py:161-207]()

---

## Watch Mode Implementation

Watch mode uses the `watchdog` library to monitor the file system. It uses a debouncing mechanism (300ms) to batch rapid-fire saves into a single update [code_review_graph/incremental.py:481-610]().

### Architecture

```mermaid
flowchart TD
    [Observer] -- "watchdog.Observer" --> [Handler]
    
    [Handler] -- "GraphUpdateHandler" --> [Events]
    
    [Events] -- "on_modified, on_created" --> [ShouldHandle]
    
    [ShouldHandle] -- "_should_ignore() check" --> [Schedule]
    
    [Schedule] -- "Add to _pending set" --> [Timer]
    
    [Timer] -- "300ms debounce" --> [Flush]
    
    [Flush] -- "_flush() processes batch" --> [Update]
    
    [Update] -- "_update_file()" --> [Parse]
    
    [Parse] -- "CodeParser.parse_file()" --> [Store]
    
    [Store] -- "store.store_file_nodes_edges()" --> [Commit]
```

**Sources:** [code_review_graph/incremental.py:481-610](), [code_review_graph/incremental.py:545-555]()

---

## Error Handling

The system collects parsing errors into a list without halting the entire update process [code_review_graph/incremental.py:448-456](). Git subprocess calls have configurable timeouts (default 30 seconds) [code_review_graph/incremental.py:246-261]().

**Sources:** [code_review_graph/incremental.py:448-456](), [code_review_graph/incremental.py:246-261]()

---

# Page: Semantic Search and Embeddings

# Semantic Search and Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code_review_graph/embeddings.py](code_review_graph/embeddings.py)
- [code_review_graph/flows.py](code_review_graph/flows.py)
- [code_review_graph/jedi_resolver.py](code_review_graph/jedi_resolver.py)
- [code_review_graph/search.py](code_review_graph/search.py)
- [code_review_graph/tools/docs.py](code_review_graph/tools/docs.py)
- [docs/LEGAL.md](docs/LEGAL.md)
- [tests/test_embeddings.py](tests/test_embeddings.py)

</details>



## Purpose and Scope

This document provides a deep dive into the vector embedding system within `code-review-graph`. While the core engine uses a Knowledge Graph for structural analysis, the semantic search layer enables natural language discovery of code entities. This system supports multiple embedding providers, including local models for privacy and cloud-based providers for high-dimensional accuracy, integrated via a hybrid search architecture that combines keyword matching with semantic similarity.

**Sources:** [code_review_graph/embeddings.py:1-10](), [code_review_graph/search.py:1-6]()

---

## Architecture and Provider System

The embedding system is designed around the `EmbeddingProvider` abstract base class [code_review_graph/embeddings.py:47-66](). This allows the system to swap between local execution and various cloud APIs.

### Supported Providers

| Provider | Implementation Class | Model / Detail | Dimensions |
|:---|:---|:---|:---|
| **Local** | `LocalEmbeddingProvider` | `all-MiniLM-L6-v2` (Default) [code_review_graph/embeddings.py:68]() | 384 [code_review_graph/embeddings.py:170-175]() |
| **Google** | `GoogleEmbeddingProvider` | `gemini-embedding-001` [code_review_graph/embeddings.py:183]() | Dynamic (768+) |
| **MiniMax** | `MiniMaxEmbeddingProvider` | `embo-01` [code_review_graph/embeddings.py:6]() | 1536 |
| **OpenAI-Compatible** | `OpenAIEmbeddingProvider` | Configurable (e.g. `text-embedding-3-small`) | Configurable |
| **Voyage AI** | `VoyageEmbeddingProvider` | `voyage-code-3` (Default) [code_review_graph/tools/docs.py:49-51]() | 1024+ |

### Provider Selection Logic
The system selects a provider via `get_provider()` based on environment variables [code_review_graph/embeddings.py:456-500](). If `MINIMAX_API_KEY`, `GOOGLE_API_KEY`, or `CRG_OPENAI_API_KEY` is present, it prioritizes those; otherwise, it defaults to the local provider. Users can force a specific model via the `CRG_EMBEDDING_MODEL` environment variable or by passing a `model` argument to the provider constructor [code_review_graph/embeddings.py:113-117]().

To prevent deadlocks on Windows when using the local provider in an MCP environment, the system includes a `prewarm_local_embeddings()` hook to load the model on the main thread before the asyncio loop starts [code_review_graph/embeddings.py:86-111]().

**Sources:** [code_review_graph/embeddings.py:68-84](), [code_review_graph/embeddings.py:113-117](), [code_review_graph/embeddings.py:170-179](), [code_review_graph/embeddings.py:456-500](), [code_review_graph/tools/docs.py:20-55]()

---

## Data Flow: From Code to Vector Space

The system bridges the "Natural Language Space" (user queries) and "Code Entity Space" (functions, classes, files) by converting code metadata into descriptive text strings before embedding.

### Code-to-Text Transformation
The `_node_to_text` function [code_review_graph/embeddings.py:539-565]() generates the input for the embedding model. It concatenates the node's kind, name, parent context, parameters, and return types to provide the model with structural context.

**Example Transformation (from test logic):**
- **Code Entity:** `class MyClass` in `file.py`
- **Generated Text:** `"class MyClass in file.py"` [tests/test_embeddings.py:95-98]()
- **Code Entity:** `def my_func(x: int, y: str) -> bool`
- **Generated Text:** `"python function my_func in file.py (x: int, y: str) returns bool"` [tests/test_embeddings.py:100-104]()

### Mapping Diagram: Entity to Vector

Title: "Mapping Code Entities to Vector Space"
```mermaid
graph TD
    subgraph "CodeEntitySpace"
        func_node["GraphNode: 'my_func'<br/>Kind: 'Function'<br/>Qualified: 'file.py::my_func'"]
        class_node["GraphNode: 'MyClass'<br/>Kind: 'Class'<br/>Qualified: 'file.py::MyClass'"]
    end

    subgraph "TextProcessing"
        node_to_text["_node_to_text()"]
    end

    subgraph "EmbeddingProvider"
        transformer["SentenceTransformer<br/>'all-MiniLM-L6-v2'"]
        vector_space["Vector Space (384-dim)"]
    end

    func_node --> node_to_text
    class_node --> node_to_text
    node_to_text -->|"Descriptive String"| transformer
    transformer -->|"_encode_vector()"| vector_space
```

**Sources:** [code_review_graph/embeddings.py:539-565](), [code_review_graph/embeddings.py:684-691](), [tests/test_embeddings.py:76-112]()

---

## Hybrid Search Implementation

The system uses a hybrid approach, combining **Full-Text Search (FTS5)** and **Vector Embeddings** using **Reciprocal Rank Fusion (RRF)** [code_review_graph/search.py:151-174]().

### Search Components

1.  **FTS5 (BM25):** Uses SQLite's virtual table `nodes_fts` to perform keyword matching on names, qualified names, and signatures [code_review_graph/search.py:48-55]().
2.  **Vector Search:** Performs cosine similarity matches between the query embedding and stored node embeddings [code_review_graph/embeddings.py:504-537]().
3.  **Keyword Fallback:** If embeddings are unavailable or not configured, the system relies on FTS5 or standard `LIKE` queries [code_review_graph/search.py:254-269]().

### Ranking Heuristics (Boosting)
The `detect_query_kind_boost` function [code_review_graph/search.py:102-143]() applies multipliers based on query patterns:
- **PascalCase** (e.g., `MyClass`) → 1.5x boost for `Class` and `Type` nodes [code_review_graph/search.py:126-128]().
- **snake_case** (e.g., `get_users`) → 1.5x boost for `Function` nodes [code_review_graph/search.py:131-132]().
- **Dotted Paths** (e.g., `Context.Next`) → 2.0x boost for `_qualified` name matches [code_review_graph/search.py:135-136]().
- **Identifiers**: The system extracts identifiers like `Context.Next` from natural language queries to boost exact matches [code_review_graph/search.py:81-99]().

### Hybrid Search Flow

Title: "Hybrid Search Data Flow"
```mermaid
graph TD
    query[/"User Query: 'database query logic'"/]
    
    subgraph "ParallelRetrieval"
        fts["_fts_search()<br/>BM25 via SQLite FTS5"]
        vec["_embedding_search()<br/>Cosine Similarity"]
    end

    subgraph "ScoringAndFusion"
        boost["detect_query_kind_boost()"]
        rrf["rrf_merge()<br/>Reciprocal Rank Fusion"]
    end

    query --> fts
    query --> vec
    fts --> boost
    vec --> boost
    boost --> rrf
    rrf --> results[/"Ranked Results List"/]
```

**Sources:** [code_review_graph/search.py:81-99](), [code_review_graph/search.py:102-143](), [code_review_graph/search.py:151-174](), [code_review_graph/search.py:212-246]()

---

## Local Embedding Details: all-MiniLM-L6-v2

The default local model, `all-MiniLM-L6-v2`, is managed via the `sentence-transformers` library [code_review_graph/embeddings.py:68]().

### Installation
To enable local embeddings, users must install the specific extra:
```bash
pip install code-review-graph[embeddings]
```
The `LocalEmbeddingProvider` lazy-loads the model only when `_get_model()` is called by `embed()` or `embed_query()` [code_review_graph/embeddings.py:120-145]().

### Technical Specifications
- **Dimensions:** 384 [code_review_graph/embeddings.py:170-175]().
- **Normalization:** The system uses cosine similarity calculation via `_cosine_similarity` [code_review_graph/embeddings.py:504-537]().
- **Storage:** Vectors are stored as binary BLOBs. They are encoded using `struct.pack` as little-endian 4-byte floats [code_review_graph/embeddings.py:684-691]().

**Sources:** [code_review_graph/embeddings.py:68-84](), [code_review_graph/embeddings.py:120-145](), [code_review_graph/embeddings.py:684-691]()

---

## Storage and Persistence

Embeddings are stored in a dedicated SQLite table named `embeddings` [code_review_graph/embeddings.py:615-622]().

### Schema
```sql
CREATE TABLE IF NOT EXISTS embeddings (
    qualified_name TEXT PRIMARY KEY,
    model TEXT NOT NULL,
    embedding BLOB NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

### Management via EmbeddingStore
The `EmbeddingStore` class [code_review_graph/embeddings.py:574-584]() handles all database interactions for vectors:
- **`embed_nodes`**: Identifies nodes that haven't been embedded yet and batches them for the provider [code_review_graph/embeddings.py:701-752]().
- **`search`**: Retrieves embeddings from the database and calculates similarity scores against the query vector [code_review_graph/embeddings.py:754-781]().
- **`remove_node`**: Deletes a specific node's embedding by its qualified name [code_review_graph/embeddings.py:693-699]().

**Sources:** [code_review_graph/embeddings.py:615-622](), [code_review_graph/embeddings.py:693-699](), [code_review_graph/embeddings.py:701-752](), [code_review_graph/embeddings.py:754-781]()

---

# Page: Auto-Update Hooks

# Auto-Update Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code_review_graph/cli.py](code_review_graph/cli.py)
- [code_review_graph/skills.py](code_review_graph/skills.py)
- [hooks/hooks.json](hooks/hooks.json)
- [hooks/session-start.sh](hooks/session-start.sh)
- [skills/build-graph/SKILL.md](skills/build-graph/SKILL.md)
- [skills/review-delta/SKILL.md](skills/review-delta/SKILL.md)
- [skills/review-pr/SKILL.md](skills/review-pr/SKILL.md)
- [tests/test_cli_reconciliation.py](tests/test_cli_reconciliation.py)
- [tests/test_skills.py](tests/test_skills.py)

</details>



## Purpose and Scope

This document describes the auto-update hooks system that keeps the knowledge graph synchronized with code changes in AI coding platforms, specifically **Claude Code**. The hooks system consists of automated event handlers—`SessionStart` and `PostToolUse`—that trigger graph maintenance and provide structural guidance without user intervention. These hooks ensure that the LLM always has access to an up-to-date structural representation of the codebase, reducing token usage by preventing redundant full-file reads and directing the agent toward graph-based tools.

---

## Overview

The auto-update hooks system integrates with the lifecycle of AI coding agents to maintain graph freshness and steer behavior. Hooks are defined via the `generate_hooks_config` function [code_review_graph/skills.py:247-261]() and are installed into the local repository environment during the `install` or `init` phase [code_review_graph/cli.py:120-123]().

The system achieves three primary goals:
1.  **Contextual Guidance**: Injecting instructions into the agent's session via `SessionStart` [hooks/session-start.sh:11-22]().
2.  **Real-time Synchronization**: Updating the graph immediately after the agent modifies files via `PostToolUse` [hooks/hooks.json:25-33]().
3.  **Automatic Maintenance**: Running status checks and builds on environment entry [hooks/hooks.json:16-22]().

Sources: [hooks/hooks.json:1-35](), [code_review_graph/cli.py:120-123](), [code_review_graph/skills.py:247-261]()

---

## Hook Configuration and Installation

Hooks are managed and deployed via the `code-review-graph install` (aliased as `init`) command [code_review_graph/cli.py:122-123](). This process handles multi-platform configuration for tools like Claude Code, Cursor, Windsurf, Zed, and others [code_review_graph/skills.py:130-207]().

### Installation Logic
When `install_hooks(repo_root)` is called [code_review_graph/skills.py:333](), the system:
1.  Generates the JSON configuration using `generate_hooks_config(repo_root)` [code_review_graph/skills.py:247-261]().
2.  Locates the platform's settings file (e.g., `.claude/settings.json` for Claude Code) [code_review_graph/skills.py:338-340]().
3.  Merges the generated hooks into the `hooks` key of the target configuration [code_review_graph/skills.py:345-350]().

Sources: [code_review_graph/skills.py:247-261](), [code_review_graph/skills.py:333-353](), [code_review_graph/cli.py:122-123]()

### Hook Schema (hooks.json)
The system supports two primary event types in the Claude Code hook schema:

| Hook Type | Trigger Event | Command |
| :--- | :--- | :--- |
| `SessionStart` | New session start | `code-review-graph status` [hooks/hooks.json:8]() |
| `PostToolUse` | `EnterWorktree` | `code-review-graph build >/dev/null 2>&1 &` [hooks/hooks.json:20]() |
| `PostToolUse` | `Write\|Edit\|Bash` | `code-review-graph update --skip-flows` [hooks/hooks.json:29]() |

Sources: [hooks/hooks.json:1-35](), [code_review_graph/skills.py:247-261]()

---

## Hook Types and Execution Flow

### SessionStart: Guidance Injection

```mermaid
graph TD
    "SessionStart"["SessionStart Event"] --> "CheckDB"["Check for .code-review-graph/graph.db"]
    "CheckDB" -- "Exists" --> "OutputGuidance"["Output MCP Tool Guidance"]
    "CheckDB" -- "Missing" --> "PromptBuild"["Prompt user to run build-graph"]
    "OutputGuidance" --> "ClaudeCode"["Claude prefers semantic_search_nodes_tool over file scans"]
```
**Diagram: SessionStart Logic (Natural Language to Code Space)**

The `SessionStart` hook executes `session-start.sh` (or the `status` command). It checks for the existence of the SQLite database at `.code-review-graph/graph.db` [hooks/session-start.sh:8-10](). 

- **If present**: It prints instructions to the agent, naming tools like `semantic_search_nodes_tool`, `query_graph_tool`, `get_impact_radius_tool`, and `get_review_context_tool` [hooks/session-start.sh:15-18](). This steers the LLM toward token-efficient graph queries instead of expensive `grep` or `read_file` operations.
- **If absent**: It suggests running the `build-graph` skill via `/code-review-graph:build-graph` [hooks/session-start.sh:24]().

Sources: [hooks/session-start.sh:1-26](), [hooks/hooks.json:2-13]()

---

### PostToolUse: Incremental Sync

```mermaid
sequenceDiagram
    participant C as "Claude Code"
    participant H as "PostToolUse Hook"
    participant G as "GraphStore (SQLite)"
    
    C->>C: Execute Edit/Write Tool
    C->>H: Trigger Hook (matcher: Write|Edit|Bash)
    H->>H: code-review-graph update --skip-flows
    Note over H: Incremental update via<br/>file hashes
    H->>G: Upsert changed nodes/edges
    G-->>H: Commit Transaction
    H-->>C: Complete (Timeout: 30s)
```
**Diagram: PostToolUse Execution Flow**

The `PostToolUse` hook ensures the graph is synchronized after the agent modifies code. It uses a `matcher` for `Write|Edit|Bash` events [hooks/hooks.json:25]().

**Implementation Details:**
- **Command**: `code-review-graph update --skip-flows` [hooks/hooks.json:29]().
- **Timeout**: Set to 30 seconds to ensure the agent isn't blocked by long-running background tasks while still allowing the update to complete [hooks/hooks.json:30]().
- **Efficiency**: It triggers an incremental update which only re-parses files with changed hashes [skills/review-delta/SKILL.md:15-20]().

Sources: [hooks/hooks.json:14-34](), [code_review_graph/skills.py:253-257]()

---

## Integration with Claude Code Skills

Hooks work in tandem with `.md` skill files. While hooks handle the *automation*, skills provide the *procedure* for the LLM to follow.

| Skill | Hook Interaction |
| :--- | :--- |
| `build-graph` | Manual fallback if `SessionStart` reports no graph [skills/build-graph/SKILL.md:13-20]() |
| `review-delta` | Relies on the graph being updated by `PostToolUse` for delta context [skills/review-delta/SKILL.md:15-21]() |
| `review-pr` | Uses the graph updated by hooks to analyze changes against a base branch [skills/review-pr/SKILL.md:19-28]() |

Sources: [skills/build-graph/SKILL.md:1-39](), [skills/review-delta/SKILL.md:1-40](), [skills/review-pr/SKILL.md:1-60]()

---

## Technical Implementation Summary

### Key Functions
- `generate_hooks_config(repo_root)`: Constructs the JSON dictionary containing `SessionStart` and `PostToolUse` definitions with proper command paths [code_review_graph/skills.py:247-261]().
- `install_hooks(repo_root)`: Entry point for writing the configuration to the platform's settings file [code_review_graph/skills.py:333-353]().
- `_detect_serve_command()`: Dynamically determines how to invoke the CLI (via `uv`, `poetry`, `uvx`, or `sys.executable`) to ensure hooks work across different environments [code_review_graph/skills.py:209-245]().

### Configuration Locations
- **Claude Code**: `.mcp.json` (MCP server) and `.claude/settings.json` (Hooks) [code_review_graph/skills.py:139-146](), [code_review_graph/skills.py:338-340]().
- **Zed**: Platform-specific `settings.json` [code_review_graph/skills.py:28-32]().
- **Cursor**: `.cursor/mcp.json` [code_review_graph/skills.py:147-154]().
- **Windsurf**: `~/.codeium/windsurf/mcp_config.json` [code_review_graph/skills.py:155-162]().

Sources: [code_review_graph/skills.py:130-207](), [code_review_graph/skills.py:247-261](), [code_review_graph/skills.py:333-353]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code_review_graph/graph.py](code_review_graph/graph.py)
- [code_review_graph/http_origin_guard.py](code_review_graph/http_origin_guard.py)
- [code_review_graph/incremental.py](code_review_graph/incremental.py)
- [code_review_graph/main.py](code_review_graph/main.py)
- [tests/test_graph.py](tests/test_graph.py)
- [tests/test_http_origin_guard.py](tests/test_http_origin_guard.py)
- [tests/test_incremental.py](tests/test_incremental.py)
- [tests/test_main.py](tests/test_main.py)

</details>



This document explains the performance optimization techniques implemented in `code-review-graph` to achieve fast graph operations: <2s incremental updates, parallelized full builds, and millisecond-level queries. The system utilizes five primary optimization strategies: SQLite WAL mode, NetworkX in-memory graph caching, parallel executor selection, batch edge queries, and debounced file system updates.

---

## SQLite Database Optimizations

The `GraphStore` class [code_review_graph/graph.py:185-188]() applies several SQLite-level optimizations to maximize write throughput and concurrent read performance.

### WAL Mode and Connection Configuration

The database connection is initialized with Write-Ahead Logging (WAL) mode and thread-safe settings to support concurrent operations from watch mode and the MCP server:

**Connection Initialization (Code Entity Space)**

```mermaid
graph TB
    Init["GraphStore.__init__"]
    Connect["sqlite3.connect"]
    WAL["PRAGMA journal_mode=WAL"]
    Timeout["PRAGMA busy_timeout=5000"]
    ThreadSafe["check_same_thread=False"]
    NoImplicit["isolation_level=None"]
    Schema["_init_schema"]
    Migrations["run_migrations"]
    Cache["_nxg_cache = None"]
    
    Init --> Connect
    Connect --> ThreadSafe
    Connect --> NoImplicit
    Connect --> WAL
    WAL --> Timeout
    Timeout --> Schema
    Schema --> Migrations
    Migrations --> Cache
    
    ThreadSafe -.-> Note1["Allows watchdog threads<br/>to access same connection"]
    WAL -.-> Note2["Enables concurrent readers<br/>during writes"]
    NoImplicit -.-> Note3["Disables implicit transactions<br/>for manual control"]
```
**Sources:** [code_review_graph/graph.py:188-210]()

The critical configuration lines in `GraphStore` are:

| Setting | Purpose | Performance Impact |
|---------|---------|-------------------|
| `journal_mode=WAL` | Enables concurrent reads during writes | Allows MCP queries while watch mode updates graph [code_review_graph/graph.py:196]() |
| `busy_timeout=5000` | Wait 5 seconds for lock release | Prevents immediate failures on concurrent writes [code_review_graph/graph.py:197]() |
| `check_same_thread=False` | Permits cross-thread access | Required for `watchdog` and multi-threaded MCP servers [code_review_graph/graph.py:192]() |
| `isolation_level=None` | Disables implicit transactions | Prevents unexpected lock behavior during long builds [code_review_graph/graph.py:193]() |

**Sources:** [code_review_graph/graph.py:191-197]()

### Index Strategy

The schema creates multiple indexes to accelerate common query patterns, specifically targeting file-based lookups and graph edge traversals.

```sql
CREATE INDEX IF NOT EXISTS idx_nodes_file ON nodes(file_path);
CREATE INDEX IF NOT EXISTS idx_nodes_kind ON nodes(kind);
CREATE INDEX IF NOT EXISTS idx_nodes_qualified ON nodes(qualified_name);
CREATE INDEX IF NOT EXISTS idx_edges_source ON edges(source_qualified);
CREATE INDEX IF NOT EXISTS idx_edges_target ON edges(target_qualified);
CREATE INDEX IF NOT EXISTS idx_edges_kind ON edges(kind);
CREATE INDEX IF NOT EXISTS idx_edges_target_kind ON edges(target_qualified, kind);
CREATE INDEX IF NOT EXISTS idx_edges_source_kind ON edges(source_qualified, kind);
CREATE INDEX IF NOT EXISTS idx_edges_file ON edges(file_path);
```
**Sources:** [code_review_graph/graph.py:112-120]()

---

## Parallel Parsing and Incremental Updates

To handle large repositories, the system utilizes multi-core processing and hash-based change detection.

### Parallel Executor Selection
The system dynamically selects between `ProcessPoolExecutor` and `ThreadPoolExecutor` via `_select_executor_kind` [code_review_graph/incremental.py:40-64](). On Windows or when an MCP stdio server is active (`_MCP_STDIO_ACTIVE`), it auto-switches to threads to prevent `ProcessPoolExecutor` from inheriting transport pipes and causing deadlocks or zombie processes [code_review_graph/incremental.py:60-63]().

The worker count defaults to the number of CPU cores (capped at 8) but can be overridden via `CRG_PARSE_WORKERS` [code_review_graph/incremental.py:25]().

### Hash-Based Change Detection
The incremental update system uses file hashing to skip unchanged files:
1. During parsing, the system calculates a `file_hash` [code_review_graph/incremental.py:11-12]().
2. The `nodes` table stores this hash in the `file_hash` column [code_review_graph/graph.py:89]().
3. During `incremental_update`, the system compares the current disk hash against the database to decide if re-parsing is necessary [code_review_graph/incremental.py:30]().

**Sources:** [code_review_graph/incremental.py:25-71](), [code_review_graph/graph.py:75-92]()

---

## Graph Caching and Flow Adjacency

The system maintains in-memory caches to avoid expensive SQLite lookups during complex graph traversals.

### NetworkX Cache Architecture
The `GraphStore` maintains a lazy-built `networkx.DiGraph` cache (`_nxg_cache`) for general graph operations [code_review_graph/graph.py:208]().

**NetworkX Cache Lifecycle**
```mermaid
stateDiagram-v2
    [*] --> Uninitialized: _nxg_cache = None
    
    Uninitialized --> Building: Query Tool Called
    Building --> Cached: _ensure_networkx_graph()
    
    Cached --> Serving: Memory-speed BFS
    
    Cached --> Invalidated: Write operation
    Invalidated --> Uninitialized: _invalidate_cache()
    
    note right of Building
        Uses _cache_lock for thread safety
        Loads all edges into RAM DiGraph
    end note
```
**Sources:** [code_review_graph/graph.py:208-209](), [code_review_graph/graph.py:864-880]()

### Flow Adjacency Structure
For execution flow tracing and criticality scoring, the system loads a specialized `FlowAdjacency` structure [code_review_graph/graph.py:156-167](). This avoids per-edge SQLite point queries by loading the call graph and test relationships into memory once via `load_flow_adjacency` [code_review_graph/graph.py:159-161]().

**Sources:** [code_review_graph/graph.py:156-167]()

---

## Batch Query and Debouncing

To maintain responsiveness, heavy operations are queried in batches and file system events are debounced.

### Batch Edge Processing
The system optimizes summary computation and edge resolution by batching operations. Compound indexes on `(target_qualified, kind)` and `(source_qualified, kind)` specifically optimize these batch lookups [code_review_graph/graph.py:118-119]().

**Impact Analysis Flow (Natural Language to Code Entity)**

```mermaid
sequenceDiagram
    participant User as "Claude Code / CLI"
    participant Tool as "get_impact_radius_tool"
    participant Store as "GraphStore"
    participant DB as "graph.db (SQLite)"
    
    User->>Tool: Request Impact Analysis
    Tool->>Store: get_impact_radius(files)
    Note over Store: BFS (NetworkX or SQLite CTE)
    Store->>Store: Collect Affected QNs
    Store->>DB: Batch Query edges for QNs
    Note over DB: SELECT * FROM edges WHERE target_qualified IN (...)
    DB-->>Store: ResultSet
    Store-->>Tool: Impacted Nodes + Edges
    Tool-->>User: Context-rich JSON
```
**Sources:** [code_review_graph/graph.py:23-36](), [code_review_graph/graph.py:118-120](), [code_review_graph/main.py:32-64]()

### Watch Mode Debouncing
When running in `watch` mode, file system events are debounced to prevent redundant builds during rapid edits (e.g., "Save All"). The `_create_watch_handler` in `incremental.py` wraps the update logic to ensure that multiple file changes within a short window trigger only one incremental update cycle [code_review_graph/incremental.py:14]().

**Sources:** [code_review_graph/incremental.py:13-33]()

---

## Resource Limits and Safety

To maintain stability and prevent LLM token exhaustion, several hard limits are enforced:

| Feature | Default Limit | Configuration Variable / Constant |
|---------|---------------|------------------------|
| BFS Max Depth | 2 hops (Impact) / 15 hops (General) | `MAX_IMPACT_DEPTH` / `MAX_BFS_DEPTH` [code_review_graph/constants.py:34-36]() |
| Impact Radius Nodes | 500 nodes | `MAX_IMPACT_NODES` [code_review_graph/constants.py:35]() |
| SQLite Busy Timeout | 5000ms | `busy_timeout` [code_review_graph/graph.py:197]() |
| SQLite Connection Timeout | 30s | `timeout` [code_review_graph/graph.py:192]() |
| Parse Workers | CPU cores (max 8) | `_MAX_PARSE_WORKERS` [code_review_graph/incremental.py:25]() |

**Sources:** [code_review_graph/constants.py:33-36](), [code_review_graph/graph.py:191-197](), [code_review_graph/incremental.py:25]()

---

# Page: Execution Flows and Communities

# Execution Flows and Communities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code_review_graph/communities.py](code_review_graph/communities.py)
- [code_review_graph/flows.py](code_review_graph/flows.py)
- [code_review_graph/jedi_resolver.py](code_review_graph/jedi_resolver.py)
- [code_review_graph/search.py](code_review_graph/search.py)
- [code_review_graph/wiki.py](code_review_graph/wiki.py)
- [tests/test_communities.py](tests/test_communities.py)
- [tests/test_flows.py](tests/test_flows.py)
- [tests/test_integration_v2.py](tests/test_integration_v2.py)
- [tests/test_search.py](tests/test_search.py)
- [tests/test_wiki.py](tests/test_wiki.py)

</details>



The code-review-graph system uses graph algorithms to partition the codebase into logical "communities" and trace "execution flows." These features provide a high-level architectural map that powers automated wiki generation, risk-based code review guidance, and token-efficient context selection for LLMs.

## Execution Flow Detection

Execution flows represent the paths through which control moves in the application. They are detected by identifying entry points and tracing their call chains through the knowledge graph.

### Entry Point Identification
The system identifies entry points by scanning `Function` and `Test` nodes in the `GraphStore` [code_review_graph/flows.py:165-168](). A node is considered an entry point if it meets any of the following criteria:
1.  **True Roots**: Functions with no incoming `CALLS` edges [code_review_graph/flows.py:172-172]().
2.  **Framework Decorators**: Functions decorated with patterns matching web frameworks (e.g., FastAPI `@app.get`, Flask `@bp.route`, Java Spring `@GetMapping`), CLI libraries (e.g., `@click.command`), task queues (`@celery.task`), or AI agent tools (`@tool`) [code_review_graph/flows.py:28-72](), [code_review_graph/flows.py:130-141]().
3.  **Conventional Patterns**: Functions with names like `main`, `test_*`, `on_message`, `handle_request`, or lifecycle hooks like `ngOnInit` (Angular) and `componentDidMount` (React) [code_review_graph/flows.py:75-114](), [code_review_graph/flows.py:144-152]().

Specific language-scoped patterns are also applied, such as `__invoke` for PHP [code_review_graph/flows.py:117-122]().

### Flow Tracing and Criticality
Once entry points are identified, the system performs a forward Breadth-First Search (BFS) through `CALLS` edges [code_review_graph/flows.py:237-243](). To optimize performance, the system loads a `FlowAdjacency` structure into memory to avoid per-edge SQLite point queries [code_review_graph/graph.py:113-124]().

Each flow is assigned a **Criticality Score** based on:
*   **Depth and Breadth**: The `depth` and total `node_count` of the execution path [code_review_graph/flows.py:344-345]().
*   **Cross-File Impact**: Flows spanning multiple files are scored higher via `file_count` [code_review_graph/flows.py:346-346]().
*   **Security Sensitivity**: Presence of nodes matching security keywords like `vault`, `encrypt`, `session`, or `iam` defined in `_SECURITY_KEYWORDS` [code_review_graph/flows.py:17-17](), [code_review_graph/flows.py:347-348]().

**Sources:** [code_review_graph/flows.py:28-152](), [code_review_graph/flows.py:165-172](), [code_review_graph/flows.py:237-243](), [code_review_graph/flows.py:344-348](), [code_review_graph/graph.py:113-124]().

---

## Code Communities and Clustering

Communities are clusters of highly interrelated code entities. They represent the "modules" or "subsystems" of the codebase as they actually exist in the call graph, rather than just the file system hierarchy.

### The Leiden Algorithm
The system prefers the **Leiden algorithm** (via the `igraph` library) to detect communities [code_review_graph/communities.py:3-4](), [code_review_graph/communities.py:203-206](). It builds an undirected graph where edges are weighted by their semantic strength:

| Edge Kind | Weight |
| :--- | :--- |
| `CALLS` | 1.0 |
| `INHERITS` | 0.8 |
| `IMPLEMENTS` | 0.7 |
| `DEPENDS_ON` | 0.6 |
| `IMPORTS_FROM`| 0.5 |
| `TESTED_BY` | 0.4 |
| `CONTAINS` | 0.3 |

*Source: [code_review_graph/communities.py:45-53]()*

### Fallback: File-Based Grouping
If `igraph` is not installed, the system falls back to grouping nodes by their directory or file stem using `_detect_file_based` [code_review_graph/communities.py:238-239]().

### Community Metrics
For every detected community, the system calculates:
*   **Cohesion**: Computed in an $O(edges)$ pass as `internal_edges / (internal_edges + external_edges)` via `_compute_cohesion_batch` [code_review_graph/communities.py:187-231](). High cohesion indicates a well-encapsulated module.
*   **Dominant Language**: The most frequent programming language among members.
*   **Naming**: Automatically generated names based on common file prefixes (e.g., `auth-login`) or dominant class names (>40% of nodes) [code_review_graph/communities.py:83-121]().

**Sources:** [code_review_graph/communities.py:45-53](), [code_review_graph/communities.py:83-121](), [code_review_graph/communities.py:187-231](), [code_review_graph/communities.py:238-239]().

---

## Technical Data Flow

The following diagram illustrates how raw code entities are transformed into high-level architectural concepts.

### Execution Flow and Community Detection
```mermaid
graph TD
    subgraph "Code Entity Space"
        N1["Function: auth.py::login"]
        N2["Function: db.py::Database.query"]
        N3["Class: db.py::Database"]
        E1["CALLS Edge"]
    end

    subgraph "Analysis Engine"
        EPD["detect_entry_points()"]
        BFS["trace_flows()"]
        LA["detect_communities() (Leiden)"]
    end

    subgraph "Architectural Space"
        Flow1["Execution Flow: login-flow"]
        Comm1["Community: auth-db"]
        Arch["Architecture Overview"]
    end

    N1 --> EPD
    EPD --> BFS
    N1 -- "source" --> E1
    N2 -- "target" --> E1
    E1 --> BFS
    BFS --> Flow1

    N1 --> LA
    N2 --> LA
    N3 --> LA
    LA --> Comm1
    
    Flow1 --> Arch
    Comm1 --> Arch
```
**Sources:** [code_review_graph/flows.py:165-183](), [code_review_graph/flows.py:237-248](), [code_review_graph/communities.py:203-231]().

---

## Architectural Overviews and Wiki Generation

The detected flows and communities power two major outputs: the Architecture Overview and the Documentation Wiki.

### Architecture Overview
This is a structured summary of the system's macro-structure, generated via `get_architecture_overview` [code_review_graph/communities.py:410-411](). It contains:
*   A list of all communities and their primary members.
*   **Cross-Community Edges**: Dependencies between different clusters, highlighting tight coupling [code_review_graph/communities.py:427-438]().
*   **Warnings**: Alerts for low-cohesion communities or excessive cross-community dependencies [code_review_graph/communities.py:448-468]().

### Wiki Generation
The `generate_wiki` function creates a set of Markdown files in a specified directory [code_review_graph/wiki.py:174-191](). Each community gets its own page containing:
1.  **Overview**: Size, cohesion, and dominant language [code_review_graph/wiki.py:55-65]().
2.  **Members Table**: Top 50 functions/classes in the community, excluding `File` nodes [code_review_graph/wiki.py:69-85]().
3.  **Execution Flows**: List of critical flows that pass through any member of this community [code_review_graph/wiki.py:101-124]().
4.  **Dependency Map**: Incoming and outgoing cross-community calls, sorted by frequency [code_review_graph/wiki.py:131-161]().

### Wiki Generation Logic
```mermaid
graph LR
    GS["GraphStore (SQLite)"] --> GC["get_communities()"]
    GC --> WP["_generate_community_page()"]
    GS --> GF["get_flows()"]
    GF --> WP
    WP --> MD["Markdown Files (slug.md)"]
    MD --> Index["index.md"]
```
**Sources:** [code_review_graph/wiki.py:55-161](), [code_review_graph/wiki.py:174-191](), [code_review_graph/communities.py:427-468]().

---

## Post-Processing Pipeline

Flow tracing and community detection are integrated into a shared post-build pipeline that runs after every graph update.

| Step | Function | Purpose |
| :--- | :--- | :--- |
| 1 | `rebuild_fts_index` | Updates the FTS5 search index for the hybrid search engine [code_review_graph/search.py:26-68](). |
| 2 | `trace_flows` | Executes the BFS tracing from detected entry points [code_review_graph/flows.py:237-248](). |
| 3 | `detect_communities` | Clusters the graph using Leiden or file-grouping [code_review_graph/communities.py:203-231](). |
| 4 | `enrich_jedi_calls` | (Python Only) Resolves dynamic method calls to improve flow accuracy [code_review_graph/jedi_resolver.py:27-35](). |

**Sources:** [code_review_graph/search.py:26-68](), [code_review_graph/flows.py:237-248](), [code_review_graph/communities.py:203-231](), [code_review_graph/jedi_resolver.py:27-35]().

---

## Impact on Code Review

Execution flows and communities are critical for the code review workflow. When a file is modified, the system:
1.  **Maps Changes to Nodes**: Identifies which functions or classes overlap with the changed line ranges.
2.  **Identifies Affected Flows**: Uses `get_affected_flows` to determine which execution paths are "at risk" because a node in their path was modified [code_review_graph/flows.py:455-480]().
3.  **Calculates Risk Scores**: Changes are considered higher risk if they affect nodes that are members of many flows or if they bridge multiple communities [code_review_graph/flows.py:344-348]().

**Sources:** [code_review_graph/flows.py:344-348](), [code_review_graph/flows.py:455-480]().

---

# Page: Notebook and Special Format Support

# Notebook and Special Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code_review_graph/parser.py](code_review_graph/parser.py)
- [tests/fixtures/sample.swift](tests/fixtures/sample.swift)
- [tests/fixtures/sample_databricks_export.py](tests/fixtures/sample_databricks_export.py)
- [tests/fixtures/sample_databricks_notebook.ipynb](tests/fixtures/sample_databricks_notebook.ipynb)
- [tests/fixtures/sample_notebook.ipynb](tests/fixtures/sample_notebook.ipynb)
- [tests/test_multilang.py](tests/test_multilang.py)
- [tests/test_notebook.py](tests/test_notebook.py)
- [tests/test_parser.py](tests/test_parser.py)

</details>



The `code-review-graph` system extends beyond standard source code files to support complex formats like Jupyter notebooks, Databricks exports, Vue Single File Components (SFCs), and Solidity smart contracts. This support is achieved through specialized parsing logic that handles multi-language cells, magic commands, and embedded templates while maintaining structural relationships in the knowledge graph.

## Jupyter and Databricks Notebooks

The system treats notebooks as first-class citizens by decomposing them into constituent cells and routing each cell to the appropriate language parser. This allows the graph to capture dependencies across cells (e.g., a function defined in Cell 2 being called in Cell 5) [tests/test_notebook.py:55-60]().

### Cell Abstraction and Routing
Notebooks are processed by converting them into a list of `CellInfo` objects [code_review_graph/parser.py:46-51](). Each `CellInfo` tracks its absolute index within the notebook, its detected language, and its source content [code_review_graph/parser.py:48-50]().

**Language Detection Logic:**
*   **Standard `.ipynb`**: Uses the kernel's default language (typically Python) [tests/test_notebook.py:23-25]().
*   **Databricks Magic Prefixes**: Cells starting with `%python`, `%sql`, or `%r` are routed to their respective parsers [tests/test_notebook.py:169-174]().
*   **Unsupported Cells**: Magic commands like `%scala`, `%md`, and `%sh` are skipped to prevent parsing noise [tests/test_notebook.py:182-189]().
*   **Line Filtering**: Individual lines containing shell commands (`!ls`) or package managers (`%pip`) are filtered out before the source is sent to Tree-sitter [tests/test_notebook.py:69-73]().

### Databricks Export Format (.py)
The parser identifies Databricks `.py` exports by checking for the header `# Databricks notebook source` [tests/fixtures/sample_databricks_export.py:1](). These files are split into cells using the `# COMMAND ----------` delimiter [tests/fixtures/sample_databricks_export.py:9-15]().

**Notebook Processing Flow**
```mermaid
graph TD
    subgraph "InputSpace"
        A[".ipynb File"]
        B[".py Databricks Export"]
    end

    subgraph "ParserLogic:CodeParser"
        C["_parse_notebook"]
        D["_parse_databricks_py_notebook"]
        E["_parse_notebook_cells"]
    end

    subgraph "EntitySpace"
        F["Python Tree-sitter"]
        G["R Tree-sitter"]
        H["SQL Regex Extractor: _SQL_TABLE_RE"]
    end

    A --> C
    B --> D
    C --> E
    D --> E
    E --> F
    E --> G
    E --> H
```
Sources: [code_review_graph/parser.py:46-51](), [tests/test_notebook.py:162-168](), [tests/fixtures/sample_databricks_export.py:1-38]()

## SQL and dbt Table Extraction

For notebooks containing SQL cells or dbt projects, the system employs regex-based extractors to identify data dependencies. This avoids the overhead of a full SQL Tree-sitter grammar while still capturing the "blast radius" of data changes.

### SQL Table Extraction
The `_SQL_TABLE_RE` identifies tables in `FROM`, `JOIN`, `INTO`, `CREATE TABLE`, and `INSERT OVERWRITE` clauses [code_review_graph/parser.py:53-57](). These references are stored as `IMPORTS_FROM` edges in the graph, linking the notebook file to the qualified table name [tests/test_notebook.py:175-180]().

| SQL Pattern | Extracted Target |
| :--- | :--- |
| `SELECT * FROM catalog.schema.table` | `catalog.schema.table` |
| `INSERT INTO target_table VALUES...` | `target_table` |
| `CREATE OR REPLACE VIEW my_view` | `my_view` |
| `SELECT * FROM `my-catalog`.`schema`.`table`` | `my-catalog.schema.table` |
| `INSERT OVERWRITE catalog.schema.tbl` | `catalog.schema.tbl` |

### dbt Model Dependencies
The parser also supports dbt (data build tool) syntax via `_DBT_REF_RE`. It extracts dependencies from `{{ ref('model') }}` and `{{ source('source_name', 'table') }}` calls, enabling the graph to track data lineage within analytics engineering workflows [code_review_graph/parser.py:62-67]().

Sources: [code_review_graph/parser.py:53-67](), [tests/test_notebook.py:112-161]()

## Special Formats: Vue and Solidity

The parser includes specialized mappings for Vue Single File Components (SFCs) and Solidity smart contracts to ensure their unique structures are correctly represented as `Class` and `Function` nodes.

### Vue SFCs
Vue files are mapped to the `vue` language. The parser extracts logic from the `<script>` section, treating the component as a structural container for functions and imports [tests/test_multilang.py:1-2]().

### Solidity Smart Contracts
Solidity parsing maps various contract-specific constructs to the standard graph schema [tests/test_multilang.py:1-2]():
*   **Classes**: `contract_declaration`, `interface_declaration`, `library_declaration`, and `struct_declaration` are all indexed as `Class` nodes.
*   **Functions**: In addition to standard functions, Solidity `event_definition` and `modifier_definition` are handled to identify structural entry points.

**Solidity Entity Mapping**
```mermaid
graph LR
    subgraph "CodeEntities"
        C["contract MyToken"]
        F["function transfer()"]
        M["modifier onlyOwner"]
        E["event Transfer"]
    end

    subgraph "GraphNodeInfo:NodeInfo"
        NC["kind: Class"]
        NF["kind: Function"]
    end

    C --> NC
    F --> NF
    M --> NF
    E --> NF
```
Sources: [tests/test_multilang.py:1-2]()

## Swift and Mobile Support
The parser supports Swift, including modern features like `actor`, `protocol`, and `extension` [tests/fixtures/sample.swift:1-78]().
*   **Protocols**: Mapped to `Class` nodes to allow `INHERITS` edge detection for implementation tracking [tests/fixtures/sample.swift:3-6]().
*   **Actors**: Treated as structural containers similar to classes for concurrency-safe code analysis [tests/fixtures/sample.swift:52-62]().
*   **Extensions**: Parsed to associate extended methods with the original type [tests/fixtures/sample.swift:64-72]().

Sources: [tests/fixtures/sample.swift:1-78]()

## Metadata and Indexing

To ensure that LLMs can accurately locate code within a notebook, the parser attaches `cell_index` to the `extra` dictionary of every `NodeInfo` and `EdgeInfo` generated from a notebook [tests/test_notebook.py:47-53]().

*   **`cell_index`**: The 0-based index of the cell within the notebook [code_review_graph/parser.py:48-48]().
*   **Language Persistence**: The `File` node for an `.ipynb` file typically retains the primary kernel language in its `language` field [tests/test_notebook.py:23-25]().
*   **Cross-Cell Resolution**: Calls to functions defined in previous cells are resolved by treating the notebook as a single execution context, allowing `CALLS` edges to span different `cell_index` values [tests/test_notebook.py:55-60]().

Sources: [code_review_graph/parser.py:46-51](), [tests/test_notebook.py:47-53](), [tests/test_notebook.py:55-60]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code_review_graph/graph.py](code_review_graph/graph.py)
- [code_review_graph/http_origin_guard.py](code_review_graph/http_origin_guard.py)
- [code_review_graph/main.py](code_review_graph/main.py)
- [docs/architecture.md](docs/architecture.md)
- [docs/schema.md](docs/schema.md)
- [tests/test_graph.py](tests/test_graph.py)
- [tests/test_http_origin_guard.py](tests/test_http_origin_guard.py)
- [tests/test_main.py](tests/test_main.py)

</details>



This document provides a technical deep dive into code-review-graph's internal architecture, covering the system's three-tier design, component interactions, and key implementation patterns. It is intended for contributors and advanced users who want to understand how the system works internally.

For user-facing guides on using the system, see [Getting Started](#2). For detailed API documentation of individual tools, see [MCP Tools Reference](#5). For information on specific architectural subsystems, see:
- [System Architecture Overview](#7.1) — High-level architecture: three-tier design (MCP server, core engine, storage), component interactions, and data flow
- [Parser System](#7.2) — Tree-sitter integration: language detection, AST traversal, node/edge extraction, and EXTENSION_TO_LANGUAGE mapping
- [Graph Storage Layer](#7.3) — SQLite database schema: nodes table, edges table, metadata table, indexes, qualified_name as unique identifier, WAL mode, and schema migrations
- [MCP Server Implementation](#7.4) — FastMCP server: stdio transport, tool registration, portable uvx-based configuration, and integration with Claude Code

## Overview

code-review-graph implements a three-tier architecture:

1.  **MCP Server Layer** — `FastMCP`-based server that exposes tools and prompts to MCP clients like Claude Code [code_review_graph/main.py:89-96]().
2.  **Core Engine Layer** — Multi-language parsing via Tree-sitter, impact analysis, and execution flow detection [docs/architecture.md:37-40]().
3.  **Storage Layer** — SQLite database (WAL mode) with NetworkX caching for graph algorithms [code_review_graph/graph.py:185-208]().

The system achieves significant token reduction (6.8x-49x) by transforming traditional "read all files" approaches into targeted graph queries. Instead of sending entire files to the LLM, it constructs a persistent knowledge graph and uses weighted traversal to identify only the relevant blast radius of changes [docs/architecture.md:64-71]().

## Three-Tier Architecture

**System Component Hierarchy**

```mermaid
graph TB
    subgraph "Tier 1: MCP Server Layer [FastMCP]"
        ["FastMCP_mcp"] -- "registers" --> ["build_or_update_graph_tool"]
        ["FastMCP_mcp"] -- "registers" --> ["query_graph_tool"]
        ["FastMCP_mcp"] -- "uses" --> ["stdio_transport"]
    end
    
    subgraph "Tier 2: Core Engine Layer [CodeParser]"
        ["build_or_update_graph_tool"] -- "calls" --> ["build_or_update_graph"]
        ["get_impact_radius_tool"] -- "calls" --> ["get_impact_radius"]
        ["build_or_update_graph"] -- "uses" --> ["CodeParser"]
    end
    
    subgraph "Tier 3: Storage Layer [GraphStore]"
        ["GraphStore"] -- "manages" --> ["sqlite3_conn"]
        ["GraphStore"] -- "caches" --> ["_nxg_cache"]
    end
    
    ["FastMCP_mcp"] --> ["build_or_update_graph_tool"]
    ["CodeParser"] -- "persists_to" --> ["GraphStore"]
    ["get_impact_radius"] -- "queries" --> ["GraphStore"]
```

Sources: [docs/architecture.md:7-47](), [code_review_graph/main.py:89-108](), [code_review_graph/graph.py:185-210]()

### Layer Responsibilities

**Tier 1: MCP Server Layer** — Handles communication with AI clients via the Model Context Protocol (MCP). The server registers ~30 tools and 5 prompts, supporting transport over stdio or localhost HTTP with an `Origin` guard [code_review_graph/main.py:32-64](), [code_review_graph/http_origin_guard.py:128-140]().

**Tier 2: Core Engine Layer** — Implements business logic for graph building, querying, and analysis. Key components include:
*   **Parser System**: Uses Tree-sitter grammars to extract ASTs and identify structural nodes (classes, functions) and edges (calls, inheritance) [docs/architecture.md:95-104]().
*   **Incremental Engine**: Uses VCS metadata to identify changed files and their dependents, updating only affected rows in the database [docs/architecture.md:58-62]().
*   **Analysis Engines**: Handles execution flows, community detection, and risk-scored impact analysis [docs/architecture.md:26-30]().

**Tier 3: Storage Layer** — Manages persistence and caching. The system uses SQLite in WAL mode for concurrent read/write access [code_review_graph/graph.py:196-197](). Data is organized into tables for `nodes`, `edges`, `metadata`, `flows`, and `communities` [code_review_graph/graph.py:74-121](), [docs/architecture.md:74-83]().

## Data Flow Architecture

**End-to-End Data Flow: Source Code to LLM Context**

```mermaid
flowchart LR
    ["Source_Files"] -- "git_ls-files" --> ["File_Collector"]
    ["File_Collector"] -- "parse_file" --> ["CodeParser"]
    ["CodeParser"] -- "extracts" --> ["NodeInfo_EdgeInfo"]
    ["NodeInfo_EdgeInfo"] -- "upsert_node/edge" --> ["GraphStore"]
    ["GraphStore"] -- "INSERT" --> ["nodes_table"]
    
    ["get_impact_radius_tool"] -- "traversal" --> ["GraphStore"]
    ["GraphStore"] -- "NetworkX_Cache" --> ["Impacted_Nodes"]
    ["Impacted_Nodes"] -- "get_review_context" --> ["LLM_Context"]
```

Sources: [docs/architecture.md:49-71](), [code_review_graph/graph.py:74-121](), [code_review_graph/graph.py:208-210]()

### Data Models

The system uses specific node and edge types for structural representation:

**Node Types (`GraphNode`)**:
*   `File`: Source code files (identified by absolute path).
*   `Class`: Classes, structs, interfaces, or modules.
*   `Function`: Functions, methods, or constructors.
*   `Type`: Type definitions.
*   `Test`: Specialized node for test functions [code_review_graph/graph.py:77](), [docs/schema.md:3-61]().

**Edge Types (`GraphEdge`)**:
*   `CALLS`: Function-to-function calls.
*   `IMPORTS_FROM`: Module/file dependencies.
*   `INHERITS` / `IMPLEMENTS`: Class hierarchy.
*   `CONTAINS`: Structural nesting.
*   `TESTED_BY`: Relationship between source and test code [code_review_graph/graph.py:96](), [docs/schema.md:71-152]().

## Core Components

### Graph Storage
The storage layer utilizes `GraphStore` to maintain the structural graph in SQLite [code_review_graph/graph.py:185-188](). It uses `qualified_name` as a unique identifier to resolve references across files. For example, a function is identified as `file_path::function_name` [code_review_graph/graph.py:66-67]().

### CodeParser
The `CodeParser` system leverages Tree-sitter for language-agnostic AST access. It pattern-matches on node types (language-specific mappings) to extract names, parameters, and return types [docs/architecture.md:95-105]().

### Incremental Update System
Instead of full rebuilds, the system uses file hashes and VCS diffs to detect changes. It then performs a "dependency cascade" by finding all files that import the changed files, ensuring the graph remains consistent with minimal re-parsing [docs/architecture.md:58-62]().

## Key Design Patterns

### Qualified Name System
Nodes are uniquely identified by a `qualified_name`. This allows the system to resolve references even when multiple files contain functions with the same name.
*   **Files**: Absolute path (e.g., `/repo/src/auth.py`).
*   **Methods**: `file_path::ClassName.method_name` [docs/architecture.md:91-93]().
*   **Windows Compatibility**: The system POSIX-normalizes path components in qualified names to ensure cross-platform consistency [code_review_graph/graph.py:57-67]().

### Impact Analysis Algorithm
The system performs a traversal from "seed nodes" (nodes within changed files). It follows forward and reverse edges up to a configurable depth, using weighted scores (edge kind weight × depth decay) rather than a plain BFS [docs/architecture.md:64-71]().

## Performance Characteristics

| Operation | Complexity | Implementation |
| :--- | :--- | :--- |
| **Node Lookup** | O(1) | SQLite index `idx_nodes_qualified` [code_review_graph/graph.py:114]() |
| **Impact Analysis** | O(V + E) | NetworkX `_nxg_cache` traversal [code_review_graph/graph.py:208]() |
| **Update** | O(Δ Files) | Incremental hash-based update [docs/architecture.md:58-62]() |
| **Search** | O(log N) | FTS5 Full-Text Search on virtual tables [docs/architecture.md:82]() |

Sources: [code_review_graph/graph.py:112-120](), [docs/architecture.md:72-87]()

---

# Page: System Architecture Overview

# System Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [code_review_graph/http_origin_guard.py](code_review_graph/http_origin_guard.py)
- [code_review_graph/main.py](code_review_graph/main.py)
- [diagrams/generate_diagrams.py](diagrams/generate_diagrams.py)
- [docs/architecture.md](docs/architecture.md)
- [docs/schema.md](docs/schema.md)
- [tests/test_http_origin_guard.py](tests/test_http_origin_guard.py)
- [tests/test_main.py](tests/test_main.py)

</details>



## Purpose and Scope

This document provides a technical overview of the `code-review-graph` system architecture. It explains the three-tier design (MCP server, core engine, storage), component interactions, and data flow from source code parsing to query execution. 

The architecture is specifically designed to reduce LLM token usage by 6.8x-49x through graph-based code analysis, achieving high performance even on large repositories [CLAUDE.md:5-13](), [docs/architecture.md:5-6]().

---

## High-Level Architecture

The system implements a three-tier architecture that transforms source code into a queryable knowledge graph optimized for token-efficient code reviews.

### Three-Tier Design

```mermaid
graph TB
    subgraph Tier1["Tier 1: Integration Layer (MCP/CLI)"]
        Claude["Claude Code / Cursor / CLI"]
        CLI["CLI Entry Point<br/>(code_review_graph/cli.py)"]
        MCPServer["FastMCP Server<br/>code_review_graph/main.py"]
    end
    
    subgraph Tier2["Tier 2: Core Engine (Logic)"]
        BuildEngine["Build Engine<br/>incremental.py / parser.py"]
        QueryEngine["Query Engine<br/>graph.py / search.py"]
        PostProcess["Post-Processor<br/>flows.py / communities.py"]
        ContextGen["Context Generator<br/>hints.py / tools/"]
    end
    
    subgraph Tier3["Tier 3: Storage Layer (Data)"]
        GraphStore["GraphStore<br/>graph.py"]
        SQLite["SQLite Database<br/>graph.db (WAL mode)"]
        FTS5["FTS5 Virtual Table<br/>nodes_fts"]
        EmbedStore["EmbeddingStore<br/>embeddings.py"]
    end
    
    Claude -->|"stdio transport"| MCPServer
    CLI --> BuildEngine
    MCPServer --> QueryEngine & ContextGen & PostProcess
    
    BuildEngine --> GraphStore
    QueryEngine --> GraphStore
    PostProcess --> GraphStore
    ContextGen --> GraphStore
    
    GraphStore --> SQLite
    SQLite --> FTS5
    QueryEngine --> EmbedStore
```

**Sources:** [docs/architecture.md:9-47](), [CLAUDE.md:15-39](), [code_review_graph/main.py:89-96]()

| Tier | Responsibility | Key Classes/Functions |
|------|---------------|-------------|
| **Integration** | User interaction, MCP protocol, CLI commands | `FastMCP` [code_review_graph/main.py:89](), `cli.py` [CLAUDE.md:26]() |
| **Core Engine** | Parsing, graph building, impact analysis, flow detection | `CodeParser.parse_file` [docs/architecture.md:53](), `get_impact_radius` [docs/architecture.md:66]() |
| **Storage** | Persistence, full-text search, community data | `GraphStore` [docs/architecture.md:55](), `SQLite DB` [docs/architecture.md:72-87]() |

---

## Component Map

### MCP Server and Tool Registration

The system uses `FastMCP` to expose a suite of tools for graph management, querying, and impact analysis. These tools are registered to handle requests from MCP clients like Claude Code [code_review_graph/main.py:89-96](). Heavy operations are offloaded to background threads using `asyncio.to_thread` to keep the MCP event loop responsive [code_review_graph/main.py:115-120](), [tests/test_main.py:150-156]().

```mermaid
graph LR
    subgraph MCPServerProcess["MCP Server (FastMCP)"]
        T1["build_or_update_graph_tool"]
        T2["get_impact_radius_tool"]
        T3["get_review_context_tool"]
        T4["query_graph_tool"]
        T5["detect_changes_tool"]
    end
    
    subgraph ToolImplementations["Core Logic"]
        build["incremental.py / parser.py"]
        impact["graph.py (BFS)"]
        review["hints.py / tools/"]
        query["graph.py (SQL/FTS5)"]
        changes["changes.py / git diff"]
    end
    
    T1 --> build
    T2 --> impact
    T3 --> review
    T4 --> query
    T5 --> changes
```

**Sources:** [code_review_graph/main.py:99-108](), [code_review_graph/main.py:151-164](), [CLAUDE.md:21-34]()

---

## Data Flow Architecture

### From Source Code to Graph Storage

The system uses Tree-sitter to extract AST nodes and edges, persisting them into a structured SQLite schema with incremental updates based on file hashes [docs/architecture.md:51-56]().

```mermaid
flowchart TD
    SourceFiles["Source Files<br/>(.py, .ts, .go, .rs, .vue)"]
    
    GitDiff["VCS Change Detection<br/>git ls-files / diff"]
    
    Parser["Tree-sitter Parser<br/>CodeParser.parse_file()"]
    
    NodeInfo["NodeInfo<br/>(Qualified Name)"]
    EdgeInfo["EdgeInfo<br/>(CALLS, IMPORTS_FROM, INHERITS)"]
    
    GraphStoreWrite["GraphStore.store_file_nodes_edges()"]
    
    SQLite["SQLite DB<br/>(.code-review-graph/graph.db)"]
    
    SourceFiles --> GitDiff
    GitDiff --> Parser
    Parser --> NodeInfo & EdgeInfo
    NodeInfo & EdgeInfo --> GraphStoreWrite
    GraphStoreWrite --> SQLite
```

**Sources:** [docs/architecture.md:51-62](), [CLAUDE.md:18-23](), [docs/architecture.md:74-85]()

### Bridge: Natural Language to Code Entity Space

This flow illustrates how a natural language request from a user is mapped to specific code entities using the system's internal identifiers (`qualified_names`).

```mermaid
flowchart LR
    subgraph NL_Space["Natural Language Space"]
        UserReq["'What is the impact of changing auth.py?'"]
    end

    subgraph Logic_Bridge["MCP Tool Logic"]
        Search["semantic_search_nodes_tool()"]
        Impact["get_impact_radius_tool()"]
    end

    subgraph Entity_Space["Code Entity Space (SQLite)"]
        QName["/repo/src/auth.py"]
        BFS["graph.py::get_impact_radius (BFS)"]
        NodesTable["nodes table lookup"]
        Result["Impacted Callers + Dependents"]
    end

    UserReq --> Search
    Search --> QName
    QName --> Impact
    Impact --> BFS
    BFS --> NodesTable
    NodesTable --> Result
```

**Sources:** [docs/architecture.md:64-71](), [docs/architecture.md:111-121](), [docs/architecture.md:90-94]()

---

## Core Components

### GraphStore: SQLite Backend

The `GraphStore` manages the persistence layer. It utilizes SQLite's WAL (Write-Ahead Logging) mode to allow concurrent read access during graph updates [docs/architecture.md:88](), [CLAUDE.md:44-45]().

**Key Schema Entities:**
- **nodes**: Stores metadata like `kind`, `qualified_name`, and `file_path` [docs/architecture.md:76]().
- **edges**: Stores relationships like `source_qualified` and `target_qualified` [docs/architecture.md:77]().
- **flows**: Stores execution paths from entry points [docs/architecture.md:79]().
- **communities**: Clusters related nodes via the Leiden algorithm [docs/architecture.md:81]().
- **nodes_fts**: FTS5 virtual table for full-text search on signatures and names [docs/architecture.md:82]().

**Sources:** [docs/architecture.md:74-85](), [CLAUDE.md:20-31]()

### Advanced Analysis: Flows and Communities

The system adds semantic layers to the structural graph through post-processing:
- **Execution Flows**: Traces call chains from entry points (API handlers, CLI commands) and assigns criticality scores [docs/architecture.md:79-80](), [CLAUDE.md:27]().
- **Communities**: Clusters related code entities into modules using the Leiden algorithm to identify high-level architecture [docs/architecture.md:81-82](), [CLAUDE.md:28]().

**Sources:** [docs/architecture.md:79-82](), [CLAUDE.md:27-28]()

### Token Optimization: Context Generation

The system includes a dedicated module for generating compact review context. This provides real-time feedback on how much of the LLM context window is being preserved [CLAUDE.md:7-13](), [docs/architecture.md:64-71]().

```mermaid
sequenceDiagram
    participant LLM as MCP Client
    participant Tool as get_review_context_tool
    participant Hints as hints.py
    participant Store as GraphStore

    LLM->>Tool: request context for PR
    Tool->>Store: get impacted nodes
    Store-->>Tool: [NodeA, NodeB, NodeC]
    Tool->>Hints: generate_review_hints(impact_radius)
    Hints-->>Tool: Review guidance (coverage gaps, etc.)
    Tool-->>LLM: Structured Context (~800 tokens)
```

**Sources:** [CLAUDE.md:7-13](), [docs/architecture.md:64-71](), [CLAUDE.md:32]()

---

## Performance and Scaling

### Incremental Engine
The system achieves high performance by using file hash checks and dependency tracking to re-parse only changed files and their immediate dependents [docs/architecture.md:58-62](), [CLAUDE.md:23]().

### Search and Persistence
- **FTS5**: High-performance keyword search on code symbols [docs/architecture.md:82-83]().
- **Vector Search**: Optional embeddings for semantic discovery, typically using `sentence-transformers` (all-MiniLM-L6-v2) [CLAUDE.md:24-29]().
- **WAL Mode**: Ensures the MCP server can read the graph while the incremental engine or background daemon is writing [docs/architecture.md:88](), [CLAUDE.md:44]().

**Sources:** [docs/architecture.md:58-62](), [docs/architecture.md:82-88](), [CLAUDE.md:24-29]()

---

# Page: Parser System

# Parser System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code_review_graph/parser.py](code_review_graph/parser.py)
- [code_review_graph/scoped_resolver.py](code_review_graph/scoped_resolver.py)
- [code_review_graph/tsconfig_resolver.py](code_review_graph/tsconfig_resolver.py)
- [tests/fixtures/sample.swift](tests/fixtures/sample.swift)
- [tests/test_multilang.py](tests/test_multilang.py)
- [tests/test_parser.py](tests/test_parser.py)
- [tests/test_php_scoped_calls.py](tests/test_php_scoped_calls.py)
- [tests/test_rust_scoped_calls.py](tests/test_rust_scoped_calls.py)
- [tests/test_tsconfig_resolver.py](tests/test_tsconfig_resolver.py)

</details>



## Purpose and Scope

The Parser System is responsible for transforming source code files into structured graph entities (nodes and edges) using Tree-sitter-based AST analysis. This system supports over 30 languages, including specialized formats like Jupyter Notebooks, Vue Single File Components (SFCs), Solidity smart contracts, and SystemVerilog.

The system handles language detection (via extensions and shebangs), AST traversal, qualified name generation, and relationship extraction (calls, imports, inheritance, and references).

**Sources:** [code_review_graph/parser.py:1-5]()

---

## Architecture Overview

The parser system is built around the `CodeParser` class, which orchestrates the lifecycle of a single file's transformation into graph data. It leverages Tree-sitter for multi-language support and integrates specialized resolvers for post-build enrichment.

### Parser System Architecture

Title: Parser System Architecture
```mermaid
graph TB
    subgraph "Entry Point"
        ParseFile["CodeParser.parse_file(path)"]
    end
    
    subgraph "Language Processing"
        DetectLang["detect_language(path)"]
        GetParser["_get_parser(language)"]
        NotebookProc["_parse_notebook(source)"]
    end
    
    subgraph "AST Extraction Logic"
        ExtractTree["_extract_from_tree(...)"]
        Qualify["_qualify(name, path, parent)"]
        GetName["_get_name(node, lang, kind)"]
        GetBases["_get_bases(node, lang, source)"]
        ExtractImport["_extract_import(node, lang, source)"]
    end
    
    subgraph "Language-Specific Logic"
        PyScope["_PythonScopeBindingVisitor"]
        PyStatic["_python_static_truth"]
        TSResolve["TsconfigResolver.resolve_alias"]
    end
    
    subgraph "Data Output"
        NodeInfo["NodeInfo (Class, Function, File, etc.)"]
        EdgeInfo["EdgeInfo (CALLS, IMPORTS_FROM, etc.)"]
    end
    
    ParseFile --> DetectLang
    ParseFile --> GetParser
    ParseFile --> NotebookProc
    ParseFile --> ExtractTree
    ExtractTree --> Qualify
    ExtractTree --> GetName
    ExtractTree --> GetBases
    ExtractTree --> ExtractImport
    ExtractImport --> TSResolve
    ExtractImport --> PyScope
    ExtractTree --> PyStatic
    ExtractTree --> NodeInfo
    ExtractTree --> EdgeInfo
```

**Sources:** [code_review_graph/parser.py:97-131](), [code_review_graph/parser.py:161-202](), [code_review_graph/tsconfig_resolver.py:34-44]()

---

## Language Detection and Support

The parser maps file extensions to Tree-sitter language identifiers. If an extension is missing (common in Unix scripts), the parser inspects the "shebang" line (e.g., `#!/bin/bash`).

### Shebang Detection
The `detect_language` method reads the first line of extension-less files to identify the interpreter. It handles direct paths (`/bin/bash`), `env` wrappers (`/usr/bin/env python3`), and Linux `-S` flags for ESM tools.

| Interpreter | Resolved Language |
|-------------|-------------------|
| `bash`, `sh`| `bash`            |
| `python`, `python3` | `python`  |
| `node`      | `javascript`      |
| `ruby`      | `ruby`            |
| `perl`      | `perl`            |

**Sources:** [tests/test_parser.py:34-98](), [code_review_graph/parser.py:1-5]()

---

## Data Models

The parser produces two primary data structures used to populate the `GraphStore`.

### NodeInfo
Represents a structural code entity.
- `kind`: `File`, `Class`, `Function`, `Type`, `Test`.
- `name`: The identifier (e.g., `UserService`).
- `file_path`: Absolute path to the source file.
- `parent_name`: Enclosing class or module for scoping.
- `is_test`: Boolean determined by `_is_test_function`.

### EdgeInfo
Represents a relationship between nodes.
- `kind`: `CALLS`, `IMPORTS_FROM`, `INHERITS`, `IMPLEMENTS`, `CONTAINS`, `TESTED_BY`, `REFERENCES`.
- `source` / `target`: Qualified names of the participants.

**Sources:** [code_review_graph/parser.py:46-51](), [tests/test_multilang.py:55-63]()

---

## The Extraction Pipeline

The core logic walks the Tree-sitter AST to map code constructs to graph entities.

### Code Entity Space Mapping (Go, Rust, and PHP)

This diagram illustrates how specific code constructs are mapped to graph entities, highlighting specialized handling for Go method receivers, Rust test attributes, and PHP scoped calls.

Title: Multi-Lang Code to Entity Space Mapping
```mermaid
graph LR
    subgraph "Natural Language / Code Space"
        GoMethod["func (r *InMemoryRepo) Save(u User)"]
        RustTest["#[test] fn new_repo_is_empty()"]
        PHPScoped["Mailer::dispatch($x)"]
    end

    subgraph "Code Entity Space (Graph Nodes/Edges)"
        NodeGoFunc["NodeInfo(kind='Function', name='Save', parent_name='InMemoryRepo')"]
        EdgeGoContains["EdgeInfo(kind='CONTAINS', source='...::InMemoryRepo', target='...::InMemoryRepo.Save')"]
        NodeRustTest["NodeInfo(kind='Test', name='new_repo_is_empty', is_test=True)"]
        EdgePHPCall["EdgeInfo(kind='CALLS', target='Mailer::dispatch', confidence_tier='EXTRACTED')"]
    end

    GoMethod --> NodeGoFunc
    GoMethod --> EdgeGoContains
    RustTest --> NodeRustTest
    PHPScoped --> EdgePHPCall
```

**Sources:** [tests/test_multilang.py:47-84](), [tests/test_multilang.py:116-121](), [tests/test_php_scoped_calls.py:1-8]()

---

## Specialized Parsing Logic

### Python Static Analysis
The parser includes specialized visitors to handle Python's dynamic nature:
- `_PythonScopeBindingVisitor`: Collects names bound in a lexical scope (assignments, imports, function/class defs). [code_review_graph/parser.py:97-131]()
- `_python_static_truth`: Evaluates a small constant subset of expressions (e.g., `typing.TYPE_CHECKING`) to identify unreachable code blocks that should not generate edges. [code_review_graph/parser.py:161-202]()

### Scoped and Receiver Resolution
For languages like PHP, Rust, and C#, static or scoped calls (e.g., `Type::method()`) are initially extracted as raw strings. The `scoped_resolver.py` module runs post-build to resolve these to canonical qualified names.

- **PHP/C# Receiver Scope**: The parser records local variable types in `extra.receiver_scope` (e.g., from `$x = new Calculator()`) to resolve instance calls like `$x->add()`. [code_review_graph/scoped_resolver.py:11-25]()
- **Rust Scoped Calls**: Resolves `Self::method()` to the enclosing type and `Type::new()` to the corresponding implementation. [code_review_graph/scoped_resolver.py:52-58](), [tests/test_rust_scoped_calls.py:92-114]()

### TypeScript Path Alias Resolution
The `TsconfigResolver` handles `tsconfig.json` and `jsconfig.json` path aliases (e.g., `@/` -> `src/`).
- **Resolution**: Walks up the directory tree to find the nearest config, supports `extends` chains, and strips JSONC comments. [code_review_graph/tsconfig_resolver.py:74-105](), [code_review_graph/tsconfig_resolver.py:111-153]()
- **Precedence**: `tsconfig.json` takes precedence over `jsconfig.json` in the same directory. [code_review_graph/tsconfig_resolver.py:24-31](), [tests/test_tsconfig_resolver.py:88-106]()

---

## Data Enrichment and Tool Integration

The parser system provides utility functions to enrich standard tool outputs with structural context.

### Enrichment Data Flow

Title: Tool Call Enrichment Flow
```mermaid
graph TD
    subgraph "Claude Code Tool Call"
        GrepCall["Grep(pattern='parse_file')"]
        ReadCall["Read(file='parser.py')"]
    end

    subgraph "Enrichment Engine (scoped_resolver.py & parser.py)"
        Resolve["resolve_scoped_calls()"]
        Qualify["_qualify()"]
    end

    subgraph "Graph Store"
        Nodes["Nodes Table"]
        Edges["Edges Table"]
    end

    GrepCall --> Resolve
    Resolve --> Edges
    ReadCall --> Qualify
    Qualify --> Nodes
    Edges --> Context["[code-review-graph] Context: Callers, Tests, Flows"]
    Nodes --> Context
```

**Sources:** [code_review_graph/scoped_resolver.py:27-30](), [code_review_graph/parser.py:1-5](), [tests/test_php_scoped_calls.py:80-125]()

### Key Resolution Mechanisms
- `resolve_scoped_calls`: Rewrites `Class::method` targets to canonical qualified names, tagging them as `confidence_tier = INFERRED`. [code_review_graph/scoped_resolver.py:44-45](), [tests/test_rust_scoped_calls.py:66-90]()
- `_is_unresolved_scoped_target`: Distinguishes between raw extraction strings and fully qualified node keys. [code_review_graph/scoped_resolver.py:162-172]()

**Sources:** [code_review_graph/scoped_resolver.py:44-45](), [code_review_graph/scoped_resolver.py:162-172](), [tests/test_php_scoped_calls.py:154-193]()

---

# Page: Graph Storage Layer

# Graph Storage Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code-review-graph-vscode/src/backend/sqlite.ts](code-review-graph-vscode/src/backend/sqlite.ts)
- [code_review_graph/graph.py](code_review_graph/graph.py)
- [code_review_graph/migrations.py](code_review_graph/migrations.py)
- [tests/test_graph.py](tests/test_graph.py)
- [tests/test_migrations.py](tests/test_migrations.py)

</details>



## Purpose and Scope

The Graph Storage Layer provides persistent storage for the code knowledge graph using SQLite as the backing database. It manages the schema, data models, and all read/write operations for nodes (code entities) and edges (relationships). This layer implements the core storage abstractions that enable fast graph queries, impact analysis, and incremental updates.

For information about how nodes and edges are extracted from source code, see [Parser System](7.2). For details on how the MCP server exposes these storage capabilities, see [MCP Server Implementation](7.4). For query patterns and tools, see [Query Tools](5.2) and [Impact Analysis Tools](5.3).

## Storage Architecture Overview

The `GraphStore` class serves as the primary interface for the storage layer, orchestrating interactions between the SQLite database, the NetworkX in-memory cache, and the schema migration system.

Title: GraphStore Internal Architecture
```mermaid
graph TB
    subgraph "GraphStore Class [code_review_graph/graph.py:185]"
        Init["__init__()<br/>[line 188]"]
        Schema["_init_schema()<br/>[line 217]"]
        Cache["_nxg_cache: nx.DiGraph<br/>[line 208]"]
        Conn["_conn: sqlite3.Connection<br/>WAL mode, [line 191]"]
    end
    
    subgraph "SQLite Database (.code-review-graph/graph.db)"
        NodesTable["nodes table<br/>qualified_name UNIQUE<br/>[lines 75-92]"]
        EdgesTable["edges table<br/>source/target refs<br/>[lines 94-105]"]
        MetaTable["metadata table<br/>key/value pairs<br/>[lines 107-110]"]
        FtsTable["nodes_fts<br/>FTS5 Search<br/>[migrations.py:151]"]
        Indexes["9 indexes<br/>[lines 112-120]"]
    end
    
    subgraph "Data Models [code_review_graph/graph.py]"
        GraphNode["GraphNode dataclass<br/>[lines 125-140]"]
        GraphEdge["GraphEdge dataclass<br/>[lines 143-152]"]
        GraphStats["GraphStats dataclass<br/>[lines 170-178]"]
    end
    
    subgraph "Write Operations [code_review_graph/graph.py]"
        UpsertNode["upsert_node()"]
        UpsertEdge["upsert_edge()"]
        StoreFile["store_file_nodes_edges()"]
        RemoveFile["remove_file_data()"]
    end
    
    subgraph "Read Operations [code_review_graph/graph.py]"
        GetNode["get_node()"]
        GetNodesByFile["get_nodes_by_file()"]
        GetEdgesBySource["get_edges_by_source()"]
        SearchNodes["search_nodes_fts()"]
    end
    
    subgraph "Graph Traversal [code_review_graph/graph.py]"
        BuildNX["_build_networkx_graph()"]
        ImpactRadius["get_impact_radius()"]
    end
    
    Init --> Schema
    Schema --> NodesTable
    Schema --> EdgesTable
    Schema --> MetaTable
    Schema --> Indexes
    
    Init --> Conn
    Conn --> NodesTable
    Conn --> EdgesTable
    
    UpsertNode --> NodesTable
    UpsertEdge --> EdgesTable
    StoreFile --> UpsertNode
    StoreFile --> UpsertEdge
    RemoveFile --> NodesTable
    RemoveFile --> EdgesTable
    
    GetNode --> NodesTable
    GetNodesByFile --> NodesTable
    SearchNodes --> FtsTable
    
    BuildNX --> EdgesTable
    BuildNX --> Cache
    ImpactRadius --> BuildNX
    
    NodesTable --> GraphNode
    EdgesTable --> GraphEdge
```

Sources: [code_review_graph/graph.py:74-121](), [code_review_graph/graph.py:125-220](), [code_review_graph/migrations.py:149-158]()

## Database Schema

### Schema Overview

The storage layer uses a normalized schema for entities and relationships, supplemented by a metadata table for state and FTS5 for search.

Title: Database Schema ERD
```mermaid
erDiagram
    nodes ||--o{ edges : "source_qualified"
    nodes ||--o{ edges : "target_qualified"
    nodes ||--o| nodes_fts : "rowid=id"
    flows ||--o{ flow_memberships : "flow_id"
    nodes ||--o{ flow_memberships : "node_id"
    communities ||--o{ nodes : "community_id"
    community_summaries ||--|| communities : "community_id"
    flow_snapshots ||--|| flows : "flow_id"
    risk_index ||--|| nodes : "node_id"
    
    nodes {
        INTEGER id PK
        TEXT kind "File|Class|Function|Type|Test"
        TEXT name
        TEXT qualified_name UK
        TEXT file_path
        INTEGER line_start
        INTEGER line_end
        TEXT language
        TEXT parent_name
        TEXT params
        TEXT return_type
        TEXT modifiers
        INTEGER is_test
        TEXT file_hash
        TEXT signature "Added v2"
        INTEGER community_id "Added v4"
        TEXT extra "JSON"
        REAL updated_at
    }
    
    edges {
        INTEGER id PK
        TEXT kind "CALLS|IMPORTS|..."
        TEXT source_qualified FK
        TEXT target_qualified FK
        TEXT file_path
        INTEGER line
        TEXT extra "JSON"
        REAL updated_at
    }
    
    metadata {
        TEXT key PK
        TEXT value
    }

    flows {
        INTEGER id PK
        TEXT name
        INTEGER entry_point_id
        INTEGER depth
        REAL criticality
    }

    community_summaries {
        INTEGER community_id PK
        TEXT purpose
        TEXT key_symbols "JSON"
    }
```

Sources: [code_review_graph/graph.py:74-121](), [code_review_graph/migrations.py:74-200]()

### Core Tables

| Table | Purpose | Key Columns |
|-------|---------|-------------|
| `nodes` | Code entities (files, classes, functions). | `qualified_name` (Unique identifier) [line 79] |
| `edges` | Directed relationships (calls, imports, inherits). | `source_qualified`, `target_qualified` [lines 97-98] |
| `metadata` | System state (schema version, last build type). | `key`, `value` [lines 107-110] |
| `flows` | Execution flows detected from entry points. | `entry_point_id`, `criticality` [migrations.py:84-96] |
| `communities` | Clustered code groups via Leiden algorithm. | `id`, `cohesion`, `level` [migrations.py:120-131] |
| `nodes_fts` | Virtual table for fast full-text search. | `name`, `qualified_name`, `signature` [migrations.py:151-157] |
| `community_summaries` | Pre-computed LLM-friendly descriptions of code clusters. | `community_id`, `purpose` [migrations.py:163-172] |
| `flow_snapshots` | Flattened views of execution paths for context injection. | `flow_id`, `critical_path` [migrations.py:175-185] |
| `risk_index` | Security and maintenance risk scores per node. | `node_id`, `risk_score` [migrations.py:188-198] |

Sources: [code_review_graph/graph.py:74-121](), [code_review_graph/migrations.py:83-200]()

### Indexes

The system maintains several indexes to optimize query performance, particularly for graph traversal and incremental updates:

```sql
CREATE INDEX IF NOT EXISTS idx_nodes_file ON nodes(file_path);
CREATE INDEX IF NOT EXISTS idx_nodes_kind ON nodes(kind);
CREATE INDEX IF NOT EXISTS idx_nodes_qualified ON nodes(qualified_name);
CREATE INDEX IF NOT EXISTS idx_edges_source ON edges(source_qualified);
CREATE INDEX IF NOT EXISTS idx_edges_target ON edges(target_qualified);
CREATE INDEX IF NOT EXISTS idx_edges_kind ON edges(kind);
CREATE INDEX IF NOT EXISTS idx_edges_target_kind ON edges(target_qualified, kind);
CREATE INDEX IF NOT EXISTS idx_edges_source_kind ON edges(source_qualified, kind);
CREATE INDEX IF NOT EXISTS idx_edges_file ON edges(file_path);
```

Sources: [code_review_graph/graph.py:112-120]()

## Qualified Name System

The `qualified_name` is a hierarchical string that uniquely identifies each node across the entire codebase. It is the primary key for logic operations and the unique identifier for edges.

### Format and Generation

The name is generated by `_make_qualified()` (referenced in `parser.py` logic):

1. **File nodes**: Use the relative `file_path`.
2. **Top-level entities**: `<file_path>::<name>`
3. **Nested entities**: `<file_path>::<parent_name>.<name>`

Example: `src/auth.py::AuthManager.login`

The system includes a `_bridge_qualified_name` utility to handle POSIX normalization of file paths within qualified names, ensuring Windows-native paths find the correct POSIX-keyed rows [code_review_graph/graph.py:57-67]().

Sources: [code_review_graph/graph.py:57-67](), [tests/test_graph.py:76-95]()

## Schema Migrations

The codebase implements an idempotent migration framework in `code_review_graph/migrations.py` to manage schema evolution.

### Migration Registry

Migrations are registered in the `MIGRATIONS` dictionary and executed in sequence:

| Version | Change | Implementation |
|---------|--------|----------------|
| v2 | Add `signature` column to `nodes`. | `_migrate_v2` [line 74] |
| v3 | Create `flows` and `flow_memberships` tables. | `_migrate_v3` [line 82] |
| v4 | Create `communities` table; add `community_id` to `nodes`. | `_migrate_v4` [line 118] |
| v5 | Create `nodes_fts` FTS5 virtual table for search. | `_migrate_v5` [line 148] |
| v6 | Add pre-computed summary tables (`community_summaries`, `flow_snapshots`, `risk_index`). | `_migrate_v6` [line 161] |
| v7 | Add compound indexes for edge lookups. | `_migrate_v7` [line 204] |

The `run_migrations()` function handles the execution within individual transactions, updating the `schema_version` in the `metadata` table upon success [code_review_graph/migrations.py:228-241]().

Sources: [code_review_graph/migrations.py:74-210](), [code_review_graph/migrations.py:228-241]()

## GraphStore Implementation

### Connection and WAL Mode

The `GraphStore` initializes a SQLite connection with Write-Ahead Logging (WAL) enabled to allow concurrent reads while writes are in progress. It also disables implicit transactions by setting `isolation_level=None` to handle manual transaction management safely [code_review_graph/graph.py:193]().

```python
self._conn = sqlite3.connect(
    str(self.db_path), timeout=30, check_same_thread=False,
    isolation_level=None,  # Disable implicit transactions (#135)
)
self._conn.execute("PRAGMA journal_mode=WAL")
self._conn.execute("PRAGMA busy_timeout=5000")
```

Sources: [code_review_graph/graph.py:191-197]()

### Write Path: Atomic File Updates

To maintain consistency during incremental updates, `store_file_nodes_edges()` performs an atomic replacement of data associated with a specific file. The `remove_file_data()` method is used to clear existing entries for a file before inserting new ones [tests/test_graph.py:128-140]().

The system also provides `remove_file_permanently()` which handles cascading deletions of references and related embeddings [tests/test_graph.py:141-195]().

Sources: [code_review_graph/graph.py:208-210](), [tests/test_graph.py:128-195]()

### Read Path: NetworkX Caching

For complex graph traversals like impact radius calculations, `GraphStore` uses an in-memory NetworkX cache to avoid recursive SQL queries.

Title: Impact Radius Traversal Flow
```mermaid
graph LR
    subgraph "GraphStore Read Path [code_review_graph/graph.py]"
        Start["get_impact_radius()"]
        CacheCheck{"Cache valid?"}
        Build["_build_networkx_graph()"]
        BFS["NetworkX BFS"]
        Result["Impacted Nodes"]
    end
    
    Start --> CacheCheck
    CacheCheck -- No --> Build
    Build --> BFS
    CacheCheck -- Yes --> BFS
    BFS --> Result
```

The cache is lazily initialized and protected by a `_cache_lock` to ensure thread safety during rebuilds [code_review_graph/graph.py:209]().

Sources: [code_review_graph/graph.py:208-210](), [tests/test_graph.py:112-127]()

## VS Code Integration

The VS Code extension uses a TypeScript-based `SqliteReader` to perform read-only queries on the database created by the Python backend. It specifically checks for schema compatibility using the `schema_version` in the `metadata` table [code-review-graph-vscode/src/backend/sqlite.ts:208-220]().

```typescript
// Must match LATEST_VERSION in code_review_graph/migrations.py
const SUPPORTED_SCHEMA_VERSION = 9;
if (!isNaN(version) && version > SUPPORTED_SCHEMA_VERSION) {
  return `Database was created with a newer version (schema v${version}). Update the extension.`;
}
```

Sources: [code-review-graph-vscode/src/backend/sqlite.ts:160-226]()

---

# Page: MCP Server Implementation

# MCP Server Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code_review_graph/http_origin_guard.py](code_review_graph/http_origin_guard.py)
- [code_review_graph/main.py](code_review_graph/main.py)
- [code_review_graph/prompts.py](code_review_graph/prompts.py)
- [tests/test_http_origin_guard.py](tests/test_http_origin_guard.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_prompts.py](tests/test_prompts.py)

</details>



This document explains the FastMCP-based server implementation that exposes `code-review-graph` functionality to Claude Code and other MCP clients. It covers the server architecture, tool registration, stdio transport, and portable configuration system.

The server acts as the primary interface between high-level LLM-driven workflows (like PR reviews) and the low-level graph analysis engine.

## Server Architecture

The MCP server is implemented in [code_review_graph/main.py:1-600]() using the **FastMCP** framework. The server operates as a process that communicates with MCP clients primarily using JSON-RPC over stdio, with an optional HTTP transport for local development [code_review_graph/main.py:3-9]().

### Core Server Instance

The server is initialized as a single `FastMCP` instance in the entry point file:

```python
mcp = FastMCP(
    "code-review-graph",
    instructions=(
        "Persistent incremental knowledge graph for token-efficient, "
        "context-aware code reviews. Parses your codebase with Tree-sitter, "
        "builds a structural graph, and provides smart impact analysis."
    ),
)
```
[code_review_graph/main.py:89-96]()

This instance is configured with:
- **Name**: `"code-review-graph"` - identifies the server in MCP communications [code_review_graph/main.py:90]().
- **Instructions**: High-level system prompt that informs LLMs about the server's capabilities and value proposition [code_review_graph/main.py:91-95]().
- **Transport**: Standard I/O (stdio) by default, which is thread-safe for single-threaded MCP interactions [code_review_graph/main.py:68-70]().

### Component Interaction Diagram

This diagram bridges the Natural Language space (Client requests) to the Code Entity space (Server implementation).

Title: "MCP Server Process and Component Interaction"
```mermaid
graph TB
    subgraph "Natural_Language_Space[Claude Code / Client]"
        Client["MCP Client"]
        Skills["'Skills' Layer<br/>(review-delta, build-graph)"]
    end
    
    subgraph "Code_Entity_Space[MCP Server Process]"
        Entry["main.py::mcp"]
        FastMCPInstance["FastMCP('code-review-graph')"]
        StdioTransport["stdio Transport"]
        
        subgraph "ToolRegistry[main.py]"
            T1["@mcp.tool()<br/>build_or_update_graph_tool"]
            T2["@mcp.tool()<br/>get_minimal_context_tool"]
            T3["@mcp.tool()<br/>get_impact_radius_tool"]
            T4["@mcp.tool()<br/>query_graph_tool"]
        end
        
        subgraph "ImplementationLayer[tools/]"
            ToolsModule["code_review_graph.tools"]
            BuildImpl["build_or_update_graph"]
            ContextImpl["get_minimal_context"]
        end
    end
    
    Client -->|"JSON-RPC"| StdioTransport
    Skills -->|"Tool calls"| Client
    
    Entry --> FastMCPInstance
    FastMCPInstance --> StdioTransport
    
    FastMCPInstance --> T1 & T2 & T3 & T4
    
    T1 -->|"Delegates"| BuildImpl
    T2 -->|"Delegates"| ContextImpl
    T3 -->|"Delegates"| ToolsModule
    T4 -->|"Delegates"| ToolsModule
```
Sources: [code_review_graph/main.py:89-96](), [code_review_graph/main.py:99-148](), [code_review_graph/main.py:151-188](), [code_review_graph/main.py:191-205](), [code_review_graph/main.py:32-64]()

## Tool Registration and Execution

Tools are registered using the `@mcp.tool()` decorator pattern. Each tool is a Python function that automatically generates its own JSON Schema for the MCP protocol based on type hints and docstrings.

### Async Execution and Responsiveness

A critical implementation detail for the MCP server is the handling of long-running operations. Heavy tools such as `build_or_update_graph_tool`, `run_postprocess_tool`, and `embed_graph_tool` are defined as `async def` and utilize `asyncio.to_thread` to offload work [code_review_graph/main.py:148](), [code_review_graph/main.py:188]().

This design ensures:
1. **Event Loop Responsiveness**: The main stdio event loop remains responsive while heavy CPU or I/O work (like parallel parsing) happens in background threads [code_review_graph/main.py:115-120]().
2. **Windows Compatibility**: It prevents deadlocks between the MCP sync handlers and `ProcessPoolExecutor` on Windows systems [code_review_graph/main.py:117-120](), [tests/test_main.py:150-156]().

### Registration Flow

Title: "Tool Registration and Execution Flow"
```mermaid
graph LR
    subgraph "Decorator_Space"
        Decorator["@mcp.tool()"]
    end
    
    subgraph "Code_Entity_Space[main.py]"
        ToolFunc["build_or_update_graph_tool"]
        Doc["Docstring (Args section)"]
    end
    
    subgraph "Internal_Logic[tools/]"
        Impl["build_or_update_graph()"]
    end
    
    subgraph "FastMCP_Framework"
        SchemaGen["JSON Schema Generator"]
        Registry["Method Registry"]
    end
    
    Decorator --> ToolFunc
    ToolFunc --> Doc
    ToolFunc -->|"asyncio.to_thread"| Impl
    
    Decorator --> SchemaGen
    SchemaGen --> Registry
    
    Registry -.->|"Dispatches to"| ToolFunc
```
Sources: [code_review_graph/main.py:99-148](), [tests/test_main.py:174-182]()

### Key Registered Tools

The server exposes a comprehensive suite of tools for graph management and analysis.

| Tool Name | Source Implementation | Purpose |
|-----------|-----------------------|---------|
| `build_or_update_graph_tool` | [main.py:99-149]() | Initial build or incremental update of the knowledge graph. |
| `run_postprocess_tool` | [main.py:151-188]() | Independent execution of expensive steps (flows, communities, FTS). |
| `get_minimal_context_tool` | [main.py:191-205]() | Entry point tool (~100 tokens) for high-level project state. |
| `get_impact_radius_tool` | [main.py:208-224]() | BFS-based dependency analysis for changed files. |
| `query_graph_tool` | [main.py:227-257]() | Predefined relational queries (callers, callees, children). |
| `detect_changes_tool` | [main.py:362-394]() | Risk-scored change impact analysis for code review. |

Sources: [code_review_graph/main.py:99-394](), [tests/test_main.py:158-172]()

## Transport and Data Flow

The server primarily communicates via stdio, allowing host applications like Claude Code to manage the server lifecycle as a subprocess. It can also be run in `streamable-http` mode [tests/test_main.py:113-142]().

### Loopback Origin Guard
When running in HTTP mode, the server employs a `LoopbackOriginGuard` [code_review_graph/http_origin_guard.py:128-202]() to prevent DNS rebinding and cross-origin attacks. It validates the `Host` and `Origin` headers against a list of known loopback addresses [code_review_graph/http_origin_guard.py:39]().

### Repository Root Resolution

The server implements a specific precedence logic for `repo_root` via the `_resolve_repo_root` helper [code_review_graph/main.py:73-86]():
1. Explicit `repo_root` passed in the tool call [code_review_graph/main.py:86]().
2. Default root set via the `--repo` CLI flag during server startup (captured in `_default_repo_root`) [code_review_graph/main.py:86]().
3. Fallback to `None` (the underlying implementation then uses the server's current working directory) [code_review_graph/main.py:80]().

### Context Retrieval Flow

The `get_minimal_context_tool` [code_review_graph/main.py:191-205]() is the architectural entry point for LLMs. It aggregates data from multiple sub-systems to provide a token-efficient starting point.

Title: "JSON-RPC Sequence for get_minimal_context"
```mermaid
sequenceDiagram
    participant Client as Claude Code
    participant Server as main.py (FastMCP)
    participant Context as tools.get_minimal_context
    participant Store as graph.GraphStore
    
    Client->>Server: tools/call {name: "get_minimal_context_tool", task: "review PR"}
    activate Server
    Server->>Context: get_minimal_context(task="review PR")
    activate Context
    Context->>Store: list_graph_stats()
    Store-->>Context: {nodes: 500, edges: 1200}
    Context->>Context: detect_changes() (git diff)
    Context->>Store: list_communities()
    Store-->>Context: ["Auth", "Database", "API"]
    Context-->>Server: dict(summary="...", suggestions=["detect_changes"])
    deactivate Context
    Server-->>Client: Result JSON
    deactivate Server
```
Sources: [code_review_graph/main.py:191-205](), [code_review_graph/main.py:49-50]()

## Configuration and Prompts

The implementation includes a suite of MCP Prompts that guide LLMs through complex workflows while enforcing token efficiency.

### Prompt Templates
Workflows defined in [code_review_graph/prompts.py]() include:
- `review_changes_prompt`: Pre-commit review using `detect_changes` and `affected_flows` [code_review_graph/prompts.py:45-71]().
- `architecture_map_prompt`: Mapping architecture via communities and flows [code_review_graph/prompts.py:74-89]().
- `debug_issue_prompt`: Guided debugging using semantic search and flow tracing [code_review_graph/prompts.py:92-114]().
- `onboard_developer_prompt`: Orientation for new developers using stats and communities [code_review_graph/prompts.py:117-132]().
- `pre_merge_check_prompt`: PR readiness check with risk scoring and dead code detection [code_review_graph/prompts.py:135-159]().

### Token Efficiency Rules
Every prompt enforces a `_TOKEN_EFFICIENCY_PREAMBLE` which mandates:
1. Calling `get_minimal_context` first [code_review_graph/prompts.py:20]().
2. Using `detail_level="minimal"` by default [code_review_graph/prompts.py:21-22]().
3. Limiting tool calls to 3 per turn unless absolutely necessary [code_review_graph/prompts.py:25]().

Sources: [code_review_graph/prompts.py:1-160](), [code_review_graph/main.py:25-31]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/eval.yml](.github/workflows/eval.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [action.yml](action.yml)
- [code_review_graph/__init__.py](code_review_graph/__init__.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides an overview of the development ecosystem for contributors to `code-review-graph`. It covers the project structure, dependency management, testing infrastructure, and CI/CD pipeline.

## Development Environment Setup

The project uses a modern Python development stack with `hatchling` as the build backend [pyproject.toml:1-3]() and `ruff` for linting [pyproject.toml:103-113](). Development requires Python 3.10 or higher [pyproject.toml:11]().

**Installation for Development:**

```bash
# Clone the repository
git clone https://github.com/tirth8205/code-review-graph.git
cd code-review-graph

# Install with dev dependencies (requires uv)
uv sync --extra dev

# Verify setup
uv run pytest tests/ --tb=short -q
```

The `dev` extra includes `pytest`, `pytest-asyncio`, `pytest-cov`, `ruff`, and `mypy` [pyproject.toml:80-87](). For full feature support, including embeddings and evaluation tools, you can install the `all` extra: `pip install -e ".[all]"` [pyproject.toml:70-76]().

**Sources:** [pyproject.toml:1-87]()

## Build System Architecture

The build system is configured in `pyproject.toml` using `hatchling` [pyproject.toml:1-3](). The project produces distribution artifacts including a wheel containing the `code_review_graph` package [pyproject.toml:89-90]() and a source distribution (sdist) including supporting files like `skills/`, `hooks/`, and `docs/` [pyproject.toml:92-101]().

### Code-to-System Mapping: Build Configuration

The following diagram maps the build configuration defined in `pyproject.toml` to the resulting system components and runtime dependencies.

```mermaid
graph TB
    subgraph "Build_Configuration"
        ["pyproject.toml"]
        ["hatchling.build"]
        ["project_name: code-review-graph"]
    end
    
    subgraph "Core_Dependencies"
        ["mcp>=1.0.0"]
        ["fastmcp>=3.2.4"]
        ["tree-sitter>=0.23.0"]
        ["networkx>=3.2"]
        ["watchdog>=4.0.0"]
    end
    
    subgraph "Build_Targets"
        ["tool.hatch.build.targets.wheel"]
        ["tool.hatch.build.targets.sdist"]
    end
    
    subgraph "Entry_Points"
        ["code-review-graph (cli.py:main)"]
        ["crg-daemon (daemon_cli.py:main)"]
    end
    
    ["pyproject.toml"] --> ["hatchling.build"]
    ["pyproject.toml"] --> ["mcp>=1.0.0"]
    ["pyproject.toml"] --> ["fastmcp>=3.2.4"]
    ["pyproject.toml"] --> ["tree-sitter>=0.23.0"]
    ["pyproject.toml"] --> ["networkx>=3.2"]
    ["pyproject.toml"] --> ["watchdog>=4.0.0"]
    ["pyproject.toml"] --> ["tool.hatch.build.targets.wheel"]
    ["pyproject.toml"] --> ["tool.hatch.build.targets.sdist"]
    ["pyproject.toml"] --> ["code-review-graph (cli.py:main)"]
    ["pyproject.toml"] --> ["crg-daemon (daemon_cli.py:main)"]
```

**Dependency Categories:**

| Category | Packages | Purpose |
|----------|----------|---------|
| **Core Runtime** | `mcp`, `fastmcp` | MCP server protocol and tool registration [pyproject.toml:28-32]() |
| | `tree-sitter` | Multi-language AST parsing [pyproject.toml:33-34]() |
| | `networkx` | Graph algorithms and traversal [pyproject.toml:36]() |
| | `watchdog` | File system monitoring for watch mode [pyproject.toml:37]() |
| **Optional: Embeddings** | `sentence-transformers` | Local vector embedding support [pyproject.toml:53-56]() |
| **Optional: Communities** | `igraph` | Leiden algorithm for code clustering [pyproject.toml:60-62]() |
| **Optional: Eval** | `matplotlib`, `pyyaml` | Evaluation framework and benchmarking [pyproject.toml:63-66]() |

For more details on file organization, see [Project Structure](#8.1).

**Sources:** [pyproject.toml:1-86](), [CHANGELOG.md:57-59]()

## Testing Infrastructure

The test suite uses `pytest` with async support [pyproject.toml:128-131](). CI enforces coverage requirements and cross-platform compatibility, including native Windows daemon tests [.github/workflows/ci.yml:88,91-102]().

### Code-to-System Mapping: Test Suite

The following diagram associates test files and configurations with the system components they validate.

```mermaid
graph TB
    subgraph "Test_Configuration"
        ["tool.pytest.ini_options"]
        ["pytest-asyncio"]
    end
    
    subgraph "Core_Tests"
        ["tests/test_graph.py"]
        ["tests/test_tools.py"]
        ["tests/test_daemon.py"]
    end
    
    subgraph "Language_Fixtures"
        ["tests/fixtures/sample_notebook.ipynb"]
        ["tests/fixtures/sample_databricks_export.py"]
    end
    
    subgraph "Specialized_Validation"
        ["tests/test_windows_compat.py"]
        ["tests/test_migrations.py"]
    end
    
    ["tool.pytest.ini_options"] --> ["Core_Tests"]
    ["tests/test_graph.py"] --> ["code_review_graph/graph.py"]
    ["tests/test_daemon.py"] --> ["code_review_graph/daemon_cli.py"]
    ["tests/test_tools.py"] --> ["Language_Fixtures"]
    ["tests/test_windows_compat.py"] --> ["Windows_OS_Compatibility"]
    ["tests/test_migrations.py"] --> ["code_review_graph/migrations.py"]
```

**Running Tests:**

```bash
# All tests
uv run pytest tests/ --tb=short -q

# With coverage (minimum 65% enforced in CI)
uv run pytest --cov=code_review_graph --cov-report=term-missing --cov-fail-under=65
```

**Sources:** [pyproject.toml:128-132](), [.github/workflows/ci.yml:87-88](), [.github/workflows/ci.yml:102-120]()

## CI/CD Pipeline

The project enforces quality gates and security standards via GitHub Actions.

| Pipeline Job | Tool | Purpose |
|--------------|------|---------|
| **lint** | `ruff` | Enforce coding standards (rules: E, F, I, N, W) [.github/workflows/ci.yml:13-24]() |
| **type-check** | `mypy` | Static type analysis [.github/workflows/ci.yml:26-37]() |
| **security** | `bandit` | Scan for SQLi, subprocess injection, etc. [.github/workflows/ci.yml:39-50]() |
| **schema-sync** | `grep/python` | Ensures Python and VSCode schema versions match [.github/workflows/ci.yml:52-72]() |
| **test** | `pytest` | Validates functionality on Linux and Windows [.github/workflows/ci.yml:74-120]() |

**Sources:** [.github/workflows/ci.yml:1-120](), [pyproject.toml:103-126]()

## Contributing Guidelines

We welcome contributions! The general workflow is:
1. Fork the repository and create a feature branch.
2. Implement changes (e.g., adding language support in the parser system).
3. Add tests in `tests/` and relevant fixtures in `tests/fixtures/`.
4. Ensure `ruff`, `mypy`, and `pytest` pass.
5. Submit a pull request.

For a detailed walkthrough, see [Contributing Guide](#8.2).

**Sources:** [.github/workflows/ci.yml:1-120](), [pyproject.toml:80-87]()

## Release and Roadmap

The project follows semantic versioning. Recent updates in v2.3.7 and later introduced maintainer-reconciliation work, including Voyage AI embedding support [CHANGELOG.md:7-11](), a `forget` command for targeted graph pruning [CHANGELOG.md:12-18](), and expanded language coverage for C#, Swift, and Terraform [CHANGELOG.md:26-34, 60-68, 104-108]().

- For a full history of changes, see [Changelog](#8.5).
- For upcoming features like surgical edit suggestions and Memgraph support, see [Roadmap](#8.6).
- For common setup issues, see [Troubleshooting](#8.4).
- For the evaluation framework and benchmarks, see [Evaluation Framework](#8.3).

**Sources:** [CHANGELOG.md:1-120](), [pyproject.toml:7](), [.github/workflows/eval.yml:1-66]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [code_review_graph/__init__.py](code_review_graph/__init__.py)
- [code_review_graph/analysis.py](code_review_graph/analysis.py)
- [code_review_graph/exports.py](code_review_graph/exports.py)
- [code_review_graph/token_benchmark.py](code_review_graph/token_benchmark.py)
- [code_review_graph/tools/__init__.py](code_review_graph/tools/__init__.py)
- [code_review_graph/tools/analysis_tools.py](code_review_graph/tools/analysis_tools.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page documents the project's build configuration, dependency management, and packaging structure as defined in `pyproject.toml`. For information about the runtime directory structure and generated files, see [Configuration](#2.3). For development workflows and contributing guidelines, see [Contributing Guide](#8.2).

## Overview

The `code-review-graph` project uses modern Python packaging standards with [hatchling](https://hatch.pypa.io/) as the build backend. The project supports Python 3.10+ and is distributed via PyPI with both core and optional dependency sets.

**Build System**: Hatchling (PEP 517/PEP 621 compliant)  
**Package Name**: `code-review-graph`  
**Current Version**: 2.3.7  
**Supported Python**: 3.10, 3.11, 3.12, 3.13  
**License**: MIT  

Sources: [pyproject.toml:1-26](), [code_review_graph/__init__.py:1-11]()

## Build Configuration

### Build Backend

The project uses Hatchling as specified in the `[build-system]` section:

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

Hatchling provides declarative configuration via `pyproject.toml` and manages two build targets: wheel and source distribution (sdist).

Sources: [pyproject.toml:1-3]()

### Project Metadata and Entry Points

**Project Metadata Diagram**
```mermaid
graph TB
    subgraph "pyproject.toml Project Metadata"
        Name["name: code-review-graph"]
        Version["version: 2.3.7"]
        Python["requires-python: >=3.10"]
        License["license: MIT"]
        
        Keywords["keywords:<br/>code-review, knowledge-graph<br/>tree-sitter, mcp, ai-coding-tools"]
        
        Classifiers["classifiers:<br/>Development Status: 4 - Beta<br/>Intended Audience: Developers<br/>Python 3.10-3.13<br/>Topic: Software Quality Assurance"]
        
        EntryPoint["[project.scripts]<br/>code-review-graph = code_review_graph.cli:main<br/>crg-daemon = code_review_graph.daemon_cli:main"]
    end
    
    Name --> EntryPoint
    Version --> Name
    Python --> Version
    License --> Python
    Keywords --> Classifiers
```

**CLI Entry Points**: The project registers two primary scripts in `[project.scripts]`. The `code-review-graph` command maps to the `main()` function in `code_review_graph.cli`, while `crg-daemon` handles background processes via `code_review_graph.daemon_cli`.

Sources: [pyproject.toml:5-50]()

## Directory Structure

The repository is organized into the following top-level structure:

```
code-review-graph/
├── code_review_graph/        # Main Python package (wheel)
│   ├── cli.py               # CLI entry point
│   ├── daemon_cli.py        # Background daemon entry point
│   ├── context_savings.py   # Token estimation and formatting
│   ├── graph.py             # SQLite GraphStore implementation
│   ├── parser.py            # CodeParser for Tree-sitter extraction
│   ├── analysis.py          # Hubs, bridges, and gap analysis
│   ├── tools/               # MCP tool implementations (27+ tools)
│   └── visualization.py     # D3.js HTML generation
├── skills/                   # Claude Code skills (sdist only)
├── hooks/                   # Auto-update hooks (sdist only)
├── docs/                    # Documentation (sdist only)
├── tests/                   # Test suite (not packaged in wheel)
├── pyproject.toml          # Build configuration
├── uv.lock                 # Pinned dependency lockfile
└── README.md               # Package description
```

### Package Inclusion Rules

**Wheel Configuration** ([pyproject.toml:89-90]()):
- Only includes the `code_review_graph` package.
- Optimized for runtime use as an MCP server.

**Source Distribution Configuration** ([pyproject.toml:92-101]()):
- Includes wheel contents plus:
  - `skills/` - Claude Code slash command definitions.
  - `docs/` - Usage guides and references.
  - `hooks/` - Auto-update hook definitions.
  - `LICENSE`, `README.md`, `pyproject.toml`.

Sources: [pyproject.toml:89-101]()

## Dependencies

### Core Dependencies

All dependencies are constrained to ensure compatibility:

| Package | Version Range | Purpose |
|---------|----------------|---------|
| `mcp` | >=1.0.0, <3 | Model Context Protocol base types |
| `fastmcp` | >=3.2.4, <4 | FastMCP server framework; v3.2.4+ fixes CVE-2025-62800/62801/66416 |
| `tree-sitter` | >=0.23.0, <1 | AST parsing engine core |
| `tree-sitter-language-pack` | >=0.3.0, <1 | Pre-compiled grammars for supported languages |
| `networkx` | >=3.2, <4 | Graph algorithms, betweenness centrality, and BFS |
| `watchdog` | >=4.0.0, <7 | File system monitoring for watch mode |

**Code Entity to Dependency Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Query"]
        Claude["Claude Code / MCP Client"]
    end

    subgraph "Code Entity Space"
        MCPServer["code_review_graph.tools"]
        Savings["code_review_graph.context_savings:estimate_tokens"]
        Analysis["code_review_graph.analysis:find_bridge_nodes"]
        Store["code_review_graph.graph:GraphStore"]
        CLI["code_review_graph.cli:main"]
    end
    
    User -- "MCP Tool Call" --> Claude
    Claude -- "stdio" --> MCPServer
    
    MCPServer -- "Uses" --> fastmcp["fastmcp>=3.2.4"]
    MCPServer -- "Uses" --> mcp["mcp>=1.0.0"]
    
    CLI -- "Calculates" --> Savings
    Analysis -- "Centrality" --> networkx["networkx>=3.2"]
    
    MCPServer -- "Uses" --> Store
    Store -- "Internal" --> networkx
    
    Store -- "Parses via" --> treesitter["tree-sitter>=0.23.0"]
```

**Dependency Rationale**:
- **fastmcp**: Enables integration with Claude Code. Capped at `<4` to prevent breaking changes [pyproject.toml:29-32]().
- **tree-sitter**: Used for language-agnostic AST access and pattern-matching on node types.
- **networkx**: Powers impact analysis, hub detection (`find_hub_nodes`), and bridge node calculation via betweenness centrality [code_review_graph/analysis.py:70-82]().

Sources: [pyproject.toml:27-39](), [code_review_graph/analysis.py:70-82](), [CHANGELOG.md:57-59]()

### Optional Dependencies

The project uses optional dependency groups to keep the base installation lightweight:

- **embeddings**: `sentence-transformers` and `numpy` for local semantic search [pyproject.toml:53-56]().
- **google-embeddings**: `google-generativeai` for cloud-based embeddings [pyproject.toml:57-59]().
- **communities**: `igraph` for clustering algorithm used in community detection [pyproject.toml:60-62]().
- **eval**: `matplotlib` and `pyyaml` for the evaluation framework [pyproject.toml:63-66]().
- **wiki**: `ollama` for local LLM-based documentation generation [pyproject.toml:67-69]().
- **enrichment**: `jedi` for enhanced Python symbol resolution [pyproject.toml:77-79]().

Sources: [pyproject.toml:52-87]()

## Development Tools

### Ruff (Linter/Formatter)

Ruff is configured for PEP 8 compliance and naming conventions. It excludes diagram DSL scripts and specific notebook fixtures that contain non-Python code [pyproject.toml:103-109]().

**Special Case**: `visualization.py` ignores `E501` (line too long) because it contains an embedded HTML/JavaScript template [pyproject.toml:115-115]().

### Bandit (Security Scanner)

Bandit is used to catch security issues, with specific skips for standard project patterns:

| Skip Code | Rationale |
|-----------|-----------|
| `B101` | `assert` usage is acceptable for internal validation and testing [pyproject.toml:121-126](). |
| `B404`, `B603`, `B607` | Required for git interaction; code uses list arguments instead of shell [pyproject.toml:121-126](). |
| `B608` | SQL f-string false positive; system uses parameterized placeholders on local SQLite [pyproject.toml:121-126](). |

### Testing

The project uses `pytest` with `asyncio` support. Test paths are configured to ignore fixtures [pyproject.toml:128-131](). The development environment is managed via `uv.lock` for reproducible builds [uv.lock:1-17]().

Sources: [pyproject.toml:103-138](), [uv.lock:1-17]()

---

**Related Pages**:
- [Configuration](#2.3) - Runtime configuration files (`.mcp.json`, `.code-review-graphignore`)
- [Contributing Guide](#8.2) - Development setup and contribution workflow
- [Evaluation Framework](#8.3) - Benchmarking and token efficiency measurement

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/platform_request.yml](.github/ISSUE_TEMPLATE/platform_request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/eval.yml](.github/workflows/eval.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [action.yml](action.yml)
- [code_review_graph/assets/d3.v7.min.js](code_review_graph/assets/d3.v7.min.js)
- [code_review_graph/visualization.py](code_review_graph/visualization.py)
- [tests/test_visualization.py](tests/test_visualization.py)

</details>



This document provides technical guidance for contributing code, tests, and language support to `code-review-graph`. It covers the development environment setup, CI/CD quality gates, and submission workflow.

---

## Development Environment Setup

`code-review-graph` uses a modern Python toolchain with strict quality enforcement. The build system is `hatchling` [pyproject.toml:1-3]() with core dependencies including `mcp`, `fastmcp`, `tree-sitter`, `networkx`, and `watchdog` [pyproject.toml:27-38]().

### Local Installation

The project recommends using `uv` for dependency management and environment isolation.

```bash
# Clone the repository
git clone https://github.com/tirth8205/code-review-graph.git
cd code-review-graph

# Install with dev dependencies (requires uv)
uv sync --extra dev

# Verify setup by running tests
uv run pytest tests/ --tb=short -q
```

The `dev` extras include `pytest`, `ruff`, `bandit`, and `mypy` [pyproject.toml:79-85](). For security scanning, `bandit[toml]` is used to respect configurations in `pyproject.toml` [pyproject.toml:119-125]().

**Sources:** [CONTRIBUTING.md:7-17](), [.github/workflows/ci.yml:22-50](), [pyproject.toml:79-85]()

### Directory Structure for Development

| Directory | Purpose |
|-----------|---------|
| `code_review_graph/` | Core Python package (parser, graph store, MCP server) |
| `code_review_graph/eval/` | Benchmarking and evaluation framework |
| `tests/` | Test suite covering core logic and language support |
| `tests/fixtures/` | Multi-language code samples for parser testing |

**Sources:** [CONTRIBUTING.md:59-71](), [.github/workflows/eval.yml:54-54]()

---

## Development Workflow

The following diagram illustrates the path from a local contribution to a PyPI release, highlighting the automated quality gates.

**Diagram: Contribution to Release Pipeline**
```mermaid
graph TD
    subgraph "LocalDevelopment"
        ["uv sync --extra dev"] --> ["Edit code_review_graph/"]
        ["Edit code_review_graph/"] --> ["uv run ruff check"]
        ["uv run ruff check"] --> ["uv run pytest"]
    end

    subgraph "CIQualityGates"
        ["GitHub Actions (CI)"] --> ["Lint: ruff"]
        ["GitHub Actions (CI)"] --> ["Type-check: mypy"]
        ["GitHub Actions (CI)"] --> ["Security: bandit"]
        ["GitHub Actions (CI)"] --> ["Schema Sync Check"]
        ["GitHub Actions (CI)"] --> ["Tests: pytest-cov"]
    end

    subgraph "Release"
        ["Release Published"] --> ["GitHub Actions (Publish)"]
        ["GitHub Actions (Publish)"] --> ["Build: python -m build"]
        ["GitHub Actions (Publish)"] --> ["Upload: twine to PyPI"]
    end

    "LocalDevelopment" -- "Pull Request" --> "CIQualityGates"
    "CIQualityGates" -- "Merge to main" --> "Release"
```

**Sources:** [.github/workflows/ci.yml:1-89](), [CONTRIBUTING.md:47-55](), [.github/workflows/publish.yml:1-32]()

---

## Adding Language Support

`code-review-graph` uses Tree-sitter for multi-language parsing. Adding a new language requires updating the parser logic and providing test fixtures.

### Step 1: Extension Mapping
Add the file extension to the `EXTENSION_TO_LANGUAGE` dictionary in `code_review_graph/parser.py` [CONTRIBUTING.md:78-78](). This tells the system which Tree-sitter grammar to load for a given file.

### Step 2: Node Type Mapping
Tree-sitter AST node names vary by language. You must map your language's specific node names to the internal categories in `code_review_graph/parser.py`:
- `_CLASS_TYPES`: Node types representing classes or modules [CONTRIBUTING.md:79-79]().
- `_FUNCTION_TYPES`: Node types representing functions or methods [CONTRIBUTING.md:79-79]().
- `_IMPORT_TYPES`: Node types representing import statements [CONTRIBUTING.md:79-79]().
- `_CALL_TYPES`: Node types representing function or method calls [CONTRIBUTING.md:79-79]().

### Step 3: Test Implementation
1.  **Fixture**: Create a sample file in `tests/fixtures/` containing standard constructs [CONTRIBUTING.md:80-80]().
2.  **Test Case**: Add parsing tests in `tests/test_multilang.py` [CONTRIBUTING.md:81-81]() to verify that `CodeParser` correctly identifies the nodes and edges from your fixture.

**Sources:** [CONTRIBUTING.md:74-81]()

---

## CI/CD Pipeline & Quality Gates

The CI pipeline runs on every push and pull request to `main` [.github/workflows/ci.yml:3-7](). It enforces strict standards to ensure the graph's integrity.

### Linting and Formatting
The project uses `ruff` for linting with a target of Python 3.10+ [CONTRIBUTING.md:41-43]().
- **Rules**: E, F, I, N, W [CONTRIBUTING.md:43-43]().
- **Line Length**: 100 characters [CONTRIBUTING.md:41-41]().
- **Imports**: Must be sorted by `ruff` (isort-compatible) [CONTRIBUTING.md:45-45]().

### Type Checking
`mypy` is run with `--ignore-missing-imports` and `--no-strict-optional` [.github/workflows/ci.yml:37-37](). It requires `types-networkx` for proper graph library typing [.github/workflows/ci.yml:35-35]().

### Security Scanning
`bandit` scans the codebase for common security issues [.github/workflows/ci.yml:49-50]().
- **Config**: Defined in `pyproject.toml` [pyproject.toml:119-125]().
- **Focus**: SQL injection (ensuring parameterized queries), subprocess injection (avoiding `shell=True`), and path traversal [SECURITY.md:38-42]().

### Schema Synchronization
A specialized job `schema-sync` ensures that the SQLite schema version in the Python backend (`code_review_graph/migrations.py`) matches the version expected by the VS Code extension in `code-review-graph-vscode/src/backend/sqlite.ts` [.github/workflows/ci.yml:52-73]().

### Testing and Coverage
Tests are run across Python versions 3.10 through 3.13 [.github/workflows/ci.yml:76-78]().
- **Coverage**: Minimum 65% line coverage is required for the build to pass [.github/workflows/ci.yml:88-88]().
- **Command**: `pytest --cov=code_review_graph --cov-fail-under=65` [CONTRIBUTING.md:25-26]().
- **Windows Support**: A specific `windows-native` job tests daemon and file handle behavior on Windows runners [.github/workflows/ci.yml:90-120]().

### Evaluation Benchmarks
A weekly evaluation workflow runs benchmarks for `token_efficiency`, `impact_accuracy`, and `agent_baseline` against pinned repositories like `httpx` and `flask` [.github/workflows/eval.yml:1-40](). These results are summarized using `code_review_graph.eval.reporter.generate_full_report` [.github/workflows/eval.yml:54-64]().

**Sources:** [.github/workflows/ci.yml:13-120](), [CONTRIBUTING.md:19-45](), [SECURITY.md:55-63](), [.github/workflows/eval.yml:31-65]()

---

## Security Model and Mitigations

Contributors must adhere to the security model, particularly when dealing with file I/O or database queries.

| Vector | Mitigation Strategy |
| :--- | :--- |
| **SQL Injection** | All queries use parameterized `?` placeholders [SECURITY.md:40-40](). |
| **Path Traversal** | `_validate_repo_root()` requires `.git`, `.svn`, or `.code-review-graph` directory [SECURITY.md:41-41](). |
| **Prompt Injection** | `_sanitize_name()` strips control characters, caps at 256 chars [SECURITY.md:42-42](). |
| **Subprocess Injection** | No `shell=True`; all git commands use list arguments [SECURITY.md:44-44](). |

**Sources:** [SECURITY.md:38-48]()

---

## Submission Process

1.  **Fork and Branch**: Fork the repository and create a feature branch from `main` [CONTRIBUTING.md:49-50]().
2.  **Implementation**: Follow the code style (100 char limit, type hints, parameterized SQL) [CONTRIBUTING.md:39-45]().
3.  **Local Validation**:
    - Run `uv run pytest` to ensure no regressions [CONTRIBUTING.md:53-53]().
    - Run `uv run ruff check code_review_graph/` to verify style [CONTRIBUTING.md:54-54]().
    - Run `uv run mypy code_review_graph/` for type safety [PULL_REQUEST_TEMPLATE.md:22-22]().
4.  **Documentation**: If adding a feature, update relevant docs in `README` or `docs/` [PULL_REQUEST_TEMPLATE.md:34-34]().
5.  **Pull Request**: Submit the PR using the provided template [PULL_REQUEST_TEMPLATE.md:1-35](). Ensure the CI pipeline turns green [.github/workflows/ci.yml:1-89]().

**Sources:** [CONTRIBUTING.md:47-55](), [.github/workflows/ci.yml:1-89](), [PULL_REQUEST_TEMPLATE.md:1-35]()

---

## Technical Architecture Mapping

The following diagrams bridge the high-level contribution tasks to the specific code entities involved.

**Diagram: Task to Entity Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageTasks"
        ["Add Language Support"]
        ["Modify MCP Tools"]
        ["Incremental Update Logic"]
        ["Add Benchmark"]
    end

    subgraph "CodeEntitySpace"
        Parser["code_review_graph/parser.py<br/>(CodeParser)"]
        Tools["code_review_graph/tools/<br/>(Tool implementations)"]
        Incremental["code_review_graph/incremental.py<br/>(Git change detection)"]
        Graph["code_review_graph/graph.py<br/>(GraphStore)"]
        Eval["code_review_graph/eval/benchmarks/<br/>(Benchmark runners)"]
    end

    ["Add Language Support"] --> Parser
    ["Modify MCP Tools"] --> Tools
    ["Incremental Update Logic"] --> Incremental
    ["Incremental Update Logic"] --> Graph
    ["Add Benchmark"] --> Eval
```

**Diagram: Test Data Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Input["Source Code Snippet"]
        Expected["Expected Graph Structure"]
    end

    subgraph "CodeEntitySpace"
        Fixture["tests/fixtures/"]
        TestFile["tests/test_multilang.py"]
        NodeInfo["code_review_graph/parser.py<br/>(Node/Edge logic)"]
        Store["code_review_graph/graph.py<br/>(GraphStore)"]
        AgentEval["code_review_graph/eval/benchmarks/agent_baseline.py<br/>(grep_rank)"]
    end

    Input --> Fixture
    Fixture --> TestFile
    TestFile --> NodeInfo
    NodeInfo --> Store
    Store --> Expected
    Input --> AgentEval
```

**Sources:** [CONTRIBUTING.md:59-71](), [CONTRIBUTING.md:74-81](), [code_review_graph/eval/benchmarks/agent_baseline.py:90-111]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code_review_graph/eval/benchmarks/agent_baseline.py](code_review_graph/eval/benchmarks/agent_baseline.py)
- [code_review_graph/eval/benchmarks/impact_accuracy.py](code_review_graph/eval/benchmarks/impact_accuracy.py)
- [code_review_graph/eval/benchmarks/multi_hop_retrieval.py](code_review_graph/eval/benchmarks/multi_hop_retrieval.py)
- [code_review_graph/eval/benchmarks/search_quality.py](code_review_graph/eval/benchmarks/search_quality.py)
- [code_review_graph/eval/benchmarks/token_efficiency.py](code_review_graph/eval/benchmarks/token_efficiency.py)
- [code_review_graph/eval/configs/code-review-graph.yaml](code_review_graph/eval/configs/code-review-graph.yaml)
- [code_review_graph/eval/configs/express.yaml](code_review_graph/eval/configs/express.yaml)
- [code_review_graph/eval/configs/fastapi.yaml](code_review_graph/eval/configs/fastapi.yaml)
- [code_review_graph/eval/configs/flask.yaml](code_review_graph/eval/configs/flask.yaml)
- [code_review_graph/eval/configs/gin.yaml](code_review_graph/eval/configs/gin.yaml)
- [code_review_graph/eval/configs/httpx.yaml](code_review_graph/eval/configs/httpx.yaml)
- [code_review_graph/eval/reporter.py](code_review_graph/eval/reporter.py)
- [code_review_graph/eval/runner.py](code_review_graph/eval/runner.py)
- [evaluate/results/code-review-graph_impact_accuracy_2026-08-02.csv](evaluate/results/code-review-graph_impact_accuracy_2026-08-02.csv)
- [evaluate/results/express_impact_accuracy_2026-08-02.csv](evaluate/results/express_impact_accuracy_2026-08-02.csv)
- [evaluate/results/fastapi_impact_accuracy_2026-08-02.csv](evaluate/results/fastapi_impact_accuracy_2026-08-02.csv)
- [evaluate/results/flask_impact_accuracy_2026-08-02.csv](evaluate/results/flask_impact_accuracy_2026-08-02.csv)
- [evaluate/results/gin_impact_accuracy_2026-08-02.csv](evaluate/results/gin_impact_accuracy_2026-08-02.csv)
- [evaluate/results/httpx_impact_accuracy_2026-08-02.csv](evaluate/results/httpx_impact_accuracy_2026-08-02.csv)
- [tests/test_eval.py](tests/test_eval.py)

</details>



The evaluation framework in `code-review-graph` provides a standardized benchmarking suite to measure the effectiveness, accuracy, and performance of graph-based code analysis. It is designed to validate the core value proposition: reducing LLM token usage (typically by 6.8x-49x) while maintaining high review quality across various languages and project scales.

## Overview of Evaluation Architecture

The framework is organized into three main layers: the **Runner**, which orchestrates execution across repositories; the **Benchmarks**, which implement specific measurement logic; and the **Reporter**, which aggregates results into human-readable formats [code_review_graph/eval/runner.py:1-37]().

### Data Flow and Components

The system follows a structured pipeline from configuration to final reporting:

1.  **Config Loading**: YAML files define target repositories, specific commits for testing, entry points, and expected search results [code_review_graph/eval/runner.py:63-78]().
2.  **Environment Setup**: The runner clones or updates the target repository using `git fetch` or `git clone` and checks out the specified commit SHA to ensure deterministic snapshots [code_review_graph/eval/runner.py:112-165]().
3.  **Graph Construction**: A full graph build is performed using `full_build`. The runner also manages the embedding index if semantic benchmarks are requested, ensuring vectors are generated before execution [code_review_graph/eval/runner.py:204-230]().
4.  **Benchmark Execution**: Registered benchmark functions are executed against the `GraphStore` [code_review_graph/eval/runner.py:29-37]().
5.  **Result Persistence**: Raw data is saved to CSV files in the `evaluate/results` directory with ISO-formatted timestamps [code_review_graph/eval/runner.py:168-178]().

### Evaluation System Architecture

The following diagram illustrates the relationship between the evaluation components and the core system entities.

**Evaluation System Interaction Diagram**
```mermaid
graph TD
    subgraph "Evaluation_Space"
        [Runner] -- "loads" --> [YAML_Configs]
        [Runner] -- "executes" --> [BENCHMARK_REGISTRY]
        [BENCHMARK_REGISTRY] -- "includes" --> [token_efficiency]
        [BENCHMARK_REGISTRY] -- "includes" --> [impact_accuracy]
        [BENCHMARK_REGISTRY] -- "includes" --> [agent_baseline]
        [BENCHMARK_REGISTRY] -- "includes" --> [search_quality]
    end

    subgraph "Code_Entity_Space"
        [token_efficiency] -- "calls" --> [get_review_context]
        [impact_accuracy] -- "calls" --> [analyze_changes]
        [agent_baseline] -- "performs" --> [grep_rank]
        [search_quality] -- "calls" --> [hybrid_search]
    end

    [YAML_Configs] -. "defines" .-> [test_commits]
    [YAML_Configs] -. "defines" .-> [agent_questions]
    [get_review_context] -- "extracts" --> [GraphStore]
    [hybrid_search] -- "queries" --> [EmbeddingStore]
```
Sources: [code_review_graph/eval/runner.py:29-37](), [code_review_graph/eval/benchmarks/agent_baseline.py:114-182](), [code_review_graph/eval/benchmarks/impact_accuracy.py:1-18](), [code_review_graph/eval/configs/fastapi.yaml:9-15]()

## Benchmark Types

The framework supports several primary benchmark types [code_review_graph/eval/runner.py:29-37]().

| Benchmark | Metric | Purpose |
| :--- | :--- | :--- |
| **Token Efficiency** | Ratio (Naive/Graph) | Compares naive (full file) and standard (git diff) tokens against graph-based summaries. |
| **Impact Accuracy** | Precision/Recall/F1 | Measures how accurately the graph identifies files affected by a change using both "graph-derived" and "co-change" modes [code_review_graph/eval/benchmarks/impact_accuracy.py:1-18](). |
| **Agent Baseline** | Ratio (Grep/Graph) | Compares a realistic "grep top-k files" agent strategy against graph-based retrieval [code_review_graph/eval/benchmarks/agent_baseline.py:1-25](). |
| **Search Quality** | MRR | Evaluates the accuracy of ranking specific entities in search results [code_review_graph/eval/scorer.py:50-62](). |
| **Build Performance** | Seconds / Node | Measures the speed of graph construction and flow detection [code_review_graph/eval/runner.py:34](). |
| **Multi-Hop Retrieval** | Success Rate | Measures the ability to navigate the graph across multiple steps to find related context [code_review_graph/eval/runner.py:35](). |

### Agent Baseline Methodology
The `agent_baseline.py` benchmark simulates a competent developer/agent who does not have a graph:
1.  **Term Derivation**: Extracts identifiers and keywords from a natural language question [code_review_graph/eval/benchmarks/agent_baseline.py:57-77]().
2.  **Grep Ranking**: Performs a pure-python case-insensitive grep across all source files, ranking them by match count [code_review_graph/eval/benchmarks/agent_baseline.py:90-111]().
3.  **Token Counting**: Reads the top-k files (default k=3) to establish a `baseline_tokens` count [code_review_graph/eval/benchmarks/agent_baseline.py:125-133]().
4.  **Comparison**: Compares this against `graph_tokens` (hybrid search hits + 1-hop neighbors) [code_review_graph/eval/benchmarks/agent_baseline.py:166-175]().

Sources: [code_review_graph/eval/benchmarks/agent_baseline.py:1-25](), [code_review_graph/eval/runner.py:29-37]()

## Evaluation Configurations

Benchmarks are configured via YAML files in `code_review_graph/eval/configs/`. These configs map natural language queries and commit SHAs to specific code entities across frameworks.

### Mapping Config to Code Entities
The configuration files provide the "ground truth" for search, entry points, and multi-hop tasks.

**Config to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Evaluation_Configs_(YAML)"
        [fastapi_config] -- "query: 'Depends injection'" --> [expected_1]
        [httpx_config] -- "entry: 'httpx/_client.py::Client'" --> [target_1]
        [gin_config] -- "query: 'node tree'" --> [expected_2]
        [flask_config] -- "entry: 'src/flask/app.py::Flask.wsgi_app'" --> [target_2]
        [express_config] -- "query: 'app handle'" --> [expected_3]
    end

    subgraph "Repository_Source_Code"
        [expected_1] -- "resolves to" --> [fastapi/params.py::Depends]
        [target_1] -- "resolves to" --> [httpx/_client.py::Client]
        [expected_2] -- "resolves to" --> [tree.go::node]
        [target_2] -- "resolves to" --> [src/flask/app.py::Flask.wsgi_app]
        [expected_3] -- "resolves to" --> [lib/application.js::app]
    end
```
Sources: [code_review_graph/eval/configs/fastapi.yaml:26-27](), [code_review_graph/eval/configs/httpx.yaml:18-19](), [code_review_graph/eval/configs/gin.yaml:29-30](), [code_review_graph/eval/configs/flask.yaml:18-19](), [code_review_graph/eval/configs/express.yaml:22-23]()

## Scoring and Reporting

### Scoring Metrics
The `scorer.py` module implements the mathematical logic for evaluation:
*   **Token Efficiency**: Calculates the ratio and reduction percentage between raw and graph-optimized tokens [code_review_graph/eval/scorer.py:36-47]().
*   **MRR (Mean Reciprocal Rank)**: Determines the quality of search results based on the rank of the expected node [code_review_graph/eval/scorer.py:50-62]().
*   **Precision/Recall/F1**: Standard metrics for classification and retrieval quality [code_review_graph/eval/scorer.py:65-87]().

### Reporter Architecture
The `reporter.py` module transforms results into Markdown. It supports:
*   **Full Reports**: Methodology and tables for all benchmark types including `token_efficiency`, `impact_accuracy`, and `agent_baseline` [code_review_graph/eval/reporter.py:94-154]().
*   **README Tables**: Concise summaries of Token Efficiency, Accuracy & Quality, and Performance [code_review_graph/eval/reporter.py:157-223]().
*   **Markdown Reports**: Dynamic table generation with summary and detail sections [code_review_graph/eval/reporter.py:14-71]().

Sources: [code_review_graph/eval/reporter.py:14-154](), [code_review_graph/eval/scorer.py:27-31]()

## Running Evaluations

### Configuration Invariants
To ensure reproducible benchmarks, the framework enforces specific invariants:
*   **Commit Pinning**: The `commit` field in a YAML config must equal the SHA of the latest entry in `test_commits` [code_review_graph/eval/runner.py:53-60]().
*   **Standalone Repos**: The runner refuses to run git commands against a directory that is not a standalone git repository to prevent accidental modification of the developer's working tree [code_review_graph/eval/runner.py:81-110]().

### Execution and Output
Evaluations are typically run via the `runner.py` orchestration. Results are written to `evaluate/results/` as CSVs with the naming convention `{repo}_{benchmark}_{date}.csv` [code_review_graph/eval/runner.py:168-178]().

Rows with `status="error"` are preserved in the CSVs for forensics but are excluded from all aggregate metrics to ensure that failures do not skew performance or accuracy numbers [code_review_graph/eval/reporter.py:120-123](), [code_review_graph/eval/benchmarks/agent_baseline.py:157-162]().

Sources: [code_review_graph/eval/runner.py:168-178](), [code_review_graph/eval/reporter.py:120-123](), [code_review_graph/eval/benchmarks/agent_baseline.py:114-182]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.hi-IN.md](README.hi-IN.md)
- [README.ja-JP.md](README.ja-JP.md)
- [README.ko-KR.md](README.ko-KR.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/REPRODUCING.md](docs/REPRODUCING.md)
- [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md)
- [scripts/diagnose_pypi_connectivity.py](scripts/diagnose_pypi_connectivity.py)
- [tests/test_diagnose_pypi_connectivity.py](tests/test_diagnose_pypi_connectivity.py)

</details>



This page provides diagnostic procedures and solutions for common issues with `code-review-graph`. It covers installation problems, graph build failures, MCP server connectivity, performance optimization, and data integrity issues.

For general usage instructions, see **Getting Started**. For MCP tool API reference, see **MCP Tools Reference**. For development and testing procedures, see **Development**.

---

## Common Issue Categories

The table below categorizes typical failure modes by symptom and root cause:

| Symptom | Root Cause | Section |
|---------|------------|---------|
| `code-review-graph: command not found` | Script not in `$PATH` | [Installation Issues](#command-not-found) |
| `Hooks use a matcher + hooks array` | Outdated `settings.json` schema | [Installation Issues](#broken-hook-schema) |
| MCP server doesn't appear in Claude Code | `.mcp.json` misconfigured or not in `cwd` | [MCP Server Issues](#mcp-server-connection-problems) |
| `database is locked` | Concurrent builds or corrupted WAL files | [Database Lock Errors](#database-lock-errors) |
| Missing nodes after build | File ignored or unsupported language | [Missing Nodes](#missing-nodes-after-build) |
| Graph seems stale | Auto-update hooks not triggered | [Stale Graph](#graph-seems-stale) |
| Embeddings not working | Optional dependency not installed | [Embeddings Issues](#embeddings-not-working) |
| PyPI connectivity failures | IDE terminal TLS/SSL limitations | [PyPI Connectivity](#pypi-connectivity-issues) |

Sources: [docs/TROUBLESHOOTING.md:1-22](), [docs/TROUBLESHOOTING.md:123-153]()

---

## Installation and Setup Issues

### Broken Hook Schema

**Symptom**: Claude Code reports `Hooks use a matcher + hooks array` error in `.claude/settings.json`.

**Root Cause**: You are using a configuration generated by a pre-v2.2.3 release. Older versions shipped a broken hook schema with flat entries and incorrect event names like `PreCommit` [docs/TROUBLESHOOTING.md:7-9](). PR #208 (v2.2.3+) fixed this by emitting the correct v1.x+ nested schema [docs/TROUBLESHOOTING.md:9-10]().

**Solution**: Upgrade the package to v2.2.4+ and re-run the install command to rewrite the configuration with the correct nested format [docs/TROUBLESHOOTING.md:11-17]().

```bash
pip install --upgrade code-review-graph
code-review-graph install
```

Valid Claude Code hook events are: `PreToolUse`, `PostToolUse`, `UserPromptSubmit`, `Stop`, `SubagentStop`, `SessionStart`, `SessionEnd`, `PreCompact`, `Notification` [docs/TROUBLESHOOTING.md:21-21]().

Sources: [docs/TROUBLESHOOTING.md:7-21]()

### Command Not Found

**Symptom**: `code-review-graph: command not found` after `pip install`.

**Solution**: The console script was placed in a `bin/` directory not on your `$PATH`.
1.  **Use `pipx`**: `pipx install code-review-graph` handles pathing automatically [docs/TROUBLESHOOTING.md:27-35]().
2.  **Use `uvx`**: `uvx code-review-graph build` runs the tool without permanent installation [docs/TROUBLESHOOTING.md:36-41]().
3.  **Run as module**: `python -m code_review_graph install` [docs/TROUBLESHOOTING.md:43-48]().

Sources: [docs/TROUBLESHOOTING.md:23-58]()

### PyPI Connectivity Issues

**Symptom**: `pip` or `pipx` fails to download build dependencies like `hatchling` [scripts/diagnose_pypi_connectivity.py:26-26]().

**Root Cause**: Some IDE terminals (like VS Code or IntelliJ) may have restricted TLS/SSL environments, causing `Errno 9` when reaching `pypi.org` [scripts/diagnose_pypi_connectivity.py:4-5]().

**Diagnostic**: Run the provided diagnostic script to check HTTPS reachability:
```bash
python3 scripts/diagnose_pypi_connectivity.py
```
**Solution**: If the probe fails, use `uv` (which uses a different downloader) to install from a local git checkout:
```bash
uv tool install . --force
```
Sources: [scripts/diagnose_pypi_connectivity.py:1-33](), [tests/test_diagnose_pypi_connectivity.py:23-38]()

---

## MCP Server Connection Problems

### Diagnostic Flow for MCP Integration

The following diagram traces the connection between the **Natural Language Space** (Claude Code) and the **Code Entity Space** (the MCP server implementation).

**MCP Connection Logic**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["User Prompt"] -- "Triggers" --> Skill["review_delta_skill"]
        Skill -- "Reads" --> MCPConfig[".mcp.json"]
    end

    subgraph "CodeEntitySpace"
        MCPConfig -- "Launches" --> ServeCmd["code-review-graph serve"]
        ServeCmd -- "Starts" --> FastMCP["FastMCP Server Instance"]
        FastMCP -- "Exposes" --> Tools["build_or_update_graph_tool"]
        Tools -- "Accesses" --> DB["SQLite (graph.db)"]
    end

    subgraph "Diagnostic Steps"
        CheckCWD["Verify .mcp.json in Project Root"]
        CheckLogs["Check ~/Library/Logs/Claude/mcp*.log"]
        CheckStatus["Run 'code-review-graph status'"]
    end

    MCPConfig -.-> CheckCWD
    ServeCmd -.-> CheckLogs
    DB -.-> CheckStatus
```
Sources: [docs/TROUBLESHOOTING.md:100-120]()

### Venv Path Mismatch

**Symptom**: The MCP server fails silently or uses the wrong Python environment.

**Root Cause**: Claude Code hooks and MCP paths are hardcoded at install time. If you switch virtual environments after running `install`, the paths remain stale [docs/TROUBLESHOOTING.md:73-76]().

**Solution**: Activate your virtual environment and re-run the install command to regenerate `.mcp.json` and `.claude/settings.json` with correct paths [docs/TROUBLESHOOTING.md:91-96]().

Sources: [docs/TROUBLESHOOTING.md:73-98]()

---

## Database Lock Errors

### SQLite WAL Mode

**Symptom**: `database is locked`.

**Root Cause**: The graph uses SQLite with WAL (Write-Ahead Logging) mode. While this supports concurrent readers, write operations (like `build` or `update`) require an exclusive lock [docs/TROUBLESHOOTING.md:123-124]().

**Solutions**:
1.  Ensure only one build process is running [docs/TROUBLESHOOTING.md:125-125]().
2.  The database usually auto-recovers, but you can manually delete the temporary WAL files if corruption is suspected [docs/TROUBLESHOOTING.md:126-127]():
    ```bash
    rm .code-review-graph/graph.db-wal .code-review-graph/graph.db-shm
    ```

Sources: [docs/TROUBLESHOOTING.md:123-128]()

---

## Missing Nodes After Build

### Diagnostic Procedure

If entities are missing from the graph:

1.  **Language Support**: Verify the file extension is supported [docs/TROUBLESHOOTING.md:140-140]().
2.  **Ignore Patterns**: Check `.code-review-graphignore`. Add specific exclusions for large generated files or vendors [docs/TROUBLESHOOTING.md:132-137]().
3.  **Force Rebuild**: Run with `full_rebuild=True` (or `code-review-graph build`) to bypass hash-based change detection [docs/TROUBLESHOOTING.md:142-142]().

Sources: [docs/TROUBLESHOOTING.md:139-143]()

---

## Embeddings and Semantic Search

### Setup Issues

**Symptom**: `semantic_search_nodes_tool` is unavailable or returns errors.

**Solutions**:
1.  **Install Extra**: Ensure the `embeddings` optional dependency is installed: `pip install "code-review-graph[embeddings]"` [docs/TROUBLESHOOTING.md:150-150]().
2.  **Generate Vectors**: Embeddings are not created during a standard `build`. You must explicitly run `embed_graph_tool` or the `code-review-graph embed` CLI subcommand [docs/TROUBLESHOOTING.md:151-151]().
3.  **Model Download**: The first run will download the `all-MiniLM-L6-v2` model (~90MB). Ensure network access is available [docs/TROUBLESHOOTING.md:152-152]().

Sources: [docs/TROUBLESHOOTING.md:149-153]()

---

## Debugging Tips

### Data Integrity Trace

The following diagram bridges the **FileSystem** changes to the **Code Entity Space** by showing how the incremental update system identifies and processes changes.

**Incremental Update Data Flow**
```mermaid
sequenceDiagram
    participant FS as "FileSystem"
    participant IE as "Incremental Engine"
    participant TS as "Tree-sitter Parser"
    participant DB as "SQLite Store (graph.db)"

    FS->>IE: "detect_changes() (git diff)"
    IE->>DB: "Query existing file_hash"
    DB-->>IE: "Stored Hashes"
    IE->>IE: "Identify modified files"
    IE->>DB: "find_dependents() (Impacted Files)"
    IE->>TS: "CodeParser.parse_file()"
    TS-->>IE: "Extracted Nodes & Edges"
    IE->>DB: "GraphStore.store_file_nodes_edges()"
```
Sources: [README.ko-KR.md:105-111](), [README.ja-JP.md:105-111](), [README.zh-CN.md:105-111]()

### Project Scoping

Understanding where data is stored is critical for multi-project setups:

| Component | Scope | Location |
|-----------|-------|----------|
| Python Package | User | Global site-packages / venv |
| Graph Database | Project | `<repo_root>/.code-review-graph/graph.db` |
| MCP Config | Project | `<repo_root>/.mcp.json` |
| Multi-repo Registry | User | `~/.code-review-graph/registry.json` |

Sources: [docs/TROUBLESHOOTING.md:60-71]()

---

# Page: Changelog

# Changelog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [code_review_graph/__init__.py](code_review_graph/__init__.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page documents the complete version history of `code-review-graph`, including feature additions, bug fixes, performance improvements, and breaking changes across all releases. Each version entry describes what changed, why it changed, and what code entities were affected.

## Version History Overview

The project has evolved from a foundation of SQLite-based graph storage to a sophisticated context-optimization engine. Recent major milestones include the introduction of comprehensive multi-language reconciliation, safe infrastructure modeling (Terraform/Ansible), and hardened platform-specific lifecycle management.

### Version Timeline and Major Milestones

```mermaid
graph TD
    subgraph "Unreleased: Cloud & Management"
        VUN["Unreleased: Voyage AI & Partial Forget"]
    end

    subgraph "v2.3.7 Hardened Reconciliation"
        V237["v2.3.7: Language Reconciliation & Security"]
    end

    subgraph "v2.3.6 Community & Automation"
        V236["v2.3.6: Custom Languages & GitHub Action"]
    end

    subgraph "v2.3.x Architectural Intelligence"
        V232["v2.3.2: Hub/Bridge Detection & GDScript"]
        V230["v2.3.0: Elixir & Objective-C Parsers"]
    end

    V230 --> V232
    V232 --> V236
    V236 --> V237
    V237 --> VUN

    style VUN stroke-width:4px
```
**Sources:** [CHANGELOG.md:3-23](), [pyproject.toml:7-7](), [code_review_graph/__init__.py:11-11]()

---

## [Unreleased]

### Added Features
*   **Voyage AI Embedding Provider**: Introduced `--provider voyage` support, utilizing `VOYAGE_API_KEY`. This includes opt-in request throttling via `CRG_VOYAGE_MIN_INTERVAL_SEC` to manage rate limits [CHANGELOG.md:7-9]().
*   **Incremental Embedding Persistence**: Embeddings are now persisted after every batch. Interrupted cloud runs will now retain completed batches, and subsequent runs will skip up-to-date nodes [CHANGELOG.md:9-11]().
*   **Targeted Node Removal**: Added `code-review-graph forget PATH [PATH ...]` to drop specific files or directories from the graph without a full rebuild. This command repairs flows, communities, the FTS index, and embeddings for surviving referrers [CHANGELOG.md:12-18]().
*   **Platform-Specific Uninstall**: Added `--platform NAME` to `code-review-graph uninstall` to allow unbinding a single platform's MCP registration while preserving the graph data and other integrations [CHANGELOG.md:19-22]().

### Fixed Defects
*   **C# Resolution Overhaul**: Receiver calls (e.g., `obj?.Method()`) now resolve to canonical method nodes using namespace evidence. Namespace-targeted `IMPORTS_FROM` edges now correctly resolve in `get_impact_radius` and `tests_for` [CHANGELOG.md:26-34]().
*   **Cross-Platform Path Stability**: All `qualified_name` and `file_path` values now strictly use POSIX forward-slash separators, resolving Windows-specific test failures and ensuring graph portability [CHANGELOG.md:38-41]().
*   **Path Alias Resolution**: The resolver now reads `jsconfig.json` in addition to `tsconfig.json`, enabling `@/...` import resolution for plain-JS Vue/Nuxt projects [CHANGELOG.md:35-37]().
*   **Swift Structural Parsing**: Initializers, deinitializers, and subscripts now emit distinct `Function` nodes, preventing the "file-wide blast radius" issue where calls inside these blocks were incorrectly attributed to the parent File node [CHANGELOG.md:60-68]().
*   **Python Import Resolution**: Added a post-index resolver using unique module suffixes to produce canonical `CALLS` and `TESTED_BY` edges for `src/` layouts [CHANGELOG.md:74-76]().

---

## [2.3.7] - 2026-07-18

### Maintainer-Reconciliation Release
This release packages verified work for broader language coverage, safer graph workflows, and final CodeQL security fixes. It focuses on resolving complex language semantics (Java, Rust, PHP, VB.NET) and infrastructure-as-code (Terraform, Ansible) [CHANGELOG.md:80-84]().

#### Added Features
*   **Infrastructure-as-Code (IaC) Support**:
    *   **Terraform/OpenTofu**: Structural parsing for resources, modules, and variables. References resolve across sibling files within modules [CHANGELOG.md:104-108]().
    *   **Ansible**: Extraction of playbooks, roles, tasks, and handlers with qualified relationships and duplicate-task disambiguation [CHANGELOG.md:109-111]().
*   **Advanced Language Semantics**:
    *   **Java/Spring**: Modeling for WebFlux routes, Lombok injection, and scheduled triggers [CHANGELOG.md:91-94]().
    *   **Rust**: Preservation of `impl` identity across repeated blocks and Cargo workspace dependency resolution [CHANGELOG.md:120-123]().
    *   **VB.NET**: Case-insensitive resolution for namespaces, generics, and multiline members [CHANGELOG.md:112-115]().
    *   **SystemVerilog**: Expanded structure including ports, nets, and verification declarations [CHANGELOG.md:116-119]().
*   **Graph Enrichment & Visualization**:
    *   **Aggregated Visualization**: `visualize` auto-mode now switches to aggregated views when edge counts exceed the budget to prevent D3 layout stalls [CHANGELOG.md:48-51]().
    *   **Offline D3 Support**: The pinned D3 build now ships with the package for offline use with SRI hash verification [CHANGELOG.md:52-56]().

#### Fixed Defects
*   **Atomic Indexing**: Parsing now uses the same byte snapshot that produced the `file_hash`, preventing under-indexed files if saved during the indexing process [CHANGELOG.md:42-44]().
*   **Dependency Security**: Refreshed `uv.lock` to clear advisories for `mcp`, `starlette`, and `cryptography` [CHANGELOG.md:57-59]().
*   **C# Naming Collision**: Fixed issue where C# methods with non-generic return types were incorrectly named after their return type (e.g., `Task`) [CHANGELOG.md:71-73]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        RECON["Language Reconciliation"]
        INFRA["Infrastructure Parsing"]
        OFFLINE["Offline Visualization"]
    end

    subgraph "Code Entity Space"
        VB_RECON["tests/test_language_reconciliation.py"]
        PARSER["code_review_graph/parser.py"]
        VIS["code_review_graph/visualization.py"]
        STORE["code_review_graph/graph.py"]
    end

    RECON --> VB_RECON
    INFRA --> PARSER
    OFFLINE --> VIS
    PARSER --> STORE
```
**Sources:** [CHANGELOG.md:18-123](), [code_review_graph/visualization.py:115-115]()

---

## Security Hardening History

The project maintains a rigorous security posture regarding dependency management and platform interaction.

| Version | Mitigation | Implementation |
|--------|------------|----------------|
| **v2.3.7** | CVE-2025-62800+ | `fastmcp` pinned to `3.2.4+` for security fixes [pyproject.toml:29-32]() |
| **v2.3.7** | CodeQL Cleanup | Final security fixes for graph and CLI workflows [CHANGELOG.md:80-83]() |
| **v2.3.7** | Safe Subprocess | `bandit` skips configured for parameterized SQL and list-based subprocess [pyproject.toml:120-126]() |
| **v2.3.7** | Dependency Audit | Updated `uv.lock` to resolve advisories in `cryptography` and `starlette` [CHANGELOG.md:57-59]() |

**Sources:** [pyproject.toml:29-32](), [pyproject.toml:120-126](), [CHANGELOG.md:57-83]()

---

## Migration Guide: Breaking Changes

| Version | Change | Action Required |
|---------|--------|-----------------|
| **Unreleased** | Path Normalization | Graphs built on Windows by earlier versions need a rebuild to use POSIX separators [CHANGELOG.md:38-41]() |
| **Unreleased** | Node Removal | Use `forget` to clean up stale nodes without full rebuilds [CHANGELOG.md:12-18]() |
| **v2.3.7** | Rust/Zig Identity | Trait and test node identity changed; run `code-review-graph build --full-rebuild` [CHANGELOG.md:120-123]() |

**Sources:** [CHANGELOG.md:12-123](), [pyproject.toml:27-38]()

---

# Page: Roadmap

# Roadmap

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



## Purpose and Scope

This document outlines the development roadmap for `code-review-graph`, detailing the significant architectural leaps in the v2.3.x releases and future planned enhancements. The project has evolved from a foundational graph-based code analysis tool into a comprehensive suite of 30+ MCP tools that provide execution flow tracing, community detection, and token-efficient code review [docs/ROADMAP.md:28-31]().

The roadmap tracks the progression from the v1.0 foundational architecture to the current v2.3.7 release, which introduces surgical maintenance, broader language coverage (Java/Spring, Terraform, Ansible, Swift), and platform-install hardening [CHANGELOG.md:80-84]().

---

## Release History Overview

The following table summarizes the technical evolution of the system, highlighting the shift toward verifiable token efficiency and deeper architectural insights:

| Version | Status | Key Components / Features | Primary Focus |
|---------|--------|---------------------------|---------------|
| **v2.3.7** | **Current** | **Swift/C# fixes, Voyage AI support, `forget` command** [CHANGELOG.md:3-76]() | **Stability & Persistence** |
| v2.3.6 | Shipped | GitHub Action (risk-scored reviews), `languages.toml`, `agent_baseline` [docs/ROADMAP.md:5-14]() | **CI & Extensibility** |
| v2.3.5 | Shipped | Token Savings panel, `--verify` flag, Multi-hop benchmarks [docs/ROADMAP.md:16-25]() | **Verifiable Efficiency** |
| v2.3.4 | Shipped | Estimated context savings metadata, Bounded change-analysis controls [docs/ROADMAP.md:27-35]() | **Payload Optimization** |
| v2.2.0 | Shipped | Multi-repo watch daemon (`crg-daemon`), TOML config reconciliation [docs/ROADMAP.md:43-52]() | **Daemonization** |
| v2.0.0 | Shipped | Execution flows, Leiden communities, Wiki generation [docs/ROADMAP.md:53-70]() | **Advanced Analysis** |
| v1.0.0 | Shipped | Persistent SQLite knowledge graph, Tree-sitter parsing [docs/ROADMAP.md:101-104]() | **Foundational Architecture** |

Sources: [docs/ROADMAP.md:1-104](), [CHANGELOG.md:3-84]()

---

## Version Evolution Timeline

The following diagram illustrates how core system capabilities have expanded into the current v2.3.7 feature set:

```mermaid
timeline
    title "code-review-graph Capability Evolution"
    
    section v1.0 Foundation
        "GraphStore (SQLite)" : "nodes/edges schema"
        "CodeParser" : "Tree-sitter AST"
        "Incremental Updates" : "git diff + hash"
    
    section v2.0-v2.2 Expansion
        "Execution Flows" : "Criticality scoring"
        "Community Detection" : "Leiden algorithm"
        "Daemon Mode" : "crg-daemon watch"
        "Wiki Generation" : "LLM-powered docs"
    
    section v2.3.x Optimization
        "Token Savings" : "Real-time context metrics"
        "Verified Tokens" : "tiktoken integration"
        "Notebook Support" : "Jupyter/Databricks"
        "Hybrid Search" : "Identifier-aware boosting"
    
    section v2.3.7 Hardening
        "Framework Semantics" : "Swift inits, C# receiver calls"
        "Cloud Persistence" : "Voyage AI batch persistence"
        "Maintenance Tools" : "forget command for selective drops"
        "OS Portability" : "POSIX path normalization"
```

Sources: [docs/ROADMAP.md:5-104](), [CHANGELOG.md:3-76]()

---

## Current Release: v2.3.7

The v2.3.7 release focuses on broadening the semantic depth of the graph for enterprise frameworks and hardening the CLI lifecycle [CHANGELOG.md:80-84]().

### Enterprise and Lifecycle Components

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| **Selective Cleanup** | `code-review-graph forget` | Drops specific files/globs from the graph without a full rebuild, repairing flows and embeddings [CHANGELOG.md:12-18](). |
| **Cloud Embeddings** | Voyage AI Provider | Adds `--provider voyage` with opt-in throttling and batch persistence [CHANGELOG.md:7-11](). |
| **Path Normalization** | `POSIX` separators | Forces forward-slashes for qualified names across Windows/Linux to ensure graph stability [CHANGELOG.md:38-41](). |
| **Language Depth** | Swift & C# | Swift initializers emit `Function` nodes; C# receiver calls resolve via type evidence [CHANGELOG.md:26-30, 60-68](). |
| **Framework Semantics** | Java/Spring & PHP | Resolves WebFlux routes, Lombok injection, and Composer PSR-4 resolution [CHANGELOG.md:91-98, docs/FEATURES.md:4](). |

### Data Flow: Natural Language Space to Code Entity Space

This diagram illustrates how the system bridges natural language queries to specific code entities, now including framework-specific metadata and documentation summaries.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["Query: 'Find Swift initializer for User'"]
        SearchBoost["extract_query_identifiers()"]
    end

    subgraph "Code Entity Space"
        Files["Files (.swift, .cs, .java, .py)"]
        NodesTable["nodes table (SQLite)"]
        EmbedStore["EmbeddingStore (all-MiniLM-L6-v2 / Voyage)"]
    end

    subgraph "Core Engine (v2.3.7)"
        DocSummary["Bounded Doc Summary (JSDoc/Javadoc)"]
        Parser["CodeParser (Tree-sitter + Framework Logic)"]
        NodeToText["_node_to_text (QName + Doc Summary)"]
        HybridSearch["semantic_search_nodes_tool"]
    end

    Files --> Parser
    Parser --> DocSummary
    DocSummary --> NodeToText
    NodeToText --> EmbedStore
    UserQuery --> SearchBoost
    SearchBoost --> HybridSearch
    EmbedStore --> HybridSearch
    NodesTable --> HybridSearch
    HybridSearch --> Result["Qualified Name: User.init (Swift)"]
```

Sources: [docs/ROADMAP.md:16-25](), [CHANGELOG.md:60-68, 7-11](), [docs/FEATURES.md:25-26]()

---

## Planned Features

The development roadmap focuses on enterprise-grade automation and scaling for massive monorepos.

### GitHub App / Bot Mode
**Goal**: Beyond the current GitHub Action, provide an org-wide GitHub App for automated check runs across all repositories [docs/ROADMAP.md:107]().

- **Implementation**: A centralized service that manages graph builds and posts check-run annotations directly into the GitHub UI.

### Team Sync (Shared Graph)
**Goal**: Allow teams to share a pre-built knowledge graph via git-tracked storage or a central registry to avoid redundant builds on every developer machine [docs/ROADMAP.md:108]().

- **Implementation**: Support for versioned database snapshots (`graph.db`) and environment-controlled data directories.

### Memgraph Support
**Goal**: Support Memgraph as an alternative backend for monorepos (>50k files) where NetworkX and SQLite performance may hit limits [docs/ROADMAP.md:109]().

- **Implementation**: A new storage abstraction layer to support Cypher queries, extending the current `GraphStore` logic while maintaining the `Qualified Name` as the unique identifier.

---

## Ongoing Enhancements

### Language Support Expansion
The system currently supports 30+ languages and formats [docs/USAGE.md:144](). Ongoing work includes deepening the semantics for Rust trait identities, C# receiver calls, and PHP static resolution [CHANGELOG.md:26-30, 91-98, 108-111]().

### Performance & Scaling
- **Monorepo Support**: Optimization for large-scale dependency trees via bounded change-analysis controls like `CRG_MAX_TRANSITIVE_FRONTIER` and `CRG_TOOL_TIMEOUT` [docs/ROADMAP.md:31, 109]().
- **Incremental Updates**: Maintaining the <2s update performance through hash-based change detection and SQLite WAL mode [README.md:115, docs/FEATURES.md:41]().

### Integration & Reliability
- **AI Coding Platforms**: Continuous updates for Claude Code, Gemini CLI, and CodeBuddy [CHANGELOG.md:102-103](), [docs/ROADMAP.md:38]().
- **Reliability Fixes**: Hardened daemon startup and Windows path mapping to ensure persistent background monitoring [CHANGELOG.md:13-14, docs/ROADMAP.md:43-52]().

Sources: [docs/ROADMAP.md:1-115](), [CHANGELOG.md:1-115](), [docs/USAGE.md:1-144]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code_review_graph/embeddings.py](code_review_graph/embeddings.py)
- [code_review_graph/graph.py](code_review_graph/graph.py)
- [code_review_graph/http_origin_guard.py](code_review_graph/http_origin_guard.py)
- [code_review_graph/incremental.py](code_review_graph/incremental.py)
- [code_review_graph/main.py](code_review_graph/main.py)
- [code_review_graph/parser.py](code_review_graph/parser.py)
- [code_review_graph/tools/docs.py](code_review_graph/tools/docs.py)
- [docs/LEGAL.md](docs/LEGAL.md)
- [tests/fixtures/sample.swift](tests/fixtures/sample.swift)
- [tests/test_embeddings.py](tests/test_embeddings.py)
- [tests/test_graph.py](tests/test_graph.py)
- [tests/test_http_origin_guard.py](tests/test_http_origin_guard.py)
- [tests/test_incremental.py](tests/test_incremental.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_multilang.py](tests/test_multilang.py)
- [tests/test_parser.py](tests/test_parser.py)

</details>



This page provides definitions for codebase-specific terms, technical jargon, and domain concepts used throughout the `code-review-graph` project. It serves as a reference for onboarding engineers to understand the internal mechanics and data models.

## Core Domain Concepts

### Blast Radius
The set of code entities (functions, classes, files) and tests that are transitively affected by a change to a specific source entity. It is calculated using a Breadth-First Search (BFS) over the dependency graph [code_review_graph/graph.py:3-6]().

### Impact Radius
Specifically refers to the result of the `get_impact_radius_tool` which traverses the graph to find all downstream consumers of a modified code block [code_review_graph/graph.py:21-21](). It uses BFS traversal up to a `MAX_IMPACT_DEPTH` to identify affected nodes [code_review_graph/graph.py:22-36]().

### Qualified Name (QName)
A unique string identifier for any code entity in the graph. It typically follows the format `path/to/file.ext::EntityName` or `path/to/file.ext::ClassName.method_name` [code_review_graph/graph.py:57-67](). The `GraphStore` uses this as a unique key in the `nodes` table to prevent duplicate nodes during incremental updates [code_review_graph/graph.py:79-79]().

### Execution Flow
A sequence of function calls representing a logical path through the application, starting from an entry point (e.g., an API handler, CLI command, or test). The system traces call chains from these entry points and identifies affected flows during code reviews [code_review_graph/main.py:40-45]().

### Code Community
A cluster of highly interconnected code entities. The system uses clustering algorithms (like the Leiden algorithm) to detect these communities, which helps in generating architectural overviews and modular documentation [code_review_graph/main.py:54-54]().

### Criticality
A heuristic score assigned to an execution flow or node based on its centrality and presence of security-sensitive keywords. High-criticality nodes are those that handle sensitive data or sit at the intersection of many execution flows [code_review_graph/graph.py:156-162]().

**Sources:** [code_review_graph/graph.py:1-179](), [code_review_graph/main.py:32-64]()

---

## Technical Components

### GraphStore
The core storage engine backed by **SQLite**. It manages three primary tables: `nodes`, `edges`, and `metadata` [code_review_graph/graph.py:74-121](). It uses **WAL (Write-Ahead Logging)** mode to allow concurrent reads while writing [code_review_graph/graph.py:196-196]().

### EmbeddingStore
A specialized storage layer for vector embeddings. It maps `qualified_name` identifiers to high-dimensional vectors to enable semantic search [code_review_graph/embeddings.py:29-30](). It supports local providers like `all-MiniLM-L6-v2` (384-dim) and cloud providers like OpenAI, Google Gemini, MiniMax, or Voyage AI [code_review_graph/embeddings.py:68-200]().

### CodeParser
The Tree-sitter-based engine that converts source code into `NodeInfo` and `EdgeInfo` objects [code_review_graph/parser.py:1-5](). It supports multi-language parsing including Python, TypeScript, Go, Rust, Java, and more [tests/test_multilang.py:1-10]().

### TsconfigResolver
A utility that resolves TypeScript path aliases (e.g., `@/components/Button`) to actual file system paths by reading `tsconfig.json`, ensuring accurate edge extraction in monorepos [code_review_graph/parser.py:43-43]().

**Sources:** [code_review_graph/graph.py:185-220](), [code_review_graph/embeddings.py:1-200](), [code_review_graph/parser.py:1-50]()

---

## Data Structures

### NodeInfo & EdgeInfo
The intermediate data structures used by the parser before they are persisted to the database.

| Class | Purpose |
| :--- | :--- |
| `NodeInfo` | Defines a structural entity (File, Class, Function, Type, Test) [code_review_graph/parser.py:38-38]() |
| `EdgeInfo` | Defines a relationship (CALLS, IMPORTS_FROM, INHERITS, etc.) [code_review_graph/parser.py:38-38]() |

### cell_index
In Jupyter or Databricks notebooks (`.ipynb`), the `cell_index` tracks which specific code cell an entity belongs to, allowing the graph to point to precise locations within a notebook [code_review_graph/parser.py:46-51]().

**Sources:** [code_review_graph/parser.py:38-51](), [code_review_graph/graph.py:124-154]()

---

## Search & Optimization

### FTS5 (Full-Text Search)
A SQLite virtual table module used for high-performance keyword matching across node names and content. The system utilizes FTS for efficient text-based queries [code_review_graph/main.py:153-160]().

### RRF (Reciprocal Rank Fusion)
An algorithm used to merge results from different search strategies (e.g., combining keyword search from FTS5 with semantic vector search) to produce a single ranked list of relevant code entities.

### Debounce
A mechanism used in `watch` mode to delay graph updates until a user has stopped typing for a short duration, preventing excessive re-parsing during active development [code_review_graph/incremental.py:31-37]().

**Sources:** [code_review_graph/main.py:153-160](), [code_review_graph/incremental.py:1-40]()

---

## System Architecture Diagrams

### From Natural Language to Code Entity Space
This diagram illustrates how a user's natural language request is resolved into specific code entities stored in the `GraphStore`.

```mermaid
graph TD
    "User_Claude_CLI" -- "Find callers of 'login'" --> "FastMCP_Server[main.py]"
    "FastMCP_Server[main.py]" -- "query_graph_tool()" --> "GraphStore[graph.py]"
    "GraphStore[graph.py]" -- "SELECT * FROM nodes WHERE name='login'" --> "SQLite_graph.db"
    "SQLite_graph.db" -- "Qualified Name: auth.py::login" --> "GraphStore[graph.py]"
    "GraphStore[graph.py]" -- "SELECT source_qualified FROM edges WHERE target_qualified=..." --> "SQLite_graph.db"
    "SQLite_graph.db" -- "Results: [api.py::handle_auth]" --> "GraphStore[graph.py]"
    "GraphStore[graph.py]" -- "GraphNode(kind='Function', name='handle_auth')" --> "FastMCP_Server[main.py]"
    "FastMCP_Server[main.py]" -- "Found callers: api.py" --> "User_Claude_CLI"
```
Sources: [code_review_graph/graph.py:185-220](), [code_review_graph/main.py:58-64]()

### Parser Data Flow: Code to Graph
This diagram shows how the `CodeParser` translates raw source files into the structured entities defined in the `Glossary`.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        "Source_File[.py / .ts / .rs]"
    end

    subgraph "Code_Entity_Space"
        "Tree-sitter_AST"
        "CodeParser[parser.py]"
        "NodeInfo_Node"
        "EdgeInfo_Edge"
        "GraphStore[graph.py]"
    end

    "Source_File[.py / .ts / .rs]" --> "CodeParser[parser.py]"
    "CodeParser[parser.py]" -- "detect_language()" --> "Tree-sitter_AST"
    "Tree-sitter_AST" -- "AST Traversal" --> "CodeParser[parser.py]"
    "CodeParser[parser.py]" -- "Instantiate" --> "NodeInfo_Node"
    "CodeParser[parser.py]" -- "Instantiate" --> "EdgeInfo_Edge"
    "NodeInfo_Node" --> "GraphStore[graph.py]"
    "EdgeInfo_Edge" --> "GraphStore[graph.py]"
    "GraphStore[graph.py]" -- "upsert_node()" --> "SQLite_nodes_table"
```
Sources: [code_review_graph/parser.py:1-5](), [code_review_graph/graph.py:198-218]()

---

## Miscellaneous Jargon

*   **SFC (Single File Component):** Specifically refers to Vue components where the parser handles `<script>` and `<template>` blocks [tests/test_multilang.py:1-10]().
*   **TOCTOU (Time-of-Check to Time-of-Use):** A race condition concern addressed by the `GraphStore` using WAL mode and transactional integrity [code_review_graph/graph.py:193-196]().
*   **SECURITY_KEYWORDS:** A list of sensitive strings (e.g., `password`, `secret`) used to flag potentially dangerous execution flows.
*   **file_hash:** A hash of a file's content, stored in the `nodes` table to detect if a file has changed since the last build [code_review_graph/graph.py:89-89]().
*   **schema_version:** An integer in the `metadata` table used to track database migrations [code_review_graph/graph.py:200-207]().
*   **WAL (Write-Ahead Logging):** A SQLite journaling mode that improves concurrency by allowing readers to proceed while a writer is active [code_review_graph/graph.py:196-196]().

**Sources:** [code_review_graph/graph.py:74-207](), [code_review_graph/parser.py:46-51]()
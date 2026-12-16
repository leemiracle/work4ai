<!-- source: DeepWiki mcp.deepwiki.com · repo tirth8205/code-review-graph · page 4 User Guides · fetched 2026-11-19 -->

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


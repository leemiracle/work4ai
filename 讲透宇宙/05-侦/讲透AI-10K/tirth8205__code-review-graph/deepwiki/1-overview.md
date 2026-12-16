<!-- source: DeepWiki mcp.deepwiki.com · repo tirth8205/code-review-graph · page 1 Overview · fetched 2026-11-19 -->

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


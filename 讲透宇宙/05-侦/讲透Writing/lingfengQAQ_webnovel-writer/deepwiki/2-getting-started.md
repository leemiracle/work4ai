<!-- source: DeepWiki mcp.deepwiki.com · repo lingfengQAQ/webnovel-writer · page 2 Getting Started · fetched 2026-11-12 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude-plugin/marketplace.json
- README.md
- webnovel-writer/.claude-plugin/plugin.json
- webnovel-writer/scripts/chapter_outline_loader.py
- webnovel-writer/scripts/data_modules/tests/test_init_project_pruning.py
- webnovel-writer/scripts/data_modules/tests/test_reasoning_engine.py
- webnovel-writer/scripts/init_project.py
- webnovel-writer/templates/output/state-schema.md

</details>



This page guides you through installing the `webnovel-writer` system, configuring external API services, and creating your first novel project. By the end of this guide, you will have a working project structure and understand the basic workflow for planning and writing chapters.

For detailed information about specific commands, see [Skills (User Commands)](#4). For advanced configuration options, see [Configuration System](#3.4). For troubleshooting installation issues, see [Troubleshooting and Recovery](#9).

---

## Prerequisites

Before installing `webnovel-writer`, ensure your environment meets these requirements:

| Dependency | Version | Purpose |
|------------|---------|---------|
| **Python** | ≥ 3.10 | Runs core data modules and Dashboard backend |
| **Claude Code** | Latest | Primary AI interface and skill executor |
| **Git** | Any | Version control and automatic chapter backups |
| **pip** | Latest | Python package installation |

**Optional but Recommended**:
- Text editor with markdown support (for manual outline editing)
- PowerShell (for running tests via `run_tests.ps1`)

Sources: [README.md:4-5](), [README.md:32-36](), [docs/operations.md:97-98]()

---

## Installation

### Step 1: Install Plugin

The system is distributed as a Claude Code plugin. You can install it from the official Marketplace:

```bash
claude plugin marketplace add lingfengQAQ/webnovel-writer --scope user
claude plugin install webnovel-writer@webnovel-writer-marketplace --scope user
```

> **Note**: Use `--scope project` instead of `--scope user` if you only want the plugin active in the current directory.

Sources: [README.md:23-30]()

### Step 2: Install Python Dependencies

Install the required Python packages for the writing pipeline and the Dashboard:

```bash
python -m pip install -r https://raw.githubusercontent.com/lingfengQAQ/webnovel-writer/HEAD/requirements.txt
```

This installs dependencies from both the core scripts and the visualization dashboard.

Sources: [README.md:32-38](), [requirements.txt:1-3]()

---

## Environment Configuration

The system requires external API access for **embedding** (semantic search) and **reranking** (relevance scoring). Configuration is managed through environment variables.

### Configuration Loading Order

The system loads configuration in the following priority:
1. **Process Environment Variables** (Highest priority)
2. **Project Root `.env`** (Specific to one novel)
3. **Global User `.env`** (`~/.claude/webnovel-writer/.env`)

Sources: [docs/rag-and-config.md:15-19]()

### Creating the .env File

Navigate to your project directory and create a `.env` file based on the example provided in the repository:

```bash
cp .env.example .env
```

**Minimum Configuration Example**:

```bash
EMBED_BASE_URL=https://api-inference.modelscope.cn/v1
EMBED_MODEL=Qwen/Qwen3-Embedding-8B
EMBED_API_KEY=your_embed_api_key

RERANK_BASE_URL=https://api.jina.ai/v1
RERANK_MODEL=jina-reranker-v3
RERANK_API_KEY=your_rerank_api_key
```

> **Fallback Behavior**: If no `EMBED_API_KEY` is provided, the RAG system will automatically fallback to BM25 keyword search.

Sources: [README.md:50-68](), [docs/rag-and-config.md:21-36]()

---

## Project Initialization

Initialize your novel project using the `/webnovel-init` skill in Claude Code.

### Directory Hierarchy

The system operates across four distinct directory levels to separate the engine from the creative content:

```mermaid
graph TD
    subgraph "Claude Workspace"
        WR["WORKSPACE_ROOT"]
        CP[".claude/"]
        PTR[".webnovel-current-project"]
    end
    
    subgraph "Plugin Cache (External)"
        PR["CLAUDE_PLUGIN_ROOT"]
        SK["skills/"]
        AG["agents/"]
        SC["scripts/"]
    end
    
    subgraph "Novel Project"
        NR["PROJECT_ROOT"]
        DATA[".webnovel/"]
        TEXT["正文/ (Content)"]
        OUT["大纲/ (Outlines)"]
        SET["设定集/ (Settings)"]
    end
    
    WR --> CP
    CP --> PTR
    PTR -.->|Points to| NR
    NR --> DATA
    NR --> TEXT
    NR --> OUT
    NR --> SET
    PR --> SK
    PR --> AG
    PR --> SC
```

**Diagram: Directory hierarchy bridging the Workspace, the Plugin source, and the specific Project files.**

Sources: [docs/operations.md:3-44]()

### Initialization Usage

In Claude Code, execute:

```bash
/webnovel-init
```

The command will:
1. Prompt for a book title.
2. Create a `PROJECT_ROOT` sub-directory under your current workspace.
3. Write the project location to the `.webnovel-current-project` pointer file.
4. Generate the standard directory structure (`正文/`, `大纲/`, `设定集/`).

For details on initialization modes (Quick/Standard/Deep), see [Project Initialization](#2.2).

Sources: [README.md:40-48](), [docs/operations.md:5-22]()

---

## First Workflow: Plan and Write

After initialization, follow this basic workflow to create your first chapter.

### Step 1: Planning

```bash
/webnovel-plan 1
```
Creates the volume and chapter outlines. For details, see [webnovel-plan](#4.2).

### Step 2: Writing

```bash
/webnovel-write 1
```
Triggers the full dual-agent writing pipeline.

```mermaid
sequenceDiagram
    participant U as User
    participant CA as Context Agent (Read)
    participant CL as Claude (Generator)
    participant RV as Review Agents (Check)
    participant DA as Data Agent (Write)

    U->>CA: /webnovel-write [chapter]
    CA->>CA: Assemble Context Pack
    Note over CA: Reads state.json, index.db, RAG
    CA->>CL: Provide Context + Instructions
    CL->>CL: Generate Chapter Content
    CL->>RV: Parallel 5-D Review
    Note over RV: High-point, Consistency, Pacing, etc.
    RV->>CL: Polish & Redline Fixes
    CL->>DA: Final Content
    DA->>DA: Extract Entities & Update DB
    Note over DA: Writes index.db, vectors.db, state.json
    DA->>U: Chapter Finished + Git Backup
```

**Diagram: The Dual-Agent workflow showing the transition from "Natural Language" generation to "Code Entity" storage in the Data Layer.**

Sources: [docs/architecture.md:27-50](), [README.md:190-219]()

---

## Verification and Dashboard

### Preflight Check
If you encounter path resolution issues, run the unified preflight check:
```bash
python -X utf8 "<CLAUDE_PLUGIN_ROOT>/scripts/webnovel.py" --project-root "<WORKSPACE_ROOT>" preflight
```

### Visualization
Launch the read-only visualization panel to view your project status:
```bash
/webnovel-dashboard
```
The Dashboard provides a read-only view of your entity graph, chapter progress, and "Reading Power" (cool-point) distribution.

Sources: [README.md:78-92]()

---

## Further Reading
- [Installation and Configuration](#2.1) — Detailed API and environment setup.
- [Project Initialization](#2.2) — Detailed breakdown of initialization modes and directory structure.
- [Core Architecture](#3) — Deep dive into the storage and agent systems.

---


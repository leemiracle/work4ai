<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/data-formulator · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.python-version](.python-version)
- [CODESPACES.md](CODESPACES.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [package.json](package.json)
- [public/screenshot-stock-price-live.webp](public/screenshot-stock-price-live.webp)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)
- [yarn.lock](yarn.lock)

</details>



This page provides a high-level guide for installing and running Data Formulator. It covers the primary installation methods, initial configuration, and the basic workflow to create your first visualization.

For detailed installation instructions, see [Installation](#2.1). For step-by-step tutorials, see [Quick Start Guide](#2.2). For advanced configuration options, see [Configuration](#2.3). For development setup, see [Local Development Setup](#8.1).

## Purpose and Scope

This guide helps technical users:
- Install Data Formulator using `uv`, `pip`, or local development setup.
- Configure LLM API keys via environment variables or the UI.
- Understand the "Formulate" workflow combining UI encodings with Natural Language.
- Navigate the core system components and their associated code entities.

## Installation Overview

Data Formulator offers several installation paths depending on whether you are an end-user, a developer, or using cloud environments.

```mermaid
graph TB
    Start["Choose Installation Method"]
    
    UvPip["Option 1: UV / PIP<br/>(Easiest for Users)"]
    Codespaces["Option 2: GitHub Codespaces<br/>(Cloud-based)"]
    Dev["Option 3: Local Development<br/>(Full Control)"]
    
    UvRun["uvx data_formulator"]
    PipInstall["pip install data_formulator"]
    
    CSCreate["codespaces.new/<br/>microsoft/data-formulator"]
    CSAuto["postCreateCommand<br/>.devcontainer/devcontainer.json"]
    
    DevClone["Clone repository"]
    DevSetup["uv sync<br/>yarn install"]
    DevRun["uv run data_formulator --dev<br/>yarn start"]
    
    AppRunning["Data Formulator<br/>Running"]
    
    Start --> UvPip
    Start --> Codespaces
    Start --> Dev
    
    UvPip --> UvRun
    UvPip --> PipInstall
    PipInstall --> AppRunning
    UvRun --> AppRunning
    
    Codespaces --> CSCreate
    CSCreate --> CSAuto
    CSAuto --> AppRunning
    
    Dev --> DevClone
    DevClone --> DevSetup
    DevSetup --> DevRun
    DevRun --> AppRunning
    
    AppRunning --> Config["Configure API Keys<br/>via ModelSelectionDialog"]
```

**Installation Method Comparison**

| Method | Command | Best For | Requires |
|--------|---------|----------|----------|
| **uvx** | `uvx data_formulator` | Instant execution | [uv](https://docs.astral.sh/uv/) |
| **pip** | `pip install data_formulator` | Standard Python users | Python 3.11+ |
| **Codespaces** | [Open in Codespaces] | No local setup | GitHub Account |
| **Development** | `uv sync` + `yarn start` | Contributors | Python, Node.js, Yarn |

Sources: [README.md:89-115](), [DEVELOPMENT.md:1-25](), [.devcontainer/devcontainer.json:21-21]()

## Initial Configuration

Data Formulator requires access to Large Language Models (LLMs) to perform data transformations and report generation. 

### Model Configuration Flow

The system uses `litellm` to provide a unified interface to multiple providers.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Show revenue by month'"]
    end

    subgraph "Code Entity Space"
        UI_Dialog["ModelSelectionDialog.tsx"]
        Redux_Config["dfSlice: modelConfigs"]
        Backend_Client["litellm_client.py: Client"]
        Env_Vars["python-dotenv: .env"]
    end

    UserIntent --> UI_Dialog
    UI_Dialog -->|Dispatches| Redux_Config
    Env_Vars -->|Loaded by| Backend_Client
    Redux_Config -->|Used by| Backend_Client
    Backend_Client -->|Calls| LLM_API["LLM Provider (OpenAI/Azure/etc)"]
```

### Configuration Methods

1.  **Environment Variables**: Create a `.env` file in the root directory. The backend uses `python-dotenv` to load these at startup [DEVELOPMENT.md:39-44]().
2.  **UI Settings**: Click the model icon in the `AppBar` to open the `ModelSelectionDialog` [src/app/components/dialogs/ModelSelectionDialog.tsx]().
3.  **Model Slots**: The system supports configuring different models for different tasks (e.g., a "reasoning" model for complex transformations and a faster model for simple chart styling).

Sources: [DEVELOPMENT.md:41-44](), [pyproject.toml:34-34](), [README.md:79-79]()

## Basic Usage Workflow

Data Formulator uses a "Data Thread" approach where every transformation creates a new node in a lineage graph.

### 1. Loading Data
Users can load data via the `UnifiedDataUploadDialog`. The backend supports local files (CSV, Excel, JSON), clipboard pasting, and external database connectors [pyproject.toml:47-62](). Data is stored in a session-specific `DuckDB` instance [pyproject.toml:36-36]().

### 2. The "Formulate" Loop
The core interaction happens in the `EncodingShelfCard`.

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL["'Bin age into 10y groups'"]
    end

    subgraph "Code Entity Space"
        Shelf["EncodingShelfCard.tsx"]
        Agent["AnalystAgent (skill: visualize)"]
        Sandbox["SandboxSession (Python/SQL)"]
        Thread["DataThread.tsx"]
    end

    NL --> Shelf
    Shelf -->|Triggers| Agent
    Agent -->|Generates Code| Sandbox
    Sandbox -->|Creates Table| Thread
    Thread -->|Renders| Chart["Vega-Lite / Flint Chart"]
```

1.  **Map Encodings**: Drag fields to `x`, `y`, or `color` channels.
2.  **Specify Intent**: Type a field name that doesn't exist or provide a natural language instruction.
3.  **Formulate**: The `AnalystAgent` generates Python or SQL code to transform the data [README.md:69-69]().
4.  **Execute**: Code runs in a `SandboxSession` (local subprocess or Docker) to produce a new table [DEVELOPMENT.md:180-188]().

### 3. Visualizing and Refining
Charts are rendered using the `Flint` semantic chart engine [README.md:51-51](). Users can refine charts using the `Restyle Agent` or by branching the `Data Thread` to explore alternative visualizations.

Sources: [README.md:41-48](), [README.md:69-69](), [DEVELOPMENT.md:182-187]()

## Next Steps

- **[Installation](#2.1)**: Detailed steps for local, Docker, and cloud setups.
- **[Quick Start Guide](#2.2)**: A step-by-step tutorial using sample data.
- **[Configuration](#2.3)**: Detailed reference for environment variables and model selection.
- **[System Architecture](#3)**: Deep dive into the React/Flask/DuckDB stack.

---


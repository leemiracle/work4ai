# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- README.en.md
- README.ja.md
- README.md
- assets/logo.svg
- assets/studio-dashboard.png
- assets/wechat-group-v23.jpg
- package.json
- packages/cli/package.json
- packages/core/package.json
- packages/studio/package.json
- pnpm-lock.yaml
- skills/SKILL.md

</details>



## Purpose and Scope

InkOS is a multi-agent novel production system designed to automate the end-to-end process of writing, auditing, and revising long-form fiction and interactive content. It addresses the fundamental challenges of LLM-generated content—narrative drift, character amnesia, and "AI-style" prose—through a persistent state management system called **Truth Files** and a specialized 10-agent pipeline. 

With the release of v1.6.0, InkOS has expanded from a story-writing tool into a comprehensive **Story Creation AI Agent** system, supporting interactive film/games with branching story graphs, traceable web research, and a pluggable **Skill System** for specialized domain knowledge.

**Sources:** [README.md:35-37](), [README.en.md:28-30](), [packages/cli/package.json:2-4](), [CHANGELOG.md:7-15]()

## System Capabilities

InkOS provides a professional-grade workbench for automated fiction production across multiple interfaces:

*   **Multi-Agent Pipeline**: Orchestrates agents (Radar, Planner, Composer, Architect, Writer, Auditor, Reviser, etc.) to handle specific creative and logical tasks [skills/SKILL.md:12-16]().
*   **Truth Files System**: Maintains 7 canonical markdown/JSON files that track world state, character matrices, and plot hooks to ensure long-term continuity [skills/SKILL.md:17-18]().
*   **InkOS Studio 1.6**: A local Web workbench (Vite + React + Hono) for visual book management, real-time progress tracking, and truth file editing. It now includes a visual editor for interactive film story graphs [packages/studio/package.json:2-7](), [CHANGELOG.md:11-12]().
*   **Interactive Film & Play**: Support for branching story graphs, variables/flags, relationship states, and exportable interactive project packages [README.en.md:37-37]().
*   **Runtime Skill System**: Allows injecting professional rules and prompt packs (e.g., detective play, screenplay formatting) into the chat surface via `@skill-id` [README.md:119-122]().
*   **Traceable Web Research**: A `research_web` tool that generates sourced Markdown reports for worldbuilding, era details, and market analysis without polluting the story canon [CHANGELOG.md:13-13]().
*   **AIGC Detection & Mitigation**: Built-in 33-dimension auditing that detects "AI-tell" markers and automatically triggers "anti-detect" revision loops [skills/SKILL.md:52-52]().
*   **Multi-Model Routing**: Ability to assign different LLMs to different agents (e.g., Claude for writing, GPT-4o for auditing) to balance cost and quality [README.md:231-236]().

**Sources:** [README.md:40-63](), [README.en.md:33-68](), [skills/SKILL.md:10-18](), [CHANGELOG.md:9-15]()

## Core Architecture & Data Flow

InkOS operates as a monorepo consisting of three primary packages that share a unified interaction kernel.

### Package Structure

| Package | Role | Key Technologies |
| :--- | :--- | :--- |
| `packages/core` | The engine: contains agents, state management, and the pipeline. | TypeScript, Zod, TypeBox, Pi-AI [packages/core/package.json:57-66]() |
| `packages/cli` | CLI entry point and the React-Ink TUI dashboard. | Commander.js, Ink, React [packages/cli/package.json:51-62]() |
| `packages/studio` | Web-based workbench and API server. | Hono, Vite, React, Tailwind, Zustand [packages/studio/package.json:33-59]() |

**Sources:** [package.json:26-31](), [packages/core/package.json:2-4](), [packages/cli/package.json:51-53](), [packages/studio/package.json:3-4]()

### Bridging Natural Language to Code Entities

The system exposes a shared interaction kernel that allows natural language prompts to trigger specific code-level actions. This is unified into a single **Action Surface** where heavy actions are confirmed by the user before execution.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'Write the next chapter'"]
        SkillCmd["'@detective-play investigate the clue'"]
        ResearchCmd["'Research 1920s Shanghai fashion'"]
    end

    subgraph "Interaction Kernel (Action Surface)"
        Router["InteractionRouter<br/>(Intent Analysis)"]
        SkillLoader["SkillManager<br/>(Load .inkos/skills/)"]
    end

    subgraph "Code Entity Space (packages/core/)"
        WriteNext["PipelineRunner.writeNextChapter()"]
        PlayStep["PlayEngine.step()"]
        ResearchTool["WebResearcher.research_web()"]
        WriterAgent["WriterAgent.run()"]
        Auditor["ContinuityAuditor.audit()"]
    end

    UserPrompt --> Router
    SkillCmd --> SkillLoader
    SkillLoader --> Router
    ResearchCmd --> Router
    Router -->|"triggers"| WriteNext
    Router -->|"triggers"| PlayStep
    Router -->|"triggers"| ResearchTool
    WriteNext --> WriterAgent
    WriterAgent --> Auditor
```

**Title:** Interaction Kernel to Core Engine Mapping

**Sources:** [README.md:109-115](), [README.en.md:94-100](), [CHANGELOG.md:7-15](), [skills/SKILL.md:19-34]()

## The Truth Files System

Continuity is maintained through the **Truth Files**, which act as the system's long-term memory. These files are persisted as validated JSON (`story/state/*.json`) with Markdown projections for human readability.

```mermaid
graph LR
    subgraph "Canonical Truth Files"
        CS["current_state.md<br/>(World/Context)"]
        CM["character_matrix.md<br/>(Knowledge/Relations)"]
        PH["pending_hooks.md<br/>(Foreshadowing)"]
        PL["particle_ledger.md<br/>(Resources/Stats)"]
        EA["emotional_arcs.md<br/>(Character Growth)"]
        SB["subplot_board.md<br/>(Pacing/Arcs)"]
        ChSum["chapter_summaries.md<br/>(History)"]
    end

    subgraph "State Management (packages/core/state/)"
        SM["StateManager.ts"]
        Val["Zod/TypeBox Validators"]
        DB["SQLite memory.db"]
    end

    Writer["WriterAgent"] -->|"Settlement Phase"| SM
    SM --> Val
    Val -->|"Immutable Update"| CS & CM & PH & PL & EA & SB & ChSum
    SM -->|"Vector-like retrieval"| DB
    Auditor["ContinuityAuditor"] -->|"Reads"| CS & CM & PH & PL & EA & SB & ChSum
```

**Title:** Truth Files Persistence and Validation Flow

**Sources:** [skills/SKILL.md:12-18](), [README.md:59-60](), [CHANGELOG.md:22-23]()

## Multi-Agent Production Pipeline

The production of a single chapter follows a rigorous three-phase lifecycle:

1.  **Planning Phase**: The `PlannerAgent` generates a `ChapterIntent` and `HookAgenda`. The `ComposerAgent` compiles the `RuleStack` (L1-L4 priority) and relevant context, utilizing section-level outline selection to manage context windows [CHANGELOG.md:40-41]().
2.  **Writing & Settlement Phase**:
    *   **Creative**: `WriterAgent` produces the prose draft using governed context (protected vs. compressible layers) [README.en.md:56-56]().
    *   **Settlement**: `Observer` and `Reflector` agents extract facts to update the Truth Files via the `StateManager` [skills/SKILL.md:15-15]().
3.  **Quality Loop**:
    *   `Normalizer` adjusts length without truncation [CHANGELOG.md:97-98]().
    *   `Auditor` runs a 33-dimension check (character memory, logic, AI-tells).
    *   `Reviser` applies "spot-fixes" or full rewrites until critical issues are cleared.

**Sources:** [skills/SKILL.md:10-16](), [README.md:231-236](), [README.en.md:56-56](), [CHANGELOG.md:40-46]()

## Technology Stack

*   **Runtime**: Node.js >= 20.0.0, pnpm workspaces [package.json:38-40]().
*   **Language**: TypeScript 5.8+ [packages/cli/package.json:68]().
*   **LLM Integration**: Native support for OpenAI, Anthropic (with Thinking budget), DeepSeek, MiniMax, Kimi, and custom OpenAI-compatible transports [README.md:199-204]().
*   **Validation**: `zod` and `@sinclair/typebox` for schema enforcement [packages/core/package.json:60-65]().
*   **Storage**: Filesystem-based Markdown/JSON state + SQLite `memory.db` for temporal memory and retrieval [skills/SKILL.md:17-17]().
*   **UI Frameworks**: React 19, Hono (API), Tailwind CSS, Lucide, Framer Motion (Studio), Ink (TUI) [packages/studio/package.json:33-59]().

**Sources:** [package.json:38-40](), [packages/core/package.json:57-66](), [packages/cli/package.json:51-62](), [packages/studio/package.json:33-60]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- README.en.md
- README.ja.md
- README.md
- assets/logo.svg
- assets/studio-dashboard.png
- assets/wechat-group-v23.jpg
- package.json
- packages/cli/package.json
- packages/core/package.json
- packages/studio/package.json
- pnpm-lock.yaml
- skills/SKILL.md

</details>



This page guides you through installing InkOS, configuring LLM providers, and generating your first chapter. By the end, you will have a working InkOS project with at least one book and one generated chapter.

InkOS v1.6.0 offers three primary interfaces: the **Studio Web Workbench** (default), the **TUI Dashboard**, and the **CLI**. All three share a unified interaction kernel. The v1.6.0 update expands these capabilities into interactive film production, scripts, and a pluggable **Skill System**.

For detailed installation instructions and system requirements, see [Installation](#2.1). For a step-by-step tutorial with example outputs, see [Quick Start Tutorial](#2.2). For comprehensive configuration options and environment variable precedence, see [Configuration Setup](#2.3).

---

## Prerequisites

InkOS requires:

| Component | Version | Purpose |
|-----------|---------|---------|
| Node.js | ≥20.0.0 | JavaScript runtime (Node 22+ recommended for temporal memory) |
| pnpm | ≥9.0.0 | Recommended package manager for development |
| npm | Any | Package installation for end users |
| LLM API Access | N/A | OpenAI, Anthropic, DeepSeek, Moonshot, or compatible |

Sources: [package.json:37-40](), [README.en.md:78-82](), [skills/SKILL.md:17-17]()

---

## Overview of Getting Started Workflow

The following diagram shows the complete initialization and first-chapter workflow, mapping user commands to file system operations and code entities.

**Diagram: End-to-End Getting Started Workflow**

```mermaid
graph TB
    subgraph "User Actions"
        U1["npm i -g @actalk/inkos"]
        U2["inkos config set-global"]
        U3["inkos init [project-name]"]
        U4["inkos book create"]
        U5["inkos write next [book-id]"]
    end
    
    subgraph "File System Operations"
        FS1["~/.inkos/.env<br/>(global config)"]
        FS2["project/inkos.json<br/>project/.env<br/>project/.inkos/secrets.json"]
        FS3["story/state/*.json<br/>story/bible.md<br/>story/memory.db"]
        FS4["drafts/chapter_N.md<br/>chapter_summaries.md updated"]
    end
    
    subgraph "Code Entity Space (CLI/Core)"
        CLI1["packages/cli/src/commands/config.ts<br/>configCommand"]
        CLI2["packages/cli/src/commands/init.ts<br/>initCommand"]
        CLI3["packages/cli/src/commands/book.ts<br/>bookCommand"]
        CLI4["packages/cli/src/commands/write.ts<br/>writeCommand"]
        BOOT["packages/cli/src/project-bootstrap.ts<br/>initializeProjectDirectory"]
        CORE_STATE["packages/core/src/state/StateManager.ts<br/>StateManager"]
    end
    
    U1 --> U2
    U2 --> CLI1 --> FS1
    U1 --> U3
    U3 --> CLI2 --> BOOT
    BOOT --> FS2
    
    U4 --> CLI3
    CLI3 --> CORE_STATE --> FS3
    
    U5 --> CLI4
    CLI4 --> FS4
    
    FS1 -.->|"read by config loader"| CLI3
    FS2 -.->|"read by config loader"| CLI4
```

Sources: [packages/cli/package.json:25-27](), [skills/SKILL.md:58-69](), [README.en.md:78-82]()

---

## Installation

Install the InkOS CLI globally via npm:

```bash
npm i -g @actalk/inkos
```

This package provides the `inkos` command which serves as the entry point for the CLI, TUI, and the Studio web interface. For developers using agents like Claude Code or OpenClaw, InkOS is also available as a **ClawHub Skill**.

For details, see [Installation](#2.1).

Sources: [README.en.md:78-90](), [packages/cli/package.json:2-3]()

---

## Configuration Approaches

InkOS distinguishes between **Studio Visual Configuration** and **CLI/Environment Configuration**. They are designed to coexist without silent overwriting.

**Diagram: Configuration Resolution Hierarchy**

```mermaid
graph TB
    subgraph "Configuration Sources"
        CLI_ARGS["CLI Flags<br/>--service, --model"]
        ENV_VARS["Environment Variables<br/>INKOS_LLM_*"]
        PROJECT_DOTENV["Project .env"]
        GLOBAL_DOTENV["~/.inkos/.env"]
        STUDIO_SECRETS[".inkos/secrets.json"]
        INKOS_JSON["inkos.json<br/>(Project Service Settings)"]
    end
    
    subgraph "Logic Layer"
        RESOLVE["Config Resolution Logic<br/>(packages/core/src/config/)"]
    end
    
    subgraph "Consumers"
        CLIENT["LLMClient<br/>(packages/core/src/llm/)"]
        STUDIO["Studio API Server<br/>(packages/studio/src/api/)"]
    end
    
    CLI_ARGS --> RESOLVE
    ENV_VARS --> RESOLVE
    PROJECT_DOTENV --> RESOLVE
    GLOBAL_DOTENV --> RESOLVE
    STUDIO_SECRETS --> RESOLVE
    INKOS_JSON --> RESOLVE
    
    RESOLVE --> CLIENT
    RESOLVE --> STUDIO
```

Sources: [README.ja.md:103-105](), [README.ja.md:158-158](), [skills/SKILL.md:63-69]()

---

## Quick Start: First Novel

To start writing immediately using the default web interface:

1.  **Initialize**: `inkos init my-novel`
2.  **Launch Studio**: `cd my-novel && inkos`
3.  **Configure**: Go to "Model Settings" in the browser and add your API keys.
4.  **Create**: Click "Create Book" and follow the prompts.

For a pure CLI workflow or multi-model routing (e.g., assigning different models to `writer` and `auditor`), see [Quick Start Tutorial](#2.2).

Sources: [README.en.md:106-121](), [skills/SKILL.md:58-78]()

---

## The Core Writing Cycle

When you run `inkos write next` or use the Studio "Write" action, the system executes a multi-agent pipeline:

1.  **Planning**: `PlannerAgent` and `ComposerAgent` generate chapter intent and compile the `RuleStack`.
2.  **Drafting**: `WriterAgent` produces prose based on the governed context.
3.  **Settlement**: `Observer` and `Settler` phases update the **Truth Files** persisted as schema-validated JSON.
4.  **Quality Control**: `AuditorAgent` performs a **37-dimension** check (AI-tell detection, continuity, logic).
5.  **Revision**: `ReviserAgent` applies "Spot-Fix" patches to address auditor issues.

For details on configuration and the 15+ built-in genre profiles, see [Configuration Setup](#2.3).

Sources: [skills/SKILL.md:12-17](), [README.en.md:33-43](), [CHANGELOG.md:174-182]()

---

## Next Steps

*   **[Installation](#2.1)** — System requirements and pnpm workspace structure.
*   **[Quick Start Tutorial](#2.2)** — Step-by-step walkthrough of the `init` → `book create` → `write next` flow.
*   **[Configuration Setup](#2.3)** — LLM configuration, service presets, and the `inkos doctor` tool.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- package.json
- packages/cli/package.json
- packages/cli/src/__tests__/daemon.test.ts
- packages/cli/src/__tests__/project-bootstrap.test.ts
- packages/cli/src/__tests__/studio-runtime.test.ts
- packages/cli/src/__tests__/studio.test.ts
- packages/cli/src/__tests__/tui-command.test.ts
- packages/cli/src/commands/init.ts
- packages/cli/src/commands/studio.ts
- packages/cli/src/commands/tui.ts
- packages/cli/src/program.ts
- packages/cli/src/project-bootstrap.ts
- packages/core/package.json
- packages/studio/package.json
- pnpm-lock.yaml

</details>



This page covers the installation of InkOS, system requirements, package structure, and initial project setup. For detailed LLM configuration after installation, see [Configuration Setup](). For a guided walkthrough of creating your first book, see [Quick Start Tutorial]().

---

## System Requirements

InkOS requires the following environment to run:

| Requirement | Minimum Version | Notes |
|-------------|-----------------|-------|
| **Node.js** | `22.0.0` | Required for modern ESM and performance [packages/cli/package.json:65]() |
| **pnpm** | `9.0.0` | Required for monorepo workspace management [package.json:39]() |
| **Operating System** | Any | Linux, macOS, Windows supported |

The engine requirements are defined in the root [package.json:37-40](). While the root specifies `node >=20.0.0`, the specific CLI, Core, and Studio packages are developed and tested against Node 22 [packages/cli/package.json:65](), [packages/core/package.json:69](), [packages/studio/package.json:64]().

**Sources:** [package.json:37-40](), [packages/cli/package.json:65](), [packages/core/package.json:69](), [packages/studio/package.json:64]()

---

## Package Architecture

InkOS is structured as a pnpm monorepo consisting of three primary packages. Understanding this architecture clarifies the data flow between the CLI, the Core engine, and the Studio web interface.

### Monorepo Structure

```mermaid
graph TB
    subgraph "Workspace Packages"
        CLI["@actalk/inkos<br/>(packages/cli)"]
        Core["@actalk/inkos-core<br/>(packages/core)"]
        Studio["@actalk/inkos-studio<br/>(packages/studio)"]
    end
    
    subgraph "Core Package (The Engine)"
        Agents["Agents System<br/>(10-Agent Pipeline)"]
        Interaction["Interaction Kernel<br/>(Natural Language Router)"]
        State["StateManager<br/>(Truth Files)"]
    end
    
    subgraph "CLI Package (The Interface)"
        Bin["inkos binary<br/>(Commander.js)"]
        TUI["InkTuiApp<br/>(React + Ink)"]
    end
    
    subgraph "Studio Package (The Workbench)"
        Hono["Hono API Server<br/>(Backend)"]
        Vite["Vite + React<br/>(Frontend)"]
    end
    
    CLI -->|"depends on"| Core [packages/cli/package.json:52]()
    CLI -->|"depends on"| Studio [packages/cli/package.json:53]()
    Studio -->|"depends on"| Core [packages/studio/package.json:34]()
    
    User["User Command"] --> Bin
    Bin --> TUI
    Bin --> Studio
    TUI --> Interaction
    Studio --> Interaction
```

The core logic resides in `@actalk/inkos-core` [packages/core/package.json:2](), which provides the multi-agent pipeline and state management. The CLI package `@actalk/inkos` [packages/cli/package.json:2]() acts as the distribution wrapper, bundling both the TUI and the Studio web workbench.

**Sources:** [packages/cli/package.json:1-62](), [packages/core/package.json:1-66](), [packages/studio/package.json:1-60](), [package.json:27-36]()

---

## Installation Methods

### Global Installation (Recommended)

To install InkOS globally and make the `inkos` command available everywhere:

```bash
npm install -g @actalk/inkos
```

This installs version `1.6.0` [packages/cli/package.json:3]() and links the binary entry point `dist/index.js` defined at [packages/cli/package.json:25-27]().

### Development Installation from Source

For developers wanting to contribute or use the latest features from the repository:

```bash
# 1. Clone the repository
git clone https://github.com/Narcooo/inkos.git
cd inkos

# 2. Install dependencies (Requires pnpm 9+)
pnpm install

# 3. Build all packages in the workspace
pnpm build

# 4. Start development mode (Parallel watch)
pnpm dev
```

The `pnpm dev` command uses the `--parallel` flag [package.json:28]() to ensure that `tsc --watch` in the core package does not block the startup of the Studio or CLI packages.

**Sources:** [package.json:27-36](), [packages/cli/package.json:38-50](), [pnpm-lock.yaml:1-11]()

---

## Verification and Diagnostics

### System Verification Flow

InkOS uses a shared interaction kernel to validate the environment regardless of whether you use the CLI, TUI, or Studio.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "inkos CLI (packages/cli)"
    participant Core as "Core Kernel (packages/core)"
    participant LLM as "LLM Provider (OpenAI/DeepSeek/etc)"

    User->>CLI: inkos doctor
    CLI->>Core: loadProjectConfig()
    Core-->>CLI: Config Object
    CLI->>Core: validateLLMConnectivity()
    Core->>LLM: GET /models (or fallback)
    alt Success
        LLM-->>Core: 200 OK
        Core-->>CLI: Connection Verified
        CLI-->>User: ✓ System Ready
    else Failure
        LLM-->>Core: Error/Timeout
        Core-->>CLI: Diagnosis (e.g., API Key ASCII check)
        CLI-->>User: ✗ Error details [CHANGELOG.md:126]
    end
```

### The `doctor` Command
The `inkos doctor` command [packages/cli/src/program.ts:71]() is the primary diagnostic tool. It checks:
1. **Node.js Version**: Ensures compatibility with the runtime.
2. **Configuration**: Validates `inkos.json` and `.env` files.
3. **Connectivity**: Tests API endpoints. Recent updates improved robustness for local OpenAI-compatible services [CHANGELOG.md:125-126]().
4. **Service-Specific Fixes**: Automatically identifies issues such as API keys containing non-ASCII characters [CHANGELOG.md:126]().

**Sources:** [packages/cli/src/program.ts:71](), [CHANGELOG.md:125-127]()

---

## Initial Project Setup

### Project Initialization
To start a new writing project, use the `init` command [packages/cli/src/commands/init.ts:7]():

```bash
inkos init my-novel --lang en
```

This triggers the `initializeProjectDirectory` function [packages/cli/src/commands/init.ts:16](), which creates the standard project structure required by the system.

### Directory Structure

| Path | Purpose |
| :--- | :--- |
| `inkos.json` | Project-level configuration and model routing. |
| `.env` | Local secrets (API keys). |
| `books/` | Container for multiple book projects. |
| `genres/` | Custom genre profile YAMLs [packages/core/package.json:40](). |
| `.inkos/research/` | Storage for research reports generated by `research_web` [CHANGELOG.md:22](). |

### Studio Auto-Initialization
If you run `inkos studio` or simply `inkos` in a directory without an existing project, the system will automatically call `ensureProjectDirectoryInitialized` [packages/cli/src/commands/studio.ts:25]() to set up a minimal working environment [packages/cli/src/__tests__/tui-command.test.ts:35-43]().

**Sources:** [packages/cli/src/commands/init.ts:7-47](), [packages/cli/src/commands/studio.ts:24-27](), [packages/cli/src/__tests__/tui-command.test.ts:35-43](), [CHANGELOG.md:22]()

---

## Post-Installation Next Steps

Once installed, you can launch the two primary interfaces:

1.  **Studio (Default)**: Run `inkos`. This starts the Hono-based API server [packages/studio/package.json:48]() and launches the workbench in your browser [packages/cli/src/commands/studio.ts:147]().
2.  **TUI**: Run `inkos tui`. This launches the React-based terminal interface using the `launchTui` entry point [packages/cli/src/program.ts:32]().

For detailed configuration of LLM providers (including OpenAI-compatible custom services and local Ollama instances), refer to [Configuration Setup]().

**Sources:** [packages/cli/src/program.ts:58-60](), [packages/cli/src/commands/studio.ts:118-163](), [packages/cli/src/program.ts:93]()

---

# Page: Quick Start Tutorial

# Quick Start Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.en.md
- README.ja.md
- README.md
- assets/logo.svg
- assets/studio-dashboard.png
- assets/wechat-group-v23.jpg
- packages/cli/src/commands/book.ts
- packages/cli/src/commands/daemon.ts
- packages/cli/src/commands/export.ts
- packages/cli/src/commands/radar.ts
- packages/cli/src/commands/review.ts
- packages/cli/src/commands/status.ts
- packages/cli/src/commands/write.ts
- packages/cli/src/utils.ts
- packages/core/src/__tests__/scheduler.test.ts
- packages/core/src/pipeline/scheduler.ts
- skills/SKILL.md

</details>



This tutorial walks through creating your first InkOS project and generating a chapter using the default multi-agent pipeline. It demonstrates the minimal configuration required to start automated novel production using the `inkos init` → `book create` → `write next` flow.

For installation instructions, see **2.1 Installation**. For detailed configuration options, see **2.3 Configuration Setup**.

---

## Step 1: Initialize Project

The `init` command sets up the project structure and default configuration files. You can initialize a new directory or the current one.

**Command:**
```bash
inkos init my-novel --lang en
```

**What happens:**
The initialization process executes the following:
1.  **Directory Creation**: Creates the project folder (if a name is provided).
2.  **Configuration Scaffolding**: Generates a default `inkos.json` and a template `.env` file [README.md:160-163]().
3.  **Language Pinning**: Sets the default writing language (e.g., `en` or `zh`) in the config [README.en.md:74-74]().

### Project Structure Created
```mermaid
graph TD
    Root["Project Root/"]
    InkosJSON["inkos.json<br/>(System Config)"]
    DotEnv[".env<br/>(Secrets/Keys)"]
    BooksDir["books/<br/>(Book Storage)"]
    RadarDir["radar/<br/>(Market Data)"]
    
    Root --> InkosJSON
    Root --> DotEnv
    Root --> BooksDir
    Root --> RadarDir
```
**Sources:** [README.md:160-163](), [skills/SKILL.md:60-61]()

---

## Step 2: Configure LLM Provider

InkOS requires an LLM to power its agents. You can configure this globally (recommended) so it persists across all your projects.

**Global Configuration:**
```bash
inkos config set-global \
  --provider openai \
  --base-url https://api.openai.com/v1 \
  --api-key-env OPENAI_API_KEY \
  --model gpt-4o
```

**What happens:**
The configuration is saved to `~/.inkos/.env` [README.md:188-194](). InkOS uses a resolution hierarchy where project-level `.env` overrides global config, which in turn overrides `inkos.json` defaults [README.md:213-217]().

**Verification:**
Run the diagnostic tool to ensure your environment is ready:
```bash
inkos doctor
```
The `doctor` command [README.md:201-205]() checks API connectivity and identifies the source of your effective configuration (e.g., `env` vs `studio`) [README.md:208-212]().

**Sources:** [README.md:188-217](), [skills/SKILL.md:63-69]()

---

## Step 3: Create a Book

The `book create` command initializes a specific novel and triggers the `ArchitectAgent` (via `PipelineRunner.initBook`) to build the story foundation.

**Command:**
```bash
inkos book create --title "The Last Delver" --genre litrpg --brief ideas.md
```

**Technical Flow:**
1.  **Book Config Initialization**: `book create` action derives a `bookId` and creates a `BookConfig` object [packages/cli/src/commands/book.ts:34-62]().
2.  **Pipeline Invocation**: A `PipelineRunner` is instantiated with the provided `--brief` passed as `externalContext` [packages/cli/src/commands/book.ts:71-73]().
3.  **Directory Setup**: `StateManager` creates the book directory under `books/` [packages/cli/src/commands/book.ts:36-39]().
4.  **Foundation Generation**: The system generates the story bible and initial truth files to track narrative state [skills/SKILL.md:12-13]().

### Book Internal Structure
| File/Dir | Purpose |
| :--- | :--- |
| `story/state/*.json` | Schema-validated truth files (character_matrix, etc.) [skills/SKILL.md:17-17]() |
| `story/memory.db` | SQLite temporal memory for relevance-based retrieval [skills/SKILL.md:17-17]() |
| `chapters/` | Generated markdown manuscripts [packages/cli/src/commands/write.ts:128-128]() |
| `story/snapshots/` | State backups for each chapter to allow rollbacks [packages/cli/src/commands/write.ts:130-130]() |

**Sources:** [packages/cli/src/commands/book.ts:20-99](), [skills/SKILL.md:12-17](), [packages/cli/src/commands/write.ts:126-130]()

---

## Step 4: Write Next Chapter

The `write next` command runs the core multi-agent pipeline. It is an orchestration of several agents working in sequence.

**Command:**
```bash
inkos write next "the-last-delver" --words 3000 --context "The protagonist enters the first floor."
```

### The 3-Phase Pipeline
The execution follows a strict lifecycle managed by `PipelineRunner` [skills/SKILL.md:12-15]():

1.  **Phase 1: Planning (Creative)**:
    *   `Planner` generates `ChapterIntent`.
    *   `Composer` assembles the `RuleStack` and governs context [skills/SKILL.md:13-13]().
    *   `Writer` produces prose based on selected context and length specs [skills/SKILL.md:14-14]().
2.  **Phase 2: Settlement (State)**:
    *   `Observer` and `Reflector` agents update the persistent truth files (e.g., `particle_ledger`) based on events in the new chapter [skills/SKILL.md:15-15]().
3.  **Phase 3: Quality Loop**:
    *   `Auditor` performs a multi-dimension check for continuity and AI tells [skills/SKILL.md:15-15]().
    *   `Reviser` handles critical issues identified by the auditor [skills/SKILL.md:15-15]().

### System Data Flow (CLI to Interaction Kernel)
```mermaid
sequenceDiagram
    participant CLI as "inkos CLI (write.ts)"
    participant SM as "StateManager"
    participant PR as "PipelineRunner"
    participant Agent as "WriterAgent / AuditorAgent"
    
    CLI->>SM: "resolveBookId(bookIdArg)"
    CLI->>SM: "loadBookConfig(bookId)"
    CLI->>PR: "writeNextChapter(bookId, wordCount)"
    PR->>Agent: "generate/audit/revise cycle"
    Agent-->>PR: "ChapterResult"
    PR->>SM: "saveChapterIndex() / snapshotState()"
    PR-->>CLI: "WriteResult"
    CLI->>CLI: "formatWriteNextResultLines()"
```
**Sources:** [packages/cli/src/commands/write.ts:13-86](), [skills/SKILL.md:12-15](), [packages/cli/src/utils.ts:174-202]()

---

## Step 5: Review and Export

InkOS operates with human-in-the-loop gates. Generated chapters stay in a "ready-for-review" or "audit-failed" state until approved.

**Workflow:**
1.  **List Pending**: `inkos review list` shows chapters awaiting approval [packages/cli/src/commands/review.ts:9-81]().
2.  **Approve**: `inkos review approve [book-id] [chapter]` marks the status as `approved` in the chapter index [packages/cli/src/commands/review.ts:108-145]().
3.  **Export**: `inkos export [book-id] --format epub` uses `writeExportArtifact` to package the manuscript [packages/cli/src/commands/export.ts:6-45]().

### Interaction Summary
| Action | Command | Code Entity Involved |
| :--- | :--- | :--- |
| **Check Status** | `inkos status` | `StateManager.loadChapterIndex` [packages/cli/src/commands/status.ts:34-34]() |
| **Approve All** | `inkos review approve-all` | `StateManager.saveChapterIndex` [packages/cli/src/commands/review.ts:170-170]() |
| **Rewrite** | `inkos write rewrite` | `StateManager.restoreState` [packages/cli/src/commands/write.ts:164-164]() |
| **Autonomous** | `inkos up` | `Scheduler` [packages/cli/src/commands/daemon.ts:43-63]() |

**Sources:** [packages/cli/src/commands/review.ts:9-185](), [packages/cli/src/commands/export.ts:6-45](), [packages/cli/src/commands/status.ts:10-138](), [packages/cli/src/commands/daemon.ts:43-63]()

---

# Page: Configuration Setup

# Configuration Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/cli/src/__tests__/cli-integration.test.ts
- packages/cli/src/__tests__/doctor.test.ts
- packages/cli/src/commands/config.ts
- packages/cli/src/commands/doctor.ts
- packages/core/src/__tests__/config-loader.test.ts
- packages/core/src/__tests__/provider.test.ts
- packages/core/src/__tests__/service-resolver.test.ts
- packages/core/src/llm/provider.ts
- packages/core/src/llm/service-presets.ts
- packages/core/src/llm/service-resolver.ts
- packages/core/src/models/project.ts
- packages/core/src/utils/config-loader.ts

</details>



This page explains InkOS's configuration system, covering LLM provider settings, the multi-tier configuration hierarchy (global, project, environment), secrets management, and the `inkos doctor` diagnostic tool for troubleshooting.

## Configuration Architecture

InkOS uses a tiered configuration system with explicit precedence rules to support both single-user convenience (global config) and multi-project flexibility. The system resolves settings from multiple sources into a unified `ProjectConfig` object via the `loadProjectConfig` function [packages/core/src/utils/config-loader.ts:12-29]().

### Configuration Resolution Hierarchy

The configuration loader follows a strict priority order when resolving values.

```mermaid
graph TB
    subgraph "High Priority"
        EnvVars["Environment Variables<br/>(INKOS_LLM_*)"]
    end
    
    subgraph "Project Scope"
        ProjectEnv["Project .env<br/>(project/.env)"]
        InkosJSON["inkos.json<br/>(Project Config File)"]
        ProjectSecrets["Project Secrets<br/>(.inkos/secrets.json)"]
    end
    
    subgraph "Global Scope"
        GlobalEnv["Global .env<br/>(~/.inkos/.env)"]
    end

    EnvVars --> Merge["resolveEffectiveLLMConfig()"]
    ProjectEnv --> Merge
    ProjectSecrets --> Merge
    GlobalEnv --> Merge
    InkosJSON --> Merge
    
    Merge --> FinalConfig["Resolved ProjectConfig"]
    
    FinalConfig --> CreateClient["createLLMClient()"]
    CreateClient --> LLMClient["LLMClient Instance"]
```

**Configuration Resolution Order:**
1. **Environment Variables**: Highest priority (e.g., `INKOS_LLM_API_KEY`). [packages/core/src/models/project.ts:26]()
2. **Project `.env`**: Overrides for a specific project directory. [packages/core/src/utils/config-loader.ts:20]()
3. **Global `~/.inkos/.env`**: Shared settings across all projects on the machine. [packages/core/src/utils/config-loader.ts:7]()
4. **`inkos.json`**: The base project structure defined by `ProjectConfigSchema`. [packages/core/src/models/project.ts:127-174]()

Sources: [packages/core/src/utils/config-loader.ts:12-29](), [packages/core/src/models/project.ts:127-174](), [packages/core/src/llm/provider.ts:146-160]()

## LLM Configuration Parameters

InkOS abstracts LLM interactions through the `LLMConfig` schema, which supports OpenAI, Anthropic, and custom OpenAI-compatible providers.

### Core Configuration Schema

The configuration is validated using Zod schemas in `ProjectConfigSchema` [packages/core/src/models/project.ts:127-174](). Notably, in version 2.0.0+, `maxTokens` is no longer a user-configurable field in the project config; it is automatically derived from the `modelCard` in the provider bank via `lookupModel` [packages/core/src/llm/provider.ts:148-154]().

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `provider` | `enum` | Required | `anthropic`, `openai`, or `custom`. [packages/core/src/models/project.ts:22]() |
| `service` | `string` | `"custom"` | Service identifier (e.g., `deepseek`, `moonshot`). [packages/core/src/models/project.ts:23]() |
| `baseUrl` | `string` | Required | API endpoint URL. [packages/core/src/models/project.ts:25]() |
| `apiKey` | `string` | `""` | Authentication key. [packages/core/src/models/project.ts:26]() |
| `model` | `string` | Required | Model identifier (e.g., `gpt-4o`). [packages/core/src/models/project.ts:27]() |
| `temperature` | `number` | `0.7` | Sampling temperature (0.0 to 2.0). [packages/core/src/models/project.ts:29]() |
| `thinkingBudget` | `number` | `0` | Token budget for reasoning/thinking modes. [packages/core/src/models/project.ts:30]() |
| `apiFormat` | `enum` | `chat` | `chat` or `responses`. [packages/core/src/models/project.ts:33]() |
| `configSource` | `enum` | `env` | `env` (CLI/Env priority) or `studio` (Web UI priority). [packages/core/src/models/project.ts:24]() |

Sources: [packages/core/src/models/project.ts:21-38](), [packages/core/src/llm/provider.ts:145-154]()

## Global vs. Project Settings

### Global Configuration (`~/.inkos/.env`)
Shared settings are stored in `GLOBAL_ENV_PATH`. This allows you to set your API keys once and use them across multiple novel projects [packages/cli/src/commands/config.ts:102-125]().

### Project Configuration (`inkos.json`)
The `inkos.json` file defines project-specific behavior, such as daemon schedules and model overrides for specific agents. The schema is defined by `ProjectConfigSchema` [packages/core/src/models/project.ts:127-174]().

### Service Presets
InkOS includes built-in presets for major providers (DeepSeek, Anthropic, MiniMax, etc.) in `SERVICE_PRESETS` [packages/core/src/llm/service-presets.ts:19-51](). These presets define default temperatures, writing temperatures (e.g., 1.5 for DeepSeek), and supported API types [packages/core/src/llm/service-presets.ts:22-33]().

Sources: [packages/core/src/llm/service-presets.ts:19-51](), [packages/core/src/models/project.ts:127-174](), [packages/cli/src/commands/config.ts:90-125]()

## Secrets Management

InkOS follows a strict security policy: **API keys should not be committed to version control**. They are managed via environment variables, global env files, or a project-specific `secrets.json` file.

### Secrets Resolution Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        User["User Configures API Key"]
    end

    subgraph "Code Entity Space"
        Load["loadProjectConfig()"]
        GetSecret["getServiceApiKey()"]
        SecretsFile[".inkos/secrets.json"]
        EnvVar["process.env.INKOS_LLM_API_KEY"]
    end

    User --> Load
    Load --> EnvVar
    Load --> GetSecret
    GetSecret --> SecretsFile
```

1. **Environment Variables**: The system checks for keys like `INKOS_LLM_API_KEY` or service-specific keys (e.g., `DEEPSEEK_API_KEY`) [packages/core/src/llm/service-resolver.ts:132-138]().
2. **Project Secrets**: The `resolveServiceModel` function calls `getServiceApiKey` to look for keys in `<project>/.inkos/secrets.json` [packages/core/src/llm/service-resolver.ts:63]().
3. **Local Exemption**: API keys are optional for `localhost` or `127.0.0.1` endpoints (e.g., Ollama or local proxies) [packages/core/src/utils/llm-endpoint-auth.ts:1-10](), [packages/core/src/__tests__/config-loader.test.ts:39-62]().

Sources: [packages/core/src/llm/service-resolver.ts:61-68](), [packages/core/src/utils/llm-endpoint-auth.ts:1-10](), [packages/core/src/__tests__/config-loader.test.ts:155-191]()

## Model Overrides per Agent

InkOS allows fine-grained control over which model each agent uses. This is configured via the `modelOverrides` field in `ProjectConfig` [packages/core/src/models/project.ts:141]().

**Configuration Example via CLI:**
```bash
inkos config set-model writer --model claude-3-5-sonnet-20241022 --provider anthropic
```
This command updates the `modelOverrides` in `inkos.json` [packages/cli/src/commands/config.ts:177-200]().

Sources: [packages/core/src/models/project.ts:99-112](), [packages/cli/src/commands/config.ts:177-200]()

## The `inkos doctor` Command

The `doctor` utility diagnoses setup issues and verifies environment health [packages/cli/src/commands/doctor.ts:94-230]().

### Diagnostic Pipeline

1. **Environment Check**: Verifies Node.js version (Node 20+ required) and checks for SQLite memory support (Node 22+) [packages/cli/src/commands/doctor.ts:113-123]().
2. **Runtime Repair**: Can automatically write `.nvmrc` and `.node-version` files via `--repair-node-runtime` [packages/cli/src/commands/doctor.ts:101-110]().
3. **Config Validation**: Ensures `inkos.json`, `.env`, and global configs are present and valid [packages/cli/src/commands/doctor.ts:130-157]().
4. **LLM Connectivity**: Probes the configured endpoint using `buildDoctorProbePlans` to test combinations of `apiFormat` and `stream` [packages/cli/src/commands/doctor.ts:15-37]().
5. **Model Discovery**: Attempts to fetch available models from the provider's `/models` endpoint using `fetchDoctorModels` to suggest corrections if the configured model is invalid [packages/cli/src/commands/doctor.ts:75-92]().

Sources: [packages/cli/src/commands/doctor.ts:1-230](), [packages/cli/src/runtime-requirements.ts:1-10]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- README.en.md
- README.ja.md
- README.md
- assets/logo.svg
- assets/studio-dashboard.png
- assets/wechat-group-v23.jpg
- package.json
- packages/cli/package.json
- packages/core/package.json
- packages/studio/package.json
- pnpm-lock.yaml
- skills/SKILL.md

</details>



This document describes the overall architecture of InkOS, including its package structure, core design principles, and how major subsystems interact. For detailed information on specific subsystems, see [System Overview](#3.1), [Package Structure](#3.2), [Multi-Agent Pipeline](#3.3), [Truth Files System](#3.4), and [LLM Provider Integration](#3.5).

## Overview

InkOS is implemented as a TypeScript monorepo with three primary packages: `@actalk/inkos` (CLI & TUI), `@actalk/inkos-core` (Engine), and `@actalk/inkos-studio` (Web Workbench). The system follows a multi-agent architecture where a 10-agent pipeline collaborates to produce novel chapters. State persistence is maintained through a canonical "truth files" system that ensures narrative continuity. LLM integration is provider-agnostic, supporting OpenAI, Anthropic, DeepSeek, MiniMax, and custom OpenAI-compatible endpoints. [README.md:34-38](), [README.en.md:28-31]()

The architecture addresses three key challenges in AI-generated long-form fiction:
1.  **Memory consistency** — Seven truth files track world state and character arcs. [skills/SKILL.md:17-18]()
2.  **Quality control** — A 37-dimension audit system (expanded from 26) with automated revision loops. [README.md:161-164](), [CHANGELOG.md:34-34]()
3.  **Interface Flexibility** — Shared interaction kernel across CLI, TUI, and Studio. [README.md:42-44](), [CHANGELOG.md:7-15]()

## Monorepo Structure

InkOS uses `pnpm` workspaces to manage its packages and interdependencies. [package.json:38-43](), [pnpm-lock.yaml:11-22]()

```
inkos/
├── packages/
│   ├── cli/                 # @actalk/inkos (CLI + TUI)
│   │   └── src/ui/          # Ink-based TUI components
│   ├── core/                # @actalk/inkos-core (Engine)
│   │   ├── src/agents/      # 10-agent implementations
│   │   ├── src/interaction/ # Shared interaction kernel
│   │   └── src/state/       # State & Truth File management
│   └── studio/              # @actalk/inkos-studio (Web UI)
│       ├── src/api/         # Hono-based API server
│       └── src/components/  # React/Vite workbench
```

**Package Responsibilities:**

| Package | Responsibility | Entry Point |
| :--- | :--- | :--- |
| `@actalk/inkos` | CLI commands and React/Ink TUI dashboard | [packages/cli/package.json:25-27]() |
| `@actalk/inkos-core` | Multi-agent pipeline, state logic, and LLM abstraction | [packages/core/package.json:21-36]() |
| `@actalk/inkos-studio` | Web-based workbench and API server | [packages/studio/package.json:6-7]() |

Sources: [package.json:1-44](), [packages/cli/package.json:51-62](), [packages/core/package.json:1-36](), [packages/studio/package.json:1-7]()

## High-Level System Architecture

The following diagram illustrates the relationship between the three primary interfaces and the shared core engine.

**System Component Diagram**

```mermaid
graph TB
    subgraph "Interface_Layer"
        CLI["CLI_Commands<br/>(packages/cli/src/commands/)"]
        TUI["TUI_Dashboard<br/>(packages/cli/src/ui/)"]
        Studio["Studio_Workbench<br/>(packages/studio/src/)"]
    end
    
    subgraph "Interaction_Kernel"
        NLRouter["NL_Action_Surface<br/>(packages/core/src/interaction/)"]
        SessionMgr["Session_Manager"]
        Execution["Execution_Controller"]
    end
    
    subgraph "Core_Engine"
        subgraph "Multi-Agent_Pipeline"
            Pipeline["PipelineRunner"]
            Agents["10_Specialized_Agents<br/>(Radar_to_Reviser)"]
        end
        
        subgraph "Persistence_&_State"
            StateMgr["StateManager"]
            TruthFiles["7_Truth_Files<br/>(Markdown/JSON)"]
            MemoryDB["SQLite_Memory_DB<br/>(story/memory.db)"]
        end
        
        subgraph "LLM_Layer"
            LLMClient["LLM_Client_Factory"]
            Providers["Multi-Provider_Support"]
        end
    end

    CLI --> NLRouter
    TUI --> NLRouter
    Studio --> NLRouter
    
    NLRouter --> Pipeline
    Pipeline --> Agents
    Agents --> LLMClient
    Agents --> StateMgr
    
    StateMgr --> TruthFiles
    StateMgr --> MemoryDB
    LLMClient --> Providers
```

Sources: [README.md:42-44](), [README.en.md:37-41](), [skills/SKILL.md:10-18](), [CHANGELOG.md:28-37]()

## Design Principles

### Unified Interaction Kernel
InkOS 1.6+ routes Studio Chat, TUI, and CLI natural-language entry points through a unified "action surface". This ensures that heavy actions (like book creation or chapter writing) require confirmation and that completion is derived from real tool results rather than model prose. [README.md:42-44](), [README.en.md:37-37](), [CHANGELOG.md:15-16]()

### Context Governance
Long-form context is split into **protected** and **compressible** layers. High-priority content like author intent and active hooks are protected, while session history is summarized or compressed only when context budgets are tight to reduce old-history drift. [README.en.md:38-38](), [CHANGELOG.md:40-42]()

### Natural Language Space to Code Entity Space
The following diagram bridges user-facing concepts to the internal code structures that handle them.

**Entity Mapping Diagram**

```mermaid
graph LR
    subgraph "Natural_Language_Space_(User)"
        Intent["'Continue_current_book'"]
        Brief["Creative_Brief_MD"]
        Play["'Pick_up_the_sword'"]
        Research["'Research_Xuanhuan_trends'"]
    end

    subgraph "Code_Entity_Space_(System)"
        ActionSurface["interaction/ActionSurface.ts"]
        Architect["agents/ArchitectAgent.ts"]
        PlayEngine["interaction/PlayEngine.ts"]
        Radar["agents/RadarAgent.ts"]
        State["state/StateManager.ts"]
    end

    Intent --> ActionSurface
    Brief --> Architect
    Play --> PlayEngine
    Research --> Radar
    ActionSurface --> State
    Architect --> State
    PlayEngine --> State
    Radar --> State
```

Sources: [README.md:94-97](), [README.en.md:37-41](), [skills/SKILL.md:10-18](), [CHANGELOG.md:11-16]()

## Core Agent Pipeline

The system employs a 10-agent pipeline to handle the complexities of novel production. [skills/SKILL.md:12-16]()

| Agent | Responsibility | Phase |
| :--- | :--- | :--- |
| **Radar** | Scans market trends and reader preferences. | Planning |
| **Planner** | Generates Chapter Intent and Hook Agenda. | Planning |
| **Composer** | Compiles RuleStack and selects outline sections. | Planning |
| **Architect** | Generates story bibles and volume outlines. | Foundation |
| **Writer** | Produces prose with length governance and craft rules. | Creative |
| **Observer** | Extracts facts and reflects on the new prose. | Settlement |
| **Settler** | Updates the 7 Truth Files with extracted facts. | Settlement |
| **Normalizer** | Adjusts chapter length (LengthNormalizerAgent). | Quality |
| **Auditor** | Performs 37-dimension continuity and quality checks. | Quality |
| **Reviser** | Handles critical issues and spot-fixes. | Quality |

Sources: [skills/SKILL.md:12-16](), [README.md:50-58](), [CHANGELOG.md:34-34]()

## State and Truth Files

InkOS maintains narrative continuity through a persistent state system. All critical story data is stored in `story/state/*.json` (validated by Zod schemas) and projected into human-readable Markdown "Truth Files". [skills/SKILL.md:17-18](), [README.md:127-130]()

**Truth File Mapping**

```mermaid
classDiagram
    class StateManager {
        +snapshotState()
        +rollbackToChapter()
        +updateTruthFiles()
    }
    class TruthFiles {
        current_state.md
        particle_ledger.md
        pending_hooks.md
        chapter_summaries.md
        subplot_board.md
        emotional_arcs.md
        character_matrix.md
    }
    StateManager --> TruthFiles : manages
```

Sources: [README.md:175-188](), [skills/SKILL.md:17-18](), [CHANGELOG.md:121-122]()

## LLM Integration

The LLM layer provides a unified transport for various providers. It supports multi-model routing, allowing users to assign different models to different agents (e.g., a high-creativity model for the `Writer` and a high-logic model for the `Auditor`). [README.md:186-197](), [README.en.md:152-163]()

Key features include:
*   **Provider Bank**: Pre-configured settings for Google Gemini, Moonshot, MiniMax, DeepSeek, and more. [README.md:115-120](), [CHANGELOG.md:91-97]()
*   **Aggregator Support**: Native entries for [kkaiapi](https://kkaiapi.com/) and OpenRouter. [README.md:58-59](), [README.en.md:75-82]()
*   **Flexible Config**: Supports Studio visual settings, global `.env`, and project-specific secrets. [README.md:103-104](), [README.en.md:98-99]()

For details, see [LLM Provider Integration](#3.5).

Sources: [README.md:103-197](), [README.en.md:98-163](), [CHANGELOG.md:91-97]()

---

# Page: System Overview

# System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- README.en.md
- README.ja.md
- README.md
- assets/arch-memory.svg
- assets/arch-pipeline.svg
- assets/arch-system.svg
- assets/logo.svg
- assets/studio-dashboard.png
- assets/wechat-group-v23.jpg
- package.json
- packages/cli/package.json
- packages/core/package.json
- packages/studio/package.json
- pnpm-lock.yaml
- skills/SKILL.md

</details>



This page describes the high-level architecture of InkOS, including its package structure, system layers, data flow patterns, and key subsystems. For detailed package organization, see [Package Structure](#3.2). For agent-specific architecture, see [Multi-Agent Pipeline](#3.3). For persistent state mechanisms, see [Truth Files System](#3.4). For LLM integration details, see [LLM Provider Integration](#3.5).

## Purpose and Scope

InkOS is a TypeScript monorepo implementing a multi-agent system for automated novel production. The architecture is designed to solve long-form fiction continuity problems through specialized agents, canonical truth files, and provider-agnostic LLM integration. Since version 1.5, the system features a **Unified Action Surface** that powers three primary interfaces: the CLI, a React-based TUI (Terminal User Interface), and the Studio web workbench. [README.md:31-42](), [README.en.md:29-41](), [skills/SKILL.md:10-15]()

## Monorepo Structure

InkOS consists of three primary npm packages organized in a pnpm workspace:

```mermaid
graph TB
    subgraph "Monorepo Root"
        subgraph "@actalk/inkos"
            CLI["packages/cli/<br/>CLI + TUI Dashboard<br/>React/Ink Interface"]
        end

        subgraph "@actalk/inkos-studio"
            Studio["packages/studio/<br/>Web Workbench<br/>Vite + React + Hono"]
        end
        
        subgraph "@actalk/inkos-core"
            Agents["packages/core/src/agents/<br/>architect, writer,<br/>planner, composer,<br/>auditor, reviser,<br/>radar"]
            Kernel["packages/core/src/interaction/<br/>Unified Action Surface<br/>Action Envelopes + Intents"]
            Play["packages/core/src/play/<br/>PlayRunner<br/>Interactive World Engine"]
            State["packages/core/src/state/<br/>StateManager<br/>Truth Files + snapshots"]
            LLM["packages/core/src/llm/<br/>createLLMClient<br/>Provider Abstraction"]
        end
    end
    
    CLI --> Kernel
    Studio --> Kernel
    CLI --> Agents
    Studio --> Agents
    
    Kernel --> Play
    Kernel --> Agents
    Agents --> State
    Agents --> LLM
    Play --> State
```

**Sources:** [README.md:31-57](), [README.en.md:29-60](), [packages/cli/package.json:51-53](), [packages/core/package.json:2-4]()

The CLI package (`@actalk/inkos`) provides both standard Commander.js commands and a full-screen TUI dashboard. The Studio package (`@actalk/inkos-studio`) provides a local web workbench with a Hono-based API server. Both rely on the Core package (`@actalk/inkos-core`), which contains the business logic, agent pipeline, and the shared interaction kernel. [packages/studio/package.json:34-48](), [packages/cli/package.json:25-27](), [README.md:114-116]()

## The Three Interfaces

InkOS provides three distinct ways to interact with the writing engine, all sharing the same "action surface":

1.  **CLI (Command Line Interface):** Traditional atomic commands (e.g., `inkos write next`) and the `inkos interact --json` entry point for external agents like OpenClaw. [README.md:94-99](), [README.en.md:89-94](), [skills/SKILL.md:94-98]()
2.  **TUI (Terminal User Interface):** A full-screen interactive dashboard built with React and Ink, launched via `inkos tui`. It supports slash commands and conversational creation. [README.md:31-33](), [packages/cli/package.json:57-61](), [README.ja.md:175-178]()
3.  **Studio (Web Workbench):** A Vite + React frontend with a Hono-based API server, launched via `inkos`. It provides visual book management, real-time SSE updates, and an AI assistant panel. [README.md:105-131](), [packages/studio/package.json:22-24](), [CHANGELOG.md:47-52]()

### Unified Action Surface

The interaction kernel acts as the bridge between Natural Language (NL) and system operations. It routes user messages to specific "intents" such as writing, creating short fiction, or launching interactive worlds. Completion is derived from real tool results and files, not from assistant prose. [README.md:42-43](), [skills/SKILL.md:10-15](), [CHANGELOG.md:36-37]()

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserMsg["'Write a short story about a cat'"]
        InteractCmd["inkos interact --message '...'"]
    end

    subgraph "Interaction Kernel [packages/core/src/interaction/]"
        Router["processProjectInteractionRequest"]
        Envelope["ActionPayload / ActionSource"]
        Intents["InteractionIntentType"]
    end

    subgraph "Code Entity Space"
        ShortTool["short_fiction_run"]
        PlayTool["play_start / play_step"]
        WriteTool["write_next_chapter"]
        ResearchTool["research_web"]
    end

    UserMsg --> Router
    InteractCmd --> Router
    Router --> Envelope
    Envelope --> Intents
    Intents -->|Intent: SHORT_RUN| ShortTool
    Intents -->|Intent: PLAY_START| PlayTool
    Intents -->|Intent: WRITE_NEXT| WriteTool
    Intents -->|Intent: RESEARCH| ResearchTool
```

**Sources:** [skills/SKILL.md:23-31](), [CHANGELOG.md:11-15](), [README.en.md:37-40]()

## System Layers and Data Flow

InkOS follows a layered architecture separating the interface, the interaction/orchestration logic, and the persistent state.

```mermaid
graph TB
    subgraph "Interface Layer"
        CLI_Bin["inkos cli"]
        TUI_App["InkTuiApp"]
        Studio_Srv["createStudioServer()"]
    end
    
    subgraph "Kernel & Orchestration"
        IntKernel["processProjectInteractionRequest()"]
        PipeRunner["PipelineRunner"]
        PlayRunner["PlayRunner"]
    end
    
    subgraph "Agent Pipeline"
        ArchAgent["ArchitectAgent"]
        WriterAgent["WriterAgent"]
        PlannerAgent["PlannerAgent"]
        ComposerAgent["ComposerAgent"]
    end
    
    subgraph "Data & Persistence"
        SM["StateManager"]
        Truth["Truth Files (JSON/Markdown)"]
        PlayDB["story/memory.db (SQLite)"]
    end
    
    CLI_Bin & TUI_App & Studio_Srv --> IntKernel
    IntKernel --> PipeRunner & PlayRunner
    PipeRunner --> ArchAgent & WriterAgent & PlannerAgent & ComposerAgent
    ArchAgent & WriterAgent & PlannerAgent & ComposerAgent --> SM
    PlayRunner --> PlayDB
    SM --> Truth
```

**Sources:** [skills/SKILL.md:12-18](), [CHANGELOG.md:28-37](), [packages/studio/package.json:6-7](), [README.md:59-62]()

### The Writing Pipeline Data Flow

The long-form writing flow demonstrates a multi-agent lifecycle:

1.  **Input Governance:** The `PlannerAgent` generates `ChapterIntent`, and the `ComposerAgent` gathers `ContextPackage` and `RuleStack` to preserve author intent and current focus. [skills/SKILL.md:13-13](), [CHANGELOG.md:40-41]()
2.  **Writing:** The `WriterAgent` produces prose based on governed context and length specifications, utilizing a two-phase creative/settlement approach. [skills/SKILL.md:14-14](), [CHANGELOG.md:178-182]()
3.  **Settlement and Review:** The `Observer` and `Reflector` update runtime state. The `ContinuityAuditor` runs 33-dimension quality checks, followed by the `ReviserAgent` for critical issues. [skills/SKILL.md:15-15](), [CHANGELOG.md:59-60]()

## Key Subsystems

### Agent System
Specialized agents implement the production pipeline. Each agent (e.g., `PlannerAgent`, `ComposerAgent`, `WriterAgent`) operates within a governed context where "protected" facts are preserved and "compressible" history is summarized. [skills/SKILL.md:12-15](), [CHANGELOG.md:40-43]()

### State Management
The system manages "Truth Files"—canonical narrative state persisted as schema-validated JSON in `story/state/*.json` with Markdown projections. SQLite temporal memory (`story/memory.db`) enables relevance-based retrieval. [skills/SKILL.md:17-18](), [README.md:59-60]()

### LLM Provider Integration
The system uses a provider-agnostic abstraction layer supporting OpenAI, Anthropic, DeepSeek, and custom OpenAI-compatible endpoints. It features multi-model routing, allowing different agents to be assigned to different models to balance quality and cost. [README.md:151-205](), [skills/SKILL.md:71-78](), [CHANGELOG.md:162-169]()

**Sources:**
- [README.md:31-76, 151-205]()
- [README.en.md:29-74, 100-150]()
- [packages/cli/package.json:1-62]()
- [packages/core/package.json:1-66]()
- [packages/studio/package.json:1-60]()
- [skills/SKILL.md:1-102]()
- [CHANGELOG.md:3-61, 173-182]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/bug_report.yml
- .github/ISSUE_TEMPLATE/config.yml
- .github/ISSUE_TEMPLATE/feature_request.yml
- .github/workflows/ci.yml
- .github/workflows/release.yml
- .gitignore
- .node-version
- .nvmrc
- CHANGELOG.md
- CONTRIBUTING.md
- package.json
- packages/cli/package.json
- packages/cli/src/__tests__/publish-package.test.ts
- packages/cli/src/commands/analytics.ts
- packages/core/package.json
- packages/core/src/__tests__/pipeline-runner-memory-sync.test.ts
- packages/studio/package.json
- pnpm-lock.yaml
- scripts/verify-no-workspace-protocol.mjs

</details>



This document details the physical package organization of InkOS, including the monorepo layout, package dependencies, build system, and distribution structure. For high-level system architecture and data flow, see [3.1 System Overview](). For individual agent implementations, see [5 Core Agents]().

## Monorepo Architecture

InkOS is organized as a **pnpm workspace monorepo** [pnpm-lock.yaml:1-7]() containing three primary packages under `packages/` [package.json:27-31]():

| Package | NPM Name | Purpose |
|---------|----------|---------|
| `packages/cli` | `@actalk/inkos` | CLI entry point, TUI dashboard, and command orchestration [packages/cli/package.json:2-4]() |
| `packages/core` | `@actalk/inkos-core` | Business logic: 10-agent pipeline, state management, LLM abstraction [packages/core/package.json:2-4]() |
| `packages/studio` | `@actalk/inkos-studio` | Web workbench (React + Hono API) for novel management [packages/studio/package.json:2-4]() |

The CLI package acts as the main distribution point, depending on both `core` and `studio` using the `workspace:*` protocol [packages/cli/package.json:51-53]().

### Directory Structure

```mermaid
graph TB
    Root["inkos/<br/>(root workspace)"]
    
    Root --> PackagesDir["packages/"]
    Root --> Scripts["scripts/<br/>(build & release helpers)"]
    Root --> RootPkgJson["package.json<br/>(workspace config)"]
    
    PackagesDir --> CLI["cli/<br/>(@actalk/inkos)"]
    PackagesDir --> Core["core/<br/>(@actalk/inkos-core)"]
    PackagesDir --> Studio["studio/<br/>(@actalk/inkos-studio)"]
    
    CLI --> CLISrc["src/"]
    CLI --> CLIDist["dist/"]
    
    Core --> CoreSrc["src/"]
    Core --> CoreDist["dist/"]
    Core --> CoreGenres["genres/"]
    
    Studio --> StudioSrc["src/"]
    Studio --> StudioApi["src/api/ (Hono)"]
    Studio --> StudioDist["dist/"]
```

**Sources:** [package.json:1-36](), [packages/cli/package.json:1-65](), [packages/core/package.json:1-59](), [packages/studio/package.json:1-72]()

## Package: @actalk/inkos (CLI + TUI)

The CLI package provides the `inkos` executable via the `bin` field [packages/cli/package.json:25-27](). It orchestrates the various writing commands and provides the Terminal User Interface (TUI).

**Key Components:**
* **Commander CLI:** Uses `commander` to define the CLI surface [packages/cli/package.json:54]().
* **TUI Dashboard:** Built with `ink` and `react` to provide an interactive terminal experience [packages/cli/package.json:57-61]().
* **Command Logic:** Orchestrates calls to `@actalk/inkos-core` for operations like `write`, `audit`, and `config` [packages/cli/package.json:52]().

**Dependencies:**
```mermaid
graph LR
    CLI["@actalk/inkos"]
    Core["@actalk/inkos-core"]
    Studio["@actalk/inkos-studio"]
    Ink["ink (TUI engine)"]
    Commander["commander (CLI)"]
    
    CLI -->|"workspace:*"| Core
    CLI -->|"workspace:*"| Studio
    CLI --> Ink
    CLI --> Commander
```

**Sources:** [packages/cli/package.json:51-62](), [CHANGELOG.md:28-37]()

## Package: @actalk/inkos-core (Engine)

The core engine is the "brain" of InkOS. It handles the multi-agent orchestration, continuity auditing, and state persistence [packages/core/package.json:4]().

**Key Modules:**
* **Multi-Agent Pipeline:** Implements the logic for the 10-agent writing flow [packages/core/package.json:4]().
* **Interaction Kernel:** As of v1.5.0, the Studio Chat, TUI, and CLI share a unified interaction kernel for action surfaces [CHANGELOG.md:36-37]().
* **LLM Abstraction:** Built on `@mariozechner/pi-ai` and `@mariozechner/pi-agent-core` to provide provider-agnostic LLM access [packages/core/package.json:58-59]().
* **State Management:** Handles structured narrative memory and truth file persistence [packages/core/src/__tests__/pipeline-runner-memory-sync.test.ts:141-148]().

**Sources:** [packages/core/package.json:1-59](), [CHANGELOG.md:36-37](), [packages/core/src/__tests__/pipeline-runner-memory-sync.test.ts:141-148]()

## Package: @actalk/inkos-studio (Web Workbench)

Studio is a full-stack web application bundled within the monorepo. It serves as the primary visual workbench for story production [packages/studio/package.json:4]().

**Architecture:**
* **Backend:** A Hono-based API server running via `@hono/node-server` [packages/studio/package.json:37, 48]().
* **Frontend:** A React application using Vite, Tailwind CSS, and Zustand for state management [packages/studio/package.json:52, 59, 72]().
* **Real-time Streaming:** Supports SSE for real-time agent updates and chat interaction [CHANGELOG.md:213-215]().

**Sources:** [packages/studio/package.json:1-72](), [CHANGELOG.md:7-16, 213-215]()

## Build System & CI/CD

InkOS uses `pnpm` workspaces for dependency management and `tsc`/`vite` for compilation across the monorepo [package.json:37-40]().

### Build Scripts
The root `package.json` coordinates the build process across all packages [package.json:26-36]():
* `pnpm build`: Executes `pnpm -r build` to compile all packages [package.json:27]().
* `pnpm dev`: Runs `pnpm -r --parallel dev` for cross-package watch mode [package.json:28]().
* `pnpm test`: Runs `vitest` across the workspace [package.json:29]().

### CI/CD Workflow
The CI pipeline (GitHub Actions) ensures build integrity and publish readiness [ .github/workflows/ci.yml:1-10]():
1. **Environment Setup:** Uses Node 20, 22, and 24 with pnpm 9 [ .github/workflows/ci.yml:16, 23]().
2. **Build & Test:** Executes `pnpm build` and `pnpm test` on Ubuntu and Windows [ .github/workflows/ci.yml:31-32]().
3. **Publish Verification:** The `verify-pack` job ensures that the `workspace:` protocol is correctly normalized before publishing [ .github/workflows/ci.yml:52-71]().
4. **Manifest Integrity:** `scripts/verify-no-workspace-protocol.mjs` validates that all internal dependencies point to valid workspace versions [packages/cli/src/__tests__/publish-package.test.ts:133-138]().

**Sources:** [package.json:26-36](), [ .github/workflows/ci.yml:1-72](), [packages/cli/src/__tests__/publish-package.test.ts:127-140]()

## Dependency Graph

The following diagram associates code entities with their package responsibilities:

```mermaid
graph TB
    subgraph "packages/cli (@actalk/inkos)"
        Bin["dist/index.js<br/>(CLI Entry)"]
        TUI["InkTuiApp<br/>(Ink/React Dashboard)"]
        Analytics["analyticsCommand<br/>(commands/analytics.ts)"]
    end
    
    subgraph "packages/core (@actalk/inkos-core)"
        Pipeline["PipelineRunner<br/>(10-Agent Engine)"]
        StateMan["StateManager<br/>(state/manager.ts)"]
        LLMClient["LLMClient<br/>(pi-ai wrapper)"]
    end
    
    subgraph "packages/studio (@actalk/inkos-studio)"
        HonoAPI["src/api/index.ts<br/>(Hono Server)"]
        ViteApp["src/App.tsx<br/>(React Workbench)"]
        ZustandStore["Zustand<br/>(Client State)"]
    end
    
    Bin --> Pipeline
    Bin --> HonoAPI
    Analytics --> StateMan
    TUI --> Pipeline
    HonoAPI --> Pipeline
    Pipeline --> LLMClient
    ViteApp --> ZustandStore
    ViteApp -- "SSE / API" --> HonoAPI
```

**Sources:** [packages/cli/package.json:26](), [packages/cli/src/commands/analytics.ts:5, 15](), [packages/studio/package.json:6, 22](), [CHANGELOG.md:36-37, 213-215](), [packages/core/src/__tests__/pipeline-runner-memory-sync.test.ts:141-148]()

---

# Page: Multi-Agent Pipeline

# Multi-Agent Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/core/src/__tests__/chapter-memo-parser.test.ts
- packages/core/src/__tests__/composer.test.ts
- packages/core/src/__tests__/models.test.ts
- packages/core/src/__tests__/persisted-governed-plan.test.ts
- packages/core/src/__tests__/pipeline-runner.test.ts
- packages/core/src/__tests__/planner-prompts.test.ts
- packages/core/src/__tests__/planner.test.ts
- packages/core/src/__tests__/planning-materials.test.ts
- packages/core/src/__tests__/skill-context-planner.test.ts
- packages/core/src/__tests__/writer.test.ts
- packages/core/src/agents/architect.ts
- packages/core/src/agents/composer.ts
- packages/core/src/agents/continuity.ts
- packages/core/src/agents/planner-prompts.ts
- packages/core/src/agents/planner.ts
- packages/core/src/agents/reviser.ts
- packages/core/src/agents/writer.ts
- packages/core/src/models/input-governance.ts
- packages/core/src/pipeline/persisted-governed-plan.ts
- packages/core/src/pipeline/runner.ts
- packages/core/src/skills/context-planner.ts
- packages/core/src/utils/chapter-memo-parser.ts
- packages/core/src/utils/context-assembly.ts
- packages/core/src/utils/narrative-control.ts

</details>



The multi-agent pipeline is the core orchestration system that produces novel chapters through a sequence of specialized agents. It coordinates a 10-agent lifecycle—Radar, Planner, Composer, Architect, Writer, Observer, Settler, Normalizer, Auditor, and Reviser—organized into three distinct phases: **Planning**, **State Settlement**, and the **Quality Loop**.

This page covers the pipeline architecture, the three-phase lifecycle, and the **Foundation Reviewer** gatekeeper.

---

## The 10-Agent Pipeline

The pipeline employs specialized agents implemented as classes in `packages/core/src/agents/`. The `PipelineRunner` coordinates these agents to transform market trends and story state into finished prose.

### Agent Roles and Responsibilities

| Agent | Class | Primary Responsibility |
|-------|-------|------------------------|
| **Radar** | `RadarAgent` | Scans market trends and platform rankings ([packages/core/src/agents/radar.ts:29-30]()). |
| **Planner** | `PlannerAgent` | Generates `ChapterIntent` and `ChapterMemo` (goals, conflicts, hook agenda) ([packages/core/src/agents/planner.ts:76-173]()). |
| **Composer** | `ComposerAgent` | Compiles the `ContextPackage` and `RuleStack` for the writer ([packages/core/src/agents/composer.ts:83-146]()). |
| **Architect** | `ArchitectAgent` | Generates foundational story bibles, volume outlines, and roles ([packages/core/src/agents/architect.ts:106-160]()). |
| **Writer** | `WriterAgent` | Produces the "Creative Output" (draft prose) using governed prompts ([packages/core/src/agents/writer.ts:135-152]()). |
| **Observer** | `Observer Phase` | Integrated into the settlement flow to extract narrative facts via `buildObserverSystemPrompt` ([packages/core/src/agents/writer.ts:7]()). |
| **Settler** | `Settler Phase` | Reconciles draft facts into the Truth Files via `parseSettlementOutput` ([packages/core/src/agents/writer.ts:8-9]()). |
| **Normalizer** | `LengthNormalizerAgent` | Adjusts prose length to meet platform targets ([packages/core/src/pipeline/runner.ts:13]()). |
| **Auditor** | `ContinuityAuditor` | Validates chapters against 37 dimensions of continuity ([packages/core/src/agents/continuity.ts:18-86]()). |
| **Reviser** | `ReviserAgent` | Performs "Spot-Fix", "Polish", or "Anti-Detect" revisions ([packages/core/src/agents/reviser.ts:32-48]()). |

**Sources:** [packages/core/src/pipeline/runner.ts:8-23](), [packages/core/src/agents/writer.ts:6-9](), [packages/core/src/agents/architect.ts:16-56]()

---

## Pipeline Architecture & Data Flow

The `PipelineRunner` manages the transition from "Natural Language Space" (author intent) to "Code Entity Space" (Truth Files and JSON manifests).

```mermaid
graph TB
    subgraph "Natural Language Space (Markdown)"
        AI["author_intent.md"]
        CF["current_focus.md"]
        VO["volume_map.md"]
    end

    subgraph "Planning Phase (Governed Context)"
        Planner["PlannerAgent<br/>planChapter()"]
        Composer["ComposerAgent<br/>composeGovernedChapter()"]
        Memo["ChapterMemo<br/>(Markdown Sections)"]
        Context["ContextPackage<br/>(JSON/Zod)"]
    end

    subgraph "Execution Phase (State Settlement)"
        Writer["WriterAgent<br/>writeChapter()"]
        Settler["Settler Phase<br/>(Observer + Settler)"]
        Delta["RuntimeStateDelta"]
    end

    subgraph "Truth Files (Code Entity Space)"
        CS["current_state.md"]
        PL["particle_ledger.md"]
        PH["pending_hooks.md"]
        CM["character_matrix.md"]
    end

    AI & CF & VO --> Planner
    Planner --> Memo
    Memo --> Composer
    Composer --> Context
    Context --> Writer
    Writer --> Settler
    Settler --> Delta
    Delta --> CS & PL & PH & CM
```

**Sources:** [packages/core/src/pipeline/runner.ts:10-15](), [packages/core/src/agents/planner.ts:155-163](), [packages/core/src/agents/composer.ts:83-146](), [packages/core/src/models/input-governance.ts:17-23]()

---

## The Three-Phase Lifecycle

### 1. Planning Phase (Input Governance)
The pipeline begins by transforming high-level intent into a **Governed Context**. 
- **PlannerAgent**: Reads `author_intent.md` and `current_focus.md` to derive a specific chapter goal ([packages/core/src/agents/planner.ts:81-92]()). It builds a **Hook Agenda** to decide which subplots to advance or resolve using `gatherPlanningMaterials` ([packages/core/src/agents/planner.ts:103-110]()).
- **ComposerAgent**: Gathers relevant snippets from Truth Files and compiles a `RuleStack` with L1-L4 priority layers to ensure the Writer follows constraints ([packages/core/src/agents/composer.ts:115-116]()).

### 2. State Settlement Phase
InkOS uses a two-step settlement process to prevent narrative drift.
- **Creative Phase**: The `WriterAgent` generates the prose using the `ContextPackage` ([packages/core/src/agents/writer.ts:152-178]()).
- **Observer/Settler Phase**: The system observes the draft and produces a `RuntimeStateDelta` ([packages/core/src/models/runtime-state.ts:30-35]()). This delta updates the Truth Files so the persistent state matches the written content ([packages/core/src/agents/writer.ts:114-123]()).

### 3. Quality Loop (Audit & Revise)
The `ContinuityAuditor` performs a 37-dimension check, including logic, character behavior, and "AI-Tell" analysis ([packages/core/src/agents/continuity.ts:48-86]()).
- If **Critical Issues** are found, the `ReviserAgent` is triggered ([packages/core/src/pipeline/runner.ts:15-16]()).
- The Reviser supports multiple modes including `spot-fix` (surgical patches) and `anti-detect` (style de-AI-ification) ([packages/core/src/agents/reviser.ts:91-109]()).

**Sources:** [packages/core/src/pipeline/runner.ts:10-20](), [packages/core/src/agents/planner.ts:103-115](), [packages/core/src/agents/reviser.ts:91-109]()

---

## Foundation Reviewer: The Gatekeeper

When creating a new book, the **Foundation Reviewer** acts as a quality gate for the Architect's output.

```mermaid
sequenceDiagram
    participant A as ArchitectAgent
    participant R as FoundationReviewerAgent
    participant S as StateManager

    A->>A: generateFoundation()
    A->>R: FoundationReviewerAgent.review()
    Note over R: Scores 10 dimensions<br/>(Consistency, Depth, Pacing...)
    R-->>A: { totalScore, passed, feedback }
    
    alt score < 80
        Note over A: Foundation Rejected
        A->>A: Regenerate with feedback
    else score >= 80
        Note over A: Foundation Approved
        A->>S: saveBookConfig()
    end
```

The reviewer evaluates dimensions like "Lore Consistency" and "Conflict Density." A minimum score of **80/100** is typically required to proceed ([packages/core/src/pipeline/runner.ts:9](), [packages/core/src/agents/foundation-reviewer.ts:9]()).

**Sources:** [packages/core/src/pipeline/runner.ts:8-9](), [packages/core/src/agents/architect.ts:111-124]()

---

## Implementation Details: `PipelineRunner`

The `PipelineRunner` coordinates the flow using a locked execution pattern to prevent state corruption.

### Full Pipeline Sequence

1. **Plan**: `PlannerAgent.planChapter()` creates `chapter-XXXX.intent.md` ([packages/core/src/agents/planner.ts:155-164]()).
2. **Compose**: `composeGovernedChapter()` generates the `ContextPackage` and `RuleStack` ([packages/core/src/agents/composer.ts:83-146]()).
3. **Write**: `WriterAgent.writeChapter()` produces prose and the `RuntimeStateDelta` ([packages/core/src/agents/writer.ts:152-178]()).
4. **Audit**: `ContinuityAuditor` and `analyzeAITells` evaluate the draft ([packages/core/src/pipeline/runner.ts:14-15](), [packages/core/src/agents/ai-tells.ts:21]()).
5. **Revise**: If issues exist, `ReviserAgent` applies fixes ([packages/core/src/agents/reviser.ts:116-131]()).
6. **Settle**: Final truth file updates are persisted via `StateManager` ([packages/core/src/state/manager.ts:23]()).

### Code Entity Mapping

| System Concept | Code Symbol / File Path |
|----------------|-------------------------|
| Pipeline Entry | `PipelineRunner` ([packages/core/src/pipeline/runner.ts:6]()) |
| Intent Storage | `runtime/chapter-XXXX.intent.md` ([packages/core/src/agents/planner.ts:155]()) |
| Rule Stack | `RuleStack` ([packages/core/src/models/input-governance.ts:21]()) |
| State Snapshot | `RuntimeStateSnapshot` ([packages/core/src/agents/writer.ts:41]()) |
| Memory Management| `MemoryDB` ([packages/core/src/state/memory-db.ts:24]()) |

**Sources:** [packages/core/src/pipeline/runner.ts:6-23](), [packages/core/src/agents/planner.ts:155-171](), [packages/core/src/models/input-governance.ts:17-23]()

---

# Page: Truth Files System

# Truth Files System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/core/src/__tests__/architect-phase7.test.ts
- packages/core/src/__tests__/architect.test.ts
- packages/core/src/__tests__/edit-controller.test.ts
- packages/core/src/__tests__/memory-retrieval.test.ts
- packages/core/src/__tests__/runtime-state-store.test.ts
- packages/core/src/__tests__/state-manager.test.ts
- packages/core/src/__tests__/state-projections.test.ts
- packages/core/src/__tests__/state-reducer.test.ts
- packages/core/src/agents/observer-prompts.ts
- packages/core/src/agents/settler-parser.ts
- packages/core/src/agents/settler-prompts.ts
- packages/core/src/interaction/edit-controller.ts
- packages/core/src/models/book.ts
- packages/core/src/models/runtime-state.ts
- packages/core/src/state/manager.ts
- packages/core/src/state/memory-db.ts
- packages/core/src/state/runtime-state-store.ts
- packages/core/src/state/state-bootstrap.ts
- packages/core/src/state/state-projections.ts
- packages/core/src/state/state-reducer.ts
- packages/core/src/utils/memory-retrieval.ts
- packages/core/src/utils/story-markdown.ts
- packages/studio/src/pages/ProjectSettings.tsx

</details>



## Purpose and Scope

The Truth Files System is InkOS's core mechanism for maintaining long-term narrative continuity across hundreds of chapters. It provides seven canonical markdown files that track every aspect of story state—character knowledge, resource inventories, plot hooks, emotional arcs, and interaction histories. These files serve as the single source of truth that prevents common AI writing failures: characters forgetting events, items appearing from nowhere, and plot threads silently dying.

This system bridges the gap between the "Natural Language Space" (Markdown files read by humans and LLMs) and the "Code Entity Space" (Structured JSON state and SQLite temporal indexing).

Sources: [packages/core/src/state/memory-db.ts:1-10](), [packages/core/src/state/runtime-state-store.ts:17-28]()

---

## Core Concept: Single Source of Truth

InkOS maintains narrative continuity by enforcing a strict separation between canonical state and generated prose. The system uses a **State Settlement** phase where the `SettlerAgent` (via the `Settler` phase) extracts changes from the generated chapter and updates the truth files via a `RuntimeStateDelta`.

### Narrative Data Flow

```mermaid
graph TD
    subgraph "Truth Files (Markdown)"
        TF_MD["Markdown Truth Files<br/>(current_state.md, etc.)"]
    end

    subgraph "Code Entity Space"
        RSS["RuntimeStateSnapshot"]
        RSD["RuntimeStateDelta"]
        SR["state-reducer.ts"]
        SB["state-bootstrap.ts"]
        MDB["MemoryDB (SQLite)"]
        SM["StateManager"]
    end

    subgraph "Agent Space"
        WA["WriterAgent"]
        SET["Settler Phase"]
    end

    TF_MD -->|read| WA
    WA -->|generate| SET
    SET -->|parse| RSD
    RSD -->|applyRuntimeStateDelta| SR
    SR -->|update| RSS
    RSS -->|persist| TF_MD
    RSS -->|index| MDB
    TF_MD -.->|repair/sync| SB
    SM -->|acquireBookLock| TF_MD
```

**Anti-pattern prevented:** The LLM never reconstructs world state solely from raw prose in subsequent chapters. It always reads explicit truth files, preventing information loss and hallucination. The `StateManager` ensures that state transitions are atomic by using a file-based lock system (`.write.lock`).

Sources: [packages/core/src/state/state-reducer.ts:25-79](), [packages/core/src/state/manager.ts:100-141](), [packages/core/src/state/memory-db.ts:73-80]()

---

## The Seven Canonical Truth Files

Each book maintains seven truth files in the `books/{bookId}/story/` directory. While these are stored as Markdown for LLM readability, they are mirrored as JSON projections in `story/state/` for high-fidelity programmatic access and indexed in `story/memory.db` for temporal queries.

| File | Purpose | Code Entity / Model |
|------|---------|---------------------|
| `current_state.md` | Character positions, goals, and constraints. | `CurrentStateState` [packages/core/src/models/runtime-state.ts:89-94]() |
| `particle_ledger.md` | Resource tracking: items, money, numerical stats. | `Fact` [packages/core/src/state/memory-db.ts:27-35]() |
| `pending_hooks.md` | Unresolved plot threads and foreshadowing. | `HooksState` [packages/core/src/models/runtime-state.ts:53-57]() |
| `chapter_summaries.md` | Per-chapter condensed history table. | `ChapterSummariesState` [packages/core/src/models/runtime-state.ts:72-76]() |
| `subplot_board.md` | A/B/C subplot tracking and stagnation detection. | `RuntimeStateDelta.subplotOps` [packages/core/src/models/runtime-state.ts:138]() |
| `emotional_arcs.md` | Character emotional progression and triggers. | `RuntimeStateDelta.emotionalArcOps` [packages/core/src/models/runtime-state.ts:139]() |
| `character_matrix.md` | Interaction history and information boundaries. | `RuntimeStateDelta.characterMatrixOps` [packages/core/src/models/runtime-state.ts:140]() |

### Implementation Detail: Dual-Persistence & MemoryDB
InkOS uses a three-tier storage strategy:
1. **Markdown (.md)**: Primary source for LLM prompts. Managed via `story-markdown.ts` for rendering and parsing.
2. **Structured JSON**: Fast loading and Zod validation via `RuntimeStateSnapshot`. Files like `current_state.json` and `hooks.json` reside in the `story/state/` directory.
3. **MemoryDB (SQLite)**: A temporal index using `node:sqlite` (Node 22+) that stores `facts` with `valid_from_chapter` and `valid_until_chapter` for precise historical lookups. It also caches `chapter_summaries` and `hooks` for acceleration.

Sources: [packages/core/src/state/memory-db.ts:82-122](), [packages/core/src/state/state-bootstrap.ts:51-56](), [packages/core/src/utils/memory-retrieval.ts:72-86]()

---

## State Settlement and Delta Application

During the settlement phase, the `SettlerAgent` analyzes the new chapter and produces a `RuntimeStateDelta`. This delta is a JSON object containing `hookOps`, `currentStatePatch`, and `chapterSummary`.

### State Transition Logic

```mermaid
graph LR
    subgraph "Input"
        OLD["RuntimeStateSnapshot (Ch N)"]
        DELTA["RuntimeStateDelta (Ch N+1)"]
    end

    subgraph "Reducer Logic (state-reducer.ts)"
        HO["applyHookOps"]
        CP["applyCurrentStatePatch"]
        SD["applySummaryDelta"]
    end

    subgraph "Output"
        NEW["RuntimeStateSnapshot (Ch N+1)"]
    end

    OLD & DELTA --> HO
    OLD & DELTA --> CP
    OLD & DELTA --> SD
    HO & CP & SD --> NEW
```

### Hook Lifecycle Management
Hooks are managed through `hookOps`. The system enforces strict rules to prevent "Hook Debt":
- **Recyclable Hooks**: The `computeRecyclableHooks` function identifies hooks that have been silent for too long (e.g., 5-10 chapters) and forces the planner to address them.
- **Promotion**: Hooks can be "promoted" (seed vs live) to distinguish between structural rules and active narrative debt.
- **Status Transitions**: Hooks move between `open`, `progressing`, `resolved`, and `deferred`. The `Settler` prompt explicitly forbids "re-stating" a hook as a "promotion" unless the state has actually changed.

Sources: [packages/core/src/utils/memory-retrieval.ts:183-195](), [packages/core/src/agents/settler-prompts.ts:18-28](), [packages/core/src/state/memory-db.ts:48-67]()

---

## State Recovery and Bootstrapping

If structured state is missing or a user manually edits Markdown files, the system uses `bootstrapStructuredStateFromMarkdown` to recover. This process is triggered by `retrieveMemorySelection` to ensure the SQLite index is always in sync with the Markdown authority.

### Recovery and Parsing Pipeline
1. **Markdown Parsing**: `story-markdown.ts` uses specialized parsers like `parsePendingHooksMarkdown` and `parseCurrentStateFacts` to extract data from tables.
2. **Validation**: Extracted data is validated against Zod schemas (e.g., `StateManifestSchema`, `CurrentStateStateSchema`).
3. **Manifest Tracking**: A `manifest.json` tracks the `lastAppliedChapter` and `projectionVersion` to ensure the structured state doesn't drift from the written chapters.

Sources: [packages/core/src/state/state-bootstrap.ts:47-125](), [packages/core/src/utils/memory-retrieval.ts:67-70](), [packages/core/src/utils/story-markdown.ts:188-196]()

---

## Memory Retrieval and Context Selection

When an agent needs context, it calls `retrieveMemorySelection`. This function performs a "Narrative Query" to select the most relevant facts and hooks for the current goal.

### Retrieval Logic
- **Fact Filtering**: Selects facts valid at the current chapter number using `getFactsAt`.
- **Query Extraction**: `extractQueryTerms` parses the agent's goal to find keywords (e.g., "mentor", "debt") while excluding negative constraints.
- **Recycling Pressure**: The system injects "recyclable hooks" into the prompt to ensure the LLM doesn't ignore overdue plot threads.

Sources: [packages/core/src/utils/memory-retrieval.ts:56-110](), [packages/core/src/state/memory-db.ts:169-178](), [packages/core/src/utils/memory-retrieval.ts:169-182]()

---

## Summary of Truth File Formats

### Chapter Summary Table
Standardized format for tracking the high-level narrative arc.
```markdown
| 章节 | 标题 | 出场人物 | 关键事件 | 状态变化 | 伏笔动态 | 情绪基调 | 章节类型 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 11 | 旧账册 | 林月 | 发现账册 | 债务线索收紧 | mentor-debt advanced | 紧张 | 主线推进 |
```
Sources: [packages/core/src/utils/story-markdown.ts:8-37]()

### Hook Ledger
Tracks narrative promises and their resolution status.
```markdown
| hook_id | start_chapter | type | status | last_advanced | expected_payoff | payoff_timing | depends_on | pays_off_in_arc | core_hook | half_life | promoted | notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
```
Sources: [packages/core/src/utils/story-markdown.ts:39-73]()

### Current State Table
Tracks the immediate status of the protagonist and world.
```markdown
| Field | Value |
| --- | --- |
| Current Chapter | 12 |
| Current Location | 翡翠阁 |
| Current Goal | 追踪债务 |
```
Sources: [packages/core/src/utils/story-markdown.ts:140-170]()

---

# Page: LLM Provider Integration

# LLM Provider Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/cli/src/__tests__/doctor.test.ts
- packages/cli/src/__tests__/tui-setup-i18n.test.ts
- packages/cli/src/commands/doctor.ts
- packages/core/src/__tests__/provider.test.ts
- packages/core/src/__tests__/providers-group.test.ts
- packages/core/src/__tests__/providers-lookup.test.ts
- packages/core/src/__tests__/providers-schema.test.ts
- packages/core/src/__tests__/service-resolver.test.ts
- packages/core/src/__tests__/temperature-constraints.test.ts
- packages/core/src/llm/provider.ts
- packages/core/src/llm/providers/endpoints/ai360.ts
- packages/core/src/llm/providers/endpoints/anthropic.ts
- packages/core/src/llm/providers/endpoints/baichuan.ts
- packages/core/src/llm/providers/endpoints/bailian.ts
- packages/core/src/llm/providers/endpoints/bailianCodingPlan.ts
- packages/core/src/llm/providers/endpoints/deepseek.ts
- packages/core/src/llm/providers/endpoints/giteeai.ts
- packages/core/src/llm/providers/endpoints/githubCopilot.ts
- packages/core/src/llm/providers/endpoints/glmCodingPlan.ts
- packages/core/src/llm/providers/endpoints/google.ts
- packages/core/src/llm/providers/endpoints/hunyuan.ts
- packages/core/src/llm/providers/endpoints/infiniai.ts
- packages/core/src/llm/providers/endpoints/kimiCode.ts
- packages/core/src/llm/providers/endpoints/kimiCodingPlan.ts
- packages/core/src/llm/providers/endpoints/kkaiapi.ts
- packages/core/src/llm/providers/endpoints/minimax.ts
- packages/core/src/llm/providers/endpoints/minimaxCodingPlan.ts
- packages/core/src/llm/providers/endpoints/moonshot.ts
- packages/core/src/llm/providers/endpoints/opencodeCodingPlan.ts
- packages/core/src/llm/providers/endpoints/openrouter.ts
- packages/core/src/llm/providers/endpoints/ppio.ts
- packages/core/src/llm/providers/endpoints/siliconcloud.ts
- packages/core/src/llm/providers/endpoints/volcengine.ts
- packages/core/src/llm/providers/endpoints/volcengineCodingPlan.ts
- packages/core/src/llm/providers/endpoints/xiaomimimo.ts
- packages/core/src/llm/providers/endpoints/zhipu.ts
- packages/core/src/llm/providers/index.ts
- packages/core/src/llm/providers/lookup.ts
- packages/core/src/llm/providers/types.ts
- packages/core/src/llm/service-presets.ts
- packages/core/src/llm/service-resolver.ts
- packages/core/src/models/project.ts
- packages/studio/src/constants/service-groups.ts

</details>



This document describes the LLM provider abstraction layer that enables InkOS to work with multiple AI providers through a unified interface. It covers the provider-agnostic client, supported service presets (OpenAI, Anthropic, DeepSeek, MiniMax, Kimi, etc.), multi-model routing, and the native custom transport.

For information about how agents use these LLM clients, see [Agent Architecture](#5.1). For configuration file structure and secrets management, see [Configuration System](#6.1).

---

## Purpose and Scope

The LLM provider integration layer serves three primary functions:

1.  **Provider Abstraction**: Unified interface across OpenAI, Anthropic, and numerous OpenAI-compatible providers using the `pi-ai` library.
2.  **Service Presets**: Pre-configured endpoints for major providers including DeepSeek, MiniMax, Moonshot (Kimi), and Ollama.
3.  **Dynamic Routing**: Ability to resolve models and API keys from a multi-layered configuration (environment variables, `secrets.json`, and project settings).

All agents in the pipeline interact with LLMs exclusively through the `LLMClient` interface, which abstracts away the specific API formats (Chat vs. Responses) and streaming mechanics.

**Sources**: [packages/core/src/llm/provider.ts:1-115](), [packages/core/src/llm/service-presets.ts:19-51]()

---

## Supported Providers and Service Presets

InkOS leverages a robust preset system (`SERVICE_PRESETS`) and an endpoint registry (`ALL_PROVIDERS`) to simplify configuration. Each preset defines the base URL, default temperature ranges, and preferred API protocols. The system currently supports 38 pre-defined endpoints, including specialized "CodingPlan" variants.

### Core Service Presets

| Service Key | Label | Base URL | API Protocol |
| :--- | :--- | :--- | :--- |
| `openai` | OpenAI | `https://api.openai.com/v1` | `openai-responses` |
| `anthropic` | Anthropic | `https://api.anthropic.com` | `anthropic-messages` |
| `deepseek` | DeepSeek | `https://api.deepseek.com` | `openai-completions` |
| `moonshot` | Moonshot (Kimi) | `https://api.moonshot.cn/v1` | `openai-completions` |
| `minimax` | MiniMax | `https://api.minimaxi.com/v1` | `openai-completions` |
| `ollama` | Ollama (本地) | `http://localhost:11434/v1` | `openai-completions` |
| `bailian` | 百炼 (通义千问) | `https://dashscope.aliyuncs.com/apps/anthropic` | `anthropic-messages` |
| `custom` | 自定义端点 | (User Defined) | `openai-completions` |

**Sources**: [packages/core/src/llm/service-presets.ts:19-51](), [packages/core/src/llm/providers/index.ts:51-59](), [packages/core/src/__tests__/providers-schema.test.ts:139-140]()

---

## Provider Architecture

### Client Resolution and Factory

The system uses a two-step process to create an LLM client: `resolveServiceModel` identifies the correct endpoint and credentials, while `createLLMClient` instantiates the execution object.

**Diagram: LLM Service Resolution and Client Creation**
```mermaid
graph TD
    Config["LLMConfig<br/>(from Project/Env)"]
    Resolver["resolveServiceModel()<br/>service-resolver.ts"]
    Secrets["secrets.json / ENV<br/>getServiceApiKey()"]
    Presets["SERVICE_PRESETS<br/>service-presets.ts"]
    Endpoints["ALL_PROVIDERS<br/>providers/index.ts"]
    
    subgraph "Resolution Phase"
        Config --> Resolver
        Presets --> Resolver
        Endpoints --> Resolver
        Secrets --> Resolver
    end
    
    Resolved["ResolvedModel<br/>{model, apiKey, writingTemperature}"]
    Factory["createLLMClient()<br/>provider.ts"]
    
    Resolver --> Resolved
    Resolved --> Factory
    
    subgraph "Execution Layer (pi-ai)"
        PiModel["PiModel Object"]
        Transport["streamSimple() / completeSimple()"]
    end
    
    Factory --> PiModel
    PiModel --> Transport
```

**Sources**: [packages/core/src/llm/service-resolver.ts:28-91](), [packages/core/src/llm/provider.ts:145-200]()

### LLMClient Interface

The `LLMClient` acts as the primary interface for agents. It wraps a `PiModel` from the `@mariozechner/pi-ai` library and manages provider-specific metadata. In version 2.0.0, `maxTokens` is derived directly from the model card in the provider bank rather than project configuration.

```typescript
export interface LLMClient {
  readonly provider: "openai" | "anthropic";
  readonly service?: string;
  readonly apiFormat: "chat" | "responses";
  readonly stream: boolean;
  readonly _piModel?: PiModel<PiApi>;
  readonly defaults: {
    readonly temperature: number;
    readonly maxTokens: number;
    readonly thinkingBudget: number;
    readonly extra: Record<string, unknown>;
  };
}
```

**Sources**: [packages/core/src/llm/provider.ts:116-147](), [packages/core/src/models/project.ts:3-20]()

---

## Key Functions and Data Flow

### chatCompletion: Unified Execution

This is the primary entry point for generating text. It handles both streaming and non-streaming modes, extracting content and token usage into a standard `LLMResponse`. It includes a retry mechanism for transient socket errors (`TRANSIENT_LLM_RETRIES = 2`).

**Diagram: LLM Data Flow (chatCompletion)**
```mermaid
sequenceDiagram
    participant Agent as "BaseAgent"
    participant Client as "LLMClient"
    participant PiAI as "@mariozechner/pi-ai"
    participant API as "LLM Provider API"

    Agent->>Client: "chatCompletion(client, modelId, messages, opts)"
    Client->>PiAI: "streamSimple(piModel, messages, piOpts)"
    PiAI->>API: "POST /v1/chat/completions (Stream)"
    API-->>PiAI: "SSE Chunks (delta)"
    loop For each chunk
        PiAI-->>Client: "AssistantMessageEvent (text_delta)"
        Client->>Client: "createStreamMonitor.onChunk()"
    end
    API-->>PiAI: "done event (with usage)"
    PiAI-->>Client: "done event"
    Client->>Agent: "LLMResponse { content, usage }"
```

**Sources**: [packages/core/src/llm/provider.ts:326-385](), [packages/core/src/__tests__/provider.test.ts:148-161]()

### Fixed-Temperature Clamping

The provider layer includes safety mechanisms to clamp temperatures based on service presets to prevent API errors. Some models have specific creative writing temperature recommendations (e.g., DeepSeek recommends `1.5`, while Moonshot `kimi-k2.5` forces `1.0`).

**Implementation**:
- `clampTemperature(service, temperature)`: Ensures the temperature stays within the provider's supported range (e.g., `[0, 1]` for Moonshot/Zhipu).
- `getWritingTemperature(service)`: Retrieves the recommended creative writing temperature from the preset.

**Sources**: [packages/core/src/llm/service-presets.ts:103-112](), [packages/core/src/llm/providers/endpoints/deepseek.ts:19-21](), [packages/core/src/llm/providers/endpoints/moonshot.ts:19-21]()

---

## Implementation Details

### Custom Transport and Headers

InkOS supports passing custom headers to LLM providers. Headers are sanitized to ensure they comply with HTTP standards before being merged with the default `InkOS/1.3.5` User-Agent.

**Sources**: [packages/core/src/llm/provider.ts:31-58]()

### Streaming Monitoring

The `createStreamMonitor` function tracks the progress of long-form generation. It calculates elapsed time, total characters, and specifically counts Chinese characters (using regex `[\u4e00-\u9fff]`) to provide accurate progress metrics for novel writing.

**Sources**: [packages/core/src/llm/provider.ts:60-98]()

### Error Handling and Retries

The system provides specialized error handling for common API failures. It includes retries for specific socket errors like `UND_ERR_SOCKET other side closed`.

- **400 API Error**: Often related to temperature or context window limits.
- **401 Unauthorized**: Missing or invalid API key.
- **Connection Errors**: ECONNREFUSED or fetch failures.

**Sources**: [packages/core/src/llm/provider.ts:33](), [packages/core/src/__tests__/provider.test.ts:174-220]()

---

## Model Discovery and Validation

InkOS uses a "Providers Bank" located in `packages/core/src/llm/providers/endpoints/` to store metadata for over 30 providers.

### Model Lookup Layers
1.  **Direct ID Match**: Checks if the requested ID exists in the `InkosEndpoint.models` list.
2.  **Deployment Name Match**: Checks if the ID matches a `deploymentName` (common in Azure/internal proxies or CodingPlan variants).
3.  **Library Fallback**: Reverts to `@mariozechner/pi-ai` built-in registry via `getModel`.

### Diagnostic Tool
The `inkos doctor` command validates LLM connectivity by probing endpoints with various `apiFormat` and `stream` combinations using `buildDoctorProbePlans`. It also attempts to fetch available models from the provider's `/models` endpoint.

**Sources**: [packages/core/src/llm/providers/lookup.ts:1-50](), [packages/cli/src/commands/doctor.ts:12-37](), [packages/cli/src/commands/doctor.ts:75-92]()

---

## Summary Table: Service Behaviors

| Feature | OpenAI | Anthropic | DeepSeek | Zhipu GLM | MiniMax |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **API Protocol** | `openai-responses` | `anthropic-messages` | `openai-completions` | `openai-completions` | `openai-completions` |
| **Writing Temp** | `1.0` | `1.0` | `1.5` | `0.95` | `0.9` |
| **Temp Range** | `[0, 2]` | `[0, 1]` | `[0, 2]` | `[0, 1]` | `[0, 2]` |
| **Reasoning** | Supported | Supported | Supported | Supported | Supported |

**Sources**: [packages/core/src/llm/service-presets.ts:20-44](), [packages/core/src/llm/providers/endpoints/zhipu.ts:12-21](), [packages/core/src/llm/providers/types.ts:44-50]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/cli/src/commands/audit.ts
- packages/cli/src/commands/book.ts
- packages/cli/src/commands/daemon.ts
- packages/cli/src/commands/draft.ts
- packages/cli/src/commands/export.ts
- packages/cli/src/commands/import.ts
- packages/cli/src/commands/radar.ts
- packages/cli/src/commands/review.ts
- packages/cli/src/commands/revise.ts
- packages/cli/src/commands/status.ts
- packages/cli/src/commands/style.ts
- packages/cli/src/commands/write.ts
- packages/cli/src/index.ts
- packages/cli/src/utils.ts
- packages/core/src/__tests__/scheduler.test.ts
- packages/core/src/pipeline/scheduler.ts

</details>



This document provides a comprehensive reference for the InkOS command-line interface. It covers the CLI architecture, command organization patterns, shared utilities, and common flags used across all commands. InkOS uses a modular command structure built on [Commander.js](https://github.com/tj/commander.js/), delegating execution to the `@actalk/inkos-core` engine via the `PipelineRunner` and `StateManager`.

For detailed documentation of individual commands, see the following child pages:
- [CLI Command Overview](#4.1) — List all CLI commands with brief descriptions and usage patterns.
- [Project Management Commands](#4.2) — Document `init`, `config`, and `doctor` diagnostic tools.
- [Book Management Commands](#4.3) — Document `book` creation, `import`, and `consolidate` for long books.
- [Writing Commands](#4.4) — Document `write next`, `write rewrite`, `draft`, `plan`, `compose`, and `revise`.
- [Review Workflow Commands](#4.5) — Document `review` approval and snapshot/rollback mechanics.
- [Utility Commands](#4.6) — Document `status`, `export`, `analytics`, and `eval`.
- [Advanced Features](#4.7) — Document `agent` mode, `daemon` (up/down), `radar`, and `interact`.

## CLI Architecture

The CLI entry point [packages/cli/src/index.ts:1-6]() invokes `runProgram()`, which initializes the command hierarchy. Commands are implemented as separate modules that utilize `resolveBookId` and `loadConfig` to establish context before calling core logic [packages/cli/src/utils.ts:34-40](), [packages/cli/src/utils.ts:174-202]().

**CLI Command Hierarchy and Registration**

```mermaid
graph TB
    subgraph "Entry & Orchestration"
        Entry["index.ts<br/>runProgram()"]
        Program["program.ts<br/>createProgram()"]
    end
    
    subgraph "Command Modules"
        Init["init.ts<br/>initCommand"]
        Config["config.ts<br/>configCommand"]
        Book["book.ts<br/>bookCommand"]
        Write["write.ts<br/>writeCommand"]
        Import["import.ts<br/>importCommand"]
        Review["review.ts<br/>reviewCommand"]
        Daemon["daemon.ts<br/>up/down"]
        Style["style.ts<br/>analyze/import"]
    end
    
    Entry --> Program
    Program --> Init & Config & Book & Write & Import & Review & Daemon & Style
```

Sources: [packages/cli/src/index.ts:1-6](), [packages/cli/src/commands/book.ts:16-19](), [packages/cli/src/commands/write.ts:9-10](), [packages/cli/src/commands/daemon.ts:10-103]()

**Natural Language to Code Mapping**

```mermaid
graph LR
    subgraph "CLI Command"
        WriteNext["'inkos write next'"]
        Approve["'inkos review approve'"]
        Analyze["'inkos style analyze'"]
    end

    subgraph "Core Entity"
        Pipeline["PipelineRunner<br/>(inkos-core)"]
        State["StateManager<br/>(inkos-core)"]
        StyleUtil["analyzeStyle<br/>(inkos-core)"]
    end

    subgraph "Persistence"
        ChapterFile["chapters/0001_Title.md"]
        Index["chapter_index.json"]
        Profile["style_profile.json"]
    end

    WriteNext -->|calls| Pipeline
    Approve -->|updates| State
    Analyze -->|calls| StyleUtil
    
    Pipeline -->|generates| ChapterFile
    State -->|updates status| Index
    StyleUtil -->|produces| Profile
```

Sources: [packages/cli/src/commands/write.ts:45-45](), [packages/cli/src/commands/review.ts:118-130](), [packages/cli/src/commands/style.ts:19-19]()

## Command Organization

InkOS commands are categorized by their role in the novel production lifecycle:

| Category | Commands | Purpose |
|----------|----------|---------|
| **Project Mgmt** | `init`, `config`, `doctor` | Setup workspace and LLM providers. |
| **Book Mgmt** | `book`, `import`, `style` | Create books, import chapters/canon, or analyze style [packages/cli/src/commands/book.ts:16](), [packages/cli/src/commands/import.ts:15](). |
| **Writing** | `write`, `draft`, `plan`, `revise` | Execute the agentic writing pipeline or manual revisions [packages/cli/src/commands/write.ts:9](), [packages/cli/src/commands/revise.ts:5](). |
| **Review** | `review`, `audit` | List, approve, or reject chapters for state commitment [packages/cli/src/commands/review.ts:5](). |
| **Autonomous** | `up`, `down` | Manage the background `Scheduler` daemon for auto-writing [packages/cli/src/commands/daemon.ts:10-103](). |
| **Utility** | `status`, `export` | Inspect project health or export to TXT/MD/EPUB [packages/cli/src/commands/status.ts:5](), [packages/cli/src/commands/export.ts:6](). |

Sources: [packages/cli/src/commands/book.ts:16-158](), [packages/cli/src/commands/write.ts:9-86](), [packages/cli/src/commands/daemon.ts:10-121](), [packages/cli/src/commands/import.ts:15-158](), [packages/cli/src/commands/revise.ts:5-58]()

## Common Patterns

### Context Resolution
Most commands require a book context. The `resolveBookId` utility automatically detects the book if only one exists in the project root, or validates the provided ID [packages/cli/src/utils.ts:174-202](). Commands can also resolve creative context from strings, files, or `stdin` [packages/cli/src/utils.ts:10-28]().

### Configuration & LLM Overrides
Commands load the project configuration via `loadConfig`, which merges global settings, project `inkos.json`, and environment variables [packages/cli/src/utils.ts:34-40](). Users can override LLM settings on any command using flags like `--service`, `--model`, or `--base-url` [packages/cli/src/utils.ts:66-106]().

### Structured Output (`--json`)
For integration with external tools (e.g., OpenClaw, web dashboards), nearly all commands support a `--json` flag to output machine-readable data instead of formatted console logs [packages/cli/src/commands/write.ts:73-75](), [packages/cli/src/commands/status.ts:127-129]().

### State Snapshots & Workflow
The `review approve` and `review reject` commands manage narrative continuity by committing or rolling back state snapshots [packages/cli/src/commands/review.ts:108-206](). `reject` triggers a rollback to a previous chapter's end-state [packages/cli/src/commands/review.ts:194-206](). Batch operations like `approve-all` are also supported [packages/cli/src/commands/review.ts:148-185]().

## Background Execution (Daemon)
The `up` command starts a `Scheduler` that runs autonomous write cycles and radar scans based on cron patterns defined in `inkos.json` [packages/cli/src/commands/daemon.ts:43-63](). It tracks a PID file (`inkos.pid`) to prevent duplicate instances [packages/cli/src/commands/daemon.ts:8-37](). The scheduler manages quality gates, cooldowns, and daily chapter caps [packages/core/src/pipeline/scheduler.ts:145-171]().

---

For detailed documentation on specific command groups, refer to the child pages listed at the top of this reference.

Sources: [packages/cli/src/utils.ts:1-202](), [packages/cli/src/commands/write.ts:1-174](), [packages/cli/src/commands/review.ts:1-206](), [packages/cli/src/commands/daemon.ts:1-121](), [packages/core/src/pipeline/scheduler.ts:10-171]()

---

# Page: CLI Command Overview

# CLI Command Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/cli/src/__tests__/daemon.test.ts
- packages/cli/src/__tests__/project-bootstrap.test.ts
- packages/cli/src/__tests__/studio-runtime.test.ts
- packages/cli/src/__tests__/studio.test.ts
- packages/cli/src/__tests__/tui-command.test.ts
- packages/cli/src/commands/audit.ts
- packages/cli/src/commands/draft.ts
- packages/cli/src/commands/import.ts
- packages/cli/src/commands/init.ts
- packages/cli/src/commands/revise.ts
- packages/cli/src/commands/studio.ts
- packages/cli/src/commands/style.ts
- packages/cli/src/commands/tui.ts
- packages/cli/src/index.ts
- packages/cli/src/program.ts
- packages/cli/src/project-bootstrap.ts

</details>



This page provides a comprehensive technical overview of all CLI commands available in InkOS. It describes the command structure, implementation details, and the primary interaction paradigms supported by the system.

The InkOS CLI is built using the `commander` library and serves as the primary interface for the multi-agent pipeline. It bridges terminal-based user input with the core engine's `PipelineRunner` and `StateManager`.

## Command Registration Architecture

All commands are implemented as modular `Command` objects in [packages/cli/src/commands/]() and aggregated in [packages/cli/src/program.ts](). The entry point for the CLI is [packages/cli/src/index.ts](), which invokes the `runProgram` function.

**Command Flow and Code Entity Mapping**

```mermaid
graph TB
    subgraph "CLI_Entry [packages/cli/src]"
        Index["index.ts<br/>(runProgram)"]
        Program["program.ts<br/>(createProgram)"]
        Utils["utils.ts<br/>(resolveContext, resolveBookId)"]
    end
    
    subgraph "Command_Implementation [packages/cli/src/commands]"
        InitCmd["init.ts<br/>(initCommand)"]
        BookCmd["book.ts<br/>(bookCommand)"]
        WriteCmd["write.ts<br/>(writeCommand)"]
        DaemonCmd["daemon.ts<br/>(upCommand, downCommand)"]
        StudioCmd["studio.ts<br/>(createStudioCommand)"]
        TuiCmd["tui.ts<br/>(createTuiCommand)"]
        ImportCmd["import.ts<br/>(importCommand)"]
        ReviseCmd["revise.ts<br/>(reviseCommand)"]
    end
    
    subgraph "Core_Engine [packages/core/src]"
        Runner["pipeline/runner.ts<br/>(PipelineRunner)"]
        State["state/manager.ts<br/>(StateManager)"]
        Sched["pipeline/scheduler.ts<br/>(Scheduler)"]
    end

    Index --> Program
    Program --> InitCmd
    Program --> BookCmd
    Program --> WriteCmd
    Program --> DaemonCmd
    Program --> StudioCmd
    Program --> TuiCmd
    Program --> ImportCmd
    Program --> ReviseCmd
    
    WriteCmd -- "calls" --> Runner
    BookCmd -- "calls" --> State
    ImportCmd -- "calls" --> Runner
    ReviseCmd -- "calls" --> Runner
    DaemonCmd -- "manages" --> Sched
    Sched -- "orchestrates" --> Runner
```
Sources: [packages/cli/src/index.ts:1-5](), [packages/cli/src/program.ts:43-96](), [packages/cli/src/commands/import.ts:33-37](), [packages/cli/src/commands/revise.ts:27-34]()

## Complete Command Reference

### Project & Book Management

| Command | Implementation | Description |
|---------|----------------|-------------|
| `inkos init` | [packages/cli/src/commands/init.ts:7-47]() | Initializes `inkos.json` and `.env` structure using `initializeProjectDirectory`. |
| `inkos book create` | [packages/cli/src/commands/book.ts]() | Triggers `PipelineRunner.initBook` to generate the Architect foundation. |
| `inkos book update` | [packages/cli/src/commands/book.ts]() | Modifies `BookConfig` fields via `StateManager`. |
| `inkos import chapters` | [packages/cli/src/commands/import.ts:61-158]() | Imports existing text/MD files and reverse-engineers truth files via `PipelineRunner.importChapters`. |
| `inkos import canon` | [packages/cli/src/commands/import.ts:19-58]() | Imports a parent book's canon for spinoff/fanfic writing. |
| `inkos config` | [packages/cli/src/commands/config.ts]() | Manages LLM settings (provider, model, API keys) at project or global levels. |

Sources: [packages/cli/src/commands/init.ts:16-19](), [packages/cli/src/commands/import.ts:131-136](), [packages/cli/src/commands/init.ts:7-11]()

### Writing & Content Operations

| Command | Implementation | Description |
|---------|----------------|-------------|
| `inkos write next` | [packages/cli/src/commands/write.ts]() | Executes the full 10-agent pipeline for one or more chapters. |
| `inkos write rewrite` | [packages/cli/src/commands/write.ts]() | Rolls back state via `StateManager.restoreState` and re-generates. |
| `inkos draft` | [packages/cli/src/commands/draft.ts:5-43]() | Invokes `PipelineRunner.writeDraft` to skip the audit/revision loop. |
| `inkos revise` | [packages/cli/src/commands/revise.ts:5-58]() | Applies `ReviseMode` (spot-fix, polish, rewrite, rework, anti-detect) to a draft. |
| `inkos style analyze` | [packages/cli/src/commands/style.ts:11-42]() | Extracts statistical fingerprints (TTR, sentence length) via `analyzeStyle`. |
| `inkos style import` | [packages/cli/src/commands/style.ts:45-99]() | Generates an LLM style guide via `PipelineRunner.generateStyleGuide`. |

Sources: [packages/cli/src/commands/draft.ts:26-26](), [packages/cli/src/commands/revise.ts:34-34](), [packages/cli/src/commands/style.ts:77-77](), [packages/cli/src/commands/revise.ts:9-9]()

### Interface & Runtime Commands

| Command | Implementation | Description |
|---------|----------------|-------------|
| `inkos studio` | [packages/cli/src/commands/studio.ts:183-192]() | Starts the web workbench. Resolves runtime (tsx vs node) automatically. |
| `inkos tui` | [packages/cli/src/commands/tui.ts:8-18]() | Opens the React/Ink-based Terminal User Interface. |
| `inkos up` | [packages/cli/src/commands/daemon.ts]() | Starts the `Scheduler` background process for autonomous writing. |
| `inkos interact` | [packages/cli/src/commands/interact.ts]() | OpenClaw-compatible mode for external agent tool-use. |

Sources: [packages/cli/src/commands/studio.ts:123-132](), [packages/cli/src/commands/tui.ts:16-16](), [packages/cli/src/program.ts:88-93]()

## Interaction Paradigms

InkOS CLI supports three distinct operational modes, each sharing the same `ProjectConfig` and `StateManager` logic.

### 1. GUI & TUI (Interactive)
The default action when running `inkos` without arguments is to launch the Studio web interface [packages/cli/src/program.ts:58-60](). The TUI provides a terminal-native alternative for high-speed interaction [packages/cli/src/commands/tui.ts:16-16]().

### 2. Atomic Operations (Batch/CLI)
Commands like `draft`, `audit`, and `revise` allow developers to trigger specific agents or stages. Most atomic commands support a `--json` flag to output structured data for external integration [packages/cli/src/commands/draft.ts:11-11](), [packages/cli/src/commands/revise.ts:11-11]().

### 3. Studio Runtime Resolution
The `studio` command uses a sophisticated resolution logic to determine how to launch the server depending on whether it is running in a development monorepo or a production install.

**Studio Launch Logic**

```mermaid
graph TD
    Start["studioCommand.action"] --> FindRoot["findProjectRoot()"]
    FindRoot --> Resolve["resolveStudioLaunch(root)"]
    
    subgraph "Resolution_Logic [packages/cli/src/commands/studio.ts]"
        Resolve -- "TS source found" --> TsxCheck{"tsx loader exists?"}
        TsxCheck -- "Yes" --> NodeTsx["node --import tsx/loader index.ts"]
        TsxCheck -- "No" --> NpxTsx["npx tsx index.ts"]
        
        Resolve -- "JS dist found" --> NodeJs["node index.js"]
    end
    
    NodeTsx --> Spawn["spawn(command, args)"]
    NpxTsx --> Spawn
    NodeJs --> Spawn
    Spawn --> Browser["resolveBrowserLaunch()"]
```
Sources: [packages/cli/src/commands/studio.ts:63-116](), [packages/cli/src/commands/studio.ts:136-140](), [packages/cli/src/__tests__/studio-runtime.test.ts:41-57]()

## Implementation Details

### Project Bootstrapping
The `init` command ensures the target directory is prepared via `initializeProjectDirectory` [packages/cli/src/commands/init.ts:16-19](). If a project is not initialized, the `studio` and `tui` commands will attempt a minimal auto-initialization via `ensureProjectDirectoryInitialized` to ensure the interfaces can function [packages/cli/src/__tests__/tui-command.test.ts:35-50](), [packages/cli/src/project-bootstrap.ts:21-35]().

### Chapter Import Pipeline
The `import chapters` command [packages/cli/src/commands/import.ts:61-158]() supports:
- **Directory Mode**: Reads `.md` and `.txt` files in sorted order, stripping numeric prefixes from filenames to determine titles [packages/cli/src/commands/import.ts:91-108]().
- **Single File Mode**: Uses regex-based splitting (defaulting to "Chapter X" or "第X章") via `splitChapters` [packages/cli/src/commands/import.ts:111-112]().
- **State Recovery**: Reverse-engineers the `character_matrix`, `subplot_board`, and other truth files to maintain continuity for imported books using `PipelineRunner.importChapters` [packages/cli/src/commands/import.ts:131-136]().

### Style Analysis and Import
The `style` command group allows for quantitative and qualitative style management:
- **Analyze**: Uses `analyzeStyle` from `@actalk/inkos-core` to calculate metrics like Type-Token Ratio (TTR) and sentence length variance [packages/cli/src/commands/style.ts:19-37]().
- **Import**: Saves the statistical profile to `story/style_profile.json` and optionally triggers `PipelineRunner.generateStyleGuide` to create a markdown style guide for the Writer agent [packages/cli/src/commands/style.ts:60-78]().

---
Sources:
- [packages/cli/src/index.ts:1-6]()
- [packages/cli/src/program.ts:1-105]()
- [packages/cli/src/commands/init.ts:1-47]()
- [packages/cli/src/commands/studio.ts:1-194]()
- [packages/cli/src/commands/import.ts:1-158]()
- [packages/cli/src/commands/draft.ts:1-43]()
- [packages/cli/src/commands/revise.ts:1-58]()
- [packages/cli/src/commands/style.ts:1-99]()
- [packages/cli/src/commands/tui.ts:1-18]()
- [packages/cli/src/__tests__/studio-runtime.test.ts:1-142]()
- [packages/cli/src/__tests__/tui-command.test.ts:1-86]()

---

# Page: Project Management Commands

# Project Management Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/cli/src/__tests__/cli-integration.test.ts
- packages/cli/src/__tests__/daemon.test.ts
- packages/cli/src/__tests__/project-bootstrap.test.ts
- packages/cli/src/__tests__/studio-runtime.test.ts
- packages/cli/src/__tests__/studio.test.ts
- packages/cli/src/__tests__/tui-command.test.ts
- packages/cli/src/commands/config.ts
- packages/cli/src/commands/init.ts
- packages/cli/src/commands/studio.ts
- packages/cli/src/commands/tui.ts
- packages/cli/src/program.ts
- packages/cli/src/project-bootstrap.ts
- packages/core/src/__tests__/config-loader.test.ts
- packages/core/src/utils/config-loader.ts

</details>



This page documents the CLI commands for initializing InkOS projects, managing configuration settings, and diagnosing environment health. These commands establish the foundation for all InkOS operations by creating project structure, configuring LLM providers, and ensuring the Node.js runtime meets the system's requirements.

## Overview

Project management commands handle three primary responsibilities:

1.  **Project Initialization** — Creates the directory structure, configuration files, and metadata required for an InkOS project via `init`.
2.  **Configuration Management** — Manages LLM provider settings through a hierarchical system of global defaults, project overrides, and environment variables via the `config` command group.
3.  **Environment Diagnostics** — Provides tools to verify system requirements (Node 22+), SQLite support, and API connectivity via `doctor`.

Sources: [packages/cli/src/commands/config.ts:7-8](), [packages/cli/src/program.ts:62-71](), [packages/cli/src/__tests__/cli-integration.test.ts:92-96]()

## Configuration Hierarchy

InkOS resolves LLM configuration through a multi-tier merge system. The configuration is loaded by `loadProjectConfig`, which aggregates environment layers (global and local) and merges them with project-specific JSON settings.

### Data Flow: Configuration Resolution

```mermaid
graph TB
    subgraph "Tier 1: Global Defaults"
        GlobalEnv["~/.inkos/.env<br/>(GLOBAL_ENV_PATH)<br/>Shared across all projects"]
    end
    
    subgraph "Tier 2: Project Settings"
        ProjectEnv["project/.env<br/>Project-specific overrides"]
        InkosJSON["project/inkos.json<br/>Base structure<br/>(configSource: 'env' or 'studio')"]
        SecretsJSON["project/.inkos/secrets.json<br/>Studio-managed API keys"]
    end
    
    subgraph "Tier 3: Runtime Environment"
        EnvVars["Process Env Vars<br/>INKOS_LLM_*<br/>Highest priority CLI flags"]
    end
    
    subgraph "Resolution Logic"
        LoadLayers["llm-env.ts: loadLLMEnvLayers()"]
        ResolveEff["effective-llm-config.ts: resolveEffectiveLLMConfig()"]
        ConfigLoader["config-loader.ts: loadProjectConfig()"]
    end
    
    GlobalEnv -->|"1. Load first"| LoadLayers
    ProjectEnv -->|"2. Load second"| LoadLayers
    LoadLayers --> ResolveEff
    InkosJSON --> ResolveEff
    SecretsJSON --> ResolveEff
    EnvVars --> ResolveEff
    
    ResolveEff --> ConfigLoader
    ConfigLoader -->|"FinalConfig Object"| App["InkOS Core / CLI"]
```

**Resolution Implementation**:
1.  **Environment Layers**: `loadLLMEnvLayers` reads the global configuration directory `~/.inkos/` and the project root to find `.env` files [packages/core/src/utils/llm-env.ts:7-20]().
2.  **Effective Config**: `resolveEffectiveLLMConfig` performs the actual merge. If `configSource` in `inkos.json` is set to `studio`, it prioritizes settings from `secrets.json` and internal service presets [packages/core/src/utils/effective-llm-config.ts:21-27]().
3.  **Local Provider Auth**: For local endpoints (e.g., `127.0.0.1`), the system allows missing API keys, whereas remote endpoints trigger a validation error if `INKOS_LLM_API_KEY` is missing [packages/core/src/__tests__/config-loader.test.ts:39-82]().
4.  **CLI Overrides**: Flags passed directly to the `inkos` command (like `--model` or `--service`) override all file-based configurations [packages/cli/src/program.ts:51-57]().

Sources: [packages/core/src/utils/config-loader.ts:12-29](), [packages/core/src/utils/llm-env.ts:7-20](), [packages/core/src/__tests__/config-loader.test.ts:120-191]()

## init Command

Initializes a new InkOS project. It can target the current directory or create a new subdirectory.

### Syntax
```bash
inkos init [name] [--lang zh|en]
```

### Arguments & Options
-   **`name`**: Optional. If provided, creates a directory with this name and initializes inside it [packages/cli/src/commands/init.ts:11-12]().
-   **`--lang`**: Default `zh`. Sets the default writing language. This influences the generation of boilerplate "Next Steps" instructions [packages/cli/src/commands/init.ts:23-26]().

### Project Bootstrap
The `init` command delegates to `initializeProjectDirectory`, which creates the following assets:
-   **`inkos.json`**: Project metadata. If no global config is detected, it prompts the user to set one [packages/cli/src/commands/init.ts:33-41]().
-   **`.env`**: Template for LLM credentials [packages/cli/src/__tests__/cli-integration.test.ts:108-111]().
-   **Directories**: `books/` for storage and `radar/` for market scans [packages/cli/src/__tests__/cli-integration.test.ts:123-128]().
-   **Runtime Pins**: `.nvmrc` and `.node-version` pinned to Node 22 to ensure SQLite-backed memory features work correctly [packages/cli/src/__tests__/cli-integration.test.ts:118-121]().

Sources: [packages/cli/src/commands/init.ts:7-47](), [packages/cli/src/project-bootstrap.ts:16-19](), [packages/cli/src/__tests__/cli-integration.test.ts:92-129]()

## config Command Group

The `config` command manages both local and global settings.

### config set
Updates a value in the project's `inkos.json`. It supports dot notation for nested keys and automatically coerces types (numbers/booleans) [packages/cli/src/commands/config.ts:71-80]().

-   **Validation**: Only `KNOWN_KEYS` are allowed (e.g., `llm.provider`, `daemon.schedule.writeCron`). Typo suggestions are provided via edit distance [packages/cli/src/commands/config.ts:25-57]().
-   **Passthrough**: Keys starting with `llm.extra.` are permitted to allow provider-specific parameters to be passed to the LLM transport [packages/cli/src/commands/config.ts:36-37]().

### config set-global
Sets default LLM credentials in `~/.inkos/.env`. These are used by all projects that do not define their own `.env` overrides [packages/cli/src/commands/config.ts:91-125]().

### config set-model
A specialized command for multi-agent routing. It allows overriding the model used by a specific agent (e.g., using a cheaper model for the `auditor` while keeping a flagship model for the `writer`) [packages/cli/src/commands/config.ts:177-180]().

| Agent Name | Role |
| :--- | :--- |
| `writer` | Chapter content generation |
| `auditor` | Consistency and quality checks |
| `reviser` | Applying fixes and polishing |
| `architect` | Foundation and world-building |
| `radar` | Market trend analysis |

Sources: [packages/cli/src/commands/config.ts:10-180](), [packages/cli/src/commands/config.ts:165-165]()

## doctor Command

The `doctor` command is a diagnostic tool used to verify the health of the project and its environment.

### Diagnostic Checks
1.  **Node.js Version**: Checks for Node >= 20. InkOS prefers Node 22 for native SQLite support [packages/cli/src/commands/doctor.ts:112-119]().
2.  **SQLite Support**: Evaluates if the current runtime supports the SQLite memory indexing features [packages/cli/src/commands/doctor.ts:120-123]().
3.  **Config Integrity**: Verifies presence of `inkos.json`, `.env`, and global config [packages/cli/src/commands/doctor.ts:129-157]().
4.  **LLM Connectivity**: Probes the configured LLM endpoint using `listModelsForService` to ensure the provider is responsive and the API key is valid [packages/cli/src/commands/config.ts:5]().

### Code Entity Mapping: Project Lifecycle

```mermaid
graph LR
    subgraph "CLI Entry Points"
        InitCmd["initCommand<br/>init.ts:7"]
        StudioCmd["studioCommand<br/>studio.ts:194"]
        DoctorCmd["doctorCommand<br/>doctor.ts:94"]
    end

    subgraph "Bootstrap Logic"
        InitDir["initializeProjectDirectory()<br/>project-bootstrap.ts"]
        EnsureInit["ensureProjectDirectoryInitialized()<br/>project-bootstrap.ts"]
    end

    subgraph "Runtime & Config"
        LoadProj["loadProjectConfig()<br/>config-loader.ts"]
        EffLLM["resolveEffectiveLLMConfig()<br/>effective-llm-config.ts"]
    end

    InitCmd --> InitDir
    StudioCmd --> EnsureInit
    EnsureInit --> InitDir
    DoctorCmd --> LoadProj
    LoadProj --> EffLLM
```

Sources: [packages/cli/src/commands/init.ts:16-19](), [packages/cli/src/commands/studio.ts:25-26](), [packages/core/src/utils/config-loader.ts:12-29]()

## Summary Table: Project Commands

| Command | Primary File | Purpose |
| :--- | :--- | :--- |
| `inkos init` | `init.ts` | Creates project structure and `.nvmrc` |
| `inkos config set` | `config.ts` | Updates `inkos.json` with validation |
| `inkos config set-global` | `config.ts` | Configures `~/.inkos/.env` |
| `inkos config set-model` | `config.ts` | Configures per-agent model overrides |
| `inkos config show` | `config.ts` | Displays current config with masked keys |
| `inkos doctor` | `doctor.ts` | Validates Node, SQLite, and LLM connectivity |
| `inkos studio` | `studio.ts` | Launches the web workbench (auto-inits if needed) |

Sources: [packages/cli/src/commands/config.ts](), [packages/cli/src/commands/doctor.ts](), [packages/cli/src/commands/studio.ts](), [packages/cli/src/commands/init.ts]()

---

# Page: Book Management Commands

# Book Management Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/cli/src/commands/book.ts
- packages/cli/src/commands/daemon.ts
- packages/cli/src/commands/export.ts
- packages/cli/src/commands/fanfic.ts
- packages/cli/src/commands/radar.ts
- packages/cli/src/commands/review.ts
- packages/cli/src/commands/status.ts
- packages/cli/src/commands/write.ts
- packages/cli/src/utils.ts
- packages/core/src/__tests__/scheduler.test.ts
- packages/core/src/pipeline/scheduler.ts
- packages/studio/src/api/book-create.test.ts
- packages/studio/src/api/book-create.ts
- packages/studio/src/lib/book-ready.ts
- packages/studio/src/pages/ImportManager.tsx

</details>



This page documents the commands for creating, updating, and listing books within an InkOS project, as well as specialized commands for fanfic/spinoff modes and importing existing content. Books are the primary organizational unit for novel production, each maintaining its own configuration, genre rules, and narrative state.

---

## Overview

The book management commands operate on the book registry within a project. Each book is a self-contained directory under `books/{book-id}/` containing its own configuration (`book.json`), chapter content, and narrative "truth files".

Commands covered:
- `inkos book create` — Initialize a new book with AI-generated foundation.
- `inkos book update` — Modify book settings like target word count or status.
- `inkos book list` — Display all books and their current progress.
- `inkos import chapters` — Reverse-engineer truth files from existing text.
- `inkos import canon` — Import a parent book's state for spinoff/fanfic writing.
- `inkos utility consolidate` — Compress narrative state for long-running books.

---

## Data Model & Directory Structure

### BookConfig Structure
The `BookConfig` interface defines the metadata for a book, stored in `books/{book-id}/book.json`.

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `string` | Unique identifier derived from title. [packages/cli/src/commands/book.ts:34]() |
| `title` | `string` | The display title of the book. [packages/cli/src/commands/book.ts:53]() |
| `genre` | `string` | Genre ID (e.g., `xuanhuan`, `xianxia`, `urban`). [packages/cli/src/commands/book.ts:55]() |
| `platform` | `string` | Target publishing platform (e.g., `tomato`). [packages/cli/src/commands/book.ts:54]() |
| `status` | `string` | `outlining`, `active`, `paused`, or `completed`. [packages/cli/src/commands/book.ts:56]() |
| `chapterWordCount` | `number` | Target words per chapter. [packages/cli/src/commands/book.ts:58]() |
| `language` | `string` | Writing language (`zh` or `en`). [packages/cli/src/commands/book.ts:59]() |

**Sources:** [packages/cli/src/commands/book.ts:51-62](), [packages/studio/src/api/book-create.ts:15-26]()

### Directory Layout
```text
books/{book-id}/
├── book.json                # Metadata & settings [packages/cli/src/commands/book.ts:51-62]()
├── chapters/
│   ├── index.json           # Chapter registry [packages/cli/src/commands/write.ts:149-151]()
│   └── 0001_title.md        # Chapter content [packages/cli/src/commands/write.ts:141-142]()
└── story/
    ├── story_bible.md       # World-building foundation
    ├── book_rules.md        # Behavioral & narrative constraints
    ├── volume_outline.md    # Plot structure
    ├── current_state.md     # Narrative truth file
    └── snapshots/           # State backups for rewrites [packages/cli/src/commands/write.ts:130-132]()
```

---

## Command Reference

### `inkos book create`
Initializes a new book. This triggers the `ArchitectAgent` (via `pipeline.initBook`) to generate the "Foundation" (Story Bible, Rules, Outline) based on the provided title, genre, and optional brief.

**Syntax:**
```bash
inkos book create --title "My Novel" --genre xianxia --brief ./my-ideas.md
```

**Implementation Flow:**
1. **ID Generation**: Normalizes title to a slug or unique ID using `deriveBookIdFromTitle`. [packages/cli/src/commands/book.ts:34-36]()
2. **Directory Check**: Ensures the directory doesn't already exist or is empty using `StateManager.isCompleteBookDirectory`. [packages/cli/src/commands/book.ts:37-43]()
3. **Initialization**: Calls `PipelineRunner.initBook(book)`. [packages/cli/src/commands/book.ts:73]()
4. **Foundation Generation**: The `ArchitectAgent` builds the story framework. If `--brief` is provided, it is passed as `externalContext` via `buildPipelineConfig`. [packages/cli/src/commands/book.ts:67-71]()

**Sources:** [packages/cli/src/commands/book.ts:20-99](), [packages/studio/src/api/book-create.ts:32-53]()

---

### `inkos book update`
Modifies settings for an existing book. If no flags are provided, it displays current settings.

**Key Options:**
- `--chapter-words <n>`: Change target length (`chapterWordCount`). [packages/cli/src/commands/book.ts:118]()
- `--target-chapters <n>`: Update total planned chapter count. [packages/cli/src/commands/book.ts:119]()
- `--status <status>`: Transition between `outlining`, `active`, `paused`, or `completed`. [packages/cli/src/commands/book.ts:120]()
- `--lang <language>`: Switch output language (zh/en). [packages/cli/src/commands/book.ts:121]()

**Sources:** [packages/cli/src/commands/book.ts:101-158]()

---

### `inkos book list`
Iterates through all books in the project, displaying their current status and progress. It uses `StateManager.listBooks()` to find book directories and `StateManager.loadBookConfig()` to retrieve metadata. [packages/cli/src/commands/book.ts:160-202]()

**Sources:** [packages/cli/src/commands/book.ts:160-202](), [packages/cli/src/commands/status.ts:32-79]()

---

## Import & Fanfic Commands

### `inkos import chapters`
Allows continuation of an existing story. It reads text and reverse-engineers the narrative state. In the Studio interface, this is handled via the `ImportManager` which calls the `/import/chapters` endpoint. [packages/studio/src/pages/ImportManager.tsx:62-77]()

**Sources:** [packages/studio/src/pages/ImportManager.tsx:62-77]()

### Fanfic & Spinoff Modes
InkOS supports specialized initialization for derivative works:
- **Fanfic**: Uses a source text and mode (canon/au/ooc) to initialize via the `/fanfic/init` endpoint. [packages/studio/src/pages/ImportManager.tsx:92-116]()
- **Spinoff (番外)**: Creates a new book linked to a parent book ID with a specific plot direction via `/spinoff/init`. [packages/studio/src/pages/ImportManager.tsx:118-135]()
- **Imitation (仿写)**: Uses a reference text and a story idea to mimic a specific style via `/imitation/init`. [packages/studio/src/pages/ImportManager.tsx:137-154]()

### `inkos import canon`
Imports the "Canon" (Story Bible and current state) from a parent book into a target book. In the Studio UI, this is managed by `handleImportCanon`. [packages/studio/src/pages/ImportManager.tsx:79-90]()

**Sources:** [packages/studio/src/pages/ImportManager.tsx:79-90]()

---

## Data Flow Diagrams

### Book Creation & Resolution
This diagram shows how the CLI resolves which book to act upon and how the `PipelineRunner` orchestrates the initialization.

```mermaid
sequenceDiagram
    participant CLI as "inkos_book_create"
    participant Utils as "resolveBookId()"
    participant State as "StateManager"
    participant Pipe as "PipelineRunner"
    participant Arch as "ArchitectAgent"

    CLI->>Utils: "Check_if_book-id_exists"
    Utils->>State: "listBooks()"
    State-->>Utils: ["book-1", "book-2"]
    Utils-->>CLI: "Error_(Ambiguous)_OR_ID"
    
    CLI->>Pipe: "initBook(BookConfig)"
    Pipe->>State: "saveBookConfig(id, config)"
    Pipe->>Arch: "generateFoundation(config, brief)"
    Arch-->>Pipe: "Foundation_Files_(Markdown)"
    Pipe->>State: "ensureControlDocuments(id)"
    State-->>CLI: "Success"
```
**Sources:** [packages/cli/src/utils.ts:174-202](), [packages/cli/src/commands/book.ts:71-73]()

### Studio Import Flow
Bridging UI state to the backend API entities.

```mermaid
graph TD
    subgraph "Natural_Language_Space_(Studio_UI)"
        UI_Input["ImportManager_State_(chText, ffTitle, spParent)"]
        UI_Tab["Tab_Selection_(chapters, fanfic, spinoff)"]
    end

    subgraph "Code_Entity_Space_(API_&_Core)"
        POST["postApi()_/_fetchJson()"]
        EP["/api/v1/books/:id/import/chapters"]
        EP_FF["/api/v1/fanfic/init"]
        EP_SP["/api/v1/spinoff/init"]
        Wait["waitForStudioBookReady()"]
    end

    UI_Input --> UI_Tab
    UI_Tab --> POST
    POST --> EP
    POST --> EP_FF
    POST --> EP_SP
    EP & EP_FF & EP_SP --> Wait
    Wait --> Success["nav.toBook(bookId)"]
```
**Sources:** [packages/studio/src/pages/ImportManager.tsx:62-154](), [packages/studio/src/lib/book-ready.ts:23-63]()

---

## Consolidation for Long Books
For books with a high chapter count, InkOS uses a consolidation mechanism to prevent narrative state bloat.

- **Mechanism**: It identifies chapters that have been "approved" and merges their temporary state changes into the permanent narrative truth files.
- **State-Degraded Handling**: If a write operation results in a `state-degraded` status, the system halts batch writing and requires manual or automated repair via `write repair-state`. [packages/cli/src/commands/write.ts:63-71]()
- **Automation**: The `Scheduler` monitors book status in its `runWriteCycle` and can pause processing if quality gates or state consistency checks fail. [packages/core/src/pipeline/scheduler.ts:145-151](), [packages/core/src/pipeline/scheduler.ts:172-195]()

**Sources:** [packages/cli/src/commands/write.ts:63-71](), [packages/core/src/pipeline/scheduler.ts:145-151](), [packages/core/src/pipeline/scheduler.ts:209-215]()

---

# Page: Writing Commands

# Writing Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/cli/src/commands/audit.ts
- packages/cli/src/commands/book.ts
- packages/cli/src/commands/daemon.ts
- packages/cli/src/commands/draft.ts
- packages/cli/src/commands/export.ts
- packages/cli/src/commands/import.ts
- packages/cli/src/commands/radar.ts
- packages/cli/src/commands/review.ts
- packages/cli/src/commands/revise.ts
- packages/cli/src/commands/status.ts
- packages/cli/src/commands/style.ts
- packages/cli/src/commands/write.ts
- packages/cli/src/index.ts
- packages/cli/src/utils.ts
- packages/core/src/__tests__/scheduler.test.ts
- packages/core/src/pipeline/scheduler.ts

</details>



This page documents the core writing commands in InkOS: `write next`, `write rewrite`, `write repair-state`, `draft`, `plan`, `compose`, `audit`, and `revise`. These commands control chapter generation through either the full multi-agent pipeline or individual atomic operations.

## Command Categories

InkOS provides two approaches to chapter generation:

**Full Pipeline Commands** execute the complete multi-agent workflow: planning → composing → drafting → auditing → optional revision → state settlement. These are convenience wrappers intended for normal writing operations.

**Atomic Commands** expose individual pipeline phases as standalone operations. These enable external automation (via `--json` output), scripting, and integration with AI agents.

| Command | Type | Purpose | Lock Required | JSON Output |
|---------|------|---------|---------------|-------------|
| `write next` | Full Pipeline | Write next chapter (plan + compose + draft + audit + auto-revise) | Yes | Yes |
| `write rewrite` | Full Pipeline | Regenerate specific chapter with state rollback | Yes | Yes |
| `write repair-state` | Utility | Fix "state-degraded" status by rebuilding truth files | Yes | Yes |
| `draft` | Atomic | Generate chapter draft only (skips audit/revise) | Yes | Yes |
| `plan` | Atomic | Generate `ChapterIntent` and Hook Agenda | Yes | Yes |
| `compose` | Atomic | Compile `ContextPackage` and RuleStack | Yes | Yes |
| `audit` | Atomic | Audit existing chapter against 37 dimensions | No | Yes |
| `revise` | Atomic | Revise existing chapter based on audit issues | Yes | Yes |

Sources: [packages/cli/src/commands/write.ts:9-188](), [packages/cli/src/commands/revise.ts:5-58]()

---

## Full Pipeline Commands

### write next

Executes the complete chapter generation pipeline. It supports batch writing and handles "state-degraded" results by stopping the batch to prevent narrative drift.

**Usage:**
```bash
inkos write next [book-id] [options]
```

**Options:**
| Option | Description | Default |
|--------|-------------|---------|
| `--count <n>` | Number of chapters to write consecutively | `1` |
| `--words <n>` | Override chapter word count from book config | Book config |
| `--context <text>` | Creative guidance (natural language) | None |
| `--context-file <path>` | Read guidance from file | None |
| `--json` | Output structured JSON result | Pretty-printed text |

**Behavior:**
1. Resolves the `bookId` and creative context using `resolveBookId` and `resolveContext` [packages/cli/src/utils.ts:10-28](), [packages/cli/src/utils.ts:174-202]().
2. Initializes a `PipelineRunner` with the project configuration built via `buildPipelineConfig` [packages/cli/src/utils.ts:108-160]().
3. Iteratively calls `pipeline.writeNextChapter(bookId, wordCount)` [packages/cli/src/commands/write.ts:45]().
4. If a chapter returns `status: "state-degraded"`, the batch stops immediately to require manual or automated repair [packages/cli/src/commands/write.ts:63-70]().

**Data Flow Diagram:**

```mermaid
graph TD
    subgraph "CLI Entry"
        [CmdWriteNext] --> [ResolveContext]
    end
    subgraph "PipelineRunner.writeNextChapter"
        [ResolveContext] --> [PipelineRunner]
        [PipelineRunner] --> [PlannerAgent]
        [PlannerAgent] --> [ComposerAgent]
        [ComposerAgent] --> [WriterAgent]
        [WriterAgent] --> [ContinuityAuditor]
        [ContinuityAuditor] --> [ReviserAgent]
        [ReviserAgent] --> [SettlerPhase]
    end
    subgraph "Persistence"
        [SettlerPhase] --> [StateManager.snapshotState]
        [StateManager.snapshotState] --> [UpdateIndexJson]
    end
```

Sources: [packages/cli/src/commands/write.ts:22-86](), [packages/cli/src/utils.ts:108-160](), [packages/cli/src/utils.ts:174-202]()

---

### write rewrite

Regenerates a specific chapter by rolling back the entire book state to the snapshot of the previous chapter.

**Usage:**
```bash
inkos write rewrite [book-id] <chapter> [options]
```

**Behavior:**
1. Validates that a snapshot exists for `chapter - 1` in the `story/snapshots/` directory [packages/cli/src/commands/write.ts:130-133]().
2. Deletes the target chapter file and all subsequent chapter files from the `chapters/` directory [packages/cli/src/commands/write.ts:139-161]().
3. Updates the chapter index via `state.saveChapterIndex` to remove the rewritten chapter and later entries [packages/cli/src/commands/write.ts:149-151]().
4. Invokes `state.restoreState(bookId, restoreFrom)` to overwrite current truth files with the snapshot data [packages/cli/src/commands/write.ts:164]().
5. Triggers a standard `writeNextChapter` flow to generate the new version [packages/cli/src/commands/write.ts:181]().

Sources: [packages/cli/src/commands/write.ts:88-187]()

---

## Atomic & Specialized Commands

### revise

Allows manual triggering of the revision agent on an existing chapter based on audit issues.

**Modes:**
- `spot-fix`: Targets specific lines or small errors.
- `polish`: General prose improvement.
- `rewrite`: Full chapter regeneration based on the same intent.
- `anti-detect`: Specifically modifies prose to lower AI-detection scores.

**Implementation:**
The command resolves the `bookId` and `chapterNumber` [packages/cli/src/commands/revise.ts:17-25]() and calls `pipeline.reviseDraft(bookId, chapterNumber, mode)` [packages/cli/src/commands/revise.ts:34](). It can take an optional `--brief` for one-off creative guidance [packages/cli/src/commands/revise.ts:10]().

Sources: [packages/cli/src/commands/revise.ts:5-58]()

### style analyze & import

The `style` command group handles rhetorical pattern extraction and style mimicry.

- **analyze**: Calls `analyzeStyle` to extract sentence/paragraph statistics and vocabulary diversity (TTR) from a text file [packages/cli/src/commands/style.ts:11-42]().
- **import**: Saves the statistical profile to `story/style_profile.json` and optionally calls `pipeline.generateStyleGuide` to create a qualitative `style_guide.md` via LLM [packages/cli/src/commands/style.ts:45-99]().

Sources: [packages/cli/src/commands/style.ts:7-100]()

### write repair-state

A critical utility for recovering from "state-degraded" status. This occurs when the LLM fails to provide valid structured updates for truth files during the settlement phase.

**Mechanism:**
It invokes the `bootstrapStructuredStateFromMarkdown` pipeline, which uses an LLM to read the chapter prose and "hallucinate" the correct state delta to bring truth files back into alignment with the narrative.

---

## Technical Architecture: CLI to Core

The writing commands bridge the user interface to the `PipelineRunner` and `StateManager`.

```mermaid
classDiagram
    class WriteCommand {
        +next(bookId, opts)
        +rewrite(bookId, chapter, opts)
    }
    class PipelineRunner {
        +writeNextChapter(bookId, words)
        +reviseDraft(bookId, ch, mode)
        +importChapters(opts)
        +importCanon(target, parent)
    }
    class StateManager {
        +loadBookConfig(bookId)
        +snapshotState(bookId, ch)
        +restoreState(bookId, ch)
        +getNextChapterNumber(bookId)
        +saveChapterIndex(bookId, index)
    }
    class WriterAgent {
        +writeChapter(context)
    }

    WriteCommand ..> PipelineRunner : "uses"
    PipelineRunner ..> StateManager : "manages state via"
    PipelineRunner ..> WriterAgent : "orchestrates"
```

Sources: [packages/cli/src/commands/write.ts:1-188](), [packages/cli/src/utils.ts:62-64](), [packages/core/src/pipeline/scheduler.ts:31-55]()

## Daemon Interaction

When running in autonomous mode via `inkos up`, the `Scheduler` class manages writing tasks based on `writeCron` patterns [packages/core/src/pipeline/scheduler.ts:10-23]().

- **Task Scheduling**: Uses `setInterval` to trigger `runWriteCycle` based on the configured cron-to-ms interval [packages/core/src/pipeline/scheduler.ts:65-75]().
- **Concurrency Control**: Limited by `maxConcurrentBooks` [packages/core/src/pipeline/scheduler.ts:189]().
- **Daily Caps**: Monitored via `maxChaptersPerDay` to prevent API cost overruns [packages/core/src/pipeline/scheduler.ts:154-158]().
- **Cooldown**: Implements `cooldownAfterChapterMs` between chapters in a single cycle [packages/core/src/pipeline/scheduler.ts:205-207]().
- **Quality Gates**: Pauses books after consecutive audit failures based on `pauseAfterConsecutiveFailures` [packages/core/src/pipeline/scheduler.ts:146-151]().

Sources: [packages/core/src/pipeline/scheduler.ts:57-116](), [packages/core/src/pipeline/scheduler.ts:172-215](), [packages/cli/src/commands/daemon.ts:43-63]()

---

# Page: Review Workflow Commands

# Review Workflow Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/cli/src/commands/book.ts
- packages/cli/src/commands/daemon.ts
- packages/cli/src/commands/export.ts
- packages/cli/src/commands/radar.ts
- packages/cli/src/commands/review.ts
- packages/cli/src/commands/status.ts
- packages/cli/src/commands/write.ts
- packages/cli/src/utils.ts
- packages/core/src/__tests__/edit-controller.test.ts
- packages/core/src/__tests__/scheduler.test.ts
- packages/core/src/__tests__/state-manager.test.ts
- packages/core/src/interaction/edit-controller.ts
- packages/core/src/models/book.ts
- packages/core/src/pipeline/scheduler.ts
- packages/core/src/state/manager.ts
- packages/studio/src/pages/ProjectSettings.tsx

</details>



This page documents the `inkos review` command family, which provides commands for inspecting, approving, and rejecting draft chapters that have completed the writing pipeline. These commands allow human reviewers to gate-keep chapter publication by examining audit results and chapter content before final approval.

For information about writing chapters, see Writing Commands. For information about the underlying audit system that produces the issues reviewed here, see Continuity Auditor.

## Purpose and Scope

The review workflow commands operate on chapters that have reached terminal states in the automated pipeline: either `ready-for-review` (minor issues only) or `audit-failed` (unresolvable critical issues). These commands modify chapter status in the chapter index but do not re-run any agents or modify chapter content. They serve as the human-in-the-loop quality gate before chapters are considered finalized.

Sources: [packages/cli/src/commands/review.ts:1-7]()

## Review Command Architecture

The `review` command exposes subcommands for managing the chapter approval workflow:

```mermaid
graph TB
    ReviewCmd["review (parent command)"]
    
    List["list [book-id]<br/>List pending chapters"]
    Approve["approve [book-id] &lt;chapter&gt;<br/>Approve single chapter"]
    ApproveAll["approve-all [book-id]<br/>Approve all pending"]
    Reject["reject [book-id] &lt;chapter&gt;<br/>Reject chapter"]
    
    ReviewCmd --> List
    ReviewCmd --> Approve
    ReviewCmd --> ApproveAll
    ReviewCmd --> Reject
    
    List -.->|"reads"| ChapterIndex["ChapterIndex<br/>(index.json)"]
    Approve -.->|"updates"| ChapterIndex
    ApproveAll -.->|"updates"| ChapterIndex
    Reject -.->|"updates"| ChapterIndex
    
    StateManager["StateManager<br/>loadChapterIndex()<br/>saveChapterIndex()"]
    
    ChapterIndex -.-> StateManager
    
    List --> JSONOutput["--json flag<br/>structured output"]
    Approve --> JSONOutput
    ApproveAll --> JSONOutput
    Reject --> JSONOutput
```

**Diagram: Review Command Structure and State Operations**

All review commands accept an optional `book-id` argument which auto-resolves to the single book in the project if omitted. All commands support `--json` output for programmatic consumption.

Sources: [packages/cli/src/commands/review.ts:5-12](), [packages/cli/src/commands/review.ts:107-112](), [packages/cli/src/commands/review.ts:147-151](), [packages/cli/src/commands/review.ts:187-193](), [packages/cli/src/utils.ts:174-202]()

## Chapter Status State Machine

Review commands transition chapters between specific states in the chapter lifecycle. The following diagram shows the valid status values and transitions:

```mermaid
stateDiagram-v2
    [*] --> drafting: "Writer Agent starts"
    drafting --> drafted: "Writer Agent finishes"
    
    drafted --> ready_for_review: "ContinuityAuditor: only<br/>minor issues"
    drafted --> audit_failed: "ContinuityAuditor: critical<br/>issues remain"
    
    ready_for_review --> approved: "review approve"
    ready_for_review --> rejected: "review reject"
    
    audit_failed --> approved: "review approve<br/>(human override)"
    audit_failed --> rejected: "review reject"
    
    approved --> [*]: "Final state"
    rejected --> [*]: "Final state"
    
    note right of ready_for_review
        Status: "ready-for-review"
        Trigger: ContinuityAuditor
        found zero critical issues
    end note
    
    note right of audit_failed
        Status: "audit-failed"
        Trigger: ContinuityAuditor
        found critical issues and
        Reviser could not fix
    end note
```

**Diagram: Chapter Status Lifecycle**

The status field in each chapter entry uses specific string values including `"ready-for-review"`, `"audit-failed"`, `"approved"`, `"rejected"`, and `"state-degraded"`.

Sources: [packages/cli/src/commands/review.ts:31-34](), [packages/cli/src/commands/review.ts:127-128](), [packages/cli/src/commands/review.ts:165-165](), [packages/cli/src/commands/status.ts:40-49]()

## Command Reference

### review list

Lists all chapters in `ready-for-review` or `audit-failed` status across one or all books.

**Syntax:**
```bash
inkos review list [book-id] [--json]
```

**Behavior:**

1. Resolves book ID(s): single book if provided, or all books via `StateManager.listBooks()` [packages/cli/src/commands/review.ts:18-18]().
2. For each book, loads chapter index via `StateManager.loadChapterIndex()` [packages/cli/src/commands/review.ts:30-30]().
3. Filters chapters where `status === "ready-for-review" || status === "audit-failed"` [packages/cli/src/commands/review.ts:31-34]().
4. Displays chapter number, title, word count (formatted by genre/language rules via `formatLengthCount`), status, and `auditIssues` array [packages/cli/src/commands/review.ts:38-65]().

Sources: [packages/cli/src/commands/review.ts:9-81](), [packages/cli/src/commands/review.ts:57-57]()

### review approve

Approves a single chapter, changing its status to `approved`.

**Syntax:**
```bash
inkos review approve [book-id] <chapter> [--json]
```

**Argument Parsing:**
The command uses a variadic argument parser `parseBookAndChapter()` that supports two patterns:
- **Auto-detect book:** `inkos review approve 3` [packages/cli/src/commands/review.ts:90-96]().
- **Explicit book:** `inkos review approve my-book 3` [packages/cli/src/commands/review.ts:97-103]().

**Behavior:**
1. Loads chapter index via `StateManager.loadChapterIndex(bookId)` [packages/cli/src/commands/review.ts:119-119]().
2. Finds chapter entry matching `number === chapterNum` [packages/cli/src/commands/review.ts:120-120]().
3. Updates entry: `status = "approved"`, `updatedAt = new Date().toISOString()` [packages/cli/src/commands/review.ts:125-129]().
4. Persists modified index via `StateManager.saveChapterIndex(bookId, index)` [packages/cli/src/commands/review.ts:130-130]().

Sources: [packages/cli/src/commands/review.ts:107-145]()

### review approve-all

Approves all pending chapters in a book in a single operation.

**Syntax:**
```bash
inkos review approve-all [book-id] [--json]
```

**Behavior:**
1. Resolves book ID and loads chapter index [packages/cli/src/commands/review.ts:155-158]().
2. Maps over all chapter entries, transforming those with `status === "ready-for-review" || status === "audit-failed"` to `status = "approved"` [packages/cli/src/commands/review.ts:162-168]().
3. Persists updated index via `StateManager.saveChapterIndex()` [packages/cli/src/commands/review.ts:170-170]().

Sources: [packages/cli/src/commands/review.ts:147-185]()

### review reject

Rejects a single chapter. This command triggers snapshot/rollback mechanics to ensure narrative continuity.

**Syntax:**
```bash
inkos review reject [book-id] <chapter> [--reason <reason>] [--keep-subsequent] [--json]
```

**Behavior:**
1. Finds chapter entry in the index [packages/cli/src/commands/review.ts:202-202]().
2. If `--keep-subsequent` is **NOT** specified (default), the system identifies all chapters starting from the rejected one and removes them from the index and disk [packages/cli/src/commands/write.ts:148-161]().
3. Restores the book state to the snapshot of the *previous* chapter (`chapter - 1`) using `StateManager.restoreState()` [packages/cli/src/commands/write.ts:164-168]().

Sources: [packages/cli/src/commands/review.ts:187-225](), [packages/cli/src/commands/write.ts:139-168]()

## Snapshot and Rollback Mechanics

InkOS uses a snapshot-based rollback system to ensure narrative consistency when rejections or rewrites occur. This prevents "poisoned" truth files from affecting future chapters.

```mermaid
graph TD
    subgraph "Filesystem Space"
        SnapshotDir["books/ID/story/snapshots/N/"]
        StateDir["books/ID/story/state/"]
        ChaptersDir["books/ID/chapters/"]
    end

    subgraph "Code Entity Space (StateManager)"
        Restore["restoreState(bookId, N)"]
        Snapshot["snapshotState(bookId, N)"]
    end

    SnapshotDir -- "read by" --> Restore
    Restore -- "overwrites" --> StateDir
    StateDir -- "read by" --> Snapshot
    Snapshot -- "writes to" --> SnapshotDir
    
    Restore -.->|"triggers deletion in"| ChaptersDir
```

**Diagram: Snapshot and Restoration Mechanics**

1. **Snapshotting:** After every successful chapter write (or book initialization), the `StateManager` creates a snapshot of the current "Truth Files" (the contents of the `state/` directory) in `books/<book-id>/story/snapshots/<chapter-number>/` [packages/core/src/state/manager.ts:171-173]().
2. **Rollback:** During a `reject` (without `--keep-subsequent`) or `rewrite`, the system:
   - Deletes the chapter file and all subsequent chapter files [packages/cli/src/commands/write.ts:139-161]().
   - Deletes entries from the `index.json` [packages/cli/src/commands/write.ts:149-151]().
   - Copies the contents of snapshot `N-1` back into the active `story/state/` directory [packages/cli/src/commands/write.ts:164-168]().

Sources: [packages/cli/src/commands/write.ts:126-174](), [packages/core/src/state/manager.ts:171-173]()

## Data Model and File Operations

Review commands interact with the chapter index persistence layer through `StateManager` methods. The chapter index is a canonical list of metadata stored in `index.json`.

```mermaid
graph LR
    subgraph "Code Entities"
        ReviewCmd["review commands"]
        LoadOp["StateManager.loadChapterIndex()"]
        SaveOp["StateManager.saveChapterIndex()"]
    end
    
    subgraph "Persistence"
        IndexFile["books/&lt;book-id&gt;/chapters/index.json"]
    end
    
    ReviewCmd -->|"invokes"| LoadOp
    ReviewCmd -->|"invokes"| SaveOp
    
    LoadOp -.->|"reads"| IndexFile
    SaveOp -.->|"writes"| IndexFile
```

**Diagram: Review Commands Data Flow**

Sources: [packages/cli/src/commands/review.ts:30-30](), [packages/cli/src/commands/review.ts:130-130](), [packages/cli/src/commands/review.ts:170-170](), [packages/core/src/state/manager.ts:194-205]()

---

# Page: Utility Commands

# Utility Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .github/workflows/release.yml
- .gitignore
- .node-version
- .nvmrc
- packages/cli/src/__tests__/publish-package.test.ts
- packages/cli/src/commands/analytics.ts
- packages/cli/src/commands/audit.ts
- packages/cli/src/commands/book.ts
- packages/cli/src/commands/daemon.ts
- packages/cli/src/commands/draft.ts
- packages/cli/src/commands/export.ts
- packages/cli/src/commands/import.ts
- packages/cli/src/commands/radar.ts
- packages/cli/src/commands/review.ts
- packages/cli/src/commands/revise.ts
- packages/cli/src/commands/status.ts
- packages/cli/src/commands/style.ts
- packages/cli/src/commands/write.ts
- packages/cli/src/index.ts
- packages/cli/src/utils.ts
- packages/core/src/__tests__/pipeline-runner-memory-sync.test.ts
- packages/core/src/__tests__/scheduler.test.ts
- packages/core/src/pipeline/scheduler.ts
- scripts/verify-no-workspace-protocol.mjs

</details>



Utility commands provide diagnostic, informational, maintenance, and analytical capabilities for InkOS projects. These commands inspect project health, display current state, export content, perform market research, and evaluate writing quality. Unlike writing or book management commands, utility commands typically do not modify story content or truth files, with the exception of the `review` and `daemon` commands.

---

## Overview

InkOS provides several utility commands that serve distinct operational purposes:

| Command | Purpose | Modifies Project |
|---------|---------|------------------|
| `status` | Display project and book statistics, including audit issues | No |
| `export` | Export books to TXT, Markdown, or EPUB formats | No |
| `doctor` | Diagnose configuration and environment issues | No |
| `update` | Update book settings (chapter words, target count, etc.) | Yes (`book.json`) |
| `eval` | Generate structured quality reports and detect quality drift | No |
| `analytics` | Show token usage, cost estimates, and issue distributions | No |
| `up / down` | Start/stop the autonomous background daemon | Yes (Creates `inkos.pid` and logs) |
| `consolidate` | Compress narrative history for long-span context management | Yes (`volume_summaries.md`) |

**Sources:** [packages/cli/src/commands/status.ts:5-10](), [packages/cli/src/commands/export.ts:6-12](), [packages/cli/src/commands/book.ts:101-103](), [packages/cli/src/commands/daemon.ts:10-13](), [packages/cli/src/utils.ts:42-46]()

---

## Command Execution Architecture

The following diagram illustrates how utility commands integrate with core systems and data sources.

### Natural Language Space to Code Entity Space: Utility Flow
```mermaid
graph TB
    subgraph "CLI Command Layer [packages/cli/src/commands/]"
        StatusCmd["statusCommand"]
        UpdateCmd["bookCommand.update"]
        ExportCmd["exportCommand"]
        DoctorCmd["resolveConfigWithDiagnostics"]
        DaemonCmd["upCommand / downCommand"]
        ConsolidateCmd["consolidateCommand"]
    end
    
    subgraph "Core Logic [@actalk/inkos-core]"
        StateManager["class StateManager"]
        PipelineRunner["class PipelineRunner"]
        Scheduler["class Scheduler"]
        ConsolidatorAgent["class ConsolidatorAgent"]
        ConfigResolver["resolveEffectiveLLMConfig()"]
    end
    
    subgraph "Data Persistence"
        BookConfig["books/{id}/book.json"]
        ChapterIndex["books/{id}/index.json"]
        ChaptersDir["books/{id}/chapters/*.md"]
        TruthFiles["story/*.md"]
        PidFile["inkos.pid"]
    end
    
    StatusCmd --> StateManager
    UpdateCmd --> StateManager
    ExportCmd --> StateManager
    DoctorCmd --> ConfigResolver
    DaemonCmd --> Scheduler
    ConsolidateCmd --> ConsolidatorAgent
    
    ConsolidatorAgent --> StateManager
    Scheduler --> PidFile
    
    StateManager --> BookConfig
    StateManager --> ChapterIndex
    StateManager --> TruthFiles
```
**Sources:** [packages/cli/src/commands/status.ts:13-37](), [packages/cli/src/commands/book.ts:112-115](), [packages/cli/src/commands/daemon.ts:43-53](), [packages/cli/src/utils.ts:53-60](), [packages/cli/src/commands/export.ts:17-19]()

---

## Status and Book Updates

The `status` and `book update` commands provide snapshots of book progress and a mechanism to adjust metadata.

### Status Command
The `status` command iterates through books discovered by `StateManager.listBooks()` [packages/cli/src/commands/status.ts:15-16](). It calculates word counts and groups chapters by status:
- `[+]` : `approved`
- `[!]` : `audit-failed` (surfaces critical issues) [packages/cli/src/commands/status.ts:97-98]()
- `[x]` : `state-degraded` (surfaces state-specific warnings) [packages/cli/src/commands/status.ts:99-100]()
- `[~]` : `ready-for-review`

It also checks for legacy state formats and provides a `migrationHint` if the book was created with a version prior to v0.6 [packages/cli/src/commands/status.ts:35-36]().

### Update Command
The `update` command allows modification of the `BookConfig` for a specific `book-id`. It supports updating `chapterWordCount`, `targetChapters`, `status`, and `language` [packages/cli/src/commands/book.ts:117-122](). Changes are persisted via `StateManager.saveBookConfig()` [packages/cli/src/commands/book.ts:141]().

**Sources:** [packages/cli/src/commands/status.ts:81-125](), [packages/cli/src/commands/book.ts:110-158]()

---

## Export and Consolidation

### Export Command
The `export` command uses `writeExportArtifact()` to consolidate fragmented chapter files into a single distribution format (txt, md, or epub) [packages/cli/src/commands/export.ts:19-23]().

### Consolidate Command
For books reaching high chapter counts, the `consolidate` command invokes the `ConsolidatorAgent`. This utility compresses the narrative history found in `chapter_summaries.md` into `volume_summaries.md`. This reduces the token pressure on the `ComposerAgent` by replacing granular chapter history with high-level volume arcs, effectively extending the "memory" of the LLM for long-running series.

**Sources:** [packages/cli/src/commands/export.ts:19-36](), [packages/cli/src/commands/book.ts:4-5]()

---

## Doctor and Environment Diagnostics

The `doctor` command (invoked via configuration diagnostics) is the primary tool for troubleshooting LLM connectivity and project structure.

- **Config Layering:** It resolves the effective configuration by merging `inkos.json`, environment variables, and CLI overrides [packages/cli/src/utils.ts:52-59]().
- **Requirement Checks:** It verifies the environment, such as checking for SQLite memory support in the current Node.js runtime [packages/cli/src/utils.ts:116-122]().
- **API Validation:** If `requireApiKey` is set, it ensures that credentials for the selected provider (e.g., OpenAI, Anthropic) are present in the environment layers [packages/cli/src/utils.ts:53-60]().

**Sources:** [packages/cli/src/utils.ts:42-60](), [packages/cli/src/runtime-requirements.ts:1-4]()

---

## Daemon Mode (Autonomous Writing)

The `up` command initializes a `Scheduler` instance to manage background writing and research cycles [packages/cli/src/commands/daemon.ts:43]().

- **PID Management:** Creates an `inkos.pid` file in the project root to prevent multiple daemon instances [packages/cli/src/commands/daemon.ts:37]().
- **Logging:** Redirects output to `inkos.log` using a `JsonLineSink` for machine-readable logs or a `WriteStream` for standard text [packages/cli/src/commands/daemon.ts:40-41]().
- **Lifecycle:** The daemon listens for `SIGINT` and `SIGTERM` to perform a clean shutdown, stopping the scheduler and removing the PID file [packages/cli/src/commands/daemon.ts:66-79]().

**Sources:** [packages/cli/src/commands/daemon.ts:21-63](), [packages/cli/src/utils.ts:128-130]()

---

## Summary of Output Formats

| Command | Standard Output | `--json` Output |
|---------|-----------------|-----------------|
| `status` | Tree-view of books/chapters with icons | Object with `project` root and `books` metadata [packages/cli/src/commands/status.ts:128]() |
| `export` | Path to generated file and word count | Metadata: `chaptersExported`, `totalWords`, `outputPath` [packages/cli/src/commands/export.ts:26-32]() |
| `update` | List of changed fields (Key: Old -> New) | The updated `BookConfig` object [packages/cli/src/commands/book.ts:143-145]() |
| `daemon up` | Scheduler configuration and real-time status | N/A (Streaming log to file) [packages/cli/src/commands/daemon.ts:40-41]() |

**Sources:** [packages/cli/src/commands/status.ts:127-129](), [packages/cli/src/commands/export.ts:25-32](), [packages/cli/src/commands/book.ts:143-149]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/cli/src/__tests__/interact-command.test.ts
- packages/cli/src/__tests__/tui-agent-session.test.ts
- packages/cli/src/commands/agent.ts
- packages/cli/src/commands/book.ts
- packages/cli/src/commands/daemon.ts
- packages/cli/src/commands/detect.ts
- packages/cli/src/commands/export.ts
- packages/cli/src/commands/interact.ts
- packages/cli/src/commands/radar.ts
- packages/cli/src/commands/review.ts
- packages/cli/src/commands/status.ts
- packages/cli/src/commands/write.ts
- packages/cli/src/tui/agent-input.ts
- packages/cli/src/tui/setup.ts
- packages/cli/src/utils.ts
- packages/core/src/__tests__/ai-tells.test.ts
- packages/core/src/__tests__/detection-insights.test.ts
- packages/core/src/__tests__/detector.test.ts
- packages/core/src/__tests__/scheduler.test.ts
- packages/core/src/__tests__/sensitive-words.test.ts
- packages/core/src/__tests__/style-analyzer.test.ts
- packages/core/src/__tests__/webhook.test.ts
- packages/core/src/agents/ai-tells.ts
- packages/core/src/agents/sensitive-words.ts
- packages/core/src/agents/style-analyzer.ts
- packages/core/src/pipeline/scheduler.ts

</details>



This page documents advanced CLI commands and background services that extend InkOS beyond basic writing workflows. These features include a natural language agent mode, background daemon services, market scanning (Radar), and integration protocols for external agents like OpenClaw.

---

## Natural Language Agent Mode

The `interact` command (and the underlying `agent` logic) provides a natural language interface to InkOS. It allows users or external systems to issue instructions in plain text, which are then translated into specific pipeline actions using tool-calling.

### Command Syntax
The `interact` command is designed for both human use and machine-to-machine integration. It leverages `runAgentSession` to manage the interaction state.

```bash
# Human-like interaction
inkos interact "帮我写一本都市修仙,主角是个程序员"

# Explicit message passing (OpenClaw compatible)
inkos interact --message "continue current book" --book harbor

# Structured integration
inkos interact "切换到全自动" --json
```
Sources: [packages/cli/src/commands/interact.ts:49-55](), [packages/cli/src/commands/interact.ts:81-94](), [packages/cli/src/tui/agent-input.ts:52-74]()

### Architecture & Tool Execution
The interaction system uses a shared "Interaction Kernel" that maps natural language intents to code entities. The `processTuiAgentInput` function (used by the TUI) and the `interact` command both route through `runAgentSession`.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Input["User Input: '/write'"]
        Intent["Requested Intent: write_next"]
    end

    subgraph "InteractionKernel (packages/core)"
        Session["runAgentSession()"]
        Tools["AgentTools (read/edit/sub_agent)"]
        Runner["PipelineRunner"]
    end

    subgraph "AtomicOperations"
        Op1["Runner.writeNextChapter()"]
        Op2["Runner.initBook()"]
        Op3["StateManager.loadBookConfig()"]
    end

    Input --> Session
    Session --> Intent
    Intent --> Tools
    Tools --> Op1
    Tools --> Op2
    Tools --> Op3
    Op1 -.-> Runner
    Op3 -.-> ST["StateManager"]
```
Sources: [packages/cli/src/tui/agent-input.ts:11-42](), [packages/cli/src/commands/interact.ts:81-94](), [packages/cli/src/tui/agent-input.ts:52-74]()

### JSON Flag for External Integration
When the `--json` flag is used, the command bypasses human-readable formatting and emits a structured JSON object containing the `responseText` and the `session` object (including `sessionId`, `sessionKind`, and `activeBookId`). This is the primary mechanism for **OpenClaw** or other agentic frameworks to control InkOS.

Sources: [packages/cli/src/commands/interact.ts:103-109](), [packages/cli/src/__tests__/tui-agent-session.test.ts:107-118]()

---

## Daemon Mode

The Daemon service allows InkOS to operate in an autonomous "set-and-forget" mode. It manages background writing cycles and market scanning based on cron schedules defined in the project configuration.

### Daemon Lifecycle
The daemon is controlled via `up` and `down` commands. It maintains a `inkos.pid` file in the project root to prevent multiple instances and logs to `inkos.log`.

| Command | Action | Implementation |
| :--- | :--- | :--- |
| `inkos up` | Starts the `Scheduler` | [packages/cli/src/commands/daemon.ts:10-13]() |
| `inkos down` | Sends `SIGTERM` to PID | [packages/cli/src/commands/daemon.ts:103-105]() |

### The Scheduler
The `Scheduler` class is the core engine of the daemon. It manages two primary flight paths: `triggerWriteCycle` and `triggerRadarScan`. It includes logic to prevent overlapping executions if a previous cycle is still active via `writeCycleInFlight` and `radarScanInFlight` locks.

**Daemon Execution Logic**
```mermaid
sequenceDiagram
    participant S["Scheduler (packages/core/src/pipeline/scheduler.ts)"]
    participant P["PipelineRunner (packages/core/src/pipeline/runner.ts)"]
    participant ST["StateManager (packages/core/src/state/manager.ts)"]

    S->>S: start()
    Note over S: Initialize cron timers (radarCron, writeCron)
    
    loop Write Cycle
        S->>ST: listBooks()
        ST-->>S: Active Book IDs
        S->>S: Filter maxConcurrentBooks
        loop Per Book (processBook)
            S->>P: writeNextChapter()
            P-->>S: Result (status: ready/state-degraded)
            alt status == "state-degraded"
                S->>S: recordFailure()
                S->>S: Pause Book if consecutiveFailures > limit
            end
        end
    end

    loop Radar Scan
        S->>P: runRadar()
        Note right of S: Market Trends Analysis
    end
```
Sources: [packages/core/src/pipeline/scheduler.ts:31-55](), [packages/core/src/pipeline/scheduler.ts:103-131](), [packages/cli/src/commands/daemon.ts:43-63]()

### Quality Gates & Retries
The daemon implements `QualityGates` to ensure autonomous output meets standards:
- **Max Audit Retries**: Number of times to re-attempt a chapter if the `Auditor` fails it.
- **Retry Temperature**: Automatically increments LLM temperature (e.g., `retryTemperatureStep`) on retries.
- **Daily Cap**: Limits total chapters written per day via `isDailyCapReached()` to manage API costs.
- **Cooldown**: Enforces `cooldownAfterChapterMs` between chapters in a single cycle.
Sources: [packages/core/src/pipeline/scheduler.ts:145-176](), [packages/core/src/pipeline/scheduler.ts:198-210]()

---

## Radar (Market Intelligence)

The `radar` command allows the system to pull real-time data from web sources to identify trending genres and tropes.

### Data Flow
1. **Trigger**: `inkos radar scan` (via CLI or Daemon) calls `pipeline.runRadar()`.
2. **Execution**: The `RadarAgent` utilizes pluggable `RadarSource` implementations defined in the configuration.
3. **Persistence**: Results are typically utilized to update the `market_trends.md` or used as `externalContext` for the `ArchitectAgent`.
4. **Daemon Integration**: The `Scheduler` triggers radar scans based on `radarCron`.

Sources: [packages/cli/src/utils.ts:155-156](), [packages/core/src/pipeline/scheduler.ts:118-131]()

---

## Genre, Style, and Detection

Advanced writing control is achieved through specialized subsystems that handle the nuances of AI generation and narrative style.

### 1. Genre Profiles
InkOS supports 15+ built-in genres. These profiles control the `Auditor`'s dimensions and the `Writer`'s vocabulary. The `status` command uses `readGenreProfile` to determine the appropriate `LengthCountingMode` (words vs. characters) for the book's language.
Sources: [packages/cli/src/commands/status.ts:36-38](), [packages/cli/src/commands/book.ts:55-59]()

### 2. AIGC Detection System
Integrated into the writing pipeline, detection is used to identify "AI-flavored" text.
- **Heuristics**: The `Auditor` checks for AI tells via `ai-tells.ts`.
- **External API**: Supports integration via `DetectionConfig`.
- **Rewrite Loop**: The `detectAndRewrite` function allows the pipeline to automatically fix chapters that fail AI detection thresholds.
Sources: [packages/core/src/pipeline/scheduler.ts:7-19](), [packages/core/src/pipeline/scheduler.ts:145-151]()

### 3. State Management & Rewriting
Advanced state control is available via `write rewrite` and `review reject`.
- **Rollback**: `state.restoreState(bookId, chapter - 1)` reverts all truth files to a specific point in time.
- **Cleanup**: The `rewrite` command automatically removes subsequent chapter files and index entries to maintain consistency.
Sources: [packages/cli/src/commands/write.ts:126-168](), [packages/cli/src/commands/review.ts:188-206]()

---

## External Integration & Compatibility

### --json Flag
Most management commands (`book create`, `write next`, `status`, `review list`) support a `--json` flag. This facilitates integration with external dashboards or automated agents by providing machine-readable output.
Sources: [packages/cli/src/commands/book.ts:29-30](), [packages/cli/src/commands/write.ts:20-21](), [packages/cli/src/commands/status.ts:9-10]()

### Interact Command (OpenClaw)
The `interact` command is specifically built for compatibility with the OpenClaw skill system. It supports:
- **Session Persistence**: Via the `--session` flag.
- **Context Binding**: Via the `--book` flag to lock the agent to a specific book.
- **Piped Input**: Supports reading prompts from `stdin` for CLI chaining.
Sources: [packages/cli/src/commands/interact.ts:49-55](), [packages/cli/src/commands/interact.ts:34-43]()

---

# Page: Core Agents

# Core Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/core/src/__tests__/agent-session.test.ts
- packages/core/src/__tests__/agent-system-prompt.test.ts
- packages/core/src/__tests__/agent-tools.test.ts
- packages/core/src/__tests__/interaction-models.test.ts
- packages/core/src/__tests__/pipeline-runner.test.ts
- packages/core/src/__tests__/writer.test.ts
- packages/core/src/agent/agent-session.ts
- packages/core/src/agent/agent-system-prompt.ts
- packages/core/src/agent/agent-tools.ts
- packages/core/src/agent/index.ts
- packages/core/src/agents/architect.ts
- packages/core/src/agents/continuity.ts
- packages/core/src/agents/reviser.ts
- packages/core/src/agents/writer.ts
- packages/core/src/interaction/action-envelope.ts
- packages/core/src/interaction/session.ts
- packages/core/src/pipeline/runner.ts
- packages/core/src/utils/narrative-control.ts

</details>



This page provides an overview of InkOS's core agent architecture and the specialized agents that collectively produce novel chapters. Each agent performs a distinct operation in the writing pipeline, from foundation building to generation and quality assurance.

For detailed documentation of each agent's implementation, see:
- [Agent Architecture](#5.1) — Explain the `BaseAgent` class, `AgentContext`, `LLMClient` injection, and the agent session system used by the natural language agent mode.
- [Architect Agent](#5.2) — Document foundation generation: story frame, volume map, roles, book rules, and the Foundation Reviewer gatekeeper.
- [Planner and Composer Agents](#5.3) — Document the `PlannerAgent` (Intent generation) and `ComposerAgent` (Context/RuleStack compilation).
- [Writer Agent](#5.4) — Document chapter generation, the two-phase creative/settlement approach, and prompt construction.
- [Continuity Auditor](#5.5) — Document the 37-dimension audit system, issue detection, and AI-tell analysis.
- [Reviser Agent](#5.6) — Document revision modes (polish, rewrite, rework, anti-detect, spot-fix) and the patch mechanism.
- [Radar Agent](#5.7) — Document market scanning, trend analysis, and web search integration.

---

## Purpose and Architecture

InkOS implements a multi-agent pipeline where each agent is a specialized LLM-powered component. This separation of concerns prevents the context overload and role confusion that occurs when a single LLM is asked to handle all narrative aspects simultaneously.

The core agents are:

| Agent | Responsibility | Implementation |
|-------|---------------|----------------|
| **Radar** | Market trend scanning and reader preference analysis | [packages/core/src/agents/radar.ts:18]() |
| **Architect** | Book foundation generation: story frame, volume map, roles, and initial state | [packages/core/src/agents/architect.ts:106]() |
| **Planner** | Generates `ChapterIntent` (Goal, Conflicts, Hook Agenda) | [packages/core/src/agents/planner.ts:10]() |
| **Composer** | Compiles `ContextPackage` and `RuleStack` for the writer | [packages/core/src/agents/composer.ts:11]() |
| **Writer** | Chapter prose generation and state settlement | [packages/core/src/agents/writer.ts:135]() |
| **Auditor** | 37-dimension quality validation against truth files | [packages/core/src/agents/continuity.ts:1]() |
| **Reviser** | Content revision based on audit issues | [packages/core/src/agents/reviser.ts:111]() |

Sources: [packages/core/src/pipeline/runner.ts:8-21](), [packages/core/src/agents/writer.ts:135-138]()

---

## Agent Pipeline Flow

The following diagram maps the "Natural Language Space" of user intent to the "Code Entity Space" of the pipeline's execution.

**Pipeline Orchestration (NL Space to Code Entity Space)**

```mermaid
sequenceDiagram
    participant User as "User / Agent Mode"
    participant PR as "PipelineRunner"
    participant Planner as "PlannerAgent"
    participant Composer as "ComposerAgent"
    participant Writer as "WriterAgent"
    participant Auditor as "ContinuityAuditor"
    participant Reviser as "ReviserAgent"
    participant SM as "StateManager"

    User->>PR: write_full_pipeline(bookId)
    PR->>SM: acquireBookLock()
    
    Note over PR: Phase 1: Planning
    PR->>Planner: planChapter(input)
    Planner-->>PR: ChapterIntent (Goal, Hooks)
    
    Note over PR: Phase 2: Composition
    PR->>Composer: composeGovernedChapter(input)
    Composer-->>PR: ContextPackage + RuleStack
    
    Note over PR: Phase 3: Generation
    PR->>Writer: writeChapter(WriteChapterInput)
    Writer-->>PR: WriteChapterOutput (Prose + State Delta)
    
    Note over PR: Phase 4: Quality Loop
    PR->>Auditor: auditChapter(content)
    Auditor-->>PR: AuditResult (issues[])
    
    alt Critical Issues Found
        PR->>Reviser: reviseChapter(issues, mode="spot-fix")
        Reviser-->>PR: ReviseOutput (revisedContent)
    end
    
    PR->>SM: snapshotState(chapterNumber)
    PR->>SM: releaseLock()
```

Sources: [packages/core/src/pipeline/runner.ts:36-54](), [packages/core/src/agents/writer.ts:152-160](), [packages/core/src/agents/composer.ts:11-12]()

---

## Agent Context and Base Architecture

All agents extend `BaseAgent` and share a common `AgentContext`. This context provides the infrastructure for LLM communication, project-level file access, and logging.

**Agent Hierarchy and Infrastructure**

```mermaid
graph TB
    subgraph "Core Agents (Code Entity Space)"
        BaseAgent["BaseAgent"]
        ArchitectAgent["ArchitectAgent"]
        WriterAgent["WriterAgent"]
        PlannerAgent["PlannerAgent"]
        ComposerAgent["ComposerAgent"]
        ContinuityAuditor["ContinuityAuditor"]
        ReviserAgent["ReviserAgent"]
        
        BaseAgent --> ArchitectAgent
        BaseAgent --> WriterAgent
        BaseAgent --> PlannerAgent
        BaseAgent --> ComposerAgent
        BaseAgent --> ContinuityAuditor
        BaseAgent --> ReviserAgent
    end
    
    subgraph "Shared Infrastructure"
        AgentContext["AgentContext<br/>{ client, model, projectRoot }"]
        LLMClient["LLMClient<br/>(chat / chatCompletion)"]
        StateManager["StateManager<br/>(Truth File I/O)"]
        MemoryDB["MemoryDB<br/>(Narrative Fact Store)"]
    end
    
    AgentContext --> BaseAgent
    BaseAgent -->|"chat()"| LLMClient
    BaseAgent -->|"chatCompletion()"| LLMClient
    StateManager --> PR["PipelineRunner"]
```

Sources: [packages/core/src/agents/base.ts:15-101](), [packages/core/src/agents/writer.ts:135](), [packages/core/src/state/manager.ts:23](), [packages/core/src/state/memory-db.ts:24]()

---

## Core Agent Responsibilities

### Architect Agent - Foundation Building
The `ArchitectAgent` is responsible for generating the structural foundations of a new book or fanfic. It produces the `story_frame.md` (thematic core), `volume_map.md` (pacing and arcs), and role cards in the `roles/` directory [packages/core/src/agents/architect.ts:19-56](). It also initializes the `pending_hooks.md` pool with "startChapter=0" seeds [packages/core/src/agents/architect.ts:33]().

### Writer Agent - Prose & State Settlement
The `WriterAgent` is the primary generator. It operates in a two-phase approach:
1.  **Creative Generation**: Producing the chapter prose using a `RuleStack` and `ContextPackage` [packages/core/src/agents/writer.ts:152-178]().
2.  **State Settlement**: Updating the seven canonical truth files (e.g., `current_state.md`, `particle_ledger.md`) based on the events of the chapter [packages/core/src/agents/writer.ts:114-123]().

It utilizes `parseCreativeOutput` and `parseSettlementOutput` to extract structured data from LLM responses [packages/core/src/agents/writer.ts:9-39]().

### Continuity Auditor - The 37-Dimension Guard
The `ContinuityAuditor` performs a multi-dimensional check against the truth files. It detects issues across narrative, logic, and style dimensions (e.g., OOC check, power scaling, lexical fatigue) [packages/core/src/agents/continuity.ts:48-86](). It also incorporates deterministic checks via `analyzeAITells` [packages/core/src/agents/ai-tells.ts:21]() and `analyzeSensitiveWords` [packages/core/src/agents/sensitive-words.ts:22]().

### Reviser Agent - Targeted Fixes
The `ReviserAgent` addresses issues identified by the Auditor using several modes:
*   **`spot-fix`**: Minimal change mode using `applySpotFixPatches` [packages/core/src/agents/reviser.ts:16]().
*   **`anti-detect`**: Rewriting to reduce AI-generated signatures by breaking sentence patterns and removing "AI markers" like "不禁" or "仿佛" [packages/core/src/agents/reviser.ts:96-107]().
*   **`polish`/`rewrite`/`rework`**: Varying levels of creative intervention [packages/core/src/agents/reviser.ts:91-95]().

### Natural Language Agent Mode
In addition to the pipeline agents, InkOS includes a conversational `AgentSession` system. This system allows users to interact with the project via a chat interface, utilizing tools like `propose_action` (to trigger production workflows), `read`, `grep`, and `sub_agent` (to delegate tasks to core agents like the `WriterAgent`) [packages/core/src/agent/agent-session.ts:18-39]().

Sources: [packages/core/src/agents/reviser.ts:15-16](), [packages/core/src/agent/agent-session.ts:115-132]()

---

## Summary of Truth File Interaction

Agents maintain continuity by reading from and writing to the seven canonical truth files.

| Truth File | Primary Agent | Purpose |
|------------|---------------|---------|
| `current_state.md` | Writer / Reviser | Physical locations, character status, and current facts [packages/core/src/agents/writer.ts:168](). |
| `particle_ledger.md` | Writer / Reviser | Numerical resources, XP, and power scaling [packages/core/src/agents/writer.ts:169](). |
| `pending_hooks.md` | Writer / Reviser | Foreshadowing and plot threads [packages/core/src/agents/writer.ts:170](). |
| `chapter_summaries.md` | Writer | Historical log of events and chapter metadata [packages/core/src/agents/writer.ts:171](). |
| `subplot_board.md` | Writer | Active narrative threads and progress [packages/core/src/agents/writer.ts:172](). |
| `emotional_arcs.md` | Writer | Character internal states and growth [packages/core/src/agents/writer.ts:173](). |
| `character_matrix.md` | Writer | Relational data between characters [packages/core/src/agents/writer.ts:174](). |

Sources: [packages/core/src/agents/writer.ts:156-178](), [packages/core/src/pipeline/runner.ts:34-43]()

---

# Page: Agent Architecture

# Agent Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/core/src/__tests__/agent-session.test.ts
- packages/core/src/__tests__/agent-system-prompt.test.ts
- packages/core/src/__tests__/agent-tools.test.ts
- packages/core/src/__tests__/context-transform.test.ts
- packages/core/src/__tests__/interaction-models.test.ts
- packages/core/src/agent/agent-session.ts
- packages/core/src/agent/agent-system-prompt.ts
- packages/core/src/agent/agent-tools.ts
- packages/core/src/agent/context-transform.ts
- packages/core/src/agent/index.ts
- packages/core/src/agents/base.ts
- packages/core/src/interaction/action-envelope.ts
- packages/core/src/interaction/session.ts
- packages/core/src/utils/logger.ts
- packages/core/src/utils/web-search.ts

</details>



## Purpose and Scope

This page documents the foundational agent architecture that all specialized agents in InkOS build upon. It covers the `BaseAgent` abstract class, the `AgentContext` dependency injection pattern, common LLM interaction patterns (including integrated web search), and the agent session system used by the natural language agent mode.

For documentation of specific agent implementations (Architect, Writer, Auditor, Reviser, Radar), see their respective pages under section 5. For the multi-agent pipeline orchestration that coordinates these agents, see [3.3 Multi-Agent Pipeline]().

---

## Base Agent Class

All agents in InkOS inherit from `BaseAgent`, an abstract class defined in `packages/core/src/agents/base.ts` [15-100](). It provides shared LLM interaction capabilities, integrated web search utilities, and enforces a common interface.

### Class Structure

```mermaid
classDiagram
    class BaseAgent {
        <<abstract>>
        #ctx: AgentContext
        #chat(messages, options) Promise~LLMResponse~
        #chatWithSearch(messages, options) Promise~LLMResponse~
        +name() string*
    }
    
    class ArchitectAgent {
        +generateFoundation() Promise
    }
    
    class WriterAgent {
        +writeChapter() Promise~WriteChapterOutput~
    }
    
    class ContinuityAuditor {
        +auditChapter() Promise~AuditResult~
    }
    
    class ReviserAgent {
        +reviseChapter() Promise~ReviseOutput~
    }
    
    class RadarAgent {
        +scan() Promise~RadarResult~
    }
    
    BaseAgent <|-- ArchitectAgent
    BaseAgent <|-- WriterAgent
    BaseAgent <|-- ContinuityAuditor
    BaseAgent <|-- ReviserAgent
    BaseAgent <|-- RadarAgent
```

**Sources:** [packages/core/src/agents/base.ts:15-100]()

### BaseAgent Implementation

The `BaseAgent` class provides three key abstractions:

| Member | Type | Purpose |
|--------|------|---------|
| `ctx` | `AgentContext` | Dependency injection container holding LLM client, model, and logging [6-13]() |
| `chat()` | Protected method | Wrapper around `chatCompletion()` for standard LLM calls [26-34]() |
| `chatWithSearch()` | Protected method | Advanced chat that injects web search results into the prompt [41-97]() |
| `name` | Abstract getter | Forces subclasses to declare their identity for logging [99]() |

The `chatWithSearch` method provides a provider-agnostic search capability. If the provider is `openai`, it uses native `webSearch` flags [46-52](). For other providers, it uses `searchWeb` (Tavily) and `fetchUrl` to manually augment the prompt with search results [54-92]().

**Sources:** [packages/core/src/agents/base.ts:41-97](), [packages/core/src/utils/web-search.ts:25-63]()

---

## Agent Context

The `AgentContext` interface is the dependency injection container that provides agents with everything they need to operate.

### Context Structure

```mermaid
graph LR
    subgraph "AgentContext Interface"
        Client["client: LLMClient"]
        Model["model: string"]
        Root["projectRoot: string"]
        BookId["bookId?: string"]
        Logger["logger?: Logger"]
    end
    
    subgraph "Implementation Entities"
        LLM["packages/core/src/llm/provider.ts"]
        Log["packages/core/src/utils/logger.ts"]
    end
    
    Client -.-> LLM
    Logger -.-> Log
```

**Sources:** [packages/core/src/agents/base.ts:6-13]()

### Context Fields

| Field | Type | Purpose | Optional |
|-------|------|---------|----------|
| `client` | `LLMClient` | Configured LLM provider client [7]() | No |
| `model` | `string` | Model identifier (e.g. `gpt-4o`) [8]() | No |
| `projectRoot` | `string` | Absolute path to project root [9]() | No |
| `bookId` | `string` | Current book identifier [10]() | Yes |
| `logger` | `Logger` | Structured logging interface [11]() | Yes |

---

## Agent Session & Tool-Use System

InkOS features a "Natural Language Agent Mode" managed by `AgentSessionConfig` and `runAgentSession` in `packages/core/src/agent/agent-session.ts` [65-109](). This system uses `pi-agent-core` to manage multi-turn conversations with tool-use capabilities.

### Tool-Use Orchestration

The system prompt for this mode is built dynamically via `buildAgentSystemPrompt` [packages/core/src/agent/agent-system-prompt.ts:5-105](). It varies based on whether the session is in "chat" mode, "book-create" mode, or bound to an active book [packages/core/src/__tests__/agent-system-prompt.test.ts:7-46]().

```mermaid
sequenceDiagram
    participant User as "User (Natural Language)"
    participant Session as "AgentSession (agent-session.ts)"
    participant LLM as "LLM (pi-ai / pi-agent-core)"
    participant Tools as "AgentTools (agent-tools.ts)"
    participant Pipeline as "PipelineRunner / StateManager"

    User->>Session: "Create a new book about harbor wars"
    Session->>LLM: "System Prompt + ProposeAction Tool"
    LLM-->>Session: ToolCall: propose_action(create_book, ...)
    Session->>User: Confirmation Card (UI)
    User->>Session: [Confirm]
    Session->>LLM: "confirmed intent: create_book"
    LLM-->>Session: ToolCall: sub_agent(architect, ...)
    Session->>Tools: execute sub_agent tool
    Tools->>Pipeline: pipeline.initBook(...)
    Pipeline-->>Tools: Success
    Tools-->>Session: Result
    Session->>User: "Book created!"
```

**Sources:** [packages/core/src/agent/agent-session.ts:19-56](), [packages/core/src/agent/agent-system-prompt.ts:34-63](), [packages/core/src/agent/agent-tools.ts:110-151]()

### Key Agent Tools

The `agent-tools.ts` file defines the bridge between natural language and core logic [packages/core/src/agent/agent-tools.ts:28-151]():

| Tool Name | Implementation | Purpose |
|-----------|----------------|---------|
| `propose_action` | `createProposeActionTool` | Requests user confirmation for production tasks (create book, generate cover) [110-151]() |
| `sub_agent` | `createSubAgentTool` | Delegates complex tasks to specialized pipeline agents (architect, writer, auditor) [packages/core/src/agent/agent-session.ts:23]() |
| `write_truth_file`| `createWriteTruthFileTool` | Updates story bible or character cards [packages/core/src/agent/agent-session.ts:27]() |
| `patch_chapter` | `createPatchChapterTextTool`| Performs targeted text replacement in chapter files [packages/core/src/agent/agent-session.ts:20]() |
| `read` | `createReadTool` | Allows the agent to read project files [packages/core/src/agent/agent-session.ts:24]() |
| `research_web` | `createResearchWebTool` | Performs web research via Tavily [packages/core/src/agent/agent-session.ts:38]() |

---

## Context Transformation

To maintain continuity without overwhelming the LLM's context window, the system uses `createBookContextTransform` in `packages/core/src/agent/context-transform.ts` [30-81]().

### Context Compression Patterns
1.  **Full Inline**: Files smaller than 6,000 characters are injected in full [20]().
2.  **Markdown Indexing**: For larger files, the system generates a Markdown heading index to give the LLM a map of the file without full content [93-102]().
3.  **Priority Ordering**: Critical files like `story_frame.md`, `book_rules.md`, and `current_state.md` are read first [9-18]().

**Sources:** [packages/core/src/agent/context-transform.ts:9-102]()

---

## State Settlement Flow

When an agent completes a task, the result must be "settled" into the persistent Truth Files using deterministic tools that guard against path traversal and invalid book IDs [packages/core/src/agent/agent-tools.ts:42-60]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        LLM_Resp["LLM Assistant Message"]
    end

    subgraph "Code Entity Space"
        Tools["AgentTools (deterministic)"]
        State["StateManager"]
        TruthFiles["Truth Files (Markdown)"]
        Chapters["Chapter Index (JSON)"]
    end

    LLM_Resp -->|"Tool Call"| Tools
    Tools -->|"write_truth_file"| State
    Tools -->|"patch_chapter"| State
    State --> TruthFiles
    State --> Chapters
```

**Sources:** [packages/core/src/agent/agent-tools.ts:62-65](), [packages/core/src/__tests__/agent-tools.test.ts:71-121]()

---

# Page: Architect Agent

# Architect Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/core/src/__tests__/architect-phase5-consolidated.test.ts
- packages/core/src/__tests__/architect-phase5.test.ts
- packages/core/src/__tests__/architect-phase7.test.ts
- packages/core/src/__tests__/architect.test.ts
- packages/core/src/__tests__/chapter-truth-validation.test.ts
- packages/core/src/__tests__/foundation-reviewer.test.ts
- packages/core/src/__tests__/outline-paths.test.ts
- packages/core/src/__tests__/phase5-cleanup.test.ts
- packages/core/src/__tests__/phase5-hotfix.test.ts
- packages/core/src/__tests__/pipeline-runner.test.ts
- packages/core/src/__tests__/post-write-validator.test.ts
- packages/core/src/__tests__/revise-foundation.test.ts
- packages/core/src/__tests__/state-projections.test.ts
- packages/core/src/__tests__/state-validator-agent.test.ts
- packages/core/src/__tests__/writer.test.ts
- packages/core/src/agents/architect.ts
- packages/core/src/agents/continuity.ts
- packages/core/src/agents/foundation-reviewer.ts
- packages/core/src/agents/observer-prompts.ts
- packages/core/src/agents/post-write-validator.ts
- packages/core/src/agents/reviser.ts
- packages/core/src/agents/rules-reader.ts
- packages/core/src/agents/settler-parser.ts
- packages/core/src/agents/settler-prompts.ts
- packages/core/src/agents/state-validator.ts
- packages/core/src/agents/writer.ts
- packages/core/src/models/book-rules.ts
- packages/core/src/models/genre-profile.ts
- packages/core/src/models/runtime-state.ts
- packages/core/src/pipeline/chapter-truth-validation.ts
- packages/core/src/pipeline/runner.ts
- packages/core/src/state/memory-db.ts
- packages/core/src/state/state-projections.ts
- packages/core/src/utils/narrative-control.ts
- packages/core/src/utils/story-markdown.ts

</details>



## Purpose and Scope

The Architect Agent is responsible for generating the complete initial foundation for a new book project. This includes world-building documents, narrative structure planning, book-specific rules, and initialization of all truth files that track narrative state. It serves as the primary engine for both original works and derivative projects (fan fiction/spinoffs), governed by the **Foundation Reviewer** gatekeeper to ensure quality before writing begins.

In Phase 5, the Architect's output has been consolidated from 7 sections into 5 primary prose blocks to increase LLM focus and reduce redundancy [packages/core/src/agents/architect.ts:17-18]().

For information about the other agents in the pipeline, see Writer Agent, Continuity Auditor, and Reviser Agent. For general agent architecture patterns, see Agent Architecture.

## Role in the Multi-Agent Pipeline

**Pipeline Position Diagram**

```mermaid
graph LR
    Radar["RadarAgent<br/>(Optional)"]
    Architect["ArchitectAgent<br/><b>Foundation Generation</b>"]
    Reviewer["FoundationReviewerAgent<br/><b>Gatekeeper (Score >= 80)</b>"]
    Writer["WriterAgent<br/>Chapter Drafting"]
    
    Radar --> Architect
    Architect --> Reviewer
    Reviewer -- "Fail (< 80)" --> Architect
    Reviewer -- "Pass (>= 80)" --> Writer
    
    style Architect stroke-width:2px
    style Reviewer stroke-width:4px
```

The Architect Agent executes during initialization. It establishes the narrative foundation that all subsequent agents reference. The `FoundationReviewerAgent` acts as a quality gate, requiring a score of 80/100 to proceed [packages/core/src/agents/foundation-reviewer.ts:15-15]().

**Sources:** [packages/core/src/agents/architect.ts:106-124](), [packages/core/src/agents/foundation-reviewer.ts:15-30](), [packages/core/src/pipeline/runner.ts:8-9]()

## Core Responsibilities & Artifacts

The Architect produces a set of Markdown files that define the "Truth" of the book. In Phase 5, several legacy files are now "compat shims" (pointers) to the new consolidated prose files [packages/core/src/agents/architect.ts:42-53]().

| Responsibility | Output Artifact | Implementation Detail |
|----------------|-----------------|-----------------------|
| **Story Frame** | `outline/story_frame.md` | 4 prose sections: Theme, Conflict, World Ground, End-game [packages/core/src/agents/architect.ts:22-22](). |
| **Volume Map** | `outline/volume_map.md` | 5 prose sections + "Rhythm Principles" (6 principles) [packages/core/src/agents/architect.ts:23-23](). |
| **Character Roles**| `roles/` folder | One file per character; Major roles include full arcs [packages/core/src/agents/architect.ts:24-24](). |
| **Book Rules** | `book_rules.md` | Markdown rules card with protagonist locks and prohibitions [packages/core/src/agents/architect.ts:25-25](). |
| **Initial Hooks** | `pending_hooks.md` | 13-column table including `startChapter=0` seeds [packages/core/src/agents/architect.ts:26-26](). |
| **Initial State** | `current_state.md` | Seed placeholder for the runtime consolidator [packages/core/src/agents/architect.ts:50-50](). |

**Sources:** [packages/core/src/agents/architect.ts:19-41](), [packages/core/src/__tests__/architect-phase5.test.ts:211-245](), [packages/core/src/utils/outline-paths.ts:36-41]()

## Implementation Structure

**Class Hierarchy & Code Entities**

```mermaid
graph TB
    subgraph "Base Classes"
        BaseAgent["BaseAgent<br/>packages/core/src/agents/base.ts"]
    end

    subgraph "Architect Entities"
        ArchitectAgent["ArchitectAgent<br/>packages/core/src/agents/architect.ts"]
        ArchitectOutput["interface ArchitectOutput<br/>packages/core/src/agents/architect.ts"]
        readGenreProfile["function readGenreProfile<br/>packages/core/src/agents/rules-reader.ts"]
        parseSectionsWithRepair["method parseSectionsWithRepair<br/>packages/core/src/agents/architect.ts"]
    end

    subgraph "Gatekeeper"
        FoundationReviewer["FoundationReviewerAgent<br/>packages/core/src/agents/foundation-reviewer.ts"]
        FoundationReviewResult["interface FoundationReviewResult<br/>packages/core/src/agents/foundation-reviewer.ts"]
    end
    
    BaseAgent --> ArchitectAgent
    BaseAgent --> FoundationReviewer
    ArchitectAgent -.-> ArchitectOutput
    ArchitectAgent -.-> parseSectionsWithRepair
    FoundationReviewer -.-> FoundationReviewResult
```

### ArchitectAgent Class
The `ArchitectAgent` handles foundation generation through `generateFoundation` [packages/core/src/agents/architect.ts:111-124](). It uses a two-phase prompt strategy:
1.  **Genre Context**: Reads profiles from `packages/core/genres/` via `readGenreProfile` [packages/core/src/agents/rules-reader.ts:24-42]().
2.  **Section Parsing**: Uses `parseSectionsWithRepair` to extract the 5 mandatory sections from the LLM response [packages/core/src/agents/architect.ts:159-160]().

For Fanfic/Spinoff projects, the agent utilizes `generateFoundationFromImport`, which accepts an `externalContext` (original source material) and instructs the LLM to derive a new narrative space while preserving source DNA [packages/core/src/__tests__/architect.test.ts:72-75]().

**Sources:** [packages/core/src/agents/architect.ts:106-160](), [packages/core/src/agents/rules-reader.ts:24-42](), [packages/core/src/__tests__/architect.test.ts:17-81]()

## Foundation Reviewer (The Gatekeeper)

The `FoundationReviewerAgent` evaluates the Architect's output across 5 dimensions. A project only proceeds if the `totalScore` is $\ge 80$ [packages/core/src/agents/foundation-reviewer.ts:15-16]().

### Review Dimensions

| Dimension (Original) | Dimension (Fanfic/Series) |
|----------------------|---------------------------|
| Core Conflict | Source DNA Preservation |
| Opening Momentum | New Narrative Space |
| World Coherence | Core Conflict |
| Character Differentiation | Opening Momentum |
| Pacing Feasibility | Pacing Feasibility |

For derivative works (fanfic), the dimensions shift to focus on "Source DNA Preservation" and ensuring the "New Narrative Space" is original rather than a retelling [packages/core/src/agents/foundation-reviewer.ts:84-91]().

**Sources:** [packages/core/src/agents/foundation-reviewer.ts:56-99](), [packages/core/src/pipeline/runner.ts:9]()

## Technical Implementation Details

### Phase 5 Consolidation Rules
To prevent LLM "tail-section dropping," the Architect follows strict budget and duplication rules [packages/core/src/agents/architect.ts:28-40]():
- **No Duplication**: Protagonist arcs live only in `roles/`, not `story_frame` [packages/core/src/agents/architect.ts:29-29]().
- **Integrated Rhythm**: Rhythm principles are the final paragraph of `volume_map`, not a separate section [packages/core/src/agents/architect.ts:31-31]().
- **Budgeting**: `story_frame` ≤ 3000 chars; `volume_map` ≤ 5000 chars; `roles` total ≤ 8000 chars [packages/core/src/agents/architect.ts:39-40]().

### Book Rules Parsing
`book_rules.md` is now parsed as ordinary Markdown rather than strict YAML frontmatter to improve LLM reliability [packages/core/src/models/book-rules.ts:95-100](). The `readBookRules` utility function (invoked by the Writer and Reviser) extracts structured data like `personalityLock` and `prohibitions` from the Markdown headers [packages/core/src/agents/rules-reader.ts:153-154]().

### State Initialization & Seeding
The Architect does not produce a structured `current_state.md` during construction. Instead, it produces a "seed" placeholder [packages/core/src/agents/architect.ts:35-36](). The runtime `WriterAgent` derives the initial state using `readCurrentStateWithFallback`, which pulls from `roles/*.Current_State` and `pending_hooks` startChapter=0 rows if the primary file is just a seed [packages/core/src/agents/writer.ts:167-168]().

**Sources:** [packages/core/src/agents/architect.ts:17-41](), [packages/core/src/agents/writer.ts:156-168](), [packages/core/src/__tests__/architect-phase5.test.ts:172-198]()

## State Validation Authority
During the writing phase, the foundation serves as the "Authority Context." The `StateValidatorAgent` uses the `storyFrame` and `bookRules` to ensure that chapter-level state changes (in the `Settler` phase) do not contradict the established world laws or character motivations [packages/core/src/agents/state-validator.ts:13-17, 54-64]().

**Sources:** [packages/core/src/agents/state-validator.ts:54-85](), [packages/core/src/pipeline/chapter-truth-validation.ts:50-60]()

---

# Page: Planner and Composer Agents

# Planner and Composer Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/core/src/__tests__/book-foundation-complete.test.ts
- packages/core/src/__tests__/chapter-memo-parser.test.ts
- packages/core/src/__tests__/composer.test.ts
- packages/core/src/__tests__/governed-working-set.test.ts
- packages/core/src/__tests__/long-span-fatigue.test.ts
- packages/core/src/__tests__/models.test.ts
- packages/core/src/__tests__/persisted-governed-plan.test.ts
- packages/core/src/__tests__/planner-context.test.ts
- packages/core/src/__tests__/planner-prompts.test.ts
- packages/core/src/__tests__/planner.test.ts
- packages/core/src/__tests__/planning-materials.test.ts
- packages/core/src/__tests__/skill-context-planner.test.ts
- packages/core/src/agents/composer.ts
- packages/core/src/agents/planner-context.ts
- packages/core/src/agents/planner-prompts.ts
- packages/core/src/agents/planner.ts
- packages/core/src/models/input-governance.ts
- packages/core/src/pipeline/persisted-governed-plan.ts
- packages/core/src/skills/context-planner.ts
- packages/core/src/utils/cadence-policy.ts
- packages/core/src/utils/chapter-cadence.ts
- packages/core/src/utils/chapter-memo-parser.ts
- packages/core/src/utils/context-assembly.ts
- packages/core/src/utils/governed-working-set.ts
- packages/core/src/utils/long-span-fatigue.ts
- packages/core/src/utils/outline-paths.ts
- packages/core/src/utils/planning-materials.ts

</details>



The **PlannerAgent** and **ComposerAgent** constitute the "Governed Input" phase of the InkOS pipeline. They transform static truth files and high-level outlines into a structured, chapter-specific execution plan. This phase ensures that the **WriterAgent** receives a prioritized context, maintains narrative pacing via the "Hook Agenda," and adheres to a strict hierarchy of rules.

## 1. PlannerAgent: Narrative Intent Generation

The `PlannerAgent` analyzes the current state of the book to define the specific "intent" for the next chapter. It produces a `ChapterIntent` object and a `ChapterMemo` (a 7-section markdown planning document) [packages/core/src/agents/planner.ts:58-70]().

### Key Responsibilities
*   **Goal Derivation**: Resolves the primary objective by checking `externalContext`, `currentFocus`, `authorIntent`, and the `volumeOutline` [packages/core/src/agents/planner.ts:86-92]().
*   **Memo Generation**: Invokes the LLM to produce a 7-section `ChapterMemo` covering reader expectations, "hook" accounting, and "Do Not" constraints [packages/core/src/agents/planner.ts:175-179]().
*   **Golden Opening Guidance**: For chapters 1-3, the planner injects specific craft guidance (e.g., "lock the short-term goal") into the prompt [packages/core/src/agents/planner-prompts.ts:98-153]().
*   **Strict Parsing & Retry**: Validates the LLM output using `parseMemo`. If sections are missing or empty (failing the `minContentChars` threshold), it retries up to 3 times, feeding error feedback back to the LLM [packages/core/src/agents/planner.ts:55-69](), [packages/core/src/utils/chapter-memo-parser.ts:14-41]().

### Chapter Intent and Memo Schema
The output is governed by `ChapterIntentSchema` and `ChapterMemoSchema` [packages/core/src/models/input-governance.ts:3-23]().

| Field | Description |
| :--- | :--- |
| `goal` | The specific task (≤ 50 chars) derived from the LLM memo [packages/core/src/agents/planner.ts:150-153](). |
| `mustKeep` | Facts from `current_state.md` and `story_bible.md` that must be preserved [packages/core/src/agents/planner.ts:100-100](). |
| `mustAvoid` | Prohibitions from `book_rules.md` and `current_focus.md` [packages/core/src/agents/planner.ts:101-101](). |
| `threadRefs` | Specific Hook/Subplot IDs (e.g., `H03`, `S004`) targeted for action [packages/core/src/models/input-governance.ts:8-8](). |
| `hook_account` | The "Hook Ledger" (open/advance/resolve/defer) for the chapter [packages/core/src/agents/planner-prompts.ts:73-88](). |

**Sources:** [packages/core/src/agents/planner.ts:71-173](), [packages/core/src/utils/chapter-memo-parser.ts:32-41](), [packages/core/src/agents/planner-prompts.ts:9-105]()

---

## 2. ComposerAgent: Context and Rule Compilation

The `ComposerAgent` takes the `PlanChapterOutput` and assembles a `ContextPackage`. It filters truth files to stay within the LLM's context window and generates a `RuleStack` to define authority [packages/core/src/agents/composer.ts:83-145]().

### Context Selection and Budgeting
*   **Protected vs. Compressible**: Sources like `chapter_memo`, `current_focus.md`, and `author_intent.md` are marked as **Protected** and cannot be compressed [packages/core/src/utils/context-assembly.ts:126-142]().
*   **Context Budgeting**: If the total token count exceeds the model's limit, the composer uses a `CompressibleContextCompiler` to summarize non-protected sources (like old chapter summaries) [packages/core/src/agents/composer.ts:148-190]().
*   **Authoritative Retrieval**: Prefers structured rules through the authoritative loader which checks `outline/story_frame.md` before falling back to legacy files [packages/core/src/agents/planner.ts:93-99]().

### The RuleStack (L1-L4)
The `RuleStack` defines the hierarchy of authority for the Writer [packages/core/src/utils/context-assembly.ts:37-84]().

| Layer | Name | Precedence | Scope | Description |
| :--- | :--- | :--- | :--- | :--- |
| **L1** | `hard_facts` | 100 | global | Immutable canon (`story_frame`, `current_state`, `book_rules`). |
| **L2** | `author_intent` | 80 | book | High-level style and direction. |
| **L3** | `planning` | 60 | arc | The Volume Map and Outline. |
| **L4** | `current_task` | 70 | local | Chapter-specific goals and overrides. |

**Sources:** [packages/core/src/agents/composer.ts:77-131](), [packages/core/src/utils/context-assembly.ts:37-84](), [packages/core/src/utils/context-assembly.ts:120-136]()

---

## 3. Data Flow and Architecture

The pipeline moves from raw Markdown files into Zod-validated "Code Entities," which are then persisted as runtime artifacts for the Writer.

### Planning and Composition Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space (Markdown)"
        A1["volume_outline.md"]
        A2["current_focus.md"]
        A3["pending_hooks.md"]
        A4["author_intent.md"]
    end

    subgraph "PlannerAgent (Code Entity Space)"
        B1["planChapter()"]
        B2["parseMemo()"]
        B3["ChapterIntent (Zod)"]
        B4["ChapterMemo (Zod)"]
        
        A1 & A2 & A3 & A4 --> B1
        B1 -- "LLM Output" --> B2
        B2 --> B4
        B1 --> B3
    end

    subgraph "ComposerAgent (Code Entity Space)"
        C1["collectSelectedContext()"]
        C2["buildGovernedRuleStack()"]
        C3["ContextPackage (Zod)"]
        
        B3 & B4 --> C1
        B3 --> C2
        C1 --> C3
    end

    subgraph "Runtime Artifacts (story/runtime/)"
        D1["chapter-XXXX.plan.md"]
        D2["chapter-XXXX.context.json"]
        D3["chapter-XXXX.intent.md"]
    end

    B3 & B4 --> D1
    C3 --> D2
    B3 --> D3
```
**Sources:** [packages/core/src/agents/planner.ts:71-173](), [packages/core/src/agents/composer.ts:83-145](), [packages/core/src/pipeline/persisted-governed-plan.ts:110-144]()

---

## 4. Hook Ledger Logic

The "Hook Ledger" (or Hook Account) is the primary mechanism for managing narrative debt. The `PlannerAgent` forces the LLM to take explicit actions on subplots [packages/core/src/agents/planner-prompts.ts:73-94]().

### Ledger Actions
1.  **open**: Introduce a new hook (limit ≤ 2 per chapter). Recommended: `open` count should be ≥ `resolve` count to maintain tension [packages/core/src/agents/planner-prompts.ts:76-77]().
2.  **advance**: Progress a hook status (e.g., `planted` → `pressured` → `near_payoff`). Mandatory if a hook has been stagnant for ≥ 5 chapters [packages/core/src/agents/planner-prompts.ts:79-82], [packages/core/src/agents/planner-prompts.ts:89-91]().
3.  **resolve**: Close a hook. If the chapter's "Current Task" resolves a hook, it must be declared here [packages/core/src/agents/planner-prompts.ts:83-84]().
4.  **defer**: Explicitly delay a hook, providing a reason and a target chapter for future action [packages/core/src/agents/planner-prompts.ts:86-88]().

**Sources:** [packages/core/src/agents/planner-prompts.ts:73-94](), [packages/core/src/utils/chapter-memo-parser.ts:39-39]()

---

## 5. Implementation Detail: Rule Overrides

The `ComposerAgent` generates `activeOverrides` based on the planner's intent. This allows local chapter goals to supersede higher-level planning without corrupting the global files [packages/core/src/utils/context-assembly.ts:37-62]().

### Rule Authority Hierarchy
```mermaid
graph TD
    subgraph "RuleStack Layers"
        L4["L4: Current Task (Highest)"]
        L3["L3: Planning"]
        L2["L2: Author Intent"]
        L1["L1: Hard Facts (Lowest)"]
    end

    subgraph "Override Logic"
        O1["mustAvoid Items"]
        O2["styleEmphasis"]
        
        O1 -- "ActiveOverride L4->L3" --> L3
        O2 -- "ActiveOverride L4->L3" --> L3
    end

    L4 -.-> L3
    L3 -.-> L2
    L2 -.-> L1
```

### Persistence and Recovery
Plans are stored in `story/runtime/chapter-NNNN.plan.md`. This file is authoritative; if it exists, the system can bypass the `PlannerAgent` and `ComposerAgent` during a rewrite or resume by using `loadPersistedPlan`, ensuring the "Governed Input" remains stable [packages/core/src/pipeline/persisted-governed-plan.ts:10-25](), [packages/core/src/pipeline/persisted-governed-plan.ts:48-51]().

**Sources:** [packages/core/src/utils/context-assembly.ts:37-84](), [packages/core/src/pipeline/persisted-governed-plan.ts:39-51]()

---

# Page: Writer Agent

# Writer Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/core/src/__tests__/hook-ledger-validator.test.ts
- packages/core/src/__tests__/logger.test.ts
- packages/core/src/__tests__/pipeline-runner.test.ts
- packages/core/src/__tests__/short-fiction-craft.test.ts
- packages/core/src/__tests__/writer-parser.test.ts
- packages/core/src/__tests__/writer-prompts.test.ts
- packages/core/src/__tests__/writer.test.ts
- packages/core/src/agents/architect.ts
- packages/core/src/agents/continuity.ts
- packages/core/src/agents/en-prompt-sections.ts
- packages/core/src/agents/reviser.ts
- packages/core/src/agents/writer-parser.ts
- packages/core/src/agents/writer-prompts.ts
- packages/core/src/agents/writer.ts
- packages/core/src/pipeline/runner.ts
- packages/core/src/utils/hook-ledger-validator.ts
- packages/core/src/utils/narrative-control.ts

</details>



The `WriterAgent` is the core creative engine of InkOS. It implements a sophisticated two-phase approach to chapter production: a **Creative Phase** (prose generation) followed by a **State Settlement Phase** (updating narrative truth files). This separation ensures that the agent first focuses on literary quality and then rigorously updates the story's persistent state to maintain long-term continuity.

---

## Architectural Overview

The Writer Agent operates within a multi-agent pipeline, typically receiving a `ChapterIntent` from the **Planner** and a `ContextPackage` from the **Composer**. It utilizes a layered prompt construction system to enforce genre-specific rules, style consistency, and "De-AI-ification" constraints.

### Code Entity Mapping

The following diagram bridges the conceptual writing process with the specific classes and functions in the `packages/core` package.

**Writer Agent Code Entity Space**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Intent["Chapter Intent<br/>(Goals & Hooks)"]
        Prose["Chapter Prose<br/>(The Story)"]
        StateUpdate["State Settlement<br/>(Truth Updates)"]
    end

    subgraph "Code Entity Space"
        WA["WriterAgent class<br/>[packages/core/src/agents/writer.ts]"]
        WCI["WriteChapterInput interface<br/>[packages/core/src/agents/writer.ts]"]
        WCO["WriteChapterOutput interface<br/>[packages/core/src/agents/writer.ts]"]
        BSP["buildWriterSystemPrompt()<br/>[packages/core/src/agents/writer-prompts.ts]"]
        PCO["parseCreativeOutput()<br/>[packages/core/src/agents/writer-parser.ts]"]
        SET["Settler Logic<br/>[packages/core/src/agents/settler-prompts.ts]"]
    end

    Intent --> WCI
    WCI --> WA
    WA --> BSP
    BSP --> Prose
    Prose --> PCO
    PCO --> SET
    SET --> WCO
    WCO --> StateUpdate
```
Sources: [packages/core/src/agents/writer.ts:73-86](), [packages/core/src/agents/writer.ts:135-138](), [packages/core/src/agents/writer-prompts.ts:19-33](), [packages/core/src/agents/writer-parser.ts:13-17]()

---

## Two-Phase Approach

InkOS employs a "Write-then-Settle" pattern to prevent "context drift" where the AI forgets to update the status of a character or a plot hook after writing a scene.

### 1. Creative Phase (Generation)
The agent generates the chapter title and prose. It is governed by a `RuleStack` (L1-L4 priority layers) and a `LengthSpec` to ensure the output meets word count targets [packages/core/src/agents/writer.ts:73-86]().
*   **Input**: `ChapterIntent`, `ContextPackage`, `RuleStack`.
*   **Prompt Blocks**: Uses `PRE_WRITE_CHECK` for self-reflection before writing and `CHAPTER_CONTENT` for the prose [packages/core/src/agents/writer-prompts.ts:38-44]().

### 2. Settlement Phase (Truth Update)
After prose generation, the agent analyzes the generated text to produce a `RuntimeStateDelta` [packages/core/src/agents/writer.ts:107-115]().
*   **Input**: The newly written prose + current Truth Files.
*   **Output**: `POST_SETTLEMENT` explanation and a JSON `RuntimeStateDelta` containing patches for `current_state.md`, `pending_hooks.md`, and the `character_matrix.md` [packages/core/src/agents/writer.ts:113-123]().

**Data Flow: From Input to State Delta**

```mermaid
sequenceDiagram
    participant C as Composer
    participant W as WriterAgent
    participant LLM as LLM Provider
    participant S as StateManager

    C->>W: contextPackage + ruleStack
    W->>W: buildWriterSystemPrompt()
    W->>LLM: chatCompletion (Creative Phase)
    LLM-->>W: === CHAPTER_CONTENT ===
    W->>W: buildSettlerSystemPrompt()
    W->>LLM: chatCompletion (Settlement Phase)
    LLM-->>W: === RUNTIME_STATE_DELTA === (JSON)
    W->>S: applyDelta(runtimeStateDelta)
```
Sources: [packages/core/src/agents/writer.ts:152-180](), [packages/core/src/agents/settler-prompts.ts:5-38](), [packages/core/src/pipeline/runner.ts:10-12]()

---

## Prompt Construction & Output Parsing

The `WriterAgent` uses structured tagging to separate different types of information in the LLM's response.

### Mandatory Prompt Blocks
The system prompt (built in `writer-prompts.ts`) instructs the LLM to use specific delimiters:

| Tag | Purpose |
| :--- | :--- |
| `PRE_WRITE_CHECK` | A checklist ensuring the LLM has read the context and rules before writing. |
| `CHAPTER_TITLE` | The name of the chapter. |
| `CHAPTER_CONTENT` | The actual narrative prose. |
| `POST_SETTLEMENT` | A natural language summary of what changed in the story state. |
| `RUNTIME_STATE_DELTA`| A raw JSON block used to programmatically update truth files. |

Sources: [packages/core/src/agents/writer-prompts.ts:38-44](), [packages/core/src/agents/settler-prompts.ts:93-148]()

### Output Parsing Logic
The `parseWriterOutput` and `parseCreativeOutput` functions in `writer-parser.ts` use regular expressions to extract these blocks [packages/core/src/agents/writer-parser.ts:13-17](). If a model fails to provide tags, a `fallbackExtractContent` routine attempts to salvage the prose by identifying common patterns [packages/core/src/agents/writer-parser.ts:52-91]().

Sources: [packages/core/src/agents/writer-parser.ts:13-45](), [packages/core/src/agents/writer-parser.ts:52-91]()

---

## Fanfic Mode Integration

When a book is configured with `fanficMode` (e.g., `canon`, `au`, `ooc`), the `WriterAgent` adjusts its behavior via the `FanficContext` [packages/core/src/agents/writer-prompts.ts:9-13]().

*   **Canon Consistency**: In `canon` mode, characters must stay close to their original personality core, evaluated against `fanfic_canon.md` [packages/core/src/agents/continuity.ts:153-157]().
*   **OOC/AU Handling**: In `ooc` mode, personality drift is recorded but does not necessarily fail the chapter [packages/core/src/agents/continuity.ts:147-151]().
*   **Character Voice Profiles**: The prompt builder extracts voice fingerprints to ensure dialogue matches source material [packages/core/src/agents/writer-prompts.ts:65-66]().

Sources: [packages/core/src/agents/writer.ts:176-177](), [packages/core/src/agents/writer-prompts.ts:9-13](), [packages/core/src/agents/writer-prompts.ts:64-66](), [packages/core/src/agents/continuity.ts:147-157]()

---

## Truth File Updates

The "Settler" phase of the Writer Agent is responsible for updating the seven canonical truth files. It specifically focuses on:

1.  **Particle Ledger**: Updating resource counts if the genre uses a numerical system [packages/core/src/agents/settler-prompts.ts:101-146]().
2.  **Pending Hooks**: Moving hooks from `open` to `progressing` or `resolved` [packages/core/src/agents/writer.ts:118-119]().
3.  **Character Matrix**: Updating the "Information Boundary" and relationship dynamics [packages/core/src/agents/writer.ts:123-125]().
4.  **Chapter Summaries**: Appending a new row to the `chapter_summaries.md` table [packages/core/src/agents/writer.ts:119-120]().

**Truth File Interaction Diagram**

```mermaid
graph LR
    subgraph "WriterAgent.writeChapter()"
        Logic["Settlement Logic<br/>(settler-prompts.ts)"]
    end

    subgraph "Truth Files (Markdown)"
        CS["current_state.md"]
        PL["particle_ledger.md"]
        PH["pending_hooks.md"]
        CM["character_matrix.md"]
    end

    Logic -- "Patch" --> CS
    Logic -- "Update" --> PL
    Logic -- "Resolve/Seed" --> PH
    Logic -- "Update Boundary" --> CM
```
Sources: [packages/core/src/agents/writer.ts:166-174](), [packages/core/src/agents/settler-prompts.ts:18-28](), [packages/core/src/agents/settler-prompts.ts:101-146]()

---

## Post-Write Validation

Immediately after generation, the `WriterAgent` triggers a `validatePostWrite` check [packages/core/src/agents/writer.ts:15](). This detects:
*   **Cross-Chapter Repetition**: Identifies repeated phrases or opening/closing patterns [packages/core/src/agents/post-write-validator.ts:12]().
*   **Paragraph Length Drift**: Checks if paragraphs have become too uniform [packages/core/src/agents/post-write-validator.ts:13]().
*   **Hook Ledger Validation**: Enforces the "揭 1 埋 1" (Resolve 1, Plant 1) rule to maintain narrative pull [packages/core/src/utils/hook-ledger-validator.ts:123-160]().

Sources: [packages/core/src/agents/writer.ts:11-17](), [packages/core/src/utils/hook-ledger-validator.ts:123-160](), [packages/core/src/agents/post-write-validator.ts:11-16]()

---

# Page: Continuity Auditor

# Continuity Auditor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/core/src/__tests__/agent-max-tokens-policy.test.ts
- packages/core/src/__tests__/chapter-analyzer.test.ts
- packages/core/src/__tests__/chapter-review-cycle.test.ts
- packages/core/src/__tests__/continuity.test.ts
- packages/core/src/__tests__/length-normalizer.test.ts
- packages/core/src/__tests__/pipeline-runner.test.ts
- packages/core/src/__tests__/polisher.test.ts
- packages/core/src/__tests__/reviser.test.ts
- packages/core/src/__tests__/writer.test.ts
- packages/core/src/agents/architect.ts
- packages/core/src/agents/chapter-analyzer.ts
- packages/core/src/agents/continuity.ts
- packages/core/src/agents/length-normalizer.ts
- packages/core/src/agents/polisher.ts
- packages/core/src/agents/reviser.ts
- packages/core/src/agents/writer.ts
- packages/core/src/pipeline/chapter-review-cycle.ts
- packages/core/src/pipeline/runner.ts
- packages/core/src/utils/narrative-control.ts

</details>



The Continuity Auditor is a specialized agent that validates chapter drafts against canonical truth files to detect narrative inconsistencies, logic errors, and quality issues. It performs comprehensive quality checks across an expanded **37-dimension audit system**, ensuring long-form narrative coherence and detecting "AI-tells" that would otherwise degrade the reading experience.

For information about how audit results trigger revision, see [Reviser Agent](#5.6). For the overall agent pipeline, see [Multi-Agent Pipeline](#3.3).

## Purpose and Scope

The Continuity Auditor (`ContinuityAuditor` class) serves as the quality gate in the writing pipeline. After the Writer Agent generates chapter content, the auditor cross-validates it against the system's persistent state. [packages/core/src/pipeline/runner.ts:15]()

Key capabilities include:
- **37-Dimension Analysis**: Expanded from 26 to include deep fanfic consistency, cross-book world rules, and reader expectation management. [packages/core/src/agents/continuity.ts:48-86]()
- **AI-Tell Detection**: Heuristic analysis of lexical fatigue, paragraph uniformity, and formulaic transitions. [packages/core/src/agents/continuity.ts:58-74]()
- **Long-Span Fatigue Detection**: Analysis of "Chapter Cadence" (mood, type, and title patterns) over a rolling window of recent chapters. [packages/core/src/pipeline/runner.ts:34-35]()
- **Merged Audit Approach**: In "Governed Mode," the auditor uses filtered evidence blocks instead of full truth files to fit within LLM context windows while maintaining precision. [packages/core/src/agents/continuity.ts:9-10]()

Sources: [packages/core/src/agents/continuity.ts:1-110](), [packages/core/src/pipeline/runner.ts:15-35](), [packages/core/src/agents/ai-tells.ts:1-21]()

## Audit Process Flow

The diagram below shows how the `ContinuityAuditor` integrates into the pipeline and the data entities it consumes. The auditor is invoked within the `runChapterReviewCycle` function. [packages/core/src/pipeline/chapter-review-cycle.ts:45-85]()

**Continuity Auditor Data Flow**

```mermaid
graph TB
    Writer["WriterAgent<br/>(packages/core/src/agents/writer.ts)"]
    Auditor["ContinuityAuditor.auditChapter()<br/>(packages/core/src/agents/continuity.ts)"]
    
    subgraph "Truth Files (Code Entity Space)"
        CS["current_state.md<br/>(packages/core/src/utils/outline-paths.ts)"]
        PL["particle_ledger.md"]
        PH["pending_hooks.md"]
        SB["subplot_board.md"]
        EA["emotional_arcs.md"]
        CM["character_matrix.md"]
        ChSum["chapter_summaries.md"]
    end
    
    subgraph "Logic Components"
        LSF["analyzeLongSpanFatigue()<br/>(packages/core/src/utils/long-span-fatigue.ts)"]
        GP["GenreProfile<br/>(packages/core/src/models/genre-profile.ts)"]
        BR["readBookRules()<br/>(packages/core/src/agents/rules-reader.ts)"]
        AIT["analyzeAITells()<br/>(packages/core/src/agents/ai-tells.ts)"]
    end
    
    subgraph "Output"
        AuditResult["AuditResult (Interface)"]
        Issues["AuditIssue[]<br/>(severity, category)"]
        PassFail["passed: boolean"]
    end
    
    Writer -->|"chapterContent"| Auditor
    CS & PL & PH & SB & EA & CM & ChSum --> Auditor
    Auditor --> LSF
    Auditor --> AIT
    GP & BR --> Auditor
    
    Auditor --> AuditResult
    AuditResult --> Issues
    AuditResult --> PassFail
    
    PassFail -->|"false (critical)"| Reviser["ReviserAgent.reviseChapter()<br/>(packages/core/src/agents/reviser.ts)"]
```

Sources: [packages/core/src/agents/continuity.ts:1-16](), [packages/core/src/pipeline/chapter-review-cycle.ts:153-162](), [packages/core/src/pipeline/runner.ts:21-23]()

## The 37-Dimension Audit System

The auditor checks chapters across 37 dimensions. The active set is determined by the `GenreProfile` and `FanficMode`. [packages/core/src/agents/continuity.ts:48-86]()

| ID | Name (EN) | Description |
|----|-----------|-------------|
| 1-9 | Core Consistency | OOC, Timeline, Lore, Power Scaling, Numerical, Hooks, Pacing, Style, Info Boundary. [packages/core/src/agents/continuity.ts:49-57]() |
| 10 | Lexical Fatigue | Checks fatigue words and AI-markers (仿佛/不禁/宛如/竟然/忽然/猛地). [packages/core/src/agents/continuity.ts:159-163]() |
| 11-18 | Narrative Quality | Incentive Chain, Era Accuracy, Side Character Competence, Payoffs, Dialogue Authenticity, Padding. [packages/core/src/agents/continuity.ts:59-66]() |
| 19-23 | Structure & AI-Tells | POV Consistency, Paragraph Uniformity, Cliche Density, Formulaic Twists, List-like Structures. [packages/core/src/agents/continuity.ts:67-71]() |
| 24-26 | Cadence & Fatigue | Subplot Stagnation, Arc Flatline, Pacing Monotony. [packages/core/src/agents/continuity.ts:72-74]() |
| 27-31 | Fanfic & Spinoff | Sensitive Content, Canon Event Conflict, Future Info Leak, Cross-Book Rules, Hook Isolation. [packages/core/src/agents/continuity.ts:75-79]() |
| 32-37 | Advanced Narrative | Reader Expectations, Outline Drift, Character Fidelity, World Rule Compliance, Relationship Dynamics, Canon Event Consistency. [packages/core/src/agents/continuity.ts:80-85]() |

Sources: [packages/core/src/agents/continuity.ts:48-86](), [packages/core/src/agents/fanfic-dimensions.ts:1-7]()

## AI-Tell and Fatigue Detection

The system uses both LLM-based analysis and deterministic heuristics to find "AI-tells."

### Lexical and Structural Heuristics
- **Dimension 10 (Vocabulary)**: Monitors "AI markers" such as "仿佛" (as if), "不禁" (couldn't help), "宛如" (just like). A warning is triggered if these appear more than once per 3,000 words. [packages/core/src/agents/continuity.ts:159-163]()
- **Dimension 20 (Uniformity)**: Detects if paragraph lengths are too consistent, a common sign of base LLM generation. [packages/core/src/agents/continuity.ts:68]()
- **Dimension 23 (List-like)**: Flags chapters that rely on "Firstly, Secondly..." structures. [packages/core/src/agents/continuity.ts:71]()

### Long-Span Fatigue Detection
The pipeline uses `analyzeLongSpanFatigue` to identify repetition patterns across chapter sequences, specifically targeting pacing, mood, and title monotony. [packages/core/src/pipeline/runner.ts:56-63]()

**Sequence Level Categories**
The system identifies specific categories as "Sequence Level," meaning they are detected by looking at the relationship between multiple chapters:
- Pacing Monotony / 节奏单调
- Mood Monotony / 情绪单调
- Title Collapse / 标题重复
- Opening/Ending Pattern Repetition / 开头结尾同构

Sources: [packages/core/src/pipeline/runner.ts:56-67](), [packages/core/src/agents/continuity.ts:159-163]()

## Merged Audit Approach (Governed Mode)

In large books, the full history of truth files exceeds the context window. The auditor uses a "Governed Mode" to select only relevant evidence via `buildGovernedMemoryEvidenceBlocks`. [packages/core/src/agents/continuity.ts:10]()

- **Hook Evidence**: Filtered using `filterHooks` based on relevance to the current chapter intent. [packages/core/src/agents/continuity.ts:9]()
- **Summary Evidence**: Uses `filterSummaries` to provide a compact view of the narrative history. [packages/core/src/agents/continuity.ts:9]()
- **Character Matrix**: Filtered by POV and current scene relevance via `filterCharacterMatrix`. [packages/core/src/agents/continuity.ts:9]()

Sources: [packages/core/src/agents/continuity.ts:9-15](), [packages/core/src/agents/writer.ts:23-31]()

## Implementation Details

### AuditResult Structure
The auditor returns a structured `AuditResult` which determines if the chapter requires a revision cycle. [packages/core/src/agents/continuity.ts:18-31]()

```typescript
export interface AuditResult {
  readonly passed: boolean; // False if any 'critical' issue exists
  readonly issues: ReadonlyArray<AuditIssue>;
  readonly summary: string;
  readonly parseFailed?: boolean; // True when LLM response is unparseable
  readonly overallScore?: number; // 0-100 quality score
  readonly tokenUsage?: {
    readonly promptTokens: number;
    readonly completionTokens: number;
    readonly totalTokens: number;
  };
}

export interface AuditIssue {
  readonly severity: "critical" | "warning" | "info";
  readonly category: string;
  readonly description: string;
  readonly suggestion: string;
  readonly repairScope?: "local" | "structural" | "unknown";
}
```

Sources: [packages/core/src/agents/continuity.ts:18-39]()

### JSON Parsing and Validation
The auditor uses a defensive parsing strategy. If the response is not valid JSON, it returns a critical audit issue with `parseFailed: true` to prevent the system from attempting automated repairs on garbage data. [packages/core/src/__tests__/continuity.test.ts:35-45]()

Sources: [packages/core/src/agents/continuity.ts:22-23](), [packages/core/src/__tests__/continuity.test.ts:18-45]()

## Language Localization
The auditor supports both Chinese (`zh`) and English (`en`). When `book.language` is set to `en`, the auditor:
1. Translates all 37 dimension labels (e.g., "OOC检查" becomes "OOC Check"). [packages/core/src/agents/continuity.ts:48-86]()
2. Switches the system prompt to require "ALL OUTPUT MUST BE IN ENGLISH". [packages/core/src/__tests__/continuity.test.ts:148]()
3. Adjusts the `dimensionNote` to provide English-specific instructions for fatigue and era checks. [packages/core/src/agents/continuity.ts:139-180]()

Sources: [packages/core/src/agents/continuity.ts:48-86](), [packages/core/src/agents/continuity.ts:131-185](), [packages/core/src/__tests__/continuity.test.ts:82-152]()

---

# Page: Reviser Agent

# Reviser Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/core/src/__tests__/agent-max-tokens-policy.test.ts
- packages/core/src/__tests__/chapter-analyzer.test.ts
- packages/core/src/__tests__/chapter-review-cycle.test.ts
- packages/core/src/__tests__/chapter-truth-validation.test.ts
- packages/core/src/__tests__/continuity.test.ts
- packages/core/src/__tests__/foundation-reviewer.test.ts
- packages/core/src/__tests__/length-normalizer.test.ts
- packages/core/src/__tests__/pipeline-runner.test.ts
- packages/core/src/__tests__/polisher.test.ts
- packages/core/src/__tests__/post-write-validator.test.ts
- packages/core/src/__tests__/reviser.test.ts
- packages/core/src/__tests__/state-validator-agent.test.ts
- packages/core/src/__tests__/writer.test.ts
- packages/core/src/agents/architect.ts
- packages/core/src/agents/chapter-analyzer.ts
- packages/core/src/agents/continuity.ts
- packages/core/src/agents/foundation-reviewer.ts
- packages/core/src/agents/length-normalizer.ts
- packages/core/src/agents/polisher.ts
- packages/core/src/agents/post-write-validator.ts
- packages/core/src/agents/reviser.ts
- packages/core/src/agents/state-validator.ts
- packages/core/src/agents/writer.ts
- packages/core/src/pipeline/chapter-review-cycle.ts
- packages/core/src/pipeline/chapter-truth-validation.ts
- packages/core/src/pipeline/runner.ts
- packages/core/src/utils/narrative-control.ts

</details>



The Reviser Agent is responsible for fixing issues detected by the `ContinuityAuditor` or the `PostWriteValidator`. It operates as the final correction step in the multi-agent pipeline, automatically resolving critical problems while preserving narrative coherence and style. The Reviser supports multiple revision strategies ranging from light polishing to "spot-fix" patch applications.

## Role in the Pipeline

The Reviser Agent occupies the final position in the writing quality loop. It activates when the Auditor or Validator returns issues. It enters a feedback loop, revising the chapter and sending it back for re-audit until all critical issues are resolved or the maximum retry limit is reached.

**Pipeline Position and Data Flow**

```mermaid
graph TD
    subgraph "Quality Loop (packages/core/src/pipeline/chapter-review-cycle.ts)"
        Writer["WriterAgent"]
        Auditor["ContinuityAuditor"]
        Validator["post-write-validator.ts"]
        Reviser["ReviserAgent"]
    end

    Writer -- "Prose + State" --> Validator
    Validator -- "PostWriteViolation[]" --> Auditor
    Auditor -- "AuditResult { issues }" --> Reviser
    Reviser -- "ReviseOutput" --> Auditor
    Auditor -- "Passed (Score > 85)" --> Final["Final Chapter"]

    Reviser -.->|"Reads/Updates"| TruthFiles["Truth Files:<br/>current_state.md<br/>particle_ledger.md<br/>pending_hooks.md<br/>character_matrix.md"]
```
Sources: [packages/core/src/pipeline/chapter-review-cycle.ts:108-170](), [packages/core/src/agents/reviser.ts:132-145]()

## Revision Modes

The Reviser supports six distinct revision strategies, defined by the `ReviseMode` type [packages/core/src/agents/reviser.ts:32](). The mode determines the modification scope and the LLM's instruction set via the `MODE_DESCRIPTIONS` constant [packages/core/src/agents/reviser.ts:91-109]().

| Mode | Scope | Typical Use Case |
|------|-------|------------------|
| `polish` | Surface-level expression, rhythm, paragraph breathing. No factual changes. | Style issues, minor pacing. |
| `rewrite` | Narrative order and scene presentation. Retains most original prose. | Logic issues, moderate rewrites. |
| `rework` | Structural reconstruction of scenes and conflicts. | Major structural problems. |
| `anti-detect` | De-AI-ification: sentence pattern variance, rhetorical diversity. | AIGC detection failures (AI-Tells). |
| `spot-fix` | Precise patches to specific sentences/paragraphs. Rest of content is locked. | Targeted fixes for logic violations. |
| `auto` | Automatically builds a tiered issue list to guide the model. | Default iterative loop behavior. |

Sources: [packages/core/src/agents/reviser.ts:32-34](), [packages/core/src/agents/reviser.ts:91-109]()

### The Spot-Fix Mechanism
The `spot-fix` mode is a precision strategy. Instead of regenerating the entire chapter, the agent generates specific `PATCH` blocks. These are applied using the `applySpotFixPatches` utility [packages/core/src/utils/spot-fix-patches.ts](). In this mode, the model is strictly forbidden from changing unrelated paragraphs [packages/core/src/agents/reviser.ts:108]().

## Post-Write Validator

Before LLM-based auditing, the `validatePostWrite` function [packages/core/src/agents/post-write-validator.ts:81]() performs deterministic, zero-cost checks. This catches violations that prompt-only rules often miss.

### Key Validation Rules
- **Prohibited Patterns:** Detects banned Chinese structures like "不是…而是…" [packages/core/src/agents/post-write-validator.ts:97]() and dashes "——" [packages/core/src/agents/post-write-validator.ts:107]().
- **AI-Tell Density:** Monitors "surprise markers" (e.g., 仿佛, 竟然) and flags them if they exceed a density of 1 per 3000 words [packages/core/src/agents/post-write-validator.ts:119-138]().
- **Lexical Fatigue:** Checks for high-frequency "fatigue words" defined in the `GenreProfile` or `BookRules` [packages/core/src/agents/post-write-validator.ts:141-156]().
- **Narrative Logic:** Flags "Meta-narration" (authorial intrusion) [packages/core/src/agents/post-write-validator.ts:159]() and report-style terminology like "核心动机" (core motivation) [packages/core/src/agents/post-write-validator.ts:174-186]().
- **Chapter References:** Flags explicit mentions of chapter numbers (e.g., "In Chapter 33...") which break immersion [packages/core/src/agents/post-write-validator.ts:189-203]().
- **POV Consistency:** For books with a set `narrativePerson`, the validator flags POV drifts (e.g., third-person inner state slips in a first-person chapter) [packages/core/src/agents/post-write-validator.ts:316-350]().

Sources: [packages/core/src/agents/post-write-validator.ts:81-233](), [packages/core/src/__tests__/post-write-validator.test.ts:124-203](), [packages/core/src/agents/post-write-validator.ts:316-350]()

## Implementation Details

### Revision Execution Flow

The `reviseChapter` method [packages/core/src/agents/reviser.ts:116]() orchestrates the process:

1.  **Context Assembly:** Loads the 7 truth files plus genre profiles and book rules [packages/core/src/agents/reviser.ts:132-154]().
2.  **Working Set Construction:** It filters hooks and character matrices into a "governed working set" to provide the model with only relevant context [packages/core/src/agents/reviser.ts:11-15]().
3.  **Tiered Issue Listing:** In `auto` mode, issues are categorized into `Critical`, `High`, and `Medium` tiers to prioritize the model's attention [packages/core/src/agents/reviser.ts:52-89]().
4.  **LLM Call:** Executes the revision with a specific system prompt based on the `ReviseMode` [packages/core/src/agents/reviser.ts:111-230]().

**Revision Logic Diagram**

```mermaid
graph TB
    subgraph "Input Space"
        Issues["AuditIssue[]"]
        Content["Original Prose"]
        Rules["BookRules & GenreProfile"]
    end

    subgraph "Code Entities (packages/core/src/agents/)"
        Reviser["ReviserAgent.reviseChapter()"]
        Validator["validatePostWrite()"]
        Normalizer["LengthNormalizerAgent"]
        Parser["parseSpotFixPatches()"]
    end

    Issues --> Reviser
    Content --> Validator
    Validator -->|PostWriteViolation| Reviser
    Rules --> Reviser
    
    Reviser -->|Prompt| LLM["LLM (0.3 Temp)"]
    LLM -->|Raw Output| Parser
    Parser -->|Revised Content| Normalizer
    Normalizer -->|Length-Adjusted Prose| Final["ReviseOutput"]
```
Sources: [packages/core/src/agents/reviser.ts:116-230](), [packages/core/src/pipeline/chapter-review-cycle.ts:126-152](), [packages/core/src/agents/length-normalizer.ts:30-80]()

### Length Normalization
A dedicated `LengthNormalizerAgent` [packages/core/src/agents/length-normalizer.ts:25]() runs within the revision cycle. If a draft is outside the "hard range" of the `LengthSpec`, it applies a single-pass compression or expansion to reach the target length without recursive rewriting [packages/core/src/agents/length-normalizer.ts:87-93](). The agent uses specific modes (`compress`, `expand`) to guide the LLM's modification strategy [packages/core/src/agents/length-normalizer.ts:82-94]().

## Iterative Quality Loop
The `runChapterReviewCycle` [packages/core/src/pipeline/chapter-review-cycle.ts:45]() manages the interaction between the Auditor and Reviser. 

- **Assessment:** It runs `ContinuityAuditor.auditChapter`, `analyzeAITells`, and `runPostWriteChecks` [packages/core/src/pipeline/chapter-review-cycle.ts:149-170]().
- **State Validation:** After settlement, the `StateValidatorAgent` [packages/core/src/agents/state-validator.ts:27]() compares old and new truth files to catch contradictions or missing state changes [packages/core/src/agents/state-validator.ts:54-85]().
- **Improvement Epsilon:** It tracks the `overallScore`. If a revision does not improve the score by at least 3 points (`NET_IMPROVEMENT_EPSILON`), the loop may terminate to avoid token waste [packages/core/src/pipeline/chapter-review-cycle.ts:35](), [packages/core/src/pipeline/chapter-review-cycle.ts:220]().
- **Best Version Selection:** It maintains snapshots of each iteration and returns the version with the highest score that satisfies length constraints [packages/core/src/pipeline/chapter-review-cycle.ts:245-265]().

Sources: [packages/core/src/pipeline/chapter-review-cycle.ts:33-265](), [packages/core/src/__tests__/chapter-review-cycle.test.ts:154-170](), [packages/core/src/agents/state-validator.ts:27-116]()

---

# Page: Radar Agent

# Radar Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/cli/src/commands/book.ts
- packages/cli/src/commands/daemon.ts
- packages/cli/src/commands/export.ts
- packages/cli/src/commands/radar.ts
- packages/cli/src/commands/review.ts
- packages/cli/src/commands/status.ts
- packages/cli/src/commands/write.ts
- packages/cli/src/utils.ts
- packages/core/src/__tests__/scheduler.test.ts
- packages/core/src/agents/base.ts
- packages/core/src/pipeline/scheduler.ts
- packages/core/src/utils/logger.ts
- packages/core/src/utils/web-search.ts

</details>



The Radar Agent is a specialized intelligence-gathering component designed to scan online novel platforms, collect real-time market data, and analyze trending genres. This intelligence informs the planning phase of novel production, helping authors (and the **Architect Agent**) align story concepts with current market demands.

**Scope**: This page documents the Radar Agent's implementation, the pluggable `RadarSource` architecture, web search integration via Tavily/OpenAI, and the data flow into the planning pipeline.

---

## Purpose and Pipeline Integration

The Radar Agent acts as the "scout" of the InkOS ecosystem. It operates primarily during the project initialization phase or as a standalone diagnostic tool to provide situational awareness of the web novel market.

**Key capabilities**:
- **Market Scanning**: Fetches real-time rankings and trends via `runRadar()` [packages/cli/src/commands/radar.ts:23]().
- **Trend Analysis**: Uses LLMs to identify "market gaps," "hot tags," and "risk factors" based on raw ranking data.
- **Web Search**: Integrates external search capabilities to supplement static knowledge with live web data [packages/core/src/agents/base.ts:41-52]().
- **Persistent Intelligence**: Saves results to `radar/scan-[timestamp].json` for historical tracking [packages/cli/src/commands/radar.ts:26-34]().

### Pipeline Data Flow

The following diagram illustrates how the `RadarAgent` bridges the gap between external web data and the internal `ArchitectAgent` foundation.

```mermaid
graph TD
    subgraph "External Web Space"
        Fanqie["Fanqie API"]
        Qidian["Qidian Web"]
        Tavily["Tavily Search API"]
    end

    subgraph "Code Entity Space (RadarAgent)"
        RA["RadarAgent"]
        RS["RadarSource Interface"]
        WS["web-search.ts"]
        RC["radarCommand"]
    end

    subgraph "Planning Phase"
        AA["ArchitectAgent"]
        PR["PipelineRunner"]
    end

    Fanqie --> RS
    Qidian --> RS
    RS -- "fetch()" --> RA
    Tavily -- "searchWeb()" --> WS
    WS -- "chatWithSearch()" --> RA
    RC -- "pipeline.runRadar()" --> RA
    RA -- "scan()" --> AA
    PR -- "initBook()" --> AA
```

**Sources**: [packages/core/src/agents/base.ts:41-97](), [packages/core/src/utils/web-search.ts:19-23](), [packages/cli/src/commands/book.ts:71-73](), [packages/cli/src/commands/radar.ts:11-34]()

---

## Architecture and Implementation

### Core Agent Logic
The `RadarAgent` (implied extension of `BaseAgent`) leverages the shared `AgentContext` to manage LLM interactions and logging.

| Property/Method | Role |
| :--- | :--- |
| `AgentContext` | Holds the `LLMClient`, `model` string, and `Logger` instance [packages/core/src/agents/base.ts:6-13](). |
| `chat()` | Standard LLM interaction method [packages/core/src/agents/base.ts:26-34](). |
| `chatWithSearch()` | Augmented interaction that performs RAG via web search [packages/core/src/agents/base.ts:41-97](). |

**Sources**: [packages/core/src/agents/base.ts:6-100]()

### Pluggable Radar Sources
The system is designed to handle diverse data sources through a unified pipeline configuration.

```mermaid
classDiagram
    class PipelineConfig {
        +LLMClient client
        +string model
        +RadarSource[] radarSources
        +string externalContext
    }
    class BaseAgent {
        +AgentContext ctx
        #chat()
        #chatWithSearch()
    }
    class RadarAgent {
        +scan()
    }
    BaseAgent <|-- RadarAgent
    PipelineConfig -- AgentContext : provides data to
```

- **Configuration**: Radar sources are passed into the `PipelineConfig` during the build phase [packages/cli/src/utils.ts:155]().
- **Context Injection**: The `externalContext` (which can include radar findings) is used by the `PipelineRunner` to initialize books [packages/cli/src/commands/book.ts:71-73]().

**Sources**: [packages/cli/src/utils.ts:108-160](), [packages/cli/src/commands/book.ts:67-73]()

---

## Web Search Integration

The `BaseAgent` provides a `chatWithSearch` utility that allows agents to access live internet data beyond their training cutoff.

### Search Logic Flow
1. **Provider Detection**: If using OpenAI, it leverages native `webSearch` parameters in the `chatCompletion` call [packages/core/src/agents/base.ts:46-52]().
2. **Manual Augmentation**: For other providers (e.g., Anthropic, DeepSeek), it uses `searchWeb()` via the **Tavily API** [packages/core/src/agents/base.ts:55-65]().
3. **Context Injection**: The top search results and the full content of the primary result are injected into the prompt context as a `## Web Search Results` block [packages/core/src/agents/base.ts:79-92]().

### Key Functions in `web-search.ts`
- `searchWeb(query, maxResults, options)`: Calls the Tavily POST endpoint. It looks for `TAVILY_API_KEY` in environment variables or provided options [packages/core/src/utils/web-search.ts:25-51]().
- `fetchUrl(url, maxChars)`: Fetches a specific page, strips HTML tags (script, style, etc.), and truncates content to avoid token overflow [packages/core/src/utils/web-search.ts:69-95]().

**Sources**: [packages/core/src/agents/base.ts:41-97](), [packages/core/src/utils/web-search.ts:1-96]()

---

## Autonomous Radar Operations

The Radar Agent can be scheduled for periodic execution via the `Scheduler` in **Daemon Mode**.

### Scheduling Configuration
The daemon reads cron patterns from the project configuration to trigger radar scans.

- **Radar Cron**: Defined in `config.daemon.schedule.radarCron` [packages/cli/src/commands/daemon.ts:32]().
- **Execution**: The `Scheduler` class manages the lifecycle of these background tasks using `triggerRadarScan` [packages/core/src/pipeline/scheduler.ts:118-131]().
- **Safety**: The scheduler prevents overlapping scans by tracking `radarScanInFlight` [packages/core/src/pipeline/scheduler.ts:119-122]().

### Logging and Feedback
During execution, the agent provides real-time feedback through the `Logger` system:
- **Search Status**: Logs the current query being searched [packages/core/src/agents/base.ts:63]().
- **Error Handling**: Captures search failures and falls back to standard chat to ensure pipeline continuity [packages/core/src/agents/base.ts:94-96]().

**Sources**: [packages/cli/src/commands/daemon.ts:10-63](), [packages/core/src/agents/base.ts:60-97](), [packages/core/src/pipeline/scheduler.ts:38-131]()

---

## Radar Output Schema

When running `inkos radar scan`, the agent generates a structured report containing:
- **Market Summary**: A high-level overview of current trends [packages/cli/src/commands/radar.ts:39]().
- **Recommendations**: Specific book concepts with confidence scores, reasoning, and benchmark titles [packages/cli/src/commands/radar.ts:42-48]().

```mermaid
classDiagram
    class RadarResult {
        +string marketSummary
        +Recommendation[] recommendations
        +string savedTo
    }
    class Recommendation {
        +number confidence
        +string platform
        +string genre
        +string concept
        +string reasoning
        +string[] benchmarkTitles
    }
    RadarResult *-- Recommendation
```

**Sources**: [packages/cli/src/commands/radar.ts:36-51]()

---

# Page: Configuration & Rules

# Configuration & Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/cli/src/__tests__/cli-integration.test.ts
- packages/cli/src/__tests__/doctor.test.ts
- packages/cli/src/commands/config.ts
- packages/cli/src/commands/doctor.ts
- packages/core/src/__tests__/config-loader.test.ts
- packages/core/src/__tests__/provider.test.ts
- packages/core/src/__tests__/service-resolver.test.ts
- packages/core/src/llm/provider.ts
- packages/core/src/llm/service-presets.ts
- packages/core/src/llm/service-resolver.ts
- packages/core/src/models/project.ts
- packages/core/src/utils/config-loader.ts

</details>



This page provides a high-level overview of the InkOS configuration and rule systems. InkOS uses a multi-layered approach to manage everything from LLM API credentials to fine-grained narrative constraints, ensuring that agents produce consistent, genre-appropriate, and high-quality content.

For detailed information about specific subsystems, see the following child pages:
- **[Configuration System](#6.1)** — Detailed mechanics of `inkos.json`, `.env` files, and the `loadProjectConfig` resolution lifecycle.
- **[Genre Profiles](#6.2)** — Documentation of the 15 built-in genres, audit dimensions, and customization of genre-specific logic.
- **[Universal Writing Rules](#6.3)** — The "Iron Laws" of de-AI-ification, character craft, and narrative technique applied to all books.
- **[Book Rules & Story Bible](#6.4)** — Managing `book_rules.md`, `story_bible.md`, and the `RuleStack` priority layers (L1-L4).

---

## Configuration Architecture

InkOS configuration is resolved through a cascading system that merges global defaults, project settings, and runtime environment variables. The system distinguishes between project metadata (stored in `inkos.json`) and sensitive credentials (stored in `.env` or `secrets.json`).

### Configuration Precedence and Resolution
The `loadProjectConfig` function in `@actalk/inkos-core` implements the resolution logic [packages/core/src/utils/config-loader.ts:12-29](). It follows a strict hierarchy of layers [packages/core/src/utils/config-loader.ts:20-27]():

1.  **Environment Variables (`INKOS_LLM_*`)**: Highest priority for runtime overrides [packages/core/src/__tests__/config-loader.test.ts:7-19]().
2.  **Project `.env`**: Overrides global settings for a specific project [packages/cli/src/__tests__/cli-integration.test.ts:108-111]().
3.  **Global `.env` (`~/.inkos/.env`)**: System-wide defaults for API keys and providers [packages/cli/src/commands/config.ts:91-125]().
4.  **`inkos.json`**: Project-level structure and non-sensitive defaults [packages/core/src/models/project.ts:127-176]().

### LLM Service and Secret Management
InkOS supports a "Service" abstraction where users can define multiple LLM endpoints. The system handles standard presets like `openai`, `anthropic`, `deepseek`, and `minimax` [packages/core/src/llm/service-presets.ts:19-51](). API keys are resolved via `getServiceApiKey`, which checks both `.inkos/secrets.json` and environment variables [packages/core/src/llm/service-resolver.ts:63-68]().

**Configuration Data Flow**

```mermaid
graph TD
    subgraph "Storage Layer"
        GlobalEnv["~/.inkos/.env"]
        ProjectEnv["<project>/.env"]
        InkosJSON["inkos.json"]
        Secrets["secrets.json"]
    end

    subgraph "Code Entity Space"
        Loader["loadProjectConfig()<br/>config-loader.ts"]
        Resolve["resolveEffectiveLLMConfig()<br/>effective-llm-config.ts"]
        EnvLayers["loadLLMEnvLayers()<br/>llm-env.ts"]
        Resolver["resolveServiceModel()<br/>service-resolver.ts"]
    end

    GlobalEnv --> EnvLayers
    ProjectEnv --> EnvLayers
    EnvLayers --> Resolve
    InkosJSON --> Resolve
    Secrets --> Resolver
    
    Resolve --> Loader
    Loader -->|returns| ProjectConfig["ProjectConfig Object"]
    Resolver -->|returns| ResolvedModel["ResolvedModel Interface"]
```
Sources: [packages/core/src/utils/config-loader.ts:12-29](), [packages/core/src/llm/service-resolver.ts:28-91](), [packages/core/src/__tests__/config-loader.test.ts:103-118]()

---

## The Rule System (RuleStack)

InkOS enforces narrative quality through a multi-layer **RuleStack**. This stack is compiled and injected into the pipeline to guide generation and auditing.

### The Four Layers
1.  **L1: Universal Rules**: Hardcoded narrative principles and de-AI-ification laws applied to all books regardless of genre.
2.  **L2: Genre Rules**: Rules defined in genre profiles including fatigue words and specific narrative iron laws.
3.  **L3: Book Rules**: Custom constraints in `book_rules.md` such as protagonist locks and custom prohibitions.
4.  **L4: Style Fingerprint**: Statistical targets derived from style analysis to mimic specific authorial voices.

### Rule Application in Code
The `LLMClient` handles technical constraints like `thinkingBudget` for models that support reasoning [packages/core/src/llm/provider.ts:194-201](). Specific writing rules are enforced by the `WriterAgent` and `AuditorAgent`. The system also supports `inputGovernanceMode` (v2) to manage how context and rules are fed into the agents [packages/core/src/models/project.ts:142-142]().

**Rule to Agent Association**

```mermaid
graph LR
    subgraph "Rule Space"
        UR["Universal Rules"]
        GP["GenreProfile"]
        BR["BookRules<br/>(book_rules.md)"]
        LLMC["LLMConfig<br/>(temperature, thinkingBudget)"]
    end

    subgraph "Agent Space"
        Planner["PlannerAgent"]
        Writer["WriterAgent"]
        Auditor["AuditorAgent"]
        Client["LLMClient<br/>provider.ts"]
    end

    GP --> Planner
    GP --> Auditor
    GP --> Writer
    
    BR --> Writer
    BR --> Auditor

    LLMC --> Client
    Client --> Writer
```
Sources: [packages/core/src/llm/provider.ts:146-203](), [packages/core/src/models/project.ts:21-38](), [packages/cli/src/commands/config.ts:25-35]()

---

## Diagnostic and Repair Tools

InkOS provides a `doctor` command to verify the integrity of the configuration and environment [packages/cli/src/commands/doctor.ts:94-96]().

### Key Health Checks
- **Node Runtime**: Ensures Node.js version is >= 20 and checks for SQLite memory support (Node 22+) [packages/cli/src/commands/doctor.ts:112-123]().
- **Configuration Integrity**: Validates `inkos.json`, `.env`, and global config existence [packages/cli/src/commands/doctor.ts:129-157]().
- **LLM Connectivity**: Probes API endpoints with various formats (`chat` vs `responses`) and streaming options to find a working combination [packages/cli/src/commands/doctor.ts:15-37]().
- **Model Discovery**: Attempts to list available models from the provider's `/models` endpoint to suggest candidates for the `inkos.json` configuration [packages/cli/src/commands/doctor.ts:75-92]().

Sources: [packages/cli/src/commands/doctor.ts:94-192](), [packages/cli/src/__tests__/doctor.test.ts:4-16]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/cli/src/__tests__/cli-integration.test.ts
- packages/cli/src/commands/config.ts
- packages/core/src/__tests__/config-loader.test.ts
- packages/core/src/__tests__/effective-llm-config.test.ts
- packages/core/src/__tests__/llm-env.test.ts
- packages/core/src/__tests__/probe.test.ts
- packages/core/src/llm/providers/probe.ts
- packages/core/src/utils/config-loader.ts
- packages/core/src/utils/effective-llm-config.ts
- packages/core/src/utils/llm-env.ts

</details>



## Purpose and Scope

The Configuration System manages all settings that control InkOS behavior across three hierarchical layers: global defaults, project-level settings, and environment variable overrides. This page documents configuration file formats, the resolution hierarchy, schema validation, and the `loadProjectConfig` resolution lifecycle.

For information about genre-specific rules and book-level customization, see [6.2 Genre Profiles]() and [6.4 Book Rules & Story Bible](). For LLM provider integration details, see [3.5 LLM Provider Integration]().

**Sources**: [packages/core/src/utils/config-loader.ts:12-29](), [packages/core/src/utils/effective-llm-config.ts:63-119]()

## Configuration Hierarchy and Precedence

InkOS resolves configuration through a multi-tier merge system. The system uses `dotenv` to load environment variables from global and project-specific paths before parsing the structured `inkos.json` file.

### Precedence Diagram

```mermaid
graph TB
    subgraph "Tier 1: Global"
        GlobalEnv["~/.inkos/.env<br/>(GLOBAL_ENV_PATH)"]
    end
    
    subgraph "Tier 2: Project"
        ProjectJson["inkos.json<br/>(ProjectConfig)"]
        ProjectEnv[".env<br/>(Local Overrides)"]
    end
    
    subgraph "Tier 3: Runtime"
        RuntimeEnv["process.env<br/>(Shell Variables)"]
    end
    
    Loader["loadProjectConfig()<br/>packages/core/src/utils/config-loader.ts"]
    
    GlobalEnv -->|"1. Base defaults"| Loader
    ProjectEnv -->|"2. Project overrides"| Loader
    ProjectJson -->|"3. Structured config"| Loader
    RuntimeEnv -->|"4. Highest priority"| Loader
    
    Final["Resolved ProjectConfig"]
    Loader --> Final
```

**Configuration Resolution Flow**

| Tier | Location | Scope | Precedence |
|------|----------|-------|------------|
| Global | `~/.inkos/.env` | All projects on system | Lowest |
| Project | `<project>/inkos.json` | Core structure & defaults | Middle |
| Project Env | `<project>/.env` | Local credentials/overrides | High |
| Environment | Process environment variables | Runtime execution | Highest |

**Sources**: [packages/core/src/utils/llm-env.ts:6-15](), [packages/core/src/utils/llm-env.ts:17-31](), [packages/core/src/utils/effective-llm-config.ts:63-69]()

## Configuration Files

### Global Configuration (`~/.inkos/.env`)

The global configuration file stores LLM credentials shared across all projects. It is defined by `GLOBAL_ENV_PATH` and typically managed via the `inkos config set-global` command.

**Sources**: [packages/core/src/utils/llm-env.ts:7-7](), [packages/core/src/utils/llm-env.ts:21-21](), [packages/cli/src/commands/config.ts:91-125]()

### Project Configuration (`inkos.json`)

The main project manifest created by `inkos init`. It defines the project name, version, language, and structured settings for LLM services and daemon schedules.

**Key Sections**:
- `llm`: Contains provider details, model selection, and the `services` array for multi-model management.
- `llm.configSource`: Determines if environment variables or Studio-managed secrets take precedence.
- `llm.defaultModel`: Fallback model used when a service entry does not specify one.
- `daemon`: Configuration for the background scheduler (cron patterns for radar and writing).

**Sources**: [packages/core/src/utils/effective-llm-config.ts:66-80](), [packages/core/src/__tests__/config-loader.test.ts:46-54](), [packages/cli/src/commands/config.ts:25-35]()

### Secrets Management (`secrets.json`)

To keep `inkos.json` portable and safe for version control, InkOS supports a `secrets.json` file located in the project's `.inkos/` directory. This file stores API keys mapped to service identifiers, preventing sensitive credentials from being committed to git.

**Sources**: [packages/core/src/llm/secrets.ts:1-20](), [packages/core/src/__tests__/config-loader.test.ts:104-108](), [packages/core/src/__tests__/effective-llm-config.test.ts:26-29]()

## LLM Configuration and `configSource`

The `llm.configSource` field determines the behavior of the configuration loader. It supports two primary modes: `env` and `studio`.

| Mode | Description |
|------|-------------|
| `env` | Standard behavior. Environment variables (`INKOS_LLM_*`) override values in `inkos.json`. This maps to `legacy-env` internal mode. |
| `studio` | Prioritizes values set via the InkOS Studio web interface or the `services` array. Environment variables are ignored by the Studio consumer to prevent local shell pollution from affecting the web workbench. |

**Sources**: [packages/core/src/utils/effective-llm-config.ts:139-148](), [packages/core/src/utils/effective-llm-config.ts:82-93](), [packages/core/src/__tests__/effective-llm-config.test.ts:124-160]()

### Service-Based Resolution

InkOS supports a "Service" abstraction where multiple LLM endpoints can be defined.

```mermaid
classDiagram
    class ProjectConfig {
        +String name
        +String language
        +LLMConfig llm
    }
    class LLMConfig {
        +String configSource
        +String service
        +String model
        +LLMServiceEntry[] services
    }
    class LLMServiceEntry {
        +String service
        +String name
        +String baseUrl
        +Number temperature
        +String apiFormat
    }
    ProjectConfig *-- LLMConfig
    LLMConfig *-- LLMServiceEntry
```

When `llm.services` is populated, the system resolves the effective configuration by matching `llm.service` against the entries in the `services` array via `selectServiceEntry`. If a match is found, it inherits the `baseUrl`, `temperature`, and `apiFormat` from that service entry.

**Sources**: [packages/core/src/utils/effective-llm-config.ts:45-53](), [packages/core/src/utils/effective-llm-config.ts:170-176]()

## Resolution Lifecycle (`loadProjectConfig`)

The `loadProjectConfig` function in `packages/core/src/utils/config-loader.ts` orchestrates the resolution by calling `loadLLMEnvLayers` and `resolveEffectiveLLMConfig`.

```mermaid
sequenceDiagram
    participant App as CLI/Studio
    participant Loader as loadProjectConfig
    participant Layers as loadLLMEnvLayers
    participant Resolver as resolveEffectiveLLMConfig
    participant Disk as File System

    App->>Loader: loadProjectConfig(root)
    Loader->>Layers: loadLLMEnvLayers(root)
    Layers->>Disk: Read GLOBAL_ENV_PATH
    Layers->>Disk: Read project .env
    Layers-->>Loader: Return LLMEnvLayers
    
    Loader->>Resolver: resolveEffectiveLLMConfig(layers)
    Resolver->>Disk: Read inkos.json
    
    alt configMode == "studio-project"
        Resolver->>Disk: Read .inkos/secrets.json via loadSecrets()
    else configMode == "legacy-env"
        Resolver->>Resolver: Apply INKOS_LLM_* from layers
    end

    Resolver-->>Loader: Return EffectiveLLMConfigResult
    Loader-->>App: Return ProjectConfig
```

**Implementation Details**:
1. **Layering**: `loadLLMEnvLayers` loads global, project, and process environment variables into a structured `LLMEnvLayers` object. [packages/core/src/utils/llm-env.ts:17-31]()
2. **Hydration**: Environment variables from files are injected into `process.env` to support legacy consumers and `apiKeyEnv` model overrides. [packages/core/src/utils/llm-env.ts:63-74](), [packages/core/src/__tests__/llm-env.test.ts:21-30]()
3. **Endpoint Validation**: The system checks if an API key is strictly required for the resolved endpoint using `isApiKeyOptionalForEndpoint`. Localhost endpoints (e.g., Ollama at `127.0.0.1:11434`) are allowed to skip API keys. [packages/core/src/utils/llm-endpoint-auth.ts:1-20](), [packages/core/src/__tests__/config-loader.test.ts:39-62]()
4. **Model Probing**: The system can dynamically discover available models from an upstream endpoint using `probeModelsFromUpstream`, which performs a GET request to the `/models` endpoint of the provider. [packages/core/src/llm/providers/probe.ts:14-35]()

**Sources**: [packages/core/src/utils/config-loader.ts:12-29](), [packages/core/src/utils/effective-llm-config.ts:63-119]()

## Environment Variable Reference

InkOS recognizes specific environment variables that override project settings. These are particularly useful for CI/CD or temporary overrides during CLI execution.

| Variable | Target Config Path | Implementation |
|----------|--------------------|----------------|
| `INKOS_LLM_SERVICE` | `llm.service` | [packages/core/src/__tests__/config-loader.test.ts:8-8]() |
| `INKOS_LLM_PROVIDER` | `llm.provider` | [packages/core/src/__tests__/config-loader.test.ts:9-9]() |
| `INKOS_LLM_BASE_URL` | `llm.baseUrl` | [packages/core/src/__tests__/config-loader.test.ts:10-10]() |
| `INKOS_LLM_MODEL` | `llm.model` | [packages/core/src/__tests__/config-loader.test.ts:11-11]() |
| `INKOS_LLM_API_KEY` | `llm.apiKey` | [packages/core/src/__tests__/config-loader.test.ts:12-12]() |
| `INKOS_LLM_TEMPERATURE`| `llm.temperature` | [packages/core/src/__tests__/config-loader.test.ts:13-13]() |
| `INKOS_LLM_EXTRA_*` | `llm.extra.*` | [packages/core/src/__tests__/config-loader.test.ts:17-17]() |
| `INKOS_DEFAULT_LANGUAGE`| `language` | [packages/core/src/__tests__/config-loader.test.ts:18-18]() |

**Sources**: [packages/core/src/__tests__/config-loader.test.ts:7-19](), [packages/core/src/utils/effective-llm-config.ts:191-198]()

---

# Page: Genre Profiles

# Genre Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/cli/src/commands/detect.ts
- packages/core/src/__tests__/ai-tells.test.ts
- packages/core/src/__tests__/architect-phase5-consolidated.test.ts
- packages/core/src/__tests__/architect-phase5.test.ts
- packages/core/src/__tests__/detection-insights.test.ts
- packages/core/src/__tests__/detector.test.ts
- packages/core/src/__tests__/outline-paths.test.ts
- packages/core/src/__tests__/phase5-cleanup.test.ts
- packages/core/src/__tests__/phase5-hotfix.test.ts
- packages/core/src/__tests__/revise-foundation.test.ts
- packages/core/src/__tests__/sensitive-words.test.ts
- packages/core/src/__tests__/style-analyzer.test.ts
- packages/core/src/__tests__/webhook.test.ts
- packages/core/src/agents/ai-tells.ts
- packages/core/src/agents/rules-reader.ts
- packages/core/src/agents/sensitive-words.ts
- packages/core/src/agents/style-analyzer.ts
- packages/core/src/models/book-rules.ts
- packages/core/src/models/genre-profile.ts

</details>



## Purpose and Scope

This document describes the genre profile system in InkOS, which provides genre-specific writing rules, audit dimensions, and narrative constraints. Genre profiles control which continuity checks are enforced, what writing patterns are prohibited, and how agents interpret narrative conventions. InkOS supports 15 built-in genres, including specialized web novel categories like Xuanhuan, Xianxia, and System Apocalypse.

For information about universal writing rules that apply across all genres, see [6.3 Universal Writing Rules](). For per-book customization that overrides genre defaults, see [6.4 Book Rules & Story Bible](). For the overall configuration hierarchy, see [6.1 Configuration System]().

---

## Genre Profile Architecture

Genre profiles form the second layer of the InkOS four-layer rule hierarchy. They sit between universal rules (Layer 1) and book-specific rules (Layer 3).

### Genre System Data Flow

The following diagram bridges the natural language genre selection to the code entities responsible for loading and applying those profiles.

**Genre Resolution and Injection**

```mermaid
graph TB
    subgraph "CLI & User Space"
        User["User Input (--genre)"]
        GenreCmd["genre.ts (Command)"]
    end
    
    subgraph "Core Logic (Code Space)"
        ReadProfile["readGenreProfile() in rules-reader.ts"]
        ParseProfile["parseGenreProfile() in genre-profile.ts"]
        ZodSchema["GenreProfileSchema"]
    end

    subgraph "Storage Space"
        BuiltinDir["/packages/core/genres/*.md"]
        ProjectDir["{projectRoot}/genres/*.md"]
    end

    subgraph "Agent Consumption"
        Writer["WriterAgent"]
        Auditor["ContinuityAuditor"]
        Architect["ArchitectAgent"]
    end
    
    User --> GenreCmd
    GenreCmd --> ReadProfile
    ReadProfile --> ProjectDir
    ReadProfile --> BuiltinDir
    ReadProfile --> ParseProfile
    ParseProfile --> ZodSchema
    ParseProfile --> Architect
    ParseProfile --> Writer
    ParseProfile --> Auditor
```

Sources: [packages/core/src/agents/rules-reader.ts:24-42](), [packages/core/src/models/genre-profile.ts:4-16]()

### Genre Loading Hierarchy

The `readGenreProfile` function in `rules-reader.ts` implements a specific lookup order to allow project-level customization:

1.  **Project-level**: `{projectRoot}/genres/{genreId}.md` [packages/core/src/agents/rules-reader.ts:28-28]()
2.  **Built-in**: `packages/core/genres/{genreId}.md` [packages/core/src/agents/rules-reader.ts:29-29]()
3.  **Fallback**: Built-in `other.md` [packages/core/src/agents/rules-reader.ts:30-30]()

---

## Built-in Genre Profiles

InkOS includes 15 built-in genre profiles. Each profile is a Markdown file containing YAML frontmatter and narrative guidance.

| Genre | ID | Key Characteristics |
| :--- | :--- | :--- |
| **Xuanhuan** | `xuanhuan` | Numerical systems, power scaling, face-slap pacing. |
| **Xianxia** | `xianxia` | Cultivation rhythm, Dao comprehension, heavenly rules. |
| **Urban** | `urban` | Era research enabled, business/social plots, realistic constraints. |
| **Horror** | `horror` | Atmosphere progression, fear level tracking, unknown threats. |
| **LitRPG** | `litrpg` | Game mechanics, status windows, explicit leveling. |
| **Isekai** | `isekai` | Otherworld knowledge, cultural clash, reincarnation tropes. |
| **Romantasy** | `romantasy` | Emotional arcs prioritized alongside magic systems. |
| **Progression** | `progression` | Focus on incremental power gain and training. |
| **System Apocalypse** | `system_apocalypse` | World transformation, survival, interface integration. |
| **Tower Climber** | `tower_climber` | Floor-based progression, environmental puzzles. |
| **Dungeon Core** | `dungeon_core` | Management perspective, base building, resource loops. |
| **Sci-Fi** | `scifi` | Technological consistency, futuristic world-building. |
| **Cozy** | `cozy` | Low stakes, interpersonal warmth, slice-of-life. |
| **Cultivation** | `cultivation` | Pure internal energy development, sect politics. |
| **Other** | `other` | Generic fallback with minimal constraints. |

---

## Genre Profile Schema

Profiles are parsed using `parseGenreProfile` which extracts metadata from YAML frontmatter and instructions from the Markdown body.

### Frontmatter Fields (GenreProfileSchema)

The schema is defined in `packages/core/src/models/genre-profile.ts` using Zod:

| Field | Type | Description |
| :--- | :--- | :--- |
| `name` | `string` | Display name (e.g., "仙侠"). [packages/core/src/models/genre-profile.ts:5-5]() |
| `id` | `string` | Unique identifier (e.g., `xianxia`). [packages/core/src/models/genre-profile.ts:6-6]() |
| `language` | `enum` | `zh` or `en` (defaults to `zh`). [packages/core/src/models/genre-profile.ts:7-7]() |
| `chapterTypes` | `string[]` | Valid intent labels (e.g., "战斗章", "悟道章"). [packages/core/src/models/genre-profile.ts:8-8]() |
| `fatigueWords` | `string[]` | Overused words to flag (e.g., "震惊", "倒吸凉气"). [packages/core/src/models/genre-profile.ts:9-9]() |
| `numericalSystem` | `boolean` | Enables numerical system tracking. [packages/core/src/models/genre-profile.ts:10-10]() |
| `powerScaling` | `boolean` | Enables power-level consistency audits. [packages/core/src/models/genre-profile.ts:11-11]() |
| `eraResearch` | `boolean` | Enables historical/era accuracy checks. [packages/core/src/models/genre-profile.ts:12-12]() |
| `auditDimensions` | `number[]` | List of enabled audit IDs (1-37). [packages/core/src/models/genre-profile.ts:15-15]() |

Sources: [packages/core/src/models/genre-profile.ts:4-16](), [packages/core/src/models/genre-profile.ts:25-36]()

---

## Fatigue and Sensitive Word Analysis

Genres provide the base list of fatigue words, which are integrated into the audit pipeline to detect overused tropes or AI-typical phrasing. This is complemented by structural AI-tell detection and sensitive word filtering.

### Structural Analysis (AI-Tells)
The `analyzeAITells` function in `ai-tells.ts` performs rule-based analysis on four specific dimensions:
- **Dimension 20**: Paragraph length uniformity (low variance). [packages/core/src/agents/ai-tells.ts:48-69]()
- **Dimension 21**: Hedge word density (e.g., "似乎", "perhaps"). [packages/core/src/agents/ai-tells.ts:71-93]()
- **Dimension 22**: Formulaic transition patterns (e.g., "与此同时", "meanwhile"). [packages/core/src/agents/ai-tells.ts:95-121]()
- **Dimension 23**: List-like structure (consecutive same-prefix sentences). [packages/core/src/agents/ai-tells.ts:123-158]()

### Sensitive Word Filtering
The `analyzeSensitiveWords` function in `sensitive-words.ts` scans for:
- **Political Terms**: Severity "block". [packages/core/src/agents/sensitive-words.ts:24-35]()
- **Sexual Terms**: Severity "warn". [packages/core/src/agents/sensitive-words.ts:38-44]()
- **Extreme Violence**: Severity "warn". [packages/core/src/agents/sensitive-words.ts:47-50]()

Sources: [packages/core/src/agents/ai-tells.ts:1-20](), [packages/core/src/agents/sensitive-words.ts:59-63]()

---

## Customization and Overrides

InkOS allows for deep customization through the `BookRules` system, which can override genre-level settings on a per-book basis.

### Rule Override Hierarchy

```mermaid
graph TD
    subgraph "Layer 1: Universal"
        UniRules["Universal Rules (Hardcoded)"]
    end
    subgraph "Layer 2: Genre"
        GenProfile["Genre Profile (.md)"]
    end
    subgraph "Layer 3: Book"
        BRules["book_rules.md (Markdown)"]
        SFrame["story_frame.md (Legacy Frontmatter)"]
    end

    UniRules --> GenProfile
    GenProfile --> BRules
    BRules -. "Fallback" .-> SFrame
    
    subgraph "Code Implementation"
        ReadRules["readBookRules() in rules-reader.ts"]
        ParseBR["parseBookRules() in book-rules.ts"]
        BRSchema["BookRulesSchema"]
    end
    
    BRules --> ReadRules
    ReadRules --> ParseBR
    ParseBR --> BRSchema
```

Sources: [packages/core/src/models/book-rules.ts:26-43](), [packages/core/src/agents/rules-reader.ts:97-131]()

### Book-Level Overrides
In `book_rules.md`, users can specify the following overrides:
- `fatigueWordsOverride`: Extends or replaces the genre's fatigue list. [packages/core/src/models/book-rules.ts:38-38]()
- `additionalAuditDimensions`: Enables specific audits not standard for the genre. [packages/core/src/models/book-rules.ts:39-39]()
- `genreLock`: Explicitly locks the primary genre and forbids style intrusions. [packages/core/src/models/book-rules.ts:29-29]()

The system uses `parseMarkdownBookRules` to extract these values from standard Markdown headers like `## 主角` or `## 禁止事项` if YAML frontmatter is absent. [packages/core/src/models/book-rules.ts:131-162]()

### Implementation Detail: The Phase 5 Consolidation
During foundation generation, the `ArchitectAgent` produces a consolidated output to prevent LLM context loss:
1.  **Rhythm Principles**: No longer a standalone section; integrated into `volume_map`. [packages/core/src/__tests__/architect-phase5-consolidated.test.ts:192-194]()
2.  **Current State**: No longer emitted by the architect; seeded as a placeholder file and derived from character cards during settlement. [packages/core/src/__tests__/architect-phase5-consolidated.test.ts:39-43]()
3.  **Role Cards**: One Markdown file per character is generated in `story/roles/` instead of a single matrix file. [packages/core/src/__tests__/architect-phase5.test.ts:229-234]()

Sources: [packages/core/src/__tests__/architect-phase5-consolidated.test.ts:172-198](), [packages/core/src/utils/outline-paths.ts:55-70]()

---

# Page: Universal Writing Rules

# Universal Writing Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/cli/src/commands/detect.ts
- packages/core/src/__tests__/ai-tells.test.ts
- packages/core/src/__tests__/detection-insights.test.ts
- packages/core/src/__tests__/detector.test.ts
- packages/core/src/__tests__/hook-ledger-validator.test.ts
- packages/core/src/__tests__/sensitive-words.test.ts
- packages/core/src/__tests__/short-fiction-craft.test.ts
- packages/core/src/__tests__/style-analyzer.test.ts
- packages/core/src/__tests__/webhook.test.ts
- packages/core/src/__tests__/writer-prompts.test.ts
- packages/core/src/agents/ai-tells.ts
- packages/core/src/agents/en-prompt-sections.ts
- packages/core/src/agents/sensitive-words.ts
- packages/core/src/agents/style-analyzer.ts
- packages/core/src/agents/writer-prompts.ts
- packages/core/src/utils/hook-ledger-validator.ts

</details>



This page documents the universal writing rules that apply to all books in InkOS regardless of genre. These rules form **Layer 1** of the four-layer rule hierarchy and are always active in the `WriterAgent` system prompt.

For genre-specific rules (Layer 2), see [6.2 Genre Profiles](). For book-level overrides (Layer 3), see [6.4 Book Rules & Story Bible](). For style-based constraints (Layer 4), see [8. AIGC Detection & Style]().

---

## Purpose and Scope

Universal writing rules enforce baseline quality standards across all content generated by the `WriterAgent` [packages/core/src/agents/writer-prompts.ts:19-33](). They address common failure modes of LLM-generated long-form fiction:

- **Character consistency**: Preventing out-of-character (OOC) behavior and "tool-ification" of the supporting cast.
- **Narrative coherence**: Maintaining logical cause-and-effect chains and information boundaries.
- **Language quality**: Controlling sentence structure, vocabulary fatigue, and AI-detectable patterns.
- **Reader engagement**: Applying proven narrative techniques for pacing and immersion.

These rules are programmatically injected into the agent's system prompt via `buildWriterSystemPrompt` [packages/core/src/agents/writer-prompts.ts:19]().

---

## Rule Categories and Structure

The universal rules are organized into five core categories, supplemented by four optional methodologies.

### Rule Engine Implementation

```mermaid
graph TB
    subgraph "Rule_Engine_[packages/core/src/agents/writer-prompts.ts]"
        WriterPrompt["buildWriterSystemPrompt()"]
        
        C1["Character Rules<br/>(Consistency & Agency)"]
        C2["Narrative Technique<br/>(Show don't tell)"]
        C3["Logic / Consistency<br/>(World Rules)"]
        C4["Reader Psychology<br/>(Promise & Payoff)"]
        C5["De-AI-ification<br/>(Iron Laws)"]
        
        WriterPrompt --> C1 & C2 & C3 & C4 & C5
    end

    subgraph "Validation_Layer_[packages/core/src/utils/hook-ledger-validator.ts]"
        HookValidator["validateHookLedger()"]
        AITells["analyzeAITells()"]
        SensitiveWords["analyzeSensitiveWords()"]
    end

    C4 -->|Enforced_by| HookValidator
    C5 -->|Enforced_by| AITells
```

**Sources:** [packages/core/src/agents/writer-prompts.ts:46-94](), [packages/core/src/utils/hook-ledger-validator.ts:123-160](), [packages/core/src/agents/ai-tells.ts:38-42]()

---

## 1. Character Development Rules

These rules ensure character behavior remains consistent and believable across hundreds of chapters.

| Rule | Description | Code/Prompt Reference |
|------|-------------|-----------------------|
| **Consistency** | Behavior driven by "past experience + current interests + core personality." | [packages/core/src/agents/en-prompt-sections.ts:10]() |
| **Dimensionality** | Core trait + contrasting detail. No "perfect" characters. | [packages/core/src/agents/en-prompt-sections.ts:11]() |
| **No Puppets** | Side characters must have independent motivation and agency. | [packages/core/src/agents/en-prompt-sections.ts:12]() |
| **Voice Distinction** | Different characters must use different vocabulary and sentence lengths. | [packages/core/src/agents/en-prompt-sections.ts:13]() |
| **Relationship Logic** | Changes in relationships must be set up by events and motivated by interests. | [packages/core/src/agents/en-prompt-sections.ts:14]() |

**Sources:** [packages/core/src/agents/en-prompt-sections.ts:9-15](), [packages/core/src/agents/writer-prompts.ts:84-85]()

---

## 2. Narrative Technique & Immersion

InkOS codifies immersion through the **Six Pillars of Immersion** and **Creative Constitution** blocks injected into the prompt [packages/core/src/__tests__/writer-prompts.test.ts:170-172]().

- **Show, Don't Tell**: Convey through action and sensory detail, not exposition [packages/core/src/agents/en-prompt-sections.ts:17]().
- **Sensory Grounding**: Include 1-2 sensory details beyond the visual in every scene [packages/core/src/agents/en-prompt-sections.ts:18]().
- **Chapter Hooks**: Every chapter ending needs a question, reveal, threat, or promise [packages/core/src/agents/en-prompt-sections.ts:19]().
- **Dialogue-Driven**: deliver conflict and information through dialogue first, narration second [packages/core/src/agents/en-prompt-sections.ts:23]().
- **Golden Opening Discipline**: Special rules for chapters 1-3 to maximize retention [packages/core/src/agents/writer-prompts.ts:57]().
- **Density Hard Ruler**: Requires a payoff beat roughly every ~200 words and a forward hook every ~350 words [packages/core/src/agents/en-prompt-sections.ts:37-41]().

**Sources:** [packages/core/src/agents/en-prompt-sections.ts:16-50](), [packages/core/src/agents/writer-prompts.ts:80-81]()

---

## 3. Logical Consistency & Hook Ledger

Logical consistency is maintained via a "Hook Ledger" system. The system enforces the **"揭 1 埋 1" (Resolve 1, Plant 1)** hard floor [packages/core/src/utils/hook-ledger-validator.ts:115-122]().

- **Hook Evidence**: Every hook declared in the planner's memo under `advance` or `resolve` must have observable evidence (keywords) in the draft [packages/core/src/utils/hook-ledger-validator.ts:130-141]().
- **Forward Pull**: Resolving a hook without opening a new one is a critical violation because the story loses forward pull [packages/core/src/utils/hook-ledger-validator.ts:150-157]().
- **World Rules are Law**: Established rules cannot bend for plot convenience [packages/core/src/agents/en-prompt-sections.ts:26]().

**Sources:** [packages/core/src/utils/hook-ledger-validator.ts:1-45](), [packages/core/src/agents/en-prompt-sections.ts:25-29]()

---

## 4. De-AI-ification Iron Laws

These rules target AI-generated content markers and are strictly enforced by the `WriterAgent` and `PolisherAgent`.

### The Iron Laws (English & Chinese)

1.  **No Authorial Conclusions**: Narrator never tells the reader what to conclude. If the reader can infer intent from action, the narrator must not state it [packages/core/src/agents/en-prompt-sections.ts:56-59]().
2.  **No Analytical Language**: Banned terms include "core motivation," "information asymmetry," "strategic advantage," and "calculated risk" [packages/core/src/agents/en-prompt-sections.ts:61-65]().
3.  **AI-Tell Word Frequency Cap**: Banned or rate-limited words (max 1 per 3,000 words).
    *   **English**: *delve, tapestry, testament, intricate, pivotal, vibrant, embark, comprehensive, nuanced* [packages/core/src/agents/en-prompt-sections.ts:66-68]().
    *   **Chinese**: *仿佛, 不禁, 宛如, 竟然, 忽然, 猛地* [packages/core/src/agents/writer-prompts.ts:146-148]().
4.  **No Repetitive Image Cycling**: If the same metaphor appears twice, the third occurrence MUST switch to a new image [packages/core/src/agents/en-prompt-sections.ts:69-71]().
5.  **Ban "Not X; Y" Construction**: Avoid patterns like "It wasn't fear; it was something deeper." Max once per chapter [packages/core/src/agents/en-prompt-sections.ts:75-78]().
6.  **Ban Lists of Three**: descriptive prose should use pairs or single precise words rather than "ancient, terrible, and vast" [packages/core/src/agents/en-prompt-sections.ts:79-82]().

**Sources:** [packages/core/src/agents/en-prompt-sections.ts:54-92](), [packages/core/src/agents/writer-prompts.ts:146-148]()

---

## 5. Structural AI-Tell Detection

InkOS uses a rule-based detection system (non-LLM) in `analyzeAITells` to identify structural patterns typical of AI generation.

### Detection Dimensions

| Dimension | Pattern | Logic |
|-----------|---------|-------|
| **Dim 20** | Paragraph Uniformity | Flags if paragraph length variance is too low (CV < 0.15) [packages/core/src/agents/ai-tells.ts:56](). |
| **Dim 21** | Hedge Density | Flags if words like "seems," "perhaps," or "似乎" exceed 3 per 1k characters [packages/core/src/agents/ai-tells.ts:81](). |
| **Dim 22** | Formulaic Transitions | Flags if transition words (e.g., "however," "meanwhile") repeat 3+ times [packages/core/src/agents/ai-tells.ts:106](). |
| **Dim 23** | List-like Structure | Flags if 3+ consecutive sentences start with the same opening pattern [packages/core/src/agents/ai-tells.ts:146](). |

**Sources:** [packages/core/src/agents/ai-tells.ts:38-161]()

---

## Language-Specific Sensitive Words

The system performs a hard-coded scan for sensitive content in Chinese web novels via `analyzeSensitiveWords` [packages/core/src/agents/sensitive-words.ts:69]().

```mermaid
graph LR
    Content["Chapter Content"] --> Scanner["analyzeSensitiveWords()"]
    Scanner --> P["Political Words (Block)"]
    Scanner --> S["Sexual Words (Warn)"]
    Scanner --> V["Extreme Violence (Warn)"]
    
    P --> AuditIssue["AuditIssue { severity: 'critical' }"]
    S & V --> AuditIssue2["AuditIssue { severity: 'warning' }"]
```

*   **Political Terms**: Severity "block" (e.g., specific leaders, parties, sensitive historical events) [packages/core/src/agents/sensitive-words.ts:24-35]().
*   **Sexual Terms**: Severity "warn" (e.g., explicit anatomical descriptions) [packages/core/src/agents/sensitive-words.ts:38-44]().
*   **Extreme Violence**: Severity "warn" (e.g., dismemberment, torture) [packages/core/src/agents/sensitive-words.ts:47-50]().

**Sources:** [packages/core/src/agents/sensitive-words.ts:23-63]()

---

## Implementation: Pre-Write Checklist

Before the `WriterAgent` generates prose, it is forced to process the `Governed Input Contract` [packages/core/src/agents/writer-prompts.ts:107](). This ensures the agent "thinks" through the universal rules before writing.

```markdown
## Input Governance Contract (English Example)
- Chapter-specific steering comes from chapter intent and context package.
- Obey the English Variance Brief: avoid listed phrase/opening patterns.
- Hook Debt Briefs: Use ORIGINAL SEED TEXT for continuation.
- Multi-character scenes: Include at least one resistance-bearing exchange.
```

**Sources:** [packages/core/src/agents/writer-prompts.ts:111-121](), [packages/core/src/agents/en-prompt-sections.ts:116-120]()

---

# Page: Book Rules & Story Bible

# Book Rules & Story Bible

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/core/src/__tests__/architect-phase5-consolidated.test.ts
- packages/core/src/__tests__/architect-phase5.test.ts
- packages/core/src/__tests__/composer.test.ts
- packages/core/src/__tests__/models.test.ts
- packages/core/src/__tests__/outline-paths.test.ts
- packages/core/src/__tests__/phase5-cleanup.test.ts
- packages/core/src/__tests__/phase5-hotfix.test.ts
- packages/core/src/__tests__/revise-foundation.test.ts
- packages/core/src/__tests__/skill-context-planner.test.ts
- packages/core/src/agents/composer.ts
- packages/core/src/agents/rules-reader.ts
- packages/core/src/models/book-rules.ts
- packages/core/src/models/genre-profile.ts
- packages/core/src/models/input-governance.ts
- packages/core/src/skills/context-planner.ts
- packages/core/src/utils/context-assembly.ts

</details>



This page documents the per-book configuration system through `book_rules.md`, the Phase 5 story architecture files, and the **RuleStack** priority layers (L1-L4). These files define book-specific constraints, protagonist personality locks, world-building, and custom prohibitions that override or extend genre defaults.

---

## Overview

In the Phase 5 architecture, the "Story Bible" concept is decomposed into several specialized files in the `story/` directory to improve LLM focus and maintainability. The `ArchitectAgent` is responsible for generating these files during the `generateFoundation` phase, while the `ComposerAgent` aggregates them during the writing cycle.

| File | Purpose | Format |
|------|---------|--------|
| `book_rules.md` | Authoritative rules: protagonist locks, genre locks, and custom prohibitions. | Markdown (w/ optional YAML) |
| `outline/story_frame.md` | High-level world-building, theme, and end-goal direction. | Markdown |
| `outline/volume_map.md` | Multi-volume structure, key milestones, and rhythm principles. | Markdown |
| `roles/` | Directory containing individual Markdown files for each character, split by tier. | Markdown |
| `author_intent.md` | Long-term creative goals and emotional anchors for the entire book. | Markdown |
| `current_focus.md` | Immediate narrative priorities and local overrides for the current arc. | Markdown |
| `current_state.md` | The "Hard State" tracking the current location, status, and goals. | Markdown / Table |

**Sources:** [packages/core/src/agents/composer.ts:84-115](), [packages/core/src/agents/rules-reader.ts:97-102](), [packages/core/src/agents/architect-phase5.test.ts:211-234]()

---

## RuleStack Priority Layers (L1-L4)

The `ComposerAgent` compiles a `RuleStack` for every chapter using the `buildGovernedRuleStack` function. This organizes constraints into four hierarchical layers to resolve conflicts between global rules and local chapter goals.

### Layer Hierarchy

| Layer | Name | Scope | Precedence | Description |
|-------|------|-------|------------|-------------|
| **L1** | `hard_facts` | Global | 100 | Immutable canon: `story_frame`, `current_state`, `book_rules`, `roles`. |
| **L2** | `author_intent`| Book | 80 | Creative vision from `author_intent.md`. |
| **L3** | `planning` | Arc | 60 | Default path defined in `volume_map.md`. |
| **L4** | `current_task` | Local | 70 | Immediate steering from `current_focus.md` or chapter `mustAvoid` items. |

### Rule Conflict Resolution

InkOS allows **L4 (Local Task)** to override **L3 (Planning)** (e.g., changing chapter pacing), but strictly forbids L4 from overriding **L1 (Hard Facts)** or **L2 (Author Intent)**. This is enforced via `overrideEdges` in the `RuleStack`.

```mermaid
graph TD
    subgraph "RuleStack Precedence (buildGovernedRuleStack)"
        L1["L1: hard_facts (Precedence: 100)"]
        L2["L2: author_intent (Precedence: 80)"]
        L4["L4: current_task (Precedence: 70)"]
        L3["L3: planning (Precedence: 60)"]
    end

    L4 -- "Allowed (OverrideEdge)" --> L3
    L4 -- "FORBIDDEN" --> L2
    L4 -- "FORBIDDEN" --> L1

    L1_Sources["story_frame, current_state, book_rules, roles"] -.-> L1
    L2_Sources["author_intent"] -.-> L2
    L3_Sources["volume_map"] -.-> L3
    L4_Sources["mustAvoid, styleEmphasis"] -.-> L4
```

**Sources:** [packages/core/src/utils/context-assembly.ts:37-83](), [packages/core/src/models/input-governance.ts:78-89]()

---

## book_rules.md Structure

`book_rules.md` is the authoritative source for narrative constraints. Phase 5 supports extraction from pure Markdown via `parseMarkdownBookRules` or YAML frontmatter via `tryParseBookRulesFrontmatter`.

### Protagonist & Genre Locks

The `BookRulesSchema` defines several critical "locks" to prevent AI drift:

- **Protagonist Lock:** Defines `name`, `personalityLock` (keywords), and `behavioralConstraints`.
- **Genre Lock:** Sets `primary` genre and `forbidden` elements (e.g., "no magic in urban setting").
- **Narrative Person:** Explicitly locks the POV to `first` or `third`.
- **Prohibitions:** A list of "Iron Laws" (e.g., "Do not reveal the mastermind").
- **Fanfic Mode:** Optional mode settings (`canon`, `au`, `ooc`, `cp`) and `allowedDeviations`.

```mermaid
classDiagram
    class BookRules {
        +String version
        +Protagonist protagonist
        +GenreLock genreLock
        +Enum narrativePerson
        +String[] prohibitions
        +String[] fatigueWordsOverride
        +Enum fanficMode
    }
    class Protagonist {
        +String name
        +String[] personalityLock
        +String[] behavioralConstraints
    }
    BookRules *-- Protagonist
```

**Sources:** [packages/core/src/models/book-rules.ts:4-43](), [packages/core/src/models/book-rules.ts:131-162]()

---

## Data Flow: From Foundation to Runtime

The `ArchitectAgent` generates the initial foundation. During the writing phase, the `ComposerAgent` assembles these into a `ContextPackage` and `RuleStack`.

### Context Assembly Mapping

```mermaid
graph LR
    subgraph "Foundation (ArchitectAgent)"
        SF["story_frame.md"]
        VM["volume_map.md"]
        BR["book_rules.md"]
        RL["roles/*.md"]
    end

    subgraph "Logic (ComposerAgent)"
        CGC["composeGovernedChapter()"]
        BGR["buildGovernedRuleStack()"]
    end

    subgraph "Runtime Artifacts"
        RS["ruleStack.json"]
        CP["contextPackage.json"]
        TR["trace.json"]
    end

    SF --> CGC
    VM --> CGC
    BR --> CGC
    RL --> CGC

    CGC --> BGR
    BGR --> RS
    CGC --> CP
    CGC --> TR
```

**Sources:** [packages/core/src/agents/composer.ts:83-146](), [packages/core/src/agents/architect-phase5.test.ts:211-245]()

---

## Context Protection & Budgeting

During `composeGovernedChapter`, InkOS distinguishes between **Protected** and **Compressible** context using `isProtectedContextSource`. Protected context is never truncated or summarized.

| Category | Files / Sources | Protection Status |
|----------|-------|-------------------|
| **Protected** | `author_intent.md`, `current_focus.md`, `story_frame.md`, `current_state.md`, `parent_canon.md` | **Immutable** |
| **Compressible**| `chapter_summaries.md`, `memory_retrieval` results, episodic memory | **Compressible** |

If the Protected context exceeds the LLM's `contextWindowTokens`, the system throws an error in `applyContextBudgetIfNeeded` rather than risking the loss of core narrative rules.

**Sources:** [packages/core/src/utils/context-assembly.ts:126-142](), [packages/core/src/agents/composer.ts:156-185]()

---

## Implementation Details

### Rules Resolution
The `rules-reader.ts` utility handles the resolution of rules. It prioritizes `story/book_rules.md`. If that file is a "compat shim" (pointing to legacy locations), it falls back to the YAML frontmatter in `story/outline/story_frame.md`.

### Genre Profiles
Universal rules are extended by genre-specific profiles. `readGenreProfile` looks for profiles in the project root first, then falls back to built-in profiles (e.g., `xuanhuan.md`, `urban.md`) located in the core package.

### Skill Integration
The `ComposerAgent` uses the `buildSkillContextPlan` to determine which context needs are "protected" based on active skills like `longform-writing`. This metadata is then recorded in the `ChapterTrace`.

**Sources:** [packages/core/src/agents/rules-reader.ts:24-42](), [packages/core/src/agents/rules-reader.ts:97-131](), [packages/core/src/agents/composer.ts:87-91](), [packages/core/src/skills/context-planner.ts:17-33]()

---

## File Locations

```text
{book-id}/
└── story/
    ├── author_intent.md    # L2: Creative vision
    ├── book_rules.md       # Authoritative Protagonist/Genre locks
    ├── current_focus.md    # L4: Immediate local task
    ├── current_state.md    # L1: Hard state (location, status)
    ├── pending_hooks.md    # L1: Active narrative threads
    ├── outline/
    │   ├── story_frame.md  # L1: World-building & Themes
    │   └── volume_map.md   # L3: Volume structure & Rhythm
    └── roles/              # L1: Character definitions
        ├── 主要角色/        # Major characters (e.g., 林辞.md)
        └── 次要角色/        # Minor characters
```

**Sources:** [packages/core/src/agents/architect-phase5.test.ts:219-244](), [packages/core/src/agents/composer.ts:84-86]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/core/src/__tests__/edit-controller.test.ts
- packages/core/src/__tests__/memory-retrieval.test.ts
- packages/core/src/__tests__/runtime-state-store.test.ts
- packages/core/src/__tests__/state-manager.test.ts
- packages/core/src/__tests__/state-reducer.test.ts
- packages/core/src/interaction/edit-controller.ts
- packages/core/src/models/book.ts
- packages/core/src/state/manager.ts
- packages/core/src/state/runtime-state-store.ts
- packages/core/src/state/state-bootstrap.ts
- packages/core/src/state/state-reducer.ts
- packages/core/src/utils/memory-retrieval.ts
- packages/studio/src/pages/ProjectSettings.tsx

</details>



State management in InkOS maintains persistent narrative continuity across chapter generation cycles through a file-based storage system and a temporal SQLite acceleration index. The system tracks book configurations, truth files, chapter metadata, and state snapshots to enable continuity validation, rollback, and multi-book project management.

For detailed information about individual truth files and their formats, see [Truth Files Reference](#7.1). For the StateManager API reference, see [State Manager API](#7.2). For snapshot mechanics and chapter rewriting, see [Chapter Snapshots & Rewriting](#7.3).

---

## System Architecture

State management in InkOS is built on a file-based persistence layer. All state lives in the project directory tree. The `StateManager` class provides the high-level API for all state operations, while the `MemoryDB` provides a temporal SQLite index for complex queries.

**File-Based Persistence Structure**

```mermaid
graph TB
    ProjectRoot["Project Root Directory"]
    InkosJSON["inkos.json<br/>(project config)"]
    BooksDir["books/<br/>(all books)"]
    
    BookDir["books/{book-id}/<br/>(single book)"]
    BookJSON["book.json<br/>(book config)"]
    StoryDir["story/<br/>(truth files)"]
    ChaptersDir["chapters/<br/>(content)"]
    
    TruthFiles["Truth Files<br/>(Markdown Canonical)"]
    CurrentState["current_state.md"]
    PendingHooks["pending_hooks.md"]
    ChapterSummaries["chapter_summaries.md"]
    
    StructuredState["state/<br/>(JSON Projections)"]
    ManifestJSON["manifest.json"]
    CurrentStateJSON["current_state.json"]
    HooksJSON["hooks.json"]
    SummariesJSON["chapter_summaries.json"]
    
    TemporalIndex["memory.db<br/>(SQLite Index)"]
    
    SnapshotsDir["snapshots/<br/>(rollback points)"]
    SnapshotN["snapshots/{N}/<br/>(chapter N state)"]
    
    ChapterFiles["0001_title.md<br/>0002_title.md<br/>..."]
    IndexJSON["index.json<br/>(chapter metadata)"]
    WriteLock[".write.lock<br/>(concurrency control)"]
    
    ProjectRoot --> InkosJSON
    ProjectRoot --> BooksDir
    BooksDir --> BookDir
    BookDir --> BookJSON
    BookDir --> StoryDir
    BookDir --> ChaptersDir
    BookDir --> WriteLock
    
    StoryDir --> TruthFiles
    StoryDir --> StructuredState
    StoryDir --> TemporalIndex
    StructuredState --> ManifestJSON
    StructuredState --> CurrentStateJSON
    StructuredState --> HooksJSON
    StructuredState --> SummariesJSON
    
    StoryDir --> SnapshotsDir
    SnapshotsDir --> SnapshotN
    
    ChaptersDir --> ChapterFiles
    ChaptersDir --> IndexJSON
```

**Sources:** [packages/core/src/state/manager.ts:163-174](), [packages/core/src/state/state-bootstrap.ts:51-58](), [packages/core/src/state/manager.ts:100-104]()

---

## StateManager and MemoryDB

The `StateManager` class centralizes file system operations, while `MemoryDB` provides a temporal query engine using Node 22's native `node:sqlite`.

### MemoryDB (Temporal SQLite)
The `MemoryDB` class indexes facts with `valid_from_chapter` and `valid_until_chapter` columns. This enables the system to query the "state of the world" at any historical point in the narrative.

**Core MemoryDB Schema**
| Table | Key Columns | Purpose |
|-------|-------------|---------|
| `facts` | `subject`, `predicate`, `object`, `valid_from_chapter` | Temporal fact storage and selection |
| `chapter_summaries` | `chapter`, `events`, `stateChanges` | Narrative history tracking |
| `hooks` | `hook_id`, `status`, `last_advanced` | Plot thread debt management |

**Sources:** [packages/core/src/utils/memory-retrieval.ts:9-10](), [packages/core/src/utils/memory-retrieval.ts:131-147](), [packages/core/src/state/state-bootstrap.ts:4-14]()

### StateManager API
| Method | Return Type | Purpose |
|--------|-------------|---------|
| `acquireBookLock(bookId)` | `Promise<() => Promise<void>>` | Acquire write lock with stale PID detection |
| `loadBookConfig(bookId)` | `Promise<BookConfig>` | Load the Zod-validated book configuration |
| `getNextChapterNumber(bookId)` | `Promise<number>` | Calculate the next chapter using durable progress |
| `ensureControlDocuments(bookId)` | `Promise<void>` | Initializes `author_intent.md` and `current_focus.md` |

**Sources:** [packages/core/src/state/manager.ts:100-141](), [packages/core/src/state/manager.ts:186-193](), [packages/core/src/state/manager.ts:25-28]()

---

## State Reducer and Delta System

InkOS uses a Redux-like pattern to update state. Changes are defined as a `RuntimeStateDelta` and applied to a `RuntimeStateSnapshot` via `applyRuntimeStateDelta`.

**State Update Flow**

```mermaid
graph LR
    Snapshot["RuntimeStateSnapshot<br/>(Current JSON State)"]
    Delta["RuntimeStateDelta<br/>(Proposed Changes)"]
    Reducer["applyRuntimeStateDelta<br/>(Reducer Function)"]
    Validator["validateRuntimeState<br/>(Schema/Logic Check)"]
    NextSnapshot["Next RuntimeStateSnapshot"]
    
    Snapshot --> Reducer
    Delta --> Reducer
    Reducer --> Validator
    Validator --> NextSnapshot
```

**Sources:** [packages/core/src/state/state-reducer.ts:25-79](), [packages/core/src/state/state-reducer.ts:18-23]()

### Hook Management and Progression
The reducer handles complex hook operations including `upsert`, `resolve`, and `defer`. It uses `mergeHookRecord` to ensure that when a hook is updated, the richest available text for `expectedPayoff` and `notes` is preserved.

**Sources:** [packages/core/src/state/state-reducer.ts:81-145](), [packages/core/src/state/state-reducer.ts:151-171]()

---

## State Projections and Persistence

### 1. Markdown Projections
While the structured JSON in `story/state/` is the source of truth for agents, the system renders Markdown projections for human readability.
- **Hooks Projection:** Parsed and rendered via `parsePendingHooksMarkdown` and `renderHookSnapshot`.
- **Current State Projection:** Handled via `parseCurrentStateFacts` to maintain the "Field/Value" table for standard narrative slots.

**Sources:** [packages/core/src/utils/memory-retrieval.ts:18-22](), [packages/core/src/utils/memory-retrieval.ts:87-90]()

### 2. State Bootstrapping
The `bootstrapStructuredStateFromMarkdown` function provides a repair pipeline. It parses the canonical Markdown files to reconstruct the structured JSON state when they are missing or out of sync with durable progress.

**Sources:** [packages/core/src/state/state-bootstrap.ts:47-125](), [packages/core/src/state/state-bootstrap.ts:127-176]()

### 3. Edit Control
The `EditController` manages direct user or agent interventions in the state, such as entity renames or truth-file edits. It classifies changes by "Truth Authority" (e.g., `foundation`, `runtime-truth`, `direction`) to determine the scope of the required rebuild.

**Sources:** [packages/core/src/interaction/edit-controller.ts:78-133](), [packages/core/src/interaction/edit-controller.ts:4-5]()

---

## Write Locking Sequence

```mermaid
sequenceDiagram
    participant CLI as CLI/TUI/Studio
    participant SM as StateManager
    participant FS as File System
    
    CLI->>SM: acquireBookLock(bookId)
    SM->>FS: open(".write.lock", "wx")
    alt File Exists
        FS-->>SM: EEXIST
        SM->>FS: readFile(".write.lock")
        SM->>SM: isProcessAlive(pid)
        alt Process Dead or Stale
            SM->>FS: unlink(".write.lock")
            SM->>FS: open(".write.lock", "wx")
            SM-->>CLI: Lock Acquired
        else Process Alive
            SM-->>CLI: Throw "Book is locked"
        end
    else Success
        SM-->>CLI: Lock Acquired
    end
    
    Note over CLI: Writing Chapter...
    
    CLI->>SM: releaseLock()
    SM->>FS: unlink(".write.lock")
```

**Sources:** [packages/core/src/state/manager.ts:100-141](), [packages/core/src/state/manager.ts:150-161]()

---

# Page: Truth Files Reference

# Truth Files Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/core/src/__tests__/architect-phase7.test.ts
- packages/core/src/__tests__/architect.test.ts
- packages/core/src/__tests__/edit-controller.test.ts
- packages/core/src/__tests__/memory-retrieval.test.ts
- packages/core/src/__tests__/runtime-state-store.test.ts
- packages/core/src/__tests__/state-manager.test.ts
- packages/core/src/__tests__/state-projections.test.ts
- packages/core/src/__tests__/state-reducer.test.ts
- packages/core/src/agents/observer-prompts.ts
- packages/core/src/agents/settler-parser.ts
- packages/core/src/agents/settler-prompts.ts
- packages/core/src/interaction/edit-controller.ts
- packages/core/src/models/book.ts
- packages/core/src/models/runtime-state.ts
- packages/core/src/state/manager.ts
- packages/core/src/state/memory-db.ts
- packages/core/src/state/runtime-state-store.ts
- packages/core/src/state/state-bootstrap.ts
- packages/core/src/state/state-projections.ts
- packages/core/src/state/state-reducer.ts
- packages/core/src/utils/memory-retrieval.ts
- packages/core/src/utils/story-markdown.ts
- packages/studio/src/pages/ProjectSettings.tsx

</details>



This document provides a comprehensive reference for InkOS's seven canonical truth files, supporting context files, and the structured state projection system. These files form the "single source of truth" for narrative state, enabling long-form continuity across hundreds of chapters.

**Scope**: This page documents the structure, purpose, update patterns, and validation for each truth file, including the migration to structured JSON projections. For information about how these files are managed through snapshots and state restoration, see [Chapter Snapshots & Rewriting (7.3)](). For the API methods that read and write these files, see [State Manager API (7.2)]().

---

## Truth Files System Overview

InkOS maintains narrative continuity through seven core truth files plus supporting context files. All files are stored in Markdown or JSON format in the `story/` subdirectory of each book. Starting with schema version 2, the system also maintains a structured JSON projection in `story/state/` for high-precision programmatic access and a SQLite-backed acceleration index (`memory.db`) for efficient retrieval.

**File Storage Structure Diagram**

```mermaid
graph TB
    subgraph "BookDir [StateManager.bookDir]"
        subgraph "story/ [StateManager.stateDir]"
            subgraph "MarkdownTruthFiles"
                CS["current_state.md"]
                PL["particle_ledger.md"]
                PH["pending_hooks.md"]
                ChSum["chapter_summaries.md"]
                SB["subplot_board.md"]
                EA["emotional_arcs.md"]
                CM["character_matrix.md"]
            end
            
            subgraph "StructuredState [story/state/]"
                Man["manifest.json"]
                CSJ["current_state.json"]
                HJ["hooks.json"]
                SumJ["chapter_summaries.json"]
            end

            subgraph "AccelerationLayer"
                MDB["memory.db (SQLite)"]
            end
            
            subgraph "ContextFiles"
                Bible["story_bible.md"]
                Rules["book_rules.md"]
                Volume["volume_outline.md"]
                VSum["volume_summaries.md"]
                Focus["current_focus.md"]
                Intent["author_intent.md"]
            end
        end
    end
    
    CS -.-> CSJ
    PH -.-> HJ
    ChSum -.-> SumJ
    CSJ & HJ & SumJ -- "Index" --> MDB
```

Sources: [packages/core/src/state/manager.ts:167-173](), [packages/core/src/state/state-bootstrap.ts:51-56](), [packages/core/src/state/memory-db.ts:8-10](), [packages/core/src/utils/memory-retrieval.ts:63-65]()

---

## Core Truth Files Reference

### 1. current_state.md / .json

**Purpose**: Tracks the immediate world state at the end of the latest chapter, including character locations, goals, and constraints. It prevents "teleportation" and ensures characters act according to their current motivations.

**Format**: Markdown table (MD) / `CurrentStateState` (JSON).

**Content Structure**:
| Field | Code Entity | Description |
|-------|-------------|-------------|
| Current Location | `currentLocation` | The physical setting of the protagonist. |
| Protagonist State | `protagonistState` | Physical or mental condition (e.g., "Injured"). |
| Current Goal | `currentGoal` | Immediate objective for the next 1-3 chapters. |
| Current Conflict | `currentConflict` | Active resistance preventing goal achievement. |

**Update Pattern**:
- **Settler Agent**: Analyzes prose and generates a `RuntimeStateDelta` containing a `currentStatePatch` [packages/core/src/agents/settler-prompts.ts:101-108]().
- **Bootstrap/Reducer**: `loadOrBootstrapCurrentState` ensures the JSON state is synced with Markdown facts [packages/core/src/state/state-bootstrap.ts:178-210]().
- **Indexing**: Facts are parsed via `parseCurrentStateFacts` and stored in the `facts` table of `MemoryDB` [packages/core/src/utils/story-markdown.ts:140-169](), [packages/core/src/state/memory-db.ts:84-93]().

Sources: [packages/core/src/models/runtime-state.ts:89-94](), [packages/core/src/utils/story-markdown.ts:140-169](), [packages/core/src/agents/settler-prompts.ts:96-108]()

---

### 2. particle_ledger.md

**Purpose**: Maintains resource accounting with precise quantities. Prevents "infinite backpack" problems and tracks numerical progression in systems like Cultivation or RPG-lite genres.

**Format**: Markdown table.

**Update Pattern**:
- The `SettlerAgent` is instructed to track resource changes in an `UPDATED_LEDGER` section if the genre profile includes a numerical system [packages/core/src/agents/settler-prompts.ts:13-16]().
- Values are merged into the Markdown file during the settlement phase.

Sources: [packages/core/src/agents/settler-prompts.ts:13-16](), [packages/core/src/utils/story-markdown.ts:1-20]()

---

### 3. pending_hooks.md / hooks.json

**Purpose**: Tracks all open plot threads, foreshadowing elements, and promises made to readers.

**Format**: Markdown table / `HooksState` (JSON).

**Hook Lifecycle & Policy**:
- **Status**: Hooks transition through `open` → `progressing` → `deferred` → `resolved` [packages/core/src/models/runtime-state.ts:16-17]().
- **Staleness**: A hook becomes "recyclable" based on silence thresholds (e.g., 5 chapters for `progressing`, 10 for `open`, 8 for `coreHook`) [packages/core/src/utils/memory-retrieval.ts:171-182]().
- **Promotion**: The `promoted` flag distinguishes "architect seeds" (not yet in live prose) from "live hook debt" [packages/core/src/state/memory-db.ts:63-66]().

**Content Structure**:
| Field | Type | Description |
|-------|------|-------------|
| `hookId` | string | Unique identifier [packages/core/src/models/runtime-state.ts:29](). |
| `payoffTiming` | enum | `immediate`, `near-term`, `mid-arc`, `slow-burn`, `endgame` [packages/core/src/models/runtime-state.ts:19-26](). |
| `depends_on` | array | Causal dependencies on other hooks [packages/core/src/models/runtime-state.ts:40](). |
| `core_hook` | boolean | Critical path hooks with tighter staleness limits [packages/core/src/models/runtime-state.ts:42](). |

Sources: [packages/core/src/models/runtime-state.ts:28-49](), [packages/core/src/utils/memory-retrieval.ts:168-182](), [packages/core/src/agents/settler-prompts.ts:18-28]()

---

### 4. chapter_summaries.md / chapter_summaries.json

**Purpose**: Provides compressed historical context of all previous chapters.

**Format**: Markdown table / `ChapterSummariesState` (JSON).

**Content Structure**:
| Field | Code Entity |
|-------|-------------|
| Chapter | `chapter` |
| Characters | `characters` |
| Key Events | `events` |
| Hook Activity | `hookActivity` |

**Update Pattern**:
- Parsed via `parseChapterSummariesMarkdown` [packages/core/src/utils/story-markdown.ts:96-110]().
- Indexed into the `chapter_summaries` table in `MemoryDB` for fast retrieval during context compilation [packages/core/src/state/memory-db.ts:95-104]().

Sources: [packages/core/src/models/runtime-state.ts:59-70](), [packages/core/src/state/memory-db.ts:211-230](), [packages/core/src/utils/story-markdown.ts:8-37]()

---

### 5. subplot_board.md, 6. emotional_arcs.md, 7. character_matrix.md

These files track parallel storylines, character growth, and information boundaries.
- **Settlement**: Managed via `subplotOps`, `emotionalArcOps`, and `characterMatrixOps` in the `RuntimeStateDelta` produced by the `SettlerAgent` [packages/core/src/agents/settler-prompts.ts:144-146]().
- **Character Matrix**: Specifically tracks "information boundaries"—ensuring characters only know what they have personally witnessed [packages/core/src/agents/settler-prompts.ts:75]().

---

## Structured State Projection (`story/state/`)

InkOS uses a projection system to convert human-readable Markdown into machine-optimized JSON and SQLite.

### The Manifest (`manifest.json`)
Tracks metadata of the state projection [packages/core/src/models/runtime-state.ts:6-12]().
- `lastAppliedChapter`: The latest chapter successfully integrated into the projection.
- `language`: "zh" or "en", determined by book config [packages/core/src/state/state-bootstrap.ts:63]().

### Memory Retrieval & SQLite (`memory.db`)
The `retrieveMemorySelection` function uses `MemoryDB` (SQLite) to fetch relevant context [packages/core/src/utils/memory-retrieval.ts:56-62]().

**Memory Selection Flow**

```mermaid
sequenceDiagram
    participant P as PlannerAgent
    participant MR as MemoryRetrieval_ts
    participant MDB as MemoryDB_SQLite
    participant MD as MarkdownTruthFiles

    P->>MR: retrieveMemorySelection(chapter, goal)
    MR->>MD: Read MD Files if JSON/DB missing
    MR->>MDB: openMemoryDB(bookDir)
    MDB->>MR: Return Facts, Summaries, Hooks
    MR->>MR: computeRecyclableHooks() (Debt Check)
    MR->>P: Return MemorySelection Object
```

Sources: [packages/core/src/utils/memory-retrieval.ts:56-166](), [packages/core/src/state/memory-db.ts:69-80]()

---

## Support & Control Documents

### author_intent.md & current_focus.md
Managed by `StateManager`, these files provide top-down direction for the agents.
- `author_intent.md`: Long-horizon vision for the book [packages/core/src/state/manager.ts:13-17]().
- `current_focus.md`: Immediate priorities for the next 1-3 chapters [packages/core/src/state/manager.ts:19-23]().

### volume_summaries.md
As books grow, loading all summaries becomes token-prohibitive.
- **Purpose**: Provides high-level context for previous volumes (e.g., chapters 1-100).
- **Retrieval**: `selectRelevantVolumeSummaries` filters these based on query terms [packages/core/src/utils/memory-retrieval.ts:101-104]().

### audit_drift.md
Tracks cumulative narrative drift and consistency issues detected by the `AuditorAgent`. This file serves as a persistent log of "narrative debt" that needs fixing.

---

## Summary of State Management Entities

| Code Entity | File / Path | Responsibility |
|-------------|-------------|----------------|
| `MemoryDB` | `packages/core/src/state/memory-db.ts` | SQLite-backed acceleration index [packages/core/src/state/memory-db.ts:69](). |
| `StateManager` | `packages/core/src/state/manager.ts` | High-level disk I/O and book locking [packages/core/src/state/manager.ts:7](). |
| `bootstrapStructuredStateFromMarkdown` | `packages/core/src/state/state-bootstrap.ts` | Syncs JSON projections from MD truth [packages/core/src/state/state-bootstrap.ts:47](). |
| `retrieveMemorySelection` | `packages/core/src/utils/memory-retrieval.ts` | Compiles context package for Agents [packages/core/src/utils/memory-retrieval.ts:56](). |
| `EditController` | `packages/core/src/interaction/edit-controller.ts` | Handles manual edits to truth files [packages/core/src/interaction/edit-controller.ts:78](). |

Sources: [packages/core/src/state/memory-db.ts:1-10](), [packages/core/src/state/manager.ts:7-132](), [packages/core/src/state/state-bootstrap.ts:47-125](), [packages/core/src/utils/memory-retrieval.ts:56-166]()

---

# Page: State Manager API

# State Manager API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/core/src/__tests__/edit-controller.test.ts
- packages/core/src/__tests__/memory-retrieval.test.ts
- packages/core/src/__tests__/runtime-state-store.test.ts
- packages/core/src/__tests__/state-manager.test.ts
- packages/core/src/__tests__/state-reducer.test.ts
- packages/core/src/interaction/edit-controller.ts
- packages/core/src/models/book.ts
- packages/core/src/state/manager.ts
- packages/core/src/state/runtime-state-store.ts
- packages/core/src/state/state-bootstrap.ts
- packages/core/src/state/state-reducer.ts
- packages/core/src/utils/memory-retrieval.ts
- packages/studio/src/pages/ProjectSettings.tsx

</details>



The `StateManager` class provides the programmatic interface for all persistent state operations in InkOS. It encapsulates file system interactions for project configuration, book metadata, chapter indexes, truth files, and state snapshots. All components that need to read or write persistent data use this centralized API rather than performing direct file operations.

**Scope**: This page documents the `StateManager` class methods and their usage patterns. For details on the seven truth files managed by this system, see [Truth Files Reference](). For snapshot-based chapter rewriting, see [Chapter Snapshots & Rewriting]().

---

## Directory Structure

The `StateManager` operates on a well-defined directory hierarchy within each InkOS project:

```
<projectRoot>/
├── inkos.json                 # Project-level configuration
├── books/                     # All books in this project
│   └── <bookId>/             # Single book directory
│       ├── book.json         # Book metadata (BookConfig)
│       ├── .write.lock       # Exclusive write lock file
│       ├── chapters/         # Chapter markdown files
│       │   ├── index.json    # Chapter metadata array
│       │   ├── 0001_*.md
│       │   └── 0002_*.md
│       └── story/            # Truth files & State
│           ├── author_intent.md
│           ├── current_focus.md
│           ├── current_state.md
│           ├── pending_hooks.md
│           ├── chapter_summaries.md
│           ├── state/        # Structured JSON projections
│           │   ├── manifest.json
│           │   ├── current_state.json
│           │   ├── hooks.json
│           │   └── chapter_summaries.json
│           └── snapshots/     # State snapshots for rollback
│               ├── 1/        # Snapshot after chapter 1
│               │   ├── current_state.md
│               │   └── ...
```

**Path Resolution Methods:**

| Method | Returns | Description |
|--------|---------|-------------|
| `booksDir` | `string` | `<projectRoot>/books` | [packages/core/src/state/manager.ts:163-165]() |
| `bookDir(bookId)` | `string` | `<projectRoot>/books/<bookId>` | [packages/core/src/state/manager.ts:167-169]() |
| `stateDir(bookId)` | `string` | `<projectRoot>/books/<bookId>/story/state` | [packages/core/src/state/manager.ts:171-173]() |

**Sources**: [packages/core/src/state/manager.ts:163-173]()

---

## Configuration Management

### Project Configuration
The `StateManager` manages `inkos.json`, the root configuration for the workspace.

```typescript
async loadProjectConfig(): Promise<Record<string, unknown>>
async saveProjectConfig(config: Record<string, unknown>): Promise<void>
```
**Sources**: [packages/core/src/state/manager.ts:175-184]()

### Book Configuration
Each book has a `book.json` file containing `BookConfig` metadata (title, genre, platform, word count targets, etc.).

```typescript
async loadBookConfig(bookId: string): Promise<BookConfig>
async saveBookConfig(bookId: string, config: BookConfig): Promise<void>
```
The `saveBookConfig` method ensures the book directory exists before writing the formatted JSON. [packages/core/src/state/manager.ts:194-198]()

**Sources**: [packages/core/src/state/manager.ts:186-203]()

---

## Control Documents

The system uses "Control Documents" to guide the long-term direction and immediate focus of the AI agents.

| Method | Description |
|--------|-------------|
| `ensureControlDocuments` | Ensures `author_intent.md`, `current_focus.md`, and `style_guide.md` exist. |
| `loadControlDocuments` | Loads the content of the intent and focus files, returning them along with the runtime path. |

If these files are missing, `StateManager` generates them using default templates based on the book's language (English or Chinese). [packages/core/src/state/manager.ts:47-57]() It also injects a "Writing Methodology" section into the `style_guide.md` if it is missing. [packages/core/src/state/manager.ts:59-70]()

**Sources**: [packages/core/src/state/manager.ts:13-88]()

---

## Book Locking Mechanism

The `StateManager` implements a file-based lock to prevent concurrent writes to the same book, supporting same-process and cross-process stale lock detection.

```typescript
async acquireBookLock(bookId: string): Promise<() => Promise<void>>
```

**Locking Logic:**
1. **Creation**: Attempts to create `.write.lock` with `wx` (exclusive create) flag. [packages/core/src/state/manager.ts:104]()
2. **Stale Detection**: If the file exists, it reads the PID. If the process is no longer alive (`ESRCH`), or if the PID matches the current process but the book isn't in `activeWrites`, it unlinks the stale lock and retries. [packages/core/src/state/manager.ts:117-124]()
3. **Release**: Returns an async function that unlinks the lock file and removes the book from the `activeWrites` set. [packages/core/src/state/manager.ts:133-140]()

**Sources**: [packages/core/src/state/manager.ts:100-161]()

---

## Chapter Index and Progress

The chapter index (`chapters/index.json`) tracks `ChapterMeta` objects.

| Method | Description |
|--------|-------------|
| `loadChapterIndex` | Reads the metadata array for all chapters. |
| `saveChapterIndex` | Persists the chapter metadata array. |
| `getNextChapterNumber` | Determines the next chapter by checking the index and verifying against "durable story progress". |

`getNextChapterNumber` is designed to be resilient; if the JSON index lags behind the actual `.md` files in the `chapters/` directory, it uses `resolveDurableStoryProgress` to find the true head by scanning the file system. [packages/core/src/state/manager.ts:245-251]()

**Sources**: [packages/core/src/state/manager.ts:213-264](), [packages/core/src/state/state-bootstrap.ts:5-5]()

---

## Structured State & Repair Pipeline

InkOS maintains a dual-state system: human-readable Markdown truth files and machine-optimized JSON projections in the `state/` directory.

### Bootstrap and Repair
The `bootstrapStructuredStateFromMarkdown` pipeline is used to synchronize these two worlds. It is triggered via `ensureRuntimeState`.

**State Synchronization Flow**
```mermaid
graph TD
    Start["ensureRuntimeState(bookId)"] --> Call["bootstrapStructuredStateFromMarkdown"]
    Call --> LoadMD["Load Markdown Truth Files<br/>(current_state.md, etc.)"]
    LoadMD --> Parse["Parse Markdown to JSON Objects<br/>(utils/story-markdown.ts)"]
    Parse --> Sync["Compare with existing state/*.json"]
    Sync --> Write["Update state/*.json & manifest.json"]
    
    subgraph "Parsing Logic"
        P1["parseCurrentStateFacts"]
        P2["parsePendingHooksMarkdown"]
        P3["parseChapterSummariesMarkdown"]
    end
```

**Key Functions:**
- `bootstrapStructuredStateFromMarkdown`: Synchronizes Markdown to JSON, preserving existing JSON if valid. [packages/core/src/state/state-bootstrap.ts:47-125]()
- `rewriteStructuredStateFromMarkdown`: Forcefully overwrites JSON projections from Markdown sources (used during state repair or rollback). [packages/core/src/state/state-bootstrap.ts:127-176]()

**Sources**: [packages/core/src/state/manager.ts:205-211](), [packages/core/src/state/state-bootstrap.ts:47-176]()

---

## Snapshot and Rollback

Snapshots allow the system to revert the narrative state to a specific chapter point.

### snapshotState
Copies the current Markdown truth files into `story/snapshots/<chapterNumber>/`. [packages/core/src/state/manager.ts:274-285]()

### rollbackToChapter
A destructive operation that reverts the book to a previous state:
1. Deletes chapter files newer than the target. [packages/core/src/state/manager.ts:294-308]()
2. Trims the `chapters/index.json`. [packages/core/src/state/manager.ts:310-311]()
3. Restores Markdown truth files from the snapshot. [packages/core/src/state/manager.ts:313-318]()
4. **Crucially**: Calls `rewriteStructuredStateFromMarkdown` to force the JSON projections to match the restored Markdown. [packages/core/src/state/manager.ts:320-323]()

**Sources**: [packages/core/src/state/manager.ts:266-330]()

---

## Mapping: Code Entities to Narrative Space

The following diagram bridges the high-level narrative concepts to the specific code entities in the State Manager API.

**Narrative-to-Code Association**
```mermaid
graph LR
    subgraph "Narrative Space"
        Progress["Story Progress"]
        Continuity["Narrative Continuity"]
        History["Plot History"]
        Lock["Author Lock"]
    end

    subgraph "Code Entity Space (StateManager)"
        Progress -->|"getNextChapterNumber()"| Durable["resolveDurableStoryProgress"]
        Continuity -->|"ensureRuntimeState()"| Bootstrap["bootstrapStructuredStateFromMarkdown"]
        History -->|"snapshotState()"| SnapDir["story/snapshots/"]
        Lock -->|"acquireBookLock()"| LockFile[".write.lock"]
    end

    subgraph "Persistence"
        Bootstrap --> JSON["state/*.json"]
        SnapDir --> MD["*.md"]
    end
```

**Sources**: [packages/core/src/state/manager.ts:100-141](), [packages/core/src/state/manager.ts:205-211](), [packages/core/src/state/manager.ts:266-285]()

---

## API Summary Table

| Method | Parameters | Primary Responsibility |
|--------|------------|------------------------|
| `acquireBookLock` | `bookId` | Prevents race conditions during writing. |
| `getNextChapterNumber` | `bookId` | Calculates the next chapter, resilient to index drift. |
| `snapshotState` | `bookId, chapterNumber` | Archives Markdown truth files for future rollbacks. |
| `rollbackToChapter` | `bookId, chapterNumber` | Reverts file system and structured state to a snapshot. |
| `ensureControlDocuments` | `bookId, [intent]` | Bootstraps `author_intent.md` and `current_focus.md`. |
| `ensureRuntimeState` | `bookId` | Runs the repair pipeline to sync JSON state with Markdown. |
| `loadBookConfig` | `bookId` | Retrieves metadata from `book.json`. |
| `loadProjectConfig` | - | Retrieves project settings from `inkos.json`. |

**Sources**: [packages/core/src/state/manager.ts:1-358]()

---

# Page: Chapter Snapshots & Rewriting

# Chapter Snapshots & Rewriting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/core/src/__tests__/consolidator.test.ts
- packages/core/src/__tests__/edit-controller.test.ts
- packages/core/src/__tests__/phase7-hotfix.test.ts
- packages/core/src/__tests__/pipeline-runner.test.ts
- packages/core/src/__tests__/state-manager.test.ts
- packages/core/src/__tests__/writer.test.ts
- packages/core/src/agents/architect.ts
- packages/core/src/agents/consolidator.ts
- packages/core/src/agents/continuity.ts
- packages/core/src/agents/reviser.ts
- packages/core/src/agents/writer.ts
- packages/core/src/interaction/edit-controller.ts
- packages/core/src/models/book.ts
- packages/core/src/pipeline/runner.ts
- packages/core/src/state/manager.ts
- packages/core/src/utils/hook-arbiter.ts
- packages/core/src/utils/hook-promotion.ts
- packages/core/src/utils/narrative-control.ts
- packages/studio/src/pages/ProjectSettings.tsx

</details>



This page explains the snapshot system that enables state restoration and chapter rewriting in InkOS. Snapshots preserve the complete narrative state at the end of each chapter, allowing any chapter to be regenerated or repaired without continuity errors.

For information about the truth files that are snapshotted, see [packages/core/src/state/runtime-state-store.ts:40-41](). For general state persistence APIs, see [packages/core/src/state/manager.ts:7-141]().

---

## Purpose and Scope

The snapshot system solves the problem of iterative novel production: how to rewrite a chapter or recover from a corrupted state without breaking long-term continuity. When a chapter is rewritten, the world state must reflect the conditions *before* that chapter was originally written.

**Key Capabilities:**
- **Automatic State Preservation:** Captures truth files after every successful write or revision [packages/core/src/pipeline/runner.ts:51-53]().
- **Point-in-time Restoration:** Rollback to any chapter boundary via `rollbackToChapter` [packages/core/src/state/manager.ts:136-171]().
- **State-Degraded Recovery:** Detection and repair of inconsistent narrative states via retry loops [packages/core/src/pipeline/chapter-state-recovery.ts:47-50]().
- **Volume Consolidation:** Compression of long-book context via the `ConsolidatorAgent` and hook promotion rules [packages/core/src/agents/consolidator.ts:1-20]().

---

## Snapshot Creation & Restoration

### Snapshot Lifecycle

Snapshots are created automatically after every chapter write or revision. The `StateManager.snapshotState()` method duplicates the seven canonical truth files into a versioned directory within `story/snapshots/` [packages/core/src/state/manager.ts:115-134]().

```mermaid
sequenceDiagram
    participant Runner as "PipelineRunner"
    participant State as "StateManager"
    participant FS as "node:fs/promises"
    
    Runner->>State: "saveChapterIndex(bookId, chapters)"
    Runner->>State: "snapshotState(bookId, chapterNumber)"
    
    State->>FS: "mkdir(story/snapshots/{N})"
    
    loop "For each truth file"
        State->>FS: "copyFile(story/{file}.md, story/snapshots/{N}/{file}.md)"
    end
    
    State-->>Runner: "Snapshot complete"
```
**Sources:** [packages/core/src/state/manager.ts:115-134](), [packages/core/src/pipeline/runner.ts:51-53]()

### Restoration Mechanics

The `rollbackToChapter` function (and underlying `restoreState`) reverses this process. It is primarily used by the `write rewrite` command to roll back the "world" to a previous state by copying snapshot files back to the active `story/` directory [packages/core/src/state/manager.ts:136-171]().

| Feature | Implementation Detail |
|:---|:---|
| **Required Files** | `current_state`, `particle_ledger`, `pending_hooks` [packages/core/src/state/manager.ts:140-143]() |
| **Optional Files** | `chapter_summaries`, `subplot_board`, `emotional_arcs`, `character_matrix` [packages/core/src/state/manager.ts:155-163]() |
| **Compatibility** | Gracefully skips missing optional files from older versions [packages/core/src/state/manager.ts:165-169]() |

---

## Chapter Rewriting

### The `write rewrite` Workflow

The `write rewrite` command orchestrates a destructive rollback and regeneration. It identifies chapters by 4-digit padding and unlinks files before triggering a new generation cycle [packages/core/src/interaction/edit-controller.ts:87-94]().

```mermaid
flowchart TD
    Start["inkos write rewrite {N}"] --> Confirm["User Confirmation"]
    Confirm --> DeleteLater["Delete chapter N and all chapters > N"]
    DeleteLater --> TruncateIndex["Filter chapter index to < N"]
    TruncateIndex --> RestoreState["rollbackToChapter(N-1)"]
    RestoreState --> WriteNext["writeNextChapter()"]
    WriteNext --> End["Chapter N Regenerated"]
```

**Mechanics:**
1. **File Deletion:** The system unlinks chapter Markdown files and their associated metadata from the `chapters/` directory [packages/core/src/state/manager.ts:136-140]().
2. **Index Truncation:** Updates `chapters/index.json` to remove invalidated metadata rows [packages/core/src/state/manager.ts:59-91]().
3. **State Rollback:** If $N > 1$, it restores the snapshot from $N-1$ to ensure the `WriterAgent` sees the correct preceding context [packages/core/src/state/manager.ts:149-156]().

**Sources:** [packages/core/src/state/manager.ts:136-171](), [packages/core/src/interaction/edit-controller.ts:87-94]()

---

## State Validation & Recovery

InkOS uses a "fail-safe" state system. If the `WriterAgent` produces truth file updates that contradict the generated prose, the system enters a **state-degraded** status to prevent poisoning the narrative history [packages/core/src/pipeline/chapter-state-recovery.ts:47-50]().

### Validation Pipeline

The `StateValidatorAgent` compares the chapter text against the proposed state changes [packages/core/src/pipeline/runner.ts:17-17]().

```mermaid
graph LR
    subgraph "StateValidatorAgent"
        V["validate()"]
    end
    
    ChapterText["Chapter Content"] --> V
    OldState["Current State (Pre-write)"] --> V
    NewState["Proposed Delta"] --> V
    
    V --> Verdict{"Validation Result"}
    Verdict -->|FAIL| Recovery["retrySettlementAfterValidationFailure()"]
    Verdict -->|PASS| Persistence["persistChapterArtifacts()"]
```

**Recovery Logic:**
- **Retry Settlement:** The `WriterAgent.settleChapterState` is called with `allowReapply: true` and specific `validationFeedback` derived from the failure [packages/core/src/pipeline/chapter-state-recovery.ts:49-50]().
- **Degradation:** If retry fails, the system preserves the prose but marks the chapter as `state-degraded`, alerting the user that the truth files may be out of sync [packages/core/src/pipeline/chapter-state-recovery.ts:47-48]().

**Sources:** [packages/core/src/pipeline/chapter-state-recovery.ts:47-50](), [packages/core/src/pipeline/runner.ts:17-53]()

---

## Repairing State

When a chapter is in a `state-degraded` status, the user can trigger `write repair-state`. This uses the `bootstrapStructuredStateFromMarkdown` pipeline to re-synchronize JSON projections with the Markdown truth files [packages/core/src/state/manager.ts:5-5]().

**Key Functions:**
- `rewriteStructuredStateFromMarkdown`: Triggers a full reconstruction of the state from Markdown files [packages/core/src/pipeline/runner.ts:43-43]().
- `resolveDurableStoryProgress`: Scans the filesystem to find the actual last valid chapter when the index is corrupted [packages/core/src/state/state-bootstrap.ts:5-5]().

---

## Long-Book Consolidation

As books grow, the `chapter_summaries.md` file becomes too large for LLM context windows. The `ConsolidatorAgent` manages this by compressing older chapters into volume-level summaries [packages/core/src/agents/consolidator.ts:1-20]().

### Consolidation Process

1. **Boundary Detection:** `parseVolumeBoundaries` identifies chapter ranges for completed volumes using `volume_map.md` [packages/core/src/agents/architect.ts:11-12]().
2. **LLM Compression:** Chapter-by-chapter rows are compressed into a single coherent paragraph [packages/core/src/agents/consolidator.ts:1-20]().
3. **Hook Promotion:** Runs promotion logic to ensure only active or "core" hooks remain in the primary ledger [packages/core/src/utils/hook-promotion.ts:8-13]().

### Hook Promotion Rules
A hook is *promoted* into the ledger only if it meets specific criteria defined in `shouldPromoteHook` [packages/core/src/utils/hook-promotion.ts:8-13]():
- **Core Hook**: Explicitly marked as vital to the plot.
- **Advanced Count**: The hook has been progressed multiple times.
- **Cross Volume**: Spans across volume boundaries.
- **Dependency**: Required for future planned events.

```mermaid
graph TD
    Outline["volume_map.md"] --> Boundaries["parseVolumeBoundaries()"]
    Summaries["chapter_summaries.md"] --> Comp["ConsolidatorAgent"]
    
    Boundaries --> Check["Is Volume Completed?"]
    Check -->|Yes| Comp
    Comp --> Save["volume_summaries.md"]
    Save --> Promo["Hook Promotion Logic"]
```

**Sources:** [packages/core/src/agents/consolidator.ts:1-20](), [packages/core/src/utils/hook-promotion.ts:8-13](), [packages/core/src/agents/architect.ts:11-12]()

---

# Page: AIGC Detection & Style

# AIGC Detection & Style

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/cli/src/commands/detect.ts
- packages/core/src/__tests__/ai-tells.test.ts
- packages/core/src/__tests__/detection-insights.test.ts
- packages/core/src/__tests__/detector.test.ts
- packages/core/src/__tests__/sensitive-words.test.ts
- packages/core/src/__tests__/style-analyzer.test.ts
- packages/core/src/__tests__/webhook.test.ts
- packages/core/src/agents/ai-tells.ts
- packages/core/src/agents/sensitive-words.ts
- packages/core/src/agents/style-analyzer.ts

</details>



This page documents the InkOS systems for identifying AI-generated content (AIGC) markers and mimicking human writing styles. The system operates through two complementary mechanisms: **AIGC detection** (identifying AI writing characteristics) and **style profiling** (extracting and applying reference text patterns).

These systems implement a detect-and-mitigate cycle that reduces AI text fingerprints through rule-based heuristics, external API verification, and statistical style targets.

For detailed technical implementation, see the following child pages:
- **[AIGC Detection System](#8.1)** — Detailed documentation on rule-based heuristics (`ai-tells.ts`), external API integration (GPTZero/Originality), and the detection-runner pipeline.
- **[Style Profile System](#8.2)** — Detailed documentation on style analysis (`analyzeStyle`), rhetorical pattern extraction, and applying profiles to the Writer agent.

---

## System Overview

The AIGC detection and style systems bridge the gap between raw LLM output and human-like prose by analyzing structural patterns and linguistic fingerprints.

### Component Architecture

The following diagram illustrates how the detection and style components interact with the core writing pipeline and external services.

```mermaid
graph TB
    subgraph "CLI & Commands"
        DetectCmd["detect command<br/>packages/cli/src/commands/detect.ts"]
        StyleCmd["style-analyzer tests<br/>packages/core/src/__tests__/style-analyzer.test.ts"]
    end
    
    subgraph "Core Detection Logic"
        AITells["analyzeAITells()<br/>packages/core/src/agents/ai-tells.ts"]
        SensitiveWords["analyzeSensitiveWords()<br/>packages/core/src/agents/sensitive-words.ts"]
        DetectorAgent["detectAIContent()<br/>packages/core/src/__tests__/detector.test.ts"]
    end
    
    subgraph "Style & Analytics"
        StyleAnalyzer["analyzeStyle()<br/>packages/core/src/agents/style-analyzer.ts"]
        Insights["analyzeDetectionInsights()<br/>packages/core/src/__tests__/detection-insights.test.ts"]
    end
    
    subgraph "Data & State"
        History["detection_history.json"]
        StyleProfile["StyleProfile Object"]
        ProjectConfig["DetectionConfig"]
    end

    DetectCmd --> DetectorAgent
    DetectCmd --> Insights
    
    DetectorAgent --> AITells
    DetectorAgent --> SensitiveWords
    
    StyleCmd --> StyleAnalyzer
    StyleAnalyzer --> StyleProfile
    
    Insights --> History
    ProjectConfig --> DetectorAgent
```

**Sources:** [packages/cli/src/commands/detect.ts:13-18](), [packages/core/src/agents/ai-tells.ts:38-39](), [packages/core/src/agents/sensitive-words.ts:69-73](), [packages/core/src/__tests__/detection-insights.test.ts:5-12]()

---

## AIGC Detection System

The detection system uses a multi-layered approach to evaluate content quality and AI probability. For details, see [AIGC Detection System](#8.1).

### Rule-Based Heuristics (AI-Tells)
The system identifies structural "tells" common in AI-generated text without requiring an LLM call. This includes:
*   **Paragraph Uniformity**: Detecting unnaturally consistent paragraph lengths via coefficient of variation [packages/core/src/agents/ai-tells.ts:49-69]().
*   **Hedge Word Density**: Monitoring "filler" words like "似乎" (seems) or "maybe" that make prose sound tentative [packages/core/src/agents/ai-tells.ts:71-93]().
*   **Formulaic Transitions**: Flagging repetitive use of transition words like "然而" (however) or "nevertheless" [packages/core/src/agents/ai-tells.ts:95-121]().
*   **List-Like Structure**: Identifying consecutive sentences with identical opening patterns (e.g., multiple sentences starting with "He...") [packages/core/src/agents/ai-tells.ts:123-158]().

### Sensitive Word Filtering
A dedicated module scans for prohibited or restricted terms in Chinese web novel contexts, categorizing them into political (block), sexual (warn), and extreme violence (warn) [packages/core/src/agents/sensitive-words.ts:23-63](). It returns `AuditIssue` objects that are merged into the main audit pipeline [packages/core/src/agents/sensitive-words.ts:69-75]().

### External API Integration
InkOS supports integration with professional detection services including GPTZero, Originality.ai, and custom API endpoints [packages/core/src/__tests__/detector.test.ts:47-75]().

**Sources:** [packages/core/src/agents/ai-tells.ts:1-9](), [packages/core/src/agents/sensitive-words.ts:1-6](), [packages/core/src/__tests__/detector.test.ts:13-21]()

---

## Style Profile System

Style profiles allow the system to mimic specific authors or genres by extracting a "fingerprint" from reference text. For details, see [Style Profile System](#8.2).

### Style Analysis
The `analyzeStyle` function processes reference text to calculate statistical markers:
*   **Sentence & Paragraph Statistics**: Average lengths and standard deviations to capture rhythm [packages/core/src/__tests__/style-analyzer.test.ts:13-24]().
*   **Vocabulary Diversity**: Type-token ratios (TTR) to measure lexical richness [packages/core/src/__tests__/style-analyzer.test.ts:26-30]().
*   **Top Patterns**: Repeated sentence openings and rhetorical structures like similes or rhetorical questions [packages/core/src/agents/style-analyzer.ts:81-103]().

### Application in Writing
The extracted `StyleProfile` includes `avgSentenceLength`, `vocabularyDiversity`, and `rhetoricalFeatures` [packages/core/src/agents/style-analyzer.ts:105-116](). Once a profile is generated, it is used to constrain the Writer agent, ensuring the output matches the target pacing and vocabulary complexity of the reference text.

**Sources:** [packages/core/src/agents/style-analyzer.ts:2-3](), [packages/core/src/__tests__/style-analyzer.test.ts:4-11]()

---

## Detection Insights & Analytics

InkOS tracks the evolution of a book's "AI score" over time. The `analyzeDetectionInsights` utility processes `DetectionHistoryEntry` objects to provide project-wide quality metrics.

### Key Metrics
*   **Score Trends**: Calculates average original vs. final scores after rewrites [packages/core/src/__tests__/detection-insights.test.ts:48-58]().
*   **Rewrite Effectiveness**: Tracks how many rewrite attempts were required to reach the passing threshold [packages/core/src/__tests__/detection-insights.test.ts:27-46]().
*   **Pass Rates**: Aggregates the percentage of chapters that successfully passed detection [packages/cli/src/commands/detect.ts:50-56]().

### Detection History Flow

```mermaid
graph LR
    subgraph "Content Generation"
        Writer["Writer Agent"] --> Chapter["Chapter Content"]
    end

    subgraph "Detection Pipeline"
        Chapter --> Detect["detectChapter()"]
        Detect --> Provider["GPTZero / Custom / Rules"]
        Provider --> Result["Detection Result"]
    end

    subgraph "Persistence & Analytics"
        Result --> History["detection_history.json"]
        History --> Stats["analyzeDetectionInsights()"]
        Stats --> CLI["inkos detect --stats"]
    end
```

**Sources:** [packages/cli/src/commands/detect.ts:44-64](), [packages/core/src/__tests__/detection-insights.test.ts:14-25]()

---

# Page: AIGC Detection System

# AIGC Detection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/cli/src/commands/detect.ts
- packages/core/src/__tests__/ai-tells.test.ts
- packages/core/src/__tests__/chapter-analyzer.test.ts
- packages/core/src/__tests__/continuity.test.ts
- packages/core/src/__tests__/detection-insights.test.ts
- packages/core/src/__tests__/detector.test.ts
- packages/core/src/__tests__/polisher.test.ts
- packages/core/src/__tests__/reviser.test.ts
- packages/core/src/__tests__/sensitive-words.test.ts
- packages/core/src/__tests__/style-analyzer.test.ts
- packages/core/src/__tests__/webhook.test.ts
- packages/core/src/agents/ai-tells.ts
- packages/core/src/agents/chapter-analyzer.ts
- packages/core/src/agents/sensitive-words.ts
- packages/core/src/agents/style-analyzer.ts

</details>



## Purpose and Scope

The AIGC Detection System identifies AI-generated content (AIGC) characteristics in drafted chapters through a multi-layered approach: deterministic rule-based heuristics, structural pattern analysis, and external ML-based API integration. This system enables InkOS to measure and reduce "AI fingerprints" in generated prose, ensuring high-quality narrative flow that mimics human-like variation.

This page documents the detection architecture, the rule-based engines in `ai-tells.ts` and `sensitive-words.ts`, the external integration via the `detectChapter` pipeline, and the historical tracking used for analytics.

Sources: [packages/core/src/agents/ai-tells.ts:1-9](), [packages/core/src/agents/sensitive-words.ts:1-6]()

---

## Detection Architecture

InkOS implements a tiered detection architecture that moves from low-cost deterministic checks to high-cost external validation.

### System Component Map

The following diagram maps the logical detection flow to specific code entities within the `packages/core` and `packages/cli` spaces.

**Detection System Entity Map**

```mermaid
graph TB
    subgraph "CLI Entry (packages/cli)"
        DetectCmd["commands/detect.ts<br/>detectCommand"]
    end
    
    subgraph "Core Logic (packages/core/src)"
        subgraph "Rule Engines (deterministic)"
            AITells["agents/ai-tells.ts<br/>analyzeAITells()"]
            Sensitive["agents/sensitive-words.ts<br/>analyzeSensitiveWords()"]
        end
        
        subgraph "External Integration"
            Detector["detector.ts<br/>detectChapter()"]
        end
        
        subgraph "Pipeline & Persistence"
            History["detection_history.json"]
            Insights["agents/detection-insights.ts<br/>analyzeDetectionInsights()"]
        end
    end

    DetectCmd --> Detector
    Detector --> AITells
    Detector --> Sensitive
    Detector --> History
    DetectCmd --> Insights
    Insights --> History
    
    AITells -->|"AITellIssue"| AuditIssue["AuditIssue"]
    Sensitive -->|"SensitiveWordResult"| AuditIssue
```

Sources: [packages/core/src/agents/ai-tells.ts:38-161](), [packages/core/src/agents/sensitive-words.ts:69-122](), [packages/cli/src/commands/detect.ts:13-20](), [packages/cli/src/commands/detect.ts:45-46]()

---

## Rule-Based AI-Tell Detection

The `analyzeAITells` function performs structural analysis without LLM calls. It targets specific patterns common in AI-generated Chinese and English text, categorized into dimensions.

### Detection Dimensions

| Dimension | Category | Logic / Threshold | File Reference |
|-----------|----------|-------------------|----------------|
| **Dim 20** | Paragraph Uniformity | CV (Coefficient of Variation) < 0.15. Flags paragraphs with identical lengths. | [packages/core/src/agents/ai-tells.ts:48-69]() |
| **Dim 21** | Hedge Word Density | Density > 3 per 1k chars. Targets "似乎", "可能" (ZH) or "seems", "maybe" (EN). | [packages/core/src/agents/ai-tells.ts:71-93]() |
| **Dim 22** | Formulaic Transitions | Repetition of "然而", "另一方面" (ZH) or "however", "meanwhile" (EN) ≥ 3 times. | [packages/core/src/agents/ai-tells.ts:95-122]() |
| **Dim 23** | List-like Structure | ≥ 3 consecutive sentences starting with the same 2-char prefix or first word. | [packages/core/src/agents/ai-tells.ts:123-159]() |

Sources: [packages/core/src/agents/ai-tells.ts:24-32](), [packages/core/src/agents/ai-tells.ts:38-161]()

---

## Sensitive Word Detection

The `analyzeSensitiveWords` function performs rule-based detection of politically sensitive, sexually explicit, and extremely violent terms. It is used during the audit pipeline to flag content that might trigger platform moderation.

### Word Categories and Severity

The module defines several categories of sensitive words, each with a designated severity:

*   **Political Terms**: `POLITICAL_WORDS` are assigned a `"block"` severity, leading to `"critical"` audit issues. [packages/core/src/agents/sensitive-words.ts:24-35]()
*   **Sexual Terms**: `SEXUAL_WORDS` are assigned a `"warn"` severity, leading to `"warning"` audit issues. [packages/core/src/agents/sensitive-words.ts:38-44]()
*   **Extreme Violence**: `VIOLENCE_EXTREME` are assigned a `"warn"` severity, leading to `"warning"` audit issues. [packages/core/src/agents/sensitive-words.ts:47-50]()
*   **Custom Words**: Users can provide `customWords` which are treated with `"warn"` severity. [packages/core/src/agents/sensitive-words.ts:103-119]()

The system uses `scanWords` [packages/core/src/agents/sensitive-words.ts:124-138]() to perform global regex matching across the chapter content.

Sources: [packages/core/src/agents/sensitive-words.ts:59-63](), [packages/core/src/agents/sensitive-words.ts:69-122]()

---

## External API Integration

The `detectChapter` function provides a standardized interface for external ML detectors such as GPTZero or Originality.AI.

### Supported Providers
The system supports multiple providers configured via `inkos.json`. When a detection is run, the score is compared against a `threshold` (e.g., 0.5) to determine if the chapter "passes" the AIGC check.

**Detection Workflow**
```mermaid
sequenceDiagram
    participant CLI as detect.ts
    participant Core as detector.ts (detectChapter)
    participant Rules as ai-tells.ts
    participant Ext as External API (GPTZero/Originality)

    CLI->>Core: detectChapter(config, content, chapterNum)
    Core->>Rules: analyzeAITells(content, lang)
    Rules-->>Core: AITellIssue[]
    Core->>Ext: POST /detect (API Key)
    Ext-->>Core: { score: 0.85 }
    Core->>Core: Compare score vs threshold
    Core-->>CLI: { chapterNumber, score, passed, issues }
```

Sources: [packages/cli/src/commands/detect.ts:73-74](), [packages/cli/src/commands/detect.ts:83-84]()

---

## Detection Insights & Analytics

InkOS tracks the evolution of AI scores to prevent "model drift" or "style degradation" over long books.

### Persistence: `detection_history.json`
Every run of the `detect` command or automated pipeline check appends data to `detection_history.json` in the book's root directory. This file tracks:
*   `originalScore`: The score before any automated rewrites.
*   `finalScore`: The score after `anti-detect` revision loops.
*   `rewriteAttempts`: Number of times the `ReviserAgent` was invoked to lower the score.

### Analytics Engine
The `analyzeDetectionInsights` function processes historical data to generate aggregate metrics used by the `detect --stats` command.

**Analytics Metrics**
| Metric | Implementation Logic |
|--------|----------------------|
| **Pass Rate** | Percentage of chapters where `finalScore < threshold`. |
| **Avg Reduction** | `avg(originalScore - finalScore)`. |
| **Chapter Breakdown** | Detailed log of score transitions per chapter. |

Sources: [packages/cli/src/commands/detect.ts:44-64](), [packages/core/src/agents/chapter-analyzer.ts:37-42]()

---

## Style Profile Integration

The AIGC detection system is often used in tandem with the `StyleAnalyzerAgent`. While `ai-tells.ts` looks for AI signatures, the `analyzeStyle` function [packages/core/src/agents/style-analyzer.ts:30-116]() extracts human-like fingerprints such as:
*   **Sentence Length Variance**: Standard deviation of sentence lengths. [packages/core/src/agents/style-analyzer.ts:56-61]()
*   **Vocabulary Diversity**: Type-Token Ratio (TTR). [packages/core/src/agents/style-analyzer.ts:71-79]()
*   **Rhetorical Patterns**: Frequency of similes, rhetorical questions, and tricolons. [packages/core/src/agents/style-analyzer.ts:95-103]()

These metrics provide the `ReviserAgent` with concrete targets to "humanize" the prose during the `anti-detect` loop.

Sources: [packages/core/src/agents/style-analyzer.ts:8-24](), [packages/core/src/agents/style-analyzer.ts:30-34]()

---

# Page: Style Profile System

# Style Profile System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/cli/src/commands/audit.ts
- packages/cli/src/commands/detect.ts
- packages/cli/src/commands/draft.ts
- packages/cli/src/commands/import.ts
- packages/cli/src/commands/revise.ts
- packages/cli/src/commands/style.ts
- packages/cli/src/index.ts
- packages/core/src/__tests__/ai-tells.test.ts
- packages/core/src/__tests__/detection-insights.test.ts
- packages/core/src/__tests__/detector.test.ts
- packages/core/src/__tests__/sensitive-words.test.ts
- packages/core/src/__tests__/style-analyzer.test.ts
- packages/core/src/__tests__/webhook.test.ts
- packages/core/src/agents/ai-tells.ts
- packages/core/src/agents/sensitive-words.ts
- packages/core/src/agents/style-analyzer.ts

</details>



The Style Profile System extracts statistical writing patterns from reference texts and injects them into the Writer agent's prompts to reduce AI-generated content (AIGC) characteristics. By matching the sentence length distribution, vocabulary diversity, and rhetorical patterns of human-written samples, the system produces prose that aligns with specific authorial styles and is harder to detect as AI-generated.

For rule-based AIGC detection features, see [AIGC Detection System (8.1)]().

---

## Overview

The style profile system operates on a principle of statistical fingerprinting. It analyzes reference text to extract quantifiable writing patterns (sentence length mean and variance, paragraph structure, lexical diversity, common sentence patterns), stores these metrics as a JSON profile, and instructs the Writer agent to match these characteristics during chapter generation.

### Key Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `analyzeStyle` | [packages/core/src/agents/style-analyzer.ts:30-34]() | Core logic for extracting metrics from text (supports Chinese and English) |
| `StyleProfile` | [packages/core/src/models/style-profile.ts]() | Interface definition for persistent statistical metrics |
| `analyzeAITells` | [packages/core/src/agents/ai-tells.ts:38-42]() | Rule-based detection of AI structural patterns (uniformity, hedge words) |
| `analyzeSensitiveWords` | [packages/core/src/agents/sensitive-words.ts:69-73]() | Scans for political, sexual, or violent terms in prose |
| `styleCommand` | [packages/cli/src/commands/style.ts:7-8]() | CLI entry point for style analysis and book-level import |

**Sources:** [packages/core/src/agents/style-analyzer.ts:30-116](), [packages/core/src/agents/ai-tells.ts:38-161](), [packages/cli/src/commands/style.ts:7-100]()

---

## Style Profile Data Structure

The `StyleProfile` model (managed via the `analyzeStyle` function) stores statistical characteristics.

### Metric Definitions

| Metric | Type | Description | Purpose |
|--------|------|-------------|---------|
| `avgSentenceLength` | number | Mean character (ZH) or word (EN) count per sentence | Controls sentence brevity/verbosity |
| `sentenceLengthStdDev` | number | Standard deviation of sentence length | Ensures length variation matches reference |
| `avgParagraphLength` | number | Mean character (ZH) or word (EN) count per paragraph | Matches paragraph density |
| `paragraphLengthRange` | object | Min/Max paragraph length observed | Prevents uniform "blocky" AI paragraphs |
| `vocabularyDiversity` | number | Type-Token Ratio (TTR) approximation | Measures lexical richness |
| `topPatterns` | string[] | High-frequency sentence opening patterns | Guides syntactic style |
| `rhetoricalFeatures` | string[] | Frequency of specific rhetorical devices (similes, etc.) | Guides stylistic choices |

**Sources:** [packages/core/src/agents/style-analyzer.ts:105-115](), [packages/cli/src/commands/style.ts:25-36]()

---

## Style Analysis and Import Workflow

The system bridges natural language reference text into a structured profile used by writing agents.

### Style Profile Lifecycle

```mermaid
flowchart TB
    RefText["Reference Text File<br/>(Human-written)"]
    StyleCLI["styleCommand<br/>(packages/cli/src/commands/style.ts)"]
    
    subgraph "Core Logic (packages/core)"
        Analyzer["analyzeStyle()<br/>(style-analyzer.ts)"]
        Sensitive["analyzeSensitiveWords()<br/>(sensitive-words.ts)"]
        AITells["analyzeAITells()<br/>(ai-tells.ts)"]
    end

    subgraph "Storage & State (Book Directory)"
        ProfileJSON["style_profile.json<br/>(Statistical)"]
        StyleGuide["style_guide.md<br/>(Qualitative)"]
        StateManager["StateManager.ts"]
    end

    Writer["WriterAgent.ts / PipelineRunner.ts"]
    
    RefText --> StyleCLI
    StyleCLI --> Analyzer
    StyleCLI -- "pipeline.generateStyleGuide()" --> StyleGuide
    
    Analyzer --> ProfileJSON
    ProfileJSON --> Writer
    StyleGuide --> Writer
    
    AITells -. "Used in Audit Phase" .-> Writer
    Sensitive -. "Used in Audit Phase" .-> Writer
```

**Sources:** [packages/core/src/agents/style-analyzer.ts:30-116](), [packages/cli/src/commands/style.ts:45-79](), [packages/core/src/agents/ai-tells.ts:38-42]()

---

## Technical Implementation Details

### Rhetorical Pattern Extraction
The system uses language-specific regex to identify stylistic markers. For Chinese text, it looks for patterns like `比喻(像/如/仿佛)` and `排比` [packages/core/src/agents/style-analyzer.ts:9-16](). For English, it detects `simile (like/as if)`, `rhetorical question`, and `tricolon` [packages/core/src/agents/style-analyzer.ts:19-24]().

### Statistical Analysis
The `analyzeStyle` function calculates the Type-Token Ratio (TTR) differently based on language:
*   **English**: Based on lowercase word matches using `/[a-z0-9]+(?:'[a-z0-9]+)?/g` [packages/core/src/agents/style-analyzer.ts:73-75]().
*   **Chinese**: Based on unique character counts after stripping punctuation and whitespace [packages/core/src/agents/style-analyzer.ts:76-79]().

### Structural AI-Tell Detection
The `analyzeAITells` function identifies prose that "feels" like AI by checking:
1.  **Paragraph Uniformity**: Flags a coefficient of variation < 0.15 in paragraph lengths, suggesting unnaturally uniform sizing [packages/core/src/agents/ai-tells.ts:48-69]().
2.  **Hedge Density**: Flags excessive use of words like "似乎" or "perhaps" (> 3 per 1k characters) [packages/core/src/agents/ai-tells.ts:71-93]().
3.  **Formulaic Transitions**: Detects repetition of transition words like "然而" or "however" (3+ occurrences) [packages/core/src/agents/ai-tells.ts:95-122]().
4.  **List-like Structure**: Detects 3+ consecutive sentences starting with the same prefix pattern [packages/core/src/agents/ai-tells.ts:123-158]().

**Sources:** [packages/core/src/agents/style-analyzer.ts:9-103](), [packages/core/src/agents/ai-tells.ts:38-161]()

---

## CLI Commands and Operations

The `style` command group provides tools for both analysis and project-level integration.

### Style Analysis Sequence

```mermaid
sequenceDiagram
    participant CLI as styleCommand (import)
    participant Core as PipelineRunner
    participant SA as style-analyzer.ts
    participant LLM as LLM Provider
    participant FS as File System
    
    CLI->>SA: analyzeStyle(text, name)
    SA-->>CLI: StyleProfile
    CLI->>FS: Write story/style_profile.json
    
    CLI->>Core: generateStyleGuide(bookId, text)
    Core->>LLM: Analyze text for narrative voice
    LLM-->>Core: style_guide.md content
    Core->>FS: Write story/style_guide.md
    
    Note over CLI, FS: Style mimicry data now ready for Writer agent
```

**Sources:** [packages/cli/src/commands/style.ts:45-79](), [packages/core/src/agents/style-analyzer.ts:30-116]()

### Sensitive Word Filtering
The `analyzeSensitiveWords` function performs a rule-based scan (no LLM) to identify content risks before publication:
*   **Political terms**: Severity "block" (e.g., "习近平", "六四") [packages/core/src/agents/sensitive-words.ts:24-35]().
*   **Sexual terms**: Severity "warn" (e.g., "性交", "淫荡") [packages/core/src/agents/sensitive-words.ts:38-44]().
*   **Extreme violence**: Severity "warn" (e.g., "肢解", "开膛破肚") [packages/core/src/agents/sensitive-words.ts:47-50]().

**Sources:** [packages/core/src/agents/sensitive-words.ts:23-63]()

---

## Relationship to Other Style Components

InkOS maintains separate layers to ensure comprehensive mimicry:

1.  **`style_profile.json`**: Machine-extracted quantitative metrics (e.g., avg sentence length, TTR) [packages/cli/src/commands/style.ts:64-69]().
2.  **`style_guide.md`**: Qualitative style instructions (narrative voice, tone) generated by the `PipelineRunner` [packages/cli/src/commands/style.ts:77]().
3.  **Universal Writing Rules**: Constraints on AI marker words and common "AI-isms" found in `ai-tells.ts` [packages/core/src/agents/ai-tells.ts:24-32]().
4.  **Sensitive Word Filter**: Rule-based blocking of prohibited terms to ensure platform compliance [packages/core/src/agents/sensitive-words.ts:24-63]().

### Integration with De-AI-ification

The Style Profile System is a proactive defense. By forcing the LLM to adopt human-like sentence variance and paragraph structures, it avoids patterns flagged by the `analyzeAITells` audit function.

| AI Tell Pattern | Style Profile Countermeasure |
|-----------------|------------------------------|
| Paragraph uniformity (CV < 0.15) | `avgParagraphLength` and `paragraphLengthRange` targets |
| Formulaic transitions | `topPatterns` and `rhetoricalFeatures` guidance |
| Low lexical diversity | `vocabularyDiversity` (TTR) target |

**Sources:** [packages/core/src/agents/ai-tells.ts:48-158](), [packages/core/src/agents/style-analyzer.ts:105-115]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/cli/src/__tests__/interact-command.test.ts
- packages/cli/src/__tests__/tui-agent-session.test.ts
- packages/cli/src/commands/agent.ts
- packages/cli/src/commands/interact.ts
- packages/cli/src/tui/agent-input.ts
- packages/cli/src/tui/setup.ts
- packages/core/src/__tests__/agent-session.test.ts
- packages/core/src/__tests__/agent-system-prompt.test.ts
- packages/core/src/__tests__/agent-tools.test.ts
- packages/core/src/__tests__/interaction-models.test.ts
- packages/core/src/agent/agent-session.ts
- packages/core/src/agent/agent-system-prompt.ts
- packages/core/src/agent/agent-tools.ts
- packages/core/src/agent/index.ts
- packages/core/src/interaction/action-envelope.ts
- packages/core/src/interaction/session.ts

</details>



This page provides an overview of InkOS's advanced features designed for automation, integration, and narrative extensibility. These features enable InkOS to operate as a conversational agent, an autonomous background service, or a component in larger AI orchestration workflows.

For detailed configuration and usage of specific features, see:
- **Conversational control**: [Natural Language Agent Mode](#9.1)
- **Autonomous operation**: [Daemon Mode](#9.2)
- **Event notifications**: [Webhook System](#9.3)
- **Programmatic access**: [External Agent Integration](#9.4)
- **Derivative works**: [Fanfic & Spinoff Mode](#9.5)

---

## Overview of Advanced Features

InkOS provides five advanced feature categories that extend the core writing pipeline:

| Feature | Purpose | Primary Use Case |
|---------|---------|------------------|
| **Natural Language Agent Mode** | LLM-driven intent routing and tool-use | Conversational control, direct file editing, complex multi-step workflows |
| **Daemon Mode** | Background autonomous operation | Unattended production runs, scheduled writing via cron |
| **Webhook System** | Event-driven notifications | Monitoring, external workflow triggers, mobile alerts |
| **External Agent Integration** | Programmatic API access | Integration with AI platforms via `--json` and atomic tools |
| **Fanfic & Spinoff Mode** | Derivative narrative generation | Writing based on existing "Canon" (AU/OOC/CP) |

These features share a common foundation: the `agent/` and `interaction/` modules, which provide a unified runtime for the TUI, Studio, and CLI interfaces.

**Sources**: [packages/core/src/agent/agent-session.ts:65-100](), [packages/core/src/agent/agent-tools.ts:110-128]()

---

## Advanced Features Architecture

The following diagram illustrates how advanced features bridge the "Natural Language Space" to the "Code Entity Space" through the shared agent session and tool-use system.

### Agent Interaction & Tool Execution Flow
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserNL["User Input<br/>'Rewrite chapter 3'"]
        StudioChat["Studio Chat Panel<br/>packages/studio/src/components/ChatBar.tsx"]
        TUIChat["TUI Input Area<br/>packages/cli/src/tui/InkTuiApp.tsx"]
        AgentSession["runAgentSession()<br/>packages/core/src/agent/agent-session.ts"]
    end
    
    subgraph "Interaction Kernel & Tools"
        PromptBuilder["buildAgentSystemPrompt()<br/>agent-system-prompt.ts"]
        ToolRegistry["AgentTools Registry<br/>agent-tools.ts"]
        SubAgent["createSubAgentTool()<br/>agent-tools.ts"]
    end
    
    subgraph "Code Entity Space (Execution)"
        PipelineRunner["PipelineRunner<br/>packages/core/src/pipeline/runner.ts"]
        StateManager["StateManager<br/>packages/core/src/state/manager.ts"]
        Architect["ArchitectAgent<br/>packages/core/src/agents/architect.ts"]
    end
    
    UserNL --> AgentSession
    StudioChat --> AgentSession
    TUIChat --> AgentSession
    
    AgentSession --> PromptBuilder
    AgentSession --> ToolRegistry
    
    ToolRegistry -->|"sub_agent(agent='architect')"| SubAgent
    SubAgent --> Architect
    
    ToolRegistry -->|"write_truth_file"| StateManager
    ToolRegistry -->|"write_next"| PipelineRunner
    
    subgraph "Background Services"
        Daemon["Daemon Mode<br/>packages/cli/src/commands/daemon.ts"]
        Scheduler["Scheduler<br/>packages/core/src/pipeline/scheduler.ts"]
    end
    
    Daemon --> Scheduler
    Scheduler -->|"writeNextChapter()"| PipelineRunner
```

**Sources**: [packages/core/src/agent/agent-session.ts:18-41](), [packages/core/src/agent/agent-tools.ts:62-65](), [packages/cli/src/tui/agent-input.ts:52-74]()

---

## Natural Language & Tool-Use

The `AgentSession` manages conversational state and tool-use orchestration. It utilizes a system prompt generated by `buildAgentSystemPrompt` that adapts based on the `SessionKind` (e.g., `chat`, `book-create`, `edit`, `play`).

### Tool Mapping (LLM Capability to Code Entity)

| Tool Name | Code Function | Purpose |
|-----------|---------------|---------|
| `sub_agent` | `createSubAgentTool()` | Delegates to `architect`, `writer`, or `auditor` |
| `read` | `createReadTool()` | Reads files within `projectRoot` with safety guards |
| `write_truth_file` | `createWriteTruthFileTool()` | Updates canonical files like `story_bible.md` or role cards |
| `patch_chapter_text`| `createPatchChapterTextTool()`| Performs targeted fuzzy string replacement in chapters |
| `propose_action` | `createProposeActionTool()` | Generates UI confirmation cards for risky actions (e.g. `create_book`) |
| `research_web` | `createResearchWebTool()` | Performs web searches for world-building or fact-checking |

For details on the agent loop and tool definitions, see [Natural Language Agent Mode](#9.1).

**Sources**: [packages/core/src/agent/agent-tools.ts:107-138](), [packages/core/src/agent/agent-system-prompt.ts:34-63](), [packages/core/src/agent/agent-session.ts:18-39]()

---

## Background & Autonomous Operation

InkOS can operate as a background service. This initiates a `Scheduler` that manages multiple books, applying quality gates and enforcing writing limits.

### Daemon Lifecycle
```mermaid
sequenceDiagram
    participant CLI as packages/cli/src/commands/daemon.ts
    participant Sched as packages/core/src/pipeline/scheduler.ts
    participant Pipe as packages/core/src/pipeline/runner.ts
    participant State as packages/core/src/state/manager.ts

    CLI->>Sched: scheduler.start()
    loop Cron Interval (writeCron)
        Sched->>State: listBooks()
        Sched->>Pipe: writeNextChapter(bookId)
        alt Success
            Pipe-->>Sched: ChapterResult (ready-for-review)
            Sched->>CLI: onChapterComplete()
        else Degraded
            Pipe-->>Sched: ChapterResult (state-degraded)
            Sched->>CLI: onError("State repair required")
        end
    end
```

For details on cron patterns and quality gate configuration, see [Daemon Mode](#9.2).

**Sources**: [packages/core/src/interaction/session.ts:92-104](), [packages/cli/src/tui/agent-input.ts:11-37]()

---

## External Integration & Fanfic Mode

### External Agents
InkOS provides the `inkos interact --json` command and a dedicated `agent-mode` to allow external agents to drive the writing process. The `AgentSession` returns structured `AgentSessionResult` objects containing response text and full message history.

For integration patterns, see [External Agent Integration](#9.4).

### Fanfic & Spinoffs
The system supports specialized workflows for derivative works. The `propose_action` tool includes specific actions for `fanfic_init`, `continuation_import`, and `spinoff_create`, which configure the `Architect` to import canon from parent books.

| Action | Intent | Use Case |
|--------|--------|----------|
| `fanfic_init` | `fanfic_init` | Starting a story based on an existing IP |
| `continuation_import` | `continuation_import` | Resuming an existing story from external text |
| `spinoff_create` | `spinoff_create` | Creating side stories or "What-if" scenarios |

For details on canon importing and fanfic audit dimensions, see [Fanfic & Spinoff Mode](#9.5).

**Sources**: [packages/core/src/agent/agent-session.ts:102-109](), [packages/core/src/agent/agent-tools.ts:110-123](), [packages/core/src/agent/agent-system-prompt.ts:43-46]()

---

## Related Documentation

- [Natural Language Agent Mode](#9.1) — Agent system prompts, tool-use orchestration, and session persistence.
- [Daemon Mode](#9.2) — Background service management, cron scheduling, and autonomous writing cycles.
- [Webhook System](#9.3) — Event payloads, HMAC signing, and notification delivery.
- [External Agent Integration](#9.4) — Atomic commands, JSON flags, and OpenClaw Skill manifests.
- [Fanfic & Spinoff Mode](#9.5) — Canon importing, AU/OOC settings, and derivative work requirements.

---

# Page: Natural Language Agent Mode

# Natural Language Agent Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/cli/src/__tests__/interact-command.test.ts
- packages/cli/src/__tests__/tui-agent-session.test.ts
- packages/cli/src/commands/agent.ts
- packages/cli/src/commands/interact.ts
- packages/cli/src/tui/agent-input.ts
- packages/cli/src/tui/setup.ts
- packages/core/src/__tests__/agent-session.test.ts
- packages/core/src/__tests__/agent-system-prompt.test.ts
- packages/core/src/__tests__/agent-tools.test.ts
- packages/core/src/__tests__/interaction-models.test.ts
- packages/core/src/__tests__/interaction-runtime.test.ts
- packages/core/src/__tests__/interaction-tools.test.ts
- packages/core/src/__tests__/project-interaction.test.ts
- packages/core/src/agent/agent-session.ts
- packages/core/src/agent/agent-system-prompt.ts
- packages/core/src/agent/agent-tools.ts
- packages/core/src/agent/index.ts
- packages/core/src/interaction/action-envelope.ts
- packages/core/src/interaction/intents.ts
- packages/core/src/interaction/project-control.ts
- packages/core/src/interaction/project-tools.ts
- packages/core/src/interaction/runtime.ts
- packages/core/src/interaction/session.ts

</details>



This page documents the Natural Language Agent Mode, a conversational interface that allows users to interact with InkOS using high-level instructions. The system utilizes an LLM-driven tool-use loop to translate user intent into specific pipeline operations, state queries, and book management tasks.

---

## Overview

The Natural Language Agent Mode provides a unified entry point for book creation, ongoing writing management, and interactive fiction. It operates by maintaining a stateful conversation session and dynamically selecting from a suite of tools to fulfill user requests.

**Core Implementation**: [packages/core/src/agent/agent-session.ts:65-109]()
**Tool Definitions**: [packages/core/src/agent/agent-tools.ts:107-350]()
**System Prompt Logic**: [packages/core/src/agent/agent-system-prompt.ts:5-103]()

The agent mode supports several primary operational contexts via `SessionKind`:
1.  **General Chat**: Answering questions and proposing new production actions via `propose_action` [packages/core/src/agent/agent-system-prompt.ts:34-63]().
2.  **Book Creation**: Staging a long-form draft before invoking the `ArchitectAgent` [packages/core/src/agent/agent-system-prompt.ts:128-150]().
3.  **Writing/Editing**: Managing an active book using `sub_agent` delegation and file-system tools [packages/core/src/agent/agent-system-prompt.ts:19-26]().
4.  **Interactive Play**: Running and editing interactive fiction "Play" worlds [packages/core/src/agent/agent-tools.ts:20-22]().
5.  **Film/Scripting**: Specialized workflows for scripts, storyboards, and interactive film creation [packages/core/src/agent/agent-tools.ts:16-19]().

Sources: [packages/core/src/agent/agent-session.ts:65-109](), [packages/core/src/agent/agent-tools.ts:107-350](), [packages/core/src/agent/agent-system-prompt.ts:5-103]()

---

## System Architecture

The agent mode is built upon a shared interaction kernel that bridges natural language space to code entity space.

### Agent Mode Execution Flow

```mermaid
graph TD
    User["User Input (Text/Action)"] --> Session["runAgentSession<br/>(agent-session.ts)"]
    Session --> Prompt["buildAgentSystemPrompt<br/>(agent-system-prompt.ts)"]
    Session --> Context["createBookContextTransform<br/>(context-transform.ts)"]
    
    subgraph "Interaction Loop"
        Session --> Agent["pi-agent-core Agent"]
        Agent --> ToolCall["AgentTool Execution<br/>(agent-tools.ts)"]
        ToolCall --> Core["PipelineRunner / StateManager<br/>(Core Engine)"]
    end
    
    Context --> TruthFiles["Truth Files (Disk)"]
    Core --> TruthFiles
    Session --> Transcript["Session Transcript<br/>(session-transcript.ts)"]
```

Sources: [packages/core/src/agent/agent-session.ts:188-250](), [packages/core/src/agent/agent-tools.ts:62-65](), [packages/core/src/agent/agent-system-prompt.ts:5-10]()

### Context Transformation & Memory

The `createBookContextTransform` implements the agent's "long-term memory" by injecting relevant truth files into the conversation.

*   **Priority Injection**: Files like `story_bible.md`, `volume_outline.md`, and `current_focus.md` are prioritized [packages/core/src/interaction/project-tools.ts:21-37]().
*   **Structural Indexing**: Large files are summarized or indexed to manage the context window [packages/core/src/agent/agent-session.ts:17-18]().
*   **Truth File Safety**: The system enforces strict naming conventions via `assertSafeTruthFileName` to prevent path traversal or invalid file operations [packages/core/src/interaction/project-tools.ts:48-65]().

Sources: [packages/core/src/interaction/project-tools.ts:21-65](), [packages/core/src/agent/agent-session.ts:17-18]()

---

## Tool-Use Orchestration

The agent utilizes a specialized toolset to interact with the InkOS environment. These tools are defined in `agent-tools.ts` and wrapped for the LLM.

### Key Agent Tools

| Tool Name | Implementation | Purpose |
| :--- | :--- | :--- |
| `propose_action` | [packages/core/src/agent/agent-tools.ts:110-170]() | Generates a confirmation card for production tasks (create book, short run, play start). |
| `sub_agent` | [packages/core/src/agent/agent-tools.ts:232-260]() | Delegates tasks to specialized pipeline agents like `writer` or `architect`. |
| `write_truth_file`| [packages/core/src/agent/agent-tools.ts:300-320]() | Directly updates narrative state (Story Bible, Character Matrix). |
| `read` / `ls` | [packages/core/src/agent/agent-tools.ts:265-295]() | Allows the agent to inspect the book directory and list files. |
| `patch_chapter` | [packages/core/src/agent/agent-tools.ts:180-200]() | Performs precise text replacements in specific chapters using fuzzy matching. |
| `research_web` | [packages/core/src/agent/agent-tools.ts:25-26]() | Performs web searches for fact-checking and world-building reference. |

Sources: [packages/core/src/agent/agent-tools.ts:110-320](), [packages/core/src/agent/agent-tools.ts:25-26]()

### Tool Data Flow (Code Entity Bridge)

```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["'Change Lin Yue to Lin Yan'"]
    end

    subgraph "Agent Tooling"
        Tool["rename_entity<br/>(agent-tools.ts)"]
    end

    subgraph "Code Entity Space"
        Ctrl["executeEditTransaction<br/>(edit-controller.ts)"]
        SM["StateManager<br/>(state/manager.ts)"]
        Files["story_bible.md<br/>0001_Chapter.md"]
    end

    Input --> Tool
    Tool --> Ctrl
    Ctrl --> SM
    SM --> Files
```

Sources: [packages/core/src/agent/agent-tools.ts:97-109](), [packages/core/src/interaction/project-tools.ts:13-15](), [packages/core/src/state/manager.ts:10-20]()

---

## Agent Loop & Session Management

The `runAgentSession` function [packages/core/src/agent/agent-session.ts:188-250]() manages the lifecycle of an agent turn, including history restoration and caching.

### Session Lifecycle
1.  **Resolution**: The system resolves the `Model` and `PipelineRunner` based on the provided config [packages/core/src/agent/agent-session.ts:177-186]().
2.  **History Restoration**: Previous messages are loaded from the session transcript [packages/core/src/agent/agent-session.ts:46-51]().
3.  **Caching**: To reduce latency, `Agent` instances are cached for 5 minutes (`CACHE_TTL_MS`) per `sessionId` [packages/core/src/agent/agent-session.ts:134-138]().
4.  **Execution**: The agent runs a loop where it can call multiple tools sequentially before returning a final text response.
5.  **Persistence**: The resulting conversation and any side effects are committed to the session transcript [packages/core/src/agent/agent-session.ts:43-45]().

Sources: [packages/core/src/agent/agent-session.ts:134-186](), [packages/core/src/agent/agent-session.ts:188-250]()

---

## System Prompt Strategies

The agent's behavior is dynamically adjusted via `buildAgentSystemPrompt` [packages/core/src/agent/agent-system-prompt.ts:5-10]() based on the `SessionKind`.

### Mode Isolation Logic
*   **General Chat**: Instructed to answer questions directly but use `propose_action` for any production-heavy requests [packages/core/src/agent/agent-system-prompt.ts:34-63]().
*   **Book Creation**: Focuses on clarifying the "Story Core" (Title, Genre, Protagonist, Conflict). It is strictly forbidden from generating chapters until the user confirms via `propose_action` [packages/core/src/agent/agent-system-prompt.ts:128-150]().
*   **Skill Guidance**: Professional skills (e.g., `@open-world-play`) provide domain rules and prompt packs but do not grant execution authority [packages/core/src/agent/agent-system-prompt.ts:66-103]().

Sources: [packages/core/src/agent/agent-system-prompt.ts:34-150](), [packages/core/src/__tests__/agent-system-prompt.test.ts:5-128]()

---

## Interaction Runtime

While the Agent Mode provides a conversational wrapper, the underlying `runInteractionRequest` [packages/core/src/interaction/runtime.ts:4-5]() handles the deterministic execution of intents.

### Intent Execution Table

| Intent | Tool Function | Description |
| :--- | :--- | :--- |
| `write_next` | `writeNextChapter` | Triggers the full multi-agent writing pipeline [packages/core/src/interaction/runtime.ts:50](). |
| `create_book` | `createBook` | Initializes a new project directory and configuration [packages/core/src/interaction/runtime.ts:20-37](). |
| `write_truth` | `writeTruthFile` | Validates and writes content to a specific truth file [packages/core/src/interaction/runtime.ts:70](). |
| `rename_entity` | `renameEntity` | Performs a project-wide search and replace [packages/core/src/interaction/runtime.ts:63-67](). |
| `revise_chapter`| `reviseDraft` | Triggers a revision of an existing chapter draft [packages/core/src/interaction/runtime.ts:51](). |

Sources: [packages/core/src/interaction/runtime.ts:20-71](), [packages/core/src/__tests__/interaction-runtime.test.ts:24-210]()

---

# Page: Daemon Mode

# Daemon Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/cli/src/commands/book.ts
- packages/cli/src/commands/daemon.ts
- packages/cli/src/commands/export.ts
- packages/cli/src/commands/radar.ts
- packages/cli/src/commands/review.ts
- packages/cli/src/commands/status.ts
- packages/cli/src/commands/write.ts
- packages/cli/src/utils.ts
- packages/core/src/__tests__/scheduler.test.ts
- packages/core/src/pipeline/scheduler.ts

</details>



Daemon mode enables InkOS to run autonomously in the background, executing scheduled writing tasks and market intelligence scans without manual intervention. The daemon coordinates multiple books, applies quality gates to ensure output standards, and automatically retries failed chapters with adjusted parameters.

This page covers the background service architecture, the `Scheduler` system, and the autonomous quality control mechanisms.

## Purpose and Architecture

The daemon operates as a persistent background process that orchestrates the `PipelineRunner` on a schedule defined by cron patterns. Unlike interactive CLI commands, the daemon manages a lifecycle of recurring tasks, handling concurrency limits and failure recovery across an entire project.

**Daemon Component Interaction**

```mermaid
graph TB
    subgraph "CLI Space"
        UpCmd["inkos up"]
        DownCmd["inkos down"]
    end

    subgraph "Code Entity Space: @actalk/inkos-core"
        Scheduler["class Scheduler<br/>(pipeline/scheduler.ts)"]
        Runner["class PipelineRunner<br/>(pipeline/runner.ts)"]
        State["class StateManager<br/>(state/manager.js)"]
    end

    subgraph "Runtime Artifacts"
        PID["inkos.pid"]
        LOG["inkos.log"]
    end

    UpCmd -->|"instantiates"| Scheduler
    UpCmd -->|"writes"| PID
    DownCmd -->|"reads"| PID
    DownCmd -->|"sends SIGTERM"| Scheduler

    Scheduler -->|"triggers"| Runner
    Scheduler -->|"lists books"| State
    Runner -->|"appends"| LOG
```

Sources: [packages/cli/src/commands/daemon.ts:10-63](), [packages/core/src/pipeline/scheduler.ts:31-55]()

## The Scheduler

The `Scheduler` class is the heart of the daemon. It manages two primary recurring loops: the **Write Cycle** and the **Radar Scan**. It uses interval-based scheduling derived from cron strings provided in the configuration.

### Configuration Schema
The scheduler is configured via `SchedulerConfig`, which extends the standard `PipelineConfig`.

| Field | Description | Source |
|-------|-------------|--------|
| `radarCron` | Cron pattern for market intelligence scans. | [packages/core/src/pipeline/scheduler.ts:11-11]() |
| `writeCron` | Cron pattern for chapter generation cycles. | [packages/core/src/pipeline/scheduler.ts:12-12]() |
| `maxConcurrentBooks` | Limit on how many books are processed in one tick. | [packages/core/src/pipeline/scheduler.ts:13-13]() |
| `chaptersPerCycle` | Number of chapters to write per book per tick. | [packages/core/src/pipeline/scheduler.ts:14-14]() |
| `retryDelayMs` | Delay before retrying a failed audit/write. | [packages/core/src/pipeline/scheduler.ts:15-15]() |
| `maxChaptersPerDay` | Global hard cap on daily chapter production across all books. | [packages/core/src/pipeline/scheduler.ts:17-17]() |

Sources: [packages/core/src/pipeline/scheduler.ts:10-23]()

### Execution Flow
When `scheduler.start()` is called, it immediately triggers an initial write cycle via `triggerWriteCycle()` and then sets up `setInterval` timers for both tasks. To prevent overlapping executions, the scheduler tracks `writeCycleInFlight` and `radarScanInFlight` promises.

```mermaid
sequenceDiagram
    participant S as Scheduler
    participant ST as StateManager
    participant P as PipelineRunner

    S->>ST: listBooks()
    ST-->>S: [bookA, bookB, bookC]
    S->>S: Filter status == "active" || "outlining"
    S->>S: Apply maxConcurrentBooks
    
    par Book A
        S->>P: writeNextChapter("bookA")
        P-->>S: WriteChapterResult
    and Book B
        S->>P: writeNextChapter("bookB")
        P-->>S: WriteChapterResult
    end
    
    S->>S: recordChapterWritten() (daily count)
```

Sources: [packages/core/src/pipeline/scheduler.ts:57-89](), [packages/core/src/pipeline/scheduler.ts:103-131](), [packages/core/src/pipeline/scheduler.ts:172-195]()

## Quality Gates and Auto-Retry

The daemon implements a strict quality gate system. If a chapter fails an audit or results in a `state-degraded` status, the scheduler enters a retry loop rather than accepting the output.

### Handling Failures
The scheduler tracks `consecutiveFailures` per book. If a book exceeds the `pauseAfterConsecutiveFailures` threshold (defined in `QualityGates`), the book is automatically moved to an internal `pausedBooks` set to prevent wasting API tokens on persistent logical errors.

**Status Mapping:**
- **`ready-for-review`**: Chapter passed all gates; scheduler proceeds to the next chapter in the cycle if `chaptersPerCycle` > 1. [packages/cli/src/commands/daemon.ts:53-54]()
- **`state-degraded`**: The chapter was written but the narrative state (Truth Files) failed validation. The scheduler treats this as a failure and stops the batch for that book. [packages/core/src/__tests__/scheduler.test.ts:70-122]()
- **Audit Failure**: The `ContinuityAuditor` found critical issues. The scheduler will retry based on `maxAuditRetries`. [packages/core/src/pipeline/scheduler.ts:145-151]()

Sources: [packages/core/src/pipeline/scheduler.ts:40-46](), [packages/core/src/pipeline/scheduler.ts:145-151](), [packages/core/src/pipeline/scheduler.ts:209-225](), [packages/cli/src/commands/write.ts:63-70]()

### Cooldown and Limits
The scheduler enforces production limits to mimic human writing patterns and avoid platform detection:
- **`cooldownAfterChapterMs`**: A mandatory sleep period between chapters of the same book within a single cycle. [packages/core/src/pipeline/scheduler.ts:205-207]()
- **`isDailyCapReached()`**: Checks if the total chapters produced today across all books exceeds `maxChaptersPerDay`. [packages/core/src/pipeline/scheduler.ts:154-158]()

Sources: [packages/core/src/pipeline/scheduler.ts:154-158](), [packages/core/src/pipeline/scheduler.ts:205-207]()

## Lifecycle Management (Up/Down)

The CLI provides two commands to manage the daemon process: `inkos up` and `inkos down`.

### inkos up
1. **PID Check**: Looks for `inkos.pid` in the project root to prevent duplicate instances. [packages/cli/src/commands/daemon.ts:21-28]()
2. **Logging**: Redirects pipeline logs to `inkos.log` using a `WriteStream` passed to `buildPipelineConfig`. [packages/cli/src/commands/daemon.ts:40-44]()
3. **Signal Handling**: Listens for `SIGINT` and `SIGTERM` to perform a graceful shutdown via `scheduler.stop()`. [packages/cli/src/commands/daemon.ts:66-82]()
4. **Persistence**: The process remains alive using an empty `Promise` until interrupted. [packages/cli/src/commands/daemon.ts:88-88]()

Sources: [packages/cli/src/commands/daemon.ts:10-101](), [packages/cli/src/utils.ts:128-130]()

### inkos down
1. **PID Retrieval**: Reads the process ID from `inkos.pid`. [packages/cli/src/commands/daemon.ts:110-110]()
2. **Termination**: Sends a `SIGTERM` signal to the running daemon process using `process.kill`. [packages/cli/src/commands/daemon.ts:112-112]()
3. **Cleanup**: Deletes the `inkos.pid` file. [packages/cli/src/commands/daemon.ts:117-117]()

Sources: [packages/cli/src/commands/daemon.ts:103-121]()

## Market Intelligence (Radar)

The daemon automates market scanning via the `radarCron` schedule.
- **Trigger**: The `triggerRadarScan()` method calls `runRadarScan()`. [packages/core/src/pipeline/scheduler.ts:118-131]()
- **Execution**: Invokes the `PipelineRunner` to perform trend analysis and market research. [packages/cli/src/commands/radar.ts:23-23]()
- **Integration**: The results from these scans are typically stored in the state directory, which the planning agents consult during the writing process to ensure the narrative remains competitive and relevant. [packages/cli/src/utils.ts:155-156]()

Sources: [packages/core/src/pipeline/scheduler.ts:118-131](), [packages/cli/src/utils.ts:155-156](), [packages/cli/src/commands/radar.ts:7-60]()

---

# Page: Webhook System

# Webhook System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/cli/src/commands/detect.ts
- packages/core/src/__tests__/ai-tells.test.ts
- packages/core/src/__tests__/detection-insights.test.ts
- packages/core/src/__tests__/detector.test.ts
- packages/core/src/__tests__/sensitive-words.test.ts
- packages/core/src/__tests__/style-analyzer.test.ts
- packages/core/src/__tests__/webhook.test.ts
- packages/core/src/agents/ai-tells.ts
- packages/core/src/agents/sensitive-words.ts
- packages/core/src/agents/style-analyzer.ts

</details>



The webhook system provides HTTP-based event notifications for InkOS pipeline events. It enables external systems to receive real-time updates about chapter generation, audit results, and pipeline failures. This allows InkOS to integrate with monitoring dashboards, CI/CD pipelines, external agents, and custom notification services.

The core logic for dispatching these notifications resides in the `notify/` module, specifically within the `sendWebhook` function which handles payload serialization, event filtering, and HMAC signing.

---

## System Overview

InkOS sends HTTP POST requests to configured webhook URLs when specific pipeline events occur. Each request includes a JSON payload describing the event, an optional HMAC-SHA256 signature for verification, and event filtering to control which events trigger notifications.

### Data Flow and Code Entities

The following diagram bridges the conceptual notification flow to the specific code entities in `packages/core/src/notify/webhook.ts` and `packages/core/src/notify/dispatcher.ts`.

```mermaid
graph TB
    subgraph "Configuration Space"
        JSON["inkos.json"]
        WConfig["NotifyChannel [interface]"]
    end

    subgraph "Logic Space (dispatcher.ts & webhook.ts)"
        Dispatch["dispatchWebhookEvent [function]"]
        Trigger["sendWebhook [function]"]
        Filter["Event Filtering Logic"]
        HMAC["createHmac ('sha256')"]
        Fetch["global.fetch [POST]"]
    end

    subgraph "Data Space"
        Payload["WebhookPayload [interface]"]
        Event["WebhookEvent [type]"]
    end

    JSON -.->|"maps to"| WConfig
    WConfig --> Dispatch
    Dispatch --> Trigger
    Payload --> Trigger
    Event --> Payload

    Trigger --> Filter
    Filter -->|"if event included"| HMAC
    HMAC -->|"X-InkOS-Signature"| Fetch
    Fetch -->|"JSON Body"| External["External Endpoint"]
```

**Sources:** [packages/core/src/notify/webhook.ts:3-7](), [packages/core/src/notify/webhook.ts:9-16](), [packages/core/src/notify/webhook.ts:18-24](), [packages/core/src/notify/webhook.ts:26-58](), [packages/core/src/notify/dispatcher.ts:75-96]()

---

## Configuration

Webhooks are defined via the `NotifyChannel` interface. In a standard InkOS project, these settings are typically loaded from the `notify` array in `inkos.json`. While the system supports multiple channel types (Telegram, Feishu, WeChat Work), the `webhook` type is used for structured external integrations.

### NotifyChannel (Webhook) Configuration
The configuration object used for webhooks contains the following fields:

| Field | Type | Description |
|-------|------|-------------|
| `type` | `"webhook"` | Discriminator for the notification channel. |
| `url` | `string` | The target HTTP(S) endpoint. |
| `secret` | `string` | (Optional) Key used to generate the `X-InkOS-Signature`. |
| `events` | `ReadonlyArray<string>` | (Optional) List of allowed `WebhookEvent` types. |

**Sources:** [packages/core/src/notify/dispatcher.ts:1-2](), [packages/core/src/notify/webhook.ts:3-7]()

---

## Event Types and Filtering

The system defines a specific set of events via the `WebhookEvent` type. Before a request is dispatched, the `sendWebhook` function checks if the current event is permitted by the configuration.

### Supported WebhookEvent Types
- `chapter-complete`: Successfully finished a chapter.
- `audit-passed`: Content passed the continuity and quality audit.
- `audit-failed`: Content failed the audit phase.
- `revision-complete`: The Reviser agent finished applying fixes.
- `pipeline-complete`: The entire multi-agent sequence finished.
- `pipeline-error`: A terminal error occurred in the execution.
- `diagnostic-alert`: System-level warnings or health issues.

**Sources:** [packages/core/src/notify/webhook.ts:9-16]()

### Filtering Logic
If the `config.events` array is populated, the system performs a membership check. If the triggered event is not in the list, the function returns early without making an HTTP request. This logic is verified in the `webhook.test.ts` suite.

```typescript
// Filter by subscribed events
if (config.events && config.events.length > 0 && !config.events.includes(payload.event)) {
  return;
}
```
**Sources:** [packages/core/src/notify/webhook.ts:31-33](), [packages/core/src/__tests__/webhook.test.ts:49-56]()

---

## Dispatcher Implementation

The `notify/dispatcher.ts` module serves as the central hub for routing notifications. It handles lazy-loading of specific transport modules (like Telegram or Webhooks) to keep the core package lightweight.

### Multi-Channel Dispatch
The `dispatchNotification` function iterates through all configured `NotifyChannel` entries. For channels of type `webhook`, it wraps generic text notifications into a `pipeline-complete` event.

```mermaid
graph LR
    subgraph "Dispatcher (dispatcher.ts)"
        DN["dispatchNotification"]
        DWE["dispatchWebhookEvent"]
    end

    subgraph "Transports"
        T["telegram.ts"]
        F["feishu.ts"]
        W["webhook.ts"]
    end

    DN -->|"type: telegram"| T
    DN -->|"type: feishu"| F
    DN -->|"type: webhook"| W
    DWE -->|"structured event"| W
```

**Sources:** [packages/core/src/notify/dispatcher.ts:9-72](), [packages/core/src/notify/dispatcher.ts:75-96]()

---

## Security: HMAC Signing

To ensure the integrity and authenticity of the notification, InkOS supports HMAC-SHA256 signing. If a `secret` is provided in the configuration, the system calculates a hash of the JSON body and attaches it to the request headers as `X-InkOS-Signature`.

### Signature Implementation

```mermaid
sequenceDiagram
    participant S as sendWebhook
    participant C as crypto.createHmac
    participant F as fetch

    S->>S: JSON.stringify(payload)
    Note over S,C: If config.secret exists
    S->>C: update(body)
    C-->>S: digest("hex")
    S->>S: Set Header X-InkOS-Signature: sha256={hash}
    S->>F: POST(url, headers, body)
```

**Sources:** [packages/core/src/notify/webhook.ts:41-46](), [packages/core/src/__tests__/webhook.test.ts:36-47]()

---

## Payload Structure

The `WebhookPayload` interface defines the data sent to the external service.

| Property | Type | Description |
|----------|------|-------------|
| `event` | `WebhookEvent` | The type of event being reported. |
| `bookId` | `string` | Unique identifier for the book. |
| `chapterNumber` | `number` | (Optional) The specific chapter context. |
| `timestamp` | `string` | ISO 8601 string of the event time. |
| `data` | `Record<string, unknown>` | (Optional) Event-specific metadata (e.g., audit scores, error messages). |

**Sources:** [packages/core/src/notify/webhook.ts:18-24]()

---

## Error Handling

The `sendWebhook` function utilizes the native `fetch` API. It performs a status check on the response. If the response is not "ok" (status outside the 200-299 range), it captures the response body and throws a descriptive error. In the `dispatcher.ts`, these errors are caught and logged to `stderr` to ensure that a failed notification does not block the primary writing pipeline.

```typescript
try {
  // ... dispatch logic ...
} catch (e) {
  // Log but don't throw — notification failure shouldn't block pipeline
  process.stderr.write(`[notify] ${channel.type} failed: ${e}\n`);
}
```

**Sources:** [packages/core/src/notify/webhook.ts:54-57](), [packages/core/src/notify/dispatcher.ts:63-68](), [packages/core/src/__tests__/webhook.test.ts:80-90]()

---

# Page: External Agent Integration

# External Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.en.md
- README.ja.md
- README.md
- assets/logo.svg
- assets/studio-dashboard.png
- assets/wechat-group-v23.jpg
- packages/cli/src/__tests__/interact-command.test.ts
- packages/cli/src/__tests__/tui-agent-session.test.ts
- packages/cli/src/commands/agent.ts
- packages/cli/src/commands/interact.ts
- packages/cli/src/tui/agent-input.ts
- packages/cli/src/tui/setup.ts
- packages/core/src/__tests__/interaction-runtime.test.ts
- packages/core/src/__tests__/interaction-tools.test.ts
- packages/core/src/__tests__/project-interaction.test.ts
- packages/core/src/interaction/intents.ts
- packages/core/src/interaction/project-control.ts
- packages/core/src/interaction/project-tools.ts
- packages/core/src/interaction/runtime.ts
- skills/SKILL.md

</details>



InkOS provides a programmatic interface for external AI agents and automation tools through atomic commands, a unified interaction kernel, and structured JSON output. This page documents how external systems like OpenClaw or custom scripts can orchestrate InkOS operations, pass dynamic parameters, and parse results.

---

## Overview

InkOS exposes three levels of command granularity for integration:

| Command Type | Purpose | Use Case |
|--------------|---------|----------|
| **Interaction Kernel** | `inkos interact` | **Primary Entry for Agents.** Natural language interface sharing the same "brain" as the TUI and Studio. |
| **Full Pipeline** | `inkos write next` | One-shot human usage; executes Radar → Architect → Writer → Auditor → Reviser. |
| **Atomic Commands** | `inkos draft`, `inkos audit` | Fine-grained orchestration; each performs a single discrete operation. |

External agents use the `--json` flag to receive structured output, enabling them to parse results programmatically and make decisions based on execution state.

Sources: [README.md:112-117](), [README.en.md:97-102](), [skills/SKILL.md:10-15]()

---

## The Interaction Kernel (`inkos interact`)

The `interact` command is the recommended integration point for external agents like OpenClaw. It routes natural language messages through a shared execution kernel used by the TUI and Studio Assistant.

### Interaction Flow Diagram

```mermaid
graph TD
    subgraph "External Agent Space"
        OpenClaw["OpenClaw / Claude Code"]
        CustomScript["Custom Automation Script"]
    end

    subgraph "InkOS CLI Layer"
        InteractCmd["createInteractCommand<br/>(packages/cli/src/commands/interact.ts)"]
    end

    subgraph "Core Execution Space"
        Kernel["runInteractionRequest<br/>(packages/core/src/interaction/runtime.ts)"]
        Router["routeInteractionRequest<br/>(packages/core/src/interaction/request-router.ts)"]
        Session["InteractionSession<br/>(packages/core/src/interaction/session.ts)"]
        Tools["InteractionRuntimeTools<br/>(packages/core/src/interaction/runtime.ts)"]
    end

    OpenClaw -->|"--message '...' --json"| InteractCmd
    CustomScript -->|"--json"| InteractCmd
    InteractCmd --> Kernel
    Kernel --> Router
    Kernel <--> Session
    Kernel --> Tools
    Kernel -->|JSON Payload| InteractCmd
    InteractCmd -->|Stdout| OpenClaw
```

Sources: [packages/core/src/interaction/runtime.ts:4-71](), [packages/core/src/interaction/request-router.ts:1-5](), [README.md:112-117]()

### Usage and JSON Schema

By passing `--json`, the command emits a structured payload containing the assistant's response and the current session state, which includes `currentExecution` and `pendingDecision` fields.

```bash
inkos interact --json --message "continue the current book, but keep the pacing tighter"
```

**Output Schema (`InteractionRuntimeResult`):**
```typescript
{
  "responseText": "I've started writing the next chapter with a tighter focus.",
  "session": {
    "sessionId": "...",
    "automationMode": "semi",
    "activeBookId": "harbor-city",
    "currentExecution": { "status": "planning", "stageLabel": "preparing chapter inputs" },
    "pendingDecision": null,
    "messages": [...],
    "events": [...]
  }
}
```

Sources: [packages/core/src/interaction/runtime.ts:73-77](), [packages/core/src/interaction/session.ts:5-13](), [packages/core/src/__tests__/interaction-runtime.test.ts:187-209]()

---

## OpenClaw Skill Integration

InkOS is published as an **OpenClaw Skill**. The manifest at `skills/SKILL.md` defines the tool for compatible agents.

### Skill Manifest Highlights
- **Name**: `inkos` [skills/SKILL.md:2]()
- **Primary Entry**: `inkos interact --json` [skills/SKILL.md:97-100]()
- **Capabilities**: Novel generation, style imitation, 33-dimension auditing, and EPUB export [skills/SKILL.md:38-54]()
- **Context Governance**: Explicitly mentions `protected` and `compressible` context layers to guide agent behavior [skills/SKILL.md:32]()

### Integration Patterns
External agents typically follow this loop:
1. **Initialize**: `inkos init` [skills/SKILL.md:61]()
2. **Configure**: `inkos config set-global` [skills/SKILL.md:66]()
3. **Iterate**: Use `inkos interact` to steer the narrative or `inkos write next` for batch generation [skills/SKILL.md:10-15]()

Sources: [skills/SKILL.md:1-115](), [README.md:99-117]()

---

## Atomic Command Architecture

While `interact` is preferred for high-level control, atomic commands provide precise control over individual pipeline stages. These are implemented as `InteractionRuntimeTools`.

### Command Mapping

| Tool Function | Implementation | Purpose |
|---------------|----------------|---------|
| `writeNextChapter` | `PipelineRunner` | Generates next chapter draft and audit results. |
| `reviseDraft` | `PipelineRunner` | Applies `local-fix` or `rewrite` to a draft. |
| `patchChapterText` | `edit-controller.ts` | Performs deterministic text replacement. |
| `writeTruthFile` | `project-tools.ts` | Manually updates canonical story state. |

Sources: [packages/core/src/interaction/runtime.ts:18-71](), [packages/core/src/interaction/project-tools.ts:67-76](), [packages/core/src/__tests__/interaction-tools.test.ts:23-80]()

### Truth File Safety
External agents editing files via `writeTruthFile` are restricted to a safe list of markdown files (e.g., `story_bible.md`, `character_matrix.md`) to prevent corruption of system-critical data.

Sources: [packages/core/src/interaction/project-tools.ts:21-65]()

---

## Request Router and Automation Modes

The integration system uses a request router to validate intents and a normalization layer for automation modes.

### Automation Modes
InkOS supports three levels of autonomy:
- `auto`: Full pipeline execution without pauses. [packages/core/src/__tests__/interaction-runtime.test.ts:182-209]()
- `semi`: Pauses for human/agent review (e.g., moves to `waiting_human` state). [packages/core/src/__tests__/interaction-runtime.test.ts:211-226]()
- `manual`: Requires explicit triggers for every stage.

Sources: [packages/core/src/interaction/runtime.ts:1-5](), [packages/core/src/__tests__/interaction-runtime.test.ts:211-226]()

### Intent Routing
The `InteractionRequestSchema` validates incoming messages from external agents, ensuring they match supported system intents like `create_book`, `write_next`, or `edit_truth`.

Sources: [packages/core/src/interaction/intents.ts:4-62]()

---

## Best Practices for Integration

### 1. Prefer the Interaction Kernel
Instead of stitching together `draft` and `audit` calls, use `inkos interact`. This ensures the agent benefits from the same state tracking and session memory as the TUI and Studio. [README.md:112-117]()

### 2. Monitor `pendingDecision`
In `semi` mode, certain operations (like completing a chapter) will pause and populate the `pendingDecision` field in the session. The external agent must provide the required input before the task can transition to `completed`. [packages/core/src/interaction/session.ts:5-13](), [packages/core/src/__tests__/interaction-runtime.test.ts:211-226]()

### 3. Use `InteractionEvent` for Progress
The JSON response contains an `events` array. Agents should monitor `stage.changed` events to provide progress updates to the end-user. [packages/core/src/interaction/project-tools.ts:172-214](), [packages/core/src/__tests__/interaction-tools.test.ts:132-190]()

### 4. Utilize the `doctor` Command
Before starting a long-running agent task, run `inkos doctor` to verify LLM connectivity and configuration. [README.md:201-203]()

Sources: [README.md:112-117](), [packages/core/src/interaction/runtime.ts:73-77](), [skills/SKILL.md:49-62]()

---

# Page: Fanfic & Spinoff Mode

# Fanfic & Spinoff Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/cli/src/commands/fanfic.ts
- packages/core/src/__tests__/chapter-truth-validation.test.ts
- packages/core/src/__tests__/foundation-reviewer.test.ts
- packages/core/src/__tests__/post-write-validator.test.ts
- packages/core/src/__tests__/state-validator-agent.test.ts
- packages/core/src/agents/foundation-reviewer.ts
- packages/core/src/agents/post-write-validator.ts
- packages/core/src/agents/state-validator.ts
- packages/core/src/pipeline/chapter-truth-validation.ts
- packages/studio/src/api/book-create.test.ts
- packages/studio/src/api/book-create.ts
- packages/studio/src/lib/book-ready.ts
- packages/studio/src/pages/ImportManager.tsx

</details>



Fanfic & Spinoff Mode is a specialized operation state in InkOS designed to handle derivative works. It allows the system to ingest external source material (novels, wikis, or character docs), extract a structured "Canon" (正典), and generate a new story foundation that respects the original work's constraints while adhering to specific fanfiction tropes (e.g., AU, OOC).

## Overview of Fanfic Modes

InkOS supports four distinct fanfic modes that influence how the `ArchitectAgent` and `FanficCanonImporter` prioritize consistency versus creativity.

| Mode | Label | Technical Implication |
| :--- | :--- | :--- |
| `canon` | 原作向 | Strict adherence to original world rules and character personalities. |
| `au` | AU/平行世界 | Permits modification of world rules while maintaining character identities. |
| `ooc` | OOC | Permits characters to deviate from their original personality/behavioral baselines. |
| `cp` | CP | Focuses narrative propulsion on specific character relationships and pairings. |

Sources: `[packages/core/src/agents/fanfic-canon-importer.ts:13-18]()`

---

## Technical Architecture & Data Flow

The Fanfic pipeline bridges the gap between raw natural language source material and the structured truth files required by the InkOS engine.

### Canon Import Pipeline
The process begins with the `fanfic init` command (or through the Studio UI), which triggers the `FanficCanonImporter`. This agent uses a semantic compilation strategy for long texts, splitting source material into chunks of ~50,000 characters to prevent context overflow while ensuring no "tail" information is lost.

Title: Fanfic Initialization Data Flow
```mermaid
graph TD
    subgraph "Source Processing"
        "RawText"["Raw Source Text"] --> "Splitter"["splitIntoChunks(50k)"]
        "Splitter" --> "ChunkLoop"["prepareSourceText Loop"]
    end

    subgraph "Core Agent Space"
        "ChunkLoop" --> "FCI_Comp"["FanficCanonImporter.chat()"]
        "FCI_Comp" --> "SemanticPack"["# Semantic Data Package"]
        "SemanticPack" --> "FCI_Final"["FanficCanonImporter.importFromText()"]
        "FCI_Final" --> "Extract"["Regex SECTION Extraction"]
    end

    subgraph "Persistence Space"
        "Extract" --> "FC_MD"["/story/fanfic_canon.md"]
        "Extract" --> "PC_MD"["/story/parent_canon.md"]
    end

    "Extract" -- "Sections" --> "W"["world_rules"]
    "Extract" -- "Sections" --> "C"["character_profiles"]
    "Extract" -- "Sections" --> "K"["key_events"]
    "Extract" -- "Sections" --> "P"["power_system"]
    "Extract" -- "Sections" --> "S"["writing_style"]
```
Sources: `[packages/core/src/agents/fanfic-canon-importer.ts:25-107]()`, `[packages/core/src/agents/fanfic-canon-importer.ts:146-193]()`

---

## Foundation Reviewer: Spinoff Requirements

Before a spinoff or fanfic can proceed to the writing phase, it must pass the `FoundationReviewerAgent`. For derivative works, the reviewer shifts its evaluation dimensions from "Originality" to "DNA Preservation" and "Narrative Space."

### Derivative Evaluation Dimensions
The `FoundationReviewerAgent.review` method utilizes `derivativeDimensions` for fanfic and series modes:
*   **Source DNA Preservation**: Does the work respect the original's world rules and character personalities? `[packages/core/src/agents/foundation-reviewer.ts:86-86]()`
*   **New Narrative Space**: Is there a clear divergence point or new territory to prevent it from being a mere retelling? `[packages/core/src/agents/foundation-reviewer.ts:87-87]()`
*   **Pacing Feasibility**: Does the outline avoid the trap of re-walking the original's plot beats? `[packages/core/src/agents/foundation-reviewer.ts:90-90]()`

### Scoring Thresholds
A foundation must achieve a `totalScore` of **80+** to pass. If any single dimension falls below **60**, the foundation is rejected for fundamental direction problems. `[packages/core/src/agents/foundation-reviewer.ts:15-16]()`

Sources: `[packages/core/src/agents/foundation-reviewer.ts:79-98]()`, `[packages/core/src/agents/foundation-reviewer.ts:149-151]()`

---

## State Settlement & Validation

Fanfic mode utilizes a rigorous validation pipeline to ensure that LLM-generated state changes do not contradict the established chapter text or the source canon.

### The State Validation Authority
The `StateValidatorAgent` acts as a continuity gatekeeper. It compares the `oldState` and `newState` against the `chapterContent`. In fanfic/spinoff scenarios, it is provided with an `authorityContext` containing the `storyFrame` and `bookRules`.

*   **Authority Priority**: Current chapter text > Runtime truth files > `story_frame`/`book_rules`. `[packages/core/src/agents/state-validator.ts:144-144]()`
*   **Contradiction Checks**: It specifically looks for "State change without narrative support" and "Retroactive edits" that imply changes happened in previous chapters. `[packages/core/src/agents/state-validator.ts:58-62]()`

Title: Chapter Truth Validation Pipeline
```mermaid
graph TD
    "Writer"["WriterAgent.settleChapterState"] --> "Persistence"["persistenceOutput"]
    "Persistence" --> "Validator"["StateValidatorAgent.validate"]
    
    subgraph "Validation Inputs"
        "Content"["Chapter Content"]
        "OldTruth"["Previous Truth Files"]
        "Auth"["Authority Context (Story Frame)"]
    end
    
    "Content" --> "Validator"
    "OldTruth" --> "Validator"
    "Auth" --> "Validator"
    
    "Validator" --> "Pass"{"Passed?"}
    "Pass" -- "Yes" --> "Success"["Finalize Chapter"]
    "Pass" -- "No" --> "Retry"["retrySettlementAfterValidationFailure"]
    "Retry" -- "Fail Again" --> "Degrade"["state-degraded status"]
```
Sources: `[packages/core/src/pipeline/chapter-truth-validation.ts:13-60]()`, `[packages/core/src/agents/state-validator.ts:54-85]()`

---

## Studio Import Workflow

The InkOS Studio interface provides a dedicated `ImportManager` to handle the initialization of Fanfics and Spinoffs.

*   **Fanfic Initialization**: Uses `handleFanficInit` to send source text and mode (canon/au/ooc/cp) to the `/fanfic/init` endpoint. `[packages/studio/src/pages/ImportManager.tsx:92-116]()`
*   **Spinoff Initialization**: Uses `handleSpinoffInit` to link a new book to a `parentBookId` via the `/spinoff/init` endpoint. `[packages/studio/src/pages/ImportManager.tsx:118-135]()`
*   **Canon Import**: Allows a user to copy the structured `fanfic_canon.md` from one book to another using `handleImportCanon`. `[packages/studio/src/pages/ImportManager.tsx:79-90]()`

Sources: `[packages/studio/src/pages/ImportManager.tsx:17-23]()`, `[packages/studio/src/api/book-create.ts:5-13]()`

---

## Post-Write Validation & De-AI-ification

Regardless of the fanfic mode, all chapters undergo a deterministic `validatePostWrite` check to remove "AI-isms" and maintain narrative style.

*   **Meta Line Stripping**: Automatically removes tags like `[writer-note]` or `[修订备注]` before the chapter is saved. `[packages/core/src/agents/post-write-validator.ts:30-37]()`
*   **Prohibited Patterns**: Flags "Author Sermon" words (e.g., "Obviously", "Undeniably") and "Collective Shock" tropes (e.g., "Everyone gasped in shock") that often plague LLM outputs. `[packages/core/src/agents/post-write-validator.ts:70-77]()`, `[packages/core/src/agents/post-write-validator.ts:205-220]()`
*   **POV Drift**: Detects third-person prose slips in first-person books by checking the protagonist's name frequency against "I/Me" usage. `[packages/core/src/__tests__/post-write-validator.test.ts:52-63]()`

Sources: `[packages/core/src/agents/post-write-validator.ts:19-28]()`, `[packages/core/src/agents/post-write-validator.ts:81-94]()`

---

# Page: Studio Web Workbench

# Studio Web Workbench

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/core/src/index.ts
- packages/studio/src/api/server.test.ts
- packages/studio/src/api/server.ts
- packages/studio/src/components/Sidebar.tsx
- packages/studio/src/components/chat/ToolExecutionSteps.tsx
- packages/studio/src/components/chat/__tests__/ToolExecutionSteps.test.ts
- packages/studio/src/hooks/use-i18n.ts
- packages/studio/src/pages/BookDetail.tsx
- packages/studio/src/pages/ChatPage.tsx
- packages/studio/src/pages/chat-page-state.test.ts
- packages/studio/src/pages/chat-page-state.ts
- packages/studio/src/store/chat/message-policy.test.ts
- packages/studio/src/store/chat/message-policy.ts

</details>



The **Studio Web Workbench** (`packages/studio`) is the primary graphical interface for InkOS, designed as an "Atmospheric Literary Workbench" [packages/studio/src/index.css:1-5](). It provides a high-level orchestration layer over the InkOS core engine, allowing users to manage books, configure LLM services, monitor the multi-agent writing pipeline in real-time, and interact with the system via a specialized chat interface.

## System Integration & Architecture

The Studio is composed of two primary layers: a **Hono-based API Server** that wraps the InkOS core logic, and a **React/Vite Frontend** that provides the user interface.

### Data Flow & Communication
The Studio integrates with the core engine by instantiating the `StateManager`, `PipelineRunner`, and `createLLMClient` [packages/studio/src/api/server.ts:6-10](). It maintains a real-time connection with the frontend using **Server-Sent Events (SSE)** via `streamSSE` to stream agent progress, log entries, and LLM generation events [packages/studio/src/api/server.ts:3-4]().

#### System Interaction Diagram
This diagram illustrates how the Studio Web Workbench maps high-level UI actions to specific code entities in the `packages/core` and `packages/studio` packages.

```mermaid
graph TD
  subgraph "Studio_Frontend_(React)"
    UI["App.tsx"]
    Store["useChatStore / useServiceStore"]
    SSE_H["useSSE_Hook"]
  end

  subgraph "Studio_API_Server_(Hono)"
    Router["createStudioServer"]
    SSE_S["streamSSE"]
    Safety["isSafeBookId"]
    BookCreator["buildStudioBookConfig"]
  end

  subgraph "InkOS_Core"
    PR["PipelineRunner"]
    SM["StateManager"]
    LLM["createLLMClient"]
    Cfg["loadProjectConfig"]
    Play["PlayRunner"]
  end

  UI -- "REST_API_(fetchJson/postApi)" --> Router
  Router -- "calls" --> PR
  Router -- "calls" --> SM
  Router -- "calls" --> Play
  PR -- "updates" --> SM
  PR -- "yields_events" --> SSE_S
  SSE_S -- "SSE_Stream" --> SSE_H
  SSE_H -- "state_update" --> UI
  Router -- "loads" --> Cfg
  Cfg -- "configures" --> LLM
  Router -- "uses" --> Safety
  Router -- "uses" --> BookCreator
```
Sources: [packages/studio/src/api/server.ts:1-110](), [packages/studio/src/hooks/use-api.ts:1-24](), [packages/studio/src/store/chat/index.ts:1-50](), [packages/core/src/index.ts:1-104]()

## Core Capabilities

### 1. Book & Library Management
The Studio provides a dashboard for managing multiple book projects and interactive stories [packages/studio/src/pages/Dashboard.tsx:27-35]().
- **Book Creation**: Orchestrates the `architect` agent pipeline stages, including generating base settings and initial snapshots [packages/studio/src/api/server.ts:119-122]().
- **Library View**: Lists all books with metadata like `chaptersWritten`, `genre`, and `status` via the `BookSummary` interface [packages/studio/src/components/Sidebar.tsx:65-71]().
- **Book Deletion & Export**: Provides safe deletion via `ConfirmDialog` and text/epub export via the `/api/v1/books/:id/export` endpoint [packages/studio/src/pages/BookDetail.tsx:186-202]().

### 2. LLM Service Orchestration
The Studio acts as a configuration hub for LLM providers, supporting over 30 endpoint groups [packages/studio/src/api/server.test.ts:92-105]().
- **Model Discovery**: Probes endpoints via `listModelsForService` and `probeModelsFromUpstream` to list available models for services like OpenAI, Anthropic, or DeepSeek [packages/studio/src/api/server.ts:33-36]().
- **Service Configuration**: Allows users to manage secrets (API keys) and endpoint presets through `loadSecrets` and `saveSecrets` [packages/studio/src/api/server.ts:31-32]().
- **Preference Matching**: Automatically selects suitable models based on service availability and user preference via `pickModelSelection` [packages/studio/src/pages/chat-page-state.ts:64-105]().

### 3. Real-time Pipeline Monitoring
The Studio visualizes the internal stages of the writing pipeline to provide transparency during long-running AI tasks.
- **Stage Tracking**: Defines granular stages for `writer` (e.g., "撰写章节草稿"), `architect`, and `reviser` [packages/studio/src/api/server.ts:113-128]().
- **Tool Labels**: Translates internal tool calls like `sub_agent`, `short_fiction_run`, or `play_start` into human-readable labels [packages/studio/src/api/server.ts:135-151]().
- **Progress Rendering**: The `ToolExecutionSteps` component displays status badges (running, completed, error) and elapsed time for each stage [packages/studio/src/components/chat/ToolExecutionSteps.tsx:21-52]().

## Interaction Kernel Mapping
The Studio shares the same interaction logic as the CLI/TUI by utilizing the `processProjectInteractionRequest` and `runAgentSession` utilities from the core interaction kernel [packages/studio/src/api/server.ts:15-25]().

```mermaid
graph LR
  subgraph "Interaction_Interface"
    Studio["Studio ChatPage"]
    TUI["InkTuiApp"]
    Sidebar["Sidebar_Session_List"]
  end

  subgraph "Core_Interaction_Kernel"
    PPIR["processProjectInteractionRequest"]
    RAS["runAgentSession"]
    Tools["createInteractionToolsFromDeps"]
    Session["loadBookSession / loadProjectSession"]
  end

  Studio -- "InteractionRequest" --> PPIR
  TUI -- "InteractionRequest" --> PPIR
  Sidebar -- "Session_Switch" --> Session
  PPIR --> RAS
  RAS --> Tools
  Session --> PPIR
```
Sources: [packages/studio/src/api/server.ts:10-25](), [packages/studio/src/pages/ChatPage.tsx:78-86](), [packages/studio/src/components/Sidebar.tsx:99-108](), [packages/core/src/index.ts:207-215]()

## Child Pages

For detailed technical documentation on the Studio sub-systems, refer to the following pages:

### [Studio Architecture & API](#10.1)
Covers the Hono server implementation, REST endpoints for book management and agent interaction, the SSE event bus mechanism, and the safety layer for file system access.
- **Key Entities**: `createStudioServer`, `PIPELINE_STAGES`, `streamSSE`, `isSafeBookId`, `ApiError`.

### [Studio Frontend](#10.2)
Covers the React application structure, the Zustand-based state management (`useChatStore`), the atmospheric styling system using Tailwind and custom serif fonts, and individual pages like `ChatPage`, `BookDetail`, and `ServiceListPage`.
- **Key Entities**: `App.tsx`, `useSSE`, `useApi`, `useChatStore`, `ChatPageProps`, `AssistantMessageParts`.

## Configuration Precedence
The Studio utilizes core configuration models to resolve settings. It manages the `ProjectConfig` and respects the distinction between global environment variables and Studio-managed `secrets.json` [packages/studio/src/api/server.ts:31-32]().

| Setting | Source: Environment | Source: Studio Managed |
| :--- | :--- | :--- |
| **API Keys** | `GLOBAL_ENV_PATH` [packages/studio/src/api/server.ts:45]() | `secrets.json` via `saveSecrets` |
| **Model Selection** | `INKOS_DEFAULT_MODEL` | `ProjectConfig.llm` via `useServiceStore` |
| **Language** | `INKOS_DEFAULT_LANGUAGE` | `project.language` via `use-i18n.ts` [packages/studio/src/hooks/use-i18n.ts:89]() |
| **Session IDs** | N/A | `localStorage` (e.g., `inkos.project-chat.session-id`) [packages/studio/src/pages/chat-page-state.ts:24]() |

Sources: [packages/studio/src/api/server.ts:31-45](), [packages/studio/src/pages/chat-page-state.ts:23-44](), [packages/studio/src/hooks/use-i18n.ts:1-90]()

---

# Page: Studio Architecture & API

# Studio Architecture & API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/core/src/__tests__/book-session.test.ts
- packages/core/src/index.ts
- packages/core/src/llm/cover-providers.ts
- packages/studio/src/api/errors.ts
- packages/studio/src/api/safety.ts
- packages/studio/src/api/server.test.ts
- packages/studio/src/api/server.ts
- packages/studio/src/components/ServiceConfigSourceCard.tsx
- packages/studio/src/components/ServiceQuickLinks.tsx
- packages/studio/src/components/chat/ToolExecutionSteps.tsx
- packages/studio/src/components/chat/__tests__/ToolExecutionSteps.test.ts
- packages/studio/src/pages/ServiceDetailPage.tsx
- packages/studio/src/pages/ServiceListPage.tsx
- packages/studio/src/pages/service-detail-state.test.ts
- packages/studio/src/pages/service-detail-state.ts
- packages/studio/tsconfig.json

</details>



The InkOS Studio is a web-based workbench built on a **Hono** API server. It serves as the bridge between the React frontend and the `@actalk/inkos-core` engine, providing RESTful endpoints for book management, a real-time Server-Sent Events (SSE) bus for agent monitoring, and a natural language agent interaction layer.

## Server Architecture

The Studio server is initialized via `createStudioServer`, which configures a Hono instance with CORS middleware and integrates core components like `StateManager`, `PipelineRunner`, and `Scheduler` [packages/studio/src/api/server.ts:1-56]().

### Interaction Flow
The server manages state through two primary mechanisms:
1.  **Direct Pipeline Execution**: For structured tasks like "Write Next Chapter", the server invokes the `PipelineRunner` [packages/studio/src/api/server.ts:7-12]().
2.  **Agent Interaction**: For natural language requests, it uses `processProjectInteractionRequest` to route prompts through the agent tool-use loop [packages/studio/src/api/server.ts:14-25]().

### System Entity Mapping
The following diagram maps Studio API components to their underlying Core entities.

**Diagram: Studio to Core Mapping**
```mermaid
graph TD
    subgraph "Studio_Space [packages/studio]"
        A["createStudioServer (server.ts)"]
        B["SSE_Stream (streamSSE)"]
        C["buildStudioBookConfig (book-create.ts)"]
    end

    subgraph "Core_Space [packages/core]"
        D["StateManager"]
        E["PipelineRunner"]
        F["LLMClient (createLLMClient)"]
        G["ProjectConfig (loadProjectConfig)"]
        H["InteractionKernel (processProjectInteractionRequest)"]
    end

    A -->|"loads"| G
    A -->|"executes"| E
    A -->|"queries"| D
    A -->|"routes"| H
    C -->|"initializes"| D
    E -->|"calls"| F
    B -.->|"streams"| F
```
Sources: [packages/studio/src/api/server.ts:1-40](), [packages/studio/src/api/server.ts:104-110]()

## REST API Endpoints

The Studio API follows a `/api/v1` versioning scheme. Key endpoint groups include:

### Book Management
*   `GET /api/v1/books`: Lists all books in the current project root using `StateManager.listBooks`.
*   `POST /api/v1/books`: Triggers the book creation flow using `buildStudioBookConfig` [packages/studio/src/api/server.ts:109-109]().
*   `GET /api/v1/books/:id`: Returns detailed metadata, chapter list, and status.
*   `DELETE /api/v1/books/:id`: Removes a book directory after performing safety checks.

### Agent & Events
*   `POST /api/v1/agent`: Accepts natural language input for the `AgentSession`. It supports tool-calling via `createInteractionToolsFromDeps` including `read`, `edit`, `grep`, and `ls` [packages/studio/src/api/server.ts:11-15](), [packages/studio/src/api/server.ts:139-156]().
*   `GET /api/v1/events`: An SSE (Server-Sent Events) endpoint that streams real-time updates on pipeline progress and agent thoughts using Hono's `streamSSE` [packages/studio/src/api/server.ts:3-4]().

### Safety & Validation
All book-related requests pass through `isSafeBookId` to prevent path traversal attacks. It validates that IDs are strings and do not contain dangerous characters [packages/studio/src/api/safety.ts:1-7](), [packages/studio/src/api/server.ts:107-107]().

## Real-time Streaming (SSE)

The Studio uses SSE to provide a responsive "Live View" of the multi-agent pipeline. 

### Pipeline Stages
When an agent (e.g., `WriterAgent`) runs, the server broadcasts progress through predefined stages defined in `PIPELINE_STAGES`:

| Agent | Stages (`PIPELINE_STAGES`) |
| :--- | :--- |
| **Architect** | 生成基础设定, 保存书籍配置, 写入基础设定文件, 初始化控制文档, 创建初始快照 |
| **Writer** | 准备章节输入, 撰写章节草稿, 落盘最终章节, 生成最终真相文件, 校验真相文件变更, 同步记忆索引, 更新章节索引与快照 |
| **Auditor** | 审计章节 |
| **Reviser** | 加载修订上下文, 修订章节, 落盘修订结果, 更新索引与快照 |

Sources: [packages/studio/src/api/server.ts:113-128]()

### Event Data Flow
**Diagram: SSE Streaming Flow**
```mermaid
sequenceDiagram
    participant P as PipelineRunner
    participant S as createStudioServer
    participant B as streamSSE
    participant F as Frontend_Store

    P->>S: emit("stage_start", { stage: "撰写章节草稿" })
    S->>B: enqueue(event)
    B-->>F: data: { type: "pipeline_event", ... }
    F->>F: Zustand Update (useChatStore)
```
Sources: [packages/studio/src/api/server.ts:3-10](), [packages/studio/src/components/chat/ToolExecutionSteps.tsx:17-18]()

## Model Discovery & Configuration

The Studio features a model discovery sub-system that allows users to test and configure LLM providers via the UI.

### Configuration Source Management
The `ServiceConfigSourceCard` component manages where the system reads LLM settings [packages/studio/src/components/ServiceConfigSourceCard.tsx:1-9]():
1.  **`studio`**: Uses values stored in `inkos.json` and `secrets.json` managed by the Studio.
2.  **`env`**: Uses environment variables from `.env` or global config [packages/core/src/index.ts:45-45]().

### Service Probing & Connectivity
The `/services/:id/test` endpoint (handled by `probeServiceForDetail`) performs a live handshake with the LLM provider [packages/studio/src/pages/service-detail-state.ts:43-62]().
*   **Model Validation**: The `saveServiceConfig` function validates the upstream service before persisting secrets or configuration [packages/studio/src/pages/service-detail-state.ts:106-184]().
*   **Discovery**: `listModelsForService` probes models from the upstream API, supporting both standard OpenAI-compatible `/models` endpoints and provider-specific presets [packages/studio/src/api/server.ts:33-36]().

### Cover Provider Sub-system
Studio supports dedicated cover generation providers (e.g., kkaiapi, OpenAI, Google) via `COVER_PROVIDER_PRESETS` [packages/core/src/llm/cover-providers.ts:12-37](). Secrets are stored using a specific key format: `cover:{service}` [packages/core/src/llm/cover-providers.ts:43-45]().

## Book Creation Flow

The Studio provides a specialized flow for initializing new projects:
1.  **Drafting**: The UI tracks initial setup state including title, genre, and platform.
2.  **Configuration**: `buildStudioBookConfig` prepares the `BookConfig` including genre, platform, and language settings [packages/studio/src/api/server.ts:109-109]().
3.  **Initialization**: The `ArchitectAgent` is triggered to generate the foundation (story bible, rules, and initial state) [packages/studio/src/api/server.ts:119-122]().

Sources: [packages/studio/src/api/server.ts:109-122](), [packages/core/src/index.ts:2-4]()

---

# Page: Studio Frontend

# Studio Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/cli/vitest.config.ts
- packages/core/vitest.config.ts
- packages/studio/src/App.test.ts
- packages/studio/src/App.tsx
- packages/studio/src/__tests__/story-graph-tree-route.test.ts
- packages/studio/src/components/Sidebar.tsx
- packages/studio/src/components/ai-elements/message.tsx
- packages/studio/src/components/chat/ChatMessage.tsx
- packages/studio/src/components/sidebar/ChaptersSection.tsx
- packages/studio/src/components/sidebar/SidebarCard.tsx
- packages/studio/src/hooks/use-book-activity.test.ts
- packages/studio/src/hooks/use-colors.ts
- packages/studio/src/hooks/use-hash-route.test.ts
- packages/studio/src/hooks/use-hash-route.ts
- packages/studio/src/hooks/use-i18n.ts
- packages/studio/src/hooks/use-session-events.test.ts
- packages/studio/src/hooks/use-session-events.ts
- packages/studio/src/hooks/use-sse.test.ts
- packages/studio/src/hooks/use-sse.ts
- packages/studio/src/index.css
- packages/studio/src/pages/Analytics.tsx
- packages/studio/src/pages/BookDetail.tsx
- packages/studio/src/pages/ChapterReader.tsx
- packages/studio/src/pages/ChatPage.tsx
- packages/studio/src/pages/DaemonControl.tsx
- packages/studio/src/pages/Dashboard.tsx
- packages/studio/src/pages/GenreManager.tsx
- packages/studio/src/pages/LogViewer.tsx
- packages/studio/src/pages/RadarView.tsx
- packages/studio/src/pages/TruthFiles.tsx
- packages/studio/src/pages/chat-page-state.test.ts
- packages/studio/src/pages/chat-page-state.ts
- packages/studio/src/pages/truth-files-state.test.ts
- packages/studio/src/store/chat/__tests__/message-parts.test.ts
- packages/studio/src/store/chat/message-policy.test.ts
- packages/studio/src/store/chat/message-policy.ts
- packages/studio/src/store/chat/parts-builder.ts
- packages/studio/src/store/chat/slices/message/action.test.ts
- packages/studio/src/store/chat/slices/message/action.ts
- packages/studio/src/store/chat/slices/message/runtime.test.ts
- packages/studio/src/store/chat/slices/message/runtime.ts
- packages/studio/src/store/chat/slices/message/stream-events.test.ts
- packages/studio/src/store/chat/slices/message/stream-events.ts
- packages/studio/src/store/chat/types.ts
- packages/studio/vite.config.ts
- packages/studio/vitest.config.ts

</details>



The Studio Frontend is an atmospheric, React-based literary workbench designed for high-throughput novel production. Built with **Vite**, **Tailwind CSS**, and **Lucide React**, it provides a visual interface for managing the multi-agent pipeline, auditing truth files, and interacting with the natural language agent through a sophisticated chat interface.

## Core Architecture & Routing

The frontend uses a custom hash-based routing system. The central `App` component manages the top-level layout, including the `Sidebar`, `Header`, and the main content area which switches between pages based on the current `HashRoute` [packages/studio/src/App.tsx:55-121]().

### Navigation Data Flow
The `nav` object in `App.tsx` provides standardized transition functions that update the hash state, triggering re-renders of the page components [packages/studio/src/App.tsx:80-105](). Routing logic is encapsulated in `useHashRoute`, which parses the URL hash into structured page objects [packages/studio/src/hooks/use-hash-route.ts:28-65]().

### Component Hierarchy
The Studio layout is divided into three primary zones:
1.  **Sidebar**: Navigation for books, system settings, and tools. It includes a specialized `SessionKindIcon` to distinguish between different interaction types like `play`, `short`, or `book-create` [packages/studio/src/components/Sidebar.tsx:52-63]().
2.  **Header Strip**: Handles navigation breadcrumbs, theme toggling (Light/Dark), and provides a persistent "Home" button [packages/studio/src/App.tsx:168-210]().
3.  **Main Content Area**: The dynamic region where pages like `Dashboard` or `BookDetail` are rendered [packages/studio/src/App.tsx:213-255]().

Sources: [packages/studio/src/App.tsx:55-121](), [packages/studio/src/App.tsx:80-105](), [packages/studio/src/hooks/use-hash-route.ts:28-65](), [packages/studio/src/components/Sidebar.tsx:52-63]().

## State Management & Real-time Updates

Studio utilizes a hybrid state management approach:
*   **Zustand (ChatStore)**: Manages complex chat sessions, message streaming, and tool execution states. It is split into slices like `MessageActions` and `CreateActions` [packages/studio/src/store/chat/types.ts:172-201]().
*   **SSE (Server-Sent Events)**: The `useSSE` hook maintains a persistent connection to `/api/v1/events`, receiving real-time logs and progress updates [packages/studio/src/hooks/use-sse.ts:1-20]().
*   **Session Events Hook**: `useSessionEvents` listens to SSE messages and can trigger automatic route changes or state refreshes based on background agent activity [packages/studio/src/hooks/use-session-events.ts:1-30]().

### Chat & Agent Interaction
The `ChatPage` is a high-complexity component that renders interleaved text, "thinking" blocks, and tool execution steps [packages/studio/src/pages/ChatPage.tsx:155-208]().
*   **Tool Execution**: The `ToolExecutionSteps` component visualizes agent actions (e.g., `architect`, `writer`) and proposed actions that require user confirmation [packages/studio/src/pages/ChatPage.tsx:23-23]().
*   **Draft Sessions**: Studio can create "Draft Sessions" locally before persisting them to the server upon the first message [packages/studio/src/store/chat/slices/message/action.ts:188-210]().
*   **Skill Directives**: The chat input supports `@skill-id` directives, which are parsed out of the text and sent as explicit tool requests to the backend [packages/studio/src/store/chat/slices/message/action.ts:25-39]().

Sources: [packages/studio/src/store/chat/types.ts:172-201](), [packages/studio/src/pages/ChatPage.tsx:155-208](), [packages/studio/src/store/chat/slices/message/action.ts:188-210](), [packages/studio/src/store/chat/slices/message/action.ts:25-39]().

## Key Pages

### Dashboard
The entry point of the application. It displays a library of existing books and recent system events [packages/studio/src/pages/Dashboard.tsx:130-186]().
*   **Book Management**: Provides a `BookMenu` for exporting manuscripts (TXT format), accessing settings, or deleting projects [packages/studio/src/pages/Dashboard.tsx:45-80]().
*   **Status Tracking**: Monitors active writing tasks via SSE to show real-time "Writing..." indicators [packages/studio/src/pages/Dashboard.tsx:134-142]().

### Book Detail & Truth Files
*   **BookDetail**: The primary workspace for a specific book, showing chapter lists, auditing tools, and state management actions like "Repair State" or "Consolidate" [packages/studio/src/pages/BookDetail.tsx:1-100]().
*   **TruthFiles**: Allows direct inspection and editing of the seven canonical truth files (e.g., `current_state.md`, `character_matrix.md`) [packages/studio/src/pages/TruthFiles.tsx:58-143]().

### System & Tooling Pages
*   **ServiceListPage**: Management of LLM providers and model selection [packages/studio/src/pages/ServiceListPage.tsx:1-50]().
*   **StyleManager**: Interface for analyzing reference texts and creating style profiles [packages/studio/src/pages/StyleManager.tsx:1-50]().
*   **DaemonControl**: Controls the background scheduler for automated writing tasks [packages/studio/src/pages/DaemonControl.tsx:1-40]().
*   **RadarView**: Visualizes market trends and scanning results [packages/studio/src/pages/RadarView.tsx:1-30]().

Sources: [packages/studio/src/pages/Dashboard.tsx:45-80](), [packages/studio/src/pages/BookDetail.tsx:1-100](), [packages/studio/src/pages/TruthFiles.tsx:58-143]().

## Visual Identity & Localization

Studio uses a "Literary Workbench" aesthetic.
*   **Typography**: Combines serif fonts for literary content and sans-serif for UI elements [packages/studio/src/App.tsx:161-168]().
*   **I18n**: A comprehensive translation system (`use-i18n.ts`) supports English and Chinese across all UI strings, from navigation to specific agent action labels [packages/studio/src/hooks/use-i18n.ts:5-150]().

Sources: [packages/studio/src/App.tsx:161-168](), [packages/studio/src/hooks/use-i18n.ts:5-150]().

## Implementation Diagrams

### Chat State and Message Flow
This diagram maps the interaction between the UI, the Zustand store, and the backend streaming events.

```mermaid
graph TD
    subgraph "Studio Frontend (Code Entities)"
        CP["ChatPage.tsx"]
        CS["ChatStore (useChatStore)"]
        MA["MessageActions (action.ts)"]
        SE["stream-events.ts"]
    end

    subgraph "Data Flow"
        CP -->|sendMessage| MA
        MA -->|POST /api/v1/agent| Backend["Backend API"]
        Backend -->|SSE Stream| SE
        SE -->|appendStreamChunk| MA
        MA -->|set state| CS
        CS -->|render| CP
    end
```
Sources: [packages/studio/src/pages/ChatPage.tsx:155-208](), [packages/studio/src/store/chat/slices/message/action.ts:213-250](), [packages/studio/src/store/chat/slices/message/stream-events.ts:1-40]().

### Navigation and Route Mapping
Maps user intents to the specific routing logic in the application.

```mermaid
graph LR
    subgraph "User Intent"
        DashIntent["'View my library'"]
        ConfigIntent["'Change LLM'"]
        ReadIntent["'Read Chapter 5'"]
    end

    subgraph "Routing Logic (App.tsx & useHashRoute.ts)"
        Nav["nav Object (App.tsx)"]
        Hash["parseHash (use-hash-route.ts)"]
        
        DashIntent -->|toDashboard| Nav
        ConfigIntent -->|toServices| Nav
        ReadIntent -->|toChapter| Nav
        
        Nav -->|setRoute| Hash
        Hash -->|page: 'dashboard'| DashPage["Dashboard.tsx"]
        Hash -->|page: 'services'| ServicePage["ServiceListPage.tsx"]
        Hash -->|page: 'chapter'| ReaderPage["ChapterReader.tsx"]
    end
```
Sources: [packages/studio/src/App.tsx:80-105](), [packages/studio/src/hooks/use-hash-route.ts:28-65]().

### Agent Response & Tool Rendering
Details how the frontend decomposes an agent response into renderable parts.

```mermaid
flowchart TD
    subgraph "Processing (runtime.ts)"
        Raw["SessionMessage (Raw)"]
        Parts["deserializeMessages()"]
        Interleaved["groupAssistantParts()"]
    end

    subgraph "Rendering (ChatPage.tsx)"
        Thinking["ReasoningContent"]
        Tools["ToolExecutionSteps"]
        Text["ChatMessage"]
        
        Interleaved -->|kind: 'thinking'| Thinking
        Interleaved -->|kind: 'tools'| Tools
        Interleaved -->|kind: 'text'| Text
    end
    
    Raw --> Parts
    Parts --> Interleaved
```
Sources: [packages/studio/src/store/chat/slices/message/runtime.ts:201-220](), [packages/studio/src/pages/ChatPage.tsx:130-153](), [packages/studio/src/pages/ChatPage.tsx:155-208]().

---

# Page: TUI (Terminal User Interface)

# TUI (Terminal User Interface)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/cli/src/__tests__/tui-input-chrome.test.ts
- packages/cli/src/__tests__/tui-layout.test.ts
- packages/cli/src/__tests__/tui-slash-autocomplete.test.ts
- packages/cli/src/tui/ansi.ts
- packages/cli/src/tui/app.ts
- packages/cli/src/tui/dashboard-model.ts
- packages/cli/src/tui/dashboard.tsx
- packages/cli/src/tui/effects.ts
- packages/cli/src/tui/i18n.ts
- packages/cli/src/tui/slash-autocomplete.ts
- packages/cli/src/tui/theme.ts

</details>



The InkOS TUI provides a high-level, React-mediated terminal dashboard for managing multi-agent writing projects. Built using the `ink` library, it offers a rich interactive environment that bridges the gap between raw CLI commands and the Studio web interface. It shares the same interaction kernel as Studio, ensuring consistent behavior across all user interfaces.

## High-Level Architecture

The TUI is implemented within `packages/cli` and leverages a component-based architecture to manage terminal state, rendering, and user input.

### TUI Component Tree
The interface is structured into a header, a scrollable conversation area, and a persistent composer at the bottom.

```mermaid
graph TD
    subgraph "packages/cli/src/tui"
        A["launchTui (app.ts)"] --> B["InkTuiApp (dashboard.tsx)"]
        B --> C["InkTuiDashboard (dashboard.tsx)"]
        C --> D["Header Bar"]
        C --> E["ConversationRow"]
        C --> F["Composer Area"]
        F --> G["Slash Autocomplete"]
        F --> H["Execution Badge"]
    end
    
    subgraph "packages/core/src/interaction"
        I["InteractionSession"]
        J["InteractionMessage"]
    end

    B -- "manages" --> I
    C -- "renders" --> J
```

**Sources:** [packages/cli/src/tui/app.ts:72-130](), [packages/cli/src/tui/dashboard.tsx:66-160](), [packages/cli/src/tui/dashboard.tsx:162-181]()

## Dashboard & Components

The TUI utilizes a set of specialized components to provide real-time feedback and a modern terminal experience.

*   **InkTuiDashboard**: The primary layout component that assembles the header, message rows, and input area [packages/cli/src/tui/dashboard.tsx:66-160]().
*   **Composer**: A rich input area supporting multi-line text, a simulated cursor, and placeholder states [packages/cli/src/tui/dashboard.tsx:107-135]().
*   **Slash Commands**: A tab-completion system for quick access to intents like `/write`, `/books`, and `/depth` [packages/cli/src/tui/slash-autocomplete.ts:1-17]().
*   **Execution Badges**: Visual indicators (e.g., "Thinking", "Writing", "Auditing") that reflect the current state of the multi-agent pipeline via the `ExecutionBadge` component [packages/cli/src/tui/dashboard.tsx:154-156]().
*   **Theme System**: A unified color palette (`WARM_ACCENT`, `WARM_BORDER`, `WARM_MUTED`) with specific considerations for `isAppleTerminal` compatibility [packages/cli/src/tui/theme.ts:1-18]().

For details, see [TUI Dashboard & Components](#11.1).

**Sources:** [packages/cli/src/tui/dashboard.tsx:66-160](), [packages/cli/src/tui/theme.ts:1-18](), [packages/cli/src/tui/slash-autocomplete.ts:1-17]()

## Interaction & Session Management

The TUI is not just a display layer; it manages a complex lifecycle from project discovery to persistent session state.

### Startup and Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "launchTui (app.ts)"
    participant Effects as "animateStartup (effects.ts)"
    participant Core as "processTuiAgentInput"
    participant Session as "session-store.ts"

    User->>CLI: inkos tui
    CLI->>CLI: "resolveProjectRoot()"
    CLI->>CLI: "ensureProject() / interactiveLlmSetup()"
    CLI->>Effects: "animateStartup() (ASCII Logo)"
    CLI->>Session: "loadProjectSession()"
    CLI->>User: Render "InkTuiApp"
    User->>CLI: Input (e.g., "/write")
    CLI->>Core: "processTuiAgentInput()"
    CLI->>Session: "persistProjectSession()"
    CLI->>User: Update Dashboard (Streaming)
```

*   **Project Validation**: The TUI automatically detects the project root via `resolveProjectRoot` and ensures LLM configurations are present via `ensureProject` before launching [packages/cli/src/tui/app.ts:75-86]().
*   **Input Processing**: User inputs are routed through `processTuiAgentInput`, which interacts with the agent-based interaction kernel [packages/cli/src/tui/dashboard.tsx:7-11]().
*   **Session Persistence**: Conversations and execution states are loaded via `loadProjectSession` and persisted to disk, allowing users to resume sessions later [packages/cli/src/tui/app.ts:92-93]().
*   **Animations**: The `ThemedSpinner` class and `animateStartup` function provide high-fidelity visual feedback using ANSI escape codes defined in `ansi.ts` [packages/cli/src/tui/effects.ts:96-157](), [packages/cli/src/tui/effects.ts:195-239]().

For details, see [TUI Interaction & Session](#11.2).

**Sources:** [packages/cli/src/tui/app.ts:72-130](), [packages/cli/src/tui/effects.ts:195-239](), [packages/cli/src/tui/dashboard.tsx:162-181]()

## Shared Interaction Kernel

A critical design feature of the TUI is its reliance on the shared interaction kernel. Both the TUI and Studio use the same underlying logic for handling natural language and slash commands. This ensures that:
1.  **Slash Commands**: Commands like `/write` or `/truth` behave identically in the terminal and the web [packages/cli/src/tui/slash-autocomplete.ts:1-17]().
2.  **Streaming Responses**: Handled via a `chatStreamBridge` that allows the UI to react to incremental text deltas from the LLM [packages/cli/src/tui/app.ts:98-99]().
3.  **Dashboard View Model**: The `buildDashboardViewModel` transforms raw `InteractionSession` data into a renderable state used to drive the TUI display [packages/cli/src/tui/dashboard-model.ts:55-132]().

**Sources:** [packages/cli/src/tui/app.ts:98-125](), [packages/cli/src/tui/dashboard-model.ts:55-132](), [packages/cli/src/tui/dashboard.tsx:7-11]()

---

# Page: TUI Dashboard & Components

# TUI Dashboard & Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/cli/src/__tests__/tui-composer-caret.test.ts
- packages/cli/src/__tests__/tui-composer-display.test.ts
- packages/cli/src/__tests__/tui-dashboard.test.tsx
- packages/cli/src/__tests__/tui-input-chrome.test.ts
- packages/cli/src/__tests__/tui-layout.test.ts
- packages/cli/src/__tests__/tui-slash-autocomplete.test.ts
- packages/cli/src/tui/__tests__/markdown.test.ts
- packages/cli/src/tui/ansi.ts
- packages/cli/src/tui/app.ts
- packages/cli/src/tui/composer-caret.ts
- packages/cli/src/tui/composer-display.ts
- packages/cli/src/tui/dashboard-model.ts
- packages/cli/src/tui/dashboard.tsx
- packages/cli/src/tui/effects.ts
- packages/cli/src/tui/i18n.ts
- packages/cli/src/tui/markdown.ts
- packages/cli/src/tui/slash-autocomplete.ts
- packages/cli/src/tui/theme.ts

</details>



The InkOS Terminal User Interface (TUI) provides a high-fidelity, interactive dashboard for novel production. Built using **React** and **Ink**, it translates the complex multi-agent state into a "codex-like" single-column interface. It shares the same interaction kernel as the Studio web workbench, ensuring parity between CLI and Web experiences.

### Component Architecture

The TUI is anchored by the `InkTuiApp` component, which manages the terminal lifecycle, and the `InkTuiDashboard` component, which handles the visual rendering of the session state.

#### TUI Interaction Flow
This diagram illustrates how user input travels from the terminal through the TUI components into the core interaction kernel.

"TUI Interaction Flow"
```mermaid
graph TD
    User["User Input"] --> InkTuiApp["InkTuiApp (packages/cli/src/tui/dashboard.tsx)"]
    InkTuiApp --> InputProcessor["processTuiAgentInput (packages/cli/src/tui/agent-input.js)"]
    InkTuiApp --> SessionStore["loadProjectSession / persistProjectSession (packages/cli/src/tui/session-store.js)"]
    
    subgraph "UI Rendering Pipeline"
        InkTuiApp --> ViewModel["buildDashboardViewModel (packages/cli/src/tui/dashboard-model.ts)"]
        ViewModel --> InkTuiDashboard["InkTuiDashboard (packages/cli/src/tui/dashboard.tsx)"]
        InkTuiDashboard --> Composer["renderComposerDisplay (packages/cli/src/tui/composer-display.ts)"]
        InkTuiDashboard --> Markdown["renderMarkdown (packages/cli/src/tui/markdown.ts)"]
    end

    InputProcessor --> CoreKernel["Interaction Kernel (packages/core)"]
```
Sources: [packages/cli/src/tui/dashboard.tsx:162-181](), [packages/cli/src/tui/dashboard.tsx:66-79](), [packages/cli/src/tui/dashboard-model.ts:55-132](), [packages/cli/src/tui/app.ts:114-124]()

### Startup and Lifecycle

Before the dashboard renders, the TUI executes a startup sequence handled by `launchTui` [packages/cli/src/tui/app.ts:72-130]().

*   **Project Resolution**: `resolveProjectRoot` determines if the CWD is a book subdirectory and moves up to the project root if necessary [packages/cli/src/tui/app.ts:57-70]().
*   **Environment Check**: Validates LLM configuration via `ensureProject` and `interactiveLlmSetup` [packages/cli/src/tui/app.ts:76-86]().
*   **Animation**: `animateStartup` provides a line-by-line ASCII logo animation and project metadata summary before initializing the Ink renderer [packages/cli/src/tui/effects.ts:195-239]().
*   **Error Suppression**: The TUI suppresses `ExperimentalWarning` messages from Node.js to prevent visual corruption of the Ink layout [packages/cli/src/tui/app.ts:100-109]().

Sources: [packages/cli/src/tui/app.ts:44-130](), [packages/cli/src/tui/effects.ts:195-239]()

### InkTuiDashboard & ViewModel

The `InkTuiDashboard` is a functional component that consumes an `InteractionSession` and renders the visual stack. To keep the view logic clean, it utilizes a **ViewModel** pattern.

*   **`buildDashboardViewModel`**: Transforms the raw `InteractionSession` (messages, events, execution status) into display-ready strings and rows. It handles logic like truncating long event summaries via `compactInline` and filtering messages by timestamp [packages/cli/src/tui/dashboard-model.ts:55-120]().
*   **Header Bar**: Displays a breadcrumb of metadata including project name, active book title, thinking depth, and message count [packages/cli/src/tui/dashboard-model.ts:98-105]().
*   **Conversation Area**: Renders a list of `ConversationRow` components. It uses `renderMarkdown` to process assistant responses into terminal-safe formatted text [packages/cli/src/tui/dashboard.tsx:93-101]().
*   **Execution Status**: Provides two lines of status: a primary line showing stage and model, and a secondary line showing the most recent event summary or pending decision [packages/cli/src/tui/dashboard-model.ts:106-119]().

Sources: [packages/cli/src/tui/dashboard.tsx:66-160](), [packages/cli/src/tui/dashboard-model.ts:22-39]()

### Composer & Slash Commands

The input area, referred to as the **Composer**, supports both natural language and specific slash commands with Tab autocomplete.

#### Composer Display Logic
The `renderComposerDisplay` function determines the text layout inside the input box, including the placement of the "low-frequency bar cursor" (`│`) [packages/cli/src/tui/dashboard.tsx:81]().

| Feature | Implementation |
| :--- | :--- |
| **Caret State** | Managed by `resolveComposerCaretState`. The cursor is hidden during submission to prevent visual artifacts [packages/cli/src/tui/dashboard.tsx:9](). |
| **Autocomplete** | `getSlashSuggestions` filters the `SLASH_COMMANDS` list (e.g., `/write`, `/truth`, `/depth`) based on current input [packages/cli/src/tui/slash-autocomplete.ts:1-28](). |
| **Navigation** | Users can cycle through suggestions using arrow keys, managed by `getNextSlashSelection` [packages/cli/src/tui/slash-autocomplete.ts:30-44](). |
| **Application** | `applySlashSuggestion` inserts the selected command stem followed by a space if arguments are expected [packages/cli/src/tui/slash-autocomplete.ts:46-62](). |

#### Execution Badges
The dashboard displays an `ExecutionBadge` next to the status line. The badge color and label change based on the `ExecutionStatus` (e.g., `writing`, `thinking`, `idle`) [packages/cli/src/tui/dashboard.tsx:153-156](). During background operations, the `ThemedSpinner` class provides specific animation frames (e.g., `WRITE_FRAMES`, `SCAN_FRAMES`) to reflect the agent's current activity [packages/cli/src/tui/effects.ts:29-92]().

Sources: [packages/cli/src/tui/slash-autocomplete.ts:1-63](), [packages/cli/src/tui/effects.ts:29-92](), [packages/cli/src/tui/dashboard.tsx:81-156]()

### Markdown & Terminal Compatibility

InkOS uses a custom Markdown rendering pipeline to ensure complex outputs (like tables or bold text) render correctly across different terminal emulators.

*   **`renderMarkdown`**: Uses `marked-terminal` but applies significant post-processing to avoid breaking Ink's color system [packages/cli/src/tui/markdown.ts:53-64]().
*   **ANSI Handling**: It strips `\x1b[0m` (full reset) codes that would otherwise override the colors set by Ink's `<Text>` components, ensuring the "Warm" theme persists [packages/cli/src/tui/markdown.ts:35-40]().
*   **Apple Terminal Compatibility**: Detected via `isAppleTerminal` (checking `TERM_PROGRAM`). On Apple Terminal, the system uses `postProcessPlain` to strip ANSI codes while preserving Unicode box-drawing characters (┌─┐│└┘) for tables [packages/cli/src/tui/theme.ts:1-2](), [packages/cli/src/tui/markdown.ts:47-51]().
*   **Formatting Conversion**: Automatically converts `* ` bullets to `· ` and `**text**` markers to ANSI bold codes (`\x1b[1m`) for supported terminals [packages/cli/src/tui/markdown.ts:38-39]().

Sources: [packages/cli/src/tui/markdown.ts:1-64](), [packages/cli/src/tui/theme.ts:1-2]()

### Theme & Color System

The TUI uses a "Warm" theme palette designed for long-form writing and reading in the terminal, utilizing hex colors that are compatible with modern terminal emulators.

"TUI Theme Entity Mapping"
```mermaid
graph LR
    subgraph "Color Constants (packages/cli/src/tui/theme.ts)"
        WARM_ACCENT["WARM_ACCENT (#c88a56)"]
        WARM_REPLY["WARM_REPLY (#f0e6d8)"]
        STATUS_ACTIVE["STATUS_ACTIVE (#d4a76a)"]
        ROLE_USER["ROLE_USER (#a8c4d4)"]
        ROLE_SYSTEM["ROLE_SYSTEM (#b8a8d0)"]
    end

    subgraph "UI Elements (packages/cli/src/tui/dashboard.tsx)"
        Cursor["Composer Cursor"]
        InputText["User Input Text"]
        Border["Composer Border"]
        UserLabel["User Role Label"]
        SysLabel["System Role Label"]
    end

    WARM_ACCENT --> Cursor
    WARM_REPLY --> InputText
    STATUS_ACTIVE --> Border
    ROLE_USER --> UserLabel
    ROLE_SYSTEM --> SysLabel
```

| Constant | Value | Purpose |
| :--- | :--- | :--- |
| `WARM_ACCENT` | `#c88a56` | Primary brand color, used for cursors and active icons [packages/cli/src/tui/theme.ts:4](). |
| `WARM_MUTED` | `#8f8374` | Used for timestamps and secondary metadata [packages/cli/src/tui/theme.ts:5](). |
| `STATUS_SUCCESS`| `#7ec87e` | Used for completed stages [packages/cli/src/tui/theme.ts:10](). |
| `WARM_REPLY` | `#f0e6d8` | Used for text generated by the AI [packages/cli/src/tui/theme.ts:6](). |
| `ROLE_USER` | `#a8c4d4` | Color for the user's name/role label [packages/cli/src/tui/theme.ts:16](). |

Sources: [packages/cli/src/tui/theme.ts:1-18](), [packages/cli/src/tui/dashboard.tsx:112-135]()

### Streaming Responses

Assistant responses are handled via a streaming bridge to provide immediate feedback.

1.  **Chunk Arrival**: As the LLM provides tokens, the `chatStreamBridge.onTextDelta` callback is triggered [packages/cli/src/tui/app.ts:98]().
2.  **State Update**: `appendStreamingAssistantChunk` updates the session's message list in real-time by appending to the last assistant message [packages/cli/src/tui/dashboard.tsx:11]().
3.  **Re-render**: React detects the state change in the `session` object, triggering a re-render of the `ConversationRow` which passes the partial text through `renderMarkdown` [packages/cli/src/tui/dashboard.tsx:95]().

Sources: [packages/cli/src/tui/app.ts:98-124](), [packages/cli/src/tui/dashboard.tsx:11-95]()

---

# Page: TUI Interaction & Session

# TUI Interaction & Session

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/cli/src/__tests__/interact-command.test.ts
- packages/cli/src/__tests__/tui-activity-state.test.ts
- packages/cli/src/__tests__/tui-agent-session.test.ts
- packages/cli/src/__tests__/tui-chat-depth.test.ts
- packages/cli/src/__tests__/tui-effects-i18n.test.ts
- packages/cli/src/__tests__/tui-i18n.test.ts
- packages/cli/src/__tests__/tui-input-chrome.test.ts
- packages/cli/src/__tests__/tui-layout.test.ts
- packages/cli/src/commands/agent.ts
- packages/cli/src/commands/interact.ts
- packages/cli/src/tui/activity-state.ts
- packages/cli/src/tui/agent-input.ts
- packages/cli/src/tui/ansi.ts
- packages/cli/src/tui/app.ts
- packages/cli/src/tui/chat-depth.ts
- packages/cli/src/tui/effects.ts
- packages/cli/src/tui/setup.ts

</details>



The Terminal User Interface (TUI) serves as the primary interactive dashboard for InkOS. It provides a React-based environment (via Ink) for managing book projects, executing writing pipelines, and interacting with the natural language agent. This page documents the startup lifecycle, input processing, and the session management system that maintains state across interactions.

## TUI Startup Pipeline

The startup process in `launchTui` [packages/cli/src/tui/app.ts:72-130]() ensures the environment is valid before rendering the interface. It follows a strict sequence of resolution and validation.

### Startup Sequence
1.  **Root Resolution**: The system calls `resolveProjectRoot` [packages/cli/src/tui/app.ts:57-70]() to determine if the current working directory is a book sub-folder or the project root.
2.  **Project Validation**: `ensureProject` [packages/cli/src/tui/setup.ts:159-169]() checks for the existence of `inkos.json`. If missing, it triggers an `autoInit` [packages/cli/src/tui/setup.ts:221-235]().
3.  **LLM Configuration Check**: If no LLM settings are detected, the TUI initiates `interactiveLlmSetup` [packages/cli/src/tui/setup.ts:171-219](), which guides the user through provider selection (OpenAI, Anthropic, kkaiapi, or Custom) and API key entry.
4.  **Session Loading**: The system loads the persistent session via `loadProjectSession` [packages/cli/src/tui/app.ts:92-92]().
5.  **Startup Animation**: `animateStartup` [packages/cli/src/tui/effects.ts:195-240]() renders the ASCII logo, project metadata, and model information.
6.  **App Rendering**: Finally, `render` from Ink is called to mount the `InkTuiApp` [packages/cli/src/tui/app.ts:114-124]().

### Startup Flow Diagram
The following diagram illustrates the transition from the shell environment to the interactive React TUI.

**TUI Initialization Flow**
```mermaid
graph TD
    subgraph "Shell_Environment"
        [START] --> ["resolveProjectRoot()"]
    end

    subgraph "Validation_Phase"
        ["resolveProjectRoot()"] --> ["ensureProject()"]
        ["ensureProject()"] --> Q_LLM{"hasLlmConfig?"}
        Q_LLM -- "No" --> ["interactiveLlmSetup()"]
        Q_LLM -- "Yes" --> ["loadProjectSession()"]
    end

    subgraph "UI_Mounting"
        ["loadProjectSession()"] --> ["detectModelInfo()"]
        ["detectModelInfo()"] --> ["animateStartup()"]
        ["animateStartup()"] --> ["InkTuiApp"]
    end
```
Sources: [packages/cli/src/tui/app.ts:72-130](), [packages/cli/src/tui/setup.ts:159-170](), [packages/cli/src/tui/effects.ts:195-212]()

## Input Processing & Interaction Loop

User input in the TUI is processed by `processTuiAgentInput` [packages/cli/src/tui/agent-input.ts:11-113](), which bridges the terminal interface to the core multi-agent session logic.

### processTuiAgentInput Lifecycle
1.  **Context Preparation**: Loads project configuration and initializes an `LLMClient` and `PipelineRunner` [packages/cli/src/tui/agent-input.ts:18-22]().
2.  **Intent Detection**: Determines if the input is a "slash command" (e.g., `/write`, `/create`) or free-text [packages/cli/src/tui/agent-input.ts:44-50]().
3.  **Agent Session Execution**: Calls `runAgentSession` [packages/cli/src/tui/agent-input.ts:52-74]() from `@actalk/inkos-core`. This triggers the natural language agent to use tools (like `sub_agent` or `write`) based on the input.
4.  **Streaming Feedback**: Uses `onTextDelta` to stream assistant responses back to the TUI [packages/cli/src/tui/agent-input.ts:66-70]().
5.  **Session Update**: Appends new messages and updates the `activeBookId` if a new book was created during the session [packages/cli/src/tui/agent-input.ts:75-106]().
6.  **Persistence**: Saves the updated session to disk via `persistProjectSession` [packages/cli/src/tui/agent-input.ts:108-108]().

### Interaction Mapping
This diagram maps TUI input concepts to the underlying core interaction entities.

**TUI to Core Interaction Mapping**
```mermaid
graph LR
    subgraph "TUI_Space"
        ["User_Input_String"]
        ["processTuiAgentInput()"]
    end

    subgraph "Core_Entity_Space"
        ["runAgentSession()"]
        ["PipelineRunner"]
        ["InteractionSession"]
    end

    ["User_Input_String"] --> ["processTuiAgentInput()"]
    ["processTuiAgentInput()"] --> ["runAgentSession()"]
    ["PipelineRunner"] -->|"Executes_Tools"| ["runAgentSession()"]
    ["runAgentSession()"] -->|"Updates"| ["InteractionSession"]
    ["InteractionSession"] -->|"Persist"| [".inkos/session.json"]
```
Sources: [packages/cli/src/tui/agent-input.ts:11-113](), [packages/cli/src/commands/interact.ts:81-94]()

## Session Persistence & Chat Depth

The TUI maintains a persistent state across restarts using a JSON-based session store located within the project root.

### Session Management
*   **Persistence**: Sessions are managed via `loadProjectSession` and `persistProjectSession` [packages/cli/src/tui/session-store.ts]().
*   **Active Context**: The `InteractionSession` tracks the `activeBookId`, `activeChapterNumber`, and the `currentExecution` status (e.g., "planning", "completed") [packages/cli/src/tui/agent-input.ts:29-37]().
*   **Message History**: Interactions are stored as a list of messages, allowing the assistant to maintain context within a session [packages/cli/src/tui/agent-input.ts:25-27]().

### Chat Depth Profiles
The system supports different "depths" for chat interactions, configured via `resolveChatDepthProfile` [packages/cli/src/tui/chat-depth.ts:10-22](). This controls the LLM's creativity and verbosity.

| Profile | Temperature | Max Tokens | Description |
| :--- | :--- | :--- | :--- |
| `light` | 0.3 | 160 | Fast, concise responses. |
| `normal` | 0.4 | Undefined | Balanced; allows the model to decide length. |
| `deep` | 0.45 | 420 | Detailed analysis and creative suggestions. |

Sources: [packages/cli/src/tui/chat-depth.ts:1-23](), [packages/cli/src/tui/app.ts:92-92](), [packages/cli/src/tui/agent-input.ts:108-108]()

## Themed Animation System

InkOS uses a custom animation system to provide visual feedback during long-running operations.

### ThemedSpinner
The `ThemedSpinner` class [packages/cli/src/tui/effects.ts:96-157]() manages terminal animations using ANSI escape codes. It supports multiple operation themes defined in `THEMES` [packages/cli/src/tui/effects.ts:35-92]().

| Theme | Icon | Color | Frames | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `thinking` | ◇ | Cyan | Dots | General LLM processing. |
| `writing` | ✎ | Magenta | Pencil | Chapter content generation. |
| `auditing` | ◉ | Yellow | Scan bars | Continuity and quality checks. |
| `revising` | ✂ | Blue | Waves | Applying edits or polish. |
| `planning` | ◈ | Cyan | Pulse | Outline and intent generation. |
| `composing` | ❖ | Green | Pulse | RuleStack and context compilation. |

### Animation Logic
The spinner uses `setInterval` (typically every 120ms) to cycle through frames and update the `process.stdout` stream [packages/cli/src/tui/effects.ts:112-123](). It automatically hides the cursor during animation using `hideCursor` and restores it with `showCursor` upon completion or failure [packages/cli/src/tui/ansi.ts:33-34]().

Sources: [packages/cli/src/tui/effects.ts:35-157](), [packages/cli/src/tui/ansi.ts:33-35]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/bug_report.yml
- .github/ISSUE_TEMPLATE/config.yml
- .github/ISSUE_TEMPLATE/feature_request.yml
- CHANGELOG.md
- CONTRIBUTING.md
- package.json
- packages/cli/package.json
- packages/core/package.json
- packages/studio/package.json
- pnpm-lock.yaml

</details>



This guide is intended for developers who want to contribute to InkOS or extend its functionality. It covers the development environment setup, monorepo structure, build system, and common development workflows.

For detailed information about specific aspects of development:
- Project structure and organization: see [Project Structure](#12.1)
- Daily development workflows and scripts: see [Development Workflow](#12.2)
- Adding new agents, commands, or genres: see [Extending the System](#12.3)

For understanding the overall architecture before modifying code, refer to the [Architecture](#3) section.

## Development Environment Requirements

InkOS is built as a pnpm workspace monorepo with the following requirements:

| Requirement | Version | Notes |
|------------|---------|-------|
| Node.js | >=20.0.0 | ESM modules required [package.json:38]() |
| pnpm | >=9.0.0 | Workspace features used [package.json:39]() |
| TypeScript | ^5.8.0 | Shared across packages [packages/core/package.json:69]() |

All packages are configured as ESM modules (`"type": "module"` in [packages/cli/package.json:24]() and [packages/core/package.json:20]()). The codebase uses TypeScript for type safety and compiles to JavaScript in the `dist/` directories.

**Sources:** [package.json:37-40](), [packages/cli/package.json:24](), [packages/core/package.json:20](), [CONTRIBUTING.md:13]()

## Monorepo Architecture

InkOS uses a three-package monorepo structure with workspace dependencies. Version 1.6.0 introduces a unified interaction kernel shared across CLI, TUI, and Studio, along with the Skill system and Interactive Film capabilities [CHANGELOG.md:3-16]().

```mermaid
graph TB
    subgraph "Root Workspace (inkos)"
        rootPkg["package.json<br/>Workspace orchestration<br/>version: 1.6.0"]
        scripts["scripts/<br/>prepare-package-for-publish.mjs<br/>verify-no-workspace-protocol.mjs"]
    end
    
    subgraph cli["packages/cli"]
        cliPkg["package.json<br/>@actalk/inkos<br/>version: 1.6.0"]
        cliSrc["src/<br/>CLI + TUI (React/Ink)"]
        cliDist["dist/<br/>Compiled JS<br/>Binary: inkos"]
    end
    
    subgraph core["packages/core"]
        corePkg["package.json<br/>@actalk/inkos-core<br/>version: 1.6.0"]
        coreSrc["src/<br/>Agents, Pipeline, State"]
        coreDist["dist/<br/>Library exports"]
        coreGenres["genres/<br/>Genre profile configs"]
    end

    subgraph studio["packages/studio"]
        studioPkg["package.json<br/>@actalk/inkos-studio<br/>version: 1.6.0"]
        studioSrc["src/<br/>Hono API + Vite/React UI"]
        studioDist["dist/<br/>Static assets + Server JS"]
    end
    
    rootPkg --> cliPkg
    rootPkg --> corePkg
    rootPkg --> studioPkg
    
    cliPkg -->|"workspace:*"| corePkg
    cliPkg -->|"workspace:*"| studioPkg
    studioPkg -->|"workspace:*"| corePkg
    
    cliSrc -->|"tsc"| cliDist
    coreSrc -->|"tsc"| coreDist
    studioSrc -->|"vite/tsc"| studioDist
    
    scripts -.->|"prepack/publish"| cliPkg
    scripts -.->|"prepack/publish"| corePkg
    scripts -.->|"prepack/publish"| studioPkg
```

**Sources:** [package.json:1-47](), [packages/cli/package.json:1-75](), [packages/core/package.json:1-72](), [packages/studio/package.json:1-76]()

### Package Responsibilities

The monorepo separates concerns into three primary packages:

**`@actalk/inkos` (packages/cli)**
- Provides the `inkos` command-line binary [packages/cli/package.json:25-27]().
- Implements the TUI (Terminal User Interface) using React and Ink [packages/cli/package.json:57-61]().
- Includes the `inkos interact` command for OpenClaw compatibility [CHANGELOG.md:36]().

**`@actalk/inkos-core` (packages/core)**
- Exports the library API for agents, pipeline, and state management [packages/core/package.json:21-36]().
- Contains all business logic, genre profile configurations, and the interactive-film evaluator [packages/core/package.json:28-35,40]().
- Implements the 10-agent pipeline (Radar to Reviser) [packages/core/package.json:4]().

**`@actalk/inkos-studio` (packages/studio)**
- Provides the Web Workbench interface.
- Includes a Hono-based Node.js server (`src/api/index.ts`) and a Vite-powered React frontend [packages/studio/package.json:22-24,48]().
- Supports real-time SSE updates, the "InkOS Play" open-world mode, and the new Skill system [CHANGELOG.md:9-15]().

**Sources:** [packages/cli/package.json:51-62](), [packages/core/package.json:57-66](), [packages/studio/package.json:33-60]()

## Workspace Scripts

The root `package.json` orchestrates workspace-wide operations using pnpm's recursive execution:

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `pnpm -r build` | Compile all packages to `dist/` [package.json:27]() |
| `dev` | `pnpm -r --parallel dev` | Parallel watch mode for all packages [package.json:28]() |
| `test` | `pnpm -r test` | Run vitest in all packages [package.json:29]() |
| `typecheck` | `pnpm -r typecheck` | TypeScript type checking without emit [package.json:31]() |
| `release` | `pnpm build && pnpm test` | Full validation before release [package.json:35]() |

**Sources:** [package.json:26-36]()

## Build and Compilation Process

```mermaid
graph LR
    subgraph "Source Files"
        cliTS["packages/cli/src/**/*.ts"]
        coreTS["packages/core/src/**/*.ts"]
        studioTS["packages/studio/src/**/*.{ts,tsx}"]
    end
    
    subgraph "Compilers"
        tscCLI["tsc (CLI)"]
        tscCore["tsc (Core)"]
        viteStudio["Vite + tsc (Studio)"]
    end
    
    subgraph "Build Artifacts"
        cliJS["packages/cli/dist/"]
        coreJS["packages/core/dist/"]
        studioDist["packages/studio/dist/"]
    end
    
    cliTS --> tscCLI --> cliJS
    coreTS --> tscCore --> coreJS
    studioTS --> viteStudio --> studioDist
```

Both `cli` and `core` use standard TypeScript compilation with `tsc`. `studio` uses a hybrid approach: `vite build` for the client-side React app and `tsc` for the Hono server [packages/studio/package.json:25-27]().

**Sources:** [packages/cli/package.json:44](), [packages/core/package.json:52](), [packages/studio/package.json:25-27]()

## Publishing Workflow

The publishing process uses lifecycle hooks and specialized scripts to manage workspace dependencies:

1. **prepack** (`prepare-package-for-publish.mjs`): Converts `workspace:*` dependencies to concrete version numbers [packages/cli/package.json:40]().
2. **verify** (`verify-no-workspace-protocol.mjs`): Ensures no workspace protocols leak into the final manifest [package.json:33]().
3. **postpack** (`restore-package-json.mjs`): Restores the original `package.json` with `workspace:*` [packages/cli/package.json:41]().

**Sources:** [packages/cli/package.json:40-42](), [packages/core/package.json:49-51](), [packages/studio/package.json:19-21](), [package.json:33]()

## Development Workflow Example

Typical development cycle:

```bash
# Initial setup
pnpm install

# Start parallel watch mode (CLI, Core, Studio)
pnpm dev

# Run tests for a specific package
pnpm --filter @actalk/inkos-core test

# Run type checking
pnpm typecheck
```

For detailed development workflows including testing strategies and debugging, see [Development Workflow](#12.2).

**Sources:** [package.json:27-31](), [CONTRIBUTING.md:5-11]()

## Testing Infrastructure

All packages use Vitest for testing. 

| Package | Test Command | Notes |
|---------|-------------|-------|
| CLI | `vitest run --passWithNoTests` | Includes TUI component tests [packages/cli/package.json:47]() |
| Core | `vitest run` | Covers agents and pipeline logic [packages/core/package.json:54]() |
| Studio | `vitest run` | API and frontend logic tests [packages/studio/package.json:29]() |

**Sources:** [packages/cli/package.json:47,69](), [packages/core/package.json:54,70](), [packages/studio/package.json:29,73]()

## Version Management

All packages share a synchronized version number (currently 1.6.0):
- Root `package.json`: `"version": "1.6.0"` [package.json:3]()
- CLI `package.json`: `"version": "1.6.0"` [packages/cli/package.json:3]()
- Core `package.json`: `"version": "1.6.0"` [packages/core/package.json:3]()
- Studio `package.json`: `"version": "1.6.0"` [packages/studio/package.json:3]()

**Sources:** [package.json:3](), [packages/cli/package.json:3](), [packages/core/package.json:3](), [packages/studio/package.json:3]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/bug_report.yml
- .github/ISSUE_TEMPLATE/config.yml
- .github/ISSUE_TEMPLATE/feature_request.yml
- .github/workflows/ci.yml
- .github/workflows/release.yml
- .gitignore
- .node-version
- .nvmrc
- CHANGELOG.md
- CONTRIBUTING.md
- package.json
- packages/cli/package.json
- packages/cli/src/__tests__/publish-package.test.ts
- packages/cli/src/commands/analytics.ts
- packages/core/package.json
- packages/core/src/__tests__/pipeline-runner-memory-sync.test.ts
- packages/studio/package.json
- pnpm-lock.yaml
- scripts/verify-no-workspace-protocol.mjs

</details>



This page documents the physical organization of the InkOS codebase: the monorepo layout, package structure, build system, and CI/CD workflows. It covers the repository's directory structure, package interdependencies, and the automation scripts that manage the publishing lifecycle. For information about the logical architecture and system components, see [System Overview]().

---

## Monorepo Organization

InkOS is organized as a **pnpm workspace monorepo**. It contains three primary packages: `@actalk/inkos` (CLI & TUI), `@actalk/inkos-core` (Engine), and `@actalk/inkos-studio` (Web Workbench). The root directory coordinates workspace-level operations, testing, and release flows.

### Repository Structure

```mermaid
graph TB
    Root["Root Directory<br/>(inkos/)"]
    
    Root --> PackagesDir["packages/"]
    Root --> Scripts["scripts/"]
    Root --> Workflows[".github/workflows/"]
    
    PackagesDir --> CLI["cli/<br/>(@actalk/inkos)"]
    PackagesDir --> Core["core/<br/>(@actalk/inkos-core)"]
    PackagesDir --> Studio["studio/<br/>(@actalk/inkos-studio)"]
    
    CLI --> CLISrc["src/commands/<br/>(CLI Implementation)"]
    CLI --> CLITests["src/__tests__/<br/>(Integration Tests)"]
    
    Core --> CoreSrc["src/agents/<br/>(LLM Logic)"]
    Core --> CoreState["src/state/<br/>(StateManager)"]
    
    Studio --> StudioSrc["src/api/<br/>(Hono Server)"]
    Studio --> StudioWeb["src/pages/<br/>(React/Vite App)"]
    
    Scripts --> SetVer["set-package-versions.mjs"]
    Scripts --> Verify["verify-no-workspace-protocol.mjs"]
    Scripts --> Audit["audit-semantic-patterns.mjs"]
    
    Workflows --> CI["ci.yml"]
    Workflows --> Release["release.yml"]
```

**Sources:** [package.json:23-25](), [packages/cli/package.json:33-37](), [packages/core/package.json:43-47](), [packages/studio/package.json:13-17]()

---

## Package Interdependencies

The packages utilize the `workspace:*` protocol to link internal dependencies during development. This ensures that changes in `core` are immediately available to `cli` and `studio` without requiring a publish step.

### Dependency Flow

| Package | Depends On | Protocol | Purpose |
|---------|------------|----------|---------|
| `packages/cli` | `@actalk/inkos-core`, `@actalk/inkos-studio` | `workspace:*` | CLI uses Core for engine logic and Studio for web-based commands [packages/cli/package.json:52-53](). |
| `packages/studio` | `@actalk/inkos-core` | `workspace:*` | Web API uses Core for book management and agent execution [packages/studio/package.json:34-34](). |
| `packages/core` | None (Internal) | N/A | Contains the fundamental engine and agent definitions [packages/core/package.json:2-4](). |

```mermaid
graph LR
    CLI["@actalk/inkos<br/>(packages/cli)"]
    Studio["@actalk/inkos-studio<br/>(packages/studio)"]
    Core["@actalk/inkos-core<br/>(packages/core)"]
    
    CLI -->|"workspace:*"| Core
    CLI -->|"workspace:*"| Studio
    Studio -->|"workspace:*"| Core
```

**Sources:** [packages/cli/package.json:51-53](), [packages/studio/package.json:33-34](), [packages/cli/src/__tests__/publish-package.test.ts:120-125]()

---

## Build System & Scripts

InkOS uses **pnpm workspaces** for dependency management, **tsc** (TypeScript) for backend compilation, and **Vite** for the Studio frontend.

### Automation Scripts (`scripts/`)

The repository includes specialized scripts to handle monorepo-specific challenges, particularly around publishing to npm:

1.  **`set-package-versions.mjs`**: Updates the `version` field in all `package.json` files and updates internal `workspace:*` dependencies to match the target version. This is critical for canary and release flows [packages/cli/src/__tests__/publish-package.test.ts:97-105]().
2.  **`prepare-package-for-publish.mjs`**: A `prepack` hook that replaces `workspace:*` specifiers with the actual version number in `package.json` before a tarball is generated [packages/cli/package.json:40-40](), [packages/core/package.json:49-49]().
3.  **`restore-package-json.mjs`**: A `postpack` hook that reverts `package.json` to its original development state after packing is complete [packages/cli/package.json:41-41](), [packages/core/package.json:50-50]().
4.  **`verify-no-workspace-protocol.mjs`**: A safety utility that checks if a package manifest is ready for publishing by ensuring no `workspace:` protocols remain. It is executed during `prepublishOnly` [packages/cli/package.json:42-42](), [package.json:33-33]().

### Build Lifecycle

| Command | Action |
|---------|--------|
| `pnpm install` | Installs dependencies using a frozen lockfile in CI [.github/workflows/ci.yml:30-30](). |
| `pnpm build` | Compiles all packages in the workspace recursively [package.json:27-27](). |
| `pnpm dev` | Runs `tsc --watch` or Vite dev servers across packages in parallel [package.json:28-28](). |
| `pnpm test` | Executes Vitest suites for all packages [package.json:29-29](). |

**Sources:** [package.json:26-36](), [packages/cli/package.json:38-50](), [packages/studio/package.json:18-32]()

---

## CI/CD Workflows

InkOS uses GitHub Actions for continuous integration and automated releases.

### CI Pipeline (`ci.yml`)
Runs on every push to `master`/`main` and all pull requests [.github/workflows/ci.yml:3-7]().
- **Matrix Build**: Tests against Node 20, 22, and 24 on both Ubuntu and Windows [.github/workflows/ci.yml:12-16]().
- **Validation**: Performs `pnpm build`, `pnpm test`, and a `verify-pack` step to ensure npm tarballs won't contain `workspace:` protocols [.github/workflows/ci.yml:31-32, 52-71]().

### Release Pipeline (`release.yml`)
Triggered by version tags (e.g., `v1.6.0`) [.github/workflows/release.yml:3-6]().
1.  **Smoke Test**: Verifies that the CLI can run `--help` and that `core` can be imported from its built distribution [.github/workflows/release.yml:54-60]().
2.  **Canary Publish**: Generates a unique canary version (e.g., `1.6.0-canary.X.Y`), rewrites manifests using `set-package-versions.mjs`, and publishes to npm with the `@canary` tag [.github/workflows/release.yml:104-134]().
3.  **Verify Canary**: Installs the newly published canary package in a temporary directory to confirm it functions correctly and contains no `workspace:` references [.github/workflows/release.yml:135-192]().
4.  **Final Release**: If canary verification passes, it publishes the final version to the `@latest` tag [.github/workflows/release.yml:193-222]().

**Sources:** [.github/workflows/ci.yml:1-72](), [.github/workflows/release.yml:1-222]()

---

## Technical Data Flow: Publishing

The following diagram illustrates how the build scripts and CI interact to transform a development monorepo into published npm packages.

```mermaid
sequenceDiagram
    participant CI as GitHub Action (release.yml)
    participant SV as set-package-versions.mjs
    participant PPP as prepare-package-for-publish.mjs
    participant NPM as npm registry
    participant RPJ as restore-package-json.mjs

    CI->>SV: Run with version "1.6.0"
    SV->>SV: Scan packages/ and root
    SV->>SV: Replace "workspace:*" with "1.6.0" in package.json files
    
    CI->>PPP: Run pnpm publish (triggers prepack)
    PPP->>PPP: Final validation of version strings
    
    CI->>NPM: Upload tarball (clean of workspace: protocol)
    
    CI->>RPJ: Publish finishes (triggers postpack)
    RPJ->>RPJ: Restore package.json to development state
```

**Sources:** [packages/cli/src/__tests__/publish-package.test.ts:63-118](), [.github/workflows/release.yml:112-116](), [packages/cli/package.json:40-41](), [packages/core/package.json:49-50]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .github/workflows/release.yml
- .gitignore
- .node-version
- .nvmrc
- packages/cli/src/__tests__/publish-package.test.ts
- packages/cli/src/commands/analytics.ts
- packages/cli/vitest.config.ts
- packages/core/src/__tests__/pipeline-runner-memory-sync.test.ts
- packages/core/vitest.config.ts
- packages/studio/e2e/authoring-confirm.spec.ts
- packages/studio/e2e/fixtures/seed-authoring-confirm.ts
- packages/studio/e2e/fixtures/seed-graph.ts
- packages/studio/e2e/global-setup.ts
- packages/studio/e2e/player.spec.ts
- packages/studio/playwright.config.ts
- packages/studio/src/App.test.ts
- packages/studio/src/hooks/use-book-activity.test.ts
- packages/studio/src/hooks/use-session-events.test.ts
- packages/studio/src/hooks/use-session-events.ts
- packages/studio/src/hooks/use-sse.test.ts
- packages/studio/src/hooks/use-sse.ts
- packages/studio/vitest.config.ts
- scripts/verify-no-workspace-protocol.mjs

</details>



This page documents the internal development processes for contributors to the InkOS codebase. It covers the monorepo orchestration, testing infrastructure, build pipelines, and the specialized scripts used for package publishing.

## Monorepo Architecture

InkOS is structured as a pnpm workspace monorepo. This allows for atomic changes across the core engine and the consumer interfaces while maintaining strict dependency boundaries.

| Package | Path | Role | Published Name |
| :--- | :--- | :--- | :--- |
| **Core** | `packages/core` | Agent logic, state management, LLM abstraction | `@actalk/inkos-core` |
| **CLI** | `packages/cli` | Commander.js commands, TUI, CLI entry point | `@actalk/inkos` |
| **Studio** | `packages/studio` | Hono API server and React/Vite web workbench | `@actalk/inkos-studio` |

The CLI and Studio packages depend on Core via the `workspace:*` protocol [packages/cli/src/__tests__/publish-package.test.ts:120-125](). This ensures that during development, they always use the local source code of the core engine.

**Code Entity Mapping: Workspace Dependencies**

```mermaid
graph TD
    subgraph "WorkspaceRoot"
        RootPkg["package.json"]
        ScriptsDir["scripts/"]
    end

    subgraph "Packages"
        CorePkg["@actalk/inkos-core<br/>(packages/core)"]
        CLIPkg["@actalk/inkos<br/>(packages/cli)"]
        StudioPkg["@actalk/inkos-studio<br/>(packages/studio)"]
    end

    CLIPkg -- "dependencies" --> CorePkg
    StudioPkg -- "dependencies" --> CorePkg
    
    ScriptsDir -- "set-package-versions.mjs" --> CorePkg
    ScriptsDir -- "set-package-versions.mjs" --> CLIPkg
    ScriptsDir -- "verify-no-workspace-protocol.mjs" --> CLIPkg

    style CorePkg stroke-width:2px
    style CLIPkg stroke-width:2px
    style StudioPkg stroke-width:2px
```

Sources: [packages/cli/src/__tests__/publish-package.test.ts:8-19](), [packages/cli/src/__tests__/publish-package.test.ts:120-125]()

## Development Scripts

The workflow is driven by a set of standardized scripts defined in the root and package-level `package.json` files.

### Parallel Execution
For active development, use the parallel dev mode:
```bash
pnpm dev --parallel
```
This triggers the `dev` script in all packages simultaneously. Because InkOS uses TypeScript watch mode, changes in `packages/core` are automatically recompiled and picked up by `packages/cli` or `packages/studio`.

### Core Workflow Commands
| Command | Action |
| :--- | :--- |
| `pnpm install` | Install dependencies and link workspace packages [ .github/workflows/ci.yml:30-30]() |
| `pnpm build` | Compile TypeScript to `dist/` using `tsc` [ .github/workflows/ci.yml:31-31]() |
| `pnpm test` | Run the Vitest suite across all packages [ .github/workflows/ci.yml:32-32]() |
| `pnpm --filter <pkg> typecheck` | Run `tsc --noEmit` to validate types [ .github/workflows/release.yml:32-33]() |

Sources: [ .github/workflows/ci.yml:30-32](), [ .github/workflows/release.yml:32-33]()

## Testing Infrastructure

InkOS uses **Vitest** for unit and integration testing. The testing strategy encompasses package-level isolation and end-to-end verification.

### Test Fixtures and State Synchronization
The system includes specialized tests to ensure state consistency across the multi-agent pipeline:
*   **Memory Sync**: `pipeline-runner-memory-sync.test.ts` verifies that `PipelineRunner` uses structured runtime state for narrative memory during `writeNextChapter` even if markdown projections (truth files) drift after persistence [packages/core/src/__tests__/pipeline-runner-memory-sync.test.ts:122-136]().
*   **Studio Hooks**: Extensive testing for SSE (Server-Sent Events) ensures the frontend correctly tracks background jobs. `use-book-activity.test.ts` verifies that `deriveBookActivity` correctly transitions book states from `writing` to `complete` or `error` based on `SSEMessage` sequences [packages/studio/src/hooks/use-book-activity.test.ts:16-49]().

### Studio End-to-End (E2E) Testing
Studio uses **Playwright** for E2E tests. The environment is configured to be deterministic:
*   **LLM Stubbing**: The E2E server is started with `INKOS_AGENT_LLM_STUB=1` to bypass real LLM calls and use deterministic stubs [packages/studio/playwright.config.ts:23-30]().
*   **Serial Execution**: Workers are restricted to 1 to prevent resource contention during long SSE turns [packages/studio/playwright.config.ts:17-17]().
*   **Global Setup**: The `globalSetup` script ensures `packages/core` is rebuilt before starting the test server to prevent stale `dist/` code from causing runtime divergence [packages/studio/playwright.config.ts:9-10]().

### CI/CD Pipeline
The GitHub Actions workflow (`ci.yml`) runs on every push and PR:
1.  **Build**: `pnpm install --frozen-lockfile` and `pnpm build` [ .github/workflows/ci.yml:30-31]().
2.  **Test**: `pnpm test` across supported Node versions (20, 22, 24) [ .github/workflows/ci.yml:16-32]().
3.  **Verify Pack**: A check ensures no `workspace:` protocols leak into the final tarballs using `npm pack` and `tar -xOf` [ .github/workflows/ci.yml:52-71]().

Sources: [packages/core/src/__tests__/pipeline-runner-memory-sync.test.ts:1-215](), [packages/studio/playwright.config.ts:1-36](), [ .github/workflows/ci.yml:9-72]()

## Publishing Workflow

Publishing is a multi-stage process handled by the `release.yml` workflow and utility scripts.

### Version Synchronization
The script `scripts/set-package-versions.mjs` updates the version across the root and all sub-packages, and normalizes internal dependencies [packages/cli/src/__tests__/publish-package.test.ts:63-118]().

### The Workspace Protocol Transformation
NPM does not support the `workspace:*` protocol. The pipeline handles this via:
1.  **Normalization**: `set-package-versions.mjs` replaces `workspace:*` with the target version string [packages/cli/src/__tests__/publish-package.test.ts:97-114]().
2.  **Verification**: `scripts/verify-no-workspace-protocol.mjs` runs as a `prepublishOnly` hook [packages/cli/src/__tests__/publish-package.test.ts:127-139](). It checks that all internal dependencies point to valid workspace versions.

**Data Flow: Publish Normalization**

```mermaid
sequenceDiagram
    participant CI as Release Workflow
    participant SPV as set-package-versions.mjs
    participant VNW as verify-no-workspace-protocol.mjs
    participant NPM as NPM Registry

    CI->>SPV: Run with version "0.4.8-canary.7"
    SPV->>SPV: Update packages/cli/package.json<br/>(workspace:* -> 0.4.8-canary.7)
    CI->>VNW: pnpm verify:publish-manifests
    VNW-->>CI: OK (All versions normalized)
    CI->>NPM: pnpm publish --tag canary
```

Sources: [packages/cli/src/__tests__/publish-package.test.ts:62-139](), [ .github/workflows/release.yml:104-119](), [scripts/verify-no-workspace-protocol.mjs:86-131]()

### Canary vs. Latest
The release workflow supports two release tracks:
*   **Canary**: Automatically triggered by tags. It appends the run number (e.g., `v0.4.8-canary.12.1`) and publishes with the `@canary` tag [ .github/workflows/release.yml:104-110]().
*   **Verification**: The `verify-canary` job installs the published package in a temp directory and checks for missing files (e.g., `dist/api/index.js`) or leaked workspace protocols [ .github/workflows/release.yml:135-192]().
*   **Latest**: Final release published to the default `@latest` tag after canary verification [ .github/workflows/release.yml:193-216]().

Sources: [ .github/workflows/release.yml:82-216]()

---

# Page: Extending the System

# Extending the System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/bug_report.yml
- .github/ISSUE_TEMPLATE/config.yml
- .github/ISSUE_TEMPLATE/feature_request.yml
- CONTRIBUTING.md
- packages/core/src/__tests__/external-skill-loader.test.ts
- packages/core/src/__tests__/skill-registry.test.ts
- packages/core/src/llm/providers/endpoints/bailian.ts
- packages/core/src/llm/providers/endpoints/bailianCodingPlan.ts
- packages/core/src/llm/providers/endpoints/infiniai.ts
- packages/core/src/llm/providers/endpoints/kimiCodingPlan.ts
- packages/core/src/llm/providers/endpoints/moonshot.ts
- packages/core/src/llm/providers/endpoints/opencodeCodingPlan.ts
- packages/core/src/llm/providers/endpoints/ppio.ts
- packages/core/src/llm/providers/endpoints/siliconcloud.ts
- packages/core/src/llm/providers/endpoints/volcengineCodingPlan.ts
- packages/core/src/llm/providers/types.ts
- packages/core/src/skills/builtin.ts
- packages/core/src/skills/external-loader.ts
- packages/core/src/skills/index.ts
- packages/core/src/skills/registry.ts
- packages/core/src/skills/types.ts

</details>



This document provides technical guidance for developers who want to extend InkOS with new agents, commands, genre profiles, audit dimensions, capability skills, or LLM provider presets. It covers the architectural extension points and implementation patterns used in the core and CLI packages.

## Extension Points Overview

InkOS provides six primary extension points:

| Extension Point | Use Case | Complexity | Key Files |
|----------------|----------|------------|-----------|
| **Capability Skills** | Add new domain-specific tools, prompts, and context rules | Medium | [packages/core/src/skills/types.ts:19-32]() |
| **Custom Agents** | Add specialized writing/analysis agents | Medium | [packages/core/src/agents/base.ts:11-26]() |
| **CLI Commands** | Add new command-line operations | Low | [packages/cli/src/commands/write.ts]() |
| **Genre Profiles** | Define genre-specific rules and audit dimensions | Low | [packages/core/genres/urban.md:1-12]() |
| **Audit Dimensions** | Create new quality check categories | Medium | [packages/core/src/agents/continuity.ts:22-49]() |
| **LLM Endpoints** | Add support for new LLM providers/endpoints | Low | [packages/core/src/llm/providers/types.ts:67-89]() |

---

## Capability Skill Extension

The Skill system allows for modular extension of the system's intelligence without modifying core agent logic. Skills bundle prompts, context requirements, and tool hints.

### Skill Registry Architecture

```mermaid
graph TD
    subgraph "Code Entity Space: Skill System"
        CSM["CapabilitySkillManifest<br/>(types.ts:19)"]
        SR["SkillRegistry<br/>(registry.ts:64)"]
        EL["external-loader.ts<br/>(loadExternalCapabilitySkills)"]
    end

    subgraph "Natural Language Space"
        User["'I want to write a detective novel'"]
        Trigger["Trigger: '侦探' / 'evidence'"]
    end

    User --> Trigger
    Trigger --> SR
    SR -- "matches" --> CSM
    EL -- "loads SKILL.md" --> CSM
```

**Sources:** [packages/core/src/skills/types.ts:19-32](), [packages/core/src/skills/registry.ts:64-71](), [packages/core/src/skills/external-loader.ts:30-50]()

### Adding a Custom Skill
Skills can be added by creating a directory with a `SKILL.md` file containing YAML frontmatter.

1.  **Define Manifest**: Create `SKILL.md` with an `id`, `triggers`, and `contextNeeds`. [packages/core/src/skills/types.ts:19-32]()
2.  **Context Needs**: Define what files the LLM needs. For example, a "Detective" skill might need `world/evidence.md` with `retrieval: "semantic"`. [packages/core/src/skills/types.ts:9-17]()
3.  **Deployment**: Place the directory in `.inkos/skills/` within your project or in a path listed in the `INKOS_SKILL_DIRS` environment variable. [packages/core/src/skills/external-loader.ts:81-93]()

---

## LLM Provider Extension

InkOS uses an endpoint-based configuration system. Adding a new service involves creating a new endpoint definition in `packages/core/src/llm/providers/endpoints/`.

### LLM Integration Architecture

```mermaid
graph TD
    subgraph "Code Entity Space: LLM Layer"
        IE["InkosEndpoint<br/>(types.ts:67)"]
        LE["bailian.ts / volcengineCodingPlan.ts<br/>(endpoints/)"]
        IM["InkosModel<br/>(types.ts:22)"]
    end

    subgraph "Natural Language Space"
        User["'Use Doubao-Seed-2.0 via Volcengine'"]
    end

    User --> LE
    LE -- "implements" --> IE
    IE -- "contains" --> IM
```

**Sources:** [packages/core/src/llm/providers/types.ts:22-51](), [packages/core/src/llm/providers/types.ts:67-89](), [packages/core/src/llm/providers/endpoints/bailian.ts:25-65]()

### Adding a New LLM Endpoint
To add a new provider (e.g., Aliyun Bailian), define an `InkosEndpoint` object:

1.  **Define the Endpoint**: Set `api` protocol (e.g., `anthropic-messages`), `baseUrl`, and temperature ranges. [packages/core/src/llm/providers/endpoints/bailian.ts:25-34]()
2.  **List Models**: Populate the `models` array. Include `id`, `maxOutput`, and `contextWindowTokens`. [packages/core/src/llm/providers/endpoints/bailian.ts:35-64]()
3.  **Special Constraints**: If a model requires a fixed temperature (like Kimi), specify it in the `InkosModel` definition. [packages/core/src/llm/providers/types.ts:34-40]()

---

## Agent Extension Architecture

### Agent Class Hierarchy

```mermaid
graph TB
    subgraph "Code Entity Space: Core Agents"
        BaseAgent["BaseAgent<br/>(base.ts:106)"]
        Architect["ArchitectAgent<br/>(architect.ts:106)"]
    end
    
    subgraph "Extension Points"
        CustomAgent["YourCustomAgent<br/>extends BaseAgent"]
    end
    
    BaseAgent --> Architect
    BaseAgent -.->|"extends"| CustomAgent
    
    AgentContext["AgentContext<br/>{client, model, projectRoot}"]
    AgentContext -.->|"injected into"| BaseAgent
```

**Sources:** [packages/core/src/agents/base.ts:11-26](), [packages/core/src/agents/architect.ts:106-110]()

### Creating a Custom Agent
All agents must extend `BaseAgent`. The base class provides the execution context and LLM client access. [packages/core/src/agents/base.ts:11-26]()

**Implementation Pattern:**
1.  **Define Input/Output**: Use Zod schemas or interfaces to define the agent's contract. [packages/core/src/agents/architect.ts:64-80]()
2.  **Build Prompts**: Utilize internal helpers to construct system and user messages. [packages/core/src/agents/architect.ts:143-157]()
3.  **Parse Response**: Implement parsing logic, often using section markers to handle multi-part LLM responses. [packages/core/src/agents/architect.ts:159-160]()

---

## Genre Profile Extension

Genre profiles define the "soul" of the book, including specific audit dimensions and vocabulary constraints.

### Genre Data Structure
Genre profiles are stored as Markdown files with YAML frontmatter in `packages/core/genres/`. [CONTRIBUTING.md:70-75]()

| Field | Purpose | Example |
|-------|---------|---------|
| `id` | Unique identifier | `xianxia` |
| `auditDimensions` | Enabled check categories | `[1, 5, 12]` |
| `fatigueWords` | AI-typical terms to flag | `["恐怖如斯", "深吸一口气"]` |
| `powerScaling` | Define progression logic | `true` |

### Adding a New Audit Dimension
1.  **Define Dimension**: Add a new entry to the `DIMENSION_MAP` in `continuity.ts`. [packages/core/src/agents/continuity.ts:22-49]()
2.  **Logic**: Implement the detection logic in `ContinuityAuditor`. [packages/core/src/agents/continuity.ts:109-213]()
3.  **Assign**: Update the relevant `.md` genre files to include the new dimension ID. [packages/core/genres/xianxia.md:11]()

---

## CLI Command Extension

InkOS uses `commander.js` for its CLI.

1.  **Create Command**: Add a file in `packages/cli/src/commands/<name>.ts`. [CONTRIBUTING.md:62-69]()
2.  **Register**: Import and register the command in `packages/cli/src/index.ts`. [CONTRIBUTING.md:66-66]()
3.  **JSON Support**: Ensure the command supports a `--json` flag for machine readability. [CONTRIBUTING.md:67-67]()

**Sources:**
- [packages/core/src/skills/index.ts]()
- [packages/core/src/llm/providers/types.ts]()
- [packages/core/src/agents/base.ts]()
- [CONTRIBUTING.md]()
- [packages/core/src/skills/external-loader.ts]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.en.md
- README.ja.md
- README.md
- assets/logo.svg
- assets/studio-dashboard.png
- assets/wechat-group-v23.jpg
- packages/core/src/__tests__/agent-session.test.ts
- packages/core/src/__tests__/agent-system-prompt.test.ts
- packages/core/src/__tests__/agent-tools.test.ts
- packages/core/src/__tests__/chapter-memo-parser.test.ts
- packages/core/src/__tests__/composer.test.ts
- packages/core/src/__tests__/hook-arbiter.test.ts
- packages/core/src/__tests__/hook-governance.test.ts
- packages/core/src/__tests__/hook-health.test.ts
- packages/core/src/__tests__/interaction-models.test.ts
- packages/core/src/__tests__/models.test.ts
- packages/core/src/__tests__/persisted-governed-plan.test.ts
- packages/core/src/__tests__/pipeline-runner.test.ts
- packages/core/src/__tests__/planner-prompts.test.ts
- packages/core/src/__tests__/planner.test.ts
- packages/core/src/__tests__/planning-materials.test.ts
- packages/core/src/__tests__/settler-delta-parser.test.ts
- packages/core/src/__tests__/skill-context-planner.test.ts
- packages/core/src/__tests__/writer.test.ts
- packages/core/src/agent/agent-session.ts
- packages/core/src/agent/agent-system-prompt.ts
- packages/core/src/agent/agent-tools.ts
- packages/core/src/agent/index.ts
- packages/core/src/agents/architect.ts
- packages/core/src/agents/composer.ts
- packages/core/src/agents/continuity.ts
- packages/core/src/agents/planner-prompts.ts
- packages/core/src/agents/planner.ts
- packages/core/src/agents/reviser.ts
- packages/core/src/agents/writer.ts
- packages/core/src/interaction/action-envelope.ts
- packages/core/src/interaction/session.ts
- packages/core/src/models/input-governance.ts
- packages/core/src/pipeline/persisted-governed-plan.ts
- packages/core/src/pipeline/runner.ts
- packages/core/src/skills/context-planner.ts
- packages/core/src/utils/chapter-memo-parser.ts
- packages/core/src/utils/context-assembly.ts
- packages/core/src/utils/hook-health.ts
- packages/core/src/utils/hook-lifecycle.ts
- packages/core/src/utils/hook-policy.ts
- packages/core/src/utils/narrative-control.ts
- skills/SKILL.md

</details>



This page provides definitions for codebase-specific terms, technical jargon, and domain concepts used throughout the InkOS multi-agent novel writing system.

## Core Narrative Concepts

### Truth Files
The seven canonical Markdown documents located in `story/` that represent the "source of truth" for a book's narrative state. They are updated after every chapter settlement phase to maintain continuity.
*   `current_state.md`: High-level status (location, goal, conflict).
*   `particle_ledger.md`: Resource tracking (inventory, currency, cultivation levels).
*   `pending_hooks.md`: Foreshadowing, active mysteries, and unresolved plot points.
*   `chapter_summaries.md`: A chronological table of all written chapters.
*   `subplot_board.md`: Tracking of secondary narrative arcs.
*   `emotional_arcs.md`: Character development and relationship shifts.
*   `character_matrix.md`: Detailed attributes and status for all characters.

**Sources:** [packages/core/src/pipeline/runner.ts:156-178](), [packages/core/src/agents/writer.ts:156-178]()

### Particle Ledger
A specific Truth File used for tracking granular, "particle-like" quantitative or status-based data. In progression fantasy (Xianxia/LitRPG), this tracks EXP, levels, items, or specific techniques.
**Sources:** [packages/core/src/pipeline/runner.ts:169-169](), [packages/core/src/agents/writer.ts:169-169]()

### Hook Agenda
A prioritized list of narrative "hooks" (mysteries, setup/payoff pairs) that the `PlannerAgent` selects for the current chapter. The `WriterAgent` is then tasked with either "Mentioning," "Resolving," or "Deferring" these hooks.
**Sources:** [packages/core/src/agents/planner.ts:111-115](), [packages/core/src/models/input-governance.ts:38-44]()

### Chapter Cadence
The rhythmic analysis of narrative progression. The `PlannerAgent` uses this to determine if the story is moving too fast (pacing monotony) or if a climax is due based on the `volume_outline.md`.
**Sources:** [packages/core/src/pipeline/runner.ts:56-63](), [packages/core/src/agents/continuity.ts:55-55]()

---

## Technical Architecture & State

### RuleStack
A multi-layered compilation of instructions passed to the Writer. It merges universal principles, genre-specific tropes, and book-level rules defined in the story frame or `book_rules.md`.
**Sources:** [packages/core/src/models/input-governance.ts:47-52](), [packages/core/src/agents/composer.ts:103-103]()

### RuntimeStateDelta
A structured object representing the *changes* to the narrative state after a chapter is written. Instead of rewriting the entire state, the `Settler` phase produces a delta that is patched into the Truth Files.
**Sources:** [packages/core/src/models/runtime-state.ts:21-37](), [packages/core/src/agents/writer.ts:107-114]()

### State-Degraded
A system status indicating that the structured Truth Files have fallen out of sync with the actual chapter content or the Markdown projections. This triggers a `repair-state` pipeline to re-synchronize the world state.
**Sources:** [packages/core/src/pipeline/runner.ts:46-50](), [packages/core/src/state/state-bootstrap.ts:43-43]()

### Durable Story Progress
A mechanism that determines the next chapter number by scanning physical files and ensuring control documents are present, preventing data loss if a single manifest is corrupted.
**Sources:** [packages/core/src/state/manager.ts:23-23](), [packages/core/src/pipeline/runner.ts:51-53]()

### Interaction Kernel
The shared execution logic used by the CLI, TUI, Studio, and OpenClaw. It processes interaction requests and maintains an interaction session.
**Sources:** [README.md:109-115](), [README.en.md:94-100]()

### Governed Context
A mechanism to control the LLM's context window by categorizing information into `protected` (must keep) and `compressible` (can be summarized) layers. This prevents "context drowning" in long books.
**Sources:** [README.md:59-59](), [packages/core/src/utils/governed-context.ts:31-31]()

---

## Writing & Quality Control

### De-AI-ification
The process of removing "AI-isms" from generated text. This includes filtering "Fatigue Words" (e.g., "shiver," "tapestry"), varying sentence structure, and using the `anti-detect` revision mode.
**Sources:** [packages/core/src/agents/reviser.ts:96-107](), [packages/core/src/agents/continuity.ts:58-58]()

### AI Tells
Heuristic markers used by the `ContinuityAuditor` and `WriterAgent` to identify low-quality AI prose, such as repetitive transition phrases or over-explanation.
**Sources:** [packages/core/src/agents/ai-tells.ts:21-21](), [packages/core/src/agents/writer.ts:18-18]()

### Spot-Fix
A targeted revision mode where the `ReviserAgent` generates a specific patch for a single audit issue using a patch mechanism rather than rewriting the entire chapter.
**Sources:** [packages/core/src/agents/reviser.ts:108-109](), [packages/core/src/agent/agent-tools.ts:12-12]()

### Long-Span Fatigue
A quality metric that detects if the narrative has become repetitive over a sequence of chapters (e.g., pacing monotony or opening pattern repetition).
**Sources:** [packages/core/src/utils/long-span-fatigue.ts:34-34](), [packages/core/src/pipeline/runner.ts:56-63]()

### POV Filter
A logic layer in the `ComposerAgent` that filters the `CharacterMatrix` and `PendingHooks` to only include information the current Point-of-View character is aware of.
**Sources:** [packages/core/src/utils/pov-filter.ts:38-38](), [packages/core/src/agents/writer.ts:38-38]()

---

## Workflow Phases

### Settler/Observer Phases
The two-step process for updating state:
1.  **Observer**: Monitors the new chapter prose to extract raw facts.
2.  **Settler**: Reconciles those facts with existing Truth Files to generate a `RuntimeStateDelta`.

**Sources:** [packages/core/src/agents/writer.ts:6-9](), [skills/SKILL.md:15-15]()

### Foundation Reviewer
A gatekeeper agent that evaluates the initial story bible and volume outline generated by the `Architect`. It ensures the foundation is strong before the writing pipeline begins.
**Sources:** [packages/core/src/agents/foundation-reviewer.ts:9-9](), [packages/core/src/pipeline/runner.ts:9-9]()

### Fanfic Mode
An operational mode where the system imports an existing "canon" (parent_canon.md) and allows the generation of spinoffs, AU (Alternate Universe), or style-imitation chapters.
**Sources:** [packages/core/src/models/book.ts:4-4](), [packages/core/src/agent/agent-tools.ts:116-119]()

---

## Data Flow Diagrams

### From Natural Language to Code Execution
This diagram shows how a user's intent moves from the shared interaction surface into specific agent calls.

```mermaid
graph TD
    User["User/OpenClaw Input"] --> IK["Interaction Kernel (inkos interact)"]
    IK --> RR["Request Router (InteractionRequest)"]
    RR --> PR["Pipeline Runner (writeChapter)"]
    
    subgraph "Agent Execution Space"
        PR --> Planner["PlannerAgent.planChapter()"]
        PR --> Composer["ComposerAgent.composeGovernedChapter()"]
        PR --> Writer["WriterAgent.writeChapter()"]
        PR --> Auditor["ContinuityAuditor.audit()"]
    end
    
    Writer --> SM["StateManager.saveChapter()"]
```
**Sources:** [README.md:109-115](), [packages/core/src/pipeline/runner.ts:10-16]()

### The State Settlement Pipeline
This diagram bridges the gap between raw prose and the structured `Truth Files`.

```mermaid
graph LR
    Prose["Chapter Prose (WriterAgent)"] --> Obs["Observer (buildObserverSystemPrompt)"]
    Obs --> Facts["Extracted Facts"]
    Facts --> Settler["Settler (parseSettlerDeltaOutput)"]
    Settler --> Delta["RuntimeStateDelta"]
    Delta --> SM["StateManager.applyDelta()"]
    SM --> TF["Truth Files (story/*.md)"]
```
**Sources:** [packages/core/src/agents/writer.ts:6-9](), [packages/core/src/pipeline/runner.ts:129-136]()

### Glossary Table: Key Entities

| Term | Code Entity / Symbol | File Location |
| :--- | :--- | :--- |
| **Truth Files** | `readCurrentStateWithFallback` | [packages/core/src/utils/outline-paths.ts:70]() |
| **Rule Stack** | `RuleStack` (Type) | [packages/core/src/models/input-governance.ts:19]() |
| **Audit Dimension** | `AuditIssue` (Type) | [packages/core/src/agents/continuity.ts:28]() |
| **Length Spec** | `LengthSpec` (Type) | [packages/core/src/models/length-governance.ts:30]() |
| **Memory DB** | `MemoryDB` (Class) | [packages/core/src/state/memory-db.ts:24]() |
| **Fanfic Mode** | `FanficMode` (Type) | [packages/core/src/models/book.ts:4]() |
| **Poisoned Manifest** | `RuntimeStateDelta` (Validation) | [packages/core/src/models/runtime-state.ts:21]() |
| **Book Session** | `AgentSessionConfig` | [packages/core/src/agent/agent-session.ts:65]() |

**Sources:** [packages/core/src/pipeline/runner.ts:1-55](), [packages/core/src/models/input-governance.ts:1-20]()
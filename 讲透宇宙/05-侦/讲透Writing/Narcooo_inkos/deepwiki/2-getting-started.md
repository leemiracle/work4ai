<!-- source: DeepWiki mcp.deepwiki.com · repo Narcooo/inkos · page 2 Getting Started · fetched 2026-11-12 -->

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


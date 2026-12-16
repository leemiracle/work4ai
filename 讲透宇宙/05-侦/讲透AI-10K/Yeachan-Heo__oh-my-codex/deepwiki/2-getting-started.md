<!-- source: DeepWiki mcp.deepwiki.com · repo Yeachan-Heo/oh-my-codex · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/oh-my-codex/skills/omx-setup/SKILL.md](plugins/oh-my-codex/skills/omx-setup/SKILL.md)
- [skills/omx-setup/SKILL.md](skills/omx-setup/SKILL.md)
- [src/cli/__tests__/doctor-warning-copy.test.ts](src/cli/__tests__/doctor-warning-copy.test.ts)
- [src/cli/__tests__/setup-install-mode.test.ts](src/cli/__tests__/setup-install-mode.test.ts)
- [src/cli/__tests__/setup-refresh.test.ts](src/cli/__tests__/setup-refresh.test.ts)
- [src/cli/__tests__/setup-scope.test.ts](src/cli/__tests__/setup-scope.test.ts)
- [src/cli/__tests__/uninstall.test.ts](src/cli/__tests__/uninstall.test.ts)
- [src/cli/doctor.ts](src/cli/doctor.ts)
- [src/cli/setup.ts](src/cli/setup.ts)
- [src/cli/uninstall.ts](src/cli/uninstall.ts)
- [src/config/__tests__/generator-idempotent.test.ts](src/config/__tests__/generator-idempotent.test.ts)
- [src/config/__tests__/generator-notify.test.ts](src/config/__tests__/generator-notify.test.ts)
- [src/config/__tests__/mcp-registry.test.ts](src/config/__tests__/mcp-registry.test.ts)
- [src/config/generator.ts](src/config/generator.ts)
- [src/config/mcp-registry.ts](src/config/mcp-registry.ts)

</details>



This page provides a high-level guide for installing, configuring, and using oh-my-codex (OMX). It outlines the automated installation process, initial configuration, and basic usage patterns, and links to detailed child pages for deeper technical reference.

## Purpose and Scope

OMX serves as a multi-agent orchestration and workflow layer for the OpenAI Codex CLI [README.md:26](). It enhances the execution engine by providing reusable role prompts, specialized skills, and durable state management within the `.omx/` directory [src/cli/setup.ts:28-49]().

This guide covers:
- Installing and setting up OMX via `omx setup` [src/cli/setup.ts:2-4]().
- Running basic single-agent workflows and command-line flags.
- Understanding core configuration artifacts like `config.toml` and `AGENTS.md` [src/config/generator.ts:3-11]().

For detailed instructions, see the child pages:
- For installation modes, scope options (`user` vs `project`), and update/uninstall procedures, see [Installation and Setup](#2.1) [skills/omx-setup/SKILL.md:23-26]().
- For command flags, session search, export, and workflows, see [Basic Usage](#2.2).
- For `config.toml` generation, `AGENTS.md` structures, prompts, and skills management, see [Configuration Files](#2.3).

Sources: [README.md:26](), [src/cli/setup.ts:2-4](), [src/cli/setup.ts:28-49](), [skills/omx-setup/SKILL.md:23-26]()

---

## Installation and Setup Overview

The automated setup command `omx setup` installs required prompts, skills, agent definitions, and configuration settings [src/cli/setup.ts:2-4](). OMX supports two primary installation scopes (`user` and `project`) and two delivery modes (`legacy` and `plugin`) [skills/omx-setup/SKILL.md:23-24]().

**Setup Scope and Asset Routing**

```mermaid
graph TD
    subgraph "Natural Language Space"
        ["AGENTS.md (Workspace Contract)"]
        ["prompts/*.md (Role Prompts)"]
        ["skills/*/SKILL.md (Workflow Skills)"]
    end

    subgraph "Code Entity Space (Target Scopes)"
        subgraph "User Scope (~/.codex)"
            ["~/.codex/skills/"]
            ["~/.codex/prompts/"]
        end
        subgraph "Project Scope (./.codex)"
            ["./.codex/skills/"]
            ["./.codex/prompts/"]
            ["./.omx/state/"]
        end
    end

    ["AGENTS.md (Workspace Contract)"] -.->|Injected into| ["./.codex/config.toml"]
    ["prompts/*.md (Role Prompts)"] --> ["./.codex/prompts/"]
    ["skills/*/SKILL.md (Workflow Skills)"] --> ["./.codex/skills/"]
```
Sources: [src/cli/setup.ts:24-49](), [skills/omx-setup/SKILL.md:23-27]()

For detailed documentation on installation options, dry-runs, scope directories, updates, and uninstallation, see [Installation and Setup](#2.1).

Sources: [src/cli/setup.ts:24-49](), [skills/omx-setup/SKILL.md:23-27]()

---

## Basic Usage Overview

Once configured, the `omx` CLI provides enhanced execution capabilities over the base Codex environment [README.md:75](). Users can invoke specialized skills using keyword triggers or launch structured workflows.

**System Execution Bridge**

```mermaid
graph LR
    subgraph "Natural Language Space"
        ["User Prompt ($ralplan, $team)"]
        ["AGENTS.md (Routing Contract)"]
    end

    subgraph "Code Entity Space (Runtime)"
        ["src/cli/omx.ts (CLI Entrypoint)"]
        ["src/hooks/notify-hook.js (Turn Processor)"]
        ["src/mcp/state-server.js (omx_state)"]
    end

    ["User Prompt ($ralplan, $team)"] -->|"Triggered via"| ["src/cli/omx.ts (CLI Entrypoint)"]
    ["AGENTS.md (Routing Contract)"] -.->|"Governs"| ["src/cli/omx.ts (CLI Entrypoint)"]
    ["src/cli/omx.ts (CLI Entrypoint)"] -->|"Spawns"| ["src/hooks/notify-hook.js (Turn Processor)"]
    ["src/hooks/notify-hook.js (Turn Processor)"] -->|"Mutates State"| ["src/mcp/state-server.js (omx_state)"]
```
Sources: [src/cli/omx.ts](), [src/config/generator.ts:102-105](), [src/cli/uninstall.ts:111-140]()

For details on basic commands, launch flags, session search, export, and common single-agent workflows, see [Basic Usage](#2.2).

Sources: [src/cli/omx.ts](), [src/config/generator.ts:102-105]()

---

## Configuration Files Overview

OMX manages configuration idempotently through `config.toml` merging, ensuring user-defined settings and custom blocks are preserved across updates [src/config/__tests__/generator-idempotent.test.ts:2-4](). It automatically registers required Model Context Protocol (MCP) servers (`omx_state`, `omx_memory`, `omx_code_intel`, `omx_trace`, `omx_wiki`) and injects developer instructions [src/config/generator.ts:3-107]().

For detailed breakdowns of the `config.toml` structure, `AGENTS.md` schemas, prompt definitions, and skill layouts, see [Configuration Files](#2.3).

Sources: [src/config/generator.ts:3-107](), [src/config/__tests__/generator-idempotent.test.ts:2-4]()

---


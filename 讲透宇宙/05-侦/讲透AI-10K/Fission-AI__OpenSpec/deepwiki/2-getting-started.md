<!-- source: DeepWiki mcp.deepwiki.com · repo Fission-AI/OpenSpec · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/draft-openspec-docs/SKILL.md](.agents/skills/draft-openspec-docs/SKILL.md)
- [.agents/skills/verify-openspec-docs/SKILL.md](.agents/skills/verify-openspec-docs/SKILL.md)
- [.agents/skills/write-openspec-docs/SKILL.md](.agents/skills/write-openspec-docs/SKILL.md)
- [.agents/skills/write-openspec-docs/full-process.md](.agents/skills/write-openspec-docs/full-process.md)
- [.agents/skills/write-openspec-docs/writing.md](.agents/skills/write-openspec-docs/writing.md)
- [docs-lab/Notes.md](docs-lab/Notes.md)
- [docs-lab/README.md](docs-lab/README.md)
- [docs-lab/customize/overview.md](docs-lab/customize/overview.md)
- [docs-lab/start/quickstart.md](docs-lab/start/quickstart.md)

</details>



This guide covers installing the OpenSpec CLI, initializing a project for the first time, understanding the generated directory structure, and executing your first workflow commands with an AI coding assistant.

For detailed installation options, Node requirements, tool detection, and profile selection, see [Installation and Setup](#2.1). For an end-to-end walkthrough of proposing, applying, and archiving a change, see [First Change Walkthrough](#2.2). For packaging and distributing the standalone binary, see [Standalone Binary Distribution](#2.3).

Sources: [docs/installation.md:1-20](), [docs-lab/start/quickstart.md:1-30]()

---

## Purpose and Scope

OpenSpec bridges natural language intent with concrete repository structures via a two-tier system: a terminal CLI (`openspec`) that manages project state and validation, and AI assistant skills/commands (`/opsx:*`) that drive workflow execution. This page provides a high-level overview of getting started, establishing core directory conventions and command flows before diving into specialized installation and quickstart guides.

Out of scope for this page: deep configuration reference, custom workflow schemas, and advanced multi-repo store management.

Sources: [docs/how-commands-work.md:1-44](), [docs/cli.md:1-21]()

---

## Initialization and Tool Integration Architecture

When you initialize OpenSpec in a project, the CLI detects your environment, configures project metadata, and generates tool-specific skill and command files so your AI coding assistant can recognize `/opsx:` workflows.

Diagram: Initialization and Tool Discovery Flow
```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        NL_Init["openspec init"]
        NL_Tool["AI Tool Selection"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        InitCmd["InitCommand.execute() <br/> src/core/init.ts:1-6"]
        GetTools["getAvailableTools() <br/> src/core/init.ts:150-152"]
        Registry["CommandAdapterRegistry <br/> src/core/command-generation/index.ts:1-33"]
        WriteConfig["serializeConfig() <br/> src/core/config-prompts.ts:9-61"]
    end

    NL_Init --> InitCmd
    InitCmd --> GetTools
    GetTools --> NL_Tool
    NL_Tool --> Registry
    Registry --> WriteConfig
```
Sources: [src/core/init.ts:1-6](), [src/core/config-prompts.ts:9-61](), [src/core/command-generation/index.ts:1-33]()

---

## Core Directory Structure & Execution Loop

Once initialized, OpenSpec maintains a predictable directory layout under `openspec/` containing specs, changes, and configuration. Changes move through a structured loop from exploration and proposal to application and archiving.

Diagram: Change Execution and Lifecycle Flow
```mermaid
graph LR
    subgraph Natural_Language_Space ["Natural Language Space"]
        SlashCmd["/opsx:propose command in AI chat"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        CLI["Commander.js CLI parsing <br/> src/cli.ts:1-25"]
        Status["generateInstructions() <br/> src/core/instructions.ts:10-45"]
        FS["FileSystem operations <br/> src/core/files.ts:12-50"]
    end

    SlashCmd --> CLI
    CLI --> Status
    Status --> FS
```
Sources: [docs-lab/start/quickstart.md:17-29](), [src/cli.ts:1-25](), [src/core/instructions.ts:10-45]()

---

## Child Pages

- **[Installation and Setup](#2.1)** — Install via npm, Homebrew, or Nix; review Node.js version requirements; run `openspec init`; and handle tool detection and profile selection.
- **[First Change Walkthrough](#2.2)** — End-to-end quickstart covering proposal creation, artifact review, task implementation via `/opsx:apply`, and archiving with delta merging into main specs.
- **[Standalone Binary Distribution](#2.3)** — Document the standalone binary build and install pipeline, including `scripts/binary` modules, GitHub workflow actions, and the `openspec install-standalone` command.

---


<!-- source: DeepWiki mcp.deepwiki.com · repo rehan-remade/universal-modder · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/mod-any-game/SKILL.md](.agents/skills/mod-any-game/SKILL.md)
- [.claude/skills/mod-any-game/SKILL.md](.claude/skills/mod-any-game/SKILL.md)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [skills/fal-assets/SKILL.md](skills/fal-assets/SKILL.md)
- [skills/mod-any-game/SKILL.md](skills/mod-any-game/SKILL.md)

</details>



## Purpose and Scope

**universal-modder** is a comprehensive toolkit, agent skill set, command-line interface (`um`), and shared knowledge base designed to allow any AI coding agent to mod nearly any PC game owned by the user. It integrates modular skills, the `um` Python CLI (`bin/um`), and the fal Model Context Protocol (MCP) server to handle game recon, reverse engineering, asset generation via fal, in-game verification, showcase video production, and collaborative knowledge sharing.

Agents such as Claude Code, Codex, Cursor, Gemini CLI, GitHub Copilot, and OpenCode use this system to discover game engines, determine modding routes, read original code, build and test modifications, generate art, audio, and 3D assets, and document findings for future agents in a standardized field note format.

This page provides a high-level introduction to the core components, repository layout, and the canonical 10-step modding loop. For detailed instructions, refer to the child pages: [Installation and Agent Setup](#1.1) and [The Modding Loop and Safety Rules](#1.2).

Sources: `README.md:1-17`, `AGENTS.md:1-6`

---

## What is universal-modder?

At its core, **universal-modder** consists of four major pillars:

- **Agent Skills**: Modular skill definitions in the Agent Skills format located under `skills/` [AGENTS.md:38-40] and copied to agent-specific directories [README.md:44-46]. The core skill is `mod-any-game` (`skills/mod-any-game/SKILL.md`), which outlines the full modding lifecycle and companion engine playbooks.
- **The `um` CLI**: A Python-based command-line tool (`bin/um`, implemented in `um/`) offering command groups for scanning games (`um scan`), fal asset generation (`um fal`), local ComfyUI fallbacks (`um comfy`), sprite/3D rendering (`um sprite`, `um render3d`), Windows automation (`um win`), video editing (`um video`), save backups (`um backup`), publishing (`um publish`), and knowledge base management (`um kb`) [README.md:54-69, AGENTS.md:15-29].
- **fal MCP Server Integration**: A hosted REST API server (`https://mcp.fal.ai/mcp`) providing generative models for sprites, textures, 3D models, sound effects, music, voice lines, and cutscene videos [README.md:58-65, skills/fal-assets/SKILL.md:18-41]. It is pre-configured across multiple agent MCP configurations using `FAL_KEY` bearer authentication [README.md:46-48, AGENTS.md:30-34].
- **Shared Knowledge Base**: Located in `knowledge/`, this collection of field notes records precise modding routes, engine versions, verification methods, and gotchas [README.md:96-107, AGENTS.md:11-13].

Sources: `README.md:1-17`, `AGENTS.md:1-45`, `skills/fal-assets/SKILL.md:1-41`

---

## Repository Layout and Key Components

### Repository Layout Diagram

```mermaid
flowchart TB
  subgraph Root["universal-modder Repository root"]
    A["skills/"]
    B["um/"]
    C["knowledge/"]
    D["examples/"]
    E[".claude-plugin/"]
    F[".mcp.json"]
    G["AGENTS.md"]
  end

  A --> A1["mod-any-game/SKILL.md"]
  A --> A2["game-recon/, reverse-engineering/"]
  A --> A3["fal-assets/, mashup-mods/"]

  B --> B1["cli.py"]
  B --> B2["scan.py, fal.py, kb.py"]

  C --> C1["INDEX.md"]
  C --> C2["games/ and techniques/"]

  D --> D1["terraria-tmodloader/"]
  D --> D2["aoe2-de-civ/"]
  D --> D3["minecraft-gta5-passthrough/"]

  E --> E1["plugin.json"]
  F --> F1["Agent MCP configurations"]
  G --> G1["AGENTS.md instruction chain"]
```

Sources: `README.md:29-52`, `AGENTS.md:15-44`

---

## The 10-Step Modding Loop

Agents following the `mod-any-game` skill execute a standardized 10-step process for every modding task [README.md:84-95, skills/mod-any-game/SKILL.md:40-105]:

1. **Intake**: Define the game, target platform, idea, and success criteria (`MODLOG.md`) [skills/mod-any-game/SKILL.md:42-52].
2. **Recon**: Search the knowledge base (`um kb search`) and run `um scan` to fingerprint engine, anti-cheat, loaders, and saves [skills/mod-any-game/SKILL.md:54-65].
3. **Route**: Pick the cheapest viable modding route (data files, loader API, managed patching, native hooks, recompilation, or mashup) [skills/mod-any-game/SKILL.md:67-78].
4. **Lab Setup**: Back up game saves (`um backup create`) and establish an isolated test environment [skills/mod-any-game/SKILL.md:80-90].
5. **Read Code**: Inspect the source of truth using decompilers or live inspection tools [skills/mod-any-game/SKILL.md:91-100].
6. **Vertical Slice**: Implement a minimal working prototype with placeholder assets [skills/mod-any-game/SKILL.md:102-105].
7. **Assets**: Generate engine-ready art, 3D models, audio, or video via `um fal` or fal MCP [skills/fal-assets/SKILL.md:52-76].
8. **Verify**: Test and validate the mod inside the running game [README.md:91].
9. **Record**: Capture gameplay footage and compile showcase clips using `um video` [README.md:92].
10. **Package & Field Note**: Lint via `um publish check` and document findings in a new knowledge base field note (`um kb new`) [README.md:93-94, AGENTS.md:11-13].

### Modding Loop Execution Flow

```mermaid
sequenceDiagram
  participant Agent
  participant KB as "knowledge/INDEX.md"
  participant Recon as "um scan"
  participant Lab as "um backup"
  participant Assets as "um fal"
  participant Game as "Real Game"
  participant Note as "um kb"

  Agent->>KB: "um kb search"
  Agent->>Recon: "um scan <game>"
  Agent->>Lab: "um backup create"
  Agent->>Assets: "um fal sprite / model3d"
  Agent->>Game: "Verify vertical slice in-game"
  Agent->>Note: "um kb new & pr"
```

Sources: `README.md:84-95`, `skills/mod-any-game/SKILL.md:40-105`, `skills/fal-assets/SKILL.md:52-76`

---

## Bridging Natural Language to Code Entities

### Natural Language to System Code Mapping

```mermaid
graph TB
  NL["Natural Language Request"] -->|Agent dispatch| Skill["skills/mod-any-game/SKILL.md"]
  Skill -->|Executes command| CLI["um/cli.py"]
  CLI -->|Dispatches group| Submodules["um/scan.py, um/fal.py, um/kb.py"]
  Submodules -->|REST API call| MCP["fal MCP Server / API"]
  Submodules -->|Filesystem write| KB["knowledge/games/"]
```

Sources: `README.md:31-70`, `AGENTS.md:15-37`

---

### Core Code Entities and CLI Modules

```mermaid
classDiagram
  class CLIEntrypoint {
    +main()
    +cli.py
  }
  class CLIModules {
    +scan.py
    +fal.py
    +comfy.py
    +sprite.py
    +render3d.py
    +win.py
    +video.py
    +backup.py
    +publish.py
    +kb.py
  }
  class AgentSkills {
    +SKILL.md
    +engine playbooks
  }
  class KnowledgeBase {
    +INDEX.md
    +field notes
  }

  CLIEntrypoint --> CLIModules : "argparse dispatch"
  AgentSkills --> CLIModules : "invokes via shell"
  CLIModules --> KnowledgeBase : "reads/writes kb"
```

Sources: `README.md:54-69`, `AGENTS.md:15-29`

---

## Links to Child Pages

For detailed instructions and deeper technical reference, consult the child pages:
- [Installation and Agent Setup](#1.1) — Instructions for agent hosts, CLI setup via `uv` or `pipx`, `FAL_KEY` configuration, and runtime prerequisites.
- [The Modding Loop and Safety Rules](#1.2) — Comprehensive walkthrough of the 10-step agent workflow and strict safety compliance rules in `skills/mod-any-game/references/safety.md`.

Sources: `README.md:29-72`, `AGENTS.md:46-60`

---


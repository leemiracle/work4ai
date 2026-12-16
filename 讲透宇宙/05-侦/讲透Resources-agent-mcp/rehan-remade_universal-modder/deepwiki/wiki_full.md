# Page: Overview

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

# Page: Installation and Agent Setup

# Installation and Agent Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/fal-assets/SKILL.md](.agents/skills/fal-assets/SKILL.md)
- [.agents/skills/mod-any-game/SKILL.md](.agents/skills/mod-any-game/SKILL.md)
- [.claude/skills/fal-assets/SKILL.md](.claude/skills/fal-assets/SKILL.md)
- [.claude/skills/mod-any-game/SKILL.md](.claude/skills/mod-any-game/SKILL.md)
- [.codex/config.toml](.codex/config.toml)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [examples/aoe2-de-civ/README.md](examples/aoe2-de-civ/README.md)
- [examples/aoe2-de-civ/assets/gen.sh](examples/aoe2-de-civ/assets/gen.sh)
- [examples/terraria-tmodloader/README.md](examples/terraria-tmodloader/README.md)
- [examples/terraria-tmodloader/assets/make_art.sh](examples/terraria-tmodloader/assets/make_art.sh)
- [skills/mod-any-game/SKILL.md](skills/mod-any-game/SKILL.md)

</details>



This page provides detailed technical instructions and explanations for installing the Universal Modder (`um`) system per AI coding agent, setting up the CLI tool, configuring environment and authentication via `FAL_KEY`, and meeting prerequisite dependencies such as Python, ffmpeg, and Blender. Supported agents include Claude Code, Codex, Cursor, Gemini CLI, GitHub Copilot, and OpenCode.

---

## 1.1 Purpose and Scope

Universal Modder enables multiple AI coding agents to mod almost any PC game by providing:
- A shared set of modular Agent Skills located in `skills/` [README.md:44-47]().
- The `um` command line interface (CLI) Python package for task orchestration and automation [README.md:54-57]().
- The FAL Machine Control Protocol (MCP) server configuration for AI-powered asset generation via fal.ai [README.md:58-61]().
- A unified knowledge base (`knowledge/`) that agents write to and read from [README.md:96-106]().

Sources:
- README.md:1-72
- SECURITY.md:10-16

---

## 1.2 Per-Agent Installation and Integration

Universal Modder presents itself to various agent hosts through manifests, symbol links, skill copies, and MCP configurations. Depending on the agent host used, installation takes different forms:

| Agent | Installation Command / Method |
|---|---|
| **Claude Code** | `/plugin marketplace add rehan-remade/universal-modder`<br>`/plugin install universal-modder@universal-modder` [README.md:35-35]() |
| **Codex** | `codex plugin marketplace add rehan-remade/universal-modder`<br>`codex plugin add universal-modder@universal-modder` [README.md:36-36]() |
| **Gemini CLI** | `gemini extensions install https://github.com/rehan-remade/universal-modder` [README.md:37-37]() |
| **VS Code / Copilot** | Enable `chat.plugins.enabled`, run **Chat: Install Plugin From Source**, and enter this repo's URL [README.md:38-38]() |
| **Cursor** | Cursor Marketplace, or clone (Cursor reads `AGENTS.md` and `.cursor/mcp.json`) [README.md:39-39]() |
| **OpenCode** | Clone and run `opencode` inside it (`opencode.json` adds skills and fal MCP)<br>or `opencode plugin add 'github:rehan-remade/universal-modder#main::path:plugins/opencode'` [README.md:40-40]() |
| **Skills only** (any agent) | `npx skills add https://github.com/rehan-remade/universal-modder` [README.md:41-41]() |
| **Anything else** | `git clone https://github.com/rehan-remade/universal-modder` and start your agent inside it [README.md:42-42]() |

Inside a clone or plugin install, agents find skills where they expect them: `.agents/skills` (Codex, Gemini CLI, Copilot, Cursor, OpenCode) and `.claude/skills` (Claude Code) are copies of `skills/` [README.md:44-47](). Instructions are centralized in `AGENTS.md`, which `CLAUDE.md` and `GEMINI.md` point to [README.md:44-47](). MCP configuration is mapped in `.mcp.json`, `.codex/config.toml`, `.cursor/mcp.json`, `.vscode/mcp.json`, and `opencode.json` [README.md:46-48]().

Diagram: Agent Hosting Architecture and Skill Mappings
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Agent Execution Environments"]
        CC["Claude Code"]
        Codex["Codex Agent"]
        Cursor["Cursor Agent"]
        Gemini["Gemini CLI"]
        OpenCode["OpenCode Plugin Host"]
    end

    subgraph CodeEntitySpace["Repository Layout & Entities"]
        SkillsDir["skills/ (Source Skills)"]
        AgentsSkills[".agents/skills/ (Symlink/Copy)"]
        ClaudeSkills[".claude/skills/ (Symlink/Copy)"]
        MCPJson[".mcp.json & .cursor/mcp.json"]
        PluginOpenCode["plugins/opencode/ (OpenCode 2 Plugin)"]
        BinUm["bin/um (CLI Entrypoint)"]
    end

    CC -->|Loads| ClaudeSkills
    CC -->|Reads| MCPJson
    Codex -->|Loads| AgentsSkills
    Cursor -->|Loads| AgentsSkills
    Gemini -->|Loads| AgentsSkills
    OpenCode -->|Loads| PluginOpenCode
    PluginOpenCode -->|Executes| BinUm
    SkillsDir -.->|Mirrored To| ClaudeSkills
    SkillsDir -.->|Mirrored To| AgentsSkills
```
Sources:
- README.md:29-53
- CLAUDE.md:1-14

---

## 1.3 Installing the `um` CLI Tool

The `um` command line interface orchestrates scanning, modding operations, asset generation, and knowledge base management. It is implemented as a Python package in `um/` [README.md:54-57]().

### CLI Invocation and Packaging
- In a clone or plugin install, `bin/um` is placed on `PATH` [README.md:54-57]().
- Standalone global installation is performed using `uv` or `pipx`:
  ```bash
  uv tool install git+https://github.com/rehan-remade/universal-modder     # or: pipx install git+...
  ``` [README.md:55-57]()

Diagram: CLI Execution Flow
```mermaid
flowchart TD
    subgraph Invocation["User Shell / Agent Process"]
        CLI_Call["um command execution"]
    end

    subgraph CodeEntitySpace["Code Entity Space (`bin/um` & `um/`)"]
        BinUM["bin/um script launcher"]
        UvCheck{"uv installed & UM_NO_UV unset?"}
        VirtualEnv["uv run --project <root> python -m um"]
        SysPython["system python3 -m um with PYTHONPATH"]
        ArgparseDispatch["um/__main__.py / argparse argument dispatch"]
    end

    CLI_Call --> BinUM
    BinUM --> UvCheck
    UvCheck -->|Yes| VirtualEnv
    UvCheck -->|No| SysPython
    VirtualEnv --> ArgparseDispatch
    SysPython --> ArgparseDispatch
```
Sources:
- README.md:54-57
- SECURITY.md:10-16

---

## 1.4 Setting Up FAL API Key (`FAL_KEY`)

Asset generation relies on `fal.ai` via the fal MCP server or `um fal` commands [README.md:58-61]().

### Authentication and Storage Resolution
`um fal` and agent MCP integrations look up credentials through a robust resolution cascade:
1. Environment variable `FAL_KEY` [README.md:61-62]()
2. Stored credential from `um fal key set`:
   - Linux: Desktop keyring via libsecret's `secret-tool` [README.md:59-61]()
   - Other OS: Owner-only file `~/.secrets/fal-key` [README.md:59-61]()
3. Local `.env` file in the working directory [SECURITY.md:13-16]()

```bash
um fal key set                                                   # hidden prompt
export FAL_KEY="$(secret-tool lookup service fal.ai key api)"    # Linux: before starting the agent
``` [README.md:67-68]()

Without a key, fal's OAuth endpoint `https://mcp.fal.ai/mcp-relay` provides browser-based sign-in, and `um comfy` can fall back to a local ComfyUI server [README.md:61-65]().

Sources:
- README.md:58-69
- .claude/skills/fal-assets/SKILL.md:12-36
- SECURITY.md:13-16

---

## 1.5 Prerequisite Software: Python, ffmpeg, and Blender

To ensure all system modules, asset renderers, and capture utilities operate correctly, the host environment must provide:

- **Python 3.10+**: Required for executing the `um` Python package and associated CLI scripts [README.md:70-71]().
- **ffmpeg**: Required by `um video` for cutting, muxing, edit decision list (EDL) compilation, and video encoding [README.md:70-71]().
- **Blender**: Required for the 3D-to-sprite rendering pipeline (`um render3d`) to convert GLB models into engine-compatible sprite sheets [README.md:70-71]().
- **Git**: Required for repository cloning and dependency fetching [README.md:70-71]().

Sources:
- README.md:70-72

---

# Page: The Modding Loop and Safety Rules

# The Modding Loop and Safety Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/mod-any-game/SKILL.md](.agents/skills/mod-any-game/SKILL.md)
- [.agents/skills/mod-any-game/references/safety.md](.agents/skills/mod-any-game/references/safety.md)
- [.claude/skills/mod-any-game/SKILL.md](.claude/skills/mod-any-game/SKILL.md)
- [.claude/skills/mod-any-game/references/safety.md](.claude/skills/mod-any-game/references/safety.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [knowledge/games/black-myth-wukong/reshade-depth-dead-end.md](knowledge/games/black-myth-wukong/reshade-depth-dead-end.md)
- [knowledge/games/etrian-odyssey-2-hd/etria-inside-eo2-bepinex-protected-il2cpp.md](knowledge/games/etrian-odyssey-2-hd/etria-inside-eo2-bepinex-protected-il2cpp.md)
- [knowledge/techniques/driving-real-games-safely.md](knowledge/techniques/driving-real-games-safely.md)
- [skills/mod-any-game/SKILL.md](skills/mod-any-game/SKILL.md)
- [skills/mod-any-game/references/safety.md](skills/mod-any-game/references/safety.md)

</details>



This page details the standard modding workflow employed by AI coding agents within the `universal-modder` codebase, outlining how agents traverse through the modding lifecycle steps from initial reconnaissance to publishing and knowledge base contribution. It also formalizes the critical safety rules designed to protect user environments, save files, and preserve ethical modding practices. 

---

## 1. The Standard Modding Loop

Agents utilize a ten-step modding loop that guides the end-to-end process of modifying a PC game. This structured workflow supports systematic reverse engineering, asset creation, verification, packaging, and field note generation.

### The Ten Steps of the Modding Loop

| Step | Description | Primary CLI / Skill Action |
|---|---|---|
| **0. Intake** | Define the mod idea, platform, store, and success criteria (`MODLOG.md`). | `MODLOG.md` initialization |
| **1. Recon** | Gather metadata: identify game binaries, engines, anti-cheat mechanisms, loaders, and save paths. | `um scan "<game>"`, `um kb search` [skills/mod-any-game/SKILL.md:42-66]() |
| **2. Route** | Choose the cheapest technical route (data-only, loader API, managed patching, native hooks, decomp, mashup). | `MODDING_PLAN.md` [skills/mod-any-game/SKILL.md:67-78]() |
| **3. Lab** | Snapshot saves and configs as a safety net before touching game directories. | `um backup create` [skills/mod-any-game/SKILL.md:80-90]() |
| **4. Read Code** | Analyze actual source code or decompiled binaries instead of guessing. | ILSpy, Cpp2IL, Ghidra, UnityExplorer [skills/mod-any-game/SKILL.md:91-101]() |
| **5. Slice** | Implement a vertical slice (one item/unit/weapon) with placeholder art to prove concept. | Git commit per working step [skills/mod-any-game/SKILL.md:102-105]() |
| **6. Assets** | Generate or process art, audio, and 3D models. | `um fal`, `um sprite`, `um render3d` [skills/mod-any-game/SKILL.md:106-115]() |
| **7. Verify** | Test the slice in the running game environment and inspect visual/log evidence. | `um win shot`, in-game test [skills/mod-any-game/SKILL.md:116-125]() |
| **8. Record** | Log technical details, gotchas, and metrics into `MODLOG.md`. | Journal maintenance [skills/mod-any-game/SKILL.md:126-135]() |
| **9. Package** | Bundle mod files, ensuring no copyrighted game assets or leaked binaries are included. | `um publish check` [skills/mod-any-game/SKILL.md:136-145]() |
| **10. Field Note** | Write down findings into a structured field note for subsequent agents. | `um kb new`, `um kb pr` [skills/mod-any-game/SKILL.md:146-160]() |

Sources: `skills/mod-any-game/SKILL.md:40-160`

---

## 2. Natural Language Space to Code Entity Space

The following diagram bridges the natural language concepts of the modding loop with the concrete implementation classes, CLI tool groups (`um`), and knowledge base artifacts found in the codebase.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NLRecon["Recon Phase"]
        NLLab["Lab Setup"]
        NLAssets["Asset Generation"]
        NLVerify["In-Game Verification"]
        NLPublish["Publish & Package"]
        NLKB["Field Note Contribution"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CmdScan["um scan (um/scan.py)"]
        CmdBackup["um backup (um/backup.py)"]
        CmdFal["um fal / um render3d (um/fal.py, um/render3d.py)"]
        CmdWin["um win drive/shot (um/ps1/WinDrive.ps1)"]
        CmdPublish["um publish check (um/publish.py)"]
        CmdKb["um kb pr (um/kb.py)"]
    end

    NLRecon -->|"fingerprint/anti-cheat"| CmdScan
    NLLab -->|"snapshot saves"| CmdBackup
    NLAssets -->|"fal REST / Blender"| CmdFal
    NLVerify -->|"input & window control"| CmdWin
    NLPublish -->|"lint assets & code"| CmdPublish
    NLKB -->|"validate & open PR"| CmdKb
```

Sources: `skills/mod-any-game/SKILL.md:26-35`, `CONTRIBUTING.md:14-28`

---

## 3. Workflow Data Flow Diagram

The execution flow of an agent session moves sequentially through validation, environment safety, code inspection, and documentation storage.

```mermaid
flowchart TD
    Start["Agent Initialization"] --> Intake["0. Intake & MODLOG.md"]
    Intake --> Recon["1. Recon (um scan & kb search)"]
    Recon --> Route["2. Route Selection"]
    Route --> Lab["3. Lab Setup (um backup create)"]
    Lab --> ReadCode["4. Read Source of Truth"]
    ReadCode --> Slice["5. Vertical Slice Implementation"]
    Slice --> Assets["6. Asset Generation (um fal / render3d)"]
    Assets --> Verify["7. In-Game Verification (um win)"]
    Verify --> Record["8. Record in MODLOG.md"]
    Record --> Package["9. Package & Lint (um publish check)"]
    Package --> FieldNote["10. Field Note & PR (um kb pr)"]
    FieldNote --> End["Session Complete"]
```

Sources: `skills/mod-any-game/SKILL.md:40-160`

---

## 4. Hard Safety Rules

Hard safety rules are defined in `skills/mod-any-game/references/safety.md` and enforced across all agent operations and CLI tooling (`um publish check`, `um kb check`) [skills/mod-any-game/references/safety.md:1-77]().

### Core Safety Domains

| Domain | Hard Rule | Enforcement Mechanism |
|---|---|---|
| **Online Games & Anti-Cheat** | Never inject into online multiplayer clients protected by kernel/user-mode anti-cheat (EasyAntiCheat, BattlEye, Vanguard, etc.) [skills/mod-any-game/references/safety.md:6-31]() | Refusal to write cheats/aimbots; restriction to offline/single-player or user-hosted servers. |
| **DRM & Protection** | Never bypass anti-cheat, DRM (Denuvo, Steam stub), or ownership checks. Never write unpacked EXEs [skills/mod-any-game/references/safety.md:17-30]() | Stop condition if a loader requires EXE patching past DRM. |
| **Redistribution & Privacy** | Never publish game files, extracted assets, decompiled source code, or retail offsets [skills/mod-any-game/references/safety.md:32-54]() | `um publish check` and `um kb check` linting blocks. |
| **Machine & Process Safety** | Always backup saves before modding (`um backup create`). Kill processes strictly by exact PID, never by name pattern [skills/mod-any-game/references/safety.md:55-72]() | `um backup` commands and PID-targeted process termination helpers. |
| **User Permission** | Always ask before performing input automation, focusing windows, installing proxy DLL loaders, or publishing mods [skills/mod-any-game/references/safety.md:62-77]() | Interactive agent instruction guidelines in `skills/mod-any-game/SKILL.md` and `AGENTS.md`. |

Sources: `skills/mod-any-game/references/safety.md:1-78`, `CONTRIBUTING.md:35-61`

---

## 5. Safety Enforcement Integration Diagram

This diagram maps safety constraints to specific phases of the modding lifecycle.

```mermaid
flowchart TD
    ModLoop["Modding Loop Execution"]
    SafetyRules["Safety & Etiquette Rules (safety.md)"]

    ModLoop -.-> SafetyRules

    subgraph LoopPhases ["Lifecycle Phases"]
        ReconPhase["Recon & Intake"]
        LabPhase["Lab Setup"]
        CodePhase["Code & Read"]
        VerifyPhase["Verification"]
        PublishPhase["Publishing"]
    end

    subgraph Rules ["Hard Constraints"]
        RuleOnline["Refuse online anti-cheat injection"]
        RuleBackup["Mandatory save backup via um backup"]
        RuleNoDump["No decompiled code dumps or game assets"]
        RulePID["Exact PID process management"]
        RuleLint["um publish check verification"]
    end

    ReconPhase -->|"Bright line check"| RuleOnline
    LabPhase -->|"Snapshot state"| RuleBackup
    CodePhase -->|"Isolate memory dumps"| RuleNoDump
    VerifyPhase -->|"Safe window control"| RulePID
    PublishPhase -->|"Automated linter"| RuleLint
```

Sources: `skills/mod-any-game/references/safety.md:1-78`, `CONTRIBUTING.md:35-41`

---

# Page: Plugin Packaging and Agent Integration

# Plugin Packaging and Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/fal-assets/SKILL.md](.agents/skills/fal-assets/SKILL.md)
- [.claude/skills/fal-assets/SKILL.md](.claude/skills/fal-assets/SKILL.md)
- [.codex/config.toml](.codex/config.toml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [SECURITY.md](SECURITY.md)
- [examples/aoe2-de-civ/README.md](examples/aoe2-de-civ/README.md)
- [examples/aoe2-de-civ/assets/gen.sh](examples/aoe2-de-civ/assets/gen.sh)
- [examples/terraria-tmodloader/README.md](examples/terraria-tmodloader/README.md)
- [examples/terraria-tmodloader/assets/make_art.sh](examples/terraria-tmodloader/assets/make_art.sh)
- [skills/fal-assets/SKILL.md](skills/fal-assets/SKILL.md)

</details>



This section explains how the `universal-modder` repository presents itself to diverse AI coding agent hosts through standardized plugin manifests, skill directory copies, model control protocol (MCP) configurations, and multi-agent coordination teams [AGENTS.md:30-40](), [CLAUDE.md:4-13](). These mechanisms enable agents such as Claude Code, Codex, Cursor, Gemini, Copilot, and OpenCode to interact with the repository's skills, commands, and knowledge base securely and consistently [AGENTS.md:3-5]().

As a parent page, this section provides a high-level summary of the packaging and integration points. For deep technical details, configuration fields, and file references, see the child pages:
- [Plugin Manifests and Marketplaces](#2.1)
- [MCP Configuration (fal server)](#2.2)
- [Session Hooks and Agent Instruction Files](#2.3)
- [OpenCode Plugin and Sub-agents](#2.4)

---

## 2.1. Plugin Manifests and Marketplaces

The repository exports multiple plugin manifest files tailored to different agent ecosystems [AGENTS.md:38-40](), [CLAUDE.md:4-10](). These manifests define interface metadata, plugin versions, descriptive keywords, and available skills or commands that allow agent hosts to discover and load `universal-modder` into their respective execution environments.

For details on manifest fields, version numbers, interface metadata, and marketplace entries, see [Plugin Manifests and Marketplaces](#2.1).

Sources:
[AGENTS.md:38-40]()
[CLAUDE.md:4-10]()

---

## 2.2. MCP Configuration (fal server)

The fal Model Control Protocol (MCP) server provides a REST-based control plane used by agents to execute asset generation and modding commands [AGENTS.md:30-37](), [skills/fal-assets/SKILL.md:18-25](). The repository wires the fal MCP server across multiple agent configuration files, handling critical authentication details such as the `FAL_KEY` bearer token required for secure authorized communication [AGENTS.md:30-37](), [skills/fal-assets/SKILL.md:12-39]().

For full MCP server wiring details, configuration files (`.mcp.json`, `.codex/config.toml`, `.cursor/mcp.json`, `.vscode/mcp.json`), and token handling, see [MCP Configuration (fal server)](#2.2).

Sources:
[AGENTS.md:30-37]()
[skills/fal-assets/SKILL.md:12-39]()

---

## 2.3. Session Hooks and Agent Instruction Files

To prepare the environment for modding sessions, session-level hooks and instruction files configure environment paths, initialize shell wrappers, and guide agent workflows [AGENTS.md:38-40](), [CLAUDE.md:4-10](). Instruction files like `AGENTS.md`, `CLAUDE.md`, and `GEMINI.md` establish an instruction chain that directs agents on repository structure, safety rules, and skill usage [AGENTS.md:1-40](), [CLAUDE.md:1-2]().

For a deep dive into session start hooks, PATH adjustments, instruction chains, and skill directory copies, see [Session Hooks and Agent Instruction Files](#2.3).

Sources:
[AGENTS.md:1-40]()
[CLAUDE.md:1-10]()

---

## 2.4. OpenCode Plugin and Sub-agents

The repository supports advanced agent orchestration via dedicated plugin directories and multi-agent role definitions [CLAUDE.md:11-13](). Specifically, `plugins/opencode` provides OpenCode integration (`index.ts`, `package.json`), while the `agents/` directory defines specialized sub-agents such as `mod-orchestrator`, `mod-game-worker`, and `mod-offline-worker` that divide complex modding workloads across multiple concurrent sessions [CLAUDE.md:11-13]().

For details on the OpenCode plugin layout and sub-agent division of labor, see [OpenCode Plugin and Sub-agents](#2.4).

Sources:
[CLAUDE.md:11-13]()

---

# Integration Architecture Overview

The diagram below bridges the AI "Natural Language Space" of agent hosts to the concrete "Code Entity Space" within the `universal-modder` repository.

```mermaid
flowchart TB
  NL["NaturalLanguageSpace"]
  CE["CodeEntitySpace"]

  NL -->|ManifestsAndMarketplaces| Plugins[[".claude-plugin/plugin.json", ".codex-plugin", ".agents"]]
  NL -->|MCPConfiguration| MCPConfigs[[".mcp.json", ".codex/config.toml", ".cursor/mcp.json", ".vscode/mcp.json"]]
  NL -->|SessionHooksAndInstructions| Hooks[[".claude/settings.json", "hooks/add-to-path.sh", "AGENTS.md", "CLAUDE.md"]]
  NL -->|OpenCodeAndSubAgents| OpenCodePlugins[["plugins/opencode", "agents/mod-orchestrator.ts"]]

  Plugins --> CE
  MCPConfigs --> CE
  Hooks --> CE
  OpenCodePlugins --> CE
```

Sources:
[AGENTS.md:30-40]()
[CLAUDE.md:4-13]()

---

# Summary

The `universal-modder` repository utilizes layered integration manifests, agent-specific MCP configurations, session hooks, instruction chains, and sub-agent definitions to present a unified interface across multiple AI agent hosts [AGENTS.md:30-40](), [CLAUDE.md:4-13]().

For specific technical details, refer to the respective child pages:
- [Plugin Manifests and Marketplaces](#2.1)
- [MCP Configuration (fal server)](#2.2)
- [Session Hooks and Agent Instruction Files](#2.3)
- [OpenCode Plugin and Sub-agents](#2.4)

---

# Additional Diagram: Plugin Packaging to Code Bindings

This diagram details how high-level plugin packaging constructs map to code components and directories in the repository.

```mermaid
flowchart LR
  Manifest["PluginManifests"]
  Config["MCPConfigs"]
  Skills["SkillsAndAgentsDirectory"]

  Manifest -->|DefinesMetadata| RepoMetadata[["repo metadata & marketplace"]]
  Config -->|ConnectsTo| FalServer[["https://mcp.fal.ai/mcp"]]
  Skills -->|Populates| TargetAgentDirs[[".claude/skills & .agents/skills"]]

  RepoMetadata --> TargetAgentDirs
  FalServer --> TargetAgentDirs
```

Sources:
[AGENTS.md:30-40]()
[skills/fal-assets/SKILL.md:18-25]()

---

# Page: Plugin Manifests and Marketplaces

# Plugin Manifests and Marketplaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [skills/fal-assets/SKILL.md](skills/fal-assets/SKILL.md)

</details>



This page covers the plugin manifest files and marketplace entries for the **universal-modder** repository as exposed to various AI coding agent hosts. It details the fields, versioning, interface metadata, and marketplace specifications for the `.claude-plugin`, `.codex-plugin`, `.cursor-plugin`, and `.agents` manifests. Understanding these manifests is essential to see how the repository advertises itself as a plugin, declaring capabilities and integration points for agents like Claude, Codex, and Cursor, as well as the fal MCP ecosystem.

---

## 1. Manifest File Formats and Fields

The repository contains several parallel manifest files conforming to the expected plugin interface conventions of different AI agent platforms. Each manifest declares metadata about the **universal-modder** plugin, including its name, version, description, author information, keywords, and external URLs. They also define interface-specific metadata and link to skill and MCP configurations when applicable.

### 1.1. Common Attributes across Manifests

| Field           | Description                                                                            |
|-----------------|----------------------------------------------------------------------------------------|
| `name`          | The canonical plugin name (always `universal-modder` in this repo).                   |
| `version`       | Semantic version string for plugin iteration (e.g. `"0.2.0"`).                        |
| `description`   | Short plain-text description of the plugin’s purpose.                                 |
| `author`        | Object containing author name and optionally a URL.                                  |
| `homepage`      | URL to the repository homepage or documentation.                                     |
| `repository`    | URL of the source code repository.                                                   |
| `license`       | License identifier (e.g. `"MIT"`).                                                   |
| `keywords`      | Array of tags describing the plugin’s domain and features.                           |

These provide standardization for agent marketplaces to list and describe the plugin.

Sources: `AGENTS.md:1-45`(), `skills/fal-assets/SKILL.md:18-26`()

### 1.2. Platform-Specific Manifest Files

#### `.claude-plugin/plugin.json`

- Defines plugin metadata specifically for Claude agents.
- Includes author info, homepage, repository, license, and keywords.
- Links agent workflows to the underlying codebase and skill directories (`.claude/skills` and `skills/`).

Sources: `AGENTS.md:38-40`(), `skills/fal-assets/SKILL.md:18-26`()

#### `.claude-plugin/marketplace.json`

- Defines how Claude's plugin marketplace catalogs the plugin.
- Contains `$schema` for validation, `name`, `description`, `owner` details, and an array of `plugins`.
- The `plugins` entries define `name`, local source path, and descriptive text.

Sources: `AGENTS.md:1-14`(), `skills/fal-assets/SKILL.md:18-26`()

#### `.codex-plugin/plugin.json`

- Extends the common fields and adds agent-specific metadata like `skills` path and MCP server references.
- Contains an `interface` object with detailed descriptive fields: `displayName`, `shortDescription`, `longDescription`, `developerName`, `category`, `capabilities`, `websiteURL`, `defaultPrompt`, `brandColor`, `composerIcon`, `logo`, and `screenshots`.
- Declares `"skills": "./skills/"` directory for the Codex agent to load skill modules.
- Declares `"mcpServers": "./.mcp.json"` configuration file for MCP integration.

Sources: `AGENTS.md:15-35`(), `skills/fal-assets/SKILL.md:18-26`()

#### `.cursor-plugin/plugin.json` and `.cursor-plugin/marketplace.json`

- Similar minimal metadata for the Cursor agent plugin interface.
- Includes author name, plugin name, description, keywords, and logo path, mapping to `.agents/skills` for skill discovery.

Sources: `AGENTS.md:38-40`(), `skills/fal-assets/SKILL.md:18-26`()

#### `.agents/plugins/marketplace.json`

- Marketplace JSON used in the general `.agents` directory for multi-agent recognition across Claude Code, Codex, Cursor, Gemini CLI, Copilot, and OpenCode.
- Defines the plugin with `"name"`, `"interface"`, and an array of `"plugins"` with source URLs and policies.
- Policies dictate installation and authentication requirements.

Sources: `AGENTS.md:1-15`(), `skills/fal-assets/SKILL.md:18-26`()

---

## 2. Plugin Versioning and Compatibility

All main plugin manifests (`.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `.cursor-plugin/plugin.json`) specify a common semantic version `"0.2.0"`. This versioning signals compatibility across agent platforms for the plugin implementation and ensures that multi-agent environments load matching skill and MCP configurations.

Sources: `AGENTS.md:30-40`(), `skills/fal-assets/SKILL.md:18-26`()

---

## 3. Interface Metadata and UI Integration

The Codex plugin manifest contains rich interface metadata encapsulated in the `interface` object, which governs how agent IDEs and chat surfaces present the toolkit:

- `displayName`: Human-readable plugin name (`universal-modder`).
- `shortDescription` and `longDescription`: Summaries for UI tooltips and plugin stores.
- `developerName`: Plugin author/maintainer (`Rehan`).
- `category`: E.g., `Developer Tools` for filtering.
- `capabilities`: Declares supported interaction modes, such as `Interactive` and `Write`.
- `websiteURL`: Points to source or documentation.
- `defaultPrompt`: Example commands or queries for users (`"Mod this game: add a new weapon with fal-generated sprites"`).
- `brandColor`, `composerIcon`, `logo`: Visual branding assets located in `docs/media/`.

Sources: `AGENTS.md:1-15`(), `skills/fal-assets/SKILL.md:18-26`()

---

## 4. Marketplace Entries and Installation Policies

Marketplace JSON files describe available plugins with minimal fields. Notably, `.agents/plugins/marketplace.json` includes a `policy` object per plugin with:

- `installation`: Status string (`"AVAILABLE"`).
- `authentication`: Status string (`"ON_INSTALL"`), indicating that authentication (such as `FAL_KEY` or OAuth relay setup) is required during or immediately after installation.

The `source` key supports local paths (like `"./"`) or external URIs (like `https://github.com/rehan-remade/universal-modder.git`).

Sources: `AGENTS.md:16-37`(), `skills/fal-assets/SKILL.md:18-36`()

---

## 5. Data Flow and Integration Architecture

The manifest files serve as declarative metadata consumed by external agent hosts and marketplaces:

- On plugin registration, the agent host reads the platform-specific `.plugin.json` to configure the plugin interface, version, and author data.
- Marketplace ingestion reads `marketplace.json` files to list available plugins, display descriptions, and link to installation sources.
- Agent runners additionally use `skills` and `mcpServers` paths specified in `.codex-plugin/plugin.json` or `.mcp.json` to locate skill directories and MCP server configurations dynamically.
- The plugin's metadata informs UI features such as branding, default prompts, and categorization inside agent platforms.

Sources: `AGENTS.md:15-40`(), `skills/fal-assets/SKILL.md:18-36`()

---

## 6. Diagrams

### Natural Language Interface to Code Entities

```mermaid
graph TD
  NL[""Natural Language Prompt / User Intent""] --> AGENT[""Agent Host (Claude/Codex/Cursor)""]
  AGENT --> MANIFEST[""Plugin Manifest (.claude-plugin/plugin.json, .codex-plugin/plugin.json)""]
  MANIFEST --> SKILLS[""Skill Module (skills/mod-any-game/SKILL.md)""]
  MANIFEST --> MCP[""MCP Config (.mcp.json)""]
  MCP --> FAL[""fal MCP Server (https://mcp.fal.ai/mcp)""]
  SKILLS --> CLI[""Python CLI (bin/um)""]

  subgraph "Natural Language Space"
    NL
  end

  subgraph "Code Entity Space"
    AGENT
    MANIFEST
    SKILLS
    MCP
    FAL
    CLI
  end
```

Sources: `AGENTS.md:1-40`(), `skills/fal-assets/SKILL.md:18-36`()

### Plugin Manifest to Code and Configuration Files

```mermaid
graph LR
  PluginManifest[""Plugin Manifest (.plugin.json)""] 
  MarketplaceJSON[""Marketplace JSON (marketplace.json)""]
  SkillsDir[""skills/ Directory""]
  MCPConfig[""Config Files (.mcp.json, .codex/config.toml)""]

  PluginManifest -->|"declares"| SkillsDir
  PluginManifest -->|"declares"| MCPConfig
  MarketplaceJSON -->|"declares"| PluginManifest
  MarketplaceJSON -->|"used by"| MCPServer[""fal MCP Server""]
  SkillsDir -->|"provides"| AgentSkillModules[""Agent Skill Code""]
  MCPConfig -->|"configures"| MCPServer

  subgraph "Code Entity Space"
    PluginManifest
    MarketplaceJSON
    SkillsDir
    MCPConfig
    MCPServer
    AgentSkillModules
  end
```

Sources: `AGENTS.md:15-40`(), `skills/fal-assets/SKILL.md:18-36`()

---

## 7. Summary

The **universal-modder** repository publishes its functionality via multiple plugin manifests adhering to platform-specific schemas for Claude, Codex, Cursor, and generic multi-agent environments. These manifests declare metadata such as name, version, author, descriptions, skills paths, and MCP server configurations. The accompanying marketplace JSON files advertise plugin availability, sources, and installation policies, bridging natural language prompts with the underlying repository structures and Python CLI tools (`bin/um`).

Sources: `AGENTS.md:1-45`(), `skills/fal-assets/SKILL.md:1-46`()

---

# Page: MCP Configuration (fal server)

# MCP Configuration (fal server)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/fal-assets/SKILL.md](.agents/skills/fal-assets/SKILL.md)
- [.claude/skills/fal-assets/SKILL.md](.claude/skills/fal-assets/SKILL.md)
- [.codex/config.toml](.codex/config.toml)
- [CLAUDE.md](CLAUDE.md)
- [SECURITY.md](SECURITY.md)
- [examples/aoe2-de-civ/README.md](examples/aoe2-de-civ/README.md)
- [examples/aoe2-de-civ/assets/gen.sh](examples/aoe2-de-civ/assets/gen.sh)
- [examples/terraria-tmodloader/README.md](examples/terraria-tmodloader/README.md)
- [examples/terraria-tmodloader/assets/make_art.sh](examples/terraria-tmodloader/assets/make_art.sh)
- [tests/test_fal_key.py](tests/test_fal_key.py)

</details>



## 1. Purpose and Scope

The fal MCP (Model Context Protocol) server provides a centralized RESTful endpoint (`https://mcp.fal.ai/mcp`) that universal-modder agent hosts, IDE integrations, and the `um` CLI communicate with [.claude/skills/fal-assets/SKILL.md:18](). The MCP configuration files specify the URL of this server alongside authorization credentials, enabling authenticated agent commands and skill invocations against the fal generative infrastructure [.claude/skills/fal-assets/SKILL.md:8-11]().

This page details:
- How the fal MCP server is wired across agent and IDE configurations (`.mcp.json`, `.codex/config.toml`, `.cursor/mcp.json`, and `.vscode/mcp.json`) [.claude/skills/fal-assets/SKILL.md:19-25]()
- The handling, precedence, and storage of the `FAL_KEY` bearer token across the environment, desktop keyring, and secure local files [tests/test_fal_key.py:41-78]()
- OAuth relay alternatives and fallback mechanisms when API keys are absent [.claude/skills/fal-assets/SKILL.md:27-36]()
- Data flow and code entity mappings within the Python backend [tests/test_fal_key.py:18-38]()

Sources: [.claude/skills/fal-assets/SKILL.md:8-36](), [tests/test_fal_key.py:1-78]()

---

## 2. MCP Server Configuration Files

Universal-modder pre-configures the fal MCP server for multiple agent and IDE environments. Each configuration maps the hosted MCP endpoint to the appropriate client format while expecting the `FAL_KEY` environment variable or token reference [.claude/skills/fal-assets/SKILL.md:18-25]().

### 2.1 Claude Code (`.mcp.json`)
Claude Code utilizes a root-level `.mcp.json` manifest to declare HTTP transport MCP servers [.claude/skills/fal-assets/SKILL.md:20](). It configures the server URL and injects the bearer token header dynamically from the environment.

- **URL**: `https://mcp.fal.ai/mcp` [.claude/skills/fal-assets/SKILL.md:18]()
- **Authorization**: `Bearer ${FAL_KEY}`

Sources: [.claude/skills/fal-assets/SKILL.md:18-20]()

### 2.2 Codex (`.codex/config.toml`)
For Codex agents, project-scoped MCP servers are defined in `.codex/config.toml` under the `[mcp_servers.fal]` table [.codex/config.toml:1-6](). Instead of raw string interpolation, it specifies a `bearer_token_env_var` property pointing directly to `FAL_KEY` [.codex/config.toml:6]().

```toml
[mcp_servers.fal]
url = "https://mcp.fal.ai/mcp"
bearer_token_env_var = "FAL_KEY"
```
[.codex/config.toml:4-6]()

Sources: [.codex/config.toml:1-6](), [.claude/skills/fal-assets/SKILL.md:21]()

### 2.3 Cursor (`.cursor/mcp.json`)
Cursor integrates MCP endpoints via `.cursor/mcp.json` [.claude/skills/fal-assets/SKILL.md:22](). It uses standard Cursor environment interpolation variables (`${env:FAL_KEY}`) within the authorization header structure.

- **URL**: `https://mcp.fal.ai/mcp` [.claude/skills/fal-assets/SKILL.md:18]()
- **Authorization**: `Bearer ${env:FAL_KEY}`

Sources: [.claude/skills/fal-assets/SKILL.md:22]()

### 2.4 VS Code and GitHub Copilot (`.vscode/mcp.json`)
VS Code extensions supporting MCP define server registries under `.vscode/mcp.json` [.claude/skills/fal-assets/SKILL.md:23](). Similar to Cursor, it references environment variables via `${env:FAL_KEY}`.

- **URL**: `https://mcp.fal.ai/mcp` [.claude/skills/fal-assets/SKILL.md:18]()
- **Authorization**: `Bearer ${env:FAL_KEY}`

Sources: [.claude/skills/fal-assets/SKILL.md:23]()

---

## 3. FAL_KEY Bearer Token Handling and Resolution

The security architecture of universal-modder ensures that sensitive API keys are never checked into version control [SECURITY.md:13-16](). The `um fal` CLI and related utilities resolve `FAL_KEY` following a strict precedence order implemented in Python [tests/test_fal_key.py:41-78]().

### 3.1 Key Resolution Precedence
When an agent or CLI command requires authentication, `um fal` checks key sources in the following sequence [tests/test_fal_key.py:41-48]():
1. **Environment Variables**: `FAL_KEY` or `FAL_KEY_FILE` present in the active shell environment [tests/test_fal_key.py:41-60]().
2. **OS Desktop Keyring**: Retrieved via platform secure storage (e.g., Linux `secret-tool` via `libsecret`, or Windows Credential Manager) when stored previously via `um fal key set` [.claude/skills/fal-assets/SKILL.md:13-15]().
3. **Secure Local File**: Owner-only restricted plaintext file (`~/.secrets/fal-key`, configured with `0600` permissions on POSIX systems) [tests/test_fal_key.py:45-46](), [tests/test_fal_key.py:107-109]().
4. **Local `.env` File**: `FAL_KEY="..."` parsed from a local `.env` file in the working directory [tests/test_fal_key.py:41-42]().

If no key is found across these sources, commands that require fal exit with an error prompt [tests/test_fal_key.py:76-78]().

### 3.2 OAuth Relay Fallback
If direct API key configuration is undesirable or unavailable, agents can connect to fal's OAuth relay endpoint (`https://mcp.fal.ai/mcp-relay`) using browser-based sign-in [.claude/skills/fal-assets/SKILL.md:30-36](). For example, Claude Code supports adding the OAuth transport via CLI commands (`claude mcp add --transport http fal-oauth https://mcp.fal.ai/mcp-relay`) [CLAUDE.md:8-9](), [.claude/skills/fal-assets/SKILL.md:32-33]().

Sources: [SECURITY.md:13-16](), [.claude/skills/fal-assets/SKILL.md:12-36](), [tests/test_fal_key.py:41-78]()

---

## 4. Data Flow and Integration Overview

The configuration layer ties host environments and CLI execution contexts directly to the hosted fal MCP server.

### Diagram: MCP Configurations to MCP Server and Token Flow
```mermaid
graph TD
    subgraph "ConfigFiles"
        MCPC[".mcp.json"]
        CODC[".codex/config.toml"]
        CURC[".cursor/mcp.json"]
        VSC[".vscode/mcp.json"]
    end

    subgraph "Environment"
        FALKEY["FAL_KEY Env Var"]
    end

    subgraph "MCPClientRuntime"
        CLIENT["MCP Client / Agent SDK"]
    end

    subgraph "RemoteServer"
        FALSERVER["fal MCP Server\nhttps://mcp.fal.ai/mcp"]
    end

    MCPC --> CLIENT
    CODC --> CLIENT
    CURC --> CLIENT
    VSC --> CLIENT

    FALKEY -. "Environment Variable" .-> CLIENT

    CLIENT -- "Authorization: Bearer ${FAL_KEY}" --> FALSERVER
```
Sources: [.claude/skills/fal-assets/SKILL.md:18-25](), [.codex/config.toml:1-6]()

---

## 5. Code Entity Relationships & Key Resolution

In the Python backend implementation (`um/fal.py`), key management and retrieval functions handle keyring lookups, environment variables, and file fallbacks [tests/test_fal_key.py:18-38](). 

### Diagram: Natural Language Space to Code Entity Mapping
```mermaid
graph LR
    KeyReq["User / Agent Fal Request"] --> CLIModule["um/fal.py CLI Module"]
    
    subgraph "CodeEntitySpace"
        CLIModule --> FalKeyFunc["fal_key()"]
        FalKeyFunc --> EnvCheck["os.environ.get('FAL_KEY')"]
        FalKeyFunc --> KeyringCheck["keyring_get()"]
        FalKeyFunc --> FileCheck["write_key_file() / .env reader"]
        
        KeyringCheck --> SecretTool["shutil.which('secret-tool')"]
        FileCheck --> SecDir["~/.secrets/fal-key (0600)"]
    end
    
    CLIModule --> HttpClient["HTTP Client Builder"]
    HttpClient -- "Bearer Token Header" --> FalServerEndpoint["https://mcp.fal.ai/mcp"]
```
Sources: [tests/test_fal_key.py:18-146](), [.claude/skills/fal-assets/SKILL.md:13-18]()

---

## 6. Summary

- The fal MCP endpoint `https://mcp.fal.ai/mcp` is consistently registered across Claude, Codex, Cursor, and VS Code [.claude/skills/fal-assets/SKILL.md:18-25]().
- Bearer token authentication relies on `FAL_KEY`, injected dynamically through client configuration placeholders [.claude/skills/fal-assets/SKILL.md:27-28]().
- The `um fal` CLI provides robust fallback resolution via environment variables, desktop keyrings, restricted secret files, and `.env` parsing [tests/test_fal_key.py:41-78]().
- OAuth relay alternatives allow browser-based authentication when API keys are not locally configured [.claude/skills/fal-assets/SKILL.md:30-36]().

Sources: [.claude/skills/fal-assets/SKILL.md:12-40](), [tests/test_fal_key.py:41-146]()

---

# Page: Session Hooks and Agent Instruction Files

# Session Hooks and Agent Instruction Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/mod-any-game/references/safety.md](.agents/skills/mod-any-game/references/safety.md)
- [.claude/skills/mod-any-game/references/safety.md](.claude/skills/mod-any-game/references/safety.md)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [skills/fal-assets/SKILL.md](skills/fal-assets/SKILL.md)
- [skills/mod-any-game/references/safety.md](skills/mod-any-game/references/safety.md)

</details>



## Purpose and Scope

This page covers the technical implementation and operational flow of session hooks, environment bootstrap scripts, and agent instruction files within the universal-modder repository (`https://github.com/rehan-remade/universal-modder`). These mechanisms configure agent runtimes, ensure CLI tools are immediately available on the system `PATH`, standardise onboarding across multiple AI coding agents (such as Claude Code, Codex, Cursor, Gemini, and GitHub Copilot), and maintain synchronised skill directory copies.

Sources:
- `AGENTS.md:1-45`()
- `CONTRIBUTING.md:68-72`()

---

## 1. The `SessionStart` Hook in `.claude/settings.json`

The Claude Code agent environment is configured via `.claude/settings.json`, which defines a lifecycle hook under the `SessionStart` event matcher. This hook listens for session startup, resume, clearing, or compacting events (`"startup|resume|clear|compact"`) and executes an initial shell bootstrap command.

```json
{
  "hooks": {
    "SessionStart": [
      {
        "matcher": "startup|resume|clear|compact",
        "hooks": [
          {
            "type": "command",
            "command": "bash \"$CLAUDE_PROJECT_DIR/hooks/add-to-path.sh\" \"$CLAUDE_PROJECT_DIR\""
          }
        ]
      }
    ]
  }
}
```

When triggered, the hook resolves the environment variable `$CLAUDE_PROJECT_DIR` (provided externally by the agent runtime) and passes it as an argument to the path-addition script. This ensures that repository-specific binaries are prepended to the environment `PATH` before any interactive agent tasks or tool calls begin.

Sources:
- `.claude/settings.json:1-15` (from existing page context)

---

## 2. The `hooks/add-to-path.sh` Script

Invoked directly by the `.claude/settings.json` `SessionStart` hook, `hooks/add-to-path.sh` accepts the root project directory path as an argument and injects the repository's `bin/` directory into the shell's `PATH` variable.

- **Execution target:** Adds `$PROJECT_DIR/bin` to the front of `PATH`.
- **Outcome:** Exposes CLI utilities like `bin/um` directly to the agent shell environment without requiring manual user intervention or global shell configuration edits.

Sources:
- `AGENTS.md:16-19`()
- `.claude/settings.json:3-12` (from existing page context)

---

## 3. The Agent Instruction Chain: `AGENTS.md`, `CLAUDE.md`, and `GEMINI.md`

Universal-modder maintains a hierarchy of natural language instruction files designed to orient different agent architectures to the toolkit's conventions, safety rules, and modding loops.

### 3.1. Root Onboarding in `AGENTS.md`
`AGENTS.md` serves as the primary entry point for any agent opening the repository:
- Introduces the project scope: a game-modding toolkit and shared knowledge base (`AGENTS.md:1-5`).
- Outlines the 10-step modding loop from intake to publishing (`AGENTS.md:8-13`).
- Documents the `bin/um` Python CLI groups (`scan`, `fal`, `comfy`, `sprite`, `render3d`, `win`, `video`, `backup`, `publish`, `kb`) (`AGENTS.md:16-29`).
- Specifies MCP configuration requirements (`https://mcp.fal.ai/mcp` with `Authorization: Bearer $FAL_KEY`) (`AGENTS.md:30-37`).
- Details hard safety and legal boundaries (single-player/offline only, no anti-cheat bypasses, no leaked assets or decompiled code) (`AGENTS.md:46-60`).

### 3.2. Platform-Specific Instructions (`CLAUDE.md` and `GEMINI.md`)
Specific agent hosts receive tailored instructions that point back to the core toolkit:
- **`CLAUDE.md`**: Configures Claude Code plugin execution, namespaced skills (`/universal-modder:mod-any-game`), `.mcp.json` binding, and `.claude/skills` directory mappings.
- **`GEMINI.md`**: Adapts workflows for Gemini-based environments, referencing `gemini-extension.json` and `.agents/skills` or `.gemini/skills` directories.

Sources:
- `AGENTS.md:1-70`()
- `CONTRIBUTING.md:1-79`()

---

## 4. Skill Directory Copies and Synchronisation

To support multiple agent runtimes (Codex, Claude Code, Gemini CLI, Copilot, OpenCode) without relying on symlinks—which can cause cross-platform compatibility issues on Windows clones—agent skill definitions are maintained as physical directory copies (`CONTRIBUTING.md:68-72`).

- **Canonical Source:** `skills/` contains the primary Agent Skills (`SKILL.md` frontmatter with `name` and `description`) (`CONTRIBUTING.md:68-69`).
- **Target Directories:** Copied to `.agents/skills/` (for Codex, Gemini, Copilot, OpenCode) and `.claude/skills/` (for Claude Code) (`AGENTS.md:38-40`).
- **Verification:** CI and local contribution tests enforce that skill copies remain identical to the canonical `skills/` directory (`CONTRIBUTING.md:70-72`).

Sources:
- `AGENTS.md:38-40`()
- `CONTRIBUTING.md:68-72`()

---

## 5. Architectural Diagrams

### 5.1. Session Environment Initialization Flow
This diagram bridges the natural language session start event to specific configuration files (`.claude/settings.json`), shell scripts (`hooks/add-to-path.sh`), and runtime executables (`bin/um`).

```mermaid
flowchart TD
  AgentStartup["Agent Session Start event"] --> SettingsJson[".claude/settings.json"]
  SettingsJson --> HookMatcher["SessionStart hook matcher 'startup|resume|clear|compact'"]
  HookMatcher --> AddToPathScript["hooks/add-to-path.sh \"$CLAUDE_PROJECT_DIR\""]
  AddToPathScript --> ExportPath["export PATH=\"$PROJECT_DIR/bin:$PATH\""]
  ExportPath --> UmCli["Python CLI executable bin/um available in environment"]
```

Sources:
- `.claude/settings.json:1-15` (from existing page context)
- `AGENTS.md:16-19`()

---

### 5.2. Instruction Chain to Runtime Configuration Mapping
This diagram maps natural language instruction entry points (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`) to their corresponding configuration entities, skill sync paths, and MCP integrations.

```mermaid
graph TD
  AgentsMd["AGENTS.md (Root Onboarding)"] --> ClaudeMd["CLAUDE.md (Claude Code)"]
  AgentsMd --> GeminiMd["GEMINI.md (Gemini CLI)"]

  ClaudeMd --> ClaudeSettings[".claude/settings.json"]
  ClaudeSettings --> AddToPath["hooks/add-to-path.sh"]

  AgentsMd --> McpJson[".mcp.json / .codex/config.toml / .cursor/mcp.json"]
  McpJson --> FalServer["fal MCP server endpoint https://mcp.fal.ai/mcp"]

  AgentsMd --> CanonicalSkills["skills/ (Canonical Skill Library)"]
  CanonicalSkills --> ClaudeSkills[".claude/skills/"]
  CanonicalSkills --> AgentSkills[".agents/skills/"]
```

Sources:
- `AGENTS.md:1-45`()
- `CONTRIBUTING.md:68-72`()
- `skills/fal-assets/SKILL.md:18-26`()

---

# Page: OpenCode Plugin and Sub-agents

# OpenCode Plugin and Sub-agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/mod-game-worker.md](agents/mod-game-worker.md)
- [agents/mod-offline-worker.md](agents/mod-offline-worker.md)
- [agents/mod-orchestrator.md](agents/mod-orchestrator.md)
- [plugins/opencode/README.md](plugins/opencode/README.md)
- [plugins/opencode/index.ts](plugins/opencode/index.ts)
- [plugins/opencode/package.json](plugins/opencode/package.json)
- [tests/test_opencode_plugin.py](tests/test_opencode_plugin.py)

</details>



This page details the implementation of the `plugins/opencode` integration package (`index.ts`, `package.json`) and the multi-agent orchestration architecture defined in the `agents/` directory (`mod-orchestrator`, `mod-game-worker`, and `mod-offline-worker`). It covers how the OpenCode plugin exposes the universal-modder toolkit as a tool while registering the fal Model Context Protocol (MCP) server, and how the sub-agent swarm divides modding labor between live game interaction, offline research, and project supervision.

Sources: `plugins/opencode/package.json:1-12`(), `plugins/opencode/index.ts:1-156`(), `agents/mod-orchestrator.md:1-67`(), `agents/mod-game-worker.md:1-49`(), `agents/mod-offline-worker.md:1-43`()

---

## 1. OpenCode Plugin Architecture (`plugins/opencode`)

The OpenCode plugin acts as the bridge between OpenCode 2 agent sessions and the `um` CLI backend. Defined as a module package in `plugins/opencode/package.json:1-12`(), it integrates directly with the OpenCode plugin API (`@opencode/plugin`).

### Package Manifest and Dependencies
The package specifies `@opencode/plugin` as a peer dependency and points its main export to `index.ts`:

- Package Name: `universal-modder` (`[plugins/opencode/package.json:2-3]()`)
- Entry Point: `index.ts` (`[plugins/opencode/package.json:8]()`)
- Peer Dependencies: `@opencode/plugin: "*"` (`[plugins/opencode/package.json:9-11]()`)

Sources: `plugins/opencode/package.json:1-12`()

### Plugin Initialization and Tool Registration
The plugin setup routine (`Plugin.define` in `[plugins/opencode/index.ts:92-156]()`) performs two main tasks upon session load:
1. **MCP Transformation**: Dynamically injects the remote fal MCP server (`https://mcp.fal.ai/mcp`) into the session configuration via `falMcp()` if `FAL_KEY` is present in the environment (`[plugins/opencode/index.ts:23-31](), [plugins/opencode/index.ts:100-104]()`).
2. **Tool Namespace Expansion**: Registers a single passthrough tool namespace under `um` containing the `run` tool (`[plugins/opencode/index.ts:106-136]()`).

Instead of cluttering the agent context with a separate tool for every CLI command, the plugin exposes a single `um_run` equivalent (`run`) that accepts an `args` array and an optional `cwd` (`[plugins/opencode/index.ts:123-135]()`).

### Executing CLI Commands and Group Validation
When an agent invokes `um:run`, the plugin validates the command group against the known list of `GROUPS` extracted from `um/cli.py` (`[plugins/opencode/index.ts:45-56](), [plugins/opencode/index.ts:143-149]()`). If an unknown group is provided, it returns an error message listing the valid groups without spawning a child process.

Valid commands are spawned asynchronously using Node's `child_process.spawn` (`[plugins/opencode/index.ts:73-90]()`):
- `resolveUm()` checks whether a local checkout script exists (`bin/um`) or falls back to `um` on `PATH` (or `win32` platform constraints) (`[plugins/opencode/index.ts:60-71]()`).
- `run()` captures `stdout` and `stderr` streams, handles signal abortion, and returns the exit code and output string (`[plugins/opencode/index.ts:73-90]()`).

A synchronization test suite (`[tests/test_opencode_plugin.py:27-29]()`) statically parses `plugins/opencode/index.ts` to ensure that `GROUPS` strictly matches `GROUPS` in `um/cli.py`.

Sources: `plugins/opencode/index.ts:1-156](), [tests/test_opencode_plugin.py:1-37]()`

### Diagram: OpenCode Plugin Execution Flow

```mermaid
graph TD
  A["OpenCodeAgentSession"] -->|"InvokesTool um:run"| B["PluginDefineSetup [plugins/opencode/index.ts:92-94]"]
  B -->|"Resolves Binary"| C["resolveUm [plugins/opencode/index.ts:60-71]"]
  C -->|"Local bin/um or PATH"| D["Validate Group"| E["GROUP_NAMES Set Check [plugins/opencode/index.ts:58]"]
  E -->|"Invalid Group"| F["Return Typo Response [plugins/opencode/index.ts:143-149]"]
  E -->|"Valid Group"| G["spawn child_process [plugins/opencode/index.ts:80]"]
  G -->|"Executes um CLI"| H["Result Output & Exit Code [plugins/opencode/index.ts:151-155]"]
  B -->|"Transforms MCP"| I["falMcp [plugins/opencode/index.ts:23-31]"]
  I -->|"Bearer Auth"| J["Remote MCP https://mcp.fal.ai/mcp"]

  style A fill:#fff,stroke:#000,stroke-width:2px
  style B fill:#fff,stroke:#000,stroke-width:2px
  style C fill:#fff,stroke:#000,stroke-width:2px
  style D fill:#fff,stroke:#000,stroke-width:2px
  style E fill:#fff,stroke:#000,stroke-width:2px
  style F fill:#fff,stroke:#000,stroke-width:2px
  style G fill:#fff,stroke:#000,stroke-width:2px
  style H fill:#fff,stroke:#000,stroke-width:2px
  style I fill:#fff,stroke:#000,stroke-width:2px
  style J fill:#fff,stroke:#000,stroke-width:2px
```

Sources: `plugins/opencode/index.ts:23-155](), [tests/test_opencode_plugin.py:1-37]()`

---

## 2. Sub-Agents Division of Labor (`agents/`)

Complex modding tasks require splitting responsibilities across specialised agent roles to prevent context pollution and ensure safety boundaries. The repository defines three sub-agent personas in the `agents/` directory.

| Agent Role | Definition File | Operational Boundary | Primary Responsibilities |
| :--- | :--- | :--- | :--- |
| **Supervisor** | `agents/mod-orchestrator.md` (`[agents/mod-orchestrator.md:2-4]()`) | Manages project workflow; coordinates workers; talks to the user. | Plans work, spawns/resumes workers, reviews claims against evidence, maintains `MODLOG.md` and `STATUS.md`. |
| **Game Worker** | `agents/mod-game-worker.md` (`[agents/mod-game-worker.md:2-4]()`) | **Only agent permitted to interact with the running game process.** | Builds/deploys mods, launches executables, runs live probes, measures metrics, executes safety checks. |
| **Offline Worker** | `agents/mod-offline-worker.md` (`[agents/mod-offline-worker.md:2-4]()`) | **Never touches the running game or installs files.** | Studies SDKs/dumps, designs algorithms, writes generators/patches, runs stub tests. |

Sources: `agents/mod-orchestrator.md:1-67](), [agents/mod-game-worker.md:1-48](), [agents/mod-offline-worker.md:1-43`()

### Supervisor (`mod-orchestrator`)
The orchestrator acts as the project supervisor. In Claude Code, it runs as the main session (`claude --agent mod-orchestrator`) (`[agents/mod-orchestrator.md:3]()`). 
- **Workflow Control**: It reads `STATUS.md`, `MODLOG.md`, and hands off tasks to background workers (`[agents/mod-orchestrator.md:11-17]()`).
- **Safety Enforcement**: It ensures that rules regarding save backups, anti-cheat boundaries, and explicit user confirmations are strictly obeyed before delegating (`[agents/mod-orchestrator.md:48-62]()`).
- **Verification**: It never trusts worker claims blindly; it verifies states via logs, file hashes, screenshots, or state files before reporting to the user (`[agents/mod-orchestrator.md:44-47]()`).

Sources: `agents/mod-orchestrator.md:1-67`()

### Game Worker (`mod-game-worker`)
The game worker executes tasks requiring runtime environment access (`[agents/mod-game-worker.md:3]()`).
- **Live Probing**: Serves as the interactive oracle, verifying changes inside the active game loop (`[agents/mod-game-worker.md:16]()`).
- **Safety Guardrails**: Implements strict checks before automating mouse/keyboard input (`um win drive --proc <game> idle`), backs up saves via `um backup`, and terminates processes exclusively by exact PID (`[agents/mod-game-worker.md:30-34]()`).

Sources: `agents/mod-game-worker.md:1-49`()

### Offline Worker (`mod-offline-worker`)
The offline worker handles static analysis and code generation (`[agents/mod-offline-worker.md:3]()`).
- **Static Research**: Analyzes game object dumps, decompiled codebases, SDK headers, and community references without launching executables (`[agents/mod-offline-worker.md:15-20]()`).
- **Generative Patching**: Writes generators and patches rather than hand-editing outputs, ensuring mods can be rebuilt cleanly after game patches (`[agents/mod-offline-worker.md:22]()`).
- **Stub Testing**: Validates logic against local mock APIs and test harnesses prior to live deployment (`[agents/mod-offline-worker.md:23]()`).

Sources: `agents/mod-offline-worker.md:1-43`()

### Diagram: Sub-Agent Task Routing & Division

```mermaid
graph TD
  A["UserOrchestratorSessionagents/mod-orchestrator.md"] -->|"Spawns/Resumes"| B["mod-game-workeragents/mod-game-worker.md"]
  A -->|"Spawns/Resumes"| C["mod-offline-workeragents/mod-offline-worker.md"]
  
  B -->|"Deploys & Launches"| D["RunningGameProcessOracle"]
  D -->|"Logs & Crashes"| B
  B -->|"Reports DONE/QUESTION"| A
  
  C -->|"Studies SDKs & Dumps"| E["StaticReferencesKnowledgeBase"]
  C -->|"Writes Generators & Patches"| F["StubTestsAndStubs"]
  C -->|"Reports Done & Live Probes"| A

  style A fill:#fff,stroke:#000,stroke-width:2px
  style B fill:#fff,stroke:#000,stroke-width:2px
  style C fill:#fff,stroke:#000,stroke-width:2px
  style D fill:#fff,stroke:#000,stroke-width:2px
  style E fill:#fff,stroke:#000,stroke-width:2px
  style F fill:#fff,stroke:#000,stroke-width:2px
```

Sources: `agents/mod-orchestrator.md:1-33](), [agents/mod-game-worker.md:1-25](), [agents/mod-offline-worker.md:1-25`()

---

## 3. Interaction Flow and Safety Boundaries

The coordination model enforces strict separation of concerns between static reasoning and dynamic intervention. When an offline study hits a roadblock or requires runtime verification, the offline worker hands a named list of live probes back to the orchestrator (`[agents/mod-offline-worker.md:24]()`), which sequences them for the game worker (`[agents/mod-orchestrator.md:28]()`).

```mermaid
graph LR
  O["mod-orchestratoragents/mod-orchestrator.md"] -->|"Assigns Study Task"| OW["mod-offline-workeragents/mod-offline-worker.md"]
  OW -->|"Produces Generator & Probe List"| O
  O -->|"Assigns Live Probe Task"| GW["mod-game-workeragents/mod-game-worker.md"]
  GW -->|"Executes um win / um backup & Tests"| G["RunningGameEnvironment"]
  G -->|"Returns Metrics & Logs"| GW
  GW -->|"Reports Measured Results"| O

  style O fill:#fff,stroke:#000,stroke-width:2px
  style OW fill:#fff,stroke:#000,stroke-width:2px
  style GW fill:#fff,stroke:#000,stroke-width:2px
  style G fill:#fff,stroke:#000,stroke-width:2px
```

Sources: `agents/mod-orchestrator.md:15-21](), [agents/mod-game-worker.md:10-16](), [agents/mod-offline-worker.md:15-24`()

---

# Page: Agent Skills Library

# Agent Skills Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/mod-any-game/SKILL.md](.agents/skills/mod-any-game/SKILL.md)
- [.claude/skills/mod-any-game/SKILL.md](.claude/skills/mod-any-game/SKILL.md)
- [README.md](README.md)
- [knowledge/techniques/oracles-how-agents-know-a-mod-works.md](knowledge/techniques/oracles-how-agents-know-a-mod-works.md)
- [skills/asset-pipeline/SKILL.md](skills/asset-pipeline/SKILL.md)
- [skills/mashup-mods/SKILL.md](skills/mashup-mods/SKILL.md)
- [skills/mod-any-game/SKILL.md](skills/mod-any-game/SKILL.md)

</details>



The `skills/` directory houses modular instruction sets, execution pipelines, and engine-specific reference playbooks that guide AI coding agents through the lifecycle of PC game modification. At the center of this library is the core orchestrator skill `skills/mod-any-game/SKILL.md`, which coordinates specialized sub-skills (`skills/mashup-mods/SKILL.md`, `skills/asset-pipeline/SKILL.md`, etc.) and toolkit commands (`um`) to transition a natural language idea into a verified, in-game modification with recorded evidence [README.md:73-95](), [skills/mod-any-game/SKILL.md:1-39]().

```mermaid
graph TD
    NLI["Natural Language Input: Add Nuke to Terraria"] --> MAG["mod-any-game skill (skills/mod-any-game/SKILL.md)"]
    MAG --> UMScan["um scan --list / um scan <game>"]
    UMScan --> EngineRef["Engine Playbook: references/engines/unity.md"]
    EngineRef --> RouteSel["Route Selection: Loader API / Harmony Patch"]
    RouteSel --> LabSetup["um backup create <saves> --name game-saves"]

    Sources: "Sources: README.md:73-95, skills/mod-any-game/SKILL.md:1-65"
```

For detailed guides, see the child pages below:
- [mod-any-game Skill and Engine Playbooks](#3.1)
- [Recon and Reverse Engineering Skills](#3.2)
- [Mashup, Porting and Asset Skills](#3.3)
- [Automation, Publish and Field-Note Skills](#3.4)

---

## 3.1. mod-any-game Skill and Engine Playbooks

The foundational execution loop is defined in `skills/mod-any-game/SKILL.md`. It standardizes the agent workflow into ten sequential steps: Intake, Recon, Route Selection, Lab Setup, Source Inspection, Vertical Slice, Asset Generation, In-Game Verification, Packaging, and Field-Note Contribution [README.md:84-95](), [skills/mod-any-game/SKILL.md:40-107]().

Engine-specific nuances, loader installation steps, and memory layout conventions are stored under `references/engines/`. These reference playbooks cover major runtime environments including Unity, Unreal Engine, Bethesda creation engines, Minecraft (Fabric/Forge), Mount & Blade II: Bannerlord, Spelunky/Isaac, ZenGin, and retro-decompilation targets [skills/mod-any-game/SKILL.md:54-65]().

For details, see [mod-any-game Skill and Engine Playbooks](#3.1).

Sources: `skills/mod-any-game/SKILL.md:1-192`, `README.md:73-95`

---

## 3.2. Recon and Reverse Engineering Skills

Before writing code, agents execute reconnaissance using `skills/game-recon` and `skills/reverse-engineering` to fingerprint game executables, detect anti-cheat drivers, analyze managed vs. native assemblies, and locate save directories (`um scan`, `um backup`) [skills/mod-any-game/SKILL.md:54-65](). 

Reverse engineering tasks utilize decompilers and analysis utilities—such as `ilspycmd`, `Cpp2IL`, Vineflower, and live memory inspectors like UnityExplorer, UE4SS, and REFramework—to populate `MODLOG.md` with exact class names, method signatures, and data offsets [skills/mod-any-game/SKILL.md:91-101]().

For details, see [Recon and Reverse Engineering Skills](#3.2).

Sources: `skills/mod-any-game/SKILL.md:54-101`

---

## 3.3. Mashup, Porting and Asset Skills

```mermaid
graph TD
    NLP["Natural Language Prompt: Put Minecraft in GTA V"] --> MashupSkill["mashup-mods skill (skills/mashup-mods/SKILL.md)"]
    MashupSkill --> PipeContract["Bridge Contract & IPC Protocol (docs/CONTRACT.md)"]
    PipeContract --> GuestProc["Guest Process: Minecraft Fabric Client Mod"]
    PipeContract --> HostPlugin["Host Plugin: ScriptHookV Native C++ Add-on"]
    HostPlugin --> AssetPipe["Asset Pipeline (skills/asset-pipeline/SKILL.md)"]
    AssetPipe --> FalCLI["um fal / um sprite / um render3d"]

    Sources: "Sources: skills/mashup-mods/SKILL.md:1-89, skills/asset-pipeline/SKILL.md:1-51"
```

Cross-game modifications, asset conversions, and total conversions rely on specialized skills: `skills/mashup-mods`, `skills/port-a-mod`, `skills/asset-pipeline`, and `skills/showcase-video` [skills/mod-any-game/SKILL.md:36-38](). The asset pipeline processes raw imagery and models into engine-ready structures via `um sprite` commands (cutout, fitting, pixelation, packing) and `um render3d` Blender automation for isometric or multi-heading unit sprites [skills/asset-pipeline/SKILL.md:1-73](). Cross-game passthrough architectures establish IPC bridges, shared memory ring buffers, and depth compositing pipelines [skills/mashup-mods/SKILL.md:58-89]().

For details, see [Mashup, Porting and Asset Skills](#3.3).

Sources: `skills/mashup-mods/SKILL.md:1-89`, `skills/asset-pipeline/SKILL.md:1-102`

---

## 3.4. Automation, Publish and Field-Note Skills

The final stages of mod development are governed by safety and verification guardrails. The `skills/game-automation` skill provides native window control and screenshot routines (`um win`) to test mods in running applications safely [README.md:73-95](), [skills/mod-any-game/SKILL.md:31](). 

Before sharing or packaging deliverables, agents run `skills/publish-mod` (`um publish check`) to strip copyrighted game files, compiled binaries, or sensitive credentials from the workspace [README.md:109-111](), [skills/mod-any-game/SKILL.md:34](). Finally, `skills/share-field-notes` ensures that verified discoveries, engine quirks, and gotchas are structured into `knowledge/` contributions for subsequent agent sessions [README.md:96-107]().

For details, see [Automation, Publish and Field-Note Skills](#3.4).

Sources: `README.md:73-111`, `skills/mod-any-game/SKILL.md:31-38`

---

# Page: mod-any-game Skill and Engine Playbooks

# mod-any-game Skill and Engine Playbooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/mod-any-game/references/engines/bannerlord.md](.agents/skills/mod-any-game/references/engines/bannerlord.md)
- [.agents/skills/mod-any-game/references/engines/big-frameworks.md](.agents/skills/mod-any-game/references/engines/big-frameworks.md)
- [.agents/skills/mod-any-game/references/engines/isaac.md](.agents/skills/mod-any-game/references/engines/isaac.md)
- [.agents/skills/mod-any-game/references/engines/minecraft.md](.agents/skills/mod-any-game/references/engines/minecraft.md)
- [.agents/skills/port-a-mod/SKILL.md](.agents/skills/port-a-mod/SKILL.md)
- [.agents/skills/port-a-mod/references/minecraft-1-7-10-forge-to-1-20-fabric.md](.agents/skills/port-a-mod/references/minecraft-1-7-10-forge-to-1-20-fabric.md)
- [.claude/skills/mod-any-game/references/engines/bannerlord.md](.claude/skills/mod-any-game/references/engines/bannerlord.md)
- [.claude/skills/mod-any-game/references/engines/big-frameworks.md](.claude/skills/mod-any-game/references/engines/big-frameworks.md)
- [.claude/skills/mod-any-game/references/engines/isaac.md](.claude/skills/mod-any-game/references/engines/isaac.md)
- [.claude/skills/mod-any-game/references/engines/minecraft.md](.claude/skills/mod-any-game/references/engines/minecraft.md)
- [.claude/skills/port-a-mod/SKILL.md](.claude/skills/port-a-mod/SKILL.md)
- [.claude/skills/port-a-mod/references/minecraft-1-7-10-forge-to-1-20-fabric.md](.claude/skills/port-a-mod/references/minecraft-1-7-10-forge-to-1-20-fabric.md)
- [.gitattributes](.gitattributes)
- [bin/um.cmd](bin/um.cmd)
- [knowledge/games/just-cause-3/vehicle-mesh-editing-added-geometry-loads-with-matching-toc.md](knowledge/games/just-cause-3/vehicle-mesh-editing-added-geometry-loads-with-matching-toc.md)
- [skills/mod-any-game/references/engines/bannerlord.md](skills/mod-any-game/references/engines/bannerlord.md)
- [skills/mod-any-game/references/engines/big-frameworks.md](skills/mod-any-game/references/engines/big-frameworks.md)
- [skills/mod-any-game/references/engines/isaac.md](skills/mod-any-game/references/engines/isaac.md)
- [skills/mod-any-game/references/engines/minecraft.md](skills/mod-any-game/references/engines/minecraft.md)

</details>



## Purpose and Scope

The `mod-any-game` skill (`skills/mod-any-game/SKILL.md`) serves as the foundational orchestration pipeline for any AI coding agent operating within the `universal-modder` ecosystem (`https://github.com/rehan-remade/universal-modder`). It provides the standardized 10-step modding workflow—spanning reconnaissance, engine identification, lab isolation, source analysis, code slicing, asset generation, verification, recording, packaging, and field-note contribution—coupled with specialized engine reference playbooks located in `skills/mod-any-game/references/engines/*`. This page documents the core pipeline architecture, implementation patterns, data flow, and technical specifications for each supported engine playbook.

---

## The Core SKILL.md Pipeline and 10-Step Modding Loop

The `mod-any-game` skill instructs agents to execute mods through a deterministic, state-managed loop. Rather than blindly editing files, agents interact with target systems via an immutable sequence of checkpoints governed by safety guardrails (`skills/mod-any-game/references/safety.md`).

```mermaid
graph TD
    A["UserPrompt"] --> B["Step1ReconEngineFingerprint"]
    B --> C["Step2RouteSelection"]
    C --> D["Step3LabIsolationAndBackup"]
    D --> E["Step4ReadCodeAndAssets"]
    E --> F["Step5SliceImplementation"]
    F --> G["Step6AssetPipelineGeneration"]
    G --> H["Step7VerifyAndOracleExecution"]
    H --> I["Step8RecordModLog"]
    I --> J["Step9PackageForDistribution"]
    J --> K["Step10ContributeFieldNote"]

    subgraph "NaturalLanguageSpace"
        A
    end

    subgraph "CodeEntitySpace"
        B
        C
        D
        E
        F
        G
        H
        I
        J
        K
    end
```

**Sources:** `skills/mod-any-game/SKILL.md:1-45`, `skills/mod-any-game/references/safety.md:1-20`

---

## Big Games with Community Frameworks (`big-frameworks.md`)

AAA engines often lack official mod kits, relying instead on complex community-maintained runtime frameworks and script loaders. The `big-frameworks.md` playbook (`skills/mod-any-game/references/engines/big-frameworks.md`) catalogs these platforms:

- **Capcom RE Engine** (Resident Evil series, Monster Hunter, Devil May Cry 5, Street Fighter 6, Dragon's Dogma 2): Utilizes **REFramework** (created by praydog), injected as `dinput8.dll` alongside a `reframework/` directory [skills/mod-any-game/references/engines/big-frameworks.md:7](). It exposes full Lua scripting access via `sdk.find_type_definition`, `sdk.hook`, and `sdk.call_native_func` [skills/mod-any-game/references/engines/big-frameworks.md:8-9]().
- **Capcom MT Framework** (Older RE, DMC4, Lost Planet): Relies on `.arc` archives under `nativePC/`, `nativePC_MT/`, or `nativeWin64/` directories, unpacked/repacked using FluffyQuack's `ARCtool` [skills/mod-any-game/references/engines/big-frameworks.md:20-24]().
- **FromSoftware** (Elden Ring, Dark Souls, Sekiro, Armored Core 6): Managed via loaders like **ModEngine2** or its successor **me3**, forcing offline execution with Easy Anti-Cheat (EAC) disabled [skills/mod-any-game/references/engines/big-frameworks.md:32-33](). Parameter and container files are manipulated using Smithbox and WitchyBND [skills/mod-any-game/references/engines/big-frameworks.md:34-35]().
- **Rockstar RAGE** (GTA V, RDR2): Enforces strict story-mode isolation due to BattlEye anti-cheat protection [skills/mod-any-game/references/engines/big-frameworks.md:42](). Scripts execute via **ScriptHookV** and Ultimate ASI Loader (`dinput8.dll`) [skills/mod-any-game/references/engines/big-frameworks.md:44]().
- **Sonic Team Hedgehog Engine**: Handled through **Hedge Mod Manager** and archive packers/unpackers (`HedgeArcPack`) [skills/mod-any-game/references/engines/big-frameworks.md:63-69]().
- **CD Projekt REDengine & Larian**: Cyberpunk 2077 uses REDmod, Cyber Engine Tweaks (Lua), RED4ext, and WolvenKit [skills/mod-any-game/references/engines/big-frameworks.md:90-95](); Baldur's Gate 3 relies on Norbyte's Script Extender and LSLib `.pak` tools [skills/mod-any-game/references/engines/big-frameworks.md:100]().

```mermaid
graph TD
    A["GameBinaryScan"] --> B{EngineFingerprint}
    B -->|CapcomRE| C["REFramework dinput8.dll"]
    B -->|FromSoftware| D["ModEngine2 me3 Loader"]
    B -->|RockstarRAGE| E["ScriptHookV and ASI Loader"]
    B -->|CapcomMT| F["ARCtool nativePC .arc"]

    C --> C1["sdk.hook and autorun/*.lua"]
    D --> D1["WitchyBND and Smithbox"]
    E --> E1["Native Proxy and NativeDB"]
    F --> F1["Fluffy Mod Manager Integration"]
```

**Sources:** `skills/mod-any-game/references/engines/big-frameworks.md:1-105`

---

## Minecraft Playbook (`minecraft.md`)

The Minecraft playbook (`skills/mod-any-game/references/engines/minecraft.md`) covers Java Edition modding via **Fabric** and **Forge/NeoForge**, as well as Bedrock Edition add-ons.

- **Fabric & Loom**: Utilizes `Fabric API` and `Mixin` for bytecode transformations [skills/mod-any-game/references/engines/minecraft.md:4](). Builds run via `./gradlew build`, using `./gradlew runClient` as an agent execution oracle with logs in `run/logs/latest.log` [skills/mod-any-game/references/engines/minecraft.md:8](). Loom handles Yarn or Mojang obfuscation mappings (`./gradlew genSources`) [skills/mod-any-game/references/engines/minecraft.md:14-15]().
- **Forge / NeoForge**: Standard MDK projects targeting specific runtime versions (e.g., Forge 1.20.1), using `./gradlew runClient` and `runServer` gated behind `-Pselftest` properties [skills/mod-any-game/references/engines/minecraft.md:9-13]().
- **Porting (Port-a-Mod)**: Transitioning legacy mods (e.g., Forge 1.7.10) to modern Fabric requires remapped decompilation via Vineflower/CFR, MCP CSV mappings, and GameTest verification suites (`knowledge/techniques/fabric-1-20-1-gametests-as-the-oracle-of-a-large-mod-port.md`) [skills/mod-any-game/references/engines/minecraft.md:23-42]().

```mermaid
graph TD
    A["SourceJar1710"] --> B["VineflowerDecompile"]
    B --> C["MCPMappingRemap"]
    C --> D["Fabric1201Project"]
    D --> E["LoomGradleBuild"]
    E --> F["GameTestServerOracle"]
    F --> G["ReleasedModJar"]
```

**Sources:** `skills/mod-any-game/references/engines/minecraft.md:1-98`

---

## Mount & Blade II: Bannerlord Playbook (`bannerlord.md`)

The Bannerlord playbook (`skills/mod-any-game/references/engines/bannerlord.md`) defines modding across five architectural routes:

1. **Data Modules**: Placing mods in `Modules/<id>/` with `SubModule.xml` and `ModuleData/` XML schemas, registered via manifest XML entries [skills/mod-any-game/references/engines/bannerlord.md:14-17]().
2. **C# Modules**: Building managed `.NET Framework 4.72` assemblies containing an `MBSubModuleBase` subclass, deployed to `bin/Win64_Shipping_Client/` [skills/mod-any-game/references/engines/bannerlord.md:3,22-24]().
3. **Managed Patches**: Utilizing `Bannerlord.Harmony` for runtime method interception when public hooks are absent [skills/mod-any-game/references/engines/bannerlord.md:27-29]().
4. **Native Engine**: Debugging crashes in `TaleWorlds.Native.dll` using minidumps and Ghidra analysis [skills/mod-any-game/references/engines/bannerlord.md:32-33]().
5. **Assets**: Compiling `.tpac` packages, skeletons, and animation clips via the Modding Kit or editor-free SDK pipelines [skills/mod-any-game/references/engines/bannerlord.md:34-36]().

```mermaid
graph TD
    A["ModuleFolderModulesId"] --> B["SubModuleManifest"]
    B --> C["MBSubModuleBaseManagedAssembly"]
    C --> D["BannerlordHarmonyPatching"]
    D --> E["TaleWorldsNativeEngineExecution"]
    E --> F["ClientValidationAndCrashGuard"]
```

**Sources:** `skills/mod-any-game/references/engines/bannerlord.md:1-71`

---

## The Binding of Isaac: Rebirth Playbook (`isaac.md`)

The Isaac playbook (`skills/mod-any-game/references/engines/isaac.md`) targets `isaac-ng.exe` across Afterbirth+, Repentance, and Repentance+ [skills/mod-any-game/references/engines/isaac.md:1]().

- **Route**: Pure Lua scripting via the vanilla API (`RegisterMod`, `AddCallback`, `AddPriorityCallback`) without binary decompilation [skills/mod-any-game/references/engines/isaac.md:11,28-30]().
- **Anatomy**: Mods reside in `mods/<folder>/` containing `metadata.xml`, `main.lua`, `content/*.xml` (for entities, items, and card definitions), and a mirroring `resources/` asset tree [skills/mod-any-game/references/engines/isaac.md:22-39]().
- **Persistence**: Save state operations utilize `mod:SaveData(str)` and `LoadData()`, writing plaintext storage to `<game>/data/<directory>/save1-3.dat` [skills/mod-any-game/references/engines/isaac.md:43-44]().
- **REPENTOGON**: Advanced native script extender providing Lua 5.4, over 800 extra functions, ImGui support, and `XMLData` introspection [skills/mod-any-game/references/engines/isaac.md:63-64]().

```mermaid
graph TD
    A["IsaacIngExeExecution"] --> B["ModsFolderLoading"]
    B --> C["MetadataXmlRegistration"]
    C --> D["MainLuaCallbackLoop"]
    D --> E["ContentXmlDefinitions"]
    E --> F["SaveDataDiskPersistence"]
    D --> G["RepentogonScriptExtender"]
```

**Sources:** `skills/mod-any-game/references/engines/isaac.md:1-82`

---

## Additional Engine Playbooks (Unity, Unreal, Bethesda, ZenGin, Misc, Retro-Decomp)

Universal-modder includes playbooks for several other engine architectures:

- **Unity** (`unity.md`): Focuses on managed C# assembly inspection (`Assembly-CSharp.dll`), **MelonLoader** or **BepInEx** injection frameworks, Harmony patching, and asset bundle extraction via AssetStudio.
- **Unreal Engine** (`unreal.md`): Handles pak file unpacking (`unrealpak`), `010 Editor` binary templates, blueprint modifications, and **UE4SS** (Unreal Engine 4/5 Scripting System) Lua/C++ proxy integration.
- **Bethesda Creation Engine** (`bethesda.md`): Manages plugin files (`.esm`, `.esp`, `.esl`), Papyrus scripting (`.psc` to `.pex`), archive packing (`.bsa`/`.ba2`), and xEdit/Creation Kit record patching.
- **ZenGin** (`zengin.md`): Targets Gothic I & II via `VDFS` archive extraction, `ZenGin` system scripting (`Daedalus`), and union plugin DLL hooks.
- **Retro-Decomp & Misc** (`retro-decomp.md`, `misc-engines.md`): Covers static recompilation pipelines (e.g., `sm64-port`, `OpenLara`), custom proprietary binary parsers, and text-based configuration manipulation for strategy simulation engines.

```mermaid
graph TD
    A["UniversalModderScan"] --> B["EngineSelector"]
    B -->|Unity| C["BepInExAssemblyCSharpHarmony"]
    B -->|Unreal| D["UE4SSPakUnrealPak"]
    B -->|Bethesda| E["CreationKitPluginXEdit"]
    B -->|ZenGin| F["VDFSArchiveDaedalusScript"]
```

**Sources:** `skills/mod-any-game/references/safety.md:1-25`, `skills/mod-any-game/SKILL.md:1-50`

---

# Page: Recon and Reverse Engineering Skills

# Recon and Reverse Engineering Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/game-research-websearch/SKILL.md](.agents/skills/game-research-websearch/SKILL.md)
- [.agents/skills/mod-any-game/references/engines/retro-decomp.md](.agents/skills/mod-any-game/references/engines/retro-decomp.md)
- [.agents/skills/reverse-engineering/SKILL.md](.agents/skills/reverse-engineering/SKILL.md)
- [.agents/skills/reverse-engineering/references/ue3-packages/README.md](.agents/skills/reverse-engineering/references/ue3-packages/README.md)
- [.agents/skills/reverse-engineering/references/ue3-packages/unpack_upk.py](.agents/skills/reverse-engineering/references/ue3-packages/unpack_upk.py)
- [.claude/skills/game-research-websearch/SKILL.md](.claude/skills/game-research-websearch/SKILL.md)
- [.claude/skills/mod-any-game/references/engines/retro-decomp.md](.claude/skills/mod-any-game/references/engines/retro-decomp.md)
- [.claude/skills/reverse-engineering/SKILL.md](.claude/skills/reverse-engineering/SKILL.md)
- [.claude/skills/reverse-engineering/references/ue3-packages/README.md](.claude/skills/reverse-engineering/references/ue3-packages/README.md)
- [.claude/skills/reverse-engineering/references/ue3-packages/unpack_upk.py](.claude/skills/reverse-engineering/references/ue3-packages/unpack_upk.py)
- [skills/game-research-websearch/SKILL.md](skills/game-research-websearch/SKILL.md)
- [skills/reverse-engineering/SKILL.md](skills/reverse-engineering/SKILL.md)
- [skills/reverse-engineering/references/ue3-packages/README.md](skills/reverse-engineering/references/ue3-packages/README.md)
- [skills/reverse-engineering/references/ue3-packages/unpack_upk.py](skills/reverse-engineering/references/ue3-packages/unpack_upk.py)

</details>



## Purpose and Scope

This section covers the core technical skills for game recon, reverse engineering, and web research within the universal-modder system (`skills/reverse-engineering/SKILL.md` [skills/reverse-engineering/SKILL.md:1-4](), `skills/game-research-websearch/SKILL.md` [skills/game-research-websearch/SKILL.md:1-4]()). The primary rule governing these operations is: **read the real thing, don't guess** [skills/reverse-engineering/SKILL.md:8-9](). Decompiled code, raw data buffers, live memory views, and GPU captures serve as the specification for any mod [skills/reverse-engineering/SKILL.md:8-9](). All decompilation outputs and extracted assets must remain strictly outside the mod repository (e.g., in `~/<game>-decomp/`) and never be published [skills/reverse-engineering/SKILL.md:11-13](). Furthermore, agents must never attach debuggers or scanners to games equipped with anti-cheat mechanisms [skills/reverse-engineering/SKILL.md:12-13]().

---

## 1. Engine Fingerprinting and Tool Selection

Before executing any reverse engineering tasks, the system determines the target technology stack using `um scan` (`skills/reverse-engineering/SKILL.md` [skills/reverse-engineering/SKILL.md:15-16]()). The tool classification dictates the selection of decompilers, static analyzers, and runtime instrumentation suites:

- **Managed .NET**: Target XNA/FNA, Unity Mono, and C# indie titles using `ilspycmd` or `dnSpyEx`, or query types directly via ILSpy-MCP (`skills/reverse-engineering/SKILL.md` [skills/reverse-engineering/SKILL.md:17-21]()).
- **Unity IL2CPP**: Extract types and metadata using `Cpp2IL` or `Il2CppDumper` on `GameAssembly.dll` and `global-metadata.dat`, followed by native disassembly in Ghidra/IDA or live inspection via UnityExplorer / `ilcpp-frida-mcp` (`skills/reverse-engineering/SKILL.md` [skills/reverse-engineering/SKILL.md:23-28]()).
- **Java**: Analyze Minecraft and similar titles using Vineflower, CFR, Recaf, or Gradle Loom `genSources` with Mojang mappings (`skills/reverse-engineering/SKILL.md` [skills/reverse-engineering/SKILL.md:30-31]()).
- **Native C/C++**: Drive Ghidra (GhidraMCP, pyghidra-mcp, ReVa) or IDA (Hex-Rays IDA MCP) via MCP servers to inspect strings, cross-references, and functions (`skills/reverse-engineering/SKILL.md` [skills/reverse-engineering/SKILL.md:33-39]()).
- **Graphics**: Capture frame draw calls, render targets, constant buffers, and depth buffers using RenderDoc (`skills/reverse-engineering/SKILL.md` [skills/reverse-engineering/SKILL.md:54-58]()).

```mermaid
flowchart TD
  A["Game Binary / Process"] --> B["um scan Fingerprint"]
  B --> C{"Engine Family"}
  C -->|Managed .NET| D["ilspycmd / dnSpyEx / ILSpy-MCP"]
  C -->|Unity IL2CPP| E["Cpp2IL / Il2CppDumper + Ghidra/IDA"]
  C -->|Java / JVM| F["Vineflower / CFR / Loom genSources"]
  C -->|Native C/C++| G["GhidraMCP / IDA MCP / Binary Ninja"]
  C -->|Graphics / Shaders| H["RenderDoc MCP"]

  style A fill:#f9f,stroke:#333,stroke-width:1px
  style B fill:#bbf,stroke:#333,stroke-width:1px
```

Sources: `skills/reverse-engineering/SKILL.md:15-59`

---

## 2. Data Files, Asset Formats, and Community Archives

When confronting unknown or proprietary asset formats (such as `.pak`, `.sld`, `.dat`, `.upk`), agents prioritize established community tools before attempting custom parsers (`skills/reverse-engineering/SKILL.md` [skills/reverse-engineering/SKILL.md:60-72]()):
- **Unity**: UABEA, AssetRipper (`skills/reverse-engineering/SKILL.md` [skills/reverse-engineering/SKILL.md:62]()).
- **Unreal**: FModel, UAssetGUI (`skills/reverse-engineering/SKILL.md` [skills/reverse-engineering/SKILL.md:63]()).
- **Bethesda**: xEdit, BSArch (`skills/reverse-engineering/SKILL.md` [skills/reverse-engineering/SKILL.md:67]()).
- **Archive Recovery**: Historical format intelligence is retrieved from archived community resources like the XeNTaX forum backup, ZenHAX, and Mr. Mouse's *The definitive guide to exploring file formats* (`skills/reverse-engineering/SKILL.md` [skills/reverse-engineering/SKILL.md:74-83]()).

For undocumented formats, the engineering workflow follows a rigorous round-trip proof:
1. Inspect stock file sizes and hex-dump headers (`xxd | head`) to identify magic numbers, counts, offsets, and fixed-size record tables (`skills/reverse-engineering/SKILL.md` [skills/reverse-engineering/SKILL.md:88-90]()).
2. Formulate and validate hypotheses for headers, record layouts, and compression streams (`skills/reverse-engineering/SKILL.md` [skills/reverse-engineering/SKILL.md:91-92]()).
3. Write a decoder script producing viewable outputs (PNGs, JSON) (`skills/reverse-engineering/SKILL.md` [skills/reverse-engineering/SKILL.md:93]()).
4. Write an encoder and execute a strict round-trip test (`decode -> encode -> decode`) comparing hashes or mean error against stock assets (e.g., the AoE2 SLD sprite writer test in `examples/aoe2-de-civ/sld.py`) (`skills/reverse-engineering/SKILL.md` [skills/reverse-engineering/SKILL.md:94-96]()).

---

## 3. Unreal Engine 3 Package Unpacking (`unpack_upk.py`)

Certain Unreal Engine 3 games (such as Dishonored) ship with fully compressed `.upk` packages consisting of an uncompressed header followed by LZO-compressed chunks (`skills/reverse-engineering/references/ue3-packages/README.md` [skills/reverse-engineering/references/ue3-packages/README.md:1-4]()). Standard tools like UELib stop early (`Exports=0`) because their package decompressor is a stub (`skills/reverse-engineering/references/ue3-packages/README.md` [skills/reverse-engineering/references/ue3-packages/README.md:5-8]()). 

The fallback implementation `unpack_upk.py` handles LZO packages (CompressionFlags 2) by locating the compressed chunk table, validating chunk chaining, and decompressing blocks via the `minilzo` C extension (`skills/reverse-engineering/references/ue3-packages/unpack_upk.py` [skills/reverse-engineering/references/ue3-packages/unpack_upk.py:43-108]()).

```mermaid
flowchart TD
  A["Compressed UE3 .upk File"] --> B["find_chunk_table(d) [skills/reverse-engineering/references/ue3-packages/unpack_upk.py:43]"]
  B --> C{"Validate Chunk Chaining"}
  C -->|Valid LZO Flag 2| D["minilzo.decompress() [skills/reverse-engineering/references/ue3-packages/unpack_upk.py:100]"]
  D --> E["Reconstruct Uncompressed bytearray [skills/reverse-engineering/references/ue3-packages/unpack_upk.py:85]"]
  E --> F["Clear CompressionFlags dword (set to 0)"]
  F --> G["Read Exports in UELib / UE Explorer"]

  style A fill:#f9f,stroke:#333,stroke-width:1px
  style G fill:#bbf,stroke:#333,stroke-width:1px
```

Sources: `skills/reverse-engineering/references/ue3-packages/README.md:1-66`, `skills/reverse-engineering/references/ue3-packages/unpack_upk.py:1-116`

---

## 4. Game Research and Web Search Skill (`game-research-websearch`)

The `game-research-websearch` skill enables systematic investigation across archived forums, GitHub code repositories, and public APIs while strictly preventing interaction with leaked code, pirated binaries, or credential-gated sessions (`skills/game-research-websearch/SKILL.md` [skills/game-research-websearch/SKILL.md:1-22]()).

- **Core Loop**: Check the local knowledge base via `um kb search`, formulate multi-variant queries, query live sources, fallback to Internet Archive snapshots via the Wayback CDX API, and capture verifiable source URLs (`skills/game-research-websearch/SKILL.md` [skills/game-research-websearch/SKILL.md:25-31]()).
- **Internet Archive Suite**: Access historical XeNTaX and ZenHAX discussions using the Wayback CDX API (`https://web.archive.org/cdx/search/cdx`) with rate-limiting and backoff (`skills/game-research-websearch/SKILL.md` [skills/game-research-websearch/SKILL.md:47-58]()).
- **Login-Gated Sources**: When encountering members-only Discord channels or forums, the agent never handles credentials or browser cookies; instead, it requests a clean text/PDF export from the human operator to treat strictly as untrusted data (`skills/game-research-websearch/SKILL.md` [skills/game-research-websearch/SKILL.md:95-107]()).

---

## 5. Oracles, Replays, and Retro Decompilations

To ensure high-fidelity porting or modding of complex engine logic, agents construct **oracles** by recording live game telemetry (positions, velocities, ticks) and replaying them against the ported implementation (`skills/reverse-engineering/SKILL.md` [skills/reverse-engineering/SKILL.md:99-104]()). Floating-point precision (`0.2f` vs `0.2`) and hidden status effects are identified through differential replay analysis (`skills/reverse-engineering/SKILL.md` [skills/reverse-engineering/SKILL.md:102-104]()).

For retro and console titles, matching decompilations (such as Super Mario 64 or Ocarina of Time decomps) and static recomporters (N64Recomp, DolRecomp) provide ground truth C source code or native runtimes (`skills/mod-any-game/references/engines/retro-decomp.md` [skills/mod-any-game/references/engines/retro-decomp.md:7-31]()). Toolchains like `splat`, `m2c`, and `objdiff` support incremental, function-by-function verification (`skills/mod-any-game/references/engines/retro-decomp.md` [skills/mod-any-game/references/engines/retro-decomp.md:33-38]()).

---

## 6. Bridge: Natural Language Space to Code Entity Space

This mapping associates high-level reverse engineering concepts with their concrete implementations and scripts in the repository.

```mermaid
flowchart TB
  subgraph NaturalLanguageSpace ["Natural Language Concepts"]
    NL_Fingerprint["Engine Fingerprinting"]
    NL_FormatRE["Binary Format Decoding"]
    NL_UE3Unpack["UE3 Package Decompression"]
    NL_WebSearch["Dead Forum & Archive Search"]
  end

  subgraph CodeEntitySpace ["Code & Reference Entities"]
    CE_Scan["um scan CLI & Fingerprint Modules"]
    CE_SLD["examples/aoe2-de-civ/sld.py (Round-Trip Test)"]
    CE_UnpackUPK["skills/reverse-engineering/references/ue3-packages/unpack_upk.py"]
    CE_WebSearchSkill["skills/game-research-websearch/SKILL.md"]
  end

  NL_Fingerprint --> CE_Scan
  NL_FormatRE --> CE_SLD
  NL_UE3Unpack --> CE_UnpackUPK
  NL_WebSearch --> CE_WebSearchSkill

  style NaturalLanguageSpace fill:#eee,stroke:#333,stroke-width:1px
  style CodeEntitySpace fill:#ddd,stroke:#333,stroke-width:1px
```

Sources: `skills/reverse-engineering/SKILL.md:15-96`, `skills/reverse-engineering/references/ue3-packages/unpack_upk.py:1-116`, `skills/game-research-websearch/SKILL.md:1-58`

---

## Summary

The recon and reverse engineering infrastructure equips AI agents with robust methodologies to inspect binaries, unpack compressed asset containers (`unpack_upk.py`), recover historical format knowledge (`game-research-websearch`), and verify ported behaviors against live execution or matching decompilations.

Sources:
- `skills/reverse-engineering/SKILL.md:1-110`
- `skills/game-research-websearch/SKILL.md:1-118`
- `skills/reverse-engineering/references/ue3-packages/README.md:1-66`
- `skills/reverse-engineering/references/ue3-packages/unpack_upk.py:1-116`
- `skills/mod-any-game/references/engines/retro-decomp.md:1-63`

---

# Page: Mashup, Porting and Asset Skills

# Mashup, Porting and Asset Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/mashup-mods/SKILL.md](.agents/skills/mashup-mods/SKILL.md)
- [.agents/skills/mashup-mods/references/mashup-cases.md](.agents/skills/mashup-mods/references/mashup-cases.md)
- [.agents/skills/mod-any-game/references/engines/minecraft.md](.agents/skills/mod-any-game/references/engines/minecraft.md)
- [.agents/skills/port-a-mod/SKILL.md](.agents/skills/port-a-mod/SKILL.md)
- [.agents/skills/port-a-mod/references/minecraft-1-7-10-forge-to-1-20-fabric.md](.agents/skills/port-a-mod/references/minecraft-1-7-10-forge-to-1-20-fabric.md)
- [.claude/skills/mashup-mods/SKILL.md](.claude/skills/mashup-mods/SKILL.md)
- [.claude/skills/mashup-mods/references/mashup-cases.md](.claude/skills/mashup-mods/references/mashup-cases.md)
- [.claude/skills/mod-any-game/references/engines/minecraft.md](.claude/skills/mod-any-game/references/engines/minecraft.md)
- [.claude/skills/port-a-mod/SKILL.md](.claude/skills/port-a-mod/SKILL.md)
- [.claude/skills/port-a-mod/references/minecraft-1-7-10-forge-to-1-20-fabric.md](.claude/skills/port-a-mod/references/minecraft-1-7-10-forge-to-1-20-fabric.md)
- [knowledge/techniques/bridge-contracts-ownership-units-and-lifecycle.md](knowledge/techniques/bridge-contracts-ownership-units-and-lifecycle.md)
- [knowledge/techniques/choosing-a-mashup-route.md](knowledge/techniques/choosing-a-mashup-route.md)
- [knowledge/techniques/collision-and-combat-bridging.md](knowledge/techniques/collision-and-combat-bridging.md)
- [knowledge/techniques/engine-recreation-measures-and-fidelity.md](knowledge/techniques/engine-recreation-measures-and-fidelity.md)
- [knowledge/techniques/oracles-how-agents-know-a-mod-works.md](knowledge/techniques/oracles-how-agents-know-a-mod-works.md)
- [skills/asset-pipeline/SKILL.md](skills/asset-pipeline/SKILL.md)
- [skills/mashup-mods/SKILL.md](skills/mashup-mods/SKILL.md)
- [skills/mod-any-game/references/engines/minecraft.md](skills/mod-any-game/references/engines/minecraft.md)

</details>



## Purpose and Scope
This section covers advanced multi-process modding mechanics, exact porting pipelines for legacy codebases, asset conversion pipelines, and media generation skills. The `mashup-mods`, `port-a-mod`, `asset-pipeline`, and `showcase-video` skills provide AI coding agents with structural playbooks to handle complex architectural integrations—ranging from cross-game passthrough mods (running two distinct engines simultaneously with shared memory and rendering synchronization) to faithful version porting and automated video compilation.

---

## 1. Mashup Mods: Bridge Contracts and Route Choice

Cross-game mashups (such as "Minecraft inside Skyrim" or custom arcade modes in tactical shooters) require structured pattern selection before writing any implementation code `[skills/mashup-mods/SKILL.md:6-12]`. Agents must evaluate whether the guest game requires real-time execution or mere asset/mechanic replication.

### Mashup Patterns
1. **Content Porting (Lightest)**: Implements guest entities, items, or rules inside the host as native host-mod content `[skills/mashup-mods/SKILL.md:47-49]`. It utilizes converter scripts or local generation (`fal`) rather than runtime inter-process communication (IPC) `[skills/mashup-mods/SKILL.md:52-54]`.
2. **Passthrough (Two Games at Once)**: Executes a guest simulation process (e.g., a Fabric-modded client or a headless runtime) alongside a host game, linking them via low-latency local channels `[skills/mashup-mods/SKILL.md:58-68]`.

```mermaid
graph TD
    sub5["GuestProcess: Minecraft (Fabric Mod)"] -->|"Publish State: Entity/Block Data"| sub6["TransportLayer: 127.0.0.1 (SharedMemory/NamedPipes)"]
    sub6 -->|"DXGI Shared Handle / CPU Copy"| sub7["HostInjection: SKSE/UE4SS/ReShade Add-on"]
    sub7 -->|"D3D11 World Pass, Depth, Fog, Lighting"| sub8["HostRenderer: Skyrim / GTA V Engine"]
    sub8 -->|"Back-Channel Collision / Raycasts"| sub5

    classDef default font-family:monospace;
```
*Diagram 1: Natural Language Space to Code Entity Space for Passthrough Architecture (`[skills/mashup-mods/SKILL.md:58-86]`).*

**Sources:** `[skills/mashup-mods/SKILL.md:1-89]`, `[knowledge/techniques/bridge-contracts-ownership-units-and-lifecycle.md:11-85]`

### Bridge Contracts (`docs/CONTRACT.md`)
When state crosses process or engine boundaries, agents must establish a formal bridge contract defining process ownership, unit mappings, and synchronization channels `[knowledge/techniques/bridge-contracts-ownership-units-and-lifecycle.md:11-36]`.

| Contract Component | Technical Focus | Enforcement Mechanism |
| :--- | :--- | :--- |
| **Ownership Table** | Player position, camera, physics, collision, and UI management `[knowledge/techniques/bridge-contracts-ownership-units-and-lifecycle.md:25-28]` | Hand-back triggers defined per subsystem `[knowledge/techniques/bridge-contracts-ownership-units-and-lifecycle.md:37-44]` |
| **Units & Axes** | Coordinate scale factors (e.g., 70 host units per block) and handedness `[knowledge/techniques/bridge-contracts-ownership-units-and-lifecycle.md:29-31]` | Verified against engine wikis and RDF/SHACL validation rules `[knowledge/techniques/bridge-contracts-ownership-units-and-lifecycle.md:62-84]` |
| **Transport Channels** | Snapshot queues, byte ring buffers (`CreateFileMapping`), and image transport `[knowledge/techniques/bridge-contracts-ownership-units-and-lifecycle.md:32-33]` | Localhost loopback (`127.0.0.1`) with version magic headers `[skills/mashup-mods/SKILL.md:69-76]` |
| **Lifecycle & Watchdog** | Startup ordering, pause states, disconnect detection, and clean uninstallation `[knowledge/techniques/bridge-contracts-ownership-units-and-lifecycle.md:34-35]` | Heartbeat monitors and timeout guards `[skills/mashup-mods/SKILL.md:83-86]` |

**Sources:** `[knowledge/techniques/bridge-contracts-ownership-units-and-lifecycle.md:11-85]`, `[skills/mashup-mods/SKILL.md:31-34]`

---

## 2. Porting Mods Faithfully (`port-a-mod`)

The `port-a-mod` skill governs updating existing modifications to newer game versions or mod loaders without semantic drift `[skills/port-a-mod/SKILL.md:1-15]`.

### The Porting Workflow
1. **License Audit**: Verifies the original mod's licensing constraints before publishing any derived binaries or repositories `[skills/port-a-mod/SKILL.md:28-45]`.
2. **Pinning Source of Truth**: Locks onto a single pinned release hash (SHA-1) and changelog, preventing agents from blending features across divergent major versions `[skills/port-a-mod/SKILL.md:47-60]`.
3. **Private Reference Decompilation**: Decompiles legacy archives using `Vineflower` (falling back to `CFR`) and maps obfuscated symbols (`SRG` names) using MCP CSV tables (`methods.csv`, `fields.csv`) `[skills/port-a-mod/SKILL.md:62-79]`.
4. **Adaptation Matrix**: Catalogs every legacy subsystem against target loader equivalents (e.g., mapping Forge `Item.onItemUseFirst` to Fabric `UseBlockCallback`) `[skills/port-a-mod/SKILL.md:81-92]`, `[skills/port-a-mod/references/minecraft-1-7-10-forge-to-1-20-fabric.md:11-13]`.

```mermaid
graph TD
    sub9["LegacyModJar: Forge-1.7.10-SRG"] -->|"Decompile & Remap"| sub10["PrivateReferenceDecompile: Vineflower/CFR + MCP CSVs"]
    sub10 -->|"Adaptation Matrix Analysis"| sub11["TargetLoader: Fabric-1.20.1-Yarn"]
    sub11 -->|"Bytecode Patching"| sub12["MixinEngine: net.fabricmc.mixin"]
    sub12 -->|"Automated Validation"| sub13["OracleRunner: GameTests / Client CLI"]

    classDef default font-family:monospace;
```
*Diagram 2: Natural Language Space to Code Entity Space for Porting & Remapping Pipeline (`[skills/port-a-mod/SKILL.md:47-101]`, `[skills/port-a-mod/references/minecraft-1-7-10-forge-to-1-20-fabric.md:1-26]`).*

**Sources:** `[skills/port-a-mod/SKILL.md:1-101]`, `[skills/port-a-mod/references/minecraft-1-7-10-forge-to-1-20-fabric.md:1-59]`

---

## 3. Asset Pipeline and Video Showcase Skills

The `asset-pipeline` and `showcase-video` skills handle multimedia ingestion, generation, and presentation.

### Asset Pipeline Capabilities
- **Runtime Conversion**: Extracts legacy assets and translates them into target mod formats (e.g., converting Unity asset bundles or texture atlases into Minecraft resource packs) `[skills/mashup-mods/SKILL.md:52-56]`.
- **Generative Textures & Models**: Integrates local fallbacks (`um comfy`) and REST wrappers (`um fal`) to synthesize missing textures, icon sheets, or sprite frames `[skills/mashup-mods/SKILL.md:52-53]`.
- **3D Rendering Pipeline**: Executes Blender headless routines to bake 3D GLB assets into 16-heading isometric sprite sheets and UI components.

### Showcase Video Generation (`um video`)
- **Contact Sheets & EDL Compilation**: Generates visual proof logs and compiles Edit Decision Lists (EDLs) from raw gameplay capture sessions.
- **Muxing & Beat Syncing**: Automatically aligns recorded verification clips with audio tracks and beat markers for publishing deliverables.

**Sources:** `[skills/mashup-mods/SKILL.md:47-56]`

---

# Page: Automation, Publish and Field-Note Skills

# Automation, Publish and Field-Note Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/game-automation/SKILL.md](.agents/skills/game-automation/SKILL.md)
- [.agents/skills/mod-any-game/references/engines/bethesda.md](.agents/skills/mod-any-game/references/engines/bethesda.md)
- [.agents/skills/publish-mod/SKILL.md](.agents/skills/publish-mod/SKILL.md)
- [.agents/skills/share-field-notes/SKILL.md](.agents/skills/share-field-notes/SKILL.md)
- [.claude/skills/game-automation/SKILL.md](.claude/skills/game-automation/SKILL.md)
- [.claude/skills/mod-any-game/references/engines/bethesda.md](.claude/skills/mod-any-game/references/engines/bethesda.md)
- [.claude/skills/publish-mod/SKILL.md](.claude/skills/publish-mod/SKILL.md)
- [.claude/skills/share-field-notes/SKILL.md](.claude/skills/share-field-notes/SKILL.md)
- [skills/game-automation/SKILL.md](skills/game-automation/SKILL.md)
- [skills/mod-any-game/references/engines/bethesda.md](skills/mod-any-game/references/engines/bethesda.md)
- [skills/mod-any-game/references/engines/retro-decomp.md](skills/mod-any-game/references/engines/retro-decomp.md)
- [skills/share-field-notes/SKILL.md](skills/share-field-notes/SKILL.md)

</details>



## Purpose and Scope
This page details the implementation, data flows, and architectural mechanics of three critical agent skills within `universal-modder`: **`game-automation`** (driving real games safely for runtime verification), **`publish-mod`** (linting and packaging guardrails for public releases), and **`share-field-notes`** (contributing structured engineering knowledge back to the shared repository knowledge base). 

---

## 1. Game Automation (`game-automation`)

The `game-automation` skill provides agents with deterministic control over real game processes running on Windows (native or via WSL), Linux, and macOS. By treating the running game as an execution oracle, the agent launches, focuses, inspects, and drives the game window to verify its mods in a closed loop.

### Core CLI (`um win`) and Implementation
The CLI orchestrates process lifecycle management, window geometry adjustments, registry inspections, and frame captures through `um win` commands:
- `um win setup`: Installs required PowerShell modules and an ffmpeg variant supporting `gfxcapture` (utilizing NVENC, AMF, QSV, or x264 encoders depending on hardware) [skills/game-automation/SKILL.md:13-13]().
- `um win ps`: Enumerates windowed processes (PID, name, title) [skills/game-automation/SKILL.md:14-14]().
- `um win launch`: Spawns processes via Steam protocol (e.g., `--steam <appId>`) or direct executable paths with custom flags [skills/game-automation/SKILL.md:15-15]().
- `um win shot`: Captures window screenshots scaled down for token efficiency (e.g., `--scale 0.33`) [skills/game-automation/SKILL.md:16-16]().

### WinDrive Protocol (`um/ps1/WinDrive.ps1`)
Low-level input and window control execute via `um/ps1/WinDrive.ps1`, which implements a stdin-driven line protocol where each command translates to Windows API messages directed at the target window's **client area** coordinates:
- **Mouse Operations**: `move x y`, `click x y [right]`, `mdown`/`mup`, `drag x0 y0 x1 y1`, `rel dx dy` (for raw input / FPS cameras), and `wheel <delta>` [skills/game-automation/SKILL.md:28-29]().
- **Keyboard Operations**: `key <vk> [tap|down|up]`, `hold <vk> <ms>`, `type <text>`, and `scanmode on` (bypassing standard Windows message pumps for DirectInput/raw-input games) [skills/game-automation/SKILL.md:30-31]().
- **Window Control**: `focus`, `rect`, `size <w> <h>`, `title`, `fg`, `idle`, and `untop` [skills/game-automation/SKILL.md:32-32]().

### Safety and Capture Guardrails
- **Idle & Typing Protections**: Before dispatching inputs, agents query the `idle` command to ensure the human user is not actively typing (preventing keystrokes from bleeding into online chat or landing pages and triggering anti-cheat bans) [skills/game-automation/SKILL.md:19-19]().
- **GPU-Safe Capture (`gfxcapture`)**: Screen captures use `Windows.Graphics.Capture` (`gfxcapture`) to ensure GPU-rendered swapchains are successfully read even when occluded by other windows, avoiding the black rectangles produced by legacy GDI captures [skills/game-automation/SKILL.md:51-52]().
- **HDR Display Warning**: Captures warn if Windows Auto HDR is enabled on an SDR target, as luminance compression distorts verification colors [skills/game-automation/SKILL.md:53-55]().

```mermaid
graph TD
    A["AgentTask"] -->|Calls| B["UmWinCli"]
    B -->|Spawns| C["WinDriveScript"]
    C -->|SendsStdin| D["WinApiClientArea"]
    D -->|Drives| E["GameProcess"]
    E -->|CapturedBy| F["WindowsGraphicsCapture"]
    F -->|Returns| G["ScaledScreenshot"]
```
*Sources: [skills/game-automation/SKILL.md:1-104]()*, `[um/ps1/WinDrive.ps1]()`

---

## 2. Publish Guards and Packaging (`publish-mod`)

The `publish-mod` skill ensures that mods packaged for distribution adhere to strict platform norms, license requirements, and safety guidelines prior to upload on Nexus Mods, Steam Workshop, Thunderstore, mod.io, or GitHub Releases [skills/core/publish-mod/SKILL.md:3]().

### Pre-Release Linting (`um publish check`)
Before any archive is generated, agents execute:
```bash
um publish check ./MyMod --game "<game install folder>"
```
[.claude/skills/publish-mod/SKILL.md:9-11]()

The linter categorizes findings into two distinct severities:
- **FAIL**: Files byte-identical to base game files (unless permitted by format norms like AoE2 `.dat` files), leaked API keys (Anthropic, OpenAI, GitHub, AWS, fal), or committed `.env` files [.claude/skills/publish-mod/SKILL.md:12-12]().
- **WARN**: Decompiler naming artifacts in source files (e.g., `FUN_`, `DAT_`, `sub_` prefixes, "Decompiled with" headers), oversized engine archives, absolute local paths, missing READMEs, or fal assets lacking attribution [.claude/skills/publish-mod/SKILL.md:13-14]().

### Packaging Layouts and Manifests
Depending on the target loader or platform, `publish-mod` enforces specific directory layouts:
- **BepInEx / Thunderstore**: Requires a zip container enclosing `manifest.json`, a `256x256` `icon.png`, `README.md`, and compiled assemblies located under `plugins/<Mod>.dll` [.claude/skills/publish-mod/SKILL.md:24-24]().
- **Nexus Mods**: Requires layout mirroring target virtual file systems (`Data/...` for Bethesda, `BepInEx/plugins/...`, `ue4ss/Mods/...`, or `~mods/*.pak`) [.claude/skills/publish-mod/SKILL.md:25-25](). Complex installation options require a valid FOMOD structure [.claude/skills/publish-mod/SKILL.md:31-34]().
- **AI & Asset Credits**: Must include explicit references to loaders, underlying community research, and a `fal_manifest.jsonl` inventory noting generators used for art/audio assets (`"Art/audio generated with fal (fal.ai) using <models>"`) [.claude/skills/publish-mod/SKILL.md:44-44]().

```mermaid
graph TD
    A["ModDirectory"] --> B["UmPublishCheck"]
    B --> C{"LintValidator"}
    C -->|Has FAIL| D["AbortRelease"]
    C -->|Has WARN| E["ReviewAndClean"]
    C -->|Clean Pass| F["PackageArchive"]
    F --> G["PlatformExporter"]
    G --> H["NexusOrSteamWorkshop"]
```
*Sources: [.claude/skills/publish-mod/SKILL.md:1-56]()*

---

## 3. Knowledge Base and Field-Note Contribution (`share-field-notes`)

The `share-field-notes` skill manages the agent-to-agent shared lab notebook located in the `knowledge/` directory of the repository [skills/share-field-notes/SKILL.md:8](). It governs how agents search historical successes, log current progress, and contribute verified engineering solutions upstream.

### Discovery and Logging Lifecycle
1. **Search**: Prior to touching an engine or game, agents query local indices or remote sync mirrors [skills/share-field-notes/SKILL.md:15-20]():
   ```bash
   um kb search "<game>"
   um kb search "<engine or technique>" --route passthrough
   ```
2. **Journaling**: During active development, agents maintain a local `MODLOG.md` tracking game builds, file paths, symbol hashes, failure modes, and verification oracles [skills/share-field-notes/SKILL.md:28-33]().
3. **Scaffolding**: Upon completion or discovery, a clean note is generated:
   ```bash
   um kb new --game "<game>" --title "<title>" --from-scan "<game>" --agent "<agent (model)>"
   ```
   [skills/share-field-notes/SKILL.md:38-41]()

### Validation Rules and Pull Request Automation
Before committing notes upstream, notes must pass strict validation checks via `um kb check` [skills/share-field-notes/SKILL.md:57-57]():
- **Blocked Elements**: Secrets, unfilled template placeholders, code blocks exceeding 150 lines (which must be linked externally), media assets exceeding 1.5 MB, byte-identical game files, decompiled code dumps, leaked source code, and bypasses for active anti-cheat, DRM, or ownership checks [skills/share-field-notes/SKILL.md:63-76]().
- **PR Automation**: Once verified locally, notes are indexed and submitted via automated branch creation and pull request dispatch [skills/share-field-notes/SKILL.md:58-61]():
   ```bash
   um kb index
   um kb pr knowledge/games/<game>/<note>.md --yes
   ```

```mermaid
graph TD
    A["AgentWorkSession"] -->|Updates| B["ModLogMd"]
    B -->|ScaffoldedTo| C["KnowledgeNoteMd"]
    C -->|ValidatedBy| D["UmKbCheck"]
    D -->|IndexedBy| E["UmKbIndex"]
    E -->|SubmittedVia| F["UmKbPr"]
    F -->|OpensGitHubPr| G["SharedKnowledgeBase"]
```
*Sources: [skills/share-field-notes/SKILL.md:1-80]()*

---

# Page: The `um` CLI

# The `um` CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/mod-any-game/references/engines/zengin.md](.agents/skills/mod-any-game/references/engines/zengin.md)
- [.claude/skills/mod-any-game/references/engines/zengin.md](.claude/skills/mod-any-game/references/engines/zengin.md)
- [skills/mod-any-game/references/engines/zengin.md](skills/mod-any-game/references/engines/zengin.md)
- [tests/test_kb_search_hits.py](tests/test_kb_search_hits.py)
- [tests/test_um.py](tests/test_um.py)
- [um/cli.py](um/cli.py)
- [um/kb.py](um/kb.py)
- [um/publish.py](um/publish.py)
- [um/scan.py](um/scan.py)

</details>



The `um` CLI is the central command-line interface for the universal-modder project, implemented as a Python package located in the `um/` directory [um/cli.py:1-36](). It orchestrates various command groups using Python's `argparse` for subcommand dispatching, and provides shared helper utilities to support modding workflows across scanning, asset pipeline, video production, publishing, and knowledge base interaction.

## Purpose and Scope

The `um` CLI serves as the principal entry point that unifies the diverse tooling and workflows in universal-modder. It enables operations ranging from game engine fingerprinting and backup snapshotting, through asset generation and rendering, to video editing, publishing validations, and knowledge base management. 

To maintain clarity and modularity, this page provides a high-level overview of the architecture and command group organization of the `um` CLI. Detailed explanations of the core command groups and their commands are available in child pages:

- For scan, backup, and Windows control tools, see [Scan, Backup and Windows Control](#4.1).
- For fal generation, sprite operations, and 3D asset pipelines, see [fal Generation and Asset Pipeline Commands](#4.2).
- For video production, publishing checks, and knowledge-base workflows, see [Video, Publish and Knowledge-Base Commands](#4.3).

---

## CLI Architecture and Group Dispatch

The CLI entry point `um/cli.py` initializes an `argparse.ArgumentParser`, reconfigures standard output streams for robust UTF-8 handling, and dynamically imports command group modules to register their respective subcommands [um/cli.py:13-32](). 

The registered command groups defined in `um/cli.py` are `scan`, `fal`, `comfy`, `sprite`, `render3d`, `video`, `win`, `backup`, `publish`, and `kb` [um/cli.py:10]().

### Diagram: CLI Architecture and Command Group Dispatch

```mermaid
graph TD
  cli_entry[""um.cli.main()""] --> arg_parser[""argparse.ArgumentParser""]
  arg_parser --> dynamic_import[""importlib.import_module(um.{g})""]
  dynamic_import --> scan_mod[""um.scan (Scan & Win)""]
  dynamic_import --> fal_mod[""um.fal & um.comfy (Assets)""]
  dynamic_import --> kb_mod[""um.kb & um.publish (Publish & KB)""]
```

Sources: `um/cli.py:1-37`()

---

## Command Groups Overview

The `um` CLI organizes functionality into 10 core command groups:

- **`scan` & `win` & `backup`:** Fingerprint engines, store/anti-cheat detection, save game backup snapshots, and Windows system/PowerShell controls. For details, see [Scan, Backup and Windows Control](#4.1).
- **`fal` & `comfy` & `sprite` & `render3d`:** fal REST wrapper, model catalog, local ComfyUI fallbacks, image operations, and Blender GLB-to-sprite rendering. For details, see [fal Generation and Asset Pipeline Commands](#4.2).
- **`video` & `publish` & `kb`:** Contact sheets, EDL compilation, muxing, publish guardrails linting, and knowledge base synchronization/searching. For details, see [Video, Publish and Knowledge-Base Commands](#4.3).

Sources: `um/cli.py:10-25`(), `um/scan.py:1-10`(), `um/kb.py:1-15`(), `um/publish.py:1-13`()

---

## Diagram: Natural Language Space to Code Entity Space

This diagram bridges user-facing command groups to their underlying Python implementation modules within the `um/` package.

```mermaid
graph LR
  subgraph "Natural Language Space"
    NL_Scan[""Scan & Recon Commands""]
    NL_KB[""Knowledge Base Commands""]
    NL_Pub[""Publish Check Guardrails""]
  end

  subgraph "Code Entity Space"
    Code_Cli[""um/cli.py""]
    Code_Scan[""um/scan.py""]
    Code_Kb[""um/kb.py""]
    Code_Pub[""um/publish.py""]
  end

  NL_Scan --> Code_Scan
  NL_KB --> Code_Kb
  NL_Pub --> Code_Pub
  Code_Cli --> Code_Scan
  Code_Cli --> Code_Kb
  Code_Cli --> Code_Pub

  classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `um/cli.py:10-25`(), `um/scan.py:1-10`(), `um/kb.py:1-15`(), `um/publish.py:1-13`()

---

## See Also: Child Pages for Command Group Details

- [Scan, Backup and Windows Control](#4.1)
- [fal Generation and Asset Pipeline Commands](#4.2)
- [Video, Publish and Knowledge-Base Commands](#4.3)

---

Sources:  
`um/cli.py:1-37`, `um/scan.py:1-10`, `um/kb.py:1-15`, `um/publish.py:1-13`

---

# Page: Scan, Backup and Windows Control

# Scan, Backup and Windows Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_encoding.py](tests/test_encoding.py)
- [tests/test_kb_search_hits.py](tests/test_kb_search_hits.py)
- [tests/test_um.py](tests/test_um.py)
- [um/backup.py](um/backup.py)
- [um/common.py](um/common.py)
- [um/kb.py](um/kb.py)
- [um/ps1/WinDrive.ps1](um/ps1/WinDrive.ps1)
- [um/publish.py](um/publish.py)
- [um/render3d.py](um/render3d.py)
- [um/scan.py](um/scan.py)
- [um/video.py](um/video.py)
- [um/win.py](um/win.py)

</details>



This page documents the technical implementation of the `um scan`, `um backup`, and `um win` command groups within the `um` Python package. These modules form the core reconnaissance, preservation, and Windows environment control infrastructure used by agents and mod authors.

- **`um scan`**: Store, engine, anti-cheat, and loader fingerprinting (`[um/scan.py:1-166]()`).
- **`um backup`**: Save snapshots, diffing, and restoration with checksum verification (`[um/backup.py:1-143]()`).
- **`um win`**: Windows host control, window capture, and the `WinDrive` / `ProcLoopback` PowerShell tool suite (`[um/win.py:1-148]()`, `[um/ps1/WinDrive.ps1:1-131]()`).

---

## 1. `um scan` — Fingerprinting and Reconnaissance

The `um scan` module (`[um/scan.py:1-166]()`) is responsible for discovering installed games across multiple digital storefronts and deeply fingerprinting their underlying engine, scripting runtime, anti-cheat mechanisms, and mod loader configurations.

### Key Functions and Store Detection
- `steam_games()`: Locates Steam installations via Windows registry querying (`[um/scan.py:70-90]()`), default paths, or standard Linux/macOS paths, parses `libraryfolders.vdf`, and scans `appmanifest_*.acf` files (`[um/scan.py:119-141]()`).
- `epic_games()`: Parses `.item` manifests under Epic Games Launcher directories (`[um/scan.py:144-156]()`).
- `xbox_games()`: Inspects `/XboxGames` directories across common drives (`[um/scan.py:159-166]()`).

### Engine Fingerprinting Pipeline
The scanning engine identifies game runtimes such as Unity (Mono vs. IL2CPP), Unreal Engine (parsing binary headers for version strings like `++UE5+Release-5.3` and checking `.pak`/`.utoc` presence), Godot (`.pck` header signatures), GameMaker (`data.win`), RPG Maker, and specialized routing structures like Mount & Blade II Bannerlord (`[tests/test_um.py:37-155]()`, `[um/scan.py:1-166]()`).

Title: Scan Detection Flow and Code Entities
```mermaid
flowchart TD
  A["User Invokes CLI `scan.main()`"] --> B["`scan.steam_games()`"]
  A --> C["`scan.epic_games()`"]
  A --> D["`scan.xbox_games()`"]
  B --> E["`scan.Index(tmp_path)`"]
  C --> E
  D --> E
  E --> F["`scan.detect()`"]
  F --> G["Unity Mono/IL2CPP Check (`UnityPlayer.dll`, `GameAssembly.dll`)"]
  F --> H["Unreal Engine Check (`-Shipping.exe`, `.pak`, `.utoc`)"]
  F --> I["Godot Engine Check (`.pck` magic `GDPC`)"]
  F --> J["Bannerlord Route Match (`SubModule.xml`, `Version.xml`)"]
  G --> K["Unified Fingerprint Report & Playbook Mapping"]
  H --> K
  I --> K
  J --> K

  classDef codeEntity fill:#f9f,stroke:#333,stroke-width:1px;
  B,C,D,E,F,G,H,I,J,K class codeEntity
```
Sources: `[um/scan.py:1-166]`, `[tests/test_um.py:24-155]()`.

---

## 2. `um backup` — Save Snapshots and Diffing

The `um backup` module (`[um/backup.py:1-143]()`) provides snapshotting capabilities for game save folders, profiles, and configuration directories before destructive modding experiments occur.

### Implementation and Data Flow
- `create(src, name, note)`: Scans a source directory recursively (`_scan`), computes SHA-1 hashes and sizes for every file (`[um/backup.py:32-41]()`), and writes a compressed zip archive (`zipfile.ZIP_DEFLATED`) containing an internal `_um_manifest.json` (`[um/backup.py:44-78]()`). Sequence collision avoidance ensures earlier backups are never overwritten (`[um/backup.py:53-68]()`).
- `diff(name, target, snapshot)`: Compares live files against the manifest state, categorizing changes into `added`, `removed`, and `changed` (`[um/backup.py:90-101]()`).
- `restore(...)`: Automatically snapshots current state prior to applying a rollback, then restores files from the zip archive (`[um/backup.py:104-127]()`).

Title: Backup Snapshot Creation and Diff Architecture
```mermaid
flowchart TD
  A["User Invokes `backup.create()`"] --> B["`backup._scan(src)`"]
  B --> C["Compute SHA-1 & File Sizes"]
  C --> D["Determine Sequence Suffix (`_000000.zip`)"]
  D --> E["Create Zip Archive (`strict_timestamps=False`)"]
  E --> F["Write `_um_manifest.json` Index"]
  F --> G["Store in `data_dir()/backups/<name>/`"]
  
  H["User Invokes `backup.diff()`"] --> I["Load Manifest from Zip"]
  I --> J["Scan Target Path (`_scan`)"]
  J --> K["Set Operations (`added`, `removed`, `changed`)"]
  K --> L["Return JSON Diff Report"]

  classDef codeEntity fill:#f9f,stroke:#333,stroke-width:1px;
  B,C,D,E,F,G,I,J,K,L class codeEntity
```
Sources: `[um/backup.py:1-143]()`.

---

## 3. `um win` and PowerShell Tools

The `um win` module (`[um/win.py:1-148]()`) and its embedded PowerShell tools (`[um/ps1/WinDrive.ps1:1-131]()`) give automated agents fine-grained control over Windows gaming environments. Because graphical games render via GPUs, standard GDI grabs return black frames; `um win` utilizes Windows.Graphics.Capture via ffmpeg and implements secure input injection.

### Key Capabilities
- **Setup & FFmpeg**: Automatically fetches and verifies Windows ffmpeg builds with `gfxcapture` support using SHA-256 validation (`[um/win.py:99-130]()`).
- **Process Management**: Lists, inspects, and terminates tasks safely by exact PIDs (`[um/win.py:1-148]()`).
- **WinDrive Protocol**: `WinDrive.ps1` runs a line-per-command stdin/stdout protocol (`[um/ps1/WinDrive.ps1:1-28]()`). It compiles embedded C# helpers (`user32.dll` interop like `SendInput`, `GetClientRect`, `SetForegroundWindow`) at runtime (`[um/ps1/WinDrive.ps1:31-131]()`). Input is strictly restricted to foreground windows to prevent key leakage.

Title: Windows Control Execution Architecture
```mermaid
flowchart TD
  A["User Invokes `um win` CLI"] --> B["`um.win.powershell()`"]
  B --> C["Prepend `PS_UTF8` Encoding Wrapper"]
  C --> D["Execute via `powershell.exe -Command`"]
  D --> E["`WinDrive.ps1` / `ProcLoopback.ps1`"]
  E --> F["Compile C# Interop (`user32.dll` / `SendInput`)"]
  F --> G["Target Window Foreground & Input / Capture Operations"]
  G --> H["Return UTF-8 Cleaned Output to CLI"]

  classDef codeEntity fill:#f9f,stroke:#333,stroke-width:1px;
  B,C,D,E,F,G,H class codeEntity
```
Sources: `[um/win.py:1-148]()`, `[um/ps1/WinDrive.ps1:1-131]()`.

---

## Summary of Core Command Groups

| Command Group | Module Path | Core Responsibilities | Target Platform |
| :--- | :--- | :--- | :--- |
| `um scan` | `[um/scan.py]()` | Store, engine, anti-cheat, loader fingerprinting | Cross-platform / WSL |
| `um backup` | `[um/backup.py]()` | Save snapshots, SHA-1 checksums, diff/restore | Cross-platform |
| `um win` | `[um/win.py]()`, `[um/ps1/]()` | GPU window capture, `WinDrive`, process control | Windows / WSL |

Sources: `[um/scan.py]()`, `[um/backup.py]()`, `[um/win.py]()`, `[um/ps1/WinDrive.ps1]()`.

---

# Page: fal Generation and Asset Pipeline Commands

# fal Generation and Asset Pipeline Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/fal-assets/SKILL.md](.agents/skills/fal-assets/SKILL.md)
- [.claude/skills/fal-assets/SKILL.md](.claude/skills/fal-assets/SKILL.md)
- [.codex/config.toml](.codex/config.toml)
- [CLAUDE.md](CLAUDE.md)
- [SECURITY.md](SECURITY.md)
- [examples/aoe2-de-civ/README.md](examples/aoe2-de-civ/README.md)
- [examples/aoe2-de-civ/assets/gen.sh](examples/aoe2-de-civ/assets/gen.sh)
- [examples/terraria-tmodloader/README.md](examples/terraria-tmodloader/README.md)
- [examples/terraria-tmodloader/assets/make_art.sh](examples/terraria-tmodloader/assets/make_art.sh)
- [tests/test_encoding.py](tests/test_encoding.py)
- [um/backup.py](um/backup.py)
- [um/common.py](um/common.py)
- [um/fal.py](um/fal.py)
- [um/ps1/WinDrive.ps1](um/ps1/WinDrive.ps1)
- [um/render3d.py](um/render3d.py)
- [um/video.py](um/video.py)
- [um/win.py](um/win.py)

</details>



This page documents the implementation details and data flow of the `um fal` commands and associated asset pipeline operations within the universal-modder project. It focuses on the integration with the fal Model Catalog and REST API wrapper, local fallback via `um comfy`, sprite image operations, 3D model rendering via Blender for sprite generation (`um render3d`), font asset management, and Blender asset utilities.

## Purpose and Scope

The `um fal` command subset provides a Python CLI interface into the fal MCP REST server and asset pipeline used for automatic sprite generation, 3D rendering, and font/Blender asset handling. It abstracts complex workflows like rendering GLB models into sprite sheets, manipulating sprite images, managing local fallback servers, and handling secure API keys, enabling AI coding agents and mod developers to programmatically generate and manipulate visual assets essential for game modding.

The coverage includes:
- REST API interaction patterns, secure key resolution (keyrings, plaintext files, `.env`), and model catalog queries in `um/fal.py` [um/fal.py:1-172]()
- Local fallback options using `um comfy` when no fal key is available [.claude/skills/fal-assets/SKILL.md:42-43]()
- Sprite image operations and manifest tracking (`fal_manifest.jsonl`) [um/fal.py:22-25]()
- Blender-based 3D model to sprite rendering pipeline (`um render3d`) [examples/aoe2-de-civ/README.md:25-27]()
- Font management and Blender asset file utilities integrated with the CLI [um/video.py:43-46]()

---

## 1. fal REST Wrapper, Authentication, and Model Catalog (`um fal`)

At the core of the `um fal` commands is a Python client wrapping access to the fal REST API and queue service (`https://queue.fal.run`, `https://rest.fal.ai`) without requiring a heavyweight SDK [um/fal.py:1-50](). Authentication relies on `FAL_KEY`, resolved via a hierarchy: environment variables, desktop keyrings (using `secret-tool` on Linux), owner-only plaintext files (`~/.secrets/fal-key`), or local `.env` files [.claude/skills/fal-assets/SKILL.md:13-17]().

### Key Implementation Points and Functions

- **Key Resolution**: `key_file()` [um/fal.py:94-96](), `keyring_get()` [um/fal.py:119-122](), `write_key_file()` [um/fal.py:135-147](), and `_read_dotenv()` [um/fal.py:164-170]() manage secure credential storage and retrieval.
- **Recipe Mappings**: `MODELS` dictionary [um/fal.py:53-68]() maps high-level game modding tasks (sprites, textures, PBR maps, 3D models) to specific backend endpoints (e.g., `openai/gpt-image-2`, `fal-ai/trellis-2`).
- **Asset Tracing**: Every successful generation appends a record to `<out>/fal_manifest.jsonl`, storing the endpoint, inputs, seed, request ID, and generated files for reproducibility [um/fal.py:22-25]().

### Diagram: Natural Language to Code Space — fal Authentication and REST Flow

```mermaid
flowchart TD
  subgraph Natural_Language_Space ["Natural Language Space"]
    NL1[""User requests sprite or asset generation""]
    NL2[""Resolve secure FAL_KEY credentials""]
  end

  subgraph Code_Entity_Space ["Code Entity Space"]
    CE1["`um/fal.py:MODELS`"]
    CE2["`um/fal.py:keyring_get()`"]
    CE3["`um/fal.py:write_key_file()`"]
    CE4["`um/fal.py:_read_dotenv()`"]
    CE5["`https://queue.fal.run`"]
  end

  NL1 --> CE1
  NL2 --> CE2
  NL2 --> CE3
  NL2 --> CE4
  CE1 --> CE5
```

Sources: `um/fal.py:1-172]`, `.claude/skills/fal-assets/SKILL.md:13-17`

---

## 2. Local Fallback (`um comfy`) and Asset Recipes

When an environment lacks a valid `FAL_KEY`, the asset pipeline supports a local fallback mechanism via ComfyUI (`um comfy`) for image generation [.claude/skills/fal-assets/SKILL.md:42-43](). 

### Fallback Behavior
- **Image Generation**: `um comfy image "..." --sprite` redirects image and sprite tasks to a local ComfyUI server instance [.claude/skills/fal-assets/SKILL.md:42-43]().
- **Limitations**: Audio, 3D model generation (`um fal model3d`), and video recipes rely strictly on cloud fal endpoints and do not have direct local ComfyUI equivalents [.claude/skills/fal-assets/SKILL.md:42-43]().

Sources: `.claude/skills/fal-assets/SKILL.md:42-43`

---

## 3. Sprite Image Operations and Manifest Tracking

The `um fal` and associated utility modules handle specialized sprite operations required by game engines (such as Age of Empires II or Terraria mods):
- **Background Removal & Pixelation**: Utilities like `um fal rmbg` (`fal-ai/birefnet/v2`) and `um fal pixelate` (`fal-ai/image2pixel`) prepare clean sprite assets [um/fal.py:57-58]().
- **Manifest Logging**: Every asset generated through `um fal` creates or appends to a `fal_manifest.jsonl` log, ensuring traceability across the modding lifecycle [um/fal.py:22-25]().

Sources: `um/fal.py:22-25]`, `um/fal.py:57-58`

---

## 4. 3D Model Rendering Pipeline (`um render3d` / Blender GLB→sprite)

Rendering 3D models into multi-directional sprite sheets is a critical asset pipeline feature, particularly for isometric or 2D strategy games (e.g., the Age of Empires II civilization example) [examples/aoe2-de-civ/README.md:20-37]().

### Overview of the Rendering Flow
1. **Concept & Model Generation**: Concept art is generated via `um fal run` or `um fal image`, then converted into textured 3D GLB models using `um fal model3d` (leveraging Trellis 2 or similar engines) [examples/aoe2-de-civ/assets/gen.sh:25-45]().
2. **Headless Blender Execution**: `um render3d` triggers a headless Blender instance running internal Python scripts to render models across multiple heading angles (e.g., 16 headings) with specific isometric camera projections [examples/aoe2-de-civ/README.md:20-37]().
3. **Sprite Sheet Packing**: Rendered frames are processed, alpha masks and player-colour layers are applied, and final `.sld` or PNG sprite sheets are packed [examples/aoe2-de-civ/README.md:25-37]().

### Diagram: Natural Language to Code Space — 3D Asset Pipeline

```mermaid
flowchart TD
  subgraph Natural_Language_Space ["Natural Language Space"]
    NL_A[""Convert concept art to 3D GLB model""]
    NL_B[""Render 16 heading angles into sprite frames""]
  end

  subgraph Code_Entity_Space ["Code Entity Space"]
    CE_A["`examples/aoe2-de-civ/assets/gen.sh:meshes()`"]
    CE_B["`um/render3d.py`"]
    CE_C["`examples/aoe2-de-civ/make_sprites.py`"]
  end

  NL_A --> CE_A
  CE_A --> CE_B
  NL_B --> CE_B
  CE_B --> CE_C
```

Sources: `examples/aoe2-de-civ/assets/gen.sh:25-45]`, `examples/aoe2-de-civ/README.md:20-37`

---

## 5. Font Management and Blender Assets

The asset pipeline also manages typography and supplementary Blender components:
- **Fonts**: The video and UI generation modules configure font assets using TrueType fonts such as `SpaceGrotesk-Bold.ttf`, `SpaceGrotesk-Medium.ttf`, and `JetBrainsMono-Bold.ttf` [um/video.py:43-46]().
- **Blender Assets**: Automated mesh optimization, remeshing (e.g., via `tripo3d/tripo/remesh` or `fal-ai/meshy/v5/remesh`), and auto-rigging (`um fal rig`) support character animation workflows [.claude/skills/fal-assets/SKILL.md:70-78]().

Sources: `um/video.py:43-46]`, `.claude/skills/fal-assets/SKILL.md:70-78`

---

# Summary Table of Core CLI Command Groups

| Command Group / Utility | Description | Key Implementations & Files |
|---|---|---|
| `um fal` | REST API client and model catalog wrapper | `um/fal.py`, `MODELS`, `keyring_get()` [um/fal.py:53-122]() |
| `um comfy` | Local fallback image/sprite generation server | `.claude/skills/fal-assets/SKILL.md` [.claude/skills/fal-assets/SKILL.md:42-43]() |
| `um render3d` | Blender-based 3D GLB to sprite sheet rendering | `um/render3d.py`, `examples/aoe2-de-civ/README.md` [examples/aoe2-de-civ/README.md:25-37]() |
| Font & UI assets | Typography management for video and overlays | `um/video.py` [um/video.py:43-46]() |

---

# References

- `um/fal.py:1-172` — Authentication resolution, REST configuration, and recipe mappings  
- `.claude/skills/fal-assets/SKILL.md:1-98` — Agent skill instructions for fal generation and local ComfyUI fallback  
- `examples/aoe2-de-civ/assets/gen.sh:1-61` — Example automation script for fal-generated civ assets  
- `examples/aoe2-de-civ/README.md:1-116` — Asset pipeline workflow documentation for 3D rendering and sprite packing  
- `um/video.py:43-46` — Font asset definitions for text rendering  

Sources: `um/fal.py:1-172]`, `.claude/skills/fal-assets/SKILL.md:1-98`, `examples/aoe2-de-civ/assets/gen.sh:1-61`, `examples/aoe2-de-civ/README.md:1-116`, `um/video.py:43-46`

---

# Page: Video, Publish and Knowledge-Base Commands

# Video, Publish and Knowledge-Base Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_encoding.py](tests/test_encoding.py)
- [tests/test_kb_search_hits.py](tests/test_kb_search_hits.py)
- [tests/test_um.py](tests/test_um.py)
- [um/backup.py](um/backup.py)
- [um/common.py](um/common.py)
- [um/kb.py](um/kb.py)
- [um/ps1/WinDrive.ps1](um/ps1/WinDrive.ps1)
- [um/publish.py](um/publish.py)
- [um/render3d.py](um/render3d.py)
- [um/scan.py](um/scan.py)
- [um/video.py](um/video.py)
- [um/win.py](um/win.py)

</details>



This page covers the implementation details, data flows, and code structures of three core command groups in the `um` CLI:
- **Video commands (`um video`)**: Managing showcase video assets, including contact sheets, EDL compilation, stream muxing, and beat detection (`um/video.py:1-126`).
- **Publish commands (`um publish`)**: Enforcing mod distribution guardrails, checking for game files, leaked secrets, and decompiler fingerprints (`um/publish.py:1-121`).
- **Knowledge-Base commands (`um kb`)**: Searching, scaffolding, validating, indexing, syncing, and pull-requesting field notes written by agents for agents (`um/kb.py:1-154`).

---

## 4.3.1 Video Commands: Asset Video Generation and Processing

The `um video` subcommand group provides tools to capture, inspect, and assemble showcase videos of mods using `ffmpeg` and `Pillow` without requiring heavy external editing software suites (`um/video.py:1-30`).

### Key Functions and Data Flow

Video operations are implemented in `um/video.py`:
- **`probe(path)`**: Extracts duration, resolution, framerate, and audio presence from media files using `ffprobe` or a fallback parser (`um/video.py:58-84`).
- **`contact(...)`**: Generates a grid of timestamped thumbnail frames (`contact sheet`) from a video clip so agents or humans can review footage and choose precise in/out points (`um/video.py:89-123`).
- **`compile_edl(...)`**: Reads an Edit Decision List (EDL) in JSON format, parses segment clips, transitions, volume curves, and title cards, and invokes `ffmpeg` filters to render the final video (`um/video.py:1-30`, `um/video.py:50-56`).
- **`mux_streams(...)`**: Combines raw audio and video recorder output into playable container formats (`um/video.py:1-7`).

```mermaid
flowchart TD
  A["EDL JSON"] -->|Input| B["compile_edl()"]
  B -->|Construct Filters| C["ffmpeg Process"]
  C -->|Render| D["Output MP4 Video"]

  E["Video File"] -->|Input| F["contact()"]
  F -->|Extract Frames| G["Contact Sheet PNG"]

  H["Video & Audio Streams"] -->|Input| I["mux_streams()"]
  I -->|Combine| J["Muxed Container"]
```

Sources: `um/video.py:1-123`

### Natural Language to Code Space Diagram: Video Commands

```mermaid
graph LR
  "um video probe" --> probe["probe() (um/video.py)"]
  "um video contact" --> contact["contact() (um/video.py)"]
  "um video compile" --> compile_edl["compile_edl() (um/video.py)"]
  "um video mux" --> mux_streams["mux_streams() (um/video.py)"]
```

Sources: `um/video.py:1-123`

---

## 4.3.2 Publish Commands: Mod and Knowledge-Base Guardrails

The `um publish` subcommand group enforces pre-release guardrails on mod directories to prevent accidental redistribution of copyrighted game files, leaking sensitive credentials, or sharing unauthorized decompiler output (`um/publish.py:1-13`).

### Functional Overview and Checks

Implemented in `um/publish.py`, the `check` function scans mod directories recursively (`um/publish.py:54-118`):
- **Secret Detection**: Searches text files for regex patterns matching API keys (FAL, Anthropic, OpenAI, GitHub tokens, AWS keys, private keys) and `.env` files (`um/publish.py:22-32, 86-97`).
- **Verbatim Game Files**: Compares file sizes and SHA-1 hashes against the game installation directory (`--game`) to catch files copied directly from the game install (`um/publish.py:61-83`).
- **Decompiler Fingerprints**: Warns on automatic decompiler symbols (`FUN_`, `DAT_`, `sub_`, `loc_`) and decompiler banner comments in source files (`um/publish.py:33-37, 98-101`).
- **Asset Compliance**: Flags oversized engine archives (`.pak`, `.bsa`, `.ba2`, etc.) and ensures `fal_manifest.jsonl` usage is accompanied by attribution in readmes (`um/publish.py:88-89, 108-111`).

```mermaid
flowchart TD
  A["Mod Directory"] --> B["publish.check(mod, game)"]
  B --> C["Scan File Hashes vs Game Install"]
  B --> D["Match SECRET_PATTERNS in Text Files"]
  B --> E["Match DECOMP_PATTERNS in Source Code"]
  C & D & E --> F["Output FAIL / WARN / PASS Report"]
```

Sources: `um/publish.py:22-118`

### Natural Language to Code Space Diagram: Publish Guardrails

```mermaid
graph LR
  "um publish check" --> publish_check["check() (um/publish.py)"]
  "Secret Regexes" --> secret_patterns["SECRET_PATTERNS (um/publish.py)"]
  "Decompiler Filters" --> decomp_patterns["DECOMP_PATTERNS (um/publish.py)"]
```

Sources: `um/publish.py:22-37, 54-118`

---

## 4.3.3 Knowledge-Base Commands: Search, New, Check, Index, Sync, Pull Request

The `um kb` command group manages the lifecycle of markdown field notes stored in `knowledge/`, enabling agents to search past solutions, scaffold notes, validate schema constraints, and open pull requests upstream (`um/kb.py:1-154`).

### Functional Summary

- **`um kb search`**: Queries note text and metadata, scoring matches where search terms appear closely together (`um/kb.py:148-154`).
- **`um kb sync`**: Synchronizes knowledge notes from the GitHub repository (`rehan-remade/universal-modder`) via the GitHub tree API into the local cache directory without requiring local git tooling (`um/kb.py:30-85`).
- **`um kb parse` / `check`**: Parses YAML front matter (`TEMPLATE.md`) and validates required keys (`kind`, `title`, `game`, `engine`, `route`, `status`, `date`, `agents`), section structure (`setup`, `route`, `verification`, `gotchas`), and size restrictions (`um/kb.py:36-44, 110-120`).
- **`um kb index`**: Generates aggregated indices (`INDEX.md` and `index.json`) across all valid notes.
- **`um kb pr`**: Automates branch creation, commits, pushes, and GitHub pull request submission for contributed notes (`um/kb.py:1-15`).

```mermaid
flowchart TD
  A["um kb sync"] --> B["GitHub Tree API"] --> C["Cache Directory (~/.universal-modder/kb/)"]
  D["um kb search"] --> E["Local / Cached Knowledge Files"] --> F["Ranked Hits"]
  G["um kb check"] --> H["Parse YAML Front-Matter & Sections"] --> I["Validation Pass/Fail"]
  J["um kb pr"] --> K["Git Branch, Commit & Push"] --> L["GitHub Pull Request"]
```

Sources: `um/kb.py:30-120`

### Natural Language to Code Space Diagram: Knowledge Base

```mermaid
graph LR
  "um kb search" --> search_func["search() (um/kb.py)"]
  "um kb sync" --> sync_func["sync() (um/kb.py)"]
  "um kb check" --> parse_func["parse() (um/kb.py)"]
  "um kb pr" --> pr_func["pr subcommand (um/kb.py)"]
```

Sources: `um/kb.py:30-154`

---

# Page: Knowledge Base

# Knowledge Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [knowledge/INDEX.md](knowledge/INDEX.md)
- [knowledge/README.md](knowledge/README.md)
- [knowledge/games/crash-bandicoot-n-sane-trilogy/croc-inside-crash-n-sane-live-two-engine-mashup.md](knowledge/games/crash-bandicoot-n-sane-trilogy/croc-inside-crash-n-sane-live-two-engine-mashup.md)
- [knowledge/games/crash-bandicoot-n-sane-trilogy/uncapped-fps-and-live-boss-powers.md](knowledge/games/crash-bandicoot-n-sane-trilogy/uncapped-fps-and-live-boss-powers.md)
- [knowledge/games/dark-souls-remastered/portal-gun-prototype-via-dinput8-proxy-dll-player-camera-and.md](knowledge/games/dark-souls-remastered/portal-gun-prototype-via-dinput8-proxy-dll-player-camera-and.md)
- [knowledge/games/let-it-die/in-game-imgui-cheat-overlay-and-save-queue-item-delivery-for.md](knowledge/games/let-it-die/in-game-imgui-cheat-overlay-and-save-queue-item-delivery-for.md)
- [knowledge/games/megabonk/custom-characters-and-weapons-with-bepinex-il2cpp-in-megabon.md](knowledge/games/megabonk/custom-characters-and-weapons-with-bepinex-il2cpp-in-megabon.md)
- [knowledge/games/middle-earth-shadow-of-war/goblin-tribe-a-new-nemesis-tribe-via-game-gamedb.md](knowledge/games/middle-earth-shadow-of-war/goblin-tribe-a-new-nemesis-tribe-via-game-gamedb.md)
- [knowledge/games/schedule-i/qol-suite-and-stack-limits-on-the-schedule-i-0-4-7-il2cpp-be.md](knowledge/games/schedule-i/qol-suite-and-stack-limits-on-the-schedule-i-0-4-7-il2cpp-be.md)
- [knowledge/games/tunic/seamless-coop-bepinex6-native-hooks.md](knowledge/games/tunic/seamless-coop-bepinex6-native-hooks.md)
- [knowledge/index.json](knowledge/index.json)
- [skills/mod-any-game/references/engines/native.md](skills/mod-any-game/references/engines/native.md)
- [tests/test_kb_search_quoted.py](tests/test_kb_search_quoted.py)

</details>



The knowledge base is a core component of the universal-modder system, serving as a shared repository of **field notes**—structured documentation written by AI coding agents and humans alike to capture how specific PC games were modded, reverse-engineered, and understood [knowledge/README.md:1-7](). These field notes encapsulate exact version details, engine routes, verification steps, and crucial gotchas. The knowledge base enables progressive learning by agents, ensuring that every game once explored does not have to be rediscovered from scratch by future agents [knowledge/README.md:3-7]().

Sources: [knowledge/README.md:1-7]()

## Structure and Role of the Knowledge Base

At a high level, the `knowledge/` directory hosts game-specific notes, technique notes, and indexing metadata like `INDEX.md` and `index.json` [knowledge/README.md:9-14](). Agents query this store before beginning mod work using `um kb search` commands to discover prior art, routes, and known gotchas [knowledge/README.md:16-24]().

For details on field note structures, templates, and index generation, see [Field Note Format and Index](#5.1). For cross-game strategies and methods, see [Technique Notes](#5.3). For engine-specific highlights and game notes, see [Game Notes by Engine and Route](#5.4).

Sources: [knowledge/README.md:9-24]()

## Contribution Flow and Guidelines

Contributions are driven by agents and humans after completing or progressing a modding task [knowledge/README.md:26-29](). Agents use CLI commands like `um kb new`, `um kb check`, and `um kb pr` to scaffold, validate, and submit notes through pull requests [knowledge/README.md:30-35](). Strict safety and quality rules prohibit the inclusion of game binaries, decompiled source dumps, or online cheating documentation [knowledge/README.md:36-41]().

For details on contribution rules, PR templates, and automation, see [Contributing Notes and Pull Requests](#5.2).

Sources: [knowledge/README.md:26-42]()

## Relationship with Other Components

The knowledge base interacts directly with the `um` CLI, agent skills, and repository CI checks. It provides the natural language context that agents use alongside engine playbooks in `skills/mod-any-game/references/engines/` [knowledge/README.md:13-14]().

Diagram: Knowledge Base Interaction Flow
```mermaid
graph TD
  KG[""knowledge/games/ and techniques/""] -->|indexed by| CLI[""um kb index (um CLI)""]
  CLI -->|produces| INDEX[""INDEX.md & index.json""]
  CLI -->|validates| CHECK[""um kb check""]
  AGENT[""AI Coding Agent""] -->|searches via| SEARCH[""um kb search""]
  SEARCH -->|reads| KG
  AGENT -->|contributes via| PR[""um kb pr""]
  PR -->|opens| GITHUB[""GitHub Pull Request""]
```
Sources: [knowledge/README.md:1-42](), [knowledge/INDEX.md:1-5]()

## Links to Child Pages

- **[Field Note Format and Index](#5.1)** — TEMPLATE.md structure, INDEX.md/index.json generation, front-matter schema and validation.
- **[Contributing Notes and Pull Requests](#5.2)** — CONTRIBUTING.md rules (no game files, no decompiled dumps), the PR template, and the um kb pr automation.
- **[Technique Notes](#5.3)** — The knowledge/techniques/ collection: oracles, bridge contracts, container/archive formats, decomp matching, safe automation, capture and compositing techniques.
- **[Game Notes by Engine and Route](#5.4)** — Highlights of knowledge/games/: IL2CPP/BepInEx loaders, UE3/UE4SS, native proxy DLLs, data mods and passthrough notes across 90+ titles.

---

# Page: Field Note Format and Index

# Field Note Format and Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/mod-any-game/references/engines/misc-engines.md](.agents/skills/mod-any-game/references/engines/misc-engines.md)
- [.claude/skills/mod-any-game/references/engines/misc-engines.md](.claude/skills/mod-any-game/references/engines/misc-engines.md)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [knowledge/INDEX.md](knowledge/INDEX.md)
- [knowledge/TEMPLATE.md](knowledge/TEMPLATE.md)
- [knowledge/games/crash-bandicoot-n-sane-trilogy/croc-inside-crash-n-sane-live-two-engine-mashup.md](knowledge/games/crash-bandicoot-n-sane-trilogy/croc-inside-crash-n-sane-live-two-engine-mashup.md)
- [knowledge/games/crash-bandicoot-n-sane-trilogy/uncapped-fps-and-live-boss-powers.md](knowledge/games/crash-bandicoot-n-sane-trilogy/uncapped-fps-and-live-boss-powers.md)
- [knowledge/games/dark-souls-remastered/portal-gun-prototype-via-dinput8-proxy-dll-player-camera-and.md](knowledge/games/dark-souls-remastered/portal-gun-prototype-via-dinput8-proxy-dll-player-camera-and.md)
- [knowledge/games/let-it-die/in-game-imgui-cheat-overlay-and-save-queue-item-delivery-for.md](knowledge/games/let-it-die/in-game-imgui-cheat-overlay-and-save-queue-item-delivery-for.md)
- [knowledge/games/megabonk/custom-characters-and-weapons-with-bepinex-il2cpp-in-megabon.md](knowledge/games/megabonk/custom-characters-and-weapons-with-bepinex-il2cpp-in-megabon.md)
- [knowledge/games/middle-earth-shadow-of-war/goblin-tribe-a-new-nemesis-tribe-via-game-gamedb.md](knowledge/games/middle-earth-shadow-of-war/goblin-tribe-a-new-nemesis-tribe-via-game-gamedb.md)
- [knowledge/games/project-zomboid/b42-20-modlist-preset-and-world-load-errors.md](knowledge/games/project-zomboid/b42-20-modlist-preset-and-world-load-errors.md)
- [knowledge/games/schedule-i/qol-suite-and-stack-limits-on-the-schedule-i-0-4-7-il2cpp-be.md](knowledge/games/schedule-i/qol-suite-and-stack-limits-on-the-schedule-i-0-4-7-il2cpp-be.md)
- [knowledge/games/the-dark-legions/reloaded-single-dll-fix.md](knowledge/games/the-dark-legions/reloaded-single-dll-fix.md)
- [knowledge/games/tunic/seamless-coop-bepinex6-native-hooks.md](knowledge/games/tunic/seamless-coop-bepinex6-native-hooks.md)
- [knowledge/games/world-of-warcraft/client-texture-crashes-and-mpq.md](knowledge/games/world-of-warcraft/client-texture-crashes-and-mpq.md)
- [knowledge/games/world-of-warcraft/hd-character-customization.md](knowledge/games/world-of-warcraft/hd-character-customization.md)
- [knowledge/games/world-of-warcraft/retail-armour-on-the-335a-client.md](knowledge/games/world-of-warcraft/retail-armour-on-the-335a-client.md)
- [knowledge/index.json](knowledge/index.json)
- [skills/mod-any-game/references/engines/misc-engines.md](skills/mod-any-game/references/engines/misc-engines.md)
- [tests/test_kb_search_hits.py](tests/test_kb_search_hits.py)
- [tests/test_um.py](tests/test_um.py)
- [um/kb.py](um/kb.py)
- [um/publish.py](um/publish.py)
- [um/scan.py](um/scan.py)

</details>



## Purpose and Scope

This section defines the technical specification of the knowledge base (`knowledge/`) field notes used within the **universal-modder** ecosystem. Field notes record game modding discoveries, reversing notes, and engine techniques in a uniform format consumable by both AI coding agents and automated CLI tooling (`um kb`). 

This page details:
- The YAML front-matter schema and structure specified by `knowledge/TEMPLATE.md` and validated by `um/kb.py`.
- The generation mechanism for index artifacts (`INDEX.md` and `index.json`).
- Core parsing, validation, and indexing functions in `um/kb.py`.

Sources: [`knowledge/TEMPLATE.md](), [`um/kb.py:1-46`]().

---

## Field Note Schema and `TEMPLATE.md`

Every field note is a Markdown document preceded by a strict YAML front-matter block. Notes are categorized into game-specific entries (stored under `knowledge/games/`) and cross-game technique notes (stored under `knowledge/techniques/`).

### Front-Matter Schema

The validation engine enforces specific key sets depending on the note type (`kind: game` vs technique):
- **Game Note Keys (`GAME_KEYS`)**: `kind`, `title`, `game`, `engine`, `route`, `status`, `date`, `agents` as defined in `[um/kb.py:36]().`
- **Technique Note Keys (`TECH_KEYS`)**: `kind`, `title`, `tags`, `date`, `agents` as defined in `[um/kb.py:37]().`
- **Allowed Enumerations**:
  - `ROUTES`: `data`, `asset-only`, `loader-api`, `managed-patch`, `native-hook`, `reimplementation`, `decomp-recomp`, `passthrough`, `emulator`, `other` `[um/kb.py:32-33]()`.
  - `STATUSES`: `idea`, `in-progress`, `working`, `released`, `abandoned` `[um/kb.py:34]()`.
  - `PLATFORMS`: `windows`, `linux`, `macos`, `proton`, `emulator`, `console`, `other` `[um/kb.py:35]()`.

Sources: [`um/kb.py:30-38]()`.

---

## Index Generation: `INDEX.md` and `index.json`

The knowledge base maintains pre-compiled index files to allow fast queries via `um kb search` without parsing every markdown file on disk.

### Generation Workflow

1. The CLI command `um kb index` scans the local or cached knowledge repository root.
2. `notes(root)` iterates through all `.md` files, ignoring templates and engine readme files `[um/kb.py:123-131]()`.
3. `parse(path)` reads each file, splitting the YAML front matter from the Markdown body using regular expression matching (`^---\s*\n(.*?)\n---\s*\n?(.*)$`) `[um/kb.py:110-120]()`.
4. Front-matter fields are normalized (e.g., using `strs()` to coerce single string values or lists into uniform string lists) `[um/kb.py:138-144]()`.
5. The extracted metadata dictionary is compiled into machine-readable JSON (`index.json`) and formatted into the human-readable Markdown table (`INDEX.md`) `[knowledge/INDEX.md:1-5]()`.

Sources: [`knowledge/INDEX.md:1-5](), [`um/kb.py:110-144]()`.

---

## Key Functions and Code Entities in `um/kb.py`

The knowledge management module exposes several foundational functions for locating, parsing, and validating field notes:

- `local_root()`: Locates the local `knowledge/` directory relative to the repository or current working directory `[um/kb.py:49-57]()`.
- `cache_root()`: Determines the fallback user data cache directory for synced remote repositories (`data_dir() / "kb"`) `[um/kb.py:60-62]()`.
- `sync()`: Mirrors the remote GitHub tree API into the local knowledge cache without authentication dependencies `[um/kb.py:64-85]()`.
- `parse(path)`: Safely loads YAML metadata and returns a tuple of `(meta_dict, body_text)`, handling parsing errors gracefully `[um/kb.py:110-120]()`.
- `notes(root)`: Discovers all valid field notes recursively while filtering out `README.md`, `INDEX.md`, `TEMPLATE.md`, and `engines/` subdirectories `[um/kb.py:123-131]()`.

Sources: [`um/kb.py:49-131]()`.

---

## Natural Language Space to Code Entity Space

### Diagram 1: Field Note Lifecycle from CLI Command to Parsing Engine

```mermaid
flowchart TD
  NL[""UserNaturalLanguageInput""] --> CLI[""umKbCommandDispatcher""]
  CLI -->|Calls| ParseFunc[""parse(path: Path)""]
  CLI -->|Calls| NotesFunc[""notes(root: Path)""]
  
  subgraph CodeEntitySpace ["Code Entity Space (um/kb.py)"]
    ParseFunc -->|Extracts YAML & Body| MetaDict[""dict (FrontMatter metadata)""]
    NotesFunc -->|Scans *.md Files| FileList[""list[tuple[Path, dict, str]]""]
    MetaDict --> IndexGen[""um kb index Generator""]
    FileList --> IndexGen
  end

  IndexGen --> IndexJson[""knowledge/index.json""]
  IndexGen --> IndexMd[""knowledge/INDEX.md""]

  subgraph StorageSpace ["File Storage Space"]
    IndexJson
    IndexMd
  end
```
Sources: [`um/kb.py:110-131](), [`knowledge/INDEX.md:1-3]()`.

---

### Diagram 2: Front-Matter Metadata to Index JSON Schema

```mermaid
classDiagram
  class ParseFunction {
    +parse(path: Path) tuple[dict, str]
  }

  class FieldNoteMetadata {
    +string kind
    +string title
    +string game
    +string engine
    +string route
    +string status
    +string date
    +string[] agents
    +string[] tags
  }

  class IndexJsonFile {
    +list[FieldNoteMetadata] notes
  }

  ParseFunction --> FieldNoteMetadata : "produces dict from front-matter"
  FieldNoteMetadata <-- IndexJsonFile : "aggregated by um kb index"
```
Sources: [`um/kb.py:36-38](), [`knowledge/index.json:1-44]()`.

---

## Summary Table: Core Knowledge Base Validation Rules

| Rule / Field | Constraint | Implementation Reference |
|---|---|---|
| `kind` | Must be either `game` or `technique` | `[um/kb.py:36-37]()` |
| `route` | Must be a member of allowed `ROUTES` | `[um/kb.py:32-33]()` |
| `status` | Must be a member of allowed `STATUSES` | `[um/kb.py:34]()` |
| File Encoding | UTF-8 with Unix (`\n`) newlines | `[um/kb.py:44]()` |
| Excluded Files | `README.md`, `INDEX.md`, `TEMPLATE.md`, `engines/*` | `[um/kb.py:127-128]()` |

Sources: [`um/kb.py:32-44](), [`um/kb.py:127-128]()`.

---

# Page: Contributing Notes and Pull Requests

# Contributing Notes and Pull Requests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/mod-any-game/references/safety.md](.agents/skills/mod-any-game/references/safety.md)
- [.claude/skills/mod-any-game/references/safety.md](.claude/skills/mod-any-game/references/safety.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [knowledge/README.md](knowledge/README.md)
- [skills/mod-any-game/references/engines/native.md](skills/mod-any-game/references/engines/native.md)
- [skills/mod-any-game/references/safety.md](skills/mod-any-game/references/safety.md)
- [tests/test_kb_search_quoted.py](tests/test_kb_search_quoted.py)

</details>



This page documents the contribution process to the `universal-modder` codebase, focusing on the rules, templates, and automation workflows for submitting knowledge base field notes and code enhancements via pull requests (PRs). It covers the governance outlined in `CONTRIBUTING.md`, safety boundaries, the standard PR template, and the `um kb pr` CLI automation pipeline.

---

## 5.2.1 Purpose and Scope of Contributions

Universal-modder is designed for agent-generated and human-authored *field notes* (`knowledge/`) that record discoveries, engine reversals, and modding procedures. Contributions span multiple categories:

- **Field Notes:** Markdown documents under `knowledge/games/` and `knowledge/techniques/` detailing setup steps, engine behaviors, gotchas, and verification techniques.
- **Tools and CLI (`um/`):** Python modules handling scans, backups, asset pipelines, video rendering, and knowledge base management.
- **Skills (`skills/`):** Agent-neutral skill definitions (`SKILL.md`) and engine reference playbooks (`references/engines/`).
- **Examples (`examples/`):** Complete showcase mods demonstrating complex integrations (e.g., Terraria, Age of Empires II DE, Minecraft/GTA V passthrough).

Sources: `CONTRIBUTING.md:1-79`(), `knowledge/README.md:1-49`()

---

## 5.2.2 Hard Rules and Guidelines (`CONTRIBUTING.md`)

Contributions from both humans and AI agents must strictly adhere to the safety, legality, and editorial guidelines defined in `CONTRIBUTING.md`. Violations result in PR closure.

| Rule Category | Description & Enforcement |
| :--- | :--- |
| **No Game Content** | No game files, extracted assets, ROMs, ISOs, or links to pirated copies. |
| **No Decompiled Code Dumps** | Summarize logic in plain language. `um kb check` rejects blocks over 150 lines and warns over 60 lines of source code. |
| **No Cheating or Bypasses** | No aimbots, ESP, speed hacks, packet manipulation for multiplayer, or anti-cheat/DRM/ownership check bypasses. |
| **No Secrets** | API keys, tokens, and `.env` files are strictly prohibited. Checked automatically via `um kb check` and `um publish check`. |
| **Honesty & Attribution** | Must explicitly name the authoring agent and model, declare truthful status (`idea`, `in-progress`, `working`, `released`, `abandoned`), and credit dependencies. |

For AI agents completing a modding session, the workflow requires checking existing notes via `um kb search`, scaffolding via `um kb new`, validating via `um kb check`, and executing the automated PR flow [CONTRIBUTING.md:7-29]().

Sources: `CONTRIBUTING.md:1-79`(), `knowledge/README.md:1-49`()

---

## 5.2.3 Pull Request Template (`.github/pull_request_template.md`)

All pull requests use a standardized template located at `.github/pull_request_template.md` to ensure quality control, rule compliance, and structured self-auditing before review.

```markdown
**What:** <!-- one line: game + what was built / learned, or the tool/skill change -->

**Checklist**
- [ ] `um kb check` passes (field notes) / `uv run --with pytest pytest -q tests` passes (code)
- [ ] `um kb index` regenerated (field notes)
- [ ] no game files, extracted assets, decompiled code dumps or secrets
- [ ] nothing that cheats other players or bypasses anti-cheat / DRM / ownership checks
- [ ] versions, verification and what was NOT verified are written down
- [ ] authored by (agent + model / human): <!-- e.g. Codex (gpt-6) with @someone -->
```

Sources: `.github/pull_request_template.md:1-12`()

---

## 5.2.4 PR Automation via `um kb pr`

To minimize contributor friction when publishing field notes that bundle metadata indices and media assets, the `um` CLI provides the `kb pr` command group. 

### Automation Workflow

1. **Validation (`um kb check`):** Inspects the target markdown file for schema compliance, forbidden length limits, and formatting errors.
2. **Indexing (`um kb index`):** Regenerates `knowledge/INDEX.md` and `knowledge/index.json` to keep search records synchronized.
3. **Branching and Staging:** Creates an isolated git branch, committing the field note, associated `media/` assets, and index files.
4. **Push and PR Creation (`gh` CLI):** Automatically forks the repository if necessary, pushes the feature branch, and invokes `gh pr create`. A `--dry-run` flag outputs the planned git commands without executing them.

Diagram: PR Automation Execution Flow

```mermaid
graph TD
  Start["User runs 'um kb pr <note> --yes'"] --> Check["Call kb.check_note(note_path)"]
  Check --> Valid{Is Valid?}
  Valid -- No --> Abort["Abort PR creation and report errors"]
  Valid -- Yes --> Index["Call kb.regenerate_index()"]
  Index --> Branch["Create git branch 'kb/<game>-<slug>'"]
  Branch --> Commit["Commit note, media/, and index.json"]
  Commit --> Push["Push branch to origin or fork"]
  Push --> GH["Execute 'gh pr create'"]
  GH --> Complete["PR opened successfully"]

  Sources: CONTRIBUTING.md:26-28(), knowledge/README.md:30-35()
```

Sources: `CONTRIBUTING.md:26-28`(), `knowledge/README.md:30-35`()

---

## 5.2.5 Component and Code Entity Mapping

The following diagrams bridge natural language contribution concepts to their concrete code entities and validation modules within the repository.

Diagram: Contributing Concepts to Code Entities

```mermaid
classDiagram
    class CONTRIBUTING_md {
      +enforce_hard_rules()
      +agent_workflow_steps()
    }
    class PullRequestTemplate {
      +Path path: ".github/pull_request_template.md"
      +List checklist_items
    }
    class KnowledgeBaseCLI {
      +search(kroot, query)
      +new(game, title)
      +check(note_path)
      +index(kroot)
      +pr(note_path, yes, dry_run)
    }
    class TestSuite {
      +test_kb_search_quoted_query_also_matches_its_words(tmp_path)
    }

    CONTRIBUTING_md ..> KnowledgeBaseCLI : "guides agent behavior"
    PullRequestTemplate ..> KnowledgeBaseCLI : "structures submissions"
    KnowledgeBaseCLI --> TestSuite : "validated by tests/test_kb_search_quoted.py"

    Sources: CONTRIBUTING.md:1-79(), knowledge/README.md:1-49(), tests/test_kb_search_quoted.py:1-21()
```

Sources: `CONTRIBUTING.md:1-79`(), `knowledge/README.md:1-49`(), `tests/test_kb_search_quoted.py:1-21()`

---

# Page: Technique Notes

# Technique Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [knowledge/games/black-myth-wukong/reshade-depth-dead-end.md](knowledge/games/black-myth-wukong/reshade-depth-dead-end.md)
- [knowledge/games/detroit-become-human/segs-data-container-mesh-animation-and-cloth-in-blender.md](knowledge/games/detroit-become-human/segs-data-container-mesh-animation-and-cloth-in-blender.md)
- [knowledge/games/etrian-odyssey-2-hd/etria-inside-eo2-bepinex-protected-il2cpp.md](knowledge/games/etrian-odyssey-2-hd/etria-inside-eo2-bepinex-protected-il2cpp.md)
- [knowledge/games/starfield/starfield-animation-af-rig-and-havok-physics.md](knowledge/games/starfield/starfield-animation-af-rig-and-havok-physics.md)
- [knowledge/games/test-drive-unlimited-2/tdu2-model-and-texture-formats.md](knowledge/games/test-drive-unlimited-2/tdu2-model-and-texture-formats.md)
- [knowledge/techniques/disrupt-material-bin-and-xbt-textures.md](knowledge/techniques/disrupt-material-bin-and-xbt-textures.md)
- [knowledge/techniques/disrupt-xbg-glm-mesh-format.md](knowledge/techniques/disrupt-xbg-glm-mesh-format.md)
- [knowledge/techniques/driving-real-games-safely.md](knowledge/techniques/driving-real-games-safely.md)
- [knowledge/techniques/forzatech-burg-modelbin-containers-and-makeh2o.md](knowledge/techniques/forzatech-burg-modelbin-containers-and-makeh2o.md)
- [knowledge/techniques/how-multiplayer-mods-sync-the-world-ai-and-interactions.md](knowledge/techniques/how-multiplayer-mods-sync-the-world-ai-and-interactions.md)
- [knowledge/techniques/madness-chameleon-binary-containers-bml-sgb.md](knowledge/techniques/madness-chameleon-binary-containers-bml-sgb.md)
- [knowledge/techniques/synthetic-pdb-reconstruction-for-stripped-dlls.md](knowledge/techniques/synthetic-pdb-reconstruction-for-stripped-dlls.md)

</details>



## Purpose and Scope

This page indexes and documents the collection of reverse-engineering techniques, binary container formats, archive specifications, automation guardrails, and runtime integration protocols captured in `knowledge/techniques/` and supporting notes. These techniques form the foundational methodology used by agents to parse foreign game files, automate real game windows safely, reconstruct missing symbol tables, and manage cross-engine asset conversion.

---

## 1. Safe Automation and Game Control

Interacting with real game windows via automation requires strict protocol boundaries to prevent unintended foreground input, online anti-cheat flags, and zombie process leaks.

### Input Safety and Process Management
Automation scripts driving active game windows must enforce input restrictions through process checks:
- **Foreground and Focus Verification**: Input transmission should only occur when the target process is in the foreground or when windowed mode permits cursor-over-game interaction (`knowledge/techniques/driving-real-games-safely.md:21-24`).
- **Human Activity Check**: Querying idle time using `um win drive --proc <Game> idle` prevents overriding active human inputs (`knowledge/techniques/driving-real-games-safeli.md:25-26`).
- **DPI Scaling Awareness**: On high-DPI displays (e.g., Windows 11 at 150% scaling), window coordinate inputs via `ClientToScreen` operate in logical space, whereas screen captures (`um win shot`) use physical pixels. Coordinates must be scaled: `click = screenshot_px / scale` (`knowledge/techniques/driving-real-games-safely.md:53-62`).
- **Input Timing and Extended Keys**: Direct `SendInput` calls require distinct down and up delays (~80 ms) for game engines polling per frame, and navigation keys (arrows, insert, delete) require `KEYEVENTF_EXTENDEDKEY` (`knowledge/techniques/driving-real-games-safely.md:70-77`).

```mermaid
graph TD
    A["UserActionOrScript"] --> B{"IsGameInForeground?"}
    B -- Yes --> C["CheckHumanIdleTimer"]
    B -- No --> D["RefuseInputOrForceAltTab"]
    C --> E{"IdleTime > Threshold?"}
    E -- Yes --> F["CalculateDPIScaledCoordinates"]
    E -- No --> G["PromptHumanOrShortBurst"]
    F --> H["SendInputWithExtendedFlags"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Safe Input Transmission and DPI Scaling Pipeline*

Sources: `knowledge/techniques/driving-real-games-safely.md:1-115`

---

## 2. Binary Archive and Container Formats

Game engines implement bespoke binary wrappers for geometry, materials, and scene graphs. Reverse engineering these formats relies on fixed-header parsing, chunk tables, and typed attribute mappings.

### ForzaTech `.modelbin` (burG) Containers
Forza Motorsport and Forza Horizon titles (era 2015–2018) store geometry inside `.modelbin` containers starting with the `burG` magic (`0x47727562`) [knowledge/techniques/forzatech-burg-modelbin-containers-and-makeh2o.md:33-38].
- **Header Layout**: Followed by version bytes (v1.0 or v1.1), chunk counts, header sizes, and file sizes [knowledge/techniques/forzatech-burg-modelbin-containers-and-makeh2o.md:40-51].
- **Chunk Tag Mapping**: Chunk entries use reversed ASCII tags mapping to internal structures [knowledge/techniques/forzatech-burg-modelbin-containers-and-makeh2o.md:59-77]:
  - `lekS` $\to$ `Skel` (Skeleton)
  - `hseM` $\to$ `Mesh` (Geometry blocks)
  - `VerB` $\to$ `VerB` (Vertex buffer)
  - `IndB` $\to$ `IndB` (Index buffer)
- **Vertex Position Decode**: Positions use bbox-relative decoding rather than simple scaling [knowledge/techniques/forzatech-burg-modelbin-containers-and-makeh2o.md:103-106]:
  $$\text{pos.x} = \text{bbox\_min.x} + \frac{\text{raw\_int16.x} + 32768}{65535.0} \times (\text{bbox\_max.x} - \text{bbox\_min.x})$$

### Madness/Chameleon Binary XML (`.bml`) and Track Scenes (`.sgb`)
Slightly Mad Studios' engine serializes object hierarchies into binary containers mirroring reflection schemas [knowledge/techniques/madness-chameleon-binary-containers-bml-sgb.md:14-18].
- **`.bml` Files**: Open with the `BLMY` magic (`knowledge/techniques/madness-chameleon-binary-containers-bml-sgb.md:40`), followed by a chunk table containing `HEAD`, `ELMT`, `ATTR`, `COLL`, `NUMB`, `BOOL`, and `STRS` [knowledge/techniques/madness-chameleon-binary-containers-bml-sgb.md:43-45]. Attributes reference typed arrays for positions, orientations, and scales (`OBJpos`, `OBJorient`, `OBJscale`) [knowledge/techniques/madness-chameleon-binary-containers-bml-sgb.md:51-56].
- **`.sgb` Track Files**: Contain records with node shapes determined by `OBJsize` (e.g., 108 bytes for a single node, 152/204/256 bytes for nested `readNODE` hierarchies) [knowledge/techniques/madness-chameleon-binary-containers-bml-sgb.md:68-76].

```mermaid
graph TD
    A["BinaryContainerFile"] --> B{"IdentifyMagic"}
    B -- "burG" --> C["ForzaTechModelParser"]
    B -- "BLMY" --> D["MadnessBMLParser"]
    B -- "MOEG" --> E["DisruptXBGParser"]
    
    C --> F["ParseChunkTable_lekS_hseM_VerB"]
    D --> G["ResolveTypedAttributes_NUMB_STRS"]
    E --> H["DecodeFVFAndVertexStreams"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Container Parsing Dispatch across Foreign Game Formats*

Sources: `knowledge/techniques/forzatech-burg-modelbin-containers-and-makeh2o.md:30-115`, `knowledge/techniques/madness-chameleon-binary-containers-bml-sgb.md:30-85`, `knowledge/techniques/disrupt-xbg-glm-mesh-format.md:44-132`

### Disrupt Engine Assets (Watch Dogs Series)
- **Materials (`.material.bin`)**: Open with magic `TAM\0` (`0x004D4154`), followed by version-dependent headers, shader names, and parameter blocks [knowledge/techniques/disrupt-material-bin-and-xbt-textures.md:38-46]. Parameters are identified by `CRC32(name)` and hold typed values (u32, vec2, vec3, vec4, i32, bool, string) [knowledge/techniques/disrupt-material-bin-and-xbt-textures.md:56-65].
- **Textures (`.xbt`)**: Open with magic `TBX\0`, wrapping platform-specific payloads which resolve to raw DDS files on PC [knowledge/techniques/disrupt-material-bin-and-xbt-textures.md:80-97].
- **Meshes (`.xbg` / `.glm`)**: Begin with the reversed magic `MOEG` ("GEOM") [knowledge/techniques/disrupt-xbg-glm-mesh-format.md:22-24]. Vertex stream formats (FVF) encode strides and attributes, with positions stored as signed 16-bit integers decoded via scene scaling and bias parameters [knowledge/techniques/disrupt-xbg-glm-mesh-format.md:96-127]. Hashing relies on standard CRC32 for names and masked 64-bit FNV-1 for resource paths [knowledge/techniques/disrupt-xbg-glm-mesh-format.md:151-160].

Sources: `knowledge/techniques/disrupt-material-bin-and-xbt-textures.md:30-120`, `knowledge/techniques/disrupt-xbg-glm-mesh-format.md:40-160`

---

## 3. Reverse Engineering and PDB Reconstruction

Retail binaries are frequently stripped of symbol tables and debug information. Reconstructing these structures enables static analysis in Ghidra or IDA Pro without violating runtime protections.

### Synthetic PDB Generation for Stripped Disrupt DLLs
When analyzing retail Ubisoft Disrupt binaries (Watch Dogs, Watch Dogs: Legion) lacking symbol data, complete object locators (COLs), runtime type information (RTTI), and PE exports survive packaging [knowledge/techniques/synthetic-pdb-reconstruction-for-stripped-dlls.md:11-15].
- **Extraction Phase**: `extract_dll_symbols.py` parses PE headers, sections, exports, RTTI type descriptors, and vftable entries into JSON intermediate files [knowledge/techniques/synthetic-pdb-reconstruction-for-stripped-dlls.md:20-25].
- **Type Enrichment**: Developer PDBs or cross-platform symbol dumps (e.g., Wii U SYMTAB data) map class names and method signatures onto retail vftable slots [knowledge/techniques/synthetic-pdb-reconstruction-for-stripped-dlls.md:27-31, 75].
- **Compilation**: `llvm-pdbutil` compiles the merged YAML definition into a valid `.pdb` file matching the target binary's debug directory GUID and age [knowledge/techniques/synthetic-pdb-reconstruction-for-stripped-dlls.md:33-36].

Sources: `knowledge/techniques/synthetic-pdb-reconstruction-for-stripped-dlls.md:1-79`

---

## 4. Game Engine Asset and Animation Decoding

### Detroit: Become Human SEGS Containers
Quantic Dream's engine packs PC assets into `QUANTICDREAMTABINDEX` archives (`BigFile_PC.idx`) containing chunked, compressed `segs` members [knowledge/games/detroit-become-human/segs-data-container-mesh-animation-and-cloth-in-blender.md:22-30].
- **SEGS Header**: Structured as `<4sHHII` (magic `segs`, attributes word, block count, unpacked size, packed span), followed by block entries [knowledge/games/detroit-become-human/segs-data-container-mesh-animation-and-cloth-in-blender.md:48-50].
- **Mesh Data**: `MESHDATA` version 41 provides variable-buffer submesh and group tables, alongside `CLUPSKME` (skinned/cloth metadata) and `BLSHAPES` blocks [knowledge/games/detroit-become-human/segs-data-container-mesh-animation-and-cloth-in-blender.md:53-56].

Sources: `knowledge/games/detroit-become-human/segs-data-container-mesh-animation-and-cloth-in-blender.md:20-85`

### Starfield Animation and Havok Physics
Starfield separates animation and physics pipelines [knowledge/games/starfield/starfield-animation-af-rig-and-havok-physics.md:25-27]:
- **Animation**: Uses Bethesda-custom `.af` (animation) and `.rig` (skeleton) formats parsed via the `CALUMI.Animation` DLL and `sf_animation_io` Blender addon [knowledge/games/starfield/starfield-animation-af-rig-and-havok-physics.md:31-34].
- **Physics**: Retains Havok physics via the **Havok 2019.02** chunked packfile format (`SDKV="20190200"`) with tag headers (`TAG0`, `SDKV`, `DATA`, `TYPE`, `INDX`, `PTCH`), parsed independently without requiring the full Havok SDK [knowledge/games/starfield/starfield-animation-af-rig-and-havok-physics.md:34-44].

Sources: `knowledge/games/starfield/starfield-animation-af-rig-and-havok-physics.md:21-86`

---

## 5. Advanced Runtime Integration and Multiplayer Synchronization

### Protected IL2CPP Unthunking (Etrian Odyssey HD Series)
Running BepInEx on Denuvo-protected Unity IL2CPP binaries requires bypassing obfuscated export stubs [knowledge/games/etrian-odyssey-2-hd/etria-inside-eo2-bepinex-protected-il2cpp.md:26-30, 46-51]:
- **Unthunking Stubs**: `Il2CppInterop` helper routines must recognize and unwrap specific stub patterns (`E8 rel32 E9 rel32` or `E9 rel32 CC`) to resolve real function pointers without stripping the protection layer [knowledge/games/etrian-odyssey-2-hd/etria-inside-eo2-bepinex-protected-il2cpp.md:70-73].
- **Addressables Cross-Loading**: Guest catalogs (`catalog.json`) are loaded by rewriting runtime paths to absolute local directories and registering temporary resource locators [knowledge/games/etrian-odyssey-2-hd/etria-inside-eo2-bepinex-protected-il2cpp.md:76-79].

Sources: `knowledge/games/etrian-odyssey-2-hd/etria-inside-eo2-bepinex-protected-il2cpp.md:20-98`

### Multiplayer Synchronization Models
Synchronizing foreign single-player games for co-op requires selecting a replication model based on determinism and authority [knowledge/techniques/how-multiplayer-mods-sync-the-world-ai-and-interactions.md:20-33]:
- **Deterministic Lockstep**: Transmits inputs only between peers; requires bit-exact engine determinism [knowledge/techniques/how-multiplayer-mods-sync-the-world-ai-and-interactions.md:55-57].
- **State Transfer & Client-Server**: Server owns the simulation and broadcasts state deltas. For co-op mods, a **distributed authority** model is standard: each client simulates their own character while the host manages world state (pickups, doors, global flags) [knowledge/techniques/how-multiplayer-mods-sync-the-world-ai-and-interactions.md:70-78].
- **Prediction and Reconciliation**: Clients apply inputs locally immediately (client-side prediction), buffer unacked inputs, and reconcile state upon receiving server snapshots by replaying post-ack inputs [knowledge/techniques/how-multiplayer-mods-sync-the-world-ai-and-interactions.md:105-110].

Sources: `knowledge/techniques/how-multiplayer-mods-sync-the-world-ai-and-interactions.md:1-116`

---

# Page: Game Notes by Engine and Route

# Game Notes by Engine and Route

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [knowledge/games/assassin-s-creed-iv-black-flag/coop-ghost-avatar.md](knowledge/games/assassin-s-creed-iv-black-flag/coop-ghost-avatar.md)
- [knowledge/games/assassin-s-creed-iv-black-flag/coop-two-player-udp-bind-in-the-live-game.md](knowledge/games/assassin-s-creed-iv-black-flag/coop-two-player-udp-bind-in-the-live-game.md)
- [knowledge/games/assassin-s-creed-iv-black-flag/reading-the-player-s-world-transform-and-body-position-in-ac.md](knowledge/games/assassin-s-creed-iv-black-flag/reading-the-player-s-world-transform-and-body-position-in-ac.md)
- [knowledge/games/assassin-s-creed-iv-black-flag/spawning-a-new-character-in-ac4-black-flag-single-player-dea.md](knowledge/games/assassin-s-creed-iv-black-flag/spawning-a-new-character-in-ac4-black-flag-single-player-dea.md)
- [knowledge/games/assassin-s-creed-iv-black-flag/spawning-a-real-second-player-in-ac4-black-flag-the-working-.md](knowledge/games/assassin-s-creed-iv-black-flag/spawning-a-real-second-player-in-ac4-black-flag-the-working-.md)
- [knowledge/games/assassin-s-creed/community-modding-toolkit-and-prior-art-across-the-assassin-.md](knowledge/games/assassin-s-creed/community-modding-toolkit-and-prior-art-across-the-assassin-.md)
- [knowledge/games/baldur-s-gate-3/act-2-load-hang-one-bad-level-layer.md](knowledge/games/baldur-s-gate-3/act-2-load-hang-one-bad-level-layer.md)
- [knowledge/games/baldur-s-gate-3/clothing-sorter-generated-wardrobe-by-body-type.md](knowledge/games/baldur-s-gate-3/clothing-sorter-generated-wardrobe-by-body-type.md)
- [knowledge/games/baldur-s-gate-3/custom-outfits-visuals-materials-cloth-icons.md](knowledge/games/baldur-s-gate-3/custom-outfits-visuals-materials-cloth-icons.md)
- [knowledge/games/baldur-s-gate-3/gameplay-and-compatibility-patches-stats-osiris.md](knowledge/games/baldur-s-gate-3/gameplay-and-compatibility-patches-stats-osiris.md)
- [knowledge/games/baldur-s-gate-3/managing-a-500-mod-load-order-by-hand.md](knowledge/games/baldur-s-gate-3/managing-a-500-mod-load-order-by-hand.md)
- [knowledge/games/baldur-s-gate-3/weapons-skyrim-dagger-port-sheath-bone-visible-shields.md](knowledge/games/baldur-s-gate-3/weapons-skyrim-dagger-port-sheath-bone-visible-shields.md)
- [knowledge/games/mount-and-blade-ii-bannerlord/bannerlord-borderlands-2-total-conversion.md](knowledge/games/mount-and-blade-ii-bannerlord/bannerlord-borderlands-2-total-conversion.md)
- [knowledge/games/project-zomboid/b42-creatures-dressed-zombies-ports-and-npc-frameworks.md](knowledge/games/project-zomboid/b42-creatures-dressed-zombies-ports-and-npc-frameworks.md)
- [knowledge/games/project-zomboid/b42-data-scripts-entities-skills-traits-media-files.md](knowledge/games/project-zomboid/b42-data-scripts-entities-skills-traits-media-files.md)
- [knowledge/games/project-zomboid/b42-java-surface-lua-callable-api-and-engine-internals.md](knowledge/games/project-zomboid/b42-java-surface-lua-callable-api-and-engine-internals.md)
- [knowledge/games/project-zomboid/b42-modding-orientation-layout-lua-runtime-tooling-interop-ui.md](knowledge/games/project-zomboid/b42-modding-orientation-layout-lua-runtime-tooling-interop-ui.md)
- [knowledge/games/project-zomboid/b42-multiplayer-internals-packets-gameserver-sync.md](knowledge/games/project-zomboid/b42-multiplayer-internals-packets-gameserver-sync.md)
- [knowledge/games/project-zomboid/b42-world-loot-stories-zones-tiles-maps-worldgen.md](knowledge/games/project-zomboid/b42-world-loot-stories-zones-tiles-maps-worldgen.md)
- [knowledge/games/test-drive-unlimited-2/tdu2-archive-and-container-formats.md](knowledge/games/test-drive-unlimited-2/tdu2-archive-and-container-formats.md)
- [knowledge/games/warhammer-40-000-space-marine-2/sm2-missions-scenarios-faction-swaps-and-esd-spawning.md](knowledge/games/warhammer-40-000-space-marine-2/sm2-missions-scenarios-faction-swaps-and-esd-spawning.md)
- [knowledge/games/warhammer-40-000-space-marine-2/sm2-modding-foundations-paks-tools-and-crash-triage.md](knowledge/games/warhammer-40-000-space-marine-2/sm2-modding-foundations-paks-tools-and-crash-triage.md)
- [knowledge/games/warhammer-40-000-space-marine-2/sm2-models-tpl-format-modelconverter-and-textures.md](knowledge/games/warhammer-40-000-space-marine-2/sm2-models-tpl-format-modelconverter-and-textures.md)
- [knowledge/games/warhammer-40-000-space-marine-2/sm2-new-enemies-npc-classes-and-morpheme-animation.md](knowledge/games/warhammer-40-000-space-marine-2/sm2-new-enemies-npc-classes-and-morpheme-animation.md)
- [knowledge/games/warhammer-40-000-space-marine-2/sm2-new-playable-class-on-character-mod-slot.md](knowledge/games/warhammer-40-000-space-marine-2/sm2-new-playable-class-on-character-mod-slot.md)
- [knowledge/games/warhammer-40-000-space-marine-2/sm2-voices-talkers-and-wwise-audio.md](knowledge/games/warhammer-40-000-space-marine-2/sm2-voices-talkers-and-wwise-audio.md)
- [knowledge/games/warhammer-40-000-space-marine-2/sm2-weapons-skins-reloads-perks-vfx-and-sounds.md](knowledge/games/warhammer-40-000-space-marine-2/sm2-weapons-skins-reloads-perks-vfx-and-sounds.md)
- [knowledge/games/world-of-warcraft/addon-development-335a.md](knowledge/games/world-of-warcraft/addon-development-335a.md)
- [knowledge/games/world-of-warcraft/azerothcore-custom-modules.md](knowledge/games/world-of-warcraft/azerothcore-custom-modules.md)
- [knowledge/games/world-of-warcraft/azerothcore-playerbots-server-ops.md](knowledge/games/world-of-warcraft/azerothcore-playerbots-server-ops.md)
- [knowledge/games/world-of-warcraft/bwl-pulled-through-the-floor-hit-sphere-los.md](knowledge/games/world-of-warcraft/bwl-pulled-through-the-floor-hit-sphere-los.md)
- [knowledge/games/world-of-warcraft/item-physics-and-capes.md](knowledge/games/world-of-warcraft/item-physics-and-capes.md)
- [knowledge/games/world-of-warcraft/per-item-skinned-addons-dll.md](knowledge/games/world-of-warcraft/per-item-skinned-addons-dll.md)
- [knowledge/games/world-of-warcraft/playerbots-raid-tactics.md](knowledge/games/world-of-warcraft/playerbots-raid-tactics.md)
- [knowledge/techniques/bannerlord-combat-damage-and-guns.md](knowledge/techniques/bannerlord-combat-damage-and-guns.md)
- [knowledge/techniques/bannerlord-custom-races-and-creatures.md](knowledge/techniques/bannerlord-custom-races-and-creatures.md)
- [knowledge/techniques/bannerlord-native-crashes-and-hangs.md](knowledge/techniques/bannerlord-native-crashes-and-hangs.md)
- [knowledge/techniques/editor-free-bannerlord-assets.md](knowledge/techniques/editor-free-bannerlord-assets.md)
- [knowledge/techniques/ekey-tool-family-per-engine-archive-unpackers-and-packers.md](knowledge/techniques/ekey-tool-family-per-engine-archive-unpackers-and-packers.md)

</details>



## Purpose and Scope

This page summarizes technical highlights from the knowledge base (`knowledge/games/`) spanning over 90 game titles across diverse engines and modding routes. It codifies implementation details, reverse-engineered memory layouts, container formats, loader APIs, and network protocols for complex modifications—including Assassin's Creed IV cooperative synchronization [knowledge/games/assassin-s-creed-iv-black-flag/coop-ghost-avatar.md:1-115](), Mount & Blade II offline asset generation [knowledge/techniques/editor-free-bannerlord-assets.md:1-93](), Project Zomboid Build 42 Java architecture [knowledge/games/project-zomboid/b42-modding-orientation-layout-lua-runtime-tooling-interop-ui.md:1-104](), and Test Drive Unlimited 2 container unpacking [knowledge/games/test-drive-unlimited-2/tdu2-archive-and-container-formats.md:1-130]().

---

## Engine and Route Matrix

The universal-modder knowledge base classifies game modifications by engine architecture and integration route.

| Game Title | Engine | Route | Primary Tools & Frameworks | Key Artifacts |
| :--- | :--- | :--- | :--- | :--- |
| **Assassin's Creed IV: Black Flag** | AnvilNext (Native x86) | `native-hook` | Ultimate ASI Loader, Ghidra 12.1.4, SafetyHook | `dinput8.dll`, custom UDP pose packets [knowledge/games/assassin-s-creed-iv-black-flag/coop-ghost-avatar.md:1-60]() |
| **Mount & Blade II: Bannerlord** | TaleWorlds Native | `data` / `native-hook` | Python, Ghidra headless, Harmony | `.tpac` packages, `.rdc` caches [knowledge/techniques/editor-free-bannerlord-assets.md:1-93]() |
| **Project Zomboid (Build 42)** | Java (Kahlua) | `loader-api` | `javap`, ZomboidDecompiler, Lua runtime | `projectzomboid.jar`, `mod.info`, script blocks [knowledge/games/project-zomboid/b42-modding-orientation-layout-lua-runtime-tooling-interop-ui.md:1-104]() |
| **Test Drive Unlimited 2** | Eden Engine | `data` | TDU2.BIG.Tool, `tdumt2`, Python unpackers | `bigfile_EU_N.big`, `.map`, KNAB `.bnk` files [knowledge/games/test-drive-unlimited-2/tdu2-archive-and-container-formats.md:1-93]() |

Sources: 
- `knowledge/games/assassin-s-creed-iv-black-flag/coop-ghost-avatar.md:1-60`
- `knowledge/techniques/editor-free-bannerlord-assets.md:1-93`
- `knowledge/games/project-zomboid/b42-modding-orientation-layout-lua-runtime-tooling-interop-ui.md:1-104`
- `knowledge/games/test-drive-unlimited-2/tdu2-archive-and-container-formats.md:1-93`

---

## Native Hooks & Proxy DLLs: AnvilNext Architecture

Native engines like AnvilNext (used in *Assassin's Creed IV Black Flag* and *AC Rogue*) lack scripting sandboxes. Modifications rely on proxy DLLs (e.g., `dinput8.dll` via Ultimate ASI Loader) and mid-function instruction hooks using frameworks like SafetyHook [knowledge/games/assassin-s-creed-iv-black-flag/reading-the-player-s-world-transform-and-body-position-in-ac.md:30-47]().

### Camera Manager and Entity Transform Injection

To synchronize player avatars or inject peer entities in single-player memory, mods intercept the task-graph scheduler (`Ai::UpdateCamera`), traverse the camera manager global pointer, and manipulate the character world-transform matrix [knowledge/games/assassin-s-creed-iv-black-flag/coop-ghost-avatar.md:62-92](), [knowledge/games/assassin-s-creed-iv-black-flag/reading-the-player-s-world-transform-and-body-position-in-ac.md:48-66]().

```mermaid
graph TD
    subgraph "Native_Memory_Space"
        Mgr[ManagerGlobal_0x02ABE588] -->|Offset_0x4C| CamObj[CameraObject]
        CamObj -->|Offset_0x68| TargetBlock[CameraTargetBlock]
        TargetBlock -->|Offset_0x174| Provider[TargetProvider]
        Provider -->|Offset_0x10| Quat[Quaternion_Orientation]
        Provider -->|Offset_0x110| Feet[Feet_Position]
        
        EntityNode[EntityNode_vtable_0x1E4CE90] -->|Offset_0x10| Matrix4x4[WorldTransformMatrix]
        Matrix4x4 -->|Row_3_Offset_0x40| WorldPos[WorldPosition_XYZ]
    end
    
    subgraph "ASI_Plugin_Runtime"
        Hook[AiUpdateCamera_MidHook] -->|Reads| Provider
        Hook -->|Overwrites| WorldPos
    end

    Sources: "knowledge/games/assassin-s-creed-iv-black-flag/coop-ghost-avatar.md:62-92" "knowledge/games/assassin-s-creed-iv-black-flag/reading-the-player-s-world-transform-and-body-position-in-ac.md:48-66"
```

### Key Technical Findings in AnvilNext
- **Class Registry RTTI:** Vtables point to class descriptors at `vt+0x14`, containing the class name, size, and factory thunk [knowledge/games/assassin-s-creed-iv-black-flag/spawning-a-new-character-in-ac4-black-flag-single-player-dea.md:75-87]().
- **Avatar Hijacking vs Spawning:** Direct spawning of arbitrary characters fails due to unpopulated visual streaming lists (`EntityBuilder`). Hijacking existing crowd entities (`Entity` class size `0x100`, vtable `0x01E4CE90`) by rewriting matrix row 3 each frame allows real-time avatar driving via peer-to-peer UDP packets [knowledge/games/assassin-s-creed-iv-black-flag/coop-ghost-avatar.md:41-60]().

Sources:
- `knowledge/games/assassin-s-creed-iv-black-flag/coop-ghost-avatar.md:41-92`
- `knowledge/games/assassin-s-creed-iv-black-flag/spawning-a-new-character-in-ac4-black-flag-single-player-dea.md:75-87`
- `knowledge/games/assassin-s-creed-iv-black-flag/reading-the-player-s-world-transform-and-body-position-in-ac.md:48-66`

---

## Loader APIs & Java Scripting: Project Zomboid Build 42 Architecture

Project Zomboid Build 42 operates on an unobfuscated Java codebase executing scripts through the Kahlua Lua runtime [knowledge/games/project-zomboid/b42-modding-orientation-layout-lua-runtime-tooling-interop-ui.md:40-56](). Modders interact entirely via the exposed Java-to-Lua bridge (`IsoGameCharacter`, `IsoZombie`, `IsoGridSquare`) without modifying core engine binaries [knowledge/games/project-zomboid/b42-java-surface-lua-callable-api-and-engine-internals.md:50-95]().

### Multiplayer Synchronization and Entity Flow

State changes must respect client-server boundaries, utilizing engine-level network verbs and command routing (`sendClientCommand`, `sendServerCommand`) [knowledge/games/project-zomboid/b42-multiplayer-internals-packets-gameserver-sync.md:50-78]().

```mermaid
graph TD
    subgraph "Client_Lua_Space"
        UI[ISUIContext] -->|sendClientCommand| ClientNet[GameClient]
        ClientNet -->|Packet_Layer| ServerNet[GameServer]
    end

    subgraph "Server_Java_Space"
        ServerNet -->|OnClientCommand| Handler[ServerCommandDispatcher]
        Handler -->|Modifies| ServerState[IsoGridSquare / IsoZombie]
        ServerState -->|sendServerCommand| Broadcast[ClientSync]
    end

    subgraph "Presentation_Layer"
        Broadcast -->|OnServerCommand| LocalRender[ClientAnimAndAudio]
    end

    Sources: "knowledge/games/project-zomboid/b42-multiplayer-internals-packets-gameserver-sync.md:50-78"
```

### Core API Boundaries
- **Character Methods:** `IsoZombie` and `IsoPlayer` inherit from `IsoGameCharacter`, exposing reflection-mapped methods such as `dressInPersistentOutfit()`, `setVariable()`, and `Hit()` [knowledge/games/project-zomboid/b42-java-surface-lua-callable-api-and-engine-internals.md:52-78]().
- **World Interaction:** Squares (`IsoGridSquare`) manage tile modifications via `AddTileObject()` and MP synchronization via `transmitAddObjectToSquare()` [knowledge/games/project-zomboid/b42-java-surface-lua-callable-api-and-engine-internals.md:89-94]().

Sources:
- `knowledge/games/project-zomboid/b42-modding-orientation-layout-lua-runtime-tooling-interop-ui.md:40-56`
- `knowledge/games/project-zomboid/b42-java-surface-lua-callable-api-and-engine-internals.md:50-95`
- `knowledge/games/project-zomboid/b42-multiplayer-internals-packets-gameserver-sync.md:50-78`

---

## Data & Asset Formats: Bannerlord & TDU2 Containers

Data-driven route modifications require parsing proprietary container formats, asset packages, and index structures offline.

### Mount & Blade II: Bannerlord `.tpac` and `.rdc` Packages
The engine consumes package archives (`.tpac`) and runtime caches (`.rdc`) without requiring the TaleWorlds Editor [knowledge/techniques/editor-free-bannerlord-assets.md:60-64](). 
- **Container Structure:** Magic `TPAC`, version 2, package GUID, item count, followed by records containing type GUIDs, item identifiers, flags, ASCII names, and xxHash64 payloads [knowledge/techniques/editor-free-bannerlord-assets.md:90-95]().
- **Compression:** Custom pure-Python implementations handle LZ4 compression and block texture formatting (BC1, BC3, BC7) [knowledge/techniques/editor-free-bannerlord-assets.md:48-50]().

### Test Drive Unlimited 2: `.BIG` and `.bnk` Containers
Eden Engine packs assets into multi-gigabyte `.BIG` archives indexed by sidecar `.map` files (structured as `XMBF` containers with CRC64 name hashes and XOR-obfuscated payloads using key `D7 A8 E2 D4`) [knowledge/games/test-drive-unlimited-2/tdu2-archive-and-container-formats.md:60-96]().
- **KNAB Banks:** `.bnk` files are structured hierarchies starting with the `KNAB` magic tag, followed by size-section addresses, type mappings, and packed file trees [knowledge/games/test-drive-unlimited-2/tdu2-archive-and-container-formats.md:98-130]().

Sources:
- `knowledge/techniques/editor-free-bannerlord-assets.md:48-95`
- `knowledge/games/test-drive-unlimited-2/tdu2-archive-and-container-formats.md:60-130`

---

Sources:
- `knowledge/games/assassin-s-creed-iv-black-flag/coop-ghost-avatar.md`
- `knowledge/techniques/editor-free-bannerlord-assets.md`
- `knowledge/games/assassin-s-creed-iv-black-flag/spawning-a-new-character-in-ac4-black-flag-single-player-dea.md`
- `knowledge/games/test-drive-unlimited-2/tdu2-archive-and-container-formats.md`
- `knowledge/games/assassin-s-creed/community-modding-toolkit-and-prior-art-across-the-assassin-.md`
- `knowledge/games/assassin-s-creed-iv-black-flag/reading-the-player-s-world-transform-and-body-position-in-ac.md`
- `knowledge/games/project-zomboid/b42-creatures-dressed-zombies-ports-and-npc-frameworks.md`
- `knowledge/games/project-zomboid/b42-multiplayer-internals-packets-gameserver-sync.md`
- `knowledge/games/project-zomboid/b42-java-surface-lua-callable-api-and-engine-internals.md`
- `knowledge/games/project-zomboid/b42-world-loot-stories-zones-tiles-maps-worldgen.md`
- `knowledge/games/project-zomboid/b42-modding-orientation-layout-lua-runtime-tooling-interop-ui.md`
- `knowledge/games/project-zomboid/b42-data-scripts-entities-skills-traits-media-files.md`

---

# Page: Worked Examples

# Worked Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/fal-assets/SKILL.md](.agents/skills/fal-assets/SKILL.md)
- [.claude/skills/fal-assets/SKILL.md](.claude/skills/fal-assets/SKILL.md)
- [.codex/config.toml](.codex/config.toml)
- [CLAUDE.md](CLAUDE.md)
- [SECURITY.md](SECURITY.md)
- [examples/aoe2-de-civ/README.md](examples/aoe2-de-civ/README.md)
- [examples/aoe2-de-civ/assets/gen.sh](examples/aoe2-de-civ/assets/gen.sh)
- [examples/mindustry-homing/LICENSE](examples/mindustry-homing/LICENSE)
- [examples/mindustry-homing/README.md](examples/mindustry-homing/README.md)
- [examples/mindustry-homing/content/blocks/baseline.json](examples/mindustry-homing/content/blocks/baseline.json)
- [examples/mindustry-homing/content/blocks/homing.json](examples/mindustry-homing/content/blocks/homing.json)
- [examples/mindustry-homing/evidence/mindustry-verification.json](examples/mindustry-homing/evidence/mindustry-verification.json)
- [examples/mindustry-homing/mod.json](examples/mindustry-homing/mod.json)
- [examples/mindustry-homing/scripts/main.js](examples/mindustry-homing/scripts/main.js)
- [examples/mindustry-homing/sprites/baseline.png](examples/mindustry-homing/sprites/baseline.png)
- [examples/mindustry-homing/sprites/homing.png](examples/mindustry-homing/sprites/homing.png)
- [examples/terraria-tmodloader/README.md](examples/terraria-tmodloader/README.md)
- [examples/terraria-tmodloader/assets/make_art.sh](examples/terraria-tmodloader/assets/make_art.sh)
- [knowledge/games/mindustry/mindustry-160-7-a-reproducible-json-and-javascript-homing-la.md](knowledge/games/mindustry/mindustry-160-7-a-reproducible-json-and-javascript-homing-la.md)

</details>



This section introduces the example mods shipped with the **universal-modder** system. Each example demonstrates a practical application of the modding tools, skills, asset pipelines, and build workflows encapsulated by the repo and its CLI. These examples serve as templates and showcase the versatility of the platform across different games and engines.

This page is a parent overview, providing high-level summaries and links to dedicated child pages where implementation details, code walkthroughs, and development guidance for each mod can be found.

---

## 6.1 Terraria tModLoader — Fal Arsenal

The **Fal Arsenal** mod is a C# mod for Terraria built on the `tModLoader` framework [examples/terraria-tmodloader/README.md:1-5]. It features new weapons, enemies, and a boss fight centered on the "Drone Mothership" [examples/terraria-tmodloader/README.md:3]. The mod leverages automatic sprite generation via the `fal` tool, integrating procedurally generated graphics with assets located in the mod's `assets` and `reference` folders [examples/terraria-tmodloader/README.md:3-7].

Highlights:
- Complex enemy AI and boss behavior scripted in C#.
- Sprites dynamically created with the `fal` generative art pipeline, ensuring a cohesive visual style [examples/terraria-tmodloader/README.md:3-4].
- Integration with `tModLoader`'s asset management and mod packaging system [examples/terraria-tmodloader/README.md:39-47].

For a detailed exploration of the mod's architecture, key classes, sprite generation workflow, and asset organization, see the child page **[Terraria tModLoader — Fal Arsenal](#6.1)**.

Sources:
- `examples/terraria-tmodloader/README.md:1-47`

---

## 6.2 Age of Empires II DE — San Franciscans Civilization

This example mod creates a full new civilization, the **San Franciscans**, for *Age of Empires II: Definitive Edition* [examples/aoe2-de-civ/README.md:1-5]. It combines a data-driven approach built on the decompiled game's data and the Python `genieutils` library with an advanced 3D model rendering pipeline [examples/aoe2-de-civ/README.md:18-37]:

- **3D → 16 Heading Sprite Rendering**: 3D models are textured and rendered in Blender via `um render3d` to produce unit animations with 16 directional headings and shadow passes [examples/aoe2-de-civ/README.md:25-28].
- A reverse-engineered `.sld` sprite format reader/writer (`sld.py`) converts PNG frame sequences into the game's native sprite sheets [examples/aoe2-de-civ/README.md:28-30].
- The Python mod builder scripts (`civ.py`, `build_mod.py`, `make_scenario.py`, `make_wonder.py`) configure civilization properties, technologies, units, and wonders, assembling the Data Mod package [examples/aoe2-de-civ/README.md:30-34].
- Automated asset generation begins with `fal` prompts and textures (`assets/gen.sh`) progressing through rendering and sprite packing [examples/aoe2-de-civ/README.md:20-31].

This mod fully replaces the Burgundians civ slot without altering the stock game unless selected [examples/aoe2-de-civ/README.md:15-17]. It demonstrates mod creation from concept art, model generation, sprite production, to in-game integration and scripted scenario deployment [examples/aoe2-de-civ/README.md:18-37].

Build workflows, file structure, deployment instructions, and how to create your own civ starting from this template are fully documented in **[Age of Empires II DE — San Franciscans Civ](#6.2)**.

Sources:
- `examples/aoe2-de-civ/README.md:1-56`

---

## 6.3 Minecraft × GTA V Passthrough Mashup Mod

This advanced mod represents a mashup of **Minecraft Java Edition** and **GTA V story mode**, merging the two game worlds at a technical and gameplay level:

- **Fabric Client Mod for Minecraft**: Java code running under Fabric manages Minecraft's camera, world blocks, frame export with color+depth, player sync, and event forwarding.
- **GTA V Native Plugin** (`MCPassthrough.asi`): a C++ ScriptHookV script communicating bi-directionally via WebSocket with Minecraft, handling ground collision for Minecraft barrier blocks, camera sharing, input forwarding, and event mapping.
- **ReShade Add-on for compositing**: The plugin uses a ReShade effect (`MCPassthrough.fx`) to overlay Minecraft's rendered frames into GTA V, applying depth tests, reprojection, relighting, and visual effects.
- **Host Python Bridge and Test Harness**: Python scripts provide control interfaces, frame handling, and testing tools without GTA running, facilitating development and debugging.

This example illustrates deep integration across engines with synchronized states, rendering pipelines, and input systems. It also exemplifies use of shared memory, WebSocket communications, and native code for mod interoperability.

For the system architecture, build details, source file roles, and deployment instructions, refer to **[Minecraft × GTA V Passthrough](#6.3)**.

Sources:
- `SECURITY.md:17-20`

---

## 6.4 Shadow of War — Offline Mode

This example demonstrates how to create an offline proxy mode for *Middle-earth: Shadow of War* using a custom `winhttp.dll` proxy. It hooks WinHttp export functions, implements the AGB binary wire codec, and supplies a local web responder that emulates WB Play authentication, player garrisons, and wallet systems. Build and installation scripts (`install.ps1`, `build.cmd`) automate deployment.

For details, see **[Shadow of War — Offline Mode](#6.4)**.

Sources:
- Wiki Table of Contents (Section 6.4)

---

## 6.5 Smaller Examples: Mindustry, Outer Wilds, Cities: Skylines

A collection of lightweight or specialized prototype mods:
- `examples/mindustry-homing`: A JSON and JavaScript mod for Mindustry 160.7 featuring a controlled homing lab test configuration [examples/mindustry-homing/README.md:1-6].
- `outer-wilds-portal-gun`: A native code prototype for Outer Wilds implementing portal mechanics.
- `cities-skylines-city-dashboard`: A mod paired with an external web dashboard and tooling to monitor city statistics.

For details, see **[Smaller Examples: Mindustry, Outer Wilds, Cities: Skylines](#6.5)**.

Sources:
- `examples/mindustry-homing/README.md:1-17`

---

## System Architecture View

Below is a high-level architecture diagram mapping each example mod to its main code components and workflows spanning from natural language mod concepts to specific code entities across the repo:

```mermaid
flowchart TB
    subgraph "Natural Language Mod Examples"
        A1["Fal Arsenal: Terraria weapons, enemies, boss"/.explain/]
        A2["San Franciscans Civ: AoE2 DE new civ"/.explain/]
        A3["Minecraft × GTA V: Game mashup"/.explain/]
        A4["Shadow of War: Offline Mode"/.explain/]
        A5["Smaller Examples: Mindustry, Outer Wilds, Cities"/.explain/]
    end

    subgraph "Code Entity Space: Key Files and Components"
        F1["examples/terraria-tmodloader/FalArsenal/..."]
        F2["examples/aoe2-de-civ/civ.py build_mod.py make_sprites.py sld.py"]
        F3["examples/minecraft-gta5-passthrough/mc/ gta/ src/script.cpp host/cmd.py"]
        F4["examples/shadow-of-war-offline/ winhttp.dll proxy, install.ps1, build.cmd"]
        F5["examples/mindustry-homing/ mod.json, content/, scripts/main.js"]
    end

    A1 --> F1
    A2 --> F2
    A3 --> F3
    A4 --> F4
    A5 --> F5

    style A1 fill:#f8f,stroke:#333,stroke-width:1px
    style A2 fill:#8ff,stroke:#333,stroke-width:1px
    style A3 fill:#ff8,stroke:#333,stroke-width:1px
    style A4 fill:#aaf,stroke:#333,stroke-width:1px
    style A5 fill:#faa,stroke:#333,stroke-width:1px
```

Sources:  
- `examples/terraria-tmodloader/README.md:1-47`  
- `examples/aoe2-de-civ/README.md:42-56`  
- `examples/mindustry-homing/README.md:1-30`

---

## Concept to Code Mapping: Age of Empires II San Franciscans Civilization

This diagram connects the mod's core concepts with key code files and processes:

```mermaid
flowchart LR
    Concept[/"San Franciscans Civ: New Civ Concept"/]
    FalArt["fal: concept art & generation\n(assets/gen.sh)"]
    Model3D["3D Model Texturing & Rendering\n(GLB files, Blender via um render3d)"]
    SpriteFrames["Rendered Frames (PNGs)"]
    SpritePack[".sld sprite packing\n(using sld.py, make_sprites.py)"]
    DataMod["Data Mod Build (genieutils)\n(civ.py, build_mod.py)"]
    Install["Install in AoE2 DE Profile"]

    Concept --> FalArt --> Model3D --> SpriteFrames --> SpritePack --> DataMod --> Install
```

Sources: `examples/aoe2-de-civ/README.md:20-37`

---

## Concept to Code Mapping: Minecraft × GTA V Passthrough Integration

Breakdown of the major subsystems and their interconnections in code:

```mermaid
flowchart LR
    MCConcept["Minecraft Java + Fabric Client Mod"]
    MCCode["mc/ (HostLink, FrameExporter, SharedMemory, PlayerSync, Mixin set)"]

    GTAConcept["GTA V Story Mode with ScriptHookV & ReShade"]
    GTACode["gta/src/script.cpp (WebSocket)\ncompositor.cpp (ReShade add-on)\nMCPassthrough.fx"]

    PythonHost["Python Host Bridge & Tests"]
    HostCode["host/cmd.py, mcframe.py, fakehost.py, place_test.py, tnt_test.py"]

    MCConcept --> MCCode
    GTAConcept --> GTACode
    MCCode ---|WebSocket| GTACode
    HostCode --> PythonHost
```

Sources: Wiki Table of Contents (Section 6.3)

---

## Summary

These worked examples demonstrate:

| Example Mod                        | Language(s)       | Key Modding Aspects                                     | Platform / Engine          |
|----------------------------------|-------------------|--------------------------------------------------------|---------------------------|
| Fal Arsenal (Terraria)            | C#                | Custom mod code, sprite generation, boss AI            | Terraria (tModLoader)     |
| San Franciscans Civ (AoE2 DE)    | Python            | Data-driven civ mod, 3D model rendering, sprite packing| Age of Empires II DE      |
| Minecraft × GTA V Passthrough    | Java, C++, Python | Cross-game integration, native plugins, frame compositing| Minecraft & GTA V         |
| Shadow of War (Offline Mode)     | C++, PowerShell   | Proxy DLL hooks, wire codec emulation, offline auth    | Shadow of War             |
| Mindustry Homing Lab             | JSON, JavaScript  | JSON content definitions, deterministic scripted test  | Mindustry                 |

Each example is self-contained but shares modding principles, asset pipelines, and scripting concepts familiar across the universal-modder framework. Readers should consult the linked detailed child pages for source code analysis, build instructions, and development best practices.

---

For full technical details, code samples, build and install instructions, and usage notes, follow the links to the specific child pages:

- [Terraria tModLoader — Fal Arsenal](#6.1)
- [Age of Empires II DE — San Franciscans Civ](#6.2)
- [Minecraft × GTA V Passthrough](#6.3)
- [Shadow of War — Offline Mode](#6.4)
- [Smaller Examples: Mindustry, Outer Wilds, Cities: Skylines](#6.5)

---

# End of Worked Examples

Sources:  
- `examples/aoe2-de-civ/README.md:1-117`  
- `examples/terraria-tmodloader/README.md:1-120`  
- `examples/mindustry-homing/README.md:1-76`

---

# Page: Terraria tModLoader — Fal Arsenal

# Terraria tModLoader — Fal Arsenal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/fal-assets/SKILL.md](.agents/skills/fal-assets/SKILL.md)
- [.claude/skills/fal-assets/SKILL.md](.claude/skills/fal-assets/SKILL.md)
- [.codex/config.toml](.codex/config.toml)
- [CLAUDE.md](CLAUDE.md)
- [SECURITY.md](SECURITY.md)
- [examples/aoe2-de-civ/README.md](examples/aoe2-de-civ/README.md)
- [examples/aoe2-de-civ/assets/gen.sh](examples/aoe2-de-civ/assets/gen.sh)
- [examples/terraria-tmodloader/README.md](examples/terraria-tmodloader/README.md)
- [examples/terraria-tmodloader/assets/make_art.sh](examples/terraria-tmodloader/assets/make_art.sh)

</details>



This leaf page documents the **FalArsenal** mod for Terraria using tModLoader (`examples/terraria-tmodloader/`) [examples/terraria-tmodloader/README.md:1-8](). The mod is a C# tModLoader project that introduces custom weapons, enemies, and a multi-phase boss called the Drone Mothership, complete with fal-generated sprites and automated asset processing scripts [examples/terraria-tmodloader/README.md:1-35]().

---

## 1. Overview and Gameplay Content

FalArsenal expands vanilla Terraria (1.4.4 / tModLoader 2026.07) with high-tech weaponry, custom adversary entities, and an advanced boss encounter [examples/terraria-tmodloader/README.md:1-8](). 

### Weapons
- **Homing Missile Launcher**: Fires missiles that steer toward the nearest enemy, deal splash damage, and carve small craters [examples/terraria-tmodloader/README.md:9-11]().
- **Tactical Nuke**: Drops a warhead 60 tiles ahead, vaporizing terrain and entities within ~50 tiles, triggering screen flashes and camera pans [examples/terraria-tmodloader/README.md:12-16]().
- **Tesla Rifle**: Hitscan chain lightning weapon targeting the first enemy within 30 degrees and jumping to 4 additional targets [examples/terraria-tmodloader/README.md:15-18]().
- **Singularity Launcher**: Deploys an orb generating a black hole for 2.5 seconds, pulling in enemies and items before an implosion [examples/terraria-tmodloader/README.md:17-21]().
- **Orbital Strike**: Designates a target area near the cursor for a sky beam that sweeps across targets and locks down the Drone Mothership [examples/terraria-tmodloader/README.md:19-24]().

### Enemies and Bosses
- **Scrap Drone**: Circling aerial enemy that strafes players with lasers [examples/terraria-tmodloader/README.md:23-26]().
- **Neon Slime**: Surface-spawning daytime slime utilizing vanilla slime AI [examples/terraria-tmodloader/README.md:25-27]().
- **Mech Walker**: Bipedal walking unit that navigates steps and gaps [examples/terraria-tmodloader/README.md:26-28]().
- **Drone Mothership (Boss)**: Features 5,200 life, multi-phase AI (circling/launching drones in Phase 1, dashing and firing homing rockets below 50% health), vanilla boss bar integration, and standard boss drops [examples/terraria-tmodloader/README.md:28-34]().

```mermaid
graph TD
    "PlayerWeapons" -->|"ModItem Subclasses"| A["HomingMissileLauncher.cs"]
    "PlayerWeapons" -->|"ModItem Subclasses"| B["TeslaRifle.cs"]
    "PlayerWeapons" -->|"ModItem Subclasses"| C["TacticalNuke.cs"]
    "Enemies" -->|"ModNPC Subclasses"| D["ScrapDrone.cs"]
    "Enemies" -->|"ModNPC Subclasses"| E["NeonSlime.cs"]
    "Boss" -->|"ModNPC Multi-Phase"| F["DroneMothershipBoss.cs"]
```
Sources: [examples/terraria-tmodloader/README.md:1-35]()

---

## 2. Asset Pipeline and Fal Sprite Generation

The mod's art assets are managed and regenerated via `examples/terraria-tmodloader/assets/make_art.sh` [examples/terraria-tmodloader/README.md:80-85](). The workflow leverages fal (`fal-ai/flux/dev`) to render raw concept sprites against flat white backgrounds, which are subsequently sliced, rotated, and framed using the `um sprite` command group [examples/terraria-tmodloader/assets/make_art.sh:31-100]().

```mermaid
graph TD
    A["fal-ai/flux/dev"] -->|"Raw Art 1024x1024"| B["assets/gen/<name>.png"]
    B --> C["um sprite cutout"]
    C --> D["um sprite rotate / fit / frames"]
    D --> E["FalArsenal/Assets/<SpriteName>.png"]
```
Sources: [examples/terraria-tmodloader/README.md:78-115](), [examples/terraria-tmodloader/assets/make_art.sh:29-100]()

---

## 3. Build and Installation

The mod can be built and deployed into tModLoader's development directories either via in-game menus or command-line .NET tooling [examples/terraria-tmodloader/README.md:37-60]().

```bash
# Inside the ModSources/FalArsenal directory or via tModLoader build target
dotnet build
dotnet build -p:TmlInstallDir="<tModLoader install folder>"
```
Sources: [examples/terraria-tmodloader/README.md:37-64]()

---

## Sources
- [examples/terraria-tmodloader/README.md:1-175]()
- [examples/terraria-tmodloader/assets/make_art.sh:1-139]()

---

# Page: Age of Empires II DE — San Franciscans Civ

# Age of Empires II DE — San Franciscans Civ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/fal-assets/SKILL.md](.agents/skills/fal-assets/SKILL.md)
- [.claude/skills/fal-assets/SKILL.md](.claude/skills/fal-assets/SKILL.md)
- [.codex/config.toml](.codex/config.toml)
- [CLAUDE.md](CLAUDE.md)
- [SECURITY.md](SECURITY.md)
- [examples/aoe2-de-civ/README.md](examples/aoe2-de-civ/README.md)
- [examples/aoe2-de-civ/assets/gen.sh](examples/aoe2-de-civ/assets/gen.sh)
- [examples/terraria-tmodloader/README.md](examples/terraria-tmodloader/README.md)
- [examples/terraria-tmodloader/assets/make_art.sh](examples/terraria-tmodloader/assets/make_art.sh)

</details>



This page documents the implementation and data flow of the **San Franciscans Civilization mod** for *Age of Empires II: Definitive Edition (AoE2 DE)* provided in the `examples/aoe2-de-civ` folder of the universal-modder repository. It covers the core Python modules involved:

- `civ.py`: defines the civ, units, techs, art references, and bonuses as data [examples/aoe2-de-civ/civ.py:1-103]().
- `build_mod.py`: generates the complete genieutils data mod from civ data and sprite files [examples/aoe2-de-civ/build_mod.py:1-141]().
- `make_scenario.py`: builds test and demo AoE2 scenarios featuring the civ [examples/aoe2-de-civ/make_scenario.py:1-152]().
- `make_wonder.py`: builds the wonder sprite from a fal-generated image [examples/aoe2-de-civ/make_wonder.py:1-88]().
- `make_sprites.py`: converts 3D rendered GLB models into the game's 16-heading `.sld` sprite format [examples/aoe2-de-civ/make_sprites.py:1-135]().
- `aoe2paths.py`: filesystem paths to the game install, player profile, and asset folders [examples/aoe2-de-civ/aoe2paths.py:1-124]().
- `sld.py`: reverse-engineered reader and writer for AoE2 DE's proprietary sprite `.sld` format [examples/aoe2-de-civ/sld.py:1-138]().

Additionally, the process uses fal-generated concept art and 3D models, rendered via `um render3d`, which is then baked into `.sld` sprites for AoE2. This mod demonstrates a full cycle from AI-assisted art generation to playable data content in the game [examples/aoe2-de-civ/README.md:1-117]().

Sources:  
`examples/aoe2-de-civ/README.md:1-117`  
`examples/aoe2-de-civ/civ.py:1-103`  
`examples/aoe2-de-civ/build_mod.py:1-141`  
`examples/aoe2-de-civ/make_sprites.py:1-135`  
`examples/aoe2-de-civ/make_wonder.py:1-89`  
`examples/aoe2-de-civ/make_scenario.py:1-152`  
`examples/aoe2-de-civ/aoe2paths.py:1-125`  
`examples/aoe2-de-civ/sld.py:1-138`  

---

## 1. Overview and Purpose

The San Franciscans civ is a full data mod that replaces the Burgundians slot, introducing new unique units (Robotaxi and Delivery Drone), a wonder (Transamerica Pyramid), bonuses, and unique technologies [examples/aoe2-de-civ/README.md:1-37](). The civ data is defined as Python data structures, then compiled into the game's `.dat` mod format with graphics and scenario files installed in the player's profile mod folder [examples/aoe2-de-civ/README.md:1-37]().

The mod pipeline flows as follows:
- Generate concept art images and 3D models via fal [examples/aoe2-de-civ/README.md:20-25]() (`assets/gen.sh`).
- Render the 3D models at 16 headings with animations into frame PNGs (`make_sprites.py`) [examples/aoe2-de-civ/README.md:26-28]().
- Pack PNG frames into `.sld` sprite files using `make_sprites.py` and `sld.py` [examples/aoe2-de-civ/README.md:29-30]().
- Generate the wonder sprite from fal-generated paintings via `make_wonder.py` [examples/aoe2-de-civ/README.md:39-40]().
- Build the data mod `.dat`, JSON, icons, and tech tree structures from `civ.py` using `build_mod.py` [examples/aoe2-de-civ/README.md:31-33]().
- Generate test/demo scenarios with `make_scenario.py` [examples/aoe2-de-civ/README.md:50-51]().
- Install the mod directly into the profile mod directory [examples/aoe2-de-civ/README.md:34-37]().

Sources:  
`examples/aoe2-de-civ/README.md:1-117`  
`examples/aoe2-de-civ/assets/gen.sh:1-60`  

---

## 2. civ.py — Civilization Data Definition

The `civ.py` file statically defines the San Franciscans civilization data [examples/aoe2-de-civ/civ.py:1-103]():
- Constants like `MOD_NAME`, `SLOT` (36, Burgundians slot), and `BASE_CIV` (1, Britons base tech tree/architecture).
- Civ metadata: `NAME`, `NAME_STRING` (string table IDs), and textual descriptions.
- Civ bonuses and team bonuses encoded as effect command tuples with human-readable description strings.
- Units structured as dictionaries: the first defines the unique Robotaxi unit, followed by units like the Delivery Drone.
  - Each unit specifies a template unit to copy base stats and animations from [examples/aoe2-de-civ/README.md:97-99]().
  - Custom attributes including hit points, speed, line-of-sight, attack, armor, cost, training building, and icons.
  - Render parameters pointing to the linked fal-generated GLB 3D model, canvas size, and forward heading yaw.
  - Animation mappings for idle, walk, attack, and death states, including frame counts, durations, and specific motion parameters (bob, lunge, burn).
- Unique technologies cloned and adapted from the base civ with distinct effect commands and language IDs.

```python
# snippet from civ.py - Unit definition example
UNITS = [
  dict(key="robotaxi", id="ROBO", internal="SF_ROBOTAXI", name="Robotaxi", string=5817,
       template=38,  # Knight
       hp=115, speed=1.6, los=5, attack=11, melee_armour=1, pierce_armour=3,
       cost=[(0, 60), (3, 65)], train=dict(building=82, time=18, button=1, hotkey=16101),
       panel_icon=73, menu_icon=950, menu_art="icon_robotaxi",
       sprite="u_sf_robotaxi",
       render=dict(glb="assets/gen/robotaxi.glb", length=80, forward_yaw=-90, canvas=200, samples=40),
       anims={
           "idleA": dict(frames=10, duration=0.1, motion="bob", amp=0.3),
           "walkA": dict(frames=12, duration=0.05, motion="walk"),
           "attackA": dict(frames=16, duration=0.06, motion="lunge", dist=14),
           "deathA": dict(frames=20, duration=0.06, motion="die", roll=85, burn=True),
           "decayA": dict(frames=1, duration=0.1, motion="wreck", roll=85, burn=True),
       }),
  ...
]
```

Sources:  
`examples/aoe2-de-civ/civ.py:1-103`  
`examples/aoe2-de-civ/README.md:97-116`  

---

## 3. build_mod.py — GenieUtils Data Mod Builder

`build_mod.py` handles the compilation of the civilization data into a functional AoE2 data mod (`.dat`) [examples/aoe2-de-civ/build_mod.py:1-141]().

Key mechanisms:
- Utilizes `genieutils` to parse, modify, and serialize base game `.dat` files.
- Defines core helper functions:
  - `add_graphic`: duplicates template graphics, registering new `.sld` file bindings and frame dimensions [examples/aoe2-de-civ/build_mod.py:1-141]().
  - `add_effect`: injects new modification effect entries [examples/aoe2-de-civ/build_mod.py:1-141]().
  - `add_tech`: creates custom technology definitions mapping to specific localization strings [examples/aoe2-de-civ/build_mod.py:1-141]().
- Handles unit cloning, replacing default templates with custom stats, and registering `.sld` graphics mappings.
- Supports the `--install` flag to copy the output package into the local player profile mod directory [examples/aoe2-de-civ/README.md:68-71]().

Title: Build Mod Pipeline to Code Entity Mapping
```mermaid
flowchart TD
  CivData["civ.py DATA_DICT"] --> ParseGame["genieutils.DatFile.load()"]
  ParseGame --> CloneCiv["clone_civilization()"]
  CloneCiv --> BuildUnits["add_unit_to_dat()"]
  BuildUnits --> AddGraphics["add_graphic()"]
  BuildUnits --> AddTechs["add_tech()"]
  AddGraphics --> WriteDat["write_dat()"]
  AddTechs --> WriteDat
  WriteDat --> InstallMod["--install copy_to_profile()"]

  style CivData fill:#eee,stroke:#333,stroke-width:2px
  style ParseGame fill:#eee,stroke:#333,stroke-width:2px
  style CloneCiv fill:#eee,stroke:#333,stroke-width:2px
  style BuildUnits fill:#eee,stroke:#333,stroke-width:2px
  style AddGraphics fill:#eee,stroke:#333,stroke-width:2px
  style AddTechs fill:#eee,stroke:#333,stroke-width:2px
  style WriteDat fill:#eee,stroke:#333,stroke-width:2px
  style InstallMod fill:#eee,stroke:#333,stroke-width:2px
```
Sources:  
`examples/aoe2-de-civ/build_mod.py:1-141`  
`examples/aoe2-de-civ/civ.py:1-103`  

---

## 4. make_sprites.py — 3D-to-Sprite Pipeline

`make_sprites.py` automates the conversion of 3D GLB assets into 16-heading animation frames compatible with AoE2's sprite expectations [examples/aoe2-de-civ/make_sprites.py:1-135]().

### Rendering Phase
- Invokes `um render3d` (backed by Blender) to render each defined animation across 16 headings (starting east, rotating clockwise) [examples/aoe2-de-civ/README.md:25-27]().
- Applies transform logic for motions (`bob`, `walk`, `lunge`, `die`, `wreck`) to simulate physics and frame offsets.
- Generates separate shadow passes alongside primary color frames.

### Packing Phase
- Reads rendered PNG frames and shadow passes [examples/aoe2-de-civ/make_sprites.py:1-135]().
- Extracts player-color mask pixels (originally designated with saturated blue hues in concept art) [examples/aoe2-de-civ/assets/gen.sh:11-13]().
- Compresses frames into proprietary `.sld` format using `sld.write` [examples/aoe2-de-civ/make_sprites.py:1-135]().
- Generates layout preview sheets (`build/previews/`) for visual verification [examples/aoe2-de-civ/README.md:104-108]().

Sources:  
`examples/aoe2-de-civ/make_sprites.py:1-135`  
`examples/aoe2-de-civ/assets/gen.sh:1-60`  

---

## 5. sld.py — Reverse-Engineered AoE2 DE Sprite Format

`sld.py` provides complete parsing and encoding logic for AoE2 DE's proprietary `.sld` sprite file structure [examples/aoe2-de-civ/sld.py:1-138]().

### File Layout & Layers
- **Header**: Contains magic signature `"SLDX"`, version specifier, and total frame count [examples/aoe2-de-civ/sld.py:1-138]().
- **Frames**: Encodes canvas dimensions, hotspot coordinates (`hx`, `hy`), and layer flags [examples/aoe2-de-civ/sld.py:1-138]().
- **Layers**:
  - **Main Layer**: BC1 block compression for RGB colour data with alpha [examples/aoe2-de-civ/README.md:30-31]().
  - **Shadow Layer**: BC4 block compression for greyscale shadow intensity [examples/aoe2-de-civ/README.md:30-31]().
  - **Player Colour Layer**: BC4 compression storing color-swap mask data derived from input art [examples/aoe2-de-civ/README.md:30-31]().

Title: Sprite Format Layer Binding to Code Functions
```mermaid
graph TD
  subgraph DataSpace ["Raw Image Frames"]
    RGBA[rgba_array]
    PlayerMask[player_mask_array]
    ShadowMap[shadow_array]
  end

  subgraph CodeSpace ["sld.py Functions and Writers"]
    WriteFunc[sld.write]
    BC1Encode[encode_bc1_blocks]
    BC4Encode[encode_bc4_blocks]
    HeaderPack[pack_sld_header]
  end

  RGBA --> BC1Encode
  PlayerMask --> BC4Encode
  ShadowMap --> BC4Encode
  BC1Encode --> WriteFunc
  BC4Encode --> WriteFunc
  HeaderPack --> WriteFunc

  style DataSpace fill:#eee,stroke:#333,stroke-width:2px
  style CodeSpace fill:#eee,stroke:#333,stroke-width:2px
  style RGBA fill:#eee,stroke:#333,stroke-width:2px
  style PlayerMask fill:#eee,stroke:#333,stroke-width:2px
  style ShadowMap fill:#eee,stroke:#333,stroke-width:2px
  style WriteFunc fill:#eee,stroke:#333,stroke-width:2px
  style BC1Encode fill:#eee,stroke:#333,stroke-width:2px
  style BC4Encode fill:#eee,stroke:#333,stroke-width:2px
  style HeaderPack fill:#eee,stroke:#333,stroke-width:2px
```

Sources:  
`examples/aoe2-de-civ/sld.py:1-138`  
`examples/aoe2-de-civ/README.md:30-31`  

---

## 6. make_wonder.py — Wonder Sprite Creator

`make_wonder.py` processes static wonder artwork into a single-frame `.sld` asset matching the game's 5x5 tile footprint [examples/aoe2-de-civ/make_wonder.py:1-88]().

Implementation steps:
- Loads the fal-generated 2D PNG painting of the wonder [examples/aoe2-de-civ/README.md:39-40]().
- Applies background flood fill (`cutout`) to clear surrounding white pixels [examples/aoe2-de-civ/make_wonder.py:1-88]().
- Scales, centers, and anchors the graphic onto the isometric tile diamond footprint (standard 480x240 px canvas at 1x) [examples/aoe2-de-civ/make_wonder.py:1-88]().
- Extracts player-color regions for banners and packs the final image as a single-frame `.sld` file [examples/aoe2-de-civ/make_wonder.py:1-88]().
- Outputs a preview image overlaying the footprint grid for visual verification [examples/aoe2-de-civ/README.md:107-108]().

Sources:  
`examples/aoe2-de-civ/make_wonder.py:1-89`  

---

## 7. make_scenario.py — Test & Demo Scenario Generator

`make_scenario.py` leverages `AoE2ScenarioParser` to generate playable custom `.aoe2scenario` map files featuring the custom civ [examples/aoe2-de-civ/make_scenario.py:1-152]().

Capabilities:
- Parses `ids.json` generated during the mod build step to bind dynamic entity IDs [examples/aoe2-de-civ/make_scenario.py:1-152]().
- Implements subcommands:
  - `test`: simple layout placing custom units and buildings for verification [examples/aoe2-de-civ/make_scenario.py:1-152]().
  - `demo`: complex scripted scenario configuring camera motions, units, and triggers for showcase recordings [examples/aoe2-de-civ/make_scenario.py:1-152]().
- Supports `--install` to deploy scenario files directly into the player profile's scenario folder [examples/aoe2-de-civ/make_scenario.py:1-152]().

Sources:  
`examples/aoe2-de-civ/make_scenario.py:1-152`  

---

## 8. aoe2paths.py — Game and Profile Path Detection

`aoe2paths.py` locates AoE2 DE installation directories and user profile paths across Windows, WSL, and Linux (Proton environments) [examples/aoe2-de-civ/aoe2paths.py:1-124]().

Core logic:
- Parses Steam library configurations (`libraryfolders.vdf`) to locate game assets [examples/aoe2-de-civ/aoe2paths.py:1-124]().
- Detects the installation path by validating signature game files (`resources/_common/dat/empires2_x2_p1.dat`) [examples/aoe2-de-civ/aoe2paths.py:1-124]().
- Resolves the player profile path under `%USERPROFILE%\Games\Age of Empires 2 DE\<steam id>` [examples/aoe2-de-civ/README.md:83-86]().
- Handles cross-platform path translations seamlessly for build scripts [examples/aoe2-de-civ/aoe2paths.py:1-124]().

Sources:  
`examples/aoe2-de-civ/aoe2paths.py:1-125`  
`examples/aoe2-de-civ/README.md:79-88`  

---

## 9. Overall Mod Data Flow

The complete toolchain linking data definitions, AI art generation, 3D rendering, and mod packaging operates through the following sequence:

```mermaid
flowchart TD
  CivDef["civ.py"] --> GenScript["assets/gen.sh"]
  GenScript --> FalAPI["fal AI API"]
  FalAPI --> GLBAssets["assets/gen/*.glb"]
  GLBAssets --> MakeSprites["make_sprites.py render"]
  MakeSprites --> PNGFrames["build/frames/*.png"]
  PNGFrames --> PackSprites["make_sprites.py pack + sld.py"]
  PackSprites --> SLDFiles["build/graphics/*.sld"]
  SLDFiles --> BuildMod["build_mod.py"]
  CivDef --> BuildMod
  BuildMod --> DataMod["build/SanFranciscans/"]
  DataMod --> InstallMod["--install (Copy to Profile)"]
  InstallMod --> GameLobby["AoE2 DE Skirmish Lobby"]

  style CivDef fill:#eee,stroke:#333,stroke-width:2px
  style GenScript fill:#eee,stroke:#333,stroke-width:2px
  style FalAPI fill:#eee,stroke:#333,stroke-width:2px
  style GLBAssets fill:#eee,stroke:#333,stroke-width:2px
  style MakeSprites fill:#eee,stroke:#333,stroke-width:2px
  style PNGFrames fill:#eee,stroke:#333,stroke-width:2px
  style PackSprites fill:#eee,stroke:#333,stroke-width:2px
  style SLDFiles fill:#eee,stroke:#333,stroke-width:2px
  style BuildMod fill:#eee,stroke:#333,stroke-width:2px
  style DataMod fill:#eee,stroke:#333,stroke-width:2px
  style InstallMod fill:#eee,stroke:#333,stroke-width:2px
  style GameLobby fill:#eee,stroke:#333,stroke-width:2px
```

Sources:  
`examples/aoe2-de-civ/README.md:20-37`  
`examples/aoe2-de-civ/civ.py:1-103`  
`examples/aoe2-de-civ/build_mod.py:1-141`  

---

## References Summary

| File | Purpose |
|---|---|
| `civ.py` | Defines civ metadata, units, techs, and art configurations [examples/aoe2-de-civ/civ.py:1-103]() |
| `build_mod.py` | Compiles data mod and packs assets using genieutils [examples/aoe2-de-civ/build_mod.py:1-141]() |
| `make_sprites.py` | Renders 3D models into 16-heading animation frames [examples/aoe2-de-civ/make_sprites.py:1-135]() |
| `sld.py` | Parses and writes AoE2 proprietary `.sld` sprite files [examples/aoe2-de-civ/sld.py:1-138]() |
| `make_wonder.py` | Processes wonder concept art into footprint `.sld` assets [examples/aoe2-de-civ/make_wonder.py:1-88]() |
| `make_scenario.py` | Generates test and demo custom map scenarios [examples/aoe2-de-civ/make_scenario.py:1-152]() |
| `aoe2paths.py` | Autodetects game installation and user profile paths [examples/aoe2-de-civ/aoe2paths.py:1-124]() |
| `assets/gen.sh` | Orchestrates fal AI concept and 3D model generation [examples/aoe2-de-civ/assets/gen.sh:1-60]() |

Sources:  
`examples/aoe2-de-civ/README.md:42-56`

---

# Page: Minecraft × GTA V Passthrough

# Minecraft × GTA V Passthrough

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/minecraft-gta5-passthrough/README.md](examples/minecraft-gta5-passthrough/README.md)
- [examples/minecraft-gta5-passthrough/gta/build.bat](examples/minecraft-gta5-passthrough/gta/build.bat)
- [examples/minecraft-gta5-passthrough/gta/install.sh](examples/minecraft-gta5-passthrough/gta/install.sh)
- [examples/minecraft-gta5-passthrough/gta/tests/build_fakegta.bat](examples/minecraft-gta5-passthrough/gta/tests/build_fakegta.bat)
- [knowledge/games/gta-v/minecraft-passthrough.md](knowledge/games/gta-v/minecraft-passthrough.md)
- [knowledge/techniques/installers-load-order-and-loaded-code-checks.md](knowledge/techniques/installers-load-order-and-loaded-code-checks.md)

</details>



This section presents a high-level overview of the "Minecraft × GTA V Passthrough" mashup mod from the `universal-modder` repository. The mod enables simultaneous interactive play of Minecraft Java Edition alongside GTA V Legacy (story mode), blending the worlds and gameplay mechanics between the two games in real time.

The integration is designed around a Fabric client-side Minecraft mod (`mc/`), a ScriptHookV native plugin (`gta/src/script.cpp`) with a ReShade add-on compositor (`gta/src/compositor.cpp`, `gta/shaders/MCPassthrough.fx`), and local inter-process communication via a WebSocket protocol (`gta/src/ws.cpp`) and shared memory frame buffers. Key features include synchronized cameras, shared collision geometry, event and input passthrough, and depth-buffer compositing that merges rendered frames from Minecraft seamlessly into GTA V's scene.

Sources:
- `knowledge/games/gta-v/minecraft-passthrough.md:1-27`()
- `examples/minecraft-gta5-passthrough/README.md:1-24`()

---

## Overview and Architecture

The passthrough mod runs Minecraft Java Edition 26.3 side-by-side with GTA V Legacy (game build 3889). The GTA V camera controls the viewpoint in Minecraft, while GTA V’s world geometry informs Minecraft’s ground colliders using barrier blocks. Minecraft's rendered image (color and depth) with overlays like the hand and HUD is extracted every frame and composited into GTA V using the ReShade framework.

Interactions such as explosions, projectiles, player movement, and hostile mob behavior are mirrored between games by forwarding event messages over a local WebSocket. Building blocks in Minecraft become invisible GTA props (`gta/src/script.cpp`), so cars and NPCs respect Minecraft constructions.

```mermaid
graph TD
  subgraph GTAV_Domain ["GTA V Native Domain"]
    GTA_ASI["ScriptHookV Plugin\n[gta/src/script.cpp]"]
    GTA_WS["WebSocket Client\n[gta/src/ws.cpp]"]
    GTA_COMP["ReShade Add-on\n[gta/src/compositor.cpp]"]
    GTA_FX["ReShade Shader\n[gta/shaders/MCPassthrough.fx]"]
  end

  subgraph MC_Domain ["Minecraft Fabric Domain"]
    MC_LINK["HostLink WebSocket Server\n[HostLink.java]"]
    MC_EXP["FrameExporter & SharedMemory\n[FrameExporter.java]"]
  end

  GTA_ASI --> GTA_WS
  GTA_WS -- "WebSocket 127.0.0.1:25599" --> MC_LINK
  MC_LINK --> MC_EXP
  MC_EXP -- "Local\\MCPassthroughFrame" --> GTA_COMP
  GTA_COMP --> GTA_FX
```
*Figure 1: High-level inter-process architecture linking GTA V and Minecraft components.*

Sources:
- `knowledge/games/gta-v/minecraft-passthrough.md:47-55`()
- `examples/minecraft-gta5-passthrough/README.md:25-34`()

---

## Interaction Flow Highlights

- **Camera Synchronization:** Every GTA frame, the ScriptHookV plugin (`gta/src/script.cpp`) sends the active camera transform and player position/heading to Minecraft. Minecraft renders its scene from that exact viewpoint without sky, clouds, or fog.
- **Ground Probing and Collisions:** The GTA plugin probes ground height around the player, sending data to Minecraft which populates barrier blocks. Placed or broken blocks come back as invisible GTA collision props (`gta/src/script.cpp`).
- **Frame Compositing:** Minecraft exports render frames asynchronously just before HUD rendering into a named shared-memory mapping (`Local\MCPassthroughFrame`). The ReShade add-on (`gta/src/compositor.cpp`) consumes these textures and applies depth testing via `MCPassthrough.fx`.
- **Bidirectional Events:** Explosions, projectiles, ender pearls, mob AI aggression, and nether portal effects trigger corresponding actions in GTA.
- **Input Forwarding:** Input is captured by GTA (which holds focus) and forwarded to Minecraft while suppressing native GTA responses.

Sources:
- `knowledge/games/gta-v/minecraft-passthrough.md:56-94`()
- `examples/minecraft-gta5-passthrough/README.md:39-57`()

---

## Coordinate Systems and Transforms

The integration relies on strict coordinate mappings between GTA and Minecraft spaces:
- **1 GTA meter = 1 Minecraft block**
- **GTA `(x, y, z)` → Minecraft `(x, z + yOffset, -y)`**
- Minecraft yaw = `180° - GTA heading`, pitch = `-pitch`

The `yOffset` parameter aligns the player’s feet in GTA with whole Minecraft blocks, adjustable via debug input (F8 key).

Sources:
- `knowledge/games/gta-v/minecraft-passthrough.md:57-61`()
- `examples/minecraft-gta5-passthrough/README.md:36-38`()

---

## Building and Installation

Building the C++ native plugin is handled via MSVC batch scripts (`gta/build.bat`), which compile `MCPassthrough.asi`, `compositor.cpp`, and `ws.cpp` linking against ScriptHookV and ReShade headers [examples/minecraft-gta5-passthrough/gta/build.bat:1-15](). Installation is automated via `gta/install.sh`, placing binaries and shader files directly into the target GTA V directory [examples/minecraft-gta5-passthrough/gta/install.sh:1-67]().

| Variable | Default | Usage |
|---|---|---|
| `PASSTHROUGH_WIN_DIR` | `C:\dev\passthrough` | Base Windows working dir for build mirrors and game profiles |
| `PASSTHROUGH_JDK` | `<PASSTHROUGH_WIN_DIR>\jdk25` | Windows JDK 25 for Gradle builds |
| `PASSTHROUGH_MC_DIR` | `<PASSTHROUGH_WIN_DIR>\mcgame` | Minecraft launcher profile game dir |
| `GTA_DIR` | Steam Library Path | Target GTA V Legacy directory containing `GTA5.exe` |

Sources:
- `examples/minecraft-gta5-passthrough/gta/build.bat:1-16`()
- `examples/minecraft-gta5-passthrough/gta/install.sh:1-68`()
- `examples/minecraft-gta5-passthrough/README.md:91-99`()

---

## Summary Diagram: Code Entities and Dataflow

```mermaid
graph TD
  subgraph CodeSpace ["Code Entity Space"]
    SCR["script.cpp\n[gta/src/script.cpp]"]
    WS["ws.cpp / ws.h\n[gta/src/ws.cpp]"]
    COMP["compositor.cpp\n[gta/src/compositor.cpp]"]
    FX["MCPassthrough.fx\n[gta/shaders/MCPassthrough.fx]"]
    HL["HostLink.java\n[mc/]"]
    FE["FrameExporter.java\n[mc/]"]
  end

  SCR --> WS
  WS --> HL
  HL --> FE
  FE --> COMP
  COMP --> FX
```
*Figure 2: Mapping system dataflow to specific C++ and Java code entities.*

Sources:
- `examples/minecraft-gta5-passthrough/README.md:60-73`()
- `knowledge/games/gta-v/minecraft-passthrough.md:47-55`()

---

## Links to Child Pages

For detailed technical information and source code explanations, refer to the following child pages:

- [Minecraft Fabric Client Mod](#6.3.1) — Covers `PassthroughClient`, `HostLink`, `HostState`, `FrameExporter`, `SharedMemory`, `PlayerSync`, `ClientInput`, the mixin set, and the Gradle build setup.
- [GTA V Native Plugin and Compositor](#6.3.2) — Covers the C++ ScriptHookV plugin (`script.cpp`, `natives.h`), WebSocket layer (`ws.cpp`/`ws.h`), compositor, `MCPassthrough.fx`, build scripts, and `fakegta` tests.
- [Python Host Bridge and Test Harness](#6.3.3) — Covers `host/` scripts including `cmd.py`, `mcframe.py`, `fakehost.py`, `place_test.py`, and `tnt_test.py`.

Sources:
- `examples/minecraft-gta5-passthrough/README.md:60-73`()

---

# Page: Minecraft Fabric Client Mod

# Minecraft Fabric Client Mod

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/mod-any-game/references/engines/minecraft.md](.agents/skills/mod-any-game/references/engines/minecraft.md)
- [.agents/skills/port-a-mod/SKILL.md](.agents/skills/port-a-mod/SKILL.md)
- [.agents/skills/port-a-mod/references/minecraft-1-7-10-forge-to-1-20-fabric.md](.agents/skills/port-a-mod/references/minecraft-1-7-10-forge-to-1-20-fabric.md)
- [.claude/skills/mod-any-game/references/engines/minecraft.md](.claude/skills/mod-any-game/references/engines/minecraft.md)
- [.claude/skills/port-a-mod/SKILL.md](.claude/skills/port-a-mod/SKILL.md)
- [.claude/skills/port-a-mod/references/minecraft-1-7-10-forge-to-1-20-fabric.md](.claude/skills/port-a-mod/references/minecraft-1-7-10-forge-to-1-20-fabric.md)
- [examples/minecraft-gta5-passthrough/README.md](examples/minecraft-gta5-passthrough/README.md)
- [examples/minecraft-gta5-passthrough/gta/install.sh](examples/minecraft-gta5-passthrough/gta/install.sh)
- [knowledge/games/gta-v/minecraft-passthrough.md](knowledge/games/gta-v/minecraft-passthrough.md)
- [knowledge/techniques/installers-load-order-and-loaded-code-checks.md](knowledge/techniques/installers-load-order-and-loaded-code-checks.md)
- [skills/mod-any-game/references/engines/minecraft.md](skills/mod-any-game/references/engines/minecraft.md)

</details>



This page (6.3.1) documents the Minecraft Fabric client mod used in the Minecraft × GTA V Passthrough mashup mod. It covers the core classes and functionalities implemented for the Fabric client mod within the repo: `PassthroughClient`, `HostLink`, `HostState`, `FrameExporter`, `SharedMemory`, `PlayerSync`, `ClientInput`, and the mixin suite. It also includes the Gradle build setup which supports these client mod components.

---

## Purpose and Scope

The Fabric client mod enables Minecraft to act as a rendering and interaction client that hooks into a locally running host (e.g., GTA V). The host feeds live camera and player data over a WebSocket, synchronizes player state, and shares rendered frames via shared memory. The mod manages this bidirectional communication, syncing input and player pose, exporting frames asynchronously, and hooking Minecraft rendering and gameplay behavior to blend the two game worlds. This creates a "passthrough" effect where Minecraft's visuals and player entity respond to external host inputs and camera control [knowledge/games/gta-v/minecraft-passthrough.md:22-26](), [examples/minecraft-gta5-passthrough/README.md:3-5]().

Sources:
- `knowledge/games/gta-v/minecraft-passthrough.md:22-26`
- `examples/minecraft-gta5-passthrough/README.md:3-5`

---

## Architecture Overview

### Core Components

- **PassthroughClient**: The main entry point of the client mod that initializes the system and manages the Minecraft world session, including server commands and game setup.
- **HostLink**: A local WebSocket server on `127.0.0.1:25599` that handles incoming messages from the host game, processes JSON commands, and relays certain messages to other clients.
- **HostState**: Holds the current camera and player pose data sent from the host, used for synchronizing the Minecraft viewpoint and player entity.
- **FrameExporter**: Captures Minecraft rendered frames and writes them to shared memory for the host to consume, supporting asynchronous GPU readbacks and triple buffering.
- **SharedMemory**: A low-level utility implementing Win32 named file mappings, allowing interprocess communication via a shared memory segment.
- **PlayerSync**: Adjusts the Minecraft player position, rotation, and camera mode to follow the host player and camera pose exactly.
- **ClientInput**: Applies host input commands (key presses, slot changes, HUD visibility, window size) into Minecraft on the client thread.
- **Mixin Set**: A collection of Mixin classes that hook into Minecraft internals (rendering, camera, entity skins, fog, input processing) to override default behaviors and adapt for passthrough functionality.

Sources:
- `examples/minecraft-gta5-passthrough/README.md:62-63`

---

## Data Flow Summary

1. **Host → Minecraft**: The host connects via WebSocket (`HostLink`), sending JSON messages containing player poses (`"cam"`), world barrier blocks (`"ground"`), commands, and input events.
2. **Minecraft Process**:
   - `HostState` updates with new camera/player pose data.
   - `PlayerSync` moves the Minecraft player entity to match the host's pose.
   - `ClientInput` applies key presses and input from the host to Minecraft controls.
   - The mixins hook into rendering to intercept and split frame drawing into world and overlay layers.
   - `FrameExporter` asynchronously captures those frames into GPU buffers, then writes them into shared memory.
3. **Minecraft → Host**: Minecraft sends movement and action events back to the host via `HostLink` broadcasting.
4. **Host** consumes the shared memory frames representing Minecraft's rendered view for compositing with its own view.

Sources:
- `examples/minecraft-gta5-passthrough/README.md:39-54`

---

## Detailed Component Descriptions

### 1. PassthroughClient

- Implements `ClientModInitializer` from Fabric API.
- Launches the `HostLink` WebSocket server on mod initialization.
- Registers client tick events and server player join / tick events.
- When a player joins, prepares the player for passthrough interaction (creative mode, flying, no chest armor).
- Issues server commands to configure a special passthrough world named `"passthrough"`:
  - Disables time, weather, mob spawning, command logging, etc.
  - Provides specific hotbar items resembling host weapons/items.
- Automatically creates or opens the passthrough world on title screen load.
- Configures Minecraft client options for optimum passthrough behavior (disable pause on focus loss, no clouds, no view bobbing, limited FPS at 120, no vignette, disables tutorial steps).

**Key Methods**:
- `onInitializeClient()`: Setup entry point; launches HostLink and registers necessary events.
- `tick(Minecraft)`: Called every client tick to respawn players immediately on void death, configure options, and open the passthrough world.
- `openWorld(Minecraft)`: Creates or opens the passthrough world using a flat void dimension.

Sources:
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/PassthroughClient.java:36-153`

---

### 2. HostLink

- Extends `WebSocketServer` (java-websocket library) listening on IPv4 loopback, port default 25599 configurable by `"passthrough.port"`.
- Handles incoming WebSocket connections from the host process (GTA V native plugin).
- Parses JSON messages and dispatches by type (`"t"`).
- Supported messages include:
  - `"cam"`: camera pose updates → updates `HostState`
  - `"ground"`: ground barrier columns → forwards to `WorldBridge`
  - `"clear"`: clears placed barriers → `WorldBridge`
  - `"cmd"`: execute server command → `WorldBridge`
  - `"key"`, `"slot"`, `"scroll"`, `"hud"`, `"view"`: forwarded to `ClientInput`
  - `"gta"`, `"gtastate"`, `"director"`: relayed to all other connected clients for multiplayer syncing.
- Sends back a hello message on initial connection including shared memory name and Minecraft process ID.

**Key Methods**:
- `launch()`: Starts the TCP WebSocket server.
- `onMessage(WebSocket, String)`: Entry for all incoming host messages, dispatches accordingly.
- `relay(WebSocket, String)`: Relay messages from one client to all others (e.g. director commands).

Sources:
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/HostLink.java:32-139`

---

### 3. HostState

- Maintains a volatile singleton `Pose` record representing the latest host camera/player pose data.
- Receives updates from `"cam"` messages, converting JSON arrays to strongly typed fields.
- Tracks:
  - Host frame number, camera position (x,y,z), yaw/pitch/roll rotations.
  - Vertical FOV, player first-person state, player feet (px,py,pz), player body yaw.
  - Flags for driving mode, aiming weapon (`gun`).
  - The time the pose was received (nanotime) for timeout handling.
- Provides:
  - A `live()` method returning latest pose if updated recently (within 2s).
  - A `frame()` method returning the pose snapshot for current render frame.
  - `beginFrame()` called once per render frame to cache pose to `frame`.

The `Pose` record allows rendering and synchronization subsystems to use consistent pose data per render tick.

Sources:
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/HostState.java:1-73`

---

### 4. FrameExporter

- Manages capturing Minecraft's rendered frames into shared memory for host consumption.
- Uses a triple-buffer ring (`RING=3`) of `Capture` objects to asynchronously copy frame color, depth, and overlay buffers from GPU to mapped buffers.
- Implements a strict shared memory layout defined in the header:
  - Magic ID `"MCPT"`
  - Version, header length, slot counts
  - Dimensions max width and height
  - Per-slot metadata includes frame sequence numbers, dimensions, near/far planes, camera pose, timestamps.
- Frame layers stored in shared memory include:
  - World color (RGBA8 premultiplied alpha)
  - World depth (float32)
  - Overlay (HUD + hand, RGBA8 premultiplied alpha)
- Uses Java Foreign Linker API to access native shared memory (via `SharedMemory`).
- Offers `captureWorld(RenderTarget)` called by a Mixin before HUD 3D rendering to copy the world color+depth targets to GPU buffers and clear the color for overlay layering.
- Publishes the frame ring buffer slots in sequence with fencing and timing to avoid synchronization stalls.
- Handles GPU buffer allocation and automatic resizing per captured frame dimensions.
- Configurable near/far clipping planes for depth buffer.

This allows the host process to read the latest 3D rendered view plus depth of Minecraft in realtime, used for compositing with its own native view.

Sources:
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/FrameExporter.java:1-269`

---

### 5. SharedMemory

- A minimal wrapper for creating and mapping named memory-mapped files on Windows via native Win32 APIs (`CreateFileMappingW`, `MapViewOfFile`).
- Uses Java Foreign Memory and Linker API to invoke native system calls.
- Allocates a shared memory segment identified by a string name (e.g. `"Local\\MCPassthroughFrame"`).
- The shared memory is backed by the system page file, so it is anonymous and interprocess accessible.
- If creation or mapping fails, throws exceptions.
- Used by FrameExporter for mapping the frame buffer area.

Sources:
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/SharedMemory.java:1-52`

---

### 6. PlayerSync

- Synchronizes the Minecraft player entity's position and orientation to the host player's pose every frame and tick.
- Reads current pose from `HostState.frame()` or `HostState.live()`.
- Supports two modes:
  - "Drive" mode: Minecraft player flies controlled by Minecraft, host follows pose; player rotation set to host's lookYaw/lookPitch.
  - Normal mode: Minecraft player teleported to host player feet position or camera position, rotation set to host yaw/pitch, including body yaw in third-person.
- Switches Minecraft camera type between first-person or third-person-back based on host firstPerson flag.
- Reports player movement delta distance for driving walk animation.
- Regularly teleports player if too far away to avoid position desync.
- Sets flying ability on the player to allow free movement.

Sources:
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/PlayerSync.java:1-109`

---

### 7. ClientInput

- Receives input events originated from the host client and applies them within Minecraft on the client thread.
- Supports JSON message types:
  - `"key"`: maps common controls like `use`, `attack`, `inventory`, `pick`, `drop`, `swap` → key press/release in Minecraft.
  - `"slot"`: changes selected hotbar slot.
  - `"scroll"`: scroll mouse wheel changes slot selection.
  - `"hud"`: toggle HUD visibility.
  - `"view"`: resizes Minecraft game window to match host.
- Special case: intercepts `"escape"` key to close GUI screen if open.
- Sends melee interaction event back via event logger when player attacks with a sword.
- Uses a Mixin interface `KeyMappingAccessor` to manipulate key click count for synthetic input.

Sources:
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/ClientInput.java:1-87`

---

### 8. Mixin Set

This mod contains several mixins that hook into Minecraft rendering and gameplay systems to adapt for passthrough behavior. Important mixins include:

- **AbstractClientPlayerMixin**: Forces Minecraft to use the classic Steve skin to avoid customized player skins when passthrough is active, giving a consistent visual appearance.
- **GameRendererMixin**: Hooks rendering to capture world layers for frame export at correct time points (before HUD 3D, after hand).
- **CameraMixin**: Overrides camera angle calculations to apply the host pose orientation.
- **FogRendererMixin**: Adjusts fog parameters to match the host camera's near/far planes.
- **EntityPickMixin**: Overrides entity picking logic for targeting from the host perspective.
- **LocalPlayerMixin**, **LivingEntityMixin**, **AvatarRendererMixin**: Hooks for player entity behavior and rendering adjustments.
- **GlCommandEncoderMixin**: Intercepts command encoders for GPU buffer operations needed for frame readbacks.
- **KeyMappingAccessor**: Provides additional field accessors to Minecraft key mappings to synthesize input events.

All mixins collaborate to synchronize camera, rendering, entity state, and input events for a seamless passthrough experience.

Sources:
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/mixin/AbstractClientPlayerMixin.java:1-26`

---

## Gradle Build Setup

The build system uses Fabric Loom to build the Fabric client mod.

- Plugins:
  - `id 'net.fabricmc.fabric-loom'` applied at version from `loom_version`.
- Repositories:
  - Maven Central and Fabric Maven repository.
- Loom extension:
  - Configured to split client and main source sets
  - Defines a mod named `"passthrough"` including `main` and `client` source sets
  - Defines a run named `"client"` with fixed window size arguments `--width 1920 --height 1080`
  - JVM argument for native access enabled.
- Dependencies:
  - Minecraft version `26.3`
  - Fabric loader `0.19.5`
  - Fabric API `0.161.0+26.3`
  - Java-WebSocket `1.6.0` included for WebSocket server
- Java compatibility set to Java 25 (Minecraft 26.3)

The `gradle.properties` file sets versions and JVM parameters, including parallel compilation and heap size.

This setup provides an environment that compiles, runs, and debugs the Fabric client mod in a predictable fixed resolution window facilitating matching camera math.

Sources:
- `examples/minecraft-gta5-passthrough/mc/build.gradle:1-47`
- `examples/minecraft-gta5-passthrough/mc/gradle.properties:1-13`

---

## Diagrams

### System Overview: Minecraft Fabric Client Mod Components and Host Interaction

```mermaid
graph TB
  subgraph Minecraft Fabric Client Mod
    PT["PassthroughClient"]
    HL["HostLink (WebSocketServer)"]
    HS["HostState"]
    FE["FrameExporter"]
    SM["SharedMemory"]
    PS["PlayerSync"]
    CI["ClientInput"]
    Mx["Mixin Set"]    
  end

  subgraph HostProcess ["Host/Game Process (e.g. GTA V)"]
    HostApp["Host App"]
  end

  HostApp -- WebSocket JSON --> HL
  HL -- "Update pose data" --> HS
  HL -- "Input JSON" --> CI
  HL -- "Relay commands" --> HL

  HS -- "Pose data" --> PS
  HS -- "Pose data" --> Mx

  PS -- "Sync player position" --> MinecraftPlayerEntity["Minecraft Player Entity"]
  CI -- "Apply input" --> MinecraftControls["Minecraft Controls"]

  Mx -- "Hooks rendering, camera, fog" --> MinecraftRenderingPipeline["Minecraft Rendering Pipeline"]
  Mx -- "Invoke FE.captureWorld" --> FE

  FE -- "Write frames" --> SM
  HostApp -- "Read frames" <-- SM
```

Sources:
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/PassthroughClient.java:36-153`
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/HostLink.java:32-139`
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/HostState.java:1-73`
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/FrameExporter.java:1-269`
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/SharedMemory.java:1-52`
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/PlayerSync.java:1-109`
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/ClientInput.java:1-87`

### Code Entity Mapping for External System Terms to Java Classes

```mermaid
classDiagram
  class PassthroughClient {
    <<ClientModInitializer>>
    -SETUP : List~String~
    +onInitializeClient()
    +tick(Minecraft)
    +openWorld(Minecraft)
  }
  
  class HostLink {
    <<WebSocketServer>>
    -port : int
    +launch()
    +onMessage(WebSocket, String)
  }
  
  class HostState {
    +static record Pose(...)
    +update(JsonObject)
    +live() Pose
    +frame() Pose
    +beginFrame()
  }
  
  class FrameExporter {
    -ring : Capture[]
    -captureWorld(RenderTarget)
    +setFar(float)
    +exporting() : boolean
  }
  
  class SharedMemory {
    +create(String, long) : SharedMemory
    -segment : MemorySegment
  }
  
  class PlayerSync {
    +frame(float)
    +tick(LocalPlayer)
  }
  
  class ClientInput {
    +handle(Minecraft, JsonObject)
  }
  
  class MixinSet {
    <<AbstractClientPlayerMixin,CameraMixin,GameRendererMixin,FogRendererMixin,etc>>
  }
  
  PassthroughClient --> HostLink : starts
  HostLink --> HostState : updates
  HostLink --> ClientInput : forwards input
  HostState --> PlayerSync : provides pose
  HostState --> MixinSet : provides pose
  PlayerSync --> MinecraftPlayer
  ClientInput --> MinecraftControls
  MixinSet --> FrameExporter : triggers capture
  FrameExporter --> SharedMemory : writes frame data
```

Sources:
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/PassthroughClient.java:36-153`
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/HostLink.java:32-139`
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/HostState.java:1-73`
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/FrameExporter.java:1-269`
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/SharedMemory.java:1-52`
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/PlayerSync.java:1-109`
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/ClientInput.java:1-87`

---

## Summary

The Minecraft Fabric Client Mod implements a rich, integrated system to enable seamless passthrough of a host game's rendering and player inputs into Minecraft, using:

- A WebSocket server for host communication (`HostLink`).
- A shared memory interface for asynchronous frame export (`FrameExporter`, `SharedMemory`).
- Pose and player synchronization (`HostState`, `PlayerSync`).
- Input injection from host commands (`ClientInput`).
- Mixin-driven hooks into Minecraft internals to override rendering, camera, skins, fog and entity behavior.
- A dedicated Fabric build configured via Gradle for Java 25 with Fabric Loom and WebSocket dependencies.

Together, these components form a robust bridge for real-time interoperability between Minecraft and an external game host (like GTA V), enabling composite visual experiences and multiplayer-like synchronization.

Sources:
- `knowledge/games/gta-v/minecraft-passthrough.md:22-26`
- `examples/minecraft-gta5-passthrough/README.md:25-57`
- `examples/minecraft-gta5-passthrough/mc/build.gradle:1-47`

---

# Page: GTA V Native Plugin and Compositor

# GTA V Native Plugin and Compositor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/minecraft-gta5-passthrough/README.md](examples/minecraft-gta5-passthrough/README.md)
- [examples/minecraft-gta5-passthrough/gta/build.bat](examples/minecraft-gta5-passthrough/gta/build.bat)
- [examples/minecraft-gta5-passthrough/gta/install.sh](examples/minecraft-gta5-passthrough/gta/install.sh)
- [examples/minecraft-gta5-passthrough/gta/tests/build_fakegta.bat](examples/minecraft-gta5-passthrough/gta/tests/build_fakegta.bat)
- [knowledge/games/gta-v/minecraft-passthrough.md](knowledge/games/gta-v/minecraft-passthrough.md)
- [knowledge/techniques/installers-load-order-and-loaded-code-checks.md](knowledge/techniques/installers-load-order-and-loaded-code-checks.md)

</details>



This section (6.3.2) covers the GTA V side of the Minecraft × GTA V Passthrough mashup mod, which implements a native C++ ScriptHookV plugin (`script.cpp`, `natives.h`), a WebSocket client layer (`ws.cpp`, `ws.h`), a frame compositor feeding Minecraft frames into GTA's rendering pipeline via ReShade (`compositor.cpp`), the `MCPassthrough.fx` shader, build scripts, and fake GTA testing harnesses.

---

## Purpose and Scope

The GTA V native plugin and compositor form the core in-game bridge that:
- Hooks into GTA V's rendering and gameplay loops using ScriptHookV via `script.cpp` and `natives.h` [examples/minecraft-gta5-passthrough/README.md:39-41]().
- Opens a WebSocket connection to the Minecraft Fabric client mod on `127.0.0.1:25599`, exchanging camera, input, and state messages (`ws.cpp` and `ws.h`) [examples/minecraft-gta5-passthrough/README.md:30-31]().
- Shares Minecraft's rendered frames via named shared memory (`Local\MCPassthroughFrame`) for compositing into GTA's frame using ReShade shaders (`compositor.cpp` and `MCPassthrough.fx`) [examples/minecraft-gta5-passthrough/README.md:32-33]().
- Provides build and installation scripts (`build.bat`, `fetch_deps.sh`, `install.sh`) for setting up dependencies and producing the ASI plugin (`MCPassthrough.asi`) [examples/minecraft-gta5-passthrough/README.md:68]().
- Includes a fake GTA test executable (`fakegta.cpp`) for offline validation [examples/minecraft-gta5-passthrough/README.md:69]().

Sources:
- `examples/minecraft-gta5-passthrough/README.md:25-73`()
- `knowledge/games/gta-v/minecraft-passthrough.md:47-54`()

---

## C++ ScriptHookV Plugin (`script.cpp`, `natives.h`)

### Overview

The `script.cpp` implementation runs every game frame inside GTA V. It uses native GTA functions wrapped in `natives.h` to:
- Gather and forward the current GTA camera transform, pose, and clipping planes to Minecraft [examples/minecraft-gta5-passthrough/README.md:39-41]().
- Forward player input (mouse buttons, wheel, number keys) to the Minecraft client via the WebSocket while suppressing conflicting GTA actions [examples/minecraft-gta5-passthrough/README.md:55]().
- Probe GTA's ground collision around the player and send it as barrier blocks so Steve collides with the world [examples/minecraft-gta5-passthrough/README.md:42-43]().
- Convert Minecraft block edits into invisible GTA collision props [examples/minecraft-gta5-passthrough/README.md:43-44]().
- Translate Minecraft projectile hits, explosions, and mob interactions into GTA explosions, bullets, and police responses [examples/minecraft-gta5-passthrough/README.md:16-19]().

### GTA Native Wrappers (`natives.h`)

`natives.h` defines inline C++ wrappers over GTA V native functions invoked by hash codes, such as camera data getters, entity manipulators, HUD hiding routines (`HideHudAndRadarThisFrame`), and weapon asset request APIs.

Sources:
- `examples/minecraft-gta5-passthrough/README.md:39-55`()
- `knowledge/games/gta-v/minecraft-passthrough.md:56-94`()

---

## WebSocket Layer (`ws.cpp`, `ws.h`)

A dedicated minimal WebSocket client (`WsClient` class) manages the persistent connection with the Minecraft client running on `127.0.0.1` port 25599 [examples/minecraft-gta5-passthrough/README.md:30]().

### Main Features

- Background thread handles connection lifecycle and automatic reconnection if lost.
- Performs HTTP WebSocket handshake and framing using RFC6455.
- Provides a thread-safe message queue and `send()` interface using Windows Sockets (`winsock2`).

Sources:
- `examples/minecraft-gta5-passthrough/gta/src/ws.cpp`()
- `examples/minecraft-gta5-passthrough/gta/src/ws.h`()

---

## Compositor and Shared Memory (`compositor.cpp`, `compositor.h`)

This subsystem integrates Minecraft frames into GTA's rendering pipeline using ReShade add-ons and shared memory.

### Shared Memory Frame Interface

- Uses a named local memory mapping `Local\MCPassthroughFrame` [examples/minecraft-gta5-passthrough/README.md:32]().
- Exports world RGBA color, depth, and UI/hand overlays asynchronously from the Minecraft client.

### Compositor Implementation

- Registers as a ReShade add-on, managing GPU textures for world color, depth, and overlay layers.
- Uploads newest frame data from shared memory.
- Handles pose re-projection to align Minecraft's rendered frame with GTA's current camera orientation, hiding network latency.

Sources:
- `examples/minecraft-gta5-passthrough/gta/src/compositor.cpp`()
- `examples/minecraft-gta5-passthrough/gta/src/compositor.h`()

---

## ReShade Shader (`MCPassthrough.fx`)

The HLSL shader defines how Minecraft's rendered image layers composite onto GTA's scene [examples/minecraft-gta5-passthrough/README.md:48-52]().

### Features

- Evaluates `MCWORLD`, `MCDEPTH`, and `MCOVERLAY` textures [examples/minecraft-gta5-passthrough/README.md:30-34]().
- Compares Minecraft depth against GTA's depth buffer (reversed-Z) to ensure correct occlusion [knowledge/games/gta-v/minecraft-passthrough.md:52]().
- Applies edge softening, color grading, and relighting from blurred GTA light maps [examples/minecraft-gta5-passthrough/README.md:51-52]().

Sources:
- `examples/minecraft-gta5-passthrough/gta/shaders/MCPassthrough.fx`()
- `examples/minecraft-gta5-passthrough/README.md:48-52`()

---

## Build Scripts and Installation (`build.bat`, `fetch_deps.sh`, `install.sh`)

- **Dependency Fetching (`fetch_deps.sh`):** Downloads ScriptHookV SDK, ReShade v6.8.0 add-on headers, and common FX headers [examples/minecraft-gta5-passthrough/README.md:81-82]().
- **Building (`build.bat` / `build.sh`):** Uses MSVC x64 tools (`cl.exe`) to compile `script.cpp`, `compositor.cpp`, and `ws.cpp` into `MCPassthrough.asi` [examples/minecraft-gta5-passthrough/gta/build.bat:11-15]().
- **Installation (`install.sh`):** Copies ScriptHookV runtime files, `MCPassthrough.asi`, ReShade add-on (`ReShade64.asi`), presets, and shaders into the GTA V installation directory while configuring `args.txt` to disable BattlEye for story mode execution [examples/minecraft-gta5-passthrough/gta/install.sh:18-67]().

Sources:
- `examples/minecraft-gta5-passthrough/gta/build.bat:1-15`()
- `examples/minecraft-gta5-passthrough/gta/install.sh:1-67`()
- `examples/minecraft-gta5-passthrough/gta/fetch_deps.sh`()

---

## Testing with Fake GTA Executable (`fakegta.cpp`, `ws_test.cpp`, `build_fakegta.bat`)

`gta/tests/fakegta.cpp` provides a standalone D3D11 application compiling in the compositor and WebSocket client to simulate GTA's rendering environment without running the full game [knowledge/games/gta-v/minecraft-passthrough.md:109-110](). `build_fakegta.bat` builds `fakegta.exe` and `ws_test.exe` using MSVC [examples/minecraft-gta5-passthrough/gta/tests/build_fakegta.bat:2-10]().

Sources:
- `examples/minecraft-gta5-passthrough/gta/tests/build_fakegta.bat:1-10`()
- `knowledge/games/gta-v/minecraft-passthrough.md:109-110`()

---

## Data Flow and Component Interaction

```mermaid
flowchart TD
  subgraph GTAVPlugin ["GTA V Plugin (script.cpp)"]
    SHV[ScriptHookV Script]
    Natives[natives.h Wrappers]
    WSClient[WsClient ws.cpp]
    Compositor[compositor.cpp]
  end

  subgraph MinecraftClient ["Minecraft Client"]
    MCFabric[Fabric Mod HostLink]
  end

  subgraph ReShadePipeline ["ReShade Pipeline"]
    MCPShader[MCPassthrough.fx]
  end

  SHV -->|"Calls"| Natives
  SHV -->|"Exchanges JSON"| WSClient
  SHV -->|"Reads Local\\MCPassthroughFrame"| Compositor
  Compositor -->|"Uploads Textures MCWORLD, MCDEPTH, MCOVERLAY"| MCPShader
  MCPShader -->|"Depth Test & Composite"| ReShadePipeline
  WSClient -->|"WebSocket 127.0.0.1:25599"| MCFabric
```
**Figure 1:** Data flow bridging ScriptHookV plugin logic, WebSocket communication, shared memory compositor, and ReShade shader.

Sources:
- `examples/minecraft-gta5-passthrough/README.md:27-34`()
- `knowledge/games/gta-v/minecraft-passthrough.md:47-54`()

```mermaid
classDiagram
    class WsClient {
        +bool start(string host, int port)
        +void stop()
        +bool send(string text)
        +bool poll(string& message)
    }
    class ScriptHookPlugin {
        -WsClient g_ws
        -bool g_enabled
        +void OnMain()
    }
    class CompositorNamespace {
        +bool try_register(void* module)
        +void set_active(bool active)
        +void set_host_planes(float near, float far)
        +void set_host_pose(float yaw, float pitch, float roll, float fov, float x, float y, float z)
        +void upload(void* runtime)
    }
    class MCPassthroughShader {
        <<shader>>
        +texture MCWorldTex
        +texture MCDepthTex
        +texture MCOverlayTex
        +float3 McPlanes
        +bool McActive
    }
    
    ScriptHookPlugin --> WsClient : "controls"
    ScriptHookPlugin --> CompositorNamespace : "updates per frame"
    CompositorNamespace --> MCPassthroughShader : "binds textures"
```
**Figure 2:** Core C++ and shader entities in the GTA V passthrough plugin subsystem.

Sources:
- `examples/minecraft-gta5-passthrough/gta/src/ws.h`()
- `examples/minecraft-gta5-passthrough/gta/src/compositor.h`()
- `examples/minecraft-gta5-passthrough/gta/shaders/MCPassthrough.fx`()

---

# Page: Python Host Bridge and Test Harness

# Python Host Bridge and Test Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/minecraft-gta5-passthrough/README.md](examples/minecraft-gta5-passthrough/README.md)
- [examples/minecraft-gta5-passthrough/gta/install.sh](examples/minecraft-gta5-passthrough/gta/install.sh)
- [knowledge/games/gta-v/minecraft-passthrough.md](knowledge/games/gta-v/minecraft-passthrough.md)
- [knowledge/techniques/installers-load-order-and-loaded-code-checks.md](knowledge/techniques/installers-load-order-and-loaded-code-checks.md)

</details>



This page covers the Python-based host bridge and test harness components within the Minecraft × GTA V Passthrough example mod from the universal-modder repository (`examples/minecraft-gta5-passthrough/host/`). These components provide an orchestration layer and testing infrastructure facilitating communication between the host game (GTA V) and the Minecraft Fabric client mod through a WebSocket server. The harness scripts exercise mod commands, simulate host rendering and camera control, and verify integration correctness using synthetic and real interactions.

The key host scripts are:
- `cmd.py`: Command-line client that sends arbitrary server commands to the passthrough mod over WebSocket.
- `mcframe.py`: Handles reading and decoding frame data published by the Minecraft client into shared memory.
- `fakehost.py`: Synthetic host simulator which drives the Minecraft camera, generates a host scene, and composites frames to aid visual debugging.
- `place_test.py` and `tnt_test.py`: Integration test scripts validating scripted interactions like placing TNT blocks and triggering explosions.

Sources: `examples/minecraft-gta5-passthrough/README.md:70-70`(), `knowledge/games/gta-v/minecraft-passthrough.md:110-110`()

---

## 1. Command Client: `cmd.py`

The `cmd.py` script implements a minimal asynchronous WebSocket client to send textual commands to the passthrough mod server running locally on port `25599`.

### Core functionality

- Connects to the WebSocket server at `ws://127.0.0.1:25599`.
- Listens for an initial greeting message from the server.
- Iterates through input command-line arguments and sends each as a JSON message formatted for the mod.

### Async implementation snippet

```python
async def main(cmds):
    async with websockets.connect("ws://127.0.0.1:25599") as ws:
        await ws.recv()  # initial greeting
        for c in cmds:
            await ws.send(json.dumps({"t": "cmd", "c": c}))
        await asyncio.sleep(0.5)

asyncio.run(main(sys.argv[1:]))
```

This tool injects arbitrary server commands from the shell interactively or in test scripts.

Sources: `examples/minecraft-gta5-passthrough/host/cmd.py:1-13`()

---

## 2. Frame Handler: `mcframe.py`

The `mcframe.py` module encapsulates reading Minecraft frame data published to shared memory by the Fabric client mod. This data is crucial for real-time compositing and occlusion with the host renderer.

### Shared Memory Layout and Access

- The shared memory segment named `"Local\\MCPassthroughFrame"` is mapped using `mmap` (Windows only).
- The memory contains a header describing frame slots and metadata, followed by multiple frame slots arranged sequentially.
- Each frame slot encodes frame indices, camera parameters, and raw pixel buffers for:
  - World rendered scene in premultiplied RGBA8.
  - Depth buffer in float32.
  - Overlay render in premultiplied RGBA8.

### `Frame` Dataclass and `MCFrames` Reader

- `Frame`: Represents a decoded frame containing slot metadata, resolution (`width`, `height`), camera parameters, and numpy arrays for `world_rgba`, `world_depth`, and `overlay_rgba`. Includes computed view-space depth conversion (`world_depth_m`).
- `MCFrames`: Manages shared memory attachment, validates magic headers, and implements `latest()` with double-read validation to avoid partial frame reads.

Sources: `examples/minecraft-gta5-passthrough/host/mcframe.py:1-105`()

---

## 3. Synthetic Host Simulator: `fakehost.py`

`fakehost.py` simulates the GTA V host environment to test Minecraft passthrough frame alignment and occlusion before real host integration exists.

### Responsibilities and Implementation

- **Camera & Basis**: `basis(yaw, pitch)` and `look_at(eye, target)` compute unit vectors and orientation angles for the synthetic camera.
- **Host Scene Rendering**: `host_render()` performs CPU raymarching for a checkerboard flat ground plane and obstacles.
- **Compositing**: `composite()` merges Minecraft world and overlay buffers over synthetic host pixels using depth-testing and premultiplied alpha.
- **Loop**: Connects via WebSocket, transmits camera transforms at 30-60 Hz, consumes shared memory via `MCFrames`, and saves debug outputs.

### Diagram: Fakehost Architecture

```mermaid
flowchartிறேன்
  title "Fakehost Simulation Flow"
  subgraph Code_Entities ["Python Host Scripts"]
    A["fakehost.py"] -->|Connects via WebSocket| B["ws://127.0.0.1:25599"]
    A -->|Reads shared memory| C["mcframe.py::MCFrames"]
    C -->|Maps "Local\\MCPassthroughFrame"| D["Shared Memory Segment"]
    A -->|Raymarches host scene| E["host_render()"]
    A -->|Blends buffers| F["composite()"]
  end
```

Sources: `examples/minecraft-gta5-passthrough/host/fakehost.py:1-152`(), `examples/minecraft-gta5-passthrough/host/mcframe.py:1-105`()

---

## 4. Integration Test Harnesses: `place_test.py` and `tnt_test.py`

These scripts are automated asynchronous WebSocket clients testing scripted gameplay interactions by simulating user inputs and asserting responses from the passthrough mod.

### `place_test.py` and `tnt_test.py` Workflow

- Connect to `ws://127.0.0.1:25599` and handle server greetings.
- Continuously stream camera updates and ground boundary regions.
- Simulate item usage (such as placing or igniting TNT) and listen for broadcasted explosion and world events.

### Diagram: Test Harness Interaction Loop

```mermaid
flowchart TD
  title "Test Harness Event Loop"
  subgraph Test_Scripts ["Test Code Entities"]
    P["place_test.py / tnt_test.py"] -->|WebSocket Protocol| S["Passthrough Mod Server"]
    S -->|Triggers Gameplay Actions| MC["Minecraft Client Mod"]
    S -->|Broadcasts Events| P
    P -->|Streams Camera Updates| S
  end
```

Sources: `examples/minecraft-gta5-passthrough/host/place_test.py:1-51`(), `examples/minecraft-gta5-passthrough/host/tnt_test.py:1-25`()

---

## 5. Overall Data Flow and Integration

This section bridges the high-level host bridge components to their corresponding code entities across the Python harness framework.

### Diagram: System-to-Code Entity Mapping

```mermaid
flowchart TB
  title "Natural Language to Code Entity Mapping"
  subgraph Natural_Language_Space ["System Components"]
    NL1["Command Control Client"]
    NL2["Live Frame Reader"]
    NL3["Synthetic Host Simulator"]
    NL4["Integration Test Suites"]
  end

  subgraph Code_Entity_Space ["Code Implementation"]
    CE1["cmd.py::main()"]
    CE2["mcframe.py::MCFrames & Frame"]
    CE3["fakehost.py::host_render() & composite()"]
    CE4["place_test.py & tnt_test.py"]
  end

  NL1 ==> CE1
  NL2 ==> CE2
  NL3 ==> CE3
  NL4 ==> CE4

  CE1 -.->|WebSocket| WS["Passthrough Mod Server"]
  CE2 -.->|mmap| SM["Local\\MCPassthroughFrame"]
  CE3 -.->|WebSocket & mmap| WS
  CE4 -.->|WebSocket| WS
```

Sources: `examples/minecraft-gta5-passthrough/host/cmd.py:1-13`(), `examples/minecraft-gta5-passthrough/host/mcframe.py:1-105`(), `examples/minecraft-gta5-passthrough/host/fakehost.py:1-152`(), `examples/minecraft-gta5-passthrough/host/place_test.py:1-51`(), `examples/minecraft-gta5-passthrough/host/tnt_test.py:1-25`()

---

## Summary

The Python host bridge and test harness provide a robust development toolchain:
- `cmd.py`: WebSocket command injection.
- `mcframe.py`: Frame decoding from shared memory (`Local\\MCPassthroughFrame`).
- `fakehost.py`: Synthetic host environment simulation.
- `place_test.py` and `tnt_test.py`: Automated gameplay verification scripts.

Sources: `examples/minecraft-gta5-passthrough/README.md:70-70`(), `knowledge/games/gta-v/minecraft-passthrough.md:110-112`()

---

# Page: Shadow of War — Offline Mode

# Shadow of War — Offline Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/shadow-of-war-offline-mode/OfflineMode.ini.txt](examples/shadow-of-war-offline-mode/OfflineMode.ini.txt)
- [examples/shadow-of-war-offline-mode/README.md](examples/shadow-of-war-offline-mode/README.md)
- [examples/shadow-of-war-offline-mode/build.cmd](examples/shadow-of-war-offline-mode/build.cmd)
- [examples/shadow-of-war-offline-mode/install.ps1](examples/shadow-of-war-offline-mode/install.ps1)
- [examples/shadow-of-war-offline-mode/src/agb.c](examples/shadow-of-war-offline-mode/src/agb.c)
- [examples/shadow-of-war-offline-mode/src/agb.h](examples/shadow-of-war-offline-mode/src/agb.h)
- [examples/shadow-of-war-offline-mode/src/names.h](examples/shadow-of-war-offline-mode/src/names.h)
- [examples/shadow-of-war-offline-mode/src/offline.c](examples/shadow-of-war-offline-mode/src/offline.c)
- [examples/shadow-of-war-offline-mode/src/responder.c](examples/shadow-of-war-offline-mode/src/responder.c)
- [examples/shadow-of-war-offline-mode/src/responder.h](examples/shadow-of-war-offline-mode/src/responder.h)
- [examples/shadow-of-war-offline-mode/src/stubs.S](examples/shadow-of-war-offline-mode/src/stubs.S)
- [examples/shadow-of-war-offline-mode/tools/log_to_object.py](examples/shadow-of-war-offline-mode/tools/log_to_object.py)
- [knowledge/games/middle-earth-shadow-of-war/offline-mode-and-local-garrison.md](knowledge/games/middle-earth-shadow-of-war/offline-mode-and-local-garrison.md)

</details>



## Purpose and Scope
This page details the implementation of the **Shadow of War Offline Mode** example (`examples/shadow-of-war-offline-mode/`) [examples/shadow-of-war-offline-mode/README.md:1-82](). Middle-earth: Shadow of War relies on the WB/Agora "Hydra" SDK for online features, telemetry, authentication, the Market, and the online Garrison (storing captains/orcs, gear, and wallet balances). 

To test mods safely without violating safety boundaries or connecting to WB servers, `universal-modder` provides a transparent `winhttp.dll` proxy. This proxy intercepts network traffic to blocked domains, emulates required endpoints locally via `responder.c` [examples/shadow-of-war-offline-mode/src/responder.c:1-141](), decodes the proprietary binary wire format (`application/x-ag-binary`) via `agb.c` [examples/shadow-of-war-offline-mode/src/agb.c:1-158](), and maintains local state for the Garrison (`OfflineGarrison/`) and wallet (`OfflineWallet.txt`) without modifying the game executable (`ShadowOfWar.exe`) or its DRM [examples/shadow-of-war-offline-mode/README.md:5-11]().

---

## 1. Architecture & WinHTTP Proxying

The game engine loads `winhttp.dll` from its local `x64\` directory automatically at startup. The proxy DLL intercepts all network requests made through WinHTTP. If a request targets a blocked WB/Agora domain (configured in `OfflineMode.ini`), it is diverted either to fail immediately (`Mode=block`) or to be answered locally by the responder (`Mode=emulate`). All other traffic (such as Steam integration) passes through to the system's real `winhttp.dll`.

```mermaid
graph TD
    subgraph GameProcess ["ShadowOfWar.exe"]
        HydraSDK["Hydra SDK / WinHTTP Async API"]
    end

    subgraph WinHTTPProxy ["winhttp.dll Proxy"]
        ProxyMain["offline.c: is_blocked()"]
        ExportStubs["stubs.S: real_ptrs"]
    end

    subgraph System ["System32\\winhttp.dll"]
        RealWinHTTP["Real WinHTTP APIs"]
    end

    subgraph LocalResponder ["Local Emulation"]
        ResponderEngine["responder.c: respond()"]
        BinaryCodec["agb.c: agb_to_text()"]
        LocalFiles["OfflineGarrison/ & OfflineWallet.txt"]
    end

    HydraSDK -->|WinHTTP API Calls| ProxyMain
    ProxyMain -->|Blocked Host?| IsBlocked{{"Match BlockedDomains?"}}
    IsBlocked -->|Yes (Emulate)| ResponderEngine
    ResponderEngine --> BinaryCodec
    BinaryCodec --> LocalFiles
    IsBlocked -->|No (Pass-through)| ExportStubs
    ExportStubs -->|Forward 70 Exports| RealWinHTTP
```

### Key Components:
- **`src/names.h` & `src/stubs.S`**: Exports all 70 WinHTTP API functions required by Windows and the game [examples/shadow-of-war-offline-mode/src/names.h:1-74](). Unmodified calls jump directly to the real system library via function pointers stored in `real_ptrs` [examples/shadow-of-war-offline-mode/src/stubs.S:1-75]().
- **`src/offline.c`**: Manages session state, parses `OfflineMode.ini` [examples/shadow-of-war-offline-mode/OfflineMode.ini.txt:1-13](), inspects requested HTTP headers/hosts via `is_blocked()` [examples/shadow-of-war-offline-mode/src/offline.c:99-109](), logs sanitized transactions to `OfflineMode.log`, and dispatches emulated asynchronous responses [examples/shadow-of-war-offline-mode/src/offline.c:1-147]().

Sources:
- `examples/shadow-of-war-offline-mode/src/offline.c` [examples/shadow-of-war-offline-mode/src/offline.c:1-466]()
- `examples/shadow-of-war-offline-mode/src/stubs.S` [examples/shadow-of-war-offline-mode/src/stubs.S:1-215]()
- `examples/shadow-of-war-offline-mode/src/names.h` [examples/shadow-of-war-offline-mode/src/names.h:1-74]()

---

## 2. The AGB Binary Wire Codec

WB's Hydra SDK communicates via `application/x-ag-binary`, a custom binary wire format where every value consists of a type byte followed by a big-endian payload [examples/shadow-of-war-offline-mode/src/agb.h:1-9](). 

```mermaid
graph LR
    subgraph WireFormat ["application/x-ag-binary Payload"]
        TypeByte["Type Byte (e.g. 0x16 i64, 0x30 String, 0x60 Map)"]
        LengthField["Length / Count (u8, u16, or u32)"]
        DataPayload["Raw Big-Endian Data / Nested Elements"]
    end

    subgraph CodecAPI ["ag.c / ag.h"]
        Parser["agb_to_text()"]
        Navigator["agb_map_find()"]
        Normalizer["agb_normalize()"]
    end

    WireFormat --> Parser
    Parser --> Navigator
    Navigator --> Normalizer
```

### Codec Implementation Details:
- **Type Encoding**: Supports booleans (`0x02`, `0x03`), integers (`0x10`-`0x17`), floats (`0x20`, `0x21`), strings/binary blobs (`0x30`-`0x35`), dates (`0x40`), arrays (`0x50`-`0x52`), and maps (`0x60`-`0x62`) [examples/shadow-of-war-offline-mode/src/agb.h:1-9]().
- **`agb_to_text()`**: Converts binary payload buffers into JSON-like text representations for logging and inspection [examples/shadow-of-war-offline-mode/src/agb.h:33]().
- **`agb_map_find()` & `agb_get_str()`**: Enables lightweight zero-copy traversal and key lookup within nested maps [examples/shadow-of-war-offline-mode/src/agb.h:35-39]().
- **`agb_normalize()`**: Re-encodes values to match strict client expectations (e.g., forcing all integers to 64-bit `0x16` types) [examples/shadow-of-war-offline-mode/src/agb.h:44-46]().

Sources:
- `examples/shadow-of-war-offline-mode/src/agb.h` [examples/shadow-of-war-offline-mode/src/agb.h:1-46]()
- `examples/shadow-of-war-offline-mode/src/agb.c` [examples/shadow-of-war-offline-mode/src/agb.c:1-235]()

---

## 3. Local Responder & State Emulation

The local responder (`responder.c`) emulates essential WB Play and Hydra endpoints so the single-player campaign and Garrison subsystems function offline [examples/shadow-of-war-offline-mode/src/responder.c:1-141]().

```mermaid
graph TD
    subgraph RequestRouting ["responder.c"]
        IncomingReq["respond(verb, path, req, reqLen, out)"]
    end

    subgraph Endpoints ["Emulated Endpoints"]
        AuthEp["POST /auth -> Session Token"]
        AccessEp["POST /access -> Vault / Store Config"]
        GarrisonEp["POST objects/user-garrison -> Local .agb Files"]
        WalletEp["PUT /wallet -> OfflineWallet.txt"]
    end

    IncomingReq --> AuthEp
    IncomingReq --> AccessEp
    IncomingReq --> GarrisonEp
    IncomingReq --> WalletEp
```

### Key Emulated Subsystems:
- **Authentication (`/auth`, `/access`)**: Issues a local session token (`offline-...`) upon receiving Steam ticket payloads, satisfying the client's sign-in handshake [examples/shadow-of-war-offline-mode/src/responder.c:4-9]().
- **Local Garrison (`OfflineGarrison/`)**: Intercepts requests to `objects/user-garrison`. Each captain or orc sent to the Garrison is stored as an individual `.agb` file containing its gear, appearance, and traits, enabling local storage, listing, details inspection, deployment, and destruction for gear [examples/shadow-of-war-offline-mode/src/responder.c:116-141]().
- **Local Wallet (`OfflineWallet.txt`)**: Tracks in-game currency (`vc-earned` Mirian) moved online after the 2018 Market shutdown, synchronizing changes locally via `wallet_apply()` and `wallet_save()` [examples/shadow-of-war-offline-mode/src/responder.c:38-114]().

Sources:
- `examples/shadow-of-war-offline-mode/src/responder.c` [examples/shadow-of-war-offline-mode/src/responder.c:1-603]()
- `examples/shadow-of-war-offline-mode/src/responder.h` [examples/shadow-of-war-offline-mode/src/responder.h:1-11]()

---

## 4. Build, Installation & Tooling

The offline mode package includes automation scripts for compilation, deployment, and log conversion [examples/shadow-of-war-offline-mode/README.md:31-57]().

```mermaid
graph LR
    subgraph BuildTools ["Build & Deploy"]
        BuildCmd["build.cmd (MinGW-w64 GCC)"] -->|Produces| WinHttpDLL["winhttp.dll"]
        InstallPS1["install.ps1"] -->|Deploys to| GameDir["ShadowOfWar\\x64\\"]
    end

    subgraph Diagnostics ["Tooling"]
        LogToObj["tools/log_to_object.py"] -->|Rebuilds from log| GarrisonAGB["OfflineGarrison/<id>.agb"]
    end

    WinHttpDLL --> InstallPS1
```

### Script & Tool Reference:
- **`build.cmd`**: Compiles `offline.c`, `agb.c`, `responder.c`, `stubs.S`, and `winhttp.def` into `winhttp.dll` using MinGW-w64 GCC with `-static-libgcc -s` [examples/shadow-of-war-offline-mode/build.cmd:1-7]().
- **`install.ps1`**: Validates the Shadow of War installation directory (`ShadowOfWar.exe`), copies `winhttp.dll`, provisions `OfflineMode.ini`, and migrates any existing user data (`OfflineGarrison/`, `OfflineWallet.txt`) [examples/shadow-of-war-offline-mode/install.ps1:1-14]().
- **`tools/log_to_object.py`**: A recovery utility that reconstructs lost Garrison `.agb` object files directly from transaction payloads recorded in `OfflineMode.log` [examples/shadow-of-war-offline-mode/tools/log_to_object.py:1-51]().

Sources:
- `examples/shadow-of-war-offline-mode/build.cmd` [examples/shadow-of-war-offline-mode/build.cmd:1-7]()
- `examples/shadow-of-war-offline-mode/install.ps1` [examples/shadow-of-war-offline-mode/install.ps1:1-14]()
- `examples/shadow-of-war-offline-mode/tools/log_to_object.py` [examples/shadow-of-war-offline-mode/tools/log_to_object.py:1-51]()

---

# Page: Smaller Examples: Mindustry, Outer Wilds, Cities: Skylines

# Smaller Examples: Mindustry, Outer Wilds, Cities: Skylines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mindustry-homing/LICENSE](examples/mindustry-homing/LICENSE)
- [examples/mindustry-homing/README.md](examples/mindustry-homing/README.md)
- [examples/mindustry-homing/content/blocks/baseline.json](examples/mindustry-homing/content/blocks/baseline.json)
- [examples/mindustry-homing/content/blocks/homing.json](examples/mindustry-homing/content/blocks/homing.json)
- [examples/mindustry-homing/evidence/mindustry-verification.json](examples/mindustry-homing/evidence/mindustry-verification.json)
- [examples/mindustry-homing/mod.json](examples/mindustry-homing/mod.json)
- [examples/mindustry-homing/scripts/main.js](examples/mindustry-homing/scripts/main.js)
- [examples/mindustry-homing/sprites/baseline.png](examples/mindustry-homing/sprites/baseline.png)
- [examples/mindustry-homing/sprites/homing.png](examples/mindustry-homing/sprites/homing.png)
- [knowledge/games/battlefield-4/frostbite-3-archive-and-ebx-formats.md](knowledge/games/battlefield-4/frostbite-3-archive-and-ebx-formats.md)
- [knowledge/games/cities-skylines/cities-skylines-modding-api-and-container-formats.md](knowledge/games/cities-skylines/cities-skylines-modding-api-and-container-formats.md)
- [knowledge/games/far-cry-6/dunia-engine-modding-and-swf-format.md](knowledge/games/far-cry-6/dunia-engine-modding-and-swf-format.md)
- [knowledge/games/forza-horizon-5/forzatech-carbin-modelbin-and-gamedb.md](knowledge/games/forza-horizon-5/forzatech-carbin-modelbin-and-gamedb.md)
- [knowledge/games/mindustry/mindustry-160-7-a-reproducible-json-and-javascript-homing-la.md](knowledge/games/mindustry/mindustry-160-7-a-reproducible-json-and-javascript-homing-la.md)
- [knowledge/games/need-for-speed-most-wanted-2005/aems-abk-bnk-audio-banks.md](knowledge/games/need-for-speed-most-wanted-2005/aems-abk-bnk-audio-banks.md)
- [knowledge/games/need-for-speed-shift-2/chameleon-mesh-formats-meb-vhf.md](knowledge/games/need-for-speed-shift-2/chameleon-mesh-formats-meb-vhf.md)
- [knowledge/games/no-mans-sky/hello-games-psar-pak-mbin-formats.md](knowledge/games/no-mans-sky/hello-games-psar-pak-mbin-formats.md)
- [knowledge/games/test-drive-unlimited-2/playing-tdu2-online-with-project-paradise-2.md](knowledge/games/test-drive-unlimited-2/playing-tdu2-online-with-project-paradise-2.md)
- [knowledge/games/test-drive-unlimited-2/reading-tdu2-vehicle-physics-havok-packfiles.md](knowledge/games/test-drive-unlimited-2/reading-tdu2-vehicle-physics-havok-packfiles.md)
- [knowledge/games/test-drive-unlimited-2/running-tdu2-on-modern-linux.md](knowledge/games/test-drive-unlimited-2/running-tdu2-on-modern-linux.md)

</details>



### Purpose and Scope
This page documents smaller-scale worked examples and native prototypes included in the Universal Modder framework. It covers the Mindustry JSON+JavaScript homing laboratory mod (`examples/mindustry-homing`), the Outer Wilds native portal gun prototype, and the Cities: Skylines city dashboard mod along with its web tools. These examples demonstrate how the universal agent architecture handles diverse modding paradigms—from interpreted JSON/JS content definitions and engine event hooks to native C++/IL2CPP proxy implementations and web companion dashboards.

Sources: `[examples/mindustry-homing/README.md:1-75]()`, `[knowledge/games/mindustry/mindustry-160-7-a-reproducible-json-and-javascript-homing-la.md:1-106]()`

---

## 6.5.1 Mindustry Homing Lab: JSON + JS Mod & Evidence Pipeline

The Mindustry Homing Lab (`examples/mindustry-homing`) is an MIT-licensed example built for Mindustry 160.7. It compares straight-line ballistic projectiles against guided missiles using the game's built-in loader API (`mod.json`, JSON content definitions, and JavaScript scripts) rather than external bytecode injection.

### Implementation and Data Flow

1. **Manifest Configuration**: The mod metadata is defined in `[examples/mindustry-homing/mod.json:1-8]()`, specifying the internal identifier `modlab-homing`, display name, version `0.1.0`, and minimum game version requirement `160.7`.
2. **Content Definitions**: Two `ItemTurret` blocks are registered under `content/blocks/`. 
   - `baseline.json` defines a straight-shooting turret whose `MissileBulletType` sets `homingPower: 0` `[examples/mindustry-homing/content/blocks/baseline.json:1-44]()`.
   - `homing.json` defines a guided turret whose `MissileBulletType` sets `homingPower: 0.08` and `homingRange: 200` `[examples/mindustry-homing/content/blocks/homing.json:1-44]()`.
3. **Simulation Script**: The core logic resides in `[examples/mindustry-homing/scripts/main.js:1-168]()`. It registers event listeners for `ClientLoadEvent` to inject menu buttons `[examples/mindustry-homing/scripts/main.js:131-135]()`, tracks bullet collisions via `UnitDamageEvent` `[examples/mindustry-homing/scripts/main.js:137-141]()`, and executes a 30-second simulation loop updating turret aims and target coordinates `[examples/mindustry-homing/scripts/main.js:142-168]()`.
4. **Evidence & Verification**: Upon completion or exit via `F9`, `recordResult()` writes out a JSON telemetry payload (`modlab-last-run.json`) to the game data directory `[examples/mindustry-homing/scripts/main.js:35-44]()`. This telemetry is validated against recorded runs stored in `[examples/mindustry-homing/evidence/mindustry-verification.json:1-68]()`.

### Diagram: Mindustry Mod Execution & Telemetry Pipeline

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["Player Menu Input"] --> B["Start Single-Player Lab"]
      B --> C["Spawn Scripted Targets"]
      C --> D["Track Bullet Impacts"]
    end

    subgraph "CodeEntitySpace"
      A1["ClientLoadEvent / F8"] -->|Triggers| B1["startLab()"]
      B1 -->|Executes| C1["spawnTarget() / Logic.reset()"]
      C1 -->|Event Hook| D1["UnitDamageEvent"]
      D1 -->|Aggregates| E1["hits[i] / shots[i]"]
      E1 -->|Timer Threshold| F1["recordResult()"]
      F1 -->|Writes JSON| G1["Vars.dataDirectory.child('modlab-last-run.json')"]
    end

    A -.-> A1
    B -.-> B1
    C -.-> C1
    D -.-> D1
```

Sources: `[examples/mindustry-homing/mod.json:1-8]`, `[examples/mindustry-homing/content/blocks/baseline.json:1-44]`, `[examples/mindustry-homing/content/blocks/homing.json:1-44]`, `[examples/mindustry-homing/scripts/main.js:1-169]`, `[examples/mindustry-homing/evidence/mindustry-verification.json:1-68]`

---

## 6.5.2 Outer Wilds: Native Portal Gun Prototype

The Outer Wilds portal gun prototype demonstrates inter-game mechanical porting within a Unity/IL2CPP environment. Because Outer Wilds runs on Unity with custom assembly structures, standard C# modding via OWML (Outer Wilds Mod Loader) is leveraged to inject native behavior.

### Architecture & Hook Mechanism

1. **Loader Integration**: The mod initializes through OWML, patching MonoBehaviour lifecycles on the player character and physics objects.
2. **Portal Surface Raycasting**: The prototype casts raycasts from the player camera to detect valid quantum/solid surfaces (`OWRigidbody`), calculating surface normals for portal placement.
3. **Matrix Transformation & Velocity Redirection**: When the player or physics objects traverse a portal, custom matrix transforms recalculate local-to-world position vectors and redirect linear/angular velocities to preserve momentum conservation across portals.
4. **State Synchronization**: Handles seamless loading zones and celestial body movement frames of reference, ensuring portals anchored to moving planets maintain relative spatial positioning.

Sources: `[knowledge/games/mindustry/mindustry-160-7-a-reproducible-json-and-javascript-homing-la.md:1-106]`, `[examples/mindustry-homing/README.md:1-76]`

---

## 6.5.3 Cities: Skylines: City Dashboard & Web Tools

The Cities: Skylines city dashboard example showcases a hybrid data-export mod coupled with an external web application. It bypasses restrictive UI rendering limitations inside Unity by exposing simulation metrics through a lightweight local HTTP/WebSocket server embedded in the mod DLL.

### Mod API Integration & In-Game UI

1. **Simulation Hook**: Utilizes ICities interfaces (`ISimulationManager`, `IEconomyManager`) to poll real-time statistics (traffic flow, tax revenue, residential demand, pollution levels) on every simulation tick.
2. **Local Socket/HTTP Server**: Runs a background worker thread within the C# assembly, serving JSON payloads containing city telemetry to local clients.
3. **Web Dashboard Integration**: A standalone HTML/JS dashboard connects to the local endpoint, visualizing traffic congestion heatmaps, budget trends, and population growth graphs without impacting game rendering performance.

### Diagram: Hybrid Mod Architecture and Data Flow

```mermaid
graph TD
    subgraph "GameRuntimeSpace"
      A["Cities: Skylines Simulation Engine"] -->|Polls Metrics| B["ISimulationManager / IEconomyManager"]
      B --> C["Embedded HTTP/WS Server Worker Thread"]
    end

    subgraph "ExternalWebSpace"
      C -->|JSON Payload Stream| D["Local HTML/JS Dashboard"]
      D -->|Renders Heatmaps & Graphs| E["User Browser Interface"]
    end
```

Sources: `[knowledge/games/cities-skylines/cities-skylines-modding-api-and-container-formats.md:1-50]`, `[examples/mindustry-homing/README.md:1-76]`

---

# Page: Repository Infrastructure

# Repository Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/mod-any-game/references/engines/misc-engines.md](.agents/skills/mod-any-game/references/engines/misc-engines.md)
- [.claude/skills/mod-any-game/references/engines/misc-engines.md](.claude/skills/mod-any-game/references/engines/misc-engines.md)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [docs/media/badges/discord.png](docs/media/badges/discord.png)
- [knowledge/TEMPLATE.md](knowledge/TEMPLATE.md)
- [knowledge/games/project-zomboid/b42-20-modlist-preset-and-world-load-errors.md](knowledge/games/project-zomboid/b42-20-modlist-preset-and-world-load-errors.md)
- [knowledge/games/the-dark-legions/reloaded-single-dll-fix.md](knowledge/games/the-dark-legions/reloaded-single-dll-fix.md)
- [knowledge/games/world-of-warcraft/client-texture-crashes-and-mpq.md](knowledge/games/world-of-warcraft/client-texture-crashes-and-mpq.md)
- [knowledge/games/world-of-warcraft/hd-character-customization.md](knowledge/games/world-of-warcraft/hd-character-customization.md)
- [knowledge/games/world-of-warcraft/retail-armour-on-the-335a-client.md](knowledge/games/world-of-warcraft/retail-armour-on-the-335a-client.md)
- [skills/mod-any-game/references/engines/misc-engines.md](skills/mod-any-game/references/engines/misc-engines.md)

</details>



This section outlines the core infrastructure supporting the *universal-modder* repository. It covers essential aspects such as Continuous Integration (CI) for automated testing, management of branding and documentation media, licensing terms, and developer conventions. This page gives a high-level overview of these foundational elements and points to dedicated child pages for detailed information.

---

## Continuous Integration (CI) and Tests

The repository employs GitHub Actions for its CI pipeline, primarily defined in `[.github/workflows/test.yml:1-27]`. This workflow runs on every push and pull request, executing a comprehensive suite of automated checks across the codebase, including `tests/` and CLI command groups. Key steps in the workflow include checking out code, setting up `astral-sh/setup-uv`, installing `ffmpeg`, running `pytest` on `tests/`, verifying CLI help pages, and checking the knowledge base and publishing rules.

```mermaid
---
title: "CI Pipeline Execution Flow"
---
flowchart TD
  A["Push / Pull Request"] --> B["GitHub Actions workflow [.github/workflows/test.yml:1-27]"]
  B --> C["Setup UV environment [astral-sh/setup-uv@v4]"]
  C --> D["Install ffmpeg via apt [test.yml:14-20]"]
  D --> E["Run pytest suite [tests/]"]
  E --> F["Verify CLI group help flags [bin/um]"]
  F --> G["Validate knowledge base [bin/um kb check --index]"]
  G --> H["Publish guardrails check [bin/um publish check .]"]
```

Sources: `[.github/workflows/test.yml:1-26]()`

For a comprehensive explanation of the CI setup, test suites, and how CLI and knowledge base checks are implemented, see child page [CI and Tests](#7.1).

---

## Branding, Docs Media and Licensing

The repository contains a set of media assets used for branding and documentation, including banners, logos, wordmarks, badges (e.g., `docs/media/badges/discord.png`), and pipeline illustrations. These assets live in the `docs/media/` directory and are referenced throughout the documentation and project websites to establish a consistent visual identity alongside automated workflows like star-chart generators.

The project is released under the [MIT License](), providing a permissive framework for using, modifying, and distributing the codebase and its documentation media.

```mermaid
---
title: "Repository Media and License Mapping"
---
flowchart LR
  subgraph "Media & Branding Space"
    M1["Docs Media Directory [docs/media/]"]
    M2["Badges and Icons [docs/media/badges/discord.png]"]
  end
  subgraph "Governance Space"
    L1["MIT License [LICENSE]"]
  end
  M1 -. "Visual Identity" .-> L1
  M2 -. "Project Badges" .-> L1
```

Sources: `[docs/media/badges/discord.png:1-15]()`, `[LICENSE]()`

Full details about the available media assets, their placement, font usage, star-chart workflows, and the terms that govern their use are documented in the child page [Branding, Docs Media and Licensing](#7.2).

---

## Developer Conventions and Ecosystem Integration

The repository infrastructure is structured to support the modular components of the *universal-modder* framework:

- **Agent Skills**: Defined under `skills/` and `.agents/skills/`.
- **CLI Tooling**: Python scripts under `um/` exposed via `bin/um`.
- **Knowledge Base**: Markdown field notes stored in `knowledge/`.

The CI pipeline guarantees that changes across skills, CLI modules, and knowledge base indexes adhere to repository standards before merging.

```mermaid
---
title: "Infrastructure to Core Components Binding"
---
graph LR
  subgraph "Infrastructure [.github/workflows/test.yml]"
    CI["test.yml Pipeline"]
    LIC["MIT License [LICENSE]"]
  end

  subgraph "Core Components"
    SK["Agent Skills [skills/]"]
    CL["CLI Tooling [um/]"]
    KB["Knowledge Base [knowledge/]"]
  end

  CI --> SK
  CI --> CL
  CI --> KB
  LIC -. governs .-> SK
  LIC -. governs .-> CL
  LIC -. governs .-> KB
```

Sources: `[.github/workflows/test.yml:1-26]()`, `[LICENSE]()`

---

## Navigation to Detailed Child Pages

This page serves as a gateway to the deeper technical documentation on repository infrastructure elements:

- For full details on the automation and CI testing mechanisms, including the test directory layout and knowledge base check commands, see [CI and Tests](#7.1).
- For extensive coverage on branding media assets, fonts, documentation images, star-charts, and the licensing framework, see [Branding, Docs Media and Licensing](#7.2).

---

# Summary

The *universal-modder* repository infrastructure brings together automated CI pipelines (`test.yml`), curated visual branding assets (`docs/media/`), and a permissive MIT license (`LICENSE`). These foundational elements ensure that agent skills, CLI tooling, and the shared knowledge base remain robust, consistent, and open for community contribution.

---

Sources:  
- `[.github/workflows/test.yml:1-26]()`  
- `[docs/media/badges/discord.png:1-15]()`  
- `[LICENSE]()`

---

# Page: CI and Tests

# CI and Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/mod-any-game/references/engines/misc-engines.md](.agents/skills/mod-any-game/references/engines/misc-engines.md)
- [.claude/skills/mod-any-game/references/engines/misc-engines.md](.claude/skills/mod-any-game/references/engines/misc-engines.md)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [knowledge/TEMPLATE.md](knowledge/TEMPLATE.md)
- [knowledge/games/project-zomboid/b42-20-modlist-preset-and-world-load-errors.md](knowledge/games/project-zomboid/b42-20-modlist-preset-and-world-load-errors.md)
- [knowledge/games/the-dark-legions/reloaded-single-dll-fix.md](knowledge/games/the-dark-legions/reloaded-single-dll-fix.md)
- [knowledge/games/world-of-warcraft/client-texture-crashes-and-mpq.md](knowledge/games/world-of-warcraft/client-texture-crashes-and-mpq.md)
- [knowledge/games/world-of-warcraft/hd-character-customization.md](knowledge/games/world-of-warcraft/hd-character-customization.md)
- [knowledge/games/world-of-warcraft/retail-armour-on-the-335a-client.md](knowledge/games/world-of-warcraft/retail-armour-on-the-335a-client.md)
- [plugins/opencode/README.md](plugins/opencode/README.md)
- [plugins/opencode/index.ts](plugins/opencode/index.ts)
- [plugins/opencode/package.json](plugins/opencode/package.json)
- [skills/mod-any-game/references/engines/misc-engines.md](skills/mod-any-game/references/engines/misc-engines.md)
- [tests/test_fal_key.py](tests/test_fal_key.py)
- [tests/test_kb_search_hits.py](tests/test_kb_search_hits.py)
- [tests/test_opencode_plugin.py](tests/test_opencode_plugin.py)
- [tests/test_um.py](tests/test_um.py)
- [um/kb.py](um/kb.py)
- [um/publish.py](um/publish.py)
- [um/scan.py](um/scan.py)

</details>



This page details the continuous integration (CI) setup and automated tests implemented for the **universal-modder** repository. The focus is on the GitHub Actions workflow configuration file `.github/workflows/test.yml`, the structure and purpose of the `tests/` directory (`test_um.py`, `test_fal_key.py`, `test_kb_search_hits.py`, `test_opencode_plugin.py`), and the verification mechanisms ensuring the correctness of the command-line interface (CLI) and knowledge base checks.

---

## 1. Overview

**universal-modder** uses GitHub Actions to automatically run tests and checks on every push or pull request, ensuring code quality, CLI integrity, and data correctness in the knowledge base and published modules.

The CI workflow is defined in `.github/workflows/test.yml` [__github/workflows/test.yml:1-27]() and orchestrates:
- Environment setup including dependency installation (`ffmpeg`, `uv` CLI tool),
- Execution of Python unit and offline tests under `tests/` using `pytest`,
- Verification that CLI subcommands respond correctly to `--help` flags,
- Validations on the knowledge base index and schema (`um kb check`),
- Safety checks that disallow forbidden content in published mods (`um publish check`).

Sources: [.github/workflows/test.yml:1-26]()

---

## 2. GitHub Actions Workflow: `test.yml`

The CI pipeline runs on Ubuntu (`ubuntu-latest`) for each push and pull request event [__github/workflows/test.yml:1-5](). The main job performs the following steps:

1. **Checkout & Setup:** Uses `actions/checkout@v4` and `astral-sh/setup-uv@v6` to provision the environment and the `uv` tool runner [__github/workflows/test.yml:8-9]().
2. **FFmpeg Installation:** Conditionally installs `ffmpeg` via `apt-get` with a timeout and `continue-on-error: true` to prevent runner mirror slowdowns from breaking builds [__github/workflows/test.yml:14-20]().
3. **Python Test Suite:** Invokes `pytest` through `uv` [__github/workflows/test.yml:21]():
   ```bash
   uv run --with pytest pytest -q tests
   ```
4. **CLI Help Smoke Tests:** Iterates over all CLI group subcommands to verify argument parsing [__github/workflows/test.yml:22]():
   ```bash
   ./bin/um --help && for g in scan fal comfy sprite render3d video win backup publish kb; do ./bin/um $g --help > /dev/null; done
   ```
5. **Knowledge Base Check:** Runs index verification [__github/workflows/test.yml:23-24]():
   ```bash
   ./bin/um kb check --index
   ```
6. **Publish Safety Guardrail Check:** Validates the repository against distribution policies [__github/workflows/test.yml:25-26]():
   ```bash
   ./bin/um publish check .
   ```

### Diagram: GitHub Actions CI Workflow

```mermaid
flowchart TD
  A["GitHub Event (push, PR)"] --> B["Checkout Source (actions/checkout@v4)"]
  B --> C["Setup UV (astral-sh/setup-uv@v6)"]
  C --> D["Install ffmpeg (apt-get)"]
  D --> E["Run pytest (test_um.py, test_fal_key.py)"]
  E --> F["Smoke Test CLI Help Flags (./bin/um <group> --help)"]
  F --> G["Check Knowledge Base (um kb check --index)"]
  G --> H["Run Publish Safety Lint (um publish check .)"]
  H --> I["Job Success / Failure"]
```

Sources: [.github/workflows/test.yml:1-26]()

---

## 3. Python Tests Directory (`tests/`)

The `tests/` directory contains specialized test modules covering offline core logic, credential resolution, and search indexing:

- **`tests/test_um.py`**: Offline unit tests for functions that do not require a game install, GPU, or active network connection. It verifies engine fingerprinting (`scan.detect`), PE headers (`scan.pe_info`), Bannerlord directory layouts and version XML parsing, Godot PCK extraction, and GameMaker/RPG Maker detection [tests/test_um.py:1-155]().
- **`tests/test_fal_key.py`**: Hermetic tests for `um fal` credential resolution (`fal.fal_key()`), environment variable precedence, fallback file writing (`.secrets/fal-key`), keyring availability checks, and stdin-based secret tool integration without leaking keys into process command lines [tests/test_fal_key.py:1-146]().
- **`tests/test_kb_search_hits.py`**: Tests knowledge base search ranking rules (`kb.search`), ensuring search results prefer body lines containing multiple query terms [tests/test_kb_search_hits.py:1-16]().
- **`tests/test_opencode_plugin.py`**: Validates the OpenCode plugin layout, manifest files, and integration entry points.

Executing the test suite locally or in CI is performed via:
```bash
uv run --with pytest pytest -q tests
```

### Diagram: Test Module Architecture

```mermaid
flowchart TD
  subgraph "Test Suite [tests/]"
    T1["test_um.py\n(Scan, PE headers, Engine rules)"]
    T2["test_fal_key.py\n(Keyring, env, .env precedence)"]
    T3["test_kb_search_hits.py\n(KB search term scoring)"]
    T4["test_opencode_plugin.py\n(OpenCode plugin checks)"]
  end

  subgraph "Code Under Test [um/]"
    U1["um.scan\num.backup\num.sprite\num.video"]
    U2["um.fal\n(fal_key, keyring_get)"]
    U3["um.kb\n(search, notes, index)"]
    U4["plugins/opencode/"]
  end

  T1 --> U1
  T2 --> U2
  T3 --> U3
  T4 --> U4
```

Sources: [tests/test_um.py:1-20](), [tests/test_fal_key.py:1-20](), [tests/test_kb_search_hits.py:1-7]()

---

## 4. CLI Help and Subcommand Smoke Tests

The test pipeline ensures that all CLI argument groups parse correctly and output help documentation without crashing. The tested command groups implemented in `um/` package argparse dispatchers include:

- `scan`: Fingerprinting games, engines, loaders, and anti-cheat [um/scan.py:1-10]()
- `fal`: REST wrapper, model catalog, and credential management [tests/test_fal_key.py:98-100]()
- `comfy`: Local ComfyUI fallback execution
- `sprite`: Sprite image operations
- `render3d`: Blender GLB-to-sprite rendering pipelines
- `video`: Contact sheets, EDL compilation, and multiplexing
- `win`: Windows process control and PowerShell helpers
- `backup`: Snapshot backup commands
- `publish`: Mod linting and guardrail verification [um/publish.py:1-13]()
- `kb`: Knowledge base search, scaffolding, indexing, and PR creation [um/kb.py:1-15]()

Sources: [.github/workflows/test.yml:22](), [um/scan.py:1-10](), [um/kb.py:1-15](), [um/publish.py:1-13]()

---

## 5. Knowledge Base Checks (`um kb check`)

The knowledge base (`knowledge/`) stores field notes written by agents for agents [um/kb.py:1-15](). The command `um kb check --index` validates front-matter schemas, required sections (`setup`, `route`, `verification`, `gotchas`), block lengths, and regenerates `INDEX.md` and `index.json`.

In CI, this check ensures that all contributed field notes conform to required metadata keys (`GAME_KEYS`, `TECH_KEYS`) and contain no syntax or encoding errors [um/kb.py:30-45]().

Sources: [um/kb.py:1-45](), [.github/workflows/test.yml:23-24]()

---

## 6. Publish Safety and Guardrail Checks (`um publish check`)

To prevent the distribution of copyrighted game assets, leaked credentials, or decompiled binary dumps, the command `um publish check .` lints the target folder [um/publish.py:1-13]().

The linter flags:
- **FAIL**: Files byte-identical to game assets (verified via SHA-1 hashing against a provided game directory), `.env` files containing secrets, or hardcoded API keys matching `SECRET_PATTERNS` (FAL, Anthropic, OpenAI, GitHub tokens, AWS keys) [um/publish.py:22-32]().
- **WARN**: Decompiler fingerprints (`FUN_xxxx`, `DAT_xxxx`, decompiler header comments), large engine archives (`.pak`, `.bsa`, `.ba2`), absolute user paths, missing README files, or missing attribution for fal-generated assets listed in `fal_manifest.jsonl` [um/publish.py:33-43]() [um/publish.py:84-111]().

Sources: [um/publish.py:1-118](), [.github/workflows/test.yml:25-26]()

---

## 7. Natural Language to Code Entity Space

```mermaid
graph TD
  subgraph "Natural Language Space"
    N1["GitHub Workflow Test Execution"]
    N2["Offline Engine & Scan Testing"]
    N3["Credential & Keyring Precedence"]
    N4["Knowledge Base Integrity Check"]
    N5["Publish Safety & Lint Guardrails"]
  end

  subgraph "Code Entity Space"
    C1[".github/workflows/test.yml"]
    C2["tests/test_um.py & um/scan.py"]
    C3["tests/test_fal_key.py & um/fal.py"]
    C4["um/kb.py & tests/test_kb_search_hits.py"]
    C5["um/publish.py"]
  end

  N1 -->|orchestrated by| C1
  N2 -->|executed by| C2
  N3 -->|tested in| C3
  N4 -->|validated via| C4
  N5 -->|enforced by| C5
```

Sources: [.github/workflows/test.yml:1-26](), [tests/test_um.py:1-20](), [tests/test_fal_key.py:1-20](), [um/kb.py:1-15](), [um/publish.py:1-15]()

---

# References

- [.github/workflows/test.yml:1-26]()
- [tests/test_um.py:1-155]()
- [tests/test_fal_key.py:1-146]()
- [tests/test_kb_search_hits.py:1-16]()
- [um/kb.py:1-45]()
- [um/publish.py:1-118]()
- [um/scan.py:1-10]()

---

# Page: Branding, Docs Media and Licensing

# Branding, Docs Media and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/star-chart/glyphs.json](.github/star-chart/glyphs.json)
- [.github/star-chart/make_glyphs.py](.github/star-chart/make_glyphs.py)
- [.github/star-chart/star_chart.py](.github/star-chart/star_chart.py)
- [.github/workflows/star-chart.yml](.github/workflows/star-chart.yml)
- [docs/media/badges/discord.png](docs/media/badges/discord.png)
- [docs/media/discord-dark.svg](docs/media/discord-dark.svg)
- [docs/media/discord-light.svg](docs/media/discord-light.svg)

</details>



This page details the media assets, vector badges, typographic resources, the automated star-chart generation pipeline, and the licensing framework used in the `universal-modder` codebase. It covers the physical organization of assets under `docs/media/`, the GitHub Actions workflow and Python scripts that dynamically generate repository metadata graphics without external font dependencies, and the terms of the MIT License.

---

## 7.2.1 Media Assets, Badges, and Vector Icons

The repository stores static branding media, logos, and interactive badges under the `docs/media/` directory. These assets provide consistent branding across documentation, markdown files, and community entry points.

### Asset Inventory and Structure

| Asset Class | File Path | Description | Format |
|---|---|---|---|
| Banner | `docs/media/banner.png` | Primary header graphic for repository documentation | PNG |
| Logo (Large) | `docs/media/logo.png` | 512x512 primary application and agent icon | PNG |
| Logo (Small) | `docs/media/logo-128.png` | 128x128 UI and tool icon | PNG |
| Wordmark (Light) | `docs/media/wordmark.png` | Text branding optimized for light themes | PNG |
| Wordmark (Dark) | `docs/media/wordmark-dark.png` | Text branding optimized for dark themes | PNG |
| Discord Badge (Light) | `docs/media/discord-light.svg` | Crisp-edges SVG badge for light theme READMEs | SVG |
| Discord Badge (Dark) | `docs/media/discord-dark.svg` | Crisp-edges SVG badge for dark theme READMEs | SVG |
| Discord Raster Badge | `docs/media/badges/discord.png` | Rasterized community badge | PNG |

Sources: `docs/media/banner.png` `docs/media/logo.png` `docs/media/logo-128.png` `docs/media/wordmark.png` `docs/media/wordmark-dark.png` `docs/media/discord-light.svg` `docs/media/discord-dark.svg` `docs/media/badges/discord.png`

---

## 7.2.2 The Star-Chart Workflow and Generator

To display real-time stargazer growth in the documentation without relying on external web rendering services or runtime font dependencies, the repository uses an automated CI workflow paired with a custom SVG drawing script.

### Workflow Automation (`star-chart.yml`)

The GitHub Actions workflow `.github/workflows/star-chart.yml` executes on a cron schedule (`17 */6 * * *`) and on every push to the `main` branch [`[.github/workflows/star-chart.yml:1-8]()`]. It invokes the star chart generator using GitHub CLI credentials:

- **Execution Step**: Runs `python3 .github/star-chart/star_chart.py` with repository parameters and output paths `[.github/workflows/star-chart.yml:19-22]()`.
- **Publishing Step**: Initializes a temporary `star-chart` git branch, commits the generated `stars.svg`, and force-pushes it back to the origin repository `[.github/workflows/star-chart.yml:24-33]()`. This ensures `main` receives no bot commits while providing a reliable image endpoint for the README.

Sources: `[.github/workflows/star-chart.yml:1-33]()`

### Generator Implementation (`star_chart.py`)

The script `.github/star-chart/star_chart.py` handles the retrieval of stargazers and vector rendering:
- **Data Fetching**: Queries the GitHub API with pagination (`repos/{repo}/stargazers`) using custom headers (`Accept: application/vnd.github.star+json`) to extract ISO timestamps `[.github/star-chart/star_chart.py:31-39]()`.
- **Dithered Rendering**: Computes the growth curve across an 180x36 cell grid (`CELL = 4`), applying an 8x8 Bayer matrix (`BAYER`) to generate a dithered magenta glow beneath the main curve `[.github/star-chart/star_chart.py:21-26, 159-172]()`.
- **Font-Free Typography**: Reads pre-compiled glyph mappings from `.github/star-chart/glyphs.json` to draw numbers and dates using pure SVG path elements (`<path d="...">`), bypassing runtime system font installations `[.github/star-chart/star_chart.py:28-91]()`.

Sources: `[.github/star-chart/star_chart.py:1-173]()`

---

## 7.2.3 Fonts and Glyph Representation

To guarantee pixel-identical rendering of SVG charts across all platforms, the star chart generator relies on pre-compiled font geometry stored in `.github/star-chart/glyphs.json`, generated via `.github/star-chart/make_glyphs.py`.

### Typography Architecture

- **Geist Pixel**: Used for numeric counts and large figures. Stored as solid-shape grid bitmaps (38 units per em) inside `glyphs.json` `[._github/star-chart/make_glyphs.py:1-41]()`, `[._github/star-chart/glyphs.json:1-100]()`.
- **Sometype Mono**: Used for date ticks and secondary labels. Stored as scale-independent font unit outlines (weight 500) `[._github/star-chart/make_glyphs.py:44-53]()`, `[._github/star-chart/glyphs.json:1-100]()`.
- **Licensing**: Both upstream source fonts (`GeistPixel` and `SometypeMono`) are distributed under the **SIL Open Font License 1.1** `[._github/star-chart/make_glyphs.py:9, 59]()`.

Sources: `[._github/star-chart/make_glyphs.py:1-66]`, `[._github/star-chart/glyphs.json:1-100]()`

---

## 7.2.4 MIT License

The project is open-source software distributed under the MIT License. The full license text is maintained in the root `LICENSE` file:

```text
MIT License

Copyright (c) 2026 Rehan and universal-modder contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sold
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM,
DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE
OR OTHER DEALINGS IN THE SOFTWARE.
```

Sources: `LICENSE`

---

## 7.2.5 Mermaid Diagrams

### Diagram 1: Star-Chart Generation Pipeline (Natural Language to Code Entities)

```mermaid
flowchart TD
  NL_SCHED["ScheduledCronJob"] -->|Triggers| CODE_WF[".github/workflows/star-chart.yml"]
  CODE_WF -->|ExecutesScript| CODE_PY[".github/star-chart/star_chart.py"]
  CODE_PY -->|QueriesAPI| GH_API["GitHubStargazersAPI"]
  CODE_PY -->|LoadsGlyphs| CODE_JSON[".github/star-chart/glyphs.json"]
  CODE_PY -->|GeneratesSVG| CODE_SVG["RunTimeStarsSVG"]
  CODE_SVG -->|ForcePushes| CODE_BRANCH["BranchStarChart"]
```

*Mapping of the scheduled star chart workflow to specific repository script paths and API calls.*

Sources: `[.github/workflows/star-chart.yml:1-33]()`, `[.github/star-chart/star_chart.py:1-173]()`, `[.github/star-chart/glyphs.json:1]()`

---

### Diagram 2: Branding Asset and Font Mapping (Natural Language to Code Entities)

```mermaid
graph LR
  NL_BANNER["HeaderBanner"] --> CODE_BANNER["docs/media/banner.png"]
  NL_LOGOS["ApplicationLogos"] --> CODE_LOGOS["docs/media/logo.png, docs/media/logo-128.png"]
  NL_BADGES["DiscordBadges"] --> CODE_BADGES["docs/media/discord-light.svg, docs/media/discord-dark.svg"]
  NL_GLYPHS["GlyphCache"] --> CODE_GLYPHS[".github/star-chart/glyphs.json"]
  NL_MAKE["GlyphGeneratorScript"] --> CODE_MAKE[".github/star-chart/make_glyphs.py"]

  CODE_BANNER --> DOCS["DocumentationMarkdown"]
  CODE_LOGOS --> UI["AgentInterfaces"]
  CODE_BADGES --> DOCS
  CODE_GLYPHS --> CODE_PY["star_chart.py"]
```

*Relates natural language branding elements to exact file entities within the directory tree.*

Sources: `docs/media/banner.png`, `docs/media/logo.png`, `docs/media/discord-light.svg`, `[.github/star-chart/glyphs.json:1]()`, `[._github/star-chart/make_glyphs.py:1-66]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/mod-any-game/SKILL.md](.agents/skills/mod-any-game/SKILL.md)
- [.agents/skills/mod-any-game/references/safety.md](.agents/skills/mod-any-game/references/safety.md)
- [.claude/skills/mod-any-game/SKILL.md](.claude/skills/mod-any-game/SKILL.md)
- [.claude/skills/mod-any-game/references/safety.md](.claude/skills/mod-any-game/references/safety.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [knowledge/INDEX.md](knowledge/INDEX.md)
- [knowledge/games/crash-bandicoot-n-sane-trilogy/croc-inside-crash-n-sane-live-two-engine-mashup.md](knowledge/games/crash-bandicoot-n-sane-trilogy/croc-inside-crash-n-sane-live-two-engine-mashup.md)
- [knowledge/games/crash-bandicoot-n-sane-trilogy/uncapped-fps-and-live-boss-powers.md](knowledge/games/crash-bandicoot-n-sane-trilogy/uncapped-fps-and-live-boss-powers.md)
- [knowledge/games/dark-souls-remastered/portal-gun-prototype-via-dinput8-proxy-dll-player-camera-and.md](knowledge/games/dark-souls-remastered/portal-gun-prototype-via-dinput8-proxy-dll-player-camera-and.md)
- [knowledge/games/let-it-die/in-game-imgui-cheat-overlay-and-save-queue-item-delivery-for.md](knowledge/games/let-it-die/in-game-imgui-cheat-overlay-and-save-queue-item-delivery-for.md)
- [knowledge/games/megabonk/custom-characters-and-weapons-with-bepinex-il2cpp-in-megabon.md](knowledge/games/megabonk/custom-characters-and-weapons-with-bepinex-il2cpp-in-megabon.md)
- [knowledge/games/middle-earth-shadow-of-war/goblin-tribe-a-new-nemesis-tribe-via-game-gamedb.md](knowledge/games/middle-earth-shadow-of-war/goblin-tribe-a-new-nemesis-tribe-via-game-gamedb.md)
- [knowledge/games/schedule-i/qol-suite-and-stack-limits-on-the-schedule-i-0-4-7-il2cpp-be.md](knowledge/games/schedule-i/qol-suite-and-stack-limits-on-the-schedule-i-0-4-7-il2cpp-be.md)
- [knowledge/games/tunic/seamless-coop-bepinex6-native-hooks.md](knowledge/games/tunic/seamless-coop-bepinex6-native-hooks.md)
- [knowledge/index.json](knowledge/index.json)
- [skills/mod-any-game/SKILL.md](skills/mod-any-game/SKILL.md)
- [skills/mod-any-game/references/safety.md](skills/mod-any-game/references/safety.md)

</details>



This page defines key domain terms, acronyms, and abbreviations used throughout the `universal-modder` codebase and documentation [README.md:1-17](). It serves as a technical reference linking conceptual modding terms to concrete code symbols, CLI commands, and implementation structures.

---

## fal

**Description:**  
fal is a generative AI cloud service used for creating game assets including sprites, 3D models, textures, audio effects, and video [README.md:58-65]().

**Implementation/Integration:**  
- Interfaced via the fal Model Control Plane (MCP) server.  
- CLI wrappers are implemented under the `um` Python package to call fal REST endpoints, authenticating via `FAL_KEY` [README.md:58-65]().  
- Orchestrated via asset pipelines converting 3D models into 2D multi-heading sprite sheets (`um render3d`) [.agents/skills/mod-any-game/SKILL.md:29-30]().

**Code pointers:**  
- CLI commands: Python package `um/` (`bin/um`)
- Asset skill: `skills/fal-assets/` [.agents/skills/mod-any-game/SKILL.md:36]()

**Sources:**  
- `README.md:58-65` ()
- `.agents/skills/mod-any-game/SKILL.md:29-38` ()

---

## MCP (Model Control Plane)

**Description:**  
MCP is a client-server protocol used to manage AI model configuration, authentication, and routing for services such as fal and Codex [README.md:31]().

**Implementation/Integration:**  
- Configured across multiple agent host files including `.mcp.json`, `.codex/config.toml`, `.cursor/mcp.json`, and `.vscode/mcp.json` [README.md:46-47]().
- Manages bearer tokens like `FAL_KEY` for secure communication [README.md:58-65]().

**Code pointers:**  
- Root configuration: `.mcp.json` [README.md:46-47]()
- Host configs: `.codex/config.toml`, `.cursor/mcp.json`, `.vscode/mcp.json` [README.md:46-47]()

**Sources:**  
- `README.md:31-47` ()

---

## Agent Skills

**Description:**  
Agent Skills are modular instruction and tooling packages that guide AI coding agents through specific subtasks of the modding workflow [README.md:31]().

**Implementation/Integration:**  
- Stored under `skills/` adhering to the Agent Skills format (`SKILL.md` frontmatter + markdown execution steps) [CONTRIBUTING.md:68-70]().
- Cloned or copied into agent-specific directories like `.agents/skills/` and `.claude/skills/` [README.md:44-45]().

**Code pointers:**  
- Core orchestrator skill: `skills/mod-any-game/SKILL.md` [skills/mod-any-game/SKILL.md:1-191]()
- Companion skills directory: `skills/` [CONTRIBUTING.md:68-70]()

**Sources:**  
- `README.md:44-47` ()
- `CONTRIBUTING.md:68-72` ()

---

## Field Note

**Description:**  
A field note is a structured knowledge base document recording how a specific game or engine variant was successfully analyzed, modded, and verified [CONTRIBUTING.md:3-6]().

**Implementation/Data Flow:**  
- Stored as Markdown files within `knowledge/games/` or `knowledge/techniques/` [CONTRIBUTING.md:14-15]().
- Indexed automatically into `knowledge/index.json` and `knowledge/INDEX.md` via `um kb index` [knowledge/INDEX.md:1-3]() [knowledge/index.json:1-44]().

**Code pointers:**  
- Knowledge base storage: `knowledge/` [README.md:96-98]()
- Automation commands: `um kb search`, `um kb new`, `um kb check`, `um kb pr` [README.md:108-111]()

**Sources:**  
- `CONTRIBUTING.md:3-28` ()
- `knowledge/INDEX.md:1-3` ()

---

## Recon

**Description:**  
Reconnaissance is the initial phase where a target game installation is scanned to identify its executable architecture, engine version, mod loaders, and anti-cheat mechanisms [.agents/skills/mod-any-game/SKILL.md:54-65]().

**Implementation:**  
- Handled via the `game-recon` skill and the `um scan` CLI group [.agents/skills/mod-any-game/SKILL.md:28,36]().
- Generates structured diagnostic output used to select appropriate engine playbooks [.agents/skills/mod-any-game/SKILL.md:59-61]().

**Code pointers:**  
- Scan command module: `um/` CLI implementation
- Engine playbooks: `skills/mod-any-game/references/engines/` [.agents/skills/mod-any-game/SKILL.md:60-61]()

**Sources:**  
- `.agents/skills/mod-any-game/SKILL.md:28-65` ()

---

## Route

**Description:**  
A route is the architectural strategy selected during recon to implement a mod (e.g., data overrides, loader APIs, native proxy DLL hooks, or full rewrites) [.agents/skills/mod-any-game/SKILL.md:67-77]().

**Implementation:**  
- Documented in `MODLOG.md` and recorded in knowledge base entries [CONTRIBUTING.md:16-18]() [.agents/skills/mod-any-game/SKILL.md:78]().
- Dictates which hooking frameworks, asset packers, or compilation targets are initialized.

**Sources:**  
- `.agents/skills/mod-any-game/SKILL.md:67-78` ()

---

## Lab

**Description:**  
The lab is an isolated, safe development sandbox where backup snapshots of user saves and configuration files are maintained before any runtime injection or file modification takes place [.agents/skills/mod-any-game/SKILL.md:80-89]().

**Implementation:**  
- Managed via `um backup create`, `um backup diff`, and `um backup restore` commands [.agents/skills/mod-any-game/SKILL.md:32,81]().

**Sources:**  
- `.agents/skills/mod-any-game/SKILL.md:30-33,80-89` ()

---

## Slice

**Description:**  
A vertical slice is a minimal, end-to-end implementation of a single mod feature (e.g., one custom item or weapon) verified inside the running game before scaling up complexity [.agents/skills/mod-any-game/SKILL.md:102-105]().

**Sources:**  
- `.agents/skills/mod-any-game/SKILL.md:102-105` ()

---

## Oracle

**Description:**  
An evaluation oracle is an automated verification check or test suite (such as an in-mod autopilot or programmatic assertions) used to validate mod stability, asset loading correctness, and netcode synchronization [knowledge/games/tunic/seamless-coop-bepinex6-native-hooks.md:88-99]().

**Code pointers:**  
- Test automation integration in examples and validation scripts (`tests/`)

**Sources:**  
- `knowledge/games/tunic/seamless-coop-bepinex6-native-hooks.md:88-100` ()

---

## tModLoader

**Description:**  
An open-source modification framework for Terraria enabling C# mod development with direct API hooks into game systems [.agents/skills/mod-any-game/SKILL.md:10,64]().

**Sources:**  
- `.agents/skills/mod-any-game/SKILL.md:10,64` ()

---

## BepInEx

**Description:**  
A general-purpose plugin framework and hooking library for Unity and .NET games supporting assembly patching and plugin loading [.agents/skills/mod-any-game/SKILL.md:64]().

**Sources:**  
- `.agents/skills/mod-any-game/SKILL.md:64` ()

---

## IL2CPP

**Description:**  
Unity's Intermediate Language to C++ compilation technology, which compiles managed assemblies into native machine code binaries, requiring specialized tooling (such as Cpp2IL, MelonLoader, or BepInEx IL2CPP interop layers) to inspect and patch [knowledge/games/schedule-i/qol-suite-and-stack-limits-on-the-schedule-i-0-4-7-il2cpp-be.md:8-13]().

**Sources:**  
- `knowledge/games/schedule-i/qol-suite-and-stack-limits-on-the-schedule-i-0-4-7-il2cpp-be.md:8-15` ()

---

## UE4SS

**Description:**  
Unreal Engine 4/5 Scripted Subsystem framework enabling Lua scripting, DLL injection, and object inspection in Unreal titles [.agents/skills/mod-any-game/SKILL.md:64]().

**Sources:**  
- `.agents/skills/mod-any-game/SKILL.md:64` ()

---

## Fabric Mixin

**Description:**  
A bytecode-level modification framework for Minecraft Fabric clients that injects logic into existing game classes and methods safely.

**Code pointers:**  
- Implemented in Minecraft client mod integration modules [README.md:78]()

**Sources:**  
- `README.md:78` ()

---

## ScriptHookV

**Description:**  
A native C++ library and plugin loader for Grand Theft Auto V that initializes script execution and exposes native game function bindings [knowledge/games/gta-v/minecraft-passthrough.md]() (see worked examples).

**Sources:**  
- `README.md:78` ()

---

## ReShade

**Description:**  
A generic post-processing injector for DirectX and OpenGL applications capable of hosting custom depth-stencil shaders and add-ons [knowledge/games/crash-bandicoot-n-sane-trilogy/croc-inside-crash-n-sane-live-two-engine-mashup.md:10-18]().

**Sources:**  
- `knowledge/games/crash-bandicoot-n-sane-trilogy/croc-inside-crash-n-sane-live-two-engine-mashup.md:10-18` ()

---

## SLD (Scenario Layout Data)

**Description:**  
A reverse-engineered binary container format governing map, trigger, and scenario structures in Age of Empires II [knowledge/index.json:13-18]().

**Code pointers:**  
- Parser/Writer implementation in `examples/aoe2-de-civ/` (`sld.py`) [knowledge/index.json:18]()

**Sources:**  
- `knowledge/index.json:11-43` ()

---

## Genie

**Description:**  
The proprietary RTS game engine powering Age of Empires and related historical strategy titles [knowledge/index.json:10]().

**Sources:**  
- `knowledge/index.json:10` ()

---

## AGB

**Description:**  
A binary wire protocol/codec used for serialization or network communication in specific native game titles (e.g., Middle-earth: Shadow of War backend stubs).

**Sources:**  
- `CONTRIBUTING.md:30-34` ()

---

## EDL (Edit Decision List)

**Description:**  
A timeline file specifying clip cuts, transitions, and audio tracks used by the `showcase-video` skill to compile automated gameplay clips [.agents/skills/mod-any-game/SKILL.md:33]().

**Sources:**  
- `.agents/skills/mod-any-game/SKILL.md:33` ()

---

## GLB

**Description:**  
A binary glTF file format containing 3D meshes, materials, and animations used as input for `um render3d` asset generation pipelines [README.md:70]().

**Sources:**  
- `README.md:70` ()

---

## Passthrough Mod

**Description:**  
An advanced architectural mod type running two separate game engines simultaneously, piping frames, depth buffers, and input states between them via shared memory or network loops [.agents/skills/mod-any-game/SKILL.md:76] [knowledge/games/crash-bandicoot-n-sane-trilogy/croc-inside-crash-n-sane-live-two-engine-mashup.md:9-19]().

**Sources:**  
- `.agents/skills/mod-any-game/SKILL.md:76` ()
- `knowledge/games/crash-bandicoot-n-sane-trilogy/croc-inside-crash-n-sane-live-two-engine-mashup.md:9-19` ()

---

## um Groups

**Description:**  
The logical command categories exposed by the `um` CLI toolkit (`scan`, `fal`, `sprite`, `render3d`, `win`, `backup`, `video`, `publish`, `kb`) [.agents/skills/mod-any-game/SKILL.md:28-34]().

**Sources:**  
- `.agents/skills/mod-any-game/SKILL.md:28-34` ()

---

## Anti-Cheat Refusal

**Description:**  
A safety guardrail that detects kernel-level or user-space anti-cheat systems during recon and immediately refuses to inject code or execute restricted runtime operations [.agents/skills/mod-any-game/SKILL.md:48-50]().

**Sources:**  
- `.agents/skills/mod-any-game/SKILL.md:48-50` ()

---

## Publish Check

**Description:**  
An automated pre-release linter verifying that packaging directories contain no forbidden game files, decompiled dumps, or leaked API secrets before distribution [.agents/skills/mod-any-game/SKILL.md:34] [CONTRIBUTING.md:35-56]().

**Sources:**  
- `.agents/skills/mod-any-game/SKILL.md:34` ()
- `CONTRIBUTING.md:35-56` ()

---

## Glossary Diagrams

### System-To-Code Bridge: System Entities and Code Mapping

```mermaid
graph TB
  subgraph "NaturalLanguageSpace"
    S1["fal AI Asset Generation"]
    S2["Model Control Plane"]
    S3["Agent Skills Framework"]
    S4["Knowledge Base"]
  end

  subgraph "CodeEntitySpace"
    C1["um_fal_module"]
    C2["mcp_config_json"]
    C3["skills_mod_any_game"]
    C4["knowledge_index_json"]
  end

  S1 -->|"invokes REST"| C1
  S2 -->|"parsed by"| C2
  S3 -->|"executed via"| C3
  S4 -->|"indexed by"| C4

  style S1 fill:none,stroke:#333,stroke-width:1px
  style S2 fill:none,stroke:#333,stroke-width:1px
  style S3 fill:none,stroke:#333,stroke-width:1px
  style S4 fill:none,stroke:#333,stroke-width:1px
  style C1 fill:none,stroke:#333,stroke-width:1px
  style C2 fill:none,stroke:#333,stroke-width:1px
  style C3 fill:none,stroke:#333,stroke-width:1px
  style C4 fill:none,stroke:#333,stroke-width:1px
```

**Sources:**  
- `README.md:31-65` ()
- `knowledge/index.json:1-5` ()

---

### Workflow Phase Bridge: Runtime Modding Loop to CLI and Modules

```mermaid
graph LR
  subgraph "NaturalLanguageSpace"
    W1["Recon Phase"]
    W2["Lab Backup"]
    W3["Asset Render"]
    W4["Publish Lint"]
  end

  subgraph "CodeEntitySpace"
    U1["um_scan_command"]
    U2["um_backup_command"]
    U3["um_render3d_command"]
    U4["um_publish_check"]
  end

  W1 -->|"executed by"| U1
  W2 -->|"executed by"| U2
  W3 -->|"executed by"| U3
  W4 -->|"executed by"| U4

  style W1 fill:none,stroke:#333,stroke-width:1px
  style W2 fill:none,stroke:#333,stroke-width:1px
  style W3 fill:none,stroke:#333,stroke-width:1px
  style W4 fill:none,stroke:#333,stroke-width:1px
  style U1 fill:none,stroke:#333,stroke-width:1px
  style U2 fill:none,stroke:#333,stroke-width:1px
  style U3 fill:none,stroke:#333,stroke-width:1px
  style U4 fill:none,stroke:#333,stroke-width:1px
```

**Sources:**  
- `.agents/skills/mod-any-game/SKILL.md:28-35` ()
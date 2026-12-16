# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [README.md](README.md)

</details>



The `console-skill` package is a collection of eleven Claude Code skills designed to port PlayStation 2 games to native PC binaries utilizing `PS2Recomp` [README.md:1-11]. Instead of relying on traditional emulation, the system translates MIPS machine code into C++ and compiles it directly into a native application [README.md:10-14]. This wiki page provides a high-level overview of the repository architecture, skill directory standards, and links to detailed child documentation.

For installation specifics and plugin configurations, see [Installation and Plugin Manifests](#1.1). For details on the end-to-end porting pipeline and persistent tracking files, see [Porting Workflow and State Files](#1.2). For regulatory compliance and data safety protocols, see [Legal Guardrails](#1.3).

```mermaid
graph TD
Title["Natural Language to Code Entity Space: Skill Routing"]
NLP_Reverse["User prompt: reverse engineer ISO"] --> SkillRev["/console-skill:console-reverse"]
SkillRev --> ToolIso["console-reverse/iso.py"]
ToolIso --> SysCnf["SYSTEM.CNF"]
NLP_Anywhere["User prompt: package port for distribution"] --> SkillAny["/console-skill:console-anywhere"]
SkillAny --> ToolTargets["console-anywhere/targets.py"]
ToolTargets --> ManifestJson[".claude-plugin/plugin.json"]
```
Sources: `README.md:70-82`, `.claude-plugin/plugin.json:1-23`

---

## Repository Layout and Skill Convention

The repository is organized into individual skill directories, each corresponding to a distinct porting domain such as reverse engineering, backend emulation, graphics translation, or packaging [README.md:68-83]. Each skill directory follows a uniform layout convention containing instruction manuals, utility scripts, technical references, and code templates.

```mermaid
graph TD
Title["Skill Directory Architecture and Code Entities"]
SkillFolder["console-skill/console-*"] --> SkillMd["SKILL.md"]
SkillFolder --> PyScripts["Python Tools: iso.py, targets.py, stubs.py"]
SkillFolder --> RefDir["reference/ technical docs"]
SkillFolder --> TplDir["templates/ C++ / CMake templates"]
```
Sources: `README.md:44-52`, `.claude-plugin/plugin.json:22-23`

Sources: `README.md:44-52`, `.claude-plugin/plugin.json:1-23`

---

## 1.1 Installation and Plugin Manifests

The plugin is published for Claude Code via manifest files located in `.claude-plugin/`. These manifests declare the entry points, skill namespaces, repository metadata, and licensing information (`MIT`) [.claude-plugin/plugin.json:1-23]. Users can install the toolset either through the Claude Code marketplace registry or by cloning the repository directly [.claude-plugin/marketplace.json:1-18, README.md:27-52].

For full configuration options, plugin discovery mechanics, and distribution files, see [Installation and Plugin Manifests](#1.1).

Sources: `.claude-plugin/plugin.json:1-23`, `.claude-plugin/marketplace.json:1-18`, `README.md:27-52`

---

## 1.2 Porting Workflow and State Files

Porting a game from an original ISO to a fully functional, packaged native executable follows an iterative lifecycle: analysis, backend bootstrapping, asset extraction, gameplay modification, and cross-platform packaging [README.md:84-115]. Progress, crash logs, and design notes are persistently tracked across sessions via markdown state files (`console/STATE.md` and `console/design.md`), allowing sessions to resume seamlessly [README.md:86-90].

For a breakdown of each phase and the specific python tools utilized at every step, see [Porting Workflow and State Files](#1.2).

Sources: `README.md:84-115`

---

## 1.3 Legal Guardrails

Because the porting pipeline relies on commercial software assets, strict guardrails are enforced across all skills and packaging tools [README.md:23-25]. The architecture operates strictly under a "Bring Your Own Disc" model, ensuring that copyrighted game binaries, ISO images, BIOS files, and proprietary assets are never committed to repositories or distributed through mods [README.md:23-25]. 

For details on automated validation, distribution allow-lists, and compliance enforcement, see [Legal Guardrails](#1.3).

Sources: `README.md:23-25`

---

# Page: Installation and Plugin Manifests

# Installation and Plugin Manifests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [LICENSE](LICENSE)

</details>



## Purpose and Scope

This page covers the technical implementation of how the `console-skill` pack is structured, published, and discovered within the Claude Code ecosystem. It details the schema and parsing of `.claude-plugin/plugin.json`, the marketplace registry configuration in `.claude-plugin/marketplace.json`, how Claude Code performs skill discovery across the repository root, and the legal distribution framework defined by the MIT `LICENSE`.

Sources: [.claude-plugin/plugin.json:1-23](), [.claude-plugin/marketplace.json:1-18](), [LICENSE:1-21]()

---

## Plugin Manifest Architecture (`plugin.json`)

The primary configuration file that identifies the repository as a valid Claude Code plugin is `.claude-plugin/plugin.json`. This manifest defines core metadata, versioning, author details, repository links, keywords, and the root directory for skill scanning.

### Manifest Keys and Definitions

| Key | Type | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| `name` | string | Unique identifier for the plugin pack. | [.claude-plugin/plugin.json:2-2]() |
| `description` | string | Summary of the 11 porting and modding skills included. | [.claude-plugin/plugin.json:3-3]() |
| `version` | string | Semantic version of the plugin package (`1.0.0`). | [.claude-plugin/plugin.json:4-4]() |
| `author` | object | Creator metadata including name and portfolio URL. | [.claude-plugin/plugin.src:5-8]() |
| `repository` / `homepage` | string | URLs pointing to the public GitHub repository. | [.claude-plugin/plugin.json:9-10]() |
| `license` | string | Open-source license identifier (`MIT`). | [.claude-plugin/plugin.json:11-11]() |
| `keywords` | array | Discovery tags for search and categorization. | [.claude-plugin/plugin.json:12-21]() |
| `skills` | string | Target directory path where skill definitions reside (`./`). | [.claude-plugin/plugin.json:22-22]() |

Sources: [.claude-plugin/plugin.json:1-23]()

---

## Marketplace Integration (`marketplace.json`)

To allow distribution through official or custom Claude Code plugin marketplaces, the `.claude-plugin/marketplace.json` file provides registry-level metadata. It aggregates plugin definitions, point of origin sources, and marketplace ownership.

### Registry Schema

The marketplace manifest configures the global marketplace namespace (`console-skill`), links to the repository owner, and maps individual plugin entries to local or remote sources:

```json
{
  "$schema": "https://anthropic.com/claude-code/marketplace.schema.json",
  "name": "console-skill",
  "owner": {
    "name": "Jake Schincariol",
    "url": "https://opusjake.ai"
  },
  "plugins": [
    {
      "name": "console-skill",
      "source": "./",
      "category": "development",
      "homepage": "https://github.com/Jakeschincariol/console-skill"
    }
  ]
}
```

Sources: [.claude-plugin/marketplace.json:1-18]()

---

## Skill Discovery and Root Mapping

When Claude Code loads the `console-skill` plugin, it inspects [.claude-plugin/plugin.json]() to locate the skill root via the `"skills": "./"` property. The framework scans the repository root for subdirectories containing skill markdown definitions (`SKILL.md`) and Python utility modules.

### Diagram: Installation and Manifest Loading Flow

The following diagram maps natural language installation requests and Claude Code registry lookups to the underlying configuration files and code entities.

```mermaid
graph TD
    UserCmd["User Installation Request"] --> LoadMarketplace["Claude Marketplace Parser"]
        LoadMarketplace --> MarketplaceJSON[".claude-plugin/marketplace.json"]
        MarketplaceJSON --> ReadPlugin["Read Plugin Pointer source=./"]
        ReadPlugin --> PluginJSON[".claude-plugin/plugin.json"]
        PluginJSON --> ReadSkillsKey["Extract skills root path skills=./"]
        ReadSkillsKey --> SkillDiscovery["Scan Root Directory for SKILL.md"]
        SkillDiscovery --> ElevenSkills["Load 11 Porting Skills"]

    classDef code fill:#f9f,stroke:#333,stroke-width:2px;
    class MarketplaceJSON,PluginJSON,ReadSkillsKey code;
```

Sources: [.claude-plugin/plugin.json:1-23](), [.claude-plugin/marketplace.json:1-18]()

---

## Plugin Directory and Configuration Topology

To understand how configuration files interlock with the file system layout during installation, the architectural relationship between marketplace registry entries, plugin manifests, and skill directories is structured as follows:

### Diagram: Plugin Directory Layout and Manifest Resolution

```mermaid
graph TD
    RepoRoot["Repository Root /"] --> ClaudePluginDir[".claude-plugin/"]
        ClaudePluginDir --> MPJSON["marketplace.json"]
        ClaudePluginDir --> PJSON["plugin.json"]
    RepoRoot --> SkillDirs["Skill Subdirectories (11 Skills)"]
        SkillDirs --> ConsoleReverse["console-reverse/"]
        SkillDirs --> ConsoleAnywhere["console-anywhere/"]
    PJSON -->|References| SkillDirs
    MPJSON -->|References| PJSON

    classDef entity fill:#f9f,stroke:#333,stroke-width:1px;
    class MPJSON,PJSON,RepoRoot entity;
```

Sources: [.claude-plugin/plugin.json:1-23](), [.claude-plugin/marketplace.json:1-18]()

---

## Licensing and Distribution Terms

The entire codebase and toolset are distributed under the MIT License, granting permission for free use, modification, and distribution, provided the copyright notice and permission notice are preserved.

```text
MIT License

Copyright (c) 2026 Jake Schincariol

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction...
```

The open-source licensing model applies solely to the porting toolchain, scripts, and skills. Game assets, ISO images, and proprietary PlayStation 2 binaries are strictly excluded under legal guardrails (see [1.3 Legal Guardrails]()).

Sources: [LICENSE:1-21]()

---

# Page: Porting Workflow and State Files

# Porting Workflow and State Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [console-reverse/reference/pipeline.md](console-reverse/reference/pipeline.md)
- [console-reverse/templates/STATE.md](console-reverse/templates/STATE.md)
- [console-reverse/templates/design.md](console-reverse/templates/design.md)

</details>



## Purpose and Scope
This document specifies the end-to-end porting pipeline implemented by the `console-skill` plugin suite, tracking the transformation of a PlayStation 2 disc image (ISO) into a native PC/console executable via `PS2Recomp`. It details the architecture of persistent state management through `console/STATE.md` and `console/design.md`, and defines the skill delegation matrix governing which Claude skill operates during each phase of the porting lifecycle.

Sources: `[README.md:1-26]`, `[console-reverse/reference/pipeline.md:1-21]`

---

## 1. The End-to-End Porting Pipeline (ISO to Packaged Port)

The porting pipeline translates MIPS R5900 machine code into native C++ through a structured multi-phase workflow. The process relies on upstream `PS2Recomp` binaries (`ps2_analyzer`, `ps2_recomp`, and `ps2EntryRunner`) coordinated by python automation scripts located across the skill directories [README.md:1-14, console-reverse/reference/pipeline.md:8-16].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["UserDiscDump"] --> B["ReverseEngineer"]
    B --> C["BackendEngineer"]
    C --> D["Playtester"]
    D --> E["PlayAnywhere"]
    end

    subgraph "CodeEntitySpace"
    A -->|"iso.py boot"| F["SystemCnfAndElf"]
    B -->|"ghidra ExportPS2Functions.java"| G["FunctionMapCSV"]
    G -->|"ps2_recomp config.toml"| H["GeneratedCPPFiles"]
    H -->|"cmake --build build"| I["ps2EntryRunner"]
    I -->|"targets.py package"| J["DistributionFolder"]
    end

    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
    style F fill:none,stroke:none
    style G fill:none,stroke:none
    style H fill:none,stroke:none
    style I fill:none,stroke:none
    style J fill:none,stroke:none
```
*Diagram 1: End-to-end porting pipeline bridging user commands to underlying recompilation and packaging code entities.*

Sources: `[README.md:96-115]`, `[console-reverse/reference/pipeline.md:8-140]`

---

## 2. Persistent State Architecture (`console/STATE.md`)

Project state is maintained persistently across interactive sessions using `console/STATE.md`. This file acts as the shared memory plane read and written by all skills in the plugin suite [README.md:86-90].

```mermaid
graph TD
    subgraph "StateArchitecture"
    SM["console/STATE.md"] --> MD["GameMetadata"]
    SM --> WP["WorkspacePaths"]
    SM --> BC["BuildConfig"]
    SM --> PH["CurrentPhase"]
    SM --> RC["ActiveRunnerCommand"]
    SM --> ST["StubsAndSyscallsRegistry"]
    SM --> CR["CrashesAndStrikes"]
    end

    style SM fill:none,stroke:none
    style MD fill:none,stroke:none
    style WP fill:none,stroke:none
    style BC fill:none,stroke:none
    style PH fill:none,stroke:none
    style RC fill:none,stroke:none
    style ST fill:none,stroke:none
    style CR fill:none,stroke:none
```
*Diagram 2: Internal structural breakdown of persistent project state within the workspace.*

### Key State File Components
- **Game Metadata**: Records game `{{TITLE}}`, `{{SERIAL}}`, `{{REGION}}`, and `{{ELF_NAME}}` [console-reverse/templates/STATE.md:13-18].
- **Workspace Paths**: Tracks paths for the game workspace, console folder, disc image, extracted `cdRoot`, boot ELF, recompiler TOML configuration, and Ghidra CSV maps [console-reverse/templates/STATE.md:19-29].
- **Build Configuration**: Stores host environment data, build directory, CMake generator, C++ compiler (`COMPILER`), build type, runner executable path, and `.cpp` file count [console-reverse/templates/STATE.md:30-38].
- **Phase Management**: Enumerates phases from setup (`PHASE_SETUP = 0`) through input/menus (`PHASE_IO_MENUS = 5`) [console-reverse/templates/STATE.md:39-44].
- **Circuit Breaker**: Tracks repeated failure strikes (`state.py strike`) to halt automated guessing after three consecutive failures on the same issue [console-reverse/templates/STATE.md:65-67].

Sources: `[console-reverse/templates/STATE.md:1-79]`

---

## 3. Living Design Documentation (`console/design.md`)

Alongside `STATE.md`, the port maintains `console/design.md`, which records architectural observations of the game engine, menus, file layouts, and systems [console-reverse/templates/design.md:1-6].

| Section | Purpose | Data Source |
| :--- | :--- | :--- |
| **The Loop** | Moment-to-moment and session progression loops | User observation / PCSX2 |
| **Screens and Menus** | Boot order, state transitions, UI flow | In-game navigation |
| **Files on the Disc** | Catalog of archives, IRX modules, movies (`.PSS`) | `iso.py ls -r`, `elf.py info` |
| **Code Map** | Ghidra function addresses and entry points | `ExportPS2Functions.java` CSV |
| **Systems** | Subsystems (rendering, audio, input, physics) | Backend and runtime analysis |

Every statement in `design.md` must be designated as either `SEEN` (observed directly in the port, PCSX2, or Ghidra) or `SAID` (based on user recollection) until verified [console-reverse/templates/design.md:3-6].

Sources: `[console-reverse/templates/design.md:1-43]`

---

## 4. Skill Delegation Matrix Across Phases

Execution transitions across specific skills depending on the active porting phase:

| Phase ID | Phase Name | Primary Skill | Primary Tool / Script | Artifact Produced |
| :--- | :--- | :--- | :--- | :--- |
| `0` | `PHASE_SETUP` | `/console-reverse` | `state.py init` | `console/STATE.md` |
| `1` | `PHASE_EXTRACT` | `/console-reverse` | `iso.py`, `elf.py` | Extracted `cdRoot`, ELF info |
| `2` | `PHASE_FUNCTION_MAP` | `/console-reverse` | Ghidra script | Function CSV, Recompiler TOML |
| `3` | `PHASE_RECOMPILE` | `/console-reverse` | `ps2_recomp` | Generated C++ files |
| `4` | `PHASE_BUILD_RUN` | `/console-backend`, `/console-tester` | `ps2EntryRunner`, `run.py` | Compiled runner, crash logs |
| `5` | `PHASE_IO_MENUS` | `/console-graphics`, `/console-sound`, `/console-controller` | Asset and pad scripts | Textures, audio banks, controls |

Sources: `[README.md:70-83]`, `[console-reverse/templates/STATE.md:39-44]`

---

# Page: Legal Guardrails

# Legal Guardrails

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console-anywhere/reference/guard.md](console-anywhere/reference/guard.md)
- [console-reverse/reference/guardrails.md](console-reverse/reference/guardrails.md)

</details>



## Purpose and Scope
This page details the legal architecture, no-copyrighted-data policy, and Bring-Your-Own-Disc (BYOD) model implemented within the `console-skill` plugin. It outlines how automated guardrails enforced by `targets.py` prevent the redistribution of copyrighted PlayStation 2 media, binaries, and recompiled assets across all porting skills [console-anywhere/reference/guard.md:1-6]().

---

## 1. The Bring-Your-Own-Disc (BYOD) Model

The project architecture strictly separates the host runner environment, mod patches (`.pnach`, overrides, controller maps), and user-supplied copyrighted media. The repository and distribution packages ship without any game data, containing only an empty `game/` folder housing `PUT-YOUR-GAME-HERE.txt` [console-anywhere/reference/guard.md:15-15](). 

Players supply their own physical or digital disc image (`.iso`), which is extracted locally during the build phase via `iso.py` within the execution pipeline. The final player package remains compliant because it consists solely of host-native execution binaries and user-authored patches, requiring each end-user to provide their own valid disc dump [console-anywhere/reference/guard.md:40-47]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserSuppliedDisc"] -->|Extracts| B["LocalISODump"]
    end
    subgraph "CodeEntitySpace"
        B --> C["iso.py"]
        C --> D["targets.py"]
        D --> E["game/PUT-YOUR-GAME-HERE.txt"]
    end
    
    Sources: console-anywhere/reference/guard.md:15-47
```

Sources: `console-anywhere/reference/guard.md:15-47`

---

## 2. Game-Data Guard Enforcement

The guard mechanism operates during the packaging phase. Specifically, `targets.py package` constructs a staging copy of the build, executes automated checks against it, and blocks export if any restricted files are detected. Developers can also manually invoke `targets.py guard <folder>` to audit any local directory or mod repository before publishing [console-anywhere/reference/guard.md:3-5]().

### Refused Content Classifications

| Check Category | Detection Method & Signatures |
| --- | --- |
| **Disc Images** | Extensions `.iso`, `.bin`, `.img`, `.mdf`, `.mds`, `.nrg`, `.chd`, `.cso`, `.zso`, `.ecm`, `.cue`, `.ccd`, `.sub`, `.isz`, `.dax`; header signatures `CD001` (ISO 9660) or `MComprHD` (CHD) [console-anywhere/reference/guard.md:11-11]() |
| **PS2 Programs** | 32-bit ELF binaries with Machine ID 8 (MIPS) including main ELFs, overlays, and IRX modules [console-anywhere/reference/guard.md:12-12]() |
| **Disc File Names** | Filenames matching patterns like `SLUS_203.12`, `SYSTEM.CNF`, or any `.irx` file [console-anywhere/reference/guard.md:13-13]() |
| **Recompiled Code** | Files named `register_functions.cpp`, `ps2_recompiled_functions.h`, `ps2_recompiled_stubs.h`, or any C/C++ source under `runner/` or referencing `g_ps2RecompiledFunctionTable` [console-anywhere/reference/guard.md:14-14]() |
| **Game Directory** | Any contents inside `game/` other than `PUT-YOUR-GAME-HERE.txt` [console-anywhere/reference/guard.md:15-15]() |
| **File Size Limits** | Any individual file exceeding 512 MB [console-anywhere/reference/guard.md:16-16]() |

Permitted items include user `.pnach` patches, override `.cpp` files, controller mappings, local saves, and host runner binaries [console-anywhere/reference/guard.md:18-22]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        A["targets.py package"] --> B["StagingCopy"]
        B --> C["targets.py guard"]
        C -->|ViolationDetected| D["RefuseExport"]
        C -->|PassesValidation| E["FinalPlayerPackage"]
    end

    Sources: console-anywhere/reference/guard.md:3-16
```

Sources: `console-anywhere/reference/guard.md:3-16`

---

## 3. The Allowlist Mechanism (`dist-allow.txt`)

To accommodate legitimate large files or false positives (such as user-created settings binary files or custom cinematic video files), the system checks against an allowlist configuration located at `console/dist-allow.txt` [console-anywhere/reference/guard.md:24-33]().

- Each line must contain a shell glob pattern and an explicit reason preceded by a `#` character.
- Lines lacking a justification reason trigger a build error [console-anywhere/reference/guard.md:35-36]().
- The validation engine serializes approved exceptions into `.console-dist.json` for auditing [console-anywhere/reference/guard.md:36-36]().
- Claude automation scripts are strictly forbidden from modifying `dist-allow.txt` to permit disc images, ELFs, IRXs, or core runner sources [console-anywhere/reference/guard.md:37-38]().

```
# console/dist-allow.txt
settings.bin            # my own key bindings export, not from the disc
videos/intro-mine.mp4   # my own 600 MB intro video
```

Sources: `console-anywhere/reference/guard.md:24-38`

---

## 4. Cross-Skill Guardrails and Architectural Boundaries

Guardrails extend beyond packaging into daily development across all reverse-engineering and modding skills. Engineers and AI agents must adhere to strict operational constraints:

- **Never edit generated files directly**: Files within `runner/*.cpp` are machine-generated by PS2Recomp and will be overwritten. Changes must be routed through TOML configuration files, runtime C++ libraries, or game overrides [console-reverse/reference/guardrails.md:17-20]().
- **Isolate Layer Responsibilities**: Architectural boundaries prevent symptoms from being patched with localized hacks (e.g., inserting `if (pc == 0x...)` logic into shared runtimes instead of fixing system stubs or TOML bindings) [console-reverse/reference/guardrails.md:17-20]().

Sources: `console-reverse/reference/guardrails.md:17-20`

---

# Page: Analysis Skills

# Analysis Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console-reverse/SKILL.md](console-reverse/SKILL.md)
- [console-tester/SKILL.md](console-tester/SKILL.md)

</details>



The purpose of this section is to provide a high-level overview of the analysis skills in `console-skill`, which are responsible for inspecting the original PlayStation 2 game disc, reverse engineering its executable structure, running binaries under controlled environments, triaging runtime crashes, and managing backend stubs and syscall layers. 

For full technical details, consult the respective child pages:
- [console-reverse: ISO, ELF and State](#2.1)
- [console-tester: Run, Triage and A/B Diff](#2.2)
- [console-backend: Stubs, Syscalls and Runtime Layers](#2.3)

```mermaid
graph TD
    UserQuery["User Natural Language Query"] --> ReverseIntent["Port Setup & Reverse Engineering"]
    UserQuery --> TesterIntent["Execution, Soak, & Triage"]
    UserQuery --> BackendIntent["Syscalls & Runtime Stubs"]

    ReverseIntent --> StatePy["state.py"]
    ReverseIntent --> IsoPy["iso.py"]
    ReverseIntent --> ElfPy["elf.py"]

    TesterIntent --> RunPy["run.py"]
    TesterIntent --> TriagePy["triage.py"]
    TesterIntent --> AbDiffPy["abdiff.py"]

    BackendIntent --> StubsPy["stubs.py"]
    BackendIntent --> RuntimeLayer["ps2xRuntime / ps2xIOP"]

    subcode1["console-reverse/SKILL.md"]
    subcode2["console-tester/SKILL.md"]
```
Sources: `console-reverse/SKILL.md:30-42](), `[console-tester/SKILL.md:31-44]()

---

## 2.1 console-reverse: ISO, ELF and State

The `console-reverse` skill serves as the entry point for every porting session, converting user-owned disc images into structured recompiler projects [console-reverse/SKILL.md:4-21](). It maintains persistent workspace state in `console/STATE.md` and generates functional maps required by `ran-j/PS2Recomp` [console-reverse/SKILL.md:18-21]().

Key python tools managed by this skill include:
- `iso.py`: Inspects, extracts, and parses ISO 9660 disc images and raw 2352-byte dumps without reading them entirely into memory [console-reverse/SKILL.md:6-36]().
- `elf.py`: Inspects executable segments, calculates CRC-32 and PCSX2 CRCs, identifies IRX modules, and generates initial TOML configuration bindings [console-reverse/SKILL.md:7-38]().
- `state.py`: Initializes session state, tracks porting phases (`PHASE_SETUP` through `PHASE_IO_MENUS`), records build configurations, and logs strikes and crashes [console-reverse/SKILL.md:8-41]().

For details, see [console-reverse: ISO, ELF and State](#2.1).

```mermaid
graph TD
    ISO["Disc Image .iso / .bin"] -->|iso.py extract| DiscDir["console/disc/"]
    DiscDir -->|elf.py info| BootELF["Boot ELF Executable"]
    BootELF -->|elf.py toml| TOML["console/<serial>.toml"]
    TOML --> Recomp["PS2Recomp Engine"]
    StatePy["state.py"] --> StateMD["console/STATE.md"]
```
Sources: `console-reverse/SKILL.md:30-60]()

---

## 2.2 console-tester: Run, Triage and A/B Diff

The `console-tester` skill handles iterative execution, log parsing, crash ranking, and regression verification [console-tester/SKILL.md:3-12](). It ensures that every build runs under strict timeouts, prevents runaway processes, and categorizes failure states [console-tester/SKILL.md:18-24]().

Key utilities provided:
- `run.py`: Executes `ps2EntryRunner` with strict time limits, manages process trees, feeds scripted controller inputs, and archives logs in `console/runs/` [console-tester/SKILL.md:5-37]().
- `triage.py`: Parses runtime logs, clusters fatal errors by program counter (`PC`), queries Ghidra CSV symbol maps (`console/functions.csv`), and routes bugs to their respective skill owners [console-tester/SKILL.md:8-41]().
- `abdiff.py`: Performs register and memory divergence comparisons between PCSX2 dumps and the native port [console-tester/SKILL.md:9-43]().

For details, see [console-tester: Run, Triage and A/B Diff](#2.2).

```mermaid
graph TD
    RunPy["run.py boot/soak"] -->|Executes ELF| Runtime["ps2EntryRunner"]
    Runtime -->|Outputs Stdout/Stderr| LogFile["console/runs/latest.log"]
    LogFile --> TriagePy["triage.py scan"]
    TriagePy --> CSVMap["console/functions.csv"]
    CSVMap --> RankedBugs["Ranked Fix List & Owner Skill"]
    AbDiffPy["abdiff.py regs/mem"] --> PCSX2Comp["PCSX2 vs Port Divergence"]
```
Sources: `console-tester/SKILL.md:31-44]()

---

## 2.3 console-backend: Stubs, Syscalls and Runtime Layers

The `console-backend` skill bridges the gap between recompiled game code and native execution through runtime wrappers, IOP emulation layers, system call bindings, and stub management. When recompiled games invoke missing or unresolved functions, this skill provides the infrastructure to map, stub, or implement the required behavior.

Key capabilities include:
- `stubs.py`: Scans for missing bindings, manages stub generation, and registers syscall handlers.
- `ps2xRuntime` & `ps2xIOP`: Layering structures handling Emotion Engine (EE) execution environment and Input/Output Processor communication.
- TOML Bindings & Triage Stubs: Maps memory regions and hooks unhandled routines to prevent execution faults.

For details, see [console-backend: Stubs, Syscalls and Runtime Layers](#2.3).

```mermaid
graph TD
    RecompiledCode["Recompiled C++ Code"] --> SyscallLayer["ps2xRuntime / Syscall Handlers"]
    SyscallLayer --> StubsPy["stubs.py scan & handlers"]
    StubsPy --> IOPLayer["ps2xIOP Module Layer"]
    IOPLayer --> NativeBackend["Native OS System APIs"]
```
Sources: `console-reverse/SKILL.md:7-12](), `console-tester/SKILL.md:8-12]()

---

# Page: console-reverse: ISO, ELF and State

# console-reverse: ISO, ELF and State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console-reverse/SKILL.md](console-reverse/SKILL.md)
- [console-reverse/elf.py](console-reverse/elf.py)
- [console-reverse/iso.py](console-reverse/iso.py)
- [console-reverse/reference/ghidra-and-pcsx2.md](console-reverse/reference/ghidra-and-pcsx2.md)
- [console-reverse/reference/ps2-map.md](console-reverse/reference/ps2-map.md)
- [console-reverse/state.py](console-reverse/state.py)

</details>



## Purpose and Scope

The `console-reverse` skill serves as the primary entry point for porting PlayStation 2 games using `PS2Recomp`. It provides a structured, phase-driven pipeline that ingests a user-owned disc image, extracts file systems, inspects executable binaries (ELF and IRX modules), establishes project state files (`console/STATE.md` and `console/design.md`), and maps functions via Ghidra and PCSX2 references. This page details the implementation and data flow of the core command-line utility tools (`iso.py`, `elf.py`, and `state.py`) alongside the memory layout and debugging reference guides.

Sources: `console-reverse/SKILL.md:1-22`, `console-reverse/iso.py:1-15`, `console-reverse/elf.py:1-13`, `console-reverse/state.py:1-16`

---

## 1. Disc Analysis and Extraction (`iso.py`)

The `iso.py` script provides memory-efficient, streaming access to ISO 9660 disc images dumped from PS2 media without loading entire files into host memory. It supports plain 2048-byte sector images (`.iso`) and raw 2352-byte sector images (`.bin` in Mode 1 or Mode 2 Form 1 formats).

### Layout Detection and PVD Parsing

When an `IsoImage` instance is initialized (`[console-reverse/iso.py:44-60]()`), it detects the disc layout by scanning sector offsets (`[console-reverse/iso.py:82-99]`) and validates the Primary Volume Descriptor (PVD) at sector 16 (`[console-reverse/iso.py:140-153]()`). The root directory record is parsed to construct an in-memory directory entry tree (`[console-reverse/iso.py:155-168]`).

```mermaid
graph TD
    Start["User CLI input"] --> IsoInit["IsoImage.__init__ path"]
    IsoInit --> DetectLayout["_detect_layout sector size & data offset"]
    DetectLayout --> FindPVD["_find_pvd sector 16 CD001 check"]
    FindPVD --> ParsePVD["_parse_pvd extract volume blocks & root record"]
    ParsePVD --> Subcommands{"Subcommand executed?"}
    Subcommands -->|info| PrintInfo["Print volume id, size, completeness"]
    Subcommands -->|ls| ListDir["list_dir / iter_extent"]
    Subcommands -->|extract| ExtractFiles["Stream blocks to out directory"]
    Subcommands -->|plain| ConvertBin["Convert raw 2352 to 2048 iso"]
    Subcommands -->|boot| ReadCnf["Read SYSTEM.CNF boot ELF & serial"]

    style Start fill:none,stroke:#333,stroke-width:2px
    style IsoInit fill:none,stroke:#333,stroke-width:2px
    style DetectLayout fill:none,stroke:#333,stroke-width:2px
    style FindPVD fill:none,stroke:#333,stroke-width:2px
    style ParsePVD fill:none,stroke:#333,stroke-width:2px
    style Subcommands fill:none,stroke:#333,stroke-width:2px
    style PrintInfo fill:none,stroke:#333,stroke-width:2px
    style ListDir fill:none,stroke:#333,stroke-width:2px
    style ExtractFiles fill:none,stroke:#333,stroke-width:2px
    style ConvertBin fill:none,stroke:#333,stroke-width:2px
    style ReadCnf fill:none,stroke:#333,stroke-width:2px
```

*Figure 1: Disc image extraction and parsing flow bridging `iso.py` internal methods.*

Sources: `console-reverse/iso.py:44-168`

---

## 2. ELF Inspection and Configuration (`elf.py`)

The `elf.py` script parses PS2 boot ELFs (ELF32, little-endian, MIPS architecture) to inspect program headers, loadable segments, symbol tables, and compute game identifiers.

### Parsing and CRC Calculation

`parse_elf` reads the 52-byte ELF header and validates the `\x7FELF` magic bytes, 32-bit architecture (`data[4] == 1`), little-endian format (`data[5] == 1`), and `EM_MIPS` machine type (`8`) (`[console-reverse/elf.py:62-74]()`). It iterates through program headers to locate `PT_LOAD` segments (`[console-reverse/elf.py:88-100]()`).

`elf.py` computes two distinct CRCs required by the recompilation and emulation toolchain:
1. **Standard CRC-32**: Computed via `zlib.crc32` across the entire ELF binary (`[console-reverse/elf.py:142-143]()`). Used in runtime overrides (`PS2_REGISTER_GAME_OVERRIDE`).
2. **PCSX2 Game CRC**: Computed by XORing every little-endian 32-bit word (`[console-reverse/elf.py:146-157]()`). Used to determine `.pnach` patch file naming.

| Subcommand | Description | Code Reference |
| --- | --- | --- |
| `info` | Displays file type, entry point, `PT_LOAD` segments, sections, symbol count, and both CRCs. | `[console-reverse/elf.py:6-7]()` |
| `crc` | Prints standard CRC-32, PCSX2 game CRC, and expected `.pnach` filename. | `[console-reverse/elf.py:7]()` |
| `toml` | Generates a starter `PS2Recomp` TOML configuration file. | `[console-reverse/elf.py:8]()` |
| `serial` | Converts serial formats (`SLUS_203.12` $\leftrightarrow$ `SLUS-20312`) and resolves the region. | `[console-reverse/elf.py:9, 164-165]()` |

Sources: `console-reverse/elf.py:1-165`

---

## 3. Project State Management and Phase Bootstrap (`state.py`)

The `state.py` utility maintains project memory inside `console/STATE.md`, acting as the state machine that governs skill transitions across the porting lifecycle.

### Phase Progression Model

The porting pipeline progresses through six strict phases, enforced by `state.py phase <NAME>` (`[console-reverse/state.py:31-44]()`):

```mermaid
graph TD
    Phase0["PHASE_SETUP (0)<br/>toolchain & build dir"] --> Phase1["PHASE_EXTRACT (1)<br/>disc extraction & boot ELF"]
    Phase1 --> Phase2["PHASE_FUNCTION_MAP (2)<br/>Ghidra export & TOML config"]
    Phase2 --> Phase3["PHASE_RECOMPILE (3)<br/>ps2_recomp C++ generation"]
    Phase3 --> Phase4["PHASE_BUILD_RUN (4)<br/>ps2EntryRunner build & boot"]
    Phase4 --> Phase5["PHASE_IO_MENUS (5)<br/>I/O, input & menu navigation"]

    style Phase0 fill:none,stroke:#333,stroke-width:2px
    style Phase1 fill:none,stroke:#333,stroke-width:2px
    style Phase2 fill:none,stroke:#333,stroke-width:2px
    style Phase3 fill:none,stroke:#333,stroke-width:2px
    style Phase4 fill:none,stroke:#333,stroke-width:2px
    style Phase5 fill:none,stroke:#333,stroke-width:2px
```

*Figure 2: Phase progression model tracked by `state.py` and defined in `[console-reverse/state.py:31-44]`().*

### Detection and Initialization Logic

`state.py detect` scans the local workspace, checks for extracted disc assets, evaluates the `PS2Recomp` checkout, and parses `CMakeCache.txt` settings (`[console-reverse/state.py:98-186]()`). If `console/STATE.md` is missing, `state.py init` provisions it from templates (`[console-reverse/state.py:6-7]()`) while generating a comprehensive `.gitignore` rule set preventing game binaries and generated code from committing to version control (`[console-reverse/state.py:65-86]()`).

Sources: `console-reverse/state.py:1-186`, `console-reverse/SKILL.md:61-97`

---

## 4. PS2 Memory Map and Architecture Reference

Porting PS2 titles requires awareness of the Emotion Engine (EE) address space and EABI calling conventions.

### Emotion Engine Address Space

| Address Range | Component / View | Purpose & Notes |
| --- | --- | --- |
| `0x00000000` - `0x01FFFFFF` | RDRAM (32 MB) | Main guest application memory. Games typically link at `0x00100000` and above. |
| `0x20100000` - `0x21FFFFFF` | RDRAM Uncached Mirror | Direct physical mapping without cache overhead. |
| `0x30100000` - `0x31FFFFFF` | RDRAM Uncached Accelerated | Accelerated uncached mirror view. |
| `0x70000000` - `0x70003FFF` | Scratchpad RAM (16 KB) | High-speed on-chip fast memory. |
| `0x10000000` - `0x1000FFFF` | EE Hardware Registers | Timers, IPU, GIF, VIF0/VIF1, and DMAC control (`[console-reverse/reference/ps2-map.md:15]()`). |
| `0x11000000` - `0x1100FFFF` | VU0 / VU1 Memory | Micro memory and data memory. |
| `0x12000000` - `0x12001FFF` | GS Privileged Registers | Display setup and control/status register (`CSR`). |
| `0x1FC00000` - `0x1FFFFFFF` | Boot ROM (BIOS) | Unused by `PS2Recomp`, as kernel behaviors are reimplemented natively. |

### EABI Calling Convention

Function parameter passing follows standard MIPS conventions used by the PS2 SDK:
* **Arguments (`a0` - `a3`)**: Registers `4` to `7` hold the first four scalar or pointer arguments (`[console-reverse/reference/ps2-map.md:29-30]()`).
* **Extended Arguments (`t0` - `t3`)**: Registers `8` to `11` hold arguments five through eight (`[console-reverse/reference/ps2-map.md:31]()`).
* **Return Values (`v0`, `v1`)**: Registers `2` and `3` carry return values, with `v1` frequently designating syscall numbers (`[console-reverse/reference/ps2-map.md:32]()`).
* **Stack Pointer (`sp`)**: Register `29` (`[console-reverse/reference/ps2-map.md:33]()`).
* **Return Address (`ra`)**: Register `31`; call sites are located at `ra - 8` (`[console-reverse/reference/ps2-map.md:34]()`).

Sources: `console-reverse/reference/ps2-map.md:1-74`

---

## 5. Static Analysis & Dynamic Debugging (Ghidra & PCSX2)

Static and dynamic analysis bridges extracted binaries with native debugging workflows.

### Ghidra Workflow and Function Export

1. Install Ghidra along with the `ghidra-emotionengine-reloaded` extension to support R5900 Emotion Engine language parsing (`[console-reverse/reference/ghidra-and-pcsx2.md:11-14]()`).
2. Import the boot ELF from `console/disc/` and execute auto-analysis (`[console-reverse/reference/ghidra-and-pcsx2.md:15-16]()`).
3. Run the `ExportPS2Functions.java` script from the `PS2Recomp` toolset to generate the function map CSV and starter TOML (`[console-reverse/reference/ghidra-and-pcsx2.md:17-19]()`).

### A/B Debugging via Trace Overrides

When runtime divergences occur between PCSX2 (ground truth) and the recompiled native port, trace overrides can be injected into the build system to inspect register states and execution flow (`[console-reverse/reference/ghidra-and-pcsx2.md:74-108]()`). 

Sources: `console-reverse/reference/ghidra-and-pcsx2.md:1-118`

---

# Page: console-tester: Run, Triage and A/B Diff

# console-tester: Run, Triage and A/B Diff

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console-tester/SKILL.md](console-tester/SKILL.md)
- [console-tester/abdiff.py](console-tester/abdiff.py)
- [console-tester/reference/log-lines.md](console-tester/reference/log-lines.md)
- [console-tester/reference/test-protocol.md](console-tester/reference/test-protocol.md)
- [console-tester/run.py](console-tester/run.py)
- [console-tester/triage.py](console-tester/triage.py)

</details>



The `console-tester` skill provides the iteration engine for porting PS2 games via PS2Recomp. It automates execution timing, log capture, crash clustering, prioritization, and regression verification through three primary CLI tools: `run.py`, `triage.py`, and `abdiff.py` [console-tester/SKILL.md:1-14]().

---

## 1. Timed Execution and Process Control (`run.py`)

`run.py` handles bounded execution of recompiled PS2 game binaries (`ps2EntryRunner`). It prevents orphan processes, constrains context window explosion by maintaining bounded log buffers, and classifies execution outcomes into discrete terminal states (`PASS`, `HANG`, `CRASH`, `FAIL`) [console-tester/SKILL.md:5-7, console-tester/run.py:1-12]().

### Key Classes and Functions

- **`kill_tree(proc, grace)`**: Terminates the runner and its spawned child process tree. On POSIX platforms, it sends `SIGTERM` to the process group, waits for the grace period, and escalates to `SIGKILL` [console-tester/run.py:62-87](). On Windows, it invokes `taskkill /PID <pid> /T /F` [console-tester/run.py:64-74]().
- **`Capture`**: Thread-safe bounded log buffer class that tracks head lines, tail lines via `collections.deque(maxlen=keep)`, regular expression expectations, fatal markers, and issue counts [console-tester/run.py:95-151]().
- **`classify(timed_out, stopped_on_pass, returncode, capture, expects_given)`**: Evaluates execution metrics against captured logs and return codes to determine whether a run resulted in `PASS`, `HANG`, `CRASH`, or `FAIL` [console-tester/run.py:160-183]().

```mermaid
graph TD
    subgraph Natural_Language_Space["Natural Language Space"]
        RunCommand["Run the port under a timeout"]
        JudgeResult["Judge PASS, HANG, CRASH, FAIL"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        RunMain["run.py main()"] --> CaptureObj["Capture.add(line)"]
        CaptureObj --> ClassifyFn["classify()"]
        ClassifyFn --> Verdict["PASS / HANG / CRASH / FAIL"]
        RunMain --> KillTree["kill_tree(proc)"]
    end

    RunCommand --> RunMain
    JudgeResult --> Verdict

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [console-tester/SKILL.md:5-7](), [console-tester/run.py:62-183]()*

### Execution Flow and Verdicts

`run.py` supports `boot` (single execution), `soak` (repeated stress iterations), and `last` (inspection of prior runs) [console-tester/SKILL.md:13, console-tester/run.py:1-12](). 

| Verdict | Condition | Description |
| --- | --- | --- |
| `PASS` | All `--expect` patterns matched or timeout reached without fatal markers | Execution completed successfully or met milestones. |
| `HANG` | Timeout expired while expected log patterns remained unmatched | Process stalled; requires tail inspection. |
| `CRASH` | Presence of `FATAL_MARKERS`, non-zero exit code, or fatal signals | Game thread or runtime threw an unhandled exception [console-tester/SKILL.md:68, console-tester/run.py:26-34]. |
| `FAIL` | Clean exit prior to expectation fulfillment or timeout expiration | Early termination or missing milestone path. |

Sources: [console-tester/SKILL.md:62-70](), [console-tester/run.py:26-43](), [console-tester/run.py:160-183]()

---

## 2. Crash Log Parsing and Ranking (`triage.py`)

`triage.py` parses standard error and output logs emitted by the PS2Recomp runtime, clusters issues by program counter (PC), maps raw memory addresses to function names using Ghidra CSV exports, and assigns ownership to specific `/console-*` skills [console-tester/SKILL.md:7-9, console-tester/triage.py:1-11]().

### Log Parsing Architecture

Errors and warnings are matched via regular expressions defined in `RX` [console-tester/triage.py:23-58](). Issues are categorized into structured severity tiers (`TIERS`):

```mermaid
graph TD
    subgraph Natural_Language_Space["Natural Language Space"]
        RawLog["Raw Runtime Log File"]
        RankedList["Ranked Fix List with Skill Owners"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        RawLog --> TriageScan["triage.py scan()"]
        TriageScan --> RegexMatch["RX dictionary matching"]
        RegexMatch --> FuncMap["FunctionMap lookup (Ghidra CSV)"]
        FuncMap --> TierSort["TIERS sorting (0 to 8)"]
        TierSort --> RankedList
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [console-tester/SKILL.md:7-9](), [console-tester/triage.py:23-114](), [console-tester/triage.py:93-100]()

### Function Mapping and Stub Owners

- **`FunctionMap`**: Loads Ghidra CSV exports (`Name,Start,End,Size`) where `End` is exclusive, allowing binary search lookup of guest PCs [console-tester/SKILL.md:59, console-tester/triage.py:109-134]().
- **`STUB_OWNERS`**: Maps kernel stub name prefixes (e.g., `scePad`, `sceMc`, `sceGs`) to their respective plugin skills (`/console-controller`, `/console-saves`, `/console-graphics`) and implementation files [console-tester/triage.py:62-91]().

Sources: [console-tester/SKILL.md:58-60](), [console-tester/reference/log-lines.md:39-56](), [console-tester/triage.py:23-134]()

---

## 3. A/B Comparison (`abdiff.py`)

`abdiff.py` compares execution state between original hardware/PCSX2 runs (Side A) and recompiled port runs (Side B) [console-tester/abdiff.py:1-10]().

### Key Functions

- **`canonical(name)`**: Normalizes register names, stripping `$` prefixes, converting aliases (e.g., `r0` to `zero`, `s8` to `fp`), and mapping numbered GPR references (`gpr[4]`) to standard MIPS names (`a0`) [console-tester/abdiff.py:31-40]().
- **`load_regs(path)`**: Parses register dumps from JSON objects or text files containing key-value pairs (`name=value`) [console-tester/abdiff.py:87-123]().
- **`diff_regs(a, b, width, only, ignore)`**: Computes differences between two register sets at 32, 64, or 128-bit widths, generating XOR masks for diverging values [console-tester/abdiff.py:131-150]().

```mermaid
graph TD
    subgraph Natural_Language_Space["Natural Language Space"]
        PCSX2State["PCSX2 Ground Truth State (JSON/Bin)"]
        PortState["Port Runtime Trace / Bin Dump"]
        DivergenceReport["First Divergence & XOR Delta"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        PCSX2State --> LoadRegs["abdiff.py load_regs()"]
        PortState --> LoadRegs
        LoadRegs --> Canonical["canonical() & parse_value()"]
        Canonical --> DiffRegs["abdiff.py diff_regs()"]
        DiffRegs --> DivergenceReport
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [console-tester/abdiff.py:1-10](), [console-tester/abdiff.py:31-150]()*

Sources: [console-tester/abdiff.py:1-150]()

---

## 4. Test Protocol and Log References

The testing protocol enforces systematic triage to prevent context pollution and redundant builds [console-tester/reference/test-protocol.md:9-14]().

### Standard Test Protocol Steps
1. **Read `console/STATE.md`**: Retrieve the exact runner path, ELF path, and build directory [console-tester/SKILL.md:78-79]().
2. **Incremental Build**: Execute `cmake --build <build dir>` without cleaning [console-tester/SKILL.md:80]().
3. **Timed Run**: Execute `run.py boot` with short timeouts (10–15s for boot, 30s for menus) and appropriate `--expect` flags [console-tester/SKILL.md:81-82]().
4. **Triage**: Run `triage.py scan` on the latest log to isolate fatal markers or missing symbols [console-tester/SKILL.md:84-85]().
5. **Circuit Breaker**: If three successive fix attempts fail on the same crash, halt guessing, inspect Ghidra disassembly, and perform PCSX2 A/B verification using `abdiff.py` [console-tester/SKILL.md:94-96]().

Sources: [console-tester/SKILL.md:73-97](), [console-tester/reference/test-protocol.md:1-131]()

---

# Page: console-backend: Stubs, Syscalls and Runtime Layers

# console-backend: Stubs, Syscalls and Runtime Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console-backend/SKILL.md](console-backend/SKILL.md)
- [console-backend/reference/runtime-layers.md](console-backend/reference/runtime-layers.md)
- [console-backend/stubs.py](console-backend/stubs.py)

</details>



The purpose of this page is to detail the architecture and tooling of `console-backend`, the skill responsible for engineering the runtime environment that executes recompiled PlayStation 2 games. This page covers the `stubs.py` command-line utility, the layering model between `ps2xRuntime` and `ps2xIOP`, TOML binding strategies, and triage stubs.

---

## 1. Architectural Layers and Code Layout

The recompiled game relies on three distinct execution layers. Recompiled guest functions operate directly on host memory (`rdram`) and register contexts (`R5900Context`), while kernel operations, SDK stubs, and device interactions are channeled through the runtime library and I/O Processor (IOP) layers.

```mermaid
graph TD
    subgraph "Natural Language Space"
        GameLogic["Recompiled Game Logic"]
        KernelSyscall["Kernel Syscalls"]
        IOPRpc["IOP RPC Request"]
    end

    subgraph "Code Entity Space"
        Runner["ps2xRuntime/src/runner/*.cpp"]
        Dispatcher["ps2xRuntime/src/lib/Kernel/Syscalls/Dispatcher.cpp"]
        StubsDir["ps2xRuntime/src/lib/Kernel/Stubs/*.cpp"]
        IOPHost["ps2xRuntime/src/lib/ps2_iop_host.cpp"]
        PS2IOP["ps2xIOP (R3000A Interpreter)"]
    end

    GameLogic -->|Calls guest PC| Runner
    Runner -->|Dispatches via table| Dispatcher
    Runner -->|JAL to stub| StubsDir
    Dispatcher -->|SIF RPC| IOPHost
    IOPHost -->|Delivers to IRX| PS2IOP
```
*Figure 1: Bridge from execution concepts to physical code entities across runtime layers.*

Sources: `[console-backend/SKILL.md:18-62]()`, `[console-backend/reference/runtime-layers.md:8-15]()`

---

## 2. The `stubs.py` CLI Tool

The `stubs.py` tool scans runtime logs generated by `/console-tester` or standard output captures, categorizes every missing handler, unimplemented stub, or syscall TODO, and ranks them by occurrence count and initial appearance PC/RA [console-backend/SKILL.md:1-13]().

### Subcommands and Operational Flow

```mermaid
graph TD
    LogFile["console/runs/latest.log"] -->|stubs.py scan| ScanCmd["Parse Unimplemented Stubs & Syscalls"]
    ScanCmd -->|Ranked Output| RankTable["Markdown Table / JSON"]
    RepoPath["--repo PS2Recomp"] -->|stubs.py handlers| HandlerList["Inspect PS2_SYSCALL_LIST & PS2_STUB_LIST"]
    RepoPath -->|stubs.py syscall| SyscallName["Resolve Syscall Number & File"]
```
*Figure 2: Data flow of `stubs.py` subcommands interacting with runtime logs and source checkouts.*

- `scan`: Reads runtime logs line-by-line, matching log lines such as `Unimplemented PS2 stub called` or `[Syscall TODO]`. It extracts counts, first PC, and RA, and maps them to the appropriate fix tool [console-backend/SKILL.md:5-13]().
- `handlers`: Inspects `ps2xRuntime/include/ps2_call_list.h` and `Kernel/Syscalls/Dispatcher.cpp` to list actual handler names, mapping them to their corresponding source files [console-backend/stubs.py:8-9]().
- `syscall`: Resolves a given EE kernel syscall number (including negative interrupt-context numbers like `-0x1A`) to its name and handler file [console-backend/stubs.py:10-11]().

Sources: `[console-backend/SKILL.md:30-40]()`, `[console-backend/stubs.py:1-92]()`

---

## 3. Syscalls, Stubs, and Dispatch Mechanics

The runtime uses strict address-based dispatching combined with dynamic symbol and syscall binding tables [console-backend/reference/runtime-layers.md:16-20]().

### Dispatch Architecture

- **Stub Resolution**: A `jal` instruction to a bound stub invokes a wrapper that updates `ctx->pc` and calls the underlying function in `Kernel/Stubs/*.cpp` or `Kernel/Syscalls/*.cpp` [console-backend/reference/runtime-layers.md:26](). Unbound stubs trigger `TODO_NAMED("<name>")`, logging the PC and RA before throwing an exception [console-backend/reference/runtime-layers.md:27]().
- **Syscall Dispatch**: Syscalls are handled by `runtime->handleSyscall(rdram, ctx, encoded)` [console-backend/reference/runtime-layers.md:29]() which delegates to `ps2xRuntime/src/lib/Kernel/Syscalls/Dispatcher.cpp` [console-backend/SKILL.md:47](). Unknown syscall numbers log `[Syscall TODO]` and safely return `0` so execution can proceed [console-backend/reference/runtime-layers.md:29](). Negative syscall numbers represent interrupt-context (`i`) variants and are cast explicitly in the dispatcher switch statement [console-backend/reference/runtime-layers.md:108]().

```cpp
// Example: Negative interrupt-context syscall mapping in Dispatcher.cpp
case static_cast<uint32_t>(-0x1A):
    // Maps to iEnableIntc
    break;
```

Sources: `[console-backend/SKILL.md:46-48]()`, `[console-backend/reference/runtime-layers.md:16-33]()`, `[console-backend/stubs.py:27-57]()`

---

## 4. Triage Stubs and Game Overrides

When encountering unmapped functions or blocking stubs during early bring-up, developers utilize triage stubs (`ret0`, `ret1`, `reta0`) to test execution flow without fully implementing complex subsystems [console-backend/reference/runtime-layers.md:48-50]().

### Game Override Injection

To inspect arguments passed to an unimplemented or mysterious stub at a specific program counter address, a game override probe can be registered using `runtime.replaceFunction` [console-backend/reference/runtime-layers.md:66-96]() and macro registration `PS2_REGISTER_GAME_OVERRIDE` [console-backend/reference/runtime-layers.md:95]().

```mermaid
graph TD
    ProbeStart["Game Execution Reaches 0x00123456"] -->|Triggered via override| ProbeFn["slus20312Probe00123456()"]
    ProbeFn --> ReadRegs["Extract a0-a3 via getRegU32()"]
    ProbeFn --> ReadMem["Inspect rdram pointer via getMemPtr()"]
    ProbeFn --> SetRet["Set return value via setReturnS32(ctx, 0)"]
    ProbeFn --> RestorePC["Advance PC via ctx->pc = getRegU32(ctx, 31)"]
    RestorePC --> ResumeGame["Game Continues Execution"]
```
*Figure 3: Execution and data flow when executing a diagnostic probe override.*

Sources: `[console-backend/SKILL.md:94-97]()`, `[console-backend/reference/runtime-layers.md:48-96]()`

---

## 5. The IOP Subsystem (`ps2xIOP`)

The IOP subsystem (`ps2xIOP`) runs the game's original IRX modules via an R3000A interpreter paired with a virtual IOP kernel, operating without a physical PS2 BIOS ROM [console-backend/reference/runtime-layers.md:115-116](). 

- **RPC and SIF Handling**: SIF remote procedure calls are routed through `Kernel/Syscalls/RPC.cpp` and `ps2_iop_host.cpp` to the appropriate IRX module [console-backend/reference/runtime-layers.md:30]().
- **HLE Services**: Generic High-Level Emulation (HLE) services are provided for core modules such as `MCSERV` (SIDs `0x80000400`, `0x80000480`), `LIBSD` (SID `0x80000701`), and `DBCMAN` (SID `0x80001300`) [console-backend/reference/runtime-layers.md:117]().

Sources: `[console-backend/reference/runtime-layers.md:114-118]()`

---

# Page: Asset and Content Skills

# Asset and Content Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console-graphics/SKILL.md](console-graphics/SKILL.md)
- [console-levels/SKILL.md](console-levels/SKILL.md)
- [console-sound/SKILL.md](console-sound/SKILL.md)

</details>



This page provides a high-level overview of the asset and content skills in `console-skill`, which handle graphics, audio, and level/archive data assets for porting PlayStation 2 games via `PS2Recomp`. These skills operate on the user's own extracted disc files, dumping, converting, modifying, and repacking assets so that they can be read directly by the port's runtime without rebuilding an ISO image.

For detailed documentation, refer to the child pages:
- [console-graphics](#3.1) — TIM2 texture conversion, widescreen patch scanning, and GS DMA packet parsing.
- [console-sound](#3.2) — VAG decode/encode via `vag.py`, game audio pipelines, and VAG format references.
- [console-levels](#3.3) — `datascan.py` archive mapping, container formats, and level editing workflows.

---

## 3.1. console-graphics

The `console-graphics` skill manages what the player sees on screen, interacting with textures, widescreen camera adjustments, and Graphics Synthesizer (GS) packet inspection [console-graphics/SKILL.md:4-13](). It converts PS2 `TIM2` textures (`.tm2`) into PNG files for editing, rebuilds them while preserving GS registers and palettes, and inserts modified TIM2 blobs back into game archives [console-graphics/SKILL.md:6-9](). It also scans the main ELF for 4:3 aspect ratio and Field of View (FOV) constants, generating 16:9 patch candidates [console-graphics/SKILL.md:9-10]().

At runtime, generated packets are processed by software rendering components in the port, such as `ps2_frontend.cpp` and `gs_cpu_backend.cpp`, which render primitives using textures and CLUTs loaded from GS memory [console-graphics/SKILL.md:70-74](). Rebuilt textures and patches are stored under `console/textures/` and `console/patches/`, leaving the original disc images untouched [console-graphics/SKILL.md:13]().

For details, see [console-graphics](#3.1).

```mermaid
graph TD
    A["User Extracted Disc"] --> B["tim2.py topng"]
    B --> C["console/textures/png/"]
    C --> D["User Editing"]
    D --> E["tim2.py frompng"]
    E --> F["console/textures/new/"]
    F --> G["Runtime cdRoot"]
    H["widescreen.py scan"] --> I["console/patches/widescreen-try.pnach"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Texture and Widescreen Pipeline Workflow*

Sources:
- `console-graphics/SKILL.md:4-13`
- `console-graphics/SKILL.md:70-74`

---

## 3.2. console-sound

The `console-sound` skill extracts, decodes, replaces, and encodes audio assets, specializing in Sony's SPU2 ADPCM format (`.vag` files and sound banks) [console-sound/SKILL.md:4-8](). Using `vag.py`, it decodes VAG files and sound bank components (`.bd` / `.hd`) into standard 16-bit PCM WAV files, extracts embedded VAG streams from archives, and encodes edited WAV files back into VAG format matching original sample rates, loop points, and size limitations [console-sound/SKILL.md:4-8]().

The decoding logic mirrors the `PS2Recomp` runtime (`ps2_audio_vag.cpp`), ensuring fidelity between original hardware playback and the port [console-sound/SKILL.md:20-21](). Processed and generated audio files are placed under `console/audio/` [console-sound/SKILL.md:7]().

For details, see [console-sound](#3.2).

```mermaid
graph TD
    A["Disc Audio / VAG / .BD"] --> B["vag.py towav / split"]
    B --> C["16-bit PCM WAV"]
    C --> D["Audio Editor / Loop Points"]
    D --> E["vag.py fromwav"]
    E --> F["Rebuilt VAG File"]
    F --> G["Runtime cdRoot / SPU2 Simulation"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Audio Conversion and Repacking Pipeline*

Sources:
- `console-sound/SKILL.md:4-8`
- `console-sound/SKILL.md:20-21`

---

## 3.3. console-levels

The `console-levels` skill maps disc contents, analyzes file entropies and magic numbers, unpacks container formats (such as CRI AFS archives and custom table-of-contents structures), and handles the repacking workflow for modified level data [console-levels/SKILL.md:4-9](). Using `datascan.py`, it inventories directory layouts, reads runtime logs to identify which files are loaded during specific stages, and diffs binary data structures to assist reverse-engineering efforts [console-levels/SKILL.md:4-9]().

When repacking archives (`datascan.py repack`), original alignments and slot sizes are maintained whenever possible, or safely recalculated if modifications expand individual entries, ensuring the runtime can continue loading files seamlessly from the extracted disc folder (`cdRoot`) [console-levels/SKILL.md:22-23,83-88]().

For details, see [console-levels](#3.3).

Sources:
- `console-levels/SKILL.md:4-9`
- `console-levels/SKILL.md:22-23`
- `console-levels/SKILL.md:83-88`

---

## Asset Processing & Pipeline Map

The following diagram maps natural language requests and asset operations to the specific Python tools and codebase entities responsible for executing them across the graphics, sound, and level subsystems.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Dump textures / Repaint"]
        NL2["Rip music / Replace VAG"]
        NL3["Unpack level archive / Map disc"]
    end

    subgraph "Code Entity Space"
        NL1 --> T1["tim2.py"]
        NL2 --> T2["vag.py"]
        NL3 --> T3["datascan.py"]

        T1 --> C1["console-graphics"]
        T2 --> C2["console-sound"]
        T3 --> C3["console-levels"]

        C1 --> R1["ps2_frontend.cpp / gs_cpu_backend.cpp"]
        C2 --> R2["ps2_audio_vag.cpp / ps2_audio.cpp"]
        C3 --> R3["Runtime cdRoot / cdrom0:\\"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Mapping Asset Commands to Code Entities and Runtime Handlers*

Sources:
- `console-graphics/SKILL.md:18,70-74`
- `console-sound/SKILL.md:12,20-21`
- `console-levels/SKILL.md:14,87-88`

---

# Page: console-graphics

# console-graphics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console-graphics/SKILL.md](console-graphics/SKILL.md)
- [console-graphics/gspacket.py](console-graphics/gspacket.py)
- [console-graphics/reference/tim2-format.md](console-graphics/reference/tim2-format.md)
- [console-graphics/reference/widescreen.md](console-graphics/reference/widescreen.md)
- [console-graphics/tim2.py](console-graphics/tim2.py)
- [console-graphics/widescreen.py](console-graphics/widescreen.py)

</details>



The `console-graphics` skill provides utilities for handling graphical assets and rendering pipelines in PS2Recomp ports. It manages TIM2 texture extraction and rebuilding, scans MIPS binaries for widescreen/FOV constants, and parses raw GS DMA, VIF, and GIF packets from guest RAM dumps to diagnose rendering faults.

Sources: `console-graphics/SKILL.md:1-49`(), `console-graphics/tim2.py:1-13`(), `console-graphics/widescreen.py:1-11`(), `console-graphics/gspacket.py:1-20`()

---

## 1. Core Tools and CLI Architecture

The skill is built around three primary standalone Python scripts located in the skill directory, alongside reference documentation for binary structures.

| Tool | Primary Purpose | Argument Hint / Commands |
| --- | --- | --- |
| `tim2.py` | Extracts, converts, and repacks TIM2 textures (.tm2) and archives | `info`, `topng`, `frompng`, `scan`, `insert` |
| `widescreen.py` | Scans ELFs for 4:3 aspect ratios and calculates 16:9 patch rules | `scan`, `values` |
| `gspacket.py` | Walks guest RAM DMA chains, VIF streams, and GIF register packets | `dma`, `vif`, `gif` |

Sources: `console-graphics/SKILL.md:1-19`(), `console-graphics/tim2.py:1-13`(), `console-graphics/widescreen.py:1-11`(), `console-graphics/gspacket.py:1-20`()

---

## 2. TIM2 Texture Processing Pipeline

The `tim2.py` tool handles parsing, dumping, and rebuilding PS2 TIM2 texture containers while maintaining strict adherence to original GS register configurations and palette dimensions.

### Data Flow and Parsing Architecture

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["ExtractDiscTexture"] --> B["DumpToPNG"]
    B --> C["RepaintArt"]
    C --> D["RebuildTM2"]
  end

  subgraph "CodeEntitySpace"
    E["tim2.py:parse_tim2"] --> F["tim2.py:decode_colors"]
    F --> G["tim2.py:swizzle"]
    H["tim2.py:encode_color"] --> I["tim2.py:Picture"]
  end

  A -.-> E
  B -.-> F
  G -.-> H
  D -.-> I
```
Sources: `console-graphics/tim2.py:114-165`(), `console-graphics/reference/tim2-format.md:1-94`()

### Key Implementation Functions in `tim2.py`
- `parse_tim2(data, base, name)`: Validates the `TIM2` magic bytes (`b"TIM2"`), checks alignment IDs, and unpacks picture headers into `Picture` instances [console-graphics/tim2.py:114-165]().
- `decode_colors(raw, fmt, count, alpha_unused)`: Converts raw texels or CLUT entries into standard `(r, g, b, a)` tuples supporting 32-bit, 24-bit, and 16-bit RGBA5551 formats [console-graphics/tim2.py:64-83]().
- `swizzle(i)`: Reverses or applies the CSM1 palette swizzle pattern (swapping entries 8-15 and 16-23 within every 32 entries) for 8-bit indexed textures [console-graphics/tim2.py:95-103]().
- `encode_color(c, fmt, alpha_unused)`: Converts modified `(r, g, b, a)` pixel data back into raw binary representations matching the source texture's exact bit depth [console-graphics/tim2.py:85-93]().

Sources: `console-graphics/tim2.py:64-165`(), `console-graphics/reference/tim2-format.md:43-74`()

---

## 3. Widescreen Patch Scanning and Camera Conversion

The `widescreen.py` script parses ELF executables to locate hardcoded aspect ratio constants and projection matrices, assisting in the transition from 4:3 presentation to Hor+ 16:9 widescreen.

### ELF Parsing and Constant Identification

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["ScanELFForAspectRatios"] --> B["TestCandidatesInPCSX2"]
    B --> C["BakeIntoPortOrPatch"]
  end

  subgraph "CodeEntitySpace"
    D["widescreen.py:Elf"] --> E["widescreen.py:Elf.word"]
    E --> F["widescreen.py:f2u"]
    F --> G["widescreen.py:ram_offset"]
  end

  A -.-> D
  B -.-> F
  C -.-> G
```
Sources: `console-graphics/widescreen.py:74-142`(), `console-graphics/reference/widescreen.md:7-68`()

### Key Implementation Functions in `widescreen.py`
- `Elf.__init__(path)`: Validates ELF headers, confirms 32-bit little-endian MIPS architecture, and loads `PT_LOAD` segments [console-graphics/widescreen.py:74-116]().
- `Elf.word(vaddr)`: Resolves virtual addresses to physical RAM offsets and extracts 32-bit instructions or data words from loadable segments [console-graphics/widescreen.py:134-142]().
- `f2u(f)` and `u2f(u)`: Bit-cast floating-point constants to unsigned integers for scalar pattern matching against known 4:3 ratios like `1.3333334` (`0x3FAAAAAB`) and `0.75` (`0x3F400000`) [console-graphics/widescreen.py:37-43](), [console-graphics/reference/widescreen.md:12-19]().

Sources: `console-graphics/widescreen.py:37-142`(), `console-graphics/reference/widescreen.md:1-68`()

---

## 4. GS DMA Packet and RAM Dump Parsing

The `gspacket.py` utility inspects raw guest memory dumps to trace DMA source chains, VIF instruction streams, and GIF packets sent to the Graphics Synthesizer (GS).

### DMA Walk and Packet Processing Flow

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["ReadRAMDump"] --> B["WalkDMASourceChain"]
    B --> C["DecodeVIFStream"]
    C --> D["ParseGIFPacketsAndRegisters"]
  end

  subgraph "CodeEntitySpace"
    E["gspacket.py:Dump"] --> F["gspacket.py:walk_dma"]
    F --> G["gspacket.py:VIF_NAMES"]
    G --> H["gspacket.py:GS_REGS"]
  end

  A -.-> E
  B -.-> F
  C -.-> G
  D -.-> H
```
Sources: `console-graphics/gspacket.py:105-147`(), `console-graphics/gspacket.py:153-200`()

### Key Implementation Classes and Functions in `gspacket.py`
- `Dump`: Manages raw memory buffers, mapping guest memory addresses (including KSEG0/KSEG1 mirror regions) to physical RDRAM offsets [console-graphics/gspacket.py:105-147]().
- `walk_dma(dump, tag_addr, tte, tie, max_tags)`: Follows DMA source chains by inspecting 16-byte aligned tag descriptors (`cnt`, `next`, `ref`, `call`, `ret`, `end`), decoding associated VIF1 streams and GIF packets [console-graphics/gspacket.py:153-160]().
- `VIF_NAMES` and `GS_REGS`: Dictionaries mapping numerical opcodes and register addresses (such as `TEX0_1`, `BITBLTBUF`, `ALPHA_1`) to descriptive strings for debugging rendering issues [console-graphics/gspacket.py:34-67]().

Sources: `console-graphics/gspacket.py:34-147`(), `console-graphics/gspacket.py:153-200`()

---

## 5. Integration with Runtime Rendering

During runtime execution in compiled ports, graphical packets generated by the game engine are routed through the recompilation runtime layers rather than physical GS hardware.

- **Packet Handling**: `ps2xRuntime/src/lib/gs/gs_frontend.cpp` (class `GS`) processes incoming register writes and GIF packets [console-graphics/SKILL.md:70-74]().
- **Arbitration & Memory**: `gs/ps2_gif_arbiter.cpp` sequences GIF paths, while `gs/ps2_gs_memory.cpp` simulates the 4 MB GS video memory subsystem [console-graphics/SKILL.md:71-72]().
- **Software Backend & Presentation**: `gs/gs_cpu_backend.cpp` (`GSCpuBackend`) handles software rasterization of primitives, and `ps2_runtime.cpp` copies the final frame into a raylib texture for window presentation [console-graphics/SKILL.md:72-77]().

Sources: `console-graphics/SKILL.md:67-82`(), `console-graphics/reference/widescreen.md:56-64`()

---

# Page: console-sound

# console-sound

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console-sound/SKILL.md](console-sound/SKILL.md)
- [console-sound/reference/game-audio.md](console-sound/reference/game-audio.md)
- [console-sound/reference/vag-format.md](console-sound/reference/vag-format.md)
- [console-sound/vag.py](console-sound/vag.py)

</details>



The `console-sound` skill provides audio analysis, ripping, decoding, and encoding workflows for PS2 SPU2 ADPCM (`.vag`) assets and sound banks (`.bd`/`.hd`). It bridges native disc audio formats with the `PS2Recomp` runtime (`ps2xRuntime` and `ps2xIOP`) via the standalone utility `vag.py`.

Sources: `[console-sound/SKILL.md:1-27]()`, `[console-sound/reference/vag-format.md:1-6]()`

---

## 1. Game Audio Pipeline and Runtime Integration

PS2 audio assets reside on the disc as loose `.vag` files, Sony sound bank containers (`.hd` / `.bd`), streamed high-entropy containers, or embedded resources within archive packages (`.pak`, `.afs`, `.bin`). 

```
+-----------------------------------------------------------------+
| Natural Language Space: "Rip music", "Extract SE", "Replace BGM" |
+-----------------------------------------------------------------+
                                |
                                v
+-----------------------------------------------------------------+
| Code Entity Space: CLI and Python Core                         |
|   - vag.py (info, towav, fromwav, scan, split)                  |
|   - decode_adpcm() [console-sound/vag.py:60-138]()              |
|   - frame_stats() [console-sound/vag.py:141-170]()              |
+-----------------------------------------------------------------+
                                |
                                v
+-----------------------------------------------------------------+
| PS2Recomp Runtime Integration Layer                             |
|   - IOP Module HLE: ps2xIOP/src/modules/libsd.cpp               |
|   - Runtime Audio Backend: ps2xRuntime/src/lib/ps2_audio.cpp    |
|   - VAG Decoder: ps2xRuntime/src/lib/ps2_audio_vag.cpp          |
+-----------------------------------------------------------------+
```
*Diagram 1: Audio Pipeline from User Request to Runtime Execution*

Sources: `[console-sound/SKILL.md:17-27]()`, `[console-sound/reference/game-audio.md:1-42]()`, `[console-sound/vag.py:60-170]()`

### Disc Container Layouts
* **Loose VAG (`.VAG`)**: Preceded by a 48-byte `VAGp` header followed by raw ADPCM blocks `[console-sound/reference/game-audio.md:7]()`.
* **Sound Banks (`.HD` + `.BD`)**: `.hd` headers (starting with `IECSsreV`) describe sample metadata, while `.bd` files contain concatenated headerless ADPCM blocks `[console-sound/reference/game-audio.md:8]()`.
* **Streams**: High-entropy files requiring manual block size, channel, and interleave parameter discovery via `vag.py towav` `[console-sound/reference/game-audio.md:9]()`.

Sources: `[console-sound/reference/game-audio.md:3-14]()`

---

## 2. VAG and SPU2 ADPCM Format Reference

Sony SPU2 ADPCM encodes audio into 16-byte frames containing 28 compressed samples each `[console-sound/SKILL.md:18]()`.

### ADPCM Frame Structure
| Byte Offset | Field Description |
| --- | --- |
| `0` | Low nibble = `shift` (`0..12`), High nibble = `filter` (`0..4`) `[console-sound/reference/vag-format.md:9-11]()` |
| `1` | Flags: `0x04` (loop start), `0x02` (repeat), `0x01` (end). `0x07` indicates an end-of-data marker `[console-sound/reference/vag-format.md:12]` |
| `2..15` | 28 signed 4-bit ADPCM samples (low nibble first) `[console-sound/reference/vag-format.md:13]` |

### Decoding Math & Filters
Decoders rebuild sample points using prediction coefficients `(k1, k2)` selected from five preset filters: `(0, 0)`, `(60, 0)`, `(115, -52)`, `(98, -55)`, and `(122, -60)` `[console-sound/reference/vag-format.md:23]`. 

Sample prediction and clamping follow C integer division truncation:
```
step   = 1 << (12 - shift)
pred   = (k1 * s1 + k2 * s2 + 32) / 64
sample = clamp(nibble * step + pred, -32768, 32767)
```
`[console-sound/reference/vag-format.md:17-21]()`

Sources: `[console-sound/reference/vag-format.md:7-34]()`

### VAGp Header Layout
The header spans 48 bytes with big-endian fields:
* `0x00`: Magic (`VAGp` or `VAGi`) `[console-sound/reference/vag-format.md:62]`
* `0x04`: Version (`0x20`) `[console-sound/reference/vag-format.md:63]`
* `0x0C`: Data size in bytes (excluding header) `[console-sound/reference/vag-format.md:65]`
* `0x10`: Sample rate in Hz (`0` defaults to `44100`) `[console-sound/reference/vag-format.md:66]`
* `0x20`: Name (16 bytes, ASCII, NUL-padded) `[console-sound/reference/vag-format.md:68]`

Sources: `[console-sound/reference/vag-format.md:58-72]()`

---

## 3. `vag.py` Tool Implementation and CLI Workflow

`vag.py` is implemented entirely within Python 3.8+ standard libraries `[console-sound/vag.py:16]`. It mirrors runtime behaviors found in `ps2xRuntime/src/lib/ps2_audio_vag.cpp` `[console-sound/vag.py:12]`.

```
+-----------------------------------------------------------------+
| Code Entity Space: vag.py Subcommands & Core Functions          |
+-----------------------------------------------------------------+
|  - info / towav / fromwav / scan / split                        |
|  - decode_adpcm() [console-sound/vag.py:60-138]()               |
|  - frame_stats() [console-sound/vag.py:141-170]()               |
|  - _try_block() [console-sound/vag.py:174-208]()                |
+-----------------------------------------------------------------+
                                |
                                v
+-----------------------------------------------------------------+
| Core Operations                                                 |
|  1. Walk frames and validate shift/filter parameters            |
|  2. Execute closed-loop error minimization for encoding         |
|  3. Export 16-bit PCM WAV with 'smpl' chunk loop points         |
+-----------------------------------------------------------------+
```
*Diagram 2: `vag.py` Architecture and Subcommand Processing*

Sources: `[console-sound/SKILL.md:31-44]`, `[console-sound/vag.py:1-208]`

### Key Functions and Classes
* `decode_adpcm(data, start, end, stop_at_end)`: Decodes raw SPU ADPCM frames into a PCM sample array while parsing loop points, frame boundaries, and anomalies `[console-sound/vag.py:60-138]()`.
* `frame_stats(data, start, end)`: Scans frame headers sequentially without full decoding to gather loop markers, odd frames, and leading silence flags `[console-sound/vag.py:141-170]()`.
* `_try_block(x, s1, s2, k1, k2, shift, limit)`: Performs closed-loop encoding of a single frame with a specified filter and shift, returning error metrics used by the encoder search loop `[console-sound/vag.py:174-208]()`.

Sources: `[console-sound/vag.py:60-208]()`

### CLI Usage Reference
```bash
python3 vag.py info console/disc/SOUND/BGM01.VAG
python3 vag.py towav console/disc/SOUND/BGM01.VAG --out console/audio/BGM01.wav
python3 vag.py scan console/disc/DATA/SOUND.PAK --extract console/audio/pak
python3 vag.py split console/disc/SOUND/SE.BD --rate 22050 --out console/audio/se
python3 vag.py fromwav my_song.wav --like console/disc/SOUND/BGM01.VAG --out console/audio/BGM01.VAG
```
Sources: `[console-sound/SKILL.md:31-38]()`

---

## 4. Runtime Bug Mapping and Troubleshooting

When audio assets fail during playtesting via `/console-tester`, identify the failure layer using the mapping table below:

| Symptom | Layer | Codebase Target |
| --- | --- | --- |
| VAG plays incorrectly in port but correctly in `towav` | Runtime VAG Decoder | `ps2xRuntime/src/lib/ps2_audio_vag.cpp` `[console-sound/SKILL.md:94]()` |
| Complete silence while game dispatches `libsd` commands | Runtime Audio Backend | `ps2xRuntime/src/lib/ps2_audio.cpp` `[console-sound/SKILL.md:95]()` |
| Sound RPC requests never reach backend | IOP Module HLE | `ps2xIOP/src/modules/libsd.cpp` `[console-sound/SKILL.md:96]()` |
| Audio library logs `Unimplemented PS2 stub` | Kernel Stubs | `ps2xRuntime/src/lib/Kernel/Stubs/Audio.cpp` `[console-sound/SKILL.md:97]()` |
| Encoded replacement ignored or file mismatch | Data Layer | Disc extraction or archive repacking (`/console-levels`) `[console-sound/SKILL.md:98]()` |

Sources: `[console-sound/SKILL.md:90-101]()`

---

# Page: console-levels

# console-levels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console-levels/SKILL.md](console-levels/SKILL.md)
- [console-levels/datascan.py](console-levels/datascan.py)
- [console-levels/reference/formats.md](console-levels/reference/formats.md)
- [console-levels/reference/level-workflow.md](console-levels/reference/level-workflow.md)

</details>



## Purpose and Scope

The `console-levels` skill provides level design and asset extraction tooling for porting PlayStation 2 games via `PS2Recomp` [console-levels/SKILL.md:1-13](). It manages disc data mapping, archive unpacking (including CRI AFS and custom Table-of-Contents archives), entry alignment, byte-level diffing, and lossless repacking [console-levels/SKILL.md:1-24](). The core logic is implemented in Python 3 standard library modules within `console-levels/datascan.py` [console-levels/datascan.py:1-16](). 

---

## 1. Core Tool Architecture and Magic Sniffing

The command-line interface (`datascan.py`) exposes subcommands including `scan`, `unpack`, `repack`, `diff`, `strings`, and `files` [console-levels/datascan.py:2-10](). File identification begins in `sniff(path, head, size)`, which evaluates file signatures (magic bytes) to categorize binaries into known formats such as `TIM2`, `VAG`, `IECS`, `MPEG-PS`, `ELF`, `IRX`, and `AFS` [console-levels/datascan.py:185-213]().

```mermaid
graph TD
    A["UserCommand: scan/unpack"] --> B["datascan.py:main()"]
    B --> C["datascan.py:read_head()"]
    C --> D["datascan.py:sniff()"]
    D --> E["datascan.py:_elf_kind()"]
    D --> F["datascan.py:sample_entropy()"]
    E --> G["datascan.py:_elf_section_names()"]
```
*Sources: [console-levels/datascan.py:64-72](), [console-levels/datascan.py:128-175](), [console-levels/datascan.py:185-213]() *

For files identified as ELFs or IOP modules (`IRX`), `_elf_kind()` inspects header machine flags (MIPS = 8) and validates section headers via `_elf_section_names()` to detect `.iopmod` structures [console-levels/datascan.py:128-145](). Entropy calculations (`sample_entropy()` and `entropy()`) evaluate files across three 64 KB windows (start, middle, end) to differentiate between structured data, mixed content, and compressed/encrypted payloads [console-levels/datascan.py:88-114]().

### Sources
- [console-levels/datascan.py:64-175]()
- [console-levels/datascan.py:185-213]()

---

## 2. Archive Mapping and Table-of-Contents Detector

Many PS2 data archives do not use standard filesystems and instead prepend a custom Table-of-Contents (TOC) before raw payload blocks [console-levels/reference/formats.md:32-35](). The detector inside `datascan.py` evaluates four distinct layouts [console-levels/reference/formats.md:36-43]():

| Layout Name | Structural Shape | Entry Size Calculation |
| --- | --- | --- |
| `count+pairs` | N entries count, followed by N `(offset, size)` pairs | Derived from the `size` field [console-levels/reference/formats.md:39]() |
| `count+offsets` | N entries count, followed by N offset values + optional sentinel | `next_offset - current_offset` [console-levels/reference/formats.md:40]() |
| `pairs` | Unbounded `(offset, size)` pairs (first offset dictates table end) | Derived from the `size` field [console-levels/reference/formats.md:41]() |
| `offsets` | Unbounded offset values (first offset dictates table end) | `next_offset - current_offset` [console-levels/reference/formats.md:42]() |

All offset/size endianness combinations (little-endian u32) and alignments (sectors vs bytes) are tested [console-levels/reference/formats.md:34-51](). Candidates must pass validation checks: minimum two entries, entries bound within file limits, strictly increasing offsets without overlaps, and a minimum confidence score threshold (`TOC_THRESHOLD = 0.6`) [console-levels/datascan.py:32](), [console-levels/reference/formats.md:45-51]().

### Sources
- [console-levels/datascan.py:30-33]()
- [console-levels/reference/formats.md:32-55]()

---

## 3. Unpacking and Indexing Architecture

When an archive is processed via `unpack`, `datascan.py` reads the structural layout and extracts individual data blobs into a target directory [console-levels/SKILL.md:36](), accompanied by an `index.json` metadata file [console-levels/SKILL.md:54]().

```mermaid
graph TD
    A["ArchiveFile: STAGE.AFS"] --> B["datascan.py:unpack()"]
    B --> C["index.json"]
    B --> D["console/levels/STAGE/files/"]
    D --> E["0000_ST01.DAT"]
    D --> F["0001_ST02.DAT"]
    C --> G["datascan.py:repack()"]
    E --> G
    F --> G
```
*Sources: [console-levels/SKILL.md:36](), [console-levels/reference/formats.md:73-87]() *

The `index.json` schema captures low-level reconstruction parameters [console-levels/reference/formats.md:73-87]():
- `layout`: Dictionary storing table offsets, scale factors, and sentinel flags [console-levels/reference/formats.md:79]().
- `alignment`: Sector or byte boundary alignment (e.g., `2048`) [console-levels/reference/formats.md:80]().
- `header_file`: Path to `_header.bin`, preserving all leading bytes before the first entry [console-levels/reference/formats.md:80]().
- `entries`: Array tracking individual entry indices, absolute offsets, slot capacities, hashes, and mapped file paths [console-levels/reference/formats.md:84]().

### Sources
- [console-levels/SKILL.md:36]()
- [console-levels/reference/formats.md:56-87]()

---

## 4. Repack Strategies and Alignment Mechanics

The `repack` subcommand reconstructs archives from the `index.json` and extracted files directory [console-levels/datascan.py:6](). It supports three layout strategies [console-levels/reference/formats.md:97-104]():

1. `auto` (Default): Evaluates whether all modified entries fit inside their original `slot` allocations [console-levels/reference/formats.md:101](). If all fit, it executes `keep`; otherwise, it falls back to `pack` [console-levels/reference/formats.md:101]().
2. `keep`: Enforces strict placement of every entry at its original offset [console-levels/reference/formats.md:102](). Refuses execution if any modified entry outgrows its allocated slot [console-levels/reference/formats.md:102](). Essential when game binaries hard-code absolute asset offsets [console-levels/reference/formats.md:102]().
3. `pack`: Sequentially lays out entries starting from the first data offset using original alignment rules, rewriting the entry table and metadata headers [console-levels/reference/formats.md:103]().

Post-repack verification reads every entry back through the generated table and validates checksums against expected configurations [console-levels/reference/formats.md:105]().

### Sources
- [console-levels/datascan.py:6]()
- [console-levels/reference/formats.md:97-105]()

---

## 5. Level Editing and Analysis Workflow

To modify level content, developers combine `datascan.py` with runtime log inspection and binary diffing [console-levels/reference/level-workflow.md:1-58]().

- **Disc File Lookup (`files`)**: Parses runtime logs (`console/runs/*.log`) for `sceCdSearchFile:ok` and `sceCdSearchFile failed:` diagnostic lines to determine exactly which assets a stage loads at boot [console-levels/SKILL.md:35](), [console-levels/SKILL.md:68-70]().
- **Structural Diffing (`diff`)**: Compares binary inputs across files or directories, parsing ranges with type formatters (`--as f32` for floating-point coordinates, `--as u16|u32` for identifiers and counts) [console-levels/SKILL.md:37](), [console-levels/reference/level-workflow.md:28-34]().
- **Decompression Triage**: High-entropy streams lacking detectable table layouts are flagged for decompressor identification (e.g., custom LZ77 or zlib variants) by tracing string cross-references in Ghidra [console-levels/reference/level-workflow.md:18-25]().

### Sources
- [console-levels/SKILL.md:35-37]()
- [console-levels/reference/level-workflow.md:1-58]()

---

# Page: Gameplay Modification Skills

# Gameplay Modification Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console-controller/SKILL.md](console-controller/SKILL.md)
- [console-mod/SKILL.md](console-mod/SKILL.md)
- [console-physics/SKILL.md](console-physics/SKILL.md)
- [console-saves/SKILL.md](console-saves/SKILL.md)

</details>



The gameplay modification tier of `console-skill` provides tools to alter, tune, map, and persist game behavior without modifying original distribution binaries or source ISOs [console-mod/SKILL.md:1-24](). These four skills—`console-mod`, `console-physics`, `console-controller`, and `console-saves`—bridge high-level user goals (such as adding cheats, tuning gravity, remapping a gamepad, or importing save states) directly into PS2Recomp's runtime and compilation pipeline [console-controller/SKILL.md:1-24](), [console-mod/SKILL.md:1-41](), [console-physics/SKILL.md:1-25](), [console-saves/SKILL.md:1-24]().

```mermaid
graph TD
    UserIntent["User Gameplay Modification Intent"] --> Mod["console-mod"]
    UserIntent --> Physics["console-physics"]
    UserIntent --> Controller["console-controller"]
    UserIntent --> Saves["console-saves"]
    
    Mod --> PnachPy["pnach.py & override.py"]
    Physics --> TunePy["tune.py scan/fps/patch"]
    Controller --> PadMapPy["padmap.py gen/install"]
    Saves --> MemCardPy["memcard.py export/sync"]
    
    PnachPy --> TomlOut["ps2_recomp TOML & console/patches/"]
    TunePy --> FloatPatch["Float Constants & TOML Patches"]
    PadMapPy --> PadCpp["console/ps2_pad.cpp"]
    MemCardPy --> Mc0Dir["mc0/ Folder Memory Card"]
```
*Sources: [console-controller/SKILL.md:32-38](), [console-mod/SKILL.md:34-41](), [console-physics/SKILL.md:36-39](), [console-saves/SKILL.md:33-39]()*

---

## 4.1. console-mod: Overrides and pnach

The `console-mod` skill translates plain-language cheat or mod requests into build-integrated instructions [console-mod/SKILL.md:1-24](). It parses PCSX2 `.pnach` files, categorizes memory operations into code patches or data writes, and scaffolds C++ game overrides that integrate with PS2Recomp's execution engine [console-mod/SKILL.md:1-14](). 

For complete technical documentation on patch classification, override module structures, mod layers, override APIs, and C++/CMake integration templates, see [console-mod: Overrides and pnach](#4.1).

*Sources: [console-mod/SKILL.md:1-24]*

---

## 4.2. console-physics: Constant Tuning

The `console-physics` skill searches compiled game ELFs for single-precision float constants (`float32`) that govern core physical behavior, such as maximum speeds, gravitational acceleration, collision friction, and frame-pacing timers [console-physics/SKILL.md:1-24](). It provides scanning utilities to find float references in data segments or embedded instruction sequences (`lui`, `ori`, `mtc1`) and generates corresponding PCSX2 pnach adjustments or PS2Recomp TOML instruction patches [console-physics/SKILL.md:1-14]().

For detailed float-hunting methodologies, unit conversion tricks, and constant tuning workflows, see [console-physics: Constant Tuning](#4.2).

*Sources: [console-physics/SKILL.md:1-14]*

---

## 4.3. console-controller: Input Mapping

The `console-controller` skill maps arbitrary physical controllers (DualSense, Xbox, Switch Pro, keyboards, or touch zones) to the PlayStation 2's DualShock 2 button report structure [console-controller/SKILL.md:1-13](). By processing layout presets and overrides defined in `console/controls.json`, `padmap.py` generates a drop-in C++ replacement (`console/ps2_pad.cpp`) for the runtime's default input backend [console-controller/SKILL.md:1-25]().

```mermaid
graph LR
    InputConfig["controls.json"] --> PadMapScript["padmap.py gen"]
    PadMapScript --> GeneratedCpp["console/ps2_pad.cpp"]
    GeneratedCpp --> RuntimeHook["PSPadBackend::readState"]
    RuntimeHook --> KernelStub["Kernel/Stubs/Pad.cpp"]
```
*Sources: [console-controller/SKILL.md:19-25](), [console-controller/SKILL.md:46-54]*

For full documentation regarding the `controls.json` schema, button bit mappings, input replay scripting, and menu-walk templates, see [console-controller: Input Mapping](#4.3).

*Sources: [console-controller/SKILL.md:1-14]*

---

## 4.4. console-saves: Memory Cards

The `console-saves` skill manages user progression by converting traditional PS2 memory card dumps (`.ps2`, `.mcd`, raw images, or folder cards) into the folder-based memory card format (`mc0` and `mc1`) utilized by the PS2Recomp runtime [console-saves/SKILL.md:1-24](). It handles single-save `.psu` imports/exports, creates automated timestamped zip backups, and synchronizes state securely with cloud storage providers [console-saves/SKILL.md:1-13]().

For deeper specifications on memory card block formats, folder card layouts, conflict resolution strategies, and cloud sync parameters, see [console-saves: Memory Cards](#4.4).

*Sources: [console-saves/SKILL.md:1-13]*

---

# Page: console-mod: Overrides and pnach

# console-mod: Overrides and pnach

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console-mod/SKILL.md](console-mod/SKILL.md)
- [console-mod/override.py](console-mod/override.py)
- [console-mod/pnach.py](console-mod/pnach.py)
- [console-mod/reference/mod-layers.md](console-mod/reference/mod-layers.md)
- [console-mod/reference/override-api.md](console-mod/reference/override-api.md)
- [console-mod/reference/pnach-format.md](console-mod/reference/pnach-format.md)
- [console-mod/templates/console_mods.cmake](console-mod/templates/console_mods.cmake)
- [console-mod/templates/override.cpp](console-mod/templates/override.cpp)

</details>



## Purpose and Scope
The `console-mod` skill acts as the Mod Maker for PS2Recomp ports [console-mod/SKILL.md:1-16](). It provides tooling to translate natural-language modification requests and PCSX2 `.pnach` patch files into non-destructive modifications for recompiled ports [console-mod/SKILL.md:1-25](). It classifies patch addresses against ELF segments, generates TOML instruction patches for `ps2_recomp`, scaffolds C++ game overrides (`override.py`), and manages integration into the build pipeline without modifying original game assets or runner outputs [console-mod/SKILL.md:10-24]().

Sources: `[console-mod/SKILL.md:1-25]()`

---

## 1. Tooling Architecture & CLI Interface (`pnach.py` & `override.py`)

The skill functionality is split into two primary Python scripts: `pnach.py` for parsing and categorizing PCSX2 patches [console-mod/pnach.py:1-16](), and `override.py` for scaffolding C++ override modules [console-mod/override.py:1-13](). 

The CLI accepts subcommands targeting specific phases of mod development:
* `pnach.py crc <ELF>`: Computes both the PCSX2-compatible patch CRC and the standard CRC-32 [console-mod/SKILL.md:34](), `[console-mod/reference/pnach-format.md:7-14]()`.
* `pnach.py parse <file.pnach>`: Inspects sections, metadata, and patch lines [console-mod/SKILL.md:35](), `[console-mod/reference/pnach-format.md:3-36]()`.
* `pnach.py classify <file.pnach> --elf <ELF>`: Sorts writes into `CODE`, `DATA`, `BSS`, `HEAP`, `OUTSIDE`, or `CAVE` [console-mod/SKILL.md:36](), `[console-mod/pnach.py:4-14]()`.
* `pnach.py toml <file.pnach> --elf <ELF>`: Generates `[[patches.instructions]]` blocks for `ps2_recomp` [console-mod/SKILL.md:37](), `[console-mod/reference/mod-layers.md:7]()`.
* `pnach.py override <file.pnach> --elf <ELF> --frame-hook <ADDR>`: Scaffolds an override module for data/BSS patches requiring periodic evaluation [console-mod/SKILL.md:38](), `[console-mod/pnach.py:9-11]()`.
* `override.py new --name <NAME> --elf <ELF> --wrap <ADDR=HANDLER>`: Generates a complete C++ override file (`console/patches/<slug>.cpp`) using the real override API [console-mod/override.py:2-8](), `[console-mod/templates/override.cpp:1-58]()`.

### Diagram: CLI Invocation to Python Execution Mapping
The following diagram bridges the natural language space of user CLI commands to the concrete code entities and functions in `pnach.py` and `override.py`.

```mermaid
graph TD
    UserCmd["User CLI Request"] --> PnachPy["pnach.py script"]
    UserCmd --> OverridePy["override.py script"]

    subgraph CodeSpace["Code Entity Space"]
        PnachPy --> ParseFn["parse_file() / Elf class"]
        PnachPy --> ClassifyFn["classify() -> CODE/DATA/BSS"]
        PnachPy --> TomlFn["toml subcommand -> [[patches.instructions]]"]
        PnachPy --> OverrideGen["override subcommand -> render_override()"]
        
        OverridePy --> ElfKeysClass["ElfKeys class (ELF parser)"]
        OverridePy --> RepoHandlers["repo_handlers() (ps2_call_list.h)"]
        OverridePy --> Scaffolder["new subcommand -> templates/override.cpp"]
    end

    ClassifyFn --> ElfCheck["Elf.in_code() / ram_offset()"]
    OverrideGen --> WriteModule["console/patches/<slug>.cpp"]
    Scaffolder --> WriteModule

    Sources: "console-mod/SKILL.md:33-41", "console-mod/override.py:68-150", "console-mod/pnach.py:123-175"
```

Sources: `[console-mod/SKILL.md:33-41]`, `[console-mod/override.py:1-150]`, `[console-mod/pnach.py:1-175]()`

---

## 2. Patch Classification Engine (`pnach.py`)

PCSX2 patch files (`.pnach`) use a structured format containing metadata, active sections, and write directives [console-mod/reference/pnach-format.md:22-32](). `pnach.py` loads the target ELF using a self-contained parser (`Elf` class) [console-mod/pnach.py:123-175]() to map every patch address against loadable segments (`PT_LOAD`) and memory boundaries [console-mod/pnach.py:85-111]().

### Classification Categories
1. **`CODE`**: Addresses falling inside executable ELF segments (`PT_LOAD` with `PF_X`). Translated to `[[patches.instructions]]` TOML blocks for `ps2_recomp` [console-mod/pnach.py:7-8](), `[console-mod/reference/mod-layers.md:7-18]()`.
2. **`DATA`**: Addresses inside initialized data segments loaded by the ELF. Applied at startup via a game override (`loadELF`) [console-mod/pnach.py:9](), `[console-mod/reference/mod-layers.md:27-34]()`.
3. **`BSS` / `HEAP`**: Zero-filled or uninitialized memory modified by the game after boot. Because the game re-clears or initializes these regions post-startup, updates must be re-applied via a per-frame hook (`--frame-hook`) [console-mod/pnach.py:10-11](), `[console-mod/reference/mod-layers.md:36-44]()`.
4. **`OUTSIDE`**: Addresses outside main RAM (e.g., scratchpad `0x70000000`, EE hardware registers `0x10000000`, VU memory, or kernel RAM below `0x00080000`). Flagged for manual porting [console-mod/pnach.py:12](), `[console-mod/reference/pnach-format.md:66-69]`.
5. **`CAVE`**: Jumps into unmanaged memory regions or code caves. Flagged for manual porting into C++ replacement/wrapping logic [console-mod/pnach.py:13](), `[console-mod/reference/mod-layers.md:71-81]()`.

### Diagram: Pnach Parsing and Classification Pipeline

```mermaid
graph TD
    PnachFile["*.pnach file"] --> Parse["pnach.py parse()"]
    ElfFile["Target ELF (SLUS_203.12)"] --> ElfReader["Elf class / segment extraction"]
    
    Parse --> PatchStream["Patch Write Directives (addr, type, value)"]
    ElfReader --> SegmentMap["Loadable Segments & RAM Ranges"]
    
    PatchStream --> ClassifyEngine["pnach.py classify()"]
    SegmentMap --> ClassifyEngine
    
    ClassifyEngine -->|Executable segment| CodeCategory["CODE -> toml subcommand"]
    ClassifyEngine -->|Initialized data segment| DataCategory["DATA -> override load block"]
    ClassifyEngine -->|BSS / Heap region| BssCategory["BSS/HEAP -> --frame-hook update"]
    ClassifyEngine -->|Hardware/Scratchpad| OutsideCategory["OUTSIDE -> Manual C++ port"]
    ClassifyEngine -->|Code cave / dynamic| CaveCategory["CAVE -> --replace or --wrap"]

    Sources: "console-mod/pnach.py:7-14", "console-mod/reference/pnach-format.md:20-70", "console-mod/reference/mod-layers.md:7-45"
```

Sources: `[console-mod/pnach.py:1-175]`, `[console-mod/reference/pnach-format.md:1-111]`, `[console-mod/reference/mod-layers.md:1-82]()`

---

## 3. Game Override Generation and API (`override.py` & `templates/override.cpp`)

Game overrides execute custom C++ logic within the recompiled runtime environment [console-mod/SKILL.md:7-9](), `[console-mod/reference/override-api.md:1-124]()`. They register themselves using the `PS2_REGISTER_GAME_OVERRIDE` macro [console-mod/reference/override-api.md:12-18]():

```cpp
PS2_REGISTER_GAME_OVERRIDE(Name, ElfName, EntryPoint, Crc32, ApplyFn)
```

### Key API Functions (`PS2Runtime`)
* `runtime.memory().getRDRAM()`: Returns a `uint8_t*` pointer to the 32 MB guest RAM array [console-mod/reference/override-api.md:31]().
* `Ps2FastRead32(rdram, addr)` / `Ps2FastWrite32(rdram, addr, v)`: Fast memory accessors utilizing masked address translation (`PS2_RAM_MASK`) [console-mod/reference/override-api.md:32-33]().
* `runtime.hasFunction(addr)`: Verifies if a recompiled function table entry exists at the given guest address [console-mod/reference/override-api.md:34]().
* `runtime.lookupFunction(addr)`: Retrieves the current recompiled function pointer [console-mod/reference/override-api.md:35]().
* `runtime.replaceFunction(addr, fn)`: Dynamically swaps a guest function entry with a custom C++ handler [console-mod/reference/override-api.md:36]().
* `ps2_game_overrides::bindAddressHandler(runtime, addr, "name")`: Routes a game function directly to an internal runtime syscall or stub handler (such as `ret0` or `ret1`) [console-mod/reference/override-api.md:38](), `[console-mod/reference/override-api.md:63-64]()`.

### Function Replacement and Wrapping Conventions
Replacement functions adhere to the R5900 EE ABI calling convention [console-mod/reference/override-api.md:42-51]():
* Arguments are fetched using `getRegU32(ctx, 4)` through `7` ($a0–$a3), and float arguments via `ctx->f[12]` onwards [console-mod/reference/override-api.md:43-46]().
* Return values are set via `setReturnU32(ctx, val)` ($v0) [console-mod/reference/override-api.md:48]().
* Control is returned via `ctx->pc = getRegU32(ctx, 31)` ($ra) [console-mod/reference/override-api.md:49]().

Wrapped functions preserve the original execution path by saving the original function pointer (`g_original`), invoking it, validating `ctx->pc` against the return address (guarding against scheduler checkpoints), and adjusting return values [console-mod/reference/override-api.md:66-90]().

Sources: `[console-mod/override.py:1-164]`, `[console-mod/templates/override.cpp:1-59]`, `[console-mod/reference/override-api.md:1-124]()`

---

## 4. Mod Layers and CMake Build Integration (`console_mods.cmake`)

Modifications in `console-mod` are categorized into four distinct fix layers based on reusability and execution cost [console-mod/reference/mod-layers.md:3-11]():

| Layer | Implementation Target | Rebuild Cost | Purpose |
| --- | --- | --- | --- |
| **TOML instruction patch** | Game's `ps2_recomp` TOML (`[[patches.instructions]]`) | Re-run `ps2_recomp` + incremental build of modified functions [console-mod/reference/mod-layers.md:7]() | Modify static instruction words [console-mod/reference/mod-layers.md:7]() |
| **Game override** | `console/patches/<slug.cpp>` | Single file compilation [console-mod/reference/mod-layers.md:8]() | Data writes, per-frame updates, function replacement/wrapping [console-mod/reference/mod-layers.md:8]() |
| **Asset swap** | Extracted disc folder (`cdRoot`) [console-mod/reference/mod-layers.md:9]() | None (runtime file load) [console-mod/reference/mod-layers.md:9]() | Textures, sounds, level data [console-mod/reference/mod-layers.md:9]() |
| **Runtime handler** | `ps2xRuntime/src/lib/Kernel/Stubs/*.cpp` | Single file compilation [console-mod/reference/mod-layers.md:10]() | Global behavior shared across games [console-mod/reference/mod-layers.md:10]() |

### Build Integration
Override modules are compiled directly into the `ps2EntryRunner` executable [console-mod/SKILL.md:105-108](), `[console-mod/reference/mod-layers.md:83-87]()`. Because `ps2_runtime` is structured as a static library, standalone registration objects (`PS2_REGISTER_GAME_OVERRIDE`) without explicit references would otherwise be stripped by the linker [console-mod/reference/mod-layers.md:87-91](). 

To ensure proper linking without modifying core recompiled runner files:
1. Override source files are placed in `console/patches/` [console-mod/SKILL.md:106](), `[console-mod/reference/mod-layers.md:93-94]()`.
2. The `console_mods.cmake` template globs all `.cpp` files in `console/patches/` using `CONFIGURE_DEPENDS` [console-mod/templates/console_mods.cmake:13]()`.
3. The build system includes the script via an optional include at the end of `ps2xRuntime/CMakeLists.txt` [console-mod/SKILL.md:105-108](), `[console-mod/reference/mod-layers.md:95-96]()`:
   ```cmake
   include("<abs path>/console/patches/console_mods.cmake" OPTIONAL)
   ```
4. Source files are added to `ps2EntryRunner` with unity builds disabled (`SKIP_UNITY_BUILD_INCLUSION TRUE`) to prevent interference with the recompiled game batching [console-mod/templates/console_mods.cmake:14-16]().

Sources: `[console-mod/reference/mod-layers.md:1-112]`, `[console-mod/templates/console_mods.cmake:1-19]`

---

# Page: console-physics: Constant Tuning

# console-physics: Constant Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console-physics/SKILL.md](console-physics/SKILL.md)
- [console-physics/reference/float-hunting.md](console-physics/reference/float-hunting.md)
- [console-physics/tune.py](console-physics/tune.py)

</details>



## Purpose and Scope

The `console-physics` skill and its accompanying `tune.py` tool provide automated analysis and patching of float32 constants within PS2 game ELFs. Because the PlayStation 2's Emotion Engine (EE) Floating-Point Unit (FPU) operates entirely in single precision, core physics variables—such as gravity, top speed, jump impulse, friction coefficients, and camera fields of view—are stored either as data words in sections like `.rodata` and `.lit4`, or constructed directly within code using MIPS instruction sequences (`lui`, `ori`, `addiu`, and `mtc1`). 

This document details the architecture of `tune.py`, its address translation mechanics, the float-hunting methodology for decoding MIPS machine code instructions, and the workflow for integrating tuned constants into PCSX2 and `/console-mod` pipelines.

Sources: `console-physics/SKILL.md:1-16`, `console-physics/tune.py:1-22`

---

## Architecture and Data Flow of `tune.py`

The `tune.py` script is a self-contained Python 3 module operating without external dependencies. It ingests a target PS2 ELF, parses its 32-bit little-endian ELF headers, program segments, and section headers, and maps virtual addresses to physical RAM offsets via `ram_offset()`.

```mermaid
graph TD
    subgraph "Natural Language / User Space"
        A["User Command: scan / fps / patch"] --> B["Float Value or FPS Target"]
    end

    subgraph "Code Entity Space"
        B --> C["tune.py CLI Parser"]
        C --> D["Elf.__init__()"]
        D --> E["Elf.segments & Elf.sections"]
        E --> F["ram_offset(vaddr)"]
        F --> G["Elf.regions()"]
        G --> H["Scan / FPS / Patch Subcommands"]
    end

    Sources: "console-physics/tune.py:55-172"
```

### Key Classes and Functions
- `Elf`: Class defined to parse ELF file headers, locate loadable `PT_LOAD` segments, extract section metadata, and provide direct memory reads via `Elf.word(vaddr)` [console-physics/tune.py:73-141]().
- `ram_offset(addr)`: Translates PS2 virtual memory addresses into physical RAM offsets, accounting for uncached and kernel address mapping spaces [console-physics/tune.py:61-71]().
- `Elf.regions()`: Iterates over ELF sections and segments to categorize executable code regions from data storage regions for selective scanning [console-physics/tune.py:153-172]().

Sources: `console-physics/tune.py:55-172`

---

## Float-Hunting Methodology and Instruction Patterns

PS2 physics constants hide in two primary forms: data constants referenced via `lwc1` or `$gp`-relative offsets, and immediate values constructed inside instruction streams. `tune.py` inspects both forms to identify target metrics.

```mermaid
graph TD
    subgraph "Physics Target Space"
        A["Gravity / Speed / Jump Height"] --> B["Float Value (float32)"]
    end

    subgraph "Code Entity Space"
        B --> C["f2u() / u2f() bitcast"]
        C --> D["Data Section Search (.rodata / .lit4 / .data)"]
        C --> E["Code Instruction Pattern Match"]
        E --> F["lui $v0, high16"]
        F --> G["ori / addiu $v0, low16"]
        G --> H["mtc1 $v0, $fN"]
        D --> I["lwc1 / lw reader tracking via $gp"]
    end

    Sources: `console-physics/SKILL.md:54-66`, `console-physics/reference/float-hunting.md:1-53`, `console-physics/tune.py:36-41`
```

### Instruction Analysis and Bit Representation
- `f2u(f)` and `u2f(u)`: Utility functions handling IEEE 754 single-precision bitcasting between raw 32-bit unsigned integers and Python floats [console-physics/tune.py:36-41]().
- **Data Constants**: Stored as aligned 32-bit words. `tune.py` tracks `$gp`-relative loads and `lui` pointer setups to list all referencing instructions (`lwc1`/`lw`) [console-physics/reference/float-hunting.md:36-43]().
- **Code-Built Constants**: Constructed via `lui` paired with `ori` or `addiu`, then transferred to floating-point registers using `mtc1` [console-physics/reference/float-hunting.md:23-29]().

Sources: `console-physics/SKILL.md:54-66`, `console-physics/reference/float-hunting.md:1-53`, `console-physics/tune.py:36-41`

---

## Subcommand Reference (`scan`, `fps`, `patch`)

The CLI interface exposes three primary subcommands to interact with target ELFs [console-physics/tune.py:2-11]():

1. **`scan`**: Searches data segments and instruction windows for matching float32 values within an optional tolerance (`--tol`). Reports whether hits are located in `DATA` or `CODE`, along with surrounding instructions and referencing functions [console-physics/SKILL.md:36-37]().
2. **`fps`**: Scans frame-timing candidates (e.g., `1/60`, `1/30`, `60.0`, `30.0`, PAL `1/50`, `1/25`, `50.0`, `25.0`) within a 0.5% tolerance window [console-physics/SKILL.md:38](), [console-physics/reference/float-hunting.md:93-95]().
3. **`patch`**: Generates exact PCSX2 `.pnach` patch lines and PS2Recomp fix payloads (`[[patches.instructions]]` TOML blocks or data write overrides) for a given virtual address and replacement float [console-physics/SKILL.md:39]().

### Command Line Flags
- `--json`: Dumps structured JSON output for integration with automated build or UI wrappers [console-physics/SKILL.md:42]().
- `--limit N`: Restricts the maximum number of scan hits printed [console-physics/SKILL.md:42]().
- `--place 0|1|2`: Specifies pnach placement type (0 for data, 1 for code) [console-physics/SKILL.md:42]().
- `--exact`: Enforces strict matching, refusing to round when a lone `lui` instruction cannot hold the low half of a modified float [console-physics/SKILL.md:42-44]().

Sources: `console-physics/SKILL.md:35-45`, `console-physics/tune.py:2-11`

---

## Workflow Integration with PCSX2 and PS2Recomp

Tuning constants requires an iterative test-and-bake cycle combining dynamic debugging with static binary patching.

```mermaid
graph TD
    subgraph "Workflow Lifecycle"
        A["1. Name Feel & Guess Number"] --> B["2. Run tune.py scan"]
        B --> C["3. Verify via PCSX2 Memory Search & Watchpoints"]
        C --> D["4. Generate pnach via tune.py patch"]
        D --> E["5. Test in PCSX2"]
        E --> F["6. Bake into TOML / override.py via /console-mod"]
    end

    Sources: `console-physics/SKILL.md:67-93`, `console-physics/reference/float-hunting.md:68-105`
```

1. **Memory Search & Watchpoints**: If static scanning yields too many candidates, PCSX2's debugger performs memory searches for unknown or changing float values, followed by write breakpoints to isolate updating instructions [console-physics/reference/float-hunting.md:68-75]().
2. **Prototyping**: `tune.py patch` outputs `.pnach` formatting rules for validation in PCSX2 before committing permanent source changes [console-physics/SKILL.md:82-85]().
3. **Baking Constants**: 
   - Code instruction constants are translated into `[[patches.instructions]]` blocks inside the game's PS2Recomp TOML configuration [console-physics/SKILL.md:88]().
   - Data constants are injected via runtime overrides (`Ps2FastWrite32` inside `override.py` or generated via `pnach.py override`) [console-physics/SKILL.md:88-89]().

Sources: `console-physics/SKILL.md:67-93`, `console-physics/reference/float-hunting.md:68-105`

---

# Page: console-controller: Input Mapping

# console-controller: Input Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console-controller/SKILL.md](console-controller/SKILL.md)
- [console-controller/padmap.py](console-controller/padmap.py)
- [console-controller/reference/controllers.md](console-controller/reference/controllers.md)
- [console-controller/reference/controls-json.md](console-controller/reference/controls-json.md)
- [console-controller/templates/menu-walk.txt](console-controller/templates/menu-walk.txt)

</details>



## Purpose and Scope

The `console-controller` skill provides an input-mapping framework (`padmap.py`) that bridges arbitrary controllers (DualSense, Xbox, Switch Pro, keyboards, and Android touch devices) to the standard DualShock 2 (DS2) report format required by PS2Recomp runtime environments (`ps2xRuntime/src/lib/ps2_pad.cpp`) [console-controller/SKILL.md:1-13](), [console-controller/padmap.py:2-10](). 

This page details the configuration schema (`controls.json`), the implementation of `padmap.py`, validation rules, DS2 bit packing structures, and scripted input recording/replay mechanisms.

Sources: `[console-controller/SKILL.md:1-13](), [console-controller/padmap.py:2-10]()`

---

## 1. Architecture and Data Flow

The runtime interacts with input hardware exclusively through raylib calls within `PSPadBackend::readState(int port, int slot, uint8_t *data, size_t size)` [console-controller/SKILL.md:19-21](). The `console-controller` skill reads a high-level JSON layout configuration and generates a drop-in C++ replacement file that translates raylib polling into DS2 packet structures.

### Natural Language to Code Entity Mapping

```mermaid
graph TD
    UserQuery["UserNaturalLanguageQuery"] -->|"/console-controller"| SkillInvoker["console-controller/SKILL.md"]
    SkillInvoker -->|Executes| PadmapScript["console-controller/padmap.py"]
    PadmapScript -->|ParsesSchema| ControlsJSON["console/controls.json"]
    PadmapScript -->|GeneratesSource| GeneratedCPP["console/ps2_pad.cpp"]
    GeneratedCPP -->|ReplacedByInstall| TargetRuntime["ps2xRuntime/src/lib/ps2_pad.cpp"]
    TargetRuntime -->|InvokedAtRuntime| ReadStateFunc["PSPadBackend::readState"]
```
Sources: `[console-controller/SKILL.md:19-38](), [console-controller/padmap.py:4-9]()`

---

## 2. The `controls.json` Schema and Presets

The configuration file `console/controls.json` combines a baseline layout preset with explicit per-button overrides, analog deadzones, axis inversions, and trigger thresholds [console-controller/SKILL.md:5-8](), [console-controller/reference/controls-json.md:1-4]().

### Configuration Schema Reference

| Key | Meaning | Supported Values / Types |
| :--- | :--- | :--- |
| `layout` | Base preset layout to inherit from | `playstation`, `xbox`, `switch`, `switch-labels`, `keyboard` [console-controller/reference/controls-json.md:30]() |
| `buttons` | DS2 button to raylib gamepad button mappings | DS2 name mapping to a string, list of strings, or `[]` (unbind) [console-controller/reference/controls-json.md:31]() |
| `keyboard` | Keyboard key mappings for DS2 buttons or sticks | Raylib key names or stick direction tokens (`LSTICK_UP`, etc.) [console-controller/reference/controls-json.md:32]() |
| `deadzone` | Radial deadzone scaling factor | Float `0.0` to `0.9` (default `0.15`) or object `{"left": float, "right": float}` [console-controller/reference/controls-json.md:33]() |
| `invert_y` | Vertical stick axis inversion | `false`, `true` (right stick), `"left"`, `"right"`, `"both"` [console-controller/reference/controls-json.md:34]() |
| `stick_swap` | Swap left and right physical sticks | `true` or `false` [console-controller/reference/controls-json.md:35]() |
| `trigger_threshold` | Analog trigger actuation threshold | `null` (raylib button API) or float above `0.0` up to `1.0` [console-controller/reference/controls-json.md:36]() |
| `gamepad` | Player 1 raylib gamepad device slot | `"first"`, `"none"`, or integer `0` through `3` [console-controller/reference/controls-json.md:37]() |
| `players` | Number of active controller ports | `1` or `2` (port 2 receives the second connected pad) [console-controller/reference/controls-json.md:38]() |
| `touch` | Screen coordinates for Android touch zones | Array of button/stick zone configuration objects [console-controller/reference/controls-json.md:40]() |

```json
{
  "$comment": "Example Xbox layout preset with custom trigger threshold and deadzone",
  "layout": "xbox",
  "buttons": { "L3": "RIGHT_FACE_LEFT", "SQUARE": ["LEFT_THUMB"] },
  "deadzone": { "left": 0.12, "right": 0.2 },
  "invert_y": true,
  "trigger_threshold": 0.4,
  "players": 1
}
```

Sources: `[console-controller/reference/controls-json.md:1-43](), [console-controller/padmap.py:134-150]()`

---

## 3. `padmap.py` Implementation & Code Generation

`padmap.py` is a standard-library Python script that coordinates validation, preset expansion, and C++ source code generation [console-controller/padmap.py:2-12]().

### Subcommand Execution Pipeline

```mermaid
graph LR
    CLIArgs["sys.argv"] -->|ParsedBy| MainRouter["padmap.py:main"]
    MainRouter -->|Subcommand: init| InitPreset["Write console/controls.json"]
    MainRouter -->|Subcommand: check| ValidateConfig["Verify Bindings & Clash Checks"]
    MainRouter -->|Subcommand: gen| WriteCPP["Generate console/ps2_pad.cpp"]
    MainRouter -->|Subcommand: install| CopyToRepo["Backup Stock File & Copy to Target Repo"]
    ValidateConfig -->|FoundErrors| ExitError["sys.exit 1 or 2"]
    WriteCPP -->|Output| GeneratedFile["console/ps2_pad.cpp"]
```
Sources: `[console-controller/SKILL.md:31-44](), [console-controller/padmap.py:1-12]()`

### Key Validation Checks (`padmap.py check`)
1. **Unbound Controls:** Verifies that every DS2 button possesses at least one valid gamepad or keyboard binding [console-controller/reference/controls-json.md:59]().
2. **Duplicate Bindings:** Flags buttons or keys assigned to multiple targets unless explicitly declared in `allow_duplicates` [console-controller/reference/controls-json.md:60]().
3. **Symbol Resolution:** Validates all DS2 names against `DS2_NAMES`, raylib gamepad sources against `GAMEPAD_SOURCES`, and key tokens against `RAYLIB_KEY_SET` [console-controller/padmap.py:25-73]().
4. **Reserved Keys:** Issues warnings if `ESCAPE` is bound (since raylib interprets it as an application exit key) or if `F1` conflicts with debug UI toggles [console-controller/reference/controls-json.md:63-64]().

Sources: `[console-controller/SKILL.md:31-44](), [console-controller/padmap.py:25-73](), [console-controller/reference/controls-json.md:57-64]()`

---

## 4. DualShock 2 Report Structure and Runtime Integration

The generated `console/ps2_pad.cpp` fills a 32-byte DualShock 2 packet structure returned to the recompiled EE (Emotion Engine) kernel module (`Kernel/Stubs/Pad.cpp`) [console-controller/SKILL.md:56-64](), [console-controller/padmap.py:4-9]().

### Packet Layout Specification

* `data[0]`: Protocol header (`0x01`) [console-controller/SKILL.md:58]()
* `data[1]`: Controller mode byte (`0x73` for analog mode) [console-controller/SKILL.md:58]()
* `data[2]`: Button state low byte (**Active-LOW**, `0xFF` = unpressed) [console-controller/SKILL.md:58-61]()
* `data[3]`: Button state high byte (**Active-LOW**, `0xFF` = unpressed) [console-controller/SKILL.md:58-61]()
* `data[4..7]`: Analog stick axes `RX`, `RY`, `LX`, `LY` (`0x80` = centre, `0x00` = full left/up, `0xFF` = full right/down) [console-controller/SKILL.md:59]()

### DualShock 2 Button Bit Mask

| Bit Mask | DS2 Button | Bit Mask | DS2 Button |
| :--- | :--- | :--- | :--- |
| `0x0001` | `SELECT` [console-controller/SKILL.md:61]() | `0x0100` | `L2` [console-controller/SKILL.md:61]() |
| `0x0002` | `L3` [console-controller/SKILL.md:61]() | `0x0200` | `R2` [console-controller/SKILL.md:61]() |
| `0x0004` | `R3` [console-controller/SKILL.md:61]() | `0x0400` | `L1` [console-controller/SKILL.md:61]() |
| `0x0008` | `START` [console-controller/SKILL.md:61]() | `0x0800` | `R1` [console-controller/SKILL.md:61]() |
| `0x0010` | `UP` [console-controller/SKILL.md:61]() | `0x1000` | `TRIANGLE` [console-controller/SKILL.md:61]() |
| `0x0020` | `RIGHT` [console-controller/SKILL.md:61]() | `0x2000` | `CIRCLE` [console-controller/SKILL.md:61]() |
| `0x0040` | `DOWN` [console-controller/SKILL.md:61]() | `0x4000` | `CROSS` [console-controller/SKILL.md:61]() |
| `0x0080` | `LEFT` [console-controller/SKILL.md:61]() | `0x8000` | `SQUARE` [console-controller/SKILL.md:61]() |

Sources: `[console-controller/SKILL.md:56-65](), [console-controller/padmap.py:25-35]()`

---

## 5. Scripted Input Replay and Recording

When generated with the `--replay` flag, `ps2_pad.cpp` inspects environment variables during initialization to support automated testing protocols via `/console-tester` [console-controller/SKILL.md:34](), [console-controller/reference/controls-json.md:66-79]().

* **`PS2X_INPUT_SCRIPT=path/to/script.txt`**: Replays deterministic input sequences frame-by-frame. Live input on port 0 is bypassed while the script executes [console-controller/reference/controls-json.md:68, 79]().
* **`PS2X_INPUT_RECORD=path/to/output.txt`**: Captures live controller inputs into a replay-compatible log file [console-controller/reference/controls-json.md:91-92]().

### Script File Format
Each line specifies a target frame count, active button combinations joined by `+`, and optional analog stick coordinates (`LX, LY, RX, RY` ranging from `0` to `255`) [console-controller/reference/controls-json.md:69-75]().

```text
# Example replay script structure (templates/menu-walk.txt)
0     -
600   START          # press Start at frame 600
606   -
900   CROSS          # confirm menu selection
906   -
1500  - 128 0 128 128   # hold left stick UP for a duration
1560  -
```
Sources: `[console-controller/reference/controls-json.md:66-95](), [console-controller/templates/menu-walk.txt:1-17]()`

---

# Page: console-saves: Memory Cards

# console-saves: Memory Cards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console-saves/SKILL.md](console-saves/SKILL.md)
- [console-saves/memcard.py](console-saves/memcard.py)
- [console-saves/reference/cloud-sync.md](console-saves/reference/cloud-sync.md)
- [console-saves/reference/memcard-format.md](console-saves/reference/memcard-format.md)

</details>



The `console-saves` skill provides a comprehensive save manager and port integration layer (`memcard.py`) designed to import, export, back up, and synchronize PlayStation 2 memory card data with native port folder memory cards (`mc0` and `mc1`). This leaf page documents the architecture of `memcard.py`, memory card image geometry (with or without ECC), the folder memory card runtime format, `.psu` file interchange, and the cloud synchronization engine.

---

## 1. Architecture and Core Implementation

The backbone of the skill is `memcard.py`, a standard library Python 3.8+ script that handles read-only parsing of PCSX2 card images (`.ps2`, `.mcd`, `.bin`), serialization into the port's folder memory card structure, `.psu` single-save manipulation, timestamped backups, and two-way cloud synchronization.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCmd["User Request: Bring saves over, sync, backup"]
    end
    subgraph "Code Entity Space"
        Main["memcard.py entrypoint"] --> CardClass["Card(path) class"]
        Main --> EntryClass["Entry class"]
        Main --> SyncFn["sync() engine"]
        CardClass --> Superblock["Superblock & FAT reader"]
        SyncFn --> StateJson[".console-sync.json state tracking"]
    end
    UserCmd --> Main

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: `console-saves/memcard.py:1-42()`, `console-saves/SKILL.md:1-15()`*

### Key Classes and Error Handling

`memcard.py` defines two primary exception types for operational flow control:
* `ToolError`: Raised on bad inputs, truncated images, or invalid names. Exits with code `2` [`console-saves/memcard.py:66-67()`].
* `Attention`: Raised when checks fail, such as encountering sync conflicts, damaged saves, or missing cloud files. Exits with code `1` [`console-saves/memcard.py:70-71()`].

The `Card` class manages memory card images [console-saves/memcard.py:160-163()], verifying the magic bytes `Sony PS2 Memory Card Format ` [`console-saves/memcard.py:36()`] and unpacking card geometry. The `Entry` class represents file and folder nodes within card images and folder structures [console-saves/memcard.py:136-147()].

*Sources: `console-saves/memcard.py:22-73()`, `console-saves/memcard.py:136-182()`*

---

## 2. Memory Card Image Formats and Superblock Geometry

Memory card images (`.ps2`, `.mcd`, `.bin`) are treated as **read-only** structures because writing back to raw card images requires complex Error Correction Code (ECC) calculations [console-saves/SKILL.md:25(), console-saves/SKILL.md:97()]. 

### Image Sizes and ECC Variants
* **Raw Dumps / `.mcd` (No ECC):** 8,388,608 bytes (16,384 pages $\times$ 512 bytes) [console-saves/reference/memcard-format.md:14()].
* **PCSX2 Dumps / `.ps2` (With ECC):** 8,650,752 bytes (16,384 pages $\times$ [512 data bytes + 16 spare ECC bytes]) [console-saves/reference/memcard-format.md:15()].

### Superblock Layout (Page 0)
The card superblock resides at page offset 0 and defines the card layout [console-saves/reference/memcard-format.md:22-42()]:

| Offset | Field | Standard 8 MB Value |
| --- | --- | --- |
| `0x00` | Magic String | `Sony PS2 Memory Card Format ` [console-saves/reference/memcard-format.md:26()] |
| `0x1C` | Version String | `1.2.0.0` (or `1.1`, `1.0`) [console-saves/reference/memcard-format.md:27()] |
| `0x28` | Page Length (`u16`) | `512` [console-saves/reference/memcard-format.md:28()] |
| `0x2A` | Pages per Cluster (`u16`) | `2` [console-saves/reference/memcard-format.md:29()] |
| `0x30` | Clusters per Card (`u32`) | `8192` [console-saves/reference/memcard-format.md:32()] |
| `0x34` | Allocation Offset (`u32`) | `41` [console-saves/reference/memcard-format.md:33()] |
| `0x50` | Indirect FAT List (`u32[32]`) | Points to indirect FAT clusters [console-saves/reference/memcard-format.md:38()] |

### FAT Traversal
File allocation table (FAT) chains are traversed using a two-level indexing scheme via `ifc_list` [console-saves/reference/memcard-format.md:43-53()]. Entry bits indicate allocation status (`FAT_ALLOCATED = 0x80000000`) [console-saves/memcard.py:58()]. Loops, jumps into free clusters, or truncated chains trigger a warning, causing `export` to skip the damaged save and exit with code `1` [console-saves/reference/memcard-format.md:63-66()].

*Sources: `console-saves/memcard.py:160-182()`, `console-saves/reference/memcard-format.md:1-67()`*

---

## 3. Folder Memory Card Format (Port Runtime)

The PS2Recomp runtime abandons card images, maintaining memory card slot 1 as plain folders in `mc0` adjacent to the game's compiled ELF (with slot 2 stored in sibling folder `mc1`) [console-saves/SKILL.md:19-22()].

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserSave["Game Save Folder (mc0:/BASLUS-20312GAME/)"]
    end
    subgraph "Code Entity Space"
        Runtime["ps2_runtime.cpp configureIoPathsFromElf"] --> Stub["Kernel/Stubs/MemoryCard.cpp getMcRootPath"]
        Stub --> HostPath["guestMcPathToHostPath"]
        HostPath --> DiskFolder["<elf dir>/mc0/BASLUS-20312GAME/"]
    end
    UserSave --> Runtime

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: `console-saves/SKILL.md:19-22()`, `console-saves/reference/memcard-format.md:127-140()`*

### Runtime Mapping and Operations
* **Root Paths:** Default to `<elf dir>/mc0` (`PS2Runtime::configureIoPathsFromElf`) [console-saves/reference/memcard-format.md:129()].
* **Path Translation:** Guest paths like `mc0:/BASLUS-20312GAME/DATA` resolve directly to `<mcRoot>/BASLUS-20312GAME/DATA` preserving case [console-saves/reference/memcard-format.md:131-133()].
* **Formatting Safety:** In-game formatting options invoke `sceMcFormat` or `sceMcUnformat`, which execute `std::filesystem::remove_all` on the entire `mc0` directory and recreate it empty [console-saves/SKILL.md:94-96(), console-saves/reference/memcard-format.md:137-138()]. Users must back up beforehand.
* **RPC Forwarding:** Games interacting with `MCSERV` via SIF RPC are handled by `ps2xIOP/src/modules/mcserv.cpp` [console-saves/SKILL.md:103(), console-saves/reference/memcard-format.md:139-140()].

*Sources: `console-saves/SKILL.md:19-28()`, `console-saves/reference/memcard-format.md:127-140()`*

---

## 4. PSU Export, Import, and Backup Pipeline

Single saves can be interchanged via `.psu` files (the EMS / uLaunchELF format) [console-saves/reference/memcard-format.md:113-125()]. 

### `.psu` Layout
1. A 512-byte directory entry for the root folder (mode `0x8427`) [console-saves/reference/memcard-format.md:116()].
2. `.` and `..` 512-byte entries [console-saves/reference/memcard-format.md:117-118()].
3. For each file: a 512-byte entry followed by file data zero-padded to a 1024-byte cluster multiple [console-saves/reference/memcard-format.md:119-122()].

### Backup and Restore
* **Backups:** `memcard.py backup <elf dir>/mc0` generates a timestamped zip archive (`console/saves/backups/<game>-mc0-<UTC time>.zip`), maintaining the newest 20 per card [console-saves/SKILL.md:37(), console-saves/SKILL.md:42(), console-saves/SKILL.md:55()].
* **Restores:** `restore <zip> --to mc0` extracts archives, automatically backing up existing contents first [console-saves/SKILL.md:41(), console-saves/SKILL.md:77-78()].

*Sources: `console-saves/SKILL.md:35-43()`, `console-saves/reference/memcard-format.md:113-125()`*

---

## 5. Cloud Sync and Conflict Resolution Engine

The `memcard.py sync` command coordinates two-way synchronization between `mc0` and a user-designated cloud folder (e.g., iCloud Drive, Dropbox, Google Drive, OneDrive, or Syncthing) [console-saves/reference/cloud-sync.md:3-6()].

### Sync State Tracking
Sync operations maintain state via `.console-sync.json` located next to `mc0`, recording SHA-256 hashes and file sizes from the previous sync run [console-saves/reference/cloud-sync.md:29-31()].

| Local (`mc0`) Status | Cloud Status | Resulting Action |
| --- | --- | --- |
| Same content | Same content | No action [console-saves/reference/cloud-sync.md:35()] |
| Changed | Unchanged | **Push** (copy up to cloud) [console-saves/reference/cloud-sync.md:36()] |
| Unchanged | Changed | **Pull** (copy down to `mc0`; zips `mc0` first) [console-saves/reference/cloud-sync.md:37()] |
| Changed | Changed | **Conflict**: neither side is modified [console-saves/reference/cloud-sync.md:38()] |
| Present | Missing | **Push** (prevents deletion propagation) [console-saves/reference/cloud-sync.md:39()] |

### Conflict Resolution
When changes occur on both sides simultaneously, `sync` creates a conflict folder at `<cloud>/.console-conflicts/<UTC time>-<device>/` containing `here/` and `cloud/` trees, exits with code `1`, and leaves live files untouched [console-saves/reference/cloud-sync.md:47-51()]. Conflicts are resolved using preference flags [console-saves/reference/cloud-sync.md:53-58()]:
* `--prefer local`: Overwrites cloud with local data [console-saves/reference/cloud-sync.md:55()].
* `--prefer cloud`: Overwrites local with cloud data (after backing up `mc0`) [console-saves/reference/cloud-sync.md:56()].
* `--prefer newest`: Selects the file with the newer modification timestamp [console-saves/reference/cloud-sync.md:57()].

*Sources: `console-saves/SKILL.md:38()`, `console-saves/reference/cloud-sync.md:1-75()`*

---

## 6. Guard Rails and Operational Safety

The skill enforces strict operational safeguards:
* **Bring Your Own Game:** Users must supply legally dumped games and saves. Downloading copyrighted ISOs, ELFs, or BIOS files is prohibited [console-saves/SKILL.md:88-89()].
* **Data Privacy:** Game binaries, ELF files, and recompiled C++ outputs remain local. Cloud save folders must be kept private rather than publicly shared [console-saves/SKILL.md:90-91()].
* **Pre-Change Backups:** Destructive operations (`export --force`, `psu import --force`, `restore --force`, and syncing writes) automatically generate local zip backups before execution [console-saves/SKILL.md:93()].
* **Read-Only Card Images:** `memcard.py` never writes directly to `.ps2` or `.mcd` container files [console-saves/SKILL.md:97()].

*Sources: `console-saves/SKILL.md:86-99()`*

---

# Page: Build and Distribution (console-anywhere)

# Build and Distribution (console-anywhere)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console-anywhere/SKILL.md](console-anywhere/SKILL.md)
- [console-anywhere/targets.py](console-anywhere/targets.py)

</details>



The `console-anywhere` skill handles cross-platform compilation, toolchain diagnostics, build plan generation, and safe packaging for PS2Recomp ports across multiple target architectures (Windows, macOS, Linux, Steam Deck, Android, and PS Vita). Its core purpose is to orchestrate native execution of `ps2EntryRunner` binaries while enforcing strict legal guardrails that prevent proprietary game files (such as ISOs, ELFs, or IRX modules) from entering distribution packages [console-anywhere/SKILL.md:1-28](). 

The primary interface for this skill is the python module `console-anywhere/targets.py`, which provides subcommands including `doctor`, `plan`, `package`, `guard`, and `recomp-json` [console-anywhere/targets.py:2-15]().

Sources: [console-anywhere/SKILL.md:1-28](), [console-anywhere/targets.py:2-15]()

### Diagram: Build and Distribution Toolchain Architecture

```mermaid
graph TD
    UserCmd["User Command (CLI)"] --> TargetsPy["console-anywhere/targets.py"]
    TargetsPy --> SubDoctor["targets.py:doctor (Probe class)"]
    TargetsPy --> SubPlan["targets.py:plan"]
    TargetsPy --> SubPackage["targets.py:package"]
    TargetsPy --> SubGuard["targets.py:guard"]
    TargetsPy --> SubJson["targets.py:recomp-json"]
    
    SubDoctor --> HostProbe["platform.system() & shutil.which()"]
    SubPackage --> GuardCheck["GameData Guard Rules"]
    
    subD["Natural Language & Code Mapping"]
    style subD fill:none,stroke:none
```
Sources: [console-anywhere/SKILL.md:32-41](), [console-anywhere/targets.py:17-46]()

---

## 5.1 targets.py CLI: doctor, plan, package, recomp-json

The `targets.py` script exposes several subcommands designed to diagnose, build, and package ports [console-anywhere/targets.py:2-15](). The `doctor` subcommand utilizes the `Probe` class to inspect local build toolchains (CMake, MSVC, Ninja, Clang, Android NDK, or Vita toolchains) and outputs precise installation commands for any missing dependencies [console-anywhere/targets.py:54-124](). The `plan` subcommand extracts build steps from upstream documentation, while `package` and `guard` construct player distribution folders and validate file safety [console-anywhere/SKILL.md:5-13]().

For deep technical details on subcommand internals, Probe diagnostics, and staging pipelines, see [targets.py CLI: doctor, plan, package, recomp-json](#5.1).

Sources: [console-anywhere/SKILL.md:5-13](), [console-anywhere/targets.py:2-15](), [console-anywhere/targets.py:54-124]()

---

## 5.2 Platform Targets and Toolchains

Building a PS2Recomp port requires different toolchains depending on the host and target device. Supported targets include `windows`, `macos` (using `sse2neon` for Apple Silicon), `linux`, `steamdeck`, `android`, `vita`, and experimental `web` runners [console-anywhere/SKILL.md:19-23](). CMake flags control optional components like FFmpeg-based cutscene playback (`-DPS2X_ENABLE_FFMPEG`) [console-anywhere/targets.py:127-142]().

For comprehensive platform requirements, CMake configurations, and raylib/FFmpeg integration, see [Platform Targets and Toolchains](#5.2).

Sources: [console-anywhere/SKILL.md:19-23](), [console-anywhere/targets.py:127-142]()

---

## 5.3 Game-Data Guard and Player Packages

Distribution safety is enforced programmatically by `targets.py:package` and `targets.py:guard` [console-anywhere/SKILL.md:9-10](). The build system strictly prohibits packaging ISO images, binary disc dumps, PS2 ELFs, IRX modules, `SYSTEM.CNF`, or recompiled runner source code [console-anywhere/SKILL.md:98-101](). The generated output contains only the native runner executable (`ps2EntryRunner`), necessary runtime libraries, an empty `game/` folder for user-supplied data, launch scripts, and project descriptors like `.console-dist.json` and `PLAYERS.md` [console-anywhere/SKILL.md:52-57]().

For guard classification rules, allow-lists (`dist-allow.txt`), and template structures, see [Game-Data Guard and Player Packages](#5.3).

Sources: [console-anywhere/SKILL.md:52-57](), [console-anywhere/SKILL.md:98-101]()

### Diagram: Packaging and Game-Data Guard Pipeline

```mermaid
graph TD
    InputRunner["Built Binary (ps2EntryRunner)"] --> PackageFunc["targets.py:package"]
    PackageFunc --> GuardScan["targets.py:guard (Recursive Check)"]
    GuardScan --> SizeCheck{"File Size > MAX_FILE?"}
    SizeCheck -- Yes --> Refuse["Refuse Packaging (Exit Code 1)"]
    SizeCheck -- No --> MagicCheck{"Matches ISO/ELF/IRX Magic?"}
    MagicCheck -- Yes --> Refuse
    MagicCheck -- No --> AllowCheck{"Listed in dist-allow.txt?"}
    AllowCheck -- Yes --> Safe["Allow False Positive"]
    AllowCheck -- No --> Safe
    Safe --> OutputDist["Create console/dist/<name>/"]
    
    subD2["Guard Verification Entity Flow"]
    style subD2 fill:none,stroke:none
```
Sources: [console-anywhere/SKILL.md:94-101](), [console-anywhere/targets.py:39-45]()

---

# Page: targets.py CLI: doctor, plan, package, recomp-json

# targets.py CLI: doctor, plan, package, recomp-json

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console-anywhere/SKILL.md](console-anywhere/SKILL.md)
- [console-anywhere/targets.py](console-anywhere/targets.py)

</details>



This leaf page details the implementation, data structures, and execution flow of `console-anywhere/targets.py`, the cross-platform tool responsible for toolchain diagnostics (`doctor`), build plan generation (`plan`), player package staging (`package`), safety verification (`guard`), and project metadata generation (`recomp-json`) [console-anywhere/targets.py:2-15]().

Sources: [console-anywhere/targets.py:1-46](), [console-anywhere/SKILL.md:1-15]()

---

## Architecture and Subcommand Overview

The `targets.py` script is implemented as a Python 3.8+ standard library script [console-anywhere/targets.py:14]() with zero external dependencies. It exposes a unified command-line interface via `argparse` [console-anywhere/targets.py:17]() supporting targets such as `windows`, `macos`, `linux`, `steamdeck`, `android`, `vita`, and `web` [console-anywhere/targets.py:29]().

### Subcommand Summary

| Subcommand | Purpose | Key Parameters | Exit Codes |
| --- | --- | --- | --- |
| `doctor` | Inspects host toolchain, compilers, and dependencies against requirements | `--target <t>`, `--target all` | `0`: OK, `1`: Missing items |
| `plan` | Prints target-specific build instructions sourced from PS2Recomp and target readmes | `--target <t>`, `--repo <path>`, `--build-dir <path>`, `--elf-name <name>` | `0`: OK, `2`: Bad input |
| `package` | Builds staging layout (`game/`, runner, libraries, scripts, `.recomp.json`) while running safety checks | `--runner <file>`, `--target <t>`, `--out <dir>`, `--game`, `--serial`, `--lib` | `0`: OK, `1`: Refused (guard violation) |
| `guard` | Audits any directory for prohibited game artifacts, binaries, and large files | Path argument | `0`: Safe, `1`: Contains game data |
| `recomp-json` | Writes out optional project description file `.recomp.json` | `--game`, `--serial`, `--status` | `0`: OK |

Sources: [console-anywhere/targets.py:2-15](), [console-anywhere/SKILL.md:32-46]()

---

## Probe Toolchain Diagnostics (`doctor`)

The `doctor` subcommand relies on the `Probe` class to abstract host system interactions, environment inspection, command execution, and file system queries [console-anywhere/targets.py:54-81]().

### The `Probe` Class

```python
class Probe:
    """What doctor may look at on this machine. Tests pass a fake one."""
    def __init__(self):
        self.system = platform.system()
        self.machine = platform.machine().lower()
        self.env = dict(os.environ)

    def which(self, name):
        return shutil.which(name)

    def run(self, cmd, timeout=15):
        ...
```
*Sources: [console-anywhere/targets.py:54-81]()*

### Verification Functions
Toolchain verification relies on helper checkers like `check_cmake`, `check_tool`, and `check_ffmpeg` [console-anywhere/targets.py:106-142](). These inspect the environment, parse version strings via regex patterns [console-anywhere/targets.py:83-88](), and return standardized check dictionaries:
```python
def _check(name, ok, required=True, found="", fix=""):
    return {"name": name, "ok": bool(ok), "required": required, "found": found, "fix": fix}
```
*Sources: [console-anywhere/targets.py:90-91]()*

```mermaid
graph TD
    A["CLI Command: doctor"] --> B["Probe Class Initialization"]
    B --> C["_host_target(probe)"]
    C --> D["doctor_desktop / doctor_android / doctor_vita"]
    D --> E["check_cmake()"]
    D --> F["check_tool()"]
    D --> G["check_ffmpeg()"]
    E --> H["Report Results & Install Hints"]
    F --> H
    G --> H

    subgraph "Code Entities"
    B["Probe.__init__ targets.py:57"]
    C["_host_target targets.py:94"]
    E["check_cmake targets.py:106"]
    F["check_tool targets.py:119"]
    G["check_ffmpeg targets.py:127"]
    end
```
*Diagram: Toolchain Diagnostics Execution Flow*

Sources: [console-anywhere/targets.py:54-160]()

---

## Build Plan Generation (`plan`)

The `plan` subcommand references embedded knowledge derived from PS2Recomp's repository structure, `android/README.md`, `android/app/build.gradle`, `vita/setup.sh`, and `vita/build.sh` [console-anywhere/targets.py:6-7](). 

It produces incremental build instructions tailored to the target architecture without cleaning existing build artifacts [console-anywhere/SKILL.md:67-71](). For example, when targeting `steamdeck` or `linux`, it maps CMake configurations with Raylib and FFmpeg integration, while `android` invokes Gradle tasks and `vita` executes VPK packaging shell scripts.

Sources: [console-anywhere/targets.py:6-7](), [console-anywhere/SKILL.md:67-71]()

---

## Staging, Packaging, and Safety Pipeline (`package`, `guard`)

The `package` and `guard` subcommands enforce strict data isolation guarantees. A port must never distribute copyrighted game assets, ISO images, original ELFs, or IRX modules [console-anywhere/SKILL.md:96-100]().

### Guard Validation Logic
The guard check traverses the target staging directory and evaluates every file against rejection rules:
1. **Magic Number and Extension Checks**: Refuses files with extensions or headers matching ISO, BIN, IMG, MDF, NRG, CHD, CSO, and ISO 9660 layouts [console-anywhere/SKILL.md:98-99]().
2. **Binary and Module Detection**: Rejects PS2 ELF executables and IRX kernel modules [console-anywhere/SKILL.md:99]().
3. **Filename Signatures**: Flags disc-descriptor names such as `SYSTEM.CNF` or serial patterns like `SLUS_203.12` [console-anywhere/SKILL.md:99-100]().
4. **Size Threshold**: Automatically flags any single file exceeding `MAX_FILE` (`512 MB`) [console-anywhere/targets.py:42](), [console-anywhere/SKILL.md:100]().
5. **Staging Layout**: Ensures an empty `game/` placeholder folder exists with `PUT-YOUR-GAME-HERE.txt` [console-anywhere/targets.py:44](), [console-anywhere/SKILL.md:8]().

```mermaid
graph TD
    A["CLI Command: package or guard"] --> B["Staging Directory Scan"]
    B --> C["File Evaluation Loop"]
    C --> D{{"File Size > 512MB?"}}
    D -- Yes --> E["Refuse: Exceeds MAX_FILE"]
    D -- No --> F{{"Matches Disc/ELF/IRX Signature?"}}
    F -- Yes --> G["Refuse: Protected Game Asset"]
    F -- No --> H["Check Allow List (.console-dist.json)"]
    H --> I{{"Allowed False Positive?"}}
    I -- Yes --> J["Permit File"]
    I -- No --> K{{"Prohibited Pattern?"}}
    K -- Yes --> G
    K -- No --> J

    subgraph "Code Entities"
    B -->|"targets.py:package"| L["targets.py Staging Logic"]
    H -->|"targets.py:guard"| M["DIST_MARKER checks"]
    end
```
*Diagram: Packaging and Guard Verification Pipeline*

Sources: [console-anywhere/targets.py:41-45](), [console-anywhere/SKILL.md:8-10], [96-100]()

---

## Component Mapping: Natural Language to Code Entity Space

To bridge user intent with the underlying codebase implementation, the following mapping links operational commands and concepts to their corresponding Python functions and constants in `targets.py`.

```mermaid
graph LR
    subgraph "Natural Language Space"
    NL1["Check my build tools"]
    NL2["Generate compilation steps"]
    NL3["Package player folder"]
    NL4["Verify distribution safety"]
    end

    subgraph "Code Entity Space"
    CE1["targets.py:doctor() -> Probe & check_*"]
    CE2["targets.py:plan() -> TARGETS dict"]
    CE3["targets.py:package() -> DIST_MARKER & PLACEHOLDER"]
    CE4["targets.py:guard() -> MAX_FILE & REGIONS"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
```
*Diagram: Natural Language to Code Entity Space Mapping*

Sources: [console-anywhere/targets.py:2-46](), [console-anywhere/SKILL.md:32-41]()

---

# Page: Platform Targets and Toolchains

# Platform Targets and Toolchains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console-anywhere/reference/targets.md](console-anywhere/reference/targets.md)

</details>



## Purpose and Scope
This page details the cross-platform build requirements, CMake flag configurations, external library integrations (`raylib`, `FFmpeg`, `sse2neon`), and platform-specific compilation workflows for Windows, macOS, Linux, Steam Deck, Android, PS Vita, and Web targets within the `console-skill` ecosystem [console-anywhere/reference/targets.md:1-110]().

---

## 1. Shared Build Architecture and CMake Configuration

The core build infrastructure relies on a centralized CMake project structure. The root `CMakeLists.txt` requires CMake version 3.21 or higher [console-anywhere/reference/targets.md:6-8](). 

### Key CMake Options and Targets
* **Project Options**: `PS2X_BUILD_RECOMP`, `PS2X_BUILD_RUNTIME`, `PS2X_BUILD_ANALYZER`, `PS2X_BUILD_TEST`, and `PS2X_BUILD_STUDIO` [console-anywhere/reference/targets.md:9-10]().
* **Runner Target**: `ps2EntryRunner` compiles as an executable on desktop/embedded platforms and as a shared library on Android [console-anywhere/reference/targets.md:10-11]().
* **Source Composition**: The runner executable combines recompiled game code from `ps2xRuntime/src/runner/*.cpp` with the core entry point located in `ps2xRuntime/src/main.cpp` [console-anywhere/reference/targets.md:12-13]().
* **Runtime Debug & Logging Flags** (`ps2xRuntime/CMakeLists.txt`):
  * `PS2X_ENABLE_DEBUG_UI`: Enables the F1 debug panel on desktop environments [console-anywhere/reference/targets.md:22-23]().
  * `PS2X_SHOW_WINDOWS_CONSOLE`: Forces a console window for Windows Release builds [console-anywhere/reference/targets.md:23-24]().
  * `PS2X_ENABLE_RUNTIME_LOGS` & `PS2X_ENABLE_IOP_RPC_TRACE`: Diagnostic logging options recommended for debugging sessions [console-anywhere/reference/targets.md:24-25]().

```mermaid
graph TD
    Root["CMakeLists.txt"] -->|Defines Target| Runner["ps2EntryRunner"]
    Runner -->|Links Files| MainCpp["ps2xRuntime/src/main.cpp"]
    Runner -->|Links Recompiled Logic| RunnerCpp["ps2xRuntime/src/runner/*.cpp"]
    Runner -->|Configures Options| Opts["PS2X_ENABLE_DEBUG_UI / PS2X_ENABLE_FFMPEG"]
    
    sub52["Code Entity Mapping"]
    classDef default stroke:#000,fill:#fff;
```
*Sources: [console-anywhere/reference/targets.md:6-25]()*

---

## 2. External Dependencies and Runtime Layering

The execution environment depends on several major third-party libraries managed via CMake or platform-specific SDK scripts:

* **raylib 5.5**: Automatically fetched by CMake for desktop and Android builds to handle windowing and graphics rendering [console-anywhere/reference/targets.md:16-17]().
* **FFmpeg**: Controlled via `PS2X_ENABLE_FFMPEG` (enabled by default on desktop platforms, disabled on Android) to decode MPEG cutscenes [console-anywhere/reference/targets.md:17-18](). Windows fetches prebuilt DLLs via `cmake/CopyFfmpegDlls.cmake`, whereas macOS and Linux link dynamically via `pkg-config` [console-anywhere/reference/targets.md:17-19](). Disabling FFmpeg results in cutscenes rendering stub frames [console-anywhere/reference/targets.md:18-19]().
* **sse2neon v1.9.1**: Automatically fetched on ARM hosts (Apple Silicon, ARM Linux, Android arm64, and the PS Vita) to map SSE intrinsics to NEON instructions, defining `USE_SSE2NEON` globally [console-anywhere/reference/targets.md:19-21]().

```mermaid
graph TD
    BuildSystem["CMake Build Engine"] -->|Fetches| Raylib["raylib v5.5"]
    BuildSystem -->|Links| FFmpeg["FFmpeg Libraries"]
    BuildSystem -->|Conditional ARM Fetch| SSE2Neon["sse2neon v1.9.1"]
    
    Raylib --> Windowing["Graphics & Input Subsystem"]
    FFmpeg --> Cutscenes["MPEG Cutscene Decoder"]
    SSE2Neon --> Intrinsics["SIMD Translation Layer"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: [console-anywhere/reference/targets.md:16-21]()*

---

## 3. Desktop Platforms and Steam Deck

### Windows
* **Requirements**: Visual Studio 2022 with the C++ workload, CMake, and Git [console-anywhere/reference/targets.md:27-28]().
* **Build Command**: `cmake -S . -B out/build` followed by `cmake --build out/build --config Release --target ps2EntryRunner` [console-anywhere/reference/targets.md:28-30]().
* **Deployment**: FFmpeg DLLs are copied automatically next to the executable in `out/build/ps2xRuntime/Release/` [console-anywhere/reference/targets.md:30-31]().

### macOS
* **Requirements**: Xcode Command Line Tools and Homebrew (`brew install cmake ninja pkg-config ffmpeg`) [console-anywhere/reference/targets.md:33-35]().
* **Quarantine Handling**: Unsigned binaries transferred between macOS systems may require clearing the quarantine attribute via `xattr -dr com.apple.quarantine <folder>` [console-anywhere/reference/targets.md:37-39]().

### Linux
* **Requirements**: C++20 compiler, CMake, Ninja, Git, `pkg-config`, FFmpeg development packages, and raylib X11/GL development headers (`libx11-dev libxrandr-dev libxinerama-dev libxcursor-dev libxi-dev libgl1-mesa-dev`) [console-anywhere/reference/targets.md:41-45]().

### Steam Deck
* **Native Route**: Build within a `distrobox` container or an compatible x86_64 Linux environment. Disable FFmpeg (`-DPS2X_ENABLE_FFMPEG=OFF`) if system library mismatches occur [console-anywhere/reference/targets.md:50-53]().
* **Proton Route**: Execute the Windows build through Proton with the target ELF supplied in launch options [console-anywhere/reference/targets.md:53-55]().
* **Input Mapping**: Steam Input maps the Steam Deck hardware to an Xbox-style layout, aligning with the `/console-controller` `xbox` control profile [console-anywhere/reference/targets.md:56-58]().

*Sources: [console-anywhere/reference/targets.md:26-58]()*

---

## 4. Embedded and Mobile Platforms (Android, PS Vita, Web)

### Android
* **Toolchain Requirements**: Android Studio or Gradle 8.7+ with JDK 17, SDK 34, NDK `28.2.13676358`, and CMake 3.22.1 [console-anywhere/reference/targets.md:62-64]().
* **ABI Targets**: `arm64-v8a` and `x86_64` (`minSdk 28`, application ID `com.ps2x.runner`) [console-anywhere/reference/targets.md:64-65]().
* **Boot Configuration**: The ELF path is injected via the `ps2xBootElf` Gradle property (defaulting to `/storage/emulated/0/Android/data/com.ps2x.runner/files/game.elf`) [console-anywhere/reference/targets.md:66-68]().
* **Debugging**: Logs are routed to logcat under the tag `ps2x` via `src/main.cpp` [console-anywhere/reference/targets.md:71-73]().

### PS Vita
* **Toolchain Requirements**: VitaSDK with `$VITASDK` exported and added to `PATH` [console-anywhere/reference/targets.md:82-84]().
* **Setup Script**: `./vita/setup.sh` stages PVR_PSP2 v3.9, gl4es4vita 1.1.4, SDL2 2.32.2, and Quenom's raylib 5.5 port modules into `ps2xRuntime/vita/module/` [console-anywhere/reference/targets.md:84-87]().
* **Build Script**: `./vita/build.sh` configures the project with analyzer, test, and studio suites disabled, packaging the output as a `.vpk` with title ID `RANJ00001` (`PS2 Retro X`) [console-anywhere/reference/targets.md:88-92]().

### Web Recomp (Alternative Runtime)
* **Framework**: `snuri00/ps2-web-recomp` provides an alternative WebAssembly and WebGPU stack (`eerecomp`) [console-anywhere/reference/targets.md:97-100]().
* **Pipeline**: Uses `scripts/port.sh` to package disc images and `scripts/serve.py` to launch a local server running on port `8620` [console-anywhere/reference/targets.md:100-103](). Emscripten is auto-downloaded into `tools/emsdk` on first execution [console-anywhere/reference/targets.md:103-105]().

*Sources: [console-anywhere/reference/targets.md:60-110]()*

---

# Page: Game-Data Guard and Player Packages

# Game-Data Guard and Player Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console-anywhere/reference/guard.md](console-anywhere/reference/guard.md)
- [console-anywhere/templates/PLAYERS.md](console-anywhere/templates/PLAYERS.md)

</details>



## Purpose and Scope

This page covers the technical implementation and operational rules of the game-data guard and player package distribution system within the `console-anywhere` build infrastructure. The guard ensures that compiled distribution packages never contain copyrighted PlayStation 2 system files, proprietary game binaries, or raw disc images, enforcing a strict "bring-your-own-disc" model [console-anywhere/reference/guard.md:1-48] while providing the necessary host runner binaries, patches, and instructions via `PLAYERS.md` [console-anywhere/templates/PLAYERS.md:1-42].

---

## 1. Guard Classification and Refusal Rules

The guard script, invoked via `targets.py package` or directly via `targets.py guard <folder>`, inspects a staging directory to intercept and block copyrighted assets before a release zip or shared build is finalized [console-anywhere/reference/guard.md:3-5]. 

The classification engine scans files against a strict heuristic rule set categorizing assets into prohibited game elements, host execution artifacts, and permitted user modifications [console-anywhere/reference/guard.md:7-22].

| Category | Detection Criteria / Signatures | Action |
| :--- | :--- | :--- |
| **Disc Images** | Extensions (`.iso`, `.bin`, `.img`, `.mdf`, `.mds`, `.nrg`, `.chd`, `.cso`, `.zso`, `.ecm`, `.cue`, `.ccd`, `.sub`, `.isz`, `.dax`). Magic bytes: `CD001` at offset `0x8001` or `0x9319`, `MComprHD`, `CISO`, `ZISO` [console-anywhere/reference/guard.md:11]. | **Refused** |
| **PS2 Programs** | 32-bit ELF files with machine architecture `8` (MIPS) including main game ELFs, overlays, and IRX driver modules [console-anywhere/reference/guard.md:12]. | **Refused** |
| **Disc File Names** | Serial-style names (four letters, `_` or `-`, digits like `SLUS_203.12`), `SYSTEM.CNF`, or any `.irx` extension [console-anywhere/reference/guard.md:13]. | **Refused** |
| **Recompiled Code** | `register_functions.cpp`, `ps2_recompiled_functions.h`, `ps2_recompiled_stubs.h`, C/C++ files under any `runner/` folder, or files including `ps2_recompiled_functions.h` / using `g_ps2RecompiledFunctionTable` [console-anywhere/reference/guard.md:14]. | **Refused** |
| **Game Asset Folder** | Any content inside the `game/` directory except `PUT-YOUR-GAME-HERE.txt` (ships completely empty) [console-anywhere/reference/guard.md:15]. | **Refused** |
| **File Size Exceedance** | Any single file exceeding 512 MB [console-anywhere/reference/guard.md:16]. | **Refused** |
| **User Modifications** | `.pnach` patches, override `.cpp` files, controller mappings (`controls.json`), replay scripts, and local saves [console-anywhere/reference/guard.md:18-20]. | **Allowed** |

```mermaid
graph TD
    ScanDir["targetsPyGuardScan"] --> CheckExt{"CheckExtensionOrMagic"}
    CheckExt -->|ISO_CHD_ELF_IRX| Refused[AbortBuild]
    CheckExt -->|SystemFiles_SYSTEMCNF| Refused
    CheckExt -->|RunnerSource_RecompiledCpp| Refused
    CheckExt -->|GameDirContent_ExcludingPlaceholder| Refused
    CheckExt -->|SizeOver512MB| Refused
    CheckExt -->|Pnach_Overrides_ControllerMaps_Saves| Allowed[PermitDistribution]
```
*Figure 5.3.1: Guard classification pipeline mapping input files against refusal heuristics in `targets.py`.*

Sources: `console-anywhere/reference/guard.md:1-23`

---

## 2. Allow-list Configuration: `dist-allow.txt` and `.console-dist.json`

When legitimate user files trigger false positives (such as large custom video files or non-disc binary settings configurations), developers can explicitly permit them using `dist-allow.txt` [console-anywhere/reference/guard.md:26-33].

### Syntax and Validation Rules
* One entry per line using shell glob patterns (e.g., `videos/*.mp4`) matched against relative paths inside the distribution folder [console-anywhere/reference/guard.md:35].
* Every allowed entry **must** include an inline comment explaining the non-disc origin after a `#` character; a line without a reason causes an immediate verification error [console-anywhere/reference/guard.md:27-35].
* Protected system assets—such as disc images, PS2 ELFs, IRX modules, `SYSTEM.CNF`, runner source files, and anything within `game/`—cannot be overridden or allowed under any circumstance [console-anywhere/reference/guard.md:37-38].

```
# console/dist-allow.txt
settings.bin            # my own key bindings export, not from the disc
videos/intro-mine.mp4   # my own 600 MB intro video
```
*Source: `console-anywhere/reference/guard.md:29-33*

Upon successful packaging, allowed files and verification telemetry are permanently recorded into `.console-dist.json` to maintain audit transparency [console-anywhere/reference/guard.md:35-37].

Sources: `console-anywhere/reference/guard.md:24-39`

---

## 3. Player Packages and `PLAYERS.md` Template

Because compiled runner binaries are derived from PS2 game source code via PS2Recomp, the resulting distribution package remains tied to the end user's legally owned physical media [console-anywhere/reference/guard.md:40-47]. The distribution package includes a generated `PLAYERS.md` file based on the template located at `console-anywhere/templates/PLAYERS.md` [console-anywhere/templates/PLAYERS.md:1-42].

### Template Fields and Instructions
The template provides instructions for dumping optical media, extracting data files, and running the native executable:

```markdown
# {{GAME}}: {{TARGET}}

This folder is a native port of {{GAME}} made with PS2Recomp. It contains the port's program and
nothing from the game: no disc, no game files. You supply the game from your own disc.

## 1. Dump your own disc
Use the disc you own ({{SERIAL}}).
- Windows: ImgBurn, "Create image file from disc", saves an .iso.
- macOS/Linux: `dd if=/dev/<your drive> of=mygame.iso bs=2048`

## 2. Extract it into game/
Copy EVERYTHING from the extracted .iso into the `game/` folder, keeping its directory structure (e.g., `game/SYSTEM.CNF`, `{{ELF_SHOWN}}`).

## 3. Play
{{HOW_TO_RUN}}
Needs: {{NEEDS}}
Saves go to {{SAVES}} (a folder memory card next to the game's main program).
```
*Source: `console-anywhere/templates/PLAYERS.md:1-34*

Sources: `console-anywhere/templates/PLAYERS.md:1-42`

---

## 4. Distribution Folder Layout and Staging Workflow

The packaging command `targets.py package` coordinates staging, validation, and metadata generation [console-anywhere/reference/guard.md:3-4].

```mermaid
graph TD
    CLI["targetsPyCliPackage"] --> Staging["BuildStagingDirectory"]
    Staging --> Guard["targetsPyGuardRun"]
    Guard -->|Fail| Err["TerminateAndReportViolations"]
    Guard -->|Pass| Meta["GenerateConsoleDistJson"]
    Meta --> Render["PopulatePlayersMdTemplate"]
    Render --> Final["FinalizeReleaseZip"]
```
*Figure 5.3.2: Staging and packaging workflow executed by `targets.py`.*

### Final Distribution Layout
```
dist/
├── game/
│   └── PUT-YOUR-GAME-HERE.txt    # Empty placeholder for user-supplied disc contents
├── runner                        # Host execution binary (Windows PE, ELF, or Mach-O)
├── PLAYERS.md                    # Generated player instructions from template
└── .console-dist.json            # Audit manifest of allowed custom assets
```

Sources: `console-anywhere/reference/guard.md:3-5`, `console-anywhere/reference/guard.md:15`, `console-anywhere/templates/PLAYERS.md:35-38`

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/_load.py](tests/_load.py)
- [tests/test_repo.py](tests/test_repo.py)

</details>



The testing infrastructure (`tests/`) provides automated validation for all eleven skill folders in the `console-skill` repository. It guarantees that every Python tool executes correctly, implements strict isolation boundaries, maintains required documentation structures (`SKILL.md`), and complies with no-copyrighted-data repository policies [tests/test_repo.py:17-20]().

## Test Harness and Repo Invariants

The test harness manages dynamic code loading across hyphenated skill directories [tests/_load.py:1-16] and runs static and dynamic invariants across the repository [tests/test_repo.py:49-150](). It verifies that all eleven skill directories exist at the root level [tests/test_repo.py:50-54](), confirms frontmatter compliance in `SKILL.md` files [tests/test_repo.py:59-67](), and executes every python tool with `--help` to confirm valid CLI argument parsers [tests/test_repo.py:98-105]().

For details, see [Test Harness and Repo Invariants](#6.1).

```mermaid
graph TD
    Root[".git / Root Directory"] --> Load["tests/_load.py"]
    Root --> RepoTest["tests/test_repo.py"]
    Load --> DynamicLoad["load(folder, name)"]
    RepoTest --> SkillCheck["Repo.test_eleven_skill_folders_at_the_root"]
    RepoTest --> CLIValidate["Repo.test_every_tool_prints_help"]
    RepoTest --> Isolation["Repo.test_no_tool_reaches_into_another_skill"]

    subCodeSpace["Code Entity Space"]
    DynamicLoad --> subCodeSpace
    CLIValidate --> subCodeSpace
    Isolation --> subCodeSpace
```

Sources: `tests/_load.py:1-16`, `tests/test_repo.py:49-117`

---

## Per-Skill Test Suites

Individual skill test suites validate the domain-specific Python tools residing in each skill directory (such as `console-reverse`, `console-graphics`, `console-backend`, and others). These tests execute domain logic against synthetic fixtures or validate parsing routines for PS2 ELFs, VAG audio headers, TIM2 textures, and configuration schemas without requiring actual copyrighted game assets [tests/test_repo.py:131-140]().

For details, see [Per-Skill Test Suites](#6.2).

```mermaid
graph TD
    TestRunner["unittest Suite"] --> SkillTests["test_*.py Modules"]
    SkillTests --> ReverseTest["console-reverse tools"]
    SkillTests --> GraphicsTest["console-graphics tools"]
    SkillTests --> BackendTest["console-backend tools"]
    SkillTests --> AnywhereTest["console-anywhere targets.py"]

    subEntitySpace["Code Entity Space"]
    ReverseTest --> subEntitySpace
    GraphicsTest --> subEntitySpace
    BackendTest --> subEntitySpace
    AnywhereTest --> subEntitySpace
```

Sources: `tests/test_repo.py:10-48`, `tests/test_repo.py:90-117`

---

# Page: Test Harness and Repo Invariants

# Test Harness and Repo Invariants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/_load.py](tests/_load.py)
- [tests/test_repo.py](tests/test_repo.py)

</details>



## Purpose and Scope
This section documents the testing infrastructure underpinning the `console-skill` codebase, specifically focusing on dynamic module loading of hyphenated skill directories via `tests/_load.py` [tests/_load.py:1-15]() and the structural/invariant verification suite enforced by `tests/test_repo.py` [tests/test_repo.py:1-150](). These utilities ensure that all eleven skill modules maintain architectural isolation, contain valid frontmatter and tool scripts, correctly bind documentation links, and strictly adhere to repository legal guardrails (e.g., no copyrighted game binaries or manuals).

---

## Dynamic Module Loading (`tests/_load.py`)

Because the skill directories in the repository use hyphens (such as `console-reverse`, `console-graphics`, and `console-backend`), they cannot be directly imported as standard Python package identifiers. Python identifiers do not permit hyphen characters. To resolve this, `tests/_load.py` provides a custom loader utility [tests/_load.py:1-15]().

### Implementation and Data Flow
The module computes the repository root directory `ROOT` by climbing two levels up from the location of `_load.py` [tests/_load.py:6](). It exposes a single function, `load(folder, name)` [tests/_load.py:9](), which performs the following sequence:
1. Constructs the file path to the target Python script inside the given skill folder [tests/_load.py:10]().
2. Derives a legal Python module name by replacing hyphens with underscores: `"console_" + folder.replace("-", "_") + "_" + name` [tests/_load.py:11-12]().
3. Creates a module specification via `importlib.util.spec_from_file_location` [tests/_load.py:11-12]().
4. Instantiates and executes the module using `importlib.util.module_from_spec` and `spec.loader.exec_module` [tests/_load.py:13-14]().

```mermaid
graph TD
    A["tests/_load.py:load(folder, name)"] --> B["Compute ROOT path os.path.dirname(os.path.dirname(__file__))"]
    B --> C["Construct script path ROOT/folder/name.py"]
    C --> D["Generate module spec importlib.util.spec_from_file_location"]
    D --> E["Transform hyphens console_folder_name"]
    E --> F["Execute module exec_module(mod)"]
    F --> G["Return loaded Python module object"]

    sub5["Sources: tests/_load.py:1-16"]
    style A fill:none,stroke:#000,stroke-width:1px
```
*Diagram 1: Dynamic Loading Pipeline for Hyphenated Directories.*

Sources: `tests/_load.py:1-16`()

---

## Repository Structural Checks (`tests/test_repo.py`)

The `tests/test_repo.py` script implements a comprehensive `unittest.TestCase` suite named `Repo` [tests/test_repo.py:49-150]() that validates repository hygiene, skill metadata format, tool executability, and security guardrails.

### Helper Functions and Fixtures
- `frontmatter(path)`: Parses YAML frontmatter bounded by `---` delimiters in Markdown files [tests/_load.py:15]().
- `every_file()`: Recursively walks the repository tree while ignoring `.git` and `__pycache__` directories [tests/_load.py:15]().
- `every_text_file()`: Filters `every_file()` to yield source files (`.md`, `.py`, `.json`, `.txt`, `.toml`, `.cpp`, `.h`, `.sh`, `.csv`, `.pnach.example`) and the `LICENSE` file [tests/_load.py:15]().
- `tools(skill)`: Enumerates executable Python scripts within a specific skill directory, excluding private scripts prefixed with `_` [tests/_load.py:15]().

### Key Invariant Assertions
The `Repo` test suite enforces several core architectural guarantees:
1. **Directory Layout**: Verifies that exactly the 11 expected skill folders exist at the root, and that the root directory contents match the published plugin specification [tests/_load.py:15]().
2. **Frontmatter Integrity**: Ensures each skill's `SKILL.md` contains a valid `name`, `description`, `argument-hint`, and sufficient textual substance (`> 300` characters) [tests/_load.py:15]().
3. **Link and Resource Validity**:
   - `test_every_path_a_skill_names_exists`: Checks that paths referenced via `${CLAUDE_SKILL_DIR}` or relative `reference/`/`templates/` links actually exist on disk [tests/_load.py:15]().
   - `test_every_reference_file_is_linked`: Ensures no orphaned files reside in `reference/` or `templates/` without being referenced in `SKILL.md` [tests/_load.py:15]().
4. **Tool Execution and Isolation**:
   - `test_every_skill_has_a_tool_and_the_skill_names_it`: Confirms every skill contains at least one tool script and mentions it in documentation [tests/_load.py:15]().
   - `test_every_tool_prints_help`: Spawns a subprocess running `sys.executable script.py --help` with a 30-second timeout, asserting zero exit codes and `usage` output [tests/_load.py:15]().
   - `test_no_tool_reaches_into_another_skill`: Scans tool source code to ensure no skill imports from or references another skill directory, and restricts tools to standard library modules (forbidding third-party packages like `numpy`, `PIL`, `requests`, `yaml`, or `toml`) [tests/_load.py:15]().
5. **Guardrails and Code Quality**:
   - `test_every_skill_carries_the_guard_rails`: Asserts that `SKILL.md` files contain explicit mentions of guard rails, bringing your own game data, and publishing restrictions [tests/_load.py:15]().
   - `test_no_em_dashes_anywhere`: Scans text files for unicode em dashes (`0x2014`) [tests/_load.py:15]().
   - `test_no_game_data_or_manuals_in_the_repo`: Rejects any file matching prohibited game/binary extensions (`.iso`, `.bin`, `.elf`, `.irx`, `.pdf`, etc.), enforces file size limits (`MAX_FILE = 512 * 1024`), and inspects file headers for ELF magic bytes (`\x7fELF`) [tests/_load.py:15]().
   - `test_plugin_manifests`: Validates `.claude-plugin/plugin.json` schema properties [tests/_load.py:15]().

```mermaid
graph TD
    A["tests/test_repo.py:Repo"] --> B["test_eleven_skill_folders_at_the_root"]
    A --> C["test_frontmatter_name_description_hint"]
    A --> D["test_every_path_a_skill_names_exists"]
    A --> E["test_every_tool_prints_help"]
    A --> F["test_no_tool_reaches_into_another_skill"]
    A --> G["test_no_game_data_or_manuals_in_the_repo"]

    B --> H["Verify SKILLS list vs disk directories"]
    C --> I["Validate YAML frontmatter & lengths"]
    D --> J["Check CLAUDE_SKILL_DIR and reference/ template paths"]
    E --> K["Subprocess execution of python script --help"]
    F --> L["AST/Source scan for cross-skill imports & 3rd party libs"]
    G --> M["Check file extensions GAME_EXT, MAX_FILE, ELF magic bytes"]

    sub6["Sources: tests/test_repo.py:49-150"]
    style A fill:none,stroke:#000,stroke-width:1px
```
*Diagram 2: Structural Validation Workflow in `test_repo.py`.*

Sources: `tests/test_repo.py:1-150`()

---

# Page: Per-Skill Test Suites

# Per-Skill Test Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_anywhere.py](tests/test_anywhere.py)
- [tests/test_backend.py](tests/test_backend.py)
- [tests/test_controller.py](tests/test_controller.py)
- [tests/test_graphics.py](tests/test_graphics.py)
- [tests/test_gspacket.py](tests/test_gspacket.py)
- [tests/test_levels.py](tests/test_levels.py)
- [tests/test_mod.py](tests/test_mod.py)
- [tests/test_physics.py](tests/test_physics.py)
- [tests/test_reverse.py](tests/test_reverse.py)
- [tests/test_saves.py](tests/test_saves.py)
- [tests/test_sound.py](tests/test_sound.py)
- [tests/test_tester.py](tests/test_tester.py)

</details>



## Purpose and Scope
This page details the implementation and validation scope of individual per-skill test suites located in the `tests/` directory [tests/test_reverse.py:1-26](). Each `test_*.py` module operates entirely offline, utilizing synthesized fixtures (such as mock ISO 9660 images, hand-assembled MIPS ELF files, structured log streams, VAG audio chunks, and virtual memory card FAT images) to exercise python tools without requiring copyrighted commercial game data [tests/test_backend.py:1-5]().

Sources: `tests/test_reverse.py:1-26()`, `tests/test_backend.py:1-5()`

---

## 1. Analysis Skill Test Suites

The analysis test suites validate reverse engineering utilities, log triage parsers, and runtime backend stub scanners.

### Reverse Engineering (`test_reverse.py`)
`tests/test_reverse.py` validates `console-reverse` tools (`iso.py`, `elf.py`, and `state.py`) [tests/test_reverse.py:1-26](). 
* **`iso.py`**: Validates sector parsing, Volume Descriptors, path table extraction, and directory record traversals using synthetic disk images generated via `make_iso()` [tests/test_reverse.py:74-165]().
* **`elf.py`**: Verifies MIPS ELF section headers, segment flags, symbol tables, and endianness handling.
* **`state.py`**: Tests bootstrap initialization, memory map parsing, and Ghidra/PCSX2 reference layout generators.

Sources: `tests/test_reverse.py:1-26()`, `tests/test_reverse.py:74-165()`

### Run, Triage, and A/B Diff (`test_tester.py`)
`tests/test_tester.py` exercises `console-tester` modules (`triage.py`, `run.py`, and `abdiff.py`) [tests/test_tester.py:1-20]().
* **`triage.py`**: Tests log scanner ranking mechanisms, error/warning grouping, and caller resolution against a loaded `FunctionMap` CSV [tests/test_tester.py:82-148](). It verifies fatal abort classifications (e.g., `stub:sceMcInit`) [tests/test_tester.py:88-94]() and missing function jumps [tests/test_tester.py:95-99]().
* **`run.py` & `abdiff.py`**: Validate timed execution wrappers and state difference reporting.

Sources: `tests/test_tester.py:1-20()`, `tests/test_tester.py:82-148()`

### Stubs, Syscalls, and Runtime Layers (`test_backend.py`)
`tests/test_backend.py` targets `console-backend/stubs.py` [tests/test_backend.py:1-23](). It evaluates dispatcher code generation, syscall scanning regexes, stub identification from argument registers, and TODO tracker outputs against synthesized warning logs [tests/test_backend.py:32-68]().

Sources: `tests/test_backend.py:1-23()`, `tests/test_backend.py:32-68()`

---

## 2. Asset and Content Skill Test Suites

Asset suites check format conversion precision for textures, audio, packets, and archives.

### Graphics and TIM2 Conversion (`test_graphics.py` & `test_gspacket.py`)
* **`test_graphics.py`**: Validates `console-graphics/tim2.py` and `widescreen.py` using synthetic TIM2 files across various pixel storage formats (PSMCT32, PSMCT24, PSMCT16, PSMT8, PSMT4) [tests/test_graphics.py:1-56](). It tests swizzling involutions, median cut quantization, and alpha bit conversions [tests/test_graphics.py:148-183]().
* **`test_gspacket.py`**: Validates `console-graphics/gspacket.py` VIF and GIF packet decoding rules, physical address translations, unpack byte sizing, and unhandled opcode/register warning flags [tests/test_gspacket.py:1-113]().

Sources: `tests/test_graphics.py:1-56()`, `tests/test_graphics.py:148-183()`, `tests/test_gspacket.py:1-113()`

### Sound and VAG Processing (`test_sound.py`)
`tests/test_sound.py` exercises `console-sound/vag.py` [tests/test_sound.py:1-22](). It uses synthesized sine waves and chords to verify ADPCM round-trip Signal-to-Noise Ratio (SNR) thresholds ($\ge 25\text{ dB}$), block encoding compliance, C-style integer division behaviors, and clamping logic [tests/test_sound.py:34-165]().

Sources: `tests/test_sound.py:1-22()`, `tests/test_sound.py:34-165()`

### Level Archives (`test_levels.py`)
`tests/test_levels.py` validates `console-levels/datascan.py` [tests/test_levels.py:1-25](). It unpacks and repacks synthetic AFS archives and TOC containers, checking byte-identical reconstruction and automatic offset relocation upon file size expansions [tests/test_levels.py:151-186]().

Sources: `tests/test_levels.py:1-25()`, `tests/test_levels.py:151-186()`

---

## 3. Gameplay Modification Skill Test Suites

Gameplay modification tests ensure patch generation, constant tuning, control mapping, and memory card exports function without regressions.

### Pnach and Overrides (`test_mod.py`)
`tests/test_mod.py` targets `console-mod/pnach.py` and `override.py` [tests/test_mod.py:1-22](). It parses multi-type patch files (`word`, `byte`, `short`, `beword`, `double`, `bytes`), verifies unportable address filters, and tests generated C++ game overrides against mock PS2Recomp header definitions [tests/test_mod.py:113-189]().

Sources: `tests/test_mod.py:1-22()`, `tests/test_mod.py:113-189()`

### Physics Constant Tuning (`test_physics.py`)
`tests/test_physics.py` validates `console-physics/tune.py` [tests/test_physics.py:1-18](). It tests IEEE 754 floating-point pattern range tightness (`pattern_ranges()`), split-immediate generation (`split_hi_lo()`), and global pointer constant scanning across synthetic ELF segments [tests/test_physics.py:127-170]().

Sources: `tests/test_physics.py:1-18()`, `tests/test_physics.py:127-170()`

### Controller Mapping (`test_controller.py`)
`tests/test_controller.py` tests `console-controller/padmap.py` [tests/test_controller.py:1-15](). It confirms active-low DS2 bitmask consistency, checks JSON preset outputs for layouts like `playstation`, `xbox`, `switch`, and `keyboard`, and compiles a compiled C++ harness to verify backend raylib state translation [tests/test_controller.py:147-181]().

Sources: `tests/test_controller.py:1-15()`, `tests/test_controller.py:147-181()`

### Memory Cards (`test_saves.py`)
`tests/test_saves.py` exercises `console-saves/memcard.py` [tests/test_saves.py:1-21](). It formats 8MB virtual memory card images with scattered FAT cluster chains (both plain and ECC-interleaved) and tests file export, backup, integrity checking, and folder-card synchronization [tests/test_saves.py:72-198]().

Sources: `tests/test_saves.py:1-21()`, `tests/test_saves.py:72-198()`

---

## 4. Build and Distribution Test Suites

### Targets and Toolchains (`test_anywhere.py`)
`tests/test_anywhere.py` validates `console-anywhere/targets.py` [tests/test_anywhere.py:1-20](). It utilizes a mock probe class (`FakeProbe`) to simulate toolchain presence, platform environments (`macos`, `linux`, `windows`, `android`, `vita`, `steamdeck`), and version checks without invoking actual host binaries [tests/test_anywhere.py:31-153]().

Sources: `tests/test_anywhere.py:1-20()`, `tests/test_anywhere.py:31-153()`

---

## 5. Architecture Bridges: Natural Language Space to Code Entity Space

The following diagrams bridge high-level functional concepts to their respective test suite implementations and code symbols.

Diagram: Test Suite Component Mapping to Python Modules
```mermaid
graph TD
    sub5[""NaturalLanguageSpace'']
    sub6[""CodeEntitySpace'']
    
    sub5 -->|"ISO/ELF/State Analysis"| sub6
    sub5 -->|"Log Triage & AbDiff"| sub6
    sub5 -->|"Audio & TIM2 Codecs"| sub6
    sub5 -->|"Memory Card Formatting"| sub6

    sub6 -->|"tests/test_reverse.py"| E1["iso.py, elf.py, state.py"]
    sub6 -->|"tests/test_tester.py"| E2["triage.py, run.py, abdiff.py"]
    sub6 -->|"tests/test_sound.py"| E3["vag.py"]
    sub6 -->|"tests/test_saves.py"| E4["memcard.py"]
```
Sources: `tests/test_reverse.py:1-26()`, `tests/test_tester.py:1-20()`, `tests/test_sound.py:1-22()`, `tests/test_saves.py:1-21()`

Diagram: Validation Pipeline Bridge
```mermaid
graph TD
    sub7[""VerificationTarget'']
    sub8[""TestClassesAndFunctions'']

    sub7 -->|"Toolchain Diagnostics"| sub8
    sub7 -->|"Float Tuning Ranges"| sub8
    sub7 -->|"Pad Mapping Presets"| sub8
    sub7 -->|"Pnach Patch Parsing"| sub8

    sub8 -->|"tests/test_anywhere.py"| F1["TestDoctor, FakeProbe"]
    sub8 -->|"tests/test_physics.py"| F2["TestFloatRanges, TestAnalysis"]
    sub8 -->|"tests/test_controller.py"| F3["TestTablesAndPresets"]
    sub8 -->|"tests/test_mod.py"| F4["pnach.py, override.py"]
```
Sources: `tests/test_anywhere.py:1-153()`, `tests/test_physics.py:1-170()`, `tests/test_controller.py:147-181()`, `tests/test_mod.py:1-140()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [console-anywhere/reference/guard.md](console-anywhere/reference/guard.md)
- [console-anywhere/reference/targets.md](console-anywhere/reference/targets.md)
- [console-backend/SKILL.md](console-backend/SKILL.md)

</details>



## Purpose and Scope

This page provides technical definitions for PlayStation 2 (PS2) architectural terms, static recompilation concepts, and codebase-specific jargon used throughout the `console-skill` plugin suite. Each entry connects the high-level concept to its concrete representation in the codebase, runtime, or build pipeline.

Sources: `README.md:1-123` [], `console-anywhere/reference/targets.md:1-112` []

---

## Core Architecture and Recompilation Terms

### PS2Recomp
The open-source static recompiler (`ran-j/PS2Recomp`) that translates MIPS R5900 machine code from a PS2 ELF binary into equivalent C++ source files (`register_functions.cpp`, `ps2_recompiled_functions.h`).
- **Code pointers:** `README.md:6-14` []

### ps2EntryRunner
The primary host executable target built by CMake from `ps2xRuntime/src/main.cpp` and recompiled game sources. It initializes the runtime, loads the recompiled function tables, mounts the virtual file system, and executes the game loop.
- **Code pointers:** `console-anywhere/reference/targets.md:10-16` []

### ELF (Executable and Linkable Format)
The binary container format used for PS2 executable programs, including the game's primary boot ELF (located via `SYSTEM.CNF`) and overlay modules.
- **Code pointers:** `README.md:98-100` [], `console-anywhere/reference/guard.md:12-12` []

### IRX (IOP Relocatable Executable)
I/O Processor modules loaded at runtime by the game (e.g., `LIBSD.IRX`, `SDRDRV.IRX`) to handle subsystems like sound, USB, and pad input via RPC communication.
- **Code pointers:** `console-backend/SKILL.md:89-89` []

### EE (Emotion Engine) & IOP (I/O Processor)
The dual-processor architecture of the PS2. The **EE** is the primary 128-bit MIPS R5900 CPU executing game logic (translated to C++ by PS2Recomp). The **IOP** is the secondary 3051 sub-CPU managing legacy I/O and sound (emulated or bridged via `ps2xIOP`).
- **Code pointers:** `README.md:73-73` [], `console-backend/SKILL.md:60-60` []

---

## Runtime, Stubs, and Debugging Jargon

### Syscall Stub & `[Syscall TODO]`
A MIPS kernel system call wrapper. When the recompiled game invokes a syscall number not yet mapped in the runtime dispatcher (`Kernel/Syscalls/Dispatcher.cpp`), the runtime logs `[Syscall TODO]`, returns `0`, and continues execution.
- **Code pointers:** `console-backend/SKILL.md:63-66` [], `console-backend/SKILL.md:86-86` []

### `TODO_NAMED`
A placeholder marker used inside `ps2xRuntime` implementation files (`Kernel/Stubs/*.cpp`) indicating that a named SDK library stub function is declared in `ps2_call_list.h` but lacks a complete functional body.
- **Code pointers:** `console-backend/SKILL.md:47-48` [], `console-backend/SKILL.md:83-83` []

### `codeRegion`
A configuration property in the PS2Recomp TOML configuration that specifies whether a given memory range contains valid executable MIPS instructions (`codeRegion=yes`) or data tables, guiding the recompiler's code discovery phase.
- **Code pointers:** `console-backend/SKILL.md:87-87` []

### `ret0@` (and Triage Stubs)
A temporary override directive used during backend debugging to force an unhandled or crashing function to immediately return `0` (`ret0@`), `1` (`ret1@`), or pass-through arguments (`reta0@`), verifying whether bypassing the function unblocks execution.
- **Code pointers:** `console-backend/SKILL.md:94-97` []

---

## File System, Configuration, and Storage

### `cdRoot`
The directory path containing the extracted contents of the game ISO (e.g., `console/disc`), serving as the virtual `cdrom0:` file system root for file access functions like `sceCdSearchFile`.
- **Code pointers:** `README.md:122-122` [], `console-anywhere/reference/targets.md:14-16` []

### `mc0`
The virtual directory mapped by the runtime to emulate the first PS2 memory card slot (`mc0/`), storing game saves on the host filesystem beside the runner.
- **Code pointers:** `console-anywhere/reference/targets.md:14-16` []

### `SYSTEM.CNF`
The plain-text boot configuration file located at the root of a PS2 disc, parsed by `iso.py` to identify the game's primary boot ELF path and title serial.
- **Code pointers:** `README.md:98-99` []

### `STATE.md`
The persistent port memory file located at `console/STATE.md`, initialized by `/console-reverse` and updated by every skill across sessions to record phase transitions, stub fix lists, and crash history.
- **Code pointers:** `README.md:86-89` []

### Folder Memory Card
An on-disk directory layout emulating a PS2 memory card structure, managed by `memcard.py` to enable save exporting, backups, and cloud synchronization across devices.
- **Code pointers:** `README.md:80-80` []

---

## Assets and Modification Formats

### `pnach`
The PCSX2 patch file format (`.pnach`) containing address/value pairs or assembly hook patches. Used by `/console-mod` to inject cheats, bug fixes, or widescreen enhancements into recompiled builds.
- **Code pointers:** `README.md:110-111` [], `console-anywhere/reference/guard.md:18-18` []

### `TIM2`
Sony's standard texture container file format (.tm2) used across many PS2 titles, parsed and converted by `/console-graphics` texture utility tools.
- **Code pointers:** `README.md:74-74` []

### `VAG`
Sony's compressed ADPCM audio file format used for sound effects and voice clips, decoded and encoded via `vag.py` in `/console-sound`.
- **Code pointers:** `README.md:78-78` []

---

## Distribution, Build, and Safety Jargon

### Guard (`guard`)
The safety validation engine in `targets.py` that inspects staging folders to prevent copyrighted game assets (ISOs, raw ELFs, IRX modules, or `SYSTEM.CNF`) from leaking into packaged distributions.
- **Code pointers:** `console-anywhere/reference/guard.md:3-6` []

### `dist-allow.txt`
A local allow-list file (`console/dist-allow.txt`) containing user-defined exceptions and shell glob patterns to exempt specific non-game assets (such as custom settings `.bin` files or large video intros) from guard rejection.
- **Code pointers:** `console-anywhere/reference/guard.md:30-38` []

### `sse2neon`
A header-only library (`sse2neon.h`) automatically fetched on ARM host architectures (Apple Silicon, ARM Linux, Android, PS Vita) to translate x86 SSE intrinsics into ARM NEON vector instructions at compile time.
- **Code pointers:** `console-anywhere/reference/targets.md:20-21` []

### `doctor` / `plan` / `package`
The primary subcommands of `targets.py` in the `/console-anywhere` skill:
- `doctor`: Diagnoses toolchain prerequisites, SDK versions, and compiler dependencies.
- `plan`: Generates the build strategy and target configuration profile.
- `package`: Stages binaries, runs the data guard, and bundles the player distribution.
- **Code pointers:** `README.md:81-81` []

---

## System Architecture Mapping Diagrams

### Diagram: PS2 Architecture to Code Entity Mapping
```mermaid
graph TD
    PS2ISO["PS2 Disc ISO"] -->|iso.py extract| CD["cdRoot (console/disc)"]
    BootELF["Boot ELF"] -->|PS2Recomp| Recompiled["Recompiled C++ Code"]
    Recompiled --> Runner["ps2EntryRunner"]
    IRXModules["IRX Modules"] -->|ps2xIOP| IOPRuntime["IOP Emulation Layer"]
    Syscalls["EE Syscalls"] -->|Dispatcher.cpp| RuntimeStubs["Kernel Stubs & Handlers"]
    Saves["Game Saves"] -->|mc0/| HostFS["Host File System"]

    subgraph NaturalLanguageSpace
        PS2ISO
        BootELF
        IRXModules
        Syscalls
        Saves
    end

    subgraph CodeEntitySpace
        CD
        Runner
        IOPRuntime
        RuntimeStubs
        HostFS
    end
```
Sources: `README.md:98-122` [], `console-anywhere/reference/targets.md:10-16` [], `console-backend/SKILL.md:46-67` []

### Diagram: Build and Packaging Safety Pipeline
```mermaid
graph TD
    Staging["Staging Build Output"] -->|targets.py package| GuardCheck["guard Validation Engine"]
    GuardCheck -->|Inspects Files| Refusal["Refuse ISO, ELFs, SYSTEM.CNF, game/"]
    GuardCheck -->|Checks Allowlist| AllowList["console/dist-allow.txt"]
    AllowList -->|Exempts User Files| PlayerPkg["Player Package Zip"]

    subgraph NaturalLanguageSpace
        Staging
        PlayerPkg
    end

    subgraph CodeEntitySpace
        GuardCheck
        Refusal
        AllowList
    end
```
Sources: `console-anywhere/reference/guard.md:3-38` [], `README.md:81-81` []
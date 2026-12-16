<!-- source: DeepWiki mcp.deepwiki.com · repo rehan-remade/universal-modder · page 8 Glossary · fetched 2026-11-16 -->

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
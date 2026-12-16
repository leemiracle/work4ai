<!-- source: DeepWiki mcp.deepwiki.com · repo rehan-remade/universal-modder · page 3 Agent Skills Library · fetched 2026-11-16 -->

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


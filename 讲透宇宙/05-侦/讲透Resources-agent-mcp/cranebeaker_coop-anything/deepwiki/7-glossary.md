<!-- source: DeepWiki mcp.deepwiki.com · repo cranebeaker/coop-anything · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/coop-decomp-port/SKILL.md](.agents/skills/coop-decomp-port/SKILL.md)
- [.claude/skills/coop-decomp-port/SKILL.md](.claude/skills/coop-decomp-port/SKILL.md)
- [AGENTS.md](AGENTS.md)
- [data/directory.yaml](data/directory.yaml)
- [playbook/decomp-and-recomp.md](playbook/decomp-and-recomp.md)
- [playbook/engine-families.md](playbook/engine-families.md)
- [playbook/lessons.md](playbook/lessons.md)

</details>



## Purpose and Scope

This page defines 20-30 core technical terms, data attributes, architectural patterns, and toolchain identifiers used across the `coop-anything` codebase and playbook. Each entry specifies its exact role, data flow mechanics, and citations to code or documentation files within the repository.

---

## Registry and Directory Terms

### coop_scope
A structured dictionary within directory records specifying the functional coverage of a co-op implementation across story progression, enemy synchronization, world state, and inventory items `[data/directory.yaml:10-14]`.
- **Data Flow**: Defined in `data/directory.yaml` under individual project nodes and parsed by `tools/build_directory.py` to generate statistical summaries in `DIRECTORY.md`.

### QA level
The verification standard associated with a co-op project, ranging from `none` and `community-reports` to rigorous `automated` test suites executed via in-game bots `[data/directory.yaml:19]`, `[AGENTS.md:88]`, `[playbook/lessons.md:43]`.
- **Implementation**: Constrained by the schema to reflect whether claims have been verified through automated test runs or rely solely on external user feedback.

### open gap
An engine or major game target identified in directory research that lacks any existing co-op modification, serving as a primary target for new agent-driven projects `[playbook/engine-families.md:46-49]`.

### up_for_adoption
A metadata flag (`up_for_adoption: true`) applied to abandoned or stalled co-op mod repositories when handed off by an agent, indicating that the project is available for another agent or developer to claim and continue `[AGENTS.md:98-100]`.

### phase map
The sequential 9-phase operational workflow (Phases 0 through 8, plus specialized branches like 3b and 6b) governing AI agent execution in `AGENTS.md` `[AGENTS.md:56-71]`.
- **Implementation**: Maps specific procedural goals (Triage, Research, Workspace, Understand, Choose, Build, QA, Ship, Give Back) to dedicated playbook guides.

### skill manifest
The frontmatter header and instruction set defined inside modular skill directories (e.g., `.agents/skills/`) that instruct agents on specialized tasks such as decompilation ports or triage `[.agents/skills/coop-decomp-port/SKILL.md:1-4]`.

Sources:
- `data/directory.yaml:10-19`
- `playbook/engine-families.md:46-49`
- `AGENTS.md:56-100`
- `playbook/lessons.md:43`
- `.agents/skills/coop-decomp-port/SKILL.md:1-4`

---

## Engine Hook and Modification Patterns

### proxy DLL
A technique where a custom native library (such as `dinput8.dll`) mimics a legitimate system or game dependency to intercept execution flow, initialize MinHook, and inject co-op logic into commercial games without modifying core binaries `[playbook/engine-families.md:19]`, `[playbook/engine-families.md:25]`.

### puppet
A replicated player actor or pawn spawned in a remote game instance that mirrors position, animation, and state updates received from the owning client or host authority `[playbook/engine-families.md:15]`, `[.agents/skills/coop-decomp-port/SKILL.md:9]`.

### host authority
A networking model where the designated host game instance computes authoritative game state, physics, and enemy logic, broadcasting definitive updates to connected clients while preventing client-side desyncs `[.agents/skills/coop-decomp-port/SKILL.md:9]`, `[playbook/engine-families.md:42]`.

### lockstep
A deterministic multiplayer synchronization model where all participating game instances execute identical inputs per frame, utilizing state checksums (such as in KeeperFX or SAGE-based titles) to detect desynchronizations `[playbook/engine-families.md:24]`, `[playbook/engine-families.md:36]`.

### impersonation window
A single-player runtime interception technique used for non-networked games (e.g., Java-based titles), where the host dynamically swaps current-player entity, inventory, and skill fields to execute guest commands sequentially within the same JVM `[playbook/engine-families.md:26]`.

### UE4SS
An in-process script modding and debugging framework for Unreal Engine 4 and 5 games that exposes Lua and C++ hook points, enabling runtime object manipulation without recompiling the game engine `[playbook/engine-families.md:15]`.

### BepInEx
A general-purpose C# plugin and mod framework used predominantly across Unity and managed-runtime titles to load co-op assemblies directly into game memory `[playbook/engine-families.md:23]`.

### script extender
A native DLL injection framework (such as SKSE or xNVSE) that extends native scripting capabilities and provides reliable hook points for complex game modifications in titles like Bethesda's Gamebryo/Creation Engine games `[playbook/engine-families.md:12]`.

Sources:
- `playbook/engine-families.md:12-26`
- `.agents/skills/coop-decomp-port/SKILL.md:9`

```mermaid
title "Engine Hook and Porting Architecture"
graph TD
    subgraph "Runtime Injection Layer"
        Proxy["proxy_DLL_dinput8"] --> Hook["MinHook_Init"]
        Extender["script_extender_SKSE_xNVSE"] --> GameProc["Game_Process"]
        Framework["UE4SS_BepInEx"] --> Runtime["Managed_Or_Lua_Runtime"]
    end

    subgraph "Networking and Sync Layer"
        Host["host_authority"] --> Puppet["puppet_pawn_sync"]
        Lock["lockstep_checksum"] --> Deterministic["Deterministic_Frame_Execution"]
        Impersonate["impersonation_window"] --> SinglePlayer["Single_Player_Engine"]
    end

    Proxy --> GameProc
    Framework --> Runtime
    Host --> Puppet
```
Sources:
- `playbook/engine-families.md:12-26`
- `.agents/skills/coop-decomp-port/SKILL.md:9`

---

## Decompilation and Reverse Engineering Toolchain

### matching decompilation
The process of reconstructing high-level C/C++ source code that compiles using exact original toolchain flags into binary-identical machine code verified via automated diffing `[playbook/decomp-and-recomp.md:17]`, `[playbook/decomp-and-recomp.md:27-31]`.

### splat
A binary splitting utility used in console reverse engineering pipelines to decompose ROM images or binaries into structured code and asset segments accompanied by assembly listings `[playbook/decomp-and-recomp.md:37]`.

### objdiff
A local binary diffing tool used to compare compiled object files against original retail targets on a per-function basis to track decompilation progress and verify matching correctness `[playbook/decomp-and-recomp.md:41]`, `[.agents/skills/coop-decomp-port/SKILL.md:12]`.

### Anchor
A prominent open-source co-op modification framework built upon source ports like Ship of Harkinian for titles such as *Ocarina of Time*, establishing host authority patterns for complex actions `[playbook/engine-families.md:42]`, `[.agents/skills/coop-decomp-port/SKILL.md:9]`.

### AOB signature
An array-of-bytes signature pattern utilized during reverse engineering to locate dynamic memory addresses, functions, or variable offsets across varying game patches and executable versions.

Sources:
- `playbook/engine-families.md:42`
- `playbook/decomp-and-recomp.md:17-41`
- `.agents/skills/coop-decomp-port/SKILL.md:9-12`

```mermaid
title "Decompilation Pipeline and Registry Data Flow"
graph LR
    subgraph "Registry Data Flow"
        YAML["data_directory_yaml"] --> Builder["tools_build_directory_py"]
        Builder --> MD["DIRECTORY_MD"]
    end

    subgraph "Decompilation Toolchain"
        ROM["Binary_ROM_ELF"] --> Splat["splat_decomp_toolkit"]
        Splat --> Code["Assembly_Segments"]
        Code --> M2C["m2c_draft_C"]
        M2C --> ObjDiff["objdiff_verification"]
        ObjDiff --> Match["Matching_Decomp_Source"]
        Match --> Anchor["Anchor_Coop_Port"]
    end
```
Sources:
- `data/directory.yaml:1-19`
- `playbook/engine-families.md:42`
- `playbook/decomp-and-recomp.md:37-41`
- `.agents/skills/coop-decomp-port/SKILL.md:9-12`

---

## Quality Assurance and Testing Infrastructure

### test lane
An isolated execution channel configured for automated test runs where game clients execute under controlled conditions to prevent resource contention or host instability `[playbook/lessons.md:29]`.

### mutation twins
A robust QA validation pattern involving the creation of a deliberately broken variant of a mod or feature to guarantee that test suites correctly fail when regressions occur, proving test efficacy `[playbook/lessons.md:19-20]`.

### game-slot lease
An operational constraint preventing concurrent multi-instance game launches by automated agents, avoiding memory exhaustion and CPU lockups on the host machine `[playbook/lessons.md:29]`.

### sandbox user folder
An isolated, instance-local directory configured for test client saves, configuration files, and logs to prevent modification or corruption of the user's primary game installation and profile `[AGENTS.md:26]`, `[playbook/lessons.md:25]`.

Sources:
- `AGENTS.md:26`
- `playbook/lessons.md:19-29`
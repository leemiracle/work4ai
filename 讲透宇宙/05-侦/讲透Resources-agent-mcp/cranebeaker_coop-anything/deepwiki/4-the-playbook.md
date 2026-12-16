<!-- source: DeepWiki mcp.deepwiki.com · repo cranebeaker/coop-anything · page 4 The Playbook · fetched 2026-11-16 -->

# The Playbook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [playbook/how-coop-mods-work.md](playbook/how-coop-mods-work.md)

</details>



## Purpose and Scope

The Playbook serves as the technical knowledge base for co-op engineering within the `coop-anything` ecosystem [README.md:17](). It provides standardized methodologies, architectural patterns, and practical guides for transforming single-player titles into multiplayer experiences. Agents and contributors use these documents to navigate engine families, structure reverse engineering efforts, implement netcode, execute automated quality assurance, and publish reproducible mods.

As a parent overview, this page summarizes the core technical domains. For comprehensive guidelines, exact code hooks, and step-by-step procedures, refer to the child sections linked below.

```mermaid
graph TD
    Playbook[""ThePlaybook_Root""] --> Triage[""4.1_Triage_and_Research""]
    Playbook --> Engines[""4.2_Engine_Families""]
    Playbook --> RE[""4.3_Reverse_Engineering""]
    Playbook --> Net[""4.4_Networking""]
    Playbook --> Decomp[""4.5_Decomp_Recomp""]
    Playbook --> Split[""4.6_Split_Screen""]
    Playbook --> QA[""4.7_Automated_QA""]
    
    Triage --> MCP1[""tools/mcp/coop_mcp.py""]
    Engines --> MCP2[""tools/mcp/coop_mcp.py""]
    RE --> MCP3[""tools/mcp/coop_mcp.py""]

    subgraph "Code Entity Mapping"
      MCP1
      MCP2
      MCP3
    end
```
*Diagram 1: Playbook Domain Taxonomy and MCP Integration.*
Sources: [README.md:40-65]()

---

## 4.1 Triage and Research

Triage and research form the initial reconnaissance phase of any co-op project. Agents must identify the game's exact engine version, distribution target (Steam, GOG, Epic), existing modding communities, prior art, and archived documentation from Discord exports or abandoned GitHub repositories. 

Proper triage prevents redundant engineering by discovering whether source ports, script extenders, or partial forks already exist. For complete procedures, see [Triage and Research](#4.1).

Sources: [README.md:20-24](), [README.md:70-76]()

---

## 4.2 Engine Families

Games share underlying engine architectures, allowing co-op paradigms to be reused across sibling titles. The playbook categorizes engines into distinct families: script-extender-driven titles (Bethesda's Gamebryo/Creation), mod-loader ecosystems (Unity via BepInEx), proxy-hook runtimes (Unreal Engine via UE4SS), source ports, and proprietary binaries.

Understanding engine families dictates whether an agent should write a C++ proxy DLL, hook managed runtimes with Harmony, or inject network sync logic into an open-source codebase. For detailed taxonomies and reuse strategies, see [Engine Families](#4.2).

Sources: [README.md:81-93]()

---

## 4.3 Reverse Engineering and Tooling

When source code is unavailable, agents rely on a structured reverse-engineering attack order: asset extraction, script dumping, function signature discovery via AOB (Array of Bytes) scanning, and runtime hooking using MinHook or proxy DLLs (`dinput8.dll`, `dxgi.dll`). 

Integration with Model Context Protocol (MCP) bridges—such as Ghidra, IDA Pro, or REA—enables agents to query binary structures directly from their workspace. For command-line patterns, memory tools, and multi-instance debugging rigs, see [Reverse Engineering and Tooling](#4.3).

Sources: [README.md:52-65](), [README.md:89-92]()

---

## 4.4 Networking

Co-op networking bridges isolated single-player states into a shared multiplayer session. Projects must choose between authority models (host-authority vs. client-side simulation), state merge rules, desync detection, and transport layers.

```mermaid
graph TD
    LocalInput[""LocalPlayerInput""] --> StateHandler[""coop_mcp.py:StateSync""]
    StateHandler --> NetTransport[""SteamSpacewarRelay_AppID480""]
    NetTransport --> RemotePuppet[""RemotePlayerPuppet_Entity""]
    RemotePuppet --> Interpolation[""Animation_Interpolation""]
    
    subgraph "Code Entity Space"
      StateHandler
      NetTransport
      RemotePuppet
    end
```
*Diagram 2: Network Transport and Puppet State Flow.*
Sources: [README.md:77-79](), [playbook/how-coop-mods-work.md:23-41]()

### 4.4.1 Steam Spacewar Relay (AppID 480)
Projects utilize Steam's built-in development AppID `480` (Spacewar) to establish peer-to-peer connections via `ISteamNetworkingMessages` without requiring custom master servers or port forwarding. This includes flat C API dynamic loading, manual dispatch loops, lobby matchmaking, chunked payload fragmentation, and local relay fallback patterns.

### 4.4.2 Sync Models and Puppets
Remote players are represented as local "puppets" driven by network packets rather than direct local input [playbook/how-coop-mods-work.md:26-40](). Agents must implement precise entity ownership rules, world/quest state replication flags, and save-game synchronization strategies to prevent desynchronization.

For in-depth protocol specs and transport code, see [Networking](#4.4).

Sources: [README.md:77-79](), [playbook/how-coop-mods-work.md:18-78]()

---

## 4.5 Decomp, Recomp and Console Targets

For legacy console titles (N64, PS1, PS2, GameCube), direct DLL injection is impossible. The playbook outlines pathways involving matching decompilations (such as Ship of Harkinian for *Zelda: Ocarina of Time*), static recompilation tools (`N64Recomp`, `XenonRecomp`), engine reimplementations, emulator netplay integration via PCSX2 PINE, and Switch-specific build targets.

For cross-compilation workflows and emulator synchronization techniques, see [Decomp, Recomp and Console Targets](#4.5).

Sources: [README.md:31-33](), [README.md:91-95]()

---

## 4.6 Split-Screen and Local Co-op

Not all co-op requires online networking. Couch co-op and same-PC multi-instance play utilize instance isolation tools like Nucleus Co-op (Windows) and PartyDeck (Linux/Steam Deck). Agents author custom handlers that manage symbolic links, window focus manipulation, input device remapping, and sandboxed user folders to run multiple game instances concurrently.

For handler authoring guides and multi-instance orchestration, see [Split-Screen and Local Co-op](#4.6).

Sources: [README.md:97-98]()

---

## 4.7 Automated QA and Lessons Learned

Building co-op mods requires rigorous testing under automated conditions. Agents deploy in-game bots, sandboxed user directories, and D3D frame capture loops within test lanes to validate netcode stability and prevent regressions.

The playbook concludes with compiled wisdom from past projects—the hard-won lessons addressing common failure modes such as deadlock states, packet storms, timing drift, and memory corruption. For test harness implementations and the complete list of design principles, see [Automated QA and Lessons Learned](#4.7).

Sources: [README.md:77-80]()

---


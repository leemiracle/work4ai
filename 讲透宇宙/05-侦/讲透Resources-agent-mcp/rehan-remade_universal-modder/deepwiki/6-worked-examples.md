<!-- source: DeepWiki mcp.deepwiki.com · repo rehan-remade/universal-modder · page 6 Worked Examples · fetched 2026-11-16 -->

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


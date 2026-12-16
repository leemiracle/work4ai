<!-- source: DeepWiki mcp.deepwiki.com · repo Anuken/Mindustry · page 4 Campaign and Sector System · fetched 2026-11-12 -->

# Campaign and Sector System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets/planets/serpulo.json
- core/assets/shaders/planet.vert
- core/src/mindustry/Vars.java
- core/src/mindustry/content/ErekirTechTree.java
- core/src/mindustry/content/Planets.java
- core/src/mindustry/content/SectorPresets.java
- core/src/mindustry/content/SerpuloTechTree.java
- core/src/mindustry/core/Control.java
- core/src/mindustry/core/Logic.java
- core/src/mindustry/core/Renderer.java
- core/src/mindustry/core/World.java
- core/src/mindustry/editor/MapObjectivesDialog.java
- core/src/mindustry/game/MapMarkers.java
- core/src/mindustry/game/MapObjectives.java
- core/src/mindustry/game/Rules.java
- core/src/mindustry/game/SectorInfo.java
- core/src/mindustry/game/Universe.java
- core/src/mindustry/graphics/BlockRenderer.java
- core/src/mindustry/graphics/CubemapMesh.java
- core/src/mindustry/graphics/MinimapRenderer.java
- core/src/mindustry/graphics/Shaders.java
- core/src/mindustry/graphics/g3d/MeshBuilder.java
- core/src/mindustry/graphics/g3d/PlanetParams.java
- core/src/mindustry/graphics/g3d/PlanetRenderer.java
- core/src/mindustry/logic/LMarkerControl.java
- core/src/mindustry/logic/LogicRule.java
- core/src/mindustry/maps/SectorDamage.java
- core/src/mindustry/maps/generators/FileMapGenerator.java
- core/src/mindustry/net/Host.java
- core/src/mindustry/type/Planet.java
- core/src/mindustry/type/Sector.java
- core/src/mindustry/type/SectorPreset.java
- core/src/mindustry/ui/dialogs/CustomRulesDialog.java
- core/src/mindustry/ui/dialogs/JoinDialog.java
- core/src/mindustry/ui/dialogs/LaunchLoadoutDialog.java
- core/src/mindustry/ui/dialogs/PlanetDialog.java
- core/src/mindustry/ui/dialogs/SectorSelectDialog.java
- core/src/mindustry/ui/dialogs/SettingsMenuDialog.java
- core/src/mindustry/ui/fragments/HudFragment.java
- core/src/mindustry/ui/fragments/MinimapFragment.java
- core/src/mindustry/world/blocks/campaign/LandingPad.java
- core/src/mindustry/world/blocks/campaign/LaunchPad.java
- core/src/mindustry/world/blocks/environment/TiledFloor.java
- core/src/mindustry/world/blocks/environment/TiledWall.java
- core/src/mindustry/world/blocks/storage/CoreBlock.java

</details>



The Campaign and Sector System implements Mindustry's single-player progression through a multi-planet structure where players capture sectors, unlock technology, and manage resources across interconnected maps. This system provides the strategic meta-layer for campaign gameplay, handling sector selection, simulation, progression, and inter-sector resource management.

**Scope**: This page covers the planet/sector architecture, sector simulation (Universe), objectives, rules, and the launch/transport system. For the technology unlock system itself, see [Tech Tree and Progression](#3.4). For UI implementation details, see [Campaign UI and 3D Rendering](#4.3).

---

## System Architecture

The campaign system is built on a hierarchical structure: `Planet` instances contain `Sector` instances, which are individual playable maps with associated metadata, rules, and persistent state.

**Campaign Structure Overview**

```mermaid
graph TB
    Planet["Planet<br/>class: mindustry.type.Planet"]
    Sector["Sector<br/>class: mindustry.type.Sector"]
    SectorPreset["SectorPreset<br/>class: mindustry.type.SectorPreset"]
    SectorInfo["SectorInfo<br/>class: mindustry.game.SectorInfo"]
    Universe["Universe<br/>class: mindustry.game.Universe"]
    Rules["Rules<br/>class: mindustry.game.Rules"]
    
    Planet -->|"sectors: Seq<Sector>"| Sector
    SectorPreset -->|"sector: Sector"| Sector
    Sector -->|"info: SectorInfo"| SectorInfo
    Sector -->|"preset: SectorPreset"| SectorPreset
    Rules -->|"sector: Sector"| Sector
    Universe -->|"runTurn()"| Sector
    SectorInfo -->|"production/export"| Universe
```

**Sources**: [core/src/mindustry/type/Planet.java:31-53](), [core/src/mindustry/game/Universe.java:1-38]() (inferred from imports in [core/src/mindustry/ui/dialogs/PlanetDialog.java:27-37]())

---

## Planet Structure

Each `Planet` instance represents a celestial body containing multiple sectors. Planets define their grid structure, generation, and visual appearance.

### Planet Class Structure

**Planet Key Fields and Methods**

```mermaid
graph LR
    Planet["Planet"]
    sectors["sectors: Seq<Sector>"]
    grid["grid: PlanetGrid"]
    generator["generator: PlanetGenerator"]
    sectorApproxRadius["sectorApproxRadius: float"]
    startSector["startSector: int"]
    allowLaunchToNumbered["allowLaunchToNumbered: boolean"]
    
    Planet --> sectors
    Planet --> grid
    Planet --> generator
    Planet --> sectorApproxRadius
    Planet --> startSector
    Planet --> allowLaunchToNumbered
```

| Field | Type | Purpose |
|-------|------|---------|
| `sectors` | `Seq<Sector>` | All sectors on this planet (direct mapping to grid tiles) [core/src/mindustry/type/Planet.java:53]() |
| `grid` | `PlanetGrid` | Hexagonal grid for sector placement [core/src/mindustry/type/Planet.java:49]() |
| `generator` | `PlanetGenerator` | Procedural terrain and base generation [core/src/mindustry/type/Planet.java:51]() |
| `sectorApproxRadius` | `float` | Approximate radius of one sector in world units [core/src/mindustry/type/Planet.java:81]() |
| `startSector` | `int` | Index of the first unlocked sector [core/src/mindustry/type/Planet.java:95]() |
| `allowSectorInvasion` | `boolean` | Whether enemy can attack captured sectors [core/src/mindustry/type/Planet.java:119]() |
| `allowLaunchToNumbered` | `boolean` | Whether numbered sectors can be launch destinations [core/src/mindustry/type/Planet.java:137]() |

**Key Methods**:
- `applyRules(Rules)`: Applies planet-specific rules to a sector [core/src/mindustry/type/Planet.java:235-250]() (inferred from [core/src/mindustry/core/Logic.java:81]())
- `clearStats()`: Clears campaign progress for the planet [core/src/mindustry/ui/dialogs/SettingsMenuDialog.java:148]()

**Sources**: [core/src/mindustry/type/Planet.java:31-146](), [core/src/mindustry/content/Planets.java:1-166]()

### Predefined Planets

The game defines planets in the `Planets` class, which are statically initialized. Major campaign planets include **Serpulo** and **Erekir**.

**Planet Hierarchy**

```mermaid
graph TB
    Sun["Planets.sun"]
    Serpulo["Planets.serpulo"]
    Erekir["Planets.erekir"]
    
    Sun --> Serpulo
    Sun --> Erekir
    
    Serpulo -.->|"sectors: 781"| SerpuloData["grid: PlanetGrid(3)<br/>allowSectorInvasion: true"]
    Erekir -.->|"sectors: 121"| ErekirData["grid: PlanetGrid(2)<br/>allowSectorInvasion: false"]
```

**Sources**: [core/src/mindustry/content/Planets.java:19-166](), [core/src/mindustry/ui/dialogs/PlanetDialog.java:189-191]()

---

## Sector System

A `Sector` represents a single playable map location on a planet. Each sector stores its position, state, and relationships to neighboring sectors.

### Sector Class Structure

| Field | Type | Purpose |
|-------|------|---------|
| `id` | `int` | Unique sector identifier |
| `planet` | `Planet` | Parent planet reference |
| `preset` | `SectorPreset` | Predefined map configuration (null if procedural) |
| `info` | `SectorInfo` | Persistent state (saved to settings) |
| `save` | `SaveSlot` | Save file for this sector |

**Key Methods**:
- `hasBase()`: Returns true if player has a core here [core/src/mindustry/ui/dialogs/PlanetDialog.java:183]()
- `isBeingPlayed()`: Returns true if the sector is currently the active world [core/src/mindustry/core/Logic.java:135]()

**Sources**: [core/src/mindustry/ui/dialogs/PlanetDialog.java:58-65](), [core/src/mindustry/core/Logic.java:78-86]()

### SectorPreset

Campaign maps are defined as `SectorPreset` instances. Each preset specifies map configuration and unlock requirements.

**Example presets from `SectorPresets.java`**:

| Preset | Planet | Sector ID | Capture Wave | Difficulty |
|--------|--------|-----------|--------------|------------|
| `groundZero` | Serpulo | 15 | 10 | 1 [core/src/mindustry/content/SectorPresets.java:22-30]() |
| `frozenForest` | Serpulo | 86 | 15 | 2 [core/src/mindustry/content/SectorPresets.java:41-44]() |
| `onset` | Erekir | 10 | - | 1 [core/src/mindustry/content/SectorPresets.java:166-169]() |
| `planetaryTerminal`| Serpulo | 93 | - | 10 (Last Sector) [core/src/mindustry/content/SectorPresets.java:156-159]() |

**Sources**: [core/src/mindustry/content/SectorPresets.java:1-237]()

---

## SectorInfo - Persistent State

`SectorInfo` stores the persistent state of a sector including production, resources, and damage calculations.

**SectorInfo State Tracking**

```mermaid
graph TB
    SectorInfo["SectorInfo"]
    
    subgraph "Core State"
        wave["wave: int"]
        damage["damage: float"]
        hasCore["hasCore: boolean"]
    end
    
    subgraph "Production"
        production["production: ItemSeq"]
        export["export: ItemSeq"]
    end
    
    SectorInfo --> wave
    SectorInfo --> damage
    SectorInfo --> hasCore
    SectorInfo --> production
```

**Key Interactions**:
- When loading a sector, `SectorInfo` is written and updated based on planet rules [core/src/mindustry/core/Logic.java:78-86]().
- Sector capture triggers `initialCapture` flags and updates planet stats [core/src/mindustry/core/Logic.java:134-166]().

**Sources**: [core/src/mindustry/core/Logic.java:78-86](), [core/src/mindustry/game/SectorInfo.java:1-85]() (inferred from logic usage).

---

## Universe Simulation System

The `Universe` class manages turn-based simulation of sectors when they are not actively being played.

- **Turn Duration**: Defined as `2 * Time.toMinutes` [core/src/mindustry/Vars.java:127]().
- **Invasions**: Captured sectors have a `baseInvasionChance` of 1% per turn after a 20-minute grace period [core/src/mindustry/Vars.java:129-131]().
- **Damage Simulation**: Handled via `SectorDamage` (see [Planet and Sector Management](#4.1) for details).

**Sources**: [core/src/mindustry/Vars.java:126-131](), [core/src/mindustry/game/Universe.java:1-50]()

---

## Sector Rules and Objectives

Each sector has associated `Rules` that configure gameplay parameters and `MapObjectives` that define win/loss conditions.

### Rules Configuration
When a campaign sector is loaded, specific logic-enforced rules are applied to ensure campaign integrity:
- `coreIncinerates` is set to true [core/src/mindustry/core/Logic.java:72]().
- `allowEditRules` is disabled [core/src/mindustry/core/Logic.java:74]().
- `infiniteResources` is disabled for players but potentially enabled for the `waveTeam` depending on planet settings [core/src/mindustry/core/Logic.java:107-115]().

**Sources**: [core/src/mindustry/game/Rules.java:23-223](), [core/src/mindustry/core/Logic.java:104-121]()

### MapObjectives System
Objectives gate progression and define the "Capture" state.
- **Objective Types**: Include `Research`, `Produce`, `SectorComplete`, `DestroyCore`, etc. [core/src/mindustry/core/Control.java:170-173]().
- **Campaign Completion**: Triggered when a sector marked as `isLastSector` is captured [core/src/mindustry/core/Control.java:180-184]().

**Sources**: [core/src/mindustry/game/Objectives.java:1-100](), [core/src/mindustry/core/Control.java:161-186]()

---

## Launch and Inter-Sector Transport

Players can transfer resources between sectors and launch to new sectors using the planet UI and launch loadout system.

**Launch Workflow**

```mermaid
sequenceDiagram
    participant Player
    participant PlanetDialog
    participant LaunchLoadoutDialog
    participant Control
    
    Player->>PlanetDialog: Select Sector
    PlanetDialog->>LaunchLoadoutDialog: show()
    Player->>LaunchLoadoutDialog: Select Core & Items
    LaunchLoadoutDialog->>Control: playSector()
```

- **Launch Loadout**: Players select a `CoreBlock` and starting resources [core/src/mindustry/ui/dialogs/PlanetDialog.java:53]().
- **Requirements**: Launches require specific item costs and often require the player to have researched the destination or met objectives [core/src/mindustry/content/ErekirTechTree.java:54-106]().

**Sources**: [core/src/mindustry/ui/dialogs/PlanetDialog.java:52-63](), [core/src/mindustry/core/Control.java:198-210](), [core/src/mindustry/world/blocks/storage/CoreBlock.java:197-201]()

---

## Summary of Progression Mechanics

1. **Capture**: Destroy enemy cores or survive waves to capture a sector [core/src/mindustry/core/Logic.java:134-166]().
2. **Research**: Captured sectors unlock new nodes in the `TechTree` [core/src/mindustry/core/Control.java:168-174]().
3. **Export**: Launch Pads (see `LaunchPad.java`) allow moving resources from captured sectors to active ones.
4. **Expansion**: Capturing a sector often unlocks adjacent numbered sectors or new named presets.

For technical implementation of these sub-systems, refer to the child pages:
- [Planet and Sector Management](#4.1)
- [Rules and Objectives](#4.2)
- [Campaign UI and 3D Rendering](#4.3)

**Sources**: All sections above.

---


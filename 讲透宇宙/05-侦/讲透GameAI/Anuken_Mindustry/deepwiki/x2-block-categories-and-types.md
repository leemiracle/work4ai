<!-- source: DeepWiki mcp.deepwiki.com · repo Anuken/Mindustry · extra page Block Categories and Types · fetched 2026-11-12 -->

# Block Categories and Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- annotations/src/main/java/mindustry/annotations/impl/AssetsProcess.java
- core/assets-raw/sprites/blocks/defense/shield-projector-team.png
- core/assets-raw/sprites/blocks/defense/shield-projector.png
- core/assets-raw/sprites/blocks/power/beam-link-glow.png
- core/assets-raw/sprites/blocks/power/beam-link.png
- core/assets-raw/sprites/blocks/power/beam-node.png
- core/assets-raw/sprites/blocks/power/beam-tower.png
- core/assets-raw/sprites/blocks/walls/thruster-top.png
- core/assets-raw/sprites/blocks/walls/thruster.png
- core/assets-raw/sprites/units/emanate-cell.png
- core/assets-raw/sprites/units/emanate.png
- core/assets-raw/sprites/units/evoke-cell.png
- core/assets-raw/sprites/units/evoke.png
- core/assets-raw/sprites/units/incite-cell.png
- core/assets-raw/sprites/units/incite.png
- core/assets-raw/sprites/units/weapons/build-weapon.png
- core/src/mindustry/entities/EntityGroup.java
- core/src/mindustry/graphics/Drawf.java
- core/src/mindustry/input/Placement.java
- core/src/mindustry/world/blocks/Autotiler.java
- core/src/mindustry/world/blocks/defense/BaseShield.java
- core/src/mindustry/world/blocks/defense/ForceProjector.java
- core/src/mindustry/world/blocks/defense/MendProjector.java
- core/src/mindustry/world/blocks/defense/OverdriveProjector.java
- core/src/mindustry/world/blocks/defense/RegenProjector.java
- core/src/mindustry/world/blocks/defense/ShockwaveTower.java
- core/src/mindustry/world/blocks/defense/Thruster.java
- core/src/mindustry/world/blocks/defense/Wall.java
- core/src/mindustry/world/blocks/distribution/BufferedItemBridge.java
- core/src/mindustry/world/blocks/distribution/Conveyor.java
- core/src/mindustry/world/blocks/distribution/DirectionBridge.java
- core/src/mindustry/world/blocks/distribution/DirectionLiquidBridge.java
- core/src/mindustry/world/blocks/distribution/Duct.java
- core/src/mindustry/world/blocks/distribution/DuctBridge.java
- core/src/mindustry/world/blocks/distribution/ItemBridge.java
- core/src/mindustry/world/blocks/distribution/MassDriver.java
- core/src/mindustry/world/blocks/distribution/StackConveyor.java
- core/src/mindustry/world/blocks/heat/HeatBlock.java
- core/src/mindustry/world/blocks/heat/HeatConductor.java
- core/src/mindustry/world/blocks/heat/HeatProducer.java
- core/src/mindustry/world/blocks/liquid/Conduit.java
- core/src/mindustry/world/blocks/liquid/LiquidBlock.java
- core/src/mindustry/world/blocks/liquid/LiquidBridge.java
- core/src/mindustry/world/blocks/liquid/LiquidRouter.java
- core/src/mindustry/world/blocks/payloads/BlockProducer.java
- core/src/mindustry/world/blocks/payloads/Constructor.java
- core/src/mindustry/world/blocks/payloads/PayloadConveyor.java
- core/src/mindustry/world/blocks/payloads/PayloadDeconstructor.java
- core/src/mindustry/world/blocks/payloads/PayloadMassDriver.java
- core/src/mindustry/world/blocks/payloads/PayloadRouter.java
- core/src/mindustry/world/blocks/payloads/PayloadSource.java
- core/src/mindustry/world/blocks/power/BeamNode.java
- core/src/mindustry/world/blocks/power/ConsumeGenerator.java
- core/src/mindustry/world/blocks/power/HeaterGenerator.java
- core/src/mindustry/world/blocks/power/ImpactReactor.java
- core/src/mindustry/world/blocks/power/LongPowerNode.java
- core/src/mindustry/world/blocks/power/NuclearReactor.java
- core/src/mindustry/world/blocks/power/PowerDiode.java
- core/src/mindustry/world/blocks/power/PowerGenerator.java
- core/src/mindustry/world/blocks/power/PowerGraph.java
- core/src/mindustry/world/blocks/power/PowerNode.java
- core/src/mindustry/world/blocks/power/ThermalGenerator.java
- core/src/mindustry/world/blocks/power/VariableReactor.java
- core/src/mindustry/world/blocks/production/BeamDrill.java
- core/src/mindustry/world/blocks/production/BurstDrill.java
- core/src/mindustry/world/blocks/production/Drill.java
- core/src/mindustry/world/blocks/production/Fracker.java
- core/src/mindustry/world/blocks/production/GenericCrafter.java
- core/src/mindustry/world/blocks/production/HeatCrafter.java
- core/src/mindustry/world/blocks/production/Pump.java
- core/src/mindustry/world/blocks/production/Separator.java
- core/src/mindustry/world/blocks/production/SolidPump.java
- core/src/mindustry/world/blocks/production/WallCrafter.java
- core/src/mindustry/world/blocks/sandbox/PowerSource.java
- core/src/mindustry/world/consumers/ConsumeItemEfficiency.java
- core/src/mindustry/world/draw/DrawArcSmelt.java
- core/src/mindustry/world/draw/DrawBlurSpin.java
- core/src/mindustry/world/draw/DrawBubbles.java
- core/src/mindustry/world/draw/DrawCircles.java
- core/src/mindustry/world/draw/DrawCrucibleFlame.java
- core/src/mindustry/world/draw/DrawFlame.java
- core/src/mindustry/world/draw/DrawFrames.java
- core/src/mindustry/world/draw/DrawGlowRegion.java
- core/src/mindustry/world/draw/DrawHeatInput.java
- core/src/mindustry/world/draw/DrawHeatRegion.java
- core/src/mindustry/world/draw/DrawLiquidRegion.java
- core/src/mindustry/world/draw/DrawLiquidTile.java
- core/src/mindustry/world/draw/DrawMulti.java
- core/src/mindustry/world/draw/DrawMultiWeave.java
- core/src/mindustry/world/draw/DrawParticles.java
- core/src/mindustry/world/draw/DrawRegion.java
- core/src/mindustry/world/draw/DrawSoftParticles.java
- core/src/mindustry/world/draw/DrawSpikes.java
- core/src/mindustry/world/meta/Attribute.java
- ios/Info.plist.xml
- ios/build.gradle
- ios/convert_audio.sh
- ios/data/Base.lproj/LaunchScreen.storyboard
- ios/robovm.xml

</details>



This page documents the technical implementation of the various block categories in Mindustry. In the codebase, blocks are defined as static data types (extending `Block`), while their runtime state is managed by `Building` entities.

## 1. Distribution Blocks
Distribution blocks manage the flow of items across the map. These include conveyors, routers, and long-range transport systems.

### 1.1 Conveyors and Chained Buildings
Standard conveyors (e.g., `Conveyor`, `Duct`) implement `Autotiler` for visual connectivity and `ChainedBuilding` for logic. They use parallel arrays for item storage to optimize performance.

*   **Data Flow**: Items move along a 1D coordinate system (`xs`, `ys`) relative to the conveyor's length [core/src/mindustry/world/blocks/distribution/Conveyor.java:125-128]().
*   **Tiling**: Connectivity is determined by `blends()` which checks if the neighboring block outputs items or is "looking at" the current tile [core/src/mindustry/world/blocks/distribution/Conveyor.java:82-85]().

### 1.2 Long-Range Transport
*   **Item Bridges**: Use a `link` integer (packed position) to define a destination. They check `linkValid()` to ensure the target is within `range` and on the same team [core/src/mindustry/world/blocks/distribution/ItemBridge.java:145-155]().
*   **Mass Drivers**: Act as projectile launchers. They transition through `DriverState` (idle, accepting, shooting). Items are collected until they reach `minDistribute` before firing a `MassDriverBolt` [core/src/mindustry/world/blocks/distribution/MassDriver.java:119-160]().

### Distribution Class Hierarchy
```mermaid
flowchart TD
    Block["Block"] --> Conveyor["Conveyor"]
    Block --> StackConveyor["StackConveyor"]
    Block --> ItemBridge["ItemBridge"]
    Block --> MassDriver["MassDriver"]
    
    Conveyor --> ConveyorBuild["ConveyorBuild : Building"]
    StackConveyor --> StackConveyorBuild["StackConveyorBuild : Building"]
    ItemBridge --> ItemBridgeBuild["ItemBridgeBuild : Building"]
    MassDriver --> MassDriverBuild["MassDriverBuild : Building"]

    subgraph "Logic Interfaces"
        ConveyorBuild -- implements --> ChainedBuilding["ChainedBuilding"]
        MassDriverBuild -- implements --> RotBlock["RotBlock"]
    end
```
Sources: [core/src/mindustry/world/blocks/distribution/Conveyor.java:26-123](), [core/src/mindustry/world/blocks/distribution/MassDriver.java:27-115]().

---

## 2. Production Blocks
Production blocks extract raw materials or refine them into secondary resources.

### 2.1 Drills
Drills extract items from `Floor` tiles.
*   **Mining Logic**: `countOre(Tile)` identifies the dominant item on the tiles covered by the drill's size [core/src/mindustry/world/blocks/production/Drill.java:105-111]().
*   **Efficiency**: Drilling speed is calculated based on `drillTime`, `hardnessDrillMultiplier`, and liquid boosters [core/src/mindustry/world/blocks/production/Drill.java:170-172]().
*   **Beam Drills**: Unlike standard drills, `BeamDrill` mines wall tiles (ores in walls) within a specific `range` in front of the block [core/src/mindustry/world/blocks/production/BeamDrill.java:143-162]().

### 2.2 Crafters
`GenericCrafter` is the base for most factory blocks.
*   **Warmup**: Uses a `warmup` float that approaches 1.0 when requirements are met, controlling visual animations and production speed [core/src/mindustry/world/blocks/production/GenericCrafter.java:189-193]().
*   **Output**: Can handle multiple `outputItems` and `outputLiquids`. Liquid output directions can be restricted using `liquidOutputDirections` [core/src/mindustry/world/blocks/production/GenericCrafter.java:24-34]().

Sources: [core/src/mindustry/world/blocks/production/Drill.java:27-75](), [core/src/mindustry/world/blocks/production/BeamDrill.java:25-78](), [core/src/mindustry/world/blocks/production/GenericCrafter.java:23-62]().

---

## 3. Power Blocks
The power system is governed by a graph-based simulation rather than a standard flow.

### 3.1 Power Graphs
Every connected set of power blocks belongs to a `PowerGraph`.
*   **Simulation**: The graph calculates `getPowerProduced()` and `getPowerNeeded()` every frame [core/src/mindustry/world/blocks/power/PowerGraph.java:95-116]().
*   **Batteries**: Excess power is distributed to batteries via `chargeBatteries()`, which fills them by a percentage relative to the total capacity available [core/src/mindustry/world/blocks/power/PowerGraph.java:170-185]().

### 3.2 Power Nodes
`PowerNode` acts as the connector. 
*   **Links**: Links are stored as an `IntSeq` of packed positions in the `PowerModule` [core/src/mindustry/world/blocks/power/PowerNode.java:60-68]().
*   **Reflow**: When a node is destroyed or unlinked, the `PowerGraph` performs a `reflow()` to split or merge power networks [core/src/mindustry/world/blocks/power/PowerNode.java:70-84]().

### Power System Entity Relationship
```mermaid
erDiagram
    PowerBlock ||--o{ PowerModule : contains
    PowerModule }o--|| PowerGraph : "belongs to"
    PowerNode ||--o{ PowerModule : manages
    PowerGraph ||--o{ Building : "tracks (producers/consumers)"
    
    Building {
        float power_status
        int pos
    }
    PowerGraph {
        Seq_Building producers
        Seq_Building consumers
        Seq_Building batteries
    }
```
Sources: [core/src/mindustry/world/blocks/power/PowerGraph.java:8-34](), [core/src/mindustry/world/blocks/power/PowerNode.java:25-58]().

---

## 4. Defense and Support Blocks
Defense blocks protect the base through physical barriers or active fields.

### 4.1 Projectors
*   **Force Projector**: Creates a hexagonal shield. It intercepts bullets using `shieldConsumer`, which checks if a bullet is within the regular polygon defined by `sides` and `radius` [core/src/mindustry/world/blocks/defense/ForceProjector.java:59-69]().
*   **Damage Scaling**: Bullet damage is added to `buildup`. If `buildup` exceeds `shieldHealth`, the shield enters a `broken` state and must cool down [core/src/mindustry/world/blocks/defense/ForceProjector.java:165-175]().

### 4.2 Walls
Standard `Wall` blocks simply provide high health and collision. Some variants (e.g., `MendProjector`) provide active healing by iterating through nearby buildings and applying health increments.

Sources: [core/src/mindustry/world/blocks/defense/ForceProjector.java:30-87]().

---

## 5. Liquid Blocks
Liquid handling mimics distribution but uses a pressure-like simulation.

### 5.1 Conduits
*   **Tiling**: Similar to conveyors, `Conduit` uses `Autotiler` to visually connect to other liquid-handling blocks [core/src/mindustry/world/blocks/liquid/Conduit.java:26-58]().
*   **Leaking**: If a conduit is not connected to a target, and `leaks` is true, it may spill liquid into the environment [core/src/mindustry/world/blocks/liquid/Conduit.java:43]().

Sources: [core/src/mindustry/world/blocks/liquid/Conduit.java:26-66]().

---


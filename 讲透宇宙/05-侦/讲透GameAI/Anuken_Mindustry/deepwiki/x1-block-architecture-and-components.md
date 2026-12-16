<!-- source: DeepWiki mcp.deepwiki.com · repo Anuken/Mindustry · extra page Block Architecture and Components · fetched 2026-11-12 -->

# Block Architecture and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets-raw/sprites/blocks/environment/colored-wall-autotile.png
- core/assets/bundles/bundle.properties
- core/assets/icons/icons.properties
- core/assets/logicids.dat
- core/src/mindustry/content/Blocks.java
- core/src/mindustry/content/Fx.java
- core/src/mindustry/content/UnitTypes.java
- core/src/mindustry/entities/Damage.java
- core/src/mindustry/entities/bullet/BulletType.java
- core/src/mindustry/entities/comp/BuildingComp.java
- core/src/mindustry/entities/comp/BulletComp.java
- core/src/mindustry/entities/comp/UnitComp.java
- core/src/mindustry/entities/units/WeaponMount.java
- core/src/mindustry/graphics/Pal.java
- core/src/mindustry/input/DesktopInput.java
- core/src/mindustry/input/InputHandler.java
- core/src/mindustry/input/MobileInput.java
- core/src/mindustry/logic/LAccess.java
- core/src/mindustry/type/UnitType.java
- core/src/mindustry/type/Weapon.java
- core/src/mindustry/world/Block.java
- core/src/mindustry/world/blocks/TileBitmask.java
- core/src/mindustry/world/blocks/defense/turrets/Turret.java
- core/src/mindustry/world/blocks/distribution/Junction.java
- core/src/mindustry/world/blocks/distribution/OverflowGate.java
- core/src/mindustry/world/blocks/distribution/Router.java
- core/src/mindustry/world/blocks/distribution/Sorter.java
- core/src/mindustry/world/blocks/environment/CharacterOverlay.java
- core/src/mindustry/world/blocks/environment/ColoredFloor.java
- core/src/mindustry/world/blocks/environment/ColoredWall.java
- core/src/mindustry/world/blocks/environment/Floor.java
- core/src/mindustry/world/blocks/environment/RemoveOre.java
- core/src/mindustry/world/blocks/environment/RemoveWall.java
- core/src/mindustry/world/blocks/environment/StaticWall.java
- core/src/mindustry/world/blocks/liquid/ArmoredConduit.java
- core/src/mindustry/world/blocks/liquid/LiquidJunction.java
- core/src/mindustry/world/blocks/logic/CanvasBlock.java
- core/src/mindustry/world/blocks/logic/LogicDisplay.java
- core/src/mindustry/world/blocks/logic/MemoryBlock.java
- core/src/mindustry/world/blocks/logic/MessageBlock.java
- core/src/mindustry/world/blocks/logic/SwitchBlock.java
- core/src/mindustry/world/blocks/logic/TileableLogicDisplay.java
- core/src/mindustry/world/blocks/power/LightBlock.java
- core/src/mindustry/world/blocks/sandbox/ItemSource.java
- core/src/mindustry/world/blocks/sandbox/ItemVoid.java
- core/src/mindustry/world/blocks/sandbox/LiquidSource.java
- core/src/mindustry/world/blocks/sandbox/LiquidVoid.java
- core/src/mindustry/world/blocks/storage/StorageBlock.java
- core/src/mindustry/world/blocks/storage/Unloader.java
- core/src/mindustry/world/consumers/Consume.java
- core/src/mindustry/world/consumers/ConsumeCoolant.java
- core/src/mindustry/world/consumers/ConsumeItemDynamic.java
- core/src/mindustry/world/consumers/ConsumeItemFilter.java
- core/src/mindustry/world/consumers/ConsumeItems.java
- core/src/mindustry/world/consumers/ConsumeLiquid.java
- core/src/mindustry/world/consumers/ConsumeLiquidBase.java
- core/src/mindustry/world/consumers/ConsumeLiquidFilter.java
- core/src/mindustry/world/consumers/ConsumeLiquids.java
- core/src/mindustry/world/consumers/ConsumePayloadDynamic.java
- core/src/mindustry/world/consumers/ConsumePayloadFilter.java
- core/src/mindustry/world/consumers/ConsumePayloads.java
- core/src/mindustry/world/meta/BuildVisibility.java
- core/src/mindustry/world/modules/ItemModule.java
- core/src/mindustry/world/modules/LiquidModule.java
- gradle.properties

</details>



## Purpose and Scope

This page documents the core architecture of Mindustry's block system, focusing on the fundamental separation between **Block types** (static definitions) and **Building instances** (runtime entities). It covers the `Block` base class, the `BuildingComp` entity component, resource modules (items/liquids/power), proximity systems, and the block lifecycle from creation to destruction.

For information about specific block categories (production, defense, distribution, etc.) and their implementations, see [3.2.2 Block Categories and Types](). For the broader content loading system that registers blocks, see [3.1 Content Definition and Loading]().

---

## Block vs Building: The Type-Instance Pattern

Mindustry uses a **type-instance pattern** to separate static block definitions from runtime block entities. This is analogous to the class-object relationship in object-oriented programming.

### Core Distinction

```mermaid
graph LR
    Block["Block<br/>(Type/Definition)"]
    Building["Building<br/>(Instance/Entity)"]
    Tile["Tile<br/>(World Position)"]
    
    Block -->|"defines properties"| Building
    Building -->|"references"| Block
    Building -->|"placed at"| Tile
    Tile -->|"contains"| Building
    
    Block -.->|"example: Blocks.duo"| BlockInstance["Duo (static definition)"]
    Building -.->|"example: TurretBuild"| BuildingInstance["TurretBuild at (10,15)"]
```

**Sources:** [core/src/mindustry/world/Block.java:43-43](), [core/src/mindustry/entities/comp/BuildingComp.java:54-54]()

| Aspect | Block (Type) | Building (Instance) |
|--------|-------------|---------------------|
| **Nature** | Static definition | Runtime entity |
| **Lifetime** | Exists for entire game session | Created/destroyed dynamically |
| **Examples** | `Blocks.duo`, `Blocks.copperWall` | Individual turret at position (10,15) |
| **Properties** | Health cap, size, requirements | Current health, items, rotation |
| **Location** | Registered in content system | Placed in world at specific tile |
| **Mutability** | Immutable after load | Mutable state (health, items, etc.) |

**Sources:** [core/src/mindustry/content/Blocks.java:43-44](), [core/src/mindustry/entities/comp/BuildingComp.java:64-74]()

---

## Block Class: Static Definition

The `Block` class defines the **immutable properties** of a block type. Each block type is registered once during content loading and shared across all instances.

### Key Block Properties

```mermaid
graph TB
    subgraph "Block Base Class"
        Block["mindustry.world.Block"]
        
        subgraph "Physical Properties"
            size["size (int)<br/>Multiblock dimension"]
            health["health (int)<br/>Base health"]
            solid["solid (boolean)<br/>Blocks movement"]
            rotate["rotate (boolean)<br/>Can rotate"]
        end
        
        subgraph "Resource Flags"
            hasItems["hasItems (boolean)"]
            hasLiquids["hasLiquids (boolean)"]
            hasPower["hasPower (boolean)"]
            itemCapacity["itemCapacity (int)"]
            liquidCapacity["liquidCapacity (float)"]
        end
        
        subgraph "Behavior"
            update["update (boolean)<br/>Has tick logic"]
            consumers["consumers (Seq)<br/>Resource consumption"]
            requirements["requirements (ItemStack[])<br/>Build cost"]
        end
        
        Block --> size & health & solid & rotate
        Block --> hasItems & hasLiquids & hasPower
        Block --> update & consumers & requirements
    end
```

**Sources:** [core/src/mindustry/world/Block.java:43-150]()

### Block Definition Example

Blocks are typically defined in `Blocks.java` using initialization blocks:

```java
// From Blocks.java - defining a turret
duo = new Turret("duo"){{
    size = 1;
    health = 250;
    hasItems = true;
    hasLiquids = false;
    hasPower = false;
    itemCapacity = 10;
    // ... more properties
}};
```

**Sources:** [core/src/mindustry/content/Blocks.java:152-153](), [core/src/mindustry/world/blocks/defense/turrets/Turret.java:157-170]()

### Critical Block Fields

| Field | Type | Purpose |
|-------|------|---------|
| `size` | `int` | Dimensions in tiles (size × size grid) |
| `hasItems` | `boolean` | Whether buildings have `ItemModule` [core/src/mindustry/world/Block.java:45-45]() |
| `hasLiquids` | `boolean` | Whether buildings have `LiquidModule` [core/src/mindustry/world/Block.java:47-47]() |
| `hasPower` | `boolean` | Whether buildings have `PowerModule` [core/src/mindustry/world/Block.java:49-49]() |
| `update` | `boolean` | Whether `updateTile()` is called each frame [core/src/mindustry/world/Block.java:102-102]() |
| `solid` | `boolean` | Whether this blocks unit movement [core/src/mindustry/world/Block.java:112-112]() |
| `rotate` | `boolean` | Whether this can be rotated when placed [core/src/mindustry/world/Block.java:120-120]() |
| `destructible` | `boolean` | Whether this can be destroyed [core/src/mindustry/world/Block.java:104-104]() |

---

## Building Entity Component: Runtime Instance

The `Building` class (implemented via `BuildingComp`) represents a **runtime instance** of a block placed in the world. It maintains mutable state and is updated each frame if `block.update = true`.

### Building Component Architecture

```mermaid
graph TB
    subgraph "BuildingComp Structure"
        BuildingComp["mindustry.entities.comp.BuildingComp"]
        
        subgraph "Core State"
            tile["tile (Tile)<br/>World position"]
            block["block (Block)<br/>Type reference"]
            team["team (Team)"]
            rotation["rotation (int)"]
            health["health (float)"]
        end
        
        subgraph "Resource Modules"
            items["items (ItemModule)<br/>@Nullable"]
            liquids["liquids (LiquidModule)<br/>@Nullable"]
            power["power (PowerModule)<br/>@Nullable"]
        end
        
        subgraph "Connectivity"
            proximity["proximity (Seq&lt;Building&gt;)<br/>Adjacent buildings"]
        end
        
        subgraph "Efficiency"
            efficiency["efficiency (float)<br/>Base efficiency"]
            optionalEfficiency["optionalEfficiency (float)"]
            potentialEfficiency["potentialEfficiency (float)"]
        end
        
        BuildingComp --> tile & block & team & rotation & health
        BuildingComp --> items & liquids & power
        BuildingComp --> proximity
        BuildingComp --> efficiency
    end
```

**Sources:** [core/src/mindustry/entities/comp/BuildingComp.java:54-94]()

### Key Building Fields

| Field | Type | Nullability | Purpose |
|-------|------|-------------|---------|
| `tile` | `Tile` | Non-null | World position reference [core/src/mindustry/entities/comp/BuildingComp.java:67-67]() |
| `block` | `Block` | Non-null | Type definition reference [core/src/mindustry/entities/comp/BuildingComp.java:68-68]() |
| `team` | `Team` | Non-null | Ownership team [core/src/mindustry/entities/comp/BuildingComp.java:64-64]() |
| `rotation` | `int` | - | Rotation state (0-3) [core/src/mindustry/entities/comp/BuildingComp.java:71-71]() |
| `health` | `float` | - | Current health [core/src/mindustry/entities/comp/BuildingComp.java:63-63]() |
| `items` | `ItemModule` | Nullable | Item storage (if `block.hasItems`) [core/src/mindustry/entities/comp/BuildingComp.java:83-83]() |
| `liquids` | `LiquidModule` | Nullable | Liquid storage (if `block.hasLiquids`) [core/src/mindustry/entities/comp/BuildingComp.java:84-84]() |
| `power` | `PowerModule` | Nullable | Power state (if `block.hasPower`) [core/src/mindustry/entities/comp/BuildingComp.java:82-82]() |
| `proximity` | `Seq<Building>` | Non-null | Adjacent connected buildings [core/src/mindustry/entities/comp/BuildingComp.java:69-69]() |

---

## Resource Modules

Resource modules are **optional components** attached to buildings based on the block's flags. They manage items, liquids, and power independently.

### Module Initialization Logic

```mermaid
graph LR
    Block -->|"hasItems = true"| ItemModule["mindustry.world.modules.ItemModule"]
    Block -->|"hasLiquids = true"| LiquidModule["mindustry.world.modules.LiquidModule"]
    Block -->|"hasPower = true"| PowerModule["mindustry.world.modules.PowerModule"]
    
    ItemModule -->|"attached to"| Building
    LiquidModule -->|"attached to"| Building
    PowerModule -->|"attached to"| Building
```

**Sources:** [core/src/mindustry/entities/comp/BuildingComp.java:151-157]()

### ItemModule
Manages **item storage** for buildings. Items are stored in an array indexed by item ID.
- **Initialization:** `if(block.hasItems) items = new ItemModule();` [core/src/mindustry/entities/comp/BuildingComp.java:151-151]()
- **Capacity:** Defined by `block.itemCapacity` [core/src/mindustry/world/Block.java:75-75]()

### LiquidModule
Manages **liquid storage** for buildings. 
- **Initialization:** `if(block.hasLiquids) liquids = new LiquidModule();` [core/src/mindustry/entities/comp/BuildingComp.java:152-152]()
- **Capacity:** Defined by `block.liquidCapacity` [core/src/mindustry/world/Block.java:77-77]()

### PowerModule
Manages **power state** and connects buildings to a `PowerGraph`.
- **Initialization:** `if(block.hasPower) { power = new PowerModule(); power.graph.add(self()); }` [core/src/mindustry/entities/comp/BuildingComp.java:153-156]()
- **Graphing:** New power graphs are initialized in `init()` if the building is re-placed or loaded [core/src/mindustry/entities/comp/BuildingComp.java:116-120]().

---

## Proximity System

The **proximity system** tracks adjacent buildings. The `proximity` sequence is a transient list of neighboring `Building` instances [core/src/mindustry/entities/comp/BuildingComp.java:69-69]().

### Proximity Management
- **Clearance:** Cleared during `init()` to ensure fresh connectivity on placement [core/src/mindustry/entities/comp/BuildingComp.java:122-122]().
- **Notification:** Buildings are notified when neighbors are added or removed to update their own internal logic (e.g., power graph merging or conveyor blending).

---

## Block Lifecycle

The lifecycle of a building spans from placement to destruction, handled by `BuildingComp`.

### Lifecycle Stages

```mermaid
stateDiagram-v2
    [*] --> Created: create(block, team)
    Created --> Initialized: init(tile, team, rotation)
    Initialized --> Added: add()
    Added --> Active: created()
    
    Active --> Active: update() / updateTile()
    Active --> Removed: kill() / remove()
    
    Removed --> [*]: removed()
```

### 1. Creation Phase (`create`)
Initializes health, max health, and timers. Allocates resource modules based on block flags [core/src/mindustry/entities/comp/BuildingComp.java:143-161]().

### 2. Initialization Phase (`init`)
Sets the `tile` reference, world coordinates (`x`, `y`), and rotation. If `shouldAdd` is true, the building is added to the world entity groups [core/src/mindustry/entities/comp/BuildingComp.java:112-140]().

### 3. Destruction Phase (`writeBase`)
Serialization handles saving health, rotation, team, and the presence of modules using a bitmask [core/src/mindustry/entities/comp/BuildingComp.java:185-199]().

**Sources:** [core/src/mindustry/entities/comp/BuildingComp.java:112-161]()

---

## Efficiency and Consumer System

Buildings calculate **efficiency** based on their **consumers**—requirements for items, liquids, or power defined in the `Block` type.

### Efficiency Fields in BuildingComp
- `efficiency`: Base efficiency from mandatory consumers [core/src/mindustry/entities/comp/BuildingComp.java:87-87]().
- `optionalEfficiency`: Efficiency for optional secondary consumers [core/src/mindustry/entities/comp/BuildingComp.java:89-89]().
- `potentialEfficiency`: The efficiency the block would have if it were currently consuming [core/src/mindustry/entities/comp/BuildingComp.java:91-91]().

**Sources:** [core/src/mindustry/entities/comp/BuildingComp.java:86-94]()

---


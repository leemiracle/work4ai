<!-- source: DeepWiki mcp.deepwiki.com · repo Anuken/Mindustry · extra page Unit Types and Components · fetched 2026-11-12 -->

# Unit Types and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets/bundles/bundle.properties
- core/assets/icons/icons.properties
- core/assets/logicids.dat
- core/src/mindustry/ai/types/MinerAI.java
- core/src/mindustry/content/Blocks.java
- core/src/mindustry/content/Fx.java
- core/src/mindustry/content/UnitTypes.java
- core/src/mindustry/entities/Damage.java
- core/src/mindustry/entities/abilities/Ability.java
- core/src/mindustry/entities/abilities/EnergyFieldAbility.java
- core/src/mindustry/entities/abilities/ForceFieldAbility.java
- core/src/mindustry/entities/abilities/MoveLightningAbility.java
- core/src/mindustry/entities/abilities/RepairFieldAbility.java
- core/src/mindustry/entities/abilities/ShieldArcAbility.java
- core/src/mindustry/entities/abilities/ShieldRegenFieldAbility.java
- core/src/mindustry/entities/abilities/StatusFieldAbility.java
- core/src/mindustry/entities/abilities/UnitSpawnAbility.java
- core/src/mindustry/entities/bullet/ArtilleryBulletType.java
- core/src/mindustry/entities/bullet/BasicBulletType.java
- core/src/mindustry/entities/bullet/BombBulletType.java
- core/src/mindustry/entities/bullet/BulletType.java
- core/src/mindustry/entities/bullet/ExplosionBulletType.java
- core/src/mindustry/entities/bullet/FlakBulletType.java
- core/src/mindustry/entities/comp/BuildingComp.java
- core/src/mindustry/entities/comp/BulletComp.java
- core/src/mindustry/entities/comp/CrawlComp.java
- core/src/mindustry/entities/comp/LegsComp.java
- core/src/mindustry/entities/comp/MinerComp.java
- core/src/mindustry/entities/comp/PayloadComp.java
- core/src/mindustry/entities/comp/TankComp.java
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
- core/src/mindustry/world/blocks/defense/turrets/Turret.java
- core/src/mindustry/world/blocks/payloads/BuildPayload.java
- core/src/mindustry/world/blocks/payloads/Payload.java
- core/src/mindustry/world/blocks/payloads/PayloadBlock.java
- core/src/mindustry/world/blocks/payloads/UnitPayload.java
- gradle.properties

</details>



## Purpose and Scope

This page documents the `UnitType` class and `UnitComp` entity component that together define unit behavior and properties in Mindustry. `UnitType` serves as the static definition (blueprint) for unit behavior, while `UnitComp` is the runtime entity component attached to each unit instance.

For information about unit AI and control systems, see [Unit AI and Control Systems](#3.3.2). For general content system architecture, see [Content Definition and Loading](#3.1).

---

## UnitType Class Structure

The `UnitType` class extends `UnlockableContent` and defines all static properties for a unit type. Each unit instance references its type for configuration data.

### Core Properties

```mermaid
graph TB
    UnitType["UnitType<br/>(mindustry.type.UnitType)"]
    
    Movement["Movement Properties"]
    Combat["Combat Properties"]
    Resources["Resource Properties"]
    Environment["Environment Constraints"]
    Physical["Physical Properties"]
    Rendering["Rendering Properties"]
    
    UnitType --> Movement
    UnitType --> Combat
    UnitType --> Resources
    UnitType --> Environment
    UnitType --> Physical
    UnitType --> Rendering
    
    Movement --> speed["speed: float"]
    Movement --> rotateSpeed["rotateSpeed: float"]
    Movement --> accel["accel: float"]
    Movement --> drag["drag: float"]
    Movement --> flying["flying: boolean"]
    Movement --> omniMovement["omniMovement: boolean"]
    
    Combat --> health["health: float"]
    Combat --> armor["armor: float"]
    Combat --> hitSize["hitSize: float"]
    Combat --> weapons["weapons: Seq&lt;Weapon&gt;"]
    Combat --> range["range: float"]
    
    Resources --> itemCapacity["itemCapacity: int"]
    Resources --> mineTier["mineTier: int"]
    Resources --> mineSpeed["mineSpeed: float"]
    Resources --> buildSpeed["buildSpeed: float"]
    
    Environment --> envRequired["envRequired: int"]
    Environment --> envEnabled["envEnabled: int"]
    Environment --> envDisabled["envDisabled: int"]
    
    Physical --> canDrown["canDrown: boolean"]
    Physical --> allowLegStep["allowLegStep: boolean"]
    Physical --> hovering["hovering: boolean"]
```

**Key Property Categories:**

| Category | Key Fields | Purpose |
|----------|-----------|---------|
| **Movement** | `speed`, `rotateSpeed`, `accel`, `drag`, `flying` | Controls unit locomotion and maneuverability |
| **Combat** | `health`, `armor`, `weapons`, `range`, `targetAir`, `targetGround` | Defines combat capabilities and targeting |
| **Resources** | `itemCapacity`, `mineTier`, `mineSpeed`, `buildSpeed` | Resource gathering and construction abilities |
| **Environment** | `envRequired`, `envEnabled`, `envDisabled` | Determines valid operating environments |
| **AI** | `aiController`, `controller`, `commands`, `stances` | Behavioral and control configuration |

Sources: [core/src/mindustry/type/UnitType.java:49-276]()

### Movement and Physics Configuration

```mermaid
graph LR
    MovementTypes["Movement Types"]
    
    Ground["Ground Units"]
    Flying["Flying Units"]
    Naval["Naval Units"]
    Legs["Legged Units"]
    Hover["Hover Units"]
    Tank["Tank Units"]
    
    MovementTypes --> Ground
    MovementTypes --> Flying
    MovementTypes --> Naval
    MovementTypes --> Legs
    MovementTypes --> Hover
    MovementTypes --> Tank
    
    Ground --> omniMovement["omniMovement: true<br/>flying: false"]
    Flying --> elevation["flying: true<br/>elevation > 0"]
    Naval --> WaterMovec["@EntityDef: WaterMovec<br/>naval: true"]
    Legs --> Legsc["@EntityDef: Legsc<br/>legCount, legLength"]
    Hover --> ElevationMovec["@EntityDef: ElevationMovec<br/>hovering: true"]
    Tank --> Tankc["@EntityDef: Tankc<br/>omniMovement: false"]
```

**Movement Parameters:**

- **`speed`**: Base movement speed in world units per tick [core/src/mindustry/type/UnitType.java:56]()
- **`boostMultiplier`**: Speed multiplier when boosting (for units with `canBoost = true`) [core/src/mindustry/type/UnitType.java:58]()
- **`rotateSpeed`**: Body rotation speed in degrees per tick [core/src/mindustry/type/UnitType.java:62]()
- **`drag`**: Movement drag as fraction of velocity [core/src/mindustry/type/UnitType.java:66]()
- **`accel`**: Acceleration as fraction of speed [core/src/mindustry/type/UnitType.java:68]()
- **`omniMovement`**: If true, unit can move in any direction regardless of rotation [core/src/mindustry/type/UnitType.java:222]()

Sources: [core/src/mindustry/type/UnitType.java:56-68](), [core/src/mindustry/type/UnitType.java:220-224]()

### Entity Definition Annotations

`UnitTypes` use `@EntityDef` annotations to specify which component interfaces the generated entity class implements. This is handled by the Mindustry annotation processor during compilation.

```java
// Ground mech units
public static @EntityDef({Unitc.class, Mechc.class}) UnitType mace, dagger;

// Flying units
public static @EntityDef({Unitc.class}) UnitType flare, eclipse;

// Naval units
public static @EntityDef({Unitc.class, WaterMovec.class}) UnitType risso, minke;

// Legged units
public static @EntityDef({Unitc.class, Legsc.class}) UnitType corvus, atrax;

// Tank units
public static @EntityDef({Unitc.class, Tankc.class}) UnitType stell, locus;
```

Sources: [core/src/mindustry/content/UnitTypes.java:34-83]()

---

## UnitComp Entity Component

`UnitComp` is the base component that all unit entities inherit. It implements the runtime behavior and state for units.

### Component Structure

```mermaid
graph TB
    UnitComp["UnitComp<br/>(mindustry.entities.comp.UnitComp)"]
    
    Interfaces["Implemented Interfaces"]
    State["Runtime State"]
    Controllers["Control System"]
    Abilities["Ability System"]
    
    UnitComp --> Interfaces
    UnitComp --> State
    UnitComp --> Controllers
    UnitComp --> Abilities
    
    Interfaces --> Healthc
    Interfaces --> Physicsc
    Interfaces --> Statusc
    Interfaces --> Teamc
    Interfaces --> Itemsc
    Interfaces --> Weaponsc
    Interfaces --> Minerc
    Interfaces --> Builderc
    
    State --> elevation["elevation: float"]
    State --> type["type: UnitType"]
    State --> stack["stack: ItemStack"]
    State --> mounts["mounts: WeaponMount[]"]
    
    Controllers --> controller["controller: UnitController"]
    Controllers --> aiController["aiController from UnitType"]
    
    Abilities --> abilities["abilities: Ability[]"]
```

**Component Composition:**

The `@Component(base = true)` annotation indicates this is a foundational component. The `@EntityDef` generates entity classes implementing multiple interfaces:

| Interface | Purpose | Key Methods |
|-----------|---------|-------------|
| `Healthc` | Health and damage | `health()`, `maxHealth()`, `damage()`, `kill()` |
| `Physicsc` | Position and velocity | `x()`, `y()`, `vel()`, `rotation()` |
| `Statusc` | Status effects | `apply()`, `unapply()`, `speedMultiplier()` |
| `Itemsc` | Item carrying | `stack()`, `addItem()`, `canAccept()` |
| `Weaponsc` | Weapon mounting | `mounts()`, `aimX()`, `aimY()` |
| `Minerc` | Resource mining | `mineTile()`, `mining()`, `mineTimer()` |
| `Builderc` | Construction | `buildPlan()`, `isBuilding()`, `activelyBuilding()` |

Sources: [core/src/mindustry/entities/comp/UnitComp.java:36]()

### State Management Fields

- **`elevation`**: Height above ground (0-1), synchronized across network with `@SyncLocal` [core/src/mindustry/entities/comp/UnitComp.java:68]()
- **`controller`**: Current controller (AI, player, or logic) [core/src/mindustry/entities/comp/UnitComp.java:49]()
- **`abilities`**: Array of active abilities (shields, regen fields, etc.) [core/src/mindustry/entities/comp/UnitComp.java:50]()
- **`spawnedByCore`**: Whether this unit was spawned by a core block [core/src/mindustry/entities/comp/UnitComp.java:52]()
- **`mounts`**: Weapon mount array containing aim and reload state [core/src/mindustry/entities/comp/UnitComp.java:46]()

Sources: [core/src/mindustry/entities/comp/UnitComp.java:40-70]()

### Movement Methods

**Core Movement Functions:**

1. **`moveAt(Vec2 vector, float acceleration)`** [core/src/mindustry/entities/comp/UnitComp.java:99-103]()
   - Calculates acceleration delta toward target vector.
   - Limits acceleration by provided parameter and `Time.delta`.

2. **`movePref(Vec2 movement)`** [core/src/mindustry/entities/comp/UnitComp.java:130-136]()
   - Routes to appropriate movement method based on `type.omniMovement`.
   - Omni-movement units use `moveAt()`, while others use `rotateMove()`.

3. **`speed()`** [core/src/mindustry/entities/comp/UnitComp.java:187-191]()
   - Calculates effective speed with all multipliers.
   - Factors in: `strafePenalty`, `boostMultiplier`, and `floorSpeedMultiplier()`.

Sources: [core/src/mindustry/entities/comp/UnitComp.java:99-191]()

---

## Unit Capabilities System

### Flying and Elevation

- **Grounded**: `elevation < 0.001` - Unit is on the ground [core/src/mindustry/entities/comp/UnitComp.java:78-80]()
- **Flying**: `elevation >= 0.09` - Unit is in the air [core/src/mindustry/entities/comp/UnitComp.java:82-84]()

**Key Methods:**
- `updateBoosting(boolean boost)`: Manages elevation transitions based on boost input and terrain (solid tiles) [core/src/mindustry/entities/comp/UnitComp.java:119-123]()
- `canLand()`: Returns true if there is solid, unoccupied ground below [core/src/mindustry/entities/comp/UnitComp.java:174-176]()
- `floorSpeedMultiplier()`: Returns floor-based speed multiplier, or air (1.0) if flying [core/src/mindustry/entities/comp/UnitComp.java:105-108]()

Sources: [core/src/mindustry/entities/comp/UnitComp.java:78-123](), [core/src/mindustry/entities/comp/UnitComp.java:174-176]()

### Mining Capability

Mining logic is configured in `UnitType` and executed via the `Minerc` interface implementation in `UnitComp`.

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `mineTier` | `int` | `-1` | Max ore hardness this unit can mine. -1 disables mining [core/src/mindustry/type/UnitType.java:377]() |
| `mineSpeed` | `float` | `1f` | Mining speed multiplier [core/src/mindustry/type/UnitType.java:379]() |
| `mineRange` | `float` | `70f` | Maximum range for mining tiles [core/src/mindustry/type/UnitType.java:94]() |
| `mineWalls` | `boolean` | `false` | Whether unit can mine wall ores [core/src/mindustry/type/UnitType.java:383]() |

Sources: [core/src/mindustry/type/UnitType.java:94](), [core/src/mindustry/type/UnitType.java:377-383]()

### Building Capability

- **`buildSpeed`**: Multiplier for construction/deconstruction rate. `-1` disables building [core/src/mindustry/type/UnitType.java:121]()
- **`buildRange`**: Maximum distance from unit to build target. Default: `Vars.buildingRange` [core/src/mindustry/type/UnitType.java:96]()
- **`buildBeamOffset`**: Visual offset of build beam from unit front [core/src/mindustry/type/UnitType.java:125]()

Sources: [core/src/mindustry/type/UnitType.java:96-125]()

### Payload Capability

Units with `Payloadc` in their entity definition can pick up and carry blocks or other units.

- **`payloadCapacity`**: Measured in square world units. Maximum pickup size is `√payloadCapacity` [core/src/mindustry/type/UnitType.java:119]()
- **`pickupUnits`**: If false, this payload unit cannot pick up other units [core/src/mindustry/type/UnitType.java:198]()

Sources: [core/src/mindustry/type/UnitType.java:119](), [core/src/mindustry/type/UnitType.java:198]()

---

## Environment Constraints

`UnitType` defines where a unit can function via bitmasks.

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `envRequired` | `int` | `0` | Bitflags that must ALL be present [core/src/mindustry/type/UnitType.java:49]() |
| `envEnabled` | `int` | `Env.terrestrial` | Unit functions if ANY of these flags present [core/src/mindustry/type/UnitType.java:51]() |
| `envDisabled` | `int` | `Env.scorching` | Unit disabled/explodes if ANY flag matches [core/src/mindustry/type/UnitType.java:53]() |

Sources: [core/src/mindustry/type/UnitType.java:49-53]()

---

## Weapon and Ability Integration

### Weapon Mounting

Units store an array of `Weapon` objects in `UnitType.weapons` [core/src/mindustry/type/UnitType.java:287](). When a unit is instantiated, each weapon gets a corresponding `WeaponMount` in the `mounts` array that tracks reload and aim state [core/src/mindustry/entities/comp/UnitComp.java:46]().

### Ability System

Abilities are defined in `UnitType.abilities` [core/src/mindustry/type/UnitType.java:285]() and copied to each unit instance [core/src/mindustry/entities/comp/UnitComp.java:50]().

| Ability | Purpose | Source |
|---------|---------|--------|
| `ShieldRegenFieldAbility` | Regenerates shields for nearby allies | [core/src/mindustry/entities/abilities/ShieldRegenFieldAbility.java]() |
| `RepairFieldAbility` | Heals nearby units | [core/src/mindustry/entities/abilities/RepairFieldAbility.java]() |
| `ForceFieldAbility` | Personal damage-absorbing shield | [core/src/mindustry/entities/abilities/ForceFieldAbility.java]() |
| `UnitSpawnAbility` | Spawns units periodically | [core/src/mindustry/entities/abilities/UnitSpawnAbility.java]() |

---

## Unit Definition Example: Dagger

```java
dagger = new UnitType("dagger"){{
    researchCostMultiplier = 0.5f;
    speed = 0.5f;
    hitSize = 8f;
    health = 150;
    stepSoundVolume = 0.4f;

    weapons.add(new Weapon("large-weapon"){{
        reload = 13f;
        x = 4f;
        y = 2f;
        top = false;
        ejectEffect = Fx.casing1;
        bullet = new BasicBulletType(2.5f, 9){{
            width = 7f;
            height = 9f;
            lifetime = 60f;
        }};
    }});
}};
```

Sources: [core/src/mindustry/content/UnitTypes.java:99-118]()

---


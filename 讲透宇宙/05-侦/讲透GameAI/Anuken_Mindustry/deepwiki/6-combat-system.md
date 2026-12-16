<!-- source: DeepWiki mcp.deepwiki.com · repo Anuken/Mindustry · page 6 Combat System · fetched 2026-11-12 -->

# Combat System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets/bundles/bundle.properties
- core/assets/icons/icons.properties
- core/assets/logicids.dat
- core/src/mindustry/content/Blocks.java
- core/src/mindustry/content/Bullets.java
- core/src/mindustry/content/Fx.java
- core/src/mindustry/content/StatusEffects.java
- core/src/mindustry/content/UnitTypes.java
- core/src/mindustry/entities/Damage.java
- core/src/mindustry/entities/bullet/BulletType.java
- core/src/mindustry/entities/bullet/EmpBulletType.java
- core/src/mindustry/entities/bullet/LiquidBulletType.java
- core/src/mindustry/entities/bullet/MassDriverBolt.java
- core/src/mindustry/entities/comp/BuildingComp.java
- core/src/mindustry/entities/comp/BulletComp.java
- core/src/mindustry/entities/comp/HealthComp.java
- core/src/mindustry/entities/comp/ShieldComp.java
- core/src/mindustry/entities/comp/StatusComp.java
- core/src/mindustry/entities/comp/UnitComp.java
- core/src/mindustry/entities/units/WeaponMount.java
- core/src/mindustry/graphics/Pal.java
- core/src/mindustry/input/DesktopInput.java
- core/src/mindustry/input/InputHandler.java
- core/src/mindustry/input/MobileInput.java
- core/src/mindustry/logic/LAccess.java
- core/src/mindustry/type/StatusEffect.java
- core/src/mindustry/type/UnitType.java
- core/src/mindustry/type/Weapon.java
- core/src/mindustry/type/weapons/PointDefenseWeapon.java
- core/src/mindustry/type/weapons/RepairBeamWeapon.java
- core/src/mindustry/world/Block.java
- core/src/mindustry/world/blocks/defense/turrets/PointDefenseTurret.java
- core/src/mindustry/world/blocks/defense/turrets/ReloadTurret.java
- core/src/mindustry/world/blocks/defense/turrets/TractorBeamTurret.java
- core/src/mindustry/world/blocks/defense/turrets/Turret.java
- core/src/mindustry/world/blocks/units/RepairTurret.java
- core/src/mindustry/world/meta/Stat.java
- core/src/mindustry/world/meta/StatUnit.java
- gradle.properties

</details>



This document provides a high-level overview of Mindustry's combat mechanics, including projectile lifecycles, damage calculations, and weapon implementations. The combat system is built on an Entity-Component System (ECS) architecture, separating static definitions (types) from runtime instances (entities).

## Overview

Combat in Mindustry is driven by the interaction between **Weapons** (attached to Units or Turrets), **Bullets** (the projectiles fired), and the **Damage** utility (which handles the math of destruction).

Sources:
[core/src/mindustry/entities/bullet/BulletType.java:29-50]()
[core/src/mindustry/type/Weapon.java:1-30]()
[core/src/mindustry/entities/Damage.java:1-20]()

## Core Systems

### 1. Bullet and Projectile System
The bullet system manages the lifecycle of every projectile in the game. It is split into static definitions (`BulletType`) and dynamic entities (`BulletComp`).

*   **BulletType**: Defines properties like `damage`, `speed`, `lifetime`, and visual effects. It serves as a template for bullets. [core/src/mindustry/entities/bullet/BulletType.java:32-155]()
*   **Bullet Entity**: The runtime instance (`Bullet` class generated from `BulletComp`) that tracks position, velocity, and the `owner` (the entity that fired it). [core/src/mindustry/entities/comp/BulletComp.java:1-50]()

For details on projectile lifecycles, collision detection, and fragmentation, see **[Bullet and Projectile System](#6.1)**.

### 2. Damage System
The damage system is a centralized utility for calculating how health is subtracted from entities. It accounts for complex mechanics like armor, elemental resistances, and area-of-effect (AoE) logic.

*   **Armor Calculation**: Incoming damage is reduced by the target's `armor` value. [core/src/mindustry/entities/Damage.java:455-465]()
*   **Splash Damage**: Handled via `Damage.damage(...)`, which applies force and health reduction in a radius. [core/src/mindustry/entities/Damage.java:135-150]()
*   **Status Effects**: Combat often applies `StatusEffect` instances (like `burning` or `freezing`) which modify unit stats over time. [core/src/mindustry/type/StatusEffect.java:1-30]()

For details on armor math, splash damage, and heal suppression, see **[Damage System](#6.2)**.

### 3. Turrets and Weapons
Weapons are the "emitters" of bullets. They are implemented differently depending on whether they are mounted on a unit or part of a world block.

*   **Turrets**: Blocks that extend `Turret` (or `ItemTurret`, `LiquidTurret`). They manage ammunition (items/liquids/power) and targeting AI. [core/src/mindustry/world/blocks/defense/turrets/Turret.java:36-100]()
*   **Unit Weapons**: Defined in the `Weapon` class and managed via `WeaponMount` on units. These allow units to have multiple independent firing points. [core/src/mindustry/type/Weapon.java:30-80]()

For details on targeting logic, shoot patterns, and ammunition systems, see **[Turrets and Weapons](#6.3)**.

## Combat Architecture

The following diagram illustrates the relationship between the static content definitions (Content Space) and the live game entities (Entity Space).

### Combat Entity Mapping
"This diagram bridges static Type definitions with runtime Entity instances."

```mermaid
graph TD
    subgraph "Content Space (Static Definitions)"
        UT["UnitType"]
        BT["BulletType"]
        W["Weapon"]
        T["Turret (Block)"]
    end

    subgraph "Entity Space (Runtime Instances)"
        UE["Unit (UnitComp)"]
        BE["Bullet (BulletComp)"]
        WM["WeaponMount"]
        BC["Building (BuildingComp)"]
    end

    UT -- "defines" --> UE
    T -- "defines" --> BC
    W -- "defines" --> WM
    BT -- "defines" --> BE

    UE -- "has" --> WM
    WM -- "creates" --> BE
    BC -- "creates" --> BE
    BE -- "applies" --> D["Damage.java"]
    D -- "modifies" --> UE
    D -- "modifies" --> BC
```

Sources:
[core/src/mindustry/type/UnitType.java:43-100]()
[core/src/mindustry/entities/comp/UnitComp.java:36-50]()
[core/src/mindustry/world/blocks/defense/turrets/Turret.java:157-170]()
[core/src/mindustry/entities/comp/BuildingComp.java:54-70]()

### Damage Application Flow
"This diagram shows how the Damage utility mediates interactions between Bullets and Targets."

```mermaid
sequenceDiagram
    participant B as Bullet (BulletComp)
    participant D as Damage.java
    participant T as Target (Healthc)
    
    B->>B: update() position
    B->>D: collideLine() / damage()
    Note over D: applyArmor(damage, target.armor)
    D->>T: damage(calculatedDamage)
    T->>T: health -= calculatedDamage
    Note over T: handle healSuppression
    alt isDead
        T->>T: kill()
    end
```

Sources:
[core/src/mindustry/entities/comp/BulletComp.java:100-140]()
[core/src/mindustry/entities/Damage.java:135-180]()
[core/src/mindustry/entities/comp/HealthComp.java:1-50]()

## Combat Attributes Table

Common attributes found across combat entities that dictate their performance:

| Attribute | Entity Type | File Reference |
| :--- | :--- | :--- |
| `health` | Units/Buildings | [core/src/mindustry/entities/comp/HealthComp.java:15]() |
| `armor` | Units/Buildings | [core/src/mindustry/entities/comp/UnitComp.java:41]() |
| `damage` | BulletType | [core/src/mindustry/entities/bullet/BulletType.java:41]() |
| `reload` | Weapon/Turret | [core/src/mindustry/type/Weapon.java:49]() |
| `inaccuracy` | Weapon/Turret | [core/src/mindustry/world/blocks/defense/turrets/Turret.java:58]() |
| `pierce` | BulletType | [core/src/mindustry/entities/bullet/BulletType.java:53]() |

Sources:
[core/src/mindustry/entities/bullet/BulletType.java:40-60]()
[core/src/mindustry/type/Weapon.java:40-60]()
[core/src/mindustry/world/blocks/defense/turrets/Turret.java:40-65]()

---


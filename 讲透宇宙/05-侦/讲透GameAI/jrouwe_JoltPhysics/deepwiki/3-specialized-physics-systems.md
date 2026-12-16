<!-- source: DeepWiki mcp.deepwiki.com · repo jrouwe/JoltPhysics · page 3 Specialized Physics Systems · fetched 2026-11-12 -->

# Specialized Physics Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Jolt/Physics/Character/Character.cpp
- Jolt/Physics/Character/Character.h
- Jolt/Physics/Character/CharacterBase.cpp
- Jolt/Physics/Character/CharacterBase.h
- Jolt/Physics/Character/CharacterVirtual.cpp
- Jolt/Physics/Character/CharacterVirtual.h
- Jolt/Physics/SoftBody/SoftBodyMotionProperties.cpp
- Jolt/Physics/SoftBody/SoftBodyMotionProperties.h
- Jolt/Physics/SoftBody/SoftBodySharedSettings.cpp
- Jolt/Physics/SoftBody/SoftBodySharedSettings.h
- Jolt/Physics/Vehicle/MotorcycleController.cpp
- Jolt/Physics/Vehicle/MotorcycleController.h
- Jolt/Physics/Vehicle/VehicleConstraint.cpp
- Jolt/Physics/Vehicle/VehicleConstraint.h
- Jolt/Physics/Vehicle/Wheel.cpp
- Jolt/Physics/Vehicle/Wheel.h
- Samples/Tests/Character/CharacterBaseTest.cpp
- Samples/Tests/Character/CharacterBaseTest.h
- Samples/Tests/Character/CharacterTest.cpp
- Samples/Tests/Character/CharacterTest.h
- Samples/Tests/Character/CharacterVirtualTest.cpp
- Samples/Tests/Character/CharacterVirtualTest.h
- Samples/Tests/SoftBody/SoftBodyBendConstraintTest.cpp
- Samples/Tests/SoftBody/SoftBodyBendConstraintTest.h
- Samples/Tests/SoftBody/SoftBodyLRAConstraintTest.cpp
- Samples/Tests/SoftBody/SoftBodyLRAConstraintTest.h
- Samples/Tests/SoftBody/SoftBodySkinnedConstraintTest.cpp
- Samples/Tests/SoftBody/SoftBodySkinnedConstraintTest.h
- Samples/Tests/Vehicle/MotorcycleTest.cpp
- Samples/Tests/Vehicle/MotorcycleTest.h
- Samples/Tests/Vehicle/TankTest.cpp
- Samples/Tests/Vehicle/TankTest.h
- Samples/Tests/Vehicle/VehicleConstraintTest.cpp
- Samples/Tests/Vehicle/VehicleConstraintTest.h
- Samples/Tests/Vehicle/VehicleSixDOFTest.cpp
- Samples/Utils/SoftBodyCreator.cpp
- Samples/Utils/SoftBodyCreator.h
- UnitTests/Physics/CharacterVirtualTests.cpp

</details>



This section covers three optional high-level subsystems layered on top of the core physics engine: character controllers, soft body physics, and vehicle physics. Each operates through the standard `PhysicsSystem` API but adds significant domain-specific logic above the rigid body simulation layer.

For the foundational rigid body concepts these systems depend on, see [Core Architecture](#2). For setup and registration details, see [Setup and Initialization](#4.1).

---

## Overview

The three specialized subsystems are self-contained packages that can be included or omitted depending on application needs. None of them are required for basic rigid body simulation. They are located in dedicated subdirectories of `Jolt/Physics/`:

| Subsystem | Directory | Core Classes |
|---|---|---|
| Character Controllers | `Jolt/Physics/Character/` | `CharacterBase`, `Character`, `CharacterVirtual` |
| Soft Body Physics | `Jolt/Physics/SoftBody/` | `SoftBodySharedSettings`, `SoftBodyMotionProperties` |
| Vehicle Physics | `Jolt/Physics/Vehicle/` | `VehicleConstraint`, `VehicleController` subclasses |

All three subsystems ultimately interact with `PhysicsSystem` through the same `BodyInterface`, `NarrowPhaseQuery`, and `ConstraintManager` interfaces used by any other application code.

**Subsystem integration diagram**

```mermaid
graph TD
    subgraph Core["Core_PhysicsSystem"]
        PS["PhysicsSystem"]
        BI["BodyInterface"]
        NP["NarrowPhaseQuery"]
        CM["ConstraintManager"]
        SL["PhysicsStepListener"]
    end

    subgraph CharacterSubsystem["Character_Subsystem"]
        CB["CharacterBase"]
        C["Character"]
        CV["CharacterVirtual"]
        CCL["CharacterContactListener"]
    end

    subgraph SoftBodySubsystem["SoftBody_Subsystem"]
        SBSS["SoftBodySharedSettings"]
        SBMP["SoftBodyMotionProperties"]
        SBCS["SoftBodyCreationSettings"]
    end

    subgraph VehicleSubsystem["Vehicle_Subsystem"]
        VC["VehicleConstraint"]
        VCtrl["VehicleController"]
        W["Wheel"]
        VCT["VehicleCollisionTester"]
    end

    C -- "CreateBody/AddBody" --> BI
    CV -- "CollideShape/CastShape" --> NP
    CV -- "CreateBody_InnerBody" --> BI
    SBMP -- "EBodyType::SoftBody" --> BI
    VC -- "AddConstraint" --> CM
    VC -- "AddStepListener" --> SL
    SL -- "OnStep" --> PS
    BI -- "Management" --> PS
    NP -- "Queries" --> PS
    CM -- "Solving" --> PS

    CB -- "BaseClass" --> C
    CB -- "BaseClass" --> CV
    CV -- "Callbacks" --> CCL
    VC -- "Logic" --> VCtrl
    VC -- "Data" --> W
    VC -- "Collision" --> VCT
    SBCS -- "Init" --> SBMP
    SBSS -- "Definition" --> SBMP
```
Sources: [Jolt/Physics/Character/CharacterBase.h:20-60](), [Jolt/Physics/Character/Character.h:31-47](), [Jolt/Physics/Character/CharacterVirtual.h:117-135](), [Jolt/Physics/SoftBody/SoftBodyMotionProperties.h:34-50](), [Jolt/Physics/Vehicle/VehicleConstraint.h:65-104]()

---

## Character Controllers

Character controllers provide movement, ground detection, slope limiting, and contact callbacks for player or NPC avatars. Two concrete implementations exist, sharing a common base class `CharacterBase`.

**Character class hierarchy**

```mermaid
classDiagram
    class CharacterBaseSettings {
        +RefConst_Shape mShape
        +Vec3 mUp
        +float mMaxSlopeAngle
        +Plane mSupportingVolume
    }
    class CharacterBase {
        +GetGroundState() EGroundState
        +GetGroundNormal() Vec3
        +GetGroundVelocity() Vec3
        +GetGroundBodyID() BodyID
        +IsSlopeTooSteep(Vec3) bool
        +SetShape(Shape)
        #mSystem PhysicsSystem
        #mShape RefConst_Shape
    }
    class CharacterSettings {
        +ObjectLayer mLayer
        +float mMass
        +float mFriction
        +float mGravityFactor
    }
    class Character {
        +AddToPhysicsSystem(EActivation)
        +RemoveFromPhysicsSystem()
        +PostSimulation(float)
        +CheckCollision()
        +mBodyID BodyID
    }
    class CharacterVirtualSettings {
        +CharacterID mID
        +float mMass
        +float mMaxStrength
        +float mCharacterPadding
        +float mPenetrationRecoverySpeed
        +float mPredictiveContactDistance
        +RefConst_Shape mInnerBodyShape
    }
    class CharacterVirtual {
        +Update(float, Vec3, ...)
        +ExtendedUpdate(float, Vec3, ExtendedUpdateSettings, ...)
        +WalkStairs(float, Vec3, ...)
        +StickToFloor(Vec3, ...)
        +CheckCollision(RVec3, Quat, ...)
        +SetListener(CharacterContactListener)
        +GetActiveContacts() Array_Contact
        +mPosition RVec3
        +mLinearVelocity Vec3
    }

    CharacterBaseSettings <|-- CharacterSettings
    CharacterBaseSettings <|-- CharacterVirtualSettings
    CharacterBase <|-- Character
    CharacterBase <|-- CharacterVirtual
    CharacterSettings --> Character
    CharacterVirtualSettings --> CharacterVirtual
```
Sources: [Jolt/Physics/Character/CharacterBase.h:20-60](), [Jolt/Physics/Character/Character.h:20-80](), [Jolt/Physics/Character/CharacterVirtual.h:23-219]()

### Character vs CharacterVirtual

| Aspect | `Character` | `CharacterVirtual` |
|---|---|---|
| **Body in simulation** | Dynamic `BodyID` added to `PhysicsSystem` [Jolt/Physics/Character/Character.cpp:36-47]() | Not added to broad phase; optional inner `Kinematic` body [Jolt/Physics/Character/CharacterVirtual.cpp:143-158]() |
| **Movement** | Physics solver moves the body; state read in `PostSimulation` [Jolt/Physics/Character/Character.cpp:129-143]() | App calls `Update()` / `ExtendedUpdate()` to move via shape casts [Jolt/Physics/Character/CharacterVirtual.cpp:378-435]() |
| **Contact callbacks** | Standard `ContactListener` on `PhysicsSystem` | Separate `CharacterContactListener` [Jolt/Physics/Character/CharacterVirtual.h:94-118]() |
| **Character-vs-character** | Not supported directly | Via `CharacterVsCharacterCollision` interface [Jolt/Physics/Character/CharacterVirtual.cpp:28-109]() |

`CharacterVirtual` handles predictive contacts via `mPredictiveContactDistance` to avoid getting stuck in geometry [Jolt/Physics/Character/CharacterVirtual.h:47](). It can uniquely identify contacts using `CharacterContactKey` which stores either a `BodyID` or a `CharacterID` [Jolt/Physics/Character/CharacterVirtual.h:85-126]().

For details, see [Character Controllers](#3.1).

---

## Soft Body Physics

Soft bodies are particles connected by constraints, simulated with Extended Position-Based Dynamics (XPBD) [Jolt/Physics/SoftBody/SoftBodyMotionProperties.h:32-33](). They are integrated into the `PhysicsSystem` using `SoftBodyMotionProperties` [Jolt/Physics/SoftBody/SoftBodyMotionProperties.cpp:59-105]().

**Soft body data model**

```mermaid
graph TD
    subgraph SharedData["SoftBodySharedSettings"]
        V["mVertices: Array_Vertex"]
        F["mFaces: Array_Face"]
        E["mEdgeConstraints: Array_Edge"]
        DB["mDihedralBendConstraints: Array_DihedralBend"]
        VO["mVolumeConstraints: Array_Volume"]
        SK["mSkinnedConstraints: Array_Skinned"]
        LRA["mLRAConstraints: Array_LRA"]
    end

    subgraph Runtime["SoftBodyMotionProperties"]
        MV["mVertices: Array_SoftBodyVertex"]
        RS2["mRodStates: Array_RodState"]
        SK2["mSkinState: Array_SkinState"]
        LB["mLocalBounds: AABox"]
    end

    SharedData -- "Reference" --> Runtime
```
Sources: [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:15-107](), [Jolt/Physics/SoftBody/SoftBodyMotionProperties.h:34-120]()

### Key Design Points

- `SoftBodySharedSettings` stores the immutable topology (faces, edges, rods) and can be shared across multiple bodies [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:13-16]().
- `SoftBodyMotionProperties` holds per-instance simulation state like vertex positions, velocities, and rod rotations [Jolt/Physics/SoftBody/SoftBodyMotionProperties.h:55-66]().
- `SoftBodySharedSettings::Optimize()` reorders constraints to allow for parallel execution during the solver phase [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:92-93]().
- Collision detection uses `DetermineCollidingShapes` to find rigid bodies in the world and collect their leaf shapes for vertex interaction [Jolt/Physics/SoftBody/SoftBodyMotionProperties.cpp:120-188]().

For details, see [Soft Body Physics](#3.2).

---

## Vehicle Physics

The vehicle system drives a rigid body representing the chassis using a `VehicleConstraint`. This constraint implements `PhysicsStepListener` to update suspension and tire forces every simulation step [Jolt/Physics/Vehicle/VehicleConstraint.h:65-66]().

**Vehicle controller architecture**

```mermaid
graph TD
    VC["VehicleConstraint"]
    VCS["VehicleConstraintSettings"]
    VCTRL["VehicleController"]
    W["Wheel"]
    VCT["VehicleCollisionTester"]

    VCS -- "ConstructController" --> VCTRL
    VC -- "PreCollide" --> VCTRL
    VC -- "mWheels" --> W
    VC -- "mVehicleCollisionTester" --> VCT
    VCTRL -- "SolveConstraints" --> VC
```
Sources: [Jolt/Physics/Vehicle/VehicleConstraint.cpp:78-104](), [Jolt/Physics/Vehicle/VehicleConstraint.h:23-41]()

### Controller Variants

- `WheeledVehicleController`: Standard cars with engine torque curves, transmissions, and differentials [Jolt/Physics/Vehicle/VehicleConstraint.h:36]().
- `TrackedVehicleController`: For tanks, managing track angular velocity and steering ratios.
- `MotorcycleController`: Two-wheeled vehicles utilizing lean spring mechanics [Jolt/Physics/Vehicle/MotorcycleController.h:18-25]().

### Wheel Ground Testing

Ground contact is detected via a `VehicleCollisionTester` [Jolt/Physics/Vehicle/VehicleConstraint.h:80](). The constraint calculates suspension length and applies impulses to the chassis based on tire friction models. Friction can be customized using a `CombineFunction` callback [Jolt/Physics/Vehicle/VehicleConstraint.h:85-89]().

For details, see [Vehicle Physics](#3.3).

Sources: [Jolt/Physics/Vehicle/VehicleConstraint.cpp:195-210](), [Jolt/Physics/Vehicle/VehicleConstraint.h:116-125]()

---


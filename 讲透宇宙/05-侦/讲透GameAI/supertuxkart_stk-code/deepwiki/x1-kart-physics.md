<!-- source: DeepWiki mcp.deepwiki.com · repo supertuxkart/stk-code · extra page Kart Physics · fetched 2026-11-12 -->

# Kart Physics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/stk_config.xml
- src/config/stk_config.cpp
- src/config/stk_config.hpp
- src/karts/abstract_kart.cpp
- src/karts/abstract_kart.hpp
- src/karts/kart.cpp
- src/karts/kart.hpp
- src/karts/kart_model.cpp
- src/karts/kart_model.hpp
- src/karts/kart_properties.cpp
- src/karts/kart_properties.hpp

</details>



This document describes the physics system used for karts in SuperTuxKart. It covers the core physics behavior, focusing on how the kart's movement, steering, acceleration, suspension and other physical aspects are implemented. For information about visual effects related to karts, see [Kart Visual Effects](#3.1.2). For details about the AI controlling the karts, see [AI System](#3.5).

## Overview of the Kart Physics System

The kart physics system in SuperTuxKart is built on top of the Bullet Physics engine. Each kart has a physical representation that interacts with the game world through forces, collisions, and constraints. The system balances realistic physics with fun, arcade-style gameplay to provide an enjoyable racing experience.

```mermaid
flowchart TD
    subgraph "Kart Physics Components"
        Chassis["Chassis Physics"] --> Wheels["Wheel Physics"]
        Chassis --> Suspension["Suspension System"]
        Wheels --> Forces["Force Application"]
        Forces --> EnginePower["Engine Power"]
        Forces --> Braking["Braking Force"]
        Forces --> Steering["Steering Control"]
        
        Chassis --> CollisionHandling["Collision Handling"]
        CollisionHandling --> TerrainCollision["Terrain Collision"]
        CollisionHandling --> KartCollision["Kart Collision"]
        CollisionHandling --> ItemCollision["Item Collision"]
        
        SpecialBehaviors["Special Behaviors"] --> Skidding["Skidding System"]
        SpecialBehaviors --> Flying["Flying Mode"]
        SpecialBehaviors --> Jumping["Jumping Physics"]
    end
```

Sources: [src/karts/kart.cpp:652-797](). [src/karts/kart.hpp:283-295]().

## Kart Class Hierarchy

The kart physics system is implemented through a hierarchy of classes that handle different aspects of kart behavior.

```mermaid
classDiagram
    class Moveable {
        +getXYZ()
        +getRotation()
        +setXYZ()
        +updateGraphics()
    }
    
    class AbstractKart {
        +getKartWidth()
        +getKartHeight()
        +getKartLength()
        +reset()
        +createPhysics()
    }
    
    class Kart {
        -m_vehicle: btKart
        -m_kart_chassis: btCompoundShape
        -m_max_speed: MaxSpeed
        -m_skidding: Skidding
        -m_terrain_info: TerrainInfo
        -m_controller: Controller
        +updatePhysics()
        +applyEngineForce()
        +getMaxSteerAngle()
        +finishedRace()
    }
    
    class btKart {
        +updateVehicle()
        +updateFriction()
        +getWheelInfo()
    }
    
    class KartProperties {
        +getMass()
        +getWheelBase()
        +getEngineMaxSpeed()
        +getEnginePower()
        +getTurnRadius()
    }
    
    Moveable <|-- AbstractKart
    AbstractKart <|-- Kart
    Kart --> btKart : uses
    Kart --> KartProperties : uses
```

Sources: [src/karts/abstract_kart.hpp:55-70](). [src/karts/kart.hpp:61-72]().

## Physical Representation

Each kart is represented in the physics world by a rigid body with a compound collision shape. The collision shape is a beveled box that approximates the kart's dimensions, with wheels attached via raycast vehicle implementation.

### Chassis and Collision Shape

The kart's chassis is created as a beveled box to better approximate the shape of the kart and improve collision behavior. The beveling helps prevent the kart from getting stuck on edges and corners of the track.

```mermaid
graph TD
    subgraph "Kart Collision Shape Construction"
        A["Create Convex Hull"]
        B["Add Box Vertices"]
        C["Add Beveled Points"]
        D["Create Compound Shape"]
        E["Shift Center of Gravity"]
        F["Set Mass and Inertia"]
        G["Complete Physics Body"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
        F --> G
    end
```

Sources: [src/karts/kart.cpp:659-742]().

The key parts of the collision shape creation:

1. A convex hull shape is created with beveled edges
2. The center of gravity is shifted downward to improve stability
3. The mass and inertia are set based on the kart's properties
4. Angular factors are applied to help keep the kart upright

### Wheel Configuration

Each kart has four wheels that are simulated using raycasts. The wheels handle contact with the ground, providing friction and suspension forces.

```mermaid
graph LR
    subgraph "Wheel Physics Setup"
        A["Define Wheel Positions"] --> B["Create Wheel Raycasters"]
        B --> C["Setup Wheel Properties"]
        C --> D["Set Suspension Parameters"]
        D --> E["Set Friction Parameters"]
        E --> F["Set Roll Influence"]
    end
```

Sources: [src/karts/kart.cpp:770-795]().

Key wheel parameters include:
- Suspension rest length
- Suspension stiffness
- Damping (compression and relaxation)
- Friction slip
- Roll influence (affects stability during turns)

## Physics Simulation

### Engine and Speed Management

The kart's speed is controlled by the `MaxSpeed` class, which manages various factors that can affect the kart's maximum speed, such as terrain effects, nitro boosts, and slowdowns.

The engine applies force to the rear wheels based on the throttle input and engine power. The actual force is calculated taking into account the current speed, terrain, and other factors.

```mermaid
flowchart TD
    Input["Throttle Input"] --> EnginePower["Engine Power Calculation"]
    EnginePower --> WheelForce["Force Applied to Wheels"]
    
    MaxSpeed["MaxSpeed Manager"] --> SpeedLimits["Determine Speed Limits"]
    
    Terrain["Terrain Info"] --> Friction["Terrain Friction"]
    Friction --> WheelForce
    
    SpeedLimits --> ActualSpeed["Actual Maximum Speed"]
    WheelForce --> Acceleration["Acceleration"]
    Acceleration --> CurrentSpeed["Current Speed"]
    
    CurrentSpeed --> SpeedCheck{"> Max Speed?"}
    SpeedCheck -- Yes --> LimitSpeed["Limit Applied Speed"]
    SpeedCheck -- No --> ContinueAccel["Continue Acceleration"]
```

Sources: [src/karts/kart.cpp:288-291](). [src/karts/max_speed.cpp]().

The `updateSpeed()` function calculates the current speed based on the kart's linear velocity:

```
void Kart::updateSpeed()
{
    m_speed = getVehicle()->getRigidBody()->getLinearVelocity().length();
}
```

### Steering System

The steering system is responsible for turning the kart. The maximum steering angle depends on the kart's speed to simulate more realistic turning behavior - at higher speeds, the steering is less responsive to prevent sharp turns that would be unrealistic and could cause the kart to roll over.

```mermaid
graph TD
    subgraph "Steering System"
        A["Input Steering Angle"]
        B["Get Max Steering Angle Based on Speed"]
        C["Apply Steering to Front Wheels"]
        D["Physical Turn Response"]
        E["Visual Turn Animation"]
        
        A --> B
        B --> C
        C --> D
        D --> E
    end
```

Sources: [src/karts/kart.cpp:909-922](). [src/karts/kart.hpp:389-391]().

The relationship between speed and steering angle is defined by an interpolation array in the kart properties. The `getMaxSteerAngle()` function calculates the appropriate steering angle based on the current speed.

### Skidding System

The skidding system allows karts to drift around corners, which is a key gameplay mechanic. When skidding, the kart's visual orientation differs from its physical direction of travel, and the player can gain speed boosts by skidding for extended periods.

```mermaid
flowchart TD
    SkidInput["Skid Button Input"] --> StartSkid["Start Skidding"]
    StartSkid --> SkidState["Skidding State Active"]
    
    SkidState --> VisualSkid["Visual Skid Angle"]
    SkidState --> PhysicalDirection["Physical Travel Direction"]
    
    SkidDuration["Skid Duration"] --> BoostCheck{"Long Enough for Boost?"}
    BoostCheck -- Yes --> SkidBoost["Apply Speed Boost"]
    BoostCheck -- No --> ContinueSkid["Continue Skidding"]
    
    ReleaseSkid["Release Skid Button"] --> EndSkid["End Skidding"]
    EndSkid --> ResetVisual["Reset Visual Alignment"]
```

Sources: [src/karts/kart.hpp:395-398](). [data/stk_config.xml:515-522]().

The skidding parameters are defined in the `stk_config.xml` file:

```xml
<skid increase="1.05" decrease="0.95" max="2.5" time-till-max="0.5"
    visual="1.25" visual-time="0.7" revert-visual-time="0.7"
    min-speed="10"  time-till-bonus="1.0 3.0"
    bonus-speed="4.5 6.5" bonus-time="3.0 4.0"
    bonus-force="250 350"
    physical-jump-time="0" graphical-jump-time="0.4"
    post-skid-rotate-factor="1"
    reduce-turn-min="0.2" reduce-turn-max="0.8"/>
```

## Collision Physics

### Terrain Collision

The kart interacts with the terrain through its wheels. The `TerrainInfo` class keeps track of the current terrain properties, such as friction and surface normal. This information is used to adjust the kart's behavior based on the surface type.

```mermaid
graph TD
    subgraph "Terrain Interaction"
        A["Raycast from Wheels"]
        B["Detect Terrain Material"]
        C["Get Terrain Properties"]
        D["Apply Terrain Effects"]
        E["Adjust Friction"]
        F["Play Surface Sounds"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        D --> F
    end
```

Sources: [src/karts/kart.cpp:284-286](). [src/karts/kart.hpp:112-116]().

### Kart-to-Kart Collision

When karts collide with each other, the physics engine handles the basic collision response. Additionally, the game applies custom impulses to make the collisions feel more arcade-like and to prevent karts from getting stuck together.

```mermaid
flowchart TD
    KartCollision["Kart-to-Kart Collision Detected"] --> BasicResponse["Basic Physics Response"]
    BasicResponse --> CustomImpulse["Apply Custom Impulse"]
    CustomImpulse --> Direction["Determine Impulse Direction"]
    Direction --> Force["Calculate Impulse Force"]
    Force --> Application["Apply Impulse to Both Karts"]
    Application --> Effects["Play Collision Effects"]
```

Sources: [src/karts/kart.cpp:866-870](). [data/stk_config.xml:478-481]().

Collision parameters from `stk_config.xml`:

```xml
<collision impulse-type="normal"
           impulse="3000" impulse-time="0.1" terrain-impulse="160"
           restitution="0:1.0 5:1.0 20:0.2" bevel-factor="0.5 0.0 0.3"
           physical-wheel-position="0" />
```

## Special Physical Behaviors

### Flying and Jumping

Karts can fly or jump in certain situations, such as when using specific powerups or driving over ramps. During these states, the physics behavior is modified:

```mermaid
graph TD
    subgraph "Flying/Jumping Physics"
        A["Enter Flying State"]
        B["Disable Normal Ground Physics"]
        C["Apply Gravity with Modified Values"]
        D["Check Distance to Ground"]
        E["Landing Detection"]
        F["Resume Normal Physics"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
    end
```

Sources: [src/karts/kart.cpp:803-821](). [src/karts/kart.hpp:181]().

### Weight and Mass System

The kart's weight affects its physics behavior, including acceleration, top speed, and collision response. The weight can be modified by attachments (e.g., an anvil increases weight).

```mermaid
flowchart LR
    BaseWeight["Base Kart Mass"] --> ActualWeight["Actual Kart Weight"]
    Attachments["Attachment Weight Adjustment"] --> ActualWeight
    ActualWeight --> PhysicsProperties["Update Physics Properties"]
    PhysicsProperties --> InertiaValues["Recalculate Inertia"]
    InertiaValues --> BodyProperties["Update Body Mass Properties"]
```

Sources: [src/karts/kart.cpp:873-888](). [src/karts/kart.hpp:241-243]().

## Kart Properties Configuration

Kart physics behavior is highly configurable through the `KartProperties` class, which loads settings from XML files. Different kart types (light, medium, heavy) have different physics properties.

The main properties affecting physics include:

| Property | Description | Effect on Physics |
|----------|-------------|------------------|
| Mass | Weight of the kart | Affects acceleration and collision response |
| Engine Power | Power of the kart's engine | Determines acceleration rate |
| Max Speed | Maximum speed the kart can reach | Caps the kart's velocity |
| Turn Radius | How sharply the kart can turn | Controls steering responsiveness |
| Wheel Base | Distance between front and rear wheels | Affects turning behavior |
| Suspension | Suspension parameters | Controls how the kart handles bumps |
| Friction | Friction coefficient | Affects grip on the track |
| Restitution | Bounciness in collisions | Controls bounce-back from collisions |

Sources: [src/karts/kart_properties.hpp:59-60](). [src/karts/kart_properties.cpp:73-118](). [data/stk_config.xml:282-425]().

## Integration with Game Systems

The kart physics system interacts with several other systems in the game:

```mermaid
flowchart TD
    KartPhysics["Kart Physics System"] --> Controller["Controller System"]
    KartPhysics --> Items["Item System"]
    KartPhysics --> Track["Track System"]
    KartPhysics --> Graphics["Graphics System"]
    
    Controller --> Input["Player Input"]
    Controller --> AI["AI Control"]
    
    Items --> Powerups["Powerup Effects"]
    Items --> Attachments["Attachment Effects"]
    
    Track --> Terrain["Terrain Effects"]
    Track --> Driveline["Driveline Guidance"]
    
    Graphics --> Animation["Kart Animation"]
    Graphics --> Effects["Visual Effects"]
```

Sources: [src/karts/kart.cpp:19-90](). [src/karts/abstract_kart.hpp:109-475]().

## Physics Configuration and Defaults

The default physics parameters are defined in `stk_config.xml` and can be overridden by kart-specific properties. The `STKConfig` class loads these defaults and makes them available throughout the game.

```mermaid
graph TD
    subgraph "Physics Configuration Flow"
        A["Load STK Config"]
        B["Load Default Kart Properties"]
        C["Load Specific Kart Properties"]
        D["Override Defaults with Specifics"]
        E["Apply Handicap Adjustments"]
        F["Final Kart Physics Behavior"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
    end
```

Sources: [src/config/stk_config.cpp:97-198](). [data/stk_config.xml:105-153]().

Some key global physics settings from `stk_config.xml`:

```xml
<physics smooth-normals="true"
         smooth-angle-limit="0.65"
         fps="120"
         default-track-friction="0.5"
         default-moveable-friction="0.5"
         solver-iterations="4"
         solver-split-impulse="true"
         solver-split-impulse-threshold="-0.00001"
         solver-mode=""/>
```

## Time and Ticks

The physics system runs at a fixed rate defined by the `m_physics_fps` parameter in `STKConfig`. The time step is used to ensure consistent physics behavior regardless of the frame rate.

Functions to convert between time and ticks:

```cpp
// Converts a tick value (in physics time step size) into seconds.
float ticks2Time(int ticks) { return float(ticks)/m_physics_fps; }

// Converts a time value into ticks (of physics time steps).
int time2Ticks(float t) { return int(t * m_physics_fps);  }
```

Sources: [src/config/stk_config.hpp:313-318](). [data/stk_config.xml:147]().

---


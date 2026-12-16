<!-- source: DeepWiki mcp.deepwiki.com · repo supertuxkart/stk-code · extra page Track Objects · fetched 2026-11-12 -->

# Track Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/physics/physical_object.cpp
- src/physics/physical_object.hpp
- src/physics/physics.cpp
- src/scriptengine/aswrappedcall.hpp
- src/scriptengine/script_audio.cpp
- src/scriptengine/script_challenges.cpp
- src/scriptengine/script_engine.cpp
- src/scriptengine/script_engine.hpp
- src/scriptengine/script_gui.cpp
- src/scriptengine/script_kart.cpp
- src/scriptengine/script_kart.hpp
- src/scriptengine/script_physics.cpp
- src/scriptengine/script_physics.hpp
- src/scriptengine/script_track.cpp
- src/scriptengine/script_track.hpp
- src/scriptengine/script_utils.cpp
- src/scriptengine/scriptvec3.cpp
- src/scriptengine/scriptvec3.hpp
- src/tracks/quad.cpp
- src/tracks/quad.hpp
- src/tracks/track.cpp
- src/tracks/track.hpp
- src/tracks/track_object.cpp
- src/tracks/track_object.hpp
- src/tracks/track_object_manager.cpp
- src/tracks/track_object_manager.hpp
- src/tracks/track_object_presentation.cpp
- src/tracks/track_object_presentation.hpp

</details>



Track objects are a fundamental component of the SuperTuxKart track system, representing all interactive and decorative elements placed on a track. This document explains how track objects are structured, managed, and interacted with in the game code.

For information about the broader track system, see [Track System](#3.3). For details about track physics, see [Physics System](#2.1.1).

## 1. Track Object Overview

Track objects encompass everything from decorative scenery to interactive elements that affect gameplay. They can range from simple static meshes for visual enhancement to complex objects with physical properties that interact with karts. 

The track object system consists of three main components:

1. **Presentation** - How the object is rendered visually or aurally
2. **Physical properties** - How the object interacts with the physics system
3. **Behavioral logic** - How the object responds to events through scripting

```mermaid
graph TD
    subgraph "Track Object System"
        TO["TrackObject"] --> TP["TrackObjectPresentation"]
        TO --> PO["PhysicalObject"]
        TO --> SC["Scripting"]
        
        TP --> TPM["Mesh Presentation"]
        TP --> TPS["Sound Presentation"]
        TP --> TPL["Light Presentation"]
        TP --> TPP["Particle Presentation"]
        TP --> TPO["Other Presentations"]
        
        PO --> PC["Collision Shape"]
        PO --> PP["Physical Properties"]
        
        SC --> SE["Script Events"]
        SC --> SA["Script Actions"]
    end
```

Sources: [src/tracks/track_object.hpp](). [src/tracks/track_object_presentation.hpp](). [src/physics/physical_object.hpp]().

## 2. Track Object Classes

### 2.1 Core Classes

The track object system is built around several key classes:

| Class | Purpose |
|-------|---------|
| `TrackObject` | Main container class for all track objects |
| `TrackObjectPresentation` | Base class for visual/audio representations |
| `PhysicalObject` | Handles physics and collision |
| `TrackObjectManager` | Manages all track objects in a track |

Each track object is composed of at least a presentation component, with optional physical and scripting components.

Sources: [src/tracks/track_object.hpp:55-371](). [src/tracks/track_object_presentation.hpp:59-122](). [src/physics/physical_object.hpp:38-276]().

### 2.2 Class Hierarchy

```mermaid
classDiagram
    class TrackObject {
        -TrackObjectPresentation* m_presentation
        -PhysicalObject* m_physical_object
        -ThreeDAnimation* m_animator
        +update(float dt)
        +updateGraphics(float dt)
        +reset()
        +setEnabled(bool)
    }
    
    class TrackObjectPresentation {
        <<abstract>>
        #core::vector3df m_init_xyz
        #core::vector3df m_init_hpr
        #core::vector3df m_init_scale
        +reset()
        +updateGraphics(float dt)
        +setEnable(bool)
    }
    
    class TrackObjectPresentationSceneNode {
        #scene::ISceneNode* m_node
        +getPosition()
        +getRotation()
        +getScale()
    }
    
    class PhysicalObject {
        -BodyTypes m_body_type
        -btCollisionShape* m_shape
        -btRigidBody* m_body
        +reset()
        +update(float dt)
        +castRay()
    }
    
    TrackObjectPresentation <|-- TrackObjectPresentationSceneNode
    TrackObjectPresentationSceneNode <|-- TrackObjectPresentationMesh
    TrackObjectPresentationSceneNode <|-- TrackObjectPresentationEmpty
    TrackObjectPresentationSceneNode <|-- TrackObjectPresentationLOD
    TrackObjectPresentationSceneNode <|-- TrackObjectPresentationLibraryNode
    
    TrackObjectPresentation <|-- TrackObjectPresentationSound
    TrackObjectPresentation <|-- TrackObjectPresentationParticles
    TrackObjectPresentation <|-- TrackObjectPresentationLight
    
    TrackObject *-- TrackObjectPresentation
    TrackObject *-- PhysicalObject
    TrackObject *-- ThreeDAnimation
```

Sources: [src/tracks/track_object.hpp:55-371](). [src/tracks/track_object_presentation.hpp:59-371](). [src/tracks/track_object_presentation.cpp:63-146]().

## 3. Track Object Presentations

The presentation component determines how a track object is displayed or heard in the game. SuperTuxKart provides several presentation types:

### 3.1 Visual Presentations

| Presentation Type | Purpose |
|-------------------|---------|
| `TrackObjectPresentationMesh` | Standard 3D model presentation |
| `TrackObjectPresentationLOD` | Level-of-detail model (different detail levels based on distance) |
| `TrackObjectPresentationEmpty` | Empty scene node (often used as a container or pivot) |
| `TrackObjectPresentationLibraryNode` | Reusable collection of objects |
| `TrackObjectPresentationParticles` | Particle effects like fire, smoke, etc. |
| `TrackObjectPresentationLight` | Light source |
| `TrackObjectPresentationBillboard` | 2D sprite that always faces the camera |

### 3.2 Audio Presentations

| Presentation Type | Purpose |
|-------------------|---------|
| `TrackObjectPresentationSound` | Positional sound emitter |

### 3.3 Specialized Presentations

| Presentation Type | Purpose |
|-------------------|---------|
| `TrackObjectPresentationActionTrigger` | Invisible trigger area for scripts |

Sources: [src/tracks/track_object_presentation.cpp:63-727](). [src/tracks/track_object_presentation.hpp:129-714]().

## 4. Physical Objects

Track objects can have physical properties that enable them to interact with karts and other physical objects in the game. The `PhysicalObject` class manages these interactions through Bullet Physics.

### 4.1 Collision Shapes

Physical objects can have different collision shapes:

```mermaid
graph TD
    subgraph "Collision Shapes"
        CS["BodyTypes"] --> SPH["MP_SPHERE"]
        CS --> BOX["MP_BOX"]
        CS --> CYL["MP_CYLINDER_X/Y/Z"]
        CS --> CON["MP_CONE_X/Y/Z"]
        CS --> EXA["MP_EXACT"]
    end
```

The collision shape is selected based on the object's purpose and performance requirements. Simple shapes like boxes and spheres are more efficient, while exact shapes provide more accurate collision detection at a higher performance cost.

### 4.2 Physical Properties

The `PhysicalObject::Settings` struct defines the physical properties of an object:

| Property | Purpose |
|----------|---------|
| `m_body_type` | Collision shape type |
| `m_mass` | Mass of the object (affects physics) |
| `m_radius` | Radius for spherical shapes |
| `m_height` | Height for cylindrical/conical shapes |
| `m_friction` | Surface friction |
| `m_restitution` | Bounciness |
| `m_linear_factor` | Constraints on linear movement |
| `m_angular_factor` | Constraints on rotation |
| `m_crash_reset` | Whether collision causes kart reset |
| `m_knock_kart` | Whether collision knocks karts |
| `m_flatten_kart` | Whether collision flattens karts |

Sources: [src/physics/physical_object.cpp:57-130](). [src/physics/physical_object.hpp:38-276]().

## 5. Track Object Management

Track objects are managed through the `TrackObjectManager` class, which maintains collections of all track objects and provides interfaces for interacting with them.

### 5.1 Object Creation Flow

```mermaid
sequenceDiagram
    participant XML as "XML Node"
    participant TOM as "TrackObjectManager"
    participant TO as "TrackObject"
    participant TOP as "TrackObjectPresentation"
    participant PO as "PhysicalObject"
    
    XML->>TOM: add(XMLNode)
    TOM->>TO: new TrackObject(XMLNode)
    TO->>TOP: createPresentation(XMLNode)
    alt Has physics
        TO->>PO: createPhysicalObject(XMLNode)
    end
    TO-->>TOM: Return object
    TOM->>TOM: m_all_objects.push_back(obj)
    alt Is driveable
        TOM->>TOM: m_driveable_objects.push_back(obj)
    end
```

The `TrackObjectManager` is responsible for:
- Loading objects from XML definitions
- Maintaining lists of all objects and driveable objects
- Updating objects during gameplay
- Handling casting of rays for collision detection
- Managing explosions and other physics interactions

Sources: [src/tracks/track_object_manager.cpp:35-280](). [src/tracks/track_object_manager.hpp:38-82]().

### 5.2 Object Lifecycles

Track objects go through several lifecycle stages:

1. **Creation** - Objects are created from XML definitions
2. **Initialization** - Objects are initialized when the track loads
3. **Update** - Objects are updated each frame (graphics) and physics step
4. **Reset** - Objects are reset when the race is reset
5. **Cleanup** - Objects are cleaned up when the track is unloaded

Sources: [src/tracks/track_object.cpp:54-209](). [src/tracks/track_object_manager.cpp:67-115]().

## 6. Physics Interactions

Physical track objects can interact with karts and other objects through the physics system.

### 6.1 Collision Detection

The `PhysicalObject` class uses Bullet Physics for collision detection and response. Each physical object has:

- A collision shape (`btCollisionShape`)
- A rigid body (`btRigidBody`)
- A motion state (`btMotionState`)

When a kart collides with a physical object, the physics system handles the collision and triggers any scripted responses.

### 6.2 Collision Response Types

Track objects can respond to collisions in several ways:

| Response | Effect |
|----------|--------|
| `crash_reset` | Causes the kart to be reset (e.g., falling off the track) |
| `explode` | Creates an explosion that affects the kart |
| `flatten` | Flattens the kart temporarily |
| `script` | Executes a custom script |

Sources: [src/physics/physical_object.cpp:142-569](). [src/physics/physics.cpp:160-269]().

## 7. Scripting Integration

Track objects can be controlled and manipulated through the game's scripting system, allowing for dynamic behaviors and interactions.

### 7.1 Script Callbacks

Objects can trigger script callbacks on certain events:

| Event | Callback |
|-------|----------|
| Kart collision | `m_on_kart_collision` |
| Item collision | `m_on_item_collision` |
| Proximity | Play-when-near trigger |
| Visibility | Conditional visibility |

### 7.2 Scripting Interface

The scripting engine provides several functions for interacting with track objects:

```mermaid
graph TD
    subgraph "Scripting Interface"
        SE["ScriptEngine"] --> GT["getTrackObject()"]
        SE --> GTL["getTrackObjectList()"]
        SE --> CT["createTrigger()"]
        SE --> STR["setTriggerReenableTimeout()"]
        
        GT --> TO["TrackObject"]
        TO --> GP["getPosition()"]
        TO --> GR["getRotation()"]
        TO --> GM["getMesh()"]
        TO --> SE2["setEnabled()"]
    end
```

These functions allow scripts to:
- Find track objects by ID
- Create new triggers
- Manipulate object properties
- Control object visibility
- React to game events

Sources: [src/scriptengine/script_track.cpp:75-248](). [src/scriptengine/script_engine.cpp:227-272]().

## 8. Examples of Track Objects

Here are examples of common track objects:

### 8.1 Static Decorative Objects

Simple models that provide visual enhancement without physics, such as trees, rocks, buildings.

### 8.2 Interactive Physical Objects

Objects with physical properties that interact with karts, such as:
- Movable barriers
- Destructible objects
- Bounce pads
- Special surfaces (ice, mud, etc.)

### 8.3 Special Effect Objects

Objects that create visual or audio effects:
- Particle emitters (fire, water, smoke)
- Light sources
- Sound emitters
- Weather effects

### 8.4 Scripted Objects

Objects with custom scripted behaviors:
- Moving platforms
- Triggers for events
- Animated sequences
- Interactive elements

Sources: [src/tracks/track_object.cpp:53-115](). [src/tracks/track_object_presentation.cpp:161-726]().

## 9. Integration with Track System

Track objects are an integral part of the track system in SuperTuxKart:

```mermaid
graph TD
    subgraph "Track System"
        T["Track"] --> TOM["TrackObjectManager"]
        T --> CM["CheckManager"]
        T --> G["Graph/Driveline"]
        
        TOM --> TO1["TrackObject"]
        TOM --> TO2["TrackObject"]
        TOM --> TO3["..."]
        
        CM --> CTR["CheckTrigger"]
        CTR --> TOP["TrackObjectPresentationActionTrigger"]
    end
```

The Track class maintains a TrackObjectManager, which manages all the track objects. The track loading process creates track objects from the track's XML files and adds them to the manager.

Sources: [src/tracks/track.cpp:368-376](). [src/tracks/track.hpp:274-384]().

## 10. Creating Custom Track Objects

Track objects are defined in XML files, typically in the track's directory. The basic structure for a track object is:

```xml
<object id="example_object" type="mesh" xyz="0,0,0" hpr="0,0,0" scale="1,1,1" 
        model="example.spm" interaction="physics">
    <physics body-type="box" mass="10.0" friction="0.5" restitution="0.1" 
             crash-reset="false" explode="false" flatten="false"/>
</object>
```

Key attributes include:
- `id` - Unique identifier for the object
- `type` - Object type (mesh, sound, light, etc.)
- `xyz` - Position
- `hpr` - Rotation (heading, pitch, roll)
- `scale` - Scale
- `model` - 3D model file (for mesh objects)
- `interaction` - Physics interaction type

For physics objects, additional parameters define the physical properties.

Sources: [src/tracks/track_object.cpp:96-207](). [src/physics/physical_object.cpp:57-130]().

## 11. Performance Considerations

When working with track objects, consider these performance implications:

1. **Physics objects** are more computationally expensive than purely visual objects
2. **Complex collision shapes** (MP_EXACT) are more expensive than simple shapes
3. **LOD objects** can improve performance by reducing detail at distance
4. **Particle effects** can be performance-intensive
5. **Scripted objects** with frequent updates may impact performance

For optimal performance, use the simplest representation that meets your needs.

Sources: [src/physics/physical_object.cpp:238-326](). [src/tracks/track_object_presentation.cpp:358-396]().

---


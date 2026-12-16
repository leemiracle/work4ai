<!-- source: DeepWiki mcp.deepwiki.com · repo FlaxEngine/FlaxEngine · page 3 Scene Management · fetched 2026-11-12 -->

# Scene Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/SceneGraph/Actors/BoxColliderNode.cs
- Source/Editor/SceneGraph/Actors/SpriteRenderNode.cs
- Source/Editor/SceneGraph/Actors/TextRenderNode.cs
- Source/Editor/Utilities/EditorScene.cpp
- Source/Engine/Content/SceneReference.h
- Source/Engine/Core/Math/AABB.h
- Source/Engine/Core/Math/OrientedBoundingBox.cpp
- Source/Engine/Core/Math/OrientedBoundingBox.h
- Source/Engine/Core/Types/LayersMask.cs
- Source/Engine/Core/Types/LayersMask.h
- Source/Engine/Engine/SceneReference.cs
- Source/Engine/Level/Actor.cpp
- Source/Engine/Level/Actor.cs
- Source/Engine/Level/Actor.h
- Source/Engine/Level/Level.cpp
- Source/Engine/Level/Level.cs
- Source/Engine/Level/Level.h
- Source/Engine/Level/Scene/Scene.cpp
- Source/Engine/Level/Scene/Scene.h
- Source/Engine/Level/Scene/SceneCSGData.h
- Source/Engine/Level/Scene/SceneTicking.cpp
- Source/Engine/Level/Scene/SceneTicking.h
- Source/Engine/Level/SceneInfo.h
- Source/Engine/Scripting/Script.cpp
- Source/Engine/Scripting/Script.h

</details>



## Purpose and Scope

Scene Management is the core subsystem responsible for organizing and managing the hierarchical collection of actors (game objects) in Flax Engine. It provides the foundation for loading, saving, and manipulating scenes, maintaining the actor hierarchy, and handling actor lifecycle events. This system serves as the bridge between asset storage and runtime gameplay.

This page covers:
- The `Level` static manager and scene collection.
- Scene loading, unloading, and serialization workflows.
- Actor hierarchy structure and parent-child relationships.
- Scene object factory and deserialization.
- Prefab instancing integration (overview).
- Editor scene tree representation.

For detailed information on specific aspects:
- **Level and Scene System** implementation details: see [Level and Scene System](#3.1)
- **Actor Lifecycle** events and initialization sequences: see [Actor Lifecycle and Hierarchy](#3.2)
- **Prefab System** creation, synchronization, and application: see [Prefab System](#3.3)

---

## System Architecture

The Scene Management system is built around a static `Level` class that maintains a global collection of loaded scenes. Each `Scene` is a specialized `Actor` that serves as the root container for a scene graph hierarchy. The system coordinates scene operations, actor spawning/deletion, and serialization through several key components.

### Scene Management Core Architecture

```mermaid
graph TB
    Level["Level (Static Manager)<br/>Source/Engine/Level/Level.cpp"]
    Scenes["Level::Scenes<br/>Array&lt;Scene*&gt;"]
    Scene["Scene Actor<br/>Source/Engine/Level/Scene/Scene.h"]
    Actor["Actor Hierarchy<br/>Source/Engine/Level/Actor.cpp"]
    SceneObject["SceneObject<br/>Base for Actor & Script"]
    
    Level -->|"Manages"| Scenes
    Scenes -->|"Contains"| Scene
    Scene -->|"Root of"| Actor
    Actor -->|"Children Array"| Actor
    Actor -->|"Inherits"| SceneObject
    Scene -->|"Inherits"| Actor
    
    SceneActions["SceneAction Queue<br/>LevelImpl::_sceneActions"]
    Level -->|"Processes"| SceneActions
    
    LoadScene["LoadSceneAction"]
    UnloadScene["UnloadSceneAction"]
    SpawnActor["SpawnActorAction"]
    DeleteActor["DeleteActorAction"]
    
    SceneActions -->|"Enqueues"| LoadScene
    SceneActions -->|"Enqueues"| UnloadScene
    SceneActions -->|"Enqueues"| SpawnActor
    SceneActions -->|"Enqueues"| DeleteActor
```

Sources: [Source/Engine/Level/Level.h:24-46](), [Source/Engine/Level/Level.cpp:247-248](), [Source/Engine/Level/Actor.h:26-64]()

---

## Core Classes and Responsibilities

The following table summarizes the primary classes involved in scene management:

| Class | File Location | Responsibility |
|-------|--------------|----------------|
| `Level` | [Source/Engine/Level/Level.h:24]() | Static scene manager; maintains `Scenes` collection; processes deferred scene actions; fires scene/actor events. |
| `Scene` | [Source/Engine/Level/Scene/Scene.h:18]() | Root actor for a scene hierarchy; encapsulates scene subsystems like rendering, physics, and ticking. |
| `Actor` | [Source/Engine/Level/Actor.h:26]() | Base class for all scene objects; manages parent-child hierarchy, transforms, active state, and tags. |
| `SceneObject` | [Source/Engine/Level/SceneObject.h]() | Abstract base for `Actor` and `Script`; provides unique IDs, prefab linking, and serialization. |
| `SceneObjectsFactory` | [Source/Engine/Level/SceneObjectsFactory.h:16]() | Factory responsible for spawning and deserializing scene objects from JSON streams. |
| `SceneAction` | [Source/Engine/Level/Level.cpp:104-126]() | Base class for queued deferred scene operations executed during level updates. |

Sources: [Source/Engine/Level/Level.h:24-125](), [Source/Engine/Level/Scene/Scene.h:18-50](), [Source/Engine/Level/Actor.h:26-85](), [Source/Engine/Level/Level.cpp:104-126]()

---

## Scene Loading Pipeline

Scene loading in Flax Engine is implemented as an asynchronous, multi-stage process that can span multiple frames to maintain smooth performance. The `SceneLoader` class orchestrates the loading as a state machine, ensuring that heavy operations are sliced over time.

### Scene Loading State Machine

```mermaid
stateDiagram-v2
    [*] --> Begin
    Begin --> Spawn: Parse JSON, identify objects
    Spawn --> SetupPrefabs: Spawn actors via SceneObjectsFactory
    SetupPrefabs --> SyncNewPrefabs: Link prefab IDs
    SyncNewPrefabs --> Deserialize: Wait for prefab assets to load
    Deserialize --> SyncPrefabs: Deserialize actor properties
    SyncPrefabs --> SetupTransforms: Apply prefab changes
    SetupTransforms --> Initialize: Calculate world transforms
    Initialize --> BeginPlay: Call Initialize on actors
    BeginPlay --> End: Call BeginPlay on actors
    End --> Loaded: Fire SceneLoaded event
    Loaded --> [*]
    
    note right of Spawn
        SceneObjectsFactory::Spawn()
        Creates actors recursively from JSON data
    end note
    
    note right of Deserialize
        SceneObjectsFactory::Deserialize()
        Loads properties & prefab data overrides
    end note
```

Sources: [Source/Engine/Level/Level.cpp:173-243]()

### Scene Loading Context and Time Budget

The loader uses a time budgeting mechanism to spread work over frames. The `TimeSlicer` and `SceneAction::Context` hold this budget, typically controlled by `Level::StreamingFrameBudget` (defaulting to a fraction of the frame time).

```cpp
// Source/Engine/Level/Level.h:56
API_FIELD(Attributes="DebugCommand") static float StreamingFrameBudget;
```

Sources: [Source/Engine/Level/Level.cpp:140-150](), [Source/Engine/Level/Level.h:56]()

---

## Actor Hierarchy Management

Actors in Flax form a hierarchical tree structure. Each `Actor` maintains a list of child actors (`Children`) and a pointer to its parent (`_parent` inherited from `SceneObject`). The tree is rooted in `Scene` objects.

### Actor Hierarchy Diagram

```mermaid
graph TB
    Level["Level::Scenes"]
    Scene1["Scene (Root Actor)"]
    
    Actor1["Actor<br/>_parent = Scene1<br/>Children[0..n]"]
    Actor2["Actor<br/>_parent = Scene1"]
    Actor3["Actor<br/>_parent = Actor1"]
    
    Script1["Script<br/>_parent = Actor1"]
    
    Level -->|"Scenes[0]"| Scene1
    Scene1 -->|"Children[0]"| Actor1
    Scene1 -->|"Children[1]"| Actor2
    Actor1 -->|"Children[0]"| Actor3
    
    Actor1 -.-|"Scripts[0]"| Script1
    
    Actor1 -.->|"_scene"| Scene1
    Actor3 -.->|"_scene"| Scene1
```

Sources: [Source/Engine/Level/Actor.h:63-70](), [Source/Engine/Level/Actor.cpp:139-147]()

### Parent-Child Relationship Operations

Assigning a new parent to an actor (`Actor::SetParent`) involves updating the `Children` arrays of both old and new parents, updating the `_scene` pointer recursively via `SetSceneInHierarchy`, and potentially breaking prefab links.

Sources: [Source/Engine/Level/Actor.cpp:139-147]()

---

## Scene Serialization and Deserialization

Scenes are serialized as JSON assets (`SceneAsset`). The `SceneObjectsFactory` handles the mapping between JSON data and engine objects.

### SceneObjectsFactory: Deserialization Context

The `SceneObjectsFactory::Context` contains state for deserializing scene objects, including prefab ID remapping:

```mermaid
graph LR
    Context["SceneObjectsFactory::Context"]
    
    Modifier["ISerializeModifier<br/>EngineBuild<br/>IdsMapping"]
    Instances["Array&lt;PrefabInstance&gt;<br/>Prefab instances"]
    
    Context -->|"Modifier"| Modifier
    Context -->|"Instances"| Instances
```

Sources: [Source/Engine/Level/Level.cpp:198-209]()

### Scene Object Spawning Process

When spawning objects from JSON, `SceneObjectsFactory` distinguishes between regular actors and prefab instances. Prefab instances trigger a recursive spawn of the prefab's default actors followed by an ID remapping to ensure uniqueness in the scene.

Sources: [Source/Engine/Level/Level.cpp:173-243]()

---

## Prefab System Integration Overview

Scene Management integrates tightly with the Prefab subsystem via `PrefabManager` and asset linking. When a prefab is spawned, the engine loads the `Prefab` asset, creates a unique ID mapping for all objects, spawns the objects using `SceneObjectsFactory`, and synchronizes nested prefabs and overrides.

For a full technical description on prefab application and synchronization, see the child page [Prefab System](#3.3).

Sources: [Source/Engine/Level/Actor.cpp:74-110](), [Source/Engine/Level/Actor.cpp:113-132]()

---

## Actor Lifecycle Events

Actors undergo a well-defined lifecycle managed by the Scene Management system.

| Lifecycle Stage | Key Methods | Purpose |
|-----------------|-------------|---------|
| **Construction** | `Actor()` constructor | Creates native instance, initializes default state. |
| **Initialize** | `Initialize()` | Caches scene and prepares actor internal state. |
| **Begin Play** | `BeginPlay()` | Starts gameplay behavior. |
| **Enable/Disable** | `OnEnable()`, `OnDisable()` | Activates or deactivates actor logic based on hierarchy state. |
| **Delete** | `OnDeleteObject()` | Cleans up native and script instances. |

Sources: [Source/Engine/Level/Actor.cpp:113-132](), [Source/Engine/Level/Actor.cpp:149-177](), [Source/Engine/Level/Actor.cpp:195-212]()

---

## Scene Events and Delegates

The `Level` class broadcasts multiple events to notify about changes to scenes and actors:

### Level Events

| Event | Signature | Description |
|-------|-----------|-------------|
| `ActorSpawned` | `Delegate<Actor*>` | After actor added to scene. |
| `ActorDeleted` | `Delegate<Actor*>` | Before actor removal from scene. |
| `SceneLoading` | `Delegate<Scene*, const Guid&>` | Fired before scene load starts. |
| `SceneLoaded` | `Delegate<Scene*, const Guid&>` | Fired after scene fully loaded. |

Sources: [Source/Engine/Level/Level.h:62-67](), [Source/Engine/Level/Level.h:188-193]()

---

## Key Takeaways

1. **Static `Level` Manager**: Maintains global scene collection and queues scene operations.
2. **Scene Graph Hierarchy**: Actors form parent-child trees rooted in `Scene` objects.
3. **Asynchronous Pipeline**: Loading supports multi-stage, time-budgeted operations via `SceneLoader`.
4. **SceneObjectsFactory**: Unified deserialization and spawning of scene actors and scripts.
5. **Prefab Integration**: Allows prefab assets to instantiate actors with unique ID remapping and override handling.

Sources: [Source/Engine/Level/Level.h](), [Source/Engine/Level/Actor.h](), [Source/Engine/Level/Scene/Scene.h]()

---

For comprehensive details, consult the child pages: [Level and Scene System](#3.1), [Actor Lifecycle and Hierarchy](#3.2), and [Prefab System](#3.3).

---


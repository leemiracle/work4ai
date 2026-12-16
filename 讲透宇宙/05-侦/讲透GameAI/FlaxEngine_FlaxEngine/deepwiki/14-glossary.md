<!-- source: DeepWiki mcp.deepwiki.com · repo FlaxEngine/FlaxEngine · page 14 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Content/Editor/MaterialTemplates/Decal.shader
- Source/Editor/SceneGraph/Actors/BoxColliderNode.cs
- Source/Editor/SceneGraph/Actors/SpriteRenderNode.cs
- Source/Editor/SceneGraph/Actors/TextRenderNode.cs
- Source/Editor/Surface/Archetypes/Animation.StateMachine.cs
- Source/Editor/Surface/Archetypes/Material.cs
- Source/Editor/Surface/Archetypes/Tools.cs
- Source/Editor/Surface/Constants.cs
- Source/Editor/Surface/Elements/Box.cs
- Source/Editor/Surface/Elements/InputBox.cs
- Source/Editor/Surface/Elements/OutputBox.cs
- Source/Editor/Surface/ParticleEmitterSurface.cs
- Source/Editor/Surface/ResizableSurfaceNode.cs
- Source/Editor/Surface/SurfaceComment.cs
- Source/Editor/Surface/SurfaceNode.cs
- Source/Editor/Surface/SurfaceRootControl.cs
- Source/Editor/Surface/SurfaceStyle.cs
- Source/Editor/Surface/VisjectSurface.CopyPaste.cs
- Source/Editor/Surface/VisjectSurface.DragDrop.cs
- Source/Editor/Surface/VisjectSurface.Draw.cs
- Source/Editor/Surface/VisjectSurface.Input.cs
- Source/Editor/Surface/VisjectSurface.cs
- Source/Editor/Surface/VisjectSurfaceContext.cs
- Source/Editor/Utilities/EditorScene.cpp
- Source/Engine/Content/SceneReference.h
- Source/Engine/Core/Math/AABB.h
- Source/Engine/Core/Math/OrientedBoundingBox.cpp
- Source/Engine/Core/Math/OrientedBoundingBox.h
- Source/Engine/Core/Types/LayersMask.cs
- Source/Engine/Core/Types/LayersMask.h
- Source/Engine/Engine/NativeInterop.Invoker.cs
- Source/Engine/Engine/NativeInterop.Managed.cs
- Source/Engine/Engine/NativeInterop.Marshallers.cs
- Source/Engine/Engine/NativeInterop.Unmanaged.cs
- Source/Engine/Engine/NativeInterop.cs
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
- Source/Engine/Particles/Graph/GPU/GPUParticles.cpp
- Source/Engine/Particles/Graph/GPU/GPUParticles.h
- Source/Engine/Particles/ParticleEffect.cpp
- Source/Engine/Particles/ParticleEffect.h
- Source/Engine/Particles/Particles.cpp
- Source/Engine/Particles/Particles.h
- Source/Engine/Renderer/RenderList.cpp
- Source/Engine/Renderer/RenderList.h
- Source/Engine/Renderer/Renderer.cpp
- Source/Engine/Scripting/BinaryModule.cpp
- Source/Engine/Scripting/BinaryModule.h
- Source/Engine/Scripting/ManagedCLR/MAssembly.h
- Source/Engine/Scripting/ManagedCLR/MClass.h
- Source/Engine/Scripting/ManagedCLR/MCore.cpp
- Source/Engine/Scripting/ManagedCLR/MCore.h
- Source/Engine/Scripting/ManagedCLR/MEvent.h
- Source/Engine/Scripting/ManagedCLR/MField.h
- Source/Engine/Scripting/ManagedCLR/MMethod.h
- Source/Engine/Scripting/ManagedCLR/MProperty.h
- Source/Engine/Scripting/Object.cs
- Source/Engine/Scripting/Runtime/DotNet.cpp
- Source/Engine/Scripting/Runtime/None.cpp
- Source/Engine/Scripting/Script.cpp
- Source/Engine/Scripting/Script.h
- Source/Engine/Scripting/Scripting.cpp
- Source/Engine/Scripting/Scripting.h
- Source/Engine/Scripting/ScriptingObject.cpp
- Source/Engine/Scripting/ScriptingObject.h
- Source/Engine/Scripting/ScriptingType.h
- Source/Engine/Tools/MaterialGenerator/MaterialGenerator.Material.cpp
- Source/Engine/UI/GUI/Special/RadialMenu.cs
- Source/Engine/UI/SpriteRender.cpp
- Source/Engine/UI/SpriteRender.h
- Source/Engine/UI/TextRender.h
- Source/Tools/Flax.Build/Build/Plugins/VisualScriptingPlugin.cs

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used within the Flax Engine. It provides a bridge between high-level engine jargon and the underlying implementation details.

## Core Engine Terms

### Actor
The fundamental object in a scene. Actors can represent physical objects, lights, cameras, or abstract logic. They form a hierarchy where children inherit the transform of their parent.
*   **Implementation:** `Actor` class in [Source/Engine/Level/Actor.h:26-27]().
*   **Lifecycle:** Managed by the `Level` system; initialization includes `OnEnable`, `BeginPlay`, and `EndPlay` [Source/Engine/Level/Actor.cpp:150-179]().

### ScriptingObject
The base class for all objects that can be exposed to the scripting layers (C# and Visual Script). It handles unique identification via `Guid` and provides the bridge for native/managed interoperability.
*   **Implementation:** `ScriptingObject` class in [Source/Engine/Scripting/ScriptingObject.h:11-11]().
*   **Identification:** Every object has a unique `Guid` [Source/Engine/Scripting/ScriptingObject.h:11-11]().

### Variant
A dynamic type container used to store various data types (int, float, Vector3, String, etc.) in a single structure. It is heavily used in serialization, visual scripting, and property inspection.
*   **Implementation:** `Variant` and `VariantType` in [Source/Engine/Core/Types/Variant.h:20-20]() and [Source/Engine/Core/Types/Variant.cpp:90-102]().
*   **Supported Types:** Includes engine types like `Vector3`, `Transform`, `Guid`, and `Asset` [Source/Engine/Core/Types/Variant.cpp:40-84]().

### Prefab
A template of an Actor (and its children/scripts) saved as an asset. Prefabs allow for reusable scene objects with support for "Prefab Links" to synchronize changes from the source asset to instances.
*   **Implementation:** `Prefab` class and `PrefabManager` in [Source/Engine/Level/Prefabs/PrefabManager.h:11-11]().
*   **Logic:** Synchronization logic is handled in `Prefab.Apply.cpp` [Source/Engine/Level/Prefabs/Prefab.Apply.cpp:75-103]().

Sources: [Source/Engine/Level/Actor.h:26-27](), [Source/Engine/Level/Actor.cpp:150-179](), [Source/Engine/Scripting/ScriptingObject.h:11-11](), [Source/Engine/Core/Types/Variant.h:20-20](), [Source/Engine/Core/Types/Variant.cpp:40-102](), [Source/Engine/Level/Prefabs/PrefabManager.h:11-11](), [Source/Engine/Level/Prefabs/Prefab.Apply.cpp:75-103]().

---

## Scripting & Interoperability Jargon

### NativeInterop
The bridge providing a Mono-like API for native C++ code to access the managed .NET runtime. It handles assembly loading, method invocation, and object creation.
*   **Implementation:** `NativeInterop` static class in [Source/Engine/Engine/NativeInterop.cs:28-28]().
*   **Functions:** Handles `ScriptingObject` creation and internal value setting [Source/Engine/Engine/NativeInterop.cs:119-144]().

### Bindings Generator
A tool within `Flax.Build` that parses C++ headers and generates glue code for C# and C++ to communicate. It looks for macros like `API_CLASS`, `API_FUNCTION`, and `API_PROPERTY`.
*   **Implementation:** `BindingsGenerator` in [Source/Tools/Flax.Build/Bindings/BindingsGenerator.cs:12-12]().
*   **Logic:** Maps native types (e.g., `int32`) to managed types (e.g., `int`) [Source/Tools/Flax.Build/Bindings/BindingsGenerator.CSharp.cs:28-47]().

### ManagedHandle
A wrapper around a `GCHandle` used to pass references to managed objects into native code safely.
*   **Implementation:** `ManagedHandle` in [Source/Engine/Engine/NativeInterop.cs:34-35]().

Sources: [Source/Engine/Engine/NativeInterop.cs:28-28](), [Source/Engine/Engine/NativeInterop.cs:119-144](), [Source/Tools/Flax.Build/Bindings/BindingsGenerator.cs:12-12](), [Source/Tools/Flax.Build/Bindings/BindingsGenerator.CSharp.cs:28-47](), [Source/Engine/Engine/NativeInterop.cs:34-35]().

---

## Systems Architecture Diagrams

### Scripting Object Bridge
The following diagram illustrates how a single logical object exists across the Native (C++) and Managed (C#) boundaries.

| Concept | Native Entity (C++) | Managed Entity (C#) |
| :--- | :--- | :--- |
| **Object Reference** | `ScriptingObject*` | `FlaxEngine.Object` |
| **Type Info** | `ScriptingType` | `System.Type` |
| **Handle** | `IntPtr` (Raw Pointer) | `ManagedHandle` |

**Data Flow: Native to Managed Invocation**
Title: "Native to Managed Method Call Pipeline"
```mermaid
graph TD
    subgraph "Native_Space_(C++)"
        A["Scripting::InvokeMethod"] --> B["MMethod::Invoke"]
        B --> C["CallStaticMethod<RetType, Args...>"]
    end

    subgraph "Interoperability_Layer"
        C --> D["NativeInterop.cs"]
    end

    subgraph "Managed_Space_(C#)"
        D --> E["MethodInfo.Invoke"]
        E --> F["User_Script_Logic"]
    end
```
Sources: [Source/Engine/Scripting/Scripting.cpp:26-26](), [Source/Engine/Engine/NativeInterop.cs:28-28](), [Source/Engine/Scripting/Runtime/DotNet.cpp:191-199](), [Source/Engine/Scripting/ManagedCLR/MMethod.h:1-1]().

---

## Physics & Animation Terms

### Physics Backend
An abstraction layer that allows the engine to interface with different physics engines (primarily NVIDIA PhysX).
*   **Implementation:** `PhysicsBackendPhysX` in [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:5-5]().
*   **Scene Management:** Handles `PxScene` and simulation stepping [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:82-113]().

### AnimGraph
A visual graph used to define complex animation blending, state machines, and inverse kinematics.
*   **Implementation:** `AnimGraph` class in [Source/Engine/Animations/Graph/AnimGraph.h:3-3]().
*   **Sampling:** Evaluates animation data per frame via `AnimSampleData` [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:14-32]().

### Multi-Blend
A node in the AnimGraph that blends multiple animations based on one or two input parameters (e.g., blending Walk/Run based on speed).
*   **Implementation:** `MultiBlendBucket` and `MultiBlendAnimData` in [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:34-41]().

Sources: [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:5-113](), [Source/Engine/Animations/Graph/AnimGraph.h:3-3](), [Source/Engine/Animations/Graph/AnimGroup.Animation.cpp:14-41]().

---

## Networking Jargon

### NetworkReplicator
The core system responsible for synchronizing `ScriptingObject` states across the network. It handles object spawning, despawning, and ownership.
*   **Implementation:** `NetworkReplicator` in [Source/Engine/Networking/NetworkReplicator.h:11-11]().
*   **Dirty Marking:** Objects are marked "dirty" when their state changes to trigger a sync [Source/Engine/Networking/NetworkReplicator.cpp:148-151]().

### RPC (Remote Procedure Call)
A mechanism to invoke a function on a remote machine (Server or Client).
*   **Implementation:** `NetworkRpcInfo` and `RpcSendItem` in [Source/Engine/Networking/NetworkReplicator.cpp:229-236]().

**Data Flow: Network Replication**
Title: "Network Object Replication Flow"
```mermaid
graph LR
    subgraph "Server"
        S1["NetworkReplicator::Dirty"] --> S2["Serializer::Methods"]
        S2 --> S3["NetworkStream::Write"]
    end

    subgraph "Transport"
        S3 --> T1["ENetDriver"]
    end

    subgraph "Client"
        T1 --> C1["NetworkStream::Read"]
        C1 --> C2["NetworkReplicator::OnObjectReplicate"]
        C2 --> C3["Object->Deserialize"]
    end
```
Sources: [Source/Engine/Networking/NetworkReplicator.h:11-11](), [Source/Engine/Networking/NetworkReplicator.cpp:148-151](), [Source/Engine/Networking/NetworkReplicator.cpp:229-236](), [Source/Engine/Networking/Drivers/ENetDriver.cpp:10-10]().

---

## UI & Tools Jargon

### Visject
The name of the visual graph editor framework used for Materials, AnimGraphs, and Visual Scripts.
*   **Core Class:** `VisjectSurface` in [Source/Editor/Surface/VisjectSurface.cs:12-12]().
*   **Node Implementation:** `SurfaceNode` provides the base UI and logic for nodes [Source/Editor/Surface/SurfaceNode.cs:41-41]().

### Archetype
A definition template for a node in a Visject graph. It defines the input/output boxes and the behavior of the node.
*   **Implementation:** `NodeArchetype` and `GroupArchetype` [Source/Editor/Surface/SurfaceNode.cs:83-88]().

### TimeSlicer
A utility used during scene loading to divide heavy tasks (like deserialization) into smaller chunks that fit within a frame's time budget to prevent UI freezing.
*   **Implementation:** `TimeSlicer` struct in [Source/Engine/Level/Level.cpp:134-144]().
*   **Usage:** Used by `SceneLoader` during async scene loads [Source/Engine/Level/Level.cpp:186-186]().

Sources: [Source/Editor/Surface/VisjectSurface.cs:12-12](), [Source/Editor/Surface/SurfaceNode.cs:41-41](), [Source/Editor/Surface/SurfaceNode.cs:83-88](), [Source/Engine/Level/Level.cpp:134-144](), [Source/Engine/Level/Level.cpp:186-186]().

---

## Common Abbreviations

| Abbreviation | Full Term | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **ALC** | AssemblyLoadContext | .NET mechanism for loading/unloading assemblies. | [Source/Engine/Engine/NativeInterop.cs:56-56]() |
| **DDGI** | Dynamic Diffuse Global Illumination | Real-time global illumination system. | [Source/Engine/Renderer/Renderer.cpp:104-104]() |
| **SDF** | Signed Distance Field | A representation of geometry used for lighting/shadows. | [Source/Engine/Renderer/Renderer.cpp:102-102]() |
| **PVD** | PhysX Visual Debugger | External tool for debugging physics simulation. | [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:60-62]() |
| **AOT** | Ahead-Of-Time | Compilation mode where code is compiled before execution. | [Source/Engine/Engine/NativeInterop.cs:9-11]() |

Sources: [Source/Engine/Engine/NativeInterop.cs:9-11](), [Source/Engine/Engine/NativeInterop.cs:56-56](), [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:60-62](), [Source/Engine/Renderer/Renderer.cpp:102-104]().
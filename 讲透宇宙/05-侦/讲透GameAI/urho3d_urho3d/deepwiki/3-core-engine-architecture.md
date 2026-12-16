<!-- source: DeepWiki mcp.deepwiki.com · repo urho3d/urho3d · page 3 Core Engine Architecture · fetched 2026-11-12 -->

# Core Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Samples/Sample.inl
- Source/Tools/Urho3DPlayer/Urho3DPlayer.cpp
- Source/Tools/Urho3DPlayer/Urho3DPlayer.h
- Source/Urho3D/AngelScript/APITemplates.h
- Source/Urho3D/Engine/Engine.cpp
- Source/Urho3D/Scene/Component.cpp
- Source/Urho3D/Scene/Component.h
- Source/Urho3D/Scene/Node.cpp
- Source/Urho3D/Scene/Node.h
- Source/Urho3D/Scene/Scene.cpp
- Source/Urho3D/Scene/Scene.h
- Source/Urho3D/Scene/Serializable.cpp
- Source/Urho3D/Scene/UnknownComponent.cpp
- Source/Urho3D/UI/ListView.cpp
- Source/Urho3D/UI/ListView.h
- Source/Urho3D/UI/ScrollBar.cpp
- Source/Urho3D/UI/Slider.cpp
- Source/Urho3D/UI/Sprite.cpp
- Source/Urho3D/UI/UIElement.cpp
- Source/Urho3D/UI/UIElement.h
- SourceAssets/FishBoneLogo.svg
- bin/Data/Scripts/Utilities/Sample.as
- bin/Data/Textures/FishBoneLogo.png
- bin/Data/Textures/FishBoneLogo.xml

</details>



This page describes the foundational architecture of the Urho3D engine, focusing on the core systems and patterns that enable the engine's functionality. For detailed information about the engine lifecycle and execution flow, see [Engine Lifecycle](#3.1). For information about the container classes, see [Core Containers](#3.3).

## Overview

The Urho3D engine is built on a modular architecture with several key design patterns:

1. **Context-Based Subsystem Management** - A central context object manages engine subsystems
2. **Scene Graph System** - Hierarchical scene representation with nodes and components
3. **Object Model** - Reflection, serialization, and event handling capabilities
4. **Event-Driven Communication** - Decoupled communication between engine systems

The following diagram illustrates the high-level architecture of the Urho3D engine:

```mermaid
classDiagram
    class "Context" {
        +RegisterSubsystem()
        +RegisterFactory()
        +GetSubsystem()
        +CreateObject()
    }
    
    class "Engine" {
        -Initialize()
        -RunFrame()
        -Update()
        -Render()
        +CreateConsole()
        +CreateDebugHud()
    }
    
    class "Object" {
        +GetEventSender()
        +SendEvent()
        +SubscribeToEvent()
    }
    
    class "Scene" {
        +CreateChild()
        +CreateComponent()
        +LoadXML()
        +SaveXML()
    }
    
    class "Node" {
        +CreateChild()
        +CreateComponent()
        +SetPosition()
        +SetRotation()
        +SetScale()
    }
    
    class "Component" {
        +GetNode()
        +SetEnabled()
        +IsEnabled()
    }
    
    class "Serializable" {
        +Serialize()
        +Deserialize()
        +Load()
        +Save()
    }

    Object <|-- Serializable
    Serializable <|-- Node
    Serializable <|-- Component
    Object <|-- Scene
    Scene <|-- Node
    Object <|-- Engine
    Engine --> Context : uses
    Node --> Component : contains
    Scene --> Node : contains
```

Sources: [Source/Urho3D/Engine/Engine.cpp:79-147](), [Source/Urho3D/Scene/Node.cpp:27-44](), [Source/Urho3D/Scene/Component.cpp:31-38]()

## Context and Subsystem Management

The Context class is the cornerstone of Urho3D's architecture. It provides:

1. Centralized registration and access to engine subsystems
2. Object factories for runtime object creation
3. Event handling infrastructure

### Context and Subsystem Registration

```mermaid
flowchart TD
    A["Application"] --> B["Engine"]
    B --> C["Initialize()"]
    C --> D["Register Core Subsystems"]
    D --> D1["Time"]
    D --> D2["WorkQueue"]
    D --> D3["FileSystem"]
    D --> D4["Log"]
    D --> D5["ResourceCache"]
    D --> D6["Localization"]
    D --> D7["Network"]
    D --> D8["Input"]
    D --> D9["Audio"]
    D --> D10["UI"]
    
    C --> E["Register Libraries"]
    E --> E1["SceneLibrary"]
    E --> E2["PhysicsLibrary"]
    E --> E3["NavigationLibrary"]
    
    C --> F["Register Graphics Systems"]
    F --> F1["Graphics"]
    F --> F2["Renderer"]
```

Sources: [Source/Urho3D/Engine/Engine.cpp:102-147](), [Source/Urho3D/Engine/Engine.cpp:151-344]()

All major engine subsystems are registered with the Context during engine initialization. Each subsystem can be accessed by any object that has access to the context:

```cpp
// Example of accessing a subsystem
ResourceCache* cache = GetSubsystem<ResourceCache>();
```

In the initialization phase, subsystems are registered in a specific order to ensure proper dependencies:

1. Core subsystems (Time, FileSystem, Log, ResourceCache, etc.)
2. Scene and other libraries
3. Graphics and rendering systems (if not in headless mode)

## Object Model

The Object class is the base class for most Urho3D classes that require:

1. Type identification and reflection
2. Event sending and subscription capabilities
3. Factory pattern instantiation 

The Serializable class extends Object and provides serialization capabilities, allowing objects to be saved to and loaded from XML, JSON, or binary formats.

```mermaid
flowchart TD
    A["Object"] --> B["RefCounted"]
    A --> C["Type Reflection"]
    A --> D["Event Handling"]
    
    E["Serializable"] --> A
    E --> F["Attribute System"]
    E --> G["Serialization"]
    
    H["Animatable"] --> E
    H --> I["Animation"]
    
    J["Node"] --> H
    K["Component"] --> H
    L["UIElement"] --> E
    
    J --> M["CreateComponent()"]
    K --> N["GetNode()"]
    M --> K
```

Sources: [Source/Urho3D/Scene/Serializable.cpp:39-46](), [Source/Urho3D/Scene/Component.cpp:31-41](), [Source/Urho3D/UI/UIElement.cpp:76-91]()

### Event System

The event system allows for decoupled communication between engine components. Objects can subscribe to events and send events to other objects:

```cpp
// Subscribing to an event
SubscribeToEvent(E_UPDATE, URHO3D_HANDLER(MyClass, HandleUpdate));

// Sending an event
SendEvent(E_MYCUSTOMEVENT, eventData);
```

Events are identified by StringHash values and carry a VariantMap of parameters.

## Scene System

The scene system forms the backbone of the Urho3D engine, providing a hierarchical structure for organizing game objects and their behaviors.

### Scene Graph

```mermaid
flowchart TD
    A["Scene"] --> B["Root Node"]
    B --> C["Child Node 1"]
    B --> D["Child Node 2"]
    
    C --> E["Component 1"]
    C --> F["Component 2"]
    C --> G["Child Node 3"]
    
    D --> H["Component 3"]
    
    G --> I["Component 4"]
    
    subgraph "Component Types"
        J["StaticModel"]
        K["Light"]
        L["Camera"]
        M["RigidBody"]
        N["CollisionShape"]
        O["AnimatedModel"]
    end
```

Sources: [Source/Urho3D/Scene/Scene.cpp:39-75](), [Source/Urho3D/Scene/Node.cpp:27-44](), [Source/Urho3D/Scene/Node.cpp:765-775]()

### Node Class

The Node class is the fundamental building block of the scene graph and provides:

1. Hierarchical parent-child relationships
2. 3D transformation (position, rotation, scale)
3. Component management
4. Serialization and deserialization

Key methods:

| Method | Purpose |
|--------|---------|
| `CreateChild()` | Create and add a child node |
| `CreateComponent()` | Create and add a component |
| `SetPosition()`, `SetRotation()`, `SetScale()` | Set node transformation |
| `GetWorldPosition()`, `GetWorldRotation()`, `GetWorldScale()` | Get world space transformation |
| `LoadXML()`, `SaveXML()` | Serialize/deserialize to XML |
| `LoadJSON()`, `SaveJSON()` | Serialize/deserialize to JSON |

Sources: [Source/Urho3D/Scene/Node.cpp:765-775](), [Source/Urho3D/Scene/Node.cpp:889-932](), [Source/Urho3D/Scene/Node.cpp:415-535]()

### Component System

Components implement specific behaviors and are attached to nodes. This is a classic entity-component pattern that allows for flexible object composition.

Key aspects:

1. Components depend on their parent node for existence
2. Components can access their parent node to query position, etc.
3. Multiple components of the same type can be added to a node (in most cases)
4. Components can be enabled/disabled individually

```mermaid
classDiagram
    class "Node" {
        +CreateComponent()
        +GetComponent()
        +RemoveComponent()
        +GetComponents()
    }
    
    class "Component" {
        +GetNode()
        +SetEnabled()
        +IsEnabled()
        +Remove()
    }
    
    class "Drawable" {
        +UpdateBatches()
        +GetGeometry()
    }
    
    class "Camera" {
        +GetViewMatrix()
        +GetProjection()
        +GetFrustum()
    }
    
    class "Light" {
        +SetLightType()
        +SetColor()
        +SetShadowBias()
    }
    
    class "StaticModel" {
        +SetModel()
        +SetMaterial()
    }
    
    Component <|-- Drawable
    Component <|-- Camera
    Component <|-- Light
    Drawable <|-- StaticModel
    
    Node *-- Component : contains
```

Sources: [Source/Urho3D/Scene/Component.cpp:31-41](), [Source/Urho3D/Scene/Component.cpp:97-119](), [Source/Urho3D/Scene/Node.cpp:889-932]()

## Engine Lifecycle

The Engine class manages the application lifecycle, including:

1. Subsystem initialization
2. Main loop execution
3. Input handling
4. Updating subsystems
5. Rendering

```mermaid
flowchart TD
    A["Engine Constructor"] --> B["Register Core Subsystems"]
    B --> C["Initialize()"]
    C --> D["RunFrame()"]
    
    D --> E["BeginFrame()"]
    E --> F["Update()"]
    F --> G["Render()"]
    G --> H["ApplyFrameLimit()"]
    H --> I["EndFrame()"]
    
    I --> D
    
    J["Exit()"] --> K["~Engine()"]
```

Sources: [Source/Urho3D/Engine/Engine.cpp:79-147](), [Source/Urho3D/Engine/Engine.cpp:496-552]()

### RunFrame Sequence

The RunFrame method executes one iteration of the main engine loop:

1. `BeginFrame()` - Updates time and input
2. `Update()` - Updates scene and subsystems
3. `Render()` - Renders the current view
4. `ApplyFrameLimit()` - Enforces frame rate limits
5. `EndFrame()` - Finalizes the frame

The update loop propagates to all active scenes and their nodes and components.

## Serialization System

The serialization system allows engine objects to be saved to and loaded from various formats:

```mermaid
flowchart TD
    A["Serializable"] --> B["Attribute System"]
    A --> C["XML Serialization"]
    A --> D["Binary Serialization"]
    A --> E["JSON Serialization"]
    
    F["File"] --> G["Load/Save"]
    G --> C
    G --> D
    G --> E
    
    H["Scene"] --> I["LoadXML()"]
    H --> J["SaveXML()"]
    H --> K["LoadJSON()"]
    H --> L["SaveJSON()"]
    H --> M["Load()"]
    H --> N["Save()"]
    
    I --> C
    J --> C
    K --> E
    L --> E
    M --> D
    N --> D
```

Sources: [Source/Urho3D/Scene/Serializable.cpp:39-46](), [Source/Urho3D/Scene/Scene.cpp:95-246]()

The serialization system is based on attributes that are registered for each class. Each attribute defines how a property should be serialized and deserialized.

## User Interface System

The UI system forms a hierarchy similar to the scene graph, but specialized for 2D user interface elements:

```mermaid
classDiagram
    class "UIElement" {
        +SetPosition()
        +SetSize()
        +SetAlignment()
        +CreateChild()
        +RemoveChild()
    }
    
    class "BorderImage" {
        +SetTexture()
        +SetImageRect()
        +SetBorder()
    }
    
    class "Button" {
        +SetPressedOffset()
        +SetPressedColor()
    }
    
    class "ListView" {
        +AddItem()
        +RemoveItem()
        +SetSelection()
    }
    
    class "ScrollView" {
        +SetContentElement()
        +SetViewPosition()
    }
    
    UIElement <|-- BorderImage
    BorderImage <|-- Button
    UIElement <|-- ScrollView
    ScrollView <|-- ListView
    
    UIElement *-- UIElement : contains
```

Sources: [Source/Urho3D/UI/UIElement.cpp:76-91](), [Source/Urho3D/UI/UIElement.cpp:140-150](), [Source/Urho3D/UI/ListView.cpp:148-171]()

The UI system shares many architectural similarities with the scene system, including:

1. Hierarchical parent-child relationships
2. Component-like functionality
3. Event-based interaction
4. Serialization capabilities

## Resource System

The resource system manages loading, caching, and unloading of various asset types:

```mermaid
classDiagram
    class "ResourceCache" {
        +GetResource()
        +ReleaseResource()
        +ReleaseAllResources()
        +AddResourceDir()
        +AddPackageFile()
    }
    
    class "Resource" {
        +Load()
        +Save()
        +SetName()
        +GetName()
    }
    
    class "Image" {
        +SetSize()
        +GetWidth()
        +GetHeight()
    }
    
    class "Model" {
        +SetGeometry()
        +GetGeometry()
    }
    
    class "Material" {
        +SetShaderParameter()
        +SetTexture()
    }
    
    Resource <|-- Image
    Resource <|-- Model
    Resource <|-- Material
    
    ResourceCache o-- Resource : manages
```

Sources: [Source/Urho3D/Engine/Engine.cpp:346-494]()

## Conclusion

The Core Engine Architecture of Urho3D is designed around several key principles:

1. **Modularity** - Subsystems can be enabled/disabled as needed
2. **Composition over Inheritance** - Component-based design for flexibility
3. **Serialization** - Easy saving/loading of scenes and objects
4. **Event-Driven** - Decoupled communication between systems

These design patterns enable Urho3D to be both powerful and flexible, allowing developers to create a wide range of applications and games.

For more detailed information about specific subsystems and features, refer to the related wiki pages:
- [Engine Lifecycle](#3.1)
- [Scene Graph System](#3.2)
- [Core Containers](#3.3)
- [Math Library](#3.4)
- [Rendering System](#4)
- [UI and Input System](#5)

Sources: [Source/Urho3D/Engine/Engine.cpp](), [Source/Urho3D/Scene/Node.cpp](), [Source/Urho3D/Scene/Component.cpp](), [Source/Urho3D/Scene/Scene.cpp](), [Source/Urho3D/UI/UIElement.cpp]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo urho3d/urho3d · page 6 Scripting System · fetched 2026-11-12 -->

# Scripting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- Docs/AngelScriptAPI.h
- Docs/CMakeLists.txt
- Docs/Doxyfile.in
- Docs/ScriptAPI.dox
- Source/Tools/BindingGenerator/Doxyfile.in
- Source/Urho3D/.soversion
- Source/Urho3D/AngelScript/Generated_Classes.cpp
- Source/Urho3D/AngelScript/Generated_DefaultConstructors.cpp
- Source/Urho3D/AngelScript/Generated_GlobalVariables.cpp
- Source/Urho3D/AngelScript/Generated_Includes.h
- Source/Urho3D/AngelScript/Generated_Members.h
- Source/Urho3D/AngelScript/Generated_ObjectTypes.cpp
- Source/Urho3D/Base/PrimitiveTypes.cpp
- Source/Urho3D/Base/PrimitiveTypes.h
- Source/Urho3D/Graphics/CustomGeometry.cpp
- Source/Urho3D/Graphics/CustomGeometry.h
- Source/Urho3D/Graphics/Drawable.cpp
- Source/Urho3D/Graphics/Drawable.h
- Source/Urho3D/Graphics/Geometry.cpp
- Source/Urho3D/Graphics/Geometry.h
- Source/Urho3D/Graphics/StaticModel.cpp
- Source/Urho3D/Graphics/StaticModel.h
- Source/Urho3D/Graphics/StaticModelGroup.cpp
- Source/Urho3D/Graphics/StaticModelGroup.h
- Source/Urho3D/Graphics/TerrainPatch.cpp
- Source/Urho3D/Graphics/TerrainPatch.h
- Source/Urho3D/UI/MessageBox.cpp
- Source/Urho3D/UI/MessageBox.h

</details>



The Urho3D Scripting System provides a way to write game logic and extend engine functionality using scripting languages rather than C++. This enables faster development cycles, runtime modifications, and makes the engine more accessible to users with limited C++ experience. Urho3D supports two scripting languages: AngelScript and Lua.

## Architecture Overview

The scripting system consists of two main subsystems: Script (for AngelScript) and LuaScript (for Lua). Both subsystems provide similar functionality but with separate implementations tailored to their respective language features and conventions.

Title: Scripting System Architecture

```mermaid
graph TD
    subgraph "Core Engine"
        Engine["Engine"]
        EventSystem["Event System"]
        Resource["Resource System"]
    end
    
    subgraph "Scripting Subsystems"
        Script["Script Subsystem"]
        LuaScript["LuaScript Subsystem"]
    end
    
    subgraph "Script Engines"
        AngelScriptEngine["AngelScript Engine"]
        LuaEngine["Lua Engine"]
    end
    
    subgraph "API Bindings"
        ASBindings["AngelScript Bindings"]
        LuaBindings["Lua Bindings"]
    end
    
    subgraph "Script Components"
        ScriptInstance["ScriptInstance\nComponent"]
        LuaScriptComponent["LuaScript\nComponent"]
    end
    
    subgraph "Script Resources"
        ScriptFile["ScriptFile\nResource"]
        LuaFile["LuaFile\nResource"]
    end
    
    Engine --> Script
    Engine --> LuaScript
    
    Script --> AngelScriptEngine
    Script --> ASBindings
    Script --> ScriptFile
    Script --> ScriptInstance
    
    LuaScript --> LuaEngine
    LuaScript --> LuaBindings
    LuaScript --> LuaFile
    LuaScript --> LuaScriptComponent
    
    ScriptInstance -- "Events" --> EventSystem
    LuaScriptComponent -- "Events" --> EventSystem
    
    Resource --> ScriptFile
    Resource --> LuaFile
```

Sources:
- The Scripting System Architecture diagram from the context
- [Source/Urho3D/AngelScript/Generated_Members.h]()/[Source/Urho3D/AngelScript/Generated_Classes.cpp]()

## Core Scripting Features

Both AngelScript and Lua implementations provide the following key features:

1. **Engine API Bindings**: Most of Urho3D's classes, methods, and properties are exposed to scripts
2. **Event Subscription**: Scripts can subscribe to and send events using the event system
3. **Script Components**: Components that can be added to scene nodes to execute script code
4. **Resource Management**: Script files are loaded and cached as resources
5. **Hot Reloading**: Changes to script files can be detected and reloaded at runtime

## AngelScript Integration

AngelScript is a statically-typed scripting language with C++-like syntax. It's tightly integrated with Urho3D and provides access to most of the engine's functionality.

Title: AngelScript Binding System

```mermaid
graph TD
    subgraph "Generated Binding Files"
        GenClasses["Generated_Classes.cpp"]
        GenMembers["Generated_Members.h"]
        GenGlobals["Generated_GlobalVariables.cpp"]
        GenTypes["Generated_ObjectTypes.cpp"]
        GenConstructors["Generated_DefaultConstructors.cpp"]
    end
    
    subgraph "Registration Functions"
        RegisterClasses["Register_X Functions"]
        RegisterMembers["RegisterMembers_X Functions"]
        RegisterGlobals["RegisterGlobalProperty/Function"]
        RegisterTypes["RegisterObjectType"]
        RegisterConstructors["RegisterObjectBehaviour"]
    end
    
    subgraph "AngelScript Engine"
        ASEngine["asIScriptEngine"]
    end
    
    ScriptAPI["ScriptAPI.dox\n(Documentation)"]
    Manual["Manual.h\n(Manual Bindings)"]
    
    GenClasses --> RegisterClasses
    GenMembers --> RegisterMembers
    GenGlobals --> RegisterGlobals
    GenTypes --> RegisterTypes
    GenConstructors --> RegisterConstructors
    
    RegisterClasses --> ASEngine
    RegisterMembers --> ASEngine
    RegisterGlobals --> ASEngine
    RegisterTypes --> ASEngine
    RegisterConstructors --> ASEngine
    
    Manual --> ASEngine
    ScriptAPI -- "Documents" --> ASEngine
```

Sources:
- [Source/Urho3D/AngelScript/Generated_Classes.cpp]()/[Source/Urho3D/AngelScript/Generated_Members.h]()
- [Source/Urho3D/AngelScript/Generated_GlobalVariables.cpp]()/[Source/Urho3D/AngelScript/Generated_ObjectTypes.cpp]()
- [Docs/AngelScriptAPI.h]()/[Docs/ScriptAPI.dox]()

### AngelScript API Bindings

The engine's API is exposed to AngelScript through automatically generated binding code. This includes:

- Classes and structs (`Generated_Classes.cpp`, `Generated_ObjectTypes.cpp`)
- Member functions and properties (`Generated_Members.h`)
- Global variables and functions (`Generated_GlobalVariables.cpp`)
- Default constructors (`Generated_DefaultConstructors.cpp`)

The bindings are comprehensive, providing access to most of Urho3D's functionality, including:

- Scene management
- Graphics and rendering
- Input handling
- Physics
- Audio
- Networking
- Resource loading
- UI system

### ScriptInstance Component

The `ScriptInstance` component enables attaching AngelScript code to scene nodes. The component can:

1. Load and execute script objects
2. Pass method calls to script objects
3. Handle events and forward them to script event handlers
4. Allow access to script object variables from C++

## Lua Integration

Lua is a dynamically-typed scripting language known for its simplicity and embeddability. The Urho3D Lua integration provides similar functionality to the AngelScript integration but with syntax and conventions appropriate for Lua.

### Lua API Bindings

The Lua API bindings are generated using a combination of tolua++ (a tool that generates Lua bindings from C++ headers) and package definition files (`.pkg`). The bindings expose the Urho3D API to Lua, allowing scripts to access engine functionality.

### LuaScript Component

The `LuaScript` component enables attaching Lua code to scene nodes, providing similar functionality to the `ScriptInstance` component but for Lua scripts.

## Event System Integration

A key feature of the scripting system is its tight integration with Urho3D's event system. Scripts can both subscribe to events and send events, enabling communication between different parts of the application.

Title: Script Event Handling

```mermaid
graph TD
    subgraph "Engine Core"
        EventSender["Event Sender (Any Object)"]
        EventSystem["Event System"]
    end
    
    subgraph "AngelScript"
        ASComponent["ScriptInstance Component"]
        ASEventHandler["AngelScript Event Handler"]
        ASFunction["AngelScript Function"]
    end
    
    subgraph "Lua"
        LuaComponent["LuaScript Component"]
        LuaEventHandler["Lua Event Handler"]
        LuaFunction["Lua Function"]
    end
    
    EventSender --> |"SendEvent()"| EventSystem
    
    ASComponent --> |"SubscribeToEvent()"| EventSystem
    EventSystem --> |"Event Data"| ASEventHandler
    ASEventHandler --> ASFunction
    
    LuaComponent --> |"SubscribeToEvent()"| EventSystem
    EventSystem --> |"Event Data"| LuaEventHandler
    LuaEventHandler --> LuaFunction
```

Sources:
- [Docs/ScriptAPI.dox:6-968]()

### Available Events

Urho3D provides a wide range of events that scripts can subscribe to, including:

- Engine lifecycle events (BeginFrame, Update, PostUpdate)
- Input events (KeyDown, MouseMove, etc.)
- Physics events (PhysicsCollision, etc.)
- UI events (Click, TextChanged, etc.)
- Network events (ClientConnected, NetworkMessage, etc.)
- Resource events (ResourceLoaded, etc.)
- Scene events (NodeAdded, ComponentAdded, etc.)

A comprehensive list of available events is documented in `ScriptAPI.dox`.

### Event Subscription in Scripts

Both AngelScript and Lua scripts can subscribe to events using the following pattern:

**AngelScript:**
```
SubscribeToEvent("EventName", "HandleEvent");

void HandleEvent(StringHash eventType, VariantMap& eventData)
{
    // Handle the event
}
```

**Lua:**
```
self:SubscribeToEvent("EventName", "HandleEvent")

function HandleEvent(eventType, eventData)
    -- Handle the event
end
```

## API Bindings Generation

The API bindings for both scripting languages are largely generated automatically to ensure consistency with the C++ API and to reduce manual maintenance.

### AngelScript Binding Generation

AngelScript bindings are generated through:

1. **Automatic generation**: A binding generator tool processes the C++ headers and generates binding code
2. **Manual additions**: Complex cases that can't be automatically bound are handled manually
3. **Registration functions**: The generated code includes functions to register classes, methods, and properties with the AngelScript engine

The generated files include:
- `Generated_Classes.cpp`: Class registration
- `Generated_Members.h`: Member registration
- `Generated_GlobalVariables.cpp`: Global variable registration
- `Generated_ObjectTypes.cpp`: Object type registration
- `Generated_DefaultConstructors.cpp`: Default constructor registration

Sources:
- [Source/Urho3D/AngelScript/Generated_Classes.cpp:1-13]()
- [Source/Urho3D/AngelScript/Generated_Members.h:1-9]()
- [Source/Urho3D/AngelScript/Generated_GlobalVariables.cpp:1-11]()
- [Source/Urho3D/AngelScript/Generated_ObjectTypes.cpp:1-9]()
- [Source/Urho3D/AngelScript/Generated_DefaultConstructors.cpp:1-9]()

### Lua Binding Generation

Lua bindings are generated using tolua++, which processes package definition files (`.pkg`) that specify which C++ classes and functions to expose to Lua.

## Working with Scripts

### Creating a Script Component

To add script functionality to a node:

1. Create a `ScriptInstance` or `LuaScript` component
2. Set the script file to execute
3. (Optional) Set script attributes

Example (C++):
```cpp
Node* node = scene->CreateChild("ScriptNode");
auto* scriptInstance = node->CreateComponent<ScriptInstance>();
scriptInstance->CreateObject("MyScript");
```

### Script Event Handling

Scripts can subscribe to events from various event senders, including:

- Global events (SubscribeToEvent)
- Node events (SubscribeToNodeEvent)
- Component events (SubscribeToComponentEvent)

The event handler receives the event type and a map of event data parameters specific to the event.

## Script Resources

Both AngelScript and Lua scripts are loaded as resources through the resource cache system.

| Resource Type | Description |
|---------------|-------------|
| ScriptFile    | AngelScript file resource |
| LuaFile       | Lua file resource |

These resources are loaded, cached, and managed like other engine resources, allowing for:
- Hot reloading when files change
- Automatic dependency tracking
- Resource optimization through the resource cache

## Debugging Support

Urho3D provides debugging support for scripts:

- AngelScript integrates with the AngelScript debugger
- Lua scripts can be debugged using standard Lua debugging tools

## Conclusion

The Urho3D Scripting System offers a powerful way to extend the engine with AngelScript or Lua code. Through comprehensive API bindings, tight integration with the event system, and script components, developers can write game logic and engine extensions without modifying the C++ codebase.

Whether you prefer the statically-typed, C++-like syntax of AngelScript or the dynamic, lightweight nature of Lua, Urho3D provides the tools and infrastructure to make scripting a core part of your development workflow.

Sources:
- [Source/Urho3D/AngelScript/Generated_Classes.cpp]()
- [Source/Urho3D/AngelScript/Generated_Members.h]()
- [Source/Urho3D/AngelScript/Generated_GlobalVariables.cpp]()
- [Docs/AngelScriptAPI.h]()
- [Docs/ScriptAPI.dox]()

---


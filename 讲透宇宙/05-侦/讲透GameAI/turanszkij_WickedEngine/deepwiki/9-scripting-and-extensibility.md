<!-- source: DeepWiki mcp.deepwiki.com · repo turanszkij/WickedEngine · page 9 Scripting and Extensibility · fetched 2026-11-12 -->

# Scripting and Extensibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- WickedEngine/WickedEngine.h
- WickedEngine/wiLua.cpp
- WickedEngine/wiLua.h
- WickedEngine/wiLua_Globals.h
- WickedEngine/wiRenderer_BindLua.cpp
- WickedEngine/wiRenderer_BindLua.h

</details>



## Purpose and Scope

WickedEngine provides comprehensive Lua scripting support for runtime control of engine systems. Scripts can manipulate scenes, control rendering parameters, handle input, manage physics, and create interactive behaviors through a coroutine-based process management system. This page documents the core scripting infrastructure, including Lua state management, script execution, process lifecycle, and the signal-based synchronization system.

For detailed documentation of specific API bindings, see:
- **Lua Integration** - Low-level Lua state management and execution ([9.1](#9.1))
- **Renderer Scripting API** - Rendering control and debug drawing ([9.2](#9.2))
- **Scene Scripting API** - Entity creation and scene manipulation ([9.3](#9.3))

---

## Architecture Overview

The scripting system is built around a global Lua state that persists throughout the application's lifetime. Engine subsystems expose functionality to Lua through binding layers that wrap C++ APIs with Lua-callable functions. Scripts execute as coroutines, enabling cooperative multitasking with signal-based synchronization to engine update cycles.

### Lua State and Bound Subsystems

```mermaid
graph TB
    LuaState["lua_State*<br/>(Global Singleton)"]
    
    subgraph "Initialization"
        Init["wi::lua::Initialize()"]
        LuaLibs["luaL_openlibs()"]
        Globals["wiLua_Globals<br/>(Injected Script)"]
    end
    
    subgraph "Bound Subsystems"
        RendererBind["wi::lua::renderer::Bind()"]
        SceneBind["wi::lua::scene::Bind()"]
        InputBind["Input_BindLua::Bind()"]
        AudioBind["Audio_BindLua::Bind()"]
        PhysicsBind["Physics_BindLua::Bind()"]
        MathBind["Vector_BindLua::Bind()<br/>Matrix_BindLua::Bind()"]
        RenderPathBind["RenderPath3D_BindLua::Bind()"]
        OtherBinds["Network, Async, Video<br/>Texture, Sprite, GUI..."]
    end
    
    subgraph "Core Functions"
        DoFile["dofile()<br/>Internal_DoFile()"]
        DoBinary["dobinaryfile()<br/>Internal_DoBinaryFile()"]
        RunProcess["runProcess()<br/>Internal_runProcess()"]
        Signal["signal()<br/>waitSignal()"]
    end
    
    Init --> LuaLibs
    LuaLibs --> LuaState
    Init --> Globals
    Globals --> LuaState
    
    Init --> RendererBind
    Init --> SceneBind
    Init --> InputBind
    Init --> AudioBind
    Init --> PhysicsBind
    Init --> MathBind
    Init --> RenderPathBind
    Init --> OtherBinds
    
    RendererBind --> LuaState
    SceneBind --> LuaState
    InputBind --> LuaState
    AudioBind --> LuaState
    PhysicsBind --> LuaState
    MathBind --> LuaState
    RenderPathBind --> LuaState
    OtherBinds --> LuaState
    
    DoFile --> LuaState
    DoBinary --> LuaState
    RunProcess --> LuaState
    Signal --> LuaState
```

**Sources:** [WickedEngine/wiLua.cpp:267-320](), [WickedEngine/wiLua.h:21-23](), [WickedEngine/wiLua_Globals.h:3-284]()

The Lua state is initialized once via `wi::lua::Initialize()` and remains active for the application's lifetime. Standard Lua libraries are loaded via `luaL_openlibs()`, followed by injection of the `wiLua_Globals` script which provides helper functions and coroutine management utilities. All subsystem bindings register their functions and types into this global state.

---

## Script Execution Methods

WickedEngine provides multiple execution paths for Lua scripts, each suited to different use cases. All scripts can be assigned a unique Process ID (PID) for tracking and management.

### Execution Path Overview

```mermaid
graph LR
    subgraph "Entry Points"
        RunFile["wi::lua::RunFile(filename)"]
        RunText["wi::lua::RunText(script)"]
        RunBinary["wi::lua::RunBinaryFile(filename)"]
        DoFile["dofile(filename)<br/>(Lua-side)"]
    end
    
    subgraph "Processing"
        AttachParams["AttachScriptParameters()"]
        LoadString["luaL_loadstring()"]
        LoadBuffer["luaL_loadbuffer()"]
    end
    
    subgraph "Execution"
        PCall["lua_pcall()"]
        PID["PID Assignment"]
        ErrorHandler["PostErrorMsg()"]
    end
    
    subgraph "Tracking"
        ProcessesPID["PROCESSES_PID[pid]"]
        ProcessesFile["PROCESSES_FILE[file]"]
        ProcessesData["PROCESSES_DATA[pid]"]
    end
    
    RunFile --> AttachParams
    DoFile --> AttachParams
    AttachParams --> LoadString
    RunText --> LoadString
    RunBinary --> LoadBuffer
    
    LoadString --> PCall
    LoadBuffer --> PCall
    
    PCall --> PID
    PID --> ProcessesPID
    PID --> ProcessesFile
    PID --> ProcessesData
    
    PCall -.->|on error| ErrorHandler
```

**Sources:** [WickedEngine/wiLua.cpp:132-189](), [WickedEngine/wiLua.cpp:190-224](), [WickedEngine/wiLua.cpp:328-376](), [WickedEngine/wiLua_Globals.h:142-216]()

### Script Parameter Attachment

When a script is executed via `dofile()` or `RunFile()`, the system injects local helper functions into the script's environment:

| Function | Purpose |
|----------|---------|
| `script_file()` | Returns the file path of the current script |
| `script_pid()` | Returns the unique Process ID as a string |
| `script_dir()` | Returns the directory containing the script |
| `runProcess(func)` | Creates a tracked coroutine with PID association |

The injection also initializes the `PROCESSES_DATA[pid]` table if it doesn't exist, with an `_INITIALIZED` counter to track script initialization state across reloads.

**Sources:** [WickedEngine/wiLua.cpp:102-130]()

### Binary Script Compilation

Scripts can be precompiled to Lua bytecode for faster loading and optional obfuscation:

```
Compilation: Lua Source Text → lua_dump() → Binary Data → File
Execution:   Binary File → luaL_loadbuffer() → lua_pcall()
```

The `compilebinaryfile(src, dst)` function compiles a source file to binary format. Binary scripts execute identically to source scripts but skip the parsing step.

**Sources:** [WickedEngine/wiLua.cpp:206-224](), [WickedEngine/wiLua.cpp:649-685](), [WickedEngine/wiLua.h:197-202]()

---

## Process Management and Coroutines

The scripting system uses Lua coroutines to enable concurrent execution of multiple scripts with cooperative multitasking. Each coroutine can be suspended and resumed based on time delays or signals.

### Process Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: runProcess(func)
    Created --> Running: coroutine.resume()
    Running --> Suspended_Time: waitSeconds(n)
    Running --> Suspended_Signal: waitSignal(name)
    Running --> Terminated: function returns
    Suspended_Time --> Running: wakeUpWaitingThreads()
    Suspended_Signal --> Running: signal(name)
    Terminated --> [*]
    
    Running --> Error: Lua error
    Error --> [*]: PostErrorMsg()
```

**Sources:** [WickedEngine/wiLua_Globals.h:35-77](), [WickedEngine/wiLua_Globals.h:89-120](), [WickedEngine/wiLua_Globals.h:148-171]()

### Process Tracking Tables

Scripts are tracked in three global Lua tables:

| Table | Key | Value | Purpose |
|-------|-----|-------|---------|
| `PROCESSES_PID` | PID (string) | `{filename, {coroutines...}}` | Track all coroutines by PID |
| `PROCESSES_FILE` | Filename (string) | `{pid → 1, ...}` | Track all PIDs using a file |
| `PROCESSES_DATA` | PID (string) | User data table | Persistent storage per script instance |

The `PROCESSES_DATA` table is particularly useful for maintaining state across script restarts. Each script can store arbitrary data in `PROCESSES_DATA[script_pid()]` which persists even if the script is killed and reloaded.

**Sources:** [WickedEngine/wiLua_Globals.h:142-171](), [WickedEngine/wiLua.cpp:102-130]()

### Process Termination

Processes can be terminated individually or in groups:

| Function | Scope | Preserves Data |
|----------|-------|----------------|
| `killProcesses()` | All processes | No - clears all tables |
| `killProcess(co)` | Single coroutine | Depends on caller |
| `killProcessPID(pid)` | All coroutines with PID | Yes if optional arg provided |
| `killProcessPID(pid, true)` | All coroutines with PID | No - clears `PROCESSES_DATA[pid]` |
| `killProcessFile(file)` | All PIDs using file | No - clears all associated data |
| `killProcessFile(file, true)` | All PIDs using file | Yes - preserves `PROCESSES_DATA` |

**Sources:** [WickedEngine/wiLua_Globals.h:123-216](), [WickedEngine/wiLua.cpp:418-421]()

---

## Signal System and Synchronization

The signal system provides event-based coordination between coroutines and synchronization with the engine's update loop. Coroutines can suspend execution until specific signals are emitted.

### Signal Flow

```mermaid
sequenceDiagram
    participant Script as Lua Script
    participant WAITING_ON_SIGNAL
    participant Engine as C++ Engine
    
    Script->>WAITING_ON_SIGNAL: waitSignal("my_event")
    Note over Script: Coroutine suspended
    
    Engine->>Engine: wi::lua::Update()
    Engine->>WAITING_ON_SIGNAL: signal("wickedengine_update_tick")
    
    WAITING_ON_SIGNAL->>Script: coroutine.resume()
    Note over Script: Coroutine resumes
    
    Script->>Script: Do work...
    Script->>WAITING_ON_SIGNAL: waitSignal("my_event")
    Note over Script: Suspended again
    
    Engine->>WAITING_ON_SIGNAL: Signal("my_event")
    WAITING_ON_SIGNAL->>Script: coroutine.resume()
    Note over Script: Resumes again
```

**Sources:** [WickedEngine/wiLua_Globals.h:89-120](), [WickedEngine/wiLua.cpp:382-416]()

### Engine Tick Synchronization

Three special signals synchronize with the engine's update cycle:

| Function (Lua) | Signal Name | C++ Caller | Update Phase |
|----------------|-------------|------------|--------------|
| `fixedupdate()` | `"wickedengine_fixed_update_tick"` | `wi::lua::FixedUpdate()` | Physics tick (fixed timestep) |
| `update()` | `"wickedengine_update_tick"` | `wi::lua::Update()` | Frame update (variable timestep) |
| `render()` | `"wickedengine_render_tick"` | `wi::lua::Render()` | Render tick |

Scripts commonly use these to implement frame-synchronized behavior:

```lua
-- Typical game loop pattern in Lua
runProcess(function()
    while true do
        update()  -- Wait for next frame
        -- Update logic here
    end
end)
```

**Sources:** [WickedEngine/wiLua_Globals.h:228-241](), [WickedEngine/wiLua.cpp:401-416]()

### Time-Based Waiting

In addition to signals, scripts can suspend based on elapsed time:

```lua
waitSeconds(2.5)  -- Suspend for 2.5 seconds
```

The `setDeltaTime(dt)` function is called each frame from C++ to track time and wake suspended coroutines. Internally, `WAITING_ON_TIME` maps coroutines to their wakeup time, checked by `wakeUpWaitingThreads(deltaTime)`.

**Sources:** [WickedEngine/wiLua_Globals.h:35-77](), [WickedEngine/wiLua_Globals.h:218-226](), [WickedEngine/wiLua.cpp:382-390]()

---

## Exposed API Overview

The engine exposes a comprehensive set of APIs to Lua scripts across multiple subsystems. The binding layer uses C++ wrapper functions that convert between Lua stack values and C++ types.

### Bound Subsystems Summary

| Namespace/Type | Description | Detailed Docs |
|----------------|-------------|---------------|
| `renderer` | Rendering control, debug drawing, graphics settings | [9.2](#9.2) |
| `scene` | Entity creation, component manipulation, queries | [9.3](#9.3) |
| `input` | Keyboard, mouse, gamepad input queries | - |
| `audio` | Sound creation, playback control | - |
| `physics` | Collision queries, rigid body forces | - |
| `Vector`, `Matrix` | Math operations for transforms | - |
| `RenderPath3D` | Pipeline configuration, post-processing | - |
| `Application` | Window management, render path switching | - |
| `Texture` | Texture resource management | - |

**Sources:** [WickedEngine/wiLua.cpp:292-318]()

### Common Binding Patterns

Binding layers follow consistent patterns for exposing C++ functionality:

1. **Functions**: Registered via `wi::lua::RegisterFunc(name, function)`
2. **Classes**: Registered via Luna template system with methods and properties
3. **Argument Extraction**: Via `SGetInt()`, `SGetFloat()`, `SGetString()`, etc.
4. **Return Values**: Via `SSetInt()`, `SSetFloat()`, `SSetString()`, etc.
5. **Error Handling**: Via `SError()` which logs to backlog and optionally returns to editor

Example from renderer bindings:

```
Lua Call:  SetGameSpeed(2.0)
Binding:   wi::lua::renderer::SetGameSpeed(L)
           ↓ SGetFloat(L, 1) extracts 2.0
           ↓ wi::renderer::SetGameSpeed(2.0) calls C++
C++ Code:  Sets internal game speed variable
```

**Sources:** [WickedEngine/wiRenderer_BindLua.cpp:37-49](), [WickedEngine/wiLua.h:66-128]()

---

## Error Handling and Editor Integration

The scripting system includes robust error handling with automatic logging and optional editor recovery features.

### Error Reporting Flow

```mermaid
graph TD
    LuaError["Lua Error<br/>(runtime or syntax)"]
    PCall["lua_pcall() returns error"]
    PostError["PostErrorMsg(L)"]
    LuaStack["lua_tostring(L, -1)"]
    Backlog["wi::backlog::post()<br/>(LogLevel::Error)"]
    ReturnEditor["ReturnToEditor(L)"]
    KillProc["KillProcesses()"]
    ActivatePath["application->ActivatePath(editorRenderPath)"]
    
    LuaError --> PCall
    PCall --> PostError
    PostError --> LuaStack
    LuaStack --> Backlog
    PostError --> ReturnEditor
    ReturnEditor --> KillProc
    ReturnEditor --> ActivatePath
```

**Sources:** [WickedEngine/wiLua.cpp:75-89](), [WickedEngine/wiLua.cpp:629-647]()

### Editor Integration

When `EnableEditorFunctionality(application, renderpath)` is called, scripts gain access to two special functions:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `IsThisEditor()` | Returns true if editor context is available | Checks if `editorApplication != nullptr` |
| `ReturnToEditor()` | Kills all scripts and switches to editor render path | Calls `KillProcesses()` and `application->ActivatePath()` |

This enables scripts to be tested in the editor with automatic recovery on errors. When a script error occurs, `PostErrorMsg()` automatically calls `ReturnToEditor()`, preventing the engine from getting stuck in a broken script state.

**Sources:** [WickedEngine/wiLua.cpp:56-73](), [WickedEngine/wiLua.cpp:687-691]()

### Custom Error Messages

Binding functions can generate custom error messages via `SError()`:

```cpp
if (argc < 1) {
    wi::lua::SError(L, "DrawLine(Vector start, Vector end) not enough arguments!");
    return 0;
}
```

This automatically retrieves the line number from the Lua debug stack and formats the error message with `[Lua Error]` prefix before posting to the backlog.

**Sources:** [WickedEngine/wiLua.cpp:629-647](), [WickedEngine/wiRenderer_BindLua.cpp:383-386]()

---

## Utility Functions and Helpers

The `wiLua_Globals` script provides numerous helper functions that extend Lua's standard library with engine-specific and convenience utilities.

### Mathematical Helpers

| Function | Purpose |
|----------|---------|
| `math.lerp(a, b, t)` | Linear interpolation |
| `math.inverse_lerp(a, b, pos)` / `math.inverselerp(a, b, pos)` | Inverse linear interpolation |
| `math.clamp(x, min, max)` | Clamp value to range |
| `math.saturate(x)` | Clamp to [0, 1] |
| `math.round(x)` | Round to nearest integer |

### Script Introspection

| Function | Purpose |
|----------|---------|
| `Script_Initialized(pid)` | Check if script with PID has completed initialization |
| `getDeltaTime()` | Get frame delta time in seconds |
| `len(table)` | Get count of table elements (including non-sequential) |
| `getprops(object)` | Print all metatable entries for debugging |

**Sources:** [WickedEngine/wiLua_Globals.h:9-29](), [WickedEngine/wiLua_Globals.h:174-180](), [WickedEngine/wiLua_Globals.h:218-226](), [WickedEngine/wiLua_Globals.h:243-271]()

---

## Initialization Sequence

The complete initialization sequence for the scripting system:

```mermaid
sequenceDiagram
    participant App as Application
    participant Lua as wi::lua
    participant State as lua_State
    participant Bindings as Subsystem Bindings
    
    App->>Lua: Initialize()
    Lua->>State: luaL_newstate()
    Lua->>State: luaL_openlibs()
    Lua->>Lua: RegisterFunc("dofile", Internal_DoFile)
    Lua->>Lua: RegisterFunc("dobinaryfile", Internal_DoBinaryFile)
    Lua->>State: RunText(wiLua_Globals)
    Note over State: Global functions now available
    
    Lua->>Bindings: Vector_BindLua::Bind()
    Lua->>Bindings: Matrix_BindLua::Bind()
    Lua->>Bindings: renderer::Bind()
    Lua->>Bindings: scene::Bind()
    Lua->>Bindings: Input_BindLua::Bind()
    Lua->>Bindings: Audio_BindLua::Bind()
    Lua->>Bindings: ... (others)
    
    Note over State: All subsystems bound
    
    App->>Lua: RunFile("startup.lua")
    Lua->>State: AttachScriptParameters()
    Lua->>State: luaL_loadstring()
    Lua->>State: lua_pcall()
```

**Sources:** [WickedEngine/wiLua.cpp:267-321]()

The initialization completes in approximately 10-20ms on typical hardware, as indicated by the timer logged at the end of `Initialize()`. The Lua state remains resident for the entire application lifetime, and all scripts share this global state.

---

## Summary

WickedEngine's scripting system provides:

- **Global Lua State** - Single persistent state with comprehensive engine bindings
- **Multiple Execution Paths** - Text scripts, binary scripts, and inline code execution
- **Process Management** - PID-tracked coroutines with file-based grouping
- **Signal System** - Event-based coordination and engine tick synchronization
- **Time-Based Waiting** - Frame-independent delays via `waitSeconds()`
- **Comprehensive APIs** - Access to rendering, scene, input, audio, physics, and more
- **Error Recovery** - Automatic logging and optional editor return on errors
- **Binary Compilation** - Optional precompilation for performance and obfuscation

For detailed API documentation of specific subsystems, refer to the child pages covering Lua integration ([9.1](#9.1)), renderer bindings ([9.2](#9.2)), and scene bindings ([9.3](#9.3)).

---


<!-- source: DeepWiki mcp.deepwiki.com · repo cheat-engine/cheat-engine · page 5 Scripting System · fetched 2026-11-16 -->

# Scripting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cheat Engine/CEFuncProc.pas](Cheat Engine/CEFuncProc.pas)
- [Cheat Engine/LuaCaller.pas](Cheat Engine/LuaCaller.pas)
- [Cheat Engine/LuaClass.pas](Cheat Engine/LuaClass.pas)
- [Cheat Engine/LuaHandler.pas](Cheat Engine/LuaHandler.pas)
- [Cheat Engine/LuaObject.pas](Cheat Engine/LuaObject.pas)
- [Cheat Engine/LuaStructure.pas](Cheat Engine/LuaStructure.pas)
- [Cheat Engine/LuaThread.pas](Cheat Engine/LuaThread.pas)
- [Cheat Engine/MainUnit.lfm](Cheat Engine/MainUnit.lfm)
- [Cheat Engine/MainUnit.pas](Cheat Engine/MainUnit.pas)
- [Cheat Engine/MainUnit2.pas](Cheat Engine/MainUnit2.pas)
- [Cheat Engine/betterControls/newmainmenu.pas](Cheat Engine/betterControls/newmainmenu.pas)
- [Cheat Engine/bin/autorun/threadsafegui.lua](Cheat Engine/bin/autorun/threadsafegui.lua)
- [Cheat Engine/bin/main.lua](Cheat Engine/bin/main.lua)
- [Cheat Engine/cheatengine.lpi](Cheat Engine/cheatengine.lpi)
- [Cheat Engine/cheatengine.lpr](Cheat Engine/cheatengine.lpr)
- [Cheat Engine/formsettingsunit.lfm](Cheat Engine/formsettingsunit.lfm)
- [Cheat Engine/formsettingsunit.lrt](Cheat Engine/formsettingsunit.lrt)
- [Cheat Engine/formsettingsunit.pas](Cheat Engine/formsettingsunit.pas)
- [Cheat Engine/frmluaengineunit.lfm](Cheat Engine/frmluaengineunit.lfm)
- [Cheat Engine/frmluaengineunit.lrt](Cheat Engine/frmluaengineunit.lrt)
- [Cheat Engine/frmluaengineunit.pas](Cheat Engine/frmluaengineunit.pas)
- [Cheat Engine/lua/lua.pas](Cheat Engine/lua/lua.pas)
- [Cheat Engine/memscan.pas](Cheat Engine/memscan.pas)

</details>



The Scripting System provides comprehensive Lua scripting capabilities throughout Cheat Engine, enabling users to automate complex workflows, extend functionality, create custom GUIs, and integrate with all major subsystems. This system serves as the primary extensibility mechanism, exposing nearly all of Cheat Engine's internal functionality through a unified Lua API.

For information about .NET/Mono integration specifically, see [.NET/Mono Integration](#5.4). For custom GUI creation, see [Form Designer](#5.5). For the complete Lua API reference, see [Lua API Reference](#5.2).

## Core Architecture

The scripting system is built around a thread-safe Lua state management system that integrates deeply with Cheat Engine's event-driven architecture. The system provides both global and thread-local Lua states to handle different execution contexts.

```mermaid
graph TB
    subgraph "Core Lua Infrastructure"
        LuaHandler["LuaHandler"]
        LuaVM["_LuaVM (Global State)"]
        ThreadLuaVM["Thread_LuaVM (Thread-local)"]
        LuaCS["_LuaCS (Critical Section)"]
    end
    
    subgraph "Event System"
        LuaCaller["LuaCaller"]
        EventDispatch["Event Dispatching"]
        CallbackMgmt["Callback Management"]
    end
    
    subgraph "Object System"
        LuaClass["LuaClass"]
        LuaObject["LuaObject"]
        MetaTable["MetaTable Management"]
        GarbageCollect["Garbage Collection"]
    end
    
    subgraph "Execution Environment"
        LuaEngine["frmLuaEngine (GUI)"]
        ScriptExec["Script Execution"]
        DebugSystem["Debug System"]
        ErrorHandle["Error Handling"]
    end
    
    LuaHandler --> LuaVM
    LuaHandler --> ThreadLuaVM
    LuaVM --> LuaCS
    ThreadLuaVM --> LuaCS
    
    LuaCaller --> EventDispatch
    EventDispatch --> CallbackMgmt
    
    LuaClass --> MetaTable
    LuaObject --> LuaClass
    MetaTable --> GarbageCollect
    
    LuaEngine --> ScriptExec
    ScriptExec --> DebugSystem
    ScriptExec --> ErrorHandle
    
    LuaHandler --> LuaCaller
    LuaHandler --> LuaClass
    LuaHandler --> LuaEngine
```

**Sources:** [Cheat Engine/LuaHandler.pas:43-48](), [Cheat Engine/LuaHandler.pas:188-213](), [Cheat Engine/LuaCaller.pas:19-28]()

## Lua State Management

The system uses a sophisticated thread-safe Lua state management approach with both global and thread-local states:

```mermaid
graph LR
    subgraph "State Initialization"
        MainLua["_LuaVM (Main State)"]
        InitLua["InitializeLua()"]
        InitScripts["InitializeLuaScripts()"]
    end
    
    subgraph "Thread Management"
        GetLuaState["GetLuaState()"]
        ThreadState["Thread_LuaVM"]
        ThreadRef["Thread_LuaRef"]
        NewThread["lua_newthread()"]
    end
    
    subgraph "Critical Sections"
        LuaCS["_LuaCS"]
        RefCS["luarefcs"]
        SafeAccess["Thread-Safe Access"]
    end
    
    subgraph "Script Loading"
        MainScript["main.lua"]
        AutorunPath["autorun/*.lua"]
        CustomPath["autorun/custom/*.lua"]
    end
    
    InitLua --> MainLua
    InitLua --> InitScripts
    InitScripts --> MainScript
    InitScripts --> AutorunPath
    InitScripts --> CustomPath
    
    GetLuaState --> ThreadState
    GetLuaState --> NewThread
    NewThread --> ThreadRef
    
    MainLua --> LuaCS
    ThreadState --> LuaCS
    LuaCS --> SafeAccess
    ThreadRef --> RefCS
```

The `GetLuaState()` function creates thread-local Lua states on demand, ensuring thread safety while allowing concurrent script execution. Each thread gets its own Lua state derived from the main state.

**Sources:** [Cheat Engine/LuaHandler.pas:188-213](), [Cheat Engine/LuaHandler.pas:751-859](), [Cheat Engine/LuaHandler.pas:234-247]()

## Event System and Callbacks

The event system bridges Cheat Engine's native events with Lua callbacks through the `LuaCaller` class, which provides type-safe event handling:

```mermaid
graph TB
    subgraph "Event Types"
        NotifyEvent["NotifyEvent"]
        MouseEvent["MouseEvent"] 
        KeyEvent["KeyEvent"]
        LVEvent["ListView Events"]
        MemRecEvent["MemoryRecord Events"]
        CustomEvent["Custom Events"]
    end
    
    subgraph "LuaCaller Bridge"
        LuaCaller["LuaCaller"]
        CanRun["canRun()"]
        LuaRoutine["luaroutine: string"]
        LuaRoutineIndex["luaroutineindex: integer"]
        Owner["owner: TPersistent"]
    end
    
    subgraph "Event Dispatch"
        EventCheck["Event Validation"]
        LuaCall["Lua Function Call"]
        ParamConvert["Parameter Conversion"]
        ResultHandle["Result Handling"]
    end
    
    NotifyEvent --> LuaCaller
    MouseEvent --> LuaCaller
    KeyEvent --> LuaCaller
    LVEvent --> LuaCaller
    MemRecEvent --> LuaCaller
    CustomEvent --> LuaCaller
    
    LuaCaller --> CanRun
    LuaCaller --> LuaRoutine
    LuaCaller --> LuaRoutineIndex
    LuaCaller --> Owner
    
    CanRun --> EventCheck
    EventCheck --> LuaCall
    LuaCall --> ParamConvert
    ParamConvert --> ResultHandle
```

Event handlers are registered by storing Lua function references and automatically converting between native and Lua data types during event dispatch.

**Sources:** [Cheat Engine/LuaCaller.pas:35-49](), [Cheat Engine/LuaCaller.pas:103-115](), [Cheat Engine/LuaCaller.pas:151-168]()

## Object and Class System

The Lua object system provides automatic memory management and method binding for all exposed Cheat Engine objects:

```mermaid
graph TB
    subgraph "Class Infrastructure" 
        LuaClass["LuaClass"]
        CreateMeta["luaclass_createMetaTable()"]
        NewClass["luaclass_newClass()"]
        GetObject["luaclass_getClassObject()"]
    end
    
    subgraph "Object Management"
        LuaObject["LuaObject"]
        ObjectDestroy["object_destroy()"]
        GetProperty["lua_getProperty()"]
        SetProperty["lua_setProperty()"]
    end
    
    subgraph "MetaTable Features"
        ClassFunction["Class Functions"]
        PropertyAccess["Property Access"]
        ArrayProperty["Array Properties"]
        RecordProperty["Record Properties"]
        AutoDestroy["Auto Destroy"]
    end
    
    subgraph "Memory Management"
        GarbageCollect["Garbage Collection"]
        RefCount["Reference Counting"]
        CleanupCall["Cleanup Callbacks"]
        MethodClean["Method Cleanup"]
    end
    
    LuaClass --> CreateMeta
    CreateMeta --> NewClass
    NewClass --> GetObject
    
    LuaObject --> ObjectDestroy
    LuaObject --> GetProperty
    LuaObject --> SetProperty
    
    CreateMeta --> ClassFunction
    CreateMeta --> PropertyAccess
    CreateMeta --> ArrayProperty
    CreateMeta --> RecordProperty
    CreateMeta --> AutoDestroy
    
    ObjectDestroy --> GarbageCollect
    ObjectDestroy --> RefCount
    ObjectDestroy --> CleanupCall
    ObjectDestroy --> MethodClean
```

The system automatically exposes object properties and methods through runtime type information (RTTI), providing seamless integration between Pascal objects and Lua.

**Sources:** [Cheat Engine/LuaClass.pas:35-53](), [Cheat Engine/LuaObject.pas:27-78](), [Cheat Engine/LuaClass.pas:154-195]()

## Script Execution and Debugging

The Lua Engine provides an integrated development environment with debugging capabilities:

```mermaid
graph TB
    subgraph "Lua Engine GUI"
        frmLuaEngine["frmLuaEngine"]
        ScriptEditor["mScript (SynEdit)"]
        OutputPane["mOutput (TMemo)"]
        ExecuteBtn["btnExecute"]
    end
    
    subgraph "Execution System"
        LuaDoScript["LUA_DoScript()"]
        LuaPCall["lua_pcall()"]
        ErrorHandler["lua_defaulterrorhandler()"]
        DoString["lua_dostring()"]
    end
    
    subgraph "Debug Features"
        Breakpoints["Breakpoint Management"]
        SingleStep["Single Step Execution"]
        VariableWatch["Variable Watching"]
        CallStack["Call Stack Trace"]
    end
    
    subgraph "Error Handling"
        ErrorDisplay["Error Display"]
        StackTrace["Stack Trace"]
        ErrorLog["Error Logging"]
        Recovery["Error Recovery"]
    end
    
    frmLuaEngine --> ScriptEditor
    frmLuaEngine --> OutputPane
    frmLuaEngine --> ExecuteBtn
    
    ExecuteBtn --> LuaDoScript
    LuaDoScript --> DoString
    DoString --> LuaPCall
    LuaPCall --> ErrorHandler
    
    ScriptEditor --> Breakpoints
    Breakpoints --> SingleStep
    SingleStep --> VariableWatch
    VariableWatch --> CallStack
    
    ErrorHandler --> ErrorDisplay
    ErrorHandler --> StackTrace
    ErrorHandler --> ErrorLog
    ErrorHandler --> Recovery
```

The debugging system provides breakpoint management, single-stepping, and comprehensive error reporting with stack traces.

**Sources:** [Cheat Engine/frmluaengineunit.pas:25-138](), [Cheat Engine/LuaHandler.pas:303-399](), [Cheat Engine/LuaHandler.pas:1267-1285]()

## Threading and Synchronization

The scripting system supports multi-threaded execution with proper synchronization:

```mermaid
graph LR
    subgraph "Thread Creation"
        TCEThread["TCEThread"]
        CreateNative["createNativeThread()"]
        ThreadScript["Script-based Threads"]
    end
    
    subgraph "Synchronization"
        LuaSync["lua_synchronize()"]
        SyncFunction["syncfunction: integer"]
        SyncParam["syncparam: integer"] 
        MainThread["Main Thread Sync"]
    end
    
    subgraph "State Management"
        ThreadState["Thread Lua State"]
        NewStateLua["newstate: boolean"]
        NewStateScript["newstate_script: string"]
        FunctionID["functionid: integer"]
    end
    
    CreateNative --> TCEThread
    TCEThread --> ThreadScript
    ThreadScript --> ThreadState
    
    ThreadState --> LuaSync
    LuaSync --> SyncFunction
    LuaSync --> SyncParam
    SyncParam --> MainThread
    
    ThreadState --> NewStateLua
    ThreadState --> NewStateScript
    ThreadState --> FunctionID
```

Threads can execute Lua scripts independently while providing mechanisms to synchronize with the main thread when needed for UI updates or shared resource access.

**Sources:** [Cheat Engine/LuaThread.pas:32-56](), [Cheat Engine/LuaThread.pas:59-88](), [Cheat Engine/LuaHandler.pas:97]()

## API Surface Integration

The scripting system exposes comprehensive APIs covering all major Cheat Engine subsystems:

```mermaid
graph TB
    subgraph "Core APIs"
        MemoryAPI["Memory Management"]
        ProcessAPI["Process Handling"] 
        DebugAPI["Debugging"]
        ScanAPI["Memory Scanning"]
    end
    
    subgraph "GUI APIs"
        FormAPI["Form Creation"]
        ControlAPI["Control Management"]
        EventAPI["Event Handling"]
        MenuAPI["Menu Systems"]
    end
    
    subgraph "Advanced APIs"
        AssemblerAPI["Auto Assembler"]
        SymbolAPI["Symbol Handler"]
        StructureAPI["Structure Dissector"]
        NetworkAPI["Network Interface"]
    end
    
    subgraph "Integration Points"
        LuaRegister["lua_register()"]
        MainInit["InitializeLua()"]
        ScriptInit["InitializeLuaScripts()"]
        APIExport["API Export Functions"]
    end
    
    MemoryAPI --> LuaRegister
    ProcessAPI --> LuaRegister
    DebugAPI --> LuaRegister
    ScanAPI --> LuaRegister
    
    FormAPI --> LuaRegister
    ControlAPI --> LuaRegister
    EventAPI --> LuaRegister
    MenuAPI --> LuaRegister
    
    AssemblerAPI --> LuaRegister
    SymbolAPI --> LuaRegister
    StructureAPI --> LuaRegister
    NetworkAPI --> LuaRegister
    
    LuaRegister --> MainInit
    MainInit --> ScriptInit
    ScriptInit --> APIExport
```

The API registration system automatically creates both lowercase and uppercase versions of function names for compatibility, with syntax highlighting support for auto-completion.

**Sources:** [Cheat Engine/LuaHandler.pas:217-232](), [Cheat Engine/MainUnit.pas:107-137](), [Cheat Engine/bin/main.lua:1-6]()

---


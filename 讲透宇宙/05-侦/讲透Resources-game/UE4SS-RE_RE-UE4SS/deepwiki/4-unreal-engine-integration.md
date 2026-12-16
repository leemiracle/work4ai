<!-- source: DeepWiki mcp.deepwiki.com · repo UE4SS-RE/RE-UE4SS · page 4 Unreal Engine Integration · fetched 2026-11-16 -->

# Unreal Engine Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/UE4SSProgram.hpp](UE4SS/include/UE4SSProgram.hpp)
- [UE4SS/src/UE4SSProgram.cpp](UE4SS/src/UE4SSProgram.cpp)
- [deps/first/patternsleuth_bind/src/lib.rs](deps/first/patternsleuth_bind/src/lib.rs)

</details>



UE4SS integrates with Unreal Engine through a layered architecture that operates entirely at runtime without requiring source code access. The integration establishes access to engine internals through memory scanning, wraps Unreal objects for script access, and intercepts function execution.

## Integration Architecture

The integration system consists of four primary layers working together to bridge Lua scripts to Unreal Engine's C++ runtime:

**Integration Layer Stack:**

```mermaid
graph TB
    subgraph LuaScript["Lua Script Layer"]
        LuaMod["Lua Mod Scripts<br/>'main.lua' files"]
    end
    
    subgraph LuaBridge["Lua-C++ Bridge (RC::LuaType namespace)"]
        LuaUObjectClass["LuaType::ObjectBase wrapper"]
        PropertyPushers["handle_unreal_property_value<br/>Type conversion logic"]
        CallUFunction["call_ufunction_from_lua<br/>Function dispatcher"]
    end
    
    subgraph CoreRuntime["UE4SS Core Runtime"]
        Signatures["SignatureContainer<br/>Pattern definitions"]
        ObjectTracking["s_lua_unreal_objects<br/>Object lifetime tracking"]
        DeleteListener["FLuaObjectDeleteListener<br/>NotifyUObjectDeleted"]
    end
    
    subgraph PatternScan["Pattern Resolution Layer"]
        SinglePass["SinglePassScanner<br/>AOB memory search"]
        PatternsleuthRust["patternsleuth_bind<br/>PDB symbol resolver"]
        LuaOverrides["UE4SS_Signatures/*.lua<br/>Game-specific patterns"]
    end
    
    subgraph UnrealEngine["Unreal Engine Runtime"]
        GUObjectArray["GUObjectArray<br/>ChunkedFixedUObjectArray"]
        ProcessEvent["UObject::ProcessEvent<br/>Script VM entry point"]
        FNameToString["FName::ToString<br/>Name table access"]
        GMalloc["GMalloc<br/>Memory allocator"]
    end
    
    LuaMod --> LuaUObjectClass
    LuaUObjectClass --> PropertyPushers
    LuaUObjectClass --> CallUFunction
    
    PropertyPushers --> ObjectTracking
    CallUFunction --> ProcessEvent
    
    ObjectTracking --> GUObjectArray
    DeleteListener --> ObjectTracking
    
    Signatures --> SinglePass
    Signatures --> PatternsleuthRust
    Signatures --> LuaOverrides
    
    SinglePass --> GUObjectArray
    PatternsleuthRust --> FNameToString
    LuaOverrides --> GMalloc
```

**Layer Responsibilities:**

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| Lua Script | User-facing modding API | `RegisterHook()`, `StaticFindObject()`, `FText()` |
| Lua-C++ Bridge | Type marshalling between Lua and C++ | `LuaType::ObjectBase`, `UScriptStruct::handle_unreal_property_value` |
| Core Runtime | Object tracking and hook management | `FLuaObjectDeleteListener`, `s_lua_unreal_objects` map |
| Pattern Resolution | Locating engine addresses at startup | `SinglePassScanner`, `patternsleuth_bind`, `scan_from_lua_script` |
| Unreal Engine | Target game's engine runtime | `GUObjectArray`, `ProcessEvent`, `FName` system, `GMalloc` |

Sources: [UE4SS/src/LuaType/LuaUObject.cpp:41-53](), [UE4SS/include/LuaType/LuaUObject.hpp:29-131](), [UE4SS/src/Signatures.cpp:33-121](), [UE4SS/src/LuaType/LuaUScriptStruct.cpp:168-176]()

## Integration Subsystems

This page provides an overview of the four major integration subsystems. Each subsystem is documented in detail in its respective child page.

### 4.1 Signature Scanning and Pattern Matching

The signature scanning system locates critical Unreal Engine structures and functions in the game's memory at runtime. It uses three resolution strategies: PDB-based symbol resolution via `patternsleuth_bind` (Rust), byte pattern scanning via `SinglePassScanner`, and game-specific Lua override scripts located in the `UE4SS_Signatures` directory. The system resolves addresses for `GUObjectArray`, `FName::ToString`, `GMalloc`, and other core engine symbols.

For details, see [Signature Scanning and Pattern Matching](#4.1).

Sources: [UE4SS/src/Signatures.cpp:123-150](), [deps/first/patternsleuth_bind/src/lib.rs:23-38](), [deps/first/SinglePassSigScanner/src/SinglePassSigScanner.cpp:13-35]()

### 4.2 Lua-Unreal Object Bridge

The Lua-UObject bridge provides safe access to Unreal Engine objects from Lua scripts using the `LuaType::ObjectBase` template. The system maintains a parallel object tracking registry (`s_lua_unreal_objects`) that monitors object lifetimes through `FLuaObjectDeleteListener::NotifyUObjectDeleted`. When Lua code accesses an object, the system creates strongly-typed Lua userdata wrappers (e.g., `LuaType::UFunction`, `LuaType::UClass`) that check validity against the global map before access.

For details, see [Lua-Unreal Object Bridge](#4.2).

Sources: [UE4SS/src/LuaType/LuaUObject.cpp:43-77](), [UE4SS/include/LuaType/LuaUObject.hpp:31-41](), [UE4SS/include/LuaType/LuaUObject.hpp:134-166]()

### 4.3 Property Value Pusher System

The property value pusher system handles bidirectional type conversion between Unreal Engine properties and Lua values. In complex types like `UScriptStruct`, the system dispatches property access through `handle_unreal_property_value`, which resolves `FProperty` offsets and converts data based on the property's class. Custom properties can also be registered and managed via the `LuaCustomProperty::PropertyList` system.

For details, see [Property Value Pusher System](#4.3).

Sources: [UE4SS/src/LuaType/LuaUScriptStruct.cpp:168-176](), [UE4SS/src/LuaType/LuaCustomProperty.cpp:19-22](), [UE4SS/src/LuaType/LuaCustomProperty.cpp:78-92]()

### 4.4 UFunction Call and Hook System

The UFunction call system enables Lua scripts to invoke Unreal functions through `call_ufunction_from_lua()`. When Lua calls a function, the system validates the `calling_context`, iterates the function's parameters using `Unreal::TFieldRange<Unreal::FProperty>`, populates a data buffer with converted Lua values, and prepares to handle return values and out-parameters before invoking the engine's function execution logic.

For details, see [UFunction Call and Hook System](#4.4).

Sources: [UE4SS/src/LuaType/LuaUObject.cpp:79-158](), [UE4SS/include/LuaType/LuaUObject.hpp:43-43]()

## Runtime Engine Access

Once pattern scanning completes, UE4SS establishes access to the Unreal Engine runtime through the resolved addresses. These addresses provide entry points to core engine systems that remain constant throughout the game's execution.

### Engine Runtime Access Points

**Resolved Address Usage:**

```mermaid
graph TB
    subgraph ResolvedAddresses["Resolved Static Addresses"]
        GUObjectArrayAddr["Unreal::UObjectArray::SetupGUObjectArrayAddress<br/>Global Object Array"]
        FNameToStringAddr["FNameToString<br/>Name Resolution"]
        GMallocAddr["GMalloc<br/>FMemory::Malloc"]
        StaticConstructAddr["StaticConstructObjectInternal<br/>Object Creation"]
    end
    
    subgraph RuntimeOperations["Runtime Operations"]
        FindObject["UObjectGlobals::FindObject<br/>Search by name"]
        FindAllOf["UObjectGlobals::FindAllOf<br/>Search by class"]
        NameToString["FName::ToString<br/>Name resolution"]
        AllocMemory["FMemory::Malloc<br/>Memory allocation"]
        CreateObject["StaticConstructObject<br/>New UObject instance"]
    end
    
    subgraph LuaAPI["Lua API Exposure"]
        StaticFindObject["StaticFindObject<br/>Lua global function"]
        RegisterHook["RegisterHook<br/>Function interception"]
        ExecuteInGameThread["ExecuteInGameThread<br/>Thread-safe execution"]
    end
    
    GUObjectArrayAddr --> FindObject
    GUObjectArrayAddr --> FindAllOf
    FNameToStringAddr --> NameToString
    GMallocAddr --> AllocMemory
    StaticConstructAddr --> CreateObject
    
    FindObject --> StaticFindObject
    CreateObject --> StaticFindObject
```

**Critical Engine Systems:**

| Engine System | Access Method | Usage |
|---------------|---------------|-------|
| Object Registry | `GUObjectArray` | Enumerate all UObjects, find by name/class |
| Name Table | `FName::ToString` | Convert `FName` to string for display/comparison |
| Memory Allocator | `GMalloc` | Direct memory allocation via `FMemory` |
| Script VM | `GNatives` | Access to engine native function table |

Sources: [UE4SS/src/Signatures.cpp:125-147](), [UE4SS/src/LuaLibrary.cpp:143-147](), [deps/first/patternsleuth_bind/src/lib.rs:91-103]()

## UFunction Call System

UE4SS enables Lua scripts to call Unreal functions through the `call_ufunction_from_lua()` dispatcher, which bridges Lua stack arguments to Unreal's native parameter buffers.

### Function Call Dispatch Flow

**UFunction Call from Lua:**

```mermaid
flowchart TD
    LuaCall["Lua: my_object:MyFunction(param1, param2)"] --> CallMeta["__call metamethod triggered"]
    
    CallMeta --> CallDispatcher["call_ufunction_from_lua(lua)<br/>LuaUObject.cpp:79"]
    CallDispatcher --> ExtractUserdata["lua.get_userdata&lt;LuaType::UFunction&gt;()"]
    
    ExtractUserdata --> CheckFirstUD{"First userdata<br/>is UFunction?"}
    CheckFirstUD -->|Yes| ExtractContext["calling_context = lua_object.get_base()"]
    CheckFirstUD -->|No| SecondUD["calling_context = first userdata<br/>func = second userdata"]
    
    ExtractContext --> ValidateInputs{"func && calling_context<br/>both valid?"}
    SecondUD --> ValidateInputs
    ValidateInputs -->|No| ThrowError["lua.throw_error()"]
    ValidateInputs -->|Yes| GetFuncInfo["func->GetNumParms()<br/>func->GetReturnValueOffset()"]
    
    GetFuncInfo --> IterateParams["TFieldRange&lt;FProperty&gt;(func)"]
    
    IterateParams --> ParamLoop["For each FProperty* param_next"]
    ParamLoop --> CheckParmFlag{"HasAnyPropertyFlags<br/>(CPF_Parm)?"}
    CheckParmFlag -->|No| SkipParam["continue"]
    CheckParmFlag -->|Yes| GetOffset["int32_t offset = param_next->GetOffset_Internal()"]
    
    GetOffset --> IsReturnValue{"offset ==<br/>return_value_offset?"}
    IsReturnValue -->|Yes| StoreReturnInfo["Store return_value_property"]
    IsReturnValue -->|No| ProcessRegularParam["Convert Lua value to buffer"]
    
    ProcessRegularParam --> NextParam{"More parameters?"}
    StoreReturnInfo --> NextParam
    SkipParam --> NextParam
    NextParam -->|No| InvokeEngine["Invoke Unreal Engine Logic"]
```

Sources: [UE4SS/src/LuaType/LuaUObject.cpp:79-180]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo SourMesen/Mesen · page 5 Scripting (Lua API) · fetched 2026-11-16 -->

# Scripting (Lua API)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/LuaApi.cpp](Core/LuaApi.cpp)
- [Core/LuaApi.h](Core/LuaApi.h)
- [Core/LuaScriptingContext.cpp](Core/LuaScriptingContext.cpp)
- [Core/LuaScriptingContext.h](Core/LuaScriptingContext.h)
- [Core/ScriptHost.cpp](Core/ScriptHost.cpp)
- [Core/ScriptHost.h](Core/ScriptHost.h)
- [Core/ScriptingContext.cpp](Core/ScriptingContext.cpp)
- [Core/ScriptingContext.h](Core/ScriptingContext.h)

</details>



Mesen provides an integrated Lua scripting environment that allows users to interact with the emulation core in real time. Scripts can read and write memory, intercept CPU and PPU operations via callbacks, respond to system events (such as frame start, resets, NMI, and IRQ), draw custom debug graphics to the screen, and manipulate savestates or inputs. 

The scripting subsystem is structured around a multi-tier architecture spanning host management, abstract context handling, concrete Lua state bindings, and frontend editor integration. 

- For details on the runtime engine, API surface, callbacks, and bundled Lua libraries, see [Scripting Runtime and API Surface](#5.1).
- For details on the script editor interface (`frmScript`), text highlighting (`FastColoredTextBox`), and built-in example scripts, see [Script Window and Example Scripts](#5.2).

Sources: `Core/ScriptHost.cpp:1-83`(), `Core/ScriptingContext.cpp:1-216`(), `Core/LuaScriptingContext.cpp:1-157`()

---

## Architecture and Execution Flow

The scripting architecture decouples emulation event notification from the specific scripting language implementation through `ScriptHost` and `ScriptingContext`. When a script is loaded, `ScriptHost` [Core/ScriptHost.cpp:25-36]() instantiates a `LuaScriptingContext` [Core/LuaScriptingContext.cpp:13-96]() which manages the underlying `lua_State` instance [Core/LuaScriptingContext.cpp:62]().

```mermaid
graph TD
    subcode["Code Entity Space"]
        SH["ScriptHost.cpp:ScriptHost"]
        SC["ScriptingContext.cpp:ScriptingContext"]
        LSC["LuaScriptingContext.cpp:LuaScriptingContext"]
        LA["LuaApi.cpp:LuaApi"]
    end

    subnl["Natural Language Space"]
        Host["Script Host Manager"] -->|Instantiates| AbstractCtx["Abstract Scripting Context"]
        AbstractCtx -->|Implemented by| LuaCtx["Lua Scripting Context"]
        LuaCtx -->|Exposes Bindings via| ApiLib["Lua API Table"]
    end

    SH --> SC
    SC --> LSC
    LSC --> LA
```
*Figure 1: Component mapping between natural language concepts and scripting code entities.*

Sources: `Core/ScriptHost.cpp:1-36`(), `Core/ScriptingContext.cpp:11-15`(), `Core/LuaScriptingContext.cpp:13-68`(), `Core/LuaApi.cpp:62-114`()

---

## Runtime Integration and Callbacks

Emulation events and memory operations are intercepted by the core and forwarded to active script instances via `ScriptHost`. The `LuaScriptingContext` translates these notifications into Lua callback invocations, supporting memory read/write/execute hooks as well as lifecycle events.

```mermaid
graph TD
    subcode["Code Entity Space"]
        ProcCPU["ScriptHost.cpp:ProcessCpuOperation"]
        CallMem["ScriptingContext.cpp:CallMemoryCallback"]
        IntCall["LuaScriptingContext.cpp:InternalCallMemoryCallback"]
        Hook["LuaScriptingContext.cpp:ExecutionCountHook"]
    end

    subnl["Natural Language Space"]
        CPUOp["CPU Memory Operation"] -->|Fires| ProcCPU
        ProcCPU -->|Routes to| CallMem
        CallMem -->|Invokes Lua Hook| IntCall
        IntCall -->|Guarded by Timer| Hook
    end

    ProcCPU --> CallMem
    CallMem --> IntCall
    IntCall --> Hook
```
*Figure 2: Execution path of memory operations and safety hooks.*

To prevent infinite loops in user scripts, execution counts are monitored via `LuaScriptingContext::ExecutionCountHook` [Core/LuaScriptingContext.cpp:50-55]() using a configurable timeout threshold (`_timeout`) [Core/LuaScriptingContext.cpp:11](). 

For full details on registering callbacks, custom draw commands, and memory operations, see [Scripting Runtime and API Surface](#5.1).

Sources: `Core/ScriptHost.cpp:38-66`(), `Core/ScriptingContext.cpp:46-60`(), `Core/LuaScriptingContext.cpp:50-136`()

---


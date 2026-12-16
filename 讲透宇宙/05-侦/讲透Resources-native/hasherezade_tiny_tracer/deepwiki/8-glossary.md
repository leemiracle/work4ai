<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/tiny_tracer · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AntiDebug.cpp](AntiDebug.cpp)
- [AntiVm.cpp](AntiVm.cpp)
- [AntiVm.h](AntiVm.h)
- [Crc.h](Crc.h)
- [DisasmCache.h](DisasmCache.h)
- [EvasionWatch.h](EvasionWatch.h)
- [FuncWatch.h](FuncWatch.h)
- [ModuleInfo.cpp](ModuleInfo.cpp)
- [ModuleInfo.h](ModuleInfo.h)
- [ProcessInfo.cpp](ProcessInfo.cpp)
- [ProcessInfo.h](ProcessInfo.h)
- [README.md](README.md)
- [Settings.h](Settings.h)
- [TinyTracer.cpp](TinyTracer.cpp)
- [TinyTracer.h](TinyTracer.h)
- [TraceLog.h](TraceLog.h)
- [TrackReturns.cpp](TrackReturns.cpp)
- [TrackReturns.h](TrackReturns.h)

</details>



This glossary defines the technical terminology, codebase-specific jargon, and internal concepts used within the TinyTracer project. It is intended to help onboarding engineers navigate the relationships between the Intel PIN framework, Windows internal structures, and TinyTracer's monitoring logic.

## PIN Framework Concepts

TinyTracer is built as a **Pintool**, utilizing the Intel PIN dynamic binary instrumentation framework.

| Term | Definition |
| :--- | :--- |
| **Instrumentation** | The process of inserting analysis code into a program at runtime. In TinyTracer, this is primarily handled via `INS_AddInstrumentFunction` in `TinyTracer.cpp`. |
| **Analysis Routine** | Code executed when a specific instrumented instruction or event is reached. For example, `_LogFunctionArgs` [TinyTracer.cpp:157-157]() is an analysis routine. |
| **Callback** | A function registered with PIN to be executed on specific events, such as `IMG_AddInstrumentFunction` for module loads [TinyTracer.cpp:1153-1153](). |
| **IMG / SEC / RTN / INS** | PIN abstractions for Image (DLL/EXE), Section (.text, .data), Routine (Function), and Instruction. |
| **KNOB** | A PIN command-line switch used to configure the tool at runtime (e.g., `KnobIniFile` [TinyTracer.cpp:138-139]()). |
| **TLS (Thread Local Storage)** | Memory unique to each thread. TinyTracer uses `PIN_CreateThreadDataKey` to manage per-thread call stacks [TrackReturns.cpp:59-59](). |

### Instrumentation Data Flow
The following diagram illustrates how PIN events are translated into TinyTracer logic.

**Logic Mapping: PIN Events to Code Entities**
```mermaid
graph TD
    subgraph PIN_Runtime ["PIN Runtime"]
        E1["IMG_AddInstrumentFunction"]
        E2["INS_AddInstrumentFunction"]
        E3["PIN_AddSyscallEntryFunction"]
    end

    subgraph TinyTracer_Handlers ["TinyTracer Handlers"]
        H1["ImageLoad callback"]
        H2["InstrumentInstruction"]
        H3["SyscallCalled"]
    end

    subgraph Logic_Entities ["Logic Entities"]
        L1["ProcessInfo::addModule"]
        L2["_SaveTransitions"]
        L3["AntiDbg::WatchMemoryAccess"]
        L4["TraceLog::logSyscall"]
    end

    E1 -->|calls| H1
    E2 -->|calls| H2
    E3 -->|calls| H3

    H1 -->|updates| L1
    H2 -->|checks| L2
    H2 -->|monitors| L3
    H3 -->|records| L4
```
**Sources:** [TinyTracer.cpp:1153-1160](), [TinyTracer.cpp:645-700](), [AntiDebug.cpp:117-145]().

---

## TinyTracer-Specific Terminology

| Term | Definition |
| :--- | :--- |
| **.tag File** | The primary output format of TinyTracer, consisting of `RVA;traced event` pairs [README.md:21-25](). |
| **RVA (Relative Virtual Address)** | An address relative to the base of the module. TinyTracer converts absolute addresses to RVAs using `addr_to_rva` [ModuleInfo.cpp:78-85]() for portable logs. |
| **Shellcode Following** | The logic that decides whether to track execution when it moves into non-module memory (e.g., heap/stack). Managed by `t_shellc_options` [Settings.h:11-17](). |
| **Disasm Mode** | A high-intensity tracing mode where every instruction in a specific range is logged. Controlled by `g_DisasmTracker` [TinyTracer.cpp:130-130](). |
| **Stop Offset** | A specific RVA where the tracer will force the thread to sleep or pause to allow manual debugger attachment. Defined in `StopOffset` [Settings.h:66-95](). |
| **Evasion Watch** | The framework for detecting and bypassing anti-analysis techniques. Base class is `EvasionWatch` [EvasionWatch.h:93-110](). |

### Return Tracking System
The `RetTracker` namespace manages the correlation between function calls and their eventual returns.

**Code Entity Space: Return Tracking**
```mermaid
graph LR
    subgraph Storage ["Thread Local Storage"]
        C1["CallStack struct"]
        C2["CallInfo struct"]
    end

    subgraph Functions ["TrackReturns.cpp Entities"]
        F1["RetTracker::LogCallDetails"]
        F2["RetTracker::HandleFunctionReturn"]
        F3["RetTracker::CheckAndLogChanges"]
        F4["RetTracker::MakeMemorySnapshot"]
    end

    F1 -->|pushes| C2
    C2 -->|stored in| C1
    F2 -->|pops| C2
    F2 -->|calls| F3
    F3 -->|uses| F4
    F4 -->|reads| MEM["Target Process Memory"]
```
**Sources:** [TrackReturns.cpp:15-31](), [TrackReturns.cpp:148-187](), [TrackReturns.cpp:189-213]().

---

## Windows Internals Terms

TinyTracer interacts deeply with Windows structures, particularly for anti-debugging and anti-VM logic.

| Term | Definition |
| :--- | :--- |
| **PEB (Process Environment Block)** | A user-mode data structure containing process info. TinyTracer monitors access to `BeingDebugged` and `NtGlobalFlag` within the PEB [AntiDebug.cpp:126-139](). |
| **Heaven's Gate** | A transition from 32-bit (WoW64) to 64-bit mode. Detected via `OnCtxChange` callbacks [TinyTracer.cpp:1063-1077](). |
| **KUSER_SHARED_DATA** | A fixed memory region (0x7ffe0000) shared between kernel and user mode. TinyTracer watches `KdDebuggerEnabled` at 0x7ffe02d4 [AntiDebug.cpp:129-132](). |
| **Trap Flag (TF)** | The 8th bit of the EFLAGS register. TinyTracer detects if malware sets this to detect single-stepping [AntiDebug.cpp:191-196](). |
| **WMI Query** | Windows Management Instrumentation queries used by malware to check for VM artifacts (e.g., "NUMBEROFCORES"). Monitored in `AntiVm_WmiQueries` [AntiVm.cpp:70-120](). |

---

## Analysis Concepts

| Term | Definition |
| :--- | :--- |
| **Transition Tracking** | Logging when execution moves from one PE section to another (e.g., `.text` to `.data`), often indicating an Unpacking OEP (Original Entry Point). Handled by `_SaveTransitions` [TinyTracer.cpp:645-700](). |
| **Indirect Call** | A call where the destination is in a register or memory (e.g., `call eax`). TinyTracer can log these via `logIndirectCall` [TraceLog.h:46-46](). |
| **Syscall Hooking** | Intercepting the `syscall` or `int 2Eh` instruction. TinyTracer maps syscall IDs to names using `SyscallsTable` [Settings.h:23-62](). |
| **Param To Str** | A heuristic-based system in `Util.cpp` (referenced in `TrackReturns.cpp` [TrackReturns.cpp:169-169]()) that attempts to identify if a register value is a pointer to a string, a handle, or a raw integer. |

**Sources:**
- [TinyTracer.cpp:1-130]()
- [AntiDebug.cpp:27-45, 117-203]()
- [AntiVm.cpp:24-56, 70-120]()
- [Settings.h:11-145]()
- [TrackReturns.cpp:15-100, 148-213]()
- [ModuleInfo.cpp:78-85]()
- [EvasionWatch.h:9-110]()
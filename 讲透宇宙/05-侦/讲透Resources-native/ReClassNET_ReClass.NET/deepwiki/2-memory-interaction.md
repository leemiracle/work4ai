<!-- source: DeepWiki mcp.deepwiki.com · repo ReClassNET/ReClass.NET · page 2 Memory Interaction · fetched 2026-11-16 -->

# Memory Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NativeCore/ReClassNET_Plugin.hpp](NativeCore/ReClassNET_Plugin.hpp)
- [NativeCore/Unix/NativeCore.Unix.vcxproj](NativeCore/Unix/NativeCore.Unix.vcxproj)
- [NativeCore/Unix/NativeCore.Unix.vcxproj.filters](NativeCore/Unix/NativeCore.Unix.vcxproj.filters)
- [NativeCore/Unix/NativeCore.hpp](NativeCore/Unix/NativeCore.hpp)
- [NativeCore/Windows/NativeCore.hpp](NativeCore/Windows/NativeCore.hpp)
- [NativeCore/Windows/NativeCore.vcxproj](NativeCore/Windows/NativeCore.vcxproj)
- [NativeCore/Windows/NativeCore.vcxproj.filters](NativeCore/Windows/NativeCore.vcxproj.filters)
- [NativeCore/Windows/exports.def](NativeCore/Windows/exports.def)
- [ReClass.NET/Memory/RemoteProcess.cs](ReClass.NET/Memory/RemoteProcess.cs)
- [ReClass.NET/Nodes/ArrayNode.cs](ReClass.NET/Nodes/ArrayNode.cs)
- [ReClass.NET/ReClass.NET.csproj](ReClass.NET/ReClass.NET.csproj)
- [ReClass.NET/UI/NodeTypesBuilder.cs](ReClass.NET/UI/NodeTypesBuilder.cs)

</details>



This page provides an overview of how ReClass.NET reads and writes memory in a target process. It describes the layered design from the managed C# side down to the native C++ layer and ultimately to OS-level APIs. Detailed treatment of each component is in the child pages: see [RemoteProcess](#2.1), [NativeCore Interface](#2.2), [NativeCore Windows Implementation](#2.3), and [Address Parser](#2.4).

---

## Purpose and Scope

ReClass.NET attaches to a running process and continuously reads its memory to populate the node tree displayed in the UI. It also supports writing values back into target memory. The memory interaction system is responsible for:

- Opening and closing handles to target processes
- Reading raw bytes from target address space into managed buffers
- Writing managed buffers back to target addresses
- Enumerating modules and memory sections of the target
- Evaluating address formulas that may include module-relative expressions and pointer chains

This page does not cover the memory *scanner* (see [Memory Scanner](#6)), node *display* logic (see [Node System](#3)), or the *debugger* (which is implemented alongside but on top of these primitives).

---

## Layered Architecture

The memory interaction system is split across three layers.

**Layer 1 — Managed abstraction (`RemoteProcess`)**  
The C# class `RemoteProcess` ([ReClass.NET/Memory/RemoteProcess.cs]()) is the single entry point the rest of the application uses. It holds process state, cached module/section lists, the RTTI cache, and the formula cache. It implements `IRemoteMemoryReader`, `IRemoteMemoryWriter`, and `IProcessReader`.

**Layer 2 — Bridge (`CoreFunctionsManager` / `NativeCoreWrapper`)**  
`CoreFunctionsManager` ([ReClass.NET/Core/CoreFunctionsManager.cs]()) resolves the active NativeCore plugin and exposes its functions as typed delegates. `NativeCoreWrapper` ([ReClass.NET/Core/NativeCoreWrapper.cs]()) handles the P/Invoke boundary.

**Layer 3 — Native implementation (`NativeCore` DLL)**  
A platform-specific C++ DLL exports a fixed set of functions declared in [NativeCore/ReClassNET_Plugin.hpp](). Two implementations exist: one for Windows ([NativeCore/Windows/NativeCore.hpp]()) and one for Unix ([NativeCore/Unix/NativeCore.hpp]()). Each calls the appropriate OS APIs (`ReadProcessMemory`/`WriteProcessMemory` on Windows, `process_vm_readv`/`process_vm_writev` on Linux).

**Layer diagram — System overview**

```mermaid
flowchart TD
    UI["UI / Nodes"] --> RP["RemoteProcess\n(RemoteProcess.cs)"]
    RP --> CFM["CoreFunctionsManager\n(CoreFunctionsManager.cs)"]
    CFM --> NCW["NativeCoreWrapper\n(NativeCoreWrapper.cs)"]
    NCW --> WinDLL["NativeCore.dll\n(Windows)"]
    NCW --> UnixSO["NativeCore.so\n(Unix)"]
    WinDLL --> WinOS["Win32 API\n(ReadProcessMemory, etc.)"]
    UnixSO --> LinuxOS["Linux syscalls\n(process_vm_readv, etc.)"]
```

Sources: [ReClass.NET/Memory/RemoteProcess.cs](), [NativeCore/Windows/NativeCore.hpp](), [NativeCore/Unix/NativeCore.hpp](), [NativeCore/ReClassNET_Plugin.hpp]()

---

## Key Interfaces

The managed side defines three interfaces that `RemoteProcess` implements. Other subsystems depend only on these interfaces, not on `RemoteProcess` directly.

| Interface | File | Responsibility |
|---|---|---|
| `IRemoteMemoryReader` | `Memory/IRemoteMemoryReader.cs` | Raw byte reads from target address space |
| `IRemoteMemoryWriter` | `Memory/IRemoteMemoryWriter.cs` | Raw byte writes to target address space |
| `IProcessReader` | `Memory/IProcessReader.cs` | Module/section enumeration and address lookup |

Typed read helpers (e.g. `ReadRemoteInt32`, `ReadRemoteFloat`, `ReadRemoteIntPtr`) are extension methods in [ReClass.NET/Extensions/IRemoteMemoryReaderExtension.cs](). Typed write helpers live in [ReClass.NET/Extensions/IRemoteMemoryWriterExtension.cs]().

```mermaid
classDiagram
    class IRemoteMemoryReader {
        +ReadRemoteMemoryIntoBuffer(address, buffer)
        +ReadRemoteMemory(address, size)
    }
    class IRemoteMemoryWriter {
        +WriteRemoteMemory(address, data)
    }
    class IProcessReader {
        +GetSectionToPointer(address)
        +GetModuleToPointer(address)
        +GetModuleByName(name)
    }
    class RemoteProcess {
        +Open(info)
        +Close()
        +IsValid
        +UpdateProcessInformationsAsync()
        +ParseAddress(formula)
        +ControlRemoteProcess(action)
        +ProcessAttached event
        +ProcessClosed event
    }
    IRemoteMemoryReader <|.. RemoteProcess
    IRemoteMemoryWriter <|.. RemoteProcess
    IProcessReader <|.. RemoteProcess
```

Sources: [ReClass.NET/Memory/RemoteProcess.cs:21-21](), [ReClass.NET/Memory/RemoteProcess.cs:151-188]()

---

## NativeCore Exported Function Contract

Both the Windows and Unix NativeCore implementations must export the same set of functions. The canonical list of exports is defined in [NativeCore/Windows/exports.def]() and mirrored in the two header files.

| Exported Function | Purpose |
|---|---|
| `OpenRemoteProcess` | Obtain a handle to the target process |
| `CloseRemoteProcess` | Release the process handle |
| `IsProcessValid` | Check whether the handle is still alive |
| `ReadRemoteMemory` | Copy bytes from target address into a buffer |
| `WriteRemoteMemory` | Copy bytes from a buffer into target address |
| `EnumerateProcesses` | List all running processes via callback |
| `EnumerateRemoteSectionsAndModules` | List memory sections and loaded modules via callbacks |
| `ControlRemoteProcess` | Suspend, resume, or terminate the target |
| `AttachDebuggerToProcess` | Attach the built-in debugger |
| `DetachDebuggerFromProcess` | Detach the built-in debugger |
| `AwaitDebugEvent` | Block until a debug event arrives |
| `HandleDebugEvent` | Acknowledge a debug event |
| `SetHardwareBreakpoint` | Configure a hardware breakpoint register |
| `InitializeInput` | Set up DirectInput keyboard hook |
| `GetPressedKeys` | Poll currently pressed keys |
| `ReleaseInput` | Tear down keyboard hook |

Sources: [NativeCore/Windows/exports.def](), [NativeCore/Windows/NativeCore.hpp](), [NativeCore/Unix/NativeCore.hpp]()

---

## Read / Write Data Flow

The following diagram traces a typical memory read from the node tree down to the OS and back.

**Diagram — Read path for a single field**

```mermaid
sequenceDiagram
    participant Node as "BaseNode.Draw()"
    participant MB as "MemoryBuffer"
    participant RP as "RemoteProcess"
    participant CFM as "CoreFunctionsManager"
    participant NC as "NativeCore DLL"
    participant OS as "OS API"

    Node->>MB: "read typed value at offset"
    MB->>RP: "ReadRemoteMemoryIntoBuffer(address, buffer)"
    RP->>RP: "IsValid check"
    RP->>CFM: "ReadRemoteMemory(handle, address, buffer, offset, size)"
    CFM->>NC: "P/Invoke ReadRemoteMemory"
    NC->>OS: "ReadProcessMemory / process_vm_readv"
    OS-->>NC: "raw bytes"
    NC-->>CFM: "bool success"
    CFM-->>RP: "bool success"
    RP-->>MB: "bytes in buffer"
    MB-->>Node: "typed value"
```

Sources: [ReClass.NET/Memory/RemoteProcess.cs:151-177](), [NativeCore/Windows/NativeCore.hpp:13-13]()

---

## Module and Section Enumeration

`RemoteProcess` maintains sorted lists of `Module` and `Section` objects. These are refreshed by calling `UpdateProcessInformationsAsync` ([ReClass.NET/Memory/RemoteProcess.cs:434-471]()). Internally it calls `EnumerateRemoteSectionsAndModules` on `CoreFunctionsManager`, which drives the NativeCore callback-based API.

The callback signatures from [NativeCore/ReClassNET_Plugin.hpp:265-268]() are:

```
EnumerateProcessCallback         — called once per process
EnumerateRemoteSectionsCallback  — called once per memory section
EnumerateRemoteModulesCallback   — called once per loaded module
```

The data structures passed to these callbacks are:

| Struct | Fields |
|---|---|
| `EnumerateProcessData` | `Id`, `Name[260]`, `Path[260]` |
| `EnumerateRemoteSectionData` | `BaseAddress`, `Size`, `Type`, `Category`, `Protection`, `Name[16]`, `ModulePath[260]` |
| `EnumerateRemoteModuleData` | `BaseAddress`, `Size`, `Path[260]` |

Once collected, `RemoteProcess` sorts both lists by start address so that later binary-search lookups (`GetSectionToPointer`, `GetModuleToPointer`) are O(log n).

Sources: [NativeCore/ReClassNET_Plugin.hpp:126-158](), [ReClass.NET/Memory/RemoteProcess.cs:408-472]()

---

## Address Formula Evaluation

`RemoteProcess.ParseAddress` ([ReClass.NET/Memory/RemoteProcess.cs:477-491]()) takes a string expression such as `"game.exe+0x1A4BC8"` or `"[[game.exe+0x1A4BC8]+0x30]"`, compiles it via `Parser` and `DynamicCompiler` into a `Func<RemoteProcess, IntPtr>`, caches the result, then executes it against the live process state. The compiled function may call back into `RemoteProcess` as an `IRemoteMemoryReader` to follow pointer chains.

For full details, see [Address Parser](#2.4).

Sources: [ReClass.NET/Memory/RemoteProcess.cs:29-29](), [ReClass.NET/Memory/RemoteProcess.cs:477-491]()

---

## Platform Implementations

Both the Windows (`NativeCore.dll`) and Unix (`NativeCore.so`) builds implement the same exported symbol list. The C# loader selects the correct binary at startup based on the operating system. The shared plugin contract is defined once in [NativeCore/ReClassNET_Plugin.hpp]() and included by both platform headers.

| Aspect | Windows | Unix |
|---|---|---|
| Output format | `.dll` | `.so` |
| Calling convention | `__stdcall` (`RC_CallConv`) | no decoration |
| Memory read API | `ReadProcessMemory` | `process_vm_readv` |
| Section enumeration | PE header + TH32/PEB | `/proc/<pid>/maps` |
| Debugger | Windows Debug API | ptrace |
| Keyboard input | DirectInput 8 (`dinput8.lib`) | stub |
| Build toolset | MSVC v143 | GCC via WSL2 |

Sources: [NativeCore/Windows/NativeCore.vcxproj:29-53](), [NativeCore/Unix/NativeCore.Unix.vcxproj:33-52](), [NativeCore/ReClassNET_Plugin.hpp:11-17]()

---

## Relationship to Other Subsystems

```mermaid
flowchart LR
    RP["RemoteProcess"] --> Scanner["Scanner\n(MemoryScanner/Scanner.cs)"]
    RP --> NodeDraw["Node Draw Pipeline\n(BaseHexCommentNode, etc.)"]
    RP --> Debugger["RemoteDebugger\n(Debugger/RemoteDebugger.cs)"]
    RP --> AddrParser["ParseAddress\n(AddressParser/Parser.cs)"]
    NodeDraw --> MB["MemoryBuffer\n(Memory/MemoryBuffer.cs)"]
    MB --> RP
```

- The **memory scanner** ([Memory Scanner](#6)) calls `GetSectionToPointer` and the raw `ReadRemoteMemory` path through `CoreFunctionsManager` to scan regions.
- Each **node** ([Node System](#3)) reads from a `MemoryBuffer` that was pre-filled by `RemoteProcess`.
- The **debugger** uses the same `CoreFunctionsManager` to call `AttachDebuggerToProcess`, `AwaitDebugEvent`, and `SetHardwareBreakpoint`.
- The **address parser** ([Address Parser](#2.4)) receives a `RemoteProcess` cast to `IRemoteMemoryReader` to resolve pointer dereferences in formulas.

Sources: [ReClass.NET/Memory/RemoteProcess.cs:21-22](), [ReClass.NET/Memory/RemoteProcess.cs:90-97]()

---


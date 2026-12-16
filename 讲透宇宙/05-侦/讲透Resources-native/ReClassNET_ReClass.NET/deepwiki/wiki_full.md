# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [Dependencies/nuget.exe](Dependencies/nuget.exe)
- [Makefile](Makefile)
- [NativeCore/Shared/DistormHelper.cpp](NativeCore/Shared/DistormHelper.cpp)
- [NativeCore/Unix/Makefile](NativeCore/Unix/Makefile)
- [README.md](README.md)
- [ReClass.NET.sln](ReClass.NET.sln)
- [ReClass.NET/Makefile](ReClass.NET/Makefile)
- [ReClass.NET/Memory/ProcessInfo.cs](ReClass.NET/Memory/ProcessInfo.cs)
- [ReClass.NET/Memory/RemoteProcess.cs](ReClass.NET/Memory/RemoteProcess.cs)
- [ReClass.NET/Memory/UnionDataType.cs](ReClass.NET/Memory/UnionDataType.cs)
- [ReClass.NET/Nodes/ArrayNode.cs](ReClass.NET/Nodes/ArrayNode.cs)
- [ReClass.NET/ReClass.NET.csproj](ReClass.NET/ReClass.NET.csproj)
- [ReClass.NET/UI/HotSpot.cs](ReClass.NET/UI/HotSpot.cs)
- [ReClass.NET/UI/NodeTypesBuilder.cs](ReClass.NET/UI/NodeTypesBuilder.cs)
- [ReClass.NET_Launcher/Makefile](ReClass.NET_Launcher/Makefile)
- [ReClass.NET_Tests/Properties/AssemblyInfo.cs](ReClass.NET_Tests/Properties/AssemblyInfo.cs)

</details>



This page introduces ReClass.NET, describes its key capabilities, and provides a map of the documentation. For details on solution layout and build configuration, see [Architecture and Solution Structure](#1.1). For memory interaction internals, see [Memory Interaction](#2).

---

## What Is ReClass.NET

ReClass.NET is a .NET-based memory inspection tool for reverse engineering running processes. It originated as a port of the original ReClass tool to the .NET platform. The application attaches to a target process, reads its memory, and presents that memory as a structured tree of typed fields. Users can annotate, dissect, scan, and export those structures.

It supports both **x86** and **x64** targets. Platform-specific memory access is implemented in a native C++ library (`NativeCore`). The C# application layer communicates with this library through a defined exported-function interface. Linux is supported in addition to Windows; a separate Unix native library is compiled from the same shared C++ sources.

---

## Key Capabilities

| Capability | Primary Code Location |
|---|---|
| Memory visualization as typed nodes | `ReClass.NET/Nodes/`, `Controls/MemoryViewControl.cs` |
| Memory scanning (first/next scan, value correlation) | `ReClass.NET/MemoryScanner/` |
| C++ and C# code generation from defined structures | `ReClass.NET/CodeGenerator/` |
| Hardware breakpoint debugger ("find what writes/accesses") | `ReClass.NET/Debugger/` |
| Address formula evaluator (`<Module.exe> + 0x10`) | `ReClass.NET/AddressParser/` |
| Project save/load and legacy file import | `ReClass.NET/DataExchange/` |
| Plugin system for custom nodes and process access methods | `ReClass.NET/Plugins/` |
| PDB symbol loading and RTTI display | `ReClass.NET/Symbols/` |

---

## Supported Platforms

| Platform | Architecture | Native Library | Build Toolchain |
|---|---|---|---|
| Windows | x86 / x64 | `NativeCore.dll` | MSVC (Visual Studio) |
| Linux (Ubuntu 18.04+) | x86 / x64 | `NativeCore.so` | GCC with `g++-multilib` |

The `RECLASSNET64` preprocessor constant controls 32-bit vs 64-bit behavior in both managed ([ReClass.NET/ReClass.NET.csproj:92-93]()) and native ([NativeCore/Unix/Makefile:11]()) code.

---

## Solution Structure

The solution file [ReClass.NET.sln]() defines five projects:

| Project | Language | Role |
|---|---|---|
| `ReClass.NET` | C# (.NET 4.7.2, WinForms) | Main application: all UI, nodes, scanner, code gen |
| `NativeCore` | C++ (MSVC) | Windows-specific native process access (`.dll`) |
| `NativeCore.Unix` | C++ (GCC) | Linux-specific native process access (`.so`) |
| `ReClass.NET_Launcher` | C# | Selects x86 or x64 build and launches the main exe |
| `ReClass.NET_Tests` | C# (xUnit) | Unit tests, primarily for `EndianBitConverter` |

**Project Dependency and Runtime Loading**

```mermaid
graph TD
    Launcher["ReClass.NET_Launcher\n(selects x86 or x64)"] -->|"launches"| Main["ReClass.NET\n(WinForms exe)"]
    Main -->|"P/Invoke at runtime"| NativeCore["NativeCore.dll\n(Windows, MSVC)"]
    Main -->|"P/Invoke at runtime"| NativeCoreUnix["NativeCore.so\n(Linux, GCC)"]
    Tests["ReClass.NET_Tests\n(xUnit)"] -->|"references"| Main
```

Sources: [ReClass.NET.sln:6-25](), [ReClass.NET/ReClass.NET.csproj:1-20]()

---

## Internal Subsystems

Within `ReClass.NET`, the codebase is organized into directories that correspond directly to subsystems:

**Subsystem Interaction Map**

```mermaid
graph LR
    MainForm["Forms/MainForm"] -->|"attaches/closes"| RemoteProcess["Memory/RemoteProcess"]
    MainForm -->|"manages"| ReClassNetProject["Project/ReClassNetProject"]
    ReClassNetProject -->|"owns"| ClassNode["Nodes/ClassNode\n(node tree root)"]
    MemoryViewControl["Controls/MemoryViewControl"] -->|"renders"| ClassNode
    MemoryViewControl -->|"reads buffer via"| RemoteProcess
    RemoteProcess -->|"delegates to"| CoreFunctionsManager["Core/CoreFunctionsManager"]
    CoreFunctionsManager -->|"wraps"| NativeCoreWrapper["Core/NativeCoreWrapper\n(P/Invoke)"]
    NativeCoreWrapper -->|"calls"| NativeCore["NativeCore.dll / NativeCore.so"]
    MainForm -->|"launches"| Scanner["MemoryScanner/Scanner"]
    Scanner -->|"reads via"| RemoteProcess
    MainForm -->|"invokes"| CodeGen["CodeGenerator/ICodeGenerator"]
    CodeGen -->|"traverses"| ClassNode
    RemoteProcess -->|"uses"| AddressParser["AddressParser/Parser\n+ DynamicCompiler"]
```

Sources: [ReClass.NET/Memory/RemoteProcess.cs:22-98](), [ReClass.NET/UI/NodeTypesBuilder.cs:15-30]()

---

## Core Data Flow: Rendering a Memory View

On each render cycle, the following path executes to turn raw process bytes into displayed node values:

```mermaid
sequenceDiagram
    participant MVC as "MemoryViewControl"
    participant CN as "ClassNode"
    participant BN as "BaseNode.Draw()"
    participant MB as "MemoryBuffer"
    participant RP as "RemoteProcess"
    participant CFM as "CoreFunctionsManager"
    participant NC as "NativeCore"

    MVC->>CN: "Draw(DrawContext)"
    CN->>BN: "Draw(DrawContext) per child"
    BN->>MB: "read typed value at Offset"
    MB->>RP: "ReadRemoteMemoryIntoBuffer(address, buffer)"
    RP->>CFM: "ReadRemoteMemory(handle, addr, buf)"
    CFM->>NC: "exported ReadRemoteMemory()"
    NC-->>CFM: "raw bytes"
    CFM-->>RP: "bool success"
    RP-->>MB: "populated buffer"
    MB-->>BN: "typed value for display"
```

Sources: [ReClass.NET/Memory/RemoteProcess.cs:151-178]()

---

## Node Type Overview

Every typed field in a memory view is a subclass of `BaseNode`. The `NodeTypesBuilder` class registers the complete set of built-in types grouped by category:

| Group | Node Types |
|---|---|
| Hex | `Hex8Node`, `Hex16Node`, `Hex32Node`, `Hex64Node` |
| Signed integers | `Int8Node`, `Int16Node`, `Int32Node`, `Int64Node`, `NIntNode` |
| Unsigned integers | `UInt8Node`, `UInt16Node`, `UInt32Node`, `UInt64Node`, `NUIntNode` |
| Boolean / Bit | `BoolNode`, `BitFieldNode`, `EnumNode` |
| Floating-point | `FloatNode`, `DoubleNode` |
| Vector / Matrix | `Vector2Node`–`Vector4Node`, `Matrix3x3Node`, `Matrix3x4Node`, `Matrix4x4Node` |
| Text | `Utf8TextNode`, `Utf16TextNode`, `Utf8TextPtrNode`, `Utf16TextPtrNode` |
| Structural | `PointerNode`, `ArrayNode`, `UnionNode`, `ClassInstanceNode` |
| Code | `VirtualMethodTableNode`, `FunctionNode`, `FunctionPtrNode` |

Plugin-provided node types are added via `NodeTypesBuilder.AddPluginNodeGroup()`. Full documentation is in [Node System](#3).

Sources: [ReClass.NET/UI/NodeTypesBuilder.cs:19-30]()

---

## Plugin Architecture Summary

Plugins are `.dll` files placed in the `Plugins` subdirectory next to the executable. The `PluginManager` class discovers and loads them. Plugins interact with the host via `IPluginHost` / `DefaultPluginHost` and can:

- Register additional node types via `NodeTypesBuilder.AddPluginNodeGroup()`
- Supply an alternative `ICoreProcessFunctions` implementation (e.g., driver-based access)
- Provide `INodeInfoReader` implementations to annotate hex comment nodes
- Interact with the main window through `LinkedWindowFeatures`

---

## Documentation Map

| Page | Title | Key Types / Files |
|---|---|---|
| [1.1](#1.1) | Architecture and Solution Structure | `ReClass.NET.sln`, Makefiles, `NativeCore/` layout |
| [2](#2) | Memory Interaction | `RemoteProcess`, `CoreFunctionsManager`, `NativeCoreWrapper` |
| [2.1](#2.1) | RemoteProcess | `RemoteProcess.cs` |
| [2.2](#2.2) | NativeCore Interface | `NativeCore` exported function signatures, data structures |
| [2.3](#2.3) | NativeCore Windows Implementation | Windows-specific C++ source files |
| [2.4](#2.4) | Address Parser | `Parser`, `DynamicCompiler`, `Interpreter`, `IExpression` |
| [3](#3) | Node System | `BaseNode`, `ClassNode`, `BaseContainerNode` |
| [3.1](#3.1) | Base Node Classes | `BaseNode`, `ClassNode`, `PointerNode`, `FunctionNode` |
| [3.2](#3.2) | Container and Wrapper Nodes | `BaseContainerNode`, `BaseWrapperNode` |
| [3.3](#3.3) | Primitive and Numeric Nodes | `BaseNumericNode`, `FloatNode`, `BaseTextPtrNode` |
| [3.4](#3.4) | Hex Nodes and Node Dissection | `BaseHexCommentNode`, `NodeDissector`, `INodeInfoReader` |
| [3.5](#3.5) | Enum and Union Nodes | `EnumNode`, `UnionNode`, `EnumDescription` |
| [4](#4) | User Interface | `MainForm`, `MemoryViewControl`, `HotSpot` |
| [4.1](#4.1) | Application Startup and Settings | `Program`, `Settings`, `DpiUtil` |
| [4.2](#4.2) | Main Window | `MainForm` |
| [4.3](#4.3) | Memory View Control | `MemoryViewControl`, `HotSpotTextBox`, `NodeTypesBuilder` |
| [4.4](#4.4) | Memory Scanner UI | `ScannerForm`, `InputCorrelatorForm` |
| [4.5](#4.5) | Enum Management UI | `EnumEditorForm`, `EnumSelectionForm` |
| [5](#5) | Project Management and Data Exchange | `ReClassNetProject`, `.rcnet` format |
| [5.1](#5.1) | ReClassNetProject | `ReClassNetProject`, `CppTypeMapping`, `CustomDataMap` |
| [5.2](#5.2) | ReClass.NET File Format | `ReClassNetFile`, `ReClassClipboard` |
| [5.3](#5.3) | Legacy File Format Import | `ReClassFile`, `ReClassQtFile` |
| [6](#6) | Memory Scanner | `Scanner`, `ScanResultStore`, `IScannerWorker` |
| [6.1](#6.1) | Scanner Core | `Scanner`, `ScanResultStore`, `ScanResultBlock` |
| [6.2](#6.2) | Memory Comparers | `ISimpleScanComparer`, `ByteMemoryComparer`, `ScanResult` |
| [7](#7) | Code Generation | `ICodeGenerator` |
| [7.1](#7.1) | C++ Code Generator | `CppCodeGenerator`, `CppTypeMapping` |
| [7.2](#7.2) | C# Code Generator | `CSharpCodeGenerator` |
| [8](#8) | Utilities and Extensions | `EndianBitConverter`, `RtfBuilder`, `StringExtensions` |
| [8.1](#8.1) | Endian Bit Converter | `EndianBitConverter`, `LittleEndianBitConverter` |
| [8.2](#8.2) | RTF Builder | `RtfBuilder` |
| [8.3](#8.3) | String and LINQ Extensions | `StringExtensions`, `LinqExtensions` |

Sources: [ReClass.NET.sln:1-25](), [README.md:1-98]()

---

# Page: Architecture and Solution Structure

# Architecture and Solution Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [Dependencies/nuget.exe](Dependencies/nuget.exe)
- [Makefile](Makefile)
- [NativeCore/Shared/DistormHelper.cpp](NativeCore/Shared/DistormHelper.cpp)
- [NativeCore/Unix/Makefile](NativeCore/Unix/Makefile)
- [README.md](README.md)
- [ReClass.NET.sln](ReClass.NET.sln)
- [ReClass.NET/Makefile](ReClass.NET/Makefile)
- [ReClass.NET/Memory/ProcessInfo.cs](ReClass.NET/Memory/ProcessInfo.cs)
- [ReClass.NET/Memory/RemoteProcess.cs](ReClass.NET/Memory/RemoteProcess.cs)
- [ReClass.NET/Memory/UnionDataType.cs](ReClass.NET/Memory/UnionDataType.cs)
- [ReClass.NET/Nodes/ArrayNode.cs](ReClass.NET/Nodes/ArrayNode.cs)
- [ReClass.NET/ReClass.NET.csproj](ReClass.NET/ReClass.NET.csproj)
- [ReClass.NET/UI/HotSpot.cs](ReClass.NET/UI/HotSpot.cs)
- [ReClass.NET/UI/NodeTypesBuilder.cs](ReClass.NET/UI/NodeTypesBuilder.cs)
- [ReClass.NET_Launcher/Makefile](ReClass.NET_Launcher/Makefile)
- [ReClass.NET_Tests/Properties/AssemblyInfo.cs](ReClass.NET_Tests/Properties/AssemblyInfo.cs)

</details>



This page describes the physical layout of the ReClass.NET repository: what projects exist, how they depend on one another, the boundary between managed C# code and native C++ code, and how the build system assembles everything. For details on how managed code calls into the native layer at runtime, see [NativeCore Interface](#2.2). For runtime behavior of the main application entry point, see [Application Startup and Settings](#4.1).

---

## Solution Overview

The repository contains a single Visual Studio solution file, [ReClass.NET.sln](), which defines five projects:

| Project | Type | Language | Purpose |
|---|---|---|---|
| `ReClass.NET` | WinExe | C# (.NET 4.7.2) | Main application: UI, node system, scanner, code generation, plugins |
| `NativeCore` | DLL | C++ | Windows-specific OS interaction (memory R/W, process enumeration, debugger) |
| `NativeCore.Unix` | Shared Library | C++ | Linux-specific OS interaction (same exported interface as NativeCore) |
| `ReClass.NET_Launcher` | WinExe | C# | Small bootstrapper that selects and launches the x86 or x64 `ReClass.NET` executable |
| `ReClass.NET_Tests` | Test | C# (xUnit) | Unit tests, primarily for utility classes like `EndianBitConverter` |

Sources: [ReClass.NET.sln:1-95]()

---

## Project Dependency Graph

**Diagram: Solution-level project dependencies**

```mermaid
graph TD
    Launcher["ReClass.NET_Launcher\n(ReClass.NET_Launcher.csproj)"]
    Main["ReClass.NET\n(ReClass.NET.csproj)"]
    NC["NativeCore\n(NativeCore.vcxproj)\nWindows DLL"]
    NCU["NativeCore.Unix\n(NativeCore.Unix.vcxproj)\nLinux .so"]
    Tests["ReClass.NET_Tests\n(ReClass.NET_Tests.csproj)"]

    Launcher -->|"build dependency"| Main
    Main -->|"build dependency"| NC
    Main -->|"runtime: loads NativeCore.so"| NCU
    Tests -->|"references"| Main
```

The `ReClass.NET` project has explicit MSBuild `ProjectDependencies` on both `ReClass.NET_Launcher` and `NativeCore` [ReClass.NET.sln:6-10](). `NativeCore.Unix` is not a formal MSBuild dependency because it is built separately via Makefile and the resulting `.so` is copied into the output directory at distribution time.

Sources: [ReClass.NET.sln:1-25](), [Makefile:62-77]()

---

## Managed / Native Code Split

ReClass.NET is structured as a managed C# application that loads a platform-specific native DLL at startup to perform OS-level operations. The C# code never directly calls Win32 or Linux kernel APIs for process interaction — instead it always goes through the native layer.

**Diagram: Managed-to-native call path (key types)**

```mermaid
graph LR
    subgraph "Managed C# (ReClass.NET.exe)"
        RP["RemoteProcess\n(Memory/RemoteProcess.cs)"]
        CFM["CoreFunctionsManager\n(Core/CoreFunctionsManager.cs)"]
        NCW["NativeCoreWrapper\n(Core/NativeCoreWrapper.cs)"]
        ICF["ICoreProcessFunctions\n(Core/ICoreProcessFunctions.cs)"]
        IICF["IInternalCoreFunctions\n(Core/IInternalCoreFunctions.cs)"]
    end

    subgraph "Native DLL (NativeCore.dll / NativeCore.so)"
        NC["Exported C functions\n(ReadRemoteMemory, WriteRemoteMemory,\nEnumerateProcesses, ...)"]
    end

    RP -->|"uses"| CFM
    CFM -->|"wraps"| NCW
    NCW -->|"implements"| ICF
    NCW -->|"implements"| IICF
    NCW -->|"P/Invoke"| NC
```

The interfaces `ICoreProcessFunctions` and `IInternalCoreFunctions` define what operations are available to the rest of the C# codebase. `NativeCoreWrapper` provides the real implementation via P/Invoke. Plugin authors can supply alternative implementations of these interfaces (e.g., a driver-backed reader) without touching the native layer.

Sources: [ReClass.NET/Memory/RemoteProcess.cs:24-26](), [ReClass.NET/ReClass.NET.csproj:148-153]()

---

## ReClass.NET Main Project Structure

The `ReClass.NET` project (target framework `net472`, output type `WinExe`) compiles to `ReClass.NET.exe`. It is built in two platform variants controlled by the `Platform` property:

| Configuration | Define Constants | Output Path |
|---|---|---|
| `Debug\|x86` | `TRACE;DEBUG` | `bin\Debug\x86\` |
| `Debug\|x64` | `TRACE;DEBUG;RECLASSNET64` | `bin\Debug\x64\` |
| `Release\|x86` | `TRACE;RELEASE` | `bin\Release\x86\` |
| `Release\|x64` | `TRACE;RECLASSNET64;RELEASE` | `bin\Release\x64\` |

The `RECLASSNET64` preprocessor symbol is used throughout both the C# and C++ sources to switch pointer-size-dependent code paths. For example, [ReClass.NET/Memory/RemoteProcess.cs:200-204]() reads RTTI using 32-bit or 64-bit offsets depending on this symbol, and [NativeCore/Shared/DistormHelper.cpp:45-51]() switches disassembly mode between `Decode32Bits` and `Decode64Bits`.

Sources: [ReClass.NET/ReClass.NET.csproj:21-107]()

### Internal Namespace Layout

The C# source files are organized into namespaces that map directly to subdirectories of the `ReClass.NET/` folder:

| Namespace | Directory | Contents |
|---|---|---|
| `ReClassNET.AddressParser` | `AddressParser/` | Expression parser, tokenizer, compiler/interpreter for address formulas |
| `ReClassNET.CodeGenerator` | `CodeGenerator/` | `ICodeGenerator`, `CppCodeGenerator`, `CSharpCodeGenerator` |
| `ReClassNET.Core` | `Core/` | `CoreFunctionsManager`, `NativeCoreWrapper`, `ICoreProcessFunctions` |
| `ReClassNET.DataExchange` | `DataExchange/` | File format readers/writers (`.rcnet`, legacy ReClass, Cheat Engine, etc.) |
| `ReClassNET.Debugger` | `Debugger/` | `RemoteDebugger`, breakpoint types |
| `ReClassNET.Forms` | `Forms/` | All WinForms `Form` subclasses |
| `ReClassNET.Logger` | `Logger/` | `ILogger`, `GuiLogger`, `NullLogger` |
| `ReClassNET.Memory` | `Memory/` | `RemoteProcess`, `MemoryBuffer`, `Section`, `Module`, `NodeDissector` |
| `ReClassNET.MemoryScanner` | `MemoryScanner/` | `Scanner`, `ScanResultStore`, comparers, worker types |
| `ReClassNET.Native` | `Native/` | `INativeMethods`, Windows/Unix P/Invoke declarations |
| `ReClassNET.Nodes` | `Nodes/` | All node types (`BaseNode`, `ClassNode`, `PointerNode`, hex/int/float nodes, etc.) |
| `ReClassNET.Plugins` | `Plugins/` | `PluginManager`, `IPluginHost`, `Plugin`, `DefaultPluginHost` |
| `ReClassNET.Project` | `Project/` | `ReClassNetProject`, `EnumDescription`, `CppTypeMapping` |
| `ReClassNET.Symbols` | `Symbols/` | `SymbolStore`, `SymbolReader` (PDB via DIA SDK) |
| `ReClassNET.UI` | `UI/` | `DpiUtil`, `HotSpot`, `NodeTypesBuilder`, `LinkedWindowFeatures` |
| `ReClassNET.Util` | `Util/` | `EndianBitConverter`, `RtfBuilder`, extension helpers |

Sources: [ReClass.NET/ReClass.NET.csproj:137-532]()

---

## NativeCore Projects

Both `NativeCore` (Windows) and `NativeCore.Unix` (Linux) expose the same set of exported C functions. The shared C++ source for disassembly logic lives in `NativeCore/Shared/` and is compiled into both binaries.

**Diagram: NativeCore source layout and shared code**

```mermaid
graph TD
    subgraph "NativeCore/Windows/"
        WRC["NativeCore.vcxproj"]
        WEnumProc["EnumerateProcesses.cpp"]
        WOpenProc["OpenRemoteProcess.cpp"]
        WReadMem["ReadRemoteMemory.cpp"]
        WWriteMem["WriteRemoteMemory.cpp"]
        WDebug["Debugger.cpp"]
        WEnum["EnumerateRemoteSectionsAndModules.cpp"]
        WCtrl["ControlRemoteProcess.cpp"]
        WInput["Input.cpp"]
    end

    subgraph "NativeCore/Unix/"
        URC["NativeCore.Unix.vcxproj\n+ Makefile"]
        UEnumProc["EnumerateProcesses.cpp"]
        UOpenProc["OpenRemoteProcess.cpp"]
        UReadMem["ReadRemoteMemory.cpp"]
        UWriteMem["WriteRemoteMemory.cpp"]
        UDebug["Debugger.cpp"]
        UEnum["EnumerateRemoteSectionsAndModules.cpp"]
        UCtrl["ControlRemoteProcess.cpp"]
        UInput["Input.cpp"]
    end

    subgraph "NativeCore/Shared/"
        DistormHelper["DistormHelper.cpp"]
        DisasmCode["DisassembleCode.cpp"]
    end

    subgraph "NativeCore/Dependencies/distorm/"
        Distorm["distorm library\n(C source)"]
    end

    WRC -->|"compiles"| WEnumProc & WOpenProc & WReadMem & WWriteMem & WDebug & WEnum & WCtrl & WInput
    URC -->|"compiles"| UEnumProc & UOpenProc & UReadMem & UWriteMem & UDebug & UEnum & UCtrl & UInput
    WRC & URC -->|"compile shared"| DistormHelper & DisasmCode
    DistormHelper & DisasmCode -->|"uses"| Distorm
```

The output artifacts are:
- Windows: `NativeCore.dll` (x86 or x64, placed next to `ReClass.NET.exe`)
- Linux: `NativeCore.so` (x86 or x64, placed next to `ReClass.NET.exe`)

Sources: [NativeCore/Unix/Makefile:1-52](), [NativeCore/Shared/DistormHelper.cpp:1-10]()

---

## ReClass.NET_Launcher

`ReClass.NET_Launcher` is a small C# `WinExe` that inspects the current OS bitness at startup and launches the matching `ReClass.NET.exe` from the `x86\` or `x64\` subdirectory. This is the binary end-users run directly. It has no knowledge of internal ReClass.NET structures; it only manages process launch.

Sources: [ReClass.NET.sln:16-16](), [ReClass.NET_Launcher/Makefile:1-29]()

---

## ReClass.NET_Tests

`ReClass.NET_Tests` is an xUnit test project targeting `net472`. It primarily tests self-contained utility code (notably `EndianBitConverter` and associated helpers) that does not require a live process or native DLL. See [Utilities and Extensions](#8) and [Endian Bit Converter](#8.1) for details on what is tested.

Sources: [ReClass.NET_Tests/Properties/AssemblyInfo.cs:1-20]()

---

## Build System

The repository supports two build workflows: Visual Studio on Windows and Makefile-based cross-platform builds.

### Visual Studio (Windows)

Open `ReClass.NET.sln` in Visual Studio 2019 or later. Building the solution compiles all five projects according to the dependency order declared in the solution. The C++ `NativeCore` project builds via the MSVC toolchain integrated into Visual Studio.

### Makefile (Linux / CI)

A top-level [Makefile]() coordinates the three Linux-buildable components. Each subproject has its own Makefile:

| Makefile | Tool | What it builds |
|---|---|---|
| `ReClass.NET/Makefile` | `msbuild` (Mono) | `ReClass.NET.exe` x86 + x64 |
| `ReClass.NET_Launcher/Makefile` | `msbuild` (Mono) | `ReClass.NET_Launcher.exe` |
| `NativeCore/Unix/Makefile` | `g++` | `NativeCore.so` x86 + x64 |

The `dist` target in the root Makefile copies all build artifacts into a unified `build/` directory tree and places `NativeCore.so` next to the appropriate `ReClass.NET.exe` variants [Makefile:62-77]().

### Docker / Podman

The root Makefile provides `docker_all`, `docker_debug`, `docker_release`, `podman_all`, `podman_debug`, and `podman_release` targets. C# projects build inside a `mono:latest` container; `NativeCore.Unix` builds inside a `gcc_multilib` container (which must be built once from the Dockerfile in `README.md`). The `gcc_multilib` image installs `g++-multilib` to enable cross-compilation of both x86 and x64 `.so` files from a single host [Makefile:32-61](), [ReClass.NET/Makefile:24-38](), [ReClass.NET_Launcher/Makefile:19-29]().

**Diagram: Makefile build flow**

```mermaid
flowchart TD
    RootMake["Makefile (root)\ntargets: debug, release, dist"]

    RootMake --> LauncherMake["ReClass.NET_Launcher/Makefile\nmsbuild ReClass.NET_Launcher.csproj"]
    RootMake --> MainMake["ReClass.NET/Makefile\nmsbuild ReClass.NET.csproj (x86 + x64)"]
    RootMake --> UnixMake["NativeCore/Unix/Makefile\ng++ -> NativeCore.so (x86 + x64)"]
    RootMake --> Dist["dist target\nAssembles build/ directory\ncopies .exe, .so, Dependencies/*"]

    LauncherMake --> LauncherBin["ReClass.NET_Launcher.exe"]
    MainMake --> MainBin86["ReClass.NET.exe (x86)"]
    MainMake --> MainBin64["ReClass.NET.exe (x64)"]
    UnixMake --> SoBin86["NativeCore.so (x86)"]
    UnixMake --> SoBin64["NativeCore.so (x64)"]

    LauncherBin & MainBin86 & MainBin64 & SoBin86 & SoBin64 --> Dist
```

Sources: [Makefile:1-77](), [ReClass.NET/Makefile:1-39](), [ReClass.NET_Launcher/Makefile:1-29](), [NativeCore/Unix/Makefile:1-52]()

---

## Key Third-Party Dependencies

The following dependencies are bundled in the `Dependencies/` directory and are referenced by the C# project:

| Assembly / Library | Used for |
|---|---|
| `ColorCode.dll` | Syntax highlighting in the code generation output form |
| `Dia2Lib.dll` | COM interop for reading `.pdb` debug symbol files via the DIA SDK |
| `Microsoft.ExceptionMessageBox.dll` | Structured exception display dialog |
| `distorm` (C source) | Disassembly of x86/x64 instructions inside `NativeCore` (both Windows and Unix) |

Sources: [ReClass.NET/ReClass.NET.csproj:112-135](), [NativeCore/Unix/Makefile:9]()

---

# Page: Memory Interaction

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

# Page: RemoteProcess

# RemoteProcess

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/AddressParser/DynamicCompiler.cs](ReClass.NET/AddressParser/DynamicCompiler.cs)
- [ReClass.NET/AddressParser/IExecutor.cs](ReClass.NET/AddressParser/IExecutor.cs)
- [ReClass.NET/AddressParser/Interpreter.cs](ReClass.NET/AddressParser/Interpreter.cs)
- [ReClass.NET/Extensions/IRemoteMemoryReaderExtension.cs](ReClass.NET/Extensions/IRemoteMemoryReaderExtension.cs)
- [ReClass.NET/Memory/IRemoteMemoryReader.cs](ReClass.NET/Memory/IRemoteMemoryReader.cs)
- [ReClass.NET/Memory/RemoteProcess.cs](ReClass.NET/Memory/RemoteProcess.cs)
- [ReClass.NET/Nodes/ArrayNode.cs](ReClass.NET/Nodes/ArrayNode.cs)
- [ReClass.NET/ReClass.NET.csproj](ReClass.NET/ReClass.NET.csproj)
- [ReClass.NET/UI/NodeTypesBuilder.cs](ReClass.NET/UI/NodeTypesBuilder.cs)
- [ReClass.NET_Tests/AddressParser/DynamicCompilerTest.cs](ReClass.NET_Tests/AddressParser/DynamicCompilerTest.cs)
- [ReClass.NET_Tests/AddressParser/ExecutorTest.cs](ReClass.NET_Tests/AddressParser/ExecutorTest.cs)
- [ReClass.NET_Tests/AddressParser/InterpreterTest.cs](ReClass.NET_Tests/AddressParser/InterpreterTest.cs)

</details>



`RemoteProcess` is the primary managed C# abstraction for interacting with a target process. It sits between the high-level UI and node system and the low-level native `NativeCore` plugin, providing memory read/write, module and section enumeration, address parsing, symbol loading, RTTI lookup, and process lifecycle management in a single, thread-safe class.

This page covers the `RemoteProcess` class exclusively. For the native functions it delegates to, see [NativeCore Interface](#2.2). For the address expression parser invoked by `ParseAddress`, see [Address Parser](#2.4).

---

## Class Overview

`RemoteProcess` is defined in [ReClass.NET/Memory/RemoteProcess.cs:21-554]() and implements three interfaces:

| Interface | Purpose |
|---|---|
| `IRemoteMemoryReader` | Raw byte reading and RTTI resolution |
| `IRemoteMemoryWriter` | Raw byte writing |
| `IProcessReader` | Module lookup (used by the address parser) |
| `IDisposable` | Calls `Close()` on disposal |

**Core dependencies diagram:**

```mermaid
classDiagram
    class RemoteProcess {
        -CoreFunctionsManager coreFunctions
        -RemoteDebugger debugger
        -SymbolStore symbols
        -ProcessInfo process
        -IntPtr handle
        -List~Module~ modules
        -List~Section~ sections
        -Dictionary~string,Func~ formulaCache
        -Dictionary~IntPtr,string~ rttiCache
        +Open(ProcessInfo)
        +Close()
        +UpdateProcessInformationsAsync()
        +ParseAddress(string) IntPtr
        +LoadAllSymbolsAsync(...)
        +ControlRemoteProcess(ControlRemoteProcessAction)
    }
    class IRemoteMemoryReader {
        +ReadRemoteMemory(IntPtr, int) byte[]
        +ReadRemoteMemoryIntoBuffer(IntPtr, byte[])
        +ReadRemoteRuntimeTypeInformation(IntPtr) string
        +BitConverter EndianBitConverter
    }
    class IRemoteMemoryWriter {
        +WriteRemoteMemory(IntPtr, byte[]) bool
    }
    class IProcessReader {
        +GetModuleByName(string) Module
    }
    class CoreFunctionsManager {
        +OpenRemoteProcess(int, ProcessAccess) IntPtr
        +CloseRemoteProcess(IntPtr)
        +ReadRemoteMemory(...)
        +WriteRemoteMemory(...)
        +EnumerateRemoteSectionsAndModules(...)
        +ControlRemoteProcess(...)
    }
    class RemoteDebugger
    class SymbolStore
    RemoteProcess ..|> IRemoteMemoryReader
    RemoteProcess ..|> IRemoteMemoryWriter
    RemoteProcess ..|> IProcessReader
    RemoteProcess --> CoreFunctionsManager
    RemoteProcess --> RemoteDebugger
    RemoteProcess --> SymbolStore
```

Sources: [ReClass.NET/Memory/RemoteProcess.cs:21-97]()

---

## Construction

`RemoteProcess` is constructed with a `CoreFunctionsManager` instance, which encapsulates all native plugin function pointers. The constructor also creates a bound `RemoteDebugger`.

```
RemoteProcess(CoreFunctionsManager coreFunctions)
```

`Program.cs` creates the single global instance at startup, passing in the loaded `CoreFunctionsManager`. See [Application Startup and Settings](#4.1) for that sequence.

Sources: [ReClass.NET/Memory/RemoteProcess.cs:90-97]()

---

## Process Lifecycle

### Open and Close

**Process lifecycle state diagram:**

```mermaid
stateDiagram-v2
    [*] --> Closed: "constructor"
    Closed --> Attached: "Open(ProcessInfo)"
    Attached --> Attached: "Open(same ProcessInfo) - no-op"
    Attached --> Closing: "Close() / Dispose()"
    Closing --> Closed: "ProcessClosed event fired"
    Attached --> Closing: "Open(different ProcessInfo) calls Close() first"
```

`Open(ProcessInfo info)` [ReClass.NET/Memory/RemoteProcess.cs:106-125]():
1. If `process == info`, does nothing.
2. Acquires `processSync`, calls `Close()` (if already attached), clears `rttiCache`.
3. Sets `process = info` and calls `coreFunctions.OpenRemoteProcess(process.Id, ProcessAccess.Full)` to obtain `handle`.
4. Fires `ProcessAttached`.

`Close()` [ReClass.NET/Memory/RemoteProcess.cs:128-147]():
1. Fires `ProcessClosing`.
2. Acquires `processSync`, calls `debugger.Terminate()`, then `coreFunctions.CloseRemoteProcess(handle)`.
3. Resets `handle = IntPtr.Zero` and `process = null`.
4. Fires `ProcessClosed`.

`Dispose()` simply delegates to `Close()`.

### IsValid

```
public bool IsValid => process != null && coreFunctions.IsProcessValid(handle);
```

Read/write operations check `IsValid` before proceeding. If the check fails, `Close()` is called automatically and the operation returns `false` or zeroed data [ReClass.NET/Memory/RemoteProcess.cs:88]().

---

## Events

| Event | Delegate | Fired when |
|---|---|---|
| `ProcessAttached` | `RemoteProcessEvent` | After `handle` is obtained in `Open()` |
| `ProcessClosing` | `RemoteProcessEvent` | Before the debugger and handle are torn down in `Close()` |
| `ProcessClosed` | `RemoteProcessEvent` | After `handle` is released and `process` is null |

`RemoteProcessEvent` is defined as `delegate void RemoteProcessEvent(RemoteProcess sender)` [ReClass.NET/Memory/RemoteProcess.cs:19]().

`MainForm` subscribes to these events to update UI state. The memory scanner also observes `ProcessClosed` to halt active scans.

Sources: [ReClass.NET/Memory/RemoteProcess.cs:43-49]()

---

## Memory Reading

`RemoteProcess` implements `IRemoteMemoryReader`. The core method is `ReadRemoteMemoryIntoBuffer`, which delegates directly to `coreFunctions.ReadRemoteMemory`. If the process is not valid, the buffer is zeroed and `false` is returned.

```mermaid
flowchart TD
    A["ReadRemoteMemory(address, size)"] --> B["Allocate byte[size]"]
    B --> C["ReadRemoteMemoryIntoBuffer(address, ref buffer)"]
    C --> D{"IsValid?"}
    D -- No --> E["Close(); FillWithZero(); return false"]
    D -- Yes --> F["coreFunctions.ReadRemoteMemory(handle, address, ref buffer, offset, length)"]
```

### Available read overloads

The `IRemoteMemoryReader` interface is extended by static methods in `IRemoteMemoryReaderExtension` [ReClass.NET/Extensions/IRemoteMemoryReaderExtension.cs:1-146](), which build typed reads on top of `ReadRemoteMemory`:

| Extension method | Return type |
|---|---|
| `ReadRemoteInt8` | `sbyte` |
| `ReadRemoteUInt8` | `byte` |
| `ReadRemoteInt16` / `ReadRemoteUInt16` | `short` / `ushort` |
| `ReadRemoteInt32` / `ReadRemoteUInt32` | `int` / `uint` |
| `ReadRemoteInt64` / `ReadRemoteUInt64` | `long` / `ulong` |
| `ReadRemoteFloat` | `float` |
| `ReadRemoteDouble` | `double` |
| `ReadRemoteIntPtr` | `IntPtr` (4 or 8 bytes by build target) |
| `ReadRemoteString` | `string` (fixed length, prints non-printable as `.`) |
| `ReadRemoteStringUntilFirstNullCharacter` | `string` (null-terminated) |

All multi-byte conversions go through `BitConverter` (an `EndianBitConverter`), which defaults to `EndianBitConverter.System`.

Sources: [ReClass.NET/Memory/RemoteProcess.cs:149-332](), [ReClass.NET/Memory/IRemoteMemoryReader.cs:1-33](), [ReClass.NET/Extensions/IRemoteMemoryReaderExtension.cs:1-146]()

### RTTI Reading

`ReadRemoteRuntimeTypeInformation(IntPtr address)` [ReClass.NET/Memory/RemoteProcess.cs:190-212]() reads MSVC Run-Time Type Information from the target. Results are cached in `rttiCache`. The implementation diverges based on build target:

- **32-bit** (`ReadRemoteRuntimeTypeInformation32`): Reads the class hierarchy descriptor at `address - 4`, walks the base class array, and decodes mangled names using `NativeMethods.UndecorateSymbolName`.
- **64-bit** (`ReadRemoteRuntimeTypeInformation64`): Uses base-relative offsets stored in the object locator structure.

Both produce a string of the form `DerivedClass : BaseClass : ...`.

Sources: [ReClass.NET/Memory/RemoteProcess.cs:215-330]()

---

## Memory Writing

`WriteRemoteMemory(IntPtr address, byte[] data)` [ReClass.NET/Memory/RemoteProcess.cs:336-347]() checks `IsValid` then calls `coreFunctions.WriteRemoteMemory(handle, address, ref data, 0, data.Length)`. Typed write helpers live in `IRemoteMemoryWriterExtension`.

---

## Module and Section Management

`RemoteProcess` maintains sorted, thread-safe in-memory lists of `Module` and `Section` objects, both protected by dedicated lock objects (`modules` and `sections`).

### UpdateProcessInformations

`UpdateProcessInformations()` is the synchronous wrapper; `UpdateProcessInformationsAsync()` [ReClass.NET/Memory/RemoteProcess.cs:434-472]() does the actual work on a background thread:

1. Calls `EnumerateRemoteSectionsAndModules` to get fresh lists from `coreFunctions`.
2. Sorts both lists by start address.
3. Replaces the internal `modules` and `sections` lists under their respective locks.

If the process is not valid, both lists are simply cleared.

### Lookup helpers

| Method | Description |
|---|---|
| `GetSectionToPointer(IntPtr)` | Binary-searches `sections` for the section whose `[Start, End)` contains the address |
| `GetModuleToPointer(IntPtr)` | Binary-searches `modules` for the module whose range contains the address |
| `GetModuleByName(string)` | Case-insensitive name match against `modules` |
| `GetNamedAddress(IntPtr)` | Checks `NamedAddresses` dict, then `GetSectionToPointer`, then `GetModuleToPointer`; returns a formatted string like `<CODE>game.exe.1A2B3C` |

`GetModuleByName` is also the implementation required by `IProcessReader`, used by the address parser when resolving `<module.name>` tokens.

Sources: [ReClass.NET/Memory/RemoteProcess.cs:350-424]()

---

## Address Parsing

`ParseAddress(string addressFormula)` [ReClass.NET/Memory/RemoteProcess.cs:477-491]() evaluates an address expression string (e.g., `<game.exe> + 0x1A4C` or `[[<game.exe>+0x10],4]`) and returns the resulting `IntPtr`.

**Execution flow:**

```mermaid
flowchart LR
    A["ParseAddress(addressFormula)"] --> B{"formulaCache hit?"}
    B -- Yes --> E["func(this)"]
    B -- No --> C["Parser.Parse(addressFormula) -> IExpression"]
    C --> D["DynamicCompiler.CompileExpression(expression) -> Func<IProcessReader,IntPtr>"]
    D --> F["formulaCache.Add(addressFormula, func)"]
    F --> E
    E --> G["return IntPtr"]
```

The compiled `Func<IProcessReader, IntPtr>` receives `this` (`RemoteProcess`) as the `IProcessReader`, which lets it call `GetModuleByName` and `ReadRemoteMemory` at evaluation time. Results are cached in `formulaCache` by formula string to avoid recompiling.

The parser and compiler are documented in detail in [Address Parser](#2.4).

Sources: [ReClass.NET/Memory/RemoteProcess.cs:477-491](), [ReClass.NET/AddressParser/DynamicCompiler.cs:1-120]()

---

## Symbol Loading

`LoadAllSymbolsAsync(IProgress<...> progress, CancellationToken token)` [ReClass.NET/Memory/RemoteProcess.cs:497-543]() loads debug symbols for all currently known modules in two phases:

**Phase 1 — background thread:**
Iterates the snapshot of `modules` and calls `Symbols.TryResolveSymbolsForModule(module)` for each. This may download PDB files from a symbol server and is intentionally done off the UI thread. Progress is reported per module via the `IProgress<Tuple<Module, IReadOnlyList<Module>>>` argument.

**Phase 2 — UI thread (continuation):**
Calls `Symbols.LoadSymbolsForModule(module)` for each module. COM-based symbol readers (Dia2Lib) must run on the thread that created them, which is why this step is scheduled back to the UI synchronization context via `TaskScheduler.FromCurrentSynchronizationContext()`.

Sources: [ReClass.NET/Memory/RemoteProcess.cs:497-543]()

---

## Process Control

`ControlRemoteProcess(ControlRemoteProcessAction action)` [ReClass.NET/Memory/RemoteProcess.cs:545-553]() validates `IsValid` and forwards the action to `coreFunctions.ControlRemoteProcess(handle, action)`. Supported actions (defined in NativeCore) include suspend, resume, and terminate. See [NativeCore Interface](#2.2) for the `ControlRemoteProcessAction` enumeration.

---

## Thread Safety

| Resource | Protection mechanism |
|---|---|
| `handle` / `process` | `lock (processSync)` in `Open` and `Close` |
| `modules` list | `lock (modules)` on every read and write |
| `sections` list | `lock (sections)` on every read and write |
| `formulaCache` | Accessed only from the call site of `ParseAddress`; no explicit lock (assume single caller) |
| `rttiCache` | Accessed in `ReadRemoteRuntimeTypeInformation`; no explicit lock |

`Modules` and `Sections` properties return **copies** of their lists to prevent callers from holding a reference to the live collection while it is being replaced.

Sources: [ReClass.NET/Memory/RemoteProcess.cs:62-83](), [ReClass.NET/Memory/RemoteProcess.cs:106-147](), [ReClass.NET/Memory/RemoteProcess.cs:454-471]()

---

## Public API Summary

```mermaid
flowchart LR
    subgraph "Lifecycle"
        Open["Open(ProcessInfo)"]
        Close["Close()"]
        IsValid["IsValid : bool"]
    end
    subgraph "Events"
        PA["ProcessAttached"]
        PCing["ProcessClosing"]
        PCd["ProcessClosed"]
    end
    subgraph "Memory I/O"
        RMB["ReadRemoteMemoryIntoBuffer(...)"]
        RM["ReadRemoteMemory(address, size)"]
        RRTI["ReadRemoteRuntimeTypeInformation(address)"]
        WRM["WriteRemoteMemory(address, data)"]
    end
    subgraph "Modules and Sections"
        UPI["UpdateProcessInformationsAsync()"]
        GMP["GetModuleToPointer(address)"]
        GMN["GetModuleByName(name)"]
        GSP["GetSectionToPointer(address)"]
        GNA["GetNamedAddress(address)"]
    end
    subgraph "Higher-level"
        PA2["ParseAddress(formula)"]
        LAS["LoadAllSymbolsAsync(progress, token)"]
        CRP["ControlRemoteProcess(action)"]
    end
    Open --> PA
    Close --> PCing
    Close --> PCd
```

Sources: [ReClass.NET/Memory/RemoteProcess.cs:1-554]()

---

# Page: NativeCore Interface

# NativeCore Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dependencies/nuget.exe](Dependencies/nuget.exe)
- [Makefile](Makefile)
- [NativeCore/ReClassNET_Plugin.hpp](NativeCore/ReClassNET_Plugin.hpp)
- [NativeCore/Shared/DistormHelper.cpp](NativeCore/Shared/DistormHelper.cpp)
- [NativeCore/Unix/Makefile](NativeCore/Unix/Makefile)
- [NativeCore/Unix/NativeCore.Unix.vcxproj](NativeCore/Unix/NativeCore.Unix.vcxproj)
- [NativeCore/Unix/NativeCore.Unix.vcxproj.filters](NativeCore/Unix/NativeCore.Unix.vcxproj.filters)
- [NativeCore/Unix/NativeCore.hpp](NativeCore/Unix/NativeCore.hpp)
- [NativeCore/Windows/NativeCore.hpp](NativeCore/Windows/NativeCore.hpp)
- [NativeCore/Windows/NativeCore.vcxproj](NativeCore/Windows/NativeCore.vcxproj)
- [NativeCore/Windows/NativeCore.vcxproj.filters](NativeCore/Windows/NativeCore.vcxproj.filters)
- [NativeCore/Windows/exports.def](NativeCore/Windows/exports.def)
- [README.md](README.md)
- [ReClass.NET/Makefile](ReClass.NET/Makefile)
- [ReClass.NET/Memory/ProcessInfo.cs](ReClass.NET/Memory/ProcessInfo.cs)
- [ReClass.NET/Memory/UnionDataType.cs](ReClass.NET/Memory/UnionDataType.cs)
- [ReClass.NET_Launcher/Makefile](ReClass.NET_Launcher/Makefile)

</details>



This page documents the shared NativeCore plugin interface: the binary contract between the managed ReClass.NET application and the native C++ DLLs (`NativeCore.dll` on Windows, `NativeCore.so` on Linux). It covers all exported function signatures, data structures, enumeration types, and callback types that both sides must agree on.

For information about how `RemoteProcess` in managed code consumes these functions, see [RemoteProcess](#2.1). For Windows-specific implementation details behind each function, see [NativeCore Windows Implementation](#2.3).

---

## Purpose and Scope

ReClass.NET uses native C++ shared libraries for all OS-level process interaction. The interface between the managed application and these libraries is defined entirely by two header files:

- [NativeCore/ReClassNET_Plugin.hpp]() — the shared type system (types, enumerations, structures, callbacks). Included by both the NativeCore implementations and by third-party plugins.
- Platform-specific `NativeCore.hpp` files — declare the exported function signatures.
  - [NativeCore/Windows/NativeCore.hpp]()
  - [NativeCore/Unix/NativeCore.hpp]()

The Windows DLL also uses an explicit module-definition file to control its export table: [NativeCore/Windows/exports.def]().

---

## Role in the System

**Diagram: NativeCore interface in the memory access stack**

```mermaid
flowchart TD
  A["ReClass.NET (C#)\nRemoteProcess"] -->|"P/Invoke via\nCoreFunctionsManager"| B["NativeCore.dll / NativeCore.so\n(native C++)"]
  B -->|"Win32 / ptrace APIs"| C["OS / Kernel"]
  P["Third-Party Plugins\n(C++ / C#)"] -->|"includes ReClassNET_Plugin.hpp\nor P/Invoke"| B
```

Sources: [NativeCore/ReClassNET_Plugin.hpp](), [NativeCore/Windows/NativeCore.hpp](), [NativeCore/Unix/NativeCore.hpp]()

---

## Primitive Types and Calling Convention

All types used across the boundary are defined at the top of `ReClassNET_Plugin.hpp`.

[NativeCore/ReClassNET_Plugin.hpp:22-28]()

| Alias | Underlying Type | Purpose |
|---|---|---|
| `RC_Pointer` | `void*` | Generic pointer (process handles, addresses) |
| `RC_Size` | `size_t` | Sizes and IDs |
| `RC_UnicodeChar` | `char16_t` | UTF-16 character for string fields |
| `RC_CallConv` | `__stdcall` (Windows) / *(empty)* (Linux) | Calling convention for all exported functions |
| `PATH_MAXIMUM_LENGTH` | `260` | Maximum character length of path fields |

The calling convention macro `RC_CallConv` ensures that on Windows the stdcall ABI is used (matching the P/Invoke defaults), while on Linux the default C calling convention is used with no decoration.

Sources: [NativeCore/ReClassNET_Plugin.hpp:10-28]()

---

## Enumerations

All enumerations are defined in [NativeCore/ReClassNET_Plugin.hpp:32-120]().

### `ProcessAccess`

Controls the level of access requested when opening a remote process.

| Value | Meaning |
|---|---|
| `Read` | Read-only access to process memory |
| `Write` | Write access to process memory |
| `Full` | Full access (read, write, and control) |

### `SectionProtection`

A bitmask describing the protection attributes of a memory section. The header provides `operator|` and `operator|=` overloads so flags can be combined.

[NativeCore/ReClassNET_Plugin.hpp:39-65]()

| Value | Numeric | Meaning |
|---|---|---|
| `NoAccess` | 0 | No access |
| `Read` | 1 | Readable |
| `Write` | 2 | Writable |
| `CopyOnWrite` | 4 | Copy-on-write |
| `Execute` | 8 | Executable |
| `Guard` | 16 | Guard page |

### `SectionType`

Identifies the backing type of a mapped memory section.

| Value | Meaning |
|---|---|
| `Unknown` | Type could not be determined |
| `Private` | Privately allocated memory |
| `Mapped` | File-backed mapped region |
| `Image` | PE image section |

### `SectionCategory`

A semantic classification of a memory section's intended use.

| Value | Meaning |
|---|---|
| `Unknown` | Unclassified |
| `CODE` | Executable code |
| `DATA` | Data segment |
| `HEAP` | Heap region |

### `ControlRemoteProcessAction`

Actions that can be applied to a running process.

| Value | Meaning |
|---|---|
| `Suspend` | Suspend all threads |
| `Resume` | Resume all threads |
| `Terminate` | Kill the process |

### `DebugContinueStatus`

Returned inside a `DebugEvent` to tell the debugger how to continue after handling an exception.

| Value | Meaning |
|---|---|
| `Handled` | Exception was handled; continue execution |
| `NotHandled` | Pass exception to the next handler |

### `HardwareBreakpointRegister`

Identifies which x86/x64 debug register to use for a hardware breakpoint.

| Value | Meaning |
|---|---|
| `InvalidRegister` | Sentinel / no register |
| `Dr0` | Debug register 0 |
| `Dr1` | Debug register 1 |
| `Dr2` | Debug register 2 |
| `Dr3` | Debug register 3 |

### `HardwareBreakpointTrigger`

Specifies what memory access triggers the breakpoint.

| Value | Meaning |
|---|---|
| `Execute` | Break on instruction fetch |
| `Access` | Break on read or write |
| `Write` | Break on write only |

### `HardwareBreakpointSize`

Specifies the byte width of the memory location to watch.

| Value | Numeric |
|---|---|
| `Size1` | 1 |
| `Size2` | 2 |
| `Size4` | 4 |
| `Size8` | 8 |

Sources: [NativeCore/ReClassNET_Plugin.hpp:32-120]()

---

## Data Structures

All structures are packed with `#pragma pack(push, 1)`, meaning there is no compiler-inserted padding between fields. This is required for the structures to be safely passed across the managed/native boundary.

[NativeCore/ReClassNET_Plugin.hpp:124-263]()

**Diagram: Data structure relationships**

```mermaid
classDiagram
  class EnumerateProcessData {
    +RC_Size Id
    +RC_UnicodeChar Name[260]
    +RC_UnicodeChar Path[260]
  }
  class EnumerateRemoteSectionData {
    +RC_Pointer BaseAddress
    +RC_Size Size
    +SectionType Type
    +SectionCategory Category
    +SectionProtection Protection
    +RC_UnicodeChar Name[16]
    +RC_UnicodeChar ModulePath[260]
  }
  class EnumerateRemoteModuleData {
    +RC_Pointer BaseAddress
    +RC_Size Size
    +RC_UnicodeChar Path[260]
  }
  class InstructionData {
    +RC_Pointer Address
    +int Length
    +uint8_t Data[15]
    +int StaticInstructionBytes
    +RC_UnicodeChar Instruction[64]
  }
  class DebugEvent {
    +DebugContinueStatus ContinueStatus
    +RC_Pointer ProcessId
    +RC_Pointer ThreadId
    +ExceptionDebugInfo ExceptionInfo
  }
  class ExceptionDebugInfo {
    +RC_Size ExceptionCode
    +RC_Size ExceptionFlags
    +RC_Pointer ExceptionAddress
    +HardwareBreakpointRegister CausedBy
    +RegisterInfo Registers
  }
  class RegisterInfo {
    <<architecture-dependent>>
    +RC_Pointer Rax_or_Eax
    +RC_Pointer Rip_or_Eip
  }
  DebugEvent --> ExceptionDebugInfo : "contains"
  ExceptionDebugInfo --> RegisterInfo : "contains"
```

### `EnumerateProcessData`

Passed to the `EnumerateProcessCallback` for each running process discovered by `EnumerateProcesses`.

| Field | Type | Description |
|---|---|---|
| `Id` | `RC_Size` | Numeric process ID |
| `Name` | `RC_UnicodeChar[260]` | Process image name |
| `Path` | `RC_UnicodeChar[260]` | Full path to the executable |

### `InstructionData`

Passed to the instruction enumeration callback by `DisassembleCode`. Describes a single decoded instruction.

| Field | Type | Description |
|---|---|---|
| `Address` | `RC_Pointer` | Virtual address of the instruction |
| `Length` | `int` | Byte length of the instruction |
| `Data` | `uint8_t[15]` | Raw instruction bytes (max x86 instruction length) |
| `StaticInstructionBytes` | `int` | Number of bytes that do not change with relocation; `-1` if not computed |
| `Instruction` | `RC_UnicodeChar[64]` | Human-readable disassembly string (mnemonic + operands) |

### `EnumerateRemoteSectionData`

Passed to `EnumerateRemoteSectionsCallback` for each memory section in the target process.

| Field | Type | Description |
|---|---|---|
| `BaseAddress` | `RC_Pointer` | Start address of the section |
| `Size` | `RC_Size` | Byte size of the section |
| `Type` | `SectionType` | Backing type |
| `Category` | `SectionCategory` | Semantic category |
| `Protection` | `SectionProtection` | Access protection flags |
| `Name` | `RC_UnicodeChar[16]` | Short section name (e.g., `.text`) |
| `ModulePath` | `RC_UnicodeChar[260]` | Path of the owning module, if applicable |

### `EnumerateRemoteModuleData`

Passed to `EnumerateRemoteModulesCallback` for each loaded module (DLL/shared library) in the target process.

| Field | Type | Description |
|---|---|---|
| `BaseAddress` | `RC_Pointer` | Base load address of the module |
| `Size` | `RC_Size` | Total byte size of the module |
| `Path` | `RC_UnicodeChar[260]` | Full path to the module file |

### `ExceptionDebugInfo`

Embedded in `DebugEvent`. Contains details about the exception that was caught.

| Field | Type | Description |
|---|---|---|
| `ExceptionCode` | `RC_Size` | OS exception code (e.g., `EXCEPTION_SINGLE_STEP`) |
| `ExceptionFlags` | `RC_Size` | Exception flags from the OS |
| `ExceptionAddress` | `RC_Pointer` | Address where the exception occurred |
| `CausedBy` | `HardwareBreakpointRegister` | Which debug register triggered the event |
| `Registers` | `RegisterInfo` | CPU register snapshot at exception time |

The nested `RegisterInfo` struct is architecture-conditional:

- **x64** (`RECLASSNET64` defined): contains `Rax`, `Rbx`, `Rcx`, `Rdx`, `Rdi`, `Rsi`, `Rsp`, `Rbp`, `Rip`, `R8`–`R15`.
- **x86**: contains `Eax`, `Ebx`, `Ecx`, `Edx`, `Edi`, `Esi`, `Esp`, `Ebp`, `Eip`.

[NativeCore/ReClassNET_Plugin.hpp:160-213]()

### `DebugEvent`

The primary structure exchanged between the application and `AwaitDebugEvent` / `HandleDebugEvent`.

| Field | Type | Description |
|---|---|---|
| `ContinueStatus` | `DebugContinueStatus` | Set by the caller to indicate how to continue |
| `ProcessId` | `RC_Pointer` | Process that raised the event |
| `ThreadId` | `RC_Pointer` | Thread that raised the event |
| `ExceptionInfo` | `ExceptionDebugInfo` | Exception details |

### `DebugRegister6` and `DebugRegister7`

These are bitfield union structures representing the x86/x64 DR6 and DR7 hardware debug registers. They are used internally by the debugger implementation to manipulate breakpoint conditions but are defined in the shared header.

[NativeCore/ReClassNET_Plugin.hpp:214-262]()

Sources: [NativeCore/ReClassNET_Plugin.hpp:122-263]()

---

## Callback Types

Callbacks follow the C function pointer convention with `RC_CallConv` applied.

[NativeCore/ReClassNET_Plugin.hpp:265-269]()

| Typedef | Signature | Used By |
|---|---|---|
| `EnumerateProcessCallback` | `void RC_CallConv(EnumerateProcessData*)` | `EnumerateProcesses` |
| `EnumerateRemoteSectionsCallback` | `void RC_CallConv(EnumerateRemoteSectionData*)` | `EnumerateRemoteSectionsAndModules` |
| `EnumerateRemoteModulesCallback` | `void RC_CallConv(EnumerateRemoteModuleData*)` | `EnumerateRemoteSectionsAndModules` |

A fourth callback type `EnumerateInstructionCallback` — used by `DisassembleCode` — is declared in [NativeCore/Shared/DistormHelper.hpp]() and takes an `InstructionData*`, returning `bool`. Returning `false` stops enumeration early.

---

## Exported Function Signatures

The Windows DLL exports are controlled by [NativeCore/Windows/exports.def](). The Unix `.so` uses `extern "C"` linkage for the same names. The complete set of exports is:

**Diagram: Exported functions grouped by functional area**

```mermaid
flowchart LR
  subgraph "Process Lifecycle"
    EP["EnumerateProcesses\n(EnumerateProcessCallback)"]
    ORP["OpenRemoteProcess\n(id, ProcessAccess) -> RC_Pointer"]
    IPV["IsProcessValid\n(handle) -> bool"]
    CRP["CloseRemoteProcess\n(handle)"]
  end

  subgraph "Memory Access"
    RRM["ReadRemoteMemory\n(handle, address, buffer, offset, size) -> bool"]
    WRM["WriteRemoteMemory\n(handle, address, buffer, offset, size) -> bool"]
  end

  subgraph "Enumeration"
    ERSM["EnumerateRemoteSectionsAndModules\n(handle, sectCallback, modCallback)"]
  end

  subgraph "Control"
    CTRL["ControlRemoteProcess\n(handle, ControlRemoteProcessAction)"]
  end

  subgraph "Disassembly"
    DC["DisassembleCode\n(address, length, virtualAddress,\ndetermineStaticBytes, callback) -> bool"]
  end

  subgraph "Debugger"
    ADB["AttachDebuggerToProcess\n(id) -> bool"]
    DDB["DetachDebuggerFromProcess\n(id)"]
    ADE["AwaitDebugEvent\n(DebugEvent*, timeout) -> bool"]
    HDE["HandleDebugEvent\n(DebugEvent*)"]
    SHB["SetHardwareBreakpoint\n(id, address, register, trigger, size, set) -> bool"]
  end

  subgraph "Input"
    II["InitializeInput\n() -> RC_Pointer"]
    GPK["GetPressedKeys\n(handle, Keys*[], count*) -> bool"]
    RI["ReleaseInput\n(handle)"]
  end
```

### Process Lifecycle

| Function | Returns | Description |
|---|---|---|
| `EnumerateProcesses(callbackProcess)` | `void` | Calls `callbackProcess` once for each running process |
| `OpenRemoteProcess(id, desiredAccess)` | `RC_Pointer` | Returns an opaque handle; `nullptr` on failure |
| `IsProcessValid(handle)` | `bool` | `true` if the handle refers to a still-running process |
| `CloseRemoteProcess(handle)` | `void` | Releases the OS handle |

### Memory Access

| Function | Returns | Description |
|---|---|---|
| `ReadRemoteMemory(handle, address, buffer, offset, size)` | `bool` | Reads `size` bytes from `address` into `buffer+offset` |
| `WriteRemoteMemory(handle, address, buffer, offset, size)` | `bool` | Writes `size` bytes from `buffer+offset` to `address` |

### Enumeration

| Function | Returns | Description |
|---|---|---|
| `EnumerateRemoteSectionsAndModules(handle, sectionCb, moduleCb)` | `void` | Fires both callbacks for every section and module in the target |

### Process Control

| Function | Returns | Description |
|---|---|---|
| `ControlRemoteProcess(handle, action)` | `void` | Applies `Suspend`, `Resume`, or `Terminate` |

### Disassembly

| Function | Returns | Description |
|---|---|---|
| `DisassembleCode(address, length, virtualAddress, determineStaticBytes, callback)` | `bool` | Decodes instructions from a buffer; fires callback per instruction; `false` = input error |

`DisassembleCode` is implemented in [NativeCore/Shared/DistormHelper.cpp]() via `DisassembleInstructionsImpl`, using the distorm library. The `determineStaticBytes` parameter controls whether `InstructionData.StaticInstructionBytes` is populated (used by the "find what writes" feature).

### Debugger

| Function | Returns | Description |
|---|---|---|
| `AttachDebuggerToProcess(id)` | `bool` | Attaches the native debugger to the given process ID |
| `DetachDebuggerFromProcess(id)` | `void` | Detaches the debugger |
| `AwaitDebugEvent(evt, timeoutInMilliseconds)` | `bool` | Blocks until a debug event occurs or timeout; fills `evt` |
| `HandleDebugEvent(evt)` | `void` | Continues execution using `evt->ContinueStatus` |
| `SetHardwareBreakpoint(id, address, reg, type, size, set)` | `bool` | Sets (`set=true`) or clears (`set=false`) a hardware breakpoint |

### Input

The input subsystem is used by the "find what writes/accesses this address" debugger feature to detect hotkey presses.

| Function | Returns | Description |
|---|---|---|
| `InitializeInput()` | `RC_Pointer` | Allocates and returns an input context handle |
| `GetPressedKeys(handle, state[], count)` | `bool` | Fills `state` with currently pressed `Keys` values |
| `ReleaseInput(handle)` | `void` | Frees the input context |

Sources: [NativeCore/Windows/NativeCore.hpp](), [NativeCore/Unix/NativeCore.hpp](), [NativeCore/Windows/exports.def](), [NativeCore/Shared/DistormHelper.cpp:139-183]()

---

## Helper Utilities in the Header

`ReClassNET_Plugin.hpp` also provides inline C++ utilities intended for use by plugin authors and the NativeCore implementations themselves.

[NativeCore/ReClassNET_Plugin.hpp:271-306]()

| Helper | Description |
|---|---|
| `MultiByteToUnicode(src, dst, size)` | Converts a UTF-8 `char*` string to a `RC_UnicodeChar` buffer using `std::wstring_convert` |
| `MultiByteToUnicode(src, srcOffset, dst, dstOffset, size)` | Offset-aware variant of the above |
| `str16cpy(destination, source, n)` | `strncpy` equivalent for `char16_t` strings |

These helpers are used inside `DisassembleInstructionsImpl` to populate `InstructionData.Instruction` from distorm's multibyte output.

Sources: [NativeCore/ReClassNET_Plugin.hpp:271-306](), [NativeCore/Shared/DistormHelper.cpp:95-137]()

---

## Platform Differences Summary

**Diagram: Platform-specific compilation differences**

```mermaid
flowchart TD
  SH["ReClassNET_Plugin.hpp\n(shared contract)"]
  SH --> WIN["NativeCore.dll\nWindows\nRC_CallConv = __stdcall\nWin32 API backend\nexports.def controls symbols"]
  SH --> UNIX["NativeCore.so\nLinux\nRC_CallConv = (empty)\nptrace / procfs backend\nextern C linkage"]
  WIN --> BIT["RECLASSNET64\npreprocessor define\ncontrols RegisterInfo fields\nand distorm decode mode"]
  UNIX --> BIT
```

| Aspect | Windows | Linux |
|---|---|---|
| Output file | `NativeCore.dll` | `NativeCore.so` |
| Calling convention (`RC_CallConv`) | `__stdcall` | *(empty)* |
| Export mechanism | `exports.def` module definition file | `extern "C"` |
| Project files | [NativeCore/Windows/NativeCore.vcxproj]() | [NativeCore/Unix/NativeCore.Unix.vcxproj](), [NativeCore/Unix/Makefile]() |
| 64-bit detection | `RECLASSNET64` preprocessor define | Same |
| Register snapshot fields | x86: `Eax`…`Eip` / x64: `Rax`…`R15` | Same |

Sources: [NativeCore/Windows/NativeCore.vcxproj:106-123](), [NativeCore/Unix/NativeCore.hpp:9-32](), [NativeCore/Windows/exports.def](), [NativeCore/ReClassNET_Plugin.hpp:10-18](), [NativeCore/ReClassNET_Plugin.hpp:170-199]()

---

# Page: NativeCore Windows Implementation

# NativeCore Windows Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NativeCore/ReClassNET_Plugin.hpp](NativeCore/ReClassNET_Plugin.hpp)
- [NativeCore/Unix/DisassembleCode.cpp](NativeCore/Unix/DisassembleCode.cpp)
- [NativeCore/Unix/NativeCore.Unix.vcxproj](NativeCore/Unix/NativeCore.Unix.vcxproj)
- [NativeCore/Unix/NativeCore.Unix.vcxproj.filters](NativeCore/Unix/NativeCore.Unix.vcxproj.filters)
- [NativeCore/Unix/NativeCore.hpp](NativeCore/Unix/NativeCore.hpp)
- [NativeCore/Windows/CloseRemoteProcess.cpp](NativeCore/Windows/CloseRemoteProcess.cpp)
- [NativeCore/Windows/ControlRemoteProcess.cpp](NativeCore/Windows/ControlRemoteProcess.cpp)
- [NativeCore/Windows/Debugger.cpp](NativeCore/Windows/Debugger.cpp)
- [NativeCore/Windows/DisassembleCode.cpp](NativeCore/Windows/DisassembleCode.cpp)
- [NativeCore/Windows/EnumerateProcesses.cpp](NativeCore/Windows/EnumerateProcesses.cpp)
- [NativeCore/Windows/EnumerateRemoteSectionsAndModules.cpp](NativeCore/Windows/EnumerateRemoteSectionsAndModules.cpp)
- [NativeCore/Windows/Input.cpp](NativeCore/Windows/Input.cpp)
- [NativeCore/Windows/IsProcessValid.cpp](NativeCore/Windows/IsProcessValid.cpp)
- [NativeCore/Windows/NativeCore.hpp](NativeCore/Windows/NativeCore.hpp)
- [NativeCore/Windows/NativeCore.vcxproj](NativeCore/Windows/NativeCore.vcxproj)
- [NativeCore/Windows/NativeCore.vcxproj.filters](NativeCore/Windows/NativeCore.vcxproj.filters)
- [NativeCore/Windows/OpenRemoteProcess.cpp](NativeCore/Windows/OpenRemoteProcess.cpp)
- [NativeCore/Windows/ReadRemoteMemory.cpp](NativeCore/Windows/ReadRemoteMemory.cpp)
- [NativeCore/Windows/WriteRemoteMemory.cpp](NativeCore/Windows/WriteRemoteMemory.cpp)
- [NativeCore/Windows/exports.def](NativeCore/Windows/exports.def)

</details>



This page documents the Windows-specific native C++ implementation of the NativeCore plugin DLL. It covers every exported function: process enumeration and lifecycle management, memory I/O, section and module enumeration (including PE header parsing and PEB walking), process control, the software debugger, and DirectInput keyboard handling.

For the shared plugin interface contract (data structures, enumerations, callback types, and calling conventions) that this implementation satisfies, see [NativeCore Interface](#2.2). For how the managed C# layer calls into this DLL, see [RemoteProcess](#2.1).

---

## Project and Build Output

The Windows implementation lives in `NativeCore/Windows/` and is built as a Win32/x64 DLL by `NativeCore/Windows/NativeCore.vcxproj`. It uses the MSVC v143 toolset, C++17, and links against `dinput8.lib` and `dxguid.lib` for keyboard input.

The `RECLASSNET64` preprocessor macro is defined for the x64 configuration and controls architecture-specific code paths throughout the implementation (register set names, pointer sizes, platform filtering).

Exported symbols are declared in [NativeCore/Windows/exports.def:1-19]().

**Sources:** [NativeCore/Windows/NativeCore.vcxproj:1-214](), [NativeCore/Windows/exports.def:1-19]()

---

## Exported Function Map

The following table lists every exported function, its source file, and its primary Windows API.

| Exported Function | Source File | Primary Win32 API |
|---|---|---|
| `EnumerateProcesses` | `EnumerateProcesses.cpp` | `CreateToolhelp32Snapshot`, `Process32FirstW` |
| `OpenRemoteProcess` | `OpenRemoteProcess.cpp` | `OpenProcess` |
| `CloseRemoteProcess` | `CloseRemoteProcess.cpp` | `CloseHandle` |
| `IsProcessValid` | `IsProcessValid.cpp` | `WaitForSingleObject` |
| `ReadRemoteMemory` | `ReadRemoteMemory.cpp` | `ReadProcessMemory` |
| `WriteRemoteMemory` | `WriteRemoteMemory.cpp` | `VirtualProtectEx`, `WriteProcessMemory` |
| `EnumerateRemoteSectionsAndModules` | `EnumerateRemoteSectionsAndModules.cpp` | `VirtualQueryEx`, `NtQueryInformationProcess` |
| `DisassembleCode` | `DisassembleCode.cpp` | distorm (shared) |
| `ControlRemoteProcess` | `ControlRemoteProcess.cpp` | `SuspendThread`, `ResumeThread`, `TerminateProcess` |
| `AttachDebuggerToProcess` | `Debugger.cpp` | `DebugActiveProcess` |
| `DetachDebuggerFromProcess` | `Debugger.cpp` | `DebugActiveProcessStop` |
| `AwaitDebugEvent` | `Debugger.cpp` | `WaitForDebugEvent`, `GetThreadContext` |
| `HandleDebugEvent` | `Debugger.cpp` | `ContinueDebugEvent` |
| `SetHardwareBreakpoint` | `Debugger.cpp` | `GetThreadContext`, `SetThreadContext` |
| `InitializeInput` | `Input.cpp` | `DirectInput8Create` |
| `GetPressedKeys` | `Input.cpp` | `IDirectInputDevice8W::GetDeviceState` |
| `ReleaseInput` | `Input.cpp` | `IDirectInputDevice8W::Unacquire` |

**Sources:** [NativeCore/Windows/exports.def:1-19](), [NativeCore/Windows/NativeCore.hpp:1-26]()

---

## Function Call Flow Diagram

**Diagram: Managed layer to Windows API call paths**

```mermaid
flowchart TD
    RemoteProcess["RemoteProcess (C#)"]
    CoreFunctionsManager["CoreFunctionsManager (C#)"]

    RemoteProcess --> CoreFunctionsManager

    CoreFunctionsManager --> EP["EnumerateProcesses"]
    CoreFunctionsManager --> ORP["OpenRemoteProcess"]
    CoreFunctionsManager --> CRP["CloseRemoteProcess"]
    CoreFunctionsManager --> IPV["IsProcessValid"]
    CoreFunctionsManager --> RRM["ReadRemoteMemory"]
    CoreFunctionsManager --> WRM["WriteRemoteMemory"]
    CoreFunctionsManager --> ERSAM["EnumerateRemoteSectionsAndModules"]
    CoreFunctionsManager --> CTRL["ControlRemoteProcess"]
    CoreFunctionsManager --> DBG["AttachDebuggerToProcess / AwaitDebugEvent / SetHardwareBreakpoint"]

    EP --> TH32["CreateToolhelp32Snapshot / Process32FirstW"]
    ORP --> OP["OpenProcess"]
    CRP --> CH["CloseHandle"]
    IPV --> WFSO["WaitForSingleObject"]
    RRM --> RPM["ReadProcessMemory"]
    WRM --> VPE["VirtualProtectEx + WriteProcessMemory"]
    ERSAM --> VQE["VirtualQueryEx"]
    ERSAM --> NQIP["NtQueryInformationProcess (PEB walk)"]
    CTRL --> ST["SuspendThread / ResumeThread / TerminateProcess"]
    DBG --> DAP["DebugActiveProcess / WaitForDebugEvent / SetThreadContext"]
```

**Sources:** [NativeCore/Windows/NativeCore.hpp:1-26](), [NativeCore/Windows/exports.def:1-19]()

---

## Process Enumeration

**File:** [NativeCore/Windows/EnumerateProcesses.cpp:1-90]()

`EnumerateProcesses` takes a snapshot of all running processes via `CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)`, then iterates with `Process32FirstW`/`Process32NextW`. For each entry it:

1. Opens the process with `ProcessAccess::Read` via `OpenRemoteProcess`.
2. Calls the internal helper `GetProcessPlatform` to determine x86 vs x64.
3. Only reports processes that match the bitness of the current NativeCore build (`RECLASSNET64` selects x64; otherwise x86).
4. Fills `EnumerateProcessData` with the process ID, full path (via `GetModuleFileNameExW`), and the filename stem (via `std::filesystem::path`).
5. Calls the provided `EnumerateProcessCallback`.

**`GetProcessPlatform`** uses `GetNativeSystemInfo` (cached) to detect the host architecture, then `IsWow64Process` to differentiate 32-bit processes running under WOW64 on a 64-bit host.

**Sources:** [NativeCore/Windows/EnumerateProcesses.cpp:1-90]()

---

## Process Handle Lifecycle

### `OpenRemoteProcess`

[NativeCore/Windows/OpenRemoteProcess.cpp:1-29]()

Maps `ProcessAccess` enum values to Win32 access flags and calls `OpenProcess`. The base set of rights always includes `STANDARD_RIGHTS_REQUIRED | PROCESS_TERMINATE | PROCESS_QUERY_INFORMATION | SYNCHRONIZE`.

| `ProcessAccess` value | Additional Win32 flags |
|---|---|
| `Read` | `PROCESS_VM_READ` |
| `Write` | `PROCESS_VM_OPERATION | PROCESS_VM_WRITE` |
| `Full` | `PROCESS_VM_READ | PROCESS_VM_OPERATION | PROCESS_VM_WRITE` |

Returns `nullptr` on failure; the caller must always check.

### `IsProcessValid`

[NativeCore/Windows/IsProcessValid.cpp:1-19]()

Calls `WaitForSingleObject(handle, 0)`. A return value of `WAIT_TIMEOUT` means the process is still running (handle is valid and the process has not exited). `WAIT_FAILED` or `WAIT_OBJECT_0` (process terminated) both return `false`.

### `CloseRemoteProcess`

[NativeCore/Windows/CloseRemoteProcess.cpp:1-13]()

Simple null guard then `CloseHandle`. The handle was obtained from `OpenRemoteProcess`.

**Sources:** [NativeCore/Windows/OpenRemoteProcess.cpp:1-29](), [NativeCore/Windows/IsProcessValid.cpp:1-19](), [NativeCore/Windows/CloseRemoteProcess.cpp:1-13]()

---

## Memory I/O

### `ReadRemoteMemory`

[NativeCore/Windows/ReadRemoteMemory.cpp:1-16]()

Applies the `offset` to `buffer` before calling `ReadProcessMemory`. Returns `true` only if all `size` bytes were read (`size == numberOfBytesRead`). No page protection manipulation is done on reads.

### `WriteRemoteMemory`

[NativeCore/Windows/WriteRemoteMemory.cpp:1-25]()

Before writing, temporarily changes the target page's protection to `PAGE_EXECUTE_READWRITE` with `VirtualProtectEx`. After `WriteProcessMemory` completes, restores the original protection. Returns `true` only if all bytes were written. This design allows writing to read-only or execute-only pages.

**Sources:** [NativeCore/Windows/ReadRemoteMemory.cpp:1-16](), [NativeCore/Windows/WriteRemoteMemory.cpp:1-25]()

---

## Section and Module Enumeration

This is the most complex function in the Windows implementation.

**File:** [NativeCore/Windows/EnumerateRemoteSectionsAndModules.cpp:1-241]()

`EnumerateRemoteSectionsAndModules` performs two independent enumeration passes and merges the results:

**Diagram: EnumerateRemoteSectionsAndModules data flow**

```mermaid
flowchart TD
    Entry["EnumerateRemoteSectionsAndModules(process, callbackSection, callbackModule)"]

    Entry --> VQE["VirtualQueryEx loop\n(all MEM_COMMIT regions)"]
    VQE --> SectionVec["std::vector sections\n(base, size, protection, type, category)"]

    Entry --> ModEnum["Module enumeration"]
    ModEnum --> Native["EnumerateRemoteModulesNative\n(PEB walk via NtQueryInformationProcess)"]
    Native -->|"fails"| Winapi["EnumerateRemoteModulesWinapi\n(CreateToolhelp32Snapshot TH32CS_SNAPMODULE)"]

    Native --> ModCallback["moduleEnumerator lambda"]
    Winapi --> ModCallback

    ModCallback --> CallMod["callbackModule(&data)"]
    ModCallback --> PEParse["PE header parse\n(IMAGE_DOS_HEADER, IMAGE_NT_HEADERS,\nIMAGE_SECTION_HEADER[])"]
    PEParse --> Annotate["Annotate matching sections\nin SectionVec with Name,\nModulePath, Category"]

    SectionVec --> CallSec["callbackSection(&section)\nfor each section"]
```

### Phase 1: Virtual Memory Walk

`VirtualQueryEx` is called in a loop starting at address 0, stepping by `memory.RegionSize` each iteration, until it returns 0 or the address wraps. Only regions with `memory.State == MEM_COMMIT` are collected.

**Protection mapping** (`memory.Protect` → `SectionProtection` flags):

| Win32 constant | `SectionProtection` bits set |
|---|---|
| `PAGE_EXECUTE` | `Execute` |
| `PAGE_EXECUTE_READ` | `Execute \| Read` |
| `PAGE_EXECUTE_READWRITE` | `Execute \| Read \| Write` |
| `PAGE_EXECUTE_WRITECOPY` | `Execute \| Read \| CopyOnWrite` |
| `PAGE_READONLY` | `Read` |
| `PAGE_READWRITE` | `Read \| Write` |
| `PAGE_WRITECOPY` | `Read \| CopyOnWrite` |
| `PAGE_GUARD` | `Guard` (OR'd in) |

**Type mapping** (`memory.Type` → `SectionType`):

| Win32 constant | `SectionType` |
|---|---|
| `MEM_IMAGE` | `Image` |
| `MEM_MAPPED` | `Mapped` |
| `MEM_PRIVATE` | `Private` |

Private regions are initially categorised as `SectionCategory::HEAP`; image and mapped regions start as `Unknown` and may be upgraded in phase 3.

[NativeCore/Windows/EnumerateRemoteSectionsAndModules.cpp:122-161]()

### Phase 2: Module Enumeration — Native PEB Walk

`EnumerateRemoteModulesNative` attempts to read the remote PEB using `NtQueryInformationProcess(ProcessBasicInformation)` to obtain the `PebBaseAddress`, then walks the `PEB_LDR_DATA.InMemoryOrderModuleList` doubly-linked list via `ReadRemoteMemory` calls.

For each `LDR_DATA_TABLE_ENTRY` in the list:
- `DllBase` → `EnumerateRemoteModuleData.BaseAddress`
- `Reserved3[1]` (the undocumented `SizeOfImage` field) → `EnumerateRemoteModuleData.Size`
- `FullDllName.Buffer` (Unicode string in remote process) → `EnumerateRemoteModuleData.Path`

[NativeCore/Windows/EnumerateRemoteSectionsAndModules.cpp:37-83]()

### Phase 2 Fallback: Toolhelp32 Module Enumeration

If `EnumerateRemoteModulesNative` returns `false` (e.g., `ntdll` not found, `NtQueryInformationProcess` unavailable, or a read fails), `EnumerateRemoteModulesWinapi` is called instead. It uses `CreateToolhelp32Snapshot(TH32CS_SNAPMODULE, ...)` with `Module32FirstW`/`Module32NextW`.

[NativeCore/Windows/EnumerateRemoteSectionsAndModules.cpp:85-111]()

### Phase 3: PE Header Annotation

Inside the `moduleEnumerator` lambda, for each module found in phase 2:

1. The `callbackModule` is invoked immediately with the module's base address, size, and path.
2. The section vector is binary-searched (`std::lower_bound`) for the module's base address.
3. `IMAGE_DOS_HEADER` and `IMAGE_NT_HEADERS` are read from the remote process.
4. All `IMAGE_SECTION_HEADER` entries are read and matched against the pre-collected virtual sections.
5. For each PE section header whose address falls within a virtual section, the `Category` is updated (`CODE` if `IMAGE_SCN_CNT_CODE`, `DATA` if initialized/uninitialized data), and the section name (up to 8 bytes, null-padded by the code) and `ModulePath` are written into the `EnumerateRemoteSectionData` entry.

[NativeCore/Windows/EnumerateRemoteSectionsAndModules.cpp:163-241]()

**Sources:** [NativeCore/Windows/EnumerateRemoteSectionsAndModules.cpp:1-241]()

---

## Process Control

**File:** [NativeCore/Windows/ControlRemoteProcess.cpp:1-45]()

`ControlRemoteProcess` accepts a `ControlRemoteProcessAction` and dispatches to the appropriate Win32 operation:

| `ControlRemoteProcessAction` | Mechanism |
|---|---|
| `Suspend` | Snapshots all threads (`TH32CS_SNAPTHREAD`), opens each thread belonging to the target process with `THREAD_SUSPEND_RESUME`, calls `SuspendThread` |
| `Resume` | Same thread snapshot + `ResumeThread` on each matching thread |
| `Terminate` | Calls `TerminateProcess(handle, 0)` directly |

Suspend and Resume operate at the thread level — every thread in the target process is individually suspended or resumed. The process ID is retrieved from the already-open handle with `GetProcessId`.

**Sources:** [NativeCore/Windows/ControlRemoteProcess.cpp:1-45]()

---

## Debugger

**File:** [NativeCore/Windows/Debugger.cpp:1-243]()

### `AttachDebuggerToProcess` / `DetachDebuggerFromProcess`

`AttachDebuggerToProcess` calls `DebugActiveProcess` then immediately sets `DebugSetProcessKillOnExit(FALSE)` so the target continues running if ReClass.NET exits.

`DetachDebuggerFromProcess` calls `DebugActiveProcessStop`.

[NativeCore/Windows/Debugger.cpp:6-21]()

### `AwaitDebugEvent`

Calls `WaitForDebugEvent` with a caller-supplied timeout. Non-exception events (`CREATE_PROCESS_DEBUG_EVENT`, `LOAD_DLL_DEBUG_EVENT`) are automatically continued with `ContinueDebugEvent(DBG_CONTINUE)` and return `false` to the caller (with file handles cleaned up to prevent leaks).

For `EXCEPTION_DEBUG_EVENT`, the function:

1. Copies `ExceptionAddress`, `ExceptionCode`, and `ExceptionFlags` into the `DebugEvent.ExceptionInfo` struct.
2. Opens the faulting thread with `OpenThread(THREAD_GET_CONTEXT)`.
3. Calls `GetThreadContext` with `CONTEXT_CONTROL | CONTEXT_INTEGER | CONTEXT_DEBUG_REGISTERS`.
4. Reads `ctx.Dr6` via the `DebugRegister6` bitfield struct to determine which hardware breakpoint register triggered (`CausedBy` is set to `Dr0`–`Dr3` or `InvalidRegister`).
5. Copies all general-purpose registers into `ExceptionDebugInfo.Registers`. In 64-bit builds (`RECLASSNET64`), these are `Rax`–`R15`; in 32-bit builds, `Eax`–`Eip`.
6. Returns `true`.

[NativeCore/Windows/Debugger.cpp:23-128]()

### `HandleDebugEvent`

Translates `DebugEvent.ContinueStatus` (`Handled` → `DBG_CONTINUE`, `NotHandled` → `DBG_EXCEPTION_NOT_HANDLED`) and calls `ContinueDebugEvent`.

[NativeCore/Windows/Debugger.cpp:130-144]()

### `SetHardwareBreakpoint`

Iterates all threads of the target process using `TH32CS_SNAPTHREAD`. For each thread belonging to the target:

1. Opens with `THREAD_SUSPEND_RESUME | THREAD_GET_CONTEXT | THREAD_SET_CONTEXT`.
2. Calls `SuspendThread`.
3. Reads `CONTEXT_DEBUG_REGISTERS`.
4. Sets `Dr0`–`Dr3` (address), `RW0`–`RW3` (access type), and `Len0`–`Len3` (size) in the `DebugRegister7` bitfield structure, mapped by `HardwareBreakpointRegister`.
5. Sets `G0`–`G3` (global enable bits) in `DR7`.
6. Writes the context back with `SetThreadContext`.
7. Calls `ResumeThread`.

When `set == false`, the address value is 0 and enable bits remain at their default (`false`), effectively clearing the breakpoint.

**Hardware breakpoint encoding:**

| `HardwareBreakpointTrigger` | `RWn` value |
|---|---|
| `Execute` | `0` |
| `Write` | `1` |
| `Access` | `3` |

| `HardwareBreakpointSize` | `Lenn` value |
|---|---|
| `Size1` | `0` |
| `Size2` | `1` |
| `Size4` | `3` |
| `Size8` | `2` |

[NativeCore/Windows/Debugger.cpp:146-243]()

**Diagram: SetHardwareBreakpoint thread context update sequence**

```mermaid
sequenceDiagram
    participant Caller
    participant SetHardwareBreakpoint
    participant TH32["CreateToolhelp32Snapshot(TH32CS_SNAPTHREAD)"]
    participant ThreadN["Target process thread N"]

    Caller->>SetHardwareBreakpoint: "id, address, reg, type, size, set"
    SetHardwareBreakpoint->>TH32: "snapshot all threads"
    loop "for each thread in target process"
        SetHardwareBreakpoint->>ThreadN: "OpenThread(THREAD_SUSPEND_RESUME|GET|SET_CONTEXT)"
        SetHardwareBreakpoint->>ThreadN: "SuspendThread"
        SetHardwareBreakpoint->>ThreadN: "GetThreadContext(CONTEXT_DEBUG_REGISTERS)"
        SetHardwareBreakpoint->>SetHardwareBreakpoint: "update Dr0-Dr3, DR7 via DebugRegister7 bitfield"
        SetHardwareBreakpoint->>ThreadN: "SetThreadContext"
        SetHardwareBreakpoint->>ThreadN: "ResumeThread + CloseHandle"
    end
    SetHardwareBreakpoint-->>Caller: "true"
```

**Sources:** [NativeCore/Windows/Debugger.cpp:1-243](), [NativeCore/ReClassNET_Plugin.hpp:214-262]()

---

## DirectInput Keyboard Handling

**File:** [NativeCore/Windows/Input.cpp:1-392]()

The `DirectInput` class wraps `IDirectInput8W` and `IDirectInputDevice8W` for non-exclusive keyboard state polling. This avoids relying on the Windows message queue, making it suitable for reading hotkeys even when the target game has input focus.

### Lifecycle

| Exported function | Action |
|---|---|
| `InitializeInput` | `new DirectInput()`, calls `Initialize()`, returns opaque `RC_Pointer` on success or `nullptr` on failure |
| `GetPressedKeys` | Casts handle to `DirectInput*`, calls `ReadKeyboardState` |
| `ReleaseInput` | `delete` the `DirectInput*` |

### `DirectInput::Initialize`

Calls `DirectInput8Create` to create `IDirectInput8W`, then `CreateDevice(GUID_SysKeyboard)` and `SetDataFormat(&c_dfDIKeyboard)`.

[NativeCore/Windows/Input.cpp:36-50]()

### `DirectInput::ReadKeyboardState`

Calls `IDirectInputDevice8W::GetDeviceState` into a 256-byte `keyBuffer`. If the call returns `DIERR_NOTACQUIRED` or `DIERR_INPUTLOST`, it calls `Acquire()` and returns `false`.

Modifier keys (`Shift`, `Control`, `Alt`) are extracted first from `DIK_LSHIFT`, `DIK_RSHIFT`, `DIK_LCONTROL`, `DIK_RCONTROL`, `DIK_LMENU`, `DIK_RMENU`. Right Alt (`DIK_RMENU`) sets both `Keys::Alt` and `Keys::Control` (AltGr behaviour).

Every pressed key index (0x00–0xEE) is looked up in the `mapping[]` array (a 238-entry table mapping DirectInput scan codes to `Keys` enum values), modifier flags are OR'd in, and the result is appended to the `currentState` vector. The caller receives a pointer to the vector's backing array and its count.

[NativeCore/Windows/Input.cpp:52-122]()

### `mapping[]` Table

The global `mapping[]` array at [NativeCore/Windows/Input.cpp:152-392]() maps each DirectInput DIK scan code index to its corresponding `Keys` enum value. Unmapped or unused indices map to `Keys::None`.

**Sources:** [NativeCore/Windows/Input.cpp:1-392]()

---

## Data Structures Used

These structures are defined in the shared header and filled by the Windows implementation:

| Structure | Filled by |
|---|---|
| `EnumerateProcessData` | `EnumerateProcesses` |
| `EnumerateRemoteModuleData` | `EnumerateRemoteSectionsAndModules` |
| `EnumerateRemoteSectionData` | `EnumerateRemoteSectionsAndModules` |
| `DebugEvent` | `AwaitDebugEvent` |
| `ExceptionDebugInfo` | `AwaitDebugEvent` |
| `DebugRegister6` | `AwaitDebugEvent` (DR6 read) |
| `DebugRegister7` | `SetHardwareBreakpoint` (DR7 write) |

For the full field definitions of these structures, see [NativeCore Interface](#2.2).

**Sources:** [NativeCore/ReClassNET_Plugin.hpp:126-262]()

---

# Page: Address Parser

# Address Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/AddressParser/DynamicCompiler.cs](ReClass.NET/AddressParser/DynamicCompiler.cs)
- [ReClass.NET/AddressParser/IExecutor.cs](ReClass.NET/AddressParser/IExecutor.cs)
- [ReClass.NET/AddressParser/Interpreter.cs](ReClass.NET/AddressParser/Interpreter.cs)
- [ReClass.NET/Extensions/IRemoteMemoryReaderExtension.cs](ReClass.NET/Extensions/IRemoteMemoryReaderExtension.cs)
- [ReClass.NET/Memory/IRemoteMemoryReader.cs](ReClass.NET/Memory/IRemoteMemoryReader.cs)
- [ReClass.NET_Tests/AddressParser/DynamicCompilerTest.cs](ReClass.NET_Tests/AddressParser/DynamicCompilerTest.cs)
- [ReClass.NET_Tests/AddressParser/ExecutorTest.cs](ReClass.NET_Tests/AddressParser/ExecutorTest.cs)
- [ReClass.NET_Tests/AddressParser/InterpreterTest.cs](ReClass.NET_Tests/AddressParser/InterpreterTest.cs)

</details>



This page documents the address expression evaluation subsystem located in `ReClass.NET/AddressParser/`. It covers the expression grammar, the `IExpression` AST node types, the `Parser`, and the two `IExecutor` implementations (`DynamicCompiler` and `Interpreter`). It also documents `IRemoteMemoryReader` and its typed read extension methods, which are the interface through which the evaluator reads live process memory.

For the higher-level `RemoteProcess` class that calls into this subsystem via `ParseAddress`, see [RemoteProcess](#2.1). For the NativeCore layer that ultimately performs the physical memory reads, see [NativeCore Interface](#2.2).

---

## Purpose

Address expressions allow users to write formulas like `<game.exe> + 0x1A4C` or `[[<engine.dll> + 0x3F0, 8] + 0x20, 8]` to describe computed memory addresses. These strings are parsed into an AST, then evaluated against a live process to yield a concrete `IntPtr`. The system is used to resolve the base address formula stored on each `ClassNode` in the project.

---

## Expression Grammar

The parser (`Parser.Parse`) consumes a string and returns an `IExpression` tree. The supported syntax is:

| Construct | Example | Produced Node |
|---|---|---|
| Decimal integer | `255` | `ConstantExpression` |
| Hex integer | `0xFF` | `ConstantExpression` |
| Unary negate | `-10` | `NegateExpression` |
| Unary plus | `+10` | (identity; no wrapper) |
| Addition | `a + b` | `AddExpression` |
| Subtraction | `a - b` | `SubtractExpression` |
| Multiplication | `a * b` | `MultiplyExpression` |
| Division | `a / b` | `DivideExpression` |
| Module base | `<game.exe>` | `ModuleExpression` |
| Memory dereference (pointer-size) | `[addr]` | `ReadMemoryExpression` (default byte count) |
| Memory dereference (explicit) | `[addr, 4]` or `[addr, 8]` | `ReadMemoryExpression` |

Expressions can be arbitrarily nested. For example, `[[<game.exe> + 0x10, 8] + 0x20, 8]` reads a pointer from `game.exe+0x10`, adds `0x20`, then dereferences the result again.

Sources: [ReClass.NET_Tests/AddressParser/ExecutorTest.cs:16-140]()

---

## AST Node Types

**Expression AST class diagram**

```mermaid
classDiagram
    class IExpression {
        <<interface>>
    }
    class ConstantExpression {
        +long Value
    }
    class NegateExpression {
        +IExpression Expression
    }
    class AddExpression {
        +IExpression Lhs
        +IExpression Rhs
    }
    class SubtractExpression {
        +IExpression Lhs
        +IExpression Rhs
    }
    class MultiplyExpression {
        +IExpression Lhs
        +IExpression Rhs
    }
    class DivideExpression {
        +IExpression Lhs
        +IExpression Rhs
    }
    class ModuleExpression {
        +string Name
    }
    class ReadMemoryExpression {
        +IExpression Expression
        +int ByteCount
    }

    IExpression <|.. ConstantExpression
    IExpression <|.. NegateExpression
    IExpression <|.. AddExpression
    IExpression <|.. SubtractExpression
    IExpression <|.. MultiplyExpression
    IExpression <|.. DivideExpression
    IExpression <|.. ModuleExpression
    IExpression <|.. ReadMemoryExpression

    NegateExpression --> IExpression : "wraps"
    AddExpression --> IExpression : "Lhs"
    AddExpression --> IExpression : "Rhs"
    SubtractExpression --> IExpression : "Lhs"
    SubtractExpression --> IExpression : "Rhs"
    MultiplyExpression --> IExpression : "Lhs"
    MultiplyExpression --> IExpression : "Rhs"
    DivideExpression --> IExpression : "Lhs"
    DivideExpression --> IExpression : "Rhs"
    ReadMemoryExpression --> IExpression : "inner address"
```

Sources: [ReClass.NET/AddressParser/Interpreter.cs:16-48](), [ReClass.NET/AddressParser/DynamicCompiler.cs:39-115]()

All nodes implement `IExpression`. Leaf nodes hold a value (`ConstantExpression`) or a name (`ModuleExpression`). Binary nodes hold `Lhs`/`Rhs` sub-expressions. `ReadMemoryExpression` holds an inner `Expression` for the address and an integer `ByteCount` (4 or 8).

---

## Execution Model

Evaluation is performed by an `IExecutor`, which takes a parsed `IExpression` tree and an `IProcessReader` and returns a concrete `IntPtr`.

```mermaid
flowchart TD
    A["Address formula string"]
    B["Parser.Parse()"]
    C["IExpression tree"]
    D["IExecutor.Execute(IExpression, IProcessReader)"]
    E["IntPtr result"]

    DynComp["DynamicCompiler\n(Linq.Expressions → compiled Func)"]
    Interp["Interpreter\n(direct tree walk)"]

    A --> B --> C --> D --> E
    D -.->|"implemented by"| DynComp
    D -.->|"implemented by"| Interp
```

Sources: [ReClass.NET/AddressParser/IExecutor.cs:1-10](), [ReClass.NET/AddressParser/DynamicCompiler.cs:12-18](), [ReClass.NET/AddressParser/Interpreter.cs:9-53]()

### `IExecutor` Interface

[ReClass.NET/AddressParser/IExecutor.cs:1-10]()

```
IntPtr Execute(IExpression expression, IProcessReader processReader)
```

A single-method interface. Both `DynamicCompiler` and `Interpreter` implement it. The caller supplies the parsed AST and a live `IProcessReader`.

---

### `Interpreter`

[ReClass.NET/AddressParser/Interpreter.cs:1-54]()

`Interpreter` evaluates an `IExpression` tree by recursively switching on the runtime type of each node:

| Node type | Action |
|---|---|
| `ConstantExpression` | Converts `Value` to `IntPtr` via `IntPtrExtension.From` |
| `NegateExpression` | Recursively evaluates inner, applies `IntPtrExtension.Negate` |
| `AddExpression` | Evaluates both sides, calls `IntPtrExtension.Add` |
| `SubtractExpression` | Evaluates both sides, calls `IntPtrExtension.Sub` |
| `MultiplyExpression` | Evaluates both sides, calls `IntPtrExtension.Mul` |
| `DivideExpression` | Evaluates both sides, calls `IntPtrExtension.Div` |
| `ModuleExpression` | Calls `IProcessReader.GetModuleByName`; returns `Module.Start` or `IntPtr.Zero` if not found |
| `ReadMemoryExpression` | Evaluates inner address, then calls `ReadRemoteInt32` (4 bytes) or `ReadRemoteInt64` (8 bytes), converts result to `IntPtr` |

Unsupported node types throw `ArgumentException`.

---

### `DynamicCompiler`

[ReClass.NET/AddressParser/DynamicCompiler.cs:1-120]()

`DynamicCompiler` builds the same computation but using `System.Linq.Expressions`. It constructs a `Func<IProcessReader, IntPtr>` lambda and compiles it to IL. This yields better throughput when the same formula is evaluated repeatedly.

The public entry point `Execute` calls `CompileExpression` and immediately invokes the resulting delegate:

```
public IntPtr Execute(IExpression expression, IProcessReader processReader)
    => CompileExpression(expression)(processReader);
```

`CompileExpression` creates a `ParameterExpression` for the `IProcessReader` argument, recursively builds the method body via `GenerateMethodBody`, wraps it in a `Lambda<Func<IProcessReader, IntPtr>>`, and calls `.Compile()`.

**`GenerateMethodBody` dispatch:**

| Node type | Generated expression |
|---|---|
| `ConstantExpression` | `Expression.Call(IntPtrExtension.From, constant)` |
| `NegateExpression` | `Expression.Call(IntPtrExtension.Negate, inner)` |
| `AddExpression` | `Expression.Call(IntPtrExtension.Add, lhs, rhs)` |
| `SubtractExpression` | `Expression.Call(IntPtrExtension.Sub, lhs, rhs)` |
| `MultiplyExpression` | `Expression.Call(IntPtrExtension.Mul, lhs, rhs)` |
| `DivideExpression` | `Expression.Call(IntPtrExtension.Div, lhs, rhs)` |
| `ModuleExpression` | `Block`: calls `IProcessReader.GetModuleByName`; conditional returns `Module.Start` or `IntPtr.Zero` |
| `ReadMemoryExpression` | Calls `IRemoteMemoryReaderExtension.ReadRemoteInt32` or `ReadRemoteInt64`, then `IntPtrExtension.From` |

Sources: [ReClass.NET/AddressParser/DynamicCompiler.cs:32-118]()

---

## Memory Reading Interface

Both executors depend on `IProcessReader`, which extends `IRemoteMemoryReader` to add module lookup.

**Interface relationship diagram**

```mermaid
classDiagram
    class IRemoteMemoryReader {
        <<interface>>
        +EndianBitConverter BitConverter
        +ReadRemoteMemoryIntoBuffer(IntPtr, ref byte[]) bool
        +ReadRemoteMemoryIntoBuffer(IntPtr, ref byte[], int, int) bool
        +ReadRemoteMemory(IntPtr, int) byte[]
        +ReadRemoteRuntimeTypeInformation(IntPtr) string
    }
    class IProcessReader {
        <<interface>>
        +GetModuleByName(string) Module
    }
    class IRemoteMemoryReaderExtension {
        <<static>>
        +ReadRemoteInt8(IRemoteMemoryReader, IntPtr) sbyte
        +ReadRemoteUInt8(IRemoteMemoryReader, IntPtr) byte
        +ReadRemoteInt16(IRemoteMemoryReader, IntPtr) short
        +ReadRemoteInt32(IRemoteMemoryReader, IntPtr) int
        +ReadRemoteInt64(IRemoteMemoryReader, IntPtr) long
        +ReadRemoteFloat(IRemoteMemoryReader, IntPtr) float
        +ReadRemoteDouble(IRemoteMemoryReader, IntPtr) double
        +ReadRemoteIntPtr(IRemoteMemoryReader, IntPtr) IntPtr
        +ReadRemoteString(...) string
    }

    IRemoteMemoryReader <|-- IProcessReader
    IRemoteMemoryReaderExtension ..> IRemoteMemoryReader : "extends via this"
```

Sources: [ReClass.NET/Memory/IRemoteMemoryReader.cs:1-33](), [ReClass.NET/Extensions/IRemoteMemoryReaderExtension.cs:1-146]()

### `IRemoteMemoryReader`

The base memory reading interface. It exposes raw byte-array reads and delegates endian conversion to its `BitConverter` (`EndianBitConverter`) property.

### `IRemoteMemoryReaderExtension`

Static extension class. All typed reads call `ReadRemoteMemory` and then consult `reader.BitConverter` for conversion. The two methods used by the address parser are:

| Method | Bytes read | Used when |
|---|---|---|
| `ReadRemoteInt32` | 4 | `ReadMemoryExpression.ByteCount == 4` |
| `ReadRemoteInt64` | 8 | `ReadMemoryExpression.ByteCount == 8` |

`ReadRemoteIntPtr` is a convenience wrapper: it calls `ReadRemoteInt64` on 64-bit builds (`RECLASSNET64`) and `ReadRemoteInt32` on 32-bit builds.

Sources: [ReClass.NET/Extensions/IRemoteMemoryReaderExtension.cs:39-88]()

---

## Data Flow: Evaluating an Address Formula

The following diagram traces how a formula string becomes an `IntPtr` at runtime.

```mermaid
sequenceDiagram
    participant Caller
    participant Parser
    participant IExecutor
    participant IProcessReader

    Caller->>Parser: Parse("&lt;game.exe&gt; + 0x10")
    Parser-->>Caller: AddExpression(ModuleExpression("game.exe"), ConstantExpression(0x10))
    Caller->>IExecutor: Execute(tree, processReader)
    IExecutor->>IProcessReader: GetModuleByName("game.exe")
    IProcessReader-->>IExecutor: Module { Start = 0x140000000 }
    IExecutor-->>Caller: IntPtr(0x140000010)
```

Sources: [ReClass.NET/AddressParser/Interpreter.cs:22-29](), [ReClass.NET/AddressParser/DynamicCompiler.cs:83-99](), [ReClass.NET_Tests/AddressParser/ExecutorTest.cs:43-63]()

---

## Choosing Between `DynamicCompiler` and `Interpreter`

Both implementations pass the same test suite in `ExecutorTest` (the abstract base class) via `DynamicCompilerTest` and `InterpreterTest`.

| Aspect | `Interpreter` | `DynamicCompiler` |
|---|---|---|
| Mechanism | Recursive switch/case tree walk | `Linq.Expressions` compiled to a delegate |
| First-call cost | Very low | Higher (IL compilation) |
| Repeated-call cost | Per-node overhead each call | Near-native, no per-node dispatch |
| Code path | [Interpreter.cs]() | [DynamicCompiler.cs]() |

`DynamicCompiler` exposes `CompileExpression` as a `public static` method, so callers that want to cache the compiled delegate for reuse can do so directly without going through `Execute`.

Sources: [ReClass.NET/AddressParser/DynamicCompiler.cs:20-29](), [ReClass.NET_Tests/AddressParser/DynamicCompilerTest.cs:1-12](), [ReClass.NET_Tests/AddressParser/InterpreterTest.cs:1-12]()

---

## Test Coverage

The shared abstract class `ExecutorTest` in `ReClass.NET_Tests/AddressParser/ExecutorTest.cs` defines three theory groups, both `DynamicCompilerTest` and `InterpreterTest` inherit them:

| Theory | What it tests |
|---|---|
| `SimpleExpressionTest` | Arithmetic with constants; operator precedence; unary operators |
| `ModuleExpressionTest` | Module lookup with hit and miss cases |
| `ReadMemoryExpression32Test` | Pointer chains with 4-byte reads |
| `ReadMemoryExpression64Test` | Pointer chains with 8-byte reads |
| `ReadMemoryExpressionInvariantTest` | Default `[addr]` syntax resolves to pointer-sized read |

A `Mock<IProcessReader>` is used to simulate module enumeration and memory contents.

Sources: [ReClass.NET_Tests/AddressParser/ExecutorTest.cs:12-141]()

---

# Page: Node System

# Node System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/Nodes/BaseContainerNode.cs](ReClass.NET/Nodes/BaseContainerNode.cs)
- [ReClass.NET/Nodes/BaseFunctionPtrNode.cs](ReClass.NET/Nodes/BaseFunctionPtrNode.cs)
- [ReClass.NET/Nodes/BaseNode.cs](ReClass.NET/Nodes/BaseNode.cs)
- [ReClass.NET/Nodes/BaseWrapperArrayNode.cs](ReClass.NET/Nodes/BaseWrapperArrayNode.cs)
- [ReClass.NET/Nodes/BaseWrapperNode.cs](ReClass.NET/Nodes/BaseWrapperNode.cs)
- [ReClass.NET/Nodes/ClassInstanceNode.cs](ReClass.NET/Nodes/ClassInstanceNode.cs)
- [ReClass.NET/Nodes/ClassNode.cs](ReClass.NET/Nodes/ClassNode.cs)
- [ReClass.NET/Nodes/FunctionNode.cs](ReClass.NET/Nodes/FunctionNode.cs)
- [ReClass.NET/Nodes/PointerNode.cs](ReClass.NET/Nodes/PointerNode.cs)
- [ReClass.NET/Nodes/VirtualMethodTableNode.cs](ReClass.NET/Nodes/VirtualMethodTableNode.cs)

</details>



This page covers the purpose, structure, and rendering mechanics of the node system — the core abstraction ReClass.NET uses to model memory fields. Each node represents one typed field inside a target process's memory. For detailed documentation of specific node families, see:

- [Base Node Classes](#3.1)
- [Container and Wrapper Nodes](#3.2)
- [Primitive and Numeric Nodes](#3.3)
- [Hex Nodes and Node Dissection](#3.4)
- [Enum and Union Nodes](#3.5)

For how nodes are rendered in the UI, see [Memory View Control](#4.3). For how nodes are persisted to disk, see [ReClass.NET File Format](#5.2).

---

## What a Node Is

A node is a typed, self-rendering, self-sizing unit that represents a contiguous region of a remote process's memory. Every row visible in the memory view is one node. Nodes:

- Know their **byte size** (`MemorySize`)
- Know their **offset** within a parent container (`Offset`)
- **Draw themselves** given a `DrawContext`
- **Register interactive regions** (HotSpots) during drawing
- **Accept edits** back from the UI via the `Update(HotSpot)` method

All node types derive from `BaseNode` ([ReClass.NET/Nodes/BaseNode.cs]()).

---

## Class Hierarchy

**Figure 1 — Node class hierarchy mapped to source files**

```mermaid
classDiagram
    class BaseNode {
        +int Offset
        +string Name
        +string Comment
        +bool IsSelected
        +bool IsHidden
        +bool IsWrapped
        +int MemorySize*
        +Size Draw(DrawContext, int, int)*
        +int CalculateDrawnHeight(DrawContext)*
        +void Update(HotSpot)
        +void GetUserInterfaceInfo(name, icon)*
        +void Initialize()
        +void CopyFromNode(BaseNode)
    }

    class BaseContainerNode {
        +IReadOnlyList~BaseNode~ Nodes
        +bool ShouldCompensateSizeChanges*
        +bool CanHandleChildNode(BaseNode)*
        +void UpdateOffsets()
        +void AddNode(BaseNode)
        +void InsertNode(BaseNode, BaseNode)
        +bool RemoveNode(BaseNode)
        +void ReplaceChildNode(BaseNode, BaseNode)
        +void AddBytes(int)
        +void BeginUpdate()
        +void EndUpdate()
        +void ChildHasChanged(BaseNode)
    }

    class BaseWrapperNode {
        +BaseNode InnerNode
        +bool PerformCycleCheck*
        +bool CanChangeInnerNodeTo(BaseNode)*
        +void ChangeInnerNode(BaseNode)
        +BaseNode ResolveMostInnerNode()
        +bool IsNodePresentInChain~TNode~()
    }

    class ClassNode {
        +Guid Uuid
        +string AddressFormula
        +event ClassCreated
        +event NodesChanged
    }

    class VirtualMethodTableNode
    class PointerNode
    class ClassInstanceNode
    class BaseWrapperArrayNode {
        +int Count
        +int CurrentIndex
    }
    class BaseFunctionNode
    class FunctionNode {
        +string Signature
        +ClassNode BelongsToClass
    }
    class BaseFunctionPtrNode

    BaseNode <|-- BaseContainerNode
    BaseNode <|-- BaseWrapperNode
    BaseNode <|-- BaseFunctionNode
    BaseContainerNode <|-- ClassNode
    BaseContainerNode <|-- VirtualMethodTableNode
    BaseWrapperNode <|-- PointerNode
    BaseWrapperNode <|-- ClassInstanceNode
    BaseWrapperNode <|-- BaseWrapperArrayNode
    BaseFunctionNode <|-- FunctionNode
    BaseFunctionNode <|-- BaseFunctionPtrNode
```

Sources: [ReClass.NET/Nodes/BaseNode.cs](), [ReClass.NET/Nodes/BaseContainerNode.cs](), [ReClass.NET/Nodes/BaseWrapperNode.cs](), [ReClass.NET/Nodes/ClassNode.cs](), [ReClass.NET/Nodes/PointerNode.cs](), [ReClass.NET/Nodes/VirtualMethodTableNode.cs](), [ReClass.NET/Nodes/ClassInstanceNode.cs](), [ReClass.NET/Nodes/FunctionNode.cs](), [ReClass.NET/Nodes/BaseFunctionPtrNode.cs]()

---

## The Three Node Families

Nodes fall into three structural families:

| Family | Abstract Base | Role |
|---|---|---|
| **Leaf nodes** | `BaseNode` directly | Self-contained field (int, float, hex, text, enum, …) |
| **Container nodes** | `BaseContainerNode` | Hold an ordered list of child `BaseNode`s; manage offsets |
| **Wrapper nodes** | `BaseWrapperNode` | Hold exactly one `InnerNode`; delegate size and drawing to it |

`BaseContainerNode` and `BaseWrapperNode` both extend `BaseNode`, so the hierarchy is always rooted at `BaseNode`.

---

## Memory Size

Every node answers `MemorySize` (abstract property on `BaseNode`). The value determines:

1. How many bytes of target memory the node claims
2. How `UpdateOffsets()` in `BaseContainerNode` assigns sequential `Offset` values to siblings

| Node | `MemorySize` |
|---|---|
| `ClassNode` | Sum of all child `MemorySize` values |
| `PointerNode` | `IntPtr.Size` (4 or 8 bytes) |
| `VirtualMethodTableNode` | `IntPtr.Size` |
| `ClassInstanceNode` | `InnerNode.MemorySize` |
| `BaseWrapperArrayNode` | `InnerNode.MemorySize * Count` |
| `FunctionNode` | Computed from disassembly; defaults to `IntPtr.Size` |
| `BaseFunctionPtrNode` | `IntPtr.Size` |

Sources: [ReClass.NET/Nodes/BaseNode.cs:52](), [ReClass.NET/Nodes/ClassNode.cs:24](), [ReClass.NET/Nodes/PointerNode.cs:13](), [ReClass.NET/Nodes/VirtualMethodTableNode.cs:14](), [ReClass.NET/Nodes/ClassInstanceNode.cs:10](), [ReClass.NET/Nodes/BaseWrapperArrayNode.cs:10](), [ReClass.NET/Nodes/FunctionNode.cs:18-19](), [ReClass.NET/Nodes/BaseFunctionPtrNode.cs:14]()

---

## Drawing

### DrawContext

Every `Draw(DrawContext context, int x, int y)` call receives a `DrawContext` that carries:

- `Graphics` — the GDI surface
- `Font` — monospaced font metrics
- `Memory` — a snapshot of the target process memory
- `Address` — base address of the current container
- `ClientArea` — visible screen bounds (used for culling)
- `HotSpots` — output list populated during draw
- `Level` — nesting depth (used for open/close state lookup via `LevelsOpen`)
- `Settings` — color and display flag configuration
- `IconProvider` — icon images
- `Process` — the attached `RemoteProcess`

`Draw` returns a `Size` that accounts for the full rendered height, including any expanded children.

### Draw Pattern

Each concrete node follows the same pattern inside `Draw`:

1. If hidden (`IsHidden && !IsWrapped`): call `DrawHidden` and return
2. Call `AddSelection` — fills the background if selected, registers a `Select` HotSpot
3. Call helper methods to render icons, address/offset text, type label, name, value, and comment
4. If the node is open (`LevelsOpen[context.Level]`): recursively draw children
5. Return the total `Size`

**Figure 2 — Data flow through a node's Draw call**

```mermaid
sequenceDiagram
    participant MVC as "MemoryViewControl"
    participant CN as "ClassNode.Draw"
    participant Child as "ChildNode.Draw"
    participant HS as "context.HotSpots"

    MVC->>CN: "Draw(context, x, y)"
    CN->>CN: "AddSelection()"
    CN->>CN: "AddOpenCloseIcon()"
    CN->>CN: "AddText() [address formula, type, name, size]"
    CN->>HS: "AddHotSpot(NameId, Edit)"
    alt "LevelsOpen[level] == true"
        loop "foreach child node"
            CN->>Child: "Draw(innerContext, tx, y)"
            Child-->>CN: "Size"
        end
    end
    CN-->>MVC: "Size"
```

Sources: [ReClass.NET/Nodes/BaseNode.cs:228-238](), [ReClass.NET/Nodes/ClassNode.cs:78-155](), [ReClass.NET/Nodes/PointerNode.cs:54-121]()

### Off-Screen Culling

`ClassNode.Draw` avoids drawing children that are entirely outside the visible area. For each child, it first checks `context.ClientArea.Contains(tx, y)`. If not visible, it calls `CalculateDrawnHeight` to advance `y` without touching the GPU. If the calculated rectangle intersects the client area, it draws normally. This keeps rendering efficient for large structures.

Sources: [ReClass.NET/Nodes/ClassNode.cs:119-150]()

---

## HotSpots

HotSpots are clickable/editable rectangular regions registered during `Draw`. They connect the rendered output back to user interactions.

**Figure 3 — HotSpot registration and handling**

```mermaid
flowchart LR
    Draw["Node.Draw()"] -->|"AddHotSpot(rect, text, id, type)"| List["context.HotSpots list"]
    List --> MVC["MemoryViewControl\n(mouse event handler)"]
    MVC -->|"HotSpot found at cursor"| Update["Node.Update(HotSpot)"]
    Update -->|"spot.Id == NameId"| SetName["Name = spot.Text"]
    Update -->|"spot.Id == CommentId"| SetComment["Comment = spot.Text"]
    Update -->|"spot.Id == 0 (custom)"| NodeSpecific["node-specific logic"]
```

Each `HotSpot` carries:

| Field | Type | Purpose |
|---|---|---|
| `Rect` | `Rectangle` | Screen region |
| `Text` | `string` | Current text for inline editing |
| `Id` | `int` | Identifies which field within the node |
| `Type` | `HotSpotType` | Interaction kind (see below) |
| `Node` | `BaseNode` | The node that owns this spot |
| `Address` | `IntPtr` | Memory address at this spot |
| `Memory` | `MemoryBuffer` | Memory snapshot |
| `Process` | `RemoteProcess` | Attached process |

### HotSpotType Values

| Type | Effect in UI |
|---|---|
| `Edit` | Opens inline text editor |
| `Select` | Selects/deselects the node row |
| `OpenClose` | Toggles `LevelsOpen[level]` |
| `ChangeClassType` | Opens class-picker dialog |
| `ChangeWrappedType` | Opens type-picker for wrapper inner node |
| `ChangeEnumType` | Opens enum-selection dialog |
| `Delete` | Deletes the node |
| `Click` | Generic click (e.g., array index navigation) |
| `Context` | Opens context menu |
| `None` | Non-interactive (informational icon) |

### Reserved HotSpot IDs

`BaseNode` defines well-known IDs used across all node types:

| Constant | Value | Meaning |
|---|---|---|
| `HotSpot.NoneId` | — | Non-interactive |
| `HotSpot.NameId` | — | Node name field |
| `HotSpot.CommentId` | — | Comment field |
| `HotSpot.AddressId` | — | Address label |
| `HotSpot.ReadOnlyId` | — | Read-only display text |

Sources: [ReClass.NET/Nodes/BaseNode.cs:241-253](), [ReClass.NET/Nodes/BaseNode.cs:276-299]()

---

## Node Lifecycle

```mermaid
flowchart TD
    Factory["BaseNode.CreateInstanceFromType(Type)"]
    Init["node.Initialize()"]
    Parent["AddNode() / InsertNode()\nsets ParentNode"]
    Offsets["BaseContainerNode.UpdateOffsets()"]
    Draw["Draw(DrawContext, x, y)\ncalled each render frame"]
    Update["Update(HotSpot)\ncalled on user interaction"]
    Copy["CopyFromNode(BaseNode)\ncalled on replacement"]
    Remove["RemoveNode()\ndetaches from parent"]

    Factory --> Init
    Init --> Parent
    Parent --> Offsets
    Offsets --> Draw
    Draw --> Update
    Update --> Draw
    Copy --> Parent
    Parent --> Remove
```

- `CreateInstanceFromType` uses `Activator.CreateInstance` and then calls `Initialize` unless `callInitialize` is false. [ReClass.NET/Nodes/BaseNode.cs:73-92]()
- `Initialize` is overridden by concrete nodes to populate default children (e.g., `ClassNode.Initialize` adds `IntPtr.Size` bytes; `VirtualMethodTableNode.Initialize` adds 10 `VirtualMethodNode`s). [ReClass.NET/Nodes/ClassNode.cs:73-76](), [ReClass.NET/Nodes/VirtualMethodTableNode.cs:29-34]()
- `CopyFromNode` copies `Name`, `Comment`, and `Offset` when replacing one node with another via `ReplaceChildNode`. [ReClass.NET/Nodes/BaseNode.cs:135-142]()

---

## Container Nodes in Detail

`BaseContainerNode` manages an internal `List<BaseNode>` exposed as `IReadOnlyList<BaseNode> Nodes`. Key behaviors:

- **`UpdateOffsets()`**: walks `Nodes` in order, assigns each node's `Offset` as the cumulative sum of preceding `MemorySize` values. [ReClass.NET/Nodes/BaseContainerNode.cs:47-55]()
- **`ShouldCompensateSizeChanges`**: if `true` (e.g., `ClassNode`), replacing a node with a smaller one automatically inserts padding nodes to fill the gap. [ReClass.NET/Nodes/BaseContainerNode.cs:191-207]()
- **`BeginUpdate` / `EndUpdate`**: suppress `UpdateOffsets` and parent notifications during batch inserts. [ReClass.NET/Nodes/BaseContainerNode.cs:131-144]()
- **`CreateDefaultNodeForSize(int size)`**: factory for padding nodes — returns `Hex64Node`, `Hex32Node`, `Hex16Node`, or `Hex8Node` based on the available size. [ReClass.NET/Nodes/BaseContainerNode.cs:214-234]()
- **`ChildHasChanged(BaseNode)`**: called upward when a child's size changes; `ClassNode` overrides this to fire `NodesChanged`. [ReClass.NET/Nodes/BaseContainerNode.cs:360-363](), [ReClass.NET/Nodes/ClassNode.cs:184-187]()

### `CanHandleChildNode`

Each container declares which node types it accepts:

| Container | Accepts |
|---|---|
| `ClassNode` | All except `ClassNode` and `VirtualMethodNode` |
| `VirtualMethodTableNode` | Only `VirtualMethodNode` |

Sources: [ReClass.NET/Nodes/ClassNode.cs:60-71](), [ReClass.NET/Nodes/VirtualMethodTableNode.cs:24-27]()

---

## Wrapper Nodes in Detail

`BaseWrapperNode` holds a single `InnerNode`. Key behaviors:

- **`ChangeInnerNode(BaseNode node)`**: validates via `CanChangeInnerNodeTo`, sets `node.ParentNode = this`, fires `InnerNodeChanged`, and notifies the parent container. [ReClass.NET/Nodes/BaseWrapperNode.cs:25-45]()
- **`ResolveMostInnerNode()`**: recursively unwraps a chain of `BaseWrapperNode`s to find the leaf. [ReClass.NET/Nodes/BaseWrapperNode.cs:51-62]()
- **`PerformCycleCheck`**: when `true`, the system prevents circular references (e.g., a `ClassInstanceNode` cannot reference its own ancestor class).
- **`IsWrapped`** (on `BaseNode`): `true` when `ParentNode is BaseWrapperNode`. Wrapper nodes use this to suppress drawing their own name label and selection bar, since the outer wrapper handles that. [ReClass.NET/Nodes/BaseNode.cs:43]()

### `PointerNode`

`PointerNode` wraps any non-`ClassNode` type. Its `MemorySize` is always `IntPtr.Size`. At draw time it reads the pointer value from memory, then draws the inner node at the resolved address using a separate `MemoryBuffer`. `PerformCycleCheck` is `false` because pointer indirection breaks the cycle (a pointer to a class does not embed the class inline). [ReClass.NET/Nodes/PointerNode.cs:15]()

### `ClassInstanceNode`

`ClassInstanceNode` wraps a `ClassNode` and embeds it inline (no pointer indirection). `MemorySize` equals `InnerNode.MemorySize`. `PerformCycleCheck` is `true`. [ReClass.NET/Nodes/ClassInstanceNode.cs:10-12]()

---

## ClassNode

`ClassNode` is the top-level unit of organization. It is a `BaseContainerNode` with:

- **`Uuid`** (`Guid`): stable identifier for serialization and cross-references.
- **`AddressFormula`** (`string`): expression evaluated at runtime to resolve the base address displayed in the header. Editable inline via HotSpot id `0`. [ReClass.NET/Nodes/ClassNode.cs:174-182]()
- **`ClassCreated`** (static event): fired when a new `ClassNode` is constructed via `ClassNode.Create()`, allowing `ReClassNetProject` to track it. [ReClass.NET/Nodes/ClassNode.cs:10-45]()
- **`NodesChanged`** (instance event): fired by `ChildHasChanged` when any descendant's structure changes. Used by the UI to redraw.

`ClassNode.Create()` is the only public factory; the internal constructor with `notifyClassCreated = false` is used during deserialization.

Sources: [ReClass.NET/Nodes/ClassNode.cs]()

---

## Node Factory

`BaseNode.CreateInstanceFromType(Type nodeType)` is the single point of instantiation for all node types. It uses `Activator.CreateInstance` and then calls `Initialize()` on the result. This is used by:

- The UI when the user selects a node type to insert
- File loaders when deserializing `.rcnet` project files
- `BaseContainerNode.CreateDefaultNodeForSize` for padding nodes

The overload `CreateInstanceFromType(Type, bool callInitialize)` allows deserialization code to skip `Initialize()` so that defaults are not applied before loaded data is restored.

Sources: [ReClass.NET/Nodes/BaseNode.cs:73-92]()

---

## Plugin Extensibility

`BaseNode` holds a static `List<INodeInfoReader> NodeInfoReader` [ReClass.NET/Nodes/BaseNode.cs:21](). Plugins can register implementations of `INodeInfoReader` to inject additional tooltip and comment annotations into hex nodes. This is consumed by the hex-node comment rendering path described in [Hex Nodes and Node Dissection](#3.4).

---

## Summary of Key Abstractions

```mermaid
flowchart TD
    subgraph "BaseNode"
        BN_Offset["Offset: int"]
        BN_MemorySize["MemorySize: int (abstract)"]
        BN_Draw["Draw(DrawContext): Size (abstract)"]
        BN_Update["Update(HotSpot)"]
        BN_AddHotSpot["AddHotSpot()"]
        BN_AddText["AddText()"]
        BN_AddIcon["AddIcon()"]
    end

    subgraph "BaseContainerNode"
        BCN_Nodes["Nodes: IReadOnlyList&lt;BaseNode&gt;"]
        BCN_UpdateOffsets["UpdateOffsets()"]
        BCN_Replace["ReplaceChildNode()"]
        BCN_Compensate["ShouldCompensateSizeChanges"]
    end

    subgraph "BaseWrapperNode"
        BWN_Inner["InnerNode: BaseNode"]
        BWN_Change["ChangeInnerNode()"]
        BWN_Cycle["PerformCycleCheck"]
        BWN_Resolve["ResolveMostInnerNode()"]
    end

    BaseNode --> BaseContainerNode
    BaseNode --> BaseWrapperNode
    BaseContainerNode --> ClassNode
    BaseContainerNode --> VirtualMethodTableNode
    BaseWrapperNode --> PointerNode
    BaseWrapperNode --> ClassInstanceNode
    BaseWrapperNode --> BaseWrapperArrayNode
```

Sources: [ReClass.NET/Nodes/BaseNode.cs](), [ReClass.NET/Nodes/BaseContainerNode.cs](), [ReClass.NET/Nodes/BaseWrapperNode.cs]()

---

# Page: Base Node Classes

# Base Node Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs](ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs)
- [ReClass.NET/CodeGenerator/CppCodeGenerator.cs](ReClass.NET/CodeGenerator/CppCodeGenerator.cs)
- [ReClass.NET/Nodes/BaseFunctionPtrNode.cs](ReClass.NET/Nodes/BaseFunctionPtrNode.cs)
- [ReClass.NET/Nodes/BaseNode.cs](ReClass.NET/Nodes/BaseNode.cs)
- [ReClass.NET/Nodes/BaseWrapperArrayNode.cs](ReClass.NET/Nodes/BaseWrapperArrayNode.cs)
- [ReClass.NET/Nodes/ClassInstanceNode.cs](ReClass.NET/Nodes/ClassInstanceNode.cs)
- [ReClass.NET/Nodes/ClassNode.cs](ReClass.NET/Nodes/ClassNode.cs)
- [ReClass.NET/Nodes/FunctionNode.cs](ReClass.NET/Nodes/FunctionNode.cs)
- [ReClass.NET/Nodes/PointerNode.cs](ReClass.NET/Nodes/PointerNode.cs)
- [ReClass.NET/Nodes/VirtualMethodNode.cs](ReClass.NET/Nodes/VirtualMethodNode.cs)
- [ReClass.NET/Nodes/VirtualMethodTableNode.cs](ReClass.NET/Nodes/VirtualMethodTableNode.cs)
- [ReClass.NET/Project/CppTypeMapping.cs](ReClass.NET/Project/CppTypeMapping.cs)

</details>



This page documents the foundational node classes in ReClass.NET: `BaseNode`, `ClassNode`, `PointerNode`, `FunctionNode`, `VirtualMethodTableNode`, and the static node factory. These classes establish the shared contract that all memory-field representations implement.

For container and wrapper node mechanics (child collections, byte insertion, inner-node chaining), see [Container and Wrapper Nodes](#3.2). For primitive and numeric node types, see [Primitive and Numeric Nodes](#3.3). For how nodes are rendered on screen and how hot spots are handled, see [Memory View Control](#4.3).

---

## Class Hierarchy

**Node class hierarchy (core types)**

```mermaid
classDiagram
    class BaseNode {
        +int Offset
        +string Name
        +string Comment
        +bool IsSelected
        +bool IsHidden
        +bool IsWrapped
        +int MemorySize*
        +NodeEventHandler NameChanged
        +NodeEventHandler CommentChanged
        +Draw(DrawContext,int,int)*
        +CalculateDrawnHeight(DrawContext)*
        +GetUserInterfaceInfo(string,Image)*
        +Update(HotSpot)
        +Initialize()
        +CopyFromNode(BaseNode)
        +CreateInstanceFromType(Type)$
    }
    class BaseContainerNode {
        +IReadOnlyList~BaseNode~ Nodes
        +CanHandleChildNode(BaseNode)*
        +AddNode(BaseNode)
        +RemoveNode(BaseNode)
        +ChildHasChanged(BaseNode)
    }
    class BaseWrapperNode {
        +BaseNode InnerNode
        +CanChangeInnerNodeTo(BaseNode)*
        +ChangeInnerNode(BaseNode)
        +ResolveMostInnerNode()
        +IsNodePresentInChain~T~()
    }
    class ClassNode {
        +Guid Uuid
        +string AddressFormula
        +ClassCreated$ ClassCreatedEventHandler
        +NodeEventHandler NodesChanged
        +CanHandleChildNode(BaseNode)
    }
    class VirtualMethodTableNode {
        +int MemorySize = IntPtr.Size
        +CanHandleChildNode(BaseNode)
    }
    class PointerNode {
        +int MemorySize = IntPtr.Size
        +PerformCycleCheck = false
        +CanChangeInnerNodeTo(BaseNode)
    }
    class FunctionNode {
        +string Signature
        +ClassNode BelongsToClass
        +int MemorySize
    }
    class BaseFunctionNode {
        +List~InstructionData~ Instructions
        +DrawInstructions()
    }
    class BaseFunctionPtrNode {
        +int MemorySize = IntPtr.Size
    }
    class VirtualMethodNode {
        +string MethodName
    }

    BaseNode <|-- BaseContainerNode
    BaseNode <|-- BaseWrapperNode
    BaseNode <|-- BaseFunctionNode
    BaseContainerNode <|-- ClassNode
    BaseContainerNode <|-- VirtualMethodTableNode
    BaseWrapperNode <|-- PointerNode
    BaseFunctionNode <|-- FunctionNode
    BaseFunctionNode <|-- BaseFunctionPtrNode
    BaseFunctionPtrNode <|-- VirtualMethodNode
```

Sources: [ReClass.NET/Nodes/BaseNode.cs:1-552](), [ReClass.NET/Nodes/ClassNode.cs:1-189](), [ReClass.NET/Nodes/PointerNode.cs:1-138](), [ReClass.NET/Nodes/FunctionNode.cs:1-141](), [ReClass.NET/Nodes/VirtualMethodTableNode.cs:1-117](), [ReClass.NET/Nodes/VirtualMethodNode.cs:1-29](), [ReClass.NET/Nodes/BaseFunctionPtrNode.cs:1-127]()

---

## `BaseNode`

`BaseNode` is the abstract root of every node type. It lives in [ReClass.NET/Nodes/BaseNode.cs]().

### Properties

| Property | Type | Description |
|---|---|---|
| `Offset` | `int` | Byte offset of this field within its parent class |
| `Name` | `string` | User-visible field name; fires `NameChanged` on change |
| `Comment` | `string` | User comment; fires `CommentChanged` on change |
| `MemorySize` | `int` (abstract) | Number of bytes this node occupies in memory; must be ≥ 0 |
| `IsSelected` | `bool` | True when the node is selected in the UI |
| `IsHidden` | `bool` | When true, renders as a thin horizontal line instead of a full row |
| `IsWrapped` | `bool` | True when `ParentNode` is a `BaseWrapperNode`; suppresses selection bar and delete icon |
| `ParentNode` | `BaseNode` | The immediate parent (set internally by container/wrapper nodes) |

Sources: [ReClass.NET/Nodes/BaseNode.cs:31-56]()

### Events

| Event | Delegate | Fires when |
|---|---|---|
| `NameChanged` | `NodeEventHandler` | `Name` is set to a different non-null value |
| `CommentChanged` | `NodeEventHandler` | `Comment` is set to a different non-null value |

`NodeEventHandler` is defined as `delegate void NodeEventHandler(BaseNode sender)`.

Sources: [ReClass.NET/Nodes/BaseNode.cs:13-55]()

### Abstract Methods

These three methods must be implemented by every concrete node:

| Method | Purpose |
|---|---|
| `Draw(DrawContext context, int x, int y) → Size` | Renders the node to screen and registers `HotSpot` interactive areas. Returns the pixel dimensions consumed. |
| `CalculateDrawnHeight(DrawContext context) → int` | Returns the pixel height the node would occupy without actually drawing it. Used for scroll culling. Must match the height component of `Draw`. |
| `GetUserInterfaceInfo(out string name, out Image icon)` | Returns the human-readable type name and toolbar icon for the node type. Nodes that should not appear in the UI throw `InvalidOperationException` (e.g. `ClassNode`, `VirtualMethodNode`). |

Sources: [ReClass.NET/Nodes/BaseNode.cs:106-237]()

### Virtual Methods

| Method | Default Behaviour |
|---|---|
| `Initialize()` | No-op. Called after `CreateInstanceFromType` when a node is created interactively. Not called during project load. |
| `CopyFromNode(BaseNode node)` | Copies `Name`, `Comment`, and `Offset` from `node`. |
| `Update(HotSpot spot)` | Handles edits to `Name` (spot id `HotSpot.NameId`) and `Comment` (spot id `HotSpot.CommentId`). |
| `ClearSelection()` | Sets `IsSelected = false`. |
| `GetToolTipText(HotSpot spot) → string` | Returns `null` (no tooltip). |
| `UseMemoryPreviewToolTip(HotSpot spot, out IntPtr address) → bool` | Returns `false` (no memory preview). |
| `AddComment(DrawContext, int x, int y) → int` | Renders the `//` prefix and the comment text, returning the new x position. |

Sources: [ReClass.NET/Nodes/BaseNode.cs:108-143](), [ReClass.NET/Nodes/BaseNode.cs:239-253]()

### Protected Drawing Helpers

`BaseNode` provides a set of protected helper methods that all `Draw` implementations use. These helpers place text or icons on screen and optionally register a `HotSpot`.

**Drawing helper methods (BaseNode)**

```mermaid
flowchart TD
    Draw["Draw(DrawContext,x,y)"]
    Draw --> AddSelection["AddSelection(context,x,y,height)\nFills background if selected\nRegisters HotSpotType.Select"]
    Draw --> AddAddressOffset["AddAddressOffset(context,x,y)\nRenders offset/address columns"]
    Draw --> AddText["AddText(context,x,y,color,hitId,text)\nRegisters HotSpotType.Edit if hitId != NoneId"]
    Draw --> AddIcon["AddIcon(context,x,y,icon,id,type)\nRegisters HotSpot with given type"]
    Draw --> AddOpenCloseIcon["AddOpenCloseIcon(context,x,y)\nRegisters HotSpotType.OpenClose"]
    Draw --> AddContextDropDownIcon["AddContextDropDownIcon(context,y)\nRegisters HotSpotType.Context if selected"]
    Draw --> AddDeleteIcon["AddDeleteIcon(context,y)\nRegisters HotSpotType.Delete if selected"]
    Draw --> DrawHidden["DrawHidden(context,x,y)\nRenders thin line; returns Size(0,HiddenHeight)"]
    Draw --> DrawInvalidMemoryIndicatorIcon["DrawInvalidMemoryIndicatorIcon(context,y)\nShows error icon if memory invalid"]
```

Sources: [ReClass.NET/Nodes/BaseNode.cs:276-522]()

### Internal State

- `LevelsOpen` (`GrowingList<bool>`) — tracks open/closed state for each rendering level. Level 0 is always `true` by default. `ClassNode` sets `DefaultValue = true` so all levels default open.
- `NodeInfoReader` (static `List<INodeInfoReader>`) — plugin-provided readers that can annotate hex nodes with additional information (see [Hex Nodes and Node Dissection](#3.4)).

Sources: [ReClass.NET/Nodes/BaseNode.cs:21-25](), [ReClass.NET/Nodes/BaseNode.cs:57]()

### Constructor

The protected default constructor assigns a unique hexadecimal name using a static counter:

```
Name = $"N{nodeIndex++:X08}";
```

This ensures every newly created node has a distinct default name without requiring external coordination.

Sources: [ReClass.NET/Nodes/BaseNode.cs:94-104]()

---

## `ClassNode`

`ClassNode` extends `BaseContainerNode` and represents one complete class or struct being analysed. Each `ClassNode` is the root of a tree of child nodes that map out a contiguous region of memory.

File: [ReClass.NET/Nodes/ClassNode.cs]()

### Properties

| Property | Type | Description |
|---|---|---|
| `Uuid` | `Guid` | Stable identity used in project files for cross-reference between classes |
| `AddressFormula` | `string` | Expression string evaluated at render time to find the class base address in the target process |
| `MemorySize` | `int` | Sum of all child node `MemorySize` values |

Default `AddressFormula` values are `"140000000"` (64-bit) or `"400000"` (32-bit), matching the default executable base addresses.

Sources: [ReClass.NET/Nodes/ClassNode.cs:16-30]()

### Events

| Event | Type | Fires when |
|---|---|---|
| `ClassCreated` | `ClassCreatedEventHandler` (static) | A new `ClassNode` is created via `ClassNode.Create()`. Used by `ReClassNetProject` to register the class. |
| `NodesChanged` | `NodeEventHandler` | Any child node calls `ChildHasChanged`. Used to notify the UI that the class layout has changed. |

Sources: [ReClass.NET/Nodes/ClassNode.cs:10-47](), [ReClass.NET/Nodes/ClassNode.cs:184-187]()

### Construction

`ClassNode` cannot be directly instantiated by callers outside the `Nodes` namespace. Use the static factory:

```csharp
ClassNode.Create()
```

`Create()` constructs a `ClassNode(notifyClassCreated: true)`, which fires `ClassCreated`. The file loader uses `new ClassNode(false)` directly to suppress the event during deserialization.

Sources: [ReClass.NET/Nodes/ClassNode.cs:48-53]()

### `CanHandleChildNode`

`ClassNode` rejects three node types as direct children:

| Rejected type | Reason |
|---|---|
| `null` | Guard |
| `ClassNode` | Classes cannot be directly nested (use `ClassInstanceNode`) |
| `VirtualMethodNode` | Virtual methods must live inside a `VirtualMethodTableNode` |

Sources: [ReClass.NET/Nodes/ClassNode.cs:60-71]()

### `Initialize`

Adds `IntPtr.Size` bytes of hex padding as a starting placeholder when a new class is created interactively.

Sources: [ReClass.NET/Nodes/ClassNode.cs:73-76]()

### Drawing

`ClassNode.Draw` renders:
1. An open/close toggle icon
2. The class icon
3. The `AddressFormula` text (editable, spot id `0`)
4. The keyword `"Class"`, the class `Name`, the memory size in brackets, and the comment
5. All child nodes, indented, when `LevelsOpen[context.Level]` is true

Child nodes are only fully drawn when they intersect the visible client area; `CalculateDrawnHeight` is used to skip invisible nodes efficiently.

Sources: [ReClass.NET/Nodes/ClassNode.cs:78-155]()

---

## `PointerNode`

`PointerNode` extends `BaseWrapperNode`. It stores a single pointer-sized value (`IntPtr.Size` bytes) at its offset, reads that value from memory, and renders the pointed-to inner node at the resolved address.

File: [ReClass.NET/Nodes/PointerNode.cs]()

### Key Characteristics

| Property | Value |
|---|---|
| `MemorySize` | `IntPtr.Size` |
| `PerformCycleCheck` | `false` — allows a pointer to point to its own containing class |

### `Initialize`

Creates a `ClassInstanceNode` wrapping a new anonymous class pre-filled with `16 * IntPtr.Size` bytes. This gives the user a useful default inner structure to start with.

Sources: [ReClass.NET/Nodes/PointerNode.cs:22-29]()

### `CanChangeInnerNodeTo`

Rejects `ClassNode` and `VirtualMethodNode` as inner nodes; all other types are accepted.

Sources: [ReClass.NET/Nodes/PointerNode.cs:46-52]()

### Drawing

**PointerNode render flow**

```mermaid
sequenceDiagram
    participant "MemoryViewControl" as mvc
    participant "PointerNode" as pn
    participant "MemoryBuffer" as mb
    participant "InnerNode" as inner

    mvc->>"PointerNode": "Draw(context, x, y)"
    "PointerNode"->>"PointerNode": "Read ptr = context.Memory.ReadIntPtr(Offset)"
    "PointerNode"->>"PointerNode": "Render header row (Ptr, Name, ->address)"
    alt "LevelsOpen[level] && InnerNode != null"
        "PointerNode"->>"MemoryBuffer": "memory.UpdateFrom(process, ptr)"
        "PointerNode"->>"InnerNode": "Draw(innerContext with Address=ptr, Memory=memory)"
    end
```

Sources: [ReClass.NET/Nodes/PointerNode.cs:54-121]()

---

## `FunctionNode`

`FunctionNode` extends `BaseFunctionNode`. It represents a function entry point at a specific memory address. It is used to attach disassembled code to a class view without occupying a fixed number of bytes.

File: [ReClass.NET/Nodes/FunctionNode.cs]()

### Properties

| Property | Type | Description |
|---|---|---|
| `Signature` | `string` | Editable function signature string (default `"void function()"`) |
| `BelongsToClass` | `ClassNode` | The class this function is logically associated with; used by the C++ code generator to emit it as a member function |
| `MemorySize` | `int` | Determined dynamically by disassembly of the remote code |

Sources: [ReClass.NET/Nodes/FunctionNode.cs:14-19]()

### Disassembly

Each time `Draw` is called, `DisassembleRemoteCode` is invoked with the node's computed address (`context.Address + Offset`). If the address differs from the last disassembled address, the instruction list is cleared and rebuilt. After disassembly, `ChildHasChanged` is fired to update the parent's layout.

`GetToolTipText` also triggers disassembly and returns the instruction listing as a newline-separated string.

Sources: [ReClass.NET/Nodes/FunctionNode.cs:122-139]()

### Code Generation Role

The C++ code generator skips classes that contain `FunctionNode` children (treating them as non-data classes), but separately emits the `Signature` string as a member function of `BelongsToClass`. See [C++ Code Generator](#7.1).

Sources: [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:207-348]()

---

## `VirtualMethodTableNode`

`VirtualMethodTableNode` extends `BaseContainerNode`. It represents a vtable pointer stored at its offset and renders the virtual method entries from the vtable region.

File: [ReClass.NET/Nodes/VirtualMethodTableNode.cs]()

### Key Characteristics

| Property | Value |
|---|---|
| `MemorySize` | `IntPtr.Size` — only the pointer itself |
| `ShouldCompensateSizeChanges` | `false` |
| `CanHandleChildNode` | Accepts only `VirtualMethodNode` |

Sources: [ReClass.NET/Nodes/VirtualMethodTableNode.cs:14-27]()

### `Initialize`

Populates the node with 10 `VirtualMethodNode` entries as a default starting point.

Sources: [ReClass.NET/Nodes/VirtualMethodTableNode.cs:29-34]()

### Drawing

**VirtualMethodTableNode render flow**

```mermaid
flowchart TD
    A["Draw(context, x, y)"]
    A --> B["Render header row (VTable[N], Name)"]
    B --> C{"LevelsOpen[level]?"}
    C -- yes --> D["ptr = context.Memory.ReadIntPtr(Offset)"]
    D --> E["memory.UpdateFrom(process, ptr)"]
    E --> F["innerContext: Address=ptr, Memory=memory"]
    F --> G["For each VirtualMethodNode in Nodes: node.Draw(innerContext, tx, y)"]
    C -- no --> H["Return header size only"]
```

The child `VirtualMethodNode`s are drawn at the address pointed to by the vtable pointer, not at the node's own offset. This correctly reflects the memory layout where the vtable pointer stores the address of the method table.

Sources: [ReClass.NET/Nodes/VirtualMethodTableNode.cs:37-116]()

### `CreateDefaultNodeForSize`

Overrides the base implementation to always return a `VirtualMethodNode`, regardless of the `size` argument passed.

Sources: [ReClass.NET/Nodes/VirtualMethodTableNode.cs:111-115]()

---

## `VirtualMethodNode`

`VirtualMethodNode` extends `BaseFunctionPtrNode`. It represents one slot in a vtable. It reads the function pointer stored at its offset and can disassemble the target function.

| Property | Value |
|---|---|
| `MethodName` | Returns `Name` if non-empty, otherwise generates `"Function{Offset / IntPtr.Size}"` |
| `GetUserInterfaceInfo` | Throws `InvalidOperationException` — not user-selectable |

Sources: [ReClass.NET/Nodes/VirtualMethodNode.cs:1-29]()

---

## Node Factory: `CreateInstanceFromType`

`BaseNode` provides two static factory overloads for constructing nodes by `System.Type`:

```
BaseNode.CreateInstanceFromType(Type nodeType)
BaseNode.CreateInstanceFromType(Type nodeType, bool callInitialize)
```

Both use `Activator.CreateInstance` internally. The `callInitialize` parameter controls whether `Initialize()` is called on the new instance.

| Call site | `callInitialize` | Effect |
|---|---|---|
| Interactive node creation (UI) | `true` (default) | Node is initialized with sensible defaults (e.g., `ClassNode` adds placeholder bytes) |
| Project/file deserialization | `false` | Node is created blank; properties are populated from saved data afterward |

**CreateInstanceFromType usage context**

```mermaid
flowchart LR
    UI["UI / NodeTypesBuilder"] -- "CreateInstanceFromType(type)" --> Factory["BaseNode.CreateInstanceFromType\n(callInitialize=true)"]
    FileLoader["ReClassNetFile.Load"] -- "CreateInstanceFromType(type, false)" --> Factory2["BaseNode.CreateInstanceFromType\n(callInitialize=false)"]
    Factory --> Init["node.Initialize()"]
    Factory --> Node["BaseNode instance"]
    Factory2 --> Node2["BaseNode instance (no Initialize)"]
    Init --> Node
```

Sources: [ReClass.NET/Nodes/BaseNode.cs:68-92]()

---

## Summary of Key Relationships

**Key node types, their source classes, and roles**

```mermaid
flowchart TD
    subgraph "ReClass.NET/Nodes/"
        BN["BaseNode\n(BaseNode.cs)\nAbstract root"]
        CN["ClassNode\n(ClassNode.cs)\nTop-level class/struct"]
        PN["PointerNode\n(PointerNode.cs)\nFollows a pointer in memory"]
        FN["FunctionNode\n(FunctionNode.cs)\nDisassembles a function"]
        VT["VirtualMethodTableNode\n(VirtualMethodTableNode.cs)\nReads vtable pointer"]
        VM["VirtualMethodNode\n(VirtualMethodNode.cs)\nOne vtable slot"]
        CI["ClassInstanceNode\n(ClassInstanceNode.cs)\nInlines a class by value"]
    end

    BN --> CN
    BN --> PN
    BN --> FN
    BN --> VT
    VT --> VM
    PN --> CI
```

Sources: [ReClass.NET/Nodes/BaseNode.cs:1-552](), [ReClass.NET/Nodes/ClassNode.cs:1-189](), [ReClass.NET/Nodes/PointerNode.cs:1-138](), [ReClass.NET/Nodes/FunctionNode.cs:1-141](), [ReClass.NET/Nodes/VirtualMethodTableNode.cs:1-117](), [ReClass.NET/Nodes/VirtualMethodNode.cs:1-29](), [ReClass.NET/Nodes/ClassInstanceNode.cs:1-86]()

---

# Page: Container and Wrapper Nodes

# Container and Wrapper Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/Nodes/BaseContainerNode.cs](ReClass.NET/Nodes/BaseContainerNode.cs)
- [ReClass.NET/Nodes/BaseWrapperNode.cs](ReClass.NET/Nodes/BaseWrapperNode.cs)

</details>



This page covers two abstract base classes in the node system — `BaseContainerNode` and `BaseWrapperNode` — which extend `BaseNode` to support holding or wrapping other nodes. For documentation on `BaseNode` itself and top-level node types such as `ClassNode`, `PointerNode`, and `FunctionNode`, see [Base Node Classes](#3.1). For documentation on how nodes are rendered and how user interactions reach them, see [Memory View Control](#4.3).

---

## Overview

The node system has two structural roles beyond simple leaf nodes:

| Role | Class | Description |
|---|---|---|
| **Container** | `BaseContainerNode` | Holds an ordered, variable-length list of child nodes |
| **Wrapper** | `BaseWrapperNode` | Holds exactly one inner node, which may itself be a wrapper |

Both extend `BaseNode` and are found in `ReClass.NET/Nodes/`.

**Class hierarchy diagram:**

```mermaid
classDiagram
    class BaseNode {
        +Offset
        +Name
        +Comment
        +MemorySize
        +ParentNode
        +GetParentContainer()
    }
    class BaseContainerNode {
        +Nodes IReadOnlyList
        #ShouldCompensateSizeChanges bool
        +CanHandleChildNode(node) bool
        +AddNode(node)
        +RemoveNode(node)
        +InsertNode(position, node)
        +ReplaceChildNode(old, new)
        +AddBytes(size)
        +UpdateOffsets()
        +BeginUpdate()
        +EndUpdate()
        #ChildHasChanged(child)
    }
    class BaseWrapperNode {
        +InnerNode BaseNode
        +InnerNodeChanged event
        #PerformCycleCheck bool
        +CanChangeInnerNodeTo(node) bool
        +ChangeInnerNode(node)
        +ResolveMostInnerNode()
        +IsNodePresentInChain~TNode~()
        +ShouldPerformCycleCheckForInnerNode()
    }
    BaseNode <|-- BaseContainerNode
    BaseNode <|-- BaseWrapperNode
    BaseContainerNode "1" o-- "0..*" BaseNode : "Nodes"
    BaseWrapperNode "1" o-- "0..1" BaseNode : "InnerNode"
```

Sources: [ReClass.NET/Nodes/BaseContainerNode.cs:1-365](), [ReClass.NET/Nodes/BaseWrapperNode.cs:1-112]()

---

## `BaseContainerNode`

`BaseContainerNode` ([ReClass.NET/Nodes/BaseContainerNode.cs:7-364]()) is the abstract base for any node that owns a sequence of child nodes. Its primary example is `ClassNode`, which uses it to represent a struct's field layout.

### Child Node Collection

The backing store is a private `List<BaseNode>` exposed as a read-only `IReadOnlyList<BaseNode>` via the `Nodes` property ([ReClass.NET/Nodes/BaseContainerNode.cs:9-14]()). Direct mutation is only possible through the class's own methods.

### Child Filtering: `CanHandleChildNode`

Before any add or insert, the abstract method `CanHandleChildNode(BaseNode node)` is checked. Subclasses override this to restrict which node types may be placed inside them. A private helper `CheckCanHandleChildNode` wraps this and throws `ArgumentException` on failure ([ReClass.NET/Nodes/BaseContainerNode.cs:26-34]()).

### Adding and Inserting Nodes

| Method | Behavior |
|---|---|
| `AddNode(node)` | Appends a single node to the end |
| `AddNodes(nodes)` | Appends an enumerable of nodes sequentially |
| `InsertNode(position, node)` | Inserts before the specified existing node |
| `AddBytes(size)` | Appends filler hex nodes totalling `size` bytes |
| `InsertBytes(position, size)` | Inserts filler hex nodes before the given node |

All of these call the protected `InsertBytes(int index, int size, ref List<BaseNode> createdNodes)` internally for byte-filling ([ReClass.NET/Nodes/BaseContainerNode.cs:254-286]()). Each sets `ParentNode` on the added node and calls `OnNodesUpdated()`.

### Removing and Replacing Nodes

- `RemoveNode(node)` removes the node from the internal list and triggers `OnNodesUpdated()` ([ReClass.NET/Nodes/BaseContainerNode.cs:346-356]()).
- `ReplaceChildNode(oldNode, newNode)` replaces a node in-place. It copies metadata from the old node via `CopyFromNode`, sets `ParentNode`, and handles size compensation ([ReClass.NET/Nodes/BaseContainerNode.cs:159-207]()).

### Size Compensation: `ShouldCompensateSizeChanges`

When `ShouldCompensateSizeChanges` returns `true` (a subclass decision), replacing a node with a smaller one automatically inserts padding bytes to fill the vacated space. If the new node is smaller than the old by `N` bytes, `InsertBytes` is called immediately after the replacement at `index + 1` with size `N`.

The reverse case (new node is larger) is not currently implemented, as indicated by the commented-out block at [ReClass.NET/Nodes/BaseContainerNode.cs:200-203]().

```mermaid
flowchart TD
    A["ReplaceChildNode(oldNode, newNode)"] --> B["CheckCanHandleChildNode(newNode)"]
    B --> C["FindNodeIndex(oldNode)"]
    C --> D{"index == -1?"}
    D -- "yes" --> E["throw ArgumentException"]
    D -- "no" --> F["newNode.CopyFromNode(oldNode)"]
    F --> G["newNode.ParentNode = this"]
    G --> H["nodes[index] = newNode"]
    H --> I{"ShouldCompensateSizeChanges?"}
    I -- "no" --> K["OnNodesUpdated()"]
    I -- "yes" --> J{"newSize < oldSize?"}
    J -- "no" --> K
    J -- "yes" --> L["InsertBytes(index+1, oldSize-newSize)"]
    L --> K
```

Sources: [ReClass.NET/Nodes/BaseContainerNode.cs:159-207]()

### Default Node for Padding: `CreateDefaultNodeForSize`

When inserting padding bytes, `CreateDefaultNodeForSize(int size)` ([ReClass.NET/Nodes/BaseContainerNode.cs:214-234]()) selects the largest available hex node type that fits:

| Build / Size | Node Type |
|---|---|
| 64-bit, ≥ 8 bytes | `Hex64Node` |
| ≥ 4 bytes | `Hex32Node` |
| ≥ 2 bytes | `Hex16Node` |
| 1 byte | `Hex8Node` |

Subclasses may override this to use different default node types.

### Offset Tracking: `UpdateOffsets`

`UpdateOffsets()` ([ReClass.NET/Nodes/BaseContainerNode.cs:47-55]()) iterates all child nodes in order, assigning each one's `Offset` based on the cumulative sum of preceding nodes' `MemorySize`. This is called automatically via `OnNodesUpdated()`.

### Batch Updates: `BeginUpdate` / `EndUpdate`

To avoid triggering `UpdateOffsets` and parent notification on every individual mutation during batch operations, the container supports a reference-counted pause:

- `BeginUpdate()` increments `updateCount` ([ReClass.NET/Nodes/BaseContainerNode.cs:131-134]())
- `EndUpdate()` decrements it and calls `OnNodesUpdated()` ([ReClass.NET/Nodes/BaseContainerNode.cs:139-144]())

`OnNodesUpdated()` is a no-op if `updateCount > 0` ([ReClass.NET/Nodes/BaseContainerNode.cs:146-154]()).

### Navigation Helpers

| Method | Description |
|---|---|
| `FindNodeIndex(node)` | Returns zero-based index, or `-1` if not found |
| `ContainsNode(node)` | Returns `true` if the node is a direct child |
| `TryGetPredecessor(node, out predecessor)` | Gets the node immediately before |
| `TryGetSuccessor(node, out successor)` | Gets the node immediately after |

### Child Change Propagation: `ChildHasChanged`

The virtual `ChildHasChanged(BaseNode child)` ([ReClass.NET/Nodes/BaseContainerNode.cs:360-363]()) is called by `OnNodesUpdated()` via `GetParentContainer()?.ChildHasChanged(this)`. This allows nested containers to propagate structural changes up the tree. The base implementation is empty; `ClassNode` overrides it.

Sources: [ReClass.NET/Nodes/BaseContainerNode.cs:1-365]()

---

## `BaseWrapperNode`

`BaseWrapperNode` ([ReClass.NET/Nodes/BaseWrapperNode.cs:5-112]()) wraps exactly one `InnerNode`. Examples in the codebase include `PointerNode` and array-type nodes, where a single node type wraps a referenced target type.

### `InnerNode` and `ChangeInnerNode`

`InnerNode` is read-only externally. Changes must go through `ChangeInnerNode(BaseNode node)` ([ReClass.NET/Nodes/BaseWrapperNode.cs:25-45]()):

1. Calls `CanChangeInnerNodeTo(node)` — throws `InvalidOperationException` if rejected.
2. Checks reference equality to avoid redundant updates.
3. Sets `InnerNode`, updates `node.ParentNode = this`.
4. Fires the `InnerNodeChanged` event.
5. Notifies the parent container via `GetParentContainer()?.ChildHasChanged(this)`.

The abstract `CanChangeInnerNodeTo(BaseNode node)` lets subclasses restrict what may be set as the inner node (e.g., a pointer node might only accept `ClassNode`).

### Cycle Detection

When a `BaseWrapperNode` wraps a `ClassNode`, and the `ClassNode` contains a `PointerNode` back to itself, a cycle exists that would cause infinite recursion during rendering or serialization. The abstract property `PerformCycleCheck` ([ReClass.NET/Nodes/BaseWrapperNode.cs:14]()) signals whether a subclass requires cycle checking.

`ShouldPerformCycleCheckForInnerNode()` ([ReClass.NET/Nodes/BaseWrapperNode.cs:68-89]()) walks the wrapper chain and returns `false` as soon as any wrapper in the chain has `PerformCycleCheck == false`. This reflects the rule that a cycle-safe wrapper (e.g., a raw pointer cast) breaks the obligation to check:

```mermaid
flowchart TD
    A["ShouldPerformCycleCheckForInnerNode()"] --> B{"this.PerformCycleCheck?"}
    B -- "false" --> C["return false"]
    B -- "true" --> D{"InnerNode is BaseWrapperNode?"}
    D -- "no" --> E["return true"]
    D -- "yes" --> F{"innerWrapper.PerformCycleCheck?"}
    F -- "false" --> C
    F -- "true" --> G["advance: wrapperNode = innerWrapper"]
    G --> D
```

Sources: [ReClass.NET/Nodes/BaseWrapperNode.cs:68-89]()

### Resolving the Innermost Node: `ResolveMostInnerNode`

`ResolveMostInnerNode()` ([ReClass.NET/Nodes/BaseWrapperNode.cs:51-62]()) recursively unwraps the `InnerNode` chain until it reaches a non-`BaseWrapperNode` (or `null`). This is useful when code generation or rendering needs to know the actual underlying type regardless of how many layers of wrapping exist.

```mermaid
flowchart LR
    A["PointerNode (wrapper)"] -- "InnerNode" --> B["ArrayWrapperNode (wrapper)"]
    B -- "InnerNode" --> C["ClassNode (leaf)"]
    A -- "ResolveMostInnerNode()" --> C
```

Sources: [ReClass.NET/Nodes/BaseWrapperNode.cs:51-62]()

### Chain Membership: `IsNodePresentInChain<TNode>`

`IsNodePresentInChain<TNode>()` ([ReClass.NET/Nodes/BaseWrapperNode.cs:96-110]()) walks from `this` down through `InnerNode` references and returns `true` if any node in the chain is of type `TNode`. This is used to prevent invalid nesting — for example, to stop a pointer-to-pointer scenario where one wrapper type should not appear twice in a single chain.

---

## Interaction Between the Two Types

A `BaseWrapperNode` is not a `BaseContainerNode` — it is a `BaseNode`, not a collection. However, a `BaseWrapperNode` may appear as a child inside a `BaseContainerNode`, and a `BaseWrapperNode` may wrap a node that is itself a `BaseContainerNode` (such as a `ClassNode`).

```mermaid
flowchart TD
    CN["ClassNode\n(BaseContainerNode)"] --> F1["Hex32Node"]
    CN --> F2["PointerNode\n(BaseWrapperNode)"]
    CN --> F3["Hex64Node"]
    F2 -- "InnerNode" --> CN2["AnotherClassNode\n(BaseContainerNode)"]
    CN2 --> G1["FloatNode"]
    CN2 --> G2["Hex32Node"]
```

Sources: [ReClass.NET/Nodes/BaseContainerNode.cs:1-365](), [ReClass.NET/Nodes/BaseWrapperNode.cs:1-112]()

---

## Summary Table

| Feature | `BaseContainerNode` | `BaseWrapperNode` |
|---|---|---|
| File | `Nodes/BaseContainerNode.cs` | `Nodes/BaseWrapperNode.cs` |
| Child storage | `List<BaseNode>` (many children) | Single `InnerNode` |
| Child filtering | `CanHandleChildNode(node)` | `CanChangeInnerNodeTo(node)` |
| Offset management | `UpdateOffsets()` | Not applicable |
| Batch update | `BeginUpdate()` / `EndUpdate()` | Not applicable |
| Size compensation | `ShouldCompensateSizeChanges` | Not applicable |
| Cycle detection | Not applicable | `PerformCycleCheck`, `ShouldPerformCycleCheckForInnerNode()` |
| Chain traversal | Not applicable | `ResolveMostInnerNode()`, `IsNodePresentInChain<T>()` |
| Change notification | `ChildHasChanged(child)` | `InnerNodeChanged` event |

---

# Page: Primitive and Numeric Nodes

# Primitive and Numeric Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/Extensions/IRemoteMemoryWriterExtension.cs](ReClass.NET/Extensions/IRemoteMemoryWriterExtension.cs)
- [ReClass.NET/Memory/IRemoteMemoryWriter.cs](ReClass.NET/Memory/IRemoteMemoryWriter.cs)
- [ReClass.NET/Nodes/BaseHexNode.cs](ReClass.NET/Nodes/BaseHexNode.cs)
- [ReClass.NET/Nodes/BaseMatrixNode.cs](ReClass.NET/Nodes/BaseMatrixNode.cs)
- [ReClass.NET/Nodes/BaseNumericNode.cs](ReClass.NET/Nodes/BaseNumericNode.cs)
- [ReClass.NET/Nodes/BaseTextPtrNode.cs](ReClass.NET/Nodes/BaseTextPtrNode.cs)
- [ReClass.NET/Nodes/BitFieldNode.cs](ReClass.NET/Nodes/BitFieldNode.cs)
- [ReClass.NET/Nodes/BoolNode.cs](ReClass.NET/Nodes/BoolNode.cs)
- [ReClass.NET/Nodes/DoubleNode.cs](ReClass.NET/Nodes/DoubleNode.cs)
- [ReClass.NET/Nodes/FloatNode.cs](ReClass.NET/Nodes/FloatNode.cs)

</details>



This page documents the primitive and numeric node types used to represent scalar memory values in ReClass.NET: `BaseNumericNode` and its concrete subclasses, `BitFieldNode`, `BaseMatrixNode`, `BaseTextPtrNode`, `BaseHexNode`, and the `IRemoteMemoryWriter` interface with its typed extension methods.

For the rendering pipeline and HotSpot interaction model that all nodes share, see [Base Node Classes](#3.1). For `BaseHexCommentNode` (which adds inline comment rendering on top of hex display) and `NodeDissector`, see [Hex Nodes and Node Dissection](#3.4).

---

## Class Hierarchy

**Node type inheritance for primitives and numeric types:**

```mermaid
classDiagram
    class BaseNode {
        +Offset
        +Name
        +Comment
        +MemorySize int
        +Draw(context, x, y) Size
        +Update(spot)
        +CalculateDrawnHeight(context) int
    }
    class BaseNumericNode {
        #DrawNumeric(context, x, y, icon, type, value, alternativeValue) Size
        +CalculateDrawnHeight(context) int
    }
    class FloatNode {
        +MemorySize = 4
        +ReadValueFromMemory(memory) float
        +Update(spot)
    }
    class DoubleNode {
        +MemorySize = 8
        +ReadValueFromMemory(memory) double
        +Update(spot)
    }
    class BoolNode {
        +MemorySize = 1
        +Update(spot)
    }
    class IntegerNodes {
        "Int8Node, UInt8Node"
        "Int16Node, UInt16Node"
        "Int32Node, UInt32Node"
        "Int64Node, UInt64Node"
    }
    class BitFieldNode {
        +Bits int
        +MemorySize int
        +GetUnderlayingNode() BaseNumericNode
        +Update(spot)
    }
    class BaseMatrixNode {
        +ValueTypeSize int
        #DrawMatrixType(...)
        #DrawVectorType(...)
        +Update(spot, max)
    }
    class BaseTextPtrNode {
        +MemorySize = IntPtr.Size
        +Encoding Encoding
        +DrawText(context, x, y, type) Size
    }
    class BaseHexNode {
        +ReadValueFromMemory(memory) byte[]
        +Update(spot, maxId)
    }

    BaseNode <|-- BaseNumericNode
    BaseNumericNode <|-- FloatNode
    BaseNumericNode <|-- DoubleNode
    BaseNumericNode <|-- BoolNode
    BaseNumericNode <|-- IntegerNodes
    BaseNode <|-- BitFieldNode
    BaseNode <|-- BaseMatrixNode
    BaseNode <|-- BaseTextPtrNode
    BaseNode <|-- BaseHexNode
```

Sources: [ReClass.NET/Nodes/BaseNumericNode.cs:1-66](), [ReClass.NET/Nodes/FloatNode.cs:1-42](), [ReClass.NET/Nodes/DoubleNode.cs:1-42](), [ReClass.NET/Nodes/BoolNode.cs:1-73](), [ReClass.NET/Nodes/BitFieldNode.cs:1-222](), [ReClass.NET/Nodes/BaseMatrixNode.cs:1-176](), [ReClass.NET/Nodes/BaseTextPtrNode.cs:1-72](), [ReClass.NET/Nodes/BaseHexNode.cs:1-129]()

---

## `BaseNumericNode`

`BaseNumericNode` ([ReClass.NET/Nodes/BaseNumericNode.cs:8-66]()) is the abstract base for all fixed-width scalar numeric node types. It does not define `MemorySize` — each subclass does.

### `DrawNumeric`

The central rendering method is `DrawNumeric` [ReClass.NET/Nodes/BaseNumericNode.cs:19-59](). It handles the common rendering layout for all scalar numerics:

| Rendered element | Color key | HotSpot ID |
|---|---|---|
| Icon | — | `HotSpot.NoneId` |
| Address/offset | — | — |
| Type label | `Settings.TypeColor` | `HotSpot.NoneId` |
| Field name | `Settings.NameColor` | `HotSpot.NameId` |
| Primary value | `Settings.ValueColor` | `0` |
| Alternative value (optional) | `Settings.ValueColor` | `1` |
| Comment | — | — |

Subclasses call `DrawNumeric(...)` from their own `Draw` override and supply a formatted value string. If `alternativeValue` is `null`, only the primary value is rendered.

`CalculateDrawnHeight` [ReClass.NET/Nodes/BaseNumericNode.cs:61-64]() returns `HiddenHeight` if the node is hidden and not wrapped, or `context.Font.Height` otherwise — all scalar numeric nodes occupy a single text row.

Sources: [ReClass.NET/Nodes/BaseNumericNode.cs:1-66]()

---

## Concrete Numeric Node Types

### Integer Nodes

The unsigned integer nodes `UInt8Node`, `UInt16Node`, `UInt32Node`, `UInt64Node` (and their signed counterparts `Int8Node`, `Int16Node`, `Int32Node`, `Int64Node`) all extend `BaseNumericNode`. Their sizes are:

| Class | `MemorySize` |
|---|---|
| `Int8Node` / `UInt8Node` | 1 |
| `Int16Node` / `UInt16Node` | 2 |
| `Int32Node` / `UInt32Node` | 4 |
| `Int64Node` / `UInt64Node` | 8 |

Each reads its value from the `MemoryBuffer` at `Offset`, formats it as a decimal string, and passes it to `DrawNumeric`. Many integer nodes also display the value in hexadecimal as the `alternativeValue` parameter.

The `Update(HotSpot spot)` override parses `spot.Text`, then calls `spot.Process.WriteRemoteMemory(spot.Address, value)` using the appropriate typed overload from `IRemoteMemoryWriterExtension`.

### `FloatNode`

[ReClass.NET/Nodes/FloatNode.cs:9-42]()

- `MemorySize` = 4
- Reads via `memory.ReadFloat(Offset)` through `ReadValueFromMemory`
- Renders with format string `"0.000"`
- `Update`: parses `spot.Text` with `float.TryParse`, writes via `WriteRemoteMemory(spot.Address, val)` (the `float` overload)

### `DoubleNode`

[ReClass.NET/Nodes/DoubleNode.cs:9-42]()

- `MemorySize` = 8
- Reads via `memory.ReadDouble(Offset)` through `ReadValueFromMemory`
- Renders with format string `"0.000"`
- `Update`: parses with `double.TryParse`, writes via `WriteRemoteMemory(spot.Address, val)` (the `double` overload)

### `BoolNode`

[ReClass.NET/Nodes/BoolNode.cs:8-73]()

- `MemorySize` = 1
- Reads one byte with `memory.ReadUInt8(Offset)`; renders `"false"` if zero, `"true"` otherwise
- `Update` (HotSpot ID `0`): parses `spot.Text` with `bool.TryParse`, writes `(byte)(val ? 1 : 0)` to memory
- Does **not** use `DrawNumeric`; it has its own inline draw logic with `"Bool"` as the type label

Sources: [ReClass.NET/Nodes/FloatNode.cs:1-42](), [ReClass.NET/Nodes/DoubleNode.cs:1-42](), [ReClass.NET/Nodes/BoolNode.cs:1-73]()

---

## `BitFieldNode`

[ReClass.NET/Nodes/BitFieldNode.cs:12-222]()

`BitFieldNode` directly extends `BaseNode` (not `BaseNumericNode`). It represents a fixed-width integer laid out as individual editable bit positions.

### `Bits` Property

[ReClass.NET/Nodes/BitFieldNode.cs:19-46]()

The `Bits` setter snaps the value to one of four valid widths:

| `Bits` value set | Actual `bits` stored | `MemorySize` |
|---|---|---|
| ≥ 64 | 64 | 8 |
| ≥ 32 | 32 | 4 |
| ≥ 16 | 16 | 2 |
| < 16 | 8 | 1 |

The constructor defaults to `IntPtr.Size * 8` (i.e., 32 or 64 bits depending on build target).

### `GetUnderlayingNode`

[ReClass.NET/Nodes/BitFieldNode.cs:74-89]()

Returns a new instance of the matching unsigned integer node for the current `Bits` count:

```
Bits=8  → UInt8Node
Bits=16 → UInt16Node
Bits=32 → UInt32Node
Bits=64 → UInt64Node
```

This is used when the UI needs a plain numeric representation of the same memory region (e.g., for dissection or conversion purposes).

### Rendering

[ReClass.NET/Nodes/BitFieldNode.cs:112-178]()

`Draw` renders each bit as a separate `HotSpot` with type `HotSpotType.Edit`. Bits are grouped visually in blocks of 4 (`BitsPerBlock = 4`). The bit string is produced by `ConvertValueToBitString` [ReClass.NET/Nodes/BitFieldNode.cs:94-110](), which reads the full integer and formats it bit by bit.

If the node is expanded (`LevelsOpen[context.Level]` is true), bit-group position labels (0, 4, 8, …) are drawn vertically below the bit row.

### `Update` — Bit Toggle

[ReClass.NET/Nodes/BitFieldNode.cs:196-220]()

When `spot.Id` is a valid bit index and `spot.Text` is `"0"` or `"1"`:

1. The target bit position within the byte is computed as `bit = (bits - 1 - spot.Id) % 8`.
2. The byte offset within the field is `add = (bits - 1 - spot.Id) / 8`.
3. The byte at `Offset + add` is read, the bit is set or cleared, and the byte is written back via `WriteRemoteMemory`.

Sources: [ReClass.NET/Nodes/BitFieldNode.cs:1-222]()

---

## `BaseMatrixNode`

[ReClass.NET/Nodes/BaseMatrixNode.cs:10-176]()

`BaseMatrixNode` provides shared drawing infrastructure for matrix and vector node types (e.g., `Matrix3x3Node`, `Matrix3x4Node`, `Matrix4x4Node`, `Vector2Node`, `Vector3Node`, `Vector4Node`).

### Key Members

| Member | Description |
|---|---|
| `ValueTypeSize` (abstract) | Size in bytes of each element (e.g., `4` for `float`) |
| `DrawMatrixType(context, x, y, type, rows, columns)` | Draws a grid layout with `\|` separators per row |
| `DrawVectorType(context, x, y, type, columns)` | Draws a compact inline `(x, y, z, …)` layout |
| `CalculateValuesHeight(context)` (abstract) | Returns pixel height of expanded value rows |
| `Update(spot, max)` | Parses `spot.Text` as `float`, writes to `spot.Address + spot.Id * ValueTypeSize` |

Both draw helpers read float values directly using `context.Memory.ReadFloat(Offset + index * sizeof(float))` [ReClass.NET/Nodes/BaseMatrixNode.cs:72](), regardless of `ValueTypeSize` — the assumption is that all matrix/vector elements are `float`.

Each element in the expanded view is a separate HotSpot with an integer ID corresponding to its element index, allowing in-place editing.

Sources: [ReClass.NET/Nodes/BaseMatrixNode.cs:1-176]()

---

## `BaseTextPtrNode`

[ReClass.NET/Nodes/BaseTextPtrNode.cs:10-72]()

`BaseTextPtrNode` represents a pointer-sized field that points to a null-terminated string. Its `MemorySize` is always `IntPtr.Size`.

### `Encoding`

Each subclass must implement the abstract `Encoding` property, e.g.:

- `Utf8TextPtrNode` → `Encoding.UTF8`
- `Utf16TextPtrNode` → `Encoding.Unicode`

### `DrawText`

[ReClass.NET/Nodes/BaseTextPtrNode.cs:26-65]()

`DrawText(context, x, y, type)` is the shared rendering method called by concrete subclasses' `Draw` overrides:

1. Reads a pointer from `context.Memory.ReadIntPtr(Offset)`.
2. Calls `context.Process.ReadRemoteString(ptr, Encoding, MaxStringCharacterCount)` with a cap of **256 characters** [ReClass.NET/Nodes/BaseTextPtrNode.cs:13]().
3. Renders the result as `= 'text'` using `Settings.TextColor`.

The value is read-only in the UI (HotSpot ID `HotSpot.ReadOnlyId`).

Sources: [ReClass.NET/Nodes/BaseTextPtrNode.cs:1-72]()

---

## `BaseHexNode`

[ReClass.NET/Nodes/BaseHexNode.cs:14-129]()

`BaseHexNode` is the base for raw hex display nodes (`Hex8Node`, `Hex16Node`, `Hex32Node`, `Hex64Node`). It renders bytes as space-separated two-digit hex values and supports change highlighting.

### Change Highlighting

[ReClass.NET/Nodes/BaseHexNode.cs:16-85]()

`BaseHexNode` maintains a static `highlightTimer` dictionary mapping addresses to expiry times. When a memory region changes (`context.Memory.HasChanged(Offset, MemorySize)`), a random color from `highlightColors` is selected and the address is tracked for `1 second` (`hightlightDuration`). On subsequent draws within that window, the random highlight color is reused.

### `Update`

[ReClass.NET/Nodes/BaseHexNode.cs:109-122]()

`Update(HotSpot spot, int maxId)` is the shared update handler. It parses `spot.Text` as a two-character hex value (`byte.TryParse(..., NumberStyles.HexNumber, ...)`) and writes the single byte at `spot.Address + spot.Id`.

### `ReadValueFromMemory`

Returns the raw byte array for the node's memory region via `memory.ReadBytes(Offset, MemorySize)`.

> **Note:** `BaseHexCommentNode` extends `BaseHexNode` to add the inline float/integer/pointer annotation rendering described in [Hex Nodes and Node Dissection](#3.4).

Sources: [ReClass.NET/Nodes/BaseHexNode.cs:1-129]()

---

## `IRemoteMemoryWriter` and Typed Write Extensions

All node `Update` methods write values back to the target process via the `IRemoteMemoryWriter` interface and its extension methods.

### `IRemoteMemoryWriter`

[ReClass.NET/Memory/IRemoteMemoryWriter.cs:8-16]()

```
interface IRemoteMemoryWriter
    BitConverter: EndianBitConverter
    WriteRemoteMemory(address: IntPtr, data: byte[]): bool
```

The `BitConverter` property controls byte order (little-endian by default on Windows). The single abstract method writes a raw byte array. `RemoteProcess` implements this interface.

### Typed Extension Methods

[ReClass.NET/Extensions/IRemoteMemoryWriterExtension.cs:8-40]()

`IRemoteMemoryWriterExtension` provides overloads that serialize typed values through `EndianBitConverter.GetBytes` before delegating to the raw `WriteRemoteMemory`:

| Overload | Implementation |
|---|---|
| `sbyte` | `new[] { (byte)value }` |
| `byte` | `new[] { value }` |
| `short` / `ushort` | `BitConverter.GetBytes(value)` |
| `int` / `uint` | `BitConverter.GetBytes(value)` |
| `long` / `ulong` | `BitConverter.GetBytes(value)` |
| `float` | `BitConverter.GetBytes(value)` |
| `double` | `BitConverter.GetBytes(value)` |
| `IntPtr` | `long` (64-bit) or `int` (32-bit) based on `#if RECLASSNET64` |
| `string` + `Encoding` | `encoding.GetBytes(value)` |

**Data flow diagram — node value write path:**

```mermaid
flowchart TD
    A["HotSpot.Update triggered"] --> B["Node.Update(spot)"]
    B --> C{"Parse spot.Text"}
    C -->|"float.TryParse"| D["FloatNode / DoubleNode"]
    C -->|"bool.TryParse"| E["BoolNode"]
    C -->|"int/uint/long/ulong TryParse"| F["Integer Nodes"]
    C -->|"byte TryParse HexNumber"| G["BaseHexNode.Update"]
    C -->|"bit 0 or 1"| H["BitFieldNode.Update"]
    D --> I["IRemoteMemoryWriterExtension.WriteRemoteMemory(addr, float)"]
    E --> J["IRemoteMemoryWriterExtension.WriteRemoteMemory(addr, byte)"]
    F --> K["IRemoteMemoryWriterExtension.WriteRemoteMemory(addr, T)"]
    G --> L["IRemoteMemoryWriterExtension.WriteRemoteMemory(addr, byte)"]
    H --> M["IRemoteMemoryWriterExtension.WriteRemoteMemory(addr + byteOffset, byte)"]
    I --> N["EndianBitConverter.GetBytes(value)"]
    J --> O["raw byte array"]
    K --> N
    L --> O
    M --> O
    N --> P["IRemoteMemoryWriter.WriteRemoteMemory(address, byte[])"]
    O --> P
    P --> Q["RemoteProcess → NativeCore WriteRemoteMemory"]
```

Sources: [ReClass.NET/Memory/IRemoteMemoryWriter.cs:1-17](), [ReClass.NET/Extensions/IRemoteMemoryWriterExtension.cs:1-40]()

---

## Summary Table

| Node class | Base class | `MemorySize` | Editable via HotSpot |
|---|---|---|---|
| `Int8Node` / `UInt8Node` | `BaseNumericNode` | 1 | Yes (decimal) |
| `Int16Node` / `UInt16Node` | `BaseNumericNode` | 2 | Yes (decimal) |
| `Int32Node` / `UInt32Node` | `BaseNumericNode` | 4 | Yes (decimal) |
| `Int64Node` / `UInt64Node` | `BaseNumericNode` | 8 | Yes (decimal) |
| `FloatNode` | `BaseNumericNode` | 4 | Yes (float) |
| `DoubleNode` | `BaseNumericNode` | 8 | Yes (float) |
| `BoolNode` | `BaseNumericNode` | 1 | Yes (`true`/`false`) |
| `BitFieldNode` | `BaseNode` | 1–8 | Yes (per-bit `0`/`1`) |
| `BaseMatrixNode` subclasses | `BaseMatrixNode` → `BaseNode` | varies | Yes (per-element float) |
| `BaseTextPtrNode` subclasses | `BaseTextPtrNode` → `BaseNode` | `IntPtr.Size` | Read-only |
| `BaseHexNode` subclasses | `BaseHexNode` → `BaseNode` | 1–16 | Yes (hex byte) |

---

# Page: Hex Nodes and Node Dissection

# Hex Nodes and Node Dissection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/Extensions/StringExtensions.cs](ReClass.NET/Extensions/StringExtensions.cs)
- [ReClass.NET/Memory/NodeDissector.cs](ReClass.NET/Memory/NodeDissector.cs)
- [ReClass.NET/Nodes/BaseHexCommentNode.cs](ReClass.NET/Nodes/BaseHexCommentNode.cs)
- [ReClass.NET/Nodes/INodeInfoReader.cs](ReClass.NET/Nodes/INodeInfoReader.cs)
- [ReClass.NET_Tests/Extensions/StringExtensionTest.cs](ReClass.NET_Tests/Extensions/StringExtensionTest.cs)

</details>



This page covers two closely related systems: the comment-rendering layer built on top of hex nodes (`BaseHexCommentNode`), and the automatic type-inference engine (`NodeDissector`) that replaces raw hex nodes with typed nodes. For the base hex node classes and the `IRemoteMemoryWriter` interface, see [Primitive and Numeric Nodes](#3.3). For the memory view control that triggers dissection and renders nodes, see [Memory View Control](#4.3).

---

## BaseHexCommentNode

`BaseHexCommentNode` extends `BaseHexNode` and adds one protected method — `AddComment` — that concrete hex node subclasses call during their `Draw` pass. It renders contextual annotations to the right of the raw hex bytes in the memory view.

**File:** [ReClass.NET/Nodes/BaseHexCommentNode.cs:1-114]()

### AddComment Signature

```
protected int AddComment(DrawContext view, int x, int y, float fvalue, IntPtr ivalue, UIntPtr uvalue)
```

The three value arguments are the same raw bytes interpreted as three different types:

| Parameter | Type | Meaning |
|-----------|------|---------|
| `fvalue` | `float` | Same bytes as a 32-bit float |
| `ivalue` | `IntPtr` | Same bytes as a signed pointer-sized integer |
| `uvalue` | `UIntPtr` | Same bytes as an unsigned pointer-sized integer |

### Settings-Gated Rendering

Each annotation segment is gated by a flag in `view.Settings`. The method returns the updated `x` cursor position after rendering each segment, so segments stack left-to-right.

| Settings flag | What is rendered | Source |
|---|---|---|
| `ShowCommentFloat` | Float value in range (-999999, 999999); `#####` if out of range | [line 17-20]() |
| `ShowCommentInteger` | Signed int64 decimal + unsigned hex (`0x...`) | [line 21-31]() |
| `ShowCommentPointer` | `->` + named address from `GetNamedAddress(ivalue)` | [line 36-43]() |
| `ShowCommentRtti` | RTTI string from `ReadRemoteRuntimeTypeInformation(ivalue)` | [line 45-51]() |
| `ShowCommentSymbol` | Debug symbol string from the module's symbol table | [line 53-66]() |
| `ShowCommentString` | Dereferenced string (UTF-8 or UTF-16, quoted) | [line 68-93]() |
| `ShowCommentPluginInfo` | One string per registered `INodeInfoReader` plugin | [line 95-107]() |

> All pointer-based annotations (`ShowCommentPointer`, `ShowCommentRtti`, `ShowCommentSymbol`, `ShowCommentString`, `ShowCommentPluginInfo`) are only attempted when `ivalue != IntPtr.Zero` and `GetNamedAddress` returns a non-empty string.

**Rendering flow diagram:**

```mermaid
flowchart TD
    A["AddComment called"] --> B{"ShowCommentFloat?"}
    B -- yes --> C["render float value"]
    C --> D
    B -- no --> D{"ShowCommentInteger?"}
    D -- yes --> E["render int64 + hex uint64"]
    E --> F
    D -- no --> F{"ivalue != 0 AND\nGetNamedAddress != empty?"}
    F -- no --> END["return x"]
    F -- yes --> G{"ShowCommentPointer?"}
    G -- yes --> H["render -> namedAddress"]
    H --> I
    G -- no --> I{"ShowCommentRtti?"}
    I -- yes --> J["ReadRemoteRuntimeTypeInformation"]
    J --> K
    I -- no --> K{"ShowCommentSymbol?"}
    K -- yes --> L["GetModuleToPointer\nGetSymbolString"]
    L --> M
    K -- no --> M{"ShowCommentString?"}
    M -- yes --> N["ReadRemoteMemory 64 bytes\nUTF8 or UTF16 decode"]
    N --> O
    M -- no --> O{"ShowCommentPluginInfo?"}
    O -- yes --> P["foreach INodeInfoReader\nReadNodeInfo"]
    P --> END
    O -- no --> END
```

Sources: [ReClass.NET/Nodes/BaseHexCommentNode.cs:13-112]()

### String Detection in AddComment

When `ShowCommentString` is active, the method reads 64 bytes at `ivalue` and applies a priority-ordered check:

1. Take the first `IntPtr.Size` bytes, interpret as single-byte characters, test `IsPrintableData()` → UTF-8 string.
2. Take the first `IntPtr.Size * 2` bytes, interpret as double-byte characters, test `IsPrintableData()` → UTF-16 string (prefixed `L'`).

`IsPrintableData` requires **all** leading characters to be printable (threshold = 1.0). For inline (non-pointer) hex node bytes the `GuessNode` logic uses the more lenient `IsLikelyPrintableData` (threshold = 0.75). See [String and LINQ Extensions](#8.3) for details on those helpers.

Sources: [ReClass.NET/Nodes/BaseHexCommentNode.cs:68-93](), [ReClass.NET/Extensions/StringExtensions.cs:39-44](), [ReClass.NET/Extensions/StringExtensions.cs:47-52]()

---

## INodeInfoReader (Plugin Extensibility)

`INodeInfoReader` is the extension point for plugins that want to append custom text to hex node comments.

**File:** [ReClass.NET/Nodes/INodeInfoReader.cs:1-34]()

```
public interface INodeInfoReader
{
    string ReadNodeInfo(BaseHexCommentNode node, IRemoteMemoryReader reader,
                        MemoryBuffer memory, IntPtr nodeAddress, IntPtr nodeValue);
}
```

| Parameter | Type | Meaning |
|-----------|------|---------|
| `node` | `BaseHexCommentNode` | The node being drawn |
| `reader` | `IRemoteMemoryReader` | Live memory access to the target process |
| `memory` | `MemoryBuffer` | Cached memory snapshot for the current class |
| `nodeAddress` | `IntPtr` | Absolute address of the node (`view.Address + Offset`) |
| `nodeValue` | `IntPtr` | The memory value interpreted as a pointer |

Return `null` to suppress output for this node. Any non-null string is rendered in `PluginColor`.

`BaseHexCommentNode` holds a static collection `NodeInfoReader` (list of `INodeInfoReader`) that is iterated during `AddComment`. Plugins register their implementations into this list.

Sources: [ReClass.NET/Nodes/INodeInfoReader.cs:7-34](), [ReClass.NET/Nodes/BaseHexCommentNode.cs:95-107]()

---

## NodeDissector

`NodeDissector` is a static utility class in `ReClass.NET.Memory` that examines the raw memory backing a `BaseHexNode` and replaces it with a more specific typed node when the data matches recognizable patterns.

**File:** [ReClass.NET/Memory/NodeDissector.cs:1-178]()

### Entry Points

| Method | Purpose |
|--------|---------|
| `DissectNodes(IEnumerable<BaseHexNode>, IProcessReader, MemoryBuffer)` | Batch: calls `GuessNode` for each node, replaces those where a guess is made |
| `GuessNode(BaseHexNode, IProcessReader, MemoryBuffer, out BaseNode)` | Single node: returns `true` and sets `guessedNode` if a replacement is found |

`DissectNodes` calls `node.GetParentContainer()?.ReplaceChildNode(node, guessedNode)` for each successful guess.

Sources: [ReClass.NET/Memory/NodeDissector.cs:12-25]()

### GuessNode Heuristics

`GuessNode` applies a series of checks in priority order. It reads the node's memory bytes from the `MemoryBuffer` at `node.Offset`.

**Alignment pre-filter:** Nodes not 4-byte aligned are skipped immediately.

```mermaid
flowchart TD
    Start["GuessNode called"] --> Align{"offset % 4 == 0?"}
    Align -- no --> Fail["return false"]
    Align -- yes --> ReadData["Read data32 UInt32FloatData\nRead data64 UInt64FloatDoubleData\nRead raw bytes"]

    ReadData --> UTF8{"raw bytes as single-byte chars\nIsLikelyPrintableData >= 0.75?"}
    UTF8 -- yes --> R_UTF8["guessedNode = Utf8TextNode\nreturn true"]
    UTF8 -- no --> UTF16{"raw bytes as double-byte chars\nIsLikelyPrintableData >= 0.75?"}
    UTF16 -- yes --> R_UTF16["guessedNode = Utf16TextNode\nreturn true"]
    UTF16 -- no --> PtrCheck{"64-bit: is8ByteAligned?\n32-bit: always"}
    PtrCheck -- yes --> GuessPtr["GuessPointerNode(data.IntPtr)"]
    GuessPtr -- found --> R_Ptr["return true with pointer node"]
    GuessPtr -- not found --> Zero{"data32.IntValue == 0?"}
    PtrCheck -- no --> Zero
    Zero -- yes --> Dbl64{"is8ByteAligned AND\ndata64 != 0?"}
    Zero -- no --> FloatCheck{"data32.FloatValue in\n-999999 to 999999\nAND not near 0?"}
    FloatCheck -- yes --> R_Float["guessedNode = FloatNode\nreturn true"]
    FloatCheck -- no --> IntCheck{"data32.IntValue in\n-999999 to 999999?"}
    IntCheck -- yes --> R_Int["guessedNode = Int32Node\nreturn true"]
    IntCheck -- no --> Dbl64
    Dbl64 -- yes --> DblCheck{"data64.DoubleValue in\n-999999 to 999999\nAND not near 0?"}
    DblCheck -- yes --> R_Dbl["guessedNode = DoubleNode\nreturn true"]
    DblCheck -- no --> Fail2["return false"]
    Dbl64 -- no --> Fail2
```

Sources: [ReClass.NET/Memory/NodeDissector.cs:27-117]()

### GuessPointerNode Heuristics

`GuessPointerNode` is called when the data looks like it could be a valid address. It inspects the memory section at the candidate address.

```mermaid
flowchart TD
    Start2["GuessPointerNode(address)"] --> Null{"address.IsNull()?"}
    Null -- yes --> F["return false"]
    Null -- no --> Section["GetSectionToPointer(address)"]
    Section --> NoSec{"section == null?"}
    NoSec -- yes --> F
    NoSec -- no --> CodeSec{"section.Category\n== CODE?"}
    CodeSec -- yes --> FuncPtr["node = FunctionPtrNode\nreturn true"]
    CodeSec -- no --> DataSec{"section.Category\n== DATA or HEAP?"}
    DataSec -- no --> F
    DataSec -- yes --> VtableCheck{"First 3 IntPtrs at address\nall point to CODE sections?"}
    VtableCheck -- yes --> VMT["node = VirtualMethodTableNode\nreturn true"]
    VtableCheck -- no --> StrCheck["ReadRemoteMemory at address\nIntPtr.Size * 2 bytes"]
    StrCheck --> UTF8Ptr{"single-byte chars\nIsLikelyPrintableData?"}
    UTF8Ptr -- yes --> U8P["node = Utf8TextPtrNode\nreturn true"]
    UTF8Ptr -- no --> UTF16Ptr{"double-byte chars\nIsLikelyPrintableData?"}
    UTF16Ptr -- yes --> U16P["node = Utf16TextPtrNode\nreturn true"]
    UTF16Ptr -- no --> GenPtr["node = PointerNode\nreturn true"]
```

Sources: [ReClass.NET/Memory/NodeDissector.cs:119-176]()

### Guessed Node Type Summary

| Condition | Resulting node type |
|-----------|---------------------|
| Inline bytes → UTF-8 string (≥ 75% printable) | `Utf8TextNode` |
| Inline bytes → UTF-16 string (≥ 75% printable) | `Utf16TextNode` |
| Pointer → CODE section | `FunctionPtrNode` |
| Pointer → DATA/HEAP, first 3 entries all CODE pointers | `VirtualMethodTableNode` |
| Pointer → DATA/HEAP, data at target is UTF-8 string | `Utf8TextPtrNode` |
| Pointer → DATA/HEAP, data at target is UTF-16 string | `Utf16TextPtrNode` |
| Pointer → DATA/HEAP (otherwise) | `PointerNode` |
| Non-zero 32-bit float in (-999999, 999999), not near 0 | `FloatNode` |
| Non-zero 32-bit int in (-999999, 999999) | `Int32Node` |
| 8-byte aligned, non-zero double in (-999999, 999999), not near 0 | `DoubleNode` |
| Zero or unrecognized | No replacement |

### Platform Differences

The pointer check branch uses a compile-time `#if RECLASSNET64` guard:

- **64-bit build:** pointer check requires 8-byte alignment (`is8ByteAligned`), reads `data64.IntPtr`.
- **32-bit build:** pointer check is always attempted at 4-byte alignment, reads `data32.IntPtr`.

Sources: [ReClass.NET/Memory/NodeDissector.cs:68-81]()

---

## Data Layout Structs

`GuessNode` reads memory into two union-style structs to simultaneously access the same bytes as multiple types:

| Struct | Fields | Purpose |
|--------|--------|---------|
| `UInt32FloatData` | `Raw` (int32), `FloatValue`, `IntValue`, `IntPtr` | Interprets 4 bytes as float / int32 / pointer |
| `UInt64FloatDoubleData` | `Raw1`, `Raw2` (int32 × 2), `LongValue`, `DoubleValue`, `IntPtr` | Interprets 8 bytes as double / int64 / pointer |

These are internal structs used only within `NodeDissector`. They mirror the C-style union pattern for zero-copy reinterpretation.

Sources: [ReClass.NET/Memory/NodeDissector.cs:44-53]()

---

## Relationship to the Node Hierarchy

```mermaid
classDiagram
    class BaseHexNode {
        +MemorySize int
        +Offset IntPtr
    }
    class BaseHexCommentNode {
        #AddComment(DrawContext, int, int, float, IntPtr, UIntPtr) int
        +NodeInfoReader List~INodeInfoReader~
    }
    class Hex8Node
    class Hex16Node
    class Hex32Node
    class Hex64Node
    class INodeInfoReader {
        <<interface>>
        +ReadNodeInfo(BaseHexCommentNode, IRemoteMemoryReader, MemoryBuffer, IntPtr, IntPtr) string
    }
    class NodeDissector {
        +DissectNodes(IEnumerable~BaseHexNode~, IProcessReader, MemoryBuffer)$
        +GuessNode(BaseHexNode, IProcessReader, MemoryBuffer, out BaseNode)$
        -GuessPointerNode(IntPtr, IProcessReader, out BaseNode)$
    }

    BaseHexNode <|-- BaseHexCommentNode
    BaseHexCommentNode <|-- Hex8Node
    BaseHexCommentNode <|-- Hex16Node
    BaseHexCommentNode <|-- Hex32Node
    BaseHexCommentNode <|-- Hex64Node
    BaseHexCommentNode --> INodeInfoReader : "iterates NodeInfoReader list"
    NodeDissector ..> BaseHexNode : "reads, replaces via\nGetParentContainer().ReplaceChildNode"
```

Sources: [ReClass.NET/Nodes/BaseHexCommentNode.cs:11-13](), [ReClass.NET/Nodes/INodeInfoReader.cs:8-20](), [ReClass.NET/Memory/NodeDissector.cs:12-25]()

---

# Page: Enum and Union Nodes

# Enum and Union Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs](ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs)
- [ReClass.NET/CodeGenerator/CppCodeGenerator.cs](ReClass.NET/CodeGenerator/CppCodeGenerator.cs)
- [ReClass.NET/Forms/EnumEditorForm.Designer.cs](ReClass.NET/Forms/EnumEditorForm.Designer.cs)
- [ReClass.NET/Forms/EnumEditorForm.cs](ReClass.NET/Forms/EnumEditorForm.cs)
- [ReClass.NET/Forms/EnumEditorForm.resx](ReClass.NET/Forms/EnumEditorForm.resx)
- [ReClass.NET/Forms/EnumSelectionForm.Designer.cs](ReClass.NET/Forms/EnumSelectionForm.Designer.cs)
- [ReClass.NET/Forms/EnumSelectionForm.cs](ReClass.NET/Forms/EnumSelectionForm.cs)
- [ReClass.NET/Forms/EnumSelectionForm.resx](ReClass.NET/Forms/EnumSelectionForm.resx)
- [ReClass.NET/Nodes/EnumNode.cs](ReClass.NET/Nodes/EnumNode.cs)
- [ReClass.NET/Nodes/UnionNode.cs](ReClass.NET/Nodes/UnionNode.cs)
- [ReClass.NET/Nodes/VirtualMethodNode.cs](ReClass.NET/Nodes/VirtualMethodNode.cs)
- [ReClass.NET/Project/CppTypeMapping.cs](ReClass.NET/Project/CppTypeMapping.cs)

</details>



This page documents the `EnumNode` and `UnionNode` node types, along with the `EnumDescription` data structure that backs enum nodes. These are specialized node types in the node system (see page [3](3) for the overall node hierarchy).

For UI forms used to create and select enums, see [Enum Management UI (4.5)](4.5). For how enums are stored per-project, see [ReClassNetProject (5.1)](5.1). For how these nodes are serialized to file, see [ReClass.NET File Format (5.2)](5.2).

---

## EnumDescription

`EnumDescription` (in the `ReClassNET.Project` namespace, referenced from [ReClass.NET/Nodes/EnumNode.cs:1-10]()) is a plain data object, not a node. It is owned by `ReClassNetProject` and referenced by `EnumNode` instances.

### Properties

| Property | Type | Description |
|---|---|---|
| `Name` | `string` | Display name and generated type name |
| `Size` | `UnderlyingTypeSize` | Controls both `MemorySize` and the integer type used for reads |
| `UseFlagsMode` | `bool` | Switches between standard and bitmask rendering |
| `Values` | `List<KeyValuePair<string, long>>` | Ordered list of named integer constants |

### UnderlyingTypeSize Enum

| Member | Byte Count | Corresponding Integer Type |
|---|---|---|
| `OneByte` | 1 | `int8_t` / `sbyte` |
| `TwoBytes` | 2 | `int16_t` / `short` |
| `FourBytes` | 4 | `int32_t` / `int` |
| `EightBytes` | 8 | `int64_t` / `long` |

### SetData

`SetData(bool useFlagsMode, UnderlyingTypeSize size, Dictionary<string, long> values)` replaces all mutable state atomically. It is called by `EnumEditorForm.saveButton_Click` [ReClass.NET/Forms/EnumEditorForm.cs:59-78]().

### Default

`EnumDescription.Default` is a static fallback instance used as the initial value for newly created `EnumNode` instances [ReClass.NET/Nodes/EnumNode.cs:17]().

---

## EnumNode

**File:** [ReClass.NET/Nodes/EnumNode.cs]()

`EnumNode` extends `BaseNode` directly (not a container). It represents a single memory field whose value should be interpreted against a named `EnumDescription`.

**Class diagram — EnumNode and its dependencies:**

```mermaid
classDiagram
    class BaseNode {
        +Offset: int
        +Name: string
        +Comment: string
        +MemorySize: int
        +Draw(DrawContext, int, int) Size
    }
    class EnumNode {
        +Enum: EnumDescription
        +MemorySize: "(int)Enum.Size"
        +ChangeEnum(EnumDescription)
        -ReadSignedValueFromMemory(MemoryBuffer) long
        -ReadUnsignedValueFromMemory(MemoryBuffer) ulong
        -GetStringRepresentation(MemoryBuffer) string
        -GetFlagsStringRepresentation(MemoryBuffer) string
        -GetTextRepresentation(MemoryBuffer) string
        +Draw(DrawContext, int, int) Size
        +CalculateDrawnHeight(DrawContext) int
    }
    class EnumDescription {
        +Name: string
        +Size: UnderlyingTypeSize
        +UseFlagsMode: bool
        +Values: "List~KeyValuePair~string, long~~"
        +SetData()
        +Default: EnumDescription
    }
    BaseNode <|-- EnumNode
    EnumNode --> EnumDescription : "Enum property"
```

Sources: [ReClass.NET/Nodes/EnumNode.cs:1-183]()

### MemorySize

`MemorySize` returns `(int)Enum.Size`, casting the `UnderlyingTypeSize` enum value directly to its byte count. This means changing the `EnumDescription.Size` causes the node's footprint in the parent container to change. The parent is notified via `ChildHasChanged` inside `ChangeEnum`.

### ChangeEnum

```
EnumNode.ChangeEnum(EnumDescription @enum)
```

Replaces the `Enum` reference and calls `GetParentContainer()?.ChildHasChanged(this)` [ReClass.NET/Nodes/EnumNode.cs:25-32](). This allows `BaseContainerNode` to recalculate offsets for sibling nodes if the new enum has a different `Size`.

### Memory Reading

Two private methods handle reading the raw value from `MemoryBuffer`:

- **`ReadSignedValueFromMemory`** — returns `long`, used in standard mode [ReClass.NET/Nodes/EnumNode.cs:39-54]().
- **`ReadUnsignedValueFromMemory`** — returns `ulong`, used in flags mode [ReClass.NET/Nodes/EnumNode.cs:68-83]().

Both switch on `Enum.Size` and delegate to the appropriate typed `MemoryBuffer.ReadIntX` / `ReadUIntX` method at `Offset`.

### Value-to-String Rendering

**Rendering pipeline diagram:**

```mermaid
flowchart TD
    A["Draw(DrawContext, x, y)"]
    B["GetTextRepresentation(memory)"]
    C{"Enum.UseFlagsMode?"}
    D["GetStringRepresentation(memory)"]
    E["GetFlagsStringRepresentation(memory)"]
    F["ReadSignedValueFromMemory(memory)"]
    G["ReadUnsignedValueFromMemory(memory)"]
    H["FindIndex: Values where value == raw"]
    I["found? → Values[index].Key"]
    J["not found? → value.ToString()"]
    K["iterate Values from last to first"]
    L["strip matched bit flags"]
    M["remainder == 0? → 'Flag1 | Flag2'"]
    N["remainder != 0? → raw value.ToString()"]
    O["saveResult == 0 and Values[0].Value==0? → Values[0].Key"]

    A --> B
    B --> C
    C -- "false" --> D
    C -- "true" --> E
    D --> F --> H
    H --> I
    H --> J
    E --> G --> K --> L --> M
    L --> N
    L --> O
```

Sources: [ReClass.NET/Nodes/EnumNode.cs:34-136]()

#### Standard Mode (`UseFlagsMode = false`)

`GetStringRepresentation` reads a signed value, then searches `Enum.Values` with `FindIndex(kv => kv.Value == value)`. If found, the entry's `Key` (the name string) is returned. If not found, the raw integer is rendered as a decimal string.

#### Flags Mode (`UseFlagsMode = true`)

`GetFlagsStringRepresentation` reads an unsigned value and iterates `Enum.Values` from the **last** entry to the **first**, applying bitmask matching (`(result & temp) == temp`). Matched flag names are prepended to a `StringBuilder` separated by ` | `. Special cases:

- If the zero-value entry (`Values[0].Value == 0`) is at index 0, it is skipped during bit-stripping.
- If any bits remain unaccounted for after the loop, the raw numeric value is returned.
- If the original value was `0`, the zero-named entry (if present) is returned; otherwise `"0"` is returned.

### Draw Method

`Draw` renders a single-line row [ReClass.NET/Nodes/EnumNode.cs:138-176](). The rendered columns in order are:

| Segment | HotSpot | Color |
|---|---|---|
| Selection region | — | — |
| Icon padding | — | — |
| Enum icon | `HotSpot.NoneId` | — |
| Address / offset | — | — |
| `"Enum"` type label | `HotSpot.NoneId` | `TypeColor` |
| Node name (if not wrapped) | `HotSpot.NameId` | `NameColor` |
| `<EnumName>` value label | `HotSpot.NoneId` | `ValueColor` |
| Change icon | `4`, `HotSpotType.ChangeEnumType` | — |
| `"="` separator | `HotSpot.NoneId` | `TextColor` |
| Resolved value text | `HotSpot.NoneId` | `TextColor` |
| Comment | — | — |
| Invalid memory / context drop-down / delete icons | — | — |

The `HotSpotType.ChangeEnumType` hotspot triggers `EnumSelectionForm` in `MemoryViewControl` (see [4.3](4.3)).

---

## UnionNode

**File:** [ReClass.NET/Nodes/UnionNode.cs]()

`UnionNode` extends `BaseContainerNode`. It models a C-style `union` — a group of fields that all begin at the **same** memory offset, with the node's total size being the **largest** child.

**Class diagram — UnionNode structure:**

```mermaid
classDiagram
    class BaseNode {
        +Offset: int
        +MemorySize: int
        +Draw(DrawContext, int, int) Size
    }
    class BaseContainerNode {
        +Nodes: "List~BaseNode~"
        +AddNode(BaseNode)
        +UpdateOffsets()
        +ChildHasChanged(BaseNode)
        +ShouldCompensateSizeChanges: bool
        +CanHandleChildNode(BaseNode) bool
    }
    class UnionNode {
        +MemorySize: "Nodes.Max(n => n.MemorySize)"
        +ShouldCompensateSizeChanges: false
        +UpdateOffsets()
        +CanHandleChildNode(BaseNode) bool
        +Initialize()
        +Draw(DrawContext, int, int) Size
        +CalculateDrawnHeight(DrawContext) int
    }
    BaseNode <|-- BaseContainerNode
    BaseContainerNode <|-- UnionNode
```

Sources: [ReClass.NET/Nodes/UnionNode.cs:1-117]()

### MemorySize

`MemorySize` is `Nodes.Max(n => n.MemorySize)` [ReClass.NET/Nodes/UnionNode.cs:11](). If the child set is empty this throws; `Initialize()` prevents the empty case by inserting a default node.

### ShouldCompensateSizeChanges

Set to `false` [ReClass.NET/Nodes/UnionNode.cs:13](). `BaseContainerNode` uses this flag to decide whether to insert or remove padding bytes when a child changes size. For unions, no compensation is performed — children are independent overlapping views.

### UpdateOffsets

All children are assigned `Offset = 0` [ReClass.NET/Nodes/UnionNode.cs:39-45](). This is the key property that makes the union semantic work — every child reads from the same base address.

### CanHandleChildNode

Rejects `null`, `ClassNode`, and `VirtualMethodNode` [ReClass.NET/Nodes/UnionNode.cs:21-29](). All other node types are accepted, including other container nodes and `EnumNode`.

### Initialize

`Initialize()` adds one pointer-sized default node (via `CreateDefaultNodeForSize(IntPtr.Size)`) [ReClass.NET/Nodes/UnionNode.cs:34-37](). This ensures `MemorySize` never throws on an empty `Nodes` collection.

### Draw Method

`UnionNode.Draw` renders a collapsible header row followed by all children [ReClass.NET/Nodes/UnionNode.cs:47-100]():

- Header displays `"Union"` type label and a `[Nodes: N, Size: S]` info string.
- When expanded (`LevelsOpen[context.Level]` is true), each child is drawn at the same horizontal indentation `tx`, starting immediately below the header.
- Children share `innerContext.Address = context.Address + Offset` and `innerContext.Memory.Offset += Offset`, but with `ShowNodeAddress = false`.
- The union's total drawn width is `Max` over all children; total height is sum of all children plus one header line.

---

## Code Generation Integration

Both `EnumNode` and `UnionNode` are handled in the code generators.

### C++ Code Generation

**File:** [ReClass.NET/CodeGenerator/CppCodeGenerator.cs]()

| Node Type | Handling |
|---|---|
| `EnumNode` | `GetTypeDefinition` returns `enumNode.Enum.Name` [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:573-574]() — the enum name is used directly as the C++ type. |
| `UnionNode` | Emitted as an anonymous `union { ... };` block [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:464-481](). Children are recursively processed via `WriteNodes`. |

`EnumDescription` instances in the project are written before class definitions via `WriteEnum` [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:236-274](). The underlying C++ type is selected by mapping `UnderlyingTypeSize` to the configured `CppTypeMapping` integer type names (e.g., `TypeInt32` → `int32_t`).

**Example of generated C++ enum:**
```
enum class MyState : int32_t
{
    Idle = 0,
    Running = 1,
    Dead = 2
};
```

**Example of generated C++ union:**
```
union //0x0010
{
    int32_t asInt; //0x0000
    float asFloat; //0x0000
};
```

### C# Code Generation

**File:** [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs]()

| Node Type | Handling |
|---|---|
| `EnumNode` | `GetTypeDefinition` returns `(enumNode.Enum.Name, null)` [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:247](). |
| `UnionNode` | Not handled — skipped as an unhandled type [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:215-217](). |

`EnumDescription` objects are written via `WriteEnum` [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:126-164](), using C# underlying types (e.g., `int` for `FourBytes`). The `[Flags]` attribute is **not** automatically emitted even when `UseFlagsMode` is true; the rendering mode only affects in-memory display, not the generated source.

**Enum code generation pipeline:**

```mermaid
flowchart LR
    ED["EnumDescription"]
    UN["UnderlyingTypeSize"]
    CPP["CppCodeGenerator.WriteEnum()"]
    CS["CSharpCodeGenerator.WriteEnum()"]
    CPP_MAP["nodeTypeToTypeDefinitionMap[Int8Node/Int16Node/Int32Node/Int64Node]"]
    CS_MAP["nodeTypeToTypeDefinitionMap[Int8Node/Int16Node/Int32Node/Int64Node]"]
    OUT_CPP["enum class Name : int32_t { ... }"]
    OUT_CS["enum Name : int { ... }"]

    ED --> UN
    UN --> CPP --> CPP_MAP --> OUT_CPP
    UN --> CS --> CS_MAP --> OUT_CS
```

Sources: [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:236-274](), [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:126-164]()

---

## Relationship Summary

```mermaid
flowchart TD
    PROJ["ReClassNetProject\n(Enums collection)"]
    ED["EnumDescription\n(Name, Size, UseFlagsMode, Values)"]
    EN["EnumNode\n(Enum property, ChangeEnum)"]
    UN["UnionNode\n(Nodes, UpdateOffsets, MemorySize)"]
    BC["BaseContainerNode\n(ChildHasChanged, ShouldCompensateSizeChanges)"]
    CPP["CppCodeGenerator\n(WriteEnum, GetTypeDefinition)"]
    CS["CSharpCodeGenerator\n(WriteEnum, GetTypeDefinition)"]
    SEF["EnumSelectionForm\n(ChangeEnumType hotspot)"]
    EEF["EnumEditorForm\n(SetData, Name, Size, UseFlagsMode)"]

    PROJ -- "owns" --> ED
    EN -- "references" --> ED
    PROJ -- "contains node trees with" --> EN
    PROJ -- "contains node trees with" --> UN
    UN -- "extends" --> BC
    CPP -- "reads" --> ED
    CPP -- "reads" --> EN
    CPP -- "reads" --> UN
    CS -- "reads" --> ED
    CS -- "reads" --> EN
    SEF -- "sets EnumNode.Enum via ChangeEnum" --> EN
    EEF -- "calls SetData on" --> ED
```

Sources: [ReClass.NET/Nodes/EnumNode.cs](), [ReClass.NET/Nodes/UnionNode.cs](), [ReClass.NET/Forms/EnumEditorForm.cs](), [ReClass.NET/Forms/EnumSelectionForm.cs](), [ReClass.NET/CodeGenerator/CppCodeGenerator.cs](), [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/Forms/MainForm.Designer.cs](ReClass.NET/Forms/MainForm.Designer.cs)
- [ReClass.NET/Forms/MainForm.Functions.cs](ReClass.NET/Forms/MainForm.Functions.cs)
- [ReClass.NET/Forms/MainForm.cs](ReClass.NET/Forms/MainForm.cs)
- [ReClass.NET/Forms/SettingsForm.Designer.cs](ReClass.NET/Forms/SettingsForm.Designer.cs)
- [ReClass.NET/Forms/SettingsForm.cs](ReClass.NET/Forms/SettingsForm.cs)
- [ReClass.NET/Program.cs](ReClass.NET/Program.cs)
- [ReClass.NET/UI/DpiUtil.cs](ReClass.NET/UI/DpiUtil.cs)
- [ReClass.NET/UI/LinkedWindowFeatures.cs](ReClass.NET/UI/LinkedWindowFeatures.cs)
- [ReClass.NET_Tests/UI/DpiUtilTest.cs](ReClass.NET_Tests/UI/DpiUtilTest.cs)

</details>



This page provides an overview of the ReClass.NET user interface layer: the forms, controls, and supporting infrastructure that make up the application's visible surface. It covers `MainForm` as the top-level orchestrator, `MemoryViewControl` as the primary editing surface, `ProjectView` as the class/enum tree, `SettingsForm` for configuration, and the cross-window utility classes `LinkedWindowFeatures` and `DpiUtil`.

For startup sequencing and the `Program` class, see page [4.1](#4.1). For `MainForm` internals and menu handlers in depth, see page [4.2](#4.2). For `MemoryViewControl`'s rendering pipeline and HotSpot system, see page [4.3](#4.3). For the memory scanner UI, see page [4.4](#4.4). For enum management dialogs, see page [4.5](#4.5).

---

## Application Layout

`MainForm` is the root Windows Form. It owns two child panels inside a `SplitContainer`:

- **Left panel** — `ProjectView` control, showing the class and enum tree for the current project.
- **Right panel** — `MemoryViewControl`, the scrollable, rendered view of a selected `ClassNode`'s memory fields.

Above these panels sit a `MenuStrip` and a `ToolStrip`. Below them is a `StatusStrip` with two labels: `processInfoToolStripStatusLabel` (current attached process) and `infoToolStripStatusLabel` (async task status such as symbol loading progress).

**Figure: MainForm Layout**

```mermaid
graph TD
    MF["MainForm (IconForm)"]
    MS["mainMenuStrip (MenuStrip)"]
    TS["toolStrip (ToolStrip)"]
    SC["splitContainer (SplitContainer)"]
    PV["projectView (ProjectView)"]
    MVC["memoryViewControl (MemoryViewControl)"]
    SS["statusStrip (StatusStrip)"]
    P1["processInfoToolStripStatusLabel"]
    P2["infoToolStripStatusLabel"]

    MF --> MS
    MF --> TS
    MF --> SC
    MF --> SS
    SC --> PV
    SC --> MVC
    SS --> P1
    SS --> P2
```

Sources: [ReClass.NET/Forms/MainForm.Designer.cs:192-210](), [ReClass.NET/Forms/MainForm.Designer.cs:129-131]()

---

## Key Forms

The following table catalogs all modal and modeless forms in the application, along with the code location where they are instantiated from `MainForm`.

| Form Class | Type | Purpose | Opened from |
|---|---|---|---|
| `SettingsForm` | Modal | Application settings (display, colors, C++ type names) | `settingsToolStripMenuItem_Click` |
| `ProcessBrowserForm` | Modal | Browse and select a running process | `attachToProcessToolStripSplitButton_ButtonClick` |
| `ScannerForm` | Modeless | Memory scanner | `memorySearcherToolStripMenuItem_Click` |
| `ProcessInfoForm` | Modeless | Raw memory viewer for a process | `memoryViewerToolStripMenuItem_Click` |
| `NamedAddressesForm` | Modeless | Named address management | `namedAddressesToolStripMenuItem_Click` |
| `CodeForm` | Modeless | C++ / C# code generation output | `ShowCodeGeneratorForm` |
| `PluginForm` | Modal | Plugin manager | `pluginsToolStripButton_Click` |
| `ClassSelectionForm` | Modal | Choose a `ClassNode` from the project | `memoryViewControl_ChangeClassTypeClick` |
| `EnumSelectionForm` | Modal | Choose an `EnumDescription` | `memoryViewControl_ChangeEnumTypeClick` |
| `EnumListForm` / `EnumEditorForm` | Modal | Edit enum definitions | `editEnumsToolStripMenuItem_Click` |
| `InputBytesForm` | Modal | Enter a byte count for add/insert operations | `AskAddOrInsertBytes` |
| `AboutForm` | Modal | Application about dialog | `aboutToolStripMenuItem_Click` |

Sources: [ReClass.NET/Forms/MainForm.cs:323-427](), [ReClass.NET/Forms/MainForm.Functions.cs:24-45]()

---

## Component Relationships

**Figure: MainForm and its principal collaborators**

```mermaid
graph LR
    Program["Program (static)"]
    RemoteProcess["RemoteProcess"]
    Settings["Settings"]
    MainForm["MainForm"]
    ProjectView["ProjectView"]
    MVC["MemoryViewControl"]
    PluginManager["PluginManager"]
    RCProject["ReClassNetProject"]
    LinkedWF["LinkedWindowFeatures (static)"]
    GlobalWM["GlobalWindowManager (static)"]

    Program --> RemoteProcess
    Program --> Settings
    Program --> MainForm
    MainForm --> ProjectView
    MainForm --> MVC
    MainForm --> PluginManager
    MainForm --> RCProject
    MainForm --> LinkedWF
    MainForm --> GlobalWM
    LinkedWF --> Program
```

Sources: [ReClass.NET/Forms/MainForm.cs:28-98](), [ReClass.NET/Program.cs:19-100](), [ReClass.NET/UI/LinkedWindowFeatures.cs:1-133]()

---

## MainForm as Orchestrator

`MainForm` acts as the central coordinator for all UI activity. It does not directly read memory or mutate nodes — instead it delegates to the appropriate subsystems and wires events together.

### Key Properties

| Property | Type | Role |
|---|---|---|
| `CurrentProject` | `ReClassNetProject` | The active project; classes and enums come from here |
| `CurrentClassNode` | `ClassNode` | The class whose fields are rendered in `MemoryViewControl` |
| `ProjectView` | `ProjectView` | Exposes the left-panel tree control to external callers |
| `MainMenu` | `MenuStrip` | Exposes the menu bar so plugins can add items |

Sources: [ReClass.NET/Forms/MainForm.cs:33-60]()

### Process Update Timer

A `System.Windows.Forms.Timer` named `processUpdateTimer` fires every 5000 ms. Its tick handler calls `Program.RemoteProcess.UpdateProcessInformationsAsync()` to refresh module and section data, but only if the previous task has completed.

Sources: [ReClass.NET/Forms/MainForm.Designer.cs:186-188](), [ReClass.NET/Forms/MainForm.cs:786-794]()

### SetProject

`SetProject(ReClassNetProject)` wires event handlers so that when `ClassNode.ClassCreated` fires, the new class is added to `currentProject`. It also populates `ProjectView` with all existing classes and enums, and sets `CurrentClassNode` to the first class in the project.

Sources: [ReClass.NET/Forms/MainForm.Functions.cs:76-116]()

### AttachToProcess

`AttachToProcess(ProcessInfo)` calls `RemoteProcess.Close()`, then `RemoteProcess.Open(info)`, and immediately calls `UpdateProcessInformations()` synchronously. The process name is saved to `Program.Settings.LastProcess` for the re-attach shortcut.

Sources: [ReClass.NET/Forms/MainForm.Functions.cs:62-72]()

### ReplaceSelectedNodesWithType

`ReplaceSelectedNodesWithType(Type)` is the entry point for the toolbar node-type buttons. It groups selected `HotSpot`s by their parent container and by contiguous offset ranges, then replaces each with a new instance of the requested type using `BaseContainerNode.ReplaceChildNode`.

Sources: [ReClass.NET/Forms/MainForm.Functions.cs:283-344]()

---

## General Interaction Model

**Figure: User action flow from toolbar click to MemoryViewControl update**

```mermaid
sequenceDiagram
    participant User
    participant ToolStrip
    participant MainForm
    participant MemoryViewControl
    participant BaseContainerNode

    User->>ToolStrip: "Click node type button"
    ToolStrip->>MainForm: "ReplaceSelectedNodesWithType(type)"
    MainForm->>MemoryViewControl: "GetSelectedNodes()"
    MemoryViewControl-->>MainForm: "List<SelectedNodeInfo>"
    MainForm->>BaseContainerNode: "ReplaceChildNode(oldNode, newNode)"
    MainForm->>MemoryViewControl: "ClearSelection() / SetSelectedNodes()"
    MemoryViewControl->>MemoryViewControl: "Invalidate()"
```

Sources: [ReClass.NET/Forms/MainForm.Functions.cs:283-344](), [ReClass.NET/Forms/MainForm.cs:786-794]()

### Node Context Menu

Right-clicking in `MemoryViewControl` opens `selectedNodeContextMenuStrip`. Its `Opening` handler (`selectedNodeContextMenuStrip_Opening`) evaluates the current selection and enables or disables menu items based on node type. Key conditions:

- `addBytesToolStripMenuItem` — enabled when the node has a parent container, or is itself a container.
- `changeTypeToolStripMenuItem` — enabled when at least one non-`ClassNode` is selected.
- `createClassFromNodesToolStripMenuItem` — enabled when selected nodes are non-class and share a `ClassNode` parent.
- `searchForEqualValuesToolStripMenuItem` — enabled only for a single selected node of a numeric or text type.
- `pasteNodesToolStripMenuItem` — enabled for a single selection and when `ReClassClipboard.ContainsNodes` is true.

Sources: [ReClass.NET/Forms/MainForm.cs:467-519]()

### DrawContext Handoff

When `MemoryViewControl` needs to render, it raises `DrawContextRequested`. `MainForm` handles this event (`memoryViewControl_DrawContextRequested`) by:

1. Computing `classNode.MemorySize` and sizing `memoryViewBuffer` accordingly.
2. Parsing `classNode.AddressFormula` via `Program.RemoteProcess.ParseAddress`.
3. Calling `memoryViewBuffer.UpdateFrom(process, address)` to fill the buffer from live process memory.
4. Populating `DrawContextRequestEventArgs` with `Settings`, `IconProvider`, `Process`, `Memory`, `Node`, and `BaseAddress`.

Sources: [ReClass.NET/Forms/MainForm.cs:1026-1053]()

---

## ProjectView Integration

`ProjectView` is the tree control in the left panel. It displays `ClassNode` and `EnumDescription` entries from the current project. When the user selects a class, `SelectionChanged` fires and `MainForm.classesView_ClassSelected` sets `CurrentClassNode`, which resets `MemoryViewControl` and triggers a redraw.

Project context menus on the class list and individual classes are separate strips:

- `projectClassesContextMenuStrip` — right-click on the classes section header: hierarchy view toggle, expand/collapse all, add new class.
- `projectClassContextMenuStrip` — right-click on an individual class: delete, remove unused, show C++ code.
- `projectEnumsContextMenuStrip` / `projectEnumContextMenuStrip` — similar patterns for enums.

Sources: [ReClass.NET/Forms/MainForm.cs:796-799](), [ReClass.NET/Forms/MainForm.Designer.cs:199-358]()

---

## SettingsForm

`SettingsForm` is a tabbed modal dialog bound directly to `Program.Settings` and `CurrentProject.TypeMapping` via `DataBindings`.

| Tab | Backing Object | Key Settings |
|---|---|---|
| **General** | `Settings` | `StayOnTop`, `ShowNodeAddress`, `ShowNodeOffset`, `ShowNodeText`, `HighlightChangedValues`, comment toggles (`ShowCommentFloat`, `ShowCommentInteger`, etc.), `RunAsAdmin`, `RandomizeWindowTitle` |
| **Colors** | `Settings` | `BackgroundColor`, per-element colors (`SelectedColor`, `HiddenColor`, `AddressColor`, `OffsetColor`, `HexColor`, `TypeColor`, `NameColor`, `ValueColor`, etc.) |
| **C++ Types** | `CppTypeMapping` | Type name strings for `TypeBool`, `TypeInt8`…`TypeInt64`, `TypeFloat`, `TypeDouble`, vector/matrix types, text types, `TypeFunctionPtr` |

All bindings use `DataSourceUpdateMode.OnPropertyChanged` so changes apply immediately without a separate "OK" button. The `StayOnTop` checkbox additionally updates `TopMost` on all tracked windows via `GlobalWindowManager`.

Sources: [ReClass.NET/Forms/SettingsForm.cs:80-155]()

---

## DpiUtil

`DpiUtil` is a static utility class in `ReClassNET.UI` that handles high-DPI scaling. It is called during `Program.Main` before any forms are created.

| Method | Purpose |
|---|---|
| `ConfigureProcess()` | Calls `NativeMethods.SetProcessDpiAwareness()` to set the process DPI awareness mode |
| `TrySetDpiFromCurrentDesktop()` | Creates a temporary `Graphics` context to read the current desktop DPI and calls `SetDpi` |
| `SetDpi(int x, int y)` | Stores DPI values and computes `scaleX`/`scaleY` as ratios against the default 96 DPI |
| `ScaleIntX(int)` / `ScaleIntY(int)` | Multiply an integer pixel value by the horizontal/vertical scale factor |
| `ScaleImage(Image)` | Returns a scaled `Bitmap`; returns the original if no scaling is needed; uses `NearestNeighbor` for integer multiples and `HighQualityBicubic` otherwise |

The monospace font used throughout the memory view is created at startup using `DpiUtil.ScaleIntX(13)` for the font size and `ScaleIntX(8)` / `ScaleIntY(16)` for the character cell dimensions.

Sources: [ReClass.NET/UI/DpiUtil.cs:1-134](), [ReClass.NET/Program.cs:54-59]()

---

## LinkedWindowFeatures

`LinkedWindowFeatures` is a static helper that coordinates actions spanning multiple windows without tightly coupling the involved forms.

| Method | Purpose |
|---|---|
| `CreateClassAtAddress(IntPtr, bool)` | Creates a new `ClassNode` at the given address, optionally adds default bytes, and selects it in `ProjectView` |
| `CreateDefaultClass()` | Calls `CreateClassAtAddress` using the start of the main module (or `ClassNode.DefaultAddress` if no process is attached) |
| `SetCurrentClassAddress(IntPtr)` | Updates `AddressFormula` on the currently selected class in `ProjectView` |
| `FindWhatInteractsWithAddress(IntPtr, int, bool)` | Attaches the debugger (prompting the user if needed) and starts a hardware breakpoint watch for reads or writes |
| `StartMemoryScan(IScanComparer)` | Finds or creates a `ScannerForm`, maps the comparer type to a `ScanValueType`, and calls `ExcuteScan` |

Sources: [ReClass.NET/UI/LinkedWindowFeatures.cs:1-133]()

---

## GlobalWindowManager

`GlobalWindowManager` (referenced but not shown in the provided files) maintains a list of all open `Form` instances. `MainForm` and `SettingsForm` register and unregister themselves in `OnLoad` / `OnFormClosed`. The `StayOnTop` checkbox in `SettingsForm` iterates over `GlobalWindowManager.Windows` to apply `TopMost` globally.

Sources: [ReClass.NET/Forms/MainForm.cs:104-146](), [ReClass.NET/Forms/SettingsForm.cs:57-68](), [ReClass.NET/Forms/SettingsForm.cs:90-93]()

---

## Subpages

| Page | Coverage |
|---|---|
| [4.1 — Application Startup and Settings](#4.1) | `Program.Main` sequence, `DpiUtil`, `SettingsForm` property binding detail |
| [4.2 — Main Window](#4.2) | `MainForm` menu/toolbar handlers, `SetProject`, `AttachToProcess`, `ReplaceSelectedNodesWithType` in full |
| [4.3 — Memory View Control](#4.3) | `MemoryViewControl` rendering pipeline, HotSpot lifecycle, `HotSpotTextBox`, `NodeTypesBuilder`, `ClassNodeView` |
| [4.4 — Memory Scanner UI](#4.4) | `ScannerForm`, `InputCorrelatorForm`, scan result display |
| [4.5 — Enum Management UI](#4.5) | `EnumEditorForm`, `EnumSelectionForm` |

---

# Page: Application Startup and Settings

# Application Startup and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/Forms/SettingsForm.Designer.cs](ReClass.NET/Forms/SettingsForm.Designer.cs)
- [ReClass.NET/Forms/SettingsForm.cs](ReClass.NET/Forms/SettingsForm.cs)
- [ReClass.NET/Program.cs](ReClass.NET/Program.cs)
- [ReClass.NET/UI/DpiUtil.cs](ReClass.NET/UI/DpiUtil.cs)
- [ReClass.NET_Tests/UI/DpiUtilTest.cs](ReClass.NET_Tests/UI/DpiUtilTest.cs)

</details>



This page covers the application entry point (`Program.Main`), the global properties exposed by the `Program` class, the DPI scaling utilities (`DpiUtil`), the settings persistence mechanism (`SettingsSerializer`/`Settings`), and the settings editor UI (`SettingsForm`).

For details on `MainForm` itself (opened at the end of startup), see [4.2](#4.2). For `RemoteProcess` construction and lifecycle, see [2.1](#2.1). For `CoreFunctionsManager`, see [2.2](#2.2). For `CppTypeMapping` (configured in the Type Definitions tab), see [7.1](#7.1).

---

## Startup Sequence

The application entry point is `Program.Main` in [ReClass.NET/Program.cs:38-100]().

**Startup diagram — `Program.Main` execution flow:**

```mermaid
flowchart TD
    A["Program.Main(args)"] --> B["DesignMode = false"]
    B --> C["CommandLineArgs = new CommandLineArgs(args)"]
    C --> D["DpiUtil.ConfigureProcess()"]
    D --> E["DpiUtil.TrySetDpiFromCurrentDesktop()"]
    E --> F["MonoSpaceFont = new FontEx\n(Courier New, scaled)"]
    F --> G["NativeMethods.EnableDebugPrivileges()"]
    G --> H["Application.EnableVisualStyles()"]
    H --> I["CultureInfo.DefaultThreadCurrentCulture\n= InvariantCulture"]
    I --> J["Settings = SettingsSerializer.Load()"]
    J --> K["Logger = new GuiLogger()"]
    K --> L{"Non-Unix AND\nSettings.RunAsAdmin AND\nnot Administrator?"}
    L -->|"Yes"| M["WinUtil.RunElevated(...)\nreturn"]
    L -->|"No"| N["new CoreFunctionsManager()"]
    N --> O["RemoteProcess = new RemoteProcess(coreFunctions)"]
    O --> P["MainForm = new MainForm()"]
    P --> Q["Application.Run(MainForm)"]
    Q --> R["RemoteProcess.Dispose()"]
    R --> S["SettingsSerializer.Save(Settings)"]
```

Sources: [ReClass.NET/Program.cs:38-100]()

**Key details:**

- DPI setup is done before any UI or font creation, so all subsequent `DpiUtil.ScaleIntX/Y` calls use the correct scale factor.
- `NativeMethods.EnableDebugPrivileges()` attempts to acquire `SeDebugPrivilege`, which is required for attaching to protected processes.
- `CultureInfo.DefaultThreadCurrentCulture = CultureInfo.InvariantCulture` ensures consistent number formatting throughout the application (critical for parsing memory addresses and float values).
- `SettingsSerializer.Load()` is called before the UI is created; `SettingsSerializer.Save(Settings)` is called after the message loop exits, persisting any changes made during the session.
- In non-DEBUG builds, the `CoreFunctionsManager`/`RemoteProcess`/`MainForm` block is wrapped in a try-catch that calls `Program.ShowException(ex)` on unhandled exceptions [ReClass.NET/Program.cs:77-97]().

---

## Global `Program` Properties

The `Program` class acts as a static service locator for the application's top-level singletons. These properties are accessible from anywhere in the codebase.

| Property | Type | Set in | Purpose |
|---|---|---|---|
| `CommandLineArgs` | `CommandLineArgs` | `Main` | Parsed command-line arguments |
| `Settings` | `Settings` | `Main` via `SettingsSerializer.Load()` | All user-configurable settings |
| `Logger` | `ILogger` | `Main` | Logging interface (UI-backed via `GuiLogger`) |
| `GlobalRandom` | `Random` | Static initializer | Shared random instance |
| `RemoteProcess` | `RemoteProcess` | `Main` | The attached target process abstraction |
| `CoreFunctions` | `CoreFunctionsManager` | Derived from `RemoteProcess` | Native plugin function manager |
| `MainForm` | `MainForm` | `Main` | The application's main window |
| `DesignMode` | `bool` | `Main` (set to `false`) | False at runtime; used to guard designer-only code paths |
| `MonoSpaceFont` | `FontEx` | `Main` | Scaled monospace font used by the memory view |

Sources: [ReClass.NET/Program.cs:17-36]()

The `DesignMode` flag starts as `true` (its static default) and is set to `false` at the very beginning of `Main`. Since the Visual Studio WinForms designer never calls `Main`, node drawing code can check `Program.DesignMode` to skip operations that would fail at design time.

---

## `DpiUtil`

`DpiUtil` is a static class in [ReClass.NET/UI/DpiUtil.cs]() that handles DPI awareness and coordinate/image scaling. It is called early in startup before any UI is created.

**`DpiUtil` method map:**

```mermaid
flowchart LR
    subgraph "DpiUtil (static)"
        CP["ConfigureProcess()\nCalls NativeMethods.SetProcessDpiAwareness()"]
        TSD["TrySetDpiFromCurrentDesktop()\nReads DpiX/DpiY from\nGraphics.FromHwnd(IntPtr.Zero)"]
        SD["SetDpi(x, y)\nUpdates dpiX, dpiY,\nscaleX, scaleY"]
        SIX["ScaleIntX(i)\nreturns Round(i * scaleX)"]
        SIY["ScaleIntY(i)\nreturns Round(i * scaleY)"]
        SI["ScaleImage(sourceImage)\nReturns original if no scaling needed\notherwise returns new Bitmap"]
    end

    CP --> SD
    TSD --> SD
```

Sources: [ReClass.NET/UI/DpiUtil.cs:1-134]()

| Member | Description |
|---|---|
| `DefalutDpi` | Constant `96` — the baseline DPI |
| `ConfigureProcess()` | Calls `NativeMethods.SetProcessDpiAwareness()` so the OS does not virtualize DPI |
| `TrySetDpiFromCurrentDesktop()` | Reads the actual desktop DPI via a `Graphics` object and calls `SetDpi` |
| `SetDpi(x, y)` | Updates private `dpiX`, `dpiY`, `scaleX`, `scaleY` fields |
| `ScaleIntX(i)` | Returns `Round(i * scaleX)` — for horizontal pixel values |
| `ScaleIntY(i)` | Returns `Round(i * scaleY)` — for vertical pixel values |
| `ScaleImage(sourceImage)` | Returns the original image if scale is 1:1; otherwise produces a new `Bitmap` using `HighQualityBicubic` or `NearestNeighbor` interpolation (for integer multiples) |

The `MonoSpaceFont` in `Program` uses both `ScaleIntX(13)` for the pixel size and `ScaleIntX(8)` / `ScaleIntY(16)` for its stored cell width/height, ensuring text in the memory view is correctly measured at any DPI [ReClass.NET/Program.cs:54-59]().

---

## Settings

The `Settings` class stores all runtime-configurable options. It is loaded once at startup via `SettingsSerializer.Load()` and saved once on exit via `SettingsSerializer.Save(Settings)`. The `SettingsForm` binds directly to this object using `DataSourceUpdateMode.OnPropertyChanged`, so changes take effect immediately while the dialog is open.

The settings are grouped into three categories, mirroring the three tabs of `SettingsForm`:

**Settings categories:**

```mermaid
flowchart TD
    subgraph "Settings object"
        direction TB
        G["General / Display"]
        C["Colors"]
        T["C++ Type Definitions\n(via CppTypeMapping)"]
    end

    G --> g1["StayOnTop"]
    G --> g2["ShowNodeAddress"]
    G --> g3["ShowNodeOffset"]
    G --> g4["ShowNodeText"]
    G --> g5["HighlightChangedValues"]
    G --> g6["RunAsAdmin"]
    G --> g7["RandomizeWindowTitle"]
    G --> g8["ShowCommentFloat / Integer /\nPointer / Rtti / Symbol /\nString / PluginInfo"]

    C --> c1["BackgroundColor"]
    C --> c2["SelectedColor, HiddenColor"]
    C --> c3["AddressColor, OffsetColor"]
    C --> c4["HexColor, TypeColor"]
    C --> c5["NameColor, ValueColor"]
    C --> c6["IndexColor, VTableColor"]
    C --> c7["CommentColor, TextColor, PluginColor"]

    T --> t1["TypeBool, TypeInt8..Int64"]
    T --> t2["TypeUInt8..UInt64"]
    T --> t3["TypeNInt, TypeNUInt"]
    T --> t4["TypeFloat, TypeDouble"]
    T --> t5["TypeVector2/3/4"]
    T --> t6["TypeMatrix3x3/3x4/4x4"]
    T --> t7["TypeUtf8Text, TypeUtf16Text, TypeUtf32Text"]
    T --> t8["TypeFunctionPtr"]
```

Sources: [ReClass.NET/Forms/SettingsForm.cs:90-155]()

---

## `SettingsForm`

`SettingsForm` is an `IconForm` subclass declared in [ReClass.NET/Forms/SettingsForm.cs](). It is constructed with a `Settings` instance and a `CppTypeMapping` instance and uses Windows Forms data binding to connect UI controls directly to those objects.

**Construction signature:**

```
SettingsForm(Settings settings, CppTypeMapping typeMapping)
```

### Tabs

| Tab | Tab page field | Content |
|---|---|---|
| **General** | `generalSettingsTabPage` | Display options, comment visibility toggles, Run as Admin, file association (Windows only) |
| **Colors** | `colorsSettingTabPage` | Per-element color pickers using `ColorBox` controls |
| **Type Definitions** | `typeDefinitionsSettingsTabPage` | Editable C++ type name strings from `CppTypeMapping` |

The tab control is exposed via the public property `SettingsTabControl` so external code (e.g., plugins) can programmatically navigate to a specific tab.

### Data Binding Pattern

All control-to-model connections use the private static helper `SetBinding` [ReClass.NET/Forms/SettingsForm.cs:80-88]():

```
SetBinding(control, propertyName, dataSource, dataMember)
```

This calls `control.DataBindings.Add(...)` with `DataSourceUpdateMode.OnPropertyChanged`, meaning the model object is updated immediately on every keystroke or toggle, without requiring a Save button. The three `Set*Bindings` methods apply this pattern in bulk:

- `SetGeneralBindings()` — binds checkboxes to `Settings` properties [ReClass.NET/Forms/SettingsForm.cs:90-109]()
- `SetColorBindings()` — binds `ColorBox` controls to color properties on `Settings` [ReClass.NET/Forms/SettingsForm.cs:111-128]()
- `SetTypeDefinitionBindings()` — binds `TextBox` controls to string properties on `CppTypeMapping` [ReClass.NET/Forms/SettingsForm.cs:130-155]()

**SettingsForm binding flow:**

```mermaid
flowchart LR
    SF["SettingsForm"] -->|"SetGeneralBindings()"| SB["SetBinding(control, prop,\nsettings, dataMember)"]
    SF -->|"SetColorBindings()"| SB
    SF -->|"SetTypeDefinitionBindings()"| SB2["SetBinding(control, prop,\ntypeMapping, dataMember)"]

    SB -->|"DataBindings.Add\nOnPropertyChanged"| S["Settings"]
    SB2 -->|"DataBindings.Add\nOnPropertyChanged"| CM["CppTypeMapping"]

    S -->|"read at startup"| SS["SettingsSerializer.Load()"]
    S -->|"written on exit"| SS2["SettingsSerializer.Save()"]
```

Sources: [ReClass.NET/Forms/SettingsForm.cs:80-155]()

### Platform-Specific Behavior

- On Unix (`NativeMethods.IsUnix()` returns `true`), `fileAssociationGroupBox` and `runAsAdminCheckBox` are disabled [ReClass.NET/Forms/SettingsForm.cs:44-53]().
- On Windows, `NativeMethodsWindows.SetButtonShield` decorates the file association buttons with the UAC shield icon, indicating they launch an elevated process via `WinUtil.RunElevated` [ReClass.NET/Forms/SettingsForm.cs:51-53]().

### File Association

The **Create Association** and **Remove Association** buttons invoke `WinUtil.RunElevated` with the launcher executable path and `Constants.CommandLineOptions.FileExtRegister` / `FileExtUnregister` flags [ReClass.NET/Forms/SettingsForm.cs:70-78](). The actual registry work is handled by the `ReClass.NET_Launcher` project (see [1.1](#1.1)).

---

## Startup Privilege Elevation

If `Settings.RunAsAdmin` is `true`, the process is not running on Unix, and the current user is not already an administrator, `Program.Main` calls `WinUtil.RunElevated` and returns immediately [ReClass.NET/Program.cs:71-75](). This restarts the application with a UAC elevation prompt. The user must toggle `RunAsAdmin` in settings and restart to apply the change.

---

## Exception Handling

In release builds, unhandled exceptions thrown during the main application block are caught and passed to `Program.ShowException(ex)` [ReClass.NET/Program.cs:77-97](). This method uses `ExceptionMessageBox` (from `Microsoft.SqlServer.MessageBox`) to display a detailed dialog with the full exception chain and a link to `Constants.HelpUrl`.

Sources: [ReClass.NET/Program.cs:102-115]()

---

# Page: Main Window

# Main Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/Forms/MainForm.Designer.cs](ReClass.NET/Forms/MainForm.Designer.cs)
- [ReClass.NET/Forms/MainForm.Functions.cs](ReClass.NET/Forms/MainForm.Functions.cs)
- [ReClass.NET/Forms/MainForm.cs](ReClass.NET/Forms/MainForm.cs)
- [ReClass.NET/UI/LinkedWindowFeatures.cs](ReClass.NET/UI/LinkedWindowFeatures.cs)

</details>



`MainForm` is the application's root window and primary orchestrator. It owns the active `ReClassNetProject`, coordinates the `MemoryViewControl` and `ProjectView` panels, manages plugin loading, and dispatches all menu and toolbar actions. This page covers the `MainForm` class in detail.

- For the `MemoryViewControl` rendering pipeline and HotSpot interaction, see [4.3](#4.3).
- For application startup and `Settings`, see [4.1](#4.1).
- For `ReClassNetProject` structure, see [5.1](#5.1).
- For `LinkedWindowFeatures` interactions with the scanner and debugger, see [4.4](#4.4) and [6](#6).

---

## Layout and Key Properties

`MainForm` is a partial class split across three files:

| File | Purpose |
|---|---|
| `ReClass.NET/Forms/MainForm.cs` | Event handlers, core logic, draw context |
| `ReClass.NET/Forms/MainForm.Functions.cs` | `SetProject`, `AttachToProcess`, `ReplaceSelectedNodesWithType`, node editing helpers |
| `ReClass.NET/Forms/MainForm.Designer.cs` | Designer-generated control initialization |

### Public Surface

| Member | Type | Description |
|---|---|---|
| `CurrentProject` | `ReClassNetProject` | The active project. Read-only; set via `SetProject`. |
| `CurrentClassNode` | `ClassNode` | The class currently rendered in `MemoryViewControl`. Setting it updates `projectView.SelectedClass` and resets the control. |
| `ProjectView` | `ProjectView` | The left-panel class/enum tree control. Exposed for `LinkedWindowFeatures`. |
| `MainMenu` | `MenuStrip` | Exposed for plugin menu injection via `DefaultPluginHost`. |

**Window layout** (from designer):

**Main Window Layout**

```mermaid
graph TD
    MainForm["MainForm (IconForm)"]
    MainForm --> mainMenuStrip["mainMenuStrip (MenuStrip)"]
    MainForm --> toolStrip["toolStrip (ToolStrip)"]
    MainForm --> splitContainer["splitContainer (SplitContainer)"]
    MainForm --> statusStrip["statusStrip (StatusStrip)"]

    splitContainer --> Panel1["Panel1 (fixed width)"]
    splitContainer --> Panel2["Panel2 (fill)"]

    Panel1 --> projectView["projectView (ProjectView)"]
    Panel2 --> memoryViewControl["memoryViewControl (MemoryViewControl)"]

    statusStrip --> processInfoToolStripStatusLabel["processInfoToolStripStatusLabel"]
    statusStrip --> infoToolStripStatusLabel["infoToolStripStatusLabel (symbol load progress)"]
```

Sources: [ReClass.NET/Forms/MainForm.Designer.cs:192-210]()

---

## Constructor and OnLoad

**Construction sequence** (`MainForm()` [ReClass.NET/Forms/MainForm.cs:72-98]()):

1. `InitializeComponent()` — builds all controls.
2. `UpdateWindowTitle()` — sets title to `Constants.ApplicationName (Platform)`, optionally randomized.
3. Subscribes to `Program.RemoteProcess.ProcessAttached` to update `processInfoToolStripStatusLabel` and the window title.
4. Subscribes to `Program.RemoteProcess.ProcessClosed` to reset the status label and title.
5. Creates `PluginManager` with a `DefaultPluginHost(this, Program.RemoteProcess, Program.Logger)`.

**`OnLoad` sequence** (`OnLoad` [ReClass.NET/Forms/MainForm.cs:100-138]()):

```mermaid
flowchart TD
    A["OnLoad"] --> B["GlobalWindowManager.AddWindow(this)"]
    B --> C["pluginManager.LoadAllPlugins(PluginsFolder)"]
    C --> D["NodeTypesBuilder.CreateToolStripButtons → toolStrip"]
    D --> E["NodeTypesBuilder.CreateToolStripMenuItems → changeTypeToolStripMenuItem"]
    E --> F{"CommandLineArgs.FileName set?"}
    F -- yes --> G["LoadProjectFromPath(fileName)"]
    F -- no --> H["SetProject(new ReClassNetProject())"]
    H --> I["LinkedWindowFeatures.CreateDefaultClass()"]
    G --> J{"--attach-to set?"}
    I --> J
    J -- yes --> K["AttachToProcess(name)"]
    J -- no --> L["Done"]
    K --> L
```

Sources: [ReClass.NET/Forms/MainForm.cs:100-138]()

---

## SetProject

`SetProject(ReClassNetProject newProject)` [ReClass.NET/Forms/MainForm.Functions.cs:76-116]() replaces the active project and rewires all event subscriptions.

**Steps:**
1. If `currentProject != null`, unsubscribes `ClassNode.ClassCreated` from the old project's `AddClass`.
2. Assigns `currentProject = newProject`.
3. Subscribes `newProject.ClassAdded` → `projectView.AddClass` + name/node change handlers for `projectView.UpdateClassNode`.
4. Subscribes `newProject.ClassRemoved` → `projectView.RemoveClass` + removes change handlers.
5. Subscribes `newProject.EnumAdded` → `projectView.AddEnum`.
6. Re-subscribes `ClassNode.ClassCreated` to `currentProject.AddClass` so new classes are automatically registered.
7. Clears and repopulates `projectView` from `currentProject.Enums` and `currentProject.Classes`.
8. Sets `CurrentClassNode` to the first class, if any.

**Event wiring diagram:**

**SetProject Event Wiring**

```mermaid
flowchart LR
    ClassNode_ClassCreated["ClassNode.ClassCreated (static event)"]
    ClassNode_ClassCreated -->|"+="| newProject_AddClass["newProject.AddClass()"]

    newProject_ClassAdded["newProject.ClassAdded"]
    newProject_ClassAdded -->|callback| projectView_AddClass["projectView.AddClass(c)"]
    newProject_ClassAdded -->|callback| c_NodesChanged["c.NodesChanged += UpdateClassNodes"]
    newProject_ClassAdded -->|callback| c_NameChanged["c.NameChanged += UpdateClassNodes"]

    newProject_ClassRemoved["newProject.ClassRemoved"]
    newProject_ClassRemoved -->|callback| projectView_RemoveClass["projectView.RemoveClass(c)"]
    newProject_ClassRemoved -->|callback| unsubscribe["c.NodesChanged -= UpdateClassNodes"]

    newProject_EnumAdded["newProject.EnumAdded"]
    newProject_EnumAdded -->|callback| projectView_AddEnum["projectView.AddEnum(e)"]
```

Sources: [ReClass.NET/Forms/MainForm.Functions.cs:76-116]()

---

## Attaching to a Process

Two overloads of `AttachToProcess` exist:

| Overload | Source |
|---|---|
| `AttachToProcess(string processName)` | [ReClass.NET/Forms/MainForm.Functions.cs:47-60]() |
| `AttachToProcess(ProcessInfo info)` | [ReClass.NET/Forms/MainForm.Functions.cs:62-72]() |

The string overload looks up `processName` in `Program.CoreFunctions.EnumerateProcesses()` (case-insensitive). If not found, it shows an error dialog and clears `Program.Settings.LastProcess`.

The `ProcessInfo` overload:
1. Calls `Program.RemoteProcess.Close()` to release any existing handle.
2. Calls `Program.RemoteProcess.Open(info)`.
3. Calls `Program.RemoteProcess.UpdateProcessInformations()`.
4. Stores `info.Name` to `Program.Settings.LastProcess`.

The toolbar's `attachToProcessToolStripSplitButton` has two behaviors:
- **Button click** → opens `ProcessBrowserForm`. On OK, calls `AttachToProcess(ProcessInfo)`. If `LoadSymbols` is checked, also calls `LoadAllSymbolsForCurrentProcess()`.
- **Drop-down opening** → enumerates all running processes via `Program.CoreFunctions.EnumerateProcesses()` and builds menu items dynamically. Items are cleared on `DropDownClosed`.

Sources: [ReClass.NET/Forms/MainForm.cs:433-465](), [ReClass.NET/Forms/MainForm.Functions.cs:47-72]()

---

## Process Update Timer

A `processUpdateTimer` fires every 5000 ms ([ReClass.NET/Forms/MainForm.Designer.cs:185-188]()). Its tick handler [ReClass.NET/Forms/MainForm.cs:786-794]() checks whether a previous `updateProcessInformationsTask` is still running; if not, it starts a new one via `Program.RemoteProcess.UpdateProcessInformationsAsync()`. This keeps module and section information current for pointer resolution and memory display.

---

## Node Editing Operations

### AddBytesToClass / InsertBytesInClass

Both methods [ReClass.NET/Forms/MainForm.Functions.cs:147-179]() operate on the first selected node from `memoryViewControl.GetSelectedNodes()`:

- `AddBytesToClass(int bytes)` — resolves the container (either the node itself if it is a `BaseContainerNode`, or its parent) and calls `AddBytes(bytes)`.
- `InsertBytesInClass(int bytes)` — calls `InsertBytes(node, bytes)` on the parent container, inserting before the selected node.

Both call `Invalidate()` afterward to trigger a repaint. A dialog variant (`AskAddOrInsertBytes`) opens `InputBytesForm` to let the user type an arbitrary byte count.

### ReplaceSelectedNodesWithType

`ReplaceSelectedNodesWithType(Type type)` [ReClass.NET/Forms/MainForm.Functions.cs:283-344]() replaces selected nodes with instances of `type`.

**Algorithm:**
1. Exclude `ClassNode` selections.
2. Group remaining selections by their parent `BaseContainerNode`.
3. Within each container, partition selections into contiguous runs (nodes adjacent by offset).
4. For each run, dequeue nodes and call `container.ReplaceChildNode(selected.Node, node, ref createdNodes)`.
5. If more than one node was selected, enqueue any newly created filler nodes so the entire offset range is replaced.
6. Wrap all replacements within `container.BeginUpdate()` / `container.EndUpdate()`.
7. Update the selection to the new nodes.

### Clipboard Operations

| Method | Behavior |
|---|---|
| `CopySelectedNodesToClipboard()` | Calls `ReClassClipboard.Copy(selectedNodes, logger)` |
| `PasteNodeFromClipboardToSelection()` | Calls `ReClassClipboard.Paste(CurrentProject, logger)`, adds any new class nodes to `CurrentProject`, inserts nodes before the single selected node |

Paste performs a cycle check via `IsCycleFree` before inserting any `BaseWrapperNode` that could reference the parent class.

Sources: [ReClass.NET/Forms/MainForm.Functions.cs:283-412]()

---

## Draw Context

Every time `MemoryViewControl` needs to render, it raises `DrawContextRequested`. The handler [ReClass.NET/Forms/MainForm.cs:1026-1053]() supplies rendering parameters:

1. Gets `CurrentClassNode`.
2. Sets `memoryViewBuffer.Size = classNode.MemorySize`.
3. Parses the class address via `process.ParseAddress(classNode.AddressFormula)`. On `ParseException`, uses `IntPtr.Zero`.
4. Calls `memoryViewBuffer.UpdateFrom(process, address)` to fill the buffer from process memory.
5. Populates `DrawContextRequestEventArgs` with `Settings`, `IconProvider`, `Process`, `Memory`, `Node`, and `BaseAddress`.

The `memoryViewBuffer` (`MemoryBuffer`) is a private field reused each frame to avoid allocations.

Sources: [ReClass.NET/Forms/MainForm.cs:1026-1053](), [ReClass.NET/Forms/MainForm.cs:38]()

---

## Menu Structure

**File Menu**

| Item | Handler | Action |
|---|---|---|
| Attach to Process... | `attachToProcessToolStripSplitButton_ButtonClick` | Opens `ProcessBrowserForm` |
| Re-Attach to '...' | `reattachToProcessToolStripMenuItem_Click` | Calls `AttachToProcess(Settings.LastProcess)` |
| Detach | `detachToolStripMenuItem_Click` | Calls `Program.RemoteProcess.Close()` |
| Open Project... | `openProjectToolStripMenuItem_Click` | `ShowOpenProjectFileDialog` → `LoadProjectFromPath` |
| Merge with Project... | `mergeWithProjectToolStripMenuItem_Click` | Loads into existing `currentProject` |
| Clear Project | `clearProjectToolStripMenuItem_Click` | `SetProject(new ReClassNetProject())` |
| Save | `saveToolStripMenuItem_Click` | `ReClassNetFile.Save` |
| Save as... | `saveAsToolStripMenuItem_Click` | `SaveFileDialog` then save |
| Settings... | `settingsToolStripMenuItem_Click` | Opens `SettingsForm` |
| Plugins... | `pluginsToolStripButton_Click` | Opens `PluginForm` |
| Quit | `quitToolStripMenuItem_Click` | `Close()` |

**Process Menu**

| Item | Handler | Action |
|---|---|---|
| Process Informations... | `memoryViewerToolStripMenuItem_Click` | Opens `ProcessInfoForm` |
| Memory Searcher... | `memorySearcherToolStripMenuItem_Click` | Opens `ScannerForm` |
| Named Addresses... | `namedAddressesToolStripMenuItem_Click` | Opens `NamedAddressesForm` |
| Is Little Endian | `isLittleEndianToolStripMenuItem_Click` | Sets `RemoteProcess.BitConverter` |
| Load Symbol... | `loadSymbolToolStripMenuItem_Click` | Opens `.pdb` file dialog, calls `Symbols.LoadSymbolsFromPDB` |
| Load all Symbols | `loadSymbolsToolStripMenuItem_Click` | Calls `LoadAllSymbolsForCurrentProcess()` |
| Resume / Suspend / Kill | `ControlRemoteProcessToolStripMenuItem_Click` | `RemoteProcess.ControlRemoteProcess(action)` |

**Project Menu**

| Item | Handler | Action |
|---|---|---|
| Go to Class... | `goToClassToolStripMenuItem_Click` | Opens `ClassSelectionForm`, sets `projectView.SelectedClass` |
| Clean unused classes | `cleanUnusedClassesToolStripMenuItem_Click` | `currentProject.RemoveUnusedClasses()` |
| Show Enums... | `showEnumsToolStripMenuItem_Click` | Opens `EnumListForm` |
| Generate C++ Code | `generateCppCodeToolStripMenuItem_Click` | `ShowCodeGeneratorForm(new CppCodeGenerator(...))` |
| Generate C# Code | `generateCSharpCodeToolStripMenuItem_Click` | `ShowCodeGeneratorForm(new CSharpCodeGenerator())` |

Sources: [ReClass.NET/Forms/MainForm.cs:195-429](), [ReClass.NET/Forms/MainForm.Designer.cs:1044-1340]()

---

## Selected Node Context Menu

The `selectedNodeContextMenuStrip` appears on right-click within `MemoryViewControl`. Its `Opening` handler [ReClass.NET/Forms/MainForm.cs:467-520]() computes visibility/enabled state for each item based on the current selection.

**Context menu item availability rules:**

| Item | Enabled Condition |
|---|---|
| Add Bytes | `parentNode != null` or node is `BaseContainerNode` |
| Insert Bytes | Single selection, has parent, not a container |
| Change Type | Count > 0 and not a `ClassNode` |
| Create Class from Nodes | Count > 0 and not a `ClassNode` |
| Dissect Node(s) | Count > 0 and not a `ClassNode` |
| Search for equal values | Single selection, node is a searchable value type |
| Paste Node(s) | Single selection and `ReClassClipboard.ContainsNodes` |
| Remove Node(s) | Not a `ClassNode` |
| Copy Address | Not a `ClassNode` |
| Show C++ Code of Class | Is a `ClassNode` |
| Shrink Class | Is a `ClassNode` |
| Hide Node(s) | No `ClassNode` in selection |
| Unhide Child Nodes | Single container with hidden children |
| Unhide Nodes Above | Single node with hidden predecessor |
| Unhide Nodes Below | Single node with hidden successor |

"Search for equal values" directly invokes `LinkedWindowFeatures.StartMemoryScan(comparer)`, constructing the appropriate `IScanComparer` from the node's current memory value.

Sources: [ReClass.NET/Forms/MainForm.cs:467-671]()

---

## ChangeType Handlers

Three handlers respond to HotSpot clicks forwarded from `MemoryViewControl`:

**`memoryViewControl_ChangeClassTypeClick`** [ReClass.NET/Forms/MainForm.cs:843-886]()
- For `FunctionNode`: shows `ClassSelectionForm` including a "None" sentinel to clear `functionNode.BelongsToClass`.
- For `BaseWrapperNode`: shows `ClassSelectionForm`, calls `refNode.ChangeInnerNode(selectedClassNode)` after a cycle check via `IsCycleFree`.

**`memoryViewControl_ChangeWrappedTypeClick`** [ReClass.NET/Forms/MainForm.cs:888-905]()
- Builds a dynamic `ContextMenuStrip` from `NodeTypesBuilder.CreateToolStripMenuItems`, filtered to types `wrapperNode.CanChangeInnerNodeTo` accepts.
- Calls `wrapperNode.ChangeInnerNode(node)` on selection.

**`memoryViewControl_ChangeEnumTypeClick`** [ReClass.NET/Forms/MainForm.cs:907-935]()
- Opens `EnumSelectionForm` for the current project.
- Calls `enumNode.ChangeEnum(@enum)` and propagates size changes via `parentContainer.ChildHasChanged(enumNode)`.
- Refreshes all enum nodes in `projectView`.

Sources: [ReClass.NET/Forms/MainForm.cs:843-935]()

---

## Symbol Loading

`LoadAllSymbolsForCurrentProcess()` [ReClass.NET/Forms/MainForm.Functions.cs:258-281]() starts an async symbol load task:
1. Guards against re-entry if a `loadSymbolsTask` is already running.
2. Makes `infoToolStripStatusLabel` visible with progress text `[i/total] Loading symbols for module: name`.
3. Creates a `CancellationTokenSource` (`loadSymbolsTaskToken`).
4. Calls `Program.RemoteProcess.LoadAllSymbolsAsync(progress, token)`.
5. Hides `infoToolStripStatusLabel` on completion using `TaskScheduler.FromCurrentSynchronizationContext()`.

On form close, `MainForm_FormClosing` [ReClass.NET/Forms/MainForm.cs:149-193]() cancels `loadSymbolsTaskToken`, awaits `loadSymbolsTask`, and then calls `Close()` again after all tasks complete.

Sources: [ReClass.NET/Forms/MainForm.Functions.cs:258-281](), [ReClass.NET/Forms/MainForm.cs:149-193]()

---

## Project File Loading

`LoadProjectFromPath(string path)` [ReClass.NET/Forms/MainForm.Functions.cs:212-227]() creates a fresh `ReClassNetProject`, delegates to the private overload, and calls `SetProject`. If the file is a `.rcnet` file, the path is stored as `project.Path` for future saves.

The private `LoadProjectFromPath(string path, ref ReClassNetProject project)` [ReClass.NET/Forms/MainForm.Functions.cs:232-255]() selects the importer by extension:

| Extension | Importer |
|---|---|
| `.rcnet` | `ReClassNetFile` |
| `.reclass` | `ReClassFile` |
| `.rcqt` | `ReClassQtFile` |

Drag-and-drop is also supported: `MainForm_DragEnter` [ReClass.NET/Forms/MainForm.cs:751-767]() accepts files with any of these three extensions, and `MainForm_DragDrop` [ReClass.NET/Forms/MainForm.cs:769-784]() calls `LoadProjectFromPath` on the first dropped file.

Sources: [ReClass.NET/Forms/MainForm.Functions.cs:210-255](), [ReClass.NET/Forms/MainForm.cs:751-784]()

---

## LinkedWindowFeatures

`LinkedWindowFeatures` [ReClass.NET/UI/LinkedWindowFeatures.cs]() is a static utility class that provides cross-window operations by reaching through `Program.MainForm` and `Program.RemoteProcess`.

| Method | Description |
|---|---|
| `CreateClassAtAddress(IntPtr address, bool addDefaultBytes)` | Creates a `ClassNode` with the given address formula, optionally populates `16 * IntPtr.Size` default bytes, selects it in `projectView`. |
| `CreateDefaultClass()` | Calls `CreateClassAtAddress` using the main module's start address, or `ClassNode.DefaultAddress` if no process is attached. |
| `SetCurrentClassAddress(IntPtr address)` | Sets `AddressFormula` on `projectView.SelectedClass`. |
| `FindWhatInteractsWithAddress(IntPtr address, int size, bool writeOnly)` | Prompts to attach the debugger, then calls `FindWhatWritesToAddress` or `FindWhatAccessesAddress`. |
| `StartMemoryScan(IScanComparer comparer)` | Reuses or creates a `ScannerForm`, sets `ScanSettings.ValueType` from the comparer type, calls `sf.ExcuteScan(settings, comparer)`. |

`CreateDefaultClass` and `StartMemoryScan` are called from `MainForm.OnLoad` and the `searchForEqualValuesToolStripMenuItem` handler, respectively.

**LinkedWindowFeatures call flow:**

**LinkedWindowFeatures Call Sites**

```mermaid
flowchart LR
    OnLoad["MainForm.OnLoad"] -->|"no file arg"| CreateDefaultClass["LinkedWindowFeatures.CreateDefaultClass()"]
    CreateDefaultClass --> ClassNode_Create["ClassNode.Create()"]
    CreateDefaultClass --> projectView_SelectedClass["projectView.SelectedClass = node"]

    searchForEqual["searchForEqualValuesToolStripMenuItem_Click"] --> StartMemoryScan["LinkedWindowFeatures.StartMemoryScan(comparer)"]
    StartMemoryScan --> ScannerForm_ExcuteScan["ScannerForm.ExcuteScan(settings, comparer)"]

    findAccess["findOutWhatAccessesThisAddressToolStripMenuItem_Click"] --> FindWhatInteracts["LinkedWindowFeatures.FindWhatInteractsWithAddress(addr, size, false)"]
    FindWhatInteracts --> debugger_FindWhatAccessesAddress["debugger.FindWhatAccessesAddress(addr, size)"]

    findWrite["findOutWhatWritesToThisAddressToolStripMenuItem_Click"] --> FindWhatInteracts2["LinkedWindowFeatures.FindWhatInteractsWithAddress(addr, size, true)"]
    FindWhatInteracts2 --> debugger_FindWhatWritesToAddress["debugger.FindWhatWritesToAddress(addr, size)"]
```

Sources: [ReClass.NET/UI/LinkedWindowFeatures.cs](), [ReClass.NET/Forms/MainForm.cs:591-671]()

---

## Code Generation

Three methods on `MainForm` [ReClass.NET/Forms/MainForm.Functions.cs:24-45]() open `CodeForm`:

| Method | Classes | Enums | Generator |
|---|---|---|---|
| `ShowPartialCodeGeneratorForm(IReadOnlyList<ClassNode>)` | Supplied list | Empty | `CppCodeGenerator` |
| `ShowCodeGeneratorForm(ICodeGenerator)` | All in project | All in project | Supplied |
| `ShowCodeGeneratorForm(classes, enums, generator)` | Supplied | Supplied | Supplied |

`ShowPartialCodeGeneratorForm` is invoked from `showCodeOfClassToolStripMenuItem_Click` (context menu on a `ClassNode`) and `showCodeOfClassToolStripMenuItem2_Click` (project view context menu).

Sources: [ReClass.NET/Forms/MainForm.Functions.cs:24-45](), [ReClass.NET/Forms/MainForm.cs:412-427](), [ReClass.NET/Forms/MainForm.cs:727-746]()

---

# Page: Memory View Control

# Memory View Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [ReClass.NET.sln](ReClass.NET.sln)
- [ReClass.NET/Forms/MainForm.Designer.cs](ReClass.NET/Forms/MainForm.Designer.cs)
- [ReClass.NET/Forms/MainForm.Functions.cs](ReClass.NET/Forms/MainForm.Functions.cs)
- [ReClass.NET/Forms/MainForm.cs](ReClass.NET/Forms/MainForm.cs)
- [ReClass.NET/Memory/RemoteProcess.cs](ReClass.NET/Memory/RemoteProcess.cs)
- [ReClass.NET/Nodes/ArrayNode.cs](ReClass.NET/Nodes/ArrayNode.cs)
- [ReClass.NET/ReClass.NET.csproj](ReClass.NET/ReClass.NET.csproj)
- [ReClass.NET/UI/HotSpot.cs](ReClass.NET/UI/HotSpot.cs)
- [ReClass.NET/UI/LinkedWindowFeatures.cs](ReClass.NET/UI/LinkedWindowFeatures.cs)
- [ReClass.NET/UI/NodeTypesBuilder.cs](ReClass.NET/UI/NodeTypesBuilder.cs)
- [ReClass.NET_Tests/Properties/AssemblyInfo.cs](ReClass.NET_Tests/Properties/AssemblyInfo.cs)

</details>



This page documents the `MemoryViewControl` rendering pipeline, the `HotSpot` interaction system, inline editing via `HotSpotTextBox`, the `ProjectView` class navigator, and the `NodeTypesBuilder` utility. It covers the components in `ReClass.NET/Controls/` and `ReClass.NET/UI/` that together form the primary editing surface of the application.

For details on how nodes draw themselves, see the Node System [3](). For how `MainForm` orchestrates these controls at the form level, see [4.2]().

---

## Overview

`MemoryViewControl` is the central editing widget in `MainForm`. It displays the node tree of the currently selected `ClassNode`, reads live memory from `RemoteProcess` to populate field values, and converts mouse/keyboard interactions into structured operations on the node hierarchy.

The control is hosted in `splitContainer.Panel2`; `ProjectView` occupies `splitContainer.Panel1`.

**Component layout**

```mermaid
graph LR
    MainForm --> splitContainer
    splitContainer --> Panel1["Panel1: ProjectView"]
    splitContainer --> Panel2["Panel2: MemoryViewControl"]
    Panel1 --> ProjectView["ProjectView\n(class/enum tree)"]
    Panel2 --> MemoryViewControl["MemoryViewControl\n(node rendering + interaction)"]
    MemoryViewControl --> selectedNodeContextMenuStrip["selectedNodeContextMenuStrip"]
    MemoryViewControl --> HotSpotTextBox["HotSpotTextBox\n(inline edit)"]
```

Sources: [ReClass.NET/Forms/MainForm.Designer.cs:192-220](), [ReClass.NET/Forms/MainForm.cs:56-60]()

---

## Rendering Pipeline

`MemoryViewControl` uses an **event-pull** model. When a repaint is needed it fires the `DrawContextRequested` event and waits for the host to supply all data necessary for rendering. `MainForm` handles this event in `memoryViewControl_DrawContextRequested`.

**Rendering sequence**

```mermaid
sequenceDiagram
    participant Timer as "processUpdateTimer"
    participant MVC as "MemoryViewControl"
    participant MF as "MainForm"
    participant RP as "RemoteProcess"
    participant MB as "MemoryBuffer (memoryViewBuffer)"
    participant CN as "ClassNode"

    Timer->>MF: "processUpdateTimer_Tick (5 s)"
    MF->>RP: "UpdateProcessInformationsAsync()"
    MF->>MVC: "Invalidate()"
    MVC->>MF: "DrawContextRequested(DrawContextRequestEventArgs)"
    MF->>CN: "classNode.MemorySize"
    MF->>MB: "Size = classNode.MemorySize"
    MF->>RP: "ParseAddress(classNode.AddressFormula)"
    MF->>MB: "UpdateFrom(process, address)"
    MF->>MF: "Fill args (Settings, IconProvider, Process, Memory, Node, BaseAddress)"
    MVC->>CN: "Draw(DrawContext, x, y)"
    CN->>CN: "Draw child nodes recursively"
    CN-->>MVC: "Register HotSpot regions"
```

Sources: [ReClass.NET/Forms/MainForm.cs:786-794](), [ReClass.NET/Forms/MainForm.cs:1026-1053]()

### DrawContextRequestEventArgs Fields

| Field | Type | Source |
|---|---|---|
| `Settings` | `Settings` | `Program.Settings` |
| `IconProvider` | `IconProvider` | `iconProvider` (field in `MainForm`) |
| `Process` | `RemoteProcess` | `Program.RemoteProcess` |
| `Memory` | `MemoryBuffer` | `memoryViewBuffer` (sized to `classNode.MemorySize`) |
| `Node` | `ClassNode` | `CurrentClassNode` |
| `BaseAddress` | `IntPtr` | Result of `process.ParseAddress(classNode.AddressFormula)` |

Sources: [ReClass.NET/Forms/MainForm.cs:1026-1053]()

---

## HotSpot System

During each `Draw` call, nodes register **HotSpot** objects that identify interactive rectangular regions. `MemoryViewControl` stores these and uses them to dispatch mouse and keyboard events.

### HotSpot Data Structure

Defined in [ReClass.NET/UI/HotSpot.cs:1-49]().

```
HotSpot
  Id        int        (NoneId=-1, AddressId=100, NameId=101, CommentId=102, ReadOnlyId=999)
  Type      HotSpotType
  Level     int        (nesting depth in the node tree)
  Text      string     (current display text, used as edit seed)
  Node      BaseNode
  Rect      Rectangle  (screen-space bounding box)
  Address   IntPtr
  Process   RemoteProcess
  Memory    MemoryBuffer
```

### HotSpotType Enum

| Value | Purpose |
|---|---|
| `None` | No-op placeholder |
| `Edit` | Editable value field (opens `HotSpotTextBox`) |
| `OpenClose` | Expand/collapse a `BaseContainerNode` |
| `Select` | Toggle node selection |
| `Click` | Generic single-click action |
| `DoubleClick` | Follow pointer / navigate into node |
| `ChangeClassType` | Re-assign the inner `ClassNode` of a wrapper or function node |
| `ChangeWrappedType` | Change the wrapped primitive type of a `BaseWrapperNode` |
| `ChangeEnumType` | Reassign an `EnumDescription` on an `EnumNode` |
| `Context` | Show the right-click context menu |
| `Delete` | Remove node from its parent container |
| `Address` | Edit the class address formula |
| `Name` | Edit the node name field |
| `Comment` | Edit the node comment field |

Sources: [ReClass.NET/UI/HotSpot.cs:8-24]()

### HotSpot Type → Interaction Map

```mermaid
flowchart TD
    MouseClick["Mouse Click / Key Event"] --> Identify["MemoryViewControl: identify HotSpot under cursor"]
    Identify --> TypeSwitch{{"HotSpotType?"}}

    TypeSwitch -->|"Edit / Name / Comment / Address"| HSTB["HotSpotTextBox\n(inline text editor)"]
    TypeSwitch -->|"Select"| SC["SelectionChanged event\n→ memoryViewControl_SelectionChanged\n→ update toolbar state"]
    TypeSwitch -->|"OpenClose"| OC["Toggle BaseContainerNode expansion\n(internal to MemoryViewControl)"]
    TypeSwitch -->|"ChangeClassType"| CCT["ChangeClassTypeClick event\n→ memoryViewControl_ChangeClassTypeClick\n→ ClassSelectionForm"]
    TypeSwitch -->|"ChangeWrappedType"| CWT["ChangeWrappedTypeClick event\n→ memoryViewControl_ChangeWrappedTypeClick\n→ NodeTypesBuilder.CreateToolStripMenuItems"]
    TypeSwitch -->|"ChangeEnumType"| CET["ChangeEnumTypeClick event\n→ memoryViewControl_ChangeEnumTypeClick\n→ EnumSelectionForm"]
    TypeSwitch -->|"Context"| CTX["selectedNodeContextMenuStrip\n→ selectedNodeContextMenuStrip_Opening"]
    TypeSwitch -->|"Delete"| DEL["RemoveSelectedNodes()\n→ container.RemoveNode(node)"]
    TypeSwitch -->|"DoubleClick"| DC["Follow pointer / navigate\n(internal)"]
```

Sources: [ReClass.NET/Forms/MainForm.cs:843-935](), [ReClass.NET/Forms/MainForm.Functions.cs:423-430](), [ReClass.NET/UI/HotSpot.cs:8-24]()

---

## HotSpot Interaction Handlers in MainForm

Each interactive `HotSpotType` that surfaces outside `MemoryViewControl` is handled by a method on `MainForm`.

### ChangeClassType

`memoryViewControl_ChangeClassTypeClick` [ReClass.NET/Forms/MainForm.cs:843-886]() handles two cases:

- **`FunctionNode`**: opens `ClassSelectionForm` with all project classes plus a synthetic "None" entry. Sets `functionNode.BelongsToClass`.
- **`BaseWrapperNode`**: opens `ClassSelectionForm`. Calls `refNode.ChangeInnerNode(selectedClassNode)` if `CanChangeInnerNodeTo` passes and cycle-checking passes.

### ChangeWrappedType

`memoryViewControl_ChangeWrappedTypeClick` [ReClass.NET/Forms/MainForm.cs:888-905]() creates a dynamic `ContextMenuStrip` populated by `NodeTypesBuilder.CreateToolStripMenuItems`. When a type is selected, calls `wrapperNode.ChangeInnerNode(node)`.

### ChangeEnumType

`memoryViewControl_ChangeEnumTypeClick` [ReClass.NET/Forms/MainForm.cs:907-935]() opens `EnumSelectionForm`. On confirmation calls `enumNode.ChangeEnum(@enum)`. If the enum size changed, notifies the parent container via `ChildHasChanged(enumNode)`.

### SelectionChanged

`memoryViewControl_SelectionChanged` [ReClass.NET/Forms/MainForm.cs:822-841]() inspects the selected node count and type, then enables or disables toolbar buttons: `addBytesToolStripDropDownButton`, `insertBytesToolStripDropDownButton`, and all `TypeToolStripButton` items.

### Context Menu

`selectedNodeContextMenuStrip_Opening` [ReClass.NET/Forms/MainForm.cs:467-520]() enables/disables menu items based on the current selection:

| Menu Item | Enabled When |
|---|---|
| `addBytesToolStripMenuItem` | Parent container exists or node is a container |
| `insertBytesToolStripMenuItem` | Exactly one node selected, parent exists, not a container |
| `changeTypeToolStripMenuItem` | Count > 0 and not a `ClassNode` |
| `createClassFromNodesToolStripMenuItem` | Count > 0 and not a `ClassNode` |
| `dissectNodesToolStripMenuItem` | Count > 0 and not a `ClassNode` |
| `searchForEqualValuesToolStripMenuItem` | Exactly one searchable value node |
| `pasteNodesToolStripMenuItem` | Exactly one node and clipboard contains nodes |
| `removeToolStripMenuItem` | Not a `ClassNode` |
| `showCodeOfClassToolStripMenuItem` | Node is a `ClassNode` |
| `shrinkClassToolStripMenuItem` | Node is a `ClassNode` |

### Keyboard Shortcuts

`memoryViewControl_KeyDown` [ReClass.NET/Forms/MainForm.cs:801-820]() handles:

| Key | Action |
|---|---|
| `Ctrl+C` | `CopySelectedNodesToClipboard()` |
| `Ctrl+V` | `PasteNodeFromClipboardToSelection()` |
| `Delete` | `RemoveSelectedNodes()` |
| `F2` | `EditSelectedNodeName()` → `memoryViewControl.ShowNodeNameEditBox(node)` |

---

## SelectedNodeInfo

`MemoryViewControl.SelectedNodeInfo` is a nested class representing one selected row in the view.

| Field | Type | Description |
|---|---|---|
| `Node` | `BaseNode` | The node in the tree |
| `Process` | `RemoteProcess` | The attached process |
| `Memory` | `MemoryBuffer` | Snapshot of memory for the node's offset range |
| `Address` | `IntPtr` | Absolute address of this node in the target process |
| `Level` | `int` | Nesting depth (used for indentation and cycle checks) |

`GetSelectedNodes()` returns `List<SelectedNodeInfo>`. Methods `SetSelectedNodes()` and `ClearSelection()` manipulate this list.

Used extensively in `ReplaceSelectedNodesWithType` [ReClass.NET/Forms/MainForm.Functions.cs:283-343]() when replacing nodes and rebuilding the selection after the replacement.

Sources: [ReClass.NET/Forms/MainForm.Functions.cs:283-343](), [ReClass.NET/Forms/MainForm.Functions.cs:346-355]()

---

## HotSpotTextBox

`HotSpotTextBox` ([ReClass.NET/Controls/HotSpotTextBox.cs]()) is a lightweight overlay text box that appears over the clicked hot spot rectangle. It is activated for hot spots with types `Edit`, `Name`, `Comment`, and `Address`.

`MainForm` triggers it via `memoryViewControl.ShowNodeNameEditBox(node)` when `F2` is pressed or when the Name hot spot is clicked. On commit the control writes the new value back through the node's `Name`, `Comment`, or equivalent property.

---

## ProjectView

`ProjectView` ([ReClass.NET/Controls/ProjectView.cs]()) is the class/enum tree on the left side of `MainForm`. It notifies `MainForm` when the user selects a different class via the `SelectionChanged` event (delegate type `SelectionChangedEvent`).

```mermaid
sequenceDiagram
    participant User
    participant PV as "ProjectView"
    participant MF as "MainForm"
    participant MVC as "MemoryViewControl"

    User->>PV: "Click class entry"
    PV->>MF: "SelectionChanged(sender, ClassNode)"
    MF->>MF: "classesView_ClassSelected → CurrentClassNode = node"
    MF->>PV: "projectView.SelectedClass = value"
    MF->>MVC: "Reset()"
    MF->>MVC: "Invalidate()"
```

Sources: [ReClass.NET/Forms/MainForm.cs:48-60](), [ReClass.NET/Forms/MainForm.cs:796-799](), [ReClass.NET/Forms/MainForm.Designer.cs:209-220]()

### ProjectView API Used by MainForm

| Method / Property | Called From | Purpose |
|---|---|---|
| `SelectedClass` (get/set) | `CurrentClassNode` setter, `SetProject` | Sync tree selection with memory view |
| `SelectedEnum` | `editEnumToolStripMenuItem_Click` | Get enum for editing |
| `AddClass(ClassNode)` | `SetProject` via `ClassAdded` event | Add class to tree |
| `RemoveClass(ClassNode)` | `SetProject` via `ClassRemoved` event | Remove class from tree |
| `UpdateClassNode(ClassNode)` | `NodesChanged` / `NameChanged` events | Refresh tree label |
| `AddEnum(EnumDescription)` | `SetProject` via `EnumAdded` event | Add enum to tree |
| `UpdateEnumNode(EnumDescription)` | After `ChangeEnumType` | Refresh enum label |
| `Clear()` | `SetProject` | Reset tree |
| `AddClasses(IEnumerable)` | `SetProject` | Bulk-populate tree |
| `AddEnums(IEnumerable)` | `SetProject` | Bulk-populate tree |
| `EnableClassHierarchyView` | `enableHierarchyViewToolStripMenuItem_Click` | Toggle parent-class grouping |
| `AutoExpandClassNodes` | `autoExpandHierarchyViewToolStripMenuItem_Click` | Auto-expand on selection |
| `ExpandAllClassNodes()` | Toolbar menu | Expand all items |
| `CollapseAllClassNodes()` | Toolbar menu | Collapse all items |

Sources: [ReClass.NET/Forms/MainForm.Functions.cs:74-116](), [ReClass.NET/Forms/MainForm.cs:948-976]()

---

## NodeTypesBuilder

`NodeTypesBuilder` ([ReClass.NET/UI/NodeTypesBuilder.cs:1-182]()) is a static utility that builds `ToolStrip` items from the registered node type groups. It is used both for the main toolbar and for context menus.

### Default Node Type Groups

Groups are defined in the static constructor and used to create separator-delimited sections in the toolbar and menus.

| Group | Types |
|---|---|
| Hex | `Hex64Node`, `Hex32Node`, `Hex16Node`, `Hex8Node` |
| Signed int | `NIntNode`, `Int64Node`, `Int32Node`, `Int16Node`, `Int8Node` |
| Unsigned int | `NUIntNode`, `UInt64Node`, `UInt32Node`, `UInt16Node`, `UInt8Node` |
| Boolean/Bitfield/Enum | `BoolNode`, `BitFieldNode`, `EnumNode` |
| Floating point | `FloatNode`, `DoubleNode` |
| Vector/Matrix | `Vector4Node`, `Vector3Node`, `Vector2Node`, `Matrix4x4Node`, `Matrix3x4Node`, `Matrix3x3Node` |
| Text | `Utf8TextNode`, `Utf8TextPtrNode`, `Utf16TextNode`, `Utf16TextPtrNode` |
| Container | `PointerNode`, `ArrayNode`, `UnionNode` |
| Class instance | `ClassInstanceNode` |
| Function/VTable | `VirtualMethodTableNode`, `FunctionNode`, `FunctionPtrNode` |

Sources: [ReClass.NET/UI/NodeTypesBuilder.cs:19-29]()

### API

```
NodeTypesBuilder.CreateToolStripButtons(Action<Type> handler)
    → IEnumerable<ToolStripItem>
    Creates TypeToolStripButton items for the main toolbar.
    Each button fires handler(type) on click.

NodeTypesBuilder.CreateToolStripMenuItems(Action<Type> handler, bool addNoneType)
    → IEnumerable<ToolStripItem>
    Creates TypeToolStripMenuItem items for context menus.
    addNoneType prepends a "None" entry (used for ChangeWrappedType).

NodeTypesBuilder.AddPluginNodeGroup(Plugin plugin, IReadOnlyList<Type> nodeTypes)
    Registers a plugin's custom node types as a new group.

NodeTypesBuilder.RemovePluginNodeGroup(Plugin plugin)
    Unregisters a plugin's node types.
```

Sources: [ReClass.NET/UI/NodeTypesBuilder.cs:32-181]()

### Integration Points

`NodeTypesBuilder` is called in two places in `MainForm.OnLoad` [ReClass.NET/Forms/MainForm.cs:108-109]():

```
toolStrip.Items.AddRange(
    NodeTypesBuilder.CreateToolStripButtons(ReplaceSelectedNodesWithType).ToArray())

changeTypeToolStripMenuItem.DropDownItems.AddRange(
    NodeTypesBuilder.CreateToolStripMenuItems(ReplaceSelectedNodesWithType, false).ToArray())
```

Both routes ultimately call `ReplaceSelectedNodesWithType(Type)` [ReClass.NET/Forms/MainForm.Functions.cs:283-343](), which:
1. Groups selected nodes by their parent container.
2. Partitions them into contiguous offset runs.
3. Calls `container.ReplaceChildNode(oldNode, newNode, ref createdNodes)` for each.
4. Rebuilds the selection with the new nodes.

Plugin-provided node types appear as a nested `ToolStripDropDownButton` (toolbar) or `ToolStripMenuItem` submenu (context menu), one per plugin.

Sources: [ReClass.NET/UI/NodeTypesBuilder.cs:128-167](), [ReClass.NET/Forms/MainForm.cs:108-109]()

---

# Page: Memory Scanner UI

# Memory Scanner UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/Forms/InputCorrelatorForm.Designer.cs](ReClass.NET/Forms/InputCorrelatorForm.Designer.cs)
- [ReClass.NET/Forms/InputCorrelatorForm.cs](ReClass.NET/Forms/InputCorrelatorForm.cs)
- [ReClass.NET/Forms/ScannerForm.Designer.cs](ReClass.NET/Forms/ScannerForm.Designer.cs)
- [ReClass.NET/Forms/ScannerForm.cs](ReClass.NET/Forms/ScannerForm.cs)
- [ReClass.NET/MemoryScanner/MemoryRecord.cs](ReClass.NET/MemoryScanner/MemoryRecord.cs)

</details>



This page documents the user-facing memory scanner interface: `ScannerForm` and `InputCorrelatorForm`. It covers how the UI captures scan parameters, dispatches scans to the `Scanner` backend, displays results, manages an address list, and supports file import/export.

For the underlying scanner engine that actually walks memory and compares values, see the Scanner Core documentation (page 6.1). For the memory comparer implementations, see page 6.2.

---

## ScannerForm Overview

`ScannerForm` ([ReClass.NET/Forms/ScannerForm.cs]()) is a `IconForm`-derived window that serves as the primary interface for all memory scan operations. It maintains two distinct phases of a scan session—**first scan** and **subsequent scans**—and exposes a public `ExcuteScan` API for programmatic use.

The form holds:

| Field | Type | Purpose |
|---|---|---|
| `process` | `RemoteProcess` | Target process for all reads/writes |
| `isFirstScan` | `bool` | Tracks whether the next button press starts or continues a scan |
| `scanner` | `Scanner` | Active scanner instance, `null` before first scan |
| `cts` | `CancellationTokenSource` | Allows in-flight scans to be cancelled |
| `addressFilePath` | `string` | Path of the last opened/saved `.rcns` file |

Sources: [ReClass.NET/Forms/ScannerForm.cs:31-38]()

---

## UI Layout

The form is divided into two main regions:

**Left panel** — scan results and address list:
- `resultMemoryRecordList` (`MemoryRecordList`) — displays up to `MaxVisibleResults` (10,000) scan hits
- `addressListMemoryRecordList` (`MemoryRecordList`) — a persistent list the user builds from promoted results
- `scanProgressBar` and `resultCountLabel` — scan progress and count feedback
- `firstScanButton`, `nextScanButton`, `undoIconButton`, `cancelScanIconButton` — scan control buttons

**Right panel** (`flowLayoutPanel`) — scan parameters, stacked top-to-bottom:
- `filterGroupBox` — value input (`dualValueBox`), compare type (`compareTypeComboBox`), value type (`valueTypeComboBox`), hex flag
- `floatingOptionsGroupBox` — float/double rounding mode: Strict, Loose, Truncate (hidden unless float/double selected)
- `stringOptionsGroupBox` — encoding (UTF-8/16/32) and case sensitivity (hidden unless string/regex selected)
- `scanOptionsGroupBox` — address range, memory type checkboxes, fast scan alignment

**Address list toolbar** (`menuToolStrip`) — open, save, save-as, and clear the address list.

A `updateValuesTimer` fires every 1000 ms to refresh displayed values in both lists by calling `RefreshValues(process)`.

Sources: [ReClass.NET/Forms/ScannerForm.Designer.cs:32-820](), [ReClass.NET/Forms/ScannerForm.cs:117-121]()

---

## Scan Session Lifecycle

The form uses `isFirstScan` as the gate between the two scan phases. The diagram below maps user interactions to the code paths they trigger.

**Diagram: ScannerForm State Machine**

```mermaid
stateDiagram-v2
    [*] --> "Reset (isFirstScan=true)"
    "Reset (isFirstScan=true)" --> "StartFirstScanEx()" : "firstScanButton_Click\n(isFirstScan==true)"
    "Reset (isFirstScan=true)" --> "Reset (isFirstScan=true)" : "firstScanButton_Click\n(isFirstScan==false)"
    "StartFirstScanEx()" --> "Scanning (isFirstScan=false)" : "scan completes"
    "Scanning (isFirstScan=false)" --> "NextScan" : "nextScanButton_Click"
    "NextScan" --> "Scanning (isFirstScan=false)" : "scan completes"
    "Scanning (isFirstScan=false)" --> "Reset (isFirstScan=true)" : "firstScanButton_Click\nor Reset()"
    "StartFirstScanEx()" --> "Reset (isFirstScan=true)" : "cancelScanIconButton_Click"
    "NextScan" --> "Scanning (isFirstScan=false)" : "undoIconButton_Click"
```

Sources: [ReClass.NET/Forms/ScannerForm.cs:133-196](), [ReClass.NET/Forms/ScannerForm.cs:546-574]()

### Reset

`Reset()` [ReClass.NET/Forms/ScannerForm.cs:546-574]() disposes the current `Scanner`, clears `resultMemoryRecordList`, disables `nextScanButton`, enables `firstScanButton` and scan option controls, and sets `isFirstScan = true`. The address list is not cleared by `Reset`.

### First Scan

`firstScanButton_Click` [ReClass.NET/Forms/ScannerForm.cs:133-153]() branches on `isFirstScan`:
- If `true`: calls `CreateSearchSettings()`, then `CreateComparer(settings)`, then awaits `StartFirstScanEx(settings, comparer)`.
- If `false`: calls `Reset()` (acting as a "New Scan" button).

`StartFirstScanEx` [ReClass.NET/Forms/ScannerForm.cs:598-642]():
1. Creates a new `Scanner(process, settings)`
2. Awaits `scanner.Search(comparer, report, cts.Token)`
3. Calls `ShowScannerResults(scanner)`
4. Sets `isFirstScan = false`, enables `nextScanButton`, disables value type and options controls

### Next Scan

`nextScanButton_Click` [ReClass.NET/Forms/ScannerForm.cs:155-196]():
1. Calls `CreateComparer(scanner.Settings)` — reuses the original `ScanSettings` stored in the `Scanner`
2. Awaits `scanner.Search(comparer, report, cts.Token)` — `Scanner.Search` internally dispatches to `NextScan`
3. Calls `ShowScannerResults(scanner)` and updates `undoIconButton.Enabled`

### Undo

`undoIconButton_Click` [ReClass.NET/Forms/ScannerForm.cs:388-398]() calls `scanner.UndoLastScan()` then `ShowScannerResults(scanner)`. The button is only enabled when `scanner.CanUndoLastScan` is true.

---

## CreateSearchSettings

`CreateSearchSettings()` [ReClass.NET/Forms/ScannerForm.cs:648-691]() reads all scan option controls and builds a `ScanSettings` object:

| UI Control | ScanSettings Field |
|---|---|
| `valueTypeComboBox.SelectedValue` | `ValueType` |
| `startAddressTextBox` / `stopAddressTextBox` | `StartAddress` / `StopAddress` (hex parsed) |
| `fastScanCheckBox` / `fastScanAlignmentTextBox` | `EnableFastScan` / `FastScanAlignment` |
| `scanPrivateCheckBox` | `ScanPrivateMemory` |
| `scanImageCheckBox` | `ScanImageMemory` |
| `scanMappedCheckBox` | `ScanMappedMemory` |
| `scanWritableCheckBox` (three-state) | `ScanWritableMemory` (`SettingState`) |
| `scanExecutableCheckBox` (three-state) | `ScanExecutableMemory` (`SettingState`) |
| `scanCopyOnWriteCheckBox` (three-state) | `ScanCopyOnWriteMemory` (`SettingState`) |

`CheckState` values are mapped to `SettingState` via a local `CheckStateToSettingState` function. Three-state checkboxes allow the scanner to include, exclude, or ignore a memory protection flag.

Sources: [ReClass.NET/Forms/ScannerForm.cs:648-691]()

---

## CreateComparer

`CreateComparer(ScanSettings settings)` [ReClass.NET/Forms/ScannerForm.cs:734-838]() reads `valueTypeComboBox`, `compareTypeComboBox`, `dualValueBox`, and type-specific options, then constructs and returns an `IScanComparer`.

**Diagram: CreateComparer Dispatch**

```mermaid
flowchart TD
    A["CreateComparer(settings)"] --> B{"settings.ValueType"}
    B --> C["Byte/Short/Integer/Long"]
    B --> D["Float/Double"]
    B --> E["ArrayOfBytes"]
    B --> F["String/Regex"]

    C --> C1["parse dualValueBox.Value1/2\nas long (decimal or hex)"]
    C1 --> C2["new ByteMemoryComparer\nShortMemoryComparer\nIntegerMemoryComparer\nLongMemoryComparer"]

    D --> D1["parse dualValueBox.Value1/2\nas double via NumberFormat.GuessNumberFormat"]
    D1 --> D2["calculate significantDigits\nread ScanRoundMode from radio buttons"]
    D2 --> D3["new FloatMemoryComparer\nor DoubleMemoryComparer"]

    E --> E1["BytePattern.Parse(dualValueBox.Value1)"]
    E1 --> E2["new ArrayOfBytesMemoryComparer"]

    F --> F1["read encoding radio buttons\nread caseSensitiveCheckBox"]
    F1 --> F2["new StringMemoryComparer\nor RegexStringMemoryComparer"]
```

Sources: [ReClass.NET/Forms/ScannerForm.cs:734-838]()

For `Between` / `BetweenOrEqual` compare types, `dualValueBox.ShowSecondInputField` is enabled and both `Value1` and `Value2` are parsed; they are swapped if `value1 > value2`.

---

## UI Adaptation on Type Change

Two helpers keep the form consistent when the user changes value or compare type:

### OnValueTypeChanged
[ReClass.NET/Forms/ScannerForm.cs:474-515]()
- Calls `SetValidCompareTypes()` to restrict the compare type dropdown
- Shows/hides `floatingOptionsGroupBox` for float/double
- Shows/hides `stringOptionsGroupBox` for string/regex
- Disables `isHexCheckBox` for types that cannot be hex-displayed
- Sets a default `fastScanAlignmentTextBox` value based on type size

### OnCompareTypeChanged
[ReClass.NET/Forms/ScannerForm.cs:436-469]()
- Hides the value input box for `ScanCompareType.Unknown`
- Enables the second input field in `dualValueBox` for `Between`/`BetweenOrEqual`

### SetValidCompareTypes
[ReClass.NET/Forms/ScannerForm.cs:520-541]()

| Condition | Available Compare Types |
|---|---|
| `ArrayOfBytes`, `String`, or `Regex` value type | Only `Equal` |
| First scan | Excludes changed/decreased/increased relative types |
| Next scan | Excludes `Unknown` |

---

## ShowScannerResults

`ShowScannerResults(Scanner scanner)` [ReClass.NET/Forms/ScannerForm.cs:414-431]() is `public` so that `InputCorrelatorForm` can also call it.

Steps:
1. Calls `SetResultCount(scanner.TotalResultCount)` — updates `resultCountLabel` with a capped display message if over `MaxVisibleResults`
2. Takes up to `MaxVisibleResults` (10,000) results from `scanner.GetResults()`
3. Orders them by address using `IntPtrComparer.Instance`
4. Wraps each `ScanResult` in a `MemoryRecord`, calls `record.ResolveAddress(process)` to determine relative module offsets
5. Passes the sequence to `resultMemoryRecordList.SetRecords(...)`

Sources: [ReClass.NET/Forms/ScannerForm.cs:414-431](), [ReClass.NET/Forms/ScannerForm.cs:29]()

---

## MemoryRecord

`MemoryRecord` [ReClass.NET/MemoryScanner/MemoryRecord.cs]() is the display model wrapping a raw `ScanResult`.

| Property | Description |
|---|---|
| `AddressOrOffset` | Raw address or module-relative offset |
| `ModuleName` | Set when address resolves to a loaded module |
| `RealAddress` | Resolved absolute address |
| `AddressMode` | `Absolute`, `Relative`, or `Unknown` |
| `ValueStr` / `PreviousValueStr` | Current and previous formatted value strings |
| `HasChangedValue` | True if value changed since last refresh |
| `ValueType` | `ScanValueType` of the record |
| `Encoding` | For string/regex records |

`ResolveAddress(RemoteProcess)` [ReClass.NET/MemoryScanner/MemoryRecord.cs:124-153]() checks if the address falls within a known module and converts it to a module-relative form. On subsequent calls with `AddressMode.Relative`, it re-resolves via `process.GetModuleByName`.

`RefreshValue(RemoteProcess)` [ReClass.NET/MemoryScanner/MemoryRecord.cs:155-227]() reads the appropriate number of bytes from `RealAddress` and formats the result into `ValueStr`. `HasChangedValue` is updated by comparing against `PreviousValueStr`.

`SetValue(RemoteProcess, string, bool)` [ReClass.NET/MemoryScanner/MemoryRecord.cs:229-279]() parses the string input and writes bytes back via `process.WriteRemoteMemory`.

Sources: [ReClass.NET/MemoryScanner/MemoryRecord.cs:1-290]()

---

## File Import and Export

The address list toolbar provides three import formats and one export format.

**Diagram: File I/O Dispatch**

```mermaid
flowchart LR
    openBtn["openAddressFileToolStripButton_Click"] --> ext{"file extension"}
    ext --> rcns[".rcns → ReClassScanFile"]
    ext --> ct[".CT → CheatEngineFile"]
    ext --> cs[".cs → CrySearchFile"]
    rcns --> load["IScannerImport.Load(path, logger)"]
    ct --> load
    cs --> load
    load --> resolve["r.ResolveAddress(process)\nr.RefreshValue(process)"]
    resolve --> setRecords["addressListMemoryRecordList.SetRecords(...)"]

    saveBtn["saveAddressFileToolStripButton_Click"] --> hasPath{"addressFilePath set?"}
    hasPath -- No --> saveAsBtn["saveAsToolStripButton_Click"]
    hasPath -- Yes --> saveFile["ReClassScanFile.Save(records, addressFilePath, logger)"]
    saveAsBtn --> sfd["SaveFileDialog → .rcns only"]
    sfd --> saveFile
```

Sources: [ReClass.NET/Forms/ScannerForm.cs:208-303]()

On open, if `addressFilePath` is set only for `ReClassScanFile` format — the "Save" button writes directly to that path. "Save As" always prompts. Saving is only available in `ReClassScanFile` format regardless of the original import format.

If the address list already contains entries when opening a file, the user is prompted to confirm before overwriting.

---

## Address List Management

The address list (`addressListMemoryRecordList`) is independent from the scan result list (`resultMemoryRecordList`). Records are promoted from results to the address list in three ways:

- **Double-click** a result: `memorySearchResultControl_ResultDoubleClick` adds the record directly
- **Context menu**: "Add selected results to address list" adds all selected results
- **File import**: replaces the list contents

Records in the address list show description, address, value type, and current value columns. Records in the result list show address, current value, and previous value columns.

Sources: [ReClass.NET/Forms/ScannerForm.cs:203-206](), [ReClass.NET/Forms/ScannerForm.cs:337-343](), [ReClass.NET/Forms/ScannerForm.Designer.cs:504-659]()

---

## Context Menu Actions

Both lists share a single `ContextMenuStrip` (`resultListContextMenuStrip`). The `resultListContextMenuStrip_Opening` handler [ReClass.NET/Forms/ScannerForm.cs:316-332]() shows or hides items based on which list was right-clicked and whether multiple records are selected.

| Menu Item | Condition | Action |
|---|---|---|
| Add selected results to address list | Result list only | `addressListMemoryRecordList.Records.Add(record)` |
| Remove selected records | Address list only | `addressListMemoryRecordList.Records.Remove(record)` |
| Change... (Description/Address/Value Type/Value) | Address list, single selection | In-place edits on the record |
| Set current class address | Single selection | `LinkedWindowFeatures.SetCurrentClassAddress(record.RealAddress)` |
| Create class at address | Single selection | `LinkedWindowFeatures.CreateClassAtAddress(record.RealAddress, true)` |
| Find out what accesses this address | Single selection | `LinkedWindowFeatures.FindWhatInteractsWithAddress(..., false)` |
| Find out what writes to this address | Single selection | `LinkedWindowFeatures.FindWhatInteractsWithAddress(..., true)` |
| Copy Address | Single selection | `Clipboard.SetText(record.RealAddress.ToString("X"))` |

The "Find what interacts" actions call `FindWhatInteractsWithSelectedRecord` [ReClass.NET/Forms/ScannerForm.cs:847-878]() which maps `ScanValueType` to a byte size before delegating to `LinkedWindowFeatures`.

Sources: [ReClass.NET/Forms/ScannerForm.cs:316-386](), [ReClass.NET/Forms/ScannerForm.cs:847-878]()

---

## ExcuteScan — Public API

`ExcuteScan(ScanSettings settings, IScanComparer comparer)` [ReClass.NET/Forms/ScannerForm.cs:581-591]() is the programmatic entry point for external code to trigger a first scan:

1. Calls `Reset()` to clear any prior scan state
2. Calls `SetGuiFromSettings(settings)` to update the UI to reflect the provided settings
3. Marshals to the UI thread via `Invoke` and awaits `StartFirstScanEx(settings, comparer)`

`SetGuiFromSettings` [ReClass.NET/Forms/ScannerForm.cs:697-728]() is the inverse of `CreateSearchSettings` — it populates all form controls from a `ScanSettings` instance.

Sources: [ReClass.NET/Forms/ScannerForm.cs:581-642](), [ReClass.NET/Forms/ScannerForm.cs:697-728]()

---

## Process Attach / Detach Handling

The constructor subscribes to `process.ProcessAttached` and `process.ProcessClosing`:

- `RemoteProcessOnProcessAttached` [ReClass.NET/Forms/ScannerForm.cs:79-100](): calls `Reset()`, re-enables buttons, and prompts whether to keep the address list. If kept, each record has `ResolveAddress` and `RefreshValue` called against the new process.
- `RemoteProcessOnProcessClosing` [ReClass.NET/Forms/ScannerForm.cs:102-107](): calls `Reset()` and disables all scan controls.

On form close, `MemorySearchForm_FormClosing` [ReClass.NET/Forms/ScannerForm.cs:109-115]() disposes the `Scanner` and unsubscribes from both events.

Sources: [ReClass.NET/Forms/ScannerForm.cs:59-115]()

---

## InputCorrelatorForm

`InputCorrelatorForm` [ReClass.NET/Forms/InputCorrelatorForm.cs]() is a secondary window for correlation-based scanning — it automatically refines results based on observed keyboard input rather than a specific target value.

**Diagram: InputCorrelatorForm Component Relationships**

```mermaid
flowchart TD
    ICF["InputCorrelatorForm"] --> scannerForm["ScannerForm\n(ShowScannerResults)"]
    ICF --> process["RemoteProcess"]
    ICF --> input["KeyboardInput"]
    ICF --> scanner["InputCorrelatedScanner"]
    ICF --> refineTimer["System.Windows.Forms.Timer\n(50ms interval)"]
    ICF --> hotkeyBox["HotkeyBox\n(captures KeyboardHotkey)"]
    ICF --> hotkeyListBox["ListBox\n(KeyboardHotkey items)"]
    ICF --> valueTypeComboBox["ScanValueTypeComboBox\n(numeric types only)"]
```

Sources: [ReClass.NET/Forms/InputCorrelatorForm.cs:14-52]()

### Scan Lifecycle

**Start** (`startStopButton_Click` [ReClass.NET/Forms/InputCorrelatorForm.cs:118-171]()):
1. Validates that at least one hotkey is configured
2. Creates `InputCorrelatedScanner(process, input, hotkeys, valueType)`
3. Awaits `scanner.Initialize()` — performs an initial full memory scan
4. Enables `refineTimer`

**Refine** (`refineTimer_Tick` [ReClass.NET/Forms/InputCorrelatorForm.cs:173-201]()):
- Runs every 50 ms; calls `scanner.CorrelateInput()` on every tick
- Every 400 ms (`refineInterval`), awaits `scanner.RefineResults(CancellationToken.None, null)` to eliminate addresses that don't correlate with the input state
- Updates `infoLabel` with scan count and remaining result count
- Guards against re-entry with `isScanning` flag

**Stop** (`startStopButton_Click`, second branch):
1. Disables `refineTimer`
2. Waits for any in-progress `RefineResults` call to finish
3. Calls `scannerForm.ShowScannerResults(scanner)` to transfer results to the main scanner window
4. Disposes `scanner`

### Hotkey Configuration

`hotkeyBox` (`HotkeyBox`) is linked to the `KeyboardInput` instance. The user captures a key combination and clicks "Add Key" — `addButton_Click` [ReClass.NET/Forms/InputCorrelatorForm.cs:94-105]() clones the current `hotkeyBox.Hotkey` and adds it to `hotkeyListBox`. "Remove Key" removes the selected item. The list of `KeyboardHotkey` items is passed directly to `InputCorrelatedScanner`.

Sources: [ReClass.NET/Forms/InputCorrelatorForm.cs:27-52](), [ReClass.NET/Forms/InputCorrelatorForm.cs:94-116]()

---

## Overall Data Flow

**Diagram: ScannerForm Data Flow**

```mermaid
flowchart LR
    UI["UI Controls\n(valueTypeComboBox,\ncompareTypeComboBox,\ndualValueBox, etc.)"]

    UI --> CSS["CreateSearchSettings()\n→ ScanSettings"]
    UI --> CC["CreateComparer(settings)\n→ IScanComparer"]

    CSS --> Scanner["Scanner(process, settings)"]
    CC --> Scanner

    Scanner --> Search["scanner.Search(comparer, progress, token)"]
    Search --> SSR["ShowScannerResults(scanner)\n→ scanner.GetResults()"]
    SSR --> RML["resultMemoryRecordList\n(MemoryRecord items)"]

    RML --> ALM["addressListMemoryRecordList\n(promoted records)"]

    ALM --> FileOut["ReClassScanFile.Save(...)"]
    FileIn["IScannerImport.Load(...)"] --> ALM
```

Sources: [ReClass.NET/Forms/ScannerForm.cs:133-196](), [ReClass.NET/Forms/ScannerForm.cs:414-431](), [ReClass.NET/Forms/ScannerForm.cs:208-303]()

---

# Page: Enum Management UI

# Enum Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/Forms/EnumEditorForm.Designer.cs](ReClass.NET/Forms/EnumEditorForm.Designer.cs)
- [ReClass.NET/Forms/EnumEditorForm.cs](ReClass.NET/Forms/EnumEditorForm.cs)
- [ReClass.NET/Forms/EnumEditorForm.resx](ReClass.NET/Forms/EnumEditorForm.resx)
- [ReClass.NET/Forms/EnumSelectionForm.Designer.cs](ReClass.NET/Forms/EnumSelectionForm.Designer.cs)
- [ReClass.NET/Forms/EnumSelectionForm.cs](ReClass.NET/Forms/EnumSelectionForm.cs)
- [ReClass.NET/Forms/EnumSelectionForm.resx](ReClass.NET/Forms/EnumSelectionForm.resx)
- [ReClass.NET/Nodes/EnumNode.cs](ReClass.NET/Nodes/EnumNode.cs)
- [ReClass.NET/Nodes/UnionNode.cs](ReClass.NET/Nodes/UnionNode.cs)

</details>



This page covers the two modal dialog forms used to manage `EnumDescription` objects in a ReClass.NET project: `EnumEditorForm` (create/edit a single enum) and `EnumSelectionForm` (browse, add, remove, and select an enum from a project). For the data model these forms operate on, see [Enum and Union Nodes](#3.5). For how `EnumDescription` objects are stored in a project and persisted to disk, see [ReClassNetProject](#5.1) and [ReClass.NET File Format](#5.2).

---

## Overview

Enums in ReClass.NET are project-level objects. Any number of `EnumNode` instances across all classes can reference the same `EnumDescription`. The two forms implement distinct roles:

| Form | Class | Role |
|---|---|---|
| Enum Editor | `EnumEditorForm` | Edit the name, underlying size, flags mode, and value list of one enum |
| Enum Selection | `EnumSelectionForm` | Browse and filter the project's enum list; add, edit, or remove enums; return a selection to the caller |

Both forms extend `IconForm` and register with `GlobalWindowManager` on load and unload.

**How they connect to the memory view:**
In `MemoryViewControl`, clicking the change-enum hotspot on an `EnumNode` (hot spot type `HotSpotType.ChangeEnumType`) opens `EnumSelectionForm`. If the user confirms a selection, `EnumNode.ChangeEnum()` is called with the chosen `EnumDescription`.

---

## Form Interaction Flow

**Form opening diagram (EnumSelectionForm as entry point):**

```mermaid
sequenceDiagram
    participant "MemoryViewControl" as mvc
    participant "EnumSelectionForm" as esf
    participant "EnumEditorForm" as eef
    participant "ReClassNetProject" as proj
    participant "EnumNode" as en

    mvc->>esf: "new EnumSelectionForm(project)"
    esf->>proj: "reads project.Enums"
    esf->>esf: "ShowFilteredEnums()"
    alt "user clicks Add"
        esf->>eef: "new EnumEditorForm(new EnumDescription)"
        eef-->>esf: "DialogResult.OK"
        esf->>proj: "project.AddEnum(enum)"
        esf->>esf: "ShowFilteredEnums()"
    else "user clicks Edit"
        esf->>eef: "new EnumEditorForm(selectedEnum)"
        eef-->>esf: "DialogResult.OK"
    else "user clicks Remove"
        esf->>proj: "project.RemoveEnum(selectedEnum)"
        esf->>esf: "ShowFilteredEnums()"
    end
    esf-->>mvc: "DialogResult.OK"
    mvc->>en: "ChangeEnum(esf.SelectedItem)"
```

Sources: [ReClass.NET/Forms/EnumSelectionForm.cs:1-107](), [ReClass.NET/Nodes/EnumNode.cs:25-32]()

---

## EnumEditorForm

**File:** [ReClass.NET/Forms/EnumEditorForm.cs:1-103]()

### Constructor

`EnumEditorForm(EnumDescription @enum)` accepts an existing `EnumDescription` (may be newly created or pre-existing). It immediately populates all controls from the enum's current state:

| Control | Field Source |
|---|---|
| `enumNameTextBox` | `@enum.Name` |
| `enumUnderlyingTypeSizeComboBox` | `@enum.Size` (an `EnumDescription.UnderlyingTypeSize`) |
| `enumFlagCheckBox` | `@enum.UseFlagsMode` |
| `enumDataGridView` rows | Each `(kv.Value, kv.Key)` from `@enum.Values` |

The `enumDataGridView` has two columns: `enumValueKeyColumn` ("Value", numeric) and `enumValueNameColumn` ("Name", free text).

### Saving Changes

`saveButton_Click` [ReClass.NET/Forms/EnumEditorForm.cs:59-78]() applies edits back to the `EnumDescription` in two steps:

1. Sets `@enum.Name` directly from `enumNameTextBox.Text`.
2. Iterates all non-new rows in the grid, parses column 0 as `long`, and collects them into a `Dictionary<string, long>`. It then calls `@enum.SetData(flagsMode, size, values)`.

Rows where column 0 cannot be parsed as `long` are silently skipped.

### Default Value Generation

`enumDataGridView_DefaultValuesNeeded` [ReClass.NET/Forms/EnumEditorForm.cs:48-57]() auto-fills the numeric value for new rows:

- **Normal mode:** `value = row.Index` (sequential integers starting at 0)
- **Flags mode:** `value = 2^row.Index` (powers of two)

### Cell Validation

`enumDataGridView_CellValidating` [ReClass.NET/Forms/EnumEditorForm.cs:80-99]() enforces:

- Column 0 (Value): must parse as `long`; otherwise sets an error text `"'X' is not a valid value."`
- Column 1 (Name): must not be null or whitespace; otherwise sets `"Empty names are not allowed."`

### UnderlyingSizeComboBox

`UnderlyingSizeComboBox` [ReClass.NET/Forms/EnumEditorForm.cs:102]() is a thin subclass of the generic `EnumComboBox<EnumDescription.UnderlyingTypeSize>`. This populates the dropdown with the enum's named values (`OneByte`, `TwoBytes`, `FourBytes`, `EightBytes`) automatically.

---

**EnumEditorForm control layout:**

```mermaid
flowchart TD
    bannerBox["bannerBox\n(BannerBox, docked top)"]
    enumNameLabel["enumNameLabel\n(Label: 'Name:')"]
    enumNameTextBox["enumNameTextBox\n(TextBox)"]
    enumUnderlyingTypeSizeLabel["enumUnderlyingTypeSizeLabel\n(Label: 'Size:')"]
    enumUnderlyingTypeSizeComboBox["enumUnderlyingTypeSizeComboBox\n(UnderlyingSizeComboBox)"]
    enumFlagCheckBox["enumFlagCheckBox\n(CheckBox: 'Use Flags Mode')"]
    enumDataGridView["enumDataGridView\n(DataGridView)\nValue | Name"]
    saveButton["saveButton\n(DialogResult.OK)"]
    cancelButton["cancelButton\n(DialogResult.Cancel)"]

    bannerBox --> enumNameLabel
    bannerBox --> enumUnderlyingTypeSizeLabel
    enumNameLabel --> enumNameTextBox
    enumUnderlyingTypeSizeLabel --> enumUnderlyingTypeSizeComboBox
    enumUnderlyingTypeSizeComboBox --- enumFlagCheckBox
    enumFlagCheckBox --> enumDataGridView
    enumDataGridView --> saveButton
    enumDataGridView --> cancelButton
```

Sources: [ReClass.NET/Forms/EnumEditorForm.Designer.cs:31-195]()

---

## EnumSelectionForm

**File:** [ReClass.NET/Forms/EnumSelectionForm.cs:1-107]()

### Constructor and Initialization

`EnumSelectionForm(ReClassNetProject project)` stores the project reference and calls `ShowFilteredEnums()` immediately, populating `itemListBox` with all enums in the project.

### SelectedItem Property

```
public EnumDescription SelectedItem => itemListBox.SelectedItem as EnumDescription;
```

[ReClass.NET/Forms/EnumSelectionForm.cs:15]()

This is the only output of the form. The caller reads it after `ShowDialog()` returns `DialogResult.OK`.

### Live Name Filtering

`filterNameTextBox` is a `PlaceholderTextBox` with placeholder text `"Filter by Enum Name..."`. Any change to its text triggers `filterNameTextBox_TextChanged`, which calls `ShowFilteredEnums()`.

`ShowFilteredEnums()` [ReClass.NET/Forms/EnumSelectionForm.cs:95-105]() filters `project.Enums` using a case-insensitive `IndexOf` on each enum's `Name`, then sets the result as the `DataSource` of `itemListBox`. The list box uses `"Name"` as its `DisplayMember`.

### Button State Management

`itemListBox_SelectedIndexChanged` [ReClass.NET/Forms/EnumSelectionForm.cs:47-50]() enables or disables three controls together whenever the selection changes:

- `selectButton` — confirms the dialog
- `editEnumIconButton` — opens the editor
- `removeEnumIconButton` — deletes the enum from the project

All three are enabled only when `SelectedItem != null`.

### Add Handler

`addEnumIconButton_Click` [ReClass.NET/Forms/EnumSelectionForm.cs:65-80]():

1. Creates a new `EnumDescription { Name = "Enum" }`.
2. Opens `EnumEditorForm` with it.
3. Only if the dialog returns `DialogResult.OK`, calls `project.AddEnum(@enum)` and refreshes the list.

### Edit Handler

`editEnumIconButton_Click` [ReClass.NET/Forms/EnumSelectionForm.cs:52-63]():

Opens `EnumEditorForm` with the currently selected enum. Because `EnumEditorForm.saveButton_Click` mutates the `EnumDescription` object in-place, no further action is required after the dialog closes.

### Remove Handler

`removeEnumIconButton_Click` [ReClass.NET/Forms/EnumSelectionForm.cs:82-93]():

Calls `project.RemoveEnum(@enum)` and refreshes the list. No confirmation is asked.

---

**EnumSelectionForm control layout and data flow:**

```mermaid
flowchart LR
    proj["ReClassNetProject\n.Enums"]
    filter["filterNameTextBox\n(PlaceholderTextBox)"]
    list["itemListBox\n(ListBox)\nDisplayMember=Name"]
    add["addEnumIconButton\n(IconButton)"]
    edit["editEnumIconButton\n(IconButton)"]
    remove["removeEnumIconButton\n(IconButton)"]
    select["selectButton\n(DialogResult.OK)"]
    cancel["cancelButton\n(DialogResult.Cancel)"]
    eef["EnumEditorForm"]

    proj -->|"ShowFilteredEnums()"| list
    filter -->|"TextChanged → ShowFilteredEnums()"| list
    list -->|"SelectedIndexChanged"| select
    list -->|"SelectedIndexChanged"| edit
    list -->|"SelectedIndexChanged"| remove
    add -->|"new EnumDescription"| eef
    edit -->|"SelectedItem"| eef
    eef -->|"project.AddEnum()"| proj
    remove -->|"project.RemoveEnum()"| proj
    select -->|"SelectedItem"| caller["caller (MemoryViewControl)"]
```

Sources: [ReClass.NET/Forms/EnumSelectionForm.cs:1-107](), [ReClass.NET/Forms/EnumSelectionForm.Designer.cs:31-174]()

---

## Data Flow: EnumDescription Mutation

`EnumEditorForm` mutates the `EnumDescription` object directly when Save is clicked. Because `EnumNode` holds a direct reference to the same object, all `EnumNode` instances referencing that enum reflect the change immediately without any further notification.

```mermaid
flowchart TD
    eef["EnumEditorForm\nsaveButton_Click"]
    ed["EnumDescription\n(shared reference)"]
    en1["EnumNode (instance A)\n.Enum → EnumDescription"]
    en2["EnumNode (instance B)\n.Enum → EnumDescription"]

    eef -->|"@enum.Name = ...\n@enum.SetData(...)"| ed
    en1 -->|"holds ref"| ed
    en2 -->|"holds ref"| ed
```

Sources: [ReClass.NET/Forms/EnumEditorForm.cs:59-78](), [ReClass.NET/Nodes/EnumNode.cs:13-32]()

---

## Validation Summary

| Field | Rule | Error Message |
|---|---|---|
| Value column (col 0) | Must parse as `long` | `"'X' is not a valid value."` |
| Name column (col 1) | Must not be null or whitespace | `"Empty names are not allowed."` |
| Name field | No validation enforced | — |
| Underlying size | Must be a valid `UnderlyingTypeSize` (enforced by combo box) | — |

Sources: [ReClass.NET/Forms/EnumEditorForm.cs:80-99]()

---

# Page: Project Management and Data Exchange

# Project Management and Data Exchange

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/DataExchange/ReClass/ReClassClipboard.cs](ReClass.NET/DataExchange/ReClass/ReClassClipboard.cs)
- [ReClass.NET/DataExchange/ReClass/ReClassFile.cs](ReClass.NET/DataExchange/ReClass/ReClassFile.cs)
- [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Constants.cs](ReClass.NET/DataExchange/ReClass/ReClassNetFile.Constants.cs)
- [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs](ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs)
- [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs](ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs)
- [ReClass.NET/DataExchange/ReClass/ReClassNetFile.cs](ReClass.NET/DataExchange/ReClass/ReClassNetFile.cs)
- [ReClass.NET/DataExchange/ReClass/ReClassQtFile.cs](ReClass.NET/DataExchange/ReClass/ReClassQtFile.cs)
- [ReClass.NET/Nodes/ClassUtil.cs](ReClass.NET/Nodes/ClassUtil.cs)
- [ReClass.NET/Project/ReClassNetProject.cs](ReClass.NET/Project/ReClassNetProject.cs)

</details>



This page provides an overview of how ReClass.NET manages its in-memory project state and exchanges that state with persistent storage and other applications. It covers the `ReClassNetProject` container, the native `.rcnet` file format, legacy file format importers, and clipboard-based node transfer.

For detailed coverage of each subsystem, see:
- [ReClassNetProject](#5.1) — the runtime project object
- [ReClass.NET File Format](#5.2) — `.rcnet` save/load and clipboard serialization
- [Legacy File Format Import](#5.3) — `.reclass` and `.reclassqt` importers

---

## Responsibilities and Scope

The project management subsystem is responsible for three things:

1. **Runtime state** — `ReClassNetProject` holds the authoritative list of `ClassNode` and `EnumDescription` objects that the rest of the application reads and mutates.
2. **Persistence** — `ReClassNetFile` serializes that state to and from a ZIP-packaged XML file (`.rcnet`).
3. **Interoperability** — `ReClassFile` and `ReClassQtFile` import data from earlier ReClass variants; `ReClassClipboard` allows node data to flow between ReClass.NET windows via the OS clipboard.

---

## High-Level Component Map

*How the project state and data exchange classes relate to each other.*

```mermaid
flowchart TD
    MainForm["MainForm\n(UI orchestrator)"]
    RCP["ReClassNetProject\n(runtime state)"]
    RCF["ReClassNetFile\n(native .rcnet)"]
    RCLegacy["ReClassFile\n(.reclass legacy)"]
    RCQt["ReClassQtFile\n(.reclassqt legacy)"]
    RCClip["ReClassClipboard\n(clipboard I/O)"]
    ZIP["ZIP archive\n(Data.xml inside)"]
    XmlLegacy["Plain XML file\n(.reclass / .reclassqt)"]
    Clipboard["OS Clipboard\n(custom format)"]

    MainForm -->|"owns"| RCP
    RCP -->|"read/write via"| RCF
    RCF -->|"wraps"| ZIP
    RCP -->|"import only via"| RCLegacy
    RCP -->|"import only via"| RCQt
    RCLegacy -->|"reads"| XmlLegacy
    RCQt -->|"reads"| XmlLegacy
    RCClip -->|"calls SerializeNodesToStream /\nDeserializeNodesFromStream"| RCF
    RCClip -->|"reads/writes"| Clipboard
```

Sources: [ReClass.NET/Project/ReClassNetProject.cs:1-216](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.cs:1-83](), [ReClass.NET/DataExchange/ReClass/ReClassClipboard.cs:1-55](), [ReClass.NET/DataExchange/ReClass/ReClassFile.cs:1-30](), [ReClass.NET/DataExchange/ReClass/ReClassQtFile.cs:1-58]()

---

## ReClassNetProject — Runtime State

`ReClassNetProject` ([ReClass.NET/Project/ReClassNetProject.cs:10-180]()) is the single source of truth for a loaded project. All UI components, code generators, and file I/O operate against this object.

| Member | Type | Purpose |
|---|---|---|
| `Classes` | `IReadOnlyList<ClassNode>` | All class nodes in the project |
| `Enums` | `IReadOnlyList<EnumDescription>` | All enum descriptors |
| `CustomData` | `CustomDataMap` | Plugin-specific key-value storage |
| `TypeMapping` | `CppTypeMapping` | C++ type overrides for code generation |
| `Path` | `string` | File system path of the last save/load |
| `ClassAdded` | event | Fired when a class is added |
| `ClassRemoved` | event | Fired when a class is removed |
| `EnumAdded` | event | Fired when an enum is added |
| `EnumRemoved` | event | Fired when an enum is removed |

Key mutating methods:

| Method | Behavior |
|---|---|
| `AddClass(ClassNode)` | Appends to `classes`, subscribes `NodesChanged_Handler`, fires `ClassAdded` |
| `Remove(ClassNode)` | Throws `ClassReferencedException` if other classes reference it |
| `RemoveUnusedClasses()` | Removes classes with no inbound references that contain only hex nodes |
| `AddEnum(EnumDescription)` | Appends to `enums`, fires `EnumAdded` |
| `RemoveEnum(EnumDescription)` | Throws `EnumReferencedException` if `EnumNode`s reference it |
| `Clear()` | Removes all classes and enums, fires all removal events |
| `ContainsClass(Guid)` | UUID-based existence check |
| `GetClassByUuid(Guid)` | UUID-based lookup |

Sources: [ReClass.NET/Project/ReClassNetProject.cs:10-180]()

---

## File Format Overview

### Native Format: `.rcnet`

The `.rcnet` file is a ZIP archive containing a single entry named `Data.xml`. The XML root element is `<reclass>` and carries a `version` attribute and a `type` (platform) attribute.

```mermaid
flowchart LR
    RCNET[".rcnet file\n(ZIP archive)"]
    DataXml["Data.xml\n(XML document)"]
    Root["&lt;reclass version=... type=...&gt;"]
    CustomData["&lt;custom_data&gt;"]
    TypeMapping["&lt;type_mapping&gt;"]
    Enums["&lt;enums&gt;\n  &lt;enum name size flags&gt;\n    &lt;item name value/&gt;\n  &lt;/enum&gt;"]
    Classes["&lt;classes&gt;\n  &lt;class uuid name comment address&gt;\n    &lt;node type name .../&gt;\n  &lt;/class&gt;"]

    RCNET --> DataXml
    DataXml --> Root
    Root --> CustomData
    Root --> TypeMapping
    Root --> Enums
    Root --> Classes
```

Sources: [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Constants.cs:1-43](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs:23-45](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs:25-131]()

### Node Type Serialization

`ReClassNetFile` maintains two static dictionaries that map between .NET `Type` objects and their XML string identifiers:

- `buildInStringToTypeMap` — used during **load** to convert the `type` attribute string to a `Type`
- `buildInTypeToStringMap` — used during **save** to convert a `Type` back to a string; it is the inverse of the above

[ReClass.NET/DataExchange/ReClass/ReClassNetFile.cs:39-81]() lists all registered built-in node types. The static constructor [ReClass.NET/DataExchange/ReClass/ReClassNetFile.cs:22-37]() adds legacy and renamed entries (e.g., `"VTableNode"` → `VirtualMethodTableNode`) so older files continue to load correctly.

### Per-Node XML Attributes

| Node kind | Extra XML attributes / children |
|---|---|
| All nodes | `name`, `comment`, `hidden` |
| `BaseClassWrapperNode` | `reference` (UUID of the inner `ClassNode`) |
| `BaseWrapperNode` (non-class) | nested `<node>` child element |
| `VirtualMethodTableNode` | `<method>` child elements |
| `UnionNode` | nested `<node>` child elements |
| `BaseWrapperArrayNode` | `count` |
| `BaseTextNode` | `length` |
| `BitFieldNode` | `bits` |
| `FunctionNode` | `signature`, `reference` (UUID of `BelongsToClass`) |
| `EnumNode` | `reference` (name of the `EnumDescription`) |

Sources: [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs:79-177](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs:134-307]()

---

## Serialization and Deserialization Flow

*How `ReClassNetFile.Save` and `ReClassNetFile.Load` process a project.*

```mermaid
sequenceDiagram
    participant Caller
    participant RCF as "ReClassNetFile"
    participant ZIP as "ZipArchive"
    participant XML as "XDocument (Data.xml)"
    participant RCP as "ReClassNetProject"

    Note over Caller,RCP: Save path
    Caller->>RCF: "Save(filePath, logger)"
    RCF->>ZIP: "CreateEntry(\"Data.xml\")"
    RCF->>XML: "Build XDocument from project.Classes / Enums / CustomData / TypeMapping"
    RCF->>XML: "CreateClassElements → CreateElementFromNode (recursive)"
    RCF->>ZIP: "document.Save(entryStream)"

    Note over Caller,RCP: Load path
    Caller->>RCF: "Load(filePath, logger)"
    RCF->>ZIP: "GetEntry(\"Data.xml\")"
    RCF->>XML: "XDocument.Load(entryStream)"
    RCF->>RCP: "CustomData.Deserialize / TypeMapping.Deserialize"
    RCF->>RCP: "AddEnum for each <enum>"
    RCF->>RCP: "AddClass for each <class> (first pass, no children)"
    RCF->>RCP: "CreateNodeFromElement (second pass, fill children)"
```

Sources: [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs:18-131](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs:16-45]()

The two-pass load strategy (first create all `ClassNode` shells, then populate children) ensures that forward class references within the XML are resolved correctly.

---

## Clipboard Transfer

`ReClassClipboard` ([ReClass.NET/DataExchange/ReClass/ReClassClipboard.cs:1-55]()) transfers node data between ReClass.NET instances using a custom Windows clipboard format identified by the string `"ReClass.NET::Nodes"`.

| Method | What it does |
|---|---|
| `ContainsNodes` | Returns `true` if the clipboard contains data in the custom format |
| `Copy(nodes, logger)` | Calls `ReClassNetFile.SerializeNodesToStream` into a `MemoryStream`, stores bytes on clipboard |
| `Paste(templateProject, logger)` | Reads bytes from clipboard, calls `ReClassNetFile.DeserializeNodesFromStream` |

`SerializeNodesToStream` ([ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs:179-240]()) builds a temporary `ReClassNetProject`, walks the node graph recursively to collect all referenced `ClassNode` objects, and serializes everything. Non-class nodes are wrapped in a synthetic class named `__Serialization_Class__`.

`DeserializeNodesFromStream` ([ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs:315-339]()) loads into a temporary project seeded with the caller's existing classes (to resolve references), then separates the output into new `ClassNode` objects and raw `BaseNode` objects from the synthetic serialization class.

Sources: [ReClass.NET/DataExchange/ReClass/ReClassClipboard.cs:1-55](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs:179-240](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs:315-339]()

---

## Legacy Format Importers

Both legacy importers implement `IReClassImport` and populate an existing `ReClassNetProject`. Neither supports saving.

### `ReClassFile` — `.reclass` format

[ReClass.NET/DataExchange/ReClass/ReClassFile.cs:1-359]()

ReClass 2011–2016 files are plain XML. Node types are stored as integer indices. `ReClassFile` selects between two type index arrays based on a version comment at the top of the document:

| Version comment prefix | Type array |
|---|---|
| `reclass 2011`, `reclass 2013` | `typeMap2013` (30 entries) |
| `reclass 2015`, `reclass 2016` | `typeMap2016` (35 entries) |

Address strings from legacy files (e.g., `"game.exe" + *0x12345678`) are rewritten by `TransformAddressString` into the ReClass.NET expression format (e.g., `<game.exe> + [0x12345678]`).

### `ReClassQtFile` — `.reclassqt` format

[ReClass.NET/DataExchange/ReClass/ReClassQtFile.cs:1-184]()

ReClassQt files are also plain XML but use a `ClassId` attribute for class identity (instead of `Name`). Classes are nested under `<Namespace>` elements. The type map has 22 entries. Address dereference is controlled by a `DerefTwice` attribute on the class element.

### Legacy Node Type Migration

Both importers handle `ClassPointerNode` and `ClassInstanceArrayNode` — node types that were removed in ReClass.NET — by calling `GetEquivalentNode` to substitute a supported type at load time.

Sources: [ReClass.NET/DataExchange/ReClass/ReClassFile.cs:28-87](), [ReClass.NET/DataExchange/ReClass/ReClassQtFile.cs:53-89](), [ReClass.NET/DataExchange/ReClass/ReClassFile.cs:278-356]()

---

## Interface Summary

```mermaid
classDiagram
    class IReClassImport {
        +Load(filePath, logger)
    }
    class IReClassExport {
        +Save(filePath, logger)
    }
    class ReClassNetFile {
        +Load(filePath, logger)
        +Load(stream, logger)
        +Save(filePath, logger)
        +Save(stream, logger)
        +SerializeNodesToStream(output, nodes, logger)$
        +DeserializeNodesFromStream(input, templateProject, logger)$
    }
    class ReClassFile {
        +Load(filePath, logger)
    }
    class ReClassQtFile {
        +Load(filePath, logger)
    }
    class ReClassClipboard {
        +ContainsNodes$
        +Copy(nodes, logger)$
        +Paste(templateProject, logger)$
    }
    class ReClassNetProject {
        +Classes
        +Enums
        +CustomData
        +TypeMapping
        +AddClass()
        +Remove()
        +AddEnum()
        +RemoveEnum()
        +Clear()
    }

    IReClassImport <|.. ReClassNetFile
    IReClassExport <|.. ReClassNetFile
    IReClassImport <|.. ReClassFile
    IReClassImport <|.. ReClassQtFile
    ReClassNetFile --> ReClassNetProject
    ReClassFile --> ReClassNetProject
    ReClassQtFile --> ReClassNetProject
    ReClassClipboard ..> ReClassNetFile : "uses static methods"
```

Sources: [ReClass.NET/DataExchange/ReClass/ReClassNetFile.cs:11](), [ReClass.NET/DataExchange/ReClass/ReClassFile.cs:14](), [ReClass.NET/DataExchange/ReClass/ReClassQtFile.cs:14](), [ReClass.NET/DataExchange/ReClass/ReClassClipboard.cs:1-55](), [ReClass.NET/Project/ReClassNetProject.cs:10-50]()

---

# Page: ReClassNetProject

# ReClassNetProject

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/DataExchange/ReClass/ReClassClipboard.cs](ReClass.NET/DataExchange/ReClass/ReClassClipboard.cs)
- [ReClass.NET/DataExchange/ReClass/ReClassFile.cs](ReClass.NET/DataExchange/ReClass/ReClassFile.cs)
- [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Constants.cs](ReClass.NET/DataExchange/ReClass/ReClassNetFile.Constants.cs)
- [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs](ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs)
- [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs](ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs)
- [ReClass.NET/DataExchange/ReClass/ReClassNetFile.cs](ReClass.NET/DataExchange/ReClass/ReClassNetFile.cs)
- [ReClass.NET/DataExchange/ReClass/ReClassQtFile.cs](ReClass.NET/DataExchange/ReClass/ReClassQtFile.cs)
- [ReClass.NET/Nodes/BaseContainerNode.cs](ReClass.NET/Nodes/BaseContainerNode.cs)
- [ReClass.NET/Nodes/BaseWrapperNode.cs](ReClass.NET/Nodes/BaseWrapperNode.cs)
- [ReClass.NET/Nodes/ClassUtil.cs](ReClass.NET/Nodes/ClassUtil.cs)
- [ReClass.NET/Project/ReClassNetProject.cs](ReClass.NET/Project/ReClassNetProject.cs)

</details>



`ReClassNetProject` is the central in-memory state object for a ReClass.NET session. It owns the complete list of `ClassNode` structures and `EnumDescription` definitions that the user is working with, exposes change events for the UI to react to, and carries plugin-extension data (`CustomDataMap`) and C++ type configuration (`CppTypeMapping`) that travel with the project when it is saved and loaded.

This page covers the `ReClassNetProject` class itself. For how the project is persisted to and loaded from disk, see the `.rcnet` file format page ([5.2](#5.2)). For legacy file import, see [5.3](#5.3).

---

## Class Overview

**File:** [ReClass.NET/Project/ReClassNetProject.cs]()

`ReClassNetProject` implements `IDisposable`. Its primary state is two private `List<T>` collections exposed as read-only interfaces:

| Member | Type | Purpose |
|--------|------|---------|
| `classes` (private) | `List<ClassNode>` | Backing store for all class structures |
| `enums` (private) | `List<EnumDescription>` | Backing store for all enum definitions |
| `Classes` | `IReadOnlyList<ClassNode>` | Public read-only view of classes |
| `Enums` | `IReadOnlyList<EnumDescription>` | Public read-only view of enums |
| `Path` | `string` | File system path of the open project file |
| `CustomData` | `CustomDataMap` | Key-value store for plugin-defined project data |
| `TypeMapping` | `CppTypeMapping` | C++ type name overrides for code generation |

Sources: [ReClass.NET/Project/ReClassNetProject.cs:1-50]()

---

## Collections and Events

**Class diagram of `ReClassNetProject` and its direct dependencies:**

```mermaid
classDiagram
    class ReClassNetProject {
        +IReadOnlyList~ClassNode~ Classes
        +IReadOnlyList~EnumDescription~ Enums
        +string Path
        +CustomDataMap CustomData
        +CppTypeMapping TypeMapping
        +ClassAdded: ClassesChangedEvent
        +ClassRemoved: ClassesChangedEvent
        +EnumAdded: EnumsChangedEvent
        +EnumRemoved: EnumsChangedEvent
        +AddClass(ClassNode)
        +Remove(ClassNode)
        +ContainsClass(Guid) bool
        +GetClassByUuid(Guid) ClassNode
        +RemoveUnusedClasses()
        +AddEnum(EnumDescription)
        +RemoveEnum(EnumDescription)
        +Clear()
        +Dispose()
    }
    class CustomDataMap {
        +Serialize(string) XElement
        +Deserialize(XElement)
    }
    class CppTypeMapping {
        +Serialize(string) XElement
        +Deserialize(XElement)
    }
    class ClassNode {
        +Guid Uuid
        +string Name
        +string AddressFormula
        +NodesChanged: event
    }
    class EnumDescription {
        +string Name
        +UnderlyingTypeSize Size
        +bool UseFlagsMode
        +Dictionary~string,long~ Values
    }
    ReClassNetProject "1" --> "*" ClassNode : classes
    ReClassNetProject "1" --> "*" EnumDescription : enums
    ReClassNetProject --> CustomDataMap : CustomData
    ReClassNetProject --> CppTypeMapping : TypeMapping
```

Sources: [ReClass.NET/Project/ReClassNetProject.cs:1-50]()

---

## Change Events

`ReClassNetProject` fires four events to notify subscribers (primarily `MainForm`) when its collections change:

| Delegate Type | Events | Parameter |
|---------------|--------|-----------|
| `ClassesChangedEvent` | `ClassAdded`, `ClassRemoved` | `ClassNode sender` |
| `EnumsChangedEvent` | `EnumAdded`, `EnumRemoved` | `EnumDescription sender` |

The internal `NodesChanged_Handler` is subscribed to every `ClassNode.NodesChanged` event when a class is added via `AddClass`. When any class's node layout changes, this handler calls `UpdateOffsets()` on **all** classes in the project to keep offsets consistent across the board.

```mermaid
sequenceDiagram
    participant Caller
    participant ReClassNetProject
    participant ClassNode
    participant Subscriber

    Caller->>ReClassNetProject: AddClass(node)
    ReClassNetProject->>ClassNode: subscribe NodesChanged_Handler
    ReClassNetProject->>Subscriber: ClassAdded(node)

    ClassNode->>ReClassNetProject: NodesChanged_Handler(sender)
    ReClassNetProject->>ReClassNetProject: ForEach classes => UpdateOffsets()

    Caller->>ReClassNetProject: Remove(node)
    ReClassNetProject->>ReClassNetProject: GetClassReferences(node)
    alt references found
        ReClassNetProject-->>Caller: throws ClassReferencedException
    else no references
        ReClassNetProject->>ClassNode: unsubscribe NodesChanged_Handler
        ReClassNetProject->>Subscriber: ClassRemoved(node)
    end
```

Sources: [ReClass.NET/Project/ReClassNetProject.cs:51-130]()

---

## Class Management Methods

### `AddClass(ClassNode node)`

Appends the node to the `classes` list, wires up the `NodesChanged_Handler`, and fires `ClassAdded`.

### `ContainsClass(Guid uuid)` / `GetClassByUuid(Guid uuid)`

Both methods traverse `classes` matching by `ClassNode.Uuid`. These are the primary lookup mechanisms used during file load to resolve cross-class references (e.g., pointer targets).

### `Remove(ClassNode node)`

Before removing, `GetClassReferences(node)` scans all other classes for `BaseWrapperNode` children whose `ResolveMostInnerNode()` resolves to `node`. If any are found, a `ClassReferencedException` is thrown with the list of referencing classes. This prevents broken references.

### `RemoveUnusedClasses()`

Removes any class that satisfies both conditions:
1. No other class has a `BaseWrapperNode` pointing to it.
2. All of its own child nodes are `BaseHexNode` instances (i.e., unanalyzed padding).

This is a housekeeping utility used after pasting or importing nodes.

Sources: [ReClass.NET/Project/ReClassNetProject.cs:51-145]()

---

## Enum Management Methods

### `AddEnum(EnumDescription @enum)`

Appends to `enums` and fires `EnumAdded`.

### `RemoveEnum(EnumDescription @enum)`

`GetEnumReferences(@enum)` searches all classes for `EnumNode` children (direct or wrapped) whose `Enum` property points to the target `EnumDescription`. If any are found, `EnumReferencedException` is thrown. The exception carries both the `EnumDescription` and the distinct set of referencing `ClassNode` instances.

Sources: [ReClass.NET/Project/ReClassNetProject.cs:146-180]()

---

## Reference Safety Exceptions

Two exception types enforce referential integrity:

```mermaid
classDiagram
    class ClassReferencedException {
        +ClassNode ClassNode
        +IEnumerable~ClassNode~ References
    }
    class EnumReferencedException {
        +EnumDescription Enum
        +IEnumerable~ClassNode~ References
    }
    Exception <|-- ClassReferencedException
    Exception <|-- EnumReferencedException
```

Both are defined in the same file as `ReClassNetProject`:

- `ClassReferencedException` — [ReClass.NET/Project/ReClassNetProject.cs:182-197]()
- `EnumReferencedException` — [ReClass.NET/Project/ReClassNetProject.cs:199-214]()

---

## `CustomDataMap` — Plugin Data Storage

`CustomData` is a `CustomDataMap` instance attached to every project. It acts as a string-to-string key-value store intended for plugins to persist project-scoped state. The recommended key format is `{PluginName}_{KeyName}` to avoid collisions.

`CustomDataMap` has `Serialize(elementName)` and `Deserialize(XElement)` methods. These are called directly during `.rcnet` file save/load:

- **Save:** `project.CustomData.Serialize(XmlCustomDataElement)` — [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs:37]()
- **Load:** `project.CustomData.Deserialize(customDataElement)` — [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs:59]()

Sources: [ReClass.NET/Project/ReClassNetProject.cs:29-38](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs:56-60](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs:37]()

---

## `CppTypeMapping` — C++ Type Name Configuration

`TypeMapping` is a `CppTypeMapping` instance that maps ReClass.NET node types to their C++ type name strings (e.g., `Int32Node` → `"int"`). It is used by `CppCodeGenerator` during code export (see [7.1](#7.1)).

Like `CustomData`, it round-trips through the `.rcnet` XML:

- **Save:** `project.TypeMapping.Serialize(XmlTypeMappingElement)` — [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs:38]()
- **Load:** `project.TypeMapping.Deserialize(typeMappingElement)` — [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs:65]()

Sources: [ReClass.NET/Project/ReClassNetProject.cs:33-39](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs:62-66](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs:38]()

---

## Project Lifecycle and Consumers

The diagram below maps the key operations on `ReClassNetProject` to the code entities that invoke them:

```mermaid
flowchart TD
    MainForm["MainForm\n(UI orchestrator)"]
    ReClassNetFile["ReClassNetFile\n(.rcnet load/save)"]
    ReClassFile["ReClassFile\n(.reclass import)"]
    ReClassQtFile["ReClassQtFile\n(.reclassqt import)"]
    ReClassClipboard["ReClassClipboard\n(Copy/Paste)"]
    CppCodeGenerator["CppCodeGenerator\n(code export)"]
    EnumEditorForm["EnumEditorForm\n(enum UI)"]
    ScannerForm["ScannerForm\n(scanner)"]

    MainForm -->|"SetProject\nAddClass\nRemove\nClear"| RCP["ReClassNetProject"]
    ReClassNetFile -->|"AddClass\nAddEnum\nContainsClass\nGetClassByUuid"| RCP
    ReClassFile -->|"AddClass"| RCP
    ReClassQtFile -->|"AddClass"| RCP
    ReClassClipboard -->|"DeserializeNodesFromStream\n(uses temp project)"| RCP
    CppCodeGenerator -->|"Classes\nEnums\nTypeMapping"| RCP
    EnumEditorForm -->|"AddEnum\nRemoveEnum"| RCP
    ScannerForm -->|"Classes (address lookup)"| RCP
```

### `Dispose()` and `Clear()`

`Dispose()` calls `Clear()`, which:
1. Copies both `classes` and `enums` to temporary lists.
2. Empties both backing lists.
3. Fires `ClassRemoved` / `EnumRemoved` for every item to allow subscribers to clean up.
4. `Dispose()` additionally nulls all four event delegates.

Sources: [ReClass.NET/Project/ReClassNetProject.cs:40-102](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs:18-132](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs:23-45](), [ReClass.NET/DataExchange/ReClass/ReClassClipboard.cs:39-53]()

---

# Page: ReClass.NET File Format

# ReClass.NET File Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/DataExchange/ReClass/ReClassClipboard.cs](ReClass.NET/DataExchange/ReClass/ReClassClipboard.cs)
- [ReClass.NET/DataExchange/ReClass/ReClassFile.cs](ReClass.NET/DataExchange/ReClass/ReClassFile.cs)
- [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Constants.cs](ReClass.NET/DataExchange/ReClass/ReClassNetFile.Constants.cs)
- [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs](ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs)
- [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs](ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs)
- [ReClass.NET/DataExchange/ReClass/ReClassNetFile.cs](ReClass.NET/DataExchange/ReClass/ReClassNetFile.cs)
- [ReClass.NET/DataExchange/ReClass/ReClassQtFile.cs](ReClass.NET/DataExchange/ReClass/ReClassQtFile.cs)
- [ReClass.NET/Nodes/ClassUtil.cs](ReClass.NET/Nodes/ClassUtil.cs)
- [ReClass.NET/Project/ReClassNetProject.cs](ReClass.NET/Project/ReClassNetProject.cs)

</details>



This page documents the `.rcnet` native project file format, its internal XML structure, the type serialization maps, and the `ReClassClipboard` helper used for copy/paste of nodes. For the in-memory project model that this format persists, see [ReClassNetProject](#5.1). For legacy `.reclass` and `.reclassqt` import formats, see [Legacy File Format Import](#5.3).

---

## Overview

A `.rcnet` file is a ZIP archive containing a single XML data file. The `ReClassNetFile` class (split across four partial class files) handles all reading and writing. The `ReClassClipboard` class reuses the same serialization pipeline for clipboard operations.

| Class | Role |
|---|---|
| `ReClassNetFile` | Reads and writes `.rcnet` files; also provides static stream-based serialization helpers |
| `ReClassClipboard` | Wraps `ReClassNetFile`'s stream helpers to copy/paste nodes via the Windows clipboard |

Sources: [ReClass.NET/DataExchange/ReClass/ReClassNetFile.cs:1-83](), [ReClass.NET/DataExchange/ReClass/ReClassClipboard.cs:1-55]()

---

## Archive Structure

The `.rcnet` file extension maps to a standard ZIP archive. `ReClassNetFile.Save` creates the archive, adds a single entry named `Data.xml` (constant `DataFileName`), and writes the XML document into it. `ReClassNetFile.Load` reverses this: opens the archive, retrieves `Data.xml`, and parses it as an `XDocument`.

**Archive layout:**

```
my_project.rcnet  (ZIP archive)
└── Data.xml      (XML document)
```

If `Data.xml` is missing or malformed, `Load` throws a `FormatException`.

Sources: [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Constants.cs:12-12](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs:30-38](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs:23-45]()

---

## XML Document Structure

The root element is `<reclass>`. All element and attribute names are defined as string constants in `ReClassNetFile.Constants.cs`.

**XML structure diagram:**

```mermaid
graph TD
  root["&lt;reclass version='' type=''&gt;"]
  custom["&lt;custom_data&gt;"]
  typemap["&lt;type_mapping&gt;"]
  enums["&lt;enums&gt;"]
  classes["&lt;classes&gt;"]
  enum["&lt;enum name='' size='' flags=''&gt;"]
  item["&lt;item name='' value=''&gt;"]
  class_["&lt;class uuid='' name='' comment='' address=''&gt;"]
  node["&lt;node type='' name='' comment='' hidden=''&gt;"]
  method["&lt;method name='' comment='' hidden=''&gt;"]

  root --> custom
  root --> typemap
  root --> enums
  root --> classes
  enums --> enum
  enum --> item
  classes --> class_
  class_ --> node
  node --> method
```

Sources: [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Constants.cs:16-43](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs:30-44]()

### Root Element Attributes

| Attribute constant | XML name | Value |
|---|---|---|
| `XmlVersionAttribute` | `version` | `uint` version number (e.g. `0x00010001`) |
| `XmlPlatformAttribute` | `type` | `Constants.Platform` (`"x86"` or `"x64"`) |

A version compatibility check is performed on load using a critical-bits mask:

```
FileVersionCriticalMask = 0xFFFF0000
```

If the file's major version component (upper 16 bits) is higher than the application's `FileVersion`, loading is aborted with a `FormatException`. A mismatched platform logs a warning but does not abort.

Sources: [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Constants.cs:9-10](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs:44-53]()

### `<custom_data>` and `<type_mapping>` Elements

These are delegated to the project's sub-objects:

- `project.CustomData.Serialize(XmlCustomDataElement)` / `project.CustomData.Deserialize(customDataElement)` — plugin key-value storage.
- `project.TypeMapping.Serialize(XmlTypeMappingElement)` / `project.TypeMapping.Deserialize(typeMappingElement)` — C++ type name overrides.

Sources: [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs:37-38](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs:56-66]()

### `<enums>` Element

Each `<enum>` child element carries:

| Attribute | Type | Description |
|---|---|---|
| `name` | string | Enum name |
| `size` | `EnumDescription.UnderlyingTypeSize` | Underlying integer width |
| `flags` | bool | Whether flags mode is active |

Each `<item>` child inside an `<enum>` carries `name` (string) and `value` (`long`).

On load, each enum is reconstructed as an `EnumDescription` and added to the project via `project.AddEnum`.

Sources: [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs:47-59](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs:68-94]()

### `<classes>` and `<class>` Elements

Each `<class>` element attributes:

| Attribute | Description |
|---|---|
| `uuid` | `Guid` identifying the class; used as cross-reference key |
| `name` | Display name |
| `comment` | User comment |
| `address` | Address formula string |

Classes are loaded in two passes: first all `<class>` stubs are created and registered via `project.AddClass`, then node children are populated. This allows forward references between classes.

Sources: [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs:96-131](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs:62-77]()

### `<node>` Elements

Each `<node>` always carries:

| Attribute | Description |
|---|---|
| `type` | String type identifier looked up in `buildInStringToTypeMap` |
| `name` | Node name |
| `comment` | Node comment |
| `hidden` | bool |

Additional attributes are written conditionally based on node type:

| Node type | Extra attribute(s) |
|---|---|
| `BaseClassWrapperNode` | `reference` (target class UUID) |
| `BaseWrapperNode` (non-class) | Inline child `<node>` element |
| `VirtualMethodTableNode` | `<method>` child elements |
| `UnionNode` | Recursive `<node>` children |
| `BaseWrapperArrayNode` | `count` |
| `BaseTextNode` | `length` |
| `BitFieldNode` | `bits` |
| `FunctionNode` | `reference` (class UUID), `signature` |
| `EnumNode` | `reference` (enum name string) |

Sources: [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs:79-177](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs:134-307]()

---

## Node Type Serialization Maps

`ReClassNetFile` maintains two static dictionaries for converting between node `Type` objects and their XML string identifiers.

**Type map construction diagram:**

```mermaid
flowchart LR
  buildInStringToTypeMap["buildInStringToTypeMap\nDictionary&lt;string,Type&gt;"]
  buildInTypeToStringMap["buildInTypeToStringMap\nDictionary&lt;Type,string&gt;"]
  nodeTypes["Node type array\n(typeof(BoolNode), typeof(FloatNode), ...)"]
  aliases["Static constructor aliases\n(e.g. 'UTF8TextNode' -> Utf8TextNode)\n(e.g. 'VTableNode' -> VirtualMethodTableNode)"]
  legacyTypes["Legacy node types\n(ClassPointerNode, ClassInstanceArrayNode, ClassPointerArrayNode)"]

  nodeTypes -- "t.Name -> t" --> buildInStringToTypeMap
  buildInStringToTypeMap -- "invert" --> buildInTypeToStringMap
  aliases --> buildInStringToTypeMap
  legacyTypes --> buildInStringToTypeMap
```

Sources: [ReClass.NET/DataExchange/ReClass/ReClassNetFile.cs:22-81]()

### Forward (read) map: `buildInStringToTypeMap`

Built from the node type array using each type's `.Name` property. The static constructor adds additional mappings for renamed types and legacy type aliases:

| XML string | Mapped type | Reason |
|---|---|---|
| `"UTF8TextNode"` | `Utf8TextNode` | Class was renamed |
| `"UTF8TextPtrNode"` | `Utf8TextPtrNode` | Class was renamed |
| `"UTF16TextNode"` | `Utf16TextNode` | Class was renamed |
| `"UTF16TextPtrNode"` | `Utf16TextPtrNode` | Class was renamed |
| `"UTF32TextNode"` | `Utf32TextNode` | Class was renamed |
| `"UTF32TextPtrNode"` | `Utf32TextPtrNode` | Class was renamed |
| `"VTableNode"` | `VirtualMethodTableNode` | Class was renamed |
| `"ClassInstanceArrayNode"` | `ClassInstanceArrayNode` | Legacy node type |
| `"ClassPtrArrayNode"` | `ClassPointerArrayNode` | Legacy node type |
| `"ClassPtrNode"` | `ClassPointerNode` | Legacy node type |

### Reverse (write) map: `buildInTypeToStringMap`

Derived automatically as the inverse of `buildInStringToTypeMap`. Since aliases map multiple strings to the same type, the inverse is computed from the primary entries; any type not present in `buildInTypeToStringMap` causes the node to be skipped with an error log.

Sources: [ReClass.NET/DataExchange/ReClass/ReClassNetFile.cs:22-81]()

---

## Load and Save Methods

**Load / Save call flow:**

```mermaid
sequenceDiagram
  participant Caller
  participant ReClassNetFile
  participant ZipArchive
  participant XDocument
  participant project as "ReClassNetProject"

  Caller->>ReClassNetFile: "Load(filePath, logger)"
  ReClassNetFile->>ZipArchive: "Open archive, get Data.xml entry"
  ZipArchive-->>ReClassNetFile: "Stream"
  ReClassNetFile->>XDocument: "XDocument.Load(stream)"
  ReClassNetFile->>ReClassNetFile: "Check version, platform"
  ReClassNetFile->>project: "CustomData.Deserialize"
  ReClassNetFile->>project: "TypeMapping.Deserialize"
  ReClassNetFile->>project: "AddEnum (for each enum element)"
  ReClassNetFile->>project: "AddClass (pass 1: stubs)"
  ReClassNetFile->>ReClassNetFile: "CreateNodeFromElement (pass 2: nodes)"
  ReClassNetFile->>project: "classNode.AddNodes"

  Caller->>ReClassNetFile: "Save(filePath, logger)"
  ReClassNetFile->>ZipArchive: "Create archive, create Data.xml entry"
  ReClassNetFile->>XDocument: "Build document tree"
  ReClassNetFile->>XDocument: "document.Save(stream)"
```

Sources: [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs:18-131](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs:16-45]()

### `CreateNodeFromElement` (read path)

[ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs:134-307]()

The method first checks `CustomNodeSerializer.GetReadConverter(element)` for plugin-provided converters. If none matches, it looks up the `type` attribute in `buildInStringToTypeMap` and calls `BaseNode.CreateInstanceFromType`. After construction it populates common attributes (`Name`, `Comment`, `IsHidden`) and then applies type-specific logic via a `switch` statement.

UUID parsing supports both full GUID strings and 24-character Base64-encoded GUIDs for compactness [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs:309-313]().

### `CreateElementFromNode` (write path)

[ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs:79-177]()

Mirrors `CreateNodeFromElement`. First checks `CustomNodeSerializer.GetWriteConverter(node)`, then falls back to `buildInTypeToStringMap`. Sets common attributes, then appends type-specific attributes and child elements.

---

## Stream-Based Serialization Helpers

Two static methods allow serialization without an on-disk file, used by `ReClassClipboard` and internally during clipboard copy/paste.

### `SerializeNodesToStream`

[ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs:179-240]()

Accepts an `IEnumerable<BaseNode>` and a target `Stream`. It:

1. Creates a temporary `ReClassNetProject`.
2. Recursively walks any `BaseWrapperNode`s to collect all referenced `ClassNode`s.
3. Wraps non-`ClassNode` items in a sentinel class named `__Serialization_Class__` (constant `SerializationClassName`).
4. Saves the temporary project to the stream as a standard `.rcnet` ZIP payload.

### `DeserializeNodesFromStream`

[ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs:315-339]()

The reverse operation. Takes a `Stream` and an optional `templateProject` for resolving pre-existing class references. Returns a tuple:

- `List<ClassNode>` — classes that were embedded in the stream and not already in `templateProject`.
- `List<BaseNode>` — non-class nodes extracted from the `__Serialization_Class__` sentinel.

---

## `ReClassClipboard`

`ReClassClipboard` stores serialized node data on the Windows clipboard under the custom format string `"ReClass.NET::Nodes"`.

```mermaid
flowchart LR
  Copy["ReClassClipboard.Copy\n(nodes, logger)"]
  Paste["ReClassClipboard.Paste\n(templateProject, logger)"]
  Serialize["ReClassNetFile.SerializeNodesToStream"]
  Deserialize["ReClassNetFile.DeserializeNodesFromStream"]
  ClipboardAPI["System.Windows.Forms.Clipboard"]

  Copy --> Serialize
  Serialize --> ClipboardAPI
  ClipboardAPI --> Paste
  Paste --> Deserialize
```

| Method | Behavior |
|---|---|
| `Copy(nodes, logger)` | Serializes nodes to a `MemoryStream`, stores bytes on the clipboard as `"ReClass.NET::Nodes"` |
| `Paste(templateProject, logger)` | Reads bytes from the clipboard, deserializes with `DeserializeNodesFromStream`; returns empty lists if clipboard contains no recognized data |
| `ContainsNodes` (static property) | Checks `Clipboard.ContainsData(ClipboardFormat)` |

Sources: [ReClass.NET/DataExchange/ReClass/ReClassClipboard.cs:1-55]()

---

## Plugin Extensibility

During both read and write, `ReClassNetFile` delegates to `CustomNodeSerializer` before falling back to the built-in type maps:

- `CustomNodeSerializer.GetReadConverter(element)` — returns a converter that implements `CreateNodeFromElement` for plugin-defined node types.
- `CustomNodeSerializer.GetWriteConverter(node)` — returns a converter that implements `CreateElementFromNode`.

If either returns `null`, the built-in maps are used. This allows plugins to add new serializable node types without modifying `ReClassNetFile` directly.

Sources: [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs:141-155](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs:86-103]()

---

## Constants Reference

All XML element and attribute names are defined as `public const string` in `ReClassNetFile.Constants.cs`:

| Constant | Value | Used for |
|---|---|---|
| `FileExtension` | `".rcnet"` | File filter in dialogs |
| `DataFileName` | `"Data.xml"` | ZIP entry name |
| `FileVersion` | `0x00010001` | Written to `version` attribute |
| `FileVersionCriticalMask` | `0xFFFF0000` | Compatibility check mask |
| `SerializationClassName` | `"__Serialization_Class__"` | Sentinel class for stream serialization |
| `XmlRootElement` | `"reclass"` | Root XML element |
| `XmlClassesElement` | `"classes"` | Classes container |
| `XmlClassElement` | `"class"` | Individual class |
| `XmlNodeElement` | `"node"` | Individual node |
| `XmlMethodElement` | `"method"` | VTable method entry |
| `XmlEnumsElement` | `"enums"` | Enums container |
| `XmlEnumElement` | `"enum"` | Individual enum |
| `XmlItemElement` | `"item"` | Enum value entry |
| `XmlUuidAttribute` | `"uuid"` | Class identity |
| `XmlReferenceAttribute` | `"reference"` | Cross-reference to class UUID or enum name |

Sources: [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Constants.cs:1-43]()

---

# Page: Legacy File Format Import

# Legacy File Format Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/DataExchange/ReClass/ReClassClipboard.cs](ReClass.NET/DataExchange/ReClass/ReClassClipboard.cs)
- [ReClass.NET/DataExchange/ReClass/ReClassFile.cs](ReClass.NET/DataExchange/ReClass/ReClassFile.cs)
- [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Constants.cs](ReClass.NET/DataExchange/ReClass/ReClassNetFile.Constants.cs)
- [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs](ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs)
- [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs](ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs)
- [ReClass.NET/DataExchange/ReClass/ReClassNetFile.cs](ReClass.NET/DataExchange/ReClass/ReClassNetFile.cs)
- [ReClass.NET/DataExchange/ReClass/ReClassQtFile.cs](ReClass.NET/DataExchange/ReClass/ReClassQtFile.cs)
- [ReClass.NET/Nodes/ClassUtil.cs](ReClass.NET/Nodes/ClassUtil.cs)
- [ReClass.NET/Project/ReClassNetProject.cs](ReClass.NET/Project/ReClassNetProject.cs)

</details>



This page covers importing class layout data from pre-ReClass.NET tool versions: `.reclass` files produced by ReClass 2011, 2013, 2015, and 2016 via `ReClassFile`, and `.reclassqt` files produced by ReClassQt via `ReClassQtFile`. Both importers populate a `ReClassNetProject` with `ClassNode` instances, but neither can export.

For the native `.rcnet` file format and its read/write logic, see [5.2](#5.2). For the `ReClassNetProject` data model that importers populate, see [5.1](#5.1).

---

## Format Overview

| Class | File Extension | Source Tool(s) | Format |
|---|---|---|---|
| `ReClassFile` | `.reclass` | ReClass 2011/2013/2015/2016 | Plain XML |
| `ReClassQtFile` | `.reclassqt` | ReClassQt | Plain XML |

Both classes implement `IReClassImport`, which exposes a single `Load(string filePath, ILogger logger)` method. Neither implements `IReClassExport`.

Sources: [ReClass.NET/DataExchange/ReClass/ReClassFile.cs:14-27](), [ReClass.NET/DataExchange/ReClass/ReClassQtFile.cs:14-52]()

---

## ReClassFile — `.reclass` Import

**File:** [ReClass.NET/DataExchange/ReClass/ReClassFile.cs]()

### Version Detection and Type Map Selection

The XML root's first node is an `XComment`. `ReClassFile.Load` reads the first 12 characters of that comment to determine which type map applies:

```
<!-- ReClass 2011 ... -->  →  typeMap2013
<!-- ReClass 2013 ... -->  →  typeMap2013
<!-- ReClass 2015 ... -->  →  typeMap2016
<!-- ReClass 2016 ... -->  →  typeMap2016
```

If the comment is absent or unrecognized, `typeMap2016` is used and a warning is logged.

Sources: [ReClass.NET/DataExchange/ReClass/ReClassFile.cs:38-57]()

### Type Maps

Each legacy node is serialized as an integer `Type` attribute. Two static arrays map these integers to ReClass.NET node types.

**typeMap2013** — used for ReClass 2011 and 2013 files:

| Index | Node Type | Index | Node Type |
|---|---|---|---|
| 0 | *(skip)* | 16 | `FunctionPtrNode` |
| 1 | `ClassInstanceNode` | 17 | `CustomNode` |
| 2–3 | *(skip)* | 18 | `Vector2Node` |
| 4 | `Hex32Node` | 19 | `Vector3Node` |
| 5 | `Hex16Node` | 20 | `Vector4Node` |
| 6 | `Hex8Node` | 21 | `Matrix4x4Node` |
| 7 | `ClassPointerNode` | 22 | `VirtualMethodTableNode` |
| 8 | `Int32Node` | 23 | `ClassInstanceArrayNode` |
| 9 | `Int16Node` | 24–26 | *(skip)* |
| 10 | `Int8Node` | 27 | `Int64Node` |
| 11 | `FloatNode` | 28 | `DoubleNode` |
| 12 | `UInt32Node` | 29 | `Utf16TextNode` |
| 13 | `UInt16Node` | 30 | `ClassPointerArrayNode` |
| 14 | `UInt8Node` | | |
| 15 | `Utf8TextNode` | | |

**typeMap2016** — used for ReClass 2015 and 2016 files:

| Index | Node Type | Index | Node Type |
|---|---|---|---|
| 0 | *(skip)* | 17 | `UInt8Node` |
| 1 | `ClassInstanceNode` | 18 | `Utf8TextNode` |
| 2–3 | *(skip)* | 19 | `Utf16TextNode` |
| 4 | `Hex32Node` | 20 | `FunctionPtrNode` |
| 5 | `Hex64Node` | 21 | `CustomNode` |
| 6 | `Hex16Node` | 22 | `Vector2Node` |
| 7 | `Hex8Node` | 23 | `Vector3Node` |
| 8 | `ClassPointerNode` | 24 | `Vector4Node` |
| 9 | `Int64Node` | 25 | `Matrix4x4Node` |
| 10 | `Int32Node` | 26 | `VirtualMethodTableNode` |
| 11 | `Int16Node` | 27 | `ClassInstanceArrayNode` |
| 12 | `Int8Node` | 28 | *(skip)* |
| 13 | `FloatNode` | 29 | `Utf8TextPtrNode` |
| 14 | `DoubleNode` | 30 | `Utf16TextPtrNode` |
| 15 | `UInt32Node` | 31 | `BitFieldNode` |
| 16 | `UInt16Node` | 32 | `UInt64Node` |
| | | 33 | `FunctionNode` |

Sources: [ReClass.NET/DataExchange/ReClass/ReClassFile.cs:278-357]()

### Class Loading

Classes are read from `<Class>` child elements of the document root. Each `<Class>` element provides:

- `Name` attribute → `ClassNode.Name`
- `strOffset` attribute → passed through `TransformAddressString` → `ClassNode.AddressFormula`

Classes are deduplicated by `Name`. A `classMap` dictionary keyed on `ClassNode.Name` is built before nodes are parsed, so cross-class references can be resolved in a single pass.

Sources: [ReClass.NET/DataExchange/ReClass/ReClassFile.cs:59-87]()

### Address String Transformation

`TransformAddressString` converts the legacy `strOffset` format to the ReClass.NET formula syntax used by `ClassNode.AddressFormula`. The rules:

| Legacy fragment | ReClass.NET equivalent |
|---|---|
| `mymodule.exe` | `<mymodule.exe>` |
| `*0x1A2B3C` | `[0x1a2b3c]` |
| `*mymodule.exe` | `[<mymodule.exe>]` |
| Parts separated by `+` | Parts joined with ` + ` |

The input is split on `+`, trimmed, lowercased, and quotes are stripped. Parts containing `.exe` or `.dll` are wrapped in angle brackets; parts starting with `*` are wrapped in square brackets (after stripping the `*`).

Sources: [ReClass.NET/DataExchange/ReClass/ReClassFile.cs:89-127]()

### Node Reading — `ReadNodeElements`

`ReadNodeElements` iterates `<Node>` child elements, resolves the integer `Type` attribute through the active type map, and instantiates the node via `BaseNode.CreateInstanceFromType`. Key special cases:

**`CustomNode` (padding):** Legacy "custom" nodes carry a `Size` attribute. The importer calls `CustomNode.GetEquivalentNodes(size)` and yields one or more hex padding nodes in place of the single custom node.

**Wrapper nodes (`ClassInstanceNode`, `ClassPointerNode`, `ClassInstanceArrayNode`, `ClassPointerArrayNode`):** The reference class is resolved by name from `classMap`. The source attribute name differs by node kind:

| Node kind | Reference attribute | Count attribute |
|---|---|---|
| `ClassInstanceNode` | `Instance` | — |
| `ClassPointerNode` | `Pointer` | — |
| `ClassInstanceArrayNode` | `Array/Name` (child element) | `Total` |
| `ClassPointerArrayNode` | `Array/Name` (child element) | `Count` |

`ClassPointerNode` and both array types are then converted to their ReClass.NET equivalents via `GetEquivalentNode`:
- `ClassPointerNode` → `PointerNode` wrapping the inner `ClassNode`
- `ClassInstanceArrayNode` / `ClassPointerArrayNode` → converted via `BaseClassArrayNode.GetEquivalentNode(count, innerClass)`

**`VirtualMethodTableNode`:** Child `<Function>` elements are read into `VirtualMethodNode` instances.

**`BaseTextNode`:** The `Size` attribute provides the byte count. For `Utf16TextNode`, `Length` is `size / 2`.

**`BitFieldNode`:** The `Size` attribute gives byte count; `Bits` is set to `size * 8`.

Cycle detection is performed via `ClassUtil.IsCyclicIfClassIsAccessibleFromParent` before any class wrapper node is accepted.

Sources: [ReClass.NET/DataExchange/ReClass/ReClassFile.cs:129-265]()

---

## ReClassQtFile — `.reclassqt` Import

**File:** [ReClass.NET/DataExchange/ReClass/ReClassQtFile.cs]()

### Type Map

`ReClassQtFile` has a single fixed type map (no version detection):

| Index | Node Type | Index | Node Type |
|---|---|---|---|
| 0–1 | *(skip)* | 12 | `UInt32Node` |
| 2 | `ClassPointerNode` | 13–14 | *(skip)* |
| 3 | `ClassInstanceNode` | 15 | `UInt32Node` *(bool)* |
| 4 | `Hex64Node` | 16 | *(skip)* |
| 5 | `Hex32Node` | 17 | `FloatNode` |
| 6 | `Hex16Node` | 18 | `DoubleNode` |
| 7 | `Hex8Node` | 19 | `Vector4Node` |
| 8 | `Int64Node` | 20 | `Vector3Node` |
| 9 | `Int32Node` | 21 | `Vector2Node` |
| 10 | `Int16Node` | | |
| 11 | `Int8Node` | | |

Note: Index 15 maps the boolean type to `UInt32Node` as an approximation. `UInt64Node`, text nodes, bitfields, function nodes, and matrix nodes are absent from the Qt format.

Sources: [ReClass.NET/DataExchange/ReClass/ReClassQtFile.cs:19-42]()

### XML Structure

ReClassQt files use a two-level namespace container:

```
<root>
  <Namespace ...>
    <Class ClassId="..." Name="..." Address="..." DerefTwice="0|1">
      <Node Type="N" Name="..." Comments="..." PointToClass="..."/>
      ...
    </Class>
  </Namespace>
</root>
```

Classes are collected from all `Namespace/Class` elements, deduplicated by `ClassId`. The `classMap` dictionary is keyed on `ClassId` (not `Name`), which is what `PointToClass` references on wrapper nodes.

Sources: [ReClass.NET/DataExchange/ReClass/ReClassQtFile.cs:61-88]()

### Address Parsing — `ParseAddressString`

`ParseAddressString` reads the `Address` attribute directly. If `DerefTwice="1"`, the value is wrapped as `[address]`. This is simpler than `ReClassFile`'s multi-part transform.

Sources: [ReClass.NET/DataExchange/ReClass/ReClassQtFile.cs:94-110]()

### Node Reading

The `ReadNodeElements` method follows the same pattern as `ReClassFile.ReadNodeElements` but with these differences:

- Comment attribute is `Comments` (not `Comment`)
- No `bHidden` attribute; `IsHidden` is never set
- No `CustomNode` handling
- No array node types (`ClassInstanceArrayNode`, `ClassPointerArrayNode`)
- Wrapper node reference attribute is always `PointToClass`
- `ClassPointerNode` is converted via `GetEquivalentNode`; `ClassInstanceNode` uses `ChangeInnerNode`
- No special handling for `VirtualMethodTableNode`, `BaseTextNode`, or `BitFieldNode`

Sources: [ReClass.NET/DataExchange/ReClass/ReClassQtFile.cs:112-182]()

---

## Import Flow Diagrams

**ReClassFile loading pipeline:**

```mermaid
flowchart TD
    A["Load(filePath, logger)"] --> B["XDocument.Load(filePath)"]
    B --> C{"First node is XComment?"}
    C -->|"reclass 2011/2013"| D["typeMap = typeMap2013"]
    C -->|"reclass 2015/2016"| E["typeMap = typeMap2016"]
    C -->|"unknown / missing"| F["log warning\ntypeMap = typeMap2016"]
    D --> G["Collect Class elements\nDistinctBy Name"]
    E --> G
    F --> G
    G --> H["TransformAddressString(strOffset)\nCreate ClassNode\nproject.AddClass(node)"]
    H --> I["Build classMap (Name → ClassNode)"]
    I --> J["ReadNodeElements per class"]
    J --> K{"Node Type integer"}
    K -->|"valid index"| L["BaseNode.CreateInstanceFromType(nodeType)"]
    K -->|"null or out of range"| M["log error, skip"]
    L --> N{"Node kind?"}
    N -->|"CustomNode"| O["GetEquivalentNodes(size)\nyield hex padding nodes"]
    N -->|"BaseClassArrayNode"| P["classArrayNode.GetEquivalentNode(count, inner)"]
    N -->|"ClassPointerNode"| Q["classPointerNode.GetEquivalentNode(inner)"]
    N -->|"ClassInstanceNode"| R["wrapperNode.ChangeInnerNode(inner)"]
    N -->|"VirtualMethodTableNode"| S["ReadFunctionElements → VirtualMethodNode"]
    N -->|"BaseTextNode"| T["textNode.Length = size / (1 or 2)"]
    N -->|"BitFieldNode"| U["bitFieldNode.Bits = size * 8"]
    N -->|"other"| V["yield node"]
```

Sources: [ReClass.NET/DataExchange/ReClass/ReClassFile.cs:28-87](), [ReClass.NET/DataExchange/ReClass/ReClassFile.cs:129-265]()

---

**ReClassQtFile loading pipeline:**

```mermaid
flowchart TD
    A2["Load(filePath, logger)"] --> B2["XDocument.Load(filePath)"]
    B2 --> C2["Collect Namespace/Class elements\nDistinctBy ClassId"]
    C2 --> D2["ParseAddressString(element)\nCreate ClassNode\nproject.AddClass(node)"]
    D2 --> E2["Build classMap (ClassId → ClassNode)"]
    E2 --> F2["ReadNodeElements per class"]
    F2 --> G2{"Node Type integer\nvs typeMap"}
    G2 -->|"valid index"| H2["BaseNode.CreateInstanceFromType(nodeType)"]
    G2 -->|"null / out of range"| I2["log error, skip"]
    H2 --> J2{"Node kind?"}
    J2 -->|"ClassPointerNode"| K2["classPointerNode.GetEquivalentNode(inner)"]
    J2 -->|"ClassInstanceNode"| L2["wrapperNode.ChangeInnerNode(inner)"]
    J2 -->|"other"| M2["yield node"]
```

Sources: [ReClass.NET/DataExchange/ReClass/ReClassQtFile.cs:53-88](), [ReClass.NET/DataExchange/ReClass/ReClassQtFile.cs:112-182]()

---

**Class and file relationships:**

```mermaid
classDiagram
    class IReClassImport {
        +Load(filePath, logger)
    }
    class ReClassFile {
        +FormatName: string
        +FileExtension: string
        -typeMap2013: Type[]
        -typeMap2016: Type[]
        -TransformAddressString(address) string
        -ReadNodeElements(...) IEnumerable~BaseNode~
        -TryGetAttributeValue(...)
    }
    class ReClassQtFile {
        +FormatName: string
        +FileExtension: string
        -typeMap: Type[]
        -ParseAddressString(element) string
        -ReadNodeElements(...) IEnumerable~BaseNode~
    }
    class ReClassNetProject {
        +Classes: IReadOnlyList~ClassNode~
        +AddClass(node)
    }
    class CustomNode {
        +GetEquivalentNodes(size) IEnumerable~BaseHexNode~
    }
    class ClassPointerNode {
        +GetEquivalentNode(inner) PointerNode
    }
    class BaseClassArrayNode {
        +GetEquivalentNode(count, inner) BaseNode
    }
    class ClassUtil {
        +IsCyclicIfClassIsAccessibleFromParent(...) bool
    }

    IReClassImport <|.. ReClassFile
    IReClassImport <|.. ReClassQtFile
    ReClassFile --> ReClassNetProject : "populates"
    ReClassQtFile --> ReClassNetProject : "populates"
    ReClassFile --> CustomNode : "expands to hex nodes"
    ReClassFile --> ClassPointerNode : "converts"
    ReClassFile --> BaseClassArrayNode : "converts"
    ReClassFile --> ClassUtil : "cycle check"
    ReClassQtFile --> ClassPointerNode : "converts"
    ReClassQtFile --> ClassUtil : "cycle check"
```

Sources: [ReClass.NET/DataExchange/ReClass/ReClassFile.cs:14-27](), [ReClass.NET/DataExchange/ReClass/ReClassQtFile.cs:14-52]()

---

## Legacy Node Compatibility in `.rcnet` Files

`ReClassNetFile` also maintains backward compatibility for old type-string names that appeared in earlier versions of the `.rcnet` format. These are registered in the static constructor of `ReClassNetFile`:

| Old string in XML | Resolved type |
|---|---|
| `"UTF8TextNode"` | `Utf8TextNode` |
| `"UTF8TextPtrNode"` | `Utf8TextPtrNode` |
| `"UTF16TextNode"` | `Utf16TextNode` |
| `"UTF16TextPtrNode"` | `Utf16TextPtrNode` |
| `"UTF32TextNode"` | `Utf32TextNode` |
| `"UTF32TextPtrNode"` | `Utf32TextPtrNode` |
| `"VTableNode"` | `VirtualMethodTableNode` |
| `"ClassInstanceArrayNode"` | `ClassInstanceArrayNode` |
| `"ClassPtrArrayNode"` | `ClassPointerArrayNode` |
| `"ClassPtrNode"` | `ClassPointerNode` |

When `ReClassNetFile.Load` encounters `ClassPointerNode`, `ClassInstanceArrayNode`, or `ClassPointerArrayNode` (now obsolete node types), it converts them to their current equivalents via the same `GetEquivalentNode` pattern used by `ReClassFile`.

Sources: [ReClass.NET/DataExchange/ReClass/ReClassNetFile.cs:22-37](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs:188-201]()

---

## Error Handling Summary

All three importers follow the same error strategy: log and skip rather than abort. This preserves as much of the file as possible even when individual nodes are unreadable.

| Condition | Action |
|---|---|
| Unknown `Type` integer | `LogLevel.Error` + `LogLevel.Warning` with element XML, node skipped |
| `CreateInstanceFromType` returns null | `LogLevel.Error`, node skipped |
| Unknown cross-class reference | `LogLevel.Error` + element XML, node skipped |
| Cycle detected in class reference | `LogLevel.Error`, node skipped |
| Missing numeric attribute (e.g. `Size`, `Count`) | `LogLevel.Error`, attribute defaults to `0` |
| Unrecognized version comment (`ReClassFile`) | `LogLevel.Warning`, defaults to `typeMap2016` |
| Platform mismatch (`.rcnet` only) | `LogLevel.Warning`, load continues |

Sources: [ReClass.NET/DataExchange/ReClass/ReClassFile.cs:139-155](), [ReClass.NET/DataExchange/ReClass/ReClassFile.cs:267-276](), [ReClass.NET/DataExchange/ReClass/ReClassQtFile.cs:130-137]()

---

# Page: Memory Scanner

# Memory Scanner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/MemoryScanner/Comparer/ByteMemoryComparer.cs](ReClass.NET/MemoryScanner/Comparer/ByteMemoryComparer.cs)
- [ReClass.NET/MemoryScanner/Comparer/DoubleMemoryComparer.cs](ReClass.NET/MemoryScanner/Comparer/DoubleMemoryComparer.cs)
- [ReClass.NET/MemoryScanner/Comparer/FloatMemoryComparer.cs](ReClass.NET/MemoryScanner/Comparer/FloatMemoryComparer.cs)
- [ReClass.NET/MemoryScanner/Comparer/IComplexScanComparer.cs](ReClass.NET/MemoryScanner/Comparer/IComplexScanComparer.cs)
- [ReClass.NET/MemoryScanner/Comparer/IntegerMemoryComparer.cs](ReClass.NET/MemoryScanner/Comparer/IntegerMemoryComparer.cs)
- [ReClass.NET/MemoryScanner/Comparer/LongMemoryComparer.cs](ReClass.NET/MemoryScanner/Comparer/LongMemoryComparer.cs)
- [ReClass.NET/MemoryScanner/Comparer/RegexStringMemoryComparer.cs](ReClass.NET/MemoryScanner/Comparer/RegexStringMemoryComparer.cs)
- [ReClass.NET/MemoryScanner/Comparer/ShortMemoryComparer.cs](ReClass.NET/MemoryScanner/Comparer/ShortMemoryComparer.cs)
- [ReClass.NET/MemoryScanner/ComplexScannerWorker.cs](ReClass.NET/MemoryScanner/ComplexScannerWorker.cs)
- [ReClass.NET/MemoryScanner/ScanResult.cs](ReClass.NET/MemoryScanner/ScanResult.cs)
- [ReClass.NET/MemoryScanner/ScanResultStore.cs](ReClass.NET/MemoryScanner/ScanResultStore.cs)
- [ReClass.NET/MemoryScanner/ScanValueType.cs](ReClass.NET/MemoryScanner/ScanValueType.cs)
- [ReClass.NET/MemoryScanner/Scanner.cs](ReClass.NET/MemoryScanner/Scanner.cs)
- [ReClass.NET/MemoryScanner/SimpleScannerWorker.cs](ReClass.NET/MemoryScanner/SimpleScannerWorker.cs)
- [ReClass.NET_Tests/MemoryScanner/Comparer/ByteMemoryComparerTest.cs](ReClass.NET_Tests/MemoryScanner/Comparer/ByteMemoryComparerTest.cs)
- [ReClass.NET_Tests/MemoryScanner/Comparer/FloatMemoryComparerTest.cs](ReClass.NET_Tests/MemoryScanner/Comparer/FloatMemoryComparerTest.cs)
- [ReClass.NET_Tests/MemoryScanner/Comparer/IntegerMemoryComparerTest.cs](ReClass.NET_Tests/MemoryScanner/Comparer/IntegerMemoryComparerTest.cs)
- [ReClass.NET_Tests/MemoryScanner/Comparer/LongMemoryComparerTest.cs](ReClass.NET_Tests/MemoryScanner/Comparer/LongMemoryComparerTest.cs)
- [ReClass.NET_Tests/MemoryScanner/Comparer/ShortMemoryComparerTest.cs](ReClass.NET_Tests/MemoryScanner/Comparer/ShortMemoryComparerTest.cs)

</details>



This page provides an overview of the memory scanning subsystem in ReClass.NET: the concepts, data types, and component roles involved. For details on the `Scanner` class, `ScanResultStore`, and worker internals, see [Scanner Core](#6.1). For comparer interface definitions and all concrete comparer implementations, see [Memory Comparers](#6.2). The UI layer that drives this subsystem is documented in [Memory Scanner UI](#4.4).

---

## Purpose

The memory scanner allows the user to locate values of interest inside a target process's address space. It supports two distinct scan phases:

- **First scan** — searches all eligible memory sections for values matching a given criterion.
- **Next scan** — refines a previous result set by re-reading only the addresses that survived earlier rounds and checking them against a (potentially different) criterion.

Results are collected into a `ScanResultStore` which transparently switches from in-memory storage to file-backed storage when the result count exceeds 10,000,000 entries.

---

## Supported Value Types

The `ScanValueType` enum ([ReClass.NET/MemoryScanner/ScanValueType.cs:1-26]()) defines all types that the scanner can search for.

| `ScanValueType` | Description | Size |
|---|---|---|
| `Byte` | Unsigned 8-bit integer | 1 byte |
| `Short` | Signed 16-bit integer | 2 bytes |
| `Integer` | Signed 32-bit integer | 4 bytes |
| `Long` | Signed 64-bit integer | 8 bytes |
| `Float` | IEEE 754 single-precision float | 4 bytes |
| `Double` | IEEE 754 double-precision float | 8 bytes |
| `ArrayOfBytes` | Arbitrary byte pattern | variable |
| `String` | UTF-8 or UTF-16 text | variable |
| `Regex` | Regular expression over text | variable |

Sources: [ReClass.NET/MemoryScanner/ScanValueType.cs:1-26]()

---

## Comparison Types

The `ScanCompareType` enum defines how a memory value is evaluated against the search criterion. Some compare types are only meaningful in a next scan, because they reference the **previous** value at that address.

| `ScanCompareType` | First Scan | Next Scan | Notes |
|---|:---:|:---:|---|
| `Equal` | ✓ | ✓ | |
| `NotEqual` | ✓ | ✓ | |
| `GreaterThan` | ✓ | ✓ | |
| `GreaterThanOrEqual` | ✓ | ✓ | |
| `LessThan` | ✓ | ✓ | |
| `LessThanOrEqual` | ✓ | ✓ | |
| `Between` | ✓ | ✓ | Requires two bound values (Value1, Value2) |
| `BetweenOrEqual` | ✓ | ✓ | |
| `Unknown` | ✓ | — | Matches everything; used for initial unknown scans |
| `Changed` | — | ✓ | Value differs from previous scan |
| `NotChanged` | — | ✓ | Value is same as previous scan |
| `Increased` | — | ✓ | Value is strictly greater than previous |
| `IncreasedOrEqual` | — | ✓ | Value is greater than or equal to previous |
| `Decreased` | — | ✓ | Value is strictly less than previous |
| `DecreasedOrEqual` | — | ✓ | Value is less than or equal to previous |

Sources: [ReClass.NET/MemoryScanner/Comparer/IntegerMemoryComparer.cs:31-82](), [ReClass.NET/MemoryScanner/Comparer/FloatMemoryComparer.cs:48-104]()

---

## Floating-Point Rounding

For `Float` and `Double` scans, the `ScanRoundMode` enum controls how equality is judged:

| `ScanRoundMode` | Behaviour |
|---|---|
| `Strict` | Rounds the candidate to N significant digits and compares with the rounded target |
| `Normal` | Accepts any value within ±1/10^N of the target |
| `Truncate` | Truncates both values to integer and compares |

Sources: [ReClass.NET/MemoryScanner/Comparer/FloatMemoryComparer.cs:39-46](), [ReClass.NET/MemoryScanner/Comparer/DoubleMemoryComparer.cs:39-46]()

---

## Component Architecture

**High-level component diagram**

```mermaid
flowchart TD
    UI["ScannerForm (UI)"]
    Settings["ScanSettings"]
    Scanner["Scanner"]
    Comparer["IScanComparer\n(ISimpleScanComparer / IComplexScanComparer)"]
    Worker["IScannerWorker\n(SimpleScannerWorker / ComplexScannerWorker)"]
    Store["ScanResultStore"]
    Block["ScanResultBlock"]
    Process["RemoteProcess"]
    Sections["Memory Sections"]

    UI --> Scanner
    UI --> Settings
    Scanner --> Settings
    Scanner --> Comparer
    Scanner --> Worker
    Scanner --> Store
    Scanner --> Process
    Process --> Sections
    Worker --> Comparer
    Store --> Block
```

Sources: [ReClass.NET/MemoryScanner/Scanner.cs:1-417](), [ReClass.NET/MemoryScanner/ScanResultStore.cs:1-272]()

---

## Scan Result Types

`ScanResult` is an abstract base class. Each `ScanValueType` has a concrete subclass that carries the matched value and the address offset within its block.

**ScanResult class hierarchy**

```mermaid
classDiagram
    class ScanResult {
        +ValueType ScanValueType
        +Address IntPtr
        +ValueSize int
        +Clone() ScanResult
    }
    class ByteScanResult { +Value byte }
    class ShortScanResult { +Value short }
    class IntegerScanResult { +Value int }
    class LongScanResult { +Value long }
    class FloatScanResult { +Value float }
    class DoubleScanResult { +Value double }
    class ArrayOfBytesScanResult { +Value byte[] }
    class StringScanResult { +Value string\n+Encoding Encoding }
    class RegexStringScanResult { }

    ScanResult <|-- ByteScanResult
    ScanResult <|-- ShortScanResult
    ScanResult <|-- IntegerScanResult
    ScanResult <|-- LongScanResult
    ScanResult <|-- FloatScanResult
    ScanResult <|-- DoubleScanResult
    ScanResult <|-- ArrayOfBytesScanResult
    ScanResult <|-- StringScanResult
    StringScanResult <|-- RegexStringScanResult
```

Sources: [ReClass.NET/MemoryScanner/ScanResult.cs:1-315]()

---

## Comparer and Worker Hierarchy

The scanner separates **what to search for** (comparers) from **how to iterate** (workers).

**Comparer interfaces and concrete implementations**

```mermaid
classDiagram
    class IScanComparer {
        +CompareType ScanCompareType
        +ValueSize int
    }
    class ISimpleScanComparer {
        +Compare(data, index, result) bool
        +Compare(data, index, previous, result) bool
    }
    class IComplexScanComparer {
        +Compare(data, size) IEnumerable~ScanResult~
        +CompareWithPrevious(data, size, previous, result) bool
    }
    class ByteMemoryComparer
    class ShortMemoryComparer
    class IntegerMemoryComparer
    class LongMemoryComparer
    class FloatMemoryComparer
    class DoubleMemoryComparer
    class RegexStringMemoryComparer

    IScanComparer <|-- ISimpleScanComparer
    IScanComparer <|-- IComplexScanComparer
    ISimpleScanComparer <|-- ByteMemoryComparer
    ISimpleScanComparer <|-- ShortMemoryComparer
    ISimpleScanComparer <|-- IntegerMemoryComparer
    ISimpleScanComparer <|-- LongMemoryComparer
    ISimpleScanComparer <|-- FloatMemoryComparer
    ISimpleScanComparer <|-- DoubleMemoryComparer
    IComplexScanComparer <|-- RegexStringMemoryComparer
```

```mermaid
classDiagram
    class IScannerWorker {
        +Search(data, count, ct) IList~ScanResult~
        +Search(data, count, previousResults, ct) IList~ScanResult~
    }
    class SimpleScannerWorker {
        -settings ScanSettings
        -comparer ISimpleScanComparer
    }
    class ComplexScannerWorker {
        -settings ScanSettings
        -comparer IComplexScanComparer
    }

    IScannerWorker <|-- SimpleScannerWorker
    IScannerWorker <|-- ComplexScannerWorker
```

The `Scanner.CreateWorker` factory ([ReClass.NET/MemoryScanner/Scanner.cs:403-415]()) inspects the comparer type and instantiates the appropriate worker.

Sources: [ReClass.NET/MemoryScanner/Comparer/IComplexScanComparer.cs:1-26](), [ReClass.NET/MemoryScanner/SimpleScannerWorker.cs:1-80](), [ReClass.NET/MemoryScanner/ComplexScannerWorker.cs:1-55]()

---

## First Scan vs Next Scan

**Scan execution flow**

```mermaid
flowchart TD
    A["Scanner.Search(comparer, progress, ct)"]
    B{"isFirstScan?"}
    C["FirstScan()"]
    D["NextScan()"]

    E["GetSearchableSections()\nFilter by ScanSettings"]
    F["ConsolidateSections()\nMerge adjacent sections"]
    G["Parallel.ForEach(regions)\nRead + Search + Store"]

    H["Parallel.ForEach(\nCurrentStore.GetResultBlocks())"]
    I["Read memory at block.Start\nSearch with previous results"]

    J["ScanResultStore.AddBlock()"]
    K["ScanResultStore.Finish()"]
    L["stores.Enqueue(newStore)"]

    A --> B
    B -->|yes| C
    B -->|no| D
    C --> E --> F --> G --> J --> K --> L
    D --> H --> I --> J
```

### Section Filtering

`GetSearchableSections` ([ReClass.NET/MemoryScanner/Scanner.cs:119-166]()) filters `RemoteProcess.Sections` by:

- Address range (`StartAddress` / `StopAddress`)
- Section type flags: `ScanPrivateMemory`, `ScanImageMemory`, `ScanMappedMemory`
- Protection flags: `ScanWritableMemory`, `ScanExecutableMemory`, `ScanCopyOnWriteMemory` — each controlled by a `SettingState` (Yes / No / Ignore)
- Guard pages are always excluded

### Section Consolidation

`ConsolidateSections` ([ReClass.NET/MemoryScanner/Scanner.cs:342-371]()) merges adjacent sections into single contiguous `ConsolidatedMemoryRegion` objects to reduce the number of separate `ReadRemoteMemory` calls and parallel work items.

### Parallelism

Both first and next scans use `Parallel.ForEach`. Each worker thread gets its own `ScannerContext` (containing an `IScannerWorker` instance and a reusable byte buffer). Results from each region or block are collected into `ScanResultBlock` objects and added to the new `ScanResultStore` under a lock.

Sources: [ReClass.NET/MemoryScanner/Scanner.cs:176-335]()

---

## Result Storage

`ScanResultStore` ([ReClass.NET/MemoryScanner/ScanResultStore.cs:1-272]()) manages two storage modes:

| Condition | Mode | Details |
|---|---|---|
| `TotalResultCount ≤ 10,000,000` | `Memory` | `List<ScanResultBlock>` held in RAM |
| `TotalResultCount > 10,000,000` | `File` | Binary temp file at `%TEMP%/ReClass.NET_MemoryScanner_<guid>.tmp` |

When the threshold is crossed mid-scan, all existing in-memory blocks are flushed to the file and the list is cleared. The file is deleted when the store is disposed.

`ScanResultBlock` groups a set of `ScanResult` objects that all fall within a contiguous memory region, defined by `Start` and `End` addresses. Offsets within the block are stored relative to `Start` to keep the per-result `Address` field small.

The `Scanner` maintains a `CircularBuffer<ScanResultStore>` of capacity 3, enabling up to two undo steps via `UndoLastScan` ([ReClass.NET/MemoryScanner/Scanner.cs:95-104]()).

Sources: [ReClass.NET/MemoryScanner/ScanResultStore.cs:22-122](), [ReClass.NET/MemoryScanner/Scanner.cs:40-56]()

---

## ScanSettings Reference

`ScanSettings` is constructed by the UI layer (`ScannerForm`) and passed to `Scanner`. The relevant properties used in section filtering and worker iteration are:

| Property | Type | Effect |
|---|---|---|
| `ValueType` | `ScanValueType` | Determines result class and comparer |
| `StartAddress` | `IntPtr` | Lower bound of scan address range |
| `StopAddress` | `IntPtr` | Upper bound of scan address range |
| `ScanPrivateMemory` | `bool` | Include private sections |
| `ScanImageMemory` | `bool` | Include image-mapped sections |
| `ScanMappedMemory` | `bool` | Include other mapped sections |
| `ScanWritableMemory` | `SettingState` | Filter by writable protection |
| `ScanExecutableMemory` | `SettingState` | Filter by executable protection |
| `ScanCopyOnWriteMemory` | `SettingState` | Filter by copy-on-write protection |
| `FastScanAlignment` | `int` | Step size used by `SimpleScannerWorker` in first scan |

Sources: [ReClass.NET/MemoryScanner/Scanner.cs:119-166](), [ReClass.NET/MemoryScanner/SimpleScannerWorker.cs:23-46]()

---

## Subpages

| Page | Content |
|---|---|
| [Scanner Core](#6.1) | `Scanner`, `ScanResultStore`, `ScanResultBlock`, `IScannerWorker`, `SimpleScannerWorker`, `ComplexScannerWorker` |
| [Memory Comparers](#6.2) | All `IScanComparer` implementations, `ScanCompareType`, `ScanRoundMode`, `EndianBitConverter` usage |

---

# Page: Scanner Core

# Scanner Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/MemoryScanner/Comparer/IComplexScanComparer.cs](ReClass.NET/MemoryScanner/Comparer/IComplexScanComparer.cs)
- [ReClass.NET/MemoryScanner/Comparer/RegexStringMemoryComparer.cs](ReClass.NET/MemoryScanner/Comparer/RegexStringMemoryComparer.cs)
- [ReClass.NET/MemoryScanner/ComplexScannerWorker.cs](ReClass.NET/MemoryScanner/ComplexScannerWorker.cs)
- [ReClass.NET/MemoryScanner/ScanResult.cs](ReClass.NET/MemoryScanner/ScanResult.cs)
- [ReClass.NET/MemoryScanner/ScanResultStore.cs](ReClass.NET/MemoryScanner/ScanResultStore.cs)
- [ReClass.NET/MemoryScanner/ScanValueType.cs](ReClass.NET/MemoryScanner/ScanValueType.cs)
- [ReClass.NET/MemoryScanner/Scanner.cs](ReClass.NET/MemoryScanner/Scanner.cs)
- [ReClass.NET/MemoryScanner/SimpleScannerWorker.cs](ReClass.NET/MemoryScanner/SimpleScannerWorker.cs)

</details>



This page documents the core scanning engine in `ReClass.NET/MemoryScanner/`, covering the `Scanner` class, `ScanResultStore`, `ScanResultBlock`, the `IScannerWorker` abstraction, and the `ScanResult` class hierarchy. For the comparer interfaces and concrete value comparers that feed into this pipeline, see [Memory Comparers](#6.2). For the UI layer that drives scanning, see [Memory Scanner UI](#4.4).

---

## Overview

The scanner subsystem performs two distinct operations on a target process:

- **First scan** — reads all qualifying memory sections and applies a comparer to find initial matches.
- **Next scan** — re-reads only the addresses from the previous result set and re-applies a (potentially different) comparer to narrow results.

All heavy work runs on a thread pool via `Parallel.ForEach`. Result sets can be backed by in-memory lists or by temporary files when result counts are large. The `Scanner` class is the single entry point for both operations.

**Scanner Core component overview:**

```mermaid
flowchart TD
    ScannerForm["ScannerForm (UI)"]
    Scanner["Scanner"]
    Settings["ScanSettings"]
    RemoteProcess["RemoteProcess"]
    ScanResultStore["ScanResultStore"]
    IScannerWorker["IScannerWorker"]
    SimpleScannerWorker["SimpleScannerWorker"]
    ComplexScannerWorker["ComplexScannerWorker"]
    ISimpleScanComparer["ISimpleScanComparer"]
    IComplexScanComparer["IComplexScanComparer"]
    ScanResultBlock["ScanResultBlock"]
    ScanResult["ScanResult (abstract)"]

    ScannerForm --> Scanner
    Scanner --> Settings
    Scanner --> RemoteProcess
    Scanner --> ScanResultStore
    Scanner --> IScannerWorker
    IScannerWorker --> SimpleScannerWorker
    IScannerWorker --> ComplexScannerWorker
    SimpleScannerWorker --> ISimpleScanComparer
    ComplexScannerWorker --> IComplexScanComparer
    ScanResultStore --> ScanResultBlock
    ScanResultBlock --> ScanResult
```

Sources: [ReClass.NET/MemoryScanner/Scanner.cs:1-417](), [ReClass.NET/MemoryScanner/ScanResultStore.cs:1-272](), [ReClass.NET/MemoryScanner/SimpleScannerWorker.cs:1-80](), [ReClass.NET/MemoryScanner/ComplexScannerWorker.cs:1-55]()

---

## `Scanner` Class

[ReClass.NET/MemoryScanner/Scanner.cs:15-416]()

`Scanner` is the top-level orchestrator. It holds a reference to the `RemoteProcess`, a `ScanSettings` object, and a `CircularBuffer<ScanResultStore>` of capacity 3.

### Construction

```
Scanner(RemoteProcess process, ScanSettings settings)
```

[ReClass.NET/MemoryScanner/Scanner.cs:45-56]()

The `stores` circular buffer is initialized with capacity 3, meaning up to 2 prior result sets are retained to support undo. `isFirstScan` starts as `true`.

### Key Properties

| Property | Type | Description |
|---|---|---|
| `Settings` | `ScanSettings` | The settings snapshot provided at construction |
| `TotalResultCount` | `int` | Result count from `CurrentStore`, or 0 if no scan yet |
| `CanUndoLastScan` | `bool` | `true` when `stores.Count > 1` |

`CurrentStore` is always the head of the circular buffer — the most recent `ScanResultStore`.

### `Search` Dispatch

[ReClass.NET/MemoryScanner/Scanner.cs:176-179]()

```
public Task<bool> Search(IScanComparer comparer, IProgress<int> progress, CancellationToken ct)
```

Dispatches to `FirstScan` or `NextScan` depending on `isFirstScan`. After `FirstScan` completes, `isFirstScan` is set to `false`.

### `FirstScan`

[ReClass.NET/MemoryScanner/Scanner.cs:188-272]()

1. Calls `GetSearchableSections()` to filter sections.
2. Calls `ConsolidateSections()` to merge adjacent sections into fewer, larger work items.
3. Runs `Parallel.ForEach` over the consolidated regions.
4. Each parallel worker gets its own `ScannerContext` (holding a buffer and an `IScannerWorker`).
5. For each region: reads memory via `process.ReadRemoteMemoryIntoBuffer`, calls `context.Worker.Search(buffer, size, ct)`, then stores matching results as a `ScanResultBlock`.
6. Calls `store.Finish()` and enqueues the store into the circular buffer, disposing any store that overflows the buffer.

### `NextScan`

[ReClass.NET/MemoryScanner/Scanner.cs:282-335]()

1. Iterates over `CurrentStore.GetResultBlocks()` rather than raw memory sections.
2. For each block: reads only the memory span from `b.Start` to `b.Start + b.Size`, then calls `context.Worker.Search(buffer, buffer.Length, b.Results, ct)` — the two-argument overload that takes previous results.
3. Results are stored in a new `ScanResultStore` which replaces the current one in the circular buffer.

**Scan flow:**

```mermaid
flowchart TD
    Search["Search(comparer, progress, ct)"]
    CheckFirst{"isFirstScan?"}
    FirstScan["FirstScan()"]
    NextScan["NextScan()"]

    GetSections["GetSearchableSections()"]
    Consolidate["ConsolidateSections(sections)"]
    ParallelFirst["Parallel.ForEach(regions)"]
    ReadMem1["ReadRemoteMemoryIntoBuffer(region)"]
    WorkerFirst["Worker.Search(buffer, size, ct)"]
    StoreFirst["store.AddBlock(block)"]

    GetBlocks["CurrentStore.GetResultBlocks()"]
    ParallelNext["Parallel.ForEach(resultBlocks)"]
    ReadMem2["ReadRemoteMemoryIntoBuffer(block)"]
    WorkerNext["Worker.Search(buffer, size, prevResults, ct)"]
    StoreNext["store.AddBlock(block)"]

    Finish["store.Finish() → stores.Enqueue(store)"]

    Search --> CheckFirst
    CheckFirst -- "yes" --> FirstScan
    CheckFirst -- "no" --> NextScan

    FirstScan --> GetSections --> Consolidate --> ParallelFirst
    ParallelFirst --> ReadMem1 --> WorkerFirst --> StoreFirst --> Finish

    NextScan --> GetBlocks --> ParallelNext
    ParallelNext --> ReadMem2 --> WorkerNext --> StoreNext --> Finish
```

Sources: [ReClass.NET/MemoryScanner/Scanner.cs:176-335]()

### `GetSearchableSections`

[ReClass.NET/MemoryScanner/Scanner.cs:119-166]()

Filters `process.Sections` with a chain of LINQ `Where` calls. The criteria come from `ScanSettings`:

| Filter | `ScanSettings` property |
|---|---|
| Exclude `Guard` pages | _(always applied)_ |
| Address range overlap | `StartAddress`, `StopAddress` |
| Section type | `ScanPrivateMemory`, `ScanImageMemory`, `ScanMappedMemory` |
| Writable flag | `ScanWritableMemory` (`SettingState.Yes/No/Indifferent`) |
| Executable flag | `ScanExecutableMemory` |
| Copy-on-write flag | `ScanCopyOnWriteMemory` |

### `ConsolidateSections`

[ReClass.NET/MemoryScanner/Scanner.cs:342-371]()

Merges contiguous sections (where `address + size == nextSection.Start`) into single `ConsolidatedMemoryRegion` objects. This reduces the number of parallel work items and amortizes the overhead of `ReadRemoteMemoryIntoBuffer` calls.

### `GetResults`

[ReClass.NET/MemoryScanner/Scanner.cs:73-89]()

Returns a flat `IEnumerable<ScanResult>` from `CurrentStore.GetResultBlocks()`. Results inside each block use block-relative addresses; `GetResults` adds `rb.Start` back to produce absolute process addresses. Each result is cloned before address adjustment.

### `UndoLastScan`

[ReClass.NET/MemoryScanner/Scanner.cs:95-104]()

Dequeues the head of `stores` and disposes it. The previous store (now the new head) becomes `CurrentStore`. Throws `InvalidOperationException` if `CanUndoLastScan` is `false`.

### `Dispose`

[ReClass.NET/MemoryScanner/Scanner.cs:58-65]()

Disposes all stores in the circular buffer and clears it.

### Worker Factory

[ReClass.NET/MemoryScanner/Scanner.cs:403-415]()

```
private static IScannerWorker CreateWorker(ScanSettings settings, IScanComparer comparer)
```

Routes comparer type to worker type:

| Comparer interface | Worker created |
|---|---|
| `ISimpleScanComparer` | `SimpleScannerWorker` |
| `IComplexScanComparer` | `ComplexScannerWorker` |

---

## `ScanResultStore`

[ReClass.NET/MemoryScanner/ScanResultStore.cs:1-272]()

`ScanResultStore` provides transparent tiered storage for scan result blocks. Below 10 million results it stores blocks in a `List<ScanResultBlock>` in memory; above that threshold it transitions to a binary file in the system temp directory.

### Storage Threshold and Mode Transition

[ReClass.NET/MemoryScanner/ScanResultStore.cs:22-122]()

```
private const int MaximumMemoryResultsCount = 10000000;
```

When `AddBlock` pushes `TotalResultCount` over the threshold:
1. The `StorageMode` switches from `Memory` to `File`.
2. A `FileStream` is opened at the temp path (`ReClass.NET_MemoryScanner_<Guid>.tmp`).
3. All existing in-memory blocks are flushed to the file via `AppendBlockToFile`.
4. The in-memory list is cleared and trimmed.
5. All subsequent blocks go directly to the file.

**Storage mode transition:**

```mermaid
stateDiagram-v2
    [*] --> "StorageMode.Memory": "new ScanResultStore()"
    "StorageMode.Memory" --> "StorageMode.Memory": "AddBlock() — TotalResultCount ≤ 10M"
    "StorageMode.Memory" --> "StorageMode.File": "AddBlock() — TotalResultCount > 10M\n(flush existing blocks to file)"
    "StorageMode.File" --> "StorageMode.File": "AddBlock() — AppendBlockToFile()"
```

### `AddBlock`

[ReClass.NET/MemoryScanner/ScanResultStore.cs:87-122]()

Thread-safe via `lock(store)`. Increments `TotalResultCount` and adds the block to the appropriate backing store.

### `GetResultBlocks`

[ReClass.NET/MemoryScanner/ScanResultStore.cs:75-80]()

Returns `store` directly in memory mode; otherwise calls `ReadBlocksFromFile()` which reads from the temp file using a `BinaryReader`, yielding blocks one at a time.

### Binary File Format

[ReClass.NET/MemoryScanner/ScanResultStore.cs:128-270]()

Each block is serialized sequentially:

| Field | Type | Notes |
|---|---|---|
| `block.Start` | `IntPtr` | Block start address |
| `block.End` | `IntPtr` | Block end address |
| `block.Results.Count` | `int32` | Number of results in block |
| _(results)_ | per-type | See below |

Per result, the address is written first, then the value:

| `ScanValueType` | Value encoding |
|---|---|
| `Byte` | `byte` |
| `Short` | `int16` |
| `Integer` | `int32` |
| `Long` | `int64` |
| `Float` | `float` |
| `Double` | `double` |
| `ArrayOfBytes` | `int32` length, then raw bytes |
| `String` / `Regex` | `int32` encoding code (0=UTF-8, 1=Unicode, 2=UTF-32), then `string` |

### `Finish` and `Dispose`

- `Finish()` [ScanResultStore.cs:63-69]() — closes the `FileStream` if in file mode. Called by `Scanner` after each scan completes.
- `Dispose()` [ScanResultStore.cs:44-61]() — calls `Finish()`, clears the in-memory store, and deletes the temp file.

Sources: [ReClass.NET/MemoryScanner/ScanResultStore.cs:1-272]()

---

## `ScanResultBlock`

`ScanResultBlock` groups a list of `ScanResult` objects that fall within a contiguous memory region. Its three fields are:

| Field | Description |
|---|---|
| `Start` | Absolute process address where this block begins |
| `End` | Address immediately after the last result's value |
| `Results` | `IReadOnlyList<ScanResult>` with block-relative addresses |

Inside a block, result `Address` fields are offsets from `Start` rather than absolute addresses. `Scanner.GetResults()` and `Scanner.CreateResultBlock()` perform the conversion back and forth.

Sources: [ReClass.NET/MemoryScanner/Scanner.cs:379-401](), [ReClass.NET/MemoryScanner/ScanResultStore.cs:146-169]()

---

## `IScannerWorker` and Implementations

**Worker class relationships:**

```mermaid
classDiagram
    class IScannerWorker {
        <<interface>>
        +Search(data, count, ct) IList~ScanResult~
        +Search(data, count, previousResults, ct) IList~ScanResult~
    }
    class SimpleScannerWorker {
        -ScanSettings settings
        -ISimpleScanComparer comparer
        +Search(data, count, ct) IList~ScanResult~
        +Search(data, count, previousResults, ct) IList~ScanResult~
    }
    class ComplexScannerWorker {
        -ScanSettings settings
        -IComplexScanComparer comparer
        +Search(data, count, ct) IList~ScanResult~
        +Search(data, count, previousResults, ct) IList~ScanResult~
    }
    IScannerWorker <|.. SimpleScannerWorker
    IScannerWorker <|.. ComplexScannerWorker
```

Sources: [ReClass.NET/MemoryScanner/SimpleScannerWorker.cs:1-80](), [ReClass.NET/MemoryScanner/ComplexScannerWorker.cs:1-55]()

### `SimpleScannerWorker`

[ReClass.NET/MemoryScanner/SimpleScannerWorker.cs:1-80]()

Used with `ISimpleScanComparer` comparers (fixed-width value types: byte through double, array of bytes).

**First scan** (`Search(data, count, ct)`):
- Iterates over byte offsets from `0` to `count - comparer.ValueSize` with a step of `settings.FastScanAlignment`.
- Calls `comparer.Compare(data, i, out result)` at each offset.
- Fast-scan alignment skips bytes to trade completeness for speed (alignment = 1 means every byte; alignment = 4 only checks 4-byte-aligned addresses).

**Next scan** (`Search(data, count, previousResults, ct)`):
- Iterates only over the offsets recorded in `previousResults`.
- Calls `comparer.Compare(data, offset, previousResult, out result)` — the overload that takes the prior value, enabling comparisons like "increased since last scan".

### `ComplexScannerWorker`

[ReClass.NET/MemoryScanner/ComplexScannerWorker.cs:1-55]()

Used with `IComplexScanComparer` comparers (string and regex types).

**First scan**: delegates entirely to `comparer.Compare(data, count)`, which is an `IEnumerable<ScanResult>` and handles its own iteration internally (e.g., regex matching).

**Next scan**: for each previous result, calls `comparer.CompareWithPrevious(data, count, previousResult, out result)`.

| | `SimpleScannerWorker` | `ComplexScannerWorker` |
|---|---|---|
| Comparer type | `ISimpleScanComparer` | `IComplexScanComparer` |
| First scan iteration | Stepped by `FastScanAlignment` | Delegated to comparer |
| Next scan iteration | By previous result offset | By previous result offset |
| Supports previous value comparisons | Yes (via comparer overload) | Yes (via `CompareWithPrevious`) |

---

## `ScanResult` Hierarchy

[ReClass.NET/MemoryScanner/ScanResult.cs:1-315]()

`ScanResult` is the abstract base for all matched values. It is designed to be lightweight and cloneable:

```mermaid
classDiagram
    class ScanResult {
        <<abstract>>
        +ScanValueType ValueType
        +IntPtr Address
        +int ValueSize
        +Clone() ScanResult
    }
    class ByteScanResult { +byte Value }
    class ShortScanResult { +short Value }
    class IntegerScanResult { +int Value }
    class LongScanResult { +long Value }
    class FloatScanResult { +float Value }
    class DoubleScanResult { +double Value }
    class ArrayOfBytesScanResult { +byte[] Value }
    class StringScanResult { +string Value \n+Encoding Encoding }
    class RegexStringScanResult { }

    ScanResult <|-- ByteScanResult
    ScanResult <|-- ShortScanResult
    ScanResult <|-- IntegerScanResult
    ScanResult <|-- LongScanResult
    ScanResult <|-- FloatScanResult
    ScanResult <|-- DoubleScanResult
    ScanResult <|-- ArrayOfBytesScanResult
    ScanResult <|-- StringScanResult
    StringScanResult <|-- RegexStringScanResult
```

Every concrete type implements `IEquatable<T>`, using both `Address` and `Value` for equality. The `ValueSize` property returns the byte width of the matched value, used to compute block end addresses.

| Concrete type | `ScanValueType` | `ValueSize` |
|---|---|---|
| `ByteScanResult` | `Byte` | 1 |
| `ShortScanResult` | `Short` | 2 |
| `IntegerScanResult` | `Integer` | 4 |
| `LongScanResult` | `Long` | 8 |
| `FloatScanResult` | `Float` | 4 |
| `DoubleScanResult` | `Double` | 8 |
| `ArrayOfBytesScanResult` | `ArrayOfBytes` | `Value.Length` |
| `StringScanResult` | `String` | `Value.Length * bytesPerChar` |
| `RegexStringScanResult` | `Regex` | `Value.Length * bytesPerChar` |

Sources: [ReClass.NET/MemoryScanner/ScanResult.cs:1-315](), [ReClass.NET/MemoryScanner/ScanValueType.cs:1-26]()

---

## Parallelism and Undo Model

**Parallel execution:** Both `FirstScan` and `NextScan` use `Parallel.ForEach` with a thread-local factory (`() => new ScannerContext(...)`) so each worker thread has its own memory buffer and `IScannerWorker` instance — avoiding contention on shared state. The only shared, locked resource is `ScanResultStore.store` inside `AddBlock`.

**Undo via `CircularBuffer<ScanResultStore>`:** The scanner keeps up to 3 stores. Each scan creates a new store; `stores.Enqueue(store)` pushes it to the front and returns the evicted store (if any), which is disposed. `UndoLastScan` dequeues the front (most recent) store and disposes it, restoring the previous scan's results. At most two levels of undo are supported.

```mermaid
flowchart LR
    subgraph "CircularBuffer (capacity 3)"
        direction LR
        S3["store N (current)"]
        S2["store N-1"]
        S1["store N-2 (evicted next)"]
    end
    Enqueue["stores.Enqueue(newStore) →\nreturns evicted store for Dispose()"]
    Dequeue["UndoLastScan() →\nstores.Dequeue() + Dispose()"]
```

Sources: [ReClass.NET/MemoryScanner/Scanner.cs:27-104](), [ReClass.NET/MemoryScanner/Scanner.cs:210-271](), [ReClass.NET/MemoryScanner/Scanner.cs:294-334]()

---

# Page: Memory Comparers

# Memory Comparers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/MemoryScanner/Comparer/ByteMemoryComparer.cs](ReClass.NET/MemoryScanner/Comparer/ByteMemoryComparer.cs)
- [ReClass.NET/MemoryScanner/Comparer/DoubleMemoryComparer.cs](ReClass.NET/MemoryScanner/Comparer/DoubleMemoryComparer.cs)
- [ReClass.NET/MemoryScanner/Comparer/FloatMemoryComparer.cs](ReClass.NET/MemoryScanner/Comparer/FloatMemoryComparer.cs)
- [ReClass.NET/MemoryScanner/Comparer/IComplexScanComparer.cs](ReClass.NET/MemoryScanner/Comparer/IComplexScanComparer.cs)
- [ReClass.NET/MemoryScanner/Comparer/IntegerMemoryComparer.cs](ReClass.NET/MemoryScanner/Comparer/IntegerMemoryComparer.cs)
- [ReClass.NET/MemoryScanner/Comparer/LongMemoryComparer.cs](ReClass.NET/MemoryScanner/Comparer/LongMemoryComparer.cs)
- [ReClass.NET/MemoryScanner/Comparer/RegexStringMemoryComparer.cs](ReClass.NET/MemoryScanner/Comparer/RegexStringMemoryComparer.cs)
- [ReClass.NET/MemoryScanner/Comparer/ShortMemoryComparer.cs](ReClass.NET/MemoryScanner/Comparer/ShortMemoryComparer.cs)
- [ReClass.NET/MemoryScanner/ComplexScannerWorker.cs](ReClass.NET/MemoryScanner/ComplexScannerWorker.cs)
- [ReClass.NET/MemoryScanner/ScanResult.cs](ReClass.NET/MemoryScanner/ScanResult.cs)
- [ReClass.NET/MemoryScanner/ScanResultStore.cs](ReClass.NET/MemoryScanner/ScanResultStore.cs)
- [ReClass.NET/MemoryScanner/ScanValueType.cs](ReClass.NET/MemoryScanner/ScanValueType.cs)
- [ReClass.NET/MemoryScanner/Scanner.cs](ReClass.NET/MemoryScanner/Scanner.cs)
- [ReClass.NET/MemoryScanner/SimpleScannerWorker.cs](ReClass.NET/MemoryScanner/SimpleScannerWorker.cs)
- [ReClass.NET_Tests/MemoryScanner/Comparer/ByteMemoryComparerTest.cs](ReClass.NET_Tests/MemoryScanner/Comparer/ByteMemoryComparerTest.cs)
- [ReClass.NET_Tests/MemoryScanner/Comparer/FloatMemoryComparerTest.cs](ReClass.NET_Tests/MemoryScanner/Comparer/FloatMemoryComparerTest.cs)
- [ReClass.NET_Tests/MemoryScanner/Comparer/IntegerMemoryComparerTest.cs](ReClass.NET_Tests/MemoryScanner/Comparer/IntegerMemoryComparerTest.cs)
- [ReClass.NET_Tests/MemoryScanner/Comparer/LongMemoryComparerTest.cs](ReClass.NET_Tests/MemoryScanner/Comparer/LongMemoryComparerTest.cs)
- [ReClass.NET_Tests/MemoryScanner/Comparer/ShortMemoryComparerTest.cs](ReClass.NET_Tests/MemoryScanner/Comparer/ShortMemoryComparerTest.cs)

</details>



This page documents the comparer layer of the memory scanner: the interfaces, concrete comparer classes, comparison mode enumerations, the `ScanResult` class hierarchy, and how raw bytes are decoded via `EndianBitConverter`. For context on how comparers are invoked during a scan (worker threads, result storage, first vs. next scan), see [Scanner Core](#6.1). For the UI that constructs and triggers comparers, see [Memory Scanner UI](#4.4).

---

## Overview

Every scan operation requires a comparer: an object that knows how to read a typed value out of a raw byte buffer and decide whether that value satisfies a condition. The scanner infrastructure calls comparers on every candidate address; comparers return typed `ScanResult` objects when there is a match.

There are two comparer flavors, distinguished by interface:

| Interface | Worker | Scan pattern |
|---|---|---|
| `ISimpleScanComparer` | `SimpleScannerWorker` | Slides a fixed-size window across the buffer; one result per position |
| `IComplexScanComparer` | `ComplexScannerWorker` | Scans the whole buffer at once; produces zero or more results at variable positions |

Sources: [ReClass.NET/MemoryScanner/Comparer/IComplexScanComparer.cs:1-26](), [ReClass.NET/MemoryScanner/SimpleScannerWorker.cs:1-80](), [ReClass.NET/MemoryScanner/ComplexScannerWorker.cs:1-55](), [ReClass.NET/MemoryScanner/Scanner.cs:403-415]()

---

## Comparer Interfaces

### `IScanComparer`

The base interface (referenced implicitly by both sub-interfaces):

- `ScanCompareType CompareType { get; }` — the comparison operation to apply.

### `ISimpleScanComparer`

[ReClass.NET/MemoryScanner/Comparer/ByteMemoryComparer.cs:6-8]()

Declares two `Compare` overloads:

```
bool Compare(byte[] data, int index, out ScanResult result)
```
Used during a **first scan** — no previous result is available.

```
bool Compare(byte[] data, int index, ScanResult previous, out ScanResult result)
```
Used during a **next scan** — a previous `ScanResult` is passed in, enabling change-relative comparisons (`Changed`, `Increased`, etc.).

Both return `true` if the value at `data[index]` passes the comparison, and set `result` to a new `ScanResult` on success or `null` on failure.

### `IComplexScanComparer`

[ReClass.NET/MemoryScanner/Comparer/IComplexScanComparer.cs:1-26]()

```
IEnumerable<ScanResult> Compare(byte[] data, int size)
```
Scans the entire buffer and yields all matches. Used during a first scan.

```
bool CompareWithPrevious(byte[] data, int size, ScanResult previous, out ScanResult result)
```
Checks whether the data at the offset recorded in `previous.Address` still satisfies the pattern. Used during a next scan.

---

## Comparer — Interface and Implementation Map

**Comparer class hierarchy and their interfaces**

```mermaid
classDiagram
    class IScanComparer {
        <<interface>>
        +ScanCompareType CompareType
    }
    class ISimpleScanComparer {
        <<interface>>
        +int ValueSize
        +Compare(data, index, result) bool
        +Compare(data, index, previous, result) bool
    }
    class IComplexScanComparer {
        <<interface>>
        +Compare(data, size) IEnumerable~ScanResult~
        +CompareWithPrevious(data, size, previous, result) bool
    }
    class ByteMemoryComparer
    class ShortMemoryComparer
    class IntegerMemoryComparer
    class LongMemoryComparer
    class FloatMemoryComparer
    class DoubleMemoryComparer
    class RegexStringMemoryComparer

    IScanComparer <|-- ISimpleScanComparer
    IScanComparer <|-- IComplexScanComparer
    ISimpleScanComparer <|.. ByteMemoryComparer
    ISimpleScanComparer <|.. ShortMemoryComparer
    ISimpleScanComparer <|.. IntegerMemoryComparer
    ISimpleScanComparer <|.. LongMemoryComparer
    ISimpleScanComparer <|.. FloatMemoryComparer
    ISimpleScanComparer <|.. DoubleMemoryComparer
    IComplexScanComparer <|.. RegexStringMemoryComparer
```

Sources: [ReClass.NET/MemoryScanner/Comparer/IComplexScanComparer.cs:1-26](), [ReClass.NET/MemoryScanner/Comparer/ByteMemoryComparer.cs:6-8](), [ReClass.NET/MemoryScanner/Comparer/ShortMemoryComparer.cs:8-10](), [ReClass.NET/MemoryScanner/Comparer/IntegerMemoryComparer.cs:7-9](), [ReClass.NET/MemoryScanner/Comparer/LongMemoryComparer.cs:8-10](), [ReClass.NET/MemoryScanner/Comparer/FloatMemoryComparer.cs:8-10](), [ReClass.NET/MemoryScanner/Comparer/DoubleMemoryComparer.cs:8-10](), [ReClass.NET/MemoryScanner/Comparer/RegexStringMemoryComparer.cs:8-10]()

---

## `ScanCompareType` Enum

The enum controls the predicate used inside each comparer's `Compare` method. Some values require a previous scan result; they throw `InvalidCompareTypeException` if used during a first scan.

| Value | Description | Requires previous? |
|---|---|---|
| `Equal` | current == Value1 | No |
| `NotEqual` | current != Value1 | No |
| `GreaterThan` | current > Value1 | No |
| `GreaterThanOrEqual` | current >= Value1 | No |
| `LessThan` | current < Value1 | No |
| `LessThanOrEqual` | current <= Value1 | No |
| `Between` | Value1 < current < Value2 | No |
| `BetweenOrEqual` | Value1 <= current <= Value2 | No |
| `Unknown` | always true (scan for any value) | No |
| `Changed` | current != previous | Yes |
| `NotChanged` | current == previous | Yes |
| `Increased` | current > previous | Yes |
| `IncreasedOrEqual` | current >= previous | Yes |
| `Decreased` | current < previous | Yes |
| `DecreasedOrEqual` | current <= previous | Yes |

Sources: [ReClass.NET/MemoryScanner/Comparer/IntegerMemoryComparer.cs:27-82](), [ReClass.NET/MemoryScanner/Comparer/FloatMemoryComparer.cs:48-103](), [ReClass.NET/MemoryScanner/Comparer/ByteMemoryComparer.cs:21-77]()

---

## `ScanRoundMode` — Floating-Point Precision

Floating-point values are inherently imprecise. `FloatMemoryComparer` and `DoubleMemoryComparer` use `ScanRoundMode` to control what constitutes equality:

| Value | Behaviour |
|---|---|
| `Strict` | Round the candidate value to `significantDigits` decimal places, then compare with `IsNearlyEqual` (epsilon 0.0001) |
| `Normal` | Accept any value in the open interval `(Value1 - 1/factor, Value1 + 1/factor)` where `factor = 10^significantDigits` |
| `Truncate` | Cast both values to integer (truncating) and compare |

The `significantDigits` parameter is clamped to a minimum of 1 inside the constructor.

Sources: [ReClass.NET/MemoryScanner/Comparer/FloatMemoryComparer.cs:22-46](), [ReClass.NET/MemoryScanner/Comparer/DoubleMemoryComparer.cs:22-46]()

---

## Concrete Comparer Classes

All comparers in `ReClassNET.MemoryScanner.Comparer` follow the same internal pattern:

1. Read a typed value from `data` starting at `index` using `EndianBitConverter` (or direct array access for bytes).
2. Evaluate a lambda predicate against the decoded value.
3. Return `false` on mismatch; otherwise construct and return the matching `ScanResult` subtype.

**Comparer to result type and byte-converter method mapping**

```mermaid
flowchart LR
    ByteMemoryComparer["ByteMemoryComparer\n(no BitConverter)"] -->|"data[index]"| ByteScanResult
    ShortMemoryComparer -->|"bitConverter.ToInt16"| ShortScanResult
    IntegerMemoryComparer -->|"bitConverter.ToInt32"| IntegerScanResult
    LongMemoryComparer -->|"bitConverter.ToInt64"| LongScanResult
    FloatMemoryComparer -->|"bitConverter.ToSingle"| FloatScanResult
    DoubleMemoryComparer -->|"bitConverter.ToDouble"| DoubleScanResult
    RegexStringMemoryComparer -->|"Encoding.GetString"| RegexStringScanResult
```

Sources: [ReClass.NET/MemoryScanner/Comparer/ByteMemoryComparer.cs:79-106](), [ReClass.NET/MemoryScanner/Comparer/ShortMemoryComparer.cs:84-98](), [ReClass.NET/MemoryScanner/Comparer/IntegerMemoryComparer.cs:84-98](), [ReClass.NET/MemoryScanner/Comparer/LongMemoryComparer.cs:84-98](), [ReClass.NET/MemoryScanner/Comparer/FloatMemoryComparer.cs:106-120](), [ReClass.NET/MemoryScanner/Comparer/DoubleMemoryComparer.cs:106-120](), [ReClass.NET/MemoryScanner/Comparer/RegexStringMemoryComparer.cs:29-52]()

### `ByteMemoryComparer`

[ReClass.NET/MemoryScanner/Comparer/ByteMemoryComparer.cs:1-108]()

- `ValueSize` = 1.
- Does not take an `EndianBitConverter`; reads `data[index]` directly.
- Validates index bounds and non-null data explicitly before reading.
- Produces `ByteScanResult`.

### `ShortMemoryComparer`

[ReClass.NET/MemoryScanner/Comparer/ShortMemoryComparer.cs:1-100]()

- `ValueSize` = 2.
- Decodes via `bitConverter.ToInt16(data, index)`.
- Produces `ShortScanResult`.

### `IntegerMemoryComparer`

[ReClass.NET/MemoryScanner/Comparer/IntegerMemoryComparer.cs:1-100]()

- `ValueSize` = 4.
- Decodes via `bitConverter.ToInt32(data, index)`.
- Produces `IntegerScanResult`.

### `LongMemoryComparer`

[ReClass.NET/MemoryScanner/Comparer/LongMemoryComparer.cs:1-100]()

- `ValueSize` = 8.
- Decodes via `bitConverter.ToInt64(data, index)`.
- Produces `LongScanResult`.

### `FloatMemoryComparer`

[ReClass.NET/MemoryScanner/Comparer/FloatMemoryComparer.cs:1-122]()

- `ValueSize` = 4.
- Constructor parameters: `compareType`, `roundType`, `significantDigits`, `value1`, `value2`, `bitConverter`.
- Decodes via `bitConverter.ToSingle(data, index)`.
- Applies `CheckRoundedEquality` for `Equal`/`NotEqual` comparisons; other comparisons use raw `Value1`/`Value2`.
- Produces `FloatScanResult`.

### `DoubleMemoryComparer`

[ReClass.NET/MemoryScanner/Comparer/DoubleMemoryComparer.cs:1-122]()

- `ValueSize` = 8.
- Constructor parameters: same shape as `FloatMemoryComparer` but with `double` values.
- Decodes via `bitConverter.ToDouble(data, index)`.
- `Truncate` mode casts to `long` instead of `int`.
- Produces `DoubleScanResult`.

### `RegexStringMemoryComparer`

[ReClass.NET/MemoryScanner/Comparer/RegexStringMemoryComparer.cs:1-80]()

- Implements `IComplexScanComparer` (not `ISimpleScanComparer`).
- Constructor: `pattern` (string), `encoding` (`Encoding`), `caseSensitive` (`bool`). Compiles the `Regex` with `RegexOptions.Singleline | RegexOptions.Compiled`, adding `RegexOptions.IgnoreCase` when `caseSensitive` is false.
- `Compare(byte[] data, int size)`: decodes the entire buffer with `Encoding.GetString`, iterates `Pattern.Match` / `NextMatch`, yields one `RegexStringScanResult` per match. The `Address` field on each result is the byte offset of the match, not a character offset.
- `CompareWithPrevious`: re-checks the data at the byte offset stored in `previous.Address`.
- Produces `RegexStringScanResult`.

---

## `EndianBitConverter` Usage

All numeric comparers (short through double) hold an `EndianBitConverter` instance injected via the constructor. This allows the scanner to handle both little-endian and big-endian targets without changing comparer logic. The `EndianBitConverter.System` static property selects the converter that matches the current machine's native byte order, which is used in tests and as the default in the UI.

For full `EndianBitConverter` documentation, see [Endian Bit Converter](#8.1).

Sources: [ReClass.NET/MemoryScanner/Comparer/IntegerMemoryComparer.cs:14-22](), [ReClass.NET/MemoryScanner/Comparer/FloatMemoryComparer.cs:20-37]()

---

## `ScanResult` Class Hierarchy

Each successful comparison returns a `ScanResult` subclass whose `Value` property holds the decoded, typed value. The abstract base defines the common contract.

**ScanResult hierarchy and ScanValueType mapping**

```mermaid
classDiagram
    class ScanResult {
        <<abstract>>
        +IntPtr Address
        +ScanValueType ValueType
        +int ValueSize
        +Clone() ScanResult
    }
    class ByteScanResult {
        +byte Value
        +ScanValueType.Byte
    }
    class ShortScanResult {
        +short Value
        +ScanValueType.Short
    }
    class IntegerScanResult {
        +int Value
        +ScanValueType.Integer
    }
    class LongScanResult {
        +long Value
        +ScanValueType.Long
    }
    class FloatScanResult {
        +float Value
        +ScanValueType.Float
    }
    class DoubleScanResult {
        +double Value
        +ScanValueType.Double
    }
    class ArrayOfBytesScanResult {
        +byte[] Value
        +ScanValueType.ArrayOfBytes
    }
    class StringScanResult {
        +string Value
        +Encoding Encoding
        +ScanValueType.String
    }
    class RegexStringScanResult {
        +ScanValueType.Regex
    }

    ScanResult <|-- ByteScanResult
    ScanResult <|-- ShortScanResult
    ScanResult <|-- IntegerScanResult
    ScanResult <|-- LongScanResult
    ScanResult <|-- FloatScanResult
    ScanResult <|-- DoubleScanResult
    ScanResult <|-- ArrayOfBytesScanResult
    ScanResult <|-- StringScanResult
    StringScanResult <|-- RegexStringScanResult
```

- `Address` is an offset within the block during scanning; it is converted to an absolute address when `Scanner.GetResults` is called.
- `ValueSize` mirrors the comparer's `ValueSize` and is used by `ScanResultStore` to determine how many bytes to read back.
- `StringScanResult` stores `Encoding` so the byte size can be computed via `Encoding.GuessByteCountPerChar()`.
- All subclasses implement `IEquatable<T>` based on both `Address` and `Value`, which is used in tests and deduplication.

Sources: [ReClass.NET/MemoryScanner/ScanResult.cs:1-315](), [ReClass.NET/MemoryScanner/ScanResultStore.cs:179-226]()

---

## `ScanValueType` Enum

`ScanValueType` categorises the value type a scanner session is tracking. It governs which `ScanResult` subclass is used for serialisation in `ScanResultStore`.

| Enum value | Description | `ScanResult` subclass |
|---|---|---|
| `Byte` | 1-byte unsigned | `ByteScanResult` |
| `Short` | 2-byte signed | `ShortScanResult` |
| `Integer` | 4-byte signed | `IntegerScanResult` |
| `Long` | 8-byte signed | `LongScanResult` |
| `Float` | 4-byte IEEE 754 | `FloatScanResult` |
| `Double` | 8-byte IEEE 754 | `DoubleScanResult` |
| `ArrayOfBytes` | variable-length byte pattern | `ArrayOfBytesScanResult` |
| `String` | encoded text | `StringScanResult` |
| `Regex` | regex match | `RegexStringScanResult` |

Sources: [ReClass.NET/MemoryScanner/ScanValueType.cs:1-26]()

---

## How Comparers Connect to the Scanner

**Data flow from Scanner through workers to comparers**

```mermaid
flowchart TD
    Scanner["Scanner.Search()"] -->|"ISimpleScanComparer"| SimpleScannerWorker
    Scanner -->|"IComplexScanComparer"| ComplexScannerWorker
    SimpleScannerWorker -->|"comparer.Compare(data, i, out result)"| ISimpleScanComparer
    ComplexScannerWorker -->|"comparer.Compare(data, count)"| IComplexScanComparer
    ISimpleScanComparer --> ByteMemoryComparer2["ByteMemoryComparer"]
    ISimpleScanComparer --> ShortMemoryComparer2["ShortMemoryComparer"]
    ISimpleScanComparer --> IntegerMemoryComparer2["IntegerMemoryComparer"]
    ISimpleScanComparer --> LongMemoryComparer2["LongMemoryComparer"]
    ISimpleScanComparer --> FloatMemoryComparer2["FloatMemoryComparer"]
    ISimpleScanComparer --> DoubleMemoryComparer2["DoubleMemoryComparer"]
    IComplexScanComparer --> RegexStringMemoryComparer2["RegexStringMemoryComparer"]
    ByteMemoryComparer2 --> ByteScanResult2["ByteScanResult"]
    ShortMemoryComparer2 --> ShortScanResult2["ShortScanResult"]
    IntegerMemoryComparer2 --> IntegerScanResult2["IntegerScanResult"]
    LongMemoryComparer2 --> LongScanResult2["LongScanResult"]
    FloatMemoryComparer2 --> FloatScanResult2["FloatScanResult"]
    DoubleMemoryComparer2 --> DoubleScanResult2["DoubleScanResult"]
    RegexStringMemoryComparer2 --> RegexStringScanResult2["RegexStringScanResult"]
```

- `Scanner.CreateWorker` [ReClass.NET/MemoryScanner/Scanner.cs:403-415]() inspects the comparer's concrete interface at runtime using `is ISimpleScanComparer` / `is IComplexScanComparer` and constructs the appropriate worker.
- `SimpleScannerWorker` steps through the buffer in increments of `ScanSettings.FastScanAlignment`, calling `comparer.Compare` at each position [ReClass.NET/MemoryScanner/SimpleScannerWorker.cs:23-46]().
- `ComplexScannerWorker` hands the entire buffer to `comparer.Compare` and iterates the returned enumerable [ReClass.NET/MemoryScanner/ComplexScannerWorker.cs:18-33]().

Sources: [ReClass.NET/MemoryScanner/Scanner.cs:403-415](), [ReClass.NET/MemoryScanner/SimpleScannerWorker.cs:23-78](), [ReClass.NET/MemoryScanner/ComplexScannerWorker.cs:18-54]()

---

## Error Handling

- Using a change-relative `ScanCompareType` (e.g. `Changed`, `Increased`) in the no-previous-result overload throws `InvalidCompareTypeException`. This is enforced by the `_ => throw new InvalidCompareTypeException(CompareType)` arm in every comparer's first-scan switch statement.
- `ByteMemoryComparer` explicitly validates `data` for null and `index` for out-of-bounds before accessing the array [ReClass.NET/MemoryScanner/Comparer/ByteMemoryComparer.cs:79-106]().
- `FloatMemoryComparer` and `DoubleMemoryComparer` delegate bounds checking to `EndianBitConverter`, which throws `ArgumentNullException` or `ArgumentOutOfRangeException` as appropriate.

Sources: [ReClass.NET/MemoryScanner/Comparer/IntegerMemoryComparer.cs:26-46](), [ReClass.NET/MemoryScanner/Comparer/ByteMemoryComparer.cs:79-106](), [ReClass.NET_Tests/MemoryScanner/Comparer/IntegerMemoryComparerTest.cs:87-92]()

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs](ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs)
- [ReClass.NET/CodeGenerator/CppCodeGenerator.cs](ReClass.NET/CodeGenerator/CppCodeGenerator.cs)
- [ReClass.NET/Nodes/VirtualMethodNode.cs](ReClass.NET/Nodes/VirtualMethodNode.cs)
- [ReClass.NET/Project/CppTypeMapping.cs](ReClass.NET/Project/CppTypeMapping.cs)

</details>



This page describes how ReClass.NET translates its in-memory node graph into human-readable source code for C++ and C#. It covers the `ICodeGenerator` interface, the two built-in generators, the `CppTypeMapping` configuration object, and the plugin extensibility hooks provided by `CustomCppCodeGenerator`.

For details on the node types that are the *input* to code generation, see [Node System](#3). For how code generation is triggered from the UI, see [Main Window](#4.2).

---

## Overview

Code generation takes a `ReClassNetProject`'s list of `ClassNode` and `EnumDescription` objects and converts them into a string of compilable source code. The generated code is language-specific and is accessed through a single shared interface.

**Core interface:** `ICodeGenerator` (in `ReClass.NET/CodeGenerator/`)

```
ICodeGenerator
  Language   Language { get; }
  string     GenerateCode(IReadOnlyList<ClassNode> classes,
                          IReadOnlyList<EnumDescription> enums,
                          ILogger logger)
```

Both built-in generators implement this interface. The `Language` property returns a `Language` enum value (`Language.Cpp` or `Language.CSharp`) that identifies the generator to the UI.

**Data flow diagram:**

```mermaid
flowchart TD
    project["ReClassNetProject"]
    classes["IReadOnlyList&lt;ClassNode&gt;"]
    enums["IReadOnlyList&lt;EnumDescription&gt;"]
    iface["ICodeGenerator"]
    cpp["CppCodeGenerator"]
    csharp["CSharpCodeGenerator"]
    output["string (source code)"]

    project --> classes
    project --> enums
    classes --> iface
    enums --> iface
    iface --> cpp
    iface --> csharp
    cpp --> output
    csharp --> output
```

Sources: [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:72-229](), [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:14-119]()

---

## Language Enum and Generator Selection

The `Language` enum identifies each generator. The `MainForm` uses this to dispatch to the correct generator when a user requests code output. There are two values:

| `Language` value | Generator class        |
|-----------------|------------------------|
| `Language.Cpp`  | `CppCodeGenerator`     |
| `Language.CSharp` | `CSharpCodeGenerator` |

---

## C++ Code Generator

**File:** [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:72-651]()

`CppCodeGenerator` is the primary and more feature-complete generator. It is constructed with a `CppTypeMapping` instance that controls what C++ type names are used for each node type.

### CppTypeMapping

**File:** [ReClass.NET/Project/CppTypeMapping.cs:1-96]()

`CppTypeMapping` is a plain data class holding configurable string properties. All properties have defaults that follow C99/C++11 standard types.

| Property | Default value |
|---|---|
| `TypeBool` | `bool` |
| `TypeInt8` | `int8_t` |
| `TypeInt16` | `int16_t` |
| `TypeInt32` | `int32_t` |
| `TypeInt64` | `int64_t` |
| `TypeNInt` | `ptrdiff_t` |
| `TypeUInt8` | `uint8_t` |
| `TypeUInt16` | `uint16_t` |
| `TypeUInt32` | `uint32_t` |
| `TypeUInt64` | `uint64_t` |
| `TypeNUInt` | `size_t` |
| `TypeFloat` | `float` |
| `TypeDouble` | `double` |
| `TypeVector2` | `Vector2` |
| `TypeVector3` | `Vector3` |
| `TypeVector4` | `Vector4` |
| `TypeMatrix3x3` | `Matrix3x3` |
| `TypeMatrix3x4` | `Matrix3x4` |
| `TypeMatrix4x4` | `Matrix4x4` |
| `TypeUtf8Text` | `char` |
| `TypeUtf16Text` | `wchar_t` |
| `TypeUtf32Text` | `char32_t` |
| `TypeFunctionPtr` | `void*` |

The mapping is XML-serializable via `Serialize(string name)` / `Deserialize(XElement element)` and is persisted as part of the `.rcnet` project file. Users can change these values in the Settings UI (see [Application Startup and Settings](#4.1)).

Sources: [ReClass.NET/Project/CppTypeMapping.cs:1-96]()

### GenerateCode Pipeline

`CppCodeGenerator.GenerateCode` [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:157-229]() performs the following steps:

1. **Header comment** — writes a `// Created with ...` line.
2. **Enums** — calls `WriteEnum` for each `EnumDescription`.
3. **Class ordering** — computes a dependency-ordered sequence via `GetReversedClassHierarchy`, then calls `WriteClass` for each class.

**Class ordering diagram:**

```mermaid
flowchart TD
    gen["GenerateCode()"]
    filter["Filter: skip classes with FunctionNode children"]
    hierarchy["GetReversedClassHierarchy(node)"]
    alreadySeen["HashSet&lt;ClassNode&gt; alreadySeen"]
    wrappers["Traverse BaseWrapperNode children\n(skip PointerNode chains)"]
    recurse["Recursive call on each referenced ClassNode"]
    append["Append current node last (post-order)"]
    distinct["Distinct() deduplication"]
    write["WriteClass() per class"]

    gen --> filter
    filter --> hierarchy
    hierarchy --> alreadySeen
    alreadySeen --> wrappers
    wrappers --> recurse
    recurse --> hierarchy
    recurse --> append
    append --> distinct
    distinct --> write
```

The key rule: classes that are only referenced by *pointer* (`PointerNode`) do not need to be defined first — they can be forward-declared. Classes embedded *by value* (non-pointer wrappers) must appear before the class that embeds them. The `GetReversedClassHierarchy` local function ([ReClass.NET/CodeGenerator/CppCodeGenerator.cs:184-206]()) enforces this by filtering out `PointerNode` chains.

Sources: [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:157-229]()

### WriteClass

[ReClass.NET/CodeGenerator/CppCodeGenerator.cs:283-355]()

Outputs a `class` block. Key behaviors:

- **Inheritance detection**: if the first child node is a `ClassInstanceNode`, the generator emits `: public <ParentClassName>` and skips that node in the member list.
- **VTable methods**: all `VirtualMethodTableNode` children produce `virtual void <MethodName>();` declarations.
- **Function signatures**: `FunctionNode` instances that declare `BelongsToClass == @class` are collected from all project classes and written as method stubs (`{ }`).
- **Size assertion**: every class ends with `static_assert(sizeof(<Name>) == 0x<Size>);`.

### WriteNodes and Padding

[ReClass.NET/CodeGenerator/CppCodeGenerator.cs:363-412]()

`WriteNodes` iterates child nodes and handles `BaseHexNode` instances specially: consecutive hex nodes are accumulated into a single `pad_XXXX` member of type `char[N]` (using the internal `Utf8CharacterNode` helper). This replaces un-typed raw bytes with a padding array.

`VirtualMethodTableNode` nodes are skipped in the member list because they are handled separately by `WriteClass`.

### WriteNode Dispatch

[ReClass.NET/CodeGenerator/CppCodeGenerator.cs:420-486]()

For each node, `WriteNode` uses the following resolution order:

```mermaid
flowchart TD
    wn["WriteNode(node)"]
    custom["CustomCppCodeGenerator.WriteNode()?"]
    customHandled["Return (handled by plugin)"]
    transform["TransformNode(node)"]
    simple["GetTypeDefinition(node) → type string?"]
    simpleOut["Write: &lt;type&gt; &lt;name&gt;; //0xOFFSET"]
    wrapper["node is BaseWrapperNode?"]
    wrapperOut["Write: ResolveWrappedType() result"]
    union["node is UnionNode?"]
    unionOut["Write: union { ... };"]
    error["Log error: unhandled type"]

    wn --> custom
    custom -- yes --> customHandled
    custom -- no --> transform
    transform --> simple
    simple -- non-null --> simpleOut
    simple -- null --> wrapper
    wrapper -- yes --> wrapperOut
    wrapper -- no --> union
    union -- yes --> unionOut
    union -- no --> error
```

Sources: [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:420-486]()

### TransformNode

[ReClass.NET/CodeGenerator/CppCodeGenerator.cs:493-546]()

Before type resolution, nodes are optionally transformed into simpler equivalents:

| Input node type | Transformed to |
|---|---|
| `BaseTextNode` (inline text) | `ArrayNode` with `Utf8/16/32CharacterNode` inner node |
| `BaseTextPtrNode` (text pointer) | `PointerNode` with character inner node |
| `BitFieldNode` | The underlying integer node (via `GetUnderlayingNode()`) |
| `BaseHexNode` | `ArrayNode<char>` (handled earlier by padding logic) |

The three private helper classes — `Utf8CharacterNode`, `Utf16CharacterNode`, `Utf32CharacterNode` — exist solely as sentinel types for the `nodeTypeToTypeDefinationMap` lookup. They implement no real drawing or memory logic.

Sources: [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:99-123](), [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:493-546]()

### ResolveWrappedType

[ReClass.NET/CodeGenerator/CppCodeGenerator.cs:587-649]()

Handles `PointerNode` and `ArrayNode` chains, building a C++ type expression by traversal. Examples of what it produces:

| Node chain | Output |
|---|---|
| `PointerNode → null` | `void* name` |
| `PointerNode → Int32Node` | `int32_t* name` |
| `ArrayNode[4] → FloatNode` | `float name[4]` |
| `PointerNode → ArrayNode[4] → FloatNode` | `float (*name)[4]` |

The parenthesization rule (`(*name)`) triggers when an array follows a pointer, which requires C++ grouping syntax.

Sources: [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:587-649]()

---

## C# Code Generator

**File:** [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:14-277]()

`CSharpCodeGenerator` is simpler than the C++ generator. It has a static, non-configurable `nodeTypeToTypeDefinationMap` and generates `struct` types using `[StructLayout(LayoutKind.Explicit)]`.

### Key Differences from C++ Generator

| Aspect | C++ | C# |
|---|---|---|
| Type mapping | Configurable via `CppTypeMapping` | Static dictionary |
| Class output | `class` keyword | `public struct` with `[StructLayout]` |
| Pointer types | Full pointer syntax | `IntPtr` |
| Hex nodes | Coalesced into padding array | **Skipped entirely** |
| Inheritance | Detected via first `ClassInstanceNode` | Not supported |
| Class ordering | Dependency-ordered via `GetReversedClassHierarchy` | `Distinct()` only |
| Plugin extensibility | `CustomCppCodeGenerator` | None |

### Struct Output

[ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:172-222]()

Each class becomes a `public struct` annotated with:
```
[StructLayout(LayoutKind.Explicit, CharSet = CharSet.Ansi)]
```

Each field is annotated with `[FieldOffset(0xOFFSET)]`. Fields use `public readonly` access.

### Unicode String Helper Structs

[ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:260-275]()

`Utf16TextNode` fields cannot be expressed as a plain `string` with `[StructLayout(LayoutKind.Explicit)]`. Instead, `CSharpCodeGenerator` generates a dedicated helper struct named `__UnicodeString<length>` for each distinct length found across all classes:

```
[StructLayout(LayoutKind.Sequential, CharSet=CharSet.Unicode)]
public struct __UnicodeString16
{
    [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 16)]
    public string Value;

    public static implicit operator string(__UnicodeString16 value) => value.Value;
}
```

This collection step happens in `GenerateCode` [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:82-106]() by scanning all `Utf16TextNode` instances via `FindUnicodeStringClasses`.

### C# Type Mapping Table

| Node type | C# type | Attribute |
|---|---|---|
| `DoubleNode` | `double` | — |
| `FloatNode` | `float` | — |
| `BoolNode` | `bool` | — |
| `Int8Node` | `sbyte` | — |
| `Int16Node` | `short` | — |
| `Int32Node` | `int` | — |
| `Int64Node` | `long` | — |
| `NIntNode` | `IntPtr` | — |
| `UInt8Node` | `byte` | — |
| `UInt16Node` | `ushort` | — |
| `UInt32Node` | `uint` | — |
| `UInt64Node` | `ulong` | — |
| `NUIntNode` | `UIntPtr` | — |
| `FunctionPtrNode` | `IntPtr` | — |
| `Utf8TextPtrNode` | `IntPtr` | — |
| `Utf16TextPtrNode` | `IntPtr` | — |
| `Utf32TextPtrNode` | `IntPtr` | — |
| `PointerNode` | `IntPtr` | — |
| `VirtualMethodTableNode` | `IntPtr` | — |
| `Vector2Node` | `Vector2` | — |
| `Vector3Node` | `Vector3` | — |
| `Vector4Node` | `Vector4` | — |
| `EnumNode` | enum name | — |
| `Utf8TextNode` | `string` | `[MarshalAs(UnmanagedType.ByValTStr, SizeConst=N)]` |
| `Utf16TextNode` | `__UnicodeStringN` | `[MarshalAs(UnmanagedType.Struct)]` |

Sources: [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:16-42](), [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:229-252]()

---

## Plugin Extensibility: CustomCppCodeGenerator

**File:** [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:26-70]()

Plugins can extend C++ code generation by subclassing `CustomCppCodeGenerator` and registering via the static `CppCodeGenerator.Add` / `CppCodeGenerator.Remove` methods. The registered set is a `HashSet<CustomCppCodeGenerator>`.

### Extension Points

| Method | Behavior when overridden |
|---|---|
| `CanHandle(BaseNode node)` | Return `true` to claim a node type. **Required.** |
| `WriteNode(writer, node, defaultWriteNodeFunc, logger)` | Emit custom output. Return `true` to suppress default. |
| `TransformNode(BaseNode node)` | Return a replacement node before type resolution. |
| `GetTypeDefinition(node, defaultGetTypeDefinitionFunc, defaultResolveWrappedTypeFunc, logger)` | Return a custom C++ type string, or `null` to fall through. |

The lookup `GetCustomCodeGeneratorForNode` [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:88-91]() uses `FirstOrDefault`, so only one plugin may handle a given node type.

### Delegate Types

Three delegate types expose the generator's internal functions to plugins:

| Delegate | Signature | Purpose |
|---|---|---|
| `WriteNodeFunc` | `(IndentedTextWriter, BaseNode, ILogger)` | Default node output |
| `GetTypeDefinitionFunc` | `(BaseNode, ILogger) → string` | Default type name resolution |
| `ResolveWrappedTypeFunc` | `(BaseNode, bool, ILogger) → string` | Default pointer/array resolution |

Sources: [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:17-21](), [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:74-93]()

---

## Component Relationship Diagram

```mermaid
classDiagram
    class ICodeGenerator {
        +Language Language
        +string GenerateCode(classes, enums, logger)
    }

    class CppCodeGenerator {
        -Dictionary nodeTypeToTypeDefinationMap
        -HashSet~CustomCppCodeGenerator~ customGenerators$
        +CppCodeGenerator(CppTypeMapping)
        +GenerateCode(classes, enums, logger) string
        -WriteEnum(writer, enum)
        -WriteClass(writer, class, classes, logger)
        -WriteNodes(writer, nodes, logger)
        -WriteNode(writer, node, logger)
        -TransformNode(node) BaseNode
        -GetTypeDefinition(node, logger) string
        -ResolveWrappedType(node, isAnon, logger) string
        +Add(CustomCppCodeGenerator)$
        +Remove(CustomCppCodeGenerator)$
    }

    class CSharpCodeGenerator {
        -Dictionary nodeTypeToTypeDefinationMap$
        +GenerateCode(classes, enums, logger) string
        -WriteEnum(writer, enum)
        -WriteClass(writer, class, logger)
        -GetTypeDefinition(node) Tuple
        -WriteUnicodeStringClass(writer, length)
    }

    class CustomCppCodeGenerator {
        +CanHandle(node) bool
        +WriteNode(writer, node, defaultFunc, logger) bool
        +TransformNode(node) BaseNode
        +GetTypeDefinition(node, defaultFunc, resolveFunc, logger) string
    }

    class CppTypeMapping {
        +TypeBool string
        +TypeInt8 string
        +TypeInt16 string
        +TypeFloat string
        +TypeDouble string
        +Serialize(name) XElement
        +Deserialize(element)
    }

    ICodeGenerator <|.. CppCodeGenerator
    ICodeGenerator <|.. CSharpCodeGenerator
    CppCodeGenerator --> CppTypeMapping : uses
    CppCodeGenerator --> CustomCppCodeGenerator : delegates to
```

Sources: [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:17-70](), [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:72-155](), [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:14-44](), [ReClass.NET/Project/CppTypeMapping.cs:1-96]()

---

# Page: C++ Code Generator

# C++ Code Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs](ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs)
- [ReClass.NET/CodeGenerator/CppCodeGenerator.cs](ReClass.NET/CodeGenerator/CppCodeGenerator.cs)
- [ReClass.NET/Nodes/VirtualMethodNode.cs](ReClass.NET/Nodes/VirtualMethodNode.cs)
- [ReClass.NET/Project/CppTypeMapping.cs](ReClass.NET/Project/CppTypeMapping.cs)

</details>



This page documents the C++ code generation subsystem, specifically the `CppCodeGenerator` class and its supporting types in [ReClass.NET/CodeGenerator/CppCodeGenerator.cs](). It covers how a project's node tree is transformed into valid C++ struct/class declarations. For the C# code generator, see [7.2](#7.2). For the node types that are consumed by this system, see [3](#3). For project-level data structures such as `ClassNode` and `EnumDescription`, see [5.1](#5.1).

---

## Overview

`CppCodeGenerator` implements the `ICodeGenerator` interface and produces a single string of C++ source containing:

- `enum class` declarations for all `EnumDescription` entries in the project.
- `class` declarations for all `ClassNode` entries, ordered so that dependencies appear before the types that use them.
- A `static_assert` size check for each generated class.

The generator is constructed with a `CppTypeMapping` instance that controls which C++ type names are emitted for each primitive node type, making the output configurable per project.

**Sources:** [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:72-155]()

---

## CppTypeMapping

`CppTypeMapping` ([ReClass.NET/Project/CppTypeMapping.cs]()) is a plain data class holding one string property per mappable node type. All properties have sensible defaults.

| Property | Default Value | Node Type |
|---|---|---|
| `TypeBool` | `bool` | `BoolNode` |
| `TypeInt8` | `int8_t` | `Int8Node` |
| `TypeInt16` | `int16_t` | `Int16Node` |
| `TypeInt32` | `int32_t` | `Int32Node` |
| `TypeInt64` | `int64_t` | `Int64Node` |
| `TypeNInt` | `ptrdiff_t` | `NIntNode` |
| `TypeUInt8` | `uint8_t` | `UInt8Node` |
| `TypeUInt16` | `uint16_t` | `UInt16Node` |
| `TypeUInt32` | `uint32_t` | `UInt32Node` |
| `TypeUInt64` | `uint64_t` | `UInt64Node` |
| `TypeNUInt` | `size_t` | `NUIntNode` |
| `TypeFloat` | `float` | `FloatNode` |
| `TypeDouble` | `double` | `DoubleNode` |
| `TypeVector2` | `Vector2` | `Vector2Node` |
| `TypeVector3` | `Vector3` | `Vector3Node` |
| `TypeVector4` | `Vector4` | `Vector4Node` |
| `TypeMatrix3x3` | `Matrix3x3` | `Matrix3x3Node` |
| `TypeMatrix3x4` | `Matrix3x4` | `Matrix3x4Node` |
| `TypeMatrix4x4` | `Matrix4x4` | `Matrix4x4Node` |
| `TypeUtf8Text` | `char` | `Utf8CharacterNode` (internal) |
| `TypeUtf16Text` | `wchar_t` | `Utf16CharacterNode` (internal) |
| `TypeUtf32Text` | `char32_t` | `Utf32CharacterNode` (internal) |
| `TypeFunctionPtr` | `void*` | `FunctionPtrNode` |

`CppTypeMapping` supports XML round-trip serialization via its `Serialize(string name)` and `Deserialize(XElement element)` methods, which are called when loading and saving `.rcnet` project files (see [5.2](#5.2)).

**Sources:** [ReClass.NET/Project/CppTypeMapping.cs:1-96]()

---

## Constructor and nodeTypeToTypeDefinitionMap

The `CppCodeGenerator` constructor accepts a `CppTypeMapping` and builds the private `nodeTypeToTypeDefinationMap` dictionary, which maps each C# node `Type` to its configured C++ type string.

Three private helper node classes — `Utf8CharacterNode`, `Utf16CharacterNode`, and `Utf32CharacterNode` — are defined inside `CppCodeGenerator` purely to serve as dictionary keys. They are never rendered; they only exist so text node arrays can be represented as `char[]`, `wchar_t[]`, or `char32_t[]` respectively.

**Sources:** [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:95-155]()

---

## GenerateCode — Top-Level Flow

`GenerateCode(IReadOnlyList<ClassNode> classes, IReadOnlyList<EnumDescription> enums, ILogger logger)` is the public entry point defined by `ICodeGenerator`.

### Processing Steps

1. **Header comment** — Writes a `// Created with ...` banner line.
2. **Enum generation** — Iterates over all `EnumDescription` entries and calls `WriteEnum` for each.
3. **Class ordering** — Calls `GetReversedClassHierarchy` (a local recursive function) for each class to produce a dependency-ordered, deduplicated sequence.
4. **Class generation** — Iterates the ordered sequence and calls `WriteClass` for each.

**Ordering diagram: `GetReversedClassHierarchy`**

```mermaid
flowchart TD
    A["GenerateCode(classes, enums)"] --> B["foreach class in classes"]
    B --> C["GetReversedClassHierarchy(classNode)"]
    C --> D{"already seen?"}
    D -- "yes" --> E["return Empty"]
    D -- "no" --> F["add to alreadySeen"]
    F --> G["find all nested ClassNodes via BaseWrapperNode\n(excluding those behind PointerNode)"]
    G --> H["recurse: SelectMany(GetReversedClassHierarchy)"]
    H --> I["Append(node) at end"]
    I --> J["result: dependencies before dependents"]
```

Classes that contain a `FunctionNode` are filtered out before ordering — they are treated as code classes, not data classes. The final sequence is also passed through `.Distinct()` to remove any duplicates introduced by diamond-shaped dependency graphs.

**Sources:** [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:157-229](), [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:184-206]()

---

## Enum Generation — WriteEnum

`WriteEnum` emits a C++ scoped enum (`enum class`) with an explicit underlying integer type derived from `EnumDescription.Size`.

```
enum class MyEnum : int32_t
{
    ValueA = 0,
    ValueB = 1
};
```

The underlying type is looked up from `nodeTypeToTypeDefinationMap` using the appropriate integer node type (`Int8Node`, `Int16Node`, `Int32Node`, or `Int64Node`).

**Sources:** [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:236-274]()

---

## Class Generation — WriteClass

`WriteClass` emits a single C++ `class` block. Its behavior in detail:

### Inheritance Detection

If the first `Nodes` entry of a `ClassNode` is a `ClassInstanceNode`, the generator treats it as a base class. The generated output adds `: public BaseName`, and that first member is skipped in the body.

```
class Child : public Parent // optional comment
{
public:
    ...
}; //Size: 0x0040
static_assert(sizeof(Child) == 0x40);
```

### Virtual Method Table

If any `VirtualMethodTableNode` children are present, the generator appends a block of `virtual void MethodName();` declarations using the `MethodName` property from each `VirtualMethodNode`.

### Function Nodes

`FunctionNode` entries that reference the current class (via `BelongsToClass`) are collected from the entire project class list and appended as inline stub functions using their `Signature` property.

### Size Assert

Every class ends with a `static_assert(sizeof(ClassName) == 0xNN);` line to catch layout mismatches at compile time.

**Sources:** [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:283-355]()

---

## Node Writing Pipeline

The diagram below maps each node type to its code generation path.

**Diagram: Node dispatch in WriteNode / WriteNodes**

```mermaid
flowchart TD
    WNodes["WriteNodes(nodes)"] --> hexcheck{"node is BaseHexNode?"}
    hexcheck -- "yes" --> accumulate["accumulate fill bytes"]
    hexcheck -- "no" --> flushpad{"fill > 0?"}
    flushpad -- "yes" --> pad["emit pad_XXXX ArrayNode\n(Utf8CharacterNode elements)"]
    flushpad -- "no" --> WNode["WriteNode(node)"]
    pad --> WNode

    WNode --> custom{"CustomCppCodeGenerator\nCanHandle?"}
    custom -- "yes, WriteNode returns true" --> done["output written"]
    custom -- "no / returns false" --> transform["TransformNode(node)"]
    transform --> simpleType{"GetTypeDefinition\nreturns non-null?"}
    simpleType -- "yes" --> emitSimple["emit: type name; //0xOffset comment"]
    simpleType -- "no" --> wrapperCheck{"node is BaseWrapperNode?"}
    wrapperCheck -- "yes" --> emitWrapped["ResolveWrappedType → emit declaration"]
    wrapperCheck -- "no" --> unionCheck{"node is UnionNode?"}
    unionCheck -- "yes" --> emitUnion["emit union { } block,\nrecurse WriteNodes"]
    unionCheck -- "no" --> logError["logger.Log Error: unhandled type"]
```

**Sources:** [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:363-486]()

### Hex Node Padding

Sequential `BaseHexNode` entries are coalesced into a single `char pad_XXXX[N]` array rather than emitted individually. The fill counter tracks total byte size and starting offset across consecutive hex nodes.

---

## Node Transformation — TransformNode

Before type resolution, `WriteNode` calls `TransformNode`, which converts several high-level node types into lower-level equivalents that `nodeTypeToTypeDefinationMap` can resolve.

| Input Node | Transformed To | Notes |
|---|---|---|
| `BaseTextNode` (any encoding) | `ArrayNode<Utf8/16/32CharacterNode>` | Length preserved |
| `BaseTextPtrNode` (any encoding) | `PointerNode<Utf8/16/32CharacterNode>` | Encoding determines element type |
| `BitFieldNode` | underlying integer node (`GetUnderlayingNode()`) | Bit fields have no direct C++ equivalent |
| `BaseHexNode` | `ArrayNode<Utf8CharacterNode>` | Only reached if not coalesced as padding |
| All others | unchanged | Passed through |

`TransformNode` also delegates to `CustomCppCodeGenerator.TransformNode` first when a custom generator claims the node.

**Sources:** [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:493-546]()

---

## Type Resolution — GetTypeDefinition and ResolveWrappedType

### GetTypeDefinition

Resolves a node to a flat C++ type name string, or returns `null` for non-simple nodes.

Resolution order:

1. Delegate to `CustomCppCodeGenerator.GetTypeDefinition` if a custom generator claims the node.
2. Look up the node's `Type` in `nodeTypeToTypeDefinationMap`.
3. Special cases:
   - `ClassInstanceNode` → `"class InnerNodeName"`
   - `EnumNode` → the enum's `Name` string.
4. Return `null` if none matched.

### ResolveWrappedType

Handles `PointerNode` and `ArrayNode` chains, building the correct C-style declaration string including pointer stars and array subscripts.

Examples of what it produces:

| Node Structure | Output (with name `field`) |
|---|---|
| `PointerNode → Int32Node` | `int32_t* field` |
| `PointerNode → null` | `void* field` |
| `ArrayNode[4] → FloatNode` | `float field[4]` |
| `PointerNode → ArrayNode[4] → FloatNode` | `float (*field)[4]` |

The `isAnonymousExpression` flag suppresses the member name, used for intermediate recursive calls.

**Sources:** [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:554-649]()

---

## Plugin Extensibility — CustomCppCodeGenerator

`CustomCppCodeGenerator` is an abstract class that plugins can implement to add code generation support for custom node types. Instances are registered globally via the static `CppCodeGenerator.Add` and removed via `CppCodeGenerator.Remove`.

```mermaid
classDiagram
    class CppCodeGenerator {
        +static Add(CustomCppCodeGenerator)
        +static Remove(CustomCppCodeGenerator)
        -static GetCustomCodeGeneratorForNode(BaseNode) CustomCppCodeGenerator
        +GenerateCode(classes, enums, logger) string
        -WriteNode(writer, node, logger)
        -TransformNode(node) BaseNode
        -GetTypeDefinition(node, logger) string
        -ResolveWrappedType(node, isAnonymous, logger) string
    }

    class CustomCppCodeGenerator {
        <<abstract>>
        +CanHandle(BaseNode) bool*
        +WriteNode(writer, node, defaultWriteNodeFunc, logger) bool
        +TransformNode(node) BaseNode
        +GetTypeDefinition(node, defaultGetTypeDefinitionFunc, defaultResolveWrappedTypeFunc, logger) string
    }

    CppCodeGenerator --> CustomCppCodeGenerator : "delegates to"
```

The three delegate types defined at the top of the file are passed into `CustomCppCodeGenerator` methods so custom generators can call back into the default implementation:

| Delegate | Signature | Purpose |
|---|---|---|
| `WriteNodeFunc` | `(IndentedTextWriter, BaseNode, ILogger)` | Default `WriteNode` implementation |
| `GetTypeDefinitionFunc` | `(BaseNode, ILogger) → string` | Default `GetTypeDefinition` |
| `ResolveWrappedTypeFunc` | `(BaseNode, bool, ILogger) → string` | Default `ResolveWrappedType` |

A custom generator that returns `false` from `WriteNode` causes the generator to fall back to the default pipeline. Returning `null` from `GetTypeDefinition` does the same.

**Sources:** [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:17-93]()

---

## Full Architecture Diagram

**Diagram: CppCodeGenerator and its dependencies**

```mermaid
flowchart LR
    subgraph "Project Layer"
        ClassNode["ClassNode"]
        EnumDescription["EnumDescription"]
        CppTypeMapping["CppTypeMapping"]
    end

    subgraph "CodeGenerator"
        ICodeGenerator["ICodeGenerator\n(interface)"]
        CppCodeGenerator["CppCodeGenerator"]
        CustomCppCodeGenerator["CustomCppCodeGenerator\n(abstract)"]
        WNF["WriteNodeFunc\n(delegate)"]
        GTF["GetTypeDefinitionFunc\n(delegate)"]
        RWF["ResolveWrappedTypeFunc\n(delegate)"]
    end

    subgraph "Node Types"
        BaseNode["BaseNode"]
        BaseWrapperNode["BaseWrapperNode"]
        PointerNode["PointerNode"]
        ArrayNode["ArrayNode"]
        BaseHexNode["BaseHexNode"]
        ClassInstanceNode["ClassInstanceNode"]
        EnumNode["EnumNode"]
        BitFieldNode["BitFieldNode"]
        BaseTextNode["BaseTextNode"]
        VirtualMethodTableNode["VirtualMethodTableNode"]
        FunctionNode["FunctionNode"]
    end

    subgraph "Internal Helpers"
        Utf8Char["Utf8CharacterNode (private)"]
        Utf16Char["Utf16CharacterNode (private)"]
        Utf32Char["Utf32CharacterNode (private)"]
    end

    CppTypeMapping --> CppCodeGenerator
    CppCodeGenerator -.implements.-> ICodeGenerator
    CppCodeGenerator --> CustomCppCodeGenerator
    CppCodeGenerator --> ClassNode
    CppCodeGenerator --> EnumDescription
    CppCodeGenerator --> BaseNode
    WNF --> CppCodeGenerator
    GTF --> CppCodeGenerator
    RWF --> CppCodeGenerator
    BaseWrapperNode --> PointerNode
    BaseWrapperNode --> ArrayNode
    Utf8Char --> ArrayNode
    Utf16Char --> ArrayNode
    Utf32Char --> ArrayNode
```

**Sources:** [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:1-651](), [ReClass.NET/Project/CppTypeMapping.cs:1-96]()

---

# Page: C# Code Generator

# C# Code Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs](ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs)
- [ReClass.NET/CodeGenerator/CppCodeGenerator.cs](ReClass.NET/CodeGenerator/CppCodeGenerator.cs)
- [ReClass.NET/Nodes/VirtualMethodNode.cs](ReClass.NET/Nodes/VirtualMethodNode.cs)
- [ReClass.NET/Project/CppTypeMapping.cs](ReClass.NET/Project/CppTypeMapping.cs)

</details>



## Purpose and Scope

This page documents the `CSharpCodeGenerator` class, located at [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs](), which translates ReClass.NET node structures into C# `struct` declarations using `System.Runtime.InteropServices` layout attributes. It implements the same `ICodeGenerator` interface as the C++ generator but targets interop-style C# code. For the C++ equivalent, see [C++ Code Generator](#7.1). For the node types being translated, see [Node System](#3).

> **Note:** The generator itself emits a warning comment in its output: *"The C# code generator doesn't support all node types."* Nodes that cannot be mapped are silently skipped with a warning logged.

---

## Class Overview

`CSharpCodeGenerator` is a stateless, single public class with no constructor parameters. Unlike `CppCodeGenerator`, it has no plugin extension mechanism and no configurable type mappings.

**Output generation flow diagram**

```mermaid
flowchart TD
    GC["GenerateCode(classes, enums, logger)"]
    WE["WriteEnum(writer, enum)"]
    WC["WriteClass(writer, class, logger)"]
    GTD["GetTypeDefinition(node)"]
    WUSC["WriteUnicodeStringClass(writer, length)"]
    FUC["FindUnicodeStringClasses(nodes)"]

    GC -->|"for each EnumDescription"| WE
    GC -->|"for each ClassNode"| FUC
    GC -->|"for each ClassNode"| WC
    WC -->|"for each BaseNode"| GTD
    GC -->|"for each unique Utf16TextNode length"| WUSC
    FUC -->|"collects Utf16TextNode lengths"| GC
```

*Sources: [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:46-119]()*

---

## Node-to-Type Mapping

The static dictionary `nodeTypeToTypeDefinationMap` [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:16-42]() defines all direct node-to-type mappings. Nodes not in this table are handled by the `GetTypeDefinition` switch expression or logged as warnings.

| Node Type | C# Output Type | Notes |
|---|---|---|
| `DoubleNode` | `double` | |
| `FloatNode` | `float` | |
| `BoolNode` | `bool` | |
| `Int8Node` | `sbyte` | |
| `Int16Node` | `short` | |
| `Int32Node` | `int` | |
| `Int64Node` | `long` | |
| `NIntNode` | `IntPtr` | |
| `UInt8Node` | `byte` | |
| `UInt16Node` | `ushort` | |
| `UInt32Node` | `uint` | |
| `UInt64Node` | `ulong` | |
| `NUIntNode` | `UIntPtr` | |
| `FunctionPtrNode` | `IntPtr` | |
| `Utf8TextPtrNode` | `IntPtr` | Pointer; not inlined |
| `Utf16TextPtrNode` | `IntPtr` | Pointer; not inlined |
| `Utf32TextPtrNode` | `IntPtr` | Pointer; not inlined |
| `PointerNode` | `IntPtr` | |
| `VirtualMethodTableNode` | `IntPtr` | |
| `Vector2Node` | `Vector2` | From `System.Numerics` |
| `Vector3Node` | `Vector3` | From `System.Numerics` |
| `Vector4Node` | `Vector4` | From `System.Numerics` |

> **Absent from this table:** `Matrix3x3Node`, `Matrix3x4Node`, `Matrix4x4Node`, `BaseHexNode` subclasses, `ClassInstanceNode`, and `BaseTextNode` subclasses (except as noted below). These are handled separately or skipped.

*Sources: [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:16-42]()*

---

## `GetTypeDefinition` Dispatch

`GetTypeDefinition` [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:229-252]() returns a `(string typeName, string attribute)` tuple. A `null` `typeName` signals an unhandled node.

**`GetTypeDefinition` resolution diagram**

```mermaid
flowchart TD
    IN["BaseNode input"]
    BF{"is BitFieldNode?"}
    RES["GetUnderlayingNode() + CopyFromNode()"]
    DICT{"in nodeTypeToTypeDefinationMap?"}
    SW{"switch on node type"}
    EN["EnumNode → (enum.Name, null)"]
    U8["Utf8TextNode → (\"string\", MarshalAs ByValTStr)"]
    U16["Utf16TextNode → (__UnicodeStringN, MarshalAs Struct)"]
    DEF["default → (null, null)"]
    OUT["(typeName, attribute)"]

    IN --> BF
    BF -->|"yes"| RES --> DICT
    BF -->|"no"| DICT
    DICT -->|"found"| OUT
    DICT -->|"not found"| SW
    SW --> EN --> OUT
    SW --> U8 --> OUT
    SW --> U16 --> OUT
    SW --> DEF --> OUT
```

*Sources: [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:229-252]()*

---

## `GenerateCode` Method

[ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:46-119]()

The method signature matches `ICodeGenerator`:

```
GenerateCode(IReadOnlyList<ClassNode> classes, IReadOnlyList<EnumDescription> enums, ILogger logger) → string
```

**Steps performed:**

1. Creates a `StringWriter` wrapped in an `IndentedTextWriter` (tab-indented).
2. Emits a header comment with `Constants.ApplicationName` and `Constants.ApplicationVersion`.
3. Emits `using System.Runtime.InteropServices;` and `using System.Numerics;`.
4. Iterates `enums`, calling `WriteEnum` for each.
5. Filters `classes` to exclude any `ClassNode` whose `Nodes` contains a `FunctionNode` (those are not data classes).
6. For each remaining class:
   - Calls `FindUnicodeStringClasses` to collect all `Utf16TextNode` lengths into `unicodeStringClassLengthsToGenerate`.
   - Calls `WriteClass`.
7. After all classes, calls `WriteUnicodeStringClass` for every unique length collected in step 6.

Unlike `CppCodeGenerator`, there is **no dependency-ordered class sorting** — classes are written in the order they appear in the input list.

*Sources: [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:46-119]()*

---

## `WriteClass` Method

[ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:172-222]()

Each `ClassNode` is emitted as a C# `struct` with explicit layout:

```
[StructLayout(LayoutKind.Explicit, CharSet = CharSet.Ansi)]
public struct <ClassName> // <Comment>
{
    [MarshalAs(...)]          // optional, only for some node types
    [FieldOffset(0x<Offset>)]
    public readonly <Type> <Name>; //<Comment>
}
```

**Filtering:** Nodes of type `FunctionNode` and any subclass of `BaseHexNode` are excluded. `FunctionNode` exclusion mirrors the C++ generator. `BaseHexNode` exclusion is unique to C#: where the C++ generator converts hex nodes into padding arrays, the C# generator simply omits them. This means **no padding fields are generated**; struct field offsets are expressed via `[FieldOffset]` instead.

**Unhandled nodes:** If `GetTypeDefinition` returns `null`, a `LogLevel.Warning` is emitted via the `ILogger` and the node is skipped.

*Sources: [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:172-222]()*

---

## `WriteEnum` Method

[ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:126-164]()

Enums are written using the C# `enum Name : underlyingType` syntax (no `class` keyword, unlike C++ `enum class`).

The underlying type is resolved from `nodeTypeToTypeDefinationMap` using the sentinel types `Int8Node`, `Int16Node`, `Int32Node`, `Int64Node` as keys, mapped to `sbyte`, `short`, `int`, `long` respectively.

| `EnumDescription.UnderlyingTypeSize` | C# type |
|---|---|
| `OneByte` | `sbyte` |
| `TwoBytes` | `short` |
| `FourBytes` | `int` |
| `EightBytes` | `long` |

*Sources: [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:126-164]()*

---

## UTF-16 String Helper Structs

`Utf16TextNode` receives special treatment because C# cannot directly express an inline fixed-length UTF-16 string in an interop struct without a wrapper.

**Discovery phase:** During class iteration, `FindUnicodeStringClasses` [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:88-91]() scans each class's `Nodes` for `Utf16TextNode` instances and records their `Length` values into a `HashSet<int>`.

**Emission phase:** After all classes are written, `WriteUnicodeStringClass` [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:261-275]() emits one helper struct per unique length. The naming convention is `__UnicodeStringN` (e.g., `__UnicodeString64`), generated by `GetUnicodeStringClassName`.

**Helper struct shape:**

```
[StructLayout(LayoutKind.Sequential, CharSet=CharSet.Unicode)]
public struct __UnicodeString<N>
{
    [MarshalAs(UnmanagedType.ByValTStr, SizeConst = <N>)]
    public string Value;

    public static implicit operator string(__UnicodeString<N> value) => value.Value;
}
```

In contrast, `Utf8TextNode` fields are emitted inline with `[MarshalAs(UnmanagedType.ByValTStr, SizeConst = N)]` directly on a `string` field, which works because the struct-level `CharSet = CharSet.Ansi` applies to `ByValTStr`.

**UTF-16 vs UTF-8 handling diagram**

```mermaid
flowchart LR
    U8N["Utf8TextNode"]
    U16N["Utf16TextNode"]
    PTR8["Utf8TextPtrNode"]
    PTR16["Utf16TextPtrNode"]

    U8OUT["string\n[MarshalAs(ByValTStr, SizeConst=N)]"]
    U16OUT["__UnicodeStringN\n[MarshalAs(Struct)]"]
    PTROUT["IntPtr"]
    HELPER["__UnicodeStringN struct\n(emitted after all classes)"]

    U8N --> U8OUT
    U16N --> U16OUT
    PTR8 --> PTROUT
    PTR16 --> PTROUT
    U16OUT -.->|"references"| HELPER
```

*Sources: [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:82-116](), [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:229-252](), [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:254-275]()*

---

## Differences from the C++ Code Generator

| Concern | `CSharpCodeGenerator` | `CppCodeGenerator` |
|---|---|---|
| Plugin extensibility | None | `CustomCppCodeGenerator` hook |
| Type mapping | Fixed static dictionary | Configurable via `CppTypeMapping` |
| Class ordering | Input order | Dependency-ordered via `GetReversedClassHierarchy` |
| Padding / hex nodes | Skipped entirely | Converted to `char[]` padding arrays |
| Inheritance | Not detected | First `ClassInstanceNode` → `: public Base` |
| UTF-16 inline strings | `__UnicodeStringN` helper struct | `wchar_t[N]` array |
| Layout mechanism | `StructLayout(Explicit)` + `FieldOffset` | Sequential field declarations |
| Matrix nodes | Not mapped (unhandled) | Mapped via `CppTypeMapping` |
| Enum keyword | `enum Name :` | `enum class Name :` |

*Sources: [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs](), [ReClass.NET/CodeGenerator/CppCodeGenerator.cs]()*

---

# Page: Utilities and Extensions

# Utilities and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/Extensions/StringExtensions.cs](ReClass.NET/Extensions/StringExtensions.cs)
- [ReClass.NET/Memory/NodeDissector.cs](ReClass.NET/Memory/NodeDissector.cs)
- [ReClass.NET/Nodes/BaseHexCommentNode.cs](ReClass.NET/Nodes/BaseHexCommentNode.cs)
- [ReClass.NET/Nodes/INodeInfoReader.cs](ReClass.NET/Nodes/INodeInfoReader.cs)
- [ReClass.NET/Util/Conversion/BigEndianBitConverter.cs](ReClass.NET/Util/Conversion/BigEndianBitConverter.cs)
- [ReClass.NET/Util/Conversion/EndianBitConverter.cs](ReClass.NET/Util/Conversion/EndianBitConverter.cs)
- [ReClass.NET/Util/Conversion/LittleEndianBitConverter.cs](ReClass.NET/Util/Conversion/LittleEndianBitConverter.cs)
- [ReClass.NET/Util/Rtf/RtfBuilder.RtfFormatWrapper.cs](ReClass.NET/Util/Rtf/RtfBuilder.RtfFormatWrapper.cs)
- [ReClass.NET/Util/Rtf/RtfBuilder.cs](ReClass.NET/Util/Rtf/RtfBuilder.cs)
- [ReClass.NET_Launcher/App.config](ReClass.NET_Launcher/App.config)
- [ReClass.NET_Launcher/ReClass.NET_Launcher.csproj](ReClass.NET_Launcher/ReClass.NET_Launcher.csproj)
- [ReClass.NET_Tests/Extensions/StringExtensionTest.cs](ReClass.NET_Tests/Extensions/StringExtensionTest.cs)
- [ReClass.NET_Tests/ReClass.NET_Tests.csproj](ReClass.NET_Tests/ReClass.NET_Tests.csproj)
- [ReClass.NET_Tests/Util/Conversion/BigEndianBitConverterTest.cs](ReClass.NET_Tests/Util/Conversion/BigEndianBitConverterTest.cs)
- [ReClass.NET_Tests/Util/Conversion/EndianBitConverterTest.cs](ReClass.NET_Tests/Util/Conversion/EndianBitConverterTest.cs)
- [ReClass.NET_Tests/Util/Conversion/LittleEndianBitConverterTest.cs](ReClass.NET_Tests/Util/Conversion/LittleEndianBitConverterTest.cs)

</details>



This page provides an overview of the shared utility classes and extension methods that underpin ReClass.NET. These components are consumed broadly across memory interaction, node rendering, code generation, and the scanner. The three subsystems covered in detail on child pages are: the endian-aware bit converter ([EndianBitConverter](#8.1)), the RTF document builder ([RtfBuilder](#8.2)), and the string and LINQ extension methods ([StringExtensions and LinqExtensions](#8.3)).

For UI-specific utilities such as `DpiUtil`, see [Application Startup and Settings](#4.1). For the address expression parser utilities, see [Address Parser](#2.4).

---

## Namespace Organization

Utilities live in two top-level namespaces within the `ReClass.NET` project.

| Namespace | Purpose |
|---|---|
| `ReClassNET.Util` | General-purpose utility classes (conversion, formatting, data structures, path handling) |
| `ReClassNET.Util.Rtf` | RTF document construction (`RtfBuilder`, `RtfFormatWrapper`) |
| `ReClassNET.Util.Conversion` | Endian-aware binary conversion (`EndianBitConverter`, subclasses) |
| `ReClassNET.Extensions` | C# extension methods on built-in and framework types |

```mermaid
graph TD
    A["ReClass.NET project"] --> B["ReClassNET.Util"]
    A --> C["ReClassNET.Extensions"]
    B --> D["ReClassNET.Util.Conversion"]
    B --> E["ReClassNET.Util.Rtf"]
    B --> F["Other utilities"]
    C --> G["StringExtension"]
    C --> H["IntPtrExtensions"]
    C --> I["FloatingPointExtensions"]
    C --> J["ByteExtensions"]
    C --> K["LinqExtensions (Enumerable/List/Dictionary)"]
    D --> L["EndianBitConverter"]
    D --> M["LittleEndianBitConverter"]
    D --> N["BigEndianBitConverter"]
    E --> O["RtfBuilder"]
    E --> P["RtfBuilder.RtfFormatWrapper"]
    F --> Q["CommandLineArgs"]
    F --> R["PathUtil"]
    F --> S["CustomDataMap"]
    F --> T["HexadecimalFormatter"]
    F --> U["CircularBuffer"]
    F --> V["GrowingList"]
    F --> W["DirectedGraph"]
    F --> X["IntPtrComparer"]
    F --> Y["XElementSerializer"]
```

Sources: [ReClass.NET_Tests/ReClass.NET_Tests.csproj:1-130]()

---

## Utility Classes

### Conversion: `EndianBitConverter`

[ReClass.NET/Util/Conversion/EndianBitConverter.cs]() defines an abstract `EndianBitConverter` with three static factory singletons:

| Property | Type | Returns |
|---|---|---|
| `EndianBitConverter.Little` | `LittleEndianBitConverter` | Always little-endian |
| `EndianBitConverter.Big` | `BigEndianBitConverter` | Always big-endian |
| `EndianBitConverter.System` | `EndianBitConverter` | Matches host byte order |

Each subclass overrides `FromBytes` and `ToBytes`. A private `Int32FloatUnion` struct (using `StructLayout(LayoutKind.Explicit)`) handles lossless `float`↔`int` reinterpretation for `ToSingle` and `GetBytes(float)`.

`EndianBitConverter` is used primarily by the memory scanner comparers (see [Memory Comparers](#6.2)) when reading multi-byte values from raw scan buffers.

For full API documentation, see [EndianBitConverter](#8.1).

---

### RTF Builder: `RtfBuilder`

[ReClass.NET/Util/Rtf/RtfBuilder.cs]() provides a fluent API for building RTF documents used in the code generation output windows.

Key design points:
- Maintains a `StringBuilder buffer` for the document body.
- Maintains internal `usedColors` (`List<Color>`) and `usedFonts` (`List<string>`) tables. Indices into these tables are written inline as RTF control words.
- The nested `RtfFormatWrapper` class ([ReClass.NET/Util/Rtf/RtfBuilder.RtfFormatWrapper.cs]()) is an `IDisposable` applied inside `Append`. On construction it writes opening formatting control words (`\b`, `\i`, `\cf`, `\highlight`, etc.); on `Dispose` it writes the corresponding closing/reset words.
- `ToString()` assembles the final RTF string by prepending the font table (`{\fonttbl ...}`) and color table (`{\colortbl ...}`) headers before the body buffer.
- `EscapeString` escapes `{`, `}`, `\`, tab characters, and Unicode code points above 255 using `\uN?` notation.

For full API documentation, see [RtfBuilder](#8.2).

---

### String Detection and Manipulation: `StringExtension`

[ReClass.NET/Extensions/StringExtensions.cs]() defines `StringExtension`, a `static` class extending `char`, `string`, and `IEnumerable<byte>`/`IEnumerable<char>`.

**Printability pipeline** — used by `NodeDissector` and `BaseHexCommentNode` to classify raw memory bytes as text:

```mermaid
flowchart LR
    bytes["byte[]"] -->|"InterpretAsSingleByteCharacter()"| chars1["IEnumerable(char) (1-byte)"]
    bytes -->|"InterpretAsDoubleByteCharacter()"| chars2["IEnumerable(char) (2-byte)"]
    chars1 --> threshold["CalculatePrintableDataThreshold()"]
    chars2 --> threshold
    threshold -->|">= 1.0f"| IsPrintableData["IsPrintableData()"]
    threshold -->|">= 0.75f"| IsLikelyPrintableData["IsLikelyPrintableData()"]
```

`CalculatePrintableDataThreshold` counts leading printable characters (defined by `IsPrintable(char)`) and returns the ratio of that prefix to the total sequence length. A null byte stops the printable count.

| Method | Input | Returns |
|---|---|---|
| `IsPrintable(char)` | single `char` | `true` if in `[' ', '~']` or `['\xA1', '\xFF']`, excluding `'\xFFFD'` |
| `InterpretAsSingleByteCharacter` | `IEnumerable<byte>` | `IEnumerable<char>` via `(char)b` |
| `InterpretAsDoubleByteCharacter` | `IEnumerable<byte>` | `IEnumerable<char>` via `Buffer.BlockCopy` |
| `IsPrintableData` | `IEnumerable<char>` | threshold `>= 1.0f` |
| `IsLikelyPrintableData` | `IEnumerable<char>` | threshold `>= 0.75f` |
| `CalculatePrintableDataThreshold` | `IEnumerable<char>` | `float` ratio |
| `LimitLength(string, int)` | `string`, max length | truncated `string` |
| `TryGetHexString(string, out string)` | optional `0x`/`h` prefix | hex digit group or `null` |

`TryGetHexString` uses a compiled `Regex` matching `^(0x|h)?([0-9A-F]+)$` (case-insensitive) and is used in address parsing and file import paths.

For extended documentation including all LINQ extensions, see [String and LINQ Extensions](#8.3).

---

### Other Utility Classes

The following utility classes are present in `ReClassNET.Util` and are referenced from other subsystems. They are not covered at the sub-page level but are described briefly here.

| Class | File pattern | Role |
|---|---|---|
| `CommandLineArgs` | `Util/CommandLineArgs.cs` | Parses and exposes launch arguments; shared with `ReClass.NET_Launcher` |
| `PathUtil` | `Util/PathUtil.cs` | Path normalization helpers; shared with `ReClass.NET_Launcher` |
| `CustomDataMap` | `Util/CustomDataMap.cs` | Plugin-keyed arbitrary data store attached to `ReClassNetProject` |
| `HexadecimalFormatter` | `Util/HexadecimalFormatter.cs` | Formats `IntPtr`/integer values as fixed-width hex strings |
| `IntPtrComparer` | `Util/IntPtrComparer.cs` | `IComparer<IntPtr>` for address sorting |
| `CircularBuffer<T>` | `Util/CircularBuffer.cs` | Fixed-capacity ring buffer |
| `GrowingList<T>` | `Util/GrowingList.cs` | Append-only list with block-based backing store |
| `DirectedGraph<T>` | `Util/DirectedGraph.cs` | Dependency ordering used by `CppCodeGenerator` |
| `XElementSerializer` | `Util/XElementSerializer.cs` | XML serialization helpers for project file I/O |
| `WinUtil` | `Util/WinUtil.cs` | Windows privilege elevation and process utilities; shared with launcher |
| `NumberFormat` | `Util/NumberFormat.cs` | Locale-aware numeric string formatting |
| `BitString` | `Util/BitString.cs` | String-based bit pattern representation used by `BitFieldNode` |

Sources: [ReClass.NET_Tests/ReClass.NET_Tests.csproj:88-104](), [ReClass.NET_Launcher/ReClass.NET_Launcher.csproj:76-84]()

---

## Extension Methods Summary

The `ReClassNET.Extensions` namespace contains extension methods on framework types. The table below lists each extension class and its target type.

| Class | Extends | Key operations |
|---|---|---|
| `StringExtension` | `char`, `string`, `IEnumerable<byte/char>` | Printability checks, hex parsing, length limiting |
| `IntPtrExtensions` | `IntPtr`, `UIntPtr` | Null checks, arithmetic, comparison |
| `FloatingPointExtensions` | `float`, `double` | `IsNearlyEqual` epsilon comparison |
| `ByteExtensions` | `byte[]` | Pattern matching (`BytePattern`) |
| `EnumerableExtensions` | `IEnumerable<T>` | Batch operations, `None`, `ForEach` |
| `ListExtensions` | `IList<T>` | Index-based helpers |
| `DictionaryExtensions` | `IDictionary<K,V>` | `GetValueOrDefault` variants |
| `EncodingExtensions` | `Encoding` | Safe string decode with fallback |
| `ColorExtensions` | `Color` | Blending, brightness helpers |
| `PointExtensions` | `Point` | Hit-testing helpers used by `MemoryViewControl` |
| `StringBuilderExtensions` | `StringBuilder` | Conditional append helpers |
| `StringReaderExtensions` | `StringReader` | Line-based parsing helpers |

Sources: [ReClass.NET_Tests/ReClass.NET_Tests.csproj:70-81](), [ReClass.NET/Extensions/StringExtensions.cs:1-111]()

---

## Test Project Structure

The `ReClass.NET_Tests` project ([ReClass.NET_Tests/ReClass.NET_Tests.csproj]()) is a standard xUnit test assembly targeting .NET Framework 4.7.2. It references the main `ReClass.NET` project directly and uses **xunit 2.4.1**, **NFluent 2.5.0** for fluent assertions, and **Moq 4.10.1** for mocking.

Test organization mirrors the source namespace hierarchy:

```mermaid
graph TD
    root["ReClass.NET_Tests"] --> addr["AddressParser/"]
    root --> ext["Extensions/"]
    root --> mem["Memory/"]
    root --> scan["MemoryScanner/"]
    root --> ui["UI/"]
    root --> util["Util/"]
    util --> conv["Conversion/"]
    conv --> a["EndianBitConverterTest"]
    conv --> b["LittleEndianBitConverterTest"]
    conv --> c["BigEndianBitConverterTest"]
    util --> d["BitStringTest"]
    util --> e["CircularBufferTest"]
    util --> f["CommandLineArgsTest"]
    util --> g["CustomDataMapTest"]
    util --> h["DirectedGraphTest"]
    util --> i["GrowingListTest"]
    util --> j["HexadecimalFormatterTest"]
    util --> k["IntPtrComparerTest"]
    util --> l["NumberFormatTest"]
    util --> m["PathUtilTest"]
    util --> n["XElementSerializerTest"]
    ext --> o["StringExtensionTest"]
    ext --> p["ByteExtensionTest"]
    ext --> q["IntPtrExtensionTest"]
    ext --> r["FloatingPointExtensionTest"]
    ext --> s["EnumerableExtensionTests"]
    scan --> t["Comparer/ (ByteMemoryComparerTest, etc.)"]
    scan --> u["BytePatternTest"]
    mem --> v["MemoryBufferTest"]
    addr --> w["ParserTest, TokenizerTest, ExecutorTest, ..."]
```

The `x86` and `x64` build configurations each define a `RECLASSNET64` conditional symbol, mirroring the same flag used in the main project to toggle pointer-width–dependent code paths.

Sources: [ReClass.NET_Tests/ReClass.NET_Tests.csproj:1-130]()

---

# Page: Endian Bit Converter

# Endian Bit Converter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/Util/Conversion/BigEndianBitConverter.cs](ReClass.NET/Util/Conversion/BigEndianBitConverter.cs)
- [ReClass.NET/Util/Conversion/EndianBitConverter.cs](ReClass.NET/Util/Conversion/EndianBitConverter.cs)
- [ReClass.NET/Util/Conversion/LittleEndianBitConverter.cs](ReClass.NET/Util/Conversion/LittleEndianBitConverter.cs)
- [ReClass.NET_Tests/ReClass.NET_Tests.csproj](ReClass.NET_Tests/ReClass.NET_Tests.csproj)
- [ReClass.NET_Tests/Util/Conversion/BigEndianBitConverterTest.cs](ReClass.NET_Tests/Util/Conversion/BigEndianBitConverterTest.cs)
- [ReClass.NET_Tests/Util/Conversion/EndianBitConverterTest.cs](ReClass.NET_Tests/Util/Conversion/EndianBitConverterTest.cs)
- [ReClass.NET_Tests/Util/Conversion/LittleEndianBitConverterTest.cs](ReClass.NET_Tests/Util/Conversion/LittleEndianBitConverterTest.cs)

</details>



This page documents the `EndianBitConverter` abstract class, its two concrete implementations (`LittleEndianBitConverter` and `BigEndianBitConverter`), the `Int32FloatUnion` helper struct, and the xUnit/NFluent test suite that covers them. These types live in `ReClassNET.Util.Conversion` and provide a uniform API for converting between raw byte arrays and primitive numeric types regardless of byte order. For how these converters are consumed during memory scanning, see [Memory Comparers](#6.2).

---

## Class Hierarchy

**Diagram: EndianBitConverter class hierarchy**

```mermaid
classDiagram
    class EndianBitConverter {
        <<abstract>>
        +Little : LittleEndianBitConverter$
        +Big : BigEndianBitConverter$
        +System : EndianBitConverter$
        +ToBoolean(byte[], int) bool
        +ToChar(byte[], int) char
        +ToInt16(byte[], int) short
        +ToUInt16(byte[], int) ushort
        +ToInt32(byte[], int) int
        +ToUInt32(byte[], int) uint
        +ToInt64(byte[], int) long
        +ToUInt64(byte[], int) ulong
        +ToSingle(byte[], int) float
        +ToDouble(byte[], int) double
        +GetBytes(bool) byte[]
        +GetBytes(char) byte[]
        +GetBytes(short) byte[]
        +GetBytes(ushort) byte[]
        +GetBytes(int) byte[]
        +GetBytes(uint) byte[]
        +GetBytes(long) byte[]
        +GetBytes(ulong) byte[]
        +GetBytes(float) byte[]
        +GetBytes(double) byte[]
        #FromBytes(byte[], int, int) long*
        #ToBytes(long, int) byte[]*
    }
    class LittleEndianBitConverter {
        #FromBytes(byte[], int, int) long
        #ToBytes(long, int) byte[]
    }
    class BigEndianBitConverter {
        #FromBytes(byte[], int, int) long
        #ToBytes(long, int) byte[]
    }
    class Int32FloatUnion {
        <<struct, LayoutKind.Explicit>>
        +IntValue : int
        +FloatValue : float
        +Int32FloatUnion(int)
        +Int32FloatUnion(float)
    }
    EndianBitConverter <|-- LittleEndianBitConverter
    EndianBitConverter <|-- BigEndianBitConverter
    EndianBitConverter ..> Int32FloatUnion : "uses for float↔int reinterpret"
```

Sources: [ReClass.NET/Util/Conversion/EndianBitConverter.cs:1-83](), [ReClass.NET/Util/Conversion/LittleEndianBitConverter.cs:1-39](), [ReClass.NET/Util/Conversion/BigEndianBitConverter.cs:1-39]()

---

## `EndianBitConverter` Abstract Class

[ReClass.NET/Util/Conversion/EndianBitConverter.cs:6-83]()

`EndianBitConverter` is an abstract base class that implements all public conversion methods in terms of two protected abstract template methods: `FromBytes` and `ToBytes`. Concrete subclasses only need to implement those two methods to get the full conversion API.

### Static Factory Properties

Three static read-only properties provide singleton instances:

| Property | Type | Value |
|---|---|---|
| `Little` | `LittleEndianBitConverter` | Always a `LittleEndianBitConverter` instance |
| `Big` | `BigEndianBitConverter` | Always a `BigEndianBitConverter` instance |
| `System` | `EndianBitConverter` | `Little` if `BitConverter.IsLittleEndian`, else `Big` |

`System` mirrors the byte order of the host machine, making it suitable for reading/writing memory in native format.

Sources: [ReClass.NET/Util/Conversion/EndianBitConverter.cs:8-12]()

---

### `ToXxx` Conversion Methods

All `ToXxx` methods read a fixed number of bytes from a `byte[]` starting at `startIndex` and return a typed value. They delegate to `FromBytes`, which subclasses implement to handle byte order.

**Diagram: ToXxx method dispatch**

```mermaid
flowchart TD
    caller["Caller"]
    ToBoolean["ToBoolean(byte[], int)"]
    ToChar["ToChar(byte[], int)"]
    ToInt16["ToInt16(byte[], int)"]
    ToUInt16["ToUInt16(byte[], int)"]
    ToInt32["ToInt32(byte[], int)"]
    ToUInt32["ToUInt32(byte[], int)"]
    ToInt64["ToInt64(byte[], int)"]
    ToUInt64["ToUInt64(byte[], int)"]
    ToSingle["ToSingle(byte[], int)"]
    ToDouble["ToDouble(byte[], int)"]
    FromBytes["FromBytes(byte[], int, int) [abstract]"]
    BitConverterToBoolean["BitConverter.ToBoolean()"]
    Int64BitsToDouble["BitConverter.Int64BitsToDouble()"]
    Int32FloatUnionSingle["Int32FloatUnion.FloatValue"]

    caller --> ToBoolean
    caller --> ToChar
    caller --> ToInt16
    caller --> ToUInt16
    caller --> ToInt32
    caller --> ToUInt32
    caller --> ToInt64
    caller --> ToUInt64
    caller --> ToSingle
    caller --> ToDouble

    ToBoolean --> BitConverterToBoolean
    ToChar --> FromBytes
    ToInt16 --> FromBytes
    ToUInt16 --> FromBytes
    ToInt32 --> FromBytes
    ToUInt32 --> FromBytes
    ToInt64 --> FromBytes
    ToUInt64 --> FromBytes
    ToSingle --> ToInt32
    ToInt32 --> Int32FloatUnionSingle
    ToDouble --> ToInt64
    ToInt64 --> Int64BitsToDouble
```

Sources: [ReClass.NET/Util/Conversion/EndianBitConverter.cs:15-33]()

| Method | Bytes read | Delegates to |
|---|---|---|
| `ToBoolean` | 1 | `BitConverter.ToBoolean` directly (endian-neutral) |
| `ToChar` | 2 | `FromBytes` → cast to `char` |
| `ToInt16` | 2 | `FromBytes` → cast to `short` |
| `ToUInt16` | 2 | `FromBytes` → cast to `ushort` |
| `ToInt32` | 4 | `FromBytes` → cast to `int` |
| `ToUInt32` | 4 | `FromBytes` → cast to `uint` |
| `ToInt64` | 8 | `FromBytes` directly |
| `ToUInt64` | 8 | `FromBytes` → cast to `ulong` |
| `ToSingle` | 4 | `ToInt32` → `Int32FloatUnion.FloatValue` |
| `ToDouble` | 8 | `ToInt64` → `BitConverter.Int64BitsToDouble` |

Note: `ToBoolean` bypasses `FromBytes` entirely and uses `BitConverter.ToBoolean`, since a single-byte boolean has no endianness concern.

Sources: [ReClass.NET/Util/Conversion/EndianBitConverter.cs:15-33]()

---

### `GetBytes` Overloads

All `GetBytes` overloads produce a `byte[]` from a typed value. They delegate to `ToBytes`, except for booleans and floating-point types which require special handling.

| Overload | Output size | Delegates to |
|---|---|---|
| `GetBytes(bool)` | 1 | `BitConverter.GetBytes(bool)` directly |
| `GetBytes(char)` | 2 | `ToBytes(value, 2)` |
| `GetBytes(short)` | 2 | `ToBytes(value, 2)` |
| `GetBytes(ushort)` | 2 | `ToBytes(value, 2)` |
| `GetBytes(int)` | 4 | `ToBytes(value, 4)` |
| `GetBytes(uint)` | 4 | `ToBytes(value, 4)` |
| `GetBytes(long)` | 8 | `ToBytes(value, 8)` |
| `GetBytes(ulong)` | 8 | `ToBytes(unchecked((long)value), 8)` |
| `GetBytes(float)` | 4 | `Int32FloatUnion(value).IntValue` → `ToBytes(..., 4)` |
| `GetBytes(double)` | 8 | `BitConverter.DoubleToInt64Bits(value)` → `ToBytes(..., 8)` |

Sources: [ReClass.NET/Util/Conversion/EndianBitConverter.cs:38-58]()

---

### `Int32FloatUnion` Helper Struct

`Int32FloatUnion` is a `private readonly struct` declared inside `EndianBitConverter`. It uses `[StructLayout(LayoutKind.Explicit)]` with both fields at `[FieldOffset(0)]` to reinterpret the same 4 bytes as either an `int` or a `float` without any arithmetic conversion.

[ReClass.NET/Util/Conversion/EndianBitConverter.cs:61-81]()

```
[StructLayout(LayoutKind.Explicit)]
private readonly struct Int32FloatUnion
{
    [FieldOffset(0)] public readonly int IntValue;
    [FieldOffset(0)] public readonly float FloatValue;

    internal Int32FloatUnion(int value)   { FloatValue = 0.0f; IntValue = value; }
    internal Int32FloatUnion(float value) { IntValue = 0;      FloatValue = value; }
}
```

This approach is used instead of `unsafe` pointer casting. `ToSingle` constructs the union from `int` bits and reads `FloatValue`; `GetBytes(float)` constructs from the `float` and reads `IntValue`.

Sources: [ReClass.NET/Util/Conversion/EndianBitConverter.cs:61-81]()

---

### Abstract Template Methods

| Method | Signature | Role |
|---|---|---|
| `FromBytes` | `protected abstract long FromBytes(byte[] value, int index, int bytesToConvert)` | Read `bytesToConvert` bytes from `value[index..]` and return as `long` |
| `ToBytes` | `protected abstract byte[] ToBytes(long value, int bytes)` | Serialize `value` into a `byte[]` of length `bytes` |

Both methods receive all data as `long`/`byte[]`; the public API handles all type narrowing and widening via casts.

Sources: [ReClass.NET/Util/Conversion/EndianBitConverter.cs:35-58]()

---

## `LittleEndianBitConverter`

[ReClass.NET/Util/Conversion/LittleEndianBitConverter.cs:1-39]()

`LittleEndianBitConverter` is a `sealed` class. Its byte ordering places the least significant byte first (lowest address).

**`FromBytes`:** iterates from the last byte in the window backward, shifting left 8 bits and OR-ing each byte in:

```
ret = (ret << 8) | buffer[index + bytesToConvert - 1 - i]
```

This means `buffer[index]` is the LSB.

**`ToBytes`:** iterates from index 0 upward, placing the lowest byte of `value` at `buffer[0]`:

```
buffer[i] = (byte)(value & 0xFF); value >>= 8;
```

**Error handling:** `FromBytes` throws `ArgumentNullException` if `buffer` is null, and `ArgumentOutOfRangeException` if `index + bytesToConvert > buffer.Length`.

Sources: [ReClass.NET/Util/Conversion/LittleEndianBitConverter.cs:7-38]()

---

## `BigEndianBitConverter`

[ReClass.NET/Util/Conversion/BigEndianBitConverter.cs:1-39]()

`BigEndianBitConverter` is a `sealed` class. Its byte ordering places the most significant byte first (lowest address).

**`FromBytes`:** iterates from `buffer[index]` forward, shifting left 8 bits and OR-ing each byte in:

```
ret = (ret << 8) | buffer[index + i]
```

**`ToBytes`:** iterates from `buffer[endOffset]` downward, placing the lowest byte of `value` at the last position:

```
buffer[endOffset - i] = (byte)(value & 0xFF); value >>= 8;
```

**Error handling:** Same as `LittleEndianBitConverter` — `ArgumentNullException` for null buffer, `ArgumentOutOfRangeException` for out-of-range index.

Sources: [ReClass.NET/Util/Conversion/BigEndianBitConverter.cs:7-38]()

---

## Byte Order Comparison

The following table shows how the integer value `1` (decimal) is serialized by each converter:

| Type | Little-endian bytes | Big-endian bytes |
|---|---|---|
| `short` (2 bytes) | `01 00` | `00 01` |
| `int` (4 bytes) | `01 00 00 00` | `00 00 00 01` |
| `long` (8 bytes) | `01 00 00 00 00 00 00 00` | `00 00 00 00 00 00 00 01` |

And for `float` `10.0f` (IEEE 754 bits = `0x41200000`):

| Converter | Bytes |
|---|---|
| Little-endian | `00 00 20 41` |
| Big-endian | `41 20 00 00` |

Sources: [ReClass.NET_Tests/Util/Conversion/LittleEndianBitConverterTest.cs:48-82](), [ReClass.NET_Tests/Util/Conversion/BigEndianBitConverterTest.cs:48-82]()

---

## Test Suite

The test project `ReClass.NET_Tests` uses **xUnit** as the test runner and **NFluent** for fluent assertions. Three test classes cover the converter:

| Test class | File | Covers |
|---|---|---|
| `EndianBitConverterTest` | `Util/Conversion/EndianBitConverterTest.cs` | Static properties non-null; `System` resolves to correct concrete type |
| `LittleEndianBitConverterTest` | `Util/Conversion/LittleEndianBitConverterTest.cs` | All `GetBytes` overloads; all `ToXxx` overloads; null/bounds error handling |
| `BigEndianBitConverterTest` | `Util/Conversion/BigEndianBitConverterTest.cs` | All `GetBytes` overloads; all `ToXxx` overloads; null/bounds error handling |

**Diagram: Test structure**

```mermaid
flowchart LR
    subgraph TestProject["ReClass.NET_Tests (xUnit + NFluent)"]
        EndianBitConverterTest["EndianBitConverterTest\n- Properties_AreNotNull\n- Types"]
        LittleEndianBitConverterTest["LittleEndianBitConverterTest\n- ToXXX_ThrowsOnNull\n- ToXXX_ThrowsOnInvalidIndexOrSize\n- GetBytes\n- ToXXX"]
        BigEndianBitConverterTest["BigEndianBitConverterTest\n- ToXXX_ThrowsOnNull\n- ToXXX_ThrowsOnInvalidIndexOrSize\n- GetBytes\n- ToXXX"]
    end
    subgraph Production["ReClass.NET (ReClassNET.Util.Conversion)"]
        EndianBitConverter["EndianBitConverter (abstract)"]
        LittleEndianBitConverter["LittleEndianBitConverter (sealed)"]
        BigEndianBitConverter["BigEndianBitConverter (sealed)"]
    end
    EndianBitConverterTest --> EndianBitConverter
    LittleEndianBitConverterTest --> LittleEndianBitConverter
    BigEndianBitConverterTest --> BigEndianBitConverter
    EndianBitConverter <|-- LittleEndianBitConverter
    EndianBitConverter <|-- BigEndianBitConverter
```

Sources: [ReClass.NET_Tests/Util/Conversion/EndianBitConverterTest.cs:1-25](), [ReClass.NET_Tests/Util/Conversion/LittleEndianBitConverterTest.cs:1-114](), [ReClass.NET_Tests/Util/Conversion/BigEndianBitConverterTest.cs:1-114](), [ReClass.NET_Tests/ReClass.NET_Tests.csproj:94-96]()

### Error Conditions Tested

Both `LittleEndianBitConverterTest` and `BigEndianBitConverterTest` verify these invariants via `Check.ThatCode(...).Throws<T>()`:

| Condition | Exception thrown |
|---|---|
| `buffer` argument is `null` | `ArgumentNullException` |
| `buffer.Length < bytesToConvert` (e.g., 3-byte buffer for a 4-byte read) | `ArgumentOutOfRangeException` |
| `index + bytesToConvert > buffer.Length` (e.g., offset 1 in a 4-byte buffer for a 4-byte read) | `ArgumentOutOfRangeException` |

Sources: [ReClass.NET_Tests/Util/Conversion/LittleEndianBitConverterTest.cs:11-27](), [ReClass.NET_Tests/Util/Conversion/BigEndianBitConverterTest.cs:11-28]()

---

## Usage Context

`EndianBitConverter.Little` is the primary instance used in the memory scanner comparers (see [Memory Comparers](#6.2)) when reading candidate values from raw byte buffers during scan passes. The `System` property is available for cases where the host machine's native byte order is required, such as when interpreting memory regions from a process running on the same machine.

---

# Page: RTF Builder

# RTF Builder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/Util/Rtf/RtfBuilder.RtfFormatWrapper.cs](ReClass.NET/Util/Rtf/RtfBuilder.RtfFormatWrapper.cs)
- [ReClass.NET/Util/Rtf/RtfBuilder.cs](ReClass.NET/Util/Rtf/RtfBuilder.cs)
- [ReClass.NET_Launcher/App.config](ReClass.NET_Launcher/App.config)
- [ReClass.NET_Launcher/ReClass.NET_Launcher.csproj](ReClass.NET_Launcher/ReClass.NET_Launcher.csproj)

</details>



## Purpose and Scope

`RtfBuilder` is a utility class that programmatically constructs RTF (Rich Text Format) documents by accumulating styled text runs into an internal buffer. It handles font and color table registration, RTF control word escaping, and inline formatting scoping. The RTF output is consumed by UI components — primarily the memory view — to render styled, colored text in rich-text capable controls.

This page covers only the `RtfBuilder` utility. For the node drawing system that calls it, see [Memory View Control](#4.3).

---

## Files

| File | Role |
|---|---|
| `ReClass.NET/Util/Rtf/RtfBuilder.cs` | Main class: buffer, formatting state, table management, escaping, `ToString` |
| `ReClass.NET/Util/Rtf/RtfBuilder.RtfFormatWrapper.cs` | Nested `RtfFormatWrapper` partial class (IDisposable formatting scope) |

`RtfBuilder` is declared as `partial`, with `RtfFormatWrapper` defined in the second file.

---

## Class Structure

**Class decomposition diagram**

```mermaid
classDiagram
    class RtfBuilder {
        -StringBuilder buffer
        -Color defaultForeColor
        -Color defaultBackColor
        -float defaultFontSize
        -List~Color~ usedColors
        -List~string~ usedFonts
        -Color foreColor
        -Color backColor
        -int fontIndex
        -float fontSize
        -FontStyle fontStyle
        +RtfBuilder()
        +RtfBuilder(RtfFont, float)
        +Append(char) RtfBuilder
        +Append(string) RtfBuilder
        +AppendLine() RtfBuilder
        +AppendLine(string) RtfBuilder
        +AppendParagraph() RtfBuilder
        +AppendPage() RtfBuilder
        +AppendLevel(int) RtfBuilder
        +SetForeColor(Color) RtfBuilder
        +SetBackColor(Color) RtfBuilder
        +SetFont(RtfFont) RtfBuilder
        +SetFontSize(float) RtfBuilder
        +SetFontStyle(FontStyle) RtfBuilder
        +Reset() RtfBuilder
        +ToString() string
        #IndexOfColor(Color) int
        -IndexOfFont(RtfFont) int
        -IndexOfRawFont(string) int
        -GetKnownFontString(RtfFont) string$
        -EscapeString(string) string$
    }

    class RtfFormatWrapper {
        -RtfBuilder builder
        +RtfFormatWrapper(RtfBuilder)
        +Dispose()
    }

    RtfBuilder +-- RtfFormatWrapper : "nested partial class"
```

Sources: [ReClass.NET/Util/Rtf/RtfBuilder.cs:1-281](), [ReClass.NET/Util/Rtf/RtfBuilder.RtfFormatWrapper.cs:1-122]()

---

## Constructors

| Constructor | Defaults |
|---|---|
| `RtfBuilder()` | Font: `RtfFont.Calibri`, size: `22.0f` |
| `RtfBuilder(RtfFont defaultFont, float defaultFontSize)` | Caller-specified font and size |

Both constructors:
- Pre-populate `usedColors` with the default foreground color (`Color.Black`) and default background color (`Color.Empty`) so they occupy indices 1 and 2 in the RTF color table.
- Set `fontStyle` to `FontStyle.Regular`.
- Set `foreColor` and `backColor` to their defaults.
- Call `IndexOfFont(defaultFont)` to register the default font in `usedFonts`.

Sources: [ReClass.NET/Util/Rtf/RtfBuilder.cs:29-50]()

---

## Formatting State and Setter Methods

Formatting state is held as instance fields and applied per text run. All setters return `this` for method chaining.

| Method | Field Modified | Effect |
|---|---|---|
| `SetForeColor(Color)` | `foreColor` | Text foreground color for next `Append` call |
| `SetBackColor(Color)` | `backColor` | Text highlight/background color for next `Append` call |
| `SetFont(RtfFont)` | `fontIndex` | Selects a registered font by enum value |
| `SetFontSize(float)` | `fontSize` | Half-point font size (RTF convention) |
| `SetFontStyle(FontStyle)` | `fontStyle` | `Bold`, `Italic`, `Underline`, `Strikeout` flags |

Formatting is **transient per append call** — `RtfFormatWrapper` resets these fields back to defaults on disposal (see below).

Sources: [ReClass.NET/Util/Rtf/RtfBuilder.cs:115-148]()

---

## Append Methods

All append methods are chainable (return `this`).

| Method | RTF Output |
|---|---|
| `Append(char)` | Delegates to `Append(string)` |
| `Append(string)` | Escaped text wrapped in a `RtfFormatWrapper` scope; newlines become `\line` |
| `AppendLine()` | Emits `\line` control word |
| `AppendLine(string)` | `Append(value)` then `AppendLine()` |
| `AppendParagraph()` | Emits `\par` control word |
| `AppendPage()` | Emits `\page` control word |
| `AppendLevel(int)` | Emits `\level{n}` control word |
| `Reset()` | Emits `\pard` (reset paragraph formatting) |

### Append flow

**`Append(string)` call sequence**

```mermaid
sequenceDiagram
    participant Caller
    participant RtfBuilder
    participant RtfFormatWrapper
    participant buffer as "StringBuilder buffer"

    Caller->>RtfBuilder: "Append(value)"
    RtfBuilder->>RtfBuilder: "EscapeString(value)"
    RtfBuilder->>RtfFormatWrapper: "new RtfFormatWrapper(this)"
    RtfFormatWrapper->>buffer: "write \\b, \\i, \\cf{n}, \\highlight{n}, etc."
    RtfFormatWrapper-->>RtfBuilder: "formatting open"
    RtfBuilder->>buffer: "write escaped text"
    RtfBuilder->>RtfFormatWrapper: "Dispose()"
    RtfFormatWrapper->>buffer: "write \\b0, \\i0, \\cf0, \\highlight0, etc."
    RtfFormatWrapper->>RtfBuilder: "reset fontStyle, fontSize, fontIndex, colors"
    RtfFormatWrapper-->>RtfBuilder: "formatting closed"
    RtfBuilder-->>Caller: "return this"
```

Sources: [ReClass.NET/Util/Rtf/RtfBuilder.cs:52-113]()

---

## RtfFormatWrapper — Scoped Formatting

`RtfFormatWrapper` is a private nested `IDisposable` class inside `RtfBuilder`. It is only instantiated inside `Append(string)` via a `using` statement, ensuring formatting control words always appear in matched open/close pairs around the text content.

### Constructor behavior (formatting open)

Inspects the builder's current formatting state and conditionally emits RTF control words:

| Condition | Control word emitted |
|---|---|
| `fontStyle` has `Bold` | `\b` |
| `fontStyle` has `Italic` | `\i` |
| `fontStyle` has `Underline` | `\ul` |
| `fontStyle` has `Strikeout` | `\strike` |
| `fontSize != defaultFontSize` | `\fs{n}` |
| `fontIndex != 0` | `\f{n}` |
| `foreColor != defaultForeColor` | `\cf{n}` |
| `backColor != defaultBackColor` | `\highlight{n}` |

If any control words were written, a trailing space is appended.

### `Dispose()` behavior (formatting close)

Emits the corresponding reset control words and resets the builder's fields:

| Open | Close |
|---|---|
| `\b` | `\b0` |
| `\i` | `\i0` |
| `\ul` | `\ulnone` |
| `\strike` | `\strike0` |
| `\fs{n}` | `\fs{defaultFontSize}` |
| `\f{n}` | `\f0` |
| `\cf{n}` | `\cf0` |
| `\highlight{n}` | `\highlight0` |

Fields `fontStyle`, `fontSize`, `fontIndex`, `foreColor`, and `backColor` are all reset to their default values on disposal.

Sources: [ReClass.NET/Util/Rtf/RtfBuilder.RtfFormatWrapper.cs:1-122]()

---

## Color Table Management

Colors are tracked in the `usedColors` list. Two colors are always pre-registered at construction:

- Index 0 (RTF index 1): `defaultForeColor` (`Color.Black`)
- Index 1 (RTF index 2): `defaultBackColor` (`Color.Empty`)

`IndexOfColor(Color)` [ReClass.NET/Util/Rtf/RtfBuilder.cs:150-158]() adds a color to `usedColors` if not already present, then returns a **1-based** index (RTF color table indices are 1-based). This index is used directly in `\cf{n}` and `\highlight{n}` control words.

---

## Font Table Management

Fonts are tracked in the `usedFonts` list as RTF font table entry format strings. The `RtfFont` enum maps to known font descriptors via `GetKnownFontString(RtfFont)`:

| `RtfFont` value | RTF font family | Font name |
|---|---|---|
| `Arial` | `\fswiss` | Arial |
| `Calibri` | `\fnil` | Calibri |
| `Consolas` | `\fmodern` | Consolas |
| `CourierNew` | `\fmodern` | Courier New |
| `Impact` | `\fswiss` | Impact |
| `LucidaConsole` | `\fmodern` | Lucida Console |
| `MSSansSerif` | `\fswiss` | MS Reference Sans Serif |
| `Symbol` | `\ftech` | Symbol |

Each entry is a format string with a `{0}` placeholder for the font index, which is filled in during `ToString()`. `IndexOfRawFont` adds and returns a 0-based index; the `\f{n}` control word uses this index directly.

Sources: [ReClass.NET/Util/Rtf/RtfBuilder.cs:160-204]()

---

## Character Escaping

`EscapeString(string)` is a private static method applied to all text before it is written to the buffer.

**Escaping rules (applied in order):**

1. **RTF special characters** — if the string contains `{`, `}`, or `\`, they are replaced with `\{`, `\}`, `\\`.
2. **Tabs and non-Latin characters** — if any character is `> 255` or is `\t`, the string is rebuilt character-by-character:
   - `\t` → `\tab `
   - `c <= 255` → written as-is
   - `c > 255` → `\u{codepoint}?` (RTF Unicode escape with fallback `?`)

Sources: [ReClass.NET/Util/Rtf/RtfBuilder.cs:244-279]()

---

## `ToString()` — RTF Document Assembly

`ToString()` assembles the complete RTF document from the accumulated buffer and registered tables.

**Output structure diagram**

```mermaid
flowchart TD
    A["RTF document header\n{\\rtf1\\ansi\\ansicpg1252\\deff0\\deflang3081"]
    B["Font table\n{\\fonttbl {\\f0 ...} {\\f1 ...} ...}"]
    C["Color table\n{\\colortbl ; \\redN\\greenN\\blueN; ...}"]
    D["View and paragraph reset\n\\viewkind4\\uc1\\pard\\plain\\f0\\fsN"]
    E["Accumulated body content\n(from buffer StringBuilder)"]
    F["Closing brace\n}"]

    A --> B --> C --> D --> E --> F
```

The color table uses a leading semicolon (`;`) after `\colortbl` to create an implicit empty entry at color index 0, which RTF readers use as "no color override". All `usedColors` entries follow.

Sources: [ReClass.NET/Util/Rtf/RtfBuilder.cs:213-242]()

---

## Usage Pattern

The typical call pattern uses method chaining to set formatting before each `Append` call. Because `RtfFormatWrapper` resets formatting on disposal, each `Append` call is self-contained.

```
// Example usage pattern (not new code — describes what callers do)
builder
    .SetForeColor(Color.Red)
    .SetFontStyle(FontStyle.Bold)
    .Append("FieldName")          // emits \b \cf2 FieldName \b0 \cf0
    .SetForeColor(Color.Gray)
    .Append(" // comment")        // emits \cf3  // comment \cf0
    .AppendLine();
```

The chained formatting calls mutate state fields, and the subsequent `Append` call consumes and resets that state via `RtfFormatWrapper`.

---

## Data Flow Summary

**End-to-end data flow**

```mermaid
flowchart LR
    caller["Caller\n(e.g. node Draw method)"]
    setters["SetForeColor / SetFontStyle\n/ SetFont / SetFontSize"]
    append["Append(string)"]
    escape["EscapeString(value)"]
    wrapper["RtfFormatWrapper\nctor + Dispose"]
    buffer["StringBuilder buffer\n(RTF body)"]
    colortbl["usedColors list\n(color table)"]
    fonttbl["usedFonts list\n(font table)"]
    toString["ToString()\nassembles full RTF"]
    output["RTF string\n(consumed by RichTextBox)"]

    caller --> setters
    setters --> append
    append --> escape
    escape --> wrapper
    wrapper --> buffer
    wrapper --> colortbl
    wrapper --> fonttbl
    buffer --> toString
    colortbl --> toString
    fonttbl --> toString
    toString --> output
```

Sources: [ReClass.NET/Util/Rtf/RtfBuilder.cs:1-281](), [ReClass.NET/Util/Rtf/RtfBuilder.RtfFormatWrapper.cs:1-122]()

---

# Page: String and LINQ Extensions

# String and LINQ Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/Extensions/StringExtensions.cs](ReClass.NET/Extensions/StringExtensions.cs)
- [ReClass.NET/Memory/NodeDissector.cs](ReClass.NET/Memory/NodeDissector.cs)
- [ReClass.NET/Nodes/BaseHexCommentNode.cs](ReClass.NET/Nodes/BaseHexCommentNode.cs)
- [ReClass.NET/Nodes/INodeInfoReader.cs](ReClass.NET/Nodes/INodeInfoReader.cs)
- [ReClass.NET/Util/Rtf/RtfBuilder.RtfFormatWrapper.cs](ReClass.NET/Util/Rtf/RtfBuilder.RtfFormatWrapper.cs)
- [ReClass.NET/Util/Rtf/RtfBuilder.cs](ReClass.NET/Util/Rtf/RtfBuilder.cs)
- [ReClass.NET_Launcher/App.config](ReClass.NET_Launcher/App.config)
- [ReClass.NET_Launcher/ReClass.NET_Launcher.csproj](ReClass.NET_Launcher/ReClass.NET_Launcher.csproj)
- [ReClass.NET_Tests/Extensions/StringExtensionTest.cs](ReClass.NET_Tests/Extensions/StringExtensionTest.cs)

</details>



This page documents the extension methods in `ReClass.NET/Extensions/StringExtensions.cs` and the related LINQ utilities under `ReClass.NET/Extensions/`. These methods support string printability detection, byte sequence decoding, hex parsing, and general collection manipulation used throughout the node system, memory dissection, and UI layers.

For the node rendering that calls these methods, see [3.4](#3.4). For the memory scanner comparers that also inspect raw byte data, see [6.2](#6.2).

---

## StringExtensions Overview

All methods live in the static class `StringExtension` in [ReClass.NET/Extensions/StringExtensions.cs:10-111]().

There are two functional groups:

| Group | Methods |
|---|---|
| Printability detection | `IsPrintable`, `CalculatePrintableDataThreshold`, `IsPrintableData`, `IsLikelyPrintableData` |
| Byte sequence interpretation | `InterpretAsSingleByteCharacter`, `InterpretAsDoubleByteCharacter` |
| String utilities | `LimitLength`, `TryGetHexString` |

**Diagram: StringExtension method dependency chain**

```mermaid
flowchart TD
  A["IsPrintable(char)"]
  B["CalculatePrintableDataThreshold(IEnumerable<char>)"]
  C["IsPrintableData(IEnumerable<char>)"]
  D["IsLikelyPrintableData(IEnumerable<char>)"]
  E["InterpretAsSingleByteCharacter(IEnumerable<byte>)"]
  F["InterpretAsDoubleByteCharacter(IEnumerable<byte>)"]

  A --> B
  B --> C
  B --> D
  E --> C
  E --> D
  F --> C
  F --> D
```

Sources: [ReClass.NET/Extensions/StringExtensions.cs:1-111]()

---

## Printability Detection

### `IsPrintable(this char c)`

[ReClass.NET/Extensions/StringExtensions.cs:14-17]()

Returns `true` if `c` falls within the printable ASCII range `' '` to `'~'` (0x20–0x7E), the extended Latin range `'\xA1'` to `'\xFF'`, **and** is not the Unicode replacement character `'\xFFFD'` (`U+FFFD`, i.e., `'<EFBFBD>'`).

The exclusion of `'\xFFFD'` prevents false-positives when UTF-8 decoding produces replacement characters for invalid byte sequences.

### `CalculatePrintableDataThreshold(this IEnumerable<char> source)`

[ReClass.NET/Extensions/StringExtensions.cs:55-84]()

Returns a `float` in `[0.0, 1.0]` representing the fraction of characters that are printable, counted **only from the start of the sequence until the first non-printable character**. Once a non-printable character is encountered, counting stops; all remaining characters are still counted in the denominator.

**Example behavior** (from the test suite):

| Input sequence | Result |
|---|---|
| `[]` (empty) | `0.0` |
| `['\0']` | `0.0` |
| `['a']` | `1.0` |
| `['a', '\0']` | `0.5` |
| `['\0', 'a']` | `0.0` |
| `['a', 'a', '\0', '\0']` | `0.5` |

Sources: [ReClass.NET/Extensions/StringExtensions.cs:55-84](), [ReClass.NET_Tests/Extensions/StringExtensionTest.cs:84-102]()

### `IsPrintableData(this IEnumerable<char> source)`

[ReClass.NET/Extensions/StringExtensions.cs:39-43]()

Returns `true` when `CalculatePrintableDataThreshold` returns **exactly 1.0** — i.e., every character from start to finish is printable with no null terminator in the interior.

### `IsLikelyPrintableData(this IEnumerable<char> source)`

[ReClass.NET/Extensions/StringExtensions.cs:47-52]()

Returns `true` when `CalculatePrintableDataThreshold` returns **≥ 0.75**. This looser check permits a null-terminated string padded with zeroes to still be classified as printable, as long as at least 75% of the bytes are printable from the beginning.

**Diagram: Threshold routing**

```mermaid
flowchart LR
  subgraph "CalculatePrintableDataThreshold(source)"
    T["ratio = countValid / countAll"]
  end
  T -->|"ratio >= 1.0"| IP["IsPrintableData → true"]
  T -->|"ratio >= 0.75"| LP["IsLikelyPrintableData → true"]
  T -->|"ratio < 0.75"| NP["both → false"]
```

Sources: [ReClass.NET/Extensions/StringExtensions.cs:39-52]()

---

## Byte Sequence Interpretation

### `InterpretAsSingleByteCharacter(this IEnumerable<byte> source)`

[ReClass.NET/Extensions/StringExtensions.cs:20-25]()

Casts each `byte` directly to `char` using `(char)b`. This is a low-cost LINQ projection suitable for ASCII/Latin-1 encoded data. It does **not** decode UTF-8 multi-byte sequences; each byte becomes exactly one `char`.

### `InterpretAsDoubleByteCharacter(this IEnumerable<byte> source)`

[ReClass.NET/Extensions/StringExtensions.cs:28-36]()

Materializes the source to a `byte[]`, then uses `Buffer.BlockCopy` to reinterpret every two consecutive bytes as a single UTF-16 `char`. The output length is `source.Length / 2`. This is the correct interpretation for UTF-16LE encoded memory (Windows wide strings).

**Diagram: Byte decoding pathways**

```mermaid
flowchart LR
  B["byte[]\n(raw memory)"]
  SBC["InterpretAsSingleByteCharacter\n(char)(byte)"]
  DBC["InterpretAsDoubleByteCharacter\nBuffer.BlockCopy / 2 bytes → char"]
  IsPD["IsPrintableData"]
  IsLPD["IsLikelyPrintableData"]

  B --> SBC --> IsPD
  B --> SBC --> IsLPD
  B --> DBC --> IsPD
  B --> DBC --> IsLPD
```

Sources: [ReClass.NET/Extensions/StringExtensions.cs:20-36]()

---

## String Utility Methods

### `LimitLength(this string s, int length)`

[ReClass.NET/Extensions/StringExtensions.cs:87-98]()

Returns `s` unchanged if `s.Length <= length`; otherwise returns `s.Substring(0, length)`. Marked `[Pure]`. Throws `ArgumentOutOfRangeException` if `length` is negative (via `Substring`).

### `TryGetHexString(this string s, out string value)`

[ReClass.NET/Extensions/StringExtensions.cs:100-109]()

Matches `s` against the compiled regex `^(0x|h)?([0-9A-F]+)$` (case-insensitive). If it matches, `value` is set to the hex digit group (group 2, stripped of any prefix), and the method returns `true`. If not, `value` is `null` and the method returns `false`.

**Supported prefixes:**

| Input format | Example | Extracted value |
|---|---|---|
| No prefix | `"1A2B"` | `"1A2B"` |
| `0x` prefix | `"0x1A2B"` | `"1A2B"` |
| `h` prefix | `"h1A2B"` | `"1A2B"` |
| Invalid | `"-0x1A"` | `null` |

This method is used in the address parser to normalize user-entered hex addresses before evaluation.

Sources: [ReClass.NET/Extensions/StringExtensions.cs:100-109](), [ReClass.NET_Tests/Extensions/StringExtensionTest.cs:151-167]()

---

## Usage Across the Codebase

**Diagram: Call sites for StringExtension methods**

```mermaid
flowchart TD
  subgraph "NodeDissector (Memory/NodeDissector.cs)"
    ND1["raw.InterpretAsSingleByteCharacter().IsLikelyPrintableData()"]
    ND2["raw.InterpretAsDoubleByteCharacter().IsLikelyPrintableData()"]
    ND3["data.Take(...).InterpretAsSingleByteCharacter().IsLikelyPrintableData()"]
    ND4["data.InterpretAsDoubleByteCharacter().IsLikelyPrintableData()"]
  end
  subgraph "BaseHexCommentNode (Nodes/BaseHexCommentNode.cs)"
    HC1["data.Take(IntPtr.Size).InterpretAsSingleByteCharacter().IsPrintableData()"]
    HC2["data.Take(IntPtr.Size*2).InterpretAsDoubleByteCharacter().IsPrintableData()"]
  end
  subgraph "StringExtension"
    ISB["InterpretAsSingleByteCharacter"]
    IDB["InterpretAsDoubleByteCharacter"]
    ILP["IsLikelyPrintableData"]
    IP["IsPrintableData"]
  end

  ND1 --> ISB --> ILP
  ND2 --> IDB --> ILP
  ND3 --> ISB
  ND4 --> IDB
  HC1 --> ISB --> IP
  HC2 --> IDB --> IP
```

### `NodeDissector`

[ReClass.NET/Memory/NodeDissector.cs:55-66]() and [ReClass.NET/Memory/NodeDissector.cs:155-167]()

- Uses `IsLikelyPrintableData` to detect whether a hex node's raw bytes look like a UTF-8 or UTF-16 string, guiding node type replacement (e.g., substituting `Utf8TextNode` or `Utf16TextNode`).
- The 0.75 threshold is intentional: null-terminated strings padded to an alignment boundary still classify as likely printable.

### `BaseHexCommentNode`

[ReClass.NET/Nodes/BaseHexCommentNode.cs:76-85]()

- Uses `IsPrintableData` (threshold = 1.0) on a 64-byte read of the pointed-to memory to decide whether to display a string comment in the memory view. This stricter check avoids displaying garbage data as strings in the comment column.

Sources: [ReClass.NET/Memory/NodeDissector.cs:1-178](), [ReClass.NET/Nodes/BaseHexCommentNode.cs:1-114]()

---

## LinqExtensions

The `ReClass.NET/Extensions/` directory also contains LINQ helper extensions (in `LinqExtensions.cs`) used throughout the codebase. While the file was not reproduced here, the pattern of their use is visible in consumers. Common helpers observed include:

- Null-safe iteration helpers for working with `IEnumerable<T>` collections.
- Convenience wrappers like `ForEach`, `WhereNot`, or `None` analogous to standard LINQ operators.

These are narrow utilities that reduce boilerplate in collection traversal within the node tree, scanner pipeline, and file serialization code.

---

## Test Coverage

The test suite for `StringExtension` is in [ReClass.NET_Tests/Extensions/StringExtensionTest.cs:1-169]() using xUnit theory tests and NFluent assertions. Coverage includes:

| Test method | What it verifies |
|---|---|
| `TestIsPrintable` | Known printable characters return `true` |
| `TestIsNotPrintable` | Control characters return `false` |
| `TestLimitLength` | Truncation at boundary and within limit |
| `TestLimitLengthThrows` | Negative length throws `ArgumentOutOfRangeException` |
| `TestInterpretAsSingleByteCharacter` | Byte-to-char identity mapping |
| `TestInterpretAsDoubleByteCharacter` | Two-byte UTF-16 reinterpretation |
| `TestCalculatePrintableDataThreshold` | Exact ratio values for various sequences |
| `TestIsPrintableData` / `TestIsNotPrintableData` | 1.0 threshold |
| `TestIsLikelyPrintableData` / `TestIsNotLikelyPrintableData` | 0.75 threshold |
| `TestTryGetHexString` | Prefix stripping and rejection of invalid input |

Sources: [ReClass.NET_Tests/Extensions/StringExtensionTest.cs:1-169]()
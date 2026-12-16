<!-- source: DeepWiki mcp.deepwiki.com · repo ReClassNET/ReClass.NET · page 1 Overview · fetched 2026-11-16 -->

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


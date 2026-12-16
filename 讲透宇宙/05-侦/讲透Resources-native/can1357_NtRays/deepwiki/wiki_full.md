# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin.cpp](plugin.cpp)

</details>



This document provides an overview of NtRays, a Hex-Rays microcode plugin designed for automated simplification of Windows NT kernel decompilation. It covers the plugin's architecture, core components, and integration with the IDA Pro decompiler ecosystem.

For detailed information about specific plugin components, see [Core Plugin Implementation](#2). For NT system call analysis functionality, see [NT System Call Analysis](#3). For build system configuration, see [Build System and Development](#4).

## What is NtRays

NtRays is a sophisticated IDA Pro plugin that extends the Hex-Rays decompiler's microcode processing pipeline to provide specialized analysis and lifting capabilities for Windows NT kernel binaries. The plugin automatically detects PE files and enhances decompilation by removing kernel-specific artifacts, lifting specialized instructions, and providing intelligent type inference.

**Core Plugin Architecture:**

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        IDA["IDA Pro Host Application"]
        HexRays["Hex-Rays Decompiler Pipeline"]
        PEBinary["Windows PE Binary<br/>(ntoskrnl.exe, hal.dll)"]
    end
    
    subgraph "NtRays Plugin Core"
        PluginMain["ntrays class<br/>(plugin.cpp:1523-1592)"]
        ComponentList["hex::component_list<br/>(plugin.cpp:1526)"]
        StateManager["set_state()<br/>(plugin.cpp:1528-1546)"]
    end
    
    subgraph "Microcode Processing Components"
        Filters["Microcode Filters<br/>- syscall_lifter<br/>- mm_dyn_reloc_lifter<br/>- trapframe_lifter"]
        Optimizers["Instruction Optimizers<br/>- global_optimizer<br/>- syscall_optimizer<br/>- scheduler_hint_optimizer"]
        Callbacks["Hexrays Callbacks<br/>- type_enforcer<br/>- hexrays_popup_event"]
    end
    
    subgraph "NT-Specific Analysis"
        SyscallNetnode["syscall_netnode<br/>(plugin.cpp:324-428)"]
        ApiDescriptors["nt_api_descriptors<br/>(nt_syscalls.hpp)"]
        SyscallMaps["nt_syscall_maps<br/>(nt_syscalls.cpp)"]
    end
    
    IDA --> PluginMain
    HexRays --> ComponentList
    PEBinary --> PluginMain
    
    PluginMain --> StateManager
    StateManager --> ComponentList
    ComponentList --> Filters
    ComponentList --> Optimizers  
    ComponentList --> Callbacks
    
    Filters --> SyscallNetnode
    Optimizers --> SyscallNetnode
    SyscallNetnode --> ApiDescriptors
    SyscallNetnode --> SyscallMaps
```

Sources: [plugin.cpp:1523-1592](), [plugin.cpp:324-428](), [plugin.cpp:1505-1519]()

## Core Functionality

NtRays provides several categories of functionality that work together to improve Windows kernel decompilation:

| Category | Components | Purpose |
|----------|------------|---------|
| **Instruction Lifting** | `syscall_lifter`, `cpuid_lifter`, `simple_instruction_lifter` | Convert low-level instructions to high-level API calls |
| **Code Optimization** | `global_optimizer`, `scheduler_hint_optimizer`, `shadow_pte_*_optimizer` | Remove kernel artifacts and scheduler hints |
| **Memory Management** | `mm_dyn_reloc_lifter`, `trapframe_lifter` | Handle dynamic relocations and trap frame access |
| **Type Enhancement** | `type_enforcer`, `fix_udts()` | Replace kernel types with user-mode equivalents |
| **System Call Analysis** | `syscall_netnode`, `extract_syscall_ids()` | Map system call IDs to API signatures |

**Plugin State Management:**

```mermaid
stateDiagram-v2
    [*] --> CheckFileType: "Plugin Load"
    CheckFileType --> AutoEnable: "PE File Detected"
    CheckFileType --> Disabled: "Non-PE File"
    
    AutoEnable --> ComponentsActive: "set_state(true)"
    Disabled --> ComponentsActive: "User Enable"
    ComponentsActive --> Disabled: "User Disable"
    
    ComponentsActive --> RSBFlush: "remove_rsb_flush()"
    ComponentsActive --> KUserSeg: "create_kuser_seg()"
    ComponentsActive --> TypeFix: "fix_udts()"
    ComponentsActive --> ActionReg: "register_action()"
    
    Disabled --> [*]: "Plugin Unload"
```

Sources: [plugin.cpp:1548-1562](), [plugin.cpp:1442-1501](), [plugin.cpp:1368-1438]()

## Microcode Pipeline Integration

NtRays integrates deeply with the Hex-Rays microcode processing pipeline through multiple extension points:

**Pipeline Component Types:**

```mermaid
graph LR
    subgraph "Microcode Generation Stage"
        Lifters["Microcode Filters<br/>hex::microcode_filter"]
        Lifters --> SyscallLifter["syscall_lifter<br/>(plugin.cpp:485-568)"]
        Lifters --> MmLifter["mm_dyn_reloc_lifter<br/>(plugin.cpp:214-312)"]
        Lifters --> TrapLifter["trapframe_lifter<br/>(plugin.cpp:1158-1224)"]
    end
    
    subgraph "Optimization Stage"
        InsnOpt["Instruction Optimizers<br/>hex::insn_optimizer"]
        InsnOpt --> GlobalOpt["global_optimizer<br/>(plugin.cpp:38-78)"]
        InsnOpt --> SyscallOpt["syscall_optimizer<br/>(plugin.cpp:570-598)"]
        
        BlockOpt["Block Optimizers<br/>hex::block_optimizer"]
        BlockOpt --> SchedOpt["scheduler_hint_optimizer<br/>(plugin.cpp:166-190)"]
    end
    
    subgraph "Type Processing Stage"
        Callbacks["Hexrays Callbacks<br/>hex::hexrays_callback"]
        Callbacks --> TypeEnf["type_enforcer<br/>(plugin.cpp:1354-1367)"]
        Callbacks --> PopupEvent["hexrays_popup_event<br/>(plugin.cpp:805-812)"]
    end
    
    subgraph "Data Management"
        Storage["syscall_netnode<br/>Persistent Storage"]
        Runtime["nt_syscall_map_t<br/>Runtime Mappings"]
    end
    
    SyscallLifter --> Storage
    SyscallOpt --> Storage
    Storage --> Runtime
```

Sources: [plugin.cpp:485-568](), [plugin.cpp:38-78](), [plugin.cpp:166-190](), [plugin.cpp:1354-1367]()

## System Call Processing Architecture

The NT system call analysis subsystem is a critical component that maps low-level `SYSCALL` instructions to high-level Windows API calls:

**Syscall Analysis Flow:**

```mermaid
sequenceDiagram
    participant MB as "mblock_t"
    participant SL as "syscall_lifter" 
    participant SN as "syscall_netnode"
    participant SCM as "nt_syscall_map_t"
    participant AD as "nt_api_descriptors"
    
    MB->>SL: "Process SYSCALL instruction"
    SL->>SN: "get_info(ea)"
    SN->>SN: "Check user-set API (info.api_id)"
    
    alt "User-set API available"
        SN->>AD: "Get signature by api_id"
        AD->>SL: "Return nt_api_descriptor"
    else "Syscall ID known"
        SN->>SCM: "get_scm()->get_api_id(id)"
        SCM->>AD: "Map ID to descriptor"
        AD->>SL: "Return nt_api_descriptor"
    else "Fallback"
        SL->>SL: "Generate generic __syscall"
    end
    
    SL->>MB: "Insert API call into microcode"
```

Sources: [plugin.cpp:485-568](), [plugin.cpp:324-428](), [nt_syscalls.hpp]()

## Plugin Deployment and Integration

NtRays integrates seamlessly with the IDA Pro ecosystem through automatic detection and user interaction mechanisms:

| Integration Point | Implementation | File Location |
|-------------------|----------------|---------------|
| **Auto-detection** | `inf_get_filetype() == f_PE` | [plugin.cpp:1552]() |
| **Persistent State** | `netnode("$ ntrays", 0, true)` | [plugin.cpp:1525]() |
| **User Interface** | Context menus and action handlers | [plugin.cpp:765-812]() |
| **Component Management** | `hex::component_list` | [plugin.cpp:1505-1519]() |

The plugin automatically enables when loading PE files and provides manual control through the plugin menu and right-click context options in the decompiler view.

Sources: [plugin.cpp:1548-1562](), [plugin.cpp:765-812](), [plugin.cpp:1505-1519]()

---

# Page: Features and Capabilities

# Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin.cpp](plugin.cpp)

</details>



This document describes the technical features and capabilities provided by NtRays, a Hex-Rays microcode plugin designed for automated simplification of Windows NT kernel decompilation. NtRays integrates directly into the Hex-Rays microcode pipeline to provide Windows kernel-specific enhancements during the decompilation process.

For information about the core plugin architecture and integration mechanisms, see [System Architecture](#1.2). For details about the NT system call analysis subsystem, see [NT System Call Analysis](#3).

## Microcode Processing Features

NtRays implements a comprehensive set of microcode filters and optimizers that transform low-level assembly instructions into more readable, semantically meaningful representations.

### Instruction Lifting Capabilities

The plugin provides specialized instruction lifters that convert raw assembly instructions into high-level intrinsic calls, making the decompiled code more readable and semantically accurate.

```mermaid
graph TB
    subgraph "Assembly Instructions"
        ASM1["SYSCALL"]
        ASM2["CPUID"]  
        ASM3["INT 2Ch"]
        ASM4["IRETQ"]
        ASM5["XGETBV/XSETBV"]
        ASM6["VMX Instructions"]
        ASM7["CET Instructions"]
    end
    
    subgraph "Microcode Lifters"
        L1["syscall_lifter"]
        L2["cpuid_lifter"]
        L3["nt_assert_lifter"] 
        L4["iretq_lifter"]
        L5["xgetbv_lifter<br/>xsetbv_lifter"]
        L6["vmread_lifter<br/>simple_instruction_lifter"]
        L7["rdssp_lifter<br/>simple_instruction_lifter"]
    end
    
    subgraph "High-Level Representations"
        API1["NtCreateFile()<br/>__syscall()"]
        API2["__cpuid()"]
        API3["__assert_fail()"]
        API4["__iretq()"]
        API5["_xgetbv()<br/>_xsetbv()"]
        API6["__vmread()<br/>__vmclear()"]
        API7["__rdsspd()<br/>__incsspq()"]
    end
    
    ASM1 --> L1 --> API1
    ASM2 --> L2 --> API2
    ASM3 --> L3 --> API3
    ASM4 --> L4 --> API4
    ASM5 --> L5 --> API5
    ASM6 --> L6 --> API6
    ASM7 --> L7 --> API7
```

**System Call Lifting**: The `syscall_lifter` converts `SYSCALL` instructions into proper API calls with correct function signatures when syscall IDs can be resolved through the NT syscall analysis system.

**Privileged Instruction Support**: The `simple_instruction_lifter` handles over 30 privileged instructions including VMX operations (`__vmclear`, `__vmlaunch`), CET instructions (`__incsspq`, `__wrssd`), and cache management (`_mm_clflushopt`, `_mm_clwb`).

**Hardware Feature Instructions**: Specialized lifters handle CPU feature detection (`cpuid_lifter`), extended state management (`xgetbv_lifter`, `xsetbv_lifter`), and random number generation (`rdrand_rdseed_lifter`).

Sources: [plugin.cpp:485-568](), [plugin.cpp:816-856](), [plugin.cpp:908-996](), [plugin.cpp:998-1061]()

### Code Optimization and Cleanup

NtRays implements several optimization passes that remove Windows kernel-specific artifacts and instrumentation code that can obscure the actual program logic.

| Optimizer | Target | Purpose |
|-----------|--------|---------|
| `global_optimizer` | Scheduler hints, HV enlightenments | Removes conditional branches based on `KiIrqlFlags`, `HvlEnlightenments` |
| `scheduler_hint_optimizer` | Priority management | Eliminates `KiRemoveSystemWorkPriorityKick` calls and their control flow |
| `shadow_pte_update_optimizer` | Memory management | Removes shadow PTE checking via `MiPteHasShadow`, `MiPteInShadowRange` |
| `shadow_pte_read_optimizer` | Memory management | Optimizes `MiFlags` shadow range checks |
| `syscall_optimizer` | System calls | Deduces syscall IDs from constant propagation |

```mermaid
graph LR
    subgraph "Raw Microcode"
        R1["Conditional branches on<br/>KiIrqlFlags"]
        R2["KiRemoveSystemWorkPriorityKick<br/>call sequences"]
        R3["MiPteHasShadow<br/>conditional logic"]
        R4["Generic __syscall with<br/>unknown ID"]
    end
    
    subgraph "Optimizers"
        O1["global_optimizer"]
        O2["scheduler_hint_optimizer"]
        O3["shadow_pte_update_optimizer"]
        O4["syscall_optimizer"]
    end
    
    subgraph "Cleaned Microcode"
        C1["Branch eliminated<br/>(assumed false)"]
        C2["NOP instructions<br/>simplified control flow"]
        C3["Shadow checks removed<br/>(assumed no shadow)"]
        C4["Specific NT API call<br/>with proper signature"]
    end
    
    R1 --> O1 --> C1
    R2 --> O2 --> C2
    R3 --> O3 --> C3
    R4 --> O4 --> C4
```

Sources: [plugin.cpp:38-78](), [plugin.cpp:166-190](), [plugin.cpp:82-162](), [plugin.cpp:570-598]()

## Windows NT Kernel Specializations

### Dynamic Relocation Handling

The `mm_dyn_reloc_lifter` provides sophisticated handling of Windows memory management constants that are relocated at runtime, converting them into semantic intrinsic calls.

**Page Table Management**: Converts hardcoded virtual addresses for page table hierarchies into calls like `MmGetPteBase()`, `MmGetPdeBase()`, `MmGetPdpteBase()` with proper offset calculations.

**PFN Database Access**: Transforms direct memory references to the Page Frame Number database into `MmGetPfnDb()` calls with appropriate offset handling.

**Multi-Level Paging Support**: Handles both 4-level (LA48) and 5-level (LA57) paging structures automatically.

Sources: [plugin.cpp:214-312]()

### Trap Frame and Interrupt Handling

**ISR Recognition**: The `trapframe_lifter` automatically detects Interrupt Service Routine entry points by matching against a comprehensive list of Windows kernel ISR names and converts trap frame setup sequences into `KeGetTrapFrame()` calls.

**Return Instruction Lifting**: Specialized lifters handle interrupt returns (`iretq_lifter`) and system call returns (`sysretq_lifter`) with proper argument extraction from registers and stack.

**RSB Flush Detection**: The `isr_rsb_flush_lifter` recognizes Return Stack Buffer flush patterns in ISRs and replaces them with semantic `__flush_rsb()` calls.

Sources: [plugin.cpp:1158-1224](), [plugin.cpp:1228-1247](), [plugin.cpp:1251-1269](), [plugin.cpp:1291-1310]()

### Type System Enhancements

NtRays automatically improves the type system by replacing Windows kernel base types with their extended counterparts throughout the decompiled code.

```mermaid
graph LR
    subgraph "Base Types"
        B1["_KTHREAD"]
        B2["_KPROCESS"]
    end
    
    subgraph "Type Enforcer"
        TE["type_enforcer<br/>hexrays_callback"]
    end
    
    subgraph "Extended Types"
        E1["_ETHREAD"]
        E2["_EPROCESS"]
    end
    
    subgraph "Application Scope"
        S1["Local variables"]
        S2["Function arguments"]
        S3["Structure fields"]
        S4["Pointer types"]
    end
    
    B1 --> TE --> E1
    B2 --> TE --> E2
    TE --> S1
    TE --> S2
    TE --> S3
    TE --> S4
```

Sources: [plugin.cpp:1354-1367](), [plugin.cpp:1368-1438]()

## System Integration Features

### Persistent Storage and Configuration

The plugin uses IDA's netnode system through the `syscall_netnode` class to maintain persistent configuration and syscall mapping data across analysis sessions.

**Syscall ID Tracking**: Stores deduced syscall IDs and user-specified API mappings persistently in the IDA database.

**Version Management**: Maintains Windows version-specific syscall maps either from built-in presets or extracted from runtime DLLs.

**State Persistence**: Automatically enables for PE files and remembers user preferences for plugin state.

Sources: [plugin.cpp:324-428](), [plugin.cpp:1523-1592]()

### User Interface Integration

**Context Menu Extensions**: Adds "Set syscall API" and "Set Windows version" options to the Hex-Rays pseudocode context menu when applicable.

**Interactive Dialogs**: Provides chooser dialogs for API selection (`api_chooser_t`) and Windows version selection (`winver_chooser_t`).

**Real-time Updates**: Supports immediate view refresh when syscall mappings or version settings are changed.

Sources: [plugin.cpp:654-708](), [plugin.cpp:710-761](), [plugin.cpp:805-812]()

### Automatic Environment Setup

**Segment Creation**: Automatically creates `KUSER_SHARED_DATA` segments for both kernel-mode and user-mode views with proper typing when the `_KUSER_SHARED_DATA` structure is available.

**Binary Patching**: Performs in-memory patching of RSB flush patterns to enable better decompilation of interrupt service routines.

**Multi-Platform Support**: Provides consistent functionality across Windows, Linux, and macOS development environments.

Sources: [plugin.cpp:1442-1464](), [plugin.cpp:1468-1501](), [plugin.cpp:1548-1562]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin.cpp](plugin.cpp)

</details>



This document explains the overall architecture of NtRays and how it integrates with IDA Pro and the Hex-Rays decompiler to provide Windows NT kernel-specific decompilation enhancements. It covers the core plugin structure, component pipeline, and integration points with the host environment.

For details about specific instruction lifters and optimization techniques, see [NT-Specific Instruction Lifters](#2.2). For information about the NT system call analysis subsystem, see [NT System Call Analysis](#3).

## Architecture Overview

NtRays implements a plugin architecture that extends the Hex-Rays decompiler through multiple integration points in the microcode processing pipeline. The system is designed around a component-based approach where individual processors handle specific aspects of Windows NT kernel decompilation.

### High-Level System Integration

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        IDA["IDA Pro<br/>Host Application"]
        HexRays["Hex-Rays Decompiler<br/>Microcode Pipeline"]
    end
    
    subgraph "NtRays Plugin"
        PluginCore["ntrays<br/>Main Plugin Class"]
        ComponentList["hex::component_list<br/>Component Manager"]
        Components["Component Array<br/>component_list[]"]
    end
    
    subgraph "External Dependencies"
        HexSuite["HexSuite<br/>Binary Utilities"]
        LinuxPE["linux-pe<br/>PE Parser"]
    end
    
    subgraph "Persistent Storage"
        Netnode["syscall_netnode<br/>IDB Storage"]
        SyscallMaps["NT Syscall Maps<br/>Version Data"]
    end
    
    IDA --> PluginCore
    HexRays --> ComponentList
    PluginCore --> ComponentList
    ComponentList --> Components
    PluginCore --> HexSuite
    PluginCore --> LinuxPE
    PluginCore --> Netnode
    Netnode --> SyscallMaps
    
    PluginCore --> IDA
    Components --> HexRays
```

Sources: [plugin.cpp:1523-1564](), [plugin.cpp:1521-1592]()

## Core Plugin Integration

The `ntrays` class serves as the main plugin controller and implements the `plugmod_t` interface required by IDA Pro. It manages the lifecycle of all plugin components and handles state transitions.

### Plugin Lifecycle Management

```mermaid
graph TD
    IDAInit["IDA Pro<br/>Plugin Initialization"]
    Constructor["ntrays::ntrays()<br/>Constructor"]
    StateCheck["Check File Type<br/>inf_get_filetype()"]
    AutoEnable["Auto-enable for PE Files<br/>set_state(true)"]
    ManualControl["Manual Control<br/>ntrays::run()"]
    ComponentMgr["hex::component_list<br/>components"]
    Destructor["ntrays::~ntrays()<br/>Cleanup"]
    
    IDAInit --> Constructor
    Constructor --> StateCheck
    StateCheck --> AutoEnable
    Constructor --> ComponentMgr
    ManualControl --> ComponentMgr
    ComponentMgr --> Destructor
    
    subgraph "State Management"
        NetNode["netnode nn<br/>Persistent State"]
        SetState["set_state(bool)<br/>Enable/Disable"]
    end
    
    AutoEnable --> SetState
    ManualControl --> SetState
    SetState --> NetNode
    SetState --> ComponentMgr
```

The plugin automatically enables itself for PE files and provides manual control through the IDA Pro plugins menu. State persistence is handled through IDA's netnode system.

Sources: [plugin.cpp:1548-1562](), [plugin.cpp:1566-1589](), [plugin.cpp:1523-1564]()

## Component Pipeline Architecture

NtRays uses a component-based architecture where each component implements specific microcode transformations. Components are organized into three main categories that operate at different stages of the Hex-Rays pipeline.

### Component Type Hierarchy

```mermaid
graph TB
    subgraph "Microcode Pipeline Stages"
        Lifting["Instruction Lifting<br/>hex::microcode_filter"]
        InsnOpt["Instruction Optimization<br/>hex::insn_optimizer"] 
        BlockOpt["Block Optimization<br/>hex::block_optimizer"]
        Callbacks["Hexrays Callbacks<br/>hex::hexrays_callback"]
    end
    
    subgraph "Specific Components"
        SyscallLifter["syscall_lifter<br/>SYSCALL → API calls"]
        MMLifter["mm_dyn_reloc_lifter<br/>Memory Management"]
        TrapFrameLifter["trapframe_lifter<br/>ISR Analysis"]
        CPUIDLifter["cpuid_lifter<br/>CPU Instructions"]
        NTAssert["nt_assert_lifter<br/>INT 2C Assertions"]
        
        GlobalOpt["global_optimizer<br/>Scheduler Hints"]
        SyscallOpt["syscall_optimizer<br/>ID Deduction"]
        ShadowOpt["shadow_pte_*_optimizer<br/>PTE Operations"]
        SchedulerOpt["scheduler_hint_optimizer<br/>Priority Management"]
        
        TypeEnforcer["type_enforcer<br/>Type Replacement"]
        PopupHandler["hexrays_popup_event<br/>Context Menu"]
    end
    
    Lifting --> SyscallLifter
    Lifting --> MMLifter
    Lifting --> TrapFrameLifter
    Lifting --> CPUIDLifter
    Lifting --> NTAssert
    
    InsnOpt --> GlobalOpt
    InsnOpt --> SyscallOpt
    
    BlockOpt --> ShadowOpt
    BlockOpt --> SchedulerOpt
    
    Callbacks --> TypeEnforcer
    Callbacks --> PopupHandler
```

Sources: [plugin.cpp:1505-1519](), [plugin.cpp:38-78](), [plugin.cpp:485-568](), [plugin.cpp:570-598]()

### Component Registration and Management

The plugin maintains a static array of components that are registered with the Hex-Rays decompiler through the `hex::component_list` manager:

| Component Category | Purpose | Key Components |
|-------------------|---------|----------------|
| **Microcode Filters** | Transform assembly instructions to microcode | `syscall_lifter`, `mm_dyn_reloc_lifter`, `trapframe_lifter` |
| **Instruction Optimizers** | Optimize individual microcode instructions | `global_optimizer`, `syscall_optimizer` |
| **Block Optimizers** | Optimize basic blocks | `scheduler_hint_optimizer`, `shadow_pte_*_optimizer` |
| **Hexrays Callbacks** | Handle decompiler events | `type_enforcer`, `hexrays_popup_event` |

Sources: [plugin.cpp:1505-1519](), [plugin.cpp:1526-1527]()

## Data Management and Persistence

NtRays implements a sophisticated data management system for storing syscall mappings, user preferences, and analysis results that persist across IDA Pro sessions.

### Syscall Data Architecture

```mermaid
graph LR
    subgraph "Persistent Storage Layer"
        NetNode["syscall_netnode<br/>IDB Netnode Storage"]
        InfoStruct["syscall_netnode::info_t<br/>Per-Address Data"]
    end
    
    subgraph "Runtime Data Structures"
        SyscallMaps["nt_syscall_maps[]<br/>Static Presets"]
        IDBSyscallMap["idb_scm<br/>Custom Syscall Map"]
        APIDescriptors["nt_api_descriptors[]<br/>Function Signatures"]
    end
    
    subgraph "Data Sources"
        StaticDefs["nt_syscalls.inc<br/>Static Definitions"]
        RuntimeDLLs["ntdll.dll/win32u.dll<br/>Runtime Extraction"]
        Presets["j00ru Presets<br/>Version Mappings"]
    end
    
    NetNode --> InfoStruct
    InfoStruct --> SyscallMaps
    InfoStruct --> IDBSyscallMap
    InfoStruct --> APIDescriptors
    
    StaticDefs --> SyscallMaps
    RuntimeDLLs --> IDBSyscallMap
    Presets --> SyscallMaps
```

The `syscall_netnode` class manages persistent storage using IDA's netnode system, storing both per-address syscall information and global syscall maps.

Sources: [plugin.cpp:324-428](), [plugin.cpp:338-355](), [plugin.cpp:369-405]()

## User Interface Integration

NtRays integrates with IDA Pro's user interface through context menus, dialog boxes, and plugin management interfaces.

### UI Component Architecture

```mermaid
graph TB
    subgraph "IDA Pro UI Framework"
        VDUIWidget["vdui_t<br/>Decompiler View"]
        ContextMenu["TPopupMenu<br/>Right-click Menu"]
        ActionSystem["IDA Action System<br/>register_action()"]
    end
    
    subgraph "NtRays UI Components"
        MenuHandler["menu_action_handler<br/>Action Handler Base"]
        SyscallAPIHandler["set_syscall_api_handler<br/>API Selection"]
        WinVerHandler["set_winver_handler<br/>Version Selection"]
        
        Choosers["Dialog Choosers"]
        APIChooser["api_chooser_t<br/>API Selection Dialog"]
        WinVerChooser["winver_chooser_t<br/>Version Selection Dialog"]
        
        PopupCallback["hexrays_popup_event<br/>Menu Population"]
    end
    
    subgraph "User Actions"
        SetSyscallAPI["Set syscall API<br/>ntrays:set_syscall_api"]
        SetWinVer["Set Windows version<br/>ntrays:set_winver"]
    end
    
    VDUIWidget --> ContextMenu
    ContextMenu --> PopupCallback
    PopupCallback --> ActionSystem
    
    ActionSystem --> MenuHandler
    MenuHandler --> SyscallAPIHandler
    MenuHandler --> WinVerHandler
    
    SyscallAPIHandler --> APIChooser
    WinVerHandler --> WinVerChooser
    
    APIChooser --> SetSyscallAPI
    WinVerChooser --> SetWinVer
```

The UI system provides context-sensitive menus that appear when right-clicking on syscall instructions, allowing users to manually override automatic syscall detection and configure Windows version-specific syscall mappings.

Sources: [plugin.cpp:710-761](), [plugin.cpp:654-708](), [plugin.cpp:796-812](), [plugin.cpp:805-812]()

## Integration with External Systems

NtRays leverages external dependencies and integrates with various Windows NT subsystems to provide comprehensive kernel analysis capabilities.

### External Dependency Integration

```mermaid
graph LR
    subgraph "NtRays Core"
        PluginCore["ntrays Plugin<br/>plugin.cpp"]
    end
    
    subgraph "Binary Analysis"
        HexSuite["HexSuite Library<br/>Binary Utilities"]
        LinuxPE["linux-pe Library<br/>PE File Parsing"]
        ExtractSyscalls["extract_syscall_ids<br/>PE Export Analysis"]
    end
    
    subgraph "NT System Integration"
        NTHeaders["NT Header Files<br/>API Signatures"]
        NTSyscallInc["nt_syscalls.inc<br/>Static Definitions"]
        RuntimeDLLs["System DLLs<br/>ntdll.dll, win32u.dll"]
    end
    
    subgraph "Generated Components"
        PythonGenerator["generate_nt_syscalls.py<br/>Code Generation"]
        GeneratedMaps["Generated Syscall Maps<br/>Runtime Data"]
    end
    
    PluginCore --> HexSuite
    PluginCore --> LinuxPE
    LinuxPE --> ExtractSyscalls
    
    NTHeaders --> PythonGenerator
    NTSyscallInc --> PythonGenerator
    PythonGenerator --> GeneratedMaps
    
    ExtractSyscalls --> RuntimeDLLs
    GeneratedMaps --> PluginCore
```

The plugin integrates with external binary analysis libraries and generates runtime data structures from Windows NT system components, enabling comprehensive analysis of kernel binaries across different Windows versions.

Sources: [plugin.cpp:1-5](), [CMakeLists.txt:1-50](), [README.md:33-66]()

---

# Page: Core Plugin Implementation

# Core Plugin Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin.cpp](plugin.cpp)

</details>



This document provides a detailed examination of the main plugin implementation in NtRays, focusing on the primary entry points, component management system, and plugin lifecycle. It covers the `ntrays` plugin class, its initialization logic, state management, and integration with IDA Pro's plugin architecture.

For information about the specific microcode processing components and instruction lifters, see [Microcode Processing Pipeline](#2.1). For details about the NT-specific functionality, see [NT-Specific Instruction Lifters](#2.2).

## Main Plugin Class Structure

The core plugin implementation is centered around the `ntrays` class, which inherits from IDA Pro's `plugmod_t` interface. This class manages the plugin's lifecycle, component registration, and state persistence.

### Plugin Class Architecture

```mermaid
classDiagram
    class plugmod_t {
        <<interface>>
        +run(size_t) bool
    }
    
    class ntrays {
        -netnode nn
        -hex::component_list components
        +ntrays()
        +~ntrays()
        +set_state(bool s)
        +run(size_t) bool
    }
    
    class netnode {
        +altval(nodeidx_t) nodeidx_t
        +altset(nodeidx_t, nodeidx_t)
    }
    
    class hex_component_list {
        +set_state(bool)
        +uninstall()
    }
    
    plugmod_t <|-- ntrays
    ntrays --> netnode : "stores state"
    ntrays --> hex_component_list : "manages components"
```

The `ntrays` class contains two primary members:
- `netnode nn`: Provides persistent storage for plugin state using IDA's netnode system
- `hex::component_list components`: Manages the collection of microcode processing components

Sources: [plugin.cpp:1523-1590]()

### Component Management System

The plugin employs a component-based architecture where individual processing units are registered and managed collectively. The `component_list` array defines all available components:

```mermaid
graph TB
    subgraph "Component Categories"
        A["global_optimizer"] --> B["Optimizer Components"]
        C["scheduler_hint_optimizer"] --> B
        D["shadow_pte_update_optimizer"] --> B
        E["shadow_pte_read_optimizer"] --> B
        
        F["mm_dyn_reloc_lifter"] --> G["Lifter Components"]
        H["syscall_lifter"] --> G
        I["cpuid_lifter"] --> G
        J["trapframe_lifter"] --> G
        
        K["hexrays_popup_event"] --> L["UI Components"]
        M["syscall_optimizer"] --> N["Analysis Components"]
    end
    
    subgraph "Management"
        O["component_list"] --> A
        O --> C
        O --> D
        O --> E
        O --> F
        O --> H
        O --> I
        O --> J
        O --> K
        O --> M
        
        P["hex::component_list components"] --> O
    end
```

The component list includes optimizers, lifters, and UI event handlers, all managed through the HexSuite framework's component system.

Sources: [plugin.cpp:1505-1519](), [plugin.cpp:1526]()

## Plugin Lifecycle and State Management

### State Management Implementation

The plugin implements a comprehensive state management system using IDA's netnode for persistence:

```mermaid
stateDiagram-v2
    [*] --> Initialization
    
    Initialization --> Auto_Detection : "Constructor called"
    Auto_Detection --> PE_File_Check : "Check inf_get_filetype()"
    
    PE_File_Check --> Enabled : "f_PE && altval(0) == 0"
    PE_File_Check --> Disabled : "Not PE || altval(0) != 0"
    
    Enabled --> set_state_true : "set_state(true)"
    Disabled --> set_state_false : "set_state(false)"
    
    set_state_true --> Register_Actions : "Register UI actions"
    Register_Actions --> Enable_Components : "components.set_state(true)"
    Enable_Components --> Setup_Environment : "remove_rsb_flush(), create_kuser_seg(), fix_udts()"
    Setup_Environment --> Active
    
    set_state_false --> Unregister_Actions : "Unregister UI actions"
    Unregister_Actions --> Disable_Components : "components.set_state(false)"
    Disable_Components --> Inactive
    
    Active --> User_Toggle : "run() called"
    Inactive --> User_Toggle : "run() called"
    User_Toggle --> Active : "Enable selected"
    User_Toggle --> Inactive : "Disable selected"
    
    Active --> Cleanup : "Destructor"
    Inactive --> Cleanup : "Destructor"
    Cleanup --> [*]
```

The `set_state()` method coordinates the enabling/disabling of all plugin functionality:

| State | Actions Performed |
|-------|------------------|
| **Enabled** | Register UI actions, enable components, setup environment (RSB flush removal, KUSER segment creation, UDT fixes) |
| **Disabled** | Unregister UI actions, disable components |

Sources: [plugin.cpp:1528-1546](), [plugin.cpp:1548-1562]()

### Auto-Detection Logic

The plugin implements intelligent auto-detection based on the loaded binary format:

```mermaid
flowchart TD
    A["ntrays() Constructor"] --> B["Check inf_get_filetype()"]
    B --> C{"File type == f_PE?"}
    C -->|Yes| D["Check nn.altval(0)"]
    C -->|No| E["Set disabled state"]
    
    D --> F{"altval(0) == 0?"}
    F -->|Yes| G["Auto-enable plugin"]
    F -->|No| H["Respect user preference"]
    
    G --> I["nn.altset(0, 0)"]
    H --> J["nn.altset(0, 1)"]
    E --> J
    
    I --> K["set_state(true)"]
    J --> L["set_state(false)"]
```

The auto-detection logic specifically targets Windows PE files, as these are the primary use case for NT kernel analysis.

Sources: [plugin.cpp:1551-1561]()

## User Interface Integration

### Action Registration System

The plugin registers context-sensitive actions that appear in the Hex-Rays decompiler interface:

```mermaid
graph LR
    subgraph "Action Definitions"
        A["set_syscall_api_handler"] --> B["ntrays:set_syscall_api"]
        C["set_winver_handler"] --> D["ntrays:set_winver"]
    end
    
    subgraph "Action Descriptors"
        B --> E["Set syscall ~A~PI"]
        D --> F["Set ~W~indows version"]
    end
    
    subgraph "Registration"
        G["action_descs[]"] --> B
        G --> D
        H["register_action()"] --> G
    end
    
    subgraph "Popup Integration"
        I["hexrays_popup_event"] --> J["hxe_populating_popup"]
        J --> K["attach_action_to_popup()"]
    end
```

The action system provides:
- **set_syscall_api**: Allows manual override of syscall API signatures
- **set_winver**: Enables Windows version selection for syscall mapping

Sources: [plugin.cpp:796-802](), [plugin.cpp:805-812]()

### Menu Handler Implementation

The plugin implements specialized menu handlers for user interaction:

| Handler | Purpose | Implementation |
|---------|---------|----------------|
| `menu_set_syscall_api` | API signature selection | Uses `api_chooser_t` for selection dialog |
| `menu_set_winver` | Windows version selection | Uses `winver_chooser_t` for version dialog |

The handlers integrate with the netnode system for persistent storage of user preferences.

Sources: [plugin.cpp:710-761]()

## Plugin Architecture Overview

### Component Integration Model

```mermaid
graph TB
    subgraph "IDA Pro Plugin Framework"
        A["plugin_t PLUGIN"] --> B["ntrays plugmod_t"]
    end
    
    subgraph "NtRays Core"
        B --> C["State Management"]
        B --> D["Component System"]
        B --> E["UI Integration"]
        
        C --> F["netnode storage"]
        D --> G["hex::component_list"]
        E --> H["Action handlers"]
    end
    
    subgraph "Processing Components"
        G --> I["Optimizers"]
        G --> J["Lifters"]
        G --> K["Event Handlers"]
        
        I --> L["global_optimizer"]
        I --> M["scheduler_hint_optimizer"]
        J --> N["syscall_lifter"]
        J --> O["mm_dyn_reloc_lifter"]
        K --> P["hexrays_popup_event"]
    end
    
    subgraph "External Dependencies"
        Q["HexSuite Framework"] --> G
        R["IDA SDK"] --> A
        S["Hex-Rays SDK"] --> B
    end
```

The architecture demonstrates clear separation between:
- **Core plugin management**: State, lifecycle, and UI
- **Processing components**: Microcode analysis and transformation
- **External frameworks**: HexSuite for component management, IDA/Hex-Rays SDKs for integration

Sources: [plugin.cpp:1592](), [plugin.cpp:1505-1519](), [plugin.cpp:1523-1590]()

### Plugin Entry Point

The plugin declares itself to IDA Pro through the standard `PLUGIN` structure:

```cpp
plugin_t PLUGIN = { 
    IDP_INTERFACE_VERSION, 
    PLUGIN_MULTI, 
    hex::init_hexray<ntrays>, 
    nullptr, nullptr, 
    "NtRays", nullptr, 
    "NtRays", nullptr
};
```

This structure uses the HexSuite framework's `init_hexray<>` template for proper initialization within the Hex-Rays environment.

Sources: [plugin.cpp:1592]()

---

# Page: Microcode Processing Pipeline

# Microcode Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin.cpp](plugin.cpp)

</details>



This document explains how NtRays integrates with the Hex-Rays decompiler's microcode processing pipeline to provide Windows NT kernel-specific decompilation enhancements. The pipeline transforms assembly instructions into microcode representations through a series of filters, optimizers, and callbacks that handle NT-specific constructs.

For information about the NT-specific instruction lifters themselves, see [NT-Specific Instruction Lifters](#2.2). For details about the code optimization system, see [Code Optimization System](#2.3).

## Pipeline Architecture

The NtRays microcode processing pipeline consists of four main component types that integrate with different stages of the Hex-Rays decompilation process:

```mermaid
graph TD
    subgraph "Assembly to Microcode Translation"
        A[Assembly Instructions] --> B["Microcode Filters"]
        B --> C[Initial Microcode]
    end
    
    subgraph "Microcode Optimization"
        C --> D["Instruction Optimizers"]
        D --> E["Block Optimizers"]
        E --> F[Optimized Microcode]
    end
    
    subgraph "Decompilation Enhancement"
        F --> G["Hexrays Callbacks"]
        G --> H[Enhanced C Code]
    end
    
    subgraph "Component Categories"
        I["hex::microcode_filter"]
        J["hex::insn_optimizer"]
        K["hex::block_optimizer"]
        L["hex::hexrays_callback"]
    end
    
    B -.-> I
    D -.-> J
    E -.-> K
    G -.-> L
```

**Sources:** [plugin.cpp:1505-1519](), [plugin.cpp:1526]()

## Component Registration System

The pipeline uses a centralized component registration system that manages all microcode processing components:

```mermaid
graph LR
    subgraph "Component List"
        A["component_list[]"] --> B["global_optimizer"]
        A --> C["scheduler_hint_optimizer"]
        A --> D["mm_dyn_reloc_lifter"]
        A --> E["syscall_lifter"]
        A --> F["cpuid_lifter"]
        A --> G["type_enforcer"]
        A --> H["hexrays_popup_event"]
    end
    
    subgraph "Management"
        I["hex::component_list components"] --> J["set_state()"]
        J --> K["Enable/Disable All"]
    end
    
    A --> I
```

The `component_list` array contains pointers to all pipeline components, which are managed collectively through the `hex::component_list` class.

**Sources:** [plugin.cpp:1505-1519](), [plugin.cpp:1526](), [plugin.cpp:1528-1546]()

## Microcode Filters

Microcode filters handle the initial translation of assembly instructions to microcode, lifting NT-specific instructions to appropriate function calls:

| Filter Name | Purpose | Target Instructions |
|-------------|---------|-------------------|
| `nt_assert_lifter` | Lifts INT 2Ch as assertion failure | `NN_int` with operand 0x2C |
| `mm_dyn_reloc_lifter` | Lifts dynamic relocations to Mm intrinsics | `NN_mov` with specific immediate values |
| `syscall_lifter` | Lifts SYSCALL to NT API calls | `NN_syscall` |
| `cpuid_lifter` | Lifts CPUID instruction | `NN_cpuid` |
| `trapframe_lifter` | Lifts trap frame setup in ISRs | LEA RBP, [RSP+0x80] pattern |
| `iretq_lifter` | Lifts IRETQ instruction | `NN_iretq` |

```mermaid
graph TD
    subgraph "Microcode Filter Pipeline"
        A["codegen_t& cg"] --> B["Filter Check"]
        B --> C{"Instruction Match?"}
        C -->|Yes| D["Transform to Call"]
        C -->|No| E["Return false"]
        D --> F["Insert into Block"]
        F --> G["Mark Lists Dirty"]
        G --> H["Return true"]
    end
    
    subgraph "Example: syscall_lifter"
        I["NN_syscall"] --> J["Check File Type"]
        J --> K["Get Syscall Info"]
        K --> L["Create Call Info"]
        L --> M["Insert Call"]
    end
```

**Sources:** [plugin.cpp:194-210](), [plugin.cpp:214-312](), [plugin.cpp:485-568](), [plugin.cpp:816-856](), [plugin.cpp:1158-1224](), [plugin.cpp:1228-1247]()

## Instruction Optimizers

Instruction optimizers process individual microcode instructions to remove NT kernel artifacts and improve code clarity:

| Optimizer Name | Purpose | Target Pattern |
|----------------|---------|----------------|
| `global_optimizer` | Removes scheduler hints and enlightenments | Conditional jumps checking specific globals |
| `shadow_pte_update_optimizer` | Optimizes shadow PTE update checks | Calls to `MiPteHasShadow`, `MiPteInShadowRange` |
| `shadow_pte_read_optimizer` | Optimizes shadow PTE read checks | AND operations with `MiFlags` |
| `syscall_optimizer` | Deduces syscall IDs from constants | `__syscall` helper calls |

```mermaid
graph TD
    subgraph "Instruction Optimizer Flow"
        A["mblock_t* blk"] --> B["minsn_t* ins"]
        B --> C["Pattern Match"]
        C --> D{"Match Found?"}
        D -->|Yes| E["Apply Optimization"]
        D -->|No| F["Return 0"]
        E --> G["Mark Lists Dirty"]
        G --> H["Return Changes"]
    end
    
    subgraph "Global Optimizer Targets"
        I["KiIrqlFlags"] --> J["Force Zero"]
        K["HvlEnlightenments"] --> J
        L["PerfGlobalGroupMask"] --> J
    end
```

**Sources:** [plugin.cpp:38-78](), [plugin.cpp:82-115](), [plugin.cpp:119-162](), [plugin.cpp:570-598]()

## Block Optimizers

Block optimizers process entire basic blocks to remove larger patterns of unwanted code:

The `scheduler_hint_optimizer` removes system priority management calls that occur during IRQL changes:

```mermaid
graph TD
    subgraph "Block Optimizer Process"
        A["mblock_t* blk"] --> B["Iterate Instructions"]
        B --> C["Find Target Call"]
        C --> D{"KiRemoveSystemWorkPriorityKick?"}
        D -->|Yes| E["Make NOP"]
        D -->|No| F["Continue"]
        E --> G["Find Predecessors"]
        G --> H["NOP Predecessor Instructions"]
        H --> I["Return Changes"]
        F --> I
    end
```

**Sources:** [plugin.cpp:166-190]()

## Hexrays Callbacks

Hexrays callbacks integrate with the decompiler's UI and type system:

| Callback Name | Event Type | Purpose |
|---------------|------------|---------|
| `hexrays_popup_event` | `hxe_populating_popup` | Adds context menu items |
| `type_enforcer` | `hxe_maturity` | Enforces parent-child type relationships |

```mermaid
graph TD
    subgraph "Callback Integration"
        A["Hexrays Event"] --> B["Event Dispatcher"]
        B --> C{"Event Type"}
        C -->|Popup| D["hexrays_popup_event"]
        C -->|Maturity| E["type_enforcer"]
        D --> F["Add Context Menu Items"]
        E --> G["Fix Type Relationships"]
    end
    
    subgraph "Type Enforcement"
        H["_KTHREAD"] --> I["_ETHREAD"]
        J["_KPROCESS"] --> K["_EPROCESS"]
    end
```

**Sources:** [plugin.cpp:805-812](), [plugin.cpp:1354-1367](), [plugin.cpp:1314-1318]()

## Component State Management

The pipeline supports dynamic enabling and disabling through the plugin's state management system:

```mermaid
graph TD
    subgraph "State Management Flow"
        A["Plugin Constructor"] --> B{"PE File?"}
        B -->|Yes| C["set_state(true)"]
        B -->|No| D["set_state(false)"]
        C --> E["Enable Components"]
        D --> F["Disable Components"]
        E --> G["Register Actions"]
        F --> H["Unregister Actions"]
    end
    
    subgraph "Component Lifecycle"
        I["components.set_state(s)"] --> J["For Each Component"]
        J --> K["Enable/Disable"]
    end
```

The state is persisted using a `netnode` with the key `"$ ntrays"`, where `altval(0)` stores the enabled/disabled state (0 = enabled, 1 = disabled).

**Sources:** [plugin.cpp:1528-1546](), [plugin.cpp:1548-1562](), [plugin.cpp:1525]()

---

# Page: NT-Specific Instruction Lifters

# NT-Specific Instruction Lifters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin.cpp](plugin.cpp)

</details>



This document covers the instruction lifting components of NtRays that transform x86 assembly instructions into higher-level microcode representations suitable for decompiling Windows NT kernel binaries. These lifters handle specialized instructions and patterns commonly found in Windows kernel code that require domain-specific knowledge for accurate decompilation.

For information about the broader microcode processing pipeline, see [Microcode Processing Pipeline](#2.1). For details about the syscall analysis subsystem, see [NT System Call Analysis](#3).

## Instruction Lifter Architecture

The NT-specific instruction lifters are implemented as `hex::microcode_filter` components that integrate with the Hex-Rays microcode generation pipeline. Each lifter examines incoming x86 instructions during the initial microcode generation phase and replaces them with semantically equivalent microcode sequences that better represent their high-level purpose.

```mermaid
graph TB
    subgraph "Hex-Rays Pipeline"
        A[x86_instruction] --> B["codegen_t"]
        B --> C["microcode_filter"]
        C --> D["Enhanced Microcode"]
    end
    
    subgraph "NT Lifter Categories"
        E["System Instructions"] --> F["syscall_lifter"]
        E --> G["cpuid_lifter"]
        E --> H["xgetbv_lifter"]
        
        I["Memory Management"] --> J["mm_dyn_reloc_lifter"]
        I --> K["trapframe_lifter"]
        
        L["Control Flow"] --> M["iretq_lifter"]
        L --> N["sysretq_lifter"]
        L --> O["nt_assert_lifter"]
        
        P["Specialized"] --> Q["simple_instruction_lifter"]
        P --> R["isr_rsb_flush_lifter"]
    end
    
    C --> E
    C --> I
    C --> L
    C --> P
```

Sources: [plugin.cpp:194-1310]()

## System Call Lifting

The `syscall_lifter` is the most complex lifter, responsible for transforming `SYSCALL` instructions into proper function calls with correct argument passing conventions and type information.

```mermaid
graph TD
    A["SYSCALL instruction"] --> B["syscall_lifter"]
    B --> C["syscall_netnode"]
    C --> D["Syscall ID lookup"]
    D --> E["nt_api_descriptors"]
    E --> F["Type signature"]
    F --> G["Function call microcode"]
    
    H["Manual override"] --> C
    I["nt_syscall_maps"] --> D
    
    B --> J["__syscall fallback"]
    J --> K["Generic syscall"]
```

The lifter follows this process:

1. **Instruction Detection**: Identifies `NN_syscall` instructions in 64-bit PE files
2. **ID Resolution**: Attempts to resolve syscall ID from stored information or deduction
3. **Signature Lookup**: Maps syscall ID to API signature using `nt_api_descriptors`
4. **Microcode Generation**: Creates proper function call with correct argument registers and stack layout

Key implementation details:
- Uses `syscall_netnode` for persistent storage of syscall mappings
- Supports both automatic ID deduction and manual user override
- Handles Windows x64 calling convention (RCX, RDX, R8, R9, then stack)
- Maps to specific API functions when signature is available, falls back to generic `__syscall`

Sources: [plugin.cpp:485-568](), [plugin.cpp:324-428]()

## Memory Management Lifters

### Dynamic Relocation Lifter

The `mm_dyn_reloc_lifter` handles `MOVABS` instructions that load hardcoded virtual addresses related to Windows memory management structures.

```mermaid
graph LR
    A["MOVABS reg, imm64"] --> B["mm_dyn_reloc_lifter"]
    B --> C["Address Classification"]
    
    C --> D["PFN Database"]
    D --> E["MmGetPfnDb()"]
    
    C --> F["Page Tables"]
    F --> G["MmGetPteBase()"]
    F --> H["MmGetPdeBase()"]
    F --> I["MmGetPdpteBase()"]
    
    C --> J["Self-Reference"]
    J --> K["MmGetPxeSelfRef()"]
```

The lifter recognizes these patterns:
- **PFN Database**: Addresses in ranges `0xFFFFFA8000000000` (48-bit) or `0xFFFFDE0000000000` (57-bit)
- **Page Table Hierarchies**: Self-referencing page table entries for 4-level and 5-level paging
- **Special Entries**: User limit and self-reference entries

Sources: [plugin.cpp:214-312]()

### Trap Frame Lifter

The `trapframe_lifter` recognizes the specific instruction sequence used in Windows interrupt service routines to set up the trap frame pointer.

```mermaid
graph TD
    A["LEA RBP, [RSP+0x80]"] --> B["trapframe_lifter"]
    B --> C["ISR Name Check"]
    C --> D["Known ISR List"]
    D --> E["KeGetTrapFrame()"]
    E --> F["_KTRAP_FRAME pointer"]
    
    G["KiPageFault"] --> D
    H["KiGeneralProtectionFault"] --> D
    I["KiSystemCall64"] --> D
```

The lifter maintains a comprehensive list of Windows ISR function names and replaces the raw stack pointer arithmetic with a semantic `KeGetTrapFrame()` call that returns a properly typed trap frame pointer.

Sources: [plugin.cpp:1158-1224]()

## Control Flow Lifters

### Return Instruction Lifters

The `iretq_lifter` and `sysretq_lifter` handle privileged return instructions that transfer control between kernel and user mode.

```mermaid
graph LR
    A["IRETQ"] --> B["iretq_lifter"]
    B --> C["__iretq(ip, cs, flags, sp, ss)"]
    
    D["SYSRETQ"] --> E["sysretq_lifter"]
    E --> F["__sysretq(ip, flags)"]
    
    G["Stack Values"] --> C
    H["RCX, R11 Registers"] --> F
```

These lifters convert low-level return instructions into function calls that clearly show the control transfer semantics and the values being restored.

Sources: [plugin.cpp:1228-1269]()

### Assert Failure Lifter

The `nt_assert_lifter` recognizes the Windows kernel assertion failure pattern (`INT 2C`) and converts it to a semantic function call.

Sources: [plugin.cpp:194-210]()

## CPU Feature Lifters

### CPUID Lifter

The `cpuid_lifter` transforms the `CPUID` instruction into a function call that returns CPU feature information.

```mermaid
graph TD
    A["CPUID"] --> B["cpuid_lifter"]
    B --> C["__cpuid(leaf, subleaf)"]
    C --> D["Extract Results"]
    D --> E["EAX result"]
    D --> F["EBX result"]
    D --> G["ECX result"]
    D --> H["EDX result"]
```

The lifter creates a single call to `__cpuid` and then generates individual extraction calls for each register result, providing cleaner decompilation of CPU feature detection code.

Sources: [plugin.cpp:816-856]()

### Extended State Lifters

The `xgetbv_lifter` and `xsetbv_lifter` handle extended control register access:

- `xgetbv_lifter`: Converts `XGETBV` to `_xgetbv(xcr)` function call
- `xsetbv_lifter`: Converts `XSETBV` to `_xsetbv(xcr, value)` function call

Sources: [plugin.cpp:860-906]()

## Specialized Lifters

### Simple Instruction Lifter

The `simple_instruction_lifter` handles a large set of specialized instructions by maintaining a lookup table that maps instruction opcodes to intrinsic function names.

```mermaid
graph TD
    A["Instruction"] --> B["simple_instruction_lifter"]
    B --> C["Lookup Table"]
    C --> D["CET Instructions"]
    C --> E["VMX Instructions"]
    C --> F["Cache Instructions"]
    C --> G["Prefetch Instructions"]
    
    D --> H["__clac, __stac, __endbr64"]
    E --> I["__vmclear, __vmlaunch, __vmwrite"]
    F --> J["_mm_clflushopt, _mm_clwb"]
    G --> K["_mm_prefetcht0, _mm_prefetcht1"]
```

The lifter supports over 40 specialized instructions including Control-flow Enforcement Technology (CET), VMX virtualization, cache management, and prefetch instructions.

Sources: [plugin.cpp:910-996]()

### RSB Flush Lifter

The `isr_rsb_flush_lifter` recognizes a specific byte pattern that represents Return Stack Buffer (RSB) flush operations in Windows interrupt handlers and replaces it with a semantic function call.

Sources: [plugin.cpp:1272-1310]()

## Integration with Component System

All instruction lifters are registered in the main component list and managed by the plugin's component system:

```mermaid
graph TB
    A["component_list"] --> B["Microcode Filters"]
    A --> C["Instruction Optimizers"]
    A --> D["Block Optimizers"]
    A --> E["Hexrays Callbacks"]
    
    B --> F["syscall_lifter"]
    B --> G["mm_dyn_reloc_lifter"]
    B --> H["cpuid_lifter"]
    B --> I["trapframe_lifter"]
    B --> J["...others"]
```

The lifters are automatically enabled when the plugin is active and disabled when the plugin is deactivated, ensuring clean integration with the Hex-Rays decompiler pipeline.

Sources: [plugin.cpp:1505-1519](), [plugin.cpp:1527-1546]()

---

# Page: Code Optimization System

# Code Optimization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin.cpp](plugin.cpp)

</details>



This document covers the code optimization components within NtRays that enhance the readability of decompiled Windows NT kernel code by removing common artifacts, scheduler hints, and kernel-specific patterns. The optimization system operates at multiple levels of the Hex-Rays microcode pipeline to produce cleaner, more understandable decompiled output.

For information about the microcode processing pipeline integration, see [Microcode Processing Pipeline](#2.1). For details about NT-specific instruction lifting, see [NT-Specific Instruction Lifters](#2.2).

## Architecture Overview

The code optimization system consists of several specialized optimizers that operate at different stages of the microcode processing pipeline:

```mermaid
graph TD
    subgraph "Microcode Pipeline Integration"
        A[hex::insn_optimizer] --> B["global_optimizer"]
        A --> C["shadow_pte_update_optimizer"] 
        A --> D["shadow_pte_read_optimizer"]
        A --> E["syscall_optimizer"]
        
        F[hex::block_optimizer] --> G["scheduler_hint_optimizer"]
    end
    
    subgraph "Optimization Targets"
        H["Scheduler Hints"]
        I["HV Enlightenments"] 
        J["Shadow PTE Patterns"]
        K["System Priority Management"]
        L["Syscall ID Deduction"]
    end
    
    B --> H
    B --> I
    C --> J
    D --> J
    E --> L
    G --> K
    
    subgraph "Output"
        M["Cleaner Decompiled Code"]
        N["Reduced Conditional Branches"]
        O["Simplified Control Flow"]
    end
    
    H --> M
    I --> M
    J --> N
    K --> O
    L --> M
```

**Optimization Pipeline Architecture**

The system employs both instruction-level and block-level optimizers that target specific Windows NT kernel patterns. Each optimizer is designed to recognize and eliminate particular artifacts that commonly appear in kernel decompilation.

Sources: [plugin.cpp:38-598]()

## Instruction-Level Optimizers

### Global Optimizer

The `global_optimizer` removes conditional branches that depend on kernel globals known to be constant at runtime:

```mermaid
graph LR
    subgraph "Target Globals"
        A["KiIrqlFlags"]
        B["HvlEnlightenments"] 
        C["HvlLongSpinCountMask"]
        D["PerfGlobalGroupMask"]
    end
    
    subgraph "Processing"
        E["global_optimizer"] 
        F["hex::mop_visitor"]
        G["Force to Zero"]
    end
    
    subgraph "Result"
        H["Simplified Branches"]
        I["Eliminated Dead Code"]
    end
    
    A --> E
    B --> E
    C --> E  
    D --> E
    E --> F
    F --> G
    G --> H
    G --> I
```

**Global Optimizer Processing Flow**

The optimizer examines conditional jump instructions and forces specific kernel globals to constant zero values, eliminating branches that would never be taken in normal kernel execution.

| Global Variable | Size | Purpose |
|-----------------|------|---------|
| `KiIrqlFlags` | 4 bytes | IRQL management flags |
| `HvlEnlightenments` | 4 bytes | Hypervisor enlightenment flags |
| `HvlLongSpinCountMask` | 4 bytes | Spin lock optimization mask |
| `PerfGlobalGroupMask` | 16 bytes | Performance monitoring groups |

Sources: [plugin.cpp:38-78]()

### Shadow PTE Optimizers

Two specialized optimizers handle shadow page table entry patterns:

#### Shadow PTE Update Optimizer

The `shadow_pte_update_optimizer` eliminates conditional branches related to shadow PTE validation during write operations:

```mermaid
graph TD
    subgraph "Target Functions"
        A["MiPteHasShadow"]
        B["MiPteInShadowRange"]
    end
    
    subgraph "Processing"
        C["shadow_pte_update_optimizer"]
        D["Call Detection"]
        E["Return Value Override"]
    end
    
    subgraph "Result"
        F["Eliminated Shadow Checks"]
        G["Simplified PTE Write Logic"]
    end
    
    A --> D
    B --> D
    D --> C
    C --> E
    E --> F
    E --> G
```

**Shadow PTE Update Optimization**

Sources: [plugin.cpp:82-115]()

#### Shadow PTE Read Optimizer  

The `shadow_pte_read_optimizer` targets the `MiFlags` global variable when used in shadow PTE read operations:

```mermaid
graph LR
    subgraph "Pattern Recognition"
        A["m_and Instruction"]
        B["MiFlags Global"]
        C["0xC00000 Mask"]
    end
    
    subgraph "Optimization"
        D["shadow_pte_read_optimizer"]
        E["Pattern Matching"]
        F["Force Zero Result"]
    end
    
    A --> E
    B --> E
    C --> E
    E --> D
    D --> F
```

**Shadow PTE Read Pattern Matching**

Sources: [plugin.cpp:119-162]()

### Syscall Optimizer

The `syscall_optimizer` performs dynamic syscall ID deduction by analyzing constant values in syscall instructions:

```mermaid
graph TD
    subgraph "Input Analysis"
        A["m_call Instructions"]
        B["__syscall Helper"]
        C["Constant ID Argument"]
    end
    
    subgraph "Processing"
        D["syscall_optimizer"]
        E["syscall_netnode"]
        F["ID Storage"]
    end
    
    subgraph "Output"
        G["Deduced Syscall IDs"]
        H["Enhanced Signatures"]
        I["Regeneration Trigger"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> G
    F --> H
    F --> I
```

**Syscall ID Deduction Process**

The optimizer extracts syscall IDs from constant arguments and stores them in the `syscall_netnode` for future signature enhancement.

Sources: [plugin.cpp:570-598]()

## Block-Level Optimizer

### Scheduler Hint Optimizer

The `scheduler_hint_optimizer` operates at the basic block level to remove scheduler priority management artifacts:

```mermaid
graph TD
    subgraph "Target Pattern"
        A["KiRemoveSystemWorkPriorityKick Call"]
        B["Predecessor Blocks"]
        C["Related Instructions"]
    end
    
    subgraph "Processing"
        D["scheduler_hint_optimizer"]
        E["Call Pattern Detection"]
        F["Block Traversal"]
        G["NOP Generation"]
    end
    
    subgraph "Result"
        H["Eliminated Scheduler Hints"]
        I["Simplified Control Flow"]
        J["Cleaner IRQL Handling"]
    end
    
    A --> E
    B --> F
    C --> F
    E --> D
    F --> D
    D --> G
    G --> H
    G --> I
    G --> J
```

**Scheduler Hint Removal Process**

This optimizer not only removes the target call but also cleans up predecessor blocks that contain related setup instructions, resulting in significantly simplified IRQL change handling.

Sources: [plugin.cpp:166-190]()

## Optimization Integration

The optimization components are integrated into the main plugin through the component list:

```mermaid
graph TB
    subgraph "Component Registration"
        A["component_list Array"]
        B["hex::component* Pointers"]
    end
    
    subgraph "Optimizer Components"
        C["global_optimizer"]
        D["scheduler_hint_optimizer"]
        E["shadow_pte_update_optimizer"]
        F["shadow_pte_read_optimizer"]
        G["syscall_optimizer"]
    end
    
    subgraph "Plugin Integration"
        H["ntrays::components"]
        I["hex::component_list"]
        J["set_state Method"]
    end
    
    A --> B
    C --> B
    D --> B
    E --> B
    F --> B
    G --> B
    B --> H
    H --> I
    I --> J
```

**Component Integration Architecture**

All optimizers are registered as components in the main plugin class and are collectively enabled or disabled based on the plugin state.

Sources: [plugin.cpp:1505-1519](), [plugin.cpp:1527-1546]()

## Optimization Effects

The optimization system produces several key improvements to decompiled NT kernel code:

| Optimization Type | Target Pattern | Result |
|-------------------|----------------|---------|
| Global Variables | Scheduler/HV flags | Eliminated dead branches |
| Shadow PTE | Memory management checks | Simplified PTE operations |
| Scheduler Hints | Priority management | Cleaner IRQL handling |
| Syscall Analysis | ID deduction | Enhanced API signatures |

The combined effect of these optimizations is significantly more readable decompiled kernel code with reduced noise from kernel-specific artifacts and debugging instrumentation.

Sources: [plugin.cpp:38-598]()

---

# Page: User Interface Integration

# User Interface Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin.cpp](plugin.cpp)

</details>



This document covers the user interface components of NtRays, including context menus, dialogs, and user interaction workflows. The UI integration enables users to configure syscall mappings, select Windows versions, and control plugin behavior through IDA Pro's interface.

For information about the underlying syscall analysis and microcode processing, see [NT System Call Analysis](#3) and [Microcode Processing Pipeline](#2.1).

## Context Menu Integration

NtRays integrates with the Hex-Rays decompiler through context menu actions that appear when users right-click in the pseudocode view. The system provides context-sensitive menu items based on the current cursor position.

```mermaid
graph TD
    A[hexrays_popup_event] --> B{is_ea_syscall}
    B -->|Yes| C["Add 'Set syscall API' menu"]
    B -->|No| D["Skip syscall menu"]
    C --> E["Add 'Set Windows version' menu"]
    D --> E
    E --> F["Context menu displayed"]
    
    F --> G["User clicks menu item"]
    G --> H[menu_action_handler]
    H --> I{Menu Type}
    I -->|Syscall API| J[menu_set_syscall_api]
    I -->|Windows Version| K[menu_set_winver]
```

**Context Menu Callback Implementation**

The `hexrays_popup_event` callback intercepts context menu population events and conditionally adds menu items:

- **Syscall API Menu**: Only appears when cursor is positioned over a syscall instruction
- **Windows Version Menu**: Always available in pseudocode view

Sources: [plugin.cpp:805-812]()

## API Selection Dialog

The API selection dialog allows users to manually override syscall signatures when automatic detection fails or when custom mappings are needed.

```mermaid
graph TD
    A[api_chooser_t] --> B["Column: Name"]
    A --> C["Column: Arguments"]
    
    D[get_count] --> E["nt_api_descriptors.size() + 1"]
    F[get_row] --> G{Row Index}
    G -->|0| H["'Automatic'"]
    G -->|>0| I["nt_api_descriptors[n-1]"]
    
    J[User Selection] --> K{Choice}
    K -->|>=0| L[syscall_netnode.set_info]
    K -->|<0| M["Cancel - no changes"]
    L --> N[vdui.refresh_view]
```

**API Chooser Structure**

The `api_chooser_t` class provides a modal dialog displaying available NT API signatures with their argument lists. Users can select "Automatic" to reset to default behavior or choose specific API signatures.

**Data Flow**: `menu_set_syscall_api` → `api_chooser_t.choose()` → `syscall_netnode.set_info()` → `vdui.refresh_view()`

Sources: [plugin.cpp:654-677](), [plugin.cpp:710-727]()

## Windows Version Selection Dialog

The Windows version selection dialog enables users to configure which syscall ID mappings to use for their analysis target.

```mermaid
graph TD
    A[winver_chooser_t] --> B["Options Display"]
    B --> C["Disable automatic deduction"]
    B --> D["Select ntdll.dll/win32u.dll"]
    B --> E["Preset: version_name"]
    
    F[User Selection] --> G{Choice Type}
    G -->|0| H["Disable - set_scm_preset(-2)"]
    G -->|1| I["File Dialog"]
    G -->|>1| J["Preset - set_scm_preset(choice-2)"]
    
    I --> K[extract_syscall_ids]
    K --> L[apply_scm]
    J --> M[set_scm_preset]
    L --> N[refresh_view]
    M --> N
```

**Version Selection Options**

1. **Disable Automatic Deduction**: Turns off syscall ID mapping entirely
2. **Custom DLL Analysis**: Allows users to select a specific `ntdll.dll` or `win32u.dll` file for syscall ID extraction
3. **Preset Versions**: Provides pre-configured mappings for known Windows versions from `nt_syscall_maps`

**Custom DLL Processing**: When users select a custom DLL, the system calls `extract_syscall_ids()` to parse PE exports and generate syscall ID mappings dynamically.

Sources: [plugin.cpp:680-708](), [plugin.cpp:729-761]()

## Action Handler Architecture

The menu action system uses a generic handler pattern to process user interactions from the context menu.

```mermaid
graph TD
    A[menu_action_handler] --> B[activate]
    A --> C[update]
    
    B --> D[get_widget_vdui]
    D --> E[handler_function]
    E --> F{Return Value}
    F -->|true| G["Action handled"]
    F -->|false| H["Action not handled"]
    
    C --> I{Widget Type}
    I -->|BWN_PSEUDOCODE| J[AST_ENABLE_FOR_WIDGET]
    I -->|Other| K[AST_DISABLE_FOR_WIDGET]
```

**Handler Registration**

The system registers two primary action handlers:
- `set_syscall_api_handler`: Handles syscall API selection
- `set_winver_handler`: Handles Windows version selection

**State Management**: The `update()` method ensures menu items are only enabled in pseudocode views (`BWN_PSEUDOCODE` widget type).

Sources: [plugin.cpp:765-803]()

## Persistent Data Storage

User interface selections are persisted using IDA's netnode system to maintain settings across database sessions.

```mermaid
graph TD
    A[syscall_netnode] --> B[info_t]
    B --> C[syscall_id]
    B --> D[api_id]
    
    E[get_info] --> F[altval_ea]
    G[set_info] --> H[altset_ea]
    
    I[SCM_Storage] --> J[get_scm_value]
    I --> K[set_scm_value]
    I --> L[get_scm_preset]
    I --> M[set_scm_preset]
    
    N[Binary_Data] --> O[load_scm]
    N --> P[store_scm]
    O --> Q[getblob]
    P --> R[setblob]
```

**Storage Components**

| Component | Purpose | Storage Method |
|-----------|---------|----------------|
| `info_t` | Per-address syscall info | `altval_ea()` / `altset_ea()` |
| SCM value | Windows version selection | `altval(0)` / `altset(0)` |
| Custom SCM | User-provided syscall maps | Binary blob storage |

**Data Persistence Flow**: User selections → `syscall_netnode` → IDA netnode → Database file

Sources: [plugin.cpp:324-428]()

## Plugin State Management

The main plugin provides a dialog interface for enabling/disabling NtRays functionality and displays current plugin state.

```mermaid
graph TD
    A[ntrays.run] --> B["Display plugin dialog"]
    B --> C[ask_buttons]
    C --> D{User Choice}
    D -->|Enable| E[set_state_true]
    D -->|Disable| F[set_state_false]
    D -->|Close| G[No_changes]
    
    E --> H[register_actions]
    H --> I[components.set_state_true]
    F --> J[unregister_actions]
    J --> K[components.set_state_false]
    
    L[Auto_enable] --> M{File_type}
    M -->|f_PE| N[Enable_by_default]
    M -->|Other| O[Disable_by_default]
```

**Plugin Dialog Interface**

The main plugin dialog displays current state and provides three buttons:
- **Enable**: Activates all NtRays components and registers menu actions
- **Disable**: Deactivates components and unregisters menu actions  
- **Close**: Exits dialog without changes

**Automatic Enablement**: The plugin automatically enables itself for PE (Windows) files but remains disabled for other file types.

Sources: [plugin.cpp:1523-1590]()

## UI Integration Summary

The NtRays user interface integration provides a comprehensive set of tools for configuring and controlling the plugin's behavior:

| Interface Component | Primary Function | User Benefit |
|-------------------|------------------|--------------|
| Context Menu | Quick access to syscall configuration | Immediate access to relevant options |
| API Chooser | Manual syscall signature selection | Override automatic detection |
| Version Chooser | Windows version configuration | Accurate syscall ID mapping |
| Plugin Dialog | Global enable/disable control | Easy plugin management |
| Persistent Storage | Settings preservation | Consistent user experience |

The UI system maintains tight integration with IDA Pro's interface conventions while providing specialized functionality for Windows NT kernel analysis.

Sources: [plugin.cpp:1-1593]()

---

# Page: NT System Call Analysis

# NT System Call Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nt_syscalls.cpp](nt_syscalls.cpp)
- [nt_syscalls.hpp](nt_syscalls.hpp)
- [nt_syscalls.inc](nt_syscalls.inc)

</details>



This document covers the NT system call analysis subsystem, which is responsible for identifying and mapping Windows kernel system calls to their corresponding API signatures and parameters. The subsystem combines static API definitions with runtime PE file analysis to provide accurate syscall-to-API mappings for the decompiler.

For information about how these mappings are used during microcode processing, see [Core Plugin Implementation](#2). For details about the code generation tooling that creates the static definitions, see [Code Generation and Tooling](#3.3).

## Core Data Structures

The NT system call analysis subsystem is built around three primary data structures that handle API identification and mapping.

### API Descriptor Structure

The `nt_api_descriptor` structure represents a complete Windows NT API definition with its signature information:

```mermaid
classDiagram
    class nt_api_descriptor {
        +const char* api_name
        +const char* return_type_name
        +vector~argument_descriptor~ arguments
        +arguments_to_string() string
        +to_string() string
    }
    
    class argument_descriptor {
        +const char* type_name
        +const char* name
    }
    
    nt_api_descriptor --> argument_descriptor : contains
```

**Sources:** [nt_syscalls.hpp:8-43]()

### API Identification System

The `nt_api_id_t` structure provides a unified way to reference both defined and undefined APIs:

```mermaid
graph TD
    A["nt_api_id_t"] --> B{"id <= nt_api_descriptors.size()"}
    B -->|Yes| C["get_descriptor()"]
    B -->|No| D{"id <= total_apis"}
    D -->|Yes| E["get_missing()"]
    D -->|No| F["nullptr"]
    
    C --> G["nt_api_descriptors[id-1]"]
    E --> H["nt_missing_apis[offset]"]
```

**Sources:** [nt_syscalls.hpp:45-58](), [nt_syscalls.cpp:8-20]()

### Syscall Mapping Structure

The `nt_syscall_map_t` structure manages the mapping between syscall IDs and API definitions for both regular NT syscalls and Win32k graphics syscalls:

| Field | Purpose | ID Range |
|-------|---------|----------|
| `nt` | Regular NT syscalls | 0x0000-0x0FFF |
| `win32k` | Win32k graphics syscalls | 0x1000-0x1FFF |

**Sources:** [nt_syscalls.hpp:60-122]()

## Static API Definitions

The system maintains a comprehensive database of Windows NT API definitions through statically generated data structures.

### Generated API Database

The static definitions are contained in `nt_syscalls.inc`, which provides:

- **2,217 APIs** parsed from j00ru syscall presets
- **926 APIs** parsed from Windows header files  
- **1,328 missing API definitions** (names only, no signatures)
- **37 APIs missing from presets** but present in headers

```mermaid
graph TB
    A["j00ru Presets<br/>2217 APIs"] --> D["nt_api_descriptors[]<br/>Complete Definitions"]
    B["Header Files<br/>926 APIs"] --> D
    C["Missing APIs<br/>1328 Names"] --> E["nt_missing_apis[]<br/>Name-only Entries"]
    
    D --> F["nt_api_id_t.get_descriptor()"]
    E --> G["nt_api_id_t.get_missing()"]
    
    F --> H["Full API Signature"]
    G --> I["API Name Only"]
```

**Sources:** [nt_syscalls.inc:1-7](), [nt_syscalls.hpp:126-128]()

## Runtime Syscall Extraction

The subsystem dynamically extracts syscall mappings from Windows PE files at runtime to handle version-specific differences.

### PE File Analysis Process

The `extract_syscall_ids()` function performs safe analysis of ntdll.dll and win32u.dll to build runtime syscall maps:

```mermaid
flowchart TD
    A["PE File Input"] --> B["image_view Constructor"]
    B --> C["Validate PE Structure"]
    C --> D{"Valid PE?"}
    D -->|No| E["Return Empty Map"]
    D -->|Yes| F["Locate Export Directory"]
    
    F --> G["Parse Export Table"]
    G --> H["Sort Exports by RVA"]
    H --> I{"Export Name Prefix"}
    I -->|"Zw"| J["NT Syscalls<br/>ID Base: 0x0000"]
    I -->|"Nt"| K["Win32k Syscalls<br/>ID Base: 0x1000"]
    
    J --> L["Map to API Definitions"]
    K --> L
    L --> M["Build nt_syscall_map_t"]
```

**Sources:** [nt_syscalls.cpp:122-201]()

### Safe PE Parsing Implementation

The `image_view` class provides bounds-checked access to PE file structures:

```mermaid
classDiagram
    class image_view {
        -vector~uint8_t~ buffer
        +data() win::image_x64_t*
        +contains_range(offset, size) bool
        +at~T~(offset) T*
        +check_pointer(ptr, size) bool
        +valid() bool
        +resolve_rva~T~(rva, size) T*
    }
    
    class export_analysis {
        +rvas uint32_t*
        +names uint32_t*
        +ordinals uint16_t*
        +sorted_exports map
    }
    
    image_view --> export_analysis : "analyzes"
```

The validation process ensures:
- Valid DOS and NT headers
- Correct magic numbers (`NT_HDR_MAGIC`, `OPT_HDR64_MAGIC`)
- Proper data directory bounds
- Section table integrity

**Sources:** [nt_syscalls.cpp:41-120]()

### Syscall ID Assignment Logic

The extraction process handles both standard NT syscalls and Win32k graphics syscalls with different ID assignment schemes:

| DLL Type | Prefix | ID Base | Detection Method |
|----------|--------|---------|------------------|
| ntdll.dll | "Zw" | 0x0000 | Default |
| win32u.dll | "Nt" | 0x1000 | Presence of `NtGdiGetPixel` |

**Sources:** [nt_syscalls.cpp:154-200]()

## System Integration

The NT system call analysis integrates with the broader plugin architecture through persistent storage and runtime API resolution.

### Data Serialization and Storage

The `nt_syscall_map_t` structure supports binary serialization for persistent storage:

```mermaid
sequenceDiagram
    participant P as "Plugin"
    participant S as "nt_syscall_map_t"
    participant N as "Netnode Storage"
    
    P->>S: serialize()
    S->>S: Pack header + vectors
    S->>P: Binary blob
    P->>N: Store blob
    
    Note over P,N: Later session
    
    N->>P: Retrieve blob
    P->>S: deserialize(blob)
    S->>S: Unpack header + vectors
    S->>P: Ready for use
```

The serialization format uses a compact binary layout:
- 2 bytes: NT syscall count
- 2 bytes: Win32k syscall count  
- Variable: NT syscall API IDs
- Variable: Win32k syscall API IDs

**Sources:** [nt_syscalls.hpp:85-121]()

### Integration with Plugin Architecture

The syscall analysis subsystem provides the foundation for the plugin's microcode transformation capabilities:

```mermaid
graph TB
    A["Static Definitions<br/>nt_syscalls.inc"] --> D["Runtime Maps<br/>nt_syscall_map_t"]
    B["PE File Analysis<br/>extract_syscall_ids()"] --> D
    C["Persistent Storage<br/>Netnode"] --> D
    
    D --> E["syscall_lifter<br/>Microcode Transform"]
    D --> F["User Interface<br/>Manual Override"]
    D --> G["syscall_optimizer<br/>ID Deduction"]
    
    E --> H["Enhanced Decompilation"]
    F --> H
    G --> H
```

**Sources:** [nt_syscalls.hpp:124](), [nt_syscalls.cpp:122]()

---

# Page: System Call Definitions and Data Structures

# System Call Definitions and Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nt_syscalls.hpp](nt_syscalls.hpp)
- [nt_syscalls.inc](nt_syscalls.inc)

</details>



This document covers the static system call definitions and runtime data structures that form the foundation of NtRays' NT API mapping system. These components provide the structured representation of Windows NT system calls, their signatures, and the mechanisms for mapping system call IDs to API descriptors.

For information about the runtime extraction of system call IDs from PE files, see [Runtime Syscall Extraction](#3.2). For details about the code generation process that creates these definitions, see [Code Generation and Tooling](#3.3).

## Static API Definitions

The core of NtRays' system call knowledge is contained in the generated file `nt_syscalls.inc`, which defines a comprehensive database of NT API signatures. This file contains over 500 system call definitions parsed from multiple sources including j00ru presets and NT header files.

```mermaid
graph TD
    subgraph "Static Definitions"
        A["nt_api_descriptors[]<br/>Array of API Signatures"]
        B["nt_missing_apis[]<br/>Array of Missing API Names"]
    end
    
    subgraph "Generated Content"
        C["NtAcceptConnectPort<br/>NTSTATUS return"]
        D["NtCreateFile<br/>11 parameters"]
        E["NtReadFile<br/>9 parameters"]
        F["Missing APIs<br/>1328 entries"]
    end
    
    A --> C
    A --> D
    A --> E
    B --> F
    
    subgraph "Source Statistics"
        G["j00ru presets: 2217 APIs"]
        H["Header files: 926 APIs"]
        I["Missing definitions: 1328 APIs"]
        J["Missing from presets: 37 APIs"]
    end
```

**Sources:** [nt_syscalls.inc:1-8](), [nt_syscalls.inc:8-478]()

The `nt_api_descriptors` array contains detailed function signatures with complete parameter information. Each entry includes the API name, return type, and a vector of argument descriptors specifying both parameter types and names.

## Core Data Structures

### API Descriptor Structure

The `nt_api_descriptor` struct serves as the primary container for system call signature information, providing both the function signature and utility methods for string representation.

```mermaid
graph TD
    subgraph "nt_api_descriptor"
        A["api_name<br/>const char*"]
        B["return_type_name<br/>const char*"]
        C["arguments<br/>vector<argument_descriptor>"]
    end
    
    subgraph "argument_descriptor"
        D["type_name<br/>const char*"]
        E["name<br/>const char*"]
    end
    
    subgraph "Utility Methods"
        F["arguments_to_string()<br/>Parameter Types Only"]
        G["to_string()<br/>Full Signature"]
    end
    
    C --> D
    C --> E
    A --> F
    B --> F
    C --> F
    F --> G
```

**Sources:** [nt_syscalls.hpp:8-43]()

### API Identification System

The `nt_api_id_t` struct provides a lightweight identifier system that can reference either complete API descriptors or missing API names through a unified interface.

```mermaid
graph LR
    subgraph "nt_api_id_t System"
        A["id: uint16_t<br/>1-based identifier"]
        B["get_descriptor()<br/>Returns nt_api_descriptor*"]
        C["get_missing()<br/>Returns const char*"]
        D["operator bool()<br/>Validity check"]
    end
    
    subgraph "ID Space Mapping"
        E["1 to nt_api_descriptors.size()<br/>Complete API definitions"]
        F["nt_api_descriptors.size()+1<br/>to total APIs<br/>Missing API names"]
    end
    
    A --> B
    A --> C
    A --> D
    B --> E
    C --> F
```

**Sources:** [nt_syscalls.hpp:45-58](), [nt_syscalls.hpp:128]()

## Runtime Mapping Structures

### System Call Map Structure

The `nt_syscall_map_t` struct manages the runtime mapping between system call IDs and API identifiers, supporting both NT kernel calls and Win32k graphics calls through separate ID spaces.

```mermaid
graph TD
    subgraph "nt_syscall_map_t"
        A["nt: vector<uint16_t><br/>NT kernel syscalls"]
        B["win32k: vector<uint16_t><br/>Win32k graphics syscalls"]
        C["get_api_id(syscall_id)<br/>ID resolution"]
        D["valid()<br/>Map validity check"]
    end
    
    subgraph "ID Space Resolution"
        E["syscall_id < 0x1000<br/>Use NT map"]
        F["syscall_id >= 0x1000<br/>Use Win32k map"]
        G["syscall_id & 0xfff<br/>Extract 12-bit index"]
    end
    
    subgraph "Operations"
        H["apply(other)<br/>Merge maps"]
        I["serialize()<br/>Binary export"]
        J["deserialize(data)<br/>Binary import"]
    end
    
    C --> E
    C --> F
    E --> G
    F --> G
    A --> H
    A --> I
    A --> J
    B --> H
    B --> I
    B --> J
```

**Sources:** [nt_syscalls.hpp:60-122]()

### Binary Serialization Format

The syscall map uses a compact binary format for persistent storage, with a fixed header followed by variable-length ID arrays.

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0x00 | 2 bytes | `nt_size` | Number of NT syscall entries |
| 0x02 | 2 bytes | `win32k_size` | Number of Win32k syscall entries |
| 0x04 | `nt_size * 2` | `nt_data` | NT syscall ID array |
| 0x04 + `nt_size * 2` | `win32k_size * 2` | `win32k_data` | Win32k syscall ID array |

**Sources:** [nt_syscalls.hpp:85-121]()

## API Resolution Pipeline

The system provides a multi-stage resolution process that can handle both complete API definitions and missing API references through a unified interface.

```mermaid
graph TD
    subgraph "Resolution Process"
        A["Syscall ID Input<br/>e.g., 0x3F"]
        B["nt_syscall_map_t<br/>get_api_id()"]
        C["nt_api_id_t<br/>API identifier"]
    end
    
    subgraph "Descriptor Resolution"
        D["get_descriptor()<br/>Complete API info"]
        E["get_missing()<br/>Name only"]
        F["operator bool()<br/>Validity check"]
    end
    
    subgraph "Output Types"
        G["nt_api_descriptor*<br/>Full signature available"]
        H["const char*<br/>Name-only reference"]
        I["nullptr/false<br/>Unknown syscall"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    D --> G
    E --> H
    F --> I
```

**Sources:** [nt_syscalls.hpp:45-58](), [nt_syscalls.hpp:78-83]()

## Integration with Analysis System

The data structures integrate with the broader NT syscall analysis system through standardized interfaces and external extraction functions.

```mermaid
graph LR
    subgraph "External Interface"
        A["extract_syscall_ids()<br/>PE file analysis"]
        B["nt_syscall_map_t<br/>Runtime mapping"]
    end
    
    subgraph "Static Data"
        C["nt_api_descriptors[]<br/>Complete definitions"]
        D["nt_missing_apis[]<br/>Name-only entries"]
        E["nt_total_apis<br/>Combined count"]
    end
    
    subgraph "Plugin Integration"
        F["Syscall Lifter<br/>Microcode transform"]
        G["API Signature<br/>Decompilation output"]
    end
    
    A --> B
    B --> C
    B --> D
    C --> E
    D --> E
    B --> F
    C --> F
    F --> G
```

**Sources:** [nt_syscalls.hpp:124](), [nt_syscalls.hpp:126-128]()

The constant `nt_total_apis` provides the combined count of both complete and missing API definitions, enabling proper bounds checking and memory allocation throughout the analysis pipeline.

---

# Page: Runtime Syscall Extraction

# Runtime Syscall Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nt_syscalls.cpp](nt_syscalls.cpp)
- [nt_syscalls.hpp](nt_syscalls.hpp)

</details>



## Purpose and Scope

This document covers the runtime syscall extraction subsystem, which dynamically analyzes Windows PE files (ntdll.dll and win32u.dll) to extract syscall ID mappings at runtime. This process complements the static syscall definitions by providing version-specific mappings for the currently running Windows system.

For information about the static syscall definitions and data structures, see [System Call Definitions and Data Structures](#3.1). For details about the code generation tooling that creates the static data, see [Code Generation and Tooling](#3.3).

## Overview

The runtime syscall extraction system parses PE export tables to identify system call functions and extract their numeric IDs. This enables NtRays to work with any Windows version by dynamically discovering the syscall mappings used by the current system, rather than relying solely on predefined version-specific tables.

## Runtime Extraction Process

The extraction process follows these key steps:

```mermaid
flowchart TD
    A["extract_syscall_ids()"] --> B["read_file()"]
    B --> C["image_view constructor"]
    C --> D["image_view.valid()"]
    D --> E["Parse export directory"]
    E --> F["Iterate exported functions"]
    F --> G["Filter Nt/Zw prefixes"]
    G --> H["Extract syscall ID from code"]
    H --> I["Map to nt_api_descriptors"]
    I --> J["Build nt_syscall_map_t"]
    
    K["ntdll.dll"] --> A
    L["win32u.dll"] --> A
    
    M["nt_api_descriptors"] --> I
    N["nt_missing_apis"] --> I
```

**Runtime Syscall Extraction Process Flow**

This diagram shows how the `extract_syscall_ids` function processes PE files to build runtime syscall mappings.

Sources: [nt_syscalls.cpp:122-201](), [nt_syscalls.hpp:124]()

## Key Data Structures

### nt_syscall_map_t

The `nt_syscall_map_t` structure stores the extracted syscall mappings for both kernel and win32k subsystems:

| Field | Type | Purpose |
|-------|------|---------|
| `nt` | `std::vector<uint16_t>` | Maps kernel syscall IDs to API descriptor indices |
| `win32k` | `std::vector<uint16_t>` | Maps win32k syscall IDs to API descriptor indices |

The structure provides methods for serialization, deserialization, and API lookup based on syscall ID ranges.

Sources: [nt_syscalls.hpp:60-122]()

### nt_api_id_t

The `nt_api_id_t` structure represents a reference to a specific NT API:

```mermaid
classDiagram
    class nt_api_id_t {
        +uint16_t id
        +get_descriptor() nt_api_descriptor*
        +get_missing() char*
        +operator bool() bool
    }
    
    class nt_api_descriptor {
        +char* api_name
        +char* return_type_name
        +vector~argument_descriptor~ arguments
        +arguments_to_string() string
        +to_string() string
    }
    
    nt_api_id_t --> nt_api_descriptor : "references"
```

**API ID and Descriptor Relationship**

Sources: [nt_syscalls.hpp:45-58](), [nt_syscalls.cpp:8-20]()

## PE File Parsing Implementation

### image_view Class

The `image_view` class provides safe parsing of arbitrary 64-bit PE files:

```mermaid
classDiagram
    class image_view {
        -vector~uint8_t~ buffer
        +data() win::image_x64_t*
        +contains_range(offset, size) bool
        +at~T~(offset) T*
        +check_pointer(ptr, size) bool
        +valid() bool
        +resolve_rva~T~(rva, size_bytes) T*
    }
    
    class win_image_x64_t {
        +get_directory(entry) data_directory_t*
        +rva_to_ptr~T~(rva, size) T*
    }
    
    image_view --> win_image_x64_t : "wraps"
```

**PE File Parsing Architecture**

The class performs comprehensive validation including DOS header, NT headers, optional header size checks, and section validation.

Sources: [nt_syscalls.cpp:40-120]()

### Export Table Analysis

The extraction process analyzes PE export tables to identify system call functions:

```mermaid
sequenceDiagram
    participant E as "extract_syscall_ids"
    participant V as "image_view"
    participant PE as "PE Export Table"
    participant M as "nt_syscall_map_t"
    
    E->>V: get_directory(export)
    V->>PE: resolve export_directory_t
    PE->>V: export_directory
    V->>E: export directory data
    
    E->>V: resolve_rva(rva_functions)
    E->>V: resolve_rva(rva_names)  
    E->>V: resolve_rva(rva_name_ordinals)
    
    loop For each exported name
        E->>V: resolve_rva(names[i])
        V->>E: function name
        E->>E: check Nt/Zw prefix
        E->>V: resolve_rva(rvas[ordinals[i]])
        V->>E: function code
        E->>E: extract syscall ID
        E->>M: add mapping
    end
```

**Export Table Processing Sequence**

Sources: [nt_syscalls.cpp:129-152]()

## Syscall ID Extraction Logic

### Dual Subsystem Support

The system distinguishes between two Windows subsystems:

| Subsystem | Detection Method | ID Range | Prefix Check |
|-----------|------------------|----------|--------------|
| Kernel (ntdll) | No "NtGdiGetPixel" export | 0x0000-0x0FFF | 'wZ' (Zw/Nt reversed) |
| Win32k (win32u) | Has "NtGdiGetPixel" export | 0x1000-0x1FFF | 'tN' (Nt reversed) |

### Code Pattern Validation

For win32u.dll exports, the system validates the syscall prologue pattern:

```mermaid
flowchart TD
    A["Function Export"] --> B["Check prefix 'tN'"]
    B --> C["Resolve function RVA"]
    C --> D["Read first 3 bytes"]
    D --> E{"Matches 0x4C 0x8B 0xD1?"}
    E -->|Yes| F["Valid syscall - extract ID"]
    E -->|No| G["Skip - not a syscall"]
    
    H["mov r10, rcx"] --> E
```

**Win32k Syscall Validation Process**

This validation prevents false positives from Nt-prefixed exports that are not actual syscalls.

Sources: [nt_syscalls.cpp:169-174]()

## API Mapping Process

The extracted syscall IDs are mapped to known API descriptors through a linear search:

```mermaid
flowchart TD
    A["Extracted Function Name"] --> B["Remove Nt/Zw prefix"]
    B --> C["Search nt_api_descriptors"]
    C --> D{"Found match?"}
    D -->|Yes| E["Map to descriptor index"]
    D -->|No| F["Search nt_missing_apis"]
    F --> G{"Found in missing?"}
    G -->|Yes| H["Map to missing API"]
    G -->|No| I["Log unmapped syscall"]
    
    E --> J["Add to syscall map"]
    H --> J
```

**API Name Resolution Process**

The system searches both complete API descriptors and known missing APIs to provide comprehensive coverage.

Sources: [nt_syscalls.cpp:180-196]()

## Integration Points

### File Reading Interface

The `read_file` function provides a simple interface for loading PE files from disk:

```mermaid
classDiagram
    class FileReader {
        <<function>>
        +read_file(filename) vector~uint8_t~
    }
    
    class image_view {
        +image_view(buffer)
        +valid() bool
    }
    
    class extract_syscall_ids {
        <<function>>
        +extract_syscall_ids(filename) nt_syscall_map_t
    }
    
    FileReader --> image_view : "provides buffer"
    image_view --> extract_syscall_ids : "used by"
```

**File Processing Interface**

Sources: [nt_syscalls.cpp:22-38](), [nt_syscalls.cpp:122-124]()

### Serialization Support

The `nt_syscall_map_t` structure provides binary serialization for persistent storage:

| Method | Purpose | Format |
|--------|---------|--------|
| `serialize()` | Convert to binary blob | Header (4 bytes) + NT map + Win32k map |
| `deserialize()` | Load from binary blob | Validates size and reconstructs vectors |
| `blob_header_size` | Header size constant | 4 bytes (2 uint16_t sizes) |

Sources: [nt_syscalls.hpp:85-122]()

---

# Page: Code Generation and Tooling

# Code Generation and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generate_nt_syscalls.py](generate_nt_syscalls.py)

</details>



This section documents the automated code generation system that creates C++ data structures from Windows NT API headers and syscall mapping presets. The `generate_nt_syscalls.py` script serves as the primary tool for transforming external API definitions into compile-time data structures used by the NT system call analysis subsystem.

For information about the runtime usage of these generated structures, see [NT System Call Analysis](#3). For details about the static syscall definitions, see [System Call Definitions and Data Structures](#3.1).

## Generation Process Overview

The code generation process transforms multiple input sources into C++ data structures that can be compiled directly into the NtRays plugin. This approach allows the plugin to maintain comprehensive API knowledge without runtime file dependencies.

### Code Generation Workflow

```mermaid
flowchart TD
    A["NT Header Files"] --> D["generate_nt_syscalls.py"]
    B["j00ru Presets"] --> D
    C["Command Line Args"] --> D
    D --> E["parse_file()"]
    D --> F["parse_presets()"]
    E --> G["ApiDescriptor Objects"]
    F --> H["Preset Mappings"]
    G --> I["create_syscall_map()"]
    H --> I
    I --> J["nt_api_descriptors[]"]
    I --> K["nt_missing_apis[]"]
    I --> L["nt_syscall_maps[]"]
    J --> M["Generated C++ Code"]
    K --> M
    L --> M
```

Sources: [generate_nt_syscalls.py:1-164]()

## Input Source Processing

### NT Header File Parsing

The script processes Windows NT header files containing API declarations. The `parse_file()` function uses regular expressions to extract function signatures after removing common annotation macros.

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `parse_file()` | Extract API definitions from headers | [generate_nt_syscalls.py:34-78]() |
| Macro Removal | Clean annotation macros from source | [generate_nt_syscalls.py:44-45]() |
| Pattern Matching | Extract function signatures | [generate_nt_syscalls.py:51-52]() |
| Parameter Parsing | Build parameter lists | [generate_nt_syscalls.py:58-74]() |

### Preset Data Integration

The `parse_presets()` function processes JSON files from j00ru's Windows syscall research, creating version-specific API-to-syscall-ID mappings.

```mermaid
graph LR
    A["nt-per-system.json"] --> C["parse_presets()"]
    B["win32k-per-system.json"] --> C
    C --> D["Combined Mappings"]
    D --> E["OS > Build Keys"]
    E --> F["API to Syscall ID Maps"]
```

Sources: [generate_nt_syscalls.py:80-97]()

## Data Structure Generation

### API Descriptor Creation

The `ApiDescriptor` and `ApiParameter` classes model function signatures that get serialized into C++ initializer lists.

```mermaid
classDiagram
    class ApiDescriptor {
        +string name
        +string return_type
        +list parameters
        +__str__() string
    }
    class ApiParameter {
        +string type_name
        +string name
        +__str__() string
    }
    ApiDescriptor --> ApiParameter : contains
```

Sources: [generate_nt_syscalls.py:16-32]()

### Syscall Map Generation

The `create_syscall_map()` function builds indexed arrays where syscall IDs map to API descriptor indices, handling both NT and Win32k syscall ranges.

| Map Type | ID Range | Purpose |
|----------|----------|---------|
| NT Syscalls | 0x0000-0x0FFF | Core kernel APIs |
| Win32k Syscalls | 0x1000+ (masked) | Graphics/UI APIs |

Sources: [generate_nt_syscalls.py:99-113]()

## Output Generation

### Generated C++ Structures

The script outputs three primary C++ data structures:

```mermaid
graph TD
    A["nt_api_descriptors[]"] --> D["Compile-time API Database"]
    B["nt_missing_apis[]"] --> D
    C["nt_syscall_maps[]"] --> D
    D --> E["NtRays Plugin Binary"]
    
    A --> F["Function Signatures"]
    B --> G["Unresolved APIs"]
    C --> H["Version-specific Mappings"]
```

| Structure | Content | Line Range |
|-----------|---------|------------|
| `nt_api_descriptors` | Complete API function signatures | [generate_nt_syscalls.py:135-137]() |
| `nt_missing_apis` | APIs found in presets but not headers | [generate_nt_syscalls.py:139-144]() |
| `nt_syscall_maps` | Version-specific syscall ID mappings | [generate_nt_syscalls.py:160-162]() |

### Version-Specific Mapping Logic

The script creates separate NT and Win32k syscall maps for each Windows version preset, using 1-based indexing where 0 indicates missing APIs.

Sources: [generate_nt_syscalls.py:150-158]()

## Integration Points

### Command Line Interface

The script accepts NT header file paths and the j00ru presets directory as command line arguments, enabling flexible input source configuration.

```
python generate_nt_syscalls.py ntzwapi.h ntuser.h ntgdi.h --presets /path/to/j00ru/x64/json
```

Sources: [generate_nt_syscalls.py:8-11]()

### Build System Integration

The generated output is designed to be included directly in C++ compilation, typically through an include file that gets processed during the build phase.

Sources: [generate_nt_syscalls.py:116]()

---

# Page: Build System and Development

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [NtRays.vcxproj](NtRays.vcxproj)

</details>



This document covers the build system configuration, development environment setup, and project structure for NtRays. It explains how the cross-platform build system works, the SDK dependencies required, and the integration with external components. For detailed information about specific subsystems, see [Cross-Platform Build with CMake](#4.1), [Visual Studio Development Environment](#4.2), [Project Dependencies](#4.3), and [Development Workflow and Configuration](#4.4).

## Build System Architecture

NtRays uses a dual build system approach supporting both CMake for cross-platform development and Visual Studio for Windows-focused development. The build system manages SDK dependencies, external libraries, and produces platform-specific shared libraries that integrate with IDA Pro.

### Build System Components

```mermaid
graph TB
    subgraph "Build Configuration Files"
        A["CMakeLists.txt"]
        B["NtRays.vcxproj"]
        C["NtRays.sln"]
        D["config.cmake"]
    end
    
    subgraph "SDK Dependencies"
        E["IDA_SDK_DIR"]
        F["HEXRAYS_SDK_DIR"]
        G["IDA_PATH"]
    end
    
    subgraph "External Dependencies"
        H["HexSuite"]
        I["linux-pe"]
    end
    
    subgraph "Source Files"
        J["plugin.cpp"]
        K["nt_syscalls.cpp"]
        L["nt_syscalls.hpp"]
        M["nt_syscalls.inc"]
    end
    
    subgraph "Build Outputs"
        N["NtRays64.dll"]
        O["NtRays64.so"]
        P["NtRays64.dylib"]
    end
    
    A --> E
    A --> F
    A --> H
    A --> I
    A --> J
    A --> K
    
    B --> E
    B --> F
    B --> G
    B --> H
    B --> I
    B --> J
    B --> K
    
    A --> N
    A --> O
    A --> P
    B --> N
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
```

**Build System Integration Flow**

Sources: [CMakeLists.txt:1-127](), [NtRays.vcxproj:1-91]()

### Cross-Platform Build Configuration

The CMake configuration supports multiple platforms with platform-specific library linking and output formats. The build system automatically detects the target platform and configures appropriate compiler flags and library paths.

```mermaid
graph LR
    subgraph "Platform Detection"
        A["CMAKE_SYSTEM_PROCESSOR"]
        B["UNIX/WIN32/APPLE"]
    end
    
    subgraph "Windows Build"
        C["MSVC Compiler"]
        D["ida.lib"]
        E["pro.lib"]
        F["NtRays64.dll"]
    end
    
    subgraph "Linux Build"
        G["GCC Compiler"]
        H["libida64.so"]
        I["pro.a"]
        J["NtRays64.so"]
    end
    
    subgraph "macOS Build"
        K["Clang Compiler"]
        L["ida/idalib"]
        M["arm64/x86_64"]
        N["NtRays64.dylib"]
    end
    
    A --> M
    B --> C
    B --> G
    B --> K
    
    C --> D
    C --> E
    C --> F
    
    G --> H
    G --> I
    G --> J
    
    K --> L
    K --> N
    M --> L
```

**Platform-Specific Build Targets**

Sources: [CMakeLists.txt:37-48](), [CMakeLists.txt:51-119]()

## SDK Integration and Dependencies

The build system requires two primary SDK dependencies that must be configured through environment variables or CMake configuration. These SDKs provide the core APIs for IDA Pro plugin development and Hex-Rays decompiler integration.

| SDK Component | Environment Variable | Purpose | Validation |
|---------------|---------------------|---------|------------|
| IDA SDK | `IDA_SDK_DIR` | Core IDA Pro plugin APIs | Checks for `ida.hpp` |
| Hex-Rays SDK | `HEXRAYS_SDK_DIR` | Decompiler microcode APIs | Checks for `hexrays.hpp` |
| IDA Installation | `IDA_PATH` | Plugin deployment target | Used in post-build copy |

### SDK Validation and Library Linking

```mermaid
graph TD
    subgraph "SDK Validation"
        A["cmake_minimum_required"]
        B["IDA_SDK_DIR Check"]
        C["HEXRAYS_SDK_DIR Check"]
        D["ida.hpp Verification"]
        E["hexrays.hpp Verification"]
    end
    
    subgraph "Include Path Configuration"
        F["HexSuite Include"]
        G["IDA SDK Include"]
        H["Hex-Rays SDK Include"]
        I["linux-pe Include"]
    end
    
    subgraph "Library Linking Strategy"
        J["Platform Detection"]
        K["Library Path Resolution"]
        L["Static/Dynamic Linking"]
        M["RPATH Configuration"]
    end
    
    A --> B
    A --> C
    B --> D
    C --> E
    
    D --> G
    E --> H
    
    G --> J
    H --> J
    F --> J
    I --> J
    
    J --> K
    K --> L
    K --> M
```

**SDK Integration Architecture**

Sources: [CMakeLists.txt:7-22](), [CMakeLists.txt:50-119]()

## Compiler Configuration and Build Flags

The build system applies specific compiler configurations to ensure compatibility with IDA Pro's plugin architecture and suppress warnings from third-party headers.

### Compiler Settings Matrix

| Platform | Compiler | Standard | Runtime | Warnings | Optimization |
|----------|----------|----------|---------|----------|--------------|
| Windows | MSVC v143 | C++Latest | MultiThreaded | Disabled (/W0) | Whole Program |
| Linux | GCC | C++20 | Default | Disabled (-w) | Release |
| macOS | Clang | C++20 | Default | Disabled (-w) | Release |

### Visual Studio Specific Configuration

The Visual Studio project uses advanced optimization settings and specific calling conventions required for IDA Pro plugin compatibility:

```mermaid
graph LR
    subgraph "MSVC Configuration"
        A["LanguageStandard stdcpplatest"]
        B["RuntimeLibrary MultiThreaded"]
        C["CallingConvention StdCall"]
        D["BufferSecurityCheck false"]
        E["FloatingPointModel Fast"]
    end
    
    subgraph "Linker Settings"
        F["SubSystem Windows"]
        G["EnableCOMDATFolding true"]
        H["OptimizeReferences true"]
        I["EnableUAC false"]
    end
    
    subgraph "Post-Build Actions"
        J["Copy to IDA_PATH"]
        K["Plugin Auto-Install"]
    end
    
    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
    
    F --> G
    G --> H
    H --> I
    
    I --> J
    J --> K
```

**Visual Studio Build Configuration**

Sources: [NtRays.vcxproj:42-71]()

## Project Structure and Source Organization

The project maintains a clean separation between core plugin logic, NT-specific functionality, and external dependencies through a well-defined source structure.

### Source File Organization

```mermaid
graph TB
    subgraph "Core Implementation"
        A["plugin.cpp"]
        B["nt_syscalls.cpp"]
        C["nt_syscalls.hpp"]
        D["nt_syscalls.inc"]
    end
    
    subgraph "External Dependencies"
        E["HexSuite/"]
        F["linux-pe/"]
    end
    
    subgraph "Build Configuration"
        G["CMakeLists.txt"]
        H["NtRays.vcxproj"]
        I["NtRays.sln"]
    end
    
    subgraph "Generated Artifacts"
        J["NtRays64.dll/so/dylib"]
        K["Release/ Directory"]
        L["Plugin Installation"]
    end
    
    A --> J
    B --> J
    C --> A
    C --> B
    D --> B
    
    E --> A
    F --> B
    
    G --> J
    H --> J
    
    J --> K
    K --> L
```

**Project File Dependencies**

Sources: [CMakeLists.txt:24-28](), [NtRays.vcxproj:73-87]()

## Build Outputs and Deployment

The build system produces platform-specific shared libraries with consistent naming conventions and handles automatic deployment to IDA Pro's plugin directory on Windows systems.

### Output File Naming Convention

- **Windows**: `NtRays64.dll`
- **Linux**: `NtRays64.so`  
- **macOS**: `NtRays64.dylib`

The CMake configuration handles platform-specific suffix assignment automatically, while the Visual Studio project includes post-build steps for automatic plugin installation.

Sources: [CMakeLists.txt:33-48](), [NtRays.vcxproj:69-71]()

---

# Page: Cross-Platform Build with CMake

# Cross-Platform Build with CMake

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)

</details>



## Purpose and Scope

This document covers the CMake build system configuration for NtRays, which enables cross-platform compilation of the plugin for Windows, Linux, and macOS. The build system handles platform-specific library linking, SDK integration, and output file generation for different operating systems and architectures.

For information about the Visual Studio-specific build configuration, see [Visual Studio Development Environment](#4.2). For details about external dependencies integration, see [Project Dependencies](#4.3).

## Prerequisites and SDK Requirements

The CMake configuration requires two essential SDK components that must be properly configured before building:

### Required SDKs

| SDK Component | Environment Variable | Validation File | Purpose |
|---------------|---------------------|-----------------|---------|
| IDA SDK | `IDA_SDK_DIR` | `ida.hpp` | Core IDA Pro integration |
| Hex-Rays SDK | `HEXRAYS_SDK_DIR` | `hexrays.hpp` | Microcode processing capabilities |

The build system validates these paths at configuration time through explicit file existence checks [CMakeLists.txt:8-14]().

### SDK Validation Process

```mermaid
flowchart TD
    A["cmake_minimum_required"] --> B["SDK Path Validation"]
    B --> C{"Check IDA_SDK_DIR/include/ida.hpp"}
    C -->|"Exists"| D{"Check HEXRAYS_SDK_DIR/include/hexrays.hpp"}
    C -->|"Missing"| E["FATAL_ERROR: IDA SDK not found"]
    D -->|"Exists"| F["Continue Build Configuration"]
    D -->|"Missing"| G["FATAL_ERROR: Hexrays SDK not found"]
    E --> H["Build Termination"]
    G --> H
    F --> I["Include Directory Setup"]
```

Sources: [CMakeLists.txt:7-14]()

## Build Configuration Overview

The CMake configuration establishes a shared library target named `NtRays` with specific compiler and output requirements:

### Core Build Settings

- **C++ Standard**: C++20 with strict requirement [CMakeLists.txt:4-5]()
- **Target Type**: Shared library (`add_library(NtRays SHARED)`) [CMakeLists.txt:31]()
- **Output Name**: `NtRays64` regardless of platform [CMakeLists.txt:35]()
- **Source Files**: `plugin.cpp` and `nt_syscalls.cpp` [CMakeLists.txt:25-28]()

### Include Directory Configuration

The build system configures include paths for all required dependencies:

```mermaid
graph TD
    A["CMAKE_SOURCE_DIR"] --> B["Include Directory Setup"]
    B --> C["HexSuite"]
    B --> D["IDA_SDK_DIR/include"]
    B --> E["HEXRAYS_SDK_DIR/include"]
    B --> F["linux-pe/includes"]
    
    G["Source Files"] --> H["plugin.cpp"]
    G --> I["nt_syscalls.cpp"]
    
    C --> J["NtRays Target"]
    D --> J
    E --> J
    F --> J
    H --> J
    I --> J
```

Sources: [CMakeLists.txt:16-28]()

## Platform-Specific Configuration

The CMake configuration handles three primary platforms with distinct library suffixes and linking requirements:

### Output File Naming Strategy

| Platform | Condition | Suffix | Final Output |
|----------|-----------|--------|--------------|
| Windows | `WIN32` | `.dll` | `NtRays64.dll` |
| Linux | `UNIX && !APPLE` | `.so` | `NtRays64.so` |
| macOS | `APPLE` | `.dylib` | `NtRays64.dylib` |

The configuration removes default library prefixes and applies platform-specific suffixes [CMakeLists.txt:34-48]().

### Platform Detection Logic

```mermaid
flowchart TD
    A["Platform Detection"] --> B{"UNIX?"}
    B -->|"Yes"| C{"APPLE?"}
    B -->|"No"| D{"WIN32?"}
    
    C -->|"Yes"| E["macOS Configuration"]
    C -->|"No"| F["Linux Configuration"]
    D -->|"Yes"| G["Windows Configuration"]
    
    E --> H["Set SUFFIX .dylib"]
    F --> I["Set SUFFIX .so"]
    G --> J["Set SUFFIX .dll"]
    
    H --> K["Configure macOS Linking"]
    I --> L["Configure Linux Linking"]
    J --> M["Configure Windows Linking"]
```

Sources: [CMakeLists.txt:37-48]()

## Library Linking Strategy

The build system implements platform-specific library linking with architecture-aware configuration for macOS:

### Windows Linking Configuration

For MSVC builds, the system links against IDA SDK libraries in the Windows-specific directory:
- `ida.lib` from `x64_win_vc_64` directory
- `pro.lib` from `x64_win_vc_64_s` directory

[CMakeLists.txt:114-119]()

### Linux Linking Configuration

Linux builds link directly against shared objects and static archives:
- `libida64.so` from `x64_linux_gcc_64` directory  
- `pro.a` static archive from the same directory

[CMakeLists.txt:107-113]()

### macOS Architecture-Specific Linking

macOS configuration handles both ARM64 and x86_64 architectures with distinct library paths and rpath settings:

```mermaid
graph TD
    A["macOS Detection"] --> B{"CMAKE_SYSTEM_PROCESSOR"}
    B -->|"arm64"| C["ARM64 Configuration"]
    B -->|"x86_64"| D["x86_64 Configuration"]
    
    C --> E["Link Directory: arm64_mac_clang_64"]
    D --> F["Link Directory: x64_mac_clang_64"]
    
    E --> G["Link Libraries: ida, idalib"]
    F --> H["Link Libraries: ida, idalib"]
    
    G --> I["Configure RPATH Settings"]
    H --> I
    
    I --> J["INSTALL_NAME_DIR: @rpath"]
    I --> K["BUILD_WITH_INSTALL_RPATH: TRUE"]
    I --> L["MACOSX_RPATH: TRUE"]
```

Sources: [CMakeLists.txt:51-102]()

### RPATH Configuration for macOS

The macOS configuration includes sophisticated runtime path settings to ensure proper library resolution:

- **Install Name Directory**: `@rpath` for relocatable binaries [CMakeLists.txt:68,93]()
- **Runtime Paths**: Both `@executable_path` and SDK-specific paths [CMakeLists.txt:74-75,99-100]()
- **Build-time RPATH**: Enabled for development builds [CMakeLists.txt:69,94]()

## Cross-Platform Considerations

### Warning Suppression Strategy

The build system universally suppresses compiler warnings across all platforms to handle SDK compatibility issues:

| Platform | Compiler | Warning Suppression | Runtime Library |
|----------|----------|-------------------|-----------------|
| MSVC | Microsoft Visual C++ | `/W0` | Static (`/MT`) |
| GCC/Clang | Unix-based | `-w` | Default |

The Windows configuration additionally forces static runtime linking by replacing `/MD` with `/MT` [CMakeLists.txt:123]().

### Compiler Flag Management

```mermaid
flowchart LR
    A["Compiler Detection"] --> B{"MSVC?"}
    B -->|"Yes"| C["Apply MSVC Flags"]
    B -->|"No"| D["Apply Unix Flags"]
    
    C --> E["Warning Suppression: /W0"]
    C --> F["Runtime Library: /MT"]
    
    D --> G["Warning Suppression: -w"]
    
    E --> H["Target Configuration"]
    F --> H
    G --> H
```

Sources: [CMakeLists.txt:121-127]()

The comprehensive cross-platform approach ensures consistent builds across development environments while accommodating platform-specific requirements for IDA Pro plugin deployment.

Sources: [CMakeLists.txt:1-127]()

---

# Page: Visual Studio Development Environment

# Visual Studio Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NtRays.sln](NtRays.sln)
- [NtRays.vcxproj](NtRays.vcxproj)
- [NtRays.vcxproj.filters](NtRays.vcxproj.filters)
- [NtRays.vcxproj.user](NtRays.vcxproj.user)

</details>



This document covers the Visual Studio project structure and configuration for NtRays development on Windows. It explains the solution organization, project settings, build configuration, and development workflow specific to the Visual Studio environment.

For cross-platform build configuration using CMake, see [Cross-Platform Build with CMake](#4.1). For information about external dependencies, see [Project Dependencies](#4.3).

## Solution Structure

The NtRays Visual Studio solution consists of a main project and its dependency project organized in a hierarchical structure.

```mermaid
graph TD
    A[NtRays.sln] --> B["NtRays.vcxproj"]
    A --> C["HexSuite.vcxproj"]
    B --> D["NtRays.vcxproj.filters"]
    B --> E["NtRays.vcxproj.user"]
    B --> F["linux-pe/linuxpe.vcxitems"]
    
    B --> G["plugin.cpp"]
    B --> H["nt_syscalls.cpp"]
    B --> I["nt_syscalls.hpp"]
    B --> J["nt_syscalls.inc"]
    
    C --> K["HexSuite dependency"]
    F --> L["linux-pe shared items"]
```

The solution file [NtRays.sln:6-9]() defines two projects: the main NtRays plugin and the HexSuite dependency. The main project references HexSuite as a project dependency and includes linux-pe as shared items.

**Sources:** NtRays.sln, NtRays.vcxproj, NtRays.vcxproj.filters

## Project Configuration

The Visual Studio project is configured specifically for IDA Pro plugin development with the following key settings:

| Setting | Value | Purpose |
|---------|-------|---------|
| **Configuration** | Release only | Optimized builds for distribution |
| **Platform** | x64 | 64-bit IDA Pro support |
| **Project Type** | DynamicLibrary | IDA plugin DLL |
| **Platform Toolset** | v143 | Visual Studio 2022 |
| **Windows SDK** | 10.0 | Modern Windows development |
| **Target Name** | NtRays64 | Indicates 64-bit architecture |

The project uses [NtRays.vcxproj:17-23]() to configure the build as a DynamicLibrary with release optimizations and Unicode character set support.

**Sources:** NtRays.vcxproj

## Build Settings and Compiler Configuration

The project uses specific compiler and linker settings optimized for IDA Pro plugin development:

### Compiler Settings

```mermaid
graph LR
    A["Compiler Settings"] --> B["Language Standard"]
    A --> C["Runtime Library"]
    A --> D["Security Settings"]
    A --> E["Optimization"]
    
    B --> F["stdcpplatest"]
    C --> G["MultiThreaded"]
    D --> H["SDLCheck: false"]
    D --> I["BufferSecurityCheck: false"]
    E --> J["FunctionLevelLinking: true"]
    E --> K["IntrinsicFunctions: true"]
    E --> L["FloatingPointModel: Fast"]
```

Key compiler configurations from [NtRays.vcxproj:43-58]():

- **Language Standard**: `stdcpplatest` for modern C++ features
- **Runtime Library**: `MultiThreaded` for static linking
- **Calling Convention**: `StdCall` for Windows API compatibility
- **Security Checks**: Disabled for performance
- **Optimization**: Aggressive optimization enabled

### Linker Settings

The linker configuration [NtRays.vcxproj:59-71]() includes:

- **Subsystem**: Windows DLL
- **Optimization**: COMDAT folding and reference optimization enabled
- **Debug Information**: Generated for debugging support
- **UAC**: Disabled for plugin compatibility

**Sources:** NtRays.vcxproj

## Dependencies and Project References

The Visual Studio project manages dependencies through multiple mechanisms:

```mermaid
graph TD
    A["NtRays Project"] --> B["Project References"]
    A --> C["Shared Items"]
    A --> D["External Dependencies"]
    
    B --> E["HexSuite.vcxproj"]
    C --> F["linux-pe/linuxpe.vcxitems"]
    D --> G["IDA SDK"]
    D --> H["Hex-Rays SDK"]
    
    E --> I["Binary utilities"]
    F --> J["PE file parsing"]
    G --> K["IDA_PATH environment"]
    H --> L["Decompiler integration"]
```

The project references are defined in [NtRays.vcxproj:78-81]() where HexSuite is included as a project dependency with GUID `{e1d60697-eccb-4e4a-8261-14aefce5c94e}`.

The linux-pe dependency is integrated as shared items [NtRays.vcxproj:28]() using the `linuxpe.vcxitems` file.

**Sources:** NtRays.vcxproj, NtRays.sln

## File Organization and Filters

The project uses Visual Studio filters to organize source files logically:

| File Type | Files | Purpose |
|-----------|-------|---------|
| **Source Files** | `plugin.cpp`, `nt_syscalls.cpp` | Main implementation |
| **Header Files** | `nt_syscalls.hpp` | API definitions |
| **Resource Files** | `nt_syscalls.inc` | Static data definitions |

The filter configuration is defined in [NtRays.vcxproj.filters:3-12]() and provides a clean organization within Visual Studio's Solution Explorer.

**Sources:** NtRays.vcxproj.filters, NtRays.vcxproj

## Development Setup Requirements

### Environment Variables

The project requires specific environment variables for successful builds:

- **`IDA_PATH`**: Path to IDA Pro installation directory
- **`IDA_SDK_DIR`**: Path to IDA Pro SDK
- **`HEXRAYS_SDK_DIR`**: Path to Hex-Rays SDK

### Post-Build Integration

The project includes automated plugin deployment through a post-build event [NtRays.vcxproj:70]():

```
copy "$(TargetPath)" "$(IDA_PATH)plugins\$(TargetName)$(TargetExt)"
```

This automatically copies the built `NtRays64.dll` to the IDA Pro plugins directory for immediate testing.

**Sources:** NtRays.vcxproj

## Build Process Flow

The complete build process follows this sequence:

```mermaid
sequenceDiagram
    participant VS as "Visual Studio"
    participant HSProject as "HexSuite Project"
    participant LinuxPE as "linux-pe Items"
    participant NtRays as "NtRays Project"
    participant IDA as "IDA Pro Directory"
    
    VS->>HSProject: "Build HexSuite dependency"
    HSProject->>VS: "Return library"
    VS->>LinuxPE: "Compile shared items"
    LinuxPE->>VS: "Return object files"
    VS->>NtRays: "Build main project"
    NtRays->>VS: "Generate NtRays64.dll"
    VS->>IDA: "Copy plugin to IDA_PATH/plugins"
```

The build process ensures dependencies are built first, then compiles the main plugin, and finally deploys it to the IDA Pro installation directory.

**Sources:** NtRays.vcxproj, NtRays.sln

## Visual Studio Version Compatibility

The project is configured for Visual Studio 2022 with the following compatibility settings:

- **Solution Format**: Version 12.00 [NtRays.sln:2]()
- **Visual Studio Version**: 17.1.31911.260 [NtRays.sln:4]()
- **Minimum Version**: 10.0.40219.1 [NtRays.sln:5]()
- **Platform Toolset**: v143 [NtRays.vcxproj:20]()

The project can be opened in Visual Studio 2022 or later versions with backward compatibility for the v143 toolset.

**Sources:** NtRays.sln, NtRays.vcxproj

---

# Page: Project Dependencies

# Project Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)

</details>



This document covers the external dependencies used by the NtRays plugin, focusing on the Git submodules and their integration into the build system. This includes the HexSuite and linux-pe libraries that provide essential binary analysis and PE file parsing capabilities.

For information about the build system configuration that manages these dependencies, see [Cross-Platform Build with CMake](#4.1) and [Visual Studio Development Environment](#4.2).

## Dependency Overview

NtRays relies on two primary external dependencies managed as Git submodules, both developed by the same author. These libraries provide foundational utilities for binary analysis and Windows PE file processing that are essential for the plugin's NT kernel decompilation capabilities.

| Dependency | Repository | Purpose | Integration Method |
|------------|------------|---------|-------------------|
| HexSuite | https://github.com/can1357/HexSuite.git | Binary analysis utilities | Git submodule |
| linux-pe | https://github.com/can1357/linux-pe.git | Cross-platform PE file parsing | Git submodule |

## Git Submodule Configuration

### Dependency Architecture

```mermaid
graph TB
    subgraph "NtRays Plugin Repository"
        A[".gitmodules"]
        B["plugin.cpp<br/>Main Plugin Logic"]
        C["nt_syscalls.cpp<br/>PE Analysis"]
    end
    
    subgraph "HexSuite Submodule"
        D["HexSuite/<br/>Binary Utilities"]
        E["HexSuite Headers"]
        F["HexSuite Libraries"]
    end
    
    subgraph "linux-pe Submodule"
        G["linux-pe/<br/>PE Parser"]
        H["PE Headers"]
        I["PE Libraries"]
    end
    
    subgraph "Build Integration"
        J["CMakeLists.txt"]
        K["NtRays.vcxproj"]
    end
    
    A --> D
    A --> G
    B --> E
    B --> F
    C --> H
    C --> I
    D --> J
    G --> J
    D --> K
    G --> K
```

Sources: [.gitmodules:1-6]()

The Git submodule configuration defines two external dependencies that are automatically managed as part of the repository structure. Each submodule is checked out to a specific directory within the project.

### Submodule Definitions

```mermaid
graph LR
    subgraph "Git Submodule Structure"
        A[".gitmodules"]
        B["HexSuite submodule<br/>path: HexSuite<br/>url: github.com/can1357/HexSuite.git"]
        C["linux-pe submodule<br/>path: linux-pe<br/>url: github.com/can1357/linux-pe.git"]
    end
    
    A --> B
    A --> C
    
    subgraph "Local File System"
        D["HexSuite/ directory"]
        E["linux-pe/ directory"]
    end
    
    B --> D
    C --> E
```

Sources: [.gitmodules:1-6]()

## HexSuite Dependency

HexSuite provides binary analysis utilities that support the core functionality of the NtRays plugin. This library offers low-level binary manipulation and analysis capabilities required for microcode processing and instruction lifting.

### Integration Points

The HexSuite dependency is integrated through the submodule located at the `HexSuite` path within the repository. This library provides foundational utilities that the main plugin logic relies upon for binary analysis operations.

### Repository Details

- **Repository URL**: `https://github.com/can1357/HexSuite.git`
- **Local Path**: `HexSuite/`
- **Author**: can1357 (same as NtRays)
- **Purpose**: Binary analysis utilities and low-level operations

Sources: [.gitmodules:1-3]()

## linux-pe Dependency

The linux-pe library provides cross-platform PE (Portable Executable) file parsing capabilities, essential for analyzing Windows binaries on different operating systems. This dependency is particularly important for the NT system call extraction functionality.

### PE File Analysis Integration

```mermaid
graph TD
    subgraph "linux-pe Usage Flow"
        A["nt_syscalls.cpp<br/>PE Analysis Logic"]
        B["linux-pe Library<br/>Cross-platform PE Parser"]
        C["Windows PE Files<br/>ntdll.dll, win32u.dll"]
        D["System Call Extraction<br/>Export Table Analysis"]
        E["Runtime Syscall Maps<br/>ID to API Mapping"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    A --> E
```

Sources: [.gitmodules:4-6]()

### Repository Details

- **Repository URL**: `https://github.com/can1357/linux-pe.git`
- **Local Path**: `linux-pe/`
- **Author**: can1357 (same as NtRays)
- **Purpose**: Cross-platform PE file parsing and analysis

The linux-pe dependency enables NtRays to analyze Windows PE files on non-Windows platforms, supporting the plugin's cross-platform compatibility goals while maintaining full functionality for NT kernel analysis.

## Dependency Management Workflow

### Submodule Initialization

When cloning the NtRays repository, developers must initialize and update the submodules to ensure all dependencies are available:

```bash
git submodule init
git submodule update
```

Or alternatively, clone with submodules included:

```bash
git clone --recursive https://github.com/can1357/NtRays
```

### Build System Integration

Both dependencies are integrated into the build system through the CMake configuration and Visual Studio project files. The build system automatically includes the necessary headers and libraries from both submodules during compilation.

The submodule approach ensures that:
- Specific versions of dependencies are locked to ensure reproducible builds
- Dependencies are automatically available when the repository is cloned
- Updates to dependencies can be managed through Git submodule updates
- Cross-platform compatibility is maintained across all build environments

Sources: [.gitmodules:1-6]()

---

# Page: Development Workflow and Configuration

# Development Workflow and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This page covers the development workflow configuration for the NtRays project, including Git settings, licensing requirements, development environment setup, and project maintenance practices. For information about the actual build systems and SDK configuration, see [Cross-Platform Build with CMake](#4.1) and [Visual Studio Development Environment](#4.2). For dependency management details, see [Project Dependencies](#4.3).

## Git Workflow Configuration

NtRays uses a standard Git workflow with specific configuration files that manage repository behavior and file handling. The project maintains clean separation between source code, build artifacts, and development environment files.

### Repository Structure and Ignored Files

The `.gitignore` file defines the standard exclusion patterns for the repository:

| Directory/Pattern | Purpose |
|-------------------|---------|
| `.vs/` | Visual Studio IDE configuration files |
| `.vscode/` | Visual Studio Code workspace settings |
| `build/` | CMake build output directory |
| `Release/` | Visual Studio release build artifacts |

### File Attribute Configuration

The project uses Git attributes to classify certain generated files appropriately. The `.gitattributes` configuration marks include files as vendor-generated content:

```
*.inc linguist-vendored
```

This classification ensures that generated `.inc` files (such as `nt_syscalls.inc`) are not counted in repository language statistics, since they are auto-generated from other sources.

**Git Workflow Diagram**

```mermaid
graph TD
    subgraph "Source Control"
        A[".git/"] --> B["Repository Root"]
        C[".gitignore"] --> D["Excluded Files"]
        E[".gitattributes"] --> F["File Classification"]
    end
    
    subgraph "Tracked Files"
        G["Source Code (.cpp/.hpp)"]
        H["Build Scripts (CMakeLists.txt)"]
        I["Project Files (.vcxproj/.sln)"]
        J["Static Data (.inc)"]
        K["Documentation"]
    end
    
    subgraph "Ignored Files"
        L[".vs/ (VS Settings)"]
        M[".vscode/ (VSCode)"]
        N["build/ (CMake Output)"]
        O["Release/ (Build Artifacts)"]
    end
    
    B --> G
    B --> H
    B --> I
    B --> J
    B --> K
    
    D --> L
    D --> M
    D --> N
    D --> O
    
    E --> J
```

Sources: [.gitignore:1-5](), [.gitattributes:1-2]()

## Development Environment Setup

The project supports multiple development environments through standardized configuration exclusions. This allows developers to use their preferred IDE while maintaining consistent repository state.

### Supported Development Environments

| Environment | Configuration Directory | Build Integration |
|-------------|------------------------|-------------------|
| Visual Studio | `.vs/` | Native MSBuild support |
| Visual Studio Code | `.vscode/` | CMake extension support |
| Command Line | `build/` | Direct CMake usage |

### Build Output Management

The development workflow separates build outputs into designated directories that are excluded from version control:

**Build Directory Structure**

```mermaid
graph TD
    subgraph "Project Root"
        A["NtRays/"]
    end
    
    subgraph "Source Files (Tracked)"
        B["plugin.cpp"]
        C["nt_syscalls.cpp"]
        D["CMakeLists.txt"]
        E["NtRays.vcxproj"]
    end
    
    subgraph "Build Outputs (Ignored)"
        F["build/"]
        G["Release/"]
        H[".vs/"]
        I[".vscode/"]
    end
    
    subgraph "Build Artifacts"
        J["NtRays64.dll"]
        K["NtRays64.so"]
        L["NtRays64.dylib"]
        M["Object Files"]
        N["IDE Metadata"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    A --> F
    A --> G
    A --> H
    A --> I
    
    F --> J
    F --> K
    F --> L
    G --> J
    F --> M
    H --> N
    I --> N
```

Sources: [.gitignore:2-5]()

## Licensing and Legal Framework

NtRays is distributed under the BSD 3-Clause License, which defines the legal framework for development, modification, and distribution of the software.

### License Requirements

The BSD 3-Clause License imposes the following requirements on developers and users:

| Requirement | Application | Compliance Method |
|-------------|-------------|-------------------|
| Copyright Notice | Source distributions | Retain LICENSE file |
| Copyright Notice | Binary distributions | Include in documentation |
| Disclaimer | All distributions | Include full license text |
| Attribution Restriction | Product promotion | No endorsement without permission |

### Copyright Information

The project is copyrighted to Can Bölük (2021) and includes standard BSD 3-Clause liability disclaimers and warranty exclusions. All contributors must ensure their modifications comply with the license terms.

### Distribution Compliance

When distributing NtRays or derived works, developers must:

1. Include the full license text for source distributions
2. Reproduce copyright notice and disclaimer for binary distributions  
3. Avoid using contributor names for product endorsement
4. Maintain the same license terms for redistributions

Sources: [LICENSE:1-30]()

## Project Maintenance Workflow

The project maintenance workflow integrates version control practices with build system management and dependency updates.

### Standard Development Cycle

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "Git Repository"
    participant Build as "Build System"
    participant Test as "Testing"
    
    Dev->>Git: "Clone repository"
    Git->>Dev: "Source code + submodules"
    Dev->>Build: "Configure environment"
    Build->>Dev: "Build artifacts in build/"
    Dev->>Dev: "Make changes"
    Dev->>Build: "Rebuild project" 
    Build->>Test: "Generate plugin binaries"
    Test->>Dev: "Validation results"
    Dev->>Git: "Commit changes"
    Git->>Git: "Track source, ignore build/"
```

### File Management Practices

The development workflow maintains separation between different file categories:

| File Category | Location | Version Control | Purpose |
|---------------|----------|-----------------|---------|
| Source Code | Root directory | Tracked | Implementation files |
| Build Scripts | Root directory | Tracked | Build configuration |
| Generated Code | `build/` directory | Ignored | Compilation artifacts |
| IDE Settings | `.vs/`, `.vscode/` | Ignored | Development environment |
| Documentation | Root directory | Tracked | Project documentation |

### Maintenance Tasks

Regular maintenance tasks include:

1. **Submodule Updates**: Updating HexSuite and linux-pe dependencies
2. **Build Cleanup**: Removing stale build artifacts from ignored directories
3. **License Compliance**: Ensuring new files include appropriate copyright notices
4. **Documentation Updates**: Maintaining wiki pages and inline documentation

Sources: [.gitignore:1-5](), [.gitattributes:1-2](), [LICENSE:1-30]()
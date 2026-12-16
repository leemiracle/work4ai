<!-- source: DeepWiki mcp.deepwiki.com · repo can1357/NtRays · page 1 Overview · fetched 2026-11-16 -->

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


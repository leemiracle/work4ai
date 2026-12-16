<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/libpeconv · page 3 Tools and Applications · fetched 2026-11-16 -->

# Tools and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe_unmapper/README.md](pe_unmapper/README.md)
- [run_pe/main.cpp](run_pe/main.cpp)
- [run_pe/patch_ntdll.cpp](run_pe/patch_ntdll.cpp)
- [run_pe/patch_ntdll.h](run_pe/patch_ntdll.h)
- [run_pe/run_pe.cpp](run_pe/run_pe.cpp)

</details>



This document covers the standalone applications built using libpeconv that demonstrate practical implementations of PE file manipulation techniques. These tools provide real-world examples of process injection, PE format conversion, and advanced Windows system interactions.

For information about the core library components that these tools are built upon, see [Core Library Architecture](#2).

## Overview

The libpeconv repository includes two primary applications that showcase the library's capabilities:

| Tool | Purpose | Status |
|------|---------|--------|
| `run_pe` | PE injection tool for loading executables into target processes | Active |
| `pe_unmapper` | PE alignment converter between raw and virtual formats | Moved to separate repository |

These applications serve as both practical utilities and reference implementations for advanced PE manipulation scenarios.

## RunPE Injection Tool

The `run_pe` application implements a sophisticated PE injection system that can load arbitrary executables into target processes while maintaining compatibility and handling modern Windows security features.

### Core Architecture

```mermaid
graph TB
    subgraph "Command Line Interface"
        A[main.cpp] --> B["_tmain()"]
        B --> C["OS Version Detection"]
        C --> D["Command Line Parsing"]
    end
    
    subgraph "Process Injection Engine"
        E[run_pe.cpp] --> F["run_pe()"]
        F --> G["create_suspended_process()"]
        F --> H["is_target_compatibile()"]
        F --> I["_run_pe()"]
        I --> J["redirect_to_payload()"]
    end
    
    subgraph "Memory Operations"
        K["VirtualAllocEx()"] --> L["WriteProcessMemory()"]
        L --> M["update_remote_entry_point()"]
        M --> N["get_remote_peb_addr()"]
    end
    
    subgraph "NTDLL Patching System"
        O[patch_ntdll.cpp] --> P["patch_NtManageHotPatch32()"]
        O --> Q["patch_NtManageHotPatch64()"]
        O --> R["patch_ZwQueryVirtualMemory()"]
    end
    
    subgraph "libpeconv Integration"
        S["load_pe_module()"] --> T["relocate_module()"]
        T --> U["update_image_base()"]
        U --> V["is64bit()"]
        V --> W["get_subsystem()"]
    end
    
    D --> F
    G --> I
    H --> I
    J --> K
    K --> O
    I --> S
    
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#ccf,stroke:#333,stroke-width:2px
    style O fill:#fcf,stroke:#333,stroke-width:2px
```

Sources: [run_pe/main.cpp:36-71](), [run_pe/run_pe.cpp:272-331](), [run_pe/patch_ntdll.cpp:1-189]()

### Process Injection Workflow

The injection process follows a carefully orchestrated sequence to ensure proper payload execution:

```mermaid
flowchart TD
    subgraph "Phase 1: Preparation"
        A1["load_pe_module()"] --> A2["Architecture Check"]
        A2 --> A3["is_target_compatibile()"]
        A3 --> A4["create_suspended_process()"]
    end
    
    subgraph "Phase 2: Memory Allocation"
        B1["VirtualAllocEx()"] --> B2["relocate_module()"]
        B2 --> B3["update_image_base()"]
        B3 --> B4["WriteProcessMemory()"]
    end
    
    subgraph "Phase 3: Process State Modification"
        C1["get_remote_peb_addr()"] --> C2["update_remote_entry_point()"]
        C2 --> C3["PEB ImageBase Update"]
    end
    
    subgraph "Phase 4: Security Bypass"
        D1["OS Version Check"] --> D2["g_PatchRequired"]
        D2 --> D3["patch_NtManageHotPatch64()"]
        D3 --> D4["patch_ZwQueryVirtualMemory()"]
    end
    
    subgraph "Phase 5: Execution"
        E1["ResumeThread()"] --> E2["Payload Execution"]
    end
    
    A4 --> B1
    B4 --> C1
    C3 --> D1
    D4 --> E1
    
    style C2 fill:#f9f,stroke:#333,stroke-width:2px
    style D3 fill:#fcf,stroke:#333,stroke-width:2px
```

Sources: [run_pe/run_pe.cpp:199-241](), [run_pe/run_pe.cpp:165-197](), [run_pe/main.cpp:40-43]()

### NTDLL Patching System

Modern Windows versions (Windows 11 24H2 and later) require runtime patching of NTDLL functions to bypass security mechanisms:

| Function | Architecture | Purpose |
|----------|-------------|---------|
| `NtManageHotPatch` | 32-bit/64-bit | Prevents hot patching detection |
| `ZwQueryVirtualMemory` | 64-bit only | Bypasses memory information queries |

The patching system implements architecture-specific assembly patches:

```mermaid
graph LR
    subgraph "32-bit Patching"
        A1["patch_NtManageHotPatch32()"] --> A2["mov eax, C00000BB"]
        A2 --> A3["ret 10h"]
    end
    
    subgraph "64-bit Patching"
        B1["patch_NtManageHotPatch64()"] --> B2["mov eax, C00000BB"]
        B2 --> B3["ret"]
        B4["patch_ZwQueryVirtualMemory()"] --> B5["Trampoline Creation"]
        B5 --> B6["Memory Protection Checks"]
    end
    
    subgraph "Patch Verification"
        C1["ReadProcessMemory()"] --> C2["Syscall Stub Validation"]
        C2 --> C3["WriteProcessMemory()"]
        C3 --> C4["VirtualProtectEx()"]
    end
    
    A1 --> C1
    B1 --> C1
    B4 --> C1
    
    style B4 fill:#fcf,stroke:#333,stroke-width:2px
    style C2 fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [run_pe/patch_ntdll.cpp:4-42](), [run_pe/patch_ntdll.cpp:44-91](), [run_pe/patch_ntdll.cpp:93-189]()

### Architecture Compatibility System

The tool includes comprehensive architecture and subsystem compatibility checking:

```mermaid
graph TB
    subgraph "Payload Analysis"
        A["load_pe_module()"] --> B["get_nt_hdr_architecture()"]
        B --> C["is64bit()"]
        C --> D["get_subsystem()"]
    end
    
    subgraph "Target Analysis"
        E["load_pe_module()"] --> F["is64bit()"]
        F --> G["get_subsystem()"]
    end
    
    subgraph "Compatibility Matrix"
        H["Architecture Match"] --> I["Subsystem Compatibility"]
        I --> J["IMAGE_SUBSYSTEM_WINDOWS_GUI"]
        I --> K["Subsystem Match Required"]
    end
    
    D --> H
    G --> H
    H --> L["is_target_compatibile()"]
    
    style L fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#ccf,stroke:#333,stroke-width:2px
```

Sources: [run_pe/run_pe.cpp:243-270](), [run_pe/run_pe.cpp:283-294]()

## PE Unmapper Tool

The `pe_unmapper` application was originally part of libpeconv but has been moved to a dedicated repository for specialized PE format conversion operations.

### Tool Migration

| Original Location | Current Location |
|-------------------|------------------|
| `pe_unmapper/` directory | https://github.com/hasherezade/pe_unmapper |
| Integrated build | Standalone repository |

The tool specializes in converting between PE file alignments:
- Raw alignment (file-based layout)
- Virtual alignment (memory-based layout)

Sources: [pe_unmapper/README.md:1-6]()

## Integration with libpeconv Core

These applications demonstrate extensive integration with libpeconv's core functionality:

```mermaid
graph TB
    subgraph "Application Layer"
        A["run_pe"] --> B["pe_unmapper"]
    end
    
    subgraph "libpeconv Core Functions"
        C["load_pe_module()"] --> D["relocate_module()"]
        D --> E["update_image_base()"]
        E --> F["is64bit()"]
        F --> G["get_subsystem()"]
        G --> H["get_entry_point_rva()"]
        H --> I["free_pe_buffer()"]
    end
    
    subgraph "System Integration"
        J["CreateProcess()"] --> K["VirtualAllocEx()"]
        K --> L["WriteProcessMemory()"]
        L --> M["GetThreadContext()"]
        M --> N["SetThreadContext()"]
    end
    
    A --> C
    A --> J
    B --> C
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style J fill:#fcf,stroke:#333,stroke-width:2px
```

Sources: [run_pe/run_pe.cpp:277-281](), [run_pe/run_pe.cpp:213-218](), [run_pe/run_pe.cpp:88-104]()

The tools serve as practical examples of how to leverage libpeconv's capabilities for real-world PE manipulation scenarios, including process injection, format conversion, and advanced Windows security feature bypassing.

---


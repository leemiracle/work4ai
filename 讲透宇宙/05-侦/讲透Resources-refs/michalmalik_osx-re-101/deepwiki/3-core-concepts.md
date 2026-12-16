<!-- source: DeepWiki mcp.deepwiki.com · repo michalmalik/osx-re-101 · page 3 Core Concepts · fetched 2026-11-16 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page covers the fundamental concepts essential for understanding macOS and iOS reverse engineering, focusing on the Mach-O executable format and application execution mechanisms. These concepts form the foundation for all reverse engineering activities on Apple platforms.

For security-focused analysis techniques, see [Security Research](#4). For advanced kernel-level concepts, see [Advanced Topics](#5). For practical application of these concepts, see [Research and Tutorials](#6).

## Overview

Core concepts in macOS/iOS reverse engineering center around understanding how binaries are structured and executed. The primary focus areas include:

- **Mach-O Binary Format**: Apple's native executable format used across macOS and iOS
- **Application Execution Flow**: How the system loads and executes applications
- **System Interface Concepts**: Key system components that interact with user applications

### Core Concept Relationships

```mermaid
graph TD
    A["mach_header"] --> B["load_commands"]
    B --> C["LC_SEGMENT_64"]
    B --> D["LC_DYLD_INFO"]
    B --> E["LC_MAIN"]
    
    C --> F["__TEXT_segment"]
    C --> G["__DATA_segment"]
    C --> H["__LINKEDIT_segment"]
    
    F --> I["__text_section"]
    F --> J["__cstring_section"]
    
    G --> K["__data_section"]
    G --> L["__bss_section"]
    
    E --> M["entry_point"]
    M --> N["dyld_start"]
    N --> O["main_function"]
    
    D --> P["dynamic_linker"]
    P --> Q["symbol_resolution"]
    
    style A fill:#f9f9f9
    style M fill:#f9f9f9
    style P fill:#f9f9f9
```

Sources: [README.md:16-21](), [README.md:24-32]()

## Mach-O Binary Format Fundamentals

The Mach-O (Mach Object) format serves as the foundation for all executable files, dynamic libraries, and kernel extensions on Apple platforms. Understanding this format is crucial for any reverse engineering work.

### Mach-O Structure Components

| Component | Purpose | Key Structures |
|-----------|---------|----------------|
| **Mach Header** | Identifies file type and architecture | `mach_header`, `mach_header_64` |
| **Load Commands** | Describe file contents and loading requirements | `load_command`, `segment_command_64` |
| **Segments** | Memory regions with specific access permissions | `__TEXT`, `__DATA`, `__LINKEDIT` |
| **Sections** | Subdivisions of segments containing specific data types | `__text`, `__cstring`, `__data` |

### Binary Format Architecture

```mermaid
graph LR
    subgraph "Universal_Binary"
        A["fat_header"] --> A1["fat_arch_1"]
        A --> A2["fat_arch_2"]
        A1 --> B1["mach_header_x86_64"]
        A2 --> B2["mach_header_arm64"]
    end
    
    subgraph "Mach-O_Structure"
        B1 --> C["load_commands"]
        C --> D["LC_SEGMENT_64__TEXT"]
        C --> E["LC_SEGMENT_64__DATA"]
        C --> F["LC_DYLD_INFO_ONLY"]
        C --> G["LC_MAIN"]
        
        D --> H["__text_section"]
        D --> I["__const_section"]
        E --> J["__data_section"]
        E --> K["__bss_section"]
    end
    
    subgraph "Dynamic_Linking"
        F --> L["binding_info"]
        F --> M["export_trie"]
        L --> N["dyld_stub_binder"]
        M --> O["exported_symbols"]
    end
    
    style A fill:#f9f9f9
    style B1 fill:#f9f9f9
    style F fill:#f9f9f9
```

Sources: [README.md:18](), [README.md:24-25](), [README.md:29-33]()

## macOS Application Execution Flow

Application execution on macOS follows a well-defined sequence involving multiple system components, from initial loading through dynamic linking to main function execution.

### Execution Process Components

The execution flow involves several key system components:

- **kernel**: Handles initial process creation and memory management
- **dyld**: Dynamic linker responsible for loading dependencies
- **libSystem**: Core system library providing runtime environment
- **main**: Application entry point after system initialization

### Application Launch Sequence

```mermaid
sequenceDiagram
    participant K as "kernel"
    participant D as "dyld"
    participant L as "libSystem"
    participant A as "Application"
    
    K->>K: "exec_mach_imgact()"
    K->>K: "parse_mach_header()"
    K->>K: "map_segments_to_memory()"
    K->>D: "transfer_control_to_dyld()"
    
    D->>D: "_dyld_start()"
    D->>D: "load_shared_libraries()"
    D->>D: "bind_symbols()"
    D->>D: "run_initializers()"
    
    D->>L: "libSystem_initializer()"
    L->>L: "pthread_init()"
    L->>L: "malloc_init()"
    
    D->>A: "call_main_function()"
    A->>A: "main(argc, argv)"
```

Sources: [README.md:26](), [README.md:35]()

## System Interface Concepts

Understanding how applications interface with the macOS system is essential for reverse engineering analysis. Key interfaces include system calls, ABI conventions, and dynamic linking mechanisms.

### System Call Interface

macOS applications interact with the kernel through BSD system calls and Mach system calls:

| Interface Type | Purpose | Key Components |
|----------------|---------|----------------|
| **BSD System Calls** | POSIX-compatible system services | `syscall()`, `syscalls.master` |
| **Mach System Calls** | Low-level kernel services | `mach_msg()`, `task_for_pid()` |
| **ABI Conventions** | Function calling standards | Register usage, stack layout |

### System Interface Architecture

```mermaid
graph TB
    subgraph "User_Space"
        A["Application"] --> B["libSystem"]
        B --> C["syscall_wrapper"]
        B --> D["mach_msg_wrapper"]
    end
    
    subgraph "Kernel_Boundary"
        C --> E["BSD_syscall_table"]
        D --> F["mach_trap_table"]
    end
    
    subgraph "Kernel_Space"
        E --> G["sys_open()"]
        E --> H["sys_read()"]
        E --> I["sys_write()"]
        
        F --> J["mach_msg_trap()"]
        F --> K["task_for_pid_trap()"]
        F --> L["thread_switch_trap()"]
    end
    
    subgraph "Kernel_Subsystems"
        G --> M["VFS_layer"]
        H --> M
        I --> M
        
        J --> N["IPC_subsystem"]
        K --> O["task_management"]
        L --> P["scheduler"]
    end
    
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
```

Sources: [README.md:19-20](), [README.md:17]()

## Binary Analysis Context

These core concepts directly enable various reverse engineering techniques and analysis approaches:

### Analysis Technique Mapping

| Core Concept | Enables Analysis Of | Common Tools |
|--------------|-------------------|--------------|
| **Mach-O Structure** | Binary composition, imports/exports | `otool`, `nm`, Hopper |
| **Execution Flow** | Runtime behavior, control flow | LLDB, DTrace |
| **System Interfaces** | System interaction, API usage | `dtruss`, `fs_usage` |
| **Dynamic Linking** | Library dependencies, symbol resolution | `dyldinfo`, analysis tools |

### Reverse Engineering Application Flow

```mermaid
graph LR
    subgraph "Static_Analysis"
        A["Parse_mach_header"] --> B["Extract_load_commands"]
        B --> C["Analyze_segments"]
        C --> D["Identify_entry_point"]
    end
    
    subgraph "Dynamic_Analysis"
        D --> E["Set_breakpoint_at_main"]
        E --> F["Trace_execution_flow"]
        F --> G["Monitor_system_calls"]
        G --> H["Analyze_runtime_behavior"]
    end
    
    subgraph "Understanding_Context"
        H --> I["Map_to_mach_o_structure"]
        I --> J["Correlate_static_dynamic"]
        J --> K["Identify_analysis_targets"]
    end
    
    style A fill:#f9f9f9
    style E fill:#f9f9f9
    style I fill:#f9f9f9
```

Sources: [README.md:31](), [README.md:57-58](), [README.md:35]()

These fundamental concepts provide the necessary foundation for understanding how macOS applications are structured and executed, enabling effective reverse engineering analysis across various specialized domains covered in subsequent sections of this knowledge base.

---


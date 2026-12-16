# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [flare_emu.py](flare_emu.py)

</details>



This document provides an overview of the flare-emu framework, its purpose as a binary emulation library for malware analysis and reverse engineering, and its high-level architecture and capabilities. For detailed information about specific components, see the Core Framework ([#2](#2)), Analysis Framework Integration ([#3](#3)), Hook System ([#4](#4)), and Testing Framework ([#5](#5)) sections.

## Purpose and Scope

flare-emu is a binary emulation framework that combines the Unicorn CPU emulator engine with binary analysis tools such as IDA Pro, Radare2, and Rizin. It provides a high-level Python interface for emulating code from binaries across multiple architectures, with built-in support for common runtime functions and flexible hooking capabilities.

The framework is designed to handle the complexity of setting up robust emulation environments, allowing analysts to focus on solving code analysis problems rather than emulation infrastructure. It supports x86, x86_64, ARM, and ARM64 architectures across PE, ELF, and Mach-O file formats.

## System Architecture

The following diagram shows the high-level architecture of flare-emu and how its major components interact:

**Core System Architecture**

```mermaid
graph TB
    subgraph "User Interface Layer"
        EH["EmuHelper"]
        APIs["Emulation APIs<br/>emulateRange<br/>iterate<br/>iterateAllPaths<br/>emulateBytes<br/>emulateFrom"]
    end
    
    subgraph "Analysis Framework Layer"
        AH["AnalysisHelper<br/>(Abstract Base)"]
        IDA["IdaProAnalysisHelper"]
        R2["Radare2AnalysisHelper"] 
        RZ["RizinAnalysisHelper"]
    end
    
    subgraph "Emulation Engine Layer"
        UC["Unicorn Engine"]
        HOOKS["Hook System<br/>flare_emu_hooks"]
        MEM["Memory Management"]
    end
    
    subgraph "External Tools"
        IDAP["IDA Pro"]
        RAD["Radare2/r2pipe"]
        RIZ["Rizin/rzpipe"]
    end
    
    EH --> APIs
    EH --> AH
    AH <|-- IDA
    AH <|-- R2
    AH <|-- RZ
    
    IDA --> IDAP
    R2 --> RAD
    RZ --> RIZ
    
    EH --> UC
    EH --> HOOKS
    EH --> MEM
    
    APIs --> UC
```

Sources: [flare_emu.py:1-50](), [flare_emu.py:234-300](), [README.md:1-30]()

## Core Components

The framework consists of several key components that work together to provide emulation capabilities:

**Component Relationship Diagram**

```mermaid
graph TD
    subgraph "flare_emu.py"
        EmuHelper["EmuHelper<br/>Main interface class<br/>Lines 234-2970"]
        AnalysisHelper["AnalysisHelper<br/>Abstract base class<br/>Lines 49-232"]
    end
    
    subgraph "Analysis Framework Implementations"
        IdaProAnalysisHelper["IdaProAnalysisHelper<br/>flare_emu_ida.py"]
        Radare2AnalysisHelper["Radare2AnalysisHelper<br/>flare_emu_radare.py"]
        RizinAnalysisHelper["RizinAnalysisHelper<br/>flare_emu_rizin.py"]
    end
    
    subgraph "Hook Infrastructure"
        flare_emu_hooks["flare_emu_hooks.py<br/>Built-in API hooks"]
        apiHooks["apiHooks dictionary<br/>Lines 1352-1454"]
    end
    
    subgraph "Unicorn Integration"
        uc["Unicorn Engine Instance<br/>self.uc"]
        regs["Register Mappings<br/>self.regs"]
        allocMap["Memory Allocation Map<br/>self.allocMap"]
    end
    
    EmuHelper --> AnalysisHelper
    AnalysisHelper <|-- IdaProAnalysisHelper
    AnalysisHelper <|-- Radare2AnalysisHelper
    AnalysisHelper <|-- RizinAnalysisHelper
    
    EmuHelper --> apiHooks
    apiHooks --> flare_emu_hooks
    
    EmuHelper --> uc
    EmuHelper --> regs
    EmuHelper --> allocMap
```

Sources: [flare_emu.py:234-300](), [flare_emu.py:49-232](), [flare_emu.py:1352-1454]()

## Supported Architectures and File Formats

flare-emu supports multiple processor architectures and file formats through its initialization system:

| Architecture | Bitness | File Formats | Register Mappings |
|--------------|---------|--------------|-------------------|
| x86 | 32-bit | PE, ELF, Mach-O | EAX, EBX, ECX, EDX, etc. |
| x86_64 | 64-bit | PE, ELF, Mach-O | RAX, RBX, RCX, RDX, R8-R15, etc. |
| ARM | 32-bit | PE, ELF, Mach-O | R0-R15, SP, PC, LR |
| ARM64 | 64-bit | PE, ELF, Mach-O | X0-X30, SP, PC, W0-W30 |

The architecture detection and initialization occurs in the `initEmuHelper` method which configures:
- Unicorn engine architecture and mode constants
- Register name mappings to Unicorn register constants
- Calling convention argument register assignments
- Pointer size and struct format strings

Sources: [flare_emu.py:1047-1464]()

## Emulation APIs

flare-emu provides five primary emulation interfaces, each designed for specific use cases:

**Emulation API Overview**

```mermaid
graph LR
    subgraph "EmuHelper APIs"
        emulateRange["emulateRange()<br/>Function/range emulation<br/>Lines 334-365"]
        iterate["iterate()<br/>Targeted path emulation<br/>Lines 404-508"]
        iterateAllPaths["iterateAllPaths()<br/>Complete path coverage<br/>Lines 533-607"]
        emulateBytes["emulateBytes()<br/>Raw shellcode emulation<br/>Lines 612-640"]
        emulateFrom["emulateFrom()<br/>Open-ended emulation<br/>Lines 674-702"]
    end
    
    subgraph "Use Cases"
        function_analysis["Function Analysis"]
        string_decryption["String Decryption"]
        path_exploration["Path Exploration"]
        shellcode_analysis["Shellcode Analysis"]
        dynamic_discovery["Dynamic Code Discovery"]
    end
    
    emulateRange --> function_analysis
    iterate --> string_decryption
    iterateAllPaths --> path_exploration
    emulateBytes --> shellcode_analysis
    emulateFrom --> dynamic_discovery
```

Sources: [flare_emu.py:334-365](), [flare_emu.py:404-508](), [flare_emu.py:533-607](), [flare_emu.py:612-640](), [flare_emu.py:674-702]()

### Key API Features

Each emulation API supports common parameters for customization:

- **Hook Functions**: `instructionHook`, `callHook`, `memAccessHook` for monitoring execution
- **Context Setup**: `registers` and `stack` dictionaries for initial state configuration  
- **API Emulation**: `hookApis` flag enables built-in runtime function emulation
- **Control Flow**: `skipCalls` and `strict` flags control call handling and branch validation
- **User Data**: `hookData` dictionary for persistent user-defined data across hooks

## Analysis Framework Integration

flare-emu integrates with multiple binary analysis frameworks through the `AnalysisHelper` abstract base class. This provides a unified interface regardless of the underlying analysis tool:

**Analysis Framework Abstraction**

```mermaid
graph TB
    subgraph "Abstract Interface"
        ah_methods["AnalysisHelper Methods<br/>getFuncStart()<br/>getFuncEnd()<br/>getBytes()<br/>getDisasmLine()<br/>getSegments()<br/>etc."]
    end
    
    subgraph "IDA Pro Implementation"
        ida_impl["IdaProAnalysisHelper<br/>Uses IDA APIs directly<br/>idaapi, idc modules"]
    end
    
    subgraph "Radare2 Implementation"  
        r2_impl["Radare2AnalysisHelper<br/>Uses r2pipe<br/>JSON command interface"]
    end
    
    subgraph "Rizin Implementation"
        rz_impl["RizinAnalysisHelper<br/>Uses rzpipe<br/>JSON command interface"]
    end
    
    ah_methods --> ida_impl
    ah_methods --> r2_impl  
    ah_methods --> rz_impl
```

Sources: [flare_emu.py:49-232](), [README.md:20-30]()

The framework automatically detects which analysis tool to use based on the constructor parameters:
- No `samplePath`: Uses IDA Pro integration
- `samplePath` provided: Uses Radare2 integration  
- `samplePath` + `isRizin=True`: Uses Rizin integration

This abstraction allows the same emulation scripts to work across different analysis environments with minimal modifications.

---

# Page: Core Framework

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flare_emu.py](flare_emu.py)

</details>



This section documents the core flare-emu framework contained in the main `flare_emu.py` module. It covers the primary classes `EmuHelper` and `AnalysisHelper`, their architecture, and how they provide the foundational emulation capabilities. For information about specific analysis framework integrations, see [Analysis Framework Integration](#3). For details about the hook system, see [Hook System](#4).

## Architecture Overview

The core framework consists of two primary classes that work together to provide binary emulation capabilities: the abstract `AnalysisHelper` class that defines the interface for binary analysis operations, and the `EmuHelper` class that orchestrates emulation using the Unicorn engine.

```mermaid
graph TB
    subgraph "Core Classes"
        EH["EmuHelper<br/>Main Interface"]
        AH["AnalysisHelper<br/>Abstract Base"]
    end
    
    subgraph "External Dependencies"
        UC["Unicorn Engine"]
        IDA["IDA Pro"]
        R2["Radare2"]
        RZ["Rizin"]
    end
    
    subgraph "Framework Implementations"
        IDA_AH["IdaProAnalysisHelper"]
        R2_AH["Radare2AnalysisHelper"] 
        RZ_AH["RizinAnalysisHelper"]
    end
    
    EH --> AH
    EH --> UC
    AH <|-- IDA_AH
    AH <|-- R2_AH
    AH <|-- RZ_AH
    IDA_AH --> IDA
    R2_AH --> R2
    RZ_AH --> RZ
```

**Core Framework Class Relationships**

The `EmuHelper` class serves as the primary interface, containing an instance of an `AnalysisHelper` implementation that provides binary analysis capabilities specific to the underlying analysis framework being used.

**Sources:** [flare_emu.py:49-232](), [flare_emu.py:234-2211]()

## Core Classes

### AnalysisHelper Abstract Base Class

The `AnalysisHelper` class defines the interface that analysis framework adapters must implement to provide binary analysis capabilities to the emulation engine.

| Method Category | Key Methods | Purpose |
|----------------|-------------|---------|
| Function Analysis | `getFuncStart`, `getFuncEnd`, `getFuncName` | Retrieve function boundaries and names |
| Instruction Analysis | `getMnem`, `getOperand`, `getInsnSize` | Analyze individual instructions |
| Memory Layout | `getSegments`, `getSections`, `getMinimumAddr`, `getMaximumAddr` | Access binary memory layout information |
| Control Flow | `getFlowChart`, `getBlockByAddr`, `getXrefsTo` | Analyze program control flow |
| Architecture | `getArch`, `getBitness`, `getFileType` | Determine target architecture details |

The abstract interface includes operand type constants defined for cross-framework compatibility:

```mermaid
graph LR
    AH["AnalysisHelper"]
    AH --> o_reg["o_reg = 1<br/>Register operand"]
    AH --> o_mem["o_mem = 2<br/>Memory operand"] 
    AH --> o_phrase["o_phrase = 3<br/>Memory phrase"]
    AH --> o_displ["o_displ = 4<br/>Displacement"]
    AH --> o_imm["o_imm = 5<br/>Immediate value"]
    AH --> o_far["o_far = 6<br/>Far reference"]
    AH --> o_near["o_near = 7<br/>Near reference"]
```

**AnalysisHelper Operand Type Constants**

**Sources:** [flare_emu.py:49-58](), [flare_emu.py:59-232]()

### EmuHelper Main Interface Class

The `EmuHelper` class provides the primary interface for binary emulation operations. It initializes the appropriate analysis framework adapter, configures the Unicorn emulation engine, and provides high-level emulation APIs.

#### Initialization and Framework Detection

The constructor automatically detects and initializes the appropriate analysis framework:

```mermaid
graph TD
    INIT["EmuHelper.__init__"]
    INIT --> CHECK_RIZIN{isRizin parameter?}
    CHECK_RIZIN -->|Yes| RIZIN["Import flare_emu_rizin<br/>Create RizinAnalysisHelper"]
    CHECK_RIZIN -->|No| CHECK_PATH{samplePath provided?}
    CHECK_PATH -->|Yes| RADARE["Import flare_emu_radare<br/>Create Radare2AnalysisHelper"]
    CHECK_PATH -->|No| IDA["Import flare_emu_ida<br/>Create IdaProAnalysisHelper"]
    
    RIZIN --> INIT_EMU["initEmuHelper()"]
    RADARE --> INIT_EMU
    IDA --> INIT_EMU
    INIT_EMU --> RELOAD["reloadBinary()"]
```

**EmuHelper Initialization Flow**

**Sources:** [flare_emu.py:235-301]()

#### Architecture-Specific Initialization

The `initEmuHelper` method configures architecture-specific settings including register mappings, calling conventions, and API hooks:

| Architecture | Supported Modes | Register Mappings | File Types |
|-------------|----------------|-------------------|------------|
| X86 | 32-bit, 64-bit | EAX/RAX, ESP/RSP, etc. | PE, ELF, MACHO |
| ARM | 32-bit (ARM/Thumb) | R0-R15, SP, LR, PC | PE, ELF, MACHO |
| ARM64 | 64-bit | X0-X30, SP, PC, W0-W30 | PE, ELF, MACHO |

**Sources:** [flare_emu.py:1047-1464]()

## Emulation APIs

The `EmuHelper` class provides several emulation methods for different use cases:

```mermaid
graph LR
    subgraph "Emulation APIs"
        ER["emulateRange<br/>Address range emulation"]
        IT["iterate<br/>Target-guided emulation"]
        IAP["iterateAllPaths<br/>Complete path exploration"]
        EB["emulateBytes<br/>Raw bytecode emulation"]
        EF["emulateFrom<br/>Continuous emulation"]
        ES["emulateSelection<br/>IDA selection emulation"]
    end
    
    subgraph "Core Hook Functions"
        ERC["_emulateRangeCodeHook"]
        EBC["_emulateBytesCodeHook"] 
        GH["_guidedHook"]
    end
    
    ER --> ERC
    IT --> GH
    IAP --> GH
    EB --> EBC
    EF --> ERC
    ES --> ER
```

**Emulation API Methods and Their Hook Functions**

### Primary Emulation Methods

- **`emulateRange`**: Emulates code between specified start and end addresses with configurable hooks and parameters
- **`iterate`**: Finds and emulates paths to specific target addresses using depth-first search  
- **`iterateAllPaths`**: Discovers and emulates all possible paths through a function
- **`emulateBytes`**: Emulates raw bytecode without requiring analysis framework integration
- **`emulateFrom`**: Provides continuous emulation from a starting address with stop conditions

**Sources:** [flare_emu.py:334-365](), [flare_emu.py:404-509](), [flare_emu.py:533-607](), [flare_emu.py:612-640](), [flare_emu.py:674-702]()

## Memory Management

The framework provides comprehensive memory management capabilities for the emulation environment:

```mermaid
graph TB
    subgraph "Memory Operations"
        ALLOC["allocEmuMem<br/>Allocate emulator memory"]
        WRITE["writeEmuMem<br/>Write data to memory"]
        READ["getEmuBytes/String<br/>Read from memory"]
        LOAD["loadBytes<br/>Load and write bytes"]
    end
    
    subgraph "Memory Layout"
        BASE["baseAddr<br/>Binary base address"]
        STACK["stack<br/>Stack region"]
        HEAP["allocMap<br/>Heap allocations"]
    end
    
    subgraph "Memory Utilities"
        VALID["isValidEmuPtr<br/>Pointer validation"]
        REGION["getEmuMemRegion<br/>Region lookup"]
        ALIGN["pageAlign/pageAlignUp<br/>Address alignment"]
    end
    
    ALLOC --> HEAP
    WRITE --> BASE
    READ --> BASE
    LOAD --> ALLOC
    LOAD --> WRITE
```

**Memory Management System Components**

Key memory management methods include:

- **`allocEmuMem`**: Allocates page-aligned memory regions in the emulation environment
- **`writeEmuMem`**: Writes byte data to specified memory addresses
- **`getEmuBytes`/`getEmuString`**: Reads raw bytes or null-terminated strings from memory
- **`reloadBinary`**: Reloads the binary segments into emulator memory
- **`resetEmulatorMemory`**: Unmaps all allocated memory regions

**Sources:** [flare_emu.py:704-712](), [flare_emu.py:1485-1496](), [flare_emu.py:1499-1527](), [flare_emu.py:1530-1574]()

## Hook System Integration

The core framework integrates with the hook system through built-in API hooks and user-defined hook capabilities:

```mermaid
graph TD
    subgraph "Hook Types"
        API["apiHooks<br/>Built-in API emulation"]
        CODE["Code Hooks<br/>Instruction-level"]
        MEM["Memory Hooks<br/>Read/Write access"]
        CALL["Call Hooks<br/>Function calls"]
    end
    
    subgraph "Hook Management"
        ADD["addApiHook<br/>Register new hooks"]
        RESET["resetEmuHooks<br/>Clear hook handlers"]
        HANDLE["_handleApiHooks<br/>Process API calls"]
    end
    
    subgraph "Built-in APIs"
        MALLOC["malloc/HeapAlloc"]
        STRING["strcpy/strlen"]
        MEMORY["memcpy/memset"]
        CONVERT["MultiByteToWideChar"]
    end
    
    API --> MALLOC
    API --> STRING  
    API --> MEMORY
    API --> CONVERT
    ADD --> API
    HANDLE --> API
```

**Hook System Architecture Integration**

The framework initializes built-in API hooks for common runtime functions during `initEmuHelper`, covering memory allocation, string operations, and character conversion functions.

**Sources:** [flare_emu.py:1352-1453](), [flare_emu.py:1465-1482](), [flare_emu.py:1716-1727]()

## Constants and Configuration

The framework defines several important constants and configuration values:

| Constant | Value | Purpose |
|----------|--------|---------|
| `PAGESIZE` | 0x1000 | Memory page size for allocations |
| `MAX_ALLOC_SIZE` | 10MB | Maximum single allocation size |
| `MAXCODEPATHS` | 20 | Default maximum paths to explore |
| `MAXNODESEARCH` | 100000 | Maximum nodes in path search |

Architecture-specific NOP instruction bytes are defined for patching invalid instructions during emulation.

**Sources:** [flare_emu.py:33-41]()

---

# Page: EmuHelper Class

# EmuHelper Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flare_emu.py](flare_emu.py)

</details>



## Purpose and Scope

The `EmuHelper` class serves as the primary interface for binary emulation operations in the flare-emu framework. It orchestrates emulation activities by bridging analysis frameworks (IDA Pro, Radare2, Rizin) with the Unicorn Engine emulation backend. This class provides high-level emulation APIs, manages memory allocation, handles architecture-specific configuration, and integrates with the API hook system.

For information about the abstract base class that provides framework abstraction, see [AnalysisHelper Framework](#2.2). For details about specific emulation methods, see [Emulation APIs](#2.3). For memory allocation and management utilities, see [Memory Management](#2.4).

## Class Architecture and Initialization

The `EmuHelper` class follows a composition pattern, integrating multiple subsystems to provide comprehensive emulation capabilities. The constructor automatically detects and initializes the appropriate analysis framework based on the execution environment and parameters.

```mermaid
graph TB
    subgraph "EmuHelper Class Structure"
        EH["EmuHelper"]
        UC["self.uc<br/>(Unicorn Engine)"]
        AH["self.analysisHelper<br/>(Framework Adapter)"]
        HOOKS["self.apiHooks<br/>(Dict of Hook Functions)"]
        REGS["self.regs<br/>(Register Mapping)"]
        ALLOC["self.allocMap<br/>(Memory Allocations)"]
    end
    
    subgraph "Analysis Framework Adapters"
        IDA["IdaProAnalysisHelper"]
        R2["Radare2AnalysisHelper"]  
        RZ["RizinAnalysisHelper"]
    end
    
    subgraph "Emulation Engine"
        UE["Unicorn Engine<br/>(uc.Uc)"]
    end
    
    subgraph "Hook Functions"
        BUILT["Built-in API Hooks<br/>(flare_emu_hooks)"]
        CUSTOM["Custom User Hooks"]
    end
    
    EH --> UC
    EH --> AH
    EH --> HOOKS
    EH --> REGS
    EH --> ALLOC
    
    AH --> IDA
    AH --> R2
    AH --> RZ
    
    UC --> UE
    HOOKS --> BUILT
    HOOKS --> CUSTOM
```

### Framework Detection and Selection

The constructor implements automatic framework detection logic that determines the appropriate analysis framework adapter based on execution context and provided parameters.

```mermaid
flowchart TD
    START["EmuHelper.__init__()"]
    CHECK_RIZIN{"isRizin=True?"}
    CHECK_SAMPLE{"samplePath provided?"}
    IDA_ENV{"Running in IDA Pro?"}
    
    RIZIN["Load RizinAnalysisHelper<br/>Import flare_emu_rizin"]
    RADARE["Load Radare2AnalysisHelper<br/>Import flare_emu_radare"]
    IDA["Load IdaProAnalysisHelper<br/>Import flare_emu_ida"]
    
    INIT["Call initEmuHelper()"]
    CLONE{"emuHelper provided?"}
    CLONE_MEM["Clone existing memory<br/>_cloneEmuMem()"]
    RELOAD["Load binary segments<br/>reloadBinary()"]
    
    END["Initialization Complete"]
    
    START --> CHECK_RIZIN
    CHECK_RIZIN -->|Yes| RIZIN
    CHECK_RIZIN -->|No| CHECK_SAMPLE
    CHECK_SAMPLE -->|Yes| RADARE
    CHECK_SAMPLE -->|No| IDA_ENV
    IDA_ENV -->|Yes| IDA
    
    RIZIN --> INIT
    RADARE --> INIT
    IDA --> INIT
    
    INIT --> CLONE
    CLONE -->|Yes| CLONE_MEM
    CLONE -->|No| RELOAD
    CLONE_MEM --> END
    RELOAD --> END
```

Sources: [flare_emu.py:235-301]()

### Architecture and Mode Configuration

The `initEmuHelper` method configures architecture-specific settings including register mappings, calling conventions, and file format handling. It supports x86 (32/64-bit), ARM (32-bit), and ARM64 architectures.

```mermaid
graph LR
    subgraph "Architecture Detection"
        ARCH["analysisHelper.getArch()"]
        BITS["analysisHelper.getBitness()"]
        FILE["analysisHelper.getFileType()"]
    end
    
    subgraph "X86 Configuration"
        X86_32["32-bit Mode<br/>UC_MODE_32"]
        X86_64["64-bit Mode<br/>UC_MODE_64"]
        X86_REGS["Register Mapping<br/>EAX, EBX, ECX..."]
    end
    
    subgraph "ARM Configuration"
        ARM_32["32-bit Mode<br/>UC_MODE_ARM"]
        ARM_64["64-bit Mode<br/>ARM64"]
        ARM_REGS["Register Mapping<br/>R0-R15, X0-X30"]
    end
    
    subgraph "Calling Conventions"
        WIN_CC["Windows: RCX,RDX,R8,R9"]
        UNIX_CC["Unix: RDI,RSI,RDX,RCX"]
        ARM_CC["ARM: R0-R3/X0-X7"]
    end
    
    ARCH --> X86_32
    ARCH --> X86_64
    ARCH --> ARM_32
    ARCH --> ARM_64
    
    X86_32 --> X86_REGS
    X86_64 --> X86_REGS
    ARM_32 --> ARM_REGS
    ARM_64 --> ARM_REGS
    
    FILE --> WIN_CC
    FILE --> UNIX_CC
    FILE --> ARM_CC
```

Sources: [flare_emu.py:1047-1464]()

## Core Attributes and State Management

The `EmuHelper` class maintains several critical attributes that manage emulation state and configuration:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `self.uc` | `unicorn.Uc` | Unicorn Engine emulator instance |
| `self.analysisHelper` | `AnalysisHelper` | Framework-specific adapter for binary analysis |
| `self.apiHooks` | `dict` | Mapping of function names to hook implementations |
| `self.regs` | `dict` | Architecture-specific register name to constant mapping |
| `self.allocMap` | `dict` | Tracking of allocated memory regions |
| `self.arch` | `int` | Unicorn architecture constant (UC_ARCH_X86, etc.) |
| `self.mode` | `int` | Unicorn mode constant (UC_MODE_32, UC_MODE_64, etc.) |
| `self.stack` | `int` | Stack pointer base address |
| `self.hookData` | `dict` | User data passed to hook functions |

### Hook Management Attributes

The class maintains several hook handles for managing Unicorn Engine callbacks:

| Hook Handle | Purpose |
|-------------|---------|
| `self.h_codehook` | Main instruction execution hook |
| `self.h_userhook` | User-defined instruction hook |
| `self.h_memaccesshook` | Memory access monitoring hook |
| `self.h_memhook` | Invalid memory access handler |
| `self.h_inthook` | Interrupt handling hook |

Sources: [flare_emu.py:234-254](), [flare_emu.py:1451-1464]()

## Built-in API Hook Integration

The `EmuHelper` class comes pre-configured with an extensive set of API hooks for common runtime functions. These hooks are automatically registered during initialization and can be supplemented with custom hooks.

```mermaid
graph TB
    subgraph "Memory Management Hooks"
        MEM_HOOKS["HeapAlloc, malloc, VirtualAlloc<br/>HeapReAlloc, realloc<br/>LocalAlloc, GlobalAlloc"]
    end
    
    subgraph "String Operation Hooks"
        STR_HOOKS["strcpy, strncpy, strcmp<br/>strlen, strcat, strdup<br/>memcpy, memset, memchr"]
    end
    
    subgraph "Wide Character Hooks"
        WIDE_HOOKS["wcscpy, wcsncpy, wcscmp<br/>wcslen, wcscat, wcsdup<br/>MultiByteToWideChar"]
    end
    
    subgraph "Character Conversion Hooks"
        CONV_HOOKS["mbtowc, mbstowcs<br/>wctomb, wcstombs<br/>WideCharToMultiByte"]
    end
    
    subgraph "System Function Hooks"
        SYS_HOOKS["GetProcessHeap, HeapCreate<br/>ZeroMemory, bzero"]
    end
    
    subgraph "EmuHelper API Hook Registry"
        REGISTRY["self.apiHooks = {}<br/>Dict[str, Callable]"]
    end
    
    MEM_HOOKS --> REGISTRY
    STR_HOOKS --> REGISTRY
    WIDE_HOOKS --> REGISTRY
    CONV_HOOKS --> REGISTRY
    SYS_HOOKS --> REGISTRY
```

The `addApiHook` method allows users to register custom hooks or create aliases for existing hooks:

```python
# Register custom hook function
eh.addApiHook("MyCustomAPI", my_hook_function)

# Create alias for existing hook
eh.addApiHook("MyMalloc", "malloc")
```

Sources: [flare_emu.py:1352-1453](), [flare_emu.py:1465-1482]()

## Utility Methods and State Inspection

The `EmuHelper` class provides numerous utility methods for inspecting and manipulating emulation state:

### Register and Memory Access Methods

| Method | Purpose |
|--------|---------|
| `getRegVal(regName)` | Read register value with subregister support |
| `getEmuState()` | Dump all register values for debugging |
| `getEmuString(addr)` | Read null-terminated string from memory |
| `getEmuWideString(addr)` | Read null-terminated wide string from memory |
| `getEmuBytes(addr, size)` | Read raw bytes from memory |
| `getEmuPtr(va)` | Read pointer value from memory |
| `writeEmuMem(addr, data)` | Write data to emulated memory |
| `writeEmuPtr(va, value)` | Write pointer value to memory |

### Control Flow and Emulation Control Methods

| Method | Purpose |
|--------|---------|
| `skipInstruction(userData)` | Skip current instruction and update PC |
| `changeProgramCounter(userData, newPC)` | Modify program counter |
| `stopEmulation(userData)` | Halt emulation and clean up |
| `isRetInstruction(addr)` | Check if instruction is a function return |
| `resetEmuHooks()` | Remove all registered Unicorn hooks |

Sources: [flare_emu.py:704-812](), [flare_emu.py:818-897](), [flare_emu.py:899-932]()

## Path Discovery and Analysis Support

The `EmuHelper` class includes sophisticated control flow analysis capabilities for discovering execution paths through functions:

```mermaid
graph TD
    subgraph "Path Discovery Methods"
        GP["getPath(targetVA)<br/>Single path to target"]
        GPT["getPathsToTarget(targetVA)<br/>Multiple paths to target"]
        GPS["getPaths(fva)<br/>All paths through function"]
    end
    
    subgraph "Graph Analysis"
        EXPLORE["_explore(start_bb, end_bb)<br/>Build control flow graph"]
        FIND_PATH["_findPathFromGraph()<br/>Single path search"]
        FIND_PATHS["_findPathsFromGraph()<br/>Multiple path search"]
    end
    
    subgraph "Analysis Framework Integration"
        FC["getFlowChart(addr)"]
        BB["getBlockByVA(targetVA)"]
        TB["getTerminatingBBs()"]
    end
    
    GP --> EXPLORE
    GPT --> EXPLORE
    GPS --> EXPLORE
    
    EXPLORE --> FIND_PATH
    EXPLORE --> FIND_PATHS
    
    FIND_PATH --> FC
    FIND_PATHS --> FC
    FC --> BB
    FC --> TB
```

These methods support the advanced emulation capabilities provided by `iterate` and `iterateAllPaths`, enabling guided emulation along specific execution paths.

Sources: [flare_emu.py:937-1044](), [flare_emu.py:2024-2080]()

---

# Page: AnalysisHelper Framework

# AnalysisHelper Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flare_emu.py](flare_emu.py)

</details>



The AnalysisHelper Framework provides an abstraction layer that allows flare-emu to interface with multiple binary analysis frameworks including IDA Pro, Radare2, and Rizin. This framework implements the adapter pattern to normalize differences between analysis tools, enabling the same emulation code to work across different reverse engineering environments.

For information about the main emulation interface, see [EmuHelper Class](#2.1). For details about specific framework implementations, see [Analysis Framework Integration](#3).

## Architecture Overview

The AnalysisHelper Framework follows an abstract base class pattern where `AnalysisHelper` defines a common interface that concrete implementations must provide. The `EmuHelper` class uses this abstraction through composition, allowing it to work with any supported analysis framework without modification.

**Framework Architecture**
```mermaid
graph TD
    EH["EmuHelper"] --> AH["AnalysisHelper"]
    AH <|-- IDA["IdaProAnalysisHelper"]
    AH <|-- R2["Radare2AnalysisHelper"] 
    AH <|-- RZ["RizinAnalysisHelper"]
    
    IDA --> IDAPI["IDA Pro API"]
    R2 --> R2PIPE["r2pipe"]
    RZ --> RZPIPE["rzpipe"]
    
    EH -.-> UC["Unicorn Engine"]
    
    IDAPI --> BIN["Binary File"]
    R2PIPE --> BIN
    RZPIPE --> BIN
```

Sources: [flare_emu.py:49-232](), [flare_emu.py:234-301]()

## Abstract Base Class Design

The `AnalysisHelper` abstract base class defines over 40 methods that provide a unified interface for binary analysis operations. These methods are categorized into several functional areas:

| Category | Methods | Purpose |
|----------|---------|---------|
| Function Analysis | `getFuncStart`, `getFuncEnd`, `getFuncName` | Function boundary detection |
| Instruction Analysis | `getMnem`, `getDisasmLine`, `getInsnSize` | Instruction decoding |
| Memory Layout | `getSegments`, `getSections`, `getBytes` | Binary structure access |
| Control Flow | `getFlowChart`, `getXrefsTo`, `getBlockByAddr` | CFG analysis |
| Architecture Info | `getArch`, `getBitness`, `getFileType` | Platform detection |

**Core Interface Structure**
```mermaid
graph TB
    subgraph "AnalysisHelper Interface"
        FUNC["Function Analysis<br/>getFuncStart()<br/>getFuncEnd()<br/>getFuncName()"]
        INSN["Instruction Analysis<br/>getMnem()<br/>getDisasmLine()<br/>getInsnSize()"]
        MEM["Memory Layout<br/>getSegments()<br/>getSections()<br/>getBytes()"]
        FLOW["Control Flow<br/>getFlowChart()<br/>getXrefsTo()<br/>getBlockByAddr()"]
        ARCH["Architecture Info<br/>getArch()<br/>getBitness()<br/>getFileType()"]
    end
```

Sources: [flare_emu.py:59-232]()

## Framework Detection and Initialization

The `EmuHelper` constructor automatically detects which analysis framework to use based on the initialization parameters and available imports. The detection logic follows this priority order:

1. **Rizin**: When `isRizin=True` parameter is provided
2. **Radare2**: When `samplePath` parameter is provided
3. **IDA Pro**: When running within an IDA Pro environment (default fallback)

**Initialization Flow**
```mermaid
flowchart TD
    START["EmuHelper.__init__()"] --> RIZIN_CHECK{"isRizin parameter?"}
    RIZIN_CHECK -->|Yes| RIZIN_INIT["Import flare_emu_rizin<br/>Create RizinAnalysisHelper"]
    RIZIN_CHECK -->|No| PATH_CHECK{"samplePath provided?"}
    
    PATH_CHECK -->|Yes| R2_INIT["Import flare_emu_radare<br/>Create Radare2AnalysisHelper"]
    PATH_CHECK -->|No| IDA_INIT["Import flare_emu_ida<br/>Create IdaProAnalysisHelper"]
    
    RIZIN_INIT --> SET_FRAMEWORK["analysisHelperFramework = 'Rizin'"]
    R2_INIT --> SET_FRAMEWORK2["analysisHelperFramework = 'Radare2'"]
    IDA_INIT --> SET_FRAMEWORK3["analysisHelperFramework = 'IDA Pro'"]
    
    SET_FRAMEWORK --> INIT_EMU["initEmuHelper()"]
    SET_FRAMEWORK2 --> INIT_EMU
    SET_FRAMEWORK3 --> INIT_EMU
```

Sources: [flare_emu.py:255-296]()

## Integration with EmuHelper

The `EmuHelper` class maintains a reference to its `AnalysisHelper` instance and uses it throughout emulation operations. Key integration points include:

### Binary Loading and Memory Setup
The `reloadBinary()` method uses the AnalysisHelper to map binary segments into emulator memory:

```python
for segVA in self.analysisHelper.getSegments():
    segName = self.analysisHelper.getSegmentName(segVA)
    segBytes = self.analysisHelper.getBytes(segVA, segSize)
```

### Architecture Configuration
The `initEmuHelper()` method queries the AnalysisHelper to configure the Unicorn emulator:

```python
arch = self.analysisHelper.getArch()
bitness = self.analysisHelper.getBitness() 
self.filetype = self.analysisHelper.getFileType()
```

### Runtime Instruction Analysis
During emulation, hooks use the AnalysisHelper to analyze instructions:

```python
dis = self.analysisHelper.getDisasmLine(address)
funcName = self.getCallTargetName(address)
```

Sources: [flare_emu.py:1499-1527](), [flare_emu.py:1047-1050](), [flare_emu.py:1748-1750]()

## Core Interface Methods

### Function Analysis Methods

The AnalysisHelper provides essential function analysis capabilities:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `getFuncStart(addr)` | Get function start address containing addr | Address |
| `getFuncEnd(addr)` | Get function end address containing addr | Address |
| `getFuncName(addr)` | Get name of function containing addr | String |

### Memory and Segment Access

Binary structure access methods allow emulator initialization:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `getSegments()` | Get list of all segments | List[Address] |
| `getSegmentName(addr)` | Get segment name | String |
| `getSegmentStart(addr)` | Get segment start address | Address |
| `getBytes(addr, size)` | Read raw bytes from address | bytes |

### Control Flow Analysis

Path exploration features use these control flow methods:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `getFlowChart(addr)` | Get function control flow graph | FlowChart |
| `getXrefsTo(addr)` | Get cross-references to address | List[Address] |
| `getBlockByAddr(addr, flowchart)` | Get basic block containing address | BasicBlock |

Sources: [flare_emu.py:59-232]()

## Framework-Specific Implementations

Each analysis framework provides its own implementation of the AnalysisHelper interface:

**Implementation Mapping**
```mermaid
graph LR
    subgraph "Framework Files"
        IDA_FILE["flare_emu_ida.py<br/>IdaProAnalysisHelper"]
        R2_FILE["flare_emu_radare.py<br/>Radare2AnalysisHelper"] 
        RZ_FILE["flare_emu_rizin.py<br/>RizinAnalysisHelper"]
    end
    
    subgraph "Native APIs"
        IDA_API["IDA Pro Python API<br/>idaapi, idc"]
        R2_API["r2pipe<br/>JSON Communication"]
        RZ_API["rzpipe<br/>JSON Communication"]
    end
    
    IDA_FILE --> IDA_API
    R2_FILE --> R2_API
    RZ_FILE --> RZ_API
```

### Framework Selection Benefits

The abstraction provides several key benefits:

1. **Code Reusability**: Emulation scripts work across all supported frameworks
2. **Framework Independence**: Users can choose their preferred analysis tool
3. **Consistent Interface**: Same method calls regardless of underlying framework
4. **Easy Extension**: New frameworks can be added by implementing the interface

### Instance Sharing and Performance

The framework supports efficient instance sharing through the `emuHelper` parameter in the constructor, allowing multiple emulation sessions to reuse the same analyzed binary without re-parsing:

```python
# Copy existing AnalysisHelper to save analysis time
if emuHelper is not None:
    self.analysisHelper = emuHelper.analysisHelper
    self.analysisHelper.eh = self
```

Sources: [flare_emu.py:262-264](), [flare_emu.py:278-280]()

---

# Page: Emulation APIs

# Emulation APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [flare_emu.py](flare_emu.py)

</details>



This document covers the five core emulation APIs provided by the `EmuHelper` class in flare-emu. These APIs offer different approaches to code emulation, from simple instruction range execution to complex path exploration and raw shellcode analysis.

For information about the `EmuHelper` class itself, see [EmuHelper Class](#2.1). For details about memory management during emulation, see [Memory Management](#2.4). For hook system documentation, see [Hook System](#4).

## Overview

The flare-emu framework provides five distinct emulation APIs, each designed for specific analysis scenarios:

| API | Purpose | Primary Use Case |
|-----|---------|------------------|
| `emulateRange` | Execute instruction range with defined start/end | Function analysis with known boundaries |
| `iterate` | Force execution to specific targets | Reaching particular code locations regardless of conditions |
| `iterateAllPaths` | Explore all execution paths through a function | Comprehensive function coverage analysis |
| `emulateBytes` | Execute raw bytecode | Shellcode analysis and emulation preparation |
| `emulateFrom` | Execute from start point until stopped | Obfuscated code and undefined function boundaries |

```mermaid
graph TD
    EH["EmuHelper"] --> ER["emulateRange()"]
    EH --> IT["iterate()"]
    EH --> IAP["iterateAllPaths()"]
    EH --> EB["emulateBytes()"]
    EH --> EF["emulateFrom()"]
    EH --> ES["emulateSelection()"]
    
    ER --> UC["Unicorn Engine"]
    IT --> UC
    IAP --> UC
    EB --> UC
    EF --> UC
    ES --> ER
    
    IT --> PATH["Path Discovery"]
    IAP --> PATH
    PATH --> FLOW["Flow Chart Analysis"]
    
    ER --> HOOKS["Hook System"]
    IT --> HOOKS
    IAP --> HOOKS
    EB --> HOOKS
    EF --> HOOKS
```

**Emulation API Architecture Overview**

Sources: [flare_emu.py:334-702]()

## emulateRange API

The `emulateRange` method provides controlled execution of instruction sequences with defined boundaries. It executes from `startAddr` to `endAddr` (exclusive) or until a return instruction within the starting function.

### Method Signature

```python
def emulateRange(self, startAddr, endAddr=None, registers=None, stack=None, 
                instructionHook=None, callHook=None, memAccessHook=None, 
                hookData=None, skipCalls=True, hookApis=True, strict=True, count=0)
```

### Core Functionality

```mermaid
flowchart TD
    START["emulateRange() called"] --> PREP["_prepEmuContext()"]
    PREP --> HOOKS["Install Hooks"]
    HOOKS --> CODEHOOK["_emulateRangeCodeHook"]
    HOOKS --> USERHOOK["instructionHook"]
    HOOKS --> MEMHOOK["memAccessHook"]
    HOOKS --> INVHOOK["_hookMemInvalid"]
    HOOKS --> INTHOOK["_hookInterrupt"]
    
    CODEHOOK --> EXEC["uc.emu_start()"]
    EXEC --> CHECK{"endAddr reached or return?"}
    CHECK -->|Yes| STOP["uc.emu_stop()"]
    CHECK -->|No| CONTINUE["Continue execution"]
    CONTINUE --> EXEC
    STOP --> RETURN["Return Unicorn object"]
```

**emulateRange Execution Flow**

The method initializes the emulation context, installs necessary hooks, and begins execution. The `_emulateRangeCodeHook` monitors each instruction to determine when to stop emulation based on the `endAddr` parameter or function return detection.

### Key Parameters

- **endAddr**: If `None`, emulation stops at function return within the starting function
- **strict**: When `True`, validates branch destinations before execution
- **skipCalls**: When `True`, steps over call instructions with stack adjustment
- **count**: Maximum instruction limit (0 = unlimited)

Sources: [flare_emu.py:334-365](), [flare_emu.py:1731-1798]()

## iterate API

The `iterate` method forces emulation through specific execution paths to reach predetermined target addresses, regardless of conditional branch outcomes.

### Method Signature

```python
def iterate(self, target, targetCallback, preEmuCallback=None, callHook=None, 
           instructionHook=None, hookData=None, resetEmuMem=False, 
           hookApis=True, memAccessHook=None)
```

### Target Resolution

```mermaid
graph TD
    TARGET["target parameter"] --> CHECK{"Type check"}
    CHECK -->|int/long| XREFS["Get cross-references"]
    CHECK -->|list| DIRECT["Direct target list"]
    
    XREFS --> FILTER["Filter valid function calls"]
    FILTER --> PATHS["getPath() for each"]
    DIRECT --> PATHS
    
    PATHS --> INFO["targetInfo dictionary"]
    INFO --> EMULATE["Emulation loop"]
    
    EMULATE --> GUIDED["_guidedHook()"]
    GUIDED --> FORCE["Force execution path"]
    FORCE --> CALLBACK["targetCallback()"]
```

**iterate Target Resolution and Execution**

### Path Discovery Process

The method uses depth-first search to find execution paths from function start to each target:

1. **Function Analysis**: Retrieves flow chart for target's containing function
2. **Path Calculation**: Uses `getPath()` to find route from function start to target
3. **Guided Execution**: `_guidedHook` forces execution along discovered path
4. **Target Callback**: Invokes user callback when target is reached

### Emulation Loop Control

The iterate method maintains a loop that continues until all targets are reached or path discovery fails. Each iteration processes one target, potentially visiting multiple paths to the same target.

Sources: [flare_emu.py:404-508](), [flare_emu.py:938-969](), [flare_emu.py:1929-2002]()

## iterateAllPaths API

The `iterateAllPaths` method discovers and emulates every execution path through a function, providing comprehensive coverage analysis.

### Method Signature

```python
def iterateAllPaths(self, target, targetCallback, preEmuCallback=None, callHook=None,
                   instructionHook=None, hookData=None, resetEmuMem=False, 
                   hookApis=True, memAccessHook=None, maxPaths=MAXCODEPATHS, 
                   maxNodes=MAXNODESEARCH)
```

### Path Discovery Algorithm

```mermaid
graph TD
    START["iterateAllPaths() called"] --> FLOW["getFlowChart(target)"]
    FLOW --> TERM["getTerminatingBBs()"]
    TERM --> PATHS["getPathsToTarget()"]
    
    PATHS --> SEARCH["_findPathsFromGraph()"]
    SEARCH --> LIMITS{"maxPaths/maxNodes limits"}
    LIMITS -->|Within limits| CONTINUE["Continue search"]
    LIMITS -->|Exceeded| STOP["Stop search"]
    
    CONTINUE --> SEARCH
    STOP --> EMULATE["Emulate discovered paths"]
    
    EMULATE --> GUIDED["_guidedHook()"]
    GUIDED --> CALLBACK["targetCallback()"]
```

**iterateAllPaths Path Discovery Process**

### Terminating Basic Blocks

The method identifies all terminating basic blocks in the target function using `getTerminatingBBs()`. These become the targets for path discovery, ensuring complete function coverage.

### Path Limitation

- **maxPaths**: Limits total paths discovered (default: `MAXCODEPATHS = 20`)
- **maxNodes**: Limits basic blocks searched (default: `MAXNODESEARCH = 100000`)

These limits prevent excessive execution time on complex functions with numerous execution paths.

Sources: [flare_emu.py:533-607](), [flare_emu.py:973-1007](), [flare_emu.py:40-41]()

## emulateBytes API

The `emulateBytes` method executes raw bytecode that is not part of the loaded binary, commonly used for shellcode analysis and emulation environment setup.

### Method Signature

```python
def emulateBytes(self, bytes, registers=None, stack=None, baseAddr=0x400000, 
                instructionHook=None, memAccessHook=None, hookData=None)
```

### Execution Process

```mermaid
flowchart TD
    BYTES["Raw bytes input"] --> LOAD["loadBytes(bytes, baseAddr)"]
    LOAD --> MAP["Allocate emulator memory"]
    MAP --> WRITE["Write bytes to memory"]
    WRITE --> CALC["Calculate endAddr"]
    
    CALC --> PREP["_prepEmuContext()"]
    PREP --> HOOKS["Install hooks"]
    HOOKS --> EXEC["uc.emu_start(baseAddr, endAddr)"]
    EXEC --> RETURN["Return Unicorn object"]
```

**emulateBytes Execution Flow**

### Key Characteristics

- **Isolated Execution**: Bytes are not integrated into the analysis framework's binary view
- **Simple Termination**: Execution stops when reaching the end of provided bytes
- **Memory Allocation**: Uses `loadBytes()` to allocate memory and write bytecode
- **Limited Hook Support**: Uses `_emulateBytesCodeHook` for basic execution control

### Common Use Cases

1. **Shellcode Analysis**: Execute standalone shellcode samples
2. **Environment Setup**: Prepare emulation state for main analysis
3. **Code Fragment Testing**: Test isolated instruction sequences

Sources: [flare_emu.py:612-640](), [flare_emu.py:1799-1819](), [flare_emu.py:1530-1533]()

## emulateFrom API

The `emulateFrom` method provides open-ended execution from a starting address, designed for scenarios where function boundaries are unclear or non-existent.

### Method Signature

```python
def emulateFrom(self, startAddr, registers=None, stack=None, instructionHook=None,
               callHook=None, memAccessHook=None, hookData=None, skipCalls=True,
               hookApis=True, strict=True, count=0)
```

### Dynamic Code Discovery

```mermaid
graph TD
    START["emulateFrom() called"] --> CHECK{"strict mode?"}
    CHECK -->|False| DYNAMIC["Dynamic instruction creation"]
    CHECK -->|True| NORMAL["Normal execution"]
    
    DYNAMIC --> MAKEINSN["makeInsn() on encounter"]
    MAKEINSN --> EXEC["Execute instruction"]
    NORMAL --> EXEC
    
    EXEC --> HOOKS["User hooks check"]
    HOOKS --> STOP{"Stop conditions met?"}
    STOP -->|No| CONTINUE["Continue execution"]
    STOP -->|Yes| END["End emulation"]
    
    CONTINUE --> EXEC
```

**emulateFrom Dynamic Execution Flow**

### Termination Conditions

Unlike other APIs, `emulateFrom` continues execution until:
1. **User Hook Stops**: `stopEmulation()` called from hook
2. **Instruction Limit**: `count` parameter reached
3. **Invalid Memory**: Execution reaches unmapped memory
4. **Maximum Address**: Reaches `getMaximumAddr()` boundary

### Dynamic Code Discovery Mode

When `strict=False`, the method enables dynamic instruction creation during emulation. This allows analysis of obfuscated code where instructions are not pre-identified by the disassembler.

**Warning**: Dynamic code discovery mode should be used with caution as it modifies the analysis database during emulation.

Sources: [flare_emu.py:674-702](), [flare_emu.py:1731-1798]()

## emulateSelection API

The `emulateSelection` method provides a convenience wrapper for `emulateRange` specifically designed for IDA Pro integration.

### Method Signature

```python
def emulateSelection(self, registers=None, stack=None, instructionHook=None,
                    callHook=None, memAccessHook=None, hookData=None,
                    skipCalls=True, hookApis=True, count=0)
```

### IDA Pro Integration

```mermaid
graph TD
    SELECTION["emulateSelection() called"] --> READ["idaapi.read_selection()"]
    READ --> CHECK{"Valid selection?"}
    CHECK -->|Yes| EXTRACT["Extract start/end addresses"]
    CHECK -->|No| ERROR["Log error message"]
    
    EXTRACT --> CALL["emulateRange(start, end, ...)"]
    CALL --> RETURN["Return result"]
    ERROR --> RETURN
```

**emulateSelection IDA Pro Integration Flow**

This method automatically extracts the currently selected address range in IDA Pro and passes it to `emulateRange`. It handles both legacy and modern IDA Pro selection APIs for compatibility.

Sources: [flare_emu.py:367-379]()

## Common Hook Parameters

All emulation APIs support a consistent set of hook parameters that provide fine-grained control over the emulation process:

### Hook Function Signatures

| Hook Type | Signature | Purpose |
|-----------|-----------|---------|
| `instructionHook` | `(uc, address, size, userData)` | Called before each instruction |
| `callHook` | `(address, arguments, funcName, userData)` | Called at call instructions |
| `memAccessHook` | `(uc, access, address, size, value, userData)` | Called on memory read/write |

### Common Parameters

- **hookApis**: Enables built-in API function emulation (default: `True`)
- **hookData**: User-defined dictionary merged into `userData`
- **skipCalls**: Skip over call instructions with stack adjustment (default: `True`)
- **resetEmuMem**: Reset emulator memory before each iteration (default: `False`)

Sources: [flare_emu.py:334-702](), [flare_emu_hooks.py]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flare_emu.py](flare_emu.py)

</details>



This document covers flare-emu's comprehensive memory management system for the emulated execution environment. The memory management subsystem handles allocation, mapping, reading, writing, and organization of memory within the Unicorn Engine emulator context.

For information about the core emulation APIs that utilize these memory management functions, see [Emulation APIs](#2.3). For details about the hook system that often interacts with memory operations, see [Hook System](#4).

## Overview

The `EmuHelper` class provides a complete memory management interface that abstracts Unicorn Engine's memory operations while adding intelligent allocation tracking, automatic page alignment, and integration with binary analysis frameworks. The system manages three primary memory regions: binary segments loaded from the target executable, a dynamically allocated stack, and heap allocations created during emulation.

## Memory Allocation APIs

The core memory allocation interface centers around the `allocEmuMem` function, which provides intelligent memory allocation with automatic page alignment and region conflict detection.

```mermaid
graph TD
    allocEmuMem["allocEmuMem()"] --> pageAlignUp["pageAlignUp()"]
    allocEmuMem --> findUnused["_findUnusedMemRegion()"]
    allocEmuMem --> checkOverlap["_regionOverlapsWithExistingRegion()"]
    allocEmuMem --> ucMemMap["uc.mem_map()"]
    
    findUnused --> regionInSeg["_regionInSegment()"]
    findUnused --> checkOverlap
    
    loadBytes["loadBytes()"] --> allocEmuMem
    loadBytes --> writeEmuMem["writeEmuMem()"]
    
    buildStack["_buildStack()"] --> allocEmuMem
    buildStack --> writeEmuMem
```

**Memory Allocation Flow Diagram**

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `allocEmuMem` | Primary allocation interface | `size`, `addr` (optional) |
| `loadBytes` | Allocate and write bytes | `bytes`, `addr` (optional) |
| `writeEmuMem` | Write data to emulator memory | `addr`, `data` |
| `pageAlignUp` | Align size to page boundary | `v` (value to align) |

Sources: [flare_emu.py:1550-1574](), [flare_emu.py:1530-1533](), [flare_emu.py:704-712](), [flare_emu.py:720-723]()

## Memory Access and Reading APIs

The framework provides typed memory access functions that handle different data formats and ensure proper memory validation.

```mermaid
graph LR
    subgraph "Memory Reading APIs"
        getEmuString["getEmuString()"]
        getEmuWideString["getEmuWideString()"]
        getEmuBytes["getEmuBytes()"]
        getEmuPtr["getEmuPtr()"]
    end
    
    subgraph "Memory Writing APIs"
        writeEmuMem["writeEmuMem()"]
        writeEmuPtr["writeEmuPtr()"]
        copyEmuMem["copyEmuMem()"]
    end
    
    subgraph "Validation APIs"
        isValidEmuPtr["isValidEmuPtr()"]
        getEmuMemRegion["getEmuMemRegion()"]
    end
    
    getEmuString --> ucMemRead["uc.mem_read()"]
    getEmuBytes --> ucMemRead
    writeEmuMem --> ucMemWrite["uc.mem_write()"]
    isValidEmuPtr --> ucMemRegions["uc.mem_regions()"]
```

**Memory Access API Architecture**

The string reading functions handle null-termination automatically, while pointer operations use architecture-specific formatting defined by `pack_fmt` and `size_pointer` attributes.

Sources: [flare_emu.py:901-919](), [flare_emu.py:922-927](), [flare_emu.py:1535-1545](), [flare_emu.py:1577-1583]()

## Memory Region Management

The region management system prevents memory conflicts and efficiently allocates non-overlapping memory regions for different purposes.

```mermaid
graph TD
    regionMgmt["Memory Region Management"] --> findUnused["_findUnusedMemRegion()"]
    regionMgmt --> checkOverlap["_regionOverlapsWithExistingRegion()"]
    regionMgmt --> regionInSeg["_regionInSegment()"]
    
    findUnused --> candidate["candidate = 0x10000"]
    findUnused --> maxAddr["maxAddr = pageMask + 0x1000"]
    findUnused --> searchLoop["Search Loop"]
    
    searchLoop --> checkOverlap
    searchLoop --> regionInSeg
    searchLoop --> increment["candidate += 0x1000"]
    
    checkOverlap --> ucMemRegions["uc.mem_regions()"]
    regionInSeg --> getSegments["analysisHelper.getSegments()"]
```

**Memory Region Search Algorithm**

| Constant | Value | Purpose |
|----------|-------|---------|
| `PAGESIZE` | `0x1000` | Standard page size |
| `PAGEALIGNCHECK` | `0xfff` | Page alignment mask |
| `MAX_ALLOC_SIZE` | `10 * 1024 * 1024` | Maximum single allocation |

Sources: [flare_emu.py:2109-2123](), [flare_emu.py:2097-2107](), [flare_emu.py:2082-2095](), [flare_emu.py:33-39]()

## Stack and Heap Management

The memory management system automatically establishes a stack region and tracks heap allocations through the `allocMap` dictionary.

```mermaid
graph TD
    stackMgmt["Stack Management"] --> buildStack["_buildStack()"]
    buildStack --> allocStackMem["allocEmuMem(stackSize)"]
    buildStack --> setStackPtr["stack = baseAddr + stackSize/2"]
    buildStack --> zeroStack["writeEmuMem(zeros)"]
    
    heapMgmt["Heap Management"] --> allocMap["allocMap = {}"]
    heapMgmt --> apiHooks["API Hooks"]
    
    apiHooks --> heapAlloc["HeapAlloc"]
    apiHooks --> malloc["malloc"]
    apiHooks --> virtualAlloc["VirtualAlloc"]
    apiHooks --> localAlloc["LocalAlloc"]
    
    resetMem["resetEmulatorMemory()"] --> unmapAll["Unmap all regions"]
    resetMem --> clearAllocMap["allocMap = {}"]
    
    resetHeapStack["resetEmulatorHeapAndStack()"] --> preserveBase["Preserve baseAddr"]
    resetHeapStack --> buildStack
```

**Stack and Heap Management Architecture**

The stack is positioned in the middle of its allocated region (`stackSize = 0x2000`) to allow for both growth directions. The `allocMap` tracks dynamic allocations made during emulation for proper cleanup and debugging.

Sources: [flare_emu.py:2141-2143](), [flare_emu.py:1485-1488](), [flare_emu.py:1490-1496](), [flare_emu.py:239](), [flare_emu.py:1455]()

## Memory Hooks and Error Handling

The framework provides automatic memory mapping for invalid memory accesses and comprehensive error handling during memory operations.

```mermaid
flowchart TD
    memHook["_hookMemInvalid()"] --> invalidAccess["Invalid Memory Access"]
    invalidAccess --> logError["Log Error Message"]
    invalidAccess --> mapPage["uc.mem_map(address & pageMask, PAGESIZE)"]
    mapPage --> zeroPage["writeEmuMem(zeros)"]
    
    mapPage --> success["Return True"]
    mapPage --> exception["Exception"]
    exception --> skipInsn["skipInstruction()"]
    
    memAccessHook["Memory Access Hook"] --> readHook["UC_HOOK_MEM_READ"]
    memAccessHook --> writeHook["UC_HOOK_MEM_WRITE"]
    memAccessHook --> unmappedHook["UC_HOOK_MEM_*_UNMAPPED"]
    
    unmappedHook --> memHook
```

**Memory Hook and Error Handling Flow**

The `_hookMemInvalid` function automatically maps memory pages when the emulator encounters unmapped memory accesses, enabling more robust emulation of code that performs dynamic memory operations.

Sources: [flare_emu.py:1670-1681](), [flare_emu.py:357-358](), [flare_emu.py:454-455]()

## Binary Loading and Mapping

The binary loading system maps executable segments into emulator memory while preserving the original memory layout and handling different file formats.

```mermaid
graph TD
    reloadBinary["reloadBinary()"] --> resetMem["resetEmulatorMemory()"]
    reloadBinary --> getAddrs["getMinimumAddr/getMaximumAddr"]
    reloadBinary --> calcMemsize["memsize = endAddr - baseAddr"]
    reloadBinary --> mapRegion["uc.mem_map(baseAddr & pageMask, memsize)"]
    
    mapRegion --> loadSegments["Load Segments"]
    loadSegments --> getSegments["analysisHelper.getSegments()"]
    
    getSegments --> segLoop["For each segment"]
    segLoop --> skipPageZero["Skip PAGEZERO (MACHO)"]
    segLoop --> getSegBytes["getBytes(segVA, segSize)"]
    segLoop --> writeSegBytes["writeEmuMem(segVA, segBytes)"]
    segLoop --> padZeros["Pad remaining with zeros"]
    
    loadSegments --> buildStack["_buildStack()"]
    
    cloneMem["_cloneEmuMem()"] --> resetMem
    cloneMem --> mapClone["Map regions from source"]
    cloneMem --> copyRegions["Copy memory content"]
```

**Binary Loading and Memory Cloning Architecture**

The system supports multiple file formats (PE, ELF, MACHO) and handles undefined bytes in segments by padding with zeros. The `_cloneEmuMem` function enables efficient copying of memory state between `EmuHelper` instances.

Sources: [flare_emu.py:1499-1527](), [flare_emu.py:2125-2136](), [flare_emu.py:1509-1526]()

---

# Page: Analysis Framework Integration

# Analysis Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flare_emu_ida.py](flare_emu_ida.py)
- [flare_emu_radare.py](flare_emu_radare.py)
- [flare_emu_rizin.py](flare_emu_rizin.py)

</details>



## Purpose and Scope

The Analysis Framework Integration system provides a unified interface for flare-emu to work with different reverse engineering frameworks. This abstraction layer allows the same emulation code to operate across IDA Pro, Radare2, and Rizin without requiring framework-specific modifications.

For information about the core emulation APIs that use these framework integrations, see [Emulation APIs](#2.3). For details about individual framework implementations, see [IDA Pro Integration](#3.1), [Radare2 Integration](#3.2), and [Rizin Integration](#3.3).

## Architecture Overview

The integration system uses the adapter pattern through the `AnalysisHelper` abstract base class, with concrete implementations for each supported framework.

**Framework Integration Architecture**
```mermaid
graph TB
    subgraph "Core Framework"
        EH["EmuHelper"]
        AH["AnalysisHelper<br/>(Abstract Base)"]
    end
    
    subgraph "Framework Adapters"
        IDA["IdaProAnalysisHelper"]
        R2["Radare2AnalysisHelper"]
        RZ["RizinAnalysisHelper"]
    end
    
    subgraph "External Frameworks"
        IDAPRO["IDA Pro APIs<br/>(idaapi, idc, idautils)"]
        RADARE["Radare2<br/>(r2pipe)"]
        RIZIN["Rizin<br/>(rzpipe)"]
    end
    
    subgraph "Helper Classes"
        R2BB["BasicBlock<br/>(Radare2)"]
        RZBB["BasicBlock<br/>(Rizin)"]
    end
    
    EH --> AH
    AH <|-- IDA
    AH <|-- R2
    AH <|-- RZ
    
    IDA --> IDAPRO
    R2 --> RADARE
    RZ --> RIZIN
    
    R2 --> R2BB
    RZ --> RZBB
```

Sources: [flare_emu_ida.py:10-33](), [flare_emu_radare.py:30-41](), [flare_emu_rizin.py:39-51]()

## Common Interface Methods

All framework adapters implement a standardized set of methods that provide essential reverse engineering functionality:

| Method Category | Key Methods | Purpose |
|-----------------|-------------|---------|
| Function Analysis | `getFuncStart`, `getFuncEnd`, `getFuncName` | Function boundary and naming |
| Instruction Analysis | `getMnem`, `getOperand`, `getOpndType`, `getOpndValue` | Instruction parsing |
| Memory Layout | `getBytes`, `getSegmentName`, `getSectionName` | Memory structure access |
| Control Flow | `getFlowChart`, `getXrefsTo` | Program flow analysis |
| Metadata | `setName`, `setComment`, `normalizeFuncName` | Analysis annotation |

**Method Interface Mapping**
```mermaid
flowchart LR
    subgraph "Common Interface"
        FUNC["Function Methods<br/>getFuncStart()<br/>getFuncEnd()<br/>getFuncName()"]
        INSN["Instruction Methods<br/>getMnem()<br/>getOperand()<br/>getOpndType()"]
        MEM["Memory Methods<br/>getBytes()<br/>getSegmentName()<br/>getSectionName()"]
        FLOW["Control Flow<br/>getFlowChart()<br/>getXrefsTo()"]
    end
    
    subgraph "IDA Implementation"
        IDA_FUNC["idc.get_func_attr()<br/>idc.get_func_name()"]
        IDA_INSN["idc.print_insn_mnem()<br/>idc.print_operand()"]
        IDA_MEM["idc.get_bytes()<br/>idc.get_segm_name()"]
        IDA_FLOW["idaapi.FlowChart()<br/>idautils.XrefsTo()"]
    end
    
    subgraph "R2/Rizin Implementation"
        R2_FUNC["r.cmdj('afij')<br/>cached function info"]
        R2_INSN["cached opcodes<br/>instruction parsing"]
        R2_MEM["r.cmd('p8')<br/>segment cache"]
        R2_FLOW["r.cmdj('afbj')<br/>r.cmdj('axtj')"]
    end
    
    FUNC --> IDA_FUNC
    FUNC --> R2_FUNC
    INSN --> IDA_INSN
    INSN --> R2_INSN
    MEM --> IDA_MEM
    MEM --> R2_MEM
    FLOW --> IDA_FLOW
    FLOW --> R2_FLOW
```

Sources: [flare_emu_ida.py:34-215](), [flare_emu_radare.py:204-555](), [flare_emu_rizin.py:197-599]()

## Framework Initialization

Each framework adapter follows a specific initialization pattern that sets up the connection and performs initial analysis:

**Initialization Flow**
```mermaid
sequenceDiagram
    participant User
    participant EmuHelper
    participant AnalysisHelper
    participant Framework
    
    User->>EmuHelper: Create with framework choice
    EmuHelper->>AnalysisHelper: Instantiate specific helper
    AnalysisHelper->>Framework: Connect via API/pipe
    Framework->>AnalysisHelper: Return binary info
    AnalysisHelper->>AnalysisHelper: Set arch, bitness, filetype
    AnalysisHelper->>Framework: Run initial analysis
    AnalysisHelper->>AnalysisHelper: Initialize cache structures
    AnalysisHelper->>EmuHelper: Ready for emulation
```

| Framework | Connection Method | Initial Analysis | Caching Strategy |
|-----------|------------------|------------------|------------------|
| IDA Pro | Direct API calls | Uses existing analysis | Minimal caching |
| Radare2 | `r2pipe.open()` | `r.cmd("aaa")` | Extensive function/instruction cache |
| Rizin | `rzpipe.open()` | `r.cmd("aaa")` | Similar to Radare2 with updated commands |

Sources: [flare_emu_ida.py:11-33](), [flare_emu_radare.py:31-79](), [flare_emu_rizin.py:41-69]()

## Caching Architecture

Radare2 and Rizin implementations use sophisticated caching systems to minimize pipe overhead, while IDA Pro relies on direct API access:

**Radare2/Rizin Cache Structure**
```mermaid
graph TB
    subgraph "Cache Categories"
        SYM["Symbol Cache<br/>cache['fn']['symbols']<br/>cache['fn']['imports']<br/>cache['fn']['all']"]
        SEG["Segment Cache<br/>cache['segments']<br/>cache['sections']"]
        FUNC["Function Cache<br/>cache['afi'] - function info<br/>cache['afb'] - basic blocks<br/>cache['funcs'] - tracked functions"]
        INSN["Instruction Cache<br/>cache['pd'] - instructions<br/>cache['ao'] - opcodes"]
    end
    
    subgraph "Cache Operations"
        CLEAR["clearCache()<br/>Initialize/reset cache"]
        DEMAND["On-demand Caching<br/>_cacheFunc()<br/>_getFuncInfo()"]
        FILTER["Cache Filtering<br/>Symbol lookup<br/>Address resolution"]
    end
    
    SYM --> FILTER
    SEG --> FILTER
    FUNC --> DEMAND
    INSN --> DEMAND
    CLEAR --> SYM
    CLEAR --> SEG
    CLEAR --> FUNC
    CLEAR --> INSN
```

Sources: [flare_emu_radare.py:173-202](), [flare_emu_radare.py:128-137](), [flare_emu_rizin.py:168-195]()

## Framework-Specific Features

### Name Normalization

Each framework handles function and symbol names differently, requiring normalization:

| Framework | Prefixes Removed | Pattern |
|-----------|------------------|---------|
| IDA Pro | `_[\d]+$` suffix | Simple regex-based |
| Radare2 | `sym.`, `imp.`, `func.`, `fcn.`, `sub.` | Multiple prefix types |
| Rizin | `sym.`, `imp.`, `func.`, `fcn.`, `sub.` | Same as Radare2 |

### Basic Block Representation

Radare2 and Rizin provide custom `BasicBlock` classes to standardize control flow analysis:

```python
# Common BasicBlock interface
class BasicBlock:
    def __init__(self, flowchart, id, addr, size, jump, fail):
        self.start_ea = addr
        self.size = size
        self.end_ea = addr + size
        self.successors = [fail, jump]
```

Sources: [flare_emu_ida.py:211-214](), [flare_emu_radare.py:534-555](), [flare_emu_rizin.py:578-598](), [flare_emu_radare.py:10-28](), [flare_emu_rizin.py:12-36]()

## Integration Patterns

The framework integration enables consistent emulation across different analysis environments through standardized interfaces that abstract framework-specific implementation details while providing optimized access patterns for each platform.

Sources: [flare_emu_ida.py:1-215](), [flare_emu_radare.py:1-555](), [flare_emu_rizin.py:1-599]()

---

# Page: IDA Pro Integration

# IDA Pro Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flare_emu_ida.py](flare_emu_ida.py)

</details>



This document covers the IDA Pro integration layer of flare-emu, specifically the `IdaProAnalysisHelper` class that bridges the core emulation framework with IDA Pro's analysis capabilities. This integration enables flare-emu to leverage IDA Pro's binary analysis features, including function detection, disassembly, cross-references, and metadata extraction.

For information about the core emulation framework, see [Core Framework](#2). For other analysis framework integrations, see [Radare2 Integration](#3.2) and [Rizin Integration](#3.3).

## Overview

The IDA Pro integration is implemented through the `IdaProAnalysisHelper` class, which extends the abstract `AnalysisHelper` base class. This adapter pattern allows flare-emu to work seamlessly with IDA Pro's extensive API while maintaining compatibility with other analysis frameworks.

### Integration Architecture

```mermaid
graph TB
    subgraph "Flare-emu Core"
        EH["EmuHelper"]
        AH["AnalysisHelper<br/>(Abstract Base)"]
    end
    
    subgraph "IDA Pro Integration"
        IPAH["IdaProAnalysisHelper"]
        INIT["__init__<br/>Architecture Detection"]
        FUNC["Function Analysis<br/>getFuncStart, getFuncEnd, getFuncName"]
        MEM["Memory Operations<br/>getBytes, getCString, getWordValue"]
        DISASM["Disassembly<br/>getMnem, getDisasmLine, getOperand"]
        SEG["Segment Analysis<br/>getSegmentName, getSegmentStart, getSegmentEnd"]
        FLOW["Control Flow<br/>getFlowChart, isTerminatingBB"]
    end
    
    subgraph "IDA Pro APIs"
        IDC["idc module<br/>Core Functions"]
        IDAAPI["idaapi module<br/>Advanced APIs"]
        IDAUTILS["idautils module<br/>Utility Functions"]
    end
    
    EH --> AH
    AH <|-- IPAH
    IPAH --> INIT
    IPAH --> FUNC
    IPAH --> MEM
    IPAH --> DISASM
    IPAH --> SEG
    IPAH --> FLOW
    
    FUNC --> IDC
    MEM --> IDC
    DISASM --> IDC
    SEG --> IDC
    INIT --> IDAAPI
    FLOW --> IDAAPI
    FUNC --> IDAUTILS
```

**Sources:** [flare_emu_ida.py:1-215]()

## IdaProAnalysisHelper Class

The `IdaProAnalysisHelper` class serves as the primary interface between flare-emu and IDA Pro. It implements all abstract methods from the `AnalysisHelper` base class, providing concrete implementations that utilize IDA Pro's analysis capabilities.

### Architecture and File Type Detection

During initialization, the class automatically detects the target binary's characteristics using IDA Pro's internal structures:

```mermaid
graph LR
    subgraph "Initialization Process"
        INFO["idaapi.get_inf_structure()"]
        ARCH_DET["Architecture Detection<br/>procname mapping"]
        BIT_DET["Bitness Detection<br/>is_64bit(), is_32bit()"]
        FILE_DET["File Type Detection<br/>filetype mapping"]
    end
    
    subgraph "Detected Properties"
        ARCH["self.arch<br/>X86, ARM, etc."]
        BITNESS["self.bitness<br/>32, 64, None"]
        FILETYPE["self.filetype<br/>PE, MACHO, ELF, UNKNOWN"]
    end
    
    INFO --> ARCH_DET
    INFO --> BIT_DET
    INFO --> FILE_DET
    
    ARCH_DET --> ARCH
    BIT_DET --> BITNESS
    FILE_DET --> FILETYPE
```

**Sources:** [flare_emu_ida.py:11-33]()

### Function Analysis Methods

The class provides comprehensive function analysis capabilities by wrapping IDA Pro's function APIs:

| Method | Purpose | IDA API Used |
|--------|---------|--------------|
| `getFuncStart(addr)` | Get function start address | `idc.get_func_attr(addr, idc.FUNCATTR_START)` |
| `getFuncEnd(addr)` | Get function end address | `idc.get_func_attr(addr, idc.FUNCATTR_END)` |
| `getFuncName(addr)` | Get function name | `idc.get_func_name(addr)` |
| `getFlowChart(addr)` | Get function control flow graph | `idaapi.FlowChart(function)` |
| `getSpDelta(addr)` | Get stack pointer delta | `idaapi.get_sp_delta(f, addr)` |

**Sources:** [flare_emu_ida.py:34-51](), [flare_emu_ida.py:167-173]()

### Memory and Data Access

The integration provides various methods for accessing and interpreting binary data through IDA Pro's memory model:

```mermaid
graph TB
    subgraph "Memory Access Methods"
        BYTES["getBytes(addr, size)<br/>Raw byte access"]
        CSTR["getCString(addr)<br/>Null-terminated string"]
        WORD["getWordValue(addr)<br/>16-bit value"]
        DWORD["getDwordValue(addr)<br/>32-bit value"]
        QWORD["getQWordValue(addr)<br/>64-bit value"]
    end
    
    subgraph "IDA Pro Backend"
        IDC_BYTES["idc.get_bytes()"]
        IDC_WORD["idc.get_wide_word()"]
        IDC_DWORD["idc.get_wide_dword()"]
        IDC_QWORD["idc.get_qword()"]
    end
    
    BYTES --> IDC_BYTES
    CSTR --> IDC_BYTES
    WORD --> IDC_WORD
    DWORD --> IDC_DWORD
    QWORD --> IDC_QWORD
```

**Sources:** [flare_emu_ida.py:72-93]()

## Instruction and Disassembly Operations

The class provides extensive support for instruction analysis and disassembly operations, enabling flare-emu to work with IDA Pro's sophisticated disassembly engine.

### Instruction Analysis Methods

| Method | IDA API | Purpose |
|--------|---------|---------|
| `getMnem(addr)` | `idc.print_insn_mnem(addr)` | Get instruction mnemonic |
| `getOperand(addr, opndNum)` | `idc.print_operand(addr, opndNum)` | Get operand string representation |
| `getOpndType(addr, opndNum)` | `idc.get_operand_type(addr, opndNum)` | Get operand type |
| `getOpndValue(addr, opndNum)` | `idc.get_operand_value(addr, opndNum)` | Get operand value |
| `getDisasmLine(addr)` | `idc.generate_disasm_line(addr, 0)` | Get full disassembly line |
| `getInsnSize(addr)` | `idc.get_item_size(addr)` | Get instruction size |

**Sources:** [flare_emu_ida.py:52-53](), [flare_emu_ida.py:83-84](), [flare_emu_ida.py:140-141](), [flare_emu_ida.py:152-157](), [flare_emu_ida.py:187-188]()

### Code Creation and Modification

The integration supports dynamic code analysis and modification:

```mermaid
graph LR
    subgraph "Code Modification"
        MAKE_INSN["makeInsn(addr)<br/>Create instruction"]
        CREATE_FUNC["createFunction(addr)<br/>Create function"]
        SKIP_JUMP["skipJumpTable(addr)<br/>Skip jump tables"]
    end
    
    subgraph "IDA Operations"
        CREATE_INSN["idc.create_insn()"]
        DEL_ITEMS["idc.del_items()"]
        AUTO_WAIT["idc.auto_wait()"]
        NEXT_HEAD["idc.next_head()"]
    end
    
    MAKE_INSN --> CREATE_INSN
    MAKE_INSN --> DEL_ITEMS
    MAKE_INSN --> AUTO_WAIT
    SKIP_JUMP --> NEXT_HEAD
```

**Sources:** [flare_emu_ida.py:158-163](), [flare_emu_ida.py:164-165](), [flare_emu_ida.py:200-203]()

## Segment and Section Analysis

The class provides unified access to segment and section information, abstracting IDA Pro's segment model:

### Segment Operations

```mermaid
graph TB
    subgraph "Segment Information"
        SEG_NAME["getSegmentName(addr)"]
        SEG_START["getSegmentStart(addr)"]
        SEG_END["getSegmentEnd(addr)"]
        SEG_SIZE["getSegmentSize(addr)"]
        SEG_LIST["getSegments()"]
    end
    
    subgraph "Calculated Properties"
        DEF_SIZE["getSegmentDefinedSize(addr)<br/>Size of defined data"]
    end
    
    subgraph "Section Aliases"
        SEC_NAME["getSectionName(addr)"]
        SEC_START["getSectionStart(addr)"]
        SEC_END["getSectionEnd(addr)"]
        SEC_SIZE["getSectionSize(addr)"]
        SEC_LIST["getSections()"]
    end
    
    SEG_NAME -.-> SEC_NAME
    SEG_START -.-> SEC_START
    SEG_END -.-> SEC_END
    SEG_SIZE -.-> SEC_SIZE
    SEG_LIST -.-> SEC_LIST
    
    SEG_START --> DEF_SIZE
    SEG_END --> DEF_SIZE
```

**Sources:** [flare_emu_ida.py:98-137]()

## Control Flow Analysis

The integration provides sophisticated control flow analysis capabilities through IDA Pro's flowchart system:

### Basic Block Analysis

```mermaid
graph TB
    subgraph "Flow Chart Operations"
        GET_FC["getFlowChart(addr)<br/>idaapi.FlowChart(function)"]
        GET_BLOCK["_getBlockByAddr(addr, flowchart)"]
        BLOCK_END["getBlockEndInsnAddr(addr, flowchart)"]
        IS_TERM["isTerminatingBB(bb)"]
    end
    
    subgraph "Basic Block Types"
        RET["fcb_ret<br/>Return block"]
        NORET["fcb_noret<br/>No return block"]
        INDJUMP["fcb_indjump<br/>Indirect jump"]
        EXTERN["fcb_extern<br/>External reference"]
    end
    
    GET_FC --> GET_BLOCK
    GET_BLOCK --> BLOCK_END
    GET_FC --> IS_TERM
    
    IS_TERM --> RET
    IS_TERM --> NORET
    IS_TERM --> INDJUMP
    IS_TERM --> EXTERN
```

**Sources:** [flare_emu_ida.py:55-64](), [flare_emu_ida.py:167-169](), [flare_emu_ida.py:190-198]()

## Name and Comment Management

The class supports both reading and writing names and comments in the IDA Pro database:

| Operation | Method | IDA API |
|-----------|--------|---------|
| Get name | `getName(addr)` | `idc.get_name(addr, idc.ida_name.GN_VISIBLE)` |
| Get name address | `getNameAddr(name)` | `idc.get_name_ea_simple(name)` |
| Set name | `setName(addr, name)` | `idc.set_name(addr, name, idc.SN_NOCHECK)` |
| Set comment | `setComment(addr, comment)` | `idc.set_cmt(addr, comment, repeatable)` |
| Normalize function name | `normalizeFuncName(funcName)` | Regular expression processing |

**Sources:** [flare_emu_ida.py:143-151](), [flare_emu_ida.py:205-214]()

## Architecture-Specific Features

The integration includes support for architecture-specific features:

### ARM Thumb Mode Detection

For ARM architectures, the class provides Thumb mode detection:

```mermaid
graph LR
    THUMB_CHECK["isThumbMode(addr)"] --> SREG["idc.get_sreg(addr, 'T')"]
    SREG --> RESULT["Returns True if T == 1"]
```

**Sources:** [flare_emu_ida.py:95-96]()

### Cross-Reference Analysis

The integration provides access to IDA Pro's cross-reference system:

```mermaid
graph LR
    XREFS["getXrefsTo(addr)"] --> IDAUTILS["idautils.XrefsTo(addr)"]
    IDAUTILS --> MAP["map(lambda x: x.frm, ...)"]
    MAP --> LIST["List of addresses"]
```

**Sources:** [flare_emu_ida.py:175-176]()

## Integration with Flare-emu Core

The `IdaProAnalysisHelper` seamlessly integrates with the core flare-emu framework, providing all necessary analysis capabilities required by the `EmuHelper` class. This enables users to leverage IDA Pro's powerful analysis features while using flare-emu's emulation capabilities.

**Sources:** [flare_emu_ida.py:1-215]()

---

# Page: Radare2 Integration

# Radare2 Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flare_emu_radare.py](flare_emu_radare.py)

</details>



The Radare2 integration module provides a bridge between flare-emu and the Radare2 reverse engineering framework via the r2pipe communication interface. This module enables flare-emu to leverage Radare2's analysis capabilities for binary disassembly, function identification, and metadata extraction across multiple architectures and file formats.

For IDA Pro integration, see [IDA Pro Integration](#3.1). For Rizin integration, see [Rizin Integration](#3.3).

## Integration Architecture

The Radare2 integration follows the AnalysisHelper adapter pattern established in the core framework. The `Radare2AnalysisHelper` class implements the abstract interface to provide Radare2-specific functionality while maintaining compatibility with the broader flare-emu ecosystem.

```mermaid
graph TB
    subgraph "flare-emu Core"
        EH["EmuHelper"]
        AH["AnalysisHelper<br/>(Abstract Base)"]
    end
    
    subgraph "Radare2 Integration"
        R2AH["Radare2AnalysisHelper"]
        BB["BasicBlock"]
        CACHE["Cache System"]
    end
    
    subgraph "External Dependencies"
        R2PIPE["r2pipe"]
        R2["Radare2 Process"]
    end
    
    EH --> AH
    AH <|-- R2AH
    R2AH --> BB
    R2AH --> CACHE
    R2AH --> R2PIPE
    R2PIPE --> R2
    
    R2AH -.-> |"cmdj(), cmd()"| R2PIPE
    CACHE -.-> |"Minimizes overhead"| R2PIPE
```

**Radare2 Integration Architecture**

Sources: [flare_emu_radare.py:30-41](), [flare_emu_radare.py:10-18]()

## Core Components

### Radare2AnalysisHelper Class

The `Radare2AnalysisHelper` class serves as the primary interface between flare-emu and Radare2. It establishes communication via r2pipe and provides comprehensive binary analysis capabilities.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| Initialization | Establishes r2pipe connection and performs initial analysis | `__init__`, `_additionalAnalysis` |
| Function Analysis | Function boundary detection and metadata extraction | `getFuncStart`, `getFuncEnd`, `getFuncName` |
| Instruction Analysis | Disassembly and operand parsing | `getMnem`, `getOperand`, `getOpndType` |
| Memory Layout | Segment and section information | `getSegmentName`, `getSectionStart`, `getBytes` |
| Control Flow | Basic block analysis and flowchart generation | `getFlowChart`, `_getBasicBlocks` |

Sources: [flare_emu_radare.py:30-80]()

### BasicBlock Implementation

The `BasicBlock` class represents control flow graph nodes with successor relationships and provides navigation capabilities within function flowcharts.

```mermaid
classDiagram
    class BasicBlock {
        +int start_ea
        +int size
        +int end_ea
        +list successors
        +int type
        +int id
        +flowchart flowchart
        +succs() iterator
        +getBlockByAddr(addr) BasicBlock
    }
    
    class Radare2AnalysisHelper {
        +getFlowChart(addr) list~BasicBlock~
        +_getBasicBlocks(addr) dict
        +getBlockEndInsnAddr(addr, flowchart) int
    }
    
    BasicBlock <-- Radare2AnalysisHelper : creates
```

**BasicBlock Class Structure**

Sources: [flare_emu_radare.py:10-28](), [flare_emu_radare.py:473-485]()

## Caching System

The integration implements a comprehensive caching mechanism to minimize r2pipe communication overhead and improve performance during analysis operations.

### Cache Categories

| Cache Type | Key | Content | Purpose |
|------------|-----|---------|---------|
| `fn` | Static | Symbol tables (symbols, imports, all) | Name resolution |
| `segments` | Static | Segment metadata from `iSSj`/`iSj` | Memory layout |
| `sections` | Static | Section metadata | Fine-grained memory regions |
| `afi` | Address-keyed | Function information from `afij` | Function boundaries |
| `afb` | Function-keyed | Basic blocks from `afbj` | Control flow analysis |
| `ao` | Dynamic list | Opcodes from `aoj` | Instruction details |
| `pd` | Dynamic list | Instructions from `pdj` | Disassembly |

```mermaid
graph LR
    subgraph "Cache Management"
        CC["clearCache()"]
        CI["_cacheFunc(addr)"]
        GFI["_getFuncInfo(addr)"]
    end
    
    subgraph "Cache Storage"
        FN["cache['fn']<br/>Symbol Tables"]
        SEG["cache['segments']<br/>Memory Layout"]
        AFI["cache['afi']<br/>Function Info"]
        AFB["cache['afb']<br/>Basic Blocks"]
        AO["cache['ao']<br/>Opcodes"]
        PD["cache['pd']<br/>Instructions"]
    end
    
    CC --> FN
    CC --> SEG
    CI --> AFB
    CI --> AO
    CI --> PD
    GFI --> AFI
```

**Cache System Organization**

Sources: [flare_emu_radare.py:173-201](), [flare_emu_radare.py:127-137]()

## Function Analysis Capabilities

The Radare2 integration provides comprehensive function analysis through multiple complementary approaches:

### Function Discovery and Metadata

```mermaid
flowchart TD
    START["Function Address Request"]
    
    subgraph "Function Identification"
        FI["_getFuncInfo(addr)"]
        CACHE_CHECK{"Address in<br/>cache['afi']?"}
        R2_QUERY["r2.cmdj('afij %d')"]
    end
    
    subgraph "Function Caching"
        FUNC_CACHE{"Function in<br/>cache['funcs']?"}
        CACHE_FUNC["_cacheFunc(funcStart)"]
        INSN_CACHE["Cache Instructions<br/>(_getFuncInsns)"]
        BB_CACHE["Cache Basic Blocks<br/>(afbj command)"]
        OP_CACHE["Cache Opcodes<br/>(aoj command)"]
    end
    
    START --> FI
    FI --> CACHE_CHECK
    CACHE_CHECK -->|Yes| RETURN["Return Cached Info"]
    CACHE_CHECK -->|No| R2_QUERY
    R2_QUERY --> FUNC_CACHE
    FUNC_CACHE -->|No| CACHE_FUNC
    FUNC_CACHE -->|Yes| RETURN
    CACHE_FUNC --> INSN_CACHE
    INSN_CACHE --> BB_CACHE
    BB_CACHE --> OP_CACHE
    OP_CACHE --> RETURN
```

**Function Analysis Workflow**

Sources: [flare_emu_radare.py:160-172](), [flare_emu_radare.py:204-212](), [flare_emu_radare.py:127-137]()

### Trampoline Function Detection

The integration includes specialized logic for identifying and labeling jump trampolines commonly found in Windows PE files:

```python
# Trampoline detection criteria (from _additionalAnalysis)
candidates = functions with (nbbs == 1 && size <= 10)
for each candidate:
    if (ninstr == 1 && mnemonic == "jmp" && operand.type == "imm" && ".dll_" in target_name):
        setName(candidate, "j_" + normalizeFuncName(target_name))
```

Sources: [flare_emu_radare.py:81-96]()

## Memory and Segment Operations

The integration provides comprehensive memory layout analysis through segment and section APIs that adapt to different file formats:

### File Format Handling

| File Type | Segment Source | Section Source | Special Handling |
|-----------|---------------|----------------|------------------|
| PE | `iSj` command | Same as segments | Unified segment/section view |
| ELF | `iSSj` command | `iSj` command | Separate segment/section metadata |
| Mach-O | `iSSj` command | `iSj` command | PAGEZERO exclusion in `getMinimumAddr` |

```mermaid
graph TB
    subgraph "Memory Layout APIs"
        GSN["getSegmentName(addr)"]
        GSS["getSegmentStart(addr)"]
        GSE["getSegmentEnd(addr)"]
        GSEC["getSectionName(addr)"]
    end
    
    subgraph "Cache Data"
        SEG_CACHE["cache['segments']"]
        SEC_CACHE["cache['sections']"]
    end
    
    subgraph "Fallback Logic"
        SEC_FAIL["Section lookup fails"]
        SEG_FALLBACK["Use segment data"]
    end
    
    GSN --> SEG_CACHE
    GSEC --> SEC_CACHE
    SEC_FAIL --> SEG_FALLBACK
    SEG_FALLBACK --> SEG_CACHE
```

**Memory Layout Resolution**

Sources: [flare_emu_radare.py:186-193](), [flare_emu_radare.py:298-344](), [flare_emu_radare.py:347-372]()

## Instruction and Operand Analysis

The Radare2 integration provides detailed instruction analysis capabilities through multiple complementary data sources:

### Instruction Data Sources

| API Method | Radare2 Command | Cache Location | Purpose |
|------------|-----------------|----------------|---------|
| `_getInsn` | `pdj` | `cache['pd']` | Disassembly with symbols |
| `_getOpcode` | `aoj` | `cache['ao']` | Raw operand structure |
| `getMnem` | Via `_getOpcode` | `cache['ao']` | Mnemonic extraction |
| `getOperand` | Via `_getOpcode` | `cache['ao']` | Operand string parsing |

### Operand Type Classification

```mermaid
graph TD
    ADDR["Instruction Address"]
    GOP["getOpndType(addr, opndNum)"]
    
    subgraph "Operand Analysis"
        OPND["_getOpndDict(addr, opndNum)"]
        TYPE_CHECK{"opnd['type']"}
    end
    
    subgraph "Type Classification"
        REG["type == 'reg'<br/>→ o_reg"]
        IMM["type == 'imm'"]
        MEM["type == 'mem'"]
        
        subgraph "Immediate Subtypes"
            CALL_CHK{"mnem == 'call'"}
            O_NEAR["→ o_near"]
            O_IMM["→ o_imm"]
        end
        
        subgraph "Memory Subtypes"
            BASE_CHK{"'base' in opnd"}
            DISP_CHK{"opnd['disp'] == 0"}
            O_PHRASE["→ o_phrase"]
            O_DISPL["→ o_displ"]
            O_MEM["→ o_mem"]
        end
    end
    
    ADDR --> GOP
    GOP --> OPND
    OPND --> TYPE_CHECK
    
    TYPE_CHECK --> REG
    TYPE_CHECK --> IMM
    TYPE_CHECK --> MEM
    
    IMM --> CALL_CHK
    CALL_CHK -->|Yes| O_NEAR
    CALL_CHK -->|No| O_IMM
    
    MEM --> BASE_CHK
    BASE_CHK -->|Yes| DISP_CHK
    DISP_CHK -->|Yes| O_PHRASE
    DISP_CHK -->|No| O_DISPL
    BASE_CHK -->|No| O_MEM
```

**Operand Type Classification Logic**

Sources: [flare_emu_radare.py:434-455](), [flare_emu_radare.py:224-229](), [flare_emu_radare.py:275-283]()

## R2Pipe Communication Interface

The integration abstracts Radare2 communication through strategic use of r2pipe commands and JSON responses:

### Command Categories

| Category | Commands | Purpose | Cache Integration |
|----------|----------|---------|-------------------|
| Analysis | `aaa`, `afij`, `afbj`, `aoj` | Function and instruction analysis | Cached per function |
| Disassembly | `pdj`, `axtj` | Instruction disassembly and cross-references | Cached per instruction |
| Memory | `p8`, `pv2j`, `pv4j`, `pv8j` | Raw bytes and value extraction | Not cached |
| Metadata | `iAj`, `ij`, `iSSj`, `iSj` | File and segment information | Cached at initialization |
| Symbols | `fnj` | Symbol and import tables | Cached with flag space filtering |

```mermaid
sequenceDiagram
    participant FE as "flare-emu"
    participant R2AH as "Radare2AnalysisHelper"
    participant CACHE as "Cache System"
    participant R2P as "r2pipe"
    participant R2 as "Radare2"
    
    FE->>R2AH: getFuncStart(addr)
    R2AH->>CACHE: Check cache['afi'][addr]
    
    alt Cache Miss
        R2AH->>R2P: cmdj("afij %d" % addr)
        R2P->>R2: Execute command
        R2-->>R2P: JSON response
        R2P-->>R2AH: Function info
        R2AH->>CACHE: Store in cache['afi']
    else Cache Hit
        CACHE-->>R2AH: Cached function info
    end
    
    R2AH-->>FE: Function start address
```

**R2Pipe Communication Flow**

Sources: [flare_emu_radare.py:34-41](), [flare_emu_radare.py:160-172](), [flare_emu_radare.py:42-53]()

---

# Page: Rizin Integration

# Rizin Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flare_emu_rizin.py](flare_emu_rizin.py)

</details>



This document describes the `RizinAnalysisHelper` class and supporting infrastructure that enables flare-emu to integrate with the Rizin reverse engineering framework. This integration allows flare-emu to leverage Rizin's binary analysis capabilities while providing emulation services through the unified `AnalysisHelper` interface.

For information about the abstract `AnalysisHelper` framework that this class implements, see [AnalysisHelper Framework](#2.2). For integration with other analysis frameworks, see [IDA Pro Integration](#3.1) and [Radare2 Integration](#3.2).

## Overview

The Rizin integration is implemented through the `RizinAnalysisHelper` class, which extends the abstract `AnalysisHelper` base class to provide Rizin-specific implementations of binary analysis operations. The integration uses `rzpipe` for communication with Rizin instances and implements comprehensive caching to minimize performance overhead.

### Architecture Overview

```mermaid
graph TB
    subgraph "Flare-Emu Core"
        EH["EmuHelper"]
        AH["AnalysisHelper (Abstract)"]
    end
    
    subgraph "Rizin Integration Layer"
        RAH["RizinAnalysisHelper"]
        BB["BasicBlock"]
        CACHE["Cache System"]
    end
    
    subgraph "Rizin Framework"
        RZ["Rizin Process"]
        RZPIPE["rzpipe Communication"]
        RZAPI["Rizin JSON API"]
    end
    
    subgraph "Binary Analysis Operations"
        FUNC["Function Analysis"]
        INSN["Instruction Analysis"]
        MEM["Memory/Segment Analysis"]
        SYM["Symbol Management"]
    end
    
    EH --> RAH
    AH --> RAH
    RAH --> BB
    RAH --> CACHE
    RAH --> RZPIPE
    RZPIPE --> RZ
    RZ --> RZAPI
    
    RAH --> FUNC
    RAH --> INSN
    RAH --> MEM
    RAH --> SYM
    
    FUNC --> CACHE
    INSN --> CACHE
    MEM --> CACHE
    SYM --> CACHE
```

Sources: [flare_emu_rizin.py:1-599]()

## Core Classes

### RizinAnalysisHelper Class

The `RizinAnalysisHelper` class serves as the primary integration point between flare-emu and Rizin. It implements the `AnalysisHelper` interface and manages all communication with Rizin through `rzpipe`.

| Method Category | Key Methods | Purpose |
|----------------|-------------|---------|
| Initialization | `__init__`, `_additionalAnalysis` | Setup Rizin connection and perform initial analysis |
| Function Analysis | `getFuncStart`, `getFuncEnd`, `getFuncName` | Function boundary and naming operations |
| Instruction Analysis | `getMnem`, `getOperand`, `getDisasmLine` | Instruction parsing and disassembly |
| Memory Analysis | `getBytes`, `getSegmentName`, `getSectionName` | Memory layout and content access |
| Symbol Management | `getName`, `setName`, `getNameAddr` | Symbol resolution and naming |
| Flowchart Analysis | `getFlowChart`, `getBasicBlocks` | Control flow analysis |

```mermaid
graph TB
    subgraph "RizinAnalysisHelper Methods"
        INIT["__init__(path, eh)"]
        CACHE_MGR["Cache Management"]
        FUNC_OPS["Function Operations"]
        INSN_OPS["Instruction Operations"]
        MEM_OPS["Memory Operations"]
        SYM_OPS["Symbol Operations"]
    end
    
    subgraph "Rizin Commands"
        RZINFO["iAj, ij (info)"]
        RZFUNC["aflj, afij, afbj (functions)"]
        RZINSN["pdj, aoj (instructions)"]
        RZMEM["iSSj, iSj (segments)"]
        RZSYM["flj (symbols)"]
    end
    
    INIT --> CACHE_MGR
    FUNC_OPS --> RZFUNC
    INSN_OPS --> RZINSN
    MEM_OPS --> RZMEM
    SYM_OPS --> RZSYM
    
    CACHE_MGR --> FUNC_OPS
    CACHE_MGR --> INSN_OPS
    CACHE_MGR --> MEM_OPS
    CACHE_MGR --> SYM_OPS
```

Sources: [flare_emu_rizin.py:39-70](), [flare_emu_rizin.py:168-194]()

### BasicBlock Class

The `BasicBlock` class represents individual basic blocks within function flowcharts, providing navigation capabilities between connected blocks.

| Attribute | Type | Description |
|-----------|------|-------------|
| `start_ea` | int | Starting address of the basic block |
| `end_ea` | int | Ending address of the basic block |
| `size` | int | Size of the basic block in bytes |
| `successors` | list | List of successor block addresses |
| `flowchart` | list | Reference to the containing flowchart |

Sources: [flare_emu_rizin.py:12-36]()

## Initialization and Setup

The initialization process establishes the connection to Rizin and performs comprehensive binary analysis setup:

```mermaid
graph TB
    subgraph "Initialization Sequence"
        START["__init__(path, eh)"]
        OPEN["rzpipe.open(path)"]
        INFO["Extract Binary Info"]
        ANALYSIS["aaa (analyze all)"]
        CACHE_INIT["clearCache()"]
        ADDITIONAL["_additionalAnalysis()"]
    end
    
    subgraph "Binary Information Extraction"
        ARCH["Architecture Detection"]
        BITS["Bitness Detection"]
        FORMAT["File Format Detection"]
    end
    
    subgraph "Additional Analysis"
        TRAMP["Trampoline Function Detection"]
        JUMP_FUNC["j_ Function Labeling"]
    end
    
    START --> OPEN
    OPEN --> INFO
    INFO --> ARCH
    INFO --> BITS
    INFO --> FORMAT
    INFO --> ANALYSIS
    ANALYSIS --> CACHE_INIT
    CACHE_INIT --> ADDITIONAL
    ADDITIONAL --> TRAMP
    ADDITIONAL --> JUMP_FUNC
```

The initialization process includes automatic detection of trampoline functions and labeling of jump functions with appropriate `j_` prefixes for imported functions.

Sources: [flare_emu_rizin.py:41-70](), [flare_emu_rizin.py:71-101]()

## Caching System

The caching system is designed to minimize `rzpipe` communication overhead by storing frequently accessed data structures:

| Cache Category | Storage Key | Content Type | Rizin Command |
|----------------|-------------|--------------|---------------|
| Symbols | `fn['symbols']`, `fn['imports']`, `fn['all']` | Symbol tables | `flj` |
| Segments | `segments` | Segment information | `iSSj` or `iSj` |
| Sections | `sections` | Section information | `iSj` |
| Function Info | `afi[addr]` | Function metadata | `afij` |
| Basic Blocks | `afb[funcAddr]` | Function basic blocks | `afbj` |
| Instructions | `pd[]` | Instruction details | `pdj` |
| Opcodes | `ao[]` | Opcode analysis | `aoj` |

```mermaid
graph TB
    subgraph "Cache Architecture"
        CLEAR["clearCache()"]
        LOAD["Cache Loading"]
        ACCESS["Cache Access"]
        UPDATE["Cache Updates"]
    end
    
    subgraph "Cache Categories"
        STATIC["Static Data (symbols, segments)"]
        DYNAMIC["Dynamic Data (functions, instructions)"]
        DEMAND["On-Demand Data (opcodes, blocks)"]
    end
    
    subgraph "Cache Operations"
        PRELOAD["Preload at Initialization"]
        LAZY["Lazy Loading"]
        INVALIDATE["Selective Invalidation"]
    end
    
    CLEAR --> LOAD
    LOAD --> STATIC
    LOAD --> DYNAMIC
    ACCESS --> DEMAND
    ACCESS --> LAZY
    UPDATE --> INVALIDATE
```

Sources: [flare_emu_rizin.py:168-194](), [flare_emu_rizin.py:117-129]()

## Function Analysis Implementation

The function analysis subsystem provides comprehensive function boundary detection and metadata extraction:

```mermaid
graph TB
    subgraph "Function Analysis Flow"
        ADDR_IN["Input Address"]
        FUNC_INFO["_getFuncInfo(addr)"]
        CACHE_CHECK["Check afi Cache"]
        RIZIN_QUERY["rzpipe: afij @ addr"]
        FUNC_START["getFuncStart()"]
        CACHE_FUNC["_cacheFunc()"]
        RESULT["Function Metadata"]
    end
    
    subgraph "Function Caching"
        INSN_CACHE["Cache Instructions (pdj)"]
        OP_CACHE["Cache Opcodes (aoj)"]
        BB_CACHE["Cache Basic Blocks (afbj)"]
    end
    
    ADDR_IN --> FUNC_INFO
    FUNC_INFO --> CACHE_CHECK
    CACHE_CHECK --> RIZIN_QUERY
    RIZIN_QUERY --> FUNC_START
    FUNC_START --> CACHE_FUNC
    CACHE_FUNC --> INSN_CACHE
    CACHE_FUNC --> OP_CACHE
    CACHE_FUNC --> BB_CACHE
    CACHE_FUNC --> RESULT
```

The function analysis system ensures that once a function is analyzed, all related data (instructions, opcodes, basic blocks) is cached to avoid repeated Rizin queries.

Sources: [flare_emu_rizin.py:152-166](), [flare_emu_rizin.py:197-205](), [flare_emu_rizin.py:117-129]()

## Memory and Segment Analysis

The memory analysis subsystem provides access to binary layout information and raw memory content:

| Operation | Method | Rizin Command | Purpose |
|-----------|--------|---------------|---------|
| Segment Analysis | `getSegmentName`, `getSegmentStart` | `iSSj`/`iSj` | Identify containing segments |
| Section Analysis | `getSectionName`, `getSectionStart` | `iSj` | Identify containing sections |
| Memory Access | `getBytes` | `p8` | Raw memory content retrieval |
| Value Extraction | `getWordValue`, `getDwordValue` | `pv2j`, `pv4j` | Typed value extraction |

The implementation includes fallback mechanisms where section operations fall back to segment operations when section information is unavailable.

Sources: [flare_emu_rizin.py:245-383](), [flare_emu_rizin.py:267-271](), [flare_emu_rizin.py:293-301]()

## Symbol and Name Management

The symbol management system handles name resolution and assignment with support for multiple symbol namespaces:

```mermaid
graph TB
    subgraph "Symbol Resolution Hierarchy"
        INPUT["Address Input"]
        SYMBOLS["Check symbols namespace"]
        IMPORTS["Check imports namespace"]
        ALL["Check all namespace"]
        FALLBACK["Fallback to generated names"]
        OUTPUT["Symbol Name"]
    end
    
    subgraph "Name Normalization"
        RAW["Raw Rizin Name"]
        STRIP_PREFIX["Strip Prefixes (sym., imp., fcn.)"]
        STRIP_DLL["Strip DLL Prefixes"]
        NORMALIZED["Normalized Name"]
    end
    
    INPUT --> SYMBOLS
    SYMBOLS --> IMPORTS
    IMPORTS --> ALL
    ALL --> FALLBACK
    FALLBACK --> OUTPUT
    
    RAW --> STRIP_PREFIX
    STRIP_PREFIX --> STRIP_DLL
    STRIP_DLL --> NORMALIZED
```

The system includes comprehensive name normalization that removes Rizin-specific prefixes and DLL library prefixes to provide clean, standardized function names.

Sources: [flare_emu_rizin.py:395-434](), [flare_emu_rizin.py:578-598](), [flare_emu_rizin.py:561-574]()

## Operand and Instruction Analysis

The instruction analysis subsystem provides detailed instruction parsing and operand type detection:

| Operand Type | Rizin Type | flare-emu Constant | Description |
|--------------|------------|-------------------|-------------|
| Register | `reg` | `o_reg` | CPU register operand |
| Immediate | `imm` | `o_imm`/`o_near` | Immediate value or call target |
| Memory Phrase | `mem` (no displacement) | `o_phrase` | Register-based addressing |
| Memory Displacement | `mem` (with displacement) | `o_displ` | Register + offset addressing |
| Memory Direct | `mem` (displacement only) | `o_mem` | Direct memory addressing |

The operand analysis includes context-sensitive type detection where immediate operands in call instructions are classified as `o_near` rather than `o_imm`.

Sources: [flare_emu_rizin.py:461-488](), [flare_emu_rizin.py:490-498](), [flare_emu_rizin.py:284-292]()

---

# Page: Hook System

# Hook System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flare_emu.py](flare_emu.py)
- [flare_emu_hooks.py](flare_emu_hooks.py)

</details>



This document covers the API hooking system in flare-emu, which provides emulated implementations of common runtime functions during binary emulation. The hook system allows analysts to intercept and emulate API calls without requiring the actual libraries to be present in the emulation environment.

For information about the core emulation framework that the hook system integrates with, see [Core Framework](#2). For details on custom hook development patterns, see [Custom Hook Development](#4.2).

## Hook System Architecture

The hook system operates as an interception layer between the emulated binary and the underlying Unicorn Engine, providing realistic behavior for common API calls.

### Overall Hook Framework

```mermaid
graph TB
    subgraph "Emulated Binary"
        BIN[Binary Code]
        CALL[API Call Instruction]
    end
    
    subgraph "Hook Detection Layer"
        DETECT[_emulateRangeCodeHook]
        LOOKUP[getCallTargetName]
        HANDLE[_handleApiHooks]
    end
    
    subgraph "Hook Registry"
        REGISTRY[apiHooks Dictionary]
        BUILTIN[Built-in Hooks]
        CUSTOM[Custom Hooks]
    end
    
    subgraph "Hook Implementation"
        HOOKS[flare_emu_hooks.py]
        MEM[Memory Hooks]
        STR[String Hooks]
        CONV[Conversion Hooks]
        SYS[System Hooks]
    end
    
    subgraph "Emulation Control"
        UC[Unicorn Engine]
        SKIP[skipInstruction]
        REGS[Register Updates]
    end
    
    BIN --> CALL
    CALL --> DETECT
    DETECT --> LOOKUP
    LOOKUP --> HANDLE
    HANDLE --> REGISTRY
    REGISTRY --> BUILTIN
    REGISTRY --> CUSTOM
    BUILTIN --> HOOKS
    HOOKS --> MEM
    HOOKS --> STR
    HOOKS --> CONV
    HOOKS --> SYS
    MEM --> REGS
    STR --> REGS
    CONV --> REGS
    SYS --> REGS
    REGS --> SKIP
    SKIP --> UC
```

**Sources**: [flare_emu.py:1731-1751](), [flare_emu.py:1716-1727](), [flare_emu.py:1585-1590]()

### Hook Registration and Invocation Flow

```mermaid
flowchart TD
    subgraph "Initialization Phase"
        INIT[initEmuHelper]
        APIHOOKS[apiHooks = {}]
        REG_MEM[Register Memory Hooks]
        REG_STR[Register String Hooks]
        REG_CONV[Register Conversion Hooks]
        REG_SYS[Register System Hooks]
    end
    
    subgraph "Runtime Phase"
        INSTR[Instruction Hook]
        CHECK[Check if Call Instruction]
        TARGET[getCallTargetName]
        NORMALIZE[normalizeApiName]
        LOOKUP[Lookup in apiHooks]
        EXECUTE[Execute Hook Function]
        SKIP[skipInstruction]
    end
    
    subgraph "Hook Function Execution"
        VALIDATE[Validate Arguments]
        EMULATE[Emulate API Behavior]
        SET_RET[Set Return Value]
        UPDATE_MEM[Update Memory if Needed]
    end
    
    INIT --> APIHOOKS
    APIHOOKS --> REG_MEM
    REG_MEM --> REG_STR
    REG_STR --> REG_CONV
    REG_CONV --> REG_SYS
    
    INSTR --> CHECK
    CHECK -->|Yes| TARGET
    CHECK -->|No| INSTR
    TARGET --> NORMALIZE
    NORMALIZE --> LOOKUP
    LOOKUP -->|Found| EXECUTE
    LOOKUP -->|Not Found| INSTR
    EXECUTE --> VALIDATE
    VALIDATE --> EMULATE
    EMULATE --> SET_RET
    SET_RET --> UPDATE_MEM
    UPDATE_MEM --> SKIP
    SKIP --> INSTR
```

**Sources**: [flare_emu.py:1352-1454](), [flare_emu.py:1716-1727](), [flare_emu.py:1703-1713]()

## Built-in API Hook Categories

The hook system provides emulated implementations for four main categories of runtime functions:

### Memory Management Hooks

| Function Category | Hook Functions | Implementation |
|------------------|----------------|----------------|
| Heap Operations | `HeapAlloc`, `HeapReAlloc`, `HeapCreate` | `_allocMem3Hook`, `_heapReAllocHook`, `_returnHandleHook` |
| Virtual Memory | `VirtualAlloc`, `VirtualAllocEx` | `_virtualAllocHook`, `_virtualAllocExHook` |
| Local/Global Memory | `LocalAlloc`, `GlobalAlloc`, `LocalLock`, `GlobalLock` | `_allocMem2Hook`, `_returnParam1Hook` |
| Standard Library | `malloc`, `calloc`, `realloc` | `_allocMem1Hook`, `_callocHook`, `_reallocHook` |
| Memory Operations | `memcpy`, `memmove`, `memset`, `memchr` | `_memcpyHook`, `_memsetHook`, `_memchrHook` |

### String Operation Hooks

| Function Type | ANSI Functions | Wide Character Functions | Implementation Pattern |
|---------------|----------------|-------------------------|----------------------|
| Length | `strlen`, `strnlen`, `lstrlenA` | `wcslen`, `wcsnlen`, `lstrlenW` | `_strlenHook`, `_wcslenHook` |
| Comparison | `strcmp`, `strncmp`, `stricmp`, `lstrcmpA` | `wcscmp`, `wcsncmp`, `wcsicmp`, `lstrcmpW` | `_strcmpHook`, `_wcscmpHook` |
| Copy | `strcpy`, `strncpy`, `lstrcpyA` | `wcscpy`, `wcsncpy`, `lstrcpyW` | `_strcpyHook`, `_wcscpyHook` |
| Concatenation | `strcat`, `strncat`, `lstrcatA` | `wcscat`, `wcsncat`, `lstrcatW` | `_strcatHook`, `_wcscatHook` |
| Character Search | `strchr`, `strrchr` | `wcschr`, `wcsrchr` | `_strchrHook`, `_wcschrHook` |
| Case Conversion | `strlwr`, `strupr` | `wcslwr`, `wcsupr` | `_strlwrHook`, `_wcsuprHook` |

### Character Conversion Hooks

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `MultiByteToWideChar` | Convert ANSI to Unicode | `_multiByteToWideCharHook` |
| `WideCharToMultiByte` | Convert Unicode to ANSI | `_wideCharToMultiByteHook` |
| `mbtowc`, `mbstowcs` | Standard library ANSI to wide | `_mbtowcHook`, `_mbstowcsHook` |
| `wctomb`, `wcstombs` | Standard library wide to ANSI | `_wctombHook`, `_wcstombsHook` |

### System Function Hooks

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `GetProcessHeap` | Return process heap handle | `_returnHandleHook` |
| Built-in Math | `umodsi3` (unsigned modulo) | `_modHook` |

**Sources**: [flare_emu.py:1352-1454](), [flare_emu_hooks.py:1-729]()

## Hook Implementation Details

### Hook Function Signature

All hook functions follow a standardized signature:

```python
def hookFunction(eh, address, argv, funcName, userData):
    # eh: EmuHelper instance
    # address: address of the hooked call
    # argv: list of function arguments
    # funcName: name of the hooked function
    # userData: emulation context data
```

### Memory Management Hook Implementation

```mermaid
graph TB
    subgraph "Memory Hook Flow"
        CALL[API Call]
        ARGS[Extract Arguments]
        SIZE[Get Allocation Size]
        CHECK[Check Size Limits]
        ALLOC[allocEmuMem]
        TRACK[Update allocMap]
        RET[Set Return Register]
    end
    
    subgraph "Size Checking"
        MAXSIZE[MAX_ALLOC_SIZE]
        TRUNCATE[Truncate if Needed]
    end
    
    subgraph "Memory Tracking"
        ALLOCMAP[allocMap Dictionary]
        REGION[Memory Region Info]
    end
    
    CALL --> ARGS
    ARGS --> SIZE
    SIZE --> CHECK
    CHECK --> MAXSIZE
    MAXSIZE --> TRUNCATE
    TRUNCATE --> ALLOC
    ALLOC --> TRACK
    TRACK --> ALLOCMAP
    ALLOCMAP --> REGION
    REGION --> RET
```

**Sources**: [flare_emu_hooks.py:10-83](), [flare_emu.py:1662-1667]()

### String Operation Hook Implementation

String hooks validate pointer arguments, read string data from emulated memory, perform the operation, and update memory/registers appropriately:

```mermaid
graph TB
    subgraph "String Hook Pattern"
        CALL[String API Call]
        VALIDATE[isValidEmuPtr Check]
        READ[getEmuString/getEmuWideString]
        OPERATE[Perform String Operation]
        WRITE[writeEmuMem if Needed]
        RESULT[Set Return Value]
    end
    
    subgraph "Memory Validation"
        PTR[Pointer Arguments]
        REGION[getEmuMemRegion]
        ALLOC[Auto-allocate if Needed]
    end
    
    subgraph "String Types"
        ANSI[ANSI Strings]
        WIDE[Wide Character Strings]
        ENCODING[latin1 / utf-16le]
    end
    
    CALL --> VALIDATE
    VALIDATE --> PTR
    PTR --> REGION
    REGION --> ALLOC
    ALLOC --> READ
    READ --> ANSI
    READ --> WIDE
    ANSI --> ENCODING
    WIDE --> ENCODING
    ENCODING --> OPERATE
    OPERATE --> WRITE
    WRITE --> RESULT
```

**Sources**: [flare_emu_hooks.py:102-726](), [flare_emu.py:901-931]()

## Hook Registration and Management

### Built-in Hook Registration

Hooks are registered during `EmuHelper` initialization in the `initEmuHelper` method:

```python
# Memory allocation hooks
self.apiHooks["HeapAlloc"] = flare_emu_hooks._allocMem3Hook
self.apiHooks["malloc"] = flare_emu_hooks._allocMem1Hook

# String operation hooks  
self.apiHooks["strlen"] = flare_emu_hooks._strlenHook
self.apiHooks["strcpy"] = flare_emu_hooks._strcpyHook
```

### API Name Normalization

The `normalizeApiName` function handles common API name variations:

| Transformation | Purpose | Example |
|----------------|---------|---------|
| Remove `j_` prefix | Jump table functions | `j_malloc` → `malloc` |
| Remove `_l` suffix | Locale variants | `strlen_l` → `strlen` |
| Remove leading underscores | Compiler prefixes | `_malloc` → `malloc` |

### Custom Hook Integration

Custom hooks can be added using the `addApiHook` method, which supports:
- String references to existing hooks
- Function objects for new implementations
- Runtime hook registration during emulation

**Sources**: [flare_emu.py:1465-1482](), [flare_emu.py:1703-1713]()

## Integration with Emulation Framework

### Hook Invocation Process

The hook system integrates with the main emulation loop through instruction hooks:

1. **Instruction Detection**: `_emulateRangeCodeHook` examines each instruction
2. **Call Recognition**: Identifies call instructions to hookable functions  
3. **Name Resolution**: `getCallTargetName` extracts the target function name
4. **Hook Lookup**: Searches `apiHooks` dictionary for matching implementation
5. **Execution**: Calls hook function with extracted arguments
6. **Control Transfer**: `skipInstruction` advances past the hooked call

### Argument Extraction

The `getArgv` method extracts function arguments based on calling conventions:

| Architecture | Calling Convention | Argument Sources |
|--------------|-------------------|------------------|
| x86-64 Windows | Microsoft x64 | RCX, RDX, R8, R9, stack |
| x86-64 Unix | System V AMD64 | RDI, RSI, RDX, RCX, R8, R9, stack |
| x86-32 | cdecl | Stack-based |
| ARM/ARM64 | AAPCS | R0-R3/X0-X7, stack |

### Error Handling

Hook functions implement defensive programming practices:
- Pointer validation using `isValidEmuPtr`
- Memory region checking with `getEmuMemRegion`
- Size limiting through `_checkMemSize`
- Automatic memory allocation for invalid destinations
- Graceful failure with appropriate return values

**Sources**: [flare_emu.py:1594-1660](), [flare_emu.py:1535-1574](), [flare_emu.py:1662-1667]()

---

# Page: Built-in API Hooks

# Built-in API Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flare_emu_hooks.py](flare_emu_hooks.py)

</details>



This document covers the pre-implemented API hook functions provided by flare-emu for intercepting and emulating common library function calls during binary emulation. These hooks replace actual API calls with Python implementations that simulate the behavior of memory allocation, string operations, character conversion, and other system functions.

For information about creating custom hooks, see [Custom Hook Development](#4.2). For details on how hooks integrate with the core emulation framework, see [EmuHelper Class](#2.1).

## Overview

The built-in API hooks in flare-emu provide ready-to-use emulation for over 50 common functions across multiple categories. These hooks enable analysis of malware and other binaries that rely heavily on standard library functions without requiring access to the actual system libraries. Each hook function follows a standardized interface and integrates seamlessly with the `EmuHelper` framework.

**Hook Function Signature**: All hook functions follow the pattern `(eh, address, argv, funcName, userData) -> None`

Sources: [flare_emu_hooks.py:1-729]()

## Hook Architecture

```mermaid
flowchart TD
    subgraph "EmuHelper Framework"
        EH["EmuHelper"]
        UC["Unicorn Engine"]
        REG["Register Management"]
        MEM["Memory Management"]
    end
    
    subgraph "Hook Functions"
        ALLOC["_allocMem1Hook\n_allocMem2Hook\n_allocMem3Hook"]
        STR["_strcpyHook\n_strcmpHook\n_strlenHook"]
        WIDE["_wcscpyHook\n_wcscmpHook\n_wcslenHook"]
        CONV["_multiByteToWideCharHook\n_wideCharToMultiByteHook"]
        SYS["_virtualAllocHook\n_heapReAllocHook"]
    end
    
    subgraph "Hook Categories"
        MEM_MGMT["Memory Management"]
        STR_OPS["String Operations"]
        CHAR_CONV["Character Conversion"]
        MEM_UTIL["Memory Utilities"]
    end
    
    EH --> ALLOC
    EH --> STR
    EH --> WIDE
    EH --> CONV
    EH --> SYS
    
    ALLOC --> MEM_MGMT
    STR --> STR_OPS
    WIDE --> STR_OPS
    CONV --> CHAR_CONV
    SYS --> MEM_MGMT
    
    ALLOC --> UC
    STR --> UC
    WIDE --> UC
    CONV --> UC
    SYS --> UC
    
    ALLOC --> REG
    STR --> REG
    WIDE --> REG
    CONV --> REG
    SYS --> REG
    
    ALLOC --> MEM
    STR --> MEM
    WIDE --> MEM
    CONV --> MEM
    SYS --> MEM
```

**Hook Integration Flow**: Hook functions receive parsed arguments from the `EmuHelper`, perform emulated operations using Unicorn Engine memory management, and set return values in CPU registers.

Sources: [flare_emu_hooks.py:4-729]()

## Memory Management Hooks

### Basic Allocation Functions

| Hook Function | Target API | Purpose |
|---------------|------------|---------|
| `_allocMem1Hook` | `malloc`, `LocalAlloc` | Single-parameter allocation |
| `_allocMem2Hook` | `HeapAlloc` | Heap-based allocation |
| `_allocMem3Hook` | `calloc` | Zero-initialized allocation |
| `_callocHook` | `calloc` | Array allocation with initialization |

```mermaid
flowchart LR
    subgraph "Allocation Hook Flow"
        CALL["API Call"]
        PARSE["Parse Arguments"]
        CHECK["_checkMemSize"]
        ALLOC["allocEmuMem"]
        RET["Set Return Register"]
    end
    
    CALL --> PARSE
    PARSE --> CHECK
    CHECK --> ALLOC
    ALLOC --> RET
    
    subgraph "Memory Validation"
        CHECK --> VALID["Valid Size?"]
        VALID -->|Yes| PROCEED["Proceed"]
        VALID -->|No| LIMIT["Apply Limits"]
        LIMIT --> PROCEED
    end
```

**Core Pattern**: [flare_emu_hooks.py:10-28]() shows the standard allocation pattern where `argv[n]` contains the size parameter, validated through `eh._checkMemSize()`, then allocated via `eh.allocEmuMem()`.

### Advanced Memory Operations

**VirtualAlloc Emulation**: [flare_emu_hooks.py:61-82]() implements Windows virtual memory allocation with address mapping through `eh.allocMap` to track requested vs. actual addresses.

**Realloc Operations**: [flare_emu_hooks.py:48-58]() handles memory reallocation by copying existing data from the old region to a newly allocated region.

Sources: [flare_emu_hooks.py:10-82]()

## String Operation Hooks

### Standard String Functions

| Category | Functions | Line Range |
|----------|-----------|------------|
| Length | `_strlenHook`, `_strnlenHook` | 102-131 |
| Comparison | `_strcmpHook`, `_strncmpHook`, `_stricmpHook` | 133-185 |
| Copy | `_strcpyHook`, `_strncpyHook`, `_strncpysHook` | 241-308 |
| Concatenation | `_strcatHook`, `_strncatHook` | 564-596 |
| Search | `_strchrHook`, `_strrchrHook` | 632-670 |

```mermaid
flowchart TD
    subgraph "String Operation Pattern"
        INPUT["String Pointer Arguments"]
        VALIDATE["isValidEmuPtr Check"]
        EXTRACT["getEmuString"]
        OPERATE["String Operation"]
        RESULT["Write Result/Set Return"]
    end
    
    INPUT --> VALIDATE
    VALIDATE -->|Valid| EXTRACT
    VALIDATE -->|Invalid| ERROR["Return Error Code"]
    EXTRACT --> OPERATE
    OPERATE --> RESULT
    
    subgraph "Operations"
        OPERATE --> LENGTH["Calculate Length"]
        OPERATE --> COMPARE["Compare Strings"]
        OPERATE --> COPY["Copy Data"]
        OPERATE --> SEARCH["Find Character"]
    end
```

**String Validation Pattern**: [flare_emu_hooks.py:103-106]() demonstrates the standard pattern of validating pointers with `eh.isValidEmuPtr()` before accessing string data.

**Memory Safety**: String copy operations like [flare_emu_hooks.py:241-260]() include destination buffer size validation and automatic allocation when needed.

Sources: [flare_emu_hooks.py:102-688]()

## Wide Character String Hooks

### Wide String Operations

Wide character functions mirror their narrow counterparts but operate on UTF-16LE encoded strings:

| Narrow Function | Wide Function | Hook Implementation |
|----------------|---------------|-------------------|
| `strlen` | `wcslen` | `_wcslenHook` |
| `strcmp` | `wcscmp` | `_wcscmpHook` |
| `strcpy` | `wcscpy` | `_wcscpyHook` |
| `strcat` | `wcscat` | `_wcscatHook` |

**Wide String Handling**: [flare_emu_hooks.py:108-112]() shows how wide strings are processed using `eh.getEmuWideString()` and decoded from UTF-16LE.

**Size Calculations**: Wide character operations account for 2-byte character encoding, as seen in [flare_emu_hooks.py:333-334]() where `argv[2] * 2` calculates byte length from character count.

Sources: [flare_emu_hooks.py:108-726]()

## Character Conversion Hooks

### Encoding Conversion Functions

```mermaid
graph TB
    subgraph "Character Conversion System"
        MBTWC["_multiByteToWideCharHook"]
        WCTOMB["_wideCharToMultiByteHook"]
        MBTOWC["_mbtowcHook"]
        MBSTOWCS["_mbstowcsHook"]
        WCSTOMBS["_wcstombsHook"]
    end
    
    subgraph "Conversion Types"
        SINGLE["Single Character"]
        MULTI["Multi-Character"]
        WIN32["Windows API"]
        POSIX["POSIX API"]
    end
    
    subgraph "Encoding Formats"
        LATIN1["Latin-1 (Single Byte)"]
        UTF16LE["UTF-16LE (Wide)"]
    end
    
    MBTOWC --> SINGLE
    MBSTOWCS --> MULTI
    MBTWC --> WIN32
    WCTOMB --> SINGLE
    WCSTOMBS --> MULTI
    
    MBTWC --> LATIN1
    MBTWC --> UTF16LE
    WCTOMB --> LATIN1
    WCTOMB --> UTF16LE
```

**Windows API Conversion**: [flare_emu_hooks.py:470-500]() implements `MultiByteToWideChar` with support for length calculation mode when output buffer is NULL.

**Buffer Size Handling**: Conversion functions handle both query mode (return required size) and conversion mode (perform actual conversion) based on output buffer parameters.

Sources: [flare_emu_hooks.py:396-532]()

## Memory Utility Hooks

### Data Manipulation Functions

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `_memcpyHook` | Memory copy | Auto-allocation, bounds checking |
| `_memsetHook` | Memory fill | Pattern replication |
| `_memchrHook` | Memory search | Character finding |
| `_bzeroHook` | Zero fill | POSIX zero operation |

**Memory Copy Safety**: [flare_emu_hooks.py:84-100]() includes comprehensive validation of source and destination regions with automatic allocation for missing destinations.

**Pattern Operations**: [flare_emu_hooks.py:534-547]() demonstrates pattern filling where a single byte value is replicated across a memory region.

Sources: [flare_emu_hooks.py:84-562]()

## Hook Return Value Patterns

### Standard Return Mechanisms

```mermaid
flowchart LR
    subgraph "Return Value Types"
        SUCCESS["Success Cases"]
        ERROR["Error Cases"]
        SPECIAL["Special Values"]
    end
    
    subgraph "Register Writing"
        REG_WRITE["eh.uc.reg_write"]
        RET_REG["eh.regs[\"ret\"]"]
        VALUE["Return Value"]
    end
    
    SUCCESS --> PTR["Pointer Returns"]
    SUCCESS --> COUNT["Count Returns"]
    SUCCESS --> ZERO["Zero (Success)"]
    
    ERROR --> NULL["NULL/Zero"]
    ERROR --> NEG_ONE["-1/0xFFFFFFFF"]
    
    SPECIAL --> HANDLE["Handle Values"]
    SPECIAL --> SIZE["Size Queries"]
    
    PTR --> REG_WRITE
    COUNT --> REG_WRITE
    NULL --> REG_WRITE
    
    REG_WRITE --> RET_REG
    REG_WRITE --> VALUE
```

**Architecture-Aware Returns**: [flare_emu_hooks.py:140-144]() shows how error returns are adjusted for 32-bit vs 64-bit architectures using `eh.size_pointer`.

**Handle Simulation**: [flare_emu_hooks.py:4-5]() demonstrates simple handle value simulation by returning a fixed value (42) for handle-based APIs.

Sources: [flare_emu_hooks.py:4-729]()

## Integration with Emulation Framework

### Hook Registration and Usage

The built-in hooks are designed to be registered with the `EmuHelper` framework through the hook management system. Each hook receives:

- `eh`: EmuHelper instance for memory and register access
- `address`: Address where the hooked function was called
- `argv`: Parsed function arguments
- `funcName`: Name of the hooked function
- `userData`: Optional user-provided data

**Memory Management Integration**: Hooks utilize `EmuHelper` methods like `allocEmuMem()`, `writeEmuMem()`, `getEmuString()`, and `isValidEmuPtr()` for safe memory operations within the emulated environment.

**Register Interface**: All hooks use `eh.uc.reg_write(eh.regs["ret"], value)` to set return values in the appropriate architecture-specific return register.

Sources: [flare_emu_hooks.py:1-729]()

---

# Page: Custom Hook Development

# Custom Hook Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flare_emu.py](flare_emu.py)
- [flare_emu_hooks.py](flare_emu_hooks.py)

</details>



This document provides comprehensive guidance for developing custom hooks within the flare-emu framework. Custom hooks allow developers to extend the emulation capabilities by intercepting and emulating specific function calls during binary analysis and emulation.

For information about the pre-implemented API hooks that come with flare-emu, see [Built-in API Hooks](#4.1). For broader context about the hook system architecture, see [Hook System](#4).

## Hook Function Signature and Contract

Custom hooks in flare-emu follow a standardized function signature that provides access to the emulation state and context. All hook functions must accept five parameters and follow the established contract for proper integration with the emulation framework.

### Function Signature

```python
def custom_hook_function(eh, address, argv, funcName, userData):
    # Hook implementation
    pass
```

### Parameter Descriptions

| Parameter | Type | Description |
|-----------|------|-------------|
| `eh` | `EmuHelper` | The main emulation helper instance providing access to emulator state |
| `address` | `int` | Memory address where the hooked function call occurred |
| `argv` | `list` | List of function arguments extracted from registers/stack |
| `funcName` | `str` | Name of the function being hooked |
| `userData` | `dict` | User-defined data and emulation context information |

### Hook Execution Flow

```mermaid
flowchart TD
    A[Function_Call_Detected] --> B["Extract_Arguments_argv"]
    B --> C["Lookup_Hook_in_apiHooks"]
    C --> D{"Hook_Found?"}
    D -->|Yes| E["Call_Hook_Function"]
    D -->|No| F["Continue_Normal_Execution"]
    E --> G["Hook_Manipulates_State"]
    G --> H["Set_Return_Value"]
    H --> I["Skip_Original_Instruction"]
    I --> J["Continue_Emulation"]
    F --> K["Execute_Original_Function"]
    K --> J
```

**Sources:** [flare_emu.py:715-727](), [flare_emu.py:1470-1482]()

## Hook Registration Methods

The `EmuHelper` class provides the `addApiHook` method for registering custom hooks. This method supports two registration approaches: aliasing existing hooks and registering completely new hook functions.

### Method Signature

The `addApiHook` method in the `EmuHelper` class accepts two parameters:

```python
def addApiHook(self, apiName, hook):
    # Registration logic
    pass
```

### Registration Approaches

#### Aliasing Existing Hooks

```python
# Register a new API name using an existing hook implementation
eh.addApiHook("MyCustomMalloc", "malloc")
```

#### Registering Custom Hook Functions

```python
# Register a completely new hook function
def my_custom_hook(eh, address, argv, funcName, userData):
    # Custom implementation
    eh.uc.reg_write(eh.regs["ret"], custom_value)

eh.addApiHook("MyCustomAPI", my_custom_hook)
```

### Hook Registration Architecture

```mermaid
flowchart LR
    A["addApiHook_Method"] --> B{"Hook_Type?"}
    B -->|String| C["Lookup_Existing_Hook"]
    B -->|Function| D["Register_Function_Directly"]
    C --> E["apiHooks_Dictionary"]
    D --> E
    E --> F["Hook_Available_for_Emulation"]
    
    G["Built_in_Hooks"] --> E
    H["flare_emu_hooks_module"] --> G
```

**Sources:** [flare_emu.py:1470-1482]()

## Custom Hook Implementation Guidelines

Effective custom hooks follow established patterns for state manipulation, memory management, and return value handling. Understanding these patterns ensures hooks integrate seamlessly with the emulation framework.

### State Manipulation Patterns

#### Setting Return Values

```python
def return_value_hook(eh, address, argv, funcName, userData):
    # Set return value in appropriate register
    eh.uc.reg_write(eh.regs["ret"], calculated_value)
```

#### Memory Allocation Hooks

```python
def custom_allocator_hook(eh, address, argv, funcName, userData):
    size = argv[0]
    size = eh._checkMemSize(size, userData)  # Validate size
    allocated_addr = eh.allocEmuMem(size)
    eh.uc.reg_write(eh.regs["ret"], allocated_addr)
```

#### Memory Access Validation

```python
def safe_memory_hook(eh, address, argv, funcName, userData):
    if eh.isValidEmuPtr(argv[0]):
        # Perform memory operations
        data = eh.getEmuString(argv[0])
        # Process data
    else:
        eh.uc.reg_write(eh.regs["ret"], 0)  # Return failure
```

### Memory Management Integration

```mermaid
flowchart TD
    A["Custom_Hook_Called"] --> B["Validate_Memory_Addresses"]
    B --> C{"Memory_Valid?"}
    C -->|Yes| D["Perform_Memory_Operations"]
    C -->|No| E["Allocate_New_Memory"]
    D --> F["Use_EmuHelper_Methods"]
    E --> G["eh.allocEmuMem"]
    F --> H["Set_Return_Value"]
    G --> H
    H --> I["Skip_Original_Instruction"]
    
    J["eh.isValidEmuPtr"] --> B
    K["eh.getEmuString"] --> F
    L["eh.writeEmuMem"] --> F
    M["eh._checkMemSize"] --> G
```

**Sources:** [flare_emu_hooks.py:10-24](), [flare_emu_hooks.py:84-100](), [flare_emu_hooks.py:102-106]()

## Hook Implementation Examples

### Basic Return Value Hook

```python
def get_current_process_hook(eh, address, argv, funcName, userData):
    """Hook that returns a fake process handle"""
    fake_handle = 0x12345678
    eh.uc.reg_write(eh.regs["ret"], fake_handle)
```

### String Processing Hook

```python
def custom_string_length_hook(eh, address, argv, funcName, userData):
    """Custom string length calculation with additional processing"""
    if eh.isValidEmuPtr(argv[0]):
        string_data = eh.getEmuString(argv[0])
        # Custom processing logic
        processed_length = len(string_data) + custom_offset
        eh.uc.reg_write(eh.regs["ret"], processed_length)
    else:
        eh.uc.reg_write(eh.regs["ret"], 0)
```

### Memory Allocation Hook with Tracking

```python
def tracked_malloc_hook(eh, address, argv, funcName, userData):
    """Malloc hook that tracks allocations"""
    size = argv[0]
    size = eh._checkMemSize(size, userData)
    allocated_addr = eh.allocEmuMem(size)
    
    # Track allocation in userData
    if "allocations" not in userData:
        userData["allocations"] = []
    userData["allocations"].append((allocated_addr, size))
    
    eh.uc.reg_write(eh.regs["ret"], allocated_addr)
```

**Sources:** [flare_emu_hooks.py:4-8](), [flare_emu_hooks.py:102-106](), [flare_emu_hooks.py:10-13]()

## Integration with Emulation APIs

Custom hooks integrate with all emulation APIs provided by the `EmuHelper` class. The `hookApis` parameter controls whether hooks are active during emulation.

### Hook Activation Control

| Emulation Method | Hook Support | Parameter |
|------------------|--------------|-----------|
| `emulateRange` | ✓ | `hookApis=True` (default) |
| `iterate` | ✓ | `hookApis=True` (default) |
| `iterateAllPaths` | ✓ | `hookApis=True` (default) |
| `emulateFrom` | ✓ | `hookApis=True` (default) |
| `emulateBytes` | ✗ | Not supported |

### Hook Execution Context

```mermaid
flowchart TD
    A["Emulation_Method_Called"] --> B{"hookApis_Enabled?"}
    B -->|Yes| C["Hook_System_Active"]
    B -->|No| D["Skip_Hook_Processing"]
    C --> E["Instruction_Hook_Triggered"]
    E --> F["Check_Call_Instruction"]
    F --> G{"Is_Hooked_Function?"}
    G -->|Yes| H["Execute_Custom_Hook"]
    G -->|No| I["Normal_Execution"]
    H --> J["_handleApiHooks"]
    J --> K["Custom_Hook_Function"]
    K --> L["skipInstruction"]
    L --> M["Continue_Emulation"]
    I --> M
    D --> M
```

### Hook Context Access

Custom hooks have access to the full emulation context through the `userData` parameter:

| Context Data | Key | Description |
|--------------|-----|-------------|
| Emulator Instance | `"EmuHelper"` | Access to the main emulation helper |
| Current Address | `"currAddr"` | Address of current instruction |
| Instruction Size | `"currAddrSize"` | Size of current instruction |
| Function Context | `"funcStart"`, `"funcEnd"` | Function boundaries |
| Call Information | `"skipCalls"`, `"callHook"` | Call handling configuration |

**Sources:** [flare_emu.py:334-365](), [flare_emu.py:404-508](), [flare_emu.py:731-738]()

## Advanced Hook Techniques

### Dynamic Hook Registration

```python
def setup_dynamic_hooks(eh, target_functions):
    """Register multiple hooks based on analysis results"""
    for func_name, hook_impl in target_functions.items():
        if eh.addApiHook(func_name, hook_impl):
            print(f"Registered hook for {func_name}")
        else:
            print(f"Failed to register hook for {func_name}")
```

### Stateful Hook Implementation

```python
def stateful_hook_factory(initial_state):
    """Create hooks that maintain state across calls"""
    state = {"counter": 0, "data": initial_state}
    
    def stateful_hook(eh, address, argv, funcName, userData):
        state["counter"] += 1
        # Use state information in hook logic
        result = process_with_state(argv, state)
        eh.uc.reg_write(eh.regs["ret"], result)
    
    return stateful_hook
```

### Hook Chaining and Composition

```mermaid
flowchart LR
    A["Original_Function_Call"] --> B["Pre_Hook"]
    B --> C["Main_Hook_Logic"]
    C --> D["Post_Hook"]
    D --> E["Set_Return_Value"]
    E --> F["Continue_Emulation"]
    
    G["State_Validation"] --> B
    H["Logging_Hook"] --> B
    I["Result_Processing"] --> D
    J["Cleanup_Hook"] --> D
```

### Error Handling in Hooks

```python
def robust_hook(eh, address, argv, funcName, userData):
    """Hook with comprehensive error handling"""
    try:
        # Validate arguments
        if len(argv) < required_args:
            eh.logger.error(f"Insufficient arguments for {funcName}")
            eh.uc.reg_write(eh.regs["ret"], error_value)
            return
        
        # Perform hook logic
        result = perform_hook_operation(eh, argv)
        eh.uc.reg_write(eh.regs["ret"], result)
        
    except Exception as e:
        eh.logger.error(f"Hook error in {funcName}: {e}")
        eh.uc.reg_write(eh.regs["ret"], default_error_value)
```

**Sources:** [flare_emu.py:1470-1482](), [flare_emu.py:721-724](), [flare_emu_hooks.py:1-729]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/README.md](tests/README.md)
- [tests/flare_emu_test.py](tests/flare_emu_test.py)

</details>



## Purpose and Scope

The Testing Framework provides comprehensive validation of flare-emu's emulation capabilities across multiple analysis frameworks and binary formats. This framework tests core emulation functions, API hook implementations, and advanced features like code discovery. The testing suite ensures compatibility with IDA Pro, Radare2, and Rizin analysis frameworks while validating emulation accuracy across different architectures.

For information about the core emulation APIs being tested, see [Emulation APIs](#2.3). For details about the hook system validation, see [Hook System](#4).

## Test Categories

The testing framework is organized into four primary test categories, each targeting specific functionality:

```mermaid
graph TB
    subgraph "Core Tests"
        BASIC["flare_emu_test.py<br/>Basic Emulation Testing"]
        HOOKS["flare_emu_test_hooks.py<br/>API Hook Validation"]
        DISCOVERY["flare_emu_test_discovery.py<br/>Code Discovery Testing"] 
        OBJC["objc2_analyzer_test.py<br/>Objective-C Analysis"]
    end
    
    subgraph "Test Targets"
        EMU_RANGE["emulateRange Testing"]
        ITERATE["iterate Testing"]
        MEM_ACCESS["Memory Access Hooks"]
        API_HOOKS["CRT/Windows API Hooks"]
        CODE_DISC["Anti-Disassembly Fixes"]
        OBJC_FEAT["Objective-C Features"]
    end
    
    subgraph "Analysis Framework Support"
        IDA["IDA Pro Testing"]
        R2["Radare2 Testing"] 
        RIZIN["Rizin Testing"]
    end
    
    BASIC --> EMU_RANGE
    BASIC --> ITERATE
    BASIC --> MEM_ACCESS
    HOOKS --> API_HOOKS
    DISCOVERY --> CODE_DISC
    OBJC --> OBJC_FEAT
    
    BASIC --> IDA
    BASIC --> R2
    BASIC --> RIZIN
    HOOKS --> IDA
    DISCOVERY --> IDA
    OBJC --> IDA
```

Sources: [tests/README.md:3-8](), [tests/flare_emu_test.py:1-121]()

### Test Categories Overview

| Test Script | Purpose | Target Features |
|-------------|---------|-----------------|
| `flare_emu_test.py` | Basic emulation validation | `emulateRange`, `iterate`, memory access hooks |
| `flare_emu_test_hooks.py` | API hook correctness | CRT functions, Windows API hooks |
| `flare_emu_test_discovery.py` | Code discovery capabilities | `emulateFrom` with strict mode disabled |
| `objc2_analyzer_test.py` | Objective-C analysis | Objective-C runtime analysis features |

Sources: [tests/README.md:5-8]()

## Test Architecture and Execution Flow

The testing framework follows a structured execution pattern that validates emulation accuracy through multiple verification mechanisms:

```mermaid
flowchart TD
    subgraph "Test Initialization"
        INIT["Test Script Launch"]
        FRAMEWORK["Analysis Framework Detection"]
        BINARY["Test Binary Loading"]
    end
    
    subgraph "EmuHelper Setup"
        EH_INIT["EmuHelper(samplePath)"]
        ARCH_CHECK["Architecture Validation"] 
        FRAMEWORK_BIND["Framework Binding"]
    end
    
    subgraph "Test Execution"
        EMU_RANGE_TEST["emulateRange Validation"]
        ITERATE_TEST["iterate Testing"]
        HOOK_TEST["Hook Function Testing"]
        MEM_HOOK_TEST["Memory Access Hook Testing"]
    end
    
    subgraph "Validation Logic"
        RESULT_CHECK["Result Validation"]
        STRING_MATCH["String Matching"]
        HOOK_VERIFY["Hook Invocation Verification"]
        MEM_ACCESS_VERIFY["Memory Access Pattern Verification"]
    end
    
    INIT --> FRAMEWORK
    FRAMEWORK --> BINARY
    BINARY --> EH_INIT
    EH_INIT --> ARCH_CHECK
    ARCH_CHECK --> FRAMEWORK_BIND
    
    FRAMEWORK_BIND --> EMU_RANGE_TEST
    FRAMEWORK_BIND --> ITERATE_TEST
    FRAMEWORK_BIND --> HOOK_TEST
    FRAMEWORK_BIND --> MEM_HOOK_TEST
    
    EMU_RANGE_TEST --> RESULT_CHECK
    ITERATE_TEST --> STRING_MATCH
    HOOK_TEST --> HOOK_VERIFY
    MEM_HOOK_TEST --> MEM_ACCESS_VERIFY
```

Sources: [tests/flare_emu_test.py:104-121](), [tests/flare_emu_test.py:26-36]()

### Framework Detection Logic

The test framework supports multiple analysis frameworks through conditional initialization:

```mermaid
graph LR
    subgraph "Command Line Arguments"
        NO_ARGS["No Arguments<br/>Default IDA Pro"]
        ONE_ARG["Sample Path<br/>Radare2 Mode"]
        TWO_ARGS["Sample + Flag<br/>Rizin Mode"]
    end
    
    subgraph "EmuHelper Initialization"
        IDA_INIT["EmuHelper()"]
        R2_INIT["EmuHelper(samplePath)"] 
        RIZIN_INIT["EmuHelper(samplePath, isRizin=True)"]
    end
    
    NO_ARGS --> IDA_INIT
    ONE_ARG --> R2_INIT
    TWO_ARGS --> RIZIN_INIT
```

Sources: [tests/flare_emu_test.py:106-114]()

## Test Binaries and Target Architecture

The testing framework includes specialized binaries designed to validate specific emulation capabilities:

| Binary Type | Architecture | Purpose | Test Script |
|-------------|--------------|---------|-------------|
| `flare_emu_test_<arch>` | Mach-O (multi-arch) | Basic emulation testing | `flare_emu_test.py` |
| `flare_emu_winhooks_test_x86.exe` | PE x86 | Windows API hook validation | `flare_emu_test_hooks.py` |
| `objc2_analyzer_test_<arch>` | Mach-O (multi-arch) | Objective-C analysis | `objc2_analyzer_test.py` |
| `flare_emu_test_discovery` | Mach-O | Anti-disassembly testing | `flare_emu_test_discovery.py` |

Sources: [tests/README.md:10-16]()

### Test Function Mapping

```mermaid
graph TB
    subgraph "Test Binary Functions"
        XORCRYPT["_xorCrypt<br/>Decryption Function"]
        PRINTF["printf/_printf<br/>Format String Function"]
        MAIN["_main<br/>Entry Point Function"]
    end
    
    subgraph "Test Validation"
        DECODE_VALID["decode() Validation<br/>testStrings Comparison"]
        PRINTF_VALID["Format String Validation<br/>Pattern Matching"]
        MEM_VALID["Memory Access Validation<br/>get_mov_types Comparison"]
    end
    
    subgraph "Test Hooks"
        CH_HOOK["ch() Call Hook<br/>Function Interception"]
        ITERATE_HOOK["iterateHook()<br/>Printf Monitoring"]
        MEM_ACCESS_HOOK["get_mov_types_hook()<br/>Memory Access Monitoring"]
    end
    
    XORCRYPT --> DECODE_VALID
    PRINTF --> PRINTF_VALID
    MAIN --> MEM_VALID
    
    XORCRYPT --> CH_HOOK
    PRINTF --> ITERATE_HOOK
    MAIN --> MEM_ACCESS_HOOK
```

Sources: [tests/flare_emu_test.py:24](), [tests/flare_emu_test.py:38-47](), [tests/flare_emu_test.py:48-53](), [tests/flare_emu_test.py:69-81]()

## Core Test Implementation Details

### emulateRange Testing

The `emulateRange` functionality is validated through the `_xorCrypt` function test, which verifies correct parameter passing and result extraction:

- **Function**: `decode()` [tests/flare_emu_test.py:26-36]()
- **Validation**: Compares decrypted output against `testStrings` array [tests/flare_emu_test.py:24]()
- **Hook Integration**: Uses `ch()` call hook for verification [tests/flare_emu_test.py:38-47]()

### iterate Testing  

The `iterate` feature validation targets `printf` function calls to ensure proper argument handling:

- **Hook Function**: `iterateHook()` [tests/flare_emu_test.py:48-53]()
- **Validation Logic**: Verifies format string patterns (starts with `%`, ends with `\n`)
- **Framework Adaptation**: Uses `_printf` for IDA Pro, `printf` for Radare2/Rizin [tests/flare_emu_test.py:108-114]()

### Memory Access Hook Testing

Advanced memory access validation compares static analysis results with dynamic emulation hooks:

- **Hook Implementation**: `get_mov_types_hook()` [tests/flare_emu_test.py:69-81]()
- **Static Analysis**: `get_mov_types()` [tests/flare_emu_test.py:83-101]()
- **Validation**: Ensures dynamic hook results match static analysis of `mov` instructions

Sources: [tests/flare_emu_test.py:56-66]()

## Running Tests and Result Interpretation

### Test Execution

Tests are executed as standalone Python scripts with optional command-line arguments for framework selection:

```bash
# IDA Pro testing (default)
python flare_emu_test.py

# Radare2 testing  
python flare_emu_test.py <sample_path>

# Rizin testing
python flare_emu_test.py <sample_path> rizin
```

### Expected Output Patterns

Successful test execution produces specific validation messages:

- **emulateRange Success**: `"emulateRange xorCrypt passed"`
- **iterate Success**: `"printf test passed"`  
- **Memory Hook Success**: `"memory access hook test passed"`
- **Failure Indicators**: Messages starting with `"FAILED:"` followed by specific error descriptions

### Architecture Limitations

Memory access hook testing is currently restricted to x86/AMD64 architectures due to instruction analysis requirements [tests/flare_emu_test.py:118-120]().

Sources: [tests/flare_emu_test.py:104-121](), [tests/README.md:18-19]()

---

# Page: Core Emulation Tests

# Core Emulation Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/flare_emu_test.py](tests/flare_emu_test.py)

</details>



This page documents the core emulation tests that validate the fundamental functionality of flare-emu's emulation capabilities. These tests focus on the basic emulation methods `emulateRange` and `iterate`, along with hook validation mechanisms. For information about API hook-specific tests, see [API Hook Tests](#5.2). For code discovery and anti-disassembly tests, see [Code Discovery Tests](#5.3).

## Test Architecture Overview

The core emulation tests are implemented in a single comprehensive test suite that validates multiple emulation scenarios across different analysis frameworks.

### Test Framework Structure

```mermaid
graph TB
    TestRunner["flare_emu_test.py"]
    
    subgraph "Test Categories"
        EmulateRangeTest["emulateRange Testing"]
        IterateTest["iterate Testing"] 
        MemAccessTest["Memory Access Hook Testing"]
    end
    
    subgraph "Test Functions"
        DecodeFunc["decode()"]
        CallHookFunc["ch()"]
        IterateHookFunc["iterateHook()"]
        MemHookFunc["get_mov_types_hook()"]
        MemAnalysisFunc["get_mov_types()"]
    end
    
    subgraph "Framework Support"
        IDASupport["IDA Pro"]
        RadareSupport["Radare2"] 
        RizinSupport["Rizin"]
    end
    
    TestRunner --> EmulateRangeTest
    TestRunner --> IterateTest
    TestRunner --> MemAccessTest
    
    EmulateRangeTest --> DecodeFunc
    EmulateRangeTest --> CallHookFunc
    
    IterateTest --> IterateHookFunc
    IterateTest --> CallHookFunc
    
    MemAccessTest --> MemHookFunc
    MemAccessTest --> MemAnalysisFunc
    
    TestRunner --> IDASupport
    TestRunner --> RadareSupport
    TestRunner --> RizinSupport
```

**Sources:** [tests/flare_emu_test.py:1-121]()

## EmulateRange Functionality Testing

The `emulateRange` testing validates the ability to emulate a specific function with controlled input parameters and retrieve results from memory.

### XOR Decrypt Test Pattern

```mermaid
graph LR
    TestStrings["testStrings = ['HELLO', 'GOODBYE', 'TEST']"]
    
    subgraph "emulateRange Test Flow"
        DecodeCall["decode(argv)"]
        EmulateRange["myEH.emulateRange()"]
        XorCryptFunc["_xorCrypt function"]
        GetResult["myEH.getEmuString()"]
        Validation["Result validation"]
    end
    
    subgraph "Test Setup"
        EmuHelper["EmuHelper()"]
        GetNameAddr["getNameAddr('_xorCrypt')"]
        RegisterSetup["registers={'arg1':argv[0], 'arg2':argv[1], 'arg3':argv[2], 'arg4':argv[3]}"]
    end
    
    TestStrings --> Validation
    EmuHelper --> DecodeCall
    DecodeCall --> GetNameAddr
    GetNameAddr --> RegisterSetup
    RegisterSetup --> EmulateRange
    EmulateRange --> XorCryptFunc
    XorCryptFunc --> GetResult
    GetResult --> Validation
```

The test validates that:
- Function arguments are correctly passed via registers
- Memory allocated for string arguments is accessible during emulation
- Results can be retrieved from emulated memory
- Decoded strings match expected test values

**Sources:** [tests/flare_emu_test.py:26-36](), [tests/flare_emu_test.py:24](), [tests/flare_emu_test.py:38-46]()

## Iterate Functionality Testing

The `iterate` testing validates path exploration capabilities with function call monitoring and validation hooks.

### Printf Validation Test

```mermaid
graph TB
    subgraph "iterate Test Components"
        IterateCall["eh.iterate()"]
        PrintfAddr["getNameAddr(printfName)"]
        IterateHookFunc["iterateHook()"]
        CallHookFunc["ch()"]
    end
    
    subgraph "Hook Validation Logic"
        FmtStrExtract["getEmuString(argv[0])"]
        FormatCheck["fmtStr[0] == '%' and fmtStr[-1:] == '\n'"]
        TestResult["'printf test passed' or 'FAILED'"]
    end
    
    subgraph "Framework Detection"
        ArgvCheck["len(sys.argv)"]
        IDADefault["printfName = '_printf'"]
        RadareRizin["printfName = 'printf'"]
    end
    
    ArgvCheck --> IDADefault
    ArgvCheck --> RadareRizin
    
    IterateCall --> PrintfAddr
    IterateCall --> IterateHookFunc
    IterateCall --> CallHookFunc
    
    IterateHookFunc --> FmtStrExtract
    FmtStrExtract --> FormatCheck
    FormatCheck --> TestResult
```

The test validates:
- Path exploration correctly identifies function calls
- Hook functions receive proper arguments
- String extraction from emulated memory works correctly
- Format string validation logic functions properly

**Sources:** [tests/flare_emu_test.py:48-53](), [tests/flare_emu_test.py:115-116](), [tests/flare_emu_test.py:106-114]()

## Memory Access Hook Testing

The memory access hook testing compares static analysis results with dynamic emulation hook data to validate instruction-level memory access detection.

### Memory Access Validation Architecture

```mermaid
graph TB
    subgraph "Static Analysis"
        GetMovTypes["get_mov_types()"]
        FuncAnalysis["getFuncStart/End()"]
        InsnAnalysis["getMnem(), getOpndType()"]
        MemOperandTypes["o_mem, o_phrase, o_displ"]
    end
    
    subgraph "Dynamic Hooks"
        MemAccessHook["get_mov_types_hook()"]
        UnicornCallback["UC_MEM_READ, UC_MEM_WRITE"]
        PCCapture["getRegVal('pc')"]
        MovFilter["getMnem(pc).lower() == 'mov'"]
    end
    
    subgraph "Validation"
        ResultComparison["static_results == hook_results"]
        TestOutcome["'memory access hook test passed' or 'FAILED'"]
    end
    
    subgraph "Test Data"
        UserData["userData['mov_types_hook']"]
        MainVA["getNameAddr('_main')"]
    end
    
    MainVA --> GetMovTypes
    MainVA --> MemAccessHook
    
    GetMovTypes --> FuncAnalysis
    FuncAnalysis --> InsnAnalysis
    InsnAnalysis --> MemOperandTypes
    
    MemAccessHook --> UnicornCallback
    UnicornCallback --> PCCapture
    PCCapture --> MovFilter
    MovFilter --> UserData
    
    GetMovTypes --> ResultComparison
    UserData --> ResultComparison
    ResultComparison --> TestOutcome
```

The memory access test validates:
- Static analysis correctly identifies memory-accessing `mov` instructions
- Dynamic hooks capture the same memory access patterns
- Hook callbacks receive accurate program counter values
- Memory access types (read/write) are properly classified

**Sources:** [tests/flare_emu_test.py:56-66](), [tests/flare_emu_test.py:69-81](), [tests/flare_emu_test.py:83-101]()

## Cross-Platform Test Execution

The test suite supports multiple analysis frameworks through conditional initialization and function name resolution.

| Framework | Initialization | Function Names | Support Level |
|-----------|---------------|----------------|---------------|
| IDA Pro | `EmuHelper()` | `_printf`, `_xorCrypt` | Default |
| Radare2 | `EmuHelper(samplePath=sys.argv[1])` | `printf`, `_xorCrypt` | Full |
| Rizin | `EmuHelper(samplePath=sys.argv[1], isRizin=True)` | `printf`, `_xorCrypt` | Full |

### Architecture-Specific Testing

```mermaid
graph LR
    ArchCheck["eh.arch == UC_ARCH_X86"]
    MemoryTest["test_memory_access_hook(eh)"]
    SkipTest["Skip memory access test"]
    
    ArchCheck -->|"True"| MemoryTest
    ArchCheck -->|"False"| SkipTest
```

Memory access hook testing is currently limited to x86/AMD64 architectures due to instruction analysis requirements.

**Sources:** [tests/flare_emu_test.py:104-121](), [tests/flare_emu_test.py:118-120]()

---

# Page: API Hook Tests

# API Hook Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/flare_emu_test_hooks.py](tests/flare_emu_test_hooks.py)

</details>



This document covers the API hook testing framework that validates the correctness of built-in API hooks and custom hook functionality within flare-emu. These tests ensure that the hook system properly intercepts function calls and produces expected outputs for various Windows API functions and C runtime library functions.

For information about the hook system implementation itself, see [Built-in API Hooks](#4.1) and [Custom Hook Development](#4.2). For broader testing coverage, see [Core Emulation Tests](#5.1).

## Purpose and Test Coverage

The API hook tests validate that flare-emu's hook system correctly emulates the behavior of intercepted functions. The test suite covers three main categories of API functions:

| Category | Functions Tested | Purpose |
|----------|------------------|---------|
| **Memory Management** | `HeapAlloc`, `HeapReAlloc`, `LocalAlloc`, `LocalReAlloc`, `VirtualAllocEx`, `malloc`, `calloc` | Verify memory allocation and reallocation behavior |
| **String Operations** | `strcpy`, `lstrcpy`, `strlen`, `strnlen`, `strcmp`, `stricmp`, `strncmp`, `strnicmp`, `strcat`, `strlwr`, `strdup` | Test ASCII string manipulation functions |
| **Wide Character Operations** | `wcslen`, `wcsnlen`, `wcscmp`, `wcsicmp`, `wcsncmp`, `wcsnicmp`, `wcschr`, `wcsrchr`, `wcscat`, `wcslwr`, `wcsdup` | Test Unicode string manipulation functions |
| **Character Conversion** | `MultiByteToWideChar`, `WideCharToMultiByte`, `mbstowcs`, `mbtowc` | Validate character encoding conversions |

Sources: [tests/flare_emu_test_hooks.py:24-64]()

## Test Framework Architecture

The hook testing framework uses a callback-based approach where the `iterate` function calls a target function (typically `printf`) with various parameters, and hook callbacks validate the results.

```mermaid
graph TD
    MainTest[Main Test Runner] --> SetupPhase["Setup Phase"]
    SetupPhase --> ConfigureTarget["eh.analysisHelper.setName(0x41141a, 'printf')"]
    SetupPhase --> InitializeIterate["eh.iterate(printf_addr, iterateHook)"]
    
    InitializeIterate --> IterateCallback["iterateHook Function"]
    IterateCallback --> ExtractTestString["eh.getEmuString(argv[0])"]
    ExtractTestString --> MatchTest["Match against tests dictionary"]
    
    MatchTest --> ValidateResults["Validate Expected vs Actual"]
    ValidateResults --> CompareTypes["Compare String/Bytes/Integers"]
    CompareTypes --> ReportResults["Print PASSED/FAILED"]
    
    MainTest --> CustomHookPhase["Custom Hook Testing"]
    CustomHookPhase --> AddCustomHook["eh.addApiHook('wcsdup', wcsdupHook)"]
    AddCustomHook --> RerunIterate["Re-run iterate with custom hooks"]
    RerunIterate --> VerifyHookCalled["Check eh.hookCalled flag"]
    
    style IterateCallback fill:#e1f5fe
    style ValidateResults fill:#f3e5f5
    style VerifyHookCalled fill:#e8f5e8
```

**Test Framework Flow**

Sources: [tests/flare_emu_test_hooks.py:100-118]()

## Test Data Structure

The test validation relies on a comprehensive test dictionary that maps test descriptions to expected outputs:

```mermaid
graph LR
    TestDict["tests Dictionary"] --> StringTests["String Function Tests"]
    TestDict --> MemoryTests["Memory Allocation Tests"]
    TestDict --> ConversionTests["Character Conversion Tests"]
    
    StringTests --> strcpy_test["strcpy to HeapAlloc: ['this is a test']"]
    StringTests --> strlen_test["strlen: ['this is a test', 14]"]
    StringTests --> strcmp_test["strcmp: ['this is a test', 'this is a test', 0]"]
    
    MemoryTests --> malloc_test["malloc\\r\\n: ['this'.encode('utf-16')]"]
    MemoryTests --> calloc_test["calloc: ['this'.encode('utf-16')]"]
    
    ConversionTests --> mbtwc_test["MultiByteToWideChar\\r\\n: ['this is a test'.encode('utf-16'), 15]"]
    ConversionTests --> wctmb_test["WideCharToMultiByte\\r\\n: ['this is a test', 15]"]
    
    style TestDict fill:#fff3e0
    style StringTests fill:#e8f5e8
    style MemoryTests fill:#e1f5fe
    style ConversionTests fill:#f3e5f5
```

**Test Data Organization**

Sources: [tests/flare_emu_test_hooks.py:24-64]()

## Validation Methodology

The `iterateHook` function implements a sophisticated validation system that handles different data types and encoding formats:

### String Validation Process

```mermaid
flowchart TD
    ExtractString["eh.getEmuString(argv[0])"] --> MatchTest["Find matching test in dictionary"]
    MatchTest --> IterateParams["Iterate through expected parameters"]
    
    IterateParams --> CheckType{"Parameter Type?"}
    CheckType -->|"bytes or str"| CheckEncoding{"UTF-16 encoded?"}
    CheckType -->|"integer"| CompareInt["Direct integer comparison"]
    
    CheckEncoding -->|"Yes (\\xff\\xfe prefix)"| GetWideString["eh.getEmuWideString(argv[i+1])"]
    CheckEncoding -->|"No"| GetString["eh.getEmuString(argv[i+1]).decode('latin1')"]
    
    GetWideString --> CompareResult["Compare expected vs actual"]
    GetString --> CompareResult
    CompareInt --> CompareResult
    
    CompareResult --> Success["Match: Continue to next parameter"]
    CompareResult --> Failure["FAILED: Print mismatch details"]
    
    Success --> MoreParams{"More parameters?"}
    MoreParams -->|"Yes"| IterateParams
    MoreParams -->|"No"| TestComplete["Test Complete"]
    
    style CheckType fill:#fff3e0
    style CompareResult fill:#f3e5f5
    style Failure fill:#ffebee
    style Success fill:#e8f5e8
```

**Parameter Validation Logic**

Sources: [tests/flare_emu_test_hooks.py:66-86]()

## Custom Hook Testing

The test framework validates custom hook functionality by implementing a replacement `wcsdupHook` function:

### Custom Hook Implementation

The `wcsdupHook` demonstrates proper custom hook structure:

- **Parameter Validation**: Checks if input pointer is valid using `eh.isValidEmuPtr(argv[0])`
- **Memory Allocation**: Uses `eh.allocEmuMem()` to allocate emulation memory
- **Memory Writing**: Writes test data using `eh.uc.mem_write()`
- **Return Value**: Sets return register using `eh.uc.reg_write(eh.regs["ret"], memAddr)`
- **Hook Tracking**: Sets `eh.hookCalled = True` to verify hook execution

### Custom Hook Verification Process

```mermaid
graph TD
    AddHook["eh.addApiHook('wcsdup', wcsdupHook)"] --> RerunTest["Re-execute iterate() with custom hook"]
    RerunTest --> CheckFlag{"eh.hookCalled exists?"}
    
    CheckFlag -->|"Yes"| HookSuccess["Custom hook successfully called"]
    CheckFlag -->|"No"| HookFailure["FAILED: addApiHook hook not called"]
    
    HookSuccess --> ValidateOutput["Validate hook output matches expected"]
    HookFailure --> TestFailed["Test reports failure"]
    
    style AddHook fill:#e1f5fe
    style HookSuccess fill:#e8f5e8
    style HookFailure fill:#ffebee
    style ValidateOutput fill:#f3e5f5
```

**Custom Hook Validation Flow**

Sources: [tests/flare_emu_test_hooks.py:88-118]()

## Running the Tests

The test script supports both IDA Pro and Radare2 environments:

### Basic Execution
```bash
# Run with current analysis framework (IDA Pro/Radare2)
python tests/flare_emu_test_hooks.py
```

### With Sample Binary
```bash
# Run with specific sample for Radare2 support
python tests/flare_emu_test_hooks.py /path/to/sample.exe
```

The test automatically:
1. Initializes `EmuHelper` with appropriate analysis framework
2. Configures target function names (`printf` at address `0x41141a`)
3. Executes hook validation tests
4. Tests custom hook functionality
5. Reports results for each test case

## Test Output Format

The tests provide detailed output showing:

- **Test Identification**: Each test case name (e.g., "strcpy to HeapAlloc", "strlen")
- **Success Cases**: Silent continuation to next test
- **Failure Cases**: "FAILED: [actual] does not match expected result [expected]"
- **Missing Tests**: "[test_string]: test not found"
- **Custom Hook Status**: Confirmation that custom hooks were called

Sources: [tests/flare_emu_test_hooks.py:70-86](), [tests/flare_emu_test_hooks.py:116-117]()

---

# Page: Code Discovery Tests

# Code Discovery Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/flare_emu_test_discovery](tests/flare_emu_test_discovery)
- [tests/flare_emu_test_discovery.py](tests/flare_emu_test_discovery.py)

</details>



## Purpose and Scope

The code discovery tests validate flare-emu's ability to automatically detect and fix anti-disassembly techniques during emulation. These tests specifically target the framework's capability to identify obfuscated code patterns and repair them to enable proper static analysis. This functionality is distinct from basic emulation testing (see [Core Emulation Tests](#5.1)) and API hook validation (see [API Hook Tests](#5.2)).

The primary test validates the `strict=False` parameter in emulation methods, which enables automatic code discovery and anti-disassembly fix capabilities.

## Test Overview

The code discovery test suite consists of a single specialized test that verifies flare-emu's ability to detect and repair anti-disassembly tricks in executable code. The test uses a purpose-built Mach-O binary containing intentional obfuscation patterns.

### Test Components

| Component | File | Purpose |
|-----------|------|---------|
| Test Script | `tests/flare_emu_test_discovery.py` | Main test execution logic |
| Test Binary | `tests/flare_emu_test_discovery` | Mach-O executable with anti-disassembly tricks |

**Test Execution Flow**

```mermaid
flowchart TD
    A["flare_emu_test_discovery.py"] --> B["EmuHelper()"]
    B --> C["emulateFrom(_main, strict=False)"]
    C --> D["Scan Instructions"]
    D --> E["Count Fixed Anti-Disassembly"]
    E --> F{"fixCnt == 2?"}
    F -->|Yes| G["PASSED"]
    F -->|No| H["FAILED"]
    
    I["flare_emu_test_discovery binary"] --> C
    
    C --> J["Unicorn Engine Emulation"]
    J --> K["Anti-Disassembly Detection"]
    K --> L["Code Pattern Repair"]
    L --> D
```

Sources: [tests/flare_emu_test_discovery.py:1-33]()

## Anti-Disassembly Fix Testing

The core functionality being tested is flare-emu's ability to automatically detect and repair common anti-disassembly techniques during emulation. This feature is enabled by setting the `strict` parameter to `False` in emulation methods.

### Test Implementation

The test follows this pattern:

1. **Initialization**: Creates an `EmuHelper` instance
2. **Emulation**: Calls `emulateFrom` with `strict=False` to enable anti-disassembly fixes
3. **Validation**: Scans the code to verify fixes were applied
4. **Counting**: Expects exactly 2 anti-disassembly patterns to be fixed

```mermaid
flowchart LR
    A["idc.get_name_ea_simple('_main')"] --> B["eh.emulateFrom(addr, strict=False)"]
    B --> C["Anti-Disassembly Detection"]
    C --> D["Pattern Recognition"]
    D --> E["Code Repair"]
    E --> F["Fixed Instructions"]
    
    G["Original Obfuscated Code"] --> C
    F --> H["Scannable Instructions"]
```

Sources: [tests/flare_emu_test_discovery.py:12-13]()

### Fix Detection Logic

The test validates fixes by scanning for specific instruction patterns:

- **Target Pattern**: Empty instruction mnemonic followed by `lea` instruction
- **Expected Count**: Exactly 2 fixes (`fixCnt = 2`)
- **Scan Range**: From function start to maximum effective address

The detection logic iterates through instructions using IDA Pro APIs:

```mermaid
graph TD
    A["start = get_func_attr(FUNCATTR_START)"] --> B["end = get_inf_attr(INF_MAX_EA)"]
    B --> C["addr = start"]
    C --> D["fixed = 0"]
    D --> E{"addr < end?"}
    E -->|Yes| F["print_insn_mnem(addr) == ''"]
    F -->|Yes| G["print_insn_mnem(addr+1) == 'lea'"]
    G -->|Yes| H["fixed += 1"]
    H --> I{"fixed == fixCnt?"}
    I -->|Yes| J["Break Loop"]
    I -->|No| K["addr = next_head(addr)"]
    K --> E
    E -->|No| L["Validation Complete"]
    F -->|No| K
    G -->|No| K
```

Sources: [tests/flare_emu_test_discovery.py:16-27]()

## Test Binary Structure

The test binary `flare_emu_test_discovery` is a Mach-O executable containing deliberately placed anti-disassembly techniques for testing purposes.

### Binary Characteristics

| Property | Value |
|----------|-------|
| Format | Mach-O 64-bit executable |
| Architecture | x86_64 |
| Entry Point | `_main` function |
| Anti-Disassembly Count | 2 patterns |

### Embedded Anti-Disassembly Patterns

The binary contains specific obfuscation techniques that create invalid or misleading disassembly:

```mermaid
graph TB
    A["_main Function"] --> B["Normal Instructions"]
    B --> C["Anti-Disassembly Pattern 1"]
    C --> D["Obfuscated Code Section"]
    D --> E["Anti-Disassembly Pattern 2"]
    E --> F["More Normal Instructions"]
    F --> G["Function Exit"]
    
    H["Expected After Fix"] --> I["_main Function"]
    I --> J["Normal Instructions"]
    J --> K["Fixed Pattern 1 (lea instruction)"]
    K --> L["Readable Code Section"]
    L --> M["Fixed Pattern 2 (lea instruction)"]
    M --> N["More Normal Instructions"]
    N --> O["Function Exit"]
```

Sources: [tests/flare_emu_test_discovery:1-4]()

## Test Execution Flow

The test execution involves coordination between IDA Pro APIs and flare-emu's emulation engine to detect and repair code obfuscation.

### Execution Sequence

```mermaid
sequenceDiagram
    participant T as "Test Script"
    participant IDA as "IDA Pro APIs"
    participant EH as "EmuHelper"
    participant UC as "Unicorn Engine"
    
    T->>IDA: get_name_ea_simple("_main")
    IDA-->>T: main_address
    T->>EH: EmuHelper()
    T->>EH: emulateFrom(main_address, strict=False)
    EH->>UC: Start emulation with fix mode
    UC->>UC: Detect anti-disassembly patterns
    UC->>UC: Apply code fixes
    UC-->>EH: Emulation complete
    EH-->>T: Return control
    T->>IDA: get_func_attr(FUNCATTR_START)
    T->>IDA: Scan instructions for fixes
    IDA-->>T: Instruction data
    T->>T: Count fixed patterns
    T->>T: Validate fix count == 2
```

Sources: [tests/flare_emu_test_discovery.py:10-32]()

### Integration Points

The test relies on several key integration points:

| Component | Function | Purpose |
|-----------|----------|---------|
| `idc.get_name_ea_simple` | Address resolution | Find `_main` function entry point |
| `EmuHelper.emulateFrom` | Emulation control | Execute with anti-disassembly fixes |
| `idc.print_insn_mnem` | Instruction analysis | Detect fixed instruction patterns |
| `idc.next_head` | Code traversal | Iterate through instructions |

## Results Validation

The test validates success by confirming that exactly 2 anti-disassembly patterns were detected and fixed during emulation.

### Success Criteria

- **Fixed Pattern Count**: Must equal `fixCnt = 2`
- **Pattern Recognition**: Empty mnemonic followed by `lea` instruction
- **Test Output**: "tests PASSED!" message

### Failure Conditions

- **Insufficient Fixes**: Less than 2 patterns fixed
- **Excessive Fixes**: More than 2 patterns fixed  
- **Pattern Mismatch**: Different instruction patterns than expected

The validation logic provides binary pass/fail results:

```mermaid
graph LR
    A["Scan Complete"] --> B{"fixed == fixCnt?"}
    B -->|Yes| C["print('tests PASSED!')"]
    B -->|No| D["print('tests FAILED!')"]
```

Sources: [tests/flare_emu_test_discovery.py:28-31]()

---

# Page: Examples and Applications

# Examples and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rename_dynamic_imports.py](rename_dynamic_imports.py)

</details>



This document provides practical examples and real-world applications of flare-emu, demonstrating common usage patterns and implementation strategies across different reverse engineering scenarios. The examples showcase how to leverage flare-emu's APIs for automated analysis tasks, with working code patterns that can be adapted for various malware analysis workflows.

For detailed implementation of a specific dynamic import analysis script, see [Dynamic Import Renaming](#6.1).

## Application Categories

flare-emu supports several major categories of automated analysis applications:

| Category | Primary APIs | Common Use Cases |
|----------|-------------|------------------|
| String Decryption | `iterate`, `emulateRange` | Bulk decryption of encrypted strings |
| Dynamic Analysis | `emulateFrom`, `iterateAllPaths` | Code coverage and path exploration |
| API Resolution | `emulateRange` with hooks | Dynamic import resolution and naming |
| Shellcode Analysis | `emulateBytes` | Standalone code emulation |
| Code Discovery | `emulateFrom` with `strict=False` | Anti-disassembly bypass |

Sources: [README.md:31-62](), [README.md:131-171]()

## String Decryption Analysis Pattern

The most common application pattern involves automated string decryption across multiple call sites. This pattern demonstrates the core `iterate` and `emulateRange` API usage.

### Analysis Flow Diagram

```mermaid
flowchart TD
    START["Analysis Start"] --> IDENTIFY["Identify decryptString function"]
    IDENTIFY --> SETUP["Create EmuHelper instance"]
    SETUP --> ITERATE["eh.iterate(target, callback)"]
    
    ITERATE --> CALLBACK["iterateCallback execution"]
    CALLBACK --> DECRYPT["decrypt() function call"]
    DECRYPT --> EMULATE["myEH.emulateRange()"]
    EMULATE --> EXTRACT["myEH.getEmuString()"]
    EXTRACT --> COMMENT["eh.analysisHelper.setComment()"]
    
    COMMENT --> NEXT{"More xrefs?"}
    NEXT -->|Yes| CALLBACK
    NEXT -->|No| END["Analysis Complete"]
    
    subgraph "Function Prototypes"
        PROTO1["iterateCallback(eh, address, argv, userData)"]
        PROTO2["decrypt(argv) -> string"]
    end
```

### Implementation Structure

The string decryption pattern follows a consistent structure across analysis frameworks:

```mermaid
graph TB
    subgraph "Main Analysis Loop"
        EH1["eh = flare_emu.EmuHelper()"]
        ITER["eh.iterate(target_addr, iterateCallback)"]
    end
    
    subgraph "Callback Processing"
        CB["iterateCallback(eh, address, argv, userData)"]
        DEC["decrypt(argv)"]
        CMT["eh.analysisHelper.setComment()"]
    end
    
    subgraph "Emulation Execution"
        EH2["myEH = flare_emu.EmuHelper()"]
        EMU["myEH.emulateRange(addr, registers={})"]
        STR["myEH.getEmuString(ptr)"]
    end
    
    EH1 --> ITER
    ITER --> CB
    CB --> DEC
    DEC --> EH2
    EH2 --> EMU
    EMU --> STR
    STR --> CMT
    CMT --> CB
```

Sources: [README.md:37-61](), [README.md:77-103](), [README.md:108-127]()

## Cross-Framework Implementation Patterns

flare-emu provides consistent APIs across IDA Pro, Radare2, and Rizin, with framework-specific initialization patterns:

### Framework Initialization Patterns

| Framework | Initialization Pattern | Key Differences |
|-----------|----------------------|-----------------|
| IDA Pro | `flare_emu.EmuHelper()` | Direct instantiation, uses active IDB |
| Radare2 | `flare_emu.EmuHelper(samplePath=sys.argv[1])` | Requires sample path, uses r2pipe |
| Rizin | `flare_emu.EmuHelper(samplePath=sys.argv[1], isRizin=True)` | Requires sample path and rizin flag |

### Argument Passing Conventions

```mermaid
graph LR
    subgraph "x86_64 Architecture"
        REG["registers={'arg1': val1, 'arg2': val2}"]
    end
    
    subgraph "x86 Architecture"
        STACK["stack=[0, val1, val2, val3]"]
        NOTE["First element is return address"]
    end
    
    subgraph "emulateRange API"
        API["emulateRange(addr, registers=REG)"]
        API2["emulateRange(addr, stack=STACK)"]
    end
    
    REG --> API
    STACK --> API2
```

Sources: [README.md:61](), [README.md:77-89](), [README.md:112-127]()

## Advanced Hook Integration Patterns

Complex analysis scenarios require sophisticated hook implementations for tracking state and intercepting function calls.

### Hook Architecture

```mermaid
graph TB
    subgraph "Hook Types"
        IH["instructionHook(uc, address, size, userData)"]
        CH["callHook(address, argv, funcName, userData)"]
        MH["memAccessHook(uc, accessType, addr, size, value, userData)"]
    end
    
    subgraph "State Management"
        UD["userData dictionary"]
        EH["userData['EmuHelper']"]
        STATE["userData['custom_state']"]
    end
    
    subgraph "Emulation Control"
        SKIP["eh.skipInstruction(userData)"]
        STOP["eh.stopEmulation(userData)"]
        PC["eh.changeProgramCounter(userData, newAddr)"]
    end
    
    IH --> UD
    CH --> UD
    MH --> UD
    
    UD --> EH
    UD --> STATE
    
    IH --> SKIP
    CH --> STOP
    IH --> PC
```

### Dynamic Import Analysis Hook Pattern

The `rename_dynamic_imports.py` script demonstrates advanced hook usage for tracking `GetProcAddress` calls and naming global variables:

```mermaid
sequenceDiagram
    participant E as "Emulation Engine"
    participant CH as "callHook"
    participant IH as "instructionHook" 
    participant UD as "userData"
    participant IDA as "IDA Pro APIs"
    
    E->>CH: GetProcAddress call detected
    CH->>E: Extract import name from argv[1]
    CH->>UD: Store import name in userData["imp"]
    CH->>E: Set return value to 1
    
    E->>IH: Process subsequent mov instruction
    IH->>E: Check if mov targets dword_ variable
    IH->>UD: Retrieve stored import name
    IH->>IDA: Rename variable using makeName()
    IH->>UD: Clear userData["imp"]
```

Sources: [rename_dynamic_imports.py:36-64]()

## Common API Usage Patterns

### Range-Based Emulation Pattern

```mermaid
graph TD
    subgraph "emulateRange Pattern"
        START["Function entry point"]
        SETUP["Configure registers/stack"]
        EMULATE["Execute function"]
        EXTRACT["Extract results"]
    end
    
    subgraph "Configuration Options"
        REGS["registers={'arg1': value}"]
        STACK["stack=[ret_addr, arg1, arg2]"]
        HOOKS["instructionHook, callHook"]
        OPTS["skipCalls=True, hookApis=True"]
    end
    
    START --> SETUP
    SETUP --> EMULATE
    EMULATE --> EXTRACT
    
    REGS --> SETUP
    STACK --> SETUP
    HOOKS --> EMULATE
    OPTS --> EMULATE
```

### Iterative Analysis Pattern

```mermaid
graph TD
    subgraph "iterate/iterateAllPaths Pattern"
        TARGET["Target function/address"]
        XREFS["Collect cross-references"]
        EMULATE["Emulate to each target"]
        CALLBACK["Execute targetCallback"]
    end
    
    subgraph "Callback Processing"
        ARGS["Extract function arguments"]
        PROCESS["Process/analyze arguments"]
        RESULT["Store/comment results"]
    end
    
    TARGET --> XREFS
    XREFS --> EMULATE
    EMULATE --> CALLBACK
    CALLBACK --> ARGS
    ARGS --> PROCESS
    PROCESS --> RESULT
```

Sources: [README.md:131-170](), [README.md:37-61]()

## Memory and Data Extraction Utilities

flare-emu provides comprehensive utilities for extracting data from emulated memory:

| Utility Function | Purpose | Return Type |
|------------------|---------|-------------|
| `getEmuString(address)` | Extract null-terminated string | string |
| `getEmuWideString(address)` | Extract wide character string | string |
| `getEmuBytes(address, length)` | Extract raw bytes | bytes |
| `getEmuPtr(address)` | Extract pointer value | integer |
| `writeEmuPtr(address, value)` | Write pointer value | None |
| `allocEmuMem(size, addr=None)` | Allocate emulation memory | address |

### Memory Management Pattern

```mermaid
graph LR
    subgraph "Memory Operations"
        ALLOC["allocEmuMem(size)"]
        WRITE["writeEmuPtr(addr, value)"]
        READ["getEmuString(addr)"]
        CHECK["isValidEmuPtr(addr)"]
    end
    
    subgraph "Data Extraction"
        STR["String data"]
        WIDE["Wide string data"]
        RAW["Raw bytes"]
        PTR["Pointer values"]
    end
    
    ALLOC --> WRITE
    WRITE --> READ
    READ --> STR
    READ --> WIDE
    READ --> RAW
    READ --> PTR
    CHECK --> READ
```

Sources: [README.md:173-208]()

---

# Page: Dynamic Import Renaming

# Dynamic Import Renaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rename_dynamic_imports.py](rename_dynamic_imports.py)

</details>



This page documents the `rename_dynamic_imports.py` script, which serves as a practical example of flare-emu usage for automated reverse engineering analysis. The script demonstrates how to use instruction and call hooks to track dynamic import resolution and automatically rename variables in IDA Pro based on runtime behavior.

For information about the core hook system that enables this functionality, see [Built-in API Hooks](#4.1) and [Custom Hook Development](#4.2). For details about the underlying emulation framework, see [Core Framework](#2).

## Purpose and Problem Solved

The script addresses a common reverse engineering challenge: when malware or obfuscated binaries dynamically resolve API imports using `GetProcAddress`, the global variables storing these function pointers are typically given generic names like `dword_401000` by disassemblers. This makes analysis difficult as the purpose of each variable is unclear.

The dynamic import renaming script solves this by:
- Emulating the code that performs dynamic import resolution
- Tracking calls to `GetProcAddress` to capture import names
- Monitoring when resolved function pointers are stored in global variables
- Automatically renaming those variables with meaningful names

## Script Workflow

```mermaid
flowchart TD
    START["Script Start"] --> INPUT["User Input: Start/End Addresses"]
    INPUT --> SETUP["Setup EmuHelper with Hooks"]
    SETUP --> EMULATE["emulateRange() Execution"]
    
    subgraph "During Emulation"
        EMULATE --> CALL_HOOK["callHook() Detects GetProcAddress"]
        CALL_HOOK --> SAVE_NAME["Save Import Name in userData"]
        SAVE_NAME --> CONTINUE["Continue Emulation"]
        CONTINUE --> INST_HOOK["instructionHook() Detects mov to dword_"]
        INST_HOOK --> RENAME["Rename Variable with Import Name"]
        RENAME --> CONTINUE
    end
    
    CONTINUE --> END["Emulation Complete"]
    
    style CALL_HOOK fill:#e1f5fe
    style INST_HOOK fill:#e8f5e8
    style RENAME fill:#fff3e0
```

Sources: [rename_dynamic_imports.py:67-79]()

## Key Components

### User Interface and Setup

The script begins by prompting the user for emulation boundaries and validating the input addresses:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Address Input | Get start/end addresses from user | [rename_dynamic_imports.py:69-72]() |
| Address Validation | Ensure addresses are within IDB range | [rename_dynamic_imports.py:73-79]() |
| EmuHelper Setup | Initialize emulation with custom hooks | [rename_dynamic_imports.py:68,77]() |

### Hook Functions

The script implements two critical hook functions that work together to track dynamic import resolution:

#### Call Hook Function
```mermaid
graph TD
    CALL_ENTRY["callHook() Entry"] --> CHECK_FUNC["Check if funcName == 'GetProcAddress'"]
    CHECK_FUNC -->|Yes| GET_ARG["Extract argv[1] using getEmuString()"]
    CHECK_FUNC -->|No| RETURN["Return"]
    GET_ARG --> VALIDATE["Check string length > 2"]
    VALIDATE -->|Valid| SAVE["Store in userData['imp']"]
    VALIDATE -->|Invalid| SET_RET["Set return value to 1"]
    SAVE --> SET_RET
    SET_RET --> RETURN
```

Sources: [rename_dynamic_imports.py:51-64]()

#### Instruction Hook Function
```mermaid
graph TD
    INST_ENTRY["instructionHook() Entry"] --> CHECK_MOV["Check if instruction is 'mov'"]
    CHECK_MOV -->|Yes| CHECK_OPERAND["Check operand type == 2 (memory)"]
    CHECK_MOV -->|No| RETURN["Return"]
    CHECK_OPERAND -->|Yes| CHECK_NAME["Check if name starts with 'dword_'"]
    CHECK_OPERAND -->|No| RETURN
    CHECK_NAME -->|Yes| CHECK_IMP["Check if userData['imp'] exists"]
    CHECK_NAME -->|No| RETURN
    CHECK_IMP -->|Yes| RENAME_VAR["Call makeName() to rename variable"]
    CHECK_IMP -->|No| RETURN
    RENAME_VAR --> DELETE_IMP["Delete userData['imp']"]
    DELETE_IMP --> RETURN
```

Sources: [rename_dynamic_imports.py:36-48]()

### Variable Naming System

The `makeName` function ensures unique variable names by implementing a collision avoidance mechanism:

| Step | Action | Code Reference |
|------|--------|----------------|
| 1 | Get all existing names in IDB | [rename_dynamic_imports.py:26]() |
| 2 | Check for name conflicts | [rename_dynamic_imports.py:29-31]() |
| 3 | Append incrementing suffix if needed | [rename_dynamic_imports.py:30-31]() |
| 4 | Apply name using IDA API | [rename_dynamic_imports.py:33]() |

## Implementation Details

### Hook Integration with Emulation

The script demonstrates the integration between flare-emu's hook system and the Unicorn Engine:

```mermaid
sequenceDiagram
    participant U as "User Script"
    participant E as "EmuHelper"
    participant UC as "Unicorn Engine"
    participant H as "Hook Functions"
    
    U->>E: emulateRange(sVa, eVa, hooks)
    E->>UC: Start emulation
    
    loop During Emulation
        UC->>H: callHook(GetProcAddress)
        H->>E: getEmuString(argv[1])
        H->>H: Store import name
        
        UC->>H: instructionHook(mov instruction)
        H->>H: Check for dword_ target
        H->>U: makeName() if conditions met
    end
    
    UC->>E: Emulation complete
    E->>U: Return emulation result
```

Sources: [rename_dynamic_imports.py:77](), [rename_dynamic_imports.py:51-64](), [rename_dynamic_imports.py:36-48]()

### Error Handling and Emulation Control

Both hook functions implement error handling and emulation control mechanisms:

- **Exception Handling**: All hook functions use try-catch blocks to prevent crashes during emulation [rename_dynamic_imports.py:46-48](), [rename_dynamic_imports.py:62-64]()
- **Emulation Termination**: Hooks can call `eh.stopEmulation(userData)` to halt emulation on errors
- **Return Value Management**: The call hook sets appropriate return values for `GetProcAddress` to continue emulation flow [rename_dynamic_imports.py:60]()

## Usage Instructions

1. **Load the script** in IDA Pro with flare-emu installed
2. **Navigate** to the function containing dynamic import resolution code  
3. **Execute the script** - it will prompt for start and end addresses
4. **Specify start address** (hex format) where dynamic import resolution begins
5. **Specify end address** (hex format) or 0 to emulate to end of function
6. **Review results** - global variables will be automatically renamed with import names

The script validates that provided addresses are within the IDB address range before beginning emulation [rename_dynamic_imports.py:73-76]().

Sources: [rename_dynamic_imports.py:67-79]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE-APACHE.TXT](LICENSE-APACHE.TXT)
- [tests/README.md](tests/README.md)

</details>



This document provides guidance for developers who want to contribute to or extend the flare-emu framework. It covers the development environment setup, code architecture, testing procedures, and contribution guidelines.

For information about using flare-emu in your analysis workflows, see [Examples and Applications](#6). For details about the core framework implementation, see [Core Framework](#2).

## Development Environment Setup

The flare-emu framework is designed to work within existing reverse engineering environments and requires specific dependencies for development and testing.

### Prerequisites

The development environment requires:

| Component | Purpose | Integration |
|-----------|---------|-------------|
| Python 3.x | Core runtime | Required for all components |
| Unicorn Engine | Emulation backend | Core dependency for `EmuHelper` |
| IDA Pro | Analysis framework | Optional, for `IdaProAnalysisHelper` testing |
| Radare2 + r2pipe | Analysis framework | Optional, for `Radare2AnalysisHelper` testing |
| Rizin + rzpipe | Analysis framework | Optional, for `RizinAnalysisHelper` testing |

### Repository Structure

```mermaid
graph TD
    ROOT["flare-emu/"]
    ROOT --> CORE["flare_emu.py"]
    ROOT --> IDA["flare_emu_ida.py"]
    ROOT --> R2["flare_emu_radare.py"]
    ROOT --> RZ["flare_emu_rizin.py"]
    ROOT --> HOOKS["flare_emu_hooks.py"]
    ROOT --> TESTS["tests/"]
    ROOT --> EXAMPLES["rename_dynamic_imports.py"]
    ROOT --> LICENSE["LICENSE-APACHE.TXT"]
    
    TESTS --> TEST_CORE["flare_emu_test.py"]
    TESTS --> TEST_HOOKS["flare_emu_test_hooks.py"]
    TESTS --> TEST_OBJC["objc2_analyzer_test.py"]
    TESTS --> TEST_DISC["flare_emu_test_discovery.py"]
    TESTS --> TEST_README["README.md"]
    TESTS --> BINARIES["Test Binaries"]
    
    BINARIES --> MACHO["flare_emu_test_<arch>"]
    BINARIES --> PE["flare_emu_winhooks_test_x86.exe"]
    BINARIES --> OBJC_BIN["objc2_analyzer_test_<arch>"]
    BINARIES --> DISC_BIN["flare_emu_test_discovery"]
```

**Development Repository Structure**

*Sources: tests/README.md*

## Code Architecture for Contributors

Understanding the core architecture is essential for contributing effectively to flare-emu. The framework uses a modular design with clear separation between emulation logic, analysis framework integration, and hook systems.

### Core Class Hierarchy

```mermaid
graph TD
    subgraph "Core Classes"
        EmuHelper["EmuHelper"]
        AnalysisHelper["AnalysisHelper (Abstract)"]
    end
    
    subgraph "Framework Implementations"
        IdaPro["IdaProAnalysisHelper"]
        Radare2["Radare2AnalysisHelper"] 
        Rizin["RizinAnalysisHelper"]
    end
    
    subgraph "Hook System"
        HookManager["Hook Registration System"]
        BuiltinHooks["Built-in API Hooks"]
        CustomHooks["Custom Hook Interface"]
    end
    
    subgraph "Emulation APIs"
        EmulateRange["emulateRange()"]
        Iterate["iterate()"]
        IterateAllPaths["iterateAllPaths()"]
        EmulateBytes["emulateBytes()"]
        EmulateFrom["emulateFrom()"]
    end
    
    EmuHelper --> AnalysisHelper
    AnalysisHelper --> IdaPro
    AnalysisHelper --> Radare2
    AnalysisHelper --> Rizin
    
    EmuHelper --> HookManager
    HookManager --> BuiltinHooks
    HookManager --> CustomHooks
    
    EmuHelper --> EmulateRange
    EmuHelper --> Iterate
    EmuHelper --> IterateAllPaths
    EmuHelper --> EmulateBytes
    EmuHelper --> EmulateFrom
```

**Core Architecture for Extension Points**

### Key Extension Points

| Extension Point | Location | Purpose |
|----------------|----------|---------|
| `AnalysisHelper` subclasses | [flare_emu_ida.py](), [flare_emu_radare.py](), [flare_emu_rizin.py]() | Add support for new analysis frameworks |
| Hook functions | [flare_emu_hooks.py]() | Implement API emulation for new functions |
| Emulation methods | [flare_emu.py]() | Add new emulation strategies |
| Memory managers | [flare_emu.py]() | Customize memory layout and management |

*Sources: flare_emu.py, flare_emu_ida.py, flare_emu_radare.py, flare_emu_rizin.py, flare_emu_hooks.py*

## Testing Framework

The testing framework validates functionality across multiple analysis environments and binary formats. All tests must pass before contributions are accepted.

### Test Suite Organization

```mermaid
graph TD
    subgraph "Test Categories"
        BasicTests["Basic Emulation Tests"]
        HookTests["API Hook Validation"]
        DiscoveryTests["Code Discovery Tests"]
        ObjCTests["Objective-C Analysis Tests"]
    end
    
    subgraph "Test Scripts"
        BasicScript["flare_emu_test.py"]
        HookScript["flare_emu_test_hooks.py"]
        DiscScript["flare_emu_test_discovery.py"]
        ObjCScript["objc2_analyzer_test.py"]
    end
    
    subgraph "Test Binaries"
        MachOBasic["flare_emu_test_<arch>"]
        WinPE["flare_emu_winhooks_test_x86.exe"]
        MachODisc["flare_emu_test_discovery"]
        MachOObjC["objc2_analyzer_test_<arch>"]
    end
    
    BasicTests --> BasicScript
    HookTests --> HookScript
    DiscoveryTests --> DiscScript
    ObjCTests --> ObjCScript
    
    BasicScript --> MachOBasic
    HookScript --> WinPE
    DiscScript --> MachODisc
    ObjCScript --> MachOObjC
```

**Testing Framework Architecture**

### Running Tests

| Test Script | Target Binary | Purpose | Environment |
|-------------|---------------|---------|-------------|
| `flare_emu_test.py` | `flare_emu_test_<arch>` | Validate `emulateRange` and `iterate` | IDA Pro, Radare2, Rizin |
| `flare_emu_test_hooks.py` | `flare_emu_winhooks_test_x86.exe` | Validate API hook implementations | IDA Pro |
| `flare_emu_test_discovery.py` | `flare_emu_test_discovery` | Validate code discovery features | IDA Pro |
| `objc2_analyzer_test.py` | `objc2_analyzer_test_<arch>` | Validate Objective-C analysis | IDA Pro |

Test execution requires loading the appropriate binary into the target analysis framework and running the corresponding test script. The scripts output validation results and any detected errors.

*Sources: tests/README.md*

## Extension Development Patterns

### Creating Analysis Framework Adapters

To add support for a new analysis framework, implement the `AnalysisHelper` abstract interface:

```mermaid
graph LR
    subgraph "New Framework Integration"
        NewFramework["NewFrameworkAnalysisHelper"]
        Interface["AnalysisHelper Interface"]
        Methods["Required Methods"]
    end
    
    subgraph "Implementation Requirements"
        GetSegments["getSegments()"]
        GetFunctions["getFunctions()"]
        GetStrings["getStrings()"]
        Navigate["Navigation methods"]
        Symbols["Symbol resolution"]
    end
    
    Interface --> NewFramework
    NewFramework --> GetSegments
    NewFramework --> GetFunctions
    NewFramework --> GetStrings
    NewFramework --> Navigate
    NewFramework --> Symbols
```

**Analysis Framework Adapter Pattern**

### Developing Custom Hooks

Hook functions follow a standard signature pattern for integration with the emulation engine:

| Hook Component | Responsibility | Implementation |
|----------------|----------------|----------------|
| Function detection | Identify target API calls | Address-based or name-based matching |
| Parameter extraction | Read function arguments | Register and stack analysis |
| Behavior emulation | Simulate function effects | Memory operations and return values |
| State management | Track emulation state | Register and memory updates |

*Sources: flare_emu_hooks.py*

## Contributing Guidelines

### Code Standards

The flare-emu project follows these development standards:

| Standard | Requirement | Validation |
|----------|-------------|------------|
| Python compatibility | Python 3.x support | Cross-version testing |
| Framework integration | Support multiple analysis tools | IDA Pro, Radare2, Rizin testing |
| Error handling | Graceful degradation | Exception handling for missing dependencies |
| Documentation | Inline code documentation | Docstrings for public APIs |

### Contribution Process

```mermaid
flowchart TD
    subgraph "Development Workflow"
        Fork["Fork Repository"]
        Branch["Create Feature Branch"]
        Develop["Implement Changes"]
        Test["Run Test Suite"]
        Document["Update Documentation"]
        PR["Submit Pull Request"]
    end
    
    subgraph "Validation Requirements"
        TestPass["All Tests Pass"]
        CodeReview["Code Review"]
        Integration["Integration Testing"]
        Merge["Merge to Main"]
    end
    
    Fork --> Branch
    Branch --> Develop
    Develop --> Test
    Test --> Document
    Document --> PR
    
    PR --> TestPass
    TestPass --> CodeReview
    CodeReview --> Integration
    Integration --> Merge
```

**Contribution Workflow**

### Licensing Requirements

All contributions must comply with the Apache License 2.0 terms. The license grants broad permissions for use, modification, and distribution while requiring attribution and license preservation.

Key licensing requirements:
- Retain copyright notices in modified files
- Include license text with distributions
- Document significant changes
- Provide attribution for contributions

*Sources: LICENSE-APACHE.TXT*

## Testing and Validation Procedures

### Pre-submission Testing

Before submitting contributions, ensure all test suites pass:

1. **Basic Emulation Tests**: Validate core emulation functionality across supported architectures
2. **Hook System Tests**: Verify API hook implementations work correctly
3. **Integration Tests**: Confirm compatibility with all supported analysis frameworks
4. **Regression Tests**: Ensure existing functionality remains intact

### Test Environment Setup

Test execution requires specific binary configurations and framework installations. The test binaries are pre-compiled for multiple architectures and include specific test cases for validation.

Error handling during testing should account for framework-specific issues, particularly with r2pipe connectivity problems that may occur due to Radare2 version compatibility.

*Sources: tests/README.md*
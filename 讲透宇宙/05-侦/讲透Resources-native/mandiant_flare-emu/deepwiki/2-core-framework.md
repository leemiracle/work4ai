<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-emu · page 2 Core Framework · fetched 2026-11-16 -->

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


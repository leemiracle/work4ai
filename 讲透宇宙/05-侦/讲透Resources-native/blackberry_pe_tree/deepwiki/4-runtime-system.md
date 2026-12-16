<!-- source: DeepWiki mcp.deepwiki.com · repo blackberry/pe_tree · page 4 Runtime System · fetched 2026-11-16 -->

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe_tree/__main__.py](pe_tree/__main__.py)
- [pe_tree/runtime.py](pe_tree/runtime.py)

</details>



The Runtime System provides the core abstraction layer that enables PE Tree to operate consistently across different host environments, from standalone desktop applications to plugins within reverse engineering frameworks like IDA Pro, Ghidra, and memory forensics tools. This system decouples PE Tree's core functionality from platform-specific implementation details through a unified interface.

For information about specific runtime implementations for external tools, see [External Tool Integrations](#5). For details about the standalone application entry point, see [Application Runtime](#4.2).

## Architecture Overview

The Runtime System follows a layered abstraction pattern where the base `Runtime` class defines a common interface, while specific runtime implementations provide platform-specific functionality. This design allows PE Tree to seamlessly integrate with various host environments without requiring changes to the core analysis engine.

### Runtime Abstraction Pattern

```mermaid
graph TB
    subgraph "PE Tree Core Components"
        PEForm["pe_tree.form.PETreeForm"]
        TreeBuilder["pe_tree.tree.PETree"]
        ContextMenu["pe_tree.contextmenu"]
    end
    
    subgraph "Runtime Abstraction Layer"
        BaseRuntime["Runtime<br/>(pe_tree/runtime.py)"]
        RuntimeSignals["RuntimeSignals<br/>(pe_tree/runtime.py)"]
    end
    
    subgraph "Platform-Specific Implementations"
        AppRuntime["ApplicationRuntime<br/>(pe_tree/__main__.py)"]
        IDARuntime["IDA Runtime<br/>(pe_tree_ida.py)"]
        GhidraRuntime["Ghidra Runtime<br/>(pe_tree/ghidra.py)"]
        VolRuntime["Volatility Runtime<br/>(pe_tree/volatility.py)"]
    end
    
    subgraph "Platform APIs"
        FileSystem["File System APIs"]
        IDAAPIs["IDA Pro APIs<br/>(idaapi, idc)"]
        GhidraAPIs["Ghidra Bridge APIs"]
        VolAPIs["Volatility3 Framework"]
    end
    
    PEForm --> BaseRuntime
    TreeBuilder --> RuntimeSignals
    ContextMenu --> RuntimeSignals
    
    RuntimeSignals --> BaseRuntime
    
    BaseRuntime <|-- AppRuntime
    BaseRuntime <|-- IDARuntime
    BaseRuntime <|-- GhidraRuntime
    BaseRuntime <|-- VolRuntime
    
    AppRuntime --> FileSystem
    IDARuntime --> IDAAPIs
    GhidraRuntime --> GhidraAPIs
    VolRuntime --> VolAPIs
```

Sources: [pe_tree/runtime.py:162-823](), [pe_tree/__main__.py:39-48]()

### Thread-Safe Communication Architecture

The Runtime System uses Qt's signal-slot mechanism to ensure thread-safe communication between worker threads and the UI thread. This is critical because PE analysis operations often run in background threads while UI updates must occur on the main thread.

```mermaid
graph LR
    subgraph "Worker Thread"
        WorkerThread["Background PE Analysis"]
        RuntimeSignals_Worker["RuntimeSignals Instance"]
    end
    
    subgraph "UI Thread"
        Runtime_UI["Runtime Instance"]
        QtSignals["Qt Signal/Slot System"]
        UIComponents["GUI Components"]
    end
    
    WorkerThread --> RuntimeSignals_Worker
    RuntimeSignals_Worker --> QtSignals
    QtSignals --> Runtime_UI
    Runtime_UI --> UIComponents
    
    RuntimeSignals_Worker -.->|"invoke_method()"| QtSignals
    QtSignals -.->|"@QtCore.pyqtSlot"| Runtime_UI
```

Sources: [pe_tree/runtime.py:50-161](), [pe_tree/runtime.py:66-79]()

## Core Runtime Interface

The base `Runtime` class defines the complete interface that all platform-specific implementations must support. This interface covers memory access, file operations, configuration management, and platform-specific operations.

### Memory Access Operations

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `get_bytes(start, size)` | Read byte sequence from memory | `bytes` |
| `get_byte(offset)` | Read single byte | `int` |
| `get_word(offset)` | Read 16-bit word | `int` |
| `get_dword(offset)` | Read 32-bit dword | `int` |
| `get_qword(offset)` | Read 64-bit qword | `int` |
| `read_pe(image_base, size)` | Read complete PE image | `bytes` |

Sources: [pe_tree/runtime.py:275-344]()

### Platform Integration Operations

The Runtime interface includes methods for platform-specific operations that allow PE Tree to interact with host environments:

| Method | Purpose | Platform Usage |
|--------|---------|----------------|
| `make_segment(offset, size, class_name, name, data)` | Create memory segment | IDA Pro database |
| `make_string(offset, size)` | Convert data to string | Disassembler annotation |
| `make_comment(offset, comment)` | Add disassembly comment | Reverse engineering tools |
| `jumpto(item, offset)` | Navigate to address | Cross-referencing |
| `resolve_address(offset)` | Get module/symbol name | API resolution |

Sources: [pe_tree/runtime.py:459-543]()

### Configuration Management

The Runtime System provides centralized configuration management through INI file operations:

```mermaid
graph TD
    subgraph "Configuration System"
        ConfigFile["pe_tree.ini<br/>(Temporary Directory)"]
        ConfigParser["ConfigParser Instance"]
        ConfigLock["threading.RLock"]
    end
    
    subgraph "Configuration Options"
        Debug["debug: bool"]
        Fonts["fonts: comma-separated"]
        Passwords["passwords: comma-separated"]
        VirusTotalURL["virustotal_url: string"]
        CyberChefURL["cyberchef_url: string"]
    end
    
    subgraph "Thread-Safe Access"
        GetConfigOption["get_config_option()"]
        SetConfigOption["set_config_option()"]
        SaveConfig["save_config()"]
    end
    
    ConfigParser --> ConfigFile
    ConfigLock --> ConfigParser
    
    GetConfigOption --> ConfigLock
    SetConfigOption --> ConfigLock
    SaveConfig --> ConfigLock
    
    ConfigParser --> Debug
    ConfigParser --> Fonts
    ConfigParser --> Passwords
    ConfigParser --> VirusTotalURL
    ConfigParser --> CyberChefURL
```

Sources: [pe_tree/runtime.py:673-777](), [pe_tree/runtime.py:43-44]()

## Runtime Signal System

The `RuntimeSignals` class enables worker threads to safely invoke runtime methods on the UI thread using Qt's blocking queued connection mechanism.

### Signal Invocation Pattern

The signal system follows a specific pattern for thread-safe method invocation:

1. Worker thread calls `RuntimeSignals.invoke_method()`
2. Thread lock acquired to prevent concurrent access
3. Method invoked on UI thread using `QMetaObject.invokeMethod()`
4. Result retrieved and returned to worker thread
5. Thread lock released

```python
# Example usage pattern from worker thread
runtime_signals = RuntimeSignals(runtime_instance)
result = runtime_signals.get_bytes(address, size)
```

Sources: [pe_tree/runtime.py:63-79]()

### Available Signal Methods

The `RuntimeSignals` class provides thread-safe wrappers for all critical runtime operations:

| Signal Method | Corresponding Runtime Method | Thread Safety |
|---------------|------------------------------|---------------|
| `get_bytes(start, size)` | `Runtime.get_bytes()` | Thread-safe |
| `ask_file(filename, caption, filter, save)` | `Runtime.ask_file()` | Thread-safe |
| `read_pe(image_base, size)` | `Runtime.read_pe()` | Thread-safe |
| `make_segment(offset, size, class_name, name, data)` | `Runtime.make_segment()` | Thread-safe |
| `log(output)` | `Runtime.log()` | Thread-safe |

Sources: [pe_tree/runtime.py:81-161]()

## Capstone Integration

The Runtime System includes integrated support for the Capstone disassembly framework, enabling cross-platform disassembly capabilities and IAT pointer analysis.

### Disassembler Initialization

The `init_capstone()` method automatically configures the appropriate Capstone architecture based on the PE file's machine type:

| PE Machine Type | Capstone Architecture | Mode |
|-----------------|----------------------|------|
| `IMAGE_FILE_MACHINE_I386` | `CS_ARCH_X86` | `CS_MODE_32` |
| `IMAGE_FILE_MACHINE_AMD64` | `CS_ARCH_X86` | `CS_MODE_64` |
| `IMAGE_FILE_MACHINE_ARM` | `CS_ARCH_ARM` | `CS_MODE_ARM` |
| `IMAGE_FILE_MACHINE_THUMB` | `CS_ARCH_ARM` | `CS_MODE_THUMB` |

Sources: [pe_tree/runtime.py:637-671]()

### IAT Pointer Discovery

The Runtime System includes sophisticated IAT (Import Address Table) pointer discovery using Capstone disassembly to identify likely import references:

```mermaid
graph TD
    subgraph "IAT Pointer Analysis"
        PEFile["PE File Input"]
        CapstoneInit["init_capstone(pe)"]
        SectionTraversal["Executable Section Traversal"]
        Disassembly["Capstone Disassembly"]
        InstructionAnalysis["Instruction Analysis"]
        MemoryOperandExtraction["Memory Operand Extraction"]
        AddressResolution["resolve_address()"]
        IATPointerList["IAT Pointer Results"]
    end
    
    PEFile --> CapstoneInit
    CapstoneInit --> SectionTraversal
    SectionTraversal --> Disassembly
    Disassembly --> InstructionAnalysis
    InstructionAnalysis --> MemoryOperandExtraction
    MemoryOperandExtraction --> AddressResolution
    AddressResolution --> IATPointerList
    
    InstructionAnalysis --> |"call, push, jmp<br/>mov, lea"| MemoryOperandExtraction
```

The `find_iat_ptrs()` method analyzes executable sections to identify instructions that reference potential IAT entries, returning tuples containing IAT offset, cross-reference address, module name, and API name.

Sources: [pe_tree/runtime.py:551-621]()

## Error Handling and Robustness

The Runtime System implements defensive programming practices throughout:

- All memory access operations include exception handling
- Configuration file operations are wrapped in try-catch blocks
- Thread synchronization uses proper locking mechanisms
- Default fallback values are provided for all configuration options

The base `Runtime` class provides safe default implementations that return `None` or empty values, ensuring that PE Tree remains functional even when platform-specific operations are not available.

Sources: [pe_tree/runtime.py:270-273](), [pe_tree/runtime.py:773-775]()

---


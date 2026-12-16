<!-- source: DeepWiki mcp.deepwiki.com · repo qilingframework/qiling · page 6 Debugging Capabilities · fetched 2026-11-16 -->

# Debugging Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qiling/arch/cortex_m_const.py](qiling/arch/cortex_m_const.py)
- [qiling/debugger/gdb/gdb.py](qiling/debugger/gdb/gdb.py)
- [qiling/debugger/gdb/utils.py](qiling/debugger/gdb/utils.py)
- [qiling/debugger/qdb/arch/arch.py](qiling/debugger/qdb/arch/arch.py)
- [qiling/debugger/qdb/arch/arch_arm.py](qiling/debugger/qdb/arch/arch_arm.py)
- [qiling/debugger/qdb/arch/arch_mips.py](qiling/debugger/qdb/arch/arch_mips.py)
- [qiling/debugger/qdb/arch/arch_x86.py](qiling/debugger/qdb/arch/arch_x86.py)
- [qiling/debugger/qdb/const.py](qiling/debugger/qdb/const.py)
- [qiling/debugger/qdb/context.py](qiling/debugger/qdb/context.py)
- [qiling/debugger/qdb/memory.py](qiling/debugger/qdb/memory.py)
- [qiling/debugger/qdb/misc.py](qiling/debugger/qdb/misc.py)
- [qiling/debugger/qdb/qdb.py](qiling/debugger/qdb/qdb.py)
- [qiling/debugger/qdb/render/render.py](qiling/debugger/qdb/render/render.py)
- [qiling/debugger/qdb/render/render_arm.py](qiling/debugger/qdb/render/render_arm.py)
- [qiling/debugger/qdb/render/render_x86.py](qiling/debugger/qdb/render/render_x86.py)
- [qiling/debugger/qdb/utils.py](qiling/debugger/qdb/utils.py)
- [qiling/os/mapper.py](qiling/os/mapper.py)
- [qiling/os/path.py](qiling/os/path.py)
- [tests/test_pathutils.py](tests/test_pathutils.py)

</details>



## Overview

The Qiling Framework provides sophisticated debugging capabilities that enable developers to analyze, troubleshoot, and understand binary execution behavior. This page documents the debugging subsystems available in Qiling and how they can be integrated into the emulation workflow.

Qiling offers multiple debugging interfaces to accommodate different debugging workflows and requirements:

1. **QDB** - A built-in command-line debugger with interactive features
2. **GDB integration** - Remote debugging capability via GDB protocol
3. **IDA Pro Plugin** - Visual debugging integration with IDA Pro

For more detailed information about specific debuggers, refer to [QDB Debugger](#6.1) and [GDB Integration](#6.2).

Sources: [qiling/debugger/qdb/qdb.py:47-48](), [qiling/debugger/gdb/gdb.py:68-69]()

## Architecture Overview

The debugging functionality in Qiling is designed as a modular system that integrates with the core emulation engine. The following diagram illustrates how the debugging components interact with the rest of the Qiling framework:

```mermaid
graph TD
    subgraph "Qiling Core"
        QilingClass["Qiling Class"]
        MemoryManager["Memory Manager"]
        ArchitectureLayer["Architecture Layer"]
        OsLayer["OS Layer"]
    end

    subgraph "Debugging Subsystem"
        QlDebugger["QlDebugger (Abstract Base Class)"]
        QlDebugger --> QlQdb["QlQdb (Built-in Debugger)"]
        QlDebugger --> QlGdb["QlGdb (GDB Server)"]
        
        QlQdb --> ContextRender["Context Render"]
        QlQdb --> SnapshotManager["Snapshot Manager"]
        QlQdb --> BranchPredictor["Branch Predictor"]
        QlQdb --> MemoryManager2["Memory Manager (Debug)"]
        QlQdb --> AddressMarker["Address Marker"]
        
        QlGdb --> GdbSerialConn["GDB Serial Connection"]
        QlGdb --> QlGdbUtils["GDB Utilities"]
        QlGdb --> QlGdbFeatures["Architecture Features"]
    end
    
    QilingClass --> QlDebugger
    OsLayer --> QlDebugger
    ArchitectureLayer --> ContextRender
    MemoryManager --> MemoryManager2
```

Sources: [qiling/debugger/qdb/qdb.py:47-62](), [qiling/debugger/gdb/gdb.py:68-118](), [qiling/debugger/qdb/utils.py:115-162]()

## Debugger Abstract Interface

Qiling provides an abstract base class `QlDebugger` that defines the common interface for all debugger implementations. This abstraction allows for consistent interaction with the core emulation system regardless of the specific debugging method used.

```mermaid
classDiagram
    class QlDebugger {
        <<abstract>>
        +run()
    }
    
    QlDebugger <|-- QlQdb
    QlDebugger <|-- QlGdb
    
    class QlQdb {
        +bp_list: dict
        +marker: AddressMarker
        +run()
        +interactive()
        +do_step_in()
        +do_step_over()
        +do_continue()
        +do_breakpoint()
        +do_context()
        +do_examine()
    }
    
    class QlGdb {
        +ip: str
        +port: int
        +gdb: QlGdbUtils
        +features: QlGdbFeatures
        +run()
    }
```

Sources: [qiling/debugger/qdb/qdb.py:47-48](), [qiling/debugger/gdb/gdb.py:68-69]()

## QDB - Built-in Debugger

QDB (Qiling Debugger) is the native debugger built into the Qiling Framework. It provides a command-line interface similar to GDB for interactive debugging.

### Key Features

- Interactive command prompt
- Breakpoint management
- Step-by-step execution control
- CPU register and memory examination/modification
- Disassembly of code
- Record/replay debugging
- Script support for automated debugging

### QDB Architecture

```mermaid
graph TD
    subgraph "QDB Components"
        QlQdb["QlQdb Class"] --> BPHandler["Breakpoint Handler"]
        QlQdb --> Renderer["Context Renderer"]
        QlQdb --> MemMgr["Memory Manager"]
        QlQdb --> Snapshot["Snapshot System"]
        QlQdb --> CmdProcessor["Command Processor"]
        
        Renderer --> ArchSpecific["Architecture Specific Renderers"]
        ArchSpecific --> X86Render["X86 Renderer"]
        ArchSpecific --> ARM64Render["ARM64 Renderer"]
        ArchSpecific --> MIPSRender["MIPS Renderer"]
        
        Snapshot --> SnapState["State Management"]
        Snapshot --> SnapDiff["Differential Snapshots"]
        
        BPHandler --> BPTypes["Breakpoint Types"]
        BPTypes --> RegularBP["Regular Breakpoints"]
        BPTypes --> TempBP["Temporary Breakpoints"]
    end
```

Sources: [qiling/debugger/qdb/qdb.py:53-107](), [qiling/debugger/qdb/utils.py:164-337](), [qiling/debugger/qdb/render/render.py:25-169]()

### Command Interface

QDB provides a comprehensive set of commands for interacting with the debugger. These commands follow a syntax similar to GDB:

| Command | Shorthand | Description |
|---------|-----------|-------------|
| run | r | Launch or continue Qiling instance |
| step_in | s | Execute one instruction and enter subroutines |
| step_over | n | Execute one instruction without entering subroutines |
| continue | c | Continue execution from current address |
| breakpoint | b | Set breakpoint at specified address |
| context | - | Display context information (registers, stack, code) |
| examine | x | Examine memory content in various formats |
| set | - | Set register value |
| start | - | Restore Qiling instance to initial state |
| backward | p | Step backward (if record/replay is enabled) |
| jump | j | Seek to a specific memory location |
| show | - | Display runtime information |
| script | - | Load and execute a debugging script |
| quit | q | Exit debugger and stop emulation |

Sources: [qiling/debugger/qdb/qdb.py:209-631]()

### Memory Examination

The QDB debugger offers memory examination capabilities similar to GDB using the `examine` command:

```
x/FMT ADDRESS
```

Where:
- Format letter (F): o(octal), x(hex), d(decimal), u(unsigned), t(binary), f(float), a(address), i(instruction), c(char), s(string), z(zero-padded hex)
- Size letter (M): b(byte), h(halfword), w(word), g(giant/8 bytes)
- Count (T): Number of items to display

Examples:
- `x/4wx 0x41414141` - Print 4 words starting at 0x41414141 in hex format
- `x/i $pc` - Disassemble instruction at current program counter

Sources: [qiling/debugger/qdb/qdb.py:356-366](), [qiling/debugger/qdb/memory.py:108-202]()

### Record/Replay Debugging

QDB features a powerful record/replay mechanism that allows recording execution state at each step and rewinding to previous states:

```mermaid
sequenceDiagram
    participant User as User
    participant QDB as QlQdb
    participant SM as SnapshotManager
    participant Ql as Qiling Instance
    
    User->>QDB: Initialize with rr=True
    QDB->>SM: Create SnapshotManager
    
    User->>QDB: Step forward (s/n command)
    QDB->>SM: Save current state (snapshot)
    SM->>Ql: Get current state
    Ql-->>SM: Return state
    SM->>SM: Store differential state
    QDB->>Ql: Execute step
    
    User->>QDB: Step backward (p command)
    QDB->>SM: Restore previous state
    SM->>Ql: Apply differential state
    Ql-->>QDB: State restored
    QDB-->>User: Display context
```

The snapshot mechanism creates differential snapshots rather than complete copies of the entire state, making it memory-efficient while still allowing full state rewinding.

Sources: [qiling/debugger/qdb/qdb.py:299-313](), [qiling/debugger/qdb/utils.py:165-338]()

## GDB Integration

Qiling provides integration with the GNU Debugger (GDB) through a GDB server implementation that allows remote debugging of emulated binaries.

### GDB Server Architecture

```mermaid
graph TD
    subgraph "GDB Server Components"
        QlGdb["QlGdb Class"] --> GdbSerialConn["GDB Serial Connection"]
        QlGdb --> ProtocolHandlers["Protocol Handlers"]
        QlGdb --> QlGdbUtils["GDB Utilities"]
        QlGdb --> QlGdbFeatures["Architecture Features"]
        
        GdbSerialConn --> SocketHandler["Socket Communication"]
        GdbSerialConn --> PacketParser["Packet Parser"]
        
        ProtocolHandlers --> MemHandlers["Memory Commands"]
        ProtocolHandlers --> RegHandlers["Register Commands"]
        ProtocolHandlers --> BpHandlers["Breakpoint Commands"]
        ProtocolHandlers --> CtrlHandlers["Control Flow Commands"]
        
        QlGdbFeatures --> XmlGenerator["XML Target Description"]
    end
```

Sources: [qiling/debugger/gdb/gdb.py:68-118](), [qiling/debugger/gdb/gdb.py:785-988]()

### GDB Protocol Support

The GDB server implementation in Qiling supports the following GDB Remote Serial Protocol features:

| Command | Description |
|---------|-------------|
| `?` | Query target status |
| `c` | Continue execution |
| `g` | Read registers |
| `G` | Write registers |
| `m` | Read memory |
| `M` | Write memory |
| `p` | Read a specific register |
| `P` | Write a specific register |
| `Z` | Insert breakpoint |
| `z` | Remove breakpoint |
| `s` | Single step |
| `X` | Write binary data to memory |
| `qSupported` | Query supported features |
| `qXfer` | Transfer data (features, memory, etc.) |

The server also supports architecture-specific register mappings through XML target descriptions, allowing GDB to correctly interpret register data for different architectures.

Sources: [qiling/debugger/gdb/gdb.py:740-761](), [qiling/debugger/gdb/gdb.py:172-574]()

### Using GDB with Qiling

To use GDB with Qiling, you need to:

1. Initialize the GDB server in your Qiling script
2. Connect to the server using a GDB client

Example initialization:

```python
from qiling import Qiling
from qiling.debugger.gdb import QlGdb

# Initialize Qiling
ql = Qiling(["path/to/binary"], "path/to/rootfs")

# Start GDB server on localhost:9999
debugger = QlGdb(ql, ip="127.0.0.1", port=9999)
debugger.run()
```

Then connect from GDB client:

```
gdb -q /path/to/binary
(gdb) target remote localhost:9999
```

Sources: [qiling/debugger/gdb/gdb.py:72-73](), [qiling/debugger/gdb/gdb.py:123-782]()

## Architecture-Specific Debugging Support

Qiling's debugging system provides specialized support for different CPU architectures, adapting the debugging experience to the architecture being emulated.

### Architecture-Specific Components

```mermaid
graph TD
    subgraph "Architecture Support"
        ArchBase["Architecture Base"] --> X86Arch["X86 Architecture"]
        ArchBase --> ARMArch["ARM Architecture"] 
        ArchBase --> MIPSArch["MIPS Architecture"]
        ArchBase --> CortexMArch["Cortex-M Architecture"]
        ArchBase --> X8664Arch["X86_64 Architecture"]
        
        ContextBase["Context Rendering Base"] --> X86Render["X86 Renderer"]
        ContextBase --> ARMRender["ARM Renderer"]
        ContextBase --> MIPSRender["MIPS Renderer"]
        ContextBase --> CortexMRender["Cortex-M Renderer"]
        ContextBase --> X8664Render["X86_64 Renderer"]
        
        BPBase["Branch Prediction Base"] --> X86BP["X86 Predictor"]
        BPBase --> ARMBP["ARM Predictor"]
        BPBase --> MIPSBP["MIPS Predictor"]
        BPBase --> CortexMBP["Cortex-M Predictor"]
        BPBase --> X8664BP["X86_64 Predictor"]
    end
```

Each architecture implementation provides specialized functionality for:

1. **Register management** - Architecture-specific register sets and naming conventions
2. **Instruction parsing** - Variable-length instructions (x86) vs fixed-length (ARM/MIPS)
3. **Context display** - Showing registers and flags in an architecture-appropriate format
4. **Branch prediction** - Understanding branch instructions for proper step-over functionality

Sources: [qiling/debugger/qdb/arch/arch.py:12-34](), [qiling/debugger/qdb/arch/arch_arm.py:10-106](), [qiling/debugger/qdb/arch/arch_mips.py:10-32](), [qiling/debugger/qdb/arch/arch_x86.py:10-47](), [qiling/debugger/qdb/render/render_arm.py:11-75](), [qiling/debugger/qdb/render/render_x86.py:11-68]()

## Integration with Qiling Filesystem

The debugging system integrates with Qiling's file system mapping to support debugging operations that require file system access:

```mermaid
graph TD
    subgraph "Filesystem Integration"
        QlFsMapper["QlFsMapper"] --> VirtualPath["Virtual Path Handling"]
        QlFsMapper --> HostPath["Host Path Resolution"]
        
        GdbServer["GDB Server"] --> QlFsMapper
        GdbServer --> VFileOps["Virtual File Operations"]
        
        QlOsPath["QlOsPath"] --> PathConversion["Path Conversion"]
        PathConversion --> VirtualToHost["Virtual to Host"]
        PathConversion --> HostToVirtual["Host to Virtual"]
        
        VFileOps --> ProcFS["Proc Filesystem Emulation"]
    end
```

This integration enables:

1. GDB to access files in the emulated environment
2. Debug information to be read from the emulated filesystem
3. Mapping of virtual paths to host paths for file operations

Sources: [qiling/os/mapper.py:64-259](), [qiling/os/path.py:14-365](), [qiling/debugger/gdb/gdb.py:573-642]()

## Usage Examples

### Using QDB Debugger

```python
from qiling import Qiling
from qiling.debugger import QlQdb

# Initialize Qiling
ql = Qiling(["path/to/binary"], "path/to/rootfs")

# Start QDB at entry point
debugger = QlQdb(ql)
ql.debugger = debugger

# Start emulation with debugger attached
ql.run()
```

This will start the interactive QDB shell where you can use commands like:
- `s` - Step into next instruction
- `n` - Step over next instruction
- `c` - Continue execution
- `b 0x12345678` - Set breakpoint at address
- `x/10wx $esp` - Examine 10 words from stack pointer

### Using GDB Server

```python
from qiling import Qiling
from qiling.debugger.gdb import QlGdb

# Initialize Qiling
ql = Qiling(["path/to/binary"], "path/to/rootfs")

# Start GDB server at entry point
debugger = QlGdb(ql, ip="127.0.0.1", port=9999)
ql.debugger = debugger

# Start emulation with debugger attached
ql.run()
```

Then in a separate terminal, connect with GDB:

```
$ gdb -q path/to/binary
(gdb) target remote 127.0.0.1:9999
(gdb) break main
(gdb) continue
```

Sources: [qiling/debugger/qdb/qdb.py:210-231](), [qiling/debugger/gdb/gdb.py:123-126]()

---


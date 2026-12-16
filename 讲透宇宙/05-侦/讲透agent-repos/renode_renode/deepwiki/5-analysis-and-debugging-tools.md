<!-- source: DeepWiki mcp.deepwiki.com · repo renode/renode · page 5 Analysis and Debugging Tools · fetched 2026-11-19 -->

# Analysis and Debugging Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [ACKNOWLEDGEMENTS.rst](ACKNOWLEDGEMENTS.rst)
- [CHANGELOG.rst](CHANGELOG.rst)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [images/renode-screencast.svg](images/renode-screencast.svg)
- [src/Renode/Properties/AssemblyInfo.template](src/Renode/Properties/AssemblyInfo.template)
- [tests/tools/execution_tracer_reader.robot](tests/tools/execution_tracer_reader.robot)
- [tests/unit-tests/arm-thumb.robot](tests/unit-tests/arm-thumb.robot)
- [tests/unit-tests/execution-tracing.robot](tests/unit-tests/execution-tracing.robot)
- [tools/building/createAssemblyInfo.sh](tools/building/createAssemblyInfo.sh)
- [tools/execution_tracer/execution_tracer_reader.py](tools/execution_tracer/execution_tracer_reader.py)
- [tools/execution_tracer/requirements.txt](tools/execution_tracer/requirements.txt)
- [tools/version](tools/version)

</details>



This page provides an overview of the tools that Renode offers for analyzing and debugging emulated systems. These tools enable understanding program execution, measuring performance, generating code coverage, and debugging through standard interfaces like GDB.

## Overview

Renode provides three main categories of analysis and debugging tools:

1. **Execution Tracing** - Records and analyzes the execution of CPU instructions, generating code coverage reports
2. **GDB Integration** - Provides standard GDB debugging capabilities with architecture-specific features
3. **Profiling** - Measures CPU performance and generates profiling data for optimization

**High-Level Tool Relationships**

```mermaid
flowchart TD
    subgraph CPU["CPU Execution"]
        Core["TranslationCPU"]
    end
    
    subgraph Tracing["Execution Tracing"]
        Tracer["ExecutionTracer"]
        TraceFile["Binary Trace File"]
        Reader["execution_tracer_reader.py"]
        Coverage["Coverage Reports"]
    end
    
    subgraph Debugging["GDB Integration"]
        GDBServer["GDB Server"]
        GDBClient["GDB Client"]
        GDBStub["Architecture-Specific Stub"]
    end
    
    subgraph Profiling["Performance Profiling"]
        Profiler["CPU Profiler"]
        ProfileData["Profile Traces"]
        ZephyrMode["Zephyr Mode"]
        UBootMode["U-Boot Mode"]
    end
    
    Core --> Tracer
    Core --> GDBServer
    Core --> Profiler
    
    Tracer --> TraceFile
    TraceFile --> Reader
    Reader --> Coverage
    
    GDBServer --> GDBStub
    GDBClient --> GDBServer
    
    Profiler --> ProfileData
    Profiler --> ZephyrMode
    Profiler --> UBootMode
```

Sources: [tests/unit-tests/execution-tracing.robot:1-105](), [CHANGELOG.rst:1-100]()

## Execution Tracing

The Execution Tracer is a system for recording and analyzing the execution of programs in Renode. It captures information about the instructions executed by the CPU and can track memory accesses, making it useful for debugging, performance analysis, and code coverage measurement.

### Architecture

```mermaid
flowchart TD
    CPU["CPU Model"] --> |"generates\ntraces"| Trace["Execution Tracer"]
    Trace --> |"writes to"| BinaryFormat["Binary Trace File"]
    BinaryFormat --> |"read by"| Reader["Trace Reader"]
    Reader --> |"generates"| Coverage["Coverage Report"]
    Reader --> |"disassembles"| Disassembly["Instruction Disassembly"]
    Reader --> |"analyzes"| MemAccess["Memory Access Patterns"]
    
    ELF["ELF Binary\nwith DWARF"] --> |"provides\nsymbols"| Reader
    
    Coverage --> |"exports to"| LCOV["LCOV Format"]
    Coverage --> |"integrates with"| Coverview["Coverview Visualization"]
```

Sources: [tools/execution_tracer/execution_tracer/execution_tracer_reader.py](), [tools/execution_tracer/execution_tracer/dwarf.py]()

### Trace Format

The Execution Tracer writes data in a custom binary format, which includes:

1. **File signature** (`ReTrace`) and version identifier
2. **Header** with metadata about the trace (PC length, inclusion of opcodes, etc.)
3. **Instruction entries** containing:
   - Program Counter (PC) values
   - Opcodes (optional)
   - Additional data (memory accesses, vector configuration)

The binary format is optimized for size and processing speed, and can be compressed using gzip.

| Field | Description |
|-------|-------------|
| Signature | "ReTrace" (identifies the file as a Renode trace) |
| Version | File format version (currently 0x04) |
| PC Length | Number of bytes used to store PC values (0, 4, or 8) |
| Has Opcodes | Whether opcode data is included in the trace |
| Uses Multiple Instruction Sets | Whether the trace contains mixed instruction sets (e.g., ARM and Thumb) |
| Triple and Model | CPU architecture triple and model |
| Instruction Entries | Sequence of executed instructions with optional metadata |

Sources: [tools/execution_tracer/execution_tracer/execution_tracer_reader.py:30-36]()

### Creating Execution Traces

To create an execution trace in Renode, use the following commands:

```
# Start tracing with PC values only
cpu CreateExecutionTracing "tracer" @trace_file.bin PC

# Start tracing with both PC and opcodes
cpu CreateExecutionTracing "tracer" @trace_file.bin PCAndOpcode

# Start tracing with disassembly
cpu CreateExecutionTracing "tracer" @trace_file.bin Disassembly

# Enable memory access tracking
tracer TrackMemoryAccesses

# Run your simulation
start

# Stop tracing
cpu DisableExecutionTracing
```

These commands create a trace file that can be analyzed using the trace reader tool.

Sources: [tests/unit-tests/execution-tracing.robot:39-49](), [tests/unit-tests/execution-tracing.robot:51-72]()

### Analyzing Traces

The trace reader tool (`execution_tracer_reader.py`) provides several ways to analyze trace files:

1. **Inspect mode** - View the recorded instructions and their details
2. **Coverage mode** - Generate code coverage reports based on the trace

```bash
# Inspect a trace file
python execution_tracer_reader.py inspect trace_file.bin

# Generate coverage report
python execution_tracer_reader.py coverage trace_file.bin --binary firmware.elf --sources source_dir/

# Generate coverage report in LCOV format
python execution_tracer_reader.py coverage trace_file.bin --binary firmware.elf --sources source_dir/ --output coverage.info

# Generate coverage for Coverview
python execution_tracer_reader.py coverage trace_file.bin --binary firmware.elf --sources source_dir/ --output coverage.zip --export-for-coverview
```

The trace reader can also decompress gzipped trace files and disassemble opcodes using LLVM.

Sources: [tools/execution_tracer/execution_tracer/execution_tracer_reader.py:342-436]()

### Code Coverage Analysis

The Execution Tracer provides code coverage analysis by mapping the executed instructions to source code lines using DWARF debug information. The coverage analysis:

1. Parses DWARF data from the ELF binary
2. Maps program addresses to source code lines
3. Counts how many times each line was executed
4. Generates coverage reports in various formats

The coverage analysis can be output in:
- Legacy text format (showing execution counts per line)
- LCOV format (compatible with standard coverage tools)
- Coverview format (for interactive visualization)

Sources: [tools/execution_tracer/execution_tracer/dwarf.py:120-339](), [tools/execution_tracer/execution_tracer/coverview_integration.py:17-77]()

## GDB Integration and Debugging

Renode provides comprehensive GDB debugging support across all supported CPU architectures. Each CPU implements the GDB Remote Serial Protocol, allowing standard GDB clients to connect and debug emulated systems.

**GDB Server Architecture**

```mermaid
flowchart TD
    subgraph GDBClient["GDB Client"]
        GDB["gdb / gdb-multiarch"]
    end
    
    subgraph RenodeCore["Renode Core"]
        CPU["TranslationCPU"]
        GDBServer["GDBServer"]
        ArchStub["Architecture-Specific GDB Stub"]
    end
    
    subgraph Features["GDB Features"]
        Breakpoints["Breakpoints / Watchpoints"]
        Registers["Register Access"]
        Memory["Memory Read/Write"]
        Stepping["Single Step / Continue"]
        Reverse["Reverse Debugging"]
    end
    
    GDB -->|"RSP Protocol\nTCP/IP"| GDBServer
    GDBServer --> ArchStub
    ArchStub --> CPU
    
    GDBServer --> Breakpoints
    GDBServer --> Registers
    GDBServer --> Memory
    GDBServer --> Stepping
    GDBServer --> Reverse
```

Sources: [CHANGELOG.rst:12-21](), [CHANGELOG.rst:142-143]()

### Starting GDB Server

To enable GDB debugging in Renode, start the GDB server for a specific CPU:

```
# Start GDB server on default port (3333)
cpu StartGDBServer

# Start GDB server on custom port
cpu StartGDBServer 1234

# Multiple CPUs can have separate GDB servers
cpu1 StartGDBServer 3333
cpu2 StartGDBServer 3334
```

Then connect from GDB client:

```bash
# Connect to Renode GDB server
gdb-multiarch firmware.elf
(gdb) target remote :3333
(gdb) break main
(gdb) continue
```

Sources: [tests/tools/execution_tracer_reader.robot:494](), [CHANGELOG.rst:872]()

### Architecture-Specific Features

Renode's GDB integration includes architecture-specific features:

| Architecture | Special Features |
|--------------|------------------|
| ARM | System register access (CP14/CP15), GIC and Timer register access, MVE vector register exposure, FPv5 register support |
| ARM Cortex-R52 | 64-bit CP14/15 registers, Trace32 integration |
| RISC-V | CSR access including `fflags`, `frm`, `fcsr`, custom extension registers, PMP register inspection |
| x86/x86-64 | KVM-based debugging support |

Sources: [CHANGELOG.rst:12-25](), [CHANGELOG.rst:38-59]()

### Reverse Debugging

Renode supports reverse debugging through GDB's reverse execution commands:

```
# Execute backwards
(gdb) reverse-continue
(gdb) reverse-stepi
```

This feature uses Renode's snapshot/auto-save mechanism to restore earlier execution states.

Sources: [CHANGELOG.rst:142-143](), [CHANGELOG.rst:141]()

### GDB Testing Infrastructure

Renode includes Robot Framework keywords for automated GDB testing:

```robot
# Wait for GDB connection on a specific port
Wait For Gdb Connection    port=3333

# Example GDB test workflow
Create Machine
Execute Command    cpu StartGDBServer 3333
Wait For Gdb Connection    port=3333
# Test continues with GDB client commands
```

Sources: [CHANGELOG.rst:494](), [CHANGELOG.rst:442]()

## Example Use Cases

### Code Coverage Analysis

Generate code coverage for an application running on an emulated platform:

```bash
# Start tracing in Renode
cpu CreateExecutionTracing "tracer" @trace.bin PC
start
# ... run your application ...
cpu DisableExecutionTracing

# Generate coverage report
python execution_tracer_reader.py coverage trace.bin --binary app.elf --sources src/ --output coverage.info
```

This produces a coverage report showing which lines of code were executed.

### Debugger Comparison

Compare Renode execution with QEMU:

```bash
python gdb_compare.py \
    -r 'qemu-system-riscv64 -M virt -kernel firmware.elf -s -S' \
    -c 'info registers' \
    -s platform.resc \
    -p 1234 \
    -b firmware.elf \
    -g riscv64-unknown-elf-gdb
```

This helps verify that Renode's emulation matches QEMU's behavior for the same program.

Sources: [tools/gdb_compare/README.md:56-64]()

## Advanced Features

### Memory Access Tracking

The Execution Tracer can track memory accesses (reads, writes, and instruction fetches) to help debug memory-related issues:

```
# Enable memory access tracking for the tracer
tracer TrackMemoryAccesses
```

Memory access information is included in the trace and can be viewed using the trace reader.

Sources: [tests/unit-tests/execution-tracing.robot:118-134]()

### Instruction Set Switching Support

The Execution Tracer supports architectures with multiple instruction sets (e.g., ARM/Thumb) and records the instruction set mode along with each instruction, allowing accurate disassembly and analysis.

Sources: [tools/execution_tracer/execution_tracer/execution_tracer_reader.py:142-145](), [tests/unit-tests/execution-tracing.robot:342-396]()

---


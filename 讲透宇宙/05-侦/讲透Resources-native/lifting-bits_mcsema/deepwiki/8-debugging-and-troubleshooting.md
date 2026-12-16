<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/mcsema · page 8 Debugging and Troubleshooting · fetched 2026-11-16 -->

# Debugging and Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/CommonErrors.md](docs/CommonErrors.md)
- [docs/DebuggingTips.md](docs/DebuggingTips.md)
- [docs/LifeOfAnInstruction.md](docs/LifeOfAnInstruction.md)
- [docs/Limitations.md](docs/Limitations.md)
- [docs/McSemaWalkthrough.md](docs/McSemaWalkthrough.md)
- [docs/NavigatingTheCode.md](docs/NavigatingTheCode.md)
- [docs/UsingLibFuzzer.md](docs/UsingLibFuzzer.md)
- [mcsema/Arch/X86/Runtime/Runtime.cpp](mcsema/Arch/X86/Runtime/Runtime.cpp)
- [tools/diff_traces.py](tools/diff_traces.py)
- [tools/regtrace/Trace.cpp](tools/regtrace/Trace.cpp)

</details>



This document provides comprehensive debugging techniques, troubleshooting workflows, and diagnostic tools for McSema lifted bitcode. It covers instrumentation options, trace collection, execution comparison, and common issue resolution. For information about common errors during disassembly and lifting, see the [CommonErrors.md](docs/CommonErrors.md) documentation.

## Debugging Infrastructure Overview

McSema provides several built-in debugging capabilities through instrumentation options and runtime support. The debugging infrastructure operates at both the lifting phase and runtime execution phase.

### Debugging Instrumentation Flow

```mermaid
graph TD
    A["mcsema-lift"] --> B["--add_breakpoints"]
    A --> C["--add_reg_tracer"]
    B --> D["Breakpoint Functions"]
    C --> E["Register Tracing"]
    D --> F["GDB Debugging"]
    E --> G["Execution Traces"]
    F --> H["State Inspection"]
    G --> I["Trace Comparison"]
    H --> J["Issue Resolution"]
    I --> J
```

**Built-in Instrumentation Pipeline**

Sources: [mcsema/Arch/X86/Runtime/Runtime.cpp:130-152](), [docs/DebuggingTips.md:49-63]()

## Breakpoint-Based Debugging

### Breakpoint Function Generation

The `--add_breakpoints` flag to `mcsema-lift` generates serialization points that correspond to original instruction addresses. These functions provide consistent state inspection points where the `State` structure matches the original binary's register state.

```mermaid
graph LR
    A["Original Binary"] --> B["0x402a00: mov rax, rbx"]
    A --> C["0x402a02: push rcx"]
    D["Lifted Bitcode"] --> E["breakpoint_402a00()"]
    D --> F["MOV instruction semantics"]
    D --> G["breakpoint_402a02()"]
    D --> H["PUSH instruction semantics"]
    E --> F
    F --> G
    G --> H
```

**Breakpoint Function Injection**

### GDB Integration Commands

McSema provides specialized GDB commands for state inspection:

| Command | Architecture | Purpose |
|---------|-------------|---------|
| `print-reg-state-amd64` | x86-64 | Display register state comparison |
| `print-reg-state-x86` | x86 | Display register state comparison |
| `print-reg-state-aarch64` | ARM64 | Display register state comparison |
| `print-flags-amd64` | x86-64 | Display EFLAGS state |
| `addr-of-rdi` | x86-64 | Get address of register in State |

Sources: [docs/DebuggingTips.md:67-109](), [docs/DebuggingTips.md:147-149]()

### Debugging Workflow Example

```mermaid
sequenceDiagram
    participant G as GDB
    participant B as Breakpoint Function
    participant S as State Structure
    participant C as Comparison
    
    G->>B: Set breakpoint at breakpoint_402a00
    B->>S: State structure accessible
    G->>S: print-reg-state-amd64
    S->>C: Compare emulated vs native registers
    C->>G: Display register differences
    G->>S: Set watchpoint on register
    S->>G: Track register modifications
```

**State Inspection Workflow**

Sources: [docs/DebuggingTips.md:66-109]()

## Register Tracing System

### Trace Generation Infrastructure

The `--add_reg_tracer` flag injects calls to `__mcsema_reg_tracer` before every lifted instruction, producing detailed execution traces.

```mermaid
graph TD
    A["__mcsema_reg_tracer"] --> B["State Structure"]
    B --> C["Register Values"]
    C --> D["fprintf to stderr"]
    D --> E["Execution Trace"]
    E --> F["RIP=addr RAX=val RBX=val ..."]
    
    G["Native Execution"] --> H["PIN Tool"]
    H --> I["Trace.cpp"]
    I --> J["Native Trace"]
    J --> K["RIP=addr RAX=val RBX=val ..."]
    
    F --> L["Trace Comparison"]
    K --> L
```

**Trace Collection Architecture**

### PIN Tool Integration

The `regtrace` PIN tool collects native execution traces for comparison with lifted execution traces.

```mermaid
graph LR
    A["PIN Tool"] --> B["Trace.cpp"]
    B --> C["InstrumentInstruction"]
    C --> D["PrintRegState"]
    D --> E["gGprs Array"]
    E --> F["Register Values"]
    F --> G["Native Trace Output"]
    
    H["PIN_GetContextReg"] --> E
    I["Entrypoint Detection"] --> C
    J["REP Instruction Handling"] --> C
```

**PIN Tool Instrumentation Flow**

Sources: [tools/regtrace/Trace.cpp:80-131](), [tools/regtrace/Trace.cpp:45-66]()

## Trace Analysis and Comparison

### Trace Divergence Detection

Trace comparison identifies the first point where lifted and native execution diverge, enabling focused debugging.

```mermaid
graph TD
    A["Lifted Trace"] --> B["Extract Program Counters"]
    C["Native Trace"] --> D["Extract Program Counters"]
    B --> E["grep -oP '^[ER]IP[^ ]+'"]
    D --> F["grep -oP '^[ER]IP[^ ]+'"]
    E --> G["PC Sequence Comparison"]
    F --> G
    G --> H["First Divergence Point"]
    H --> I["Control Flow Analysis"]
    I --> J["Flag State Inspection"]
    J --> K["Root Cause Analysis"]
```

**Trace Comparison Pipeline**

### Common Trace Gotchas

1. **External Calls**: Native traces include stub function instructions absent in lifted code
2. **Spurious Differences**: Library returns may have different register states
3. **REP Instructions**: Single lifted instruction vs. multiple native iterations
4. **Huge Traces**: Requires focused analysis on program counter sequences

Sources: [docs/DebuggingTips.md:258-275](), [docs/DebuggingTips.md:281-295]()

## Runtime Debugging Support

### Memory Access Intrinsics

The runtime provides memory access intrinsics for debugging memory operations:

```mermaid
graph LR
    A["__remill_read_memory_8/16/32/64"] --> B["Direct Memory Access"]
    C["__remill_write_memory_8/16/32/64"] --> B
    D["__remill_read_memory_f32/f64/f80"] --> E["Floating Point Memory"]
    F["__remill_write_memory_f32/f64/f80"] --> E
    G["Memory Debugging"] --> A
    G --> C
    G --> D
    G --> F
```

**Memory Access Intrinsics**

### Hyper Call Support

The runtime includes hyper call support for special instruction handling:

```mermaid
graph TD
    A["__remill_sync_hyper_call"] --> B["SyncHyperCall::Name"]
    B --> C["kX86CPUID"]
    B --> D["kX86ReadTSC"]
    B --> E["kX86ReadTSCP"]
    C --> F["asm volatile cpuid"]
    D --> G["asm volatile rdtsc"]
    E --> H["asm volatile rdtscp"]
    F --> I["State Register Update"]
    G --> I
    H --> I
```

**Hyper Call Handling**

Sources: [mcsema/Arch/X86/Runtime/Runtime.cpp:88-128](), [mcsema/Arch/X86/Runtime/Runtime.cpp:179-242]()

## Advanced Debugging Techniques

### Reverse Debugging Workflow

Using time-travelling debuggers (UndoDB, Mozilla rr) for advanced analysis:

```mermaid
sequenceDiagram
    participant D as Debugger
    participant W as Watchpoint
    participant S as State Structure
    participant A as Analysis
    
    D->>S: addr-of-rdi (get register address)
    D->>W: Set hardware watchpoint
    D->>W: reverse-continue
    W->>S: Register modification detected
    S->>A: Identify modification source
    A->>D: Root cause analysis
```

**Reverse Debugging Sequence**

### Trace Comparison Tools

The `diff_traces.py` utility provides HTML-based trace comparison:

```mermaid
graph LR
    A["Lifted Trace"] --> B["BufferredLineIter"]
    C["Native Trace"] --> D["BufferredLineIter"]
    B --> E["diff_line Function"]
    D --> E
    E --> F["HTML Table Output"]
    F --> G["Register Differences"]
    G --> H["Hyperlinked Values"]
```

**Trace Comparison Tool**

Sources: [tools/diff_traces.py:98-121](), [tools/diff_traces.py:21-63]()

## Troubleshooting Common Issues

### Control Flow Divergence

When lifted execution follows different paths than native execution:

1. **Flag State Analysis**: Use `print-flags-amd64` to compare EFLAGS
2. **Instruction Semantics**: Verify instruction implementation correctness
3. **Register State**: Track register modifications using watchpoints
4. **Memory State**: Inspect memory access patterns

### Semantic Implementation Bugs

Process for identifying instruction semantic errors:

```mermaid
graph TD
    A["Execution Divergence"] --> B["Identify Divergent Instruction"]
    B --> C["Compare Register States"]
    C --> D["Instruction Semantics Bug"]
    D --> E["Remill Implementation"]
    E --> F["Fix Semantic Function"]
    F --> G["Rebuild McSema"]
    G --> H["Re-lift Binary"]
    H --> I["Verify Fix"]
```

**Semantic Bug Resolution**

Sources: [docs/DebuggingTips.md:500-525](), [docs/DebuggingTips.md:538-573]()

### Debug Setup Configuration

Essential GDB configuration for McSema debugging:

```bash
set history filename ~/.gdb_history
set history save
set history size 4096
set pagination off
set auto-load safe-path /
set disassembly-flavor intel
set language c++
```

Sources: [docs/DebuggingTips.md:15-34]()
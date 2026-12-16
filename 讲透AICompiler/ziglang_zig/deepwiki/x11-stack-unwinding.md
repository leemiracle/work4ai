<!-- source: DeepWiki mcp.deepwiki.com · repo ziglang/zig · extra page Stack Unwinding · fetched 2026-11-17 -->

# Stack Unwinding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/std/debug.zig](lib/std/debug.zig)
- [lib/std/debug/Coverage.zig](lib/std/debug/Coverage.zig)
- [lib/std/debug/Dwarf.zig](lib/std/debug/Dwarf.zig)
- [lib/std/debug/Dwarf/SelfUnwinder.zig](lib/std/debug/Dwarf/SelfUnwinder.zig)
- [lib/std/debug/Dwarf/Unwind.zig](lib/std/debug/Dwarf/Unwind.zig)
- [lib/std/debug/Dwarf/Unwind/VirtualMachine.zig](lib/std/debug/Dwarf/Unwind/VirtualMachine.zig)
- [lib/std/debug/Dwarf/expression.zig](lib/std/debug/Dwarf/expression.zig)
- [lib/std/debug/ElfFile.zig](lib/std/debug/ElfFile.zig)
- [lib/std/debug/Info.zig](lib/std/debug/Info.zig)
- [lib/std/debug/SelfInfo/Elf.zig](lib/std/debug/SelfInfo/Elf.zig)
- [lib/std/debug/SelfInfo/MachO.zig](lib/std/debug/SelfInfo/MachO.zig)
- [lib/std/debug/SelfInfo/Windows.zig](lib/std/debug/SelfInfo/Windows.zig)
- [lib/std/debug/cpu_context.zig](lib/std/debug/cpu_context.zig)
- [lib/std/dwarf.zig](lib/std/dwarf.zig)
- [lib/std/dwarf/EH.zig](lib/std/dwarf/EH.zig)
- [src/crash_report.zig](src/crash_report.zig)
- [tools/dump-cov.zig](tools/dump-cov.zig)

</details>



Stack unwinding is the process of walking backwards through the call stack, recovering the return addresses and register values of previous stack frames. This capability is fundamental to stack trace printing, panic handling, and debugger functionality. This page covers the implementation of stack unwinding in the Zig standard library.

For information about stack trace formatting and printing, see [Crash Reporting](#4.9.3). For DWARF debug information parsing, see [DWARF Debug Information](#4.9.1).

## Purpose and Scope

Stack unwinding enables the standard library to:
- Capture stack traces for error reporting (`captureCurrentStackTrace`)
- Print stack traces during panics (`writeCurrentStackTrace`)
- Support debugger-like frame traversal
- Provide context for crash reports

The implementation supports multiple unwinding strategies, automatically selecting the best available mechanism for each platform and architecture.

## Unwinding Architecture

```mermaid
graph TB
    subgraph "Public API"
        CaptureTrace["captureCurrentStackTrace()"]
        WriteTrace["writeCurrentStackTrace()"]
        DumpTrace["dumpCurrentStackTrace()"]
    end
    
    subgraph "Stack Iterator"
        StackIterator["StackIterator (union)"]
        CtxFirst["ctx_first: CpuContextPtr"]
        DI["di: SelfInfo.UnwindContext"]
        FP["fp: usize"]
    end
    
    subgraph "Unwinding Strategies"
        DwarfUnwind["DWARF CFI Unwinding"]
        FpUnwind["Frame Pointer Unwinding"]
    end
    
    subgraph "Platform SelfInfo"
        SelfInfoElf["SelfInfo/Elf.zig"]
        SelfInfoMachO["SelfInfo/MachO.zig"]
        SelfInfoWindows["SelfInfo/Windows.zig"]
    end
    
    subgraph "DWARF Infrastructure"
        DwarfUnwindType["Dwarf.Unwind"]
        SelfUnwinder["Dwarf.SelfUnwinder"]
        VirtualMachine["Unwind.VirtualMachine"]
    end
    
    CaptureTrace --> StackIterator
    WriteTrace --> StackIterator
    DumpTrace --> StackIterator
    
    StackIterator --> CtxFirst
    StackIterator --> DI
    StackIterator --> FP
    
    DI --> DwarfUnwind
    FP --> FpUnwind
    
    DwarfUnwind --> SelfInfoElf
    DwarfUnwind --> SelfInfoMachO
    DwarfUnwind --> SelfInfoWindows
    
    SelfInfoElf --> SelfUnwinder
    SelfInfoMachO --> SelfUnwinder
    
    SelfUnwinder --> DwarfUnwindType
    SelfUnwinder --> VirtualMachine
```

**Stack Unwinding Flow with Code Entities**

Sources: [lib/std/debug.zig:600-815](), [lib/std/debug/SelfInfo/Elf.zig:1-508](), [lib/std/debug/Dwarf/SelfUnwinder.zig:1-300]()

## Stack Iterator

The `StackIterator` type is the central abstraction for stack unwinding. It is a tagged union that can operate in three modes:

| Mode | Field | Description | When Used |
|------|-------|-------------|-----------|
| Context-first | `ctx_first: CpuContextPtr` | Reports PC from provided CPU context, then switches to another strategy | Signal handlers, when explicit context is provided |
| DWARF unwinding | `di: SelfInfo.UnwindContext` | Uses DWARF CFI information to unwind | When DWARF info available and architecture supported |
| Frame pointer | `fp: usize` | Follows frame pointer chain | Fallback when DWARF unavailable or unreliable |

```mermaid
stateDiagram-v2
    [*] --> ctx_first: opt_context_ptr != null
    [*] --> di: DWARF available && Native != noreturn
    [*] --> fp: fallback
    
    ctx_first --> di: after reporting PC
    ctx_first --> fp: after reporting PC
    
    di --> di: next()
    di --> fp: switch_to_fp
    
    fp --> fp: next()
    fp --> [*]: frame == 0
```

**StackIterator State Transitions**

Sources: [lib/std/debug.zig:817-951]()

### Initialization

The `StackIterator.init` function is marked `inline` to ensure it can safely use `@frameAddress` and `cpu_context.Native.current` without introducing an extra frame:

- If a `CpuContextPtr` is provided, starts in `ctx_first` mode
- Otherwise, captures the current context via inline assembly (`cpu_context.Native.current`)
- Falls back to `@frameAddress()` if CPU context capture is unavailable

Sources: [lib/std/debug.zig:834-868]()

### Frame Iteration

The `StackIterator.next` method returns one of three values:

```mermaid
graph LR
    Next["next()"]
    SwitchToFp[".switch_to_fp"]
    End[".end"]
    Frame[".frame: usize"]
    
    Next --> SwitchToFp
    Next --> End
    Next --> Frame
    
    SwitchToFp --> CheckStrategy["Check stratOk()"]
    CheckStrategy -->|allowed| ContinueFp["Continue with FP"]
    CheckStrategy -->|disallowed| End
    
    Frame --> RetAddr["Return address"]
```

**StackIterator.next Return Values**

Sources: [lib/std/debug.zig:886-951]()

## DWARF-Based Unwinding

DWARF-based unwinding uses Call Frame Information (CFI) from `.eh_frame` or `.debug_frame` sections to precisely restore register values at each frame.

### SelfInfo UnwindContext

Each platform's `SelfInfo` implementation provides an `UnwindContext` type when `can_unwind` is true:

| Platform | Implementation | Key Features |
|----------|----------------|--------------|
| ELF | `Dwarf.SelfUnwinder` | Uses `.eh_frame` or `.debug_frame`, includes FDE cache |
| Mach-O | `Dwarf.SelfUnwinder` | Uses compact unwind info or DWARF, handles dual strategies |
| Windows | Custom context + `UNWIND_HISTORY_TABLE` | Uses Windows `RtlVirtualUnwind` API |

Sources: [lib/std/debug/SelfInfo/Elf.zig:89-232](), [lib/std/debug/SelfInfo/MachO.zig:100-131](), [lib/std/debug/SelfInfo/Windows.zig:43-187]()

### Dwarf.SelfUnwinder

The `SelfUnwinder` type implements DWARF-based unwinding for ELF and Mach-O platforms:

```mermaid
graph TB
    subgraph "SelfUnwinder State"
        CpuState["cpu_state: Native"]
        PC["pc: usize"]
        CfiVM["cfi_vm: VirtualMachine"]
        ExprVM["expr_vm: StackMachine"]
    end
    
    subgraph "Unwinding Process"
        ComputeRules["computeRules()"]
        LookupFDE["Unwind.lookupPc()"]
        GetFDE["Unwind.getFde()"]
        RunVM["cfi_vm.runTo()"]
        Cache["CacheEntry"]
    end
    
    subgraph "Applying Rules"
        Next["next()"]
        EvalCFA["Evaluate CFA rule"]
        EvalRegs["Evaluate register rules"]
        UpdateState["Update cpu_state"]
    end
    
    ComputeRules --> LookupFDE
    LookupFDE --> GetFDE
    GetFDE --> RunVM
    RunVM --> Cache
    
    Next --> EvalCFA
    EvalCFA --> EvalRegs
    EvalRegs --> UpdateState
    
    PC --> ComputeRules
    Cache --> Next
    CfiVM --> RunVM
    ExprVM --> EvalCFA
    ExprVM --> EvalRegs
    UpdateState --> CpuState
```

**DWARF Unwinding Flow in SelfUnwinder**

Sources: [lib/std/debug/Dwarf/SelfUnwinder.zig:1-300]()

### CFI Virtual Machine

The `Unwind.VirtualMachine` interprets DWARF Call Frame Instructions to compute register rules:

| Register Rule Type | Meaning |
|-------------------|----------|
| `default` | Use ABI-specific default behavior |
| `undefined` | Register value is undefined (frame end) |
| `same_value` | Register unchanged from previous frame |
| `offset: i64` | Value at `CFA + offset` |
| `val_offset: i64` | Value is `CFA + offset` |
| `register: u8` | Value is in another register |
| `expression: []const u8` | Evaluate DWARF expression to get address |
| `val_expression: []const u8` | Evaluate DWARF expression to get value |

The CFA (Canonical Frame Address) can be:
- `reg_off`: Register value + offset (most common)
- `expression`: Result of DWARF expression evaluation

Sources: [lib/std/debug/Dwarf/Unwind/VirtualMachine.zig:1-471]()

### Unwind Caching

The `CacheEntry` structure caches computed CFI rules to avoid repeatedly parsing DWARF data:

```zig
pub const CacheEntry = struct {
    const max_rules = 32;
    
    pc: usize,
    cie: *const CommonInformationEntry,
    cfa_rule: CfaRule,
    num_rules: u8,
    rules_regs: [max_rules]u16,
    rules: [max_rules]RegisterRule,
};
```

Cache lookup is a simple hash table indexed by `pc`:
- `find(entries, pc)` checks if cached rules exist for an address
- `populate(entries)` stores computed rules in the cache
- Fixed-size cache (typically 2048 entries) in `SelfInfo`

Sources: [lib/std/debug/Dwarf/SelfUnwinder.zig:17-47](), [lib/std/debug/SelfInfo/Elf.zig:189-232]()

## Frame Pointer Unwinding

Frame pointer (FP) unwinding is a simpler, less reliable fallback strategy that follows the frame pointer chain. It is used when:
- DWARF information is unavailable
- DWARF unwinding encounters an error
- Architecture doesn't support DWARF unwinding

### FP Usability Classification

```zig
const FpUsability = enum {
    useless,  // FP unreliable, don't even try
    unsafe,   // FP might work but can crash
    safe,     // FP reliable enough for production
    ideal,    // FP is the primary mechanism
};
```

| Classification | Behavior | Example Architectures |
|----------------|----------|----------------------|
| `useless` | Never attempt FP unwinding | (none currently) |
| `unsafe` | Only use with `allow_unsafe_unwind` | Most architectures when DWARF fails |
| `safe` | Use without warnings | Some well-behaved environments |
| `ideal` | Skip DWARF entirely, use FP directly | x86 Windows (no `RtlVirtualUnwind`) |

Sources: [lib/std/debug.zig:886-932]()

### FP Unwinding Process

Frame pointer unwinding follows this algorithm:

1. Read the return address at `[fp + @sizeOf(usize)]`
2. Read the previous frame pointer at `[fp]`
3. Validate the new FP is within stack bounds
4. Continue until FP is null or invalid

On SPARC, special handling is required because the frame pointer points to the previous frame's save area rather than the current frame's.

Sources: [lib/std/debug.zig:933-951]()

## Platform-Specific Unwinding

### ELF (Linux, BSD, etc.)

ELF platforms use DWARF-based unwinding with these features:

- Unwind sections: `.eh_frame` (preferred), `.debug_frame` (fallback)
- `.eh_frame_hdr` provides fast FDE lookup via binary search table
- Module management via `dl_iterate_phdr` to discover loaded libraries
- Fixed-size unwind cache (2048 entries)

**Architecture Support**: aarch64, arc, csky, loongarch64, m68k, mips, or1k, riscv, s390x, x86, x86_64

Sources: [lib/std/debug/SelfInfo/Elf.zig:89-232]()

### Mach-O (macOS, iOS)

Mach-O platforms use a dual strategy:

1. **Compact Unwind Info** (primary): Fast, compressed format in `__unwind_info`
   - Regular pages: Direct encoding entries
   - Compressed pages: Index into encoding arrays
   - Can fall back to DWARF for complex cases

2. **DWARF** (fallback): Traditional `.eh_frame` when compact encoding insufficient

```mermaid
graph LR
    PC["PC Address"]
    CompactLookup["Lookup in __unwind_info"]
    Encoding["Get compact_unwind_encoding_t"]
    
    CheckMode["Check encoding.mode"]
    
    CompactUnwind["Apply compact rules"]
    DwarfFallback["Fall back to DWARF"]
    
    Result["New IP/FP/SP"]
    
    PC --> CompactLookup
    CompactLookup --> Encoding
    Encoding --> CheckMode
    
    CheckMode -->|direct| CompactUnwind
    CheckMode -->|DWARF mode| DwarfFallback
    
    CompactUnwind --> Result
    DwarfFallback --> Result
```

**Compact Unwind Strategy on Mach-O**

Sources: [lib/std/debug/SelfInfo/MachO.zig:100-400]()

### Windows

Windows uses the operating system's built-in unwinding:

- x86_64, aarch64, thumb: `RtlVirtualUnwind` + `RtlLookupFunctionEntry`
- Maintains `UNWIND_HISTORY_TABLE` for performance
- x86 (32-bit): No OS unwinding support, falls back to FP

The implementation wraps the Windows context structures to match the `UnwindContext` interface.

Sources: [lib/std/debug/SelfInfo/Windows.zig:43-187]()

## CPU Context Management

### Native CPU Context

The `cpu_context.Native` type represents the machine state for the current architecture:

```mermaid
graph TB
    subgraph "Architecture-Specific Contexts"
        X86_64["X86_64: gprs (14 regs)"]
        AArch64["Aarch64: x[31], sp, pc"]
        ARM["Arm: r[16]"]
        SPARC["Sparc: g, o, l, i, pc"]
        RISCV["Riscv: x[32], pc"]
    end
    
    subgraph "Operations"
        Current["current() - inline asm"]
        GetFp["getFp() - extract FP reg"]
        GetPc["getPc() - extract PC"]
        DwarfReg["dwarfRegisterBytes() - DWARF reg access"]
    end
    
    X86_64 --> Current
    AArch64 --> Current
    ARM --> Current
    SPARC --> Current
    RISCV --> Current
    
    Current --> GetFp
    Current --> GetPc
    Current --> DwarfReg
```

**CPU Context Architecture**

Each architecture provides:
- `current()`: Inline assembly to capture all registers
- `getFp()`: Extract frame pointer register
- `getPc()`: Extract program counter
- `dwarfRegisterBytes(register_num)`: Map DWARF register numbers to byte slices

Sources: [lib/std/debug/cpu_context.zig:1-1500]()

### Context Conversion

The CPU context can be initialized from:

1. **POSIX Signal Context**: `fromPosixSignalContext(*const anyopaque)`
   - Used in signal handlers (segfault, etc.)
   - Platform-specific conversions for each OS

2. **Windows Context**: `fromWindowsContext(*const CONTEXT)`
   - Converts Windows `CONTEXT` structure
   - Supports x86, x86_64, aarch64, thumb

Sources: [lib/std/debug/cpu_context.zig:34-215]()

## Integration with Stack Traces

### Capturing Stack Traces

`captureCurrentStackTrace` fills a buffer with return addresses:

```zig
pub fn captureCurrentStackTrace(
    options: StackUnwindOptions,
    addr_buf: []usize
) StackTrace;
```

The function:
1. Initializes `StackIterator` with optional context
2. Skips frames until `first_address` is reached
3. Collects up to `addr_buf.len` return addresses
4. Handles strategy transitions (DWARF to FP)
5. Returns a `StackTrace` with captured addresses

Sources: [lib/std/debug.zig:618-652]()

### Writing Stack Traces

`writeCurrentStackTrace` prints an annotated stack trace:

```zig
pub fn writeCurrentStackTrace(
    options: StackUnwindOptions,
    writer: *Writer,
    tty_config: tty.Config
) Writer.Error!void;
```

For each frame:
1. Obtain return address via `StackIterator.next()`
2. Look up symbol info via `SelfInfo.getSymbol()`
3. Print function name, file, line, column
4. Handle unwind errors gracefully (print warning, continue with FP if allowed)

Sources: [lib/std/debug.zig:656-742]()

### StackUnwindOptions

```zig
pub const StackUnwindOptions = struct {
    /// Skip frames until this return address
    first_address: ?usize = null,
    /// Unwind from this CPU context instead of current
    context: ?CpuContextPtr = null,
    /// Allow potentially-unsafe unwinding strategies
    allow_unsafe_unwind: bool = false,
};
```

Sources: [lib/std/debug.zig:600-612]()

## Architecture Support Matrix

| Architecture | DWARF Unwinding | FP Unwinding | Notes |
|--------------|-----------------|--------------|-------|
| x86_64 | ✓ (ELF, Mach-O) | ✓ | Windows uses `RtlVirtualUnwind` |
| x86 | ✓ (ELF) | ✓ | Windows has no OS unwinding |
| aarch64 | ✓ (ELF, Mach-O, Windows) | ✓ | Mach-O has compact unwind |
| arm/thumb | ✓ (Windows) | ✓ | ELF uses `.ARM.exidx` (unsupported) |
| riscv64 | ✓ (ELF) | ✓ | |
| s390x | ✓ (ELF) | ✓ | |
| mips/mips64 | ✓ (ELF) | ✓ | |
| sparc/sparc64 | ? | ✓ | Special FP handling required |
| wasm32/wasm64 | ✗ | ✗ | `@returnAddress()` unsupported |

Sources: [lib/std/debug.zig:248-263](), [lib/std/debug/SelfInfo/Elf.zig:89-176]()

---


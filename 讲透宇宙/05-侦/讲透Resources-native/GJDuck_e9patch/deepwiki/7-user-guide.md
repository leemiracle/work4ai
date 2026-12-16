<!-- source: DeepWiki mcp.deepwiki.com · repo GJDuck/e9patch · page 7 User Guide · fetched 2026-11-16 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [VERSION](VERSION)
- [contrib/libdw/system.h](contrib/libdw/system.h)
- [contrib/zydis/Makefile](contrib/zydis/Makefile)
- [doc/e9tool-user-guide.md](doc/e9tool-user-guide.md)
- [install.sh](install.sh)
- [src/e9tool/e9action.cpp](src/e9tool/e9action.cpp)
- [src/e9tool/e9action.h](src/e9tool/e9action.h)
- [src/e9tool/e9dwarf.cpp](src/e9tool/e9dwarf.cpp)
- [src/e9tool/e9elf.h](src/e9tool/e9elf.h)
- [src/e9tool/e9parser.cpp](src/e9tool/e9parser.cpp)
- [src/e9tool/e9parser.h](src/e9tool/e9parser.h)
- [src/e9tool/e9tool.h](src/e9tool/e9tool.h)

</details>



This guide provides practical information for users instrumenting binaries with E9Patch. It covers command-line usage, common workflows, optimization options, and troubleshooting. For information about building E9Patch from source, see [Building from Source](#6.1). For writing custom instrumentation code, see [Instrumentation](#5). For architectural details about how E9Patch works internally, see [System Architecture](#2).

---

## Basic Command Structure

E9Patch is invoked through the `e9tool` frontend using the following basic pattern:

```bash
e9tool -M <match-expression> -P <patch-specification> <input-binary>
```

**Core Components:**

| Component | Flag | Purpose | Example |
|-----------|------|---------|---------|
| **Match Expression** | `-M` or `--match` | Specifies which instructions to patch | `-M 'asm=/jmp.*/` |
| **Patch Specification** | `-P` or `--patch` | Specifies how to patch matched instructions | `-P print` |
| **Input Binary** | (positional) | Target ELF executable or shared object | `xterm` |
| **Output File** | `-o` or `--output` | Output path (default: `a.out` or `a.so`) | `-o xterm.patched` |

Multiple match/patch pairs can be specified to apply different instrumentations to different instruction sets.

Sources: [doc/e9tool-user-guide.md:39-74](), [README.md:44-68]()

---

## Workflow Overview

The following diagram illustrates the typical E9Patch workflow from user perspective:

```mermaid
graph TB
    User["User"]
    
    subgraph "Input Preparation"
        Binary["Target Binary<br/>(ELF/PE)"]
        MatchSpec["Match Expression<br/>-M 'condition'"]
        PatchSpec["Patch Specification<br/>-P action"]
        InstCode["Instrumentation Code<br/>(optional .c/.cpp)"]
    end
    
    subgraph "Compilation Phase"
        E9Compile["e9compile.sh"]
        InstBinary["Instrumentation Binary<br/>(.so file)"]
    end
    
    subgraph "Rewriting Phase"
        E9Tool["e9tool"]
        Disasm["Disassembly"]
        Matching["Instruction Matching"]
        PatchGen["Patch Generation"]
    end
    
    subgraph "Backend Phase"
        E9Patch["e9patch"]
        Tactics["Patching Tactics"]
        Embedding["Loader Embedding"]
    end
    
    Output["Patched Binary<br/>(a.out/a.so)"]
    Execution["Program Execution"]
    
    User -->|"provides"| Binary
    User -->|"writes"| MatchSpec
    User -->|"writes"| PatchSpec
    User -->|"writes (optional)"| InstCode
    
    InstCode -->|"compiled by"| E9Compile
    E9Compile -->|"produces"| InstBinary
    
    Binary --> E9Tool
    MatchSpec --> E9Tool
    PatchSpec --> E9Tool
    InstBinary -->|"referenced in -P"| E9Tool
    
    E9Tool --> Disasm
    Disasm --> Matching
    Matching --> PatchGen
    PatchGen -->|"JSON-RPC"| E9Patch
    
    E9Patch --> Tactics
    Tactics --> Embedding
    Embedding --> Output
    
    Output --> Execution
```

Sources: [doc/e9tool-user-guide.md:39-74](), [README.md:44-111]()

---

## Common Usage Patterns

### Pattern 1: Print Instrumentation

Print the assembly representation of matching instructions to stderr:

```bash
# Print all jump instructions
e9tool -M jmp -P print xterm

# Print all instructions that modify %rax
e9tool -M 'rax in writes' -P print xterm

# Print all call instructions with Intel syntax
e9tool -M call -P print xterm --syntax=intel
```

**Output during execution:**
```
jz 0x4064d5
jnz 0x4092d0
call 0x405300
```

Sources: [doc/e9tool-user-guide.md:61-85](), [README.md:49-68]()

### Pattern 2: Empty Instrumentation

Insert instrumentation hooks with no side effects (useful for testing overhead):

```bash
# Instrument all conditional jumps with empty trampoline
e9tool -M jcc -P empty xterm

# Instrument all memory access instructions
e9tool -M 'mem.size > 0' -P empty xterm
```

Sources: [doc/e9tool-user-guide.md:72-76](), [README.md:72-76]()

### Pattern 3: Call Instrumentation

Call user-defined instrumentation functions:

```bash
# Compile instrumentation code
e9compile.sh examples/counter.c

# Instrument all jumps with instruction counter
e9tool -M jmp -P 'entry()@counter' xterm

# Run with environment variable
FREQ=10000 ./a.out
```

**Instrumentation function signature:**
```c
void entry(void);  // No arguments
void entry(const void *addr);  // Instruction address
void entry(const void *addr, const uint8_t *instr, size_t size);  // Full context
```

Sources: [doc/e9tool-user-guide.md:87-111](), [README.md:88-111]()

### Pattern 4: Conditional Patching

Apply patches based on runtime conditions:

```bash
# Only instrument if custom function returns non-zero
e9tool -M jmp -P 'if entry()@filter break' xterm

# Conditionally jump to address returned by function
e9tool -M call -P 'if entry()@router goto' xterm
```

Sources: [doc/e9tool-user-guide.md:956-1034]()

---

## Matching Language

The matching language is a Boolean expression DSL for selecting instructions to patch.

### Basic Matching Constructs

```mermaid
graph TB
    subgraph "Match Expression Components"
        Expr["Match Expression"]
        
        subgraph "Value Types"
            Integer["Integer<br/>123, 0x1000"]
            String["String<br/>'mov', 'main'"]
            Register["Register<br/>rax, rbx, xmm0"]
            MemOp["Memory Operand<br/>mem64<0x100(%rsp)>"]
            Set["Set<br/>{rax,rbx,rcx}"]
            Regex["Regular Expression<br/>/jmp.*/"]
        end
        
        subgraph "Variable Attributes"
            Basic["asm, mnemonic, addr<br/>size, section"]
            Operands["op[i], src[i], dst[i]<br/>reg[i], mem[i], imm[i]"]
            OpFields["op[i].type, op[i].size<br/>op[i].base, op[i].index"]
            ControlFlow["BB.addr, BB.entry<br/>F.addr, F.name"]
            Debug["file, line, basename"]
        end
        
        subgraph "Operators"
            Comparison["==, !=, <, <=, >, >="]
            Boolean["and, or, not"]
            Set_Op["in (set membership)"]
            Arithmetic["+, -, *, /, %"]
            Bitwise["&, |, ^, ~, <<, >>"]
        end
    end
    
    Expr --> Value_Types
    Expr --> Variable_Attributes
    Expr --> Operators
```

### Common Matching Examples

| Match Expression | Description |
|------------------|-------------|
| `true` | Match every instruction |
| `asm == /jmp.*/` | Match all jump instructions (regex) |
| `call` | Match all call instructions |
| `jcc` | Match all conditional jump instructions |
| `ret` | Match all return instructions |
| `addr >= 0x400000 and addr < 0x500000` | Match address range |
| `section == ".text"` | Match instructions in .text section |
| `mnemonic == "mov"` | Match specific mnemonic |
| `op.size > 2` | Match instructions with 3+ operands |
| `reg[0] == rax` | First register operand is %rax |
| `mem[0].base == rsp` | Memory operand uses %rsp as base |
| `rax in writes` | Instruction writes to %rax |
| `{rax,rbx} in reads` | Instruction reads both %rax and %rbx |
| `op[0] == op[1]` | First two operands are identical |
| `size == 2` | 2-byte instruction |
| `BB.entry` | First instruction in basic block |
| `F.name == "malloc"` | Instruction in function named "malloc" |

Sources: [doc/e9tool-user-guide.md:223-781](), [src/e9tool/e9parser.cpp:47-373]()

### Instruction Specifiers

Reference instructions relative to the current instruction:

```
I[offset]   - Instruction set (all instructions)
BB[offset]  - Basic block set (requires -CFR)
F[offset]   - Function set (requires -CFR)
```

**Examples:**
```bash
# Match conditional jumps preceded by comparison
e9tool -M 'jcc and BB[-1].mnemonic == "cmp"' -P print xterm

# Match function entry points
e9tool -M 'F.entry' -P print xterm

# Match instructions followed by a return
e9tool -M 'I[1].ret' -P print xterm
```

Sources: [doc/e9tool-user-guide.md:660-698]()

---

## Patching Language

The patching language specifies how to modify matched instructions.

### Patch Position

Patches can be inserted at three positions:

| Position | Keyword | Behavior |
|----------|---------|----------|
| **Before** | `before` | Execute patch before instruction, then execute instruction |
| **Replace** | `replace` | Replace instruction with patch (default) |
| **After** | `after` | Execute instruction, then execute patch |

**Example:**
```bash
# Print after executing the instruction
e9tool -M ret -P 'after print' xterm

# Replace instruction with custom code
e9tool -M nop -P 'replace entry()@handler' xterm
```

Sources: [doc/e9tool-user-guide.md:823-848]()

### Builtin Trampolines

| Trampoline | Description |
|------------|-------------|
| `empty` | No-op instrumentation (minimal overhead) |
| `print` | Print instruction assembly to stderr |
| `trap` | Trigger SIGTRAP (debugger breakpoint) |
| `break` | Skip instruction and continue |
| `exit(code)` | Terminate process with exit code |
| `signal(sig)` | Raise signal (e.g., SIGILL, SIGSEGV) |

Sources: [doc/e9tool-user-guide.md:857-881]()

### Call Trampolines

Call user-defined instrumentation functions with metadata about the instruction:

```bash
# Basic syntax
e9tool -M <match> -P 'entry(<args>)@<binary>' <input>
```

**Argument Types:**

| Argument | Type | Description |
|----------|------|-------------|
| `addr` | `const void *` | Instruction virtual address |
| `asm` | `const char *` | Assembly string representation |
| `base` | `const void *` | ELF base address |
| `instr` | `const uint8_t *` | Instruction bytes |
| `next` | `const void *` | Next instruction address |
| `offset` | `off_t` | ELF file offset |
| `size` | `size_t` | Instruction size in bytes |
| `target` | `const void *` | Jump/call target (if static) |
| `&reg` | Register pointer | Pass register by pointer (e.g., `&rax`) |
| `op[i]` | Operand value | Pass operand value |
| `&op[i]` | Operand pointer | Pass operand by pointer |
| `state` | `const void *` | Full CPU state snapshot |

**Example with arguments:**
```bash
# Pass instruction address, bytes, and size
e9tool -M jmp -P 'entry(addr,instr,size,asm)@print' xterm
```

Sources: [doc/e9tool-user-guide.md:882-1301]()

---

## Optimization Levels

E9Tool supports multiple optimization levels that control the performance of the rewritten binary:

```bash
e9tool -O<level> -M <match> -P <patch> <binary>
```

| Level | Option | Performance | Coverage | Description |
|-------|--------|-------------|----------|-------------|
| **-O0** | `-O0` | Low | Good | Disable all optimizations |
| **-O1** | `-O1` | Medium | Good | Conservative performance optimization |
| **-O2** | `-O2` (default) | High | Good | Aggressive performance optimization |
| **-O3** | `-O3` | Highest | Good | Very aggressive optimization |
| **-Os** | `-Os` | Medium | Good | Optimize for binary size |

**Recommendation:** Use the default `-O2` for most cases. Use `-O3` for maximum performance when patching coverage is sufficient.

Sources: [doc/e9tool-user-guide.md:77-88]()

---

## Rewriting Modes

E9Patch supports three rewriting modes with different trade-offs:

### Mode Comparison Table

| Mode | Option | Performance | Robustness | Coverage | Use Case |
|------|--------|-------------|------------|----------|----------|
| **Default** | (none) | ★★☆ | ★★★ | ★★☆ | Production, maximum robustness |
| **CFR** | `-CFR` | ★★★ | ★½☆ | ★★½ | Performance-critical, well-formed binaries |
| **100%** | `-100` | ☆☆☆ | ★★★ | ★★★ | Full coverage required, performance acceptable |

### Default Mode

Classic binary rewriting without control-flow recovery. Most robust and reliable.

```bash
# Standard rewriting
e9tool -M jmp -P print xterm
```

**Characteristics:**
- No CFR analysis required
- Conservative patching strategy
- Maximum compatibility
- Moderate performance
- Good but not complete coverage

Sources: [doc/e9tool-user-guide.md:103-114]()

### CFR Mode (Control-Flow Recovery)

Enables control-flow recovery analysis for improved performance and coverage:

```bash
# Enable CFR mode
e9tool -CFR -M jmp -P print xterm
```

**Advantages:**
- Faster rewritten binary (up to 2x improvement)
- Higher patching coverage
- Faster rewriting process
- Enables BB.* and F.* matching attributes

**Caveats:**
- Heuristic-based CFR may be incomplete
- Potential rewriting errors in edge cases
- Not suitable for obfuscated or hand-crafted assembly
- May fail on binaries mixing code and data

Sources: [doc/e9tool-user-guide.md:143-161]()

### 100% Mode (Full Coverage)

Ensures every matched instruction is patched, even at significant performance cost:

```bash
# Enable full coverage mode
e9tool -100 -M jmp -P print xterm

# Combine with CFR for best of both
e9tool -100 -CFR -M jmp -P print xterm
```

**Mechanism:**
- Uses illegal opcodes (`int3`, `ud2`) for unpatchable instructions
- Installs SIGILL signal handler for trap handling
- Binary search in trap table for instruction lookup

**Caveats:**
- **Significant performance overhead** (orders of magnitude slower)
- Program cannot install its own SIGILL handler (errno=ENOSYS)
- May still fail to reach 100% due to address space exhaustion
- Breaks transparency for SIGILL-dependent programs

**Use Cases:**
- Debugging and analysis tools
- Coverage-critical instrumentation
- Test environments where performance is acceptable

Sources: [doc/e9tool-user-guide.md:163-188]()

---

## Compression Control

Control the output binary size and memory mapping count:

```bash
e9tool -c <level> -M <match> -P <patch> <binary>
```

| Level | Mappings | Binary Size | Description |
|-------|----------|-------------|-------------|
| `0` | Fewest | Largest | Minimal compression |
| `5` | Moderate | Moderate | Balanced |
| `9` (default) | Most | Smallest | Maximum compression |

**Trade-off:**
- Higher compression = smaller binary + more mmap() calls (potentially thousands)
- Lower compression = larger binary + fewer mmap() calls

**Recommendation:** Use default `-c9` unless the binary fails to load due to excessive mappings.

Sources: [doc/e9tool-user-guide.md:90-101]()

---

## Input/Output Control

### Disassembly Override

Override the default linear disassembler with external disassembly:

```bash
# Use custom disassembly from CSV file
e9tool --use-disasm disasm.csv -M <match> -P <patch> <binary>
```

**File Format:** Single-column CSV file with instruction addresses (one per line):
```
0x400500
0x400507
0x40050a
...
```

**Use Cases:**
- Binaries mixing code and data in `.text`
- Integration with advanced disassemblers (IDA Pro, Ghidra)
- Working around linear disassembly limitations

Sources: [doc/e9tool-user-guide.md:190-205]()

### Control-Flow Override

Override the internal CFR analysis with external CFR data:

```bash
# Use custom CFR targets from CSV file
e9tool --use-targets targets.csv -M <match> -P <patch> <binary>
```

**File Format:** CSV file with one or two columns:
```
address[,is_function]
```

**Example:**
```
0x400500,1    # Function entry
0x400520,0    # Basic block entry
0x400540,1    # Function entry
```

**Behavior:**
- First column: Jump/call target addresses
- Second column (optional): `1` = function entry, `0` = basic block only
- Affects matching with `BB.*` and `F.*` attributes only
- Does **not** affect E9Patch's internal CFR (controlled by `-CFR`)

Sources: [doc/e9tool-user-guide.md:206-221]()

### Exclusion Ranges

Exclude address ranges from disassembly and rewriting:

```bash
e9tool -E <range> -M <match> -P <patch> <binary>
# or
e9tool --exclude <range> -M <match> -P <patch> <binary>
```

**Range Syntax:**
```
RANGE ::= ADDR [..ADDR]
ADDR  ::= value [+ offset]
value ::= integer | symbol | section[.start|.end]
```

**Examples:**
```bash
# Exclude specific address range
e9tool -E '0x401000..0x402000' -M true -P print xterm

# Exclude from .text start to ChromeMain function
e9tool -E '.text..ChromeMain' -M true -P print xterm

# Exclude .plt section entirely
e9tool -E '.plt' -M true -P print xterm

# Exclude malloc PLT entry (16 bytes)
e9tool -E 'malloc..malloc+16' -M true -P print xterm
```

**Semantics:**
- Range `[LB..UB)` - excludes `[LB, UB)`, resumes at `UB`
- Single address `LB` implies `[LB..LB)` (zero-length range)
- No disassembly occurs in excluded ranges

**Use Cases:**
- Data embedded in `.text` section
- Problematic code sections
- Performance optimization (skip uninteresting code)

Sources: [doc/e9tool-user-guide.md:783-821]()

---

## CSV Integration

Import external analysis data for matching:

```bash
# Match against CSV data
e9tool -M 'mydata[0] == 1 and mydata[2] == "important"' -P print xterm
```

**File Format:** `mydata.csv` with first column as address:
```
address,column1,column2,column3
0x400100,1,Monday,0xaaa
0x400105,2,Tuesday,0xbbb
0x40010a,3,Wednesday,0xccc
```

**Access Pattern:**
- `mydata[0]` = address of current row (e.g., `0x400105`)
- `mydata[1]` = first data column (e.g., `2`)
- `mydata[2]` = second data column (e.g., `"Tuesday"`)

**Value Types:**
- Integers: parsed as `intptr_t`
- Strings: enclosed in quotes, preserved as `const char *`

**Use Cases:**
- Integration with external analysis tools
- Taint analysis results
- Control-flow information from specialized analyzers
- Custom metrics from profiling tools

Sources: [doc/e9tool-user-guide.md:700-726]()

---

## Troubleshooting Common Issues

### Issue 1: Rewriting Fails with "insufficient space" Error

**Symptom:**
```
error: failed to find sufficient virtual address space for trampolines
```

**Causes:**
- Address space exhaustion (especially with `-100` mode)
- Large number of patches
- Complex instrumentation code

**Solutions:**
1. Reduce number of patches with more specific matching:
   ```bash
   # Instead of matching everything
   e9tool -M true -P 'entry()@handler' binary
   
   # Match only specific instructions
   e9tool -M 'F.entry' -P 'entry()@handler' binary
   ```

2. Disable 100% mode if not needed:
   ```bash
   # Remove -100 flag
   e9tool -M jmp -P print binary  # Without -100
   ```

3. Reduce compression level:
   ```bash
   # Try lower compression
   e9tool -c 0 -M jmp -P print binary
   ```

Sources: [doc/e9tool-user-guide.md:163-183]()

### Issue 2: Patched Binary Crashes or Behaves Incorrectly

**Symptom:** Segmentation fault, illegal instruction, or incorrect behavior

**Diagnosis Steps:**

1. **Test with empty instrumentation:**
   ```bash
   e9tool -M <match> -P empty binary
   ./a.out
   ```
   If this crashes, the problem is with matching/patching strategy, not instrumentation code.

2. **Test with print instrumentation:**
   ```bash
   e9tool -M <match> -P print binary
   ./a.out 2>&1 | head -20
   ```
   Verify which instructions are being patched.

3. **Use default mode instead of CFR:**
   ```bash
   # Remove -CFR flag
   e9tool -M <match> -P <patch> binary
   ```

4. **Check for excluded ranges:**
   ```bash
   # Exclude data sections if binary mixes code/data
   e9tool -E '.rodata' -M <match> -P <patch> binary
   ```

**Common Causes:**
- CFR mode on obfuscated/hand-written assembly
- Patching data instead of code
- Instrumentation code corrupts program state
- Register clobbering in naked ABI

Sources: [doc/e9tool-user-guide.md:143-161]()

### Issue 3: Poor Performance After Patching

**Symptom:** Rewritten binary runs much slower than expected

**Solutions:**

1. **Use higher optimization level:**
   ```bash
   e9tool -O3 -M <match> -P <patch> binary
   ```

2. **Enable CFR mode (if binary is well-formed):**
   ```bash
   e9tool -CFR -O3 -M <match> -P <patch> binary
   ```

3. **Remove 100% mode if enabled:**
   ```bash
   # 100% mode has severe performance overhead
   e9tool -M <match> -P <patch> binary  # Without -100
   ```

4. **Reduce instrumentation frequency:**
   ```bash
   # Instead of every instruction
   e9tool -M 'random % 100 == 0' -P <patch> binary  # 1% sampling
   
   # Or only at function entries
   e9tool -M 'F.entry' -P <patch> binary
   ```

5. **Use naked ABI (if safe):**
   ```bash
   # Naked ABI avoids register save/restore overhead
   e9tool -M <match> -P 'naked entry()@handler' binary
   ```

Sources: [doc/e9tool-user-guide.md:1173-1202](), [doc/e9tool-user-guide.md:77-88]()

### Issue 4: Undefined Matching Attributes

**Symptom:**
```
warning: attribute undefined for instruction at 0x400123
```

**Cause:** Using optional attributes not available for all instructions

**Examples of undefined attributes:**
- `op[3]` when instruction has only 2 operands
- `mem[0].base` when operand is not a memory operand
- `target` for indirect jumps
- `F.name` for stripped binaries or non-function code
- `file`, `line` when binary not compiled with `-g`

**Solution:** Use `defined()` operator:
```bash
# Check if attribute is defined
e9tool -M 'defined(target) and target == &malloc' -P print binary

# Check for debug info
e9tool -M 'defined(file) and file == "main.c"' -P print binary

# Check operand exists
e9tool -M 'defined(op[3])' -P print binary
```

Sources: [doc/e9tool-user-guide.md:605-624]()

### Issue 5: Cannot Install Signal Handler (100% Mode)

**Symptom:**
```
sigaction(SIGILL, ...): Function not implemented (errno=ENOSYS)
```

**Cause:** 100% mode intercepts SIGILL and prevents program from installing handlers

**Solution:** This is expected behavior in 100% mode. Options:

1. **Remove 100% mode if full coverage not required:**
   ```bash
   e9tool -M <match> -P <patch> binary  # Without -100
   ```

2. **Accept the limitation** - program cannot use SIGILL
3. **Patch the program** to use a different signal if possible

Sources: [doc/e9tool-user-guide.md:176-180]()

### Issue 6: Binary Size Explosion

**Symptom:** Output binary much larger than input

**Cause:** Low compression or many patches

**Solutions:**

1. **Increase compression:**
   ```bash
   e9tool -c 9 -M <match> -P <patch> binary  # Maximum compression
   ```

2. **Use optimization for size:**
   ```bash
   e9tool -Os -c 9 -M <match> -P <patch> binary
   ```

3. **Reduce number of patches:**
   ```bash
   # Use more selective matching
   e9tool -M 'BB.entry' -P <patch> binary  # Only BB entries
   ```

Sources: [doc/e9tool-user-guide.md:90-101]()

---

## Help and Version Information

```bash
# Display help message
e9tool --help

# Display version
e9tool --version

# Display available options
e9tool -h
```

Sources: [doc/e9tool-user-guide.md:74]()

---


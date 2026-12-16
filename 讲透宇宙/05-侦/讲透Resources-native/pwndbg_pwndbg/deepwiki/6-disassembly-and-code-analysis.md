<!-- source: DeepWiki mcp.deepwiki.com · repo pwndbg/pwndbg · page 6 Disassembly and Code Analysis · fetched 2026-11-16 -->

# Disassembly and Code Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pwndbg/aglib/disasm/__init__.py](pwndbg/aglib/disasm/__init__.py)
- [pwndbg/aglib/disasm/disassembly.py](pwndbg/aglib/disasm/disassembly.py)
- [pwndbg/aglib/disasm/instruction.py](pwndbg/aglib/disasm/instruction.py)
- [pwndbg/aglib/disasm/loongarch64.py](pwndbg/aglib/disasm/loongarch64.py)
- [pwndbg/arguments.py](pwndbg/arguments.py)
- [pwndbg/commands/dumpargs.py](pwndbg/commands/dumpargs.py)
- [pwndbg/commands/nearpc.py](pwndbg/commands/nearpc.py)
- [pwndbg/commands/windbg.py](pwndbg/commands/windbg.py)
- [pwndbg/emu/emulator.py](pwndbg/emu/emulator.py)
- [pwndbg/lib/arch.py](pwndbg/lib/arch.py)
- [pwndbg/lib/regs.py](pwndbg/lib/regs.py)

</details>



This page documents the disassembly and code analysis features in pwndbg, which provide powerful capabilities for understanding program execution during debugging. These features allow users to examine instructions, predict execution flow, analyze conditional branches, and understand operand values in real-time.

For information about memory analysis features like hexdump and vmmap, see [Memory Analysis](#5). For specific details about memory display commands, see [Memory Display: Hexdump and Telescope](#5.4). For emulation implementation details, see [Emulation](#6.2).

## Key Components and Architecture

The disassembly and code analysis system in pwndbg consists of several interconnected components:

```mermaid
graph TD
    subgraph "User Interface"
        cmd["Commands (nearpc, emulate)"]
        wincmd["WinDbg Commands (u, dds)"]
    end
    
    subgraph "Disassembly Engine"
        disasm["Disassembly Core"]
        capstone["Capstone Engine"]
        enhance["Instruction Enhancement"]
        arch_dis["Architecture-Specific Assistants"]
    end
    
    subgraph "Emulation Engine"
        emu["Emulator"]
        unicorn["Unicorn Engine"]
        state["CPU State Management"]
        mem["Memory Management"]
    end
    
    subgraph "Integration"
        args["Argument Resolution"]
        sym["Symbol Resolution"]
        mem_analysis["Memory Analysis"]
    end
    
    cmd --> disasm
    wincmd --> disasm
    disasm --> capstone
    capstone --> enhance
    enhance --> arch_dis
    disasm --> emu
    emu --> unicorn
    emu --> state
    emu --> mem
    enhance --> args
    enhance --> sym
    enhance --> mem_analysis
```

Sources: [pwndbg/aglib/disasm/disassembly.py:1-603](), [pwndbg/emu/emulator.py:1-921](), [pwndbg/commands/nearpc.py:1-67](), [pwndbg/commands/windbg.py:1-482]()

## Disassembly Commands

### nearpc / pdisass / u

The primary disassembly command is `nearpc` (with aliases `pdisass` and `u`), which shows instructions around a specified address:

```
Usage: nearpc [-h] [-e] [pc] [lines]

Disassemble near a specified address.

positional arguments:
  pc           Address to disassemble near. If this is the only argument and the 
               value provided is small enough, it is interpreted as lines instead.
  lines        Number of lines to show on either side of the address.

optional arguments:
  -h, --help   Show this help message and exit
  -e, --emulate  Whether to emulate instructions to find the next ones or just
                 linearly disassemble.
```

### emulate

The `emulate` command provides similar functionality but always uses emulation to predict branch targets:

```
Usage: emulate [-h] [pc] [lines]

Like nearpc, but will emulate instructions from the current $PC forward.

positional arguments:
  pc        Address to emulate near.
  lines     Number of lines to show on either side of the address.

optional arguments:
  -h, --help  Show this help message and exit
```

Sources: [pwndbg/commands/nearpc.py:1-67]()

### WinDbg-Compatible Commands

pwndbg also provides WinDbg-compatible disassembly commands:

| Command | Description |
|---------|-------------|
| `u` | Alias for `nearpc` (disassemble) |
| `dds`/`kd`/`dps`/`dqs` | Dump pointers and symbols at an address |
| `bp` | Set a breakpoint |
| `bl` | List breakpoints |
| `bc` | Clear breakpoints |
| `bd` | Disable breakpoints |
| `be` | Enable breakpoints |

Sources: [pwndbg/commands/windbg.py:1-482]()

## Disassembly Process

The disassembly process follows this sequence:

```mermaid
sequenceDiagram
    participant "User" as User
    participant "Command" as Command
    participant "Disassembly" as Disasm
    participant "Capstone" as Capstone
    participant "Enhancer" as Enhancer
    participant "Emulator" as Emulator
    
    User->>Command: nearpc [address]
    Command->>Disasm: near(address)
    Disasm->>Capstone: disasm(address, size)
    Capstone-->>Disasm: raw instructions
    
    loop For each instruction
        Disasm->>Enhancer: enhance(instruction)
        
        alt Emulation enabled
            Disasm->>Emulator: single_step(instruction)
            Emulator-->>Enhancer: register/memory values
        end
        
        Enhancer-->>Disasm: enhanced instruction
    end
    
    Disasm-->>Command: formatted instructions
    Command-->>User: display disassembly
```

Sources: [pwndbg/aglib/disasm/disassembly.py:317-571](), [pwndbg/emu/emulator.py:827-895]()

## Instruction Representation and Enhancement

### PwndbgInstruction Class

The core of the disassembly system is the `PwndbgInstruction` class, which extends Capstone's basic instruction with additional contextual information:

| Field | Description |
|-------|-------------|
| `address` | Memory address of the instruction |
| `size` | Size of the instruction in bytes |
| `mnemonic` | Instruction mnemonic (e.g., "MOV") |
| `op_str` | Operand string (e.g., "RAX, RDX") |
| `next` | Address of the next instruction to execute |
| `target` | Target address for branch/call instructions |
| `target_string` | Symbol name at target if available |
| `condition` | Whether conditional instructions are taken |
| `annotation` | Additional context about operands |
| `operands` | Enhanced operand information |

Sources: [pwndbg/aglib/disasm/instruction.py:151-202](), [pwndbg/aglib/disasm/instruction.py:207-391]()

### Instruction Enhancement Process

```mermaid
graph TD
    instruction["Raw Instruction"] --> pwn_instruction["PwndbgInstruction"]
    pwn_instruction --> assistant["DisassemblyAssistant"]
    
    subgraph "Enhancement Steps"
        resolve_regs["Resolve Register Values"]
        resolve_mem["Resolve Memory References"]
        resolve_target["Resolve Jump Targets"]
        resolve_cond["Determine Branch Conditions"]
        annotate["Add Annotations"]
    end
    
    assistant --> resolve_regs
    resolve_regs --> resolve_mem
    resolve_mem --> resolve_target
    resolve_target --> resolve_cond
    resolve_cond --> annotate
    
    annotate --> enhanced["Enhanced Instruction"]
```

Sources: [pwndbg/aglib/disasm/disassembly.py:234-266](), [pwndbg/aglib/disasm/instruction.py:207-391]()

## Emulation Capabilities

pwndbg uses Unicorn Engine to emulate instructions and predict execution flow.

### Emulator Class

The `Emulator` class initializes with the current processor state and provides methods to:

| Method | Purpose |
|--------|---------|
| `single_step()` | Execute a single instruction |
| `until_jump()` | Emulate until a jump instruction |
| `until_call()` | Emulate until a call instruction |
| `telescope()` | Follow pointer chains in memory |
| `read_memory()` | Read memory within the emulated context |
| `format_telescope()` | Format pointer chains for display |

Sources: [pwndbg/emu/emulator.py:218-921]()

### Architecture Support in Emulation

The emulator supports various architectures through mapping tables:

```mermaid
graph TD
    subgraph "Architecture Mapping"
        map_arch["arch_to_UC\ni386, x86-64, arm,\naarch64, mips, etc."]
    end
    
    subgraph "Register Mapping"
        map_reg["arch_to_reg_const_map\nRegisters to Unicorn constants"]
    end
    
    subgraph "Emulated Instruction"
        inst["Instruction"]
        target["Determine Branch Target"]
        cond["Evaluate Condition"]
        next["Compute Next PC"]
    end
    
    map_arch --> inst
    map_reg --> inst
    inst --> target
    inst --> cond
    target --> next
    cond --> next
```

Sources: [pwndbg/emu/emulator.py:82-127](), [pwndbg/emu/emulator.py:166-185]()

## Architecture-Specific Features

pwndbg customizes disassembly for different architectures through architecture-specific assistants:

| Architecture | Special Features |
|--------------|------------------|
| x86/x86-64 | FLAGS register interpretation, REP prefixes |
| ARM/AArch64 | Conditional execution, Thumb mode switching |
| MIPS | Branch delay slots, branch likely instructions |
| RISC-V | Compressed instructions, branch instructions |
| SPARC | Register windows, branch delay slots |
| LoongArch64 | Branch instructions with different condition codes |

Each architecture has a dedicated `RegisterSet` defining its register structure:

```mermaid
graph TD
    reg_set["RegisterSet"] --> pc["PC Register\n(rip, pc, eip)"]
    reg_set --> sp["Stack Pointer\n(rsp, sp, esp)"]
    reg_set --> frame["Frame Pointer\n(rbp, fp, ebp)"]
    reg_set --> flags["Flags Register\n(eflags, cpsr)"]
    reg_set --> gpr["General Purpose\nRegisters"]
    reg_set --> ret_addr["Return Address\nRegisters"]
    reg_set --> args["Argument\nRegisters"]
```

Sources: [pwndbg/lib/regs.py:32-109](), [pwndbg/lib/regs.py:206-737](), [pwndbg/aglib/disasm/loongarch64.py:1-100]()

## Integration with Other Features

### Function Argument Analysis

pwndbg can analyze function calls in the disassembly and show arguments:

```
dumpargs/args command output example:
        rdi:      0x7ffff7ffd040 → 0x68732f6e69622f /* '/bin/sh' */
        rsi:      0x7fffffffdda0 → 0x0
        rdx:      0x7fffffffde68 → 0x0
```

The system identifies:
- The called function (by resolving the target symbol)
- The ABI used for argument passing
- The actual argument values (by reading registers or stack)

Sources: [pwndbg/arguments.py:1-176](), [pwndbg/commands/dumpargs.py:1-63]()

### Emulated Memory Access

The emulator provides memory access capabilities to support instruction emulation:

| Method | Purpose |
|--------|---------|
| `read_memory()` | Read emulated memory |
| `memory_read_string()` | Read null-terminated strings |
| `map_page()` | Map memory pages into emulator |
| `hook_mem_invalid()` | Handle unmapped memory access |

This allows the disassembly to show memory values and resolved strings even for pointer dereferences that aren't directly accessible in the target process.

Sources: [pwndbg/emu/emulator.py:309-355](), [pwndbg/emu/emulator.py:525-550](), [pwndbg/emu/emulator.py:619-672]()

## Conclusion

The disassembly and code analysis system in pwndbg provides a powerful set of tools for understanding program execution. By combining Capstone's disassembly capabilities with Unicorn's emulation power and pwndbg's enhancements, it creates a rich interactive debugging experience that assists in program analysis, vulnerability research, and exploit development.

---


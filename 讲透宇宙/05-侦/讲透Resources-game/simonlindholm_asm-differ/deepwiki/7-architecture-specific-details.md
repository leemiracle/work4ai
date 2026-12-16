<!-- source: DeepWiki mcp.deepwiki.com · repo simonlindholm/asm-differ · page 7 Architecture-Specific Details · fetched 2026-11-16 -->

# Architecture-Specific Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diff.py](diff.py)
- [test.py](test.py)

</details>



This page provides detailed technical information about how asm-differ handles each supported processor architecture. It covers the architecture-specific processing pipeline, relocation handling, normalization rules, and special features for MIPS, PowerPC, AArch64, ARM32, x86, SH2/SH4, and m68k.

For general information about the overall architecture support system design, see [Core Architecture](#3). For configuration of architecture-specific settings in `diff_settings.py`, see [Project Settings](#5.1).

## Overview

asm-differ supports multiple processor architectures through a plugin-style system where each architecture implements its own processor class and settings. The system handles architecture-specific assembly syntax, relocation types, branch detection, and normalization rules.

**Supported Architectures:**
- MIPS (32-bit and 64-bit)
- PowerPC (PPC)
- AArch64 (ARM 64-bit)
- ARM32
- x86 (16-bit and 32-bit)
- SH2 and SH4 (SuperH)
- m68k (Motorola 68000)

Sources: [diff.py:68-68](), [diff.py:624-628]()

## Architecture Support Framework

### Base Components

The architecture support system consists of three main components that work together:

```mermaid
graph TB
    getArch["get_arch(arch_str)<br/>Factory Function"]
    ArchSettings["ArchSettings<br/>Dataclass"]
    AsmProcessor["AsmProcessor<br/>Base Class"]
    
    subgraph "Architecture-Specific Implementations"
        ProcMIPS["AsmProcessorMIPS"]
        ProcPPC["AsmProcessorPPC"]
        ProcAArch64["AsmProcessorAArch64"]
        ProcARM32["AsmProcessorARM32"]
        ProcX86["AsmProcessorX86"]
        ProcSH2["AsmProcessorSH2"]
        ProcM68k["AsmProcessorM68k"]
    end
    
    getArch -->|"returns"| ArchSettings
    ArchSettings -->|"references proc"| AsmProcessor
    
    AsmProcessor <|-- ProcMIPS
    AsmProcessor <|-- ProcPPC
    AsmProcessor <|-- ProcAArch64
    AsmProcessor <|-- ProcARM32
    AsmProcessor <|-- ProcX86
    AsmProcessor <|-- ProcSH2
    AsmProcessor <|-- ProcM68k
```

Sources: [diff.py:624-628](), [diff.py:1595-1630](), [diff.py:2632-2650]()

### ArchSettings Dataclass

The `ArchSettings` dataclass defines architecture-specific configuration including regex patterns and instruction sets:

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `str` | Architecture identifier (e.g., "mips", "ppc") |
| `re_int` | `Pattern[str]` | Regex for matching integer literals |
| `re_comment` | `Pattern[str]` | Regex for matching assembly comments |
| `re_reg` | `Pattern[str]` | Regex for matching register names |
| `re_sprel` | `Pattern[str]` | Regex for matching stack pointer relative addressing |
| `re_large_imm` | `Pattern[str]` | Regex for matching large immediate values |
| `re_imm` | `Pattern[str]` | Regex for matching immediate values |
| `re_reloc` | `Pattern[str]` | Regex for matching relocation lines from objdump |
| `branch_instructions` | `Set[str]` | Set of branch/jump instruction mnemonics |
| `instructions_with_address_immediates` | `Set[str]` | Instructions that use address immediates |
| `arch_flags` | `List[str]` | Additional objdump flags for this architecture |
| `branch_likely_instructions` | `Set[str]` | Branch-likely instructions (MIPS) |
| `proc` | `Type[AsmProcessor]` | Reference to processor class |
| `big_endian` | `Optional[bool]` | Endianness indicator |
| `delay_slot_instructions` | `Set[str]` | Instructions with delay slots |

Sources: [diff.py:2632-2650]()

### AsmProcessor Base Class

The `AsmProcessor` base class defines the interface for architecture-specific processing:

**Key Methods:**

| Method | Purpose | When Called |
|--------|---------|-------------|
| `preprocess_objdump(objdump: str)` | Early normalization of objdump output | During `run_objdump()` before parsing |
| `pre_process(mnemonic, args, next_row, comment)` | Pre-parse instruction normalization | Before creating `Line` objects |
| `process_reloc(row, prev)` | Handle relocation annotations | When relocation line is encountered |
| `normalize(mnemonic, row)` | Apply architecture-specific normalization | Once per instruction line |
| `post_process(lines)` | Final processing after all lines parsed | After complete function parsed |
| `is_end_of_function(mnemonic, args)` | Detect function end | For `--stop-at-ret` feature |

Sources: [diff.py:1595-1630]()

### Processing Pipeline

```mermaid
sequenceDiagram
    participant objdump as objdump output
    participant preproc as preprocess_objdump
    participant parse as process function
    participant pre as pre_process
    participant reloc as process_reloc
    participant norm as normalize
    participant post as post_process
    participant lines as Line objects
    
    objdump->>preproc: Raw assembly text
    preproc->>parse: Normalized text
    
    loop For each line
        parse->>pre: mnemonic, args
        pre->>parse: Modified mnemonic, args
        
        alt Relocation line
            parse->>reloc: reloc line, prev line
            reloc->>parse: Modified line
        end
        
        parse->>norm: mnemonic, row
        norm->>parse: Normalized row
    end
    
    parse->>post: All Line objects
    post->>lines: Final processed lines
```

Sources: [diff.py:1595-1630](), [diff.py:1180-1208]()

## MIPS Architecture

### Overview

MIPS support includes both 32-bit and 64-bit variants with comprehensive relocation handling and branch delay slot detection.

**Architecture Identifier:** `"mips"`

**Processor Class:** `AsmProcessorMIPS`

Sources: [diff.py:1631-1683]()

### Relocation Types

The MIPS processor handles the following relocation types:

| Relocation Type | Format | Purpose |
|----------------|--------|---------|
| `R_MIPS_LO16` | `%lo(symbol)` | Low 16 bits of address |
| `R_MIPS_HI16` | `%hi(symbol)` | High 16 bits of address |
| `R_MIPS_26` | `symbol` | 26-bit function call target |
| `R_MIPS_PC16` | `symbol` | PC-relative 16-bit branch |
| `R_MIPS_GPREL16` | `%gp_rel(symbol)` | GP-relative addressing |
| `R_MIPS_GOT16` | `%got(symbol)` | Global Offset Table entry |
| `R_MIPS_CALL16` | `%call16(symbol)` | GOT entry for function call |
| `R_MIPS_LITERAL` | Special handling | Float literals (MWCC) |
| `R_MIPS_NONE` | Ignored | No-op relocation |
| `R_MIPS_JALR` | Ignored | Jump-and-link optimization hint |

Sources: [diff.py:1636-1676]()

### Branch Instructions

MIPS branch instructions are divided into two categories:

**Standard Branch Instructions:**
```
b, beq, bne, beqz, bnez, bgez, bgtz, blez, bltz, bc1t, bc1f
```

**Branch-Likely Instructions:**
```
beql, bnel, beqzl, bnezl, bgezl, bgtzl, blezl, bltzl, bc1tl, bc1fl
```

Branch-likely instructions have their delay slot marked differently when the branch is not taken.

Sources: [diff.py:2652-2678]()

### Function End Detection

MIPS functions are detected to end at `jr ra` instructions (jump register to return address). The processor tracks when it has seen `jr ra` and marks the following instruction (delay slot) as the true end.

Sources: [diff.py:1677-1683]()

### Special Handling

**MWCC Literal Relocations:** The MW CodeWarrior compiler (MWCC) emits `R_MIPS_LITERAL` relocations for float literals with a different structure than GCC. The processor removes redundant addends in these cases.

Sources: [diff.py:1667-1673]()

## PowerPC (PPC) Architecture

### Overview

PowerPC support includes handling of SDA21 (Small Data Area) relocations and various addressing modes.

**Architecture Identifier:** `"ppc"`

**Processor Class:** `AsmProcessorPPC`

Sources: [diff.py:1685-1786]()

### Pre-Processing

PPC requires significant pre-processing to normalize variations in assembly output:

```mermaid
graph LR
    Input["Raw PPC Assembly"]
    SDA21["SDA21 Normalization<br/>r2/r13 → r0"]
    RelBranch["REL24/REL14<br/>Branch Fixup"]
    BLComment["bl Comment<br/>Substitution"]
    Output["Normalized Assembly"]
    
    Input --> SDA21
    SDA21 --> RelBranch
    RelBranch --> BLComment
    BLComment --> Output
```

Sources: [diff.py:1686-1737]()

### SDA21 Relocation Handling

The `R_PPC_EMB_SDA21` relocation causes the linker to transform register `r0` into `r2` or `r13` for small data area access. The processor normalizes both forms to use `r0` for consistent diffing:

- `(r2)` → `(0)`
- `(r13)` → `(0)`
- `,r2,` → `,0,`
- `,r13,` → `,0,`

Additionally, `li` and `lis` pseudo-instructions with SDA21 relocations are converted to `addi` with a `0` base register.

Sources: [diff.py:1689-1708]()

### Relocation Types

| Relocation Type | Format | Purpose |
|----------------|--------|---------|
| `R_PPC_REL24` | `symbol` | 24-bit relative branch |
| `R_PPC_REL14` | `symbol` | 14-bit conditional branch |
| `R_PPC_ADDR16_HI` | `symbol@h` | High 16 bits |
| `R_PPC_ADDR16_HA` | `symbol@ha` | High-adjusted 16 bits |
| `R_PPC_ADDR16_LO` | `symbol@l` | Low 16 bits |
| `R_PPC_ADDR16` | `symbol` | 16-bit absolute address |
| `R_PPC_EMB_SDA21` | `symbol@sda21` | Small data area access |

Sources: [diff.py:1739-1783]()

### Branch Instructions

PowerPC branch instruction set:

```
b, ba, bl, bla, bc, bca, bcl, bcla, bcctr, bcctrl, bclr, bclrl,
beq, beqa, beql, beqla, beqctr, beqctrl, beqlr, beqlrl,
bne, bnea, bnel, bnela, bnectr, bnectrl, bnelr, bnelrl,
blt, blta, bltl, bltla, bltctr, bltctrl, bltlr, bltlrl,
ble, blea, blel, blela, blectr, blectrl, blelr, blelrl,
bgt, bgta, bgtl, bgtla, bgtctr, bgtctrl, bgtlr, bgtlrl,
bge, bgea, bgel, bgela, bgectr, bgectrl, bgelr, bgelrl
```

Sources: [diff.py:2707-2734]()

### Function End Detection

PPC functions end at `blr` (branch to link register) instructions.

Sources: [diff.py:1784-1786]()

## AArch64 Architecture

### Overview

AArch64 (ARM 64-bit) support focuses on normalizing GOT (Global Offset Table) access patterns.

**Architecture Identifier:** `"aarch64"`

**Processor Class:** `AsmProcessorAArch64`

Sources: [diff.py:1974-2022]()

### ADRP Pair Normalization

When `--ignore-addr-diffs` is enabled, the processor normalizes ADRP + LDR/ADD instruction pairs used for GOT access:

```mermaid
stateDiagram-v2
    [*] --> Scan
    Scan --> AdrpFound: adrp x0, <addr>
    AdrpFound --> RegisterTracked: Track register x0
    RegisterTracked --> PairComplete: ldr/add uses x0
    PairComplete --> [*]: Normalize both instructions
```

**Pattern Detection:**
1. When `adrp` instruction is seen, the destination register is tracked
2. When a subsequent `ldr` or `add` instruction uses the tracked register, the pair is recognized
3. Both instructions have their addresses normalized to `<ignore>`

Sources: [diff.py:1975-2021]()

### Example Normalization

**Original:**
```assembly
adrp  x0, 0x12340000
ldr   x1, [x0, #0x120]
```

**Normalized (with --ignore-addr-diffs):**
```assembly
adrp  x0, <ignore>
ldr   x1, [x0, #<imm>]
```

Sources: [diff.py:1992-2019]()

### Branch Instructions

AArch64 branch instruction set includes conditional and unconditional variants:

```
b, bl, br, blr, ret, cbz, cbnz, tbz, tbnz,
b.eq, b.ne, b.cs, b.cc, b.mi, b.pl, b.vs, b.vc,
b.hi, b.ls, b.ge, b.lt, b.gt, b.le, b.al
```

Sources: [diff.py:2707-2734]()

## ARM32 Architecture

### Overview

ARM32 support includes sophisticated jump table detection and data pool handling.

**Architecture Identifier:** `"arm32"`

**Processor Class:** `AsmProcessorARM32`

Sources: [diff.py:1808-1972]()

### Jump Table Processing

ARM32 uses a sophisticated algorithm to detect and process jump tables:

```mermaid
graph TB
    Start["Scan Assembly"]
    FindAdd["Find 'add pc, r<n>'"]
    FindCmp["Search Backwards<br/>for 'cmp r<n>, #<count>'"]
    CountEntries["Calculate Entry Count"]
    ProcessTable["Process Table Entries"]
    SplitWord["Split .word into<br/>Two .short Entries"]
    AddTarget["Add Branch Target<br/>Annotation"]
    
    Start --> FindAdd
    FindAdd --> FindCmp
    FindCmp --> CountEntries
    CountEntries --> ProcessTable
    ProcessTable --> SplitWord
    SplitWord --> AddTarget
```

Sources: [diff.py:1816-1893]()

### Jump Table Detection Algorithm

1. **Find Jump Table Start:** Look for `add pc, r<reg>` instruction
2. **Count Entries:** Search backwards for most recent `cmp r<reg>, #<value>` instruction
3. **Parse Entries:** Following the `add pc` instruction, parse `.word` and `.short` entries
4. **Normalize Format:** Convert all `.word` entries into two `.short` entries
5. **Calculate Targets:** Add branch target addresses as comments

**Entry Format:**
```assembly
; Original .word entry at address 0x44:
44:   00060032    .word   0x00060032

; Converted to .short entries:
44:   0032        .short  0x0032  ; 0x<target_addr>
46:   0006        .short  0x0006  ; 0x<target_addr>
```

Sources: [diff.py:1816-1893]()

### Data Pool Handling

ARM32 uses PC-relative `ldr` instructions to access data pools (literal pools). The processor:

1. **Detects Pool Loads:** Matches pattern `ldr r<n>, [pc, #<offset>]`
2. **Resolves Addresses:** Extracts target address from comment
3. **Post-Processes:** Adds data value and address to instruction display

**Pattern Matching:**
```
ldr r4, [pc, #56]    ; (4c <AddCoins+0x4c>)
```

Sources: [diff.py:1803-1806](), [diff.py:1951-1968]()

### Relocation Types

| Relocation Type | Handling | Notes |
|----------------|----------|-------|
| `R_ARM_V4BX` | Ignored | Converts `bx <reg>` to `mov pc,<reg>` |
| `R_ARM_ABS32` | Symbol reference | Special handling for code vs data |

Sources: [diff.py:1895-1917]()

### Normalization Features

**Data Pool Normalization:** When `--ignore-addr-diffs` is disabled, the processor still normalizes data pool loads by removing address information, keeping only the register and offset.

**Branch Normalization:** When `--ignore-addr-diffs` is enabled, `bl` (branch-and-link) instructions have their target addresses replaced with `<ignore>`.

Sources: [diff.py:1918-1934]()

### Branch Instructions

ARM32 has conditional branch variants using suffix conditions:

```
b, beq, bne, bcs, bcc, bmi, bpl, bvs, bvc, bhi, bls, bge, blt, bgt, ble, bal,
bl, bleq, blne, blcs, blcc, blmi, blpl, blvs, blvc, blhi, blls, blge, bllt, blgt, blle, blal
```

Plus Thumb variants with `.n` and `.w` suffixes.

Sources: [diff.py:2680-2705]()

### Post-Processing

After parsing, ARM32 performs two post-processing passes:

1. **Jump Table Post-Processing:** Sets `branch_target` field on jump table entry lines
2. **Data Pool Post-Processing:** Adds data values and addresses to pool load instructions

Sources: [diff.py:1969-1972](), [diff.py:1935-1950](), [diff.py:1951-1968]()

## x86 Architecture

### Overview

x86 support handles 16-bit and 32-bit x86 architectures with complex relocation matching.

**Architecture Identifier:** `"x86"`

**Processor Class:** `AsmProcessorX86`

Sources: [diff.py:2024-2193]()

### Pre-Processing

x86 pre-processing handles function call argument substitution from comments:

**Pattern:** If a `call` instruction has a comment that doesn't match `<.text+0x...>`, replace the arguments with the comment contents.

Sources: [diff.py:2025-2041]()

### Relocation Types

x86 supports numerous relocation types due to its long history:

| Relocation Type | Purpose |
|----------------|---------|
| `R_386_32` | 32-bit absolute address |
| `R_386_PC32` | 32-bit PC-relative |
| `R_386_16` | 16-bit absolute |
| `R_386_PC16` | 16-bit PC-relative |
| `R_386_8` | 8-bit absolute |
| `R_386_PC8` | 8-bit PC-relative |
| `R_386_GOT32` | GOT entry |
| `R_386_PLT32` | PLT entry |
| `R_386_GOTOFF` | GOT-relative offset |
| `R_386_GOTPC` | GOT PC-relative |
| `dir32`, `DISP32` | Direct 32-bit (OMF) |
| `OFF16`, `OFF32` | Offset (OMF) |
| `OFFPC16`, `OFFPC32` | PC-relative offset (OMF) |
| `FAR16` | Far pointer |
| `SEG` | Segment value |

Sources: [diff.py:2043-2179]()

### Address Immediate Matching

The x86 processor uses a complex cascade of regex patterns to locate address immediates in various instruction formats:

1. **Function Calls:** `lcall`, `call`, `jmp` instructions
2. **Direct Relocations:** Simple `0x0` or `0` at end of arguments
3. **Parenthesized:** `0x0(%si)` patterns
4. **Prefixed Forms:** `$0x0`, `*0x0` patterns
5. **Offset Forms:** With negative and hex values

Sources: [diff.py:2068-2128]()

### Branch Instructions

x86 branch instructions include unconditional and conditional jumps:

```
jmp, ja, jae, jb, jbe, jc, jcxz, jecxz, je, jg, jge, jl, jle, jna, jnae,
jnb, jnbe, jnc, jne, jng, jnge, jnl, jnle, jno, jnp, jns, jnz, jo, jp,
jpe, jpo, js, jz, loop, loope, loopne, loopnz, loopz
```

Sources: [diff.py:2736-2745]()

### Function End Detection

x86 functions end at `ret` instructions.

Sources: [diff.py:2191-2193]()

## SH2/SH4 Architecture

### Overview

SuperH (SH2 and SH4) support includes the most complex preprocessing logic to handle literal pools and jump tables that objdump may misinterpret as code.

**Architecture Identifier:** `"sh2"` (also used for SH4)

**Processor Class:** `AsmProcessorSH2`

Sources: [diff.py:2214-2581]()

### Preprocessing Overview

SH2 preprocessing is the most sophisticated of all architectures because objdump may decode literal pool data as instructions. The processor:

1. **Detects Endianness** from instruction byte patterns
2. **Collects Relocations** in first pass
3. **Identifies Literal Pools** by scanning for PC-relative `mov` instructions
4. **Detects Jump Tables** by analyzing `braf`/`jmp` with preceding `mova` instructions
5. **Reconstructs Data** by replacing misinterpreted instructions with correct `.word`/`.long` directives

```mermaid
graph TB
    Input["Raw objdump Output"]
    Endian["Detect Endianness"]
    Collect["Collect Relocations<br/>Immediates & Jump Tables"]
    Normalize["Normalize mov Instructions<br/>to PC-Relative Notation"]
    Reconstruct["Reconstruct Literal Pools<br/>and Jump Tables"]
    Output["Corrected Assembly"]
    
    Input --> Endian
    Endian --> Collect
    Collect --> Normalize
    Normalize --> Reconstruct
    Reconstruct --> Output
```

Sources: [diff.py:2232-2282]()

### Endianness Detection

The processor automatically detects endianness by examining PC-relative `mov` instruction encodings:

**Detection Algorithm:**
- For `mov.l`: Check if instruction bits match big-endian encoding
- For `mov.w`: Check if instruction bits match big-endian encoding  
- For `mova`: Check if instruction bits match big-endian encoding

Sources: [diff.py:2468-2495]()

### Literal Pool Handling

**PC-Relative Load Pattern:**
```
mov.l   150 <_bar+0x12>,r4     ! 154 <_main>
```

**Normalized to:**
```
mov.l   @(0x10,pc),r4 ! 150
```

The processor:
1. Detects PC-relative `mov.l`, `mov.w`, and `mova` instructions
2. Converts to `@(offset,pc)` notation for consistency
3. Tracks literal pool locations
4. Reconstructs misinterpreted pool data as `.word` or `.long` directives

Sources: [diff.py:2200-2212](), [diff.py:2371-2406]()

### Jump Table Detection

SH2 jump tables use the following pattern:

```assembly
cmp/hs  #<count>,r1    ; Compare with case count
bt      <beyond_table>  ; Branch if out of range
mova    @(<table>,pc),r0 ; Get table address
mov.w   @(r0,r1),r1    ; Load table entry
braf    r1              ; Jump to target
nop
; Table entries follow
```

**Detection Algorithm:**
1. Find `braf` or `jmp` instruction
2. Search 4 instructions backwards for `mova`
3. If found, search up to 10 instructions backwards for `cmp` with immediate
4. Extract entry count from `cmp` immediate (adjust for `gt`/`hi` vs `ge`/`hs`)
5. Mark table region and process entries

Sources: [diff.py:2408-2437](), [diff.py:2439-2466]()

### Relocation Types

| Relocation Type | Purpose | Handling |
|----------------|---------|----------|
| `R_SH_DIR32` | 32-bit absolute | Add symbol with addend |
| `R_SH_DIR16` | 16-bit absolute | Add symbol with addend |
| `R_SH_IND12W` | 12-bit branch | Ignore (already in instruction) |
| `R_SH_DIR8WPL` | PC-relative mov.l | Ignore (already normalized) |
| `R_SH_DIR8WPN` | Branch with PC | Ignore (bt instruction) |
| `R_SH_DIR8WPZ` | PC-relative mov.w | Ignore (already normalized) |
| `R_SH_CODE` | GNU marker | Ignore |
| `R_SH_DATA` | GNU marker | Ignore |
| `R_SH_LABEL` | GNU marker | Ignore |
| `R_SH_ALIGN` | GNU alignment | Ignore |

Sources: [diff.py:2497-2538]()

### Post-Processing

SH2 performs two post-processing passes:

1. **Jump Table Post-Processing:** Sets `branch_target` for entries marked with `! tgt <addr>` comments
2. **Data Pool Post-Processing:** Adds literal values and addresses to PC-relative load instructions

Sources: [diff.py:2548-2577]()

### Function End Detection

SH2/SH4 functions end at `rts` (return from subroutine) instructions.

Sources: [diff.py:2579-2581]()

### Test Coverage

The SH2 processor has comprehensive test coverage in the test suite, covering:
- Comment parsing edge cases
- Immediate value parsing (signed/unsigned, various ranges)
- Branch target detection

Sources: [test.py:6-187]()

## m68k Architecture

### Overview

Motorola 68000 (m68k) support includes AT&T syntax normalization for pointer accesses.

**Architecture Identifier:** `"m68k"`

**Processor Class:** `AsmProcessorM68k`

Sources: [diff.py:2583-2630]()

### Pre-Processing: Syntax Normalization

The processor converts objdump's pointer access syntax to AT&T syntax for better readability:

**Conversion Pattern:**
```
%sp@(offset)     →  offset(%sp)
%a0@+            →  (%a0)+
%a1@-            →  -(%a1)
%pc@(offset,%d0) →  offset(%pc,%d0)
```

**Regex Pattern:**
```
%<reg>@(?:(?:\((<offset>) *(,%d<n>:[wl])?\))|(\+)|(-))?
```

Converted to:
```
\5\2(%<reg>\3)\4
```

Where:
- `\5` = pre-decrement `-`
- `\2` = offset value
- `%<reg>` = register name
- `\3` = index register part
- `\4` = post-increment `+`

Sources: [diff.py:2584-2593]()

### Relocation Types

| Relocation Type | Format | Purpose |
|----------------|--------|---------|
| `R_68K_NONE` | N/A | No-op |
| `R_68K_32` | `symbol` | 32-bit absolute |
| `R_68K_16` | `symbol` | 16-bit absolute |
| `R_68K_8` | `symbol` | 8-bit absolute |
| `R_68K_GOT32O` | `@GOT` | GOT offset 32-bit |
| `R_68K_GOT16O` | `symbol@GOT` | GOT offset 16-bit |
| `R_68K_GOT8O` | `symbol@GOT` | GOT offset 8-bit |
| `R_68K_GOT32` | `symbol@GOTPC` | GOT PC-relative 32-bit |
| `R_68K_GOT16` | `symbol@GOTPC` | GOT PC-relative 16-bit |
| `R_68K_GOT8` | `symbol@GOTPC` | GOT PC-relative 8-bit |

Sources: [diff.py:2594-2626]()

### Function End Detection

m68k functions can end at three different return instructions:
- `rts` - Return from subroutine
- `rte` - Return from exception
- `rtr` - Return and restore condition codes

Sources: [diff.py:2628-2630]()

### Address Immediate Matching

The processor looks for address immediates that are not prefixed with `#` (immediate marker) or register prefixes `d`/`a`:

**Pattern:** `(?<![#da])(0x[0-9a-f]+|[0-9]+) ?`

This matches bare numeric values that represent addresses rather than immediate constants or register numbers.

Sources: [diff.py:2598-2601]()

## Adding a New Architecture

To add support for a new architecture:

1. **Create ArchSettings:** Define an `ArchSettings` instance with appropriate regex patterns and instruction sets at the end of [diff.py]()

2. **Create AsmProcessor Subclass:** Implement a new class inheriting from `AsmProcessor` with architecture-specific methods:
   - `preprocess_objdump()` - if early normalization needed
   - `pre_process()` - for argument/mnemonic adjustments
   - `process_reloc()` - for relocation handling (required)
   - `_normalize_arch_specific()` - for architecture-specific normalization
   - `post_process()` - for jump tables, data pools, etc.
   - `is_end_of_function()` - for `--stop-at-ret` support

3. **Define Instruction Sets:** Create constants for branch instructions and other instruction categories

4. **Register Architecture:** Add the `ArchSettings` instance to the `ARCH_SETTINGS` list so `get_arch()` can find it

5. **Update Documentation:** Update the command-line help text and README to mention the new architecture

Sources: [diff.py:624-628](), [diff.py:1595-1630](), [diff.py:2632-2650]()

---


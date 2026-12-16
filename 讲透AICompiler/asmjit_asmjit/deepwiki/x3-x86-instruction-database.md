<!-- source: DeepWiki mcp.deepwiki.com · repo asmjit/asmjit · extra page X86 Instruction Database · fetched 2026-11-17 -->

# X86 Instruction Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [db/isa_aarch64.json](db/isa_aarch64.json)
- [db/isa_x86.json](db/isa_x86.json)
- [db/isa_x86.md](db/isa_x86.md)
- [db/x86.js](db/x86.js)

</details>



This document describes the structure and format of the x86/x64 instruction database stored in `isa_x86.json`. This JSON file contains comprehensive definitions for approximately 1,500+ x86/x64 instructions, including operand syntax, opcode encodings, CPU feature requirements, and flag effects.

For information about how this database is converted into C++ code, see [X86 Table Generation System](#4.1.2). For details on opcode encoding and indexing, see [X86 Opcode Encoding](#4.1.3).

## Database File Location and Format

The instruction database is located at [db/isa_x86.json:1-46691]() and contains a single top-level JSON object with an `instructions` array. This array contains instruction group objects, each representing a category of related instructions.

Sources: [db/isa_x86.json:1-20]()

## High-Level Database Structure

```mermaid
graph TB
    DB["isa_x86.json"]
    INSTS["instructions array"]
    
    GP["Instruction Group<br/>category: 'GP'"]
    GP_EXT["Instruction Group<br/>category: 'GP GP_EXT'<br/>ext: 'BMI'"]
    SIMD["Instruction Group<br/>category: 'SIMD'<br/>ext: 'AVX'"]
    
    INST1["Instruction Record<br/>any: 'adc x:al, imm8'<br/>op: '[OP] 14 ib'"]
    INST2["Instruction Record<br/>x64: 'adcx X:~ry, R:~ry/my'<br/>op: '[RM] 66 0F 38 F6 /r'"]
    
    DB --> INSTS
    INSTS --> GP
    INSTS --> GP_EXT
    INSTS --> SIMD
    
    GP --> INST1
    GP_EXT --> INST2
    
    style DB stroke-width:2px
    style INSTS stroke-width:1px
```

**Figure 1: Database Organization Hierarchy**

Each instruction group shares common metadata (category, extension requirements, privilege level), while individual instruction records contain architecture-specific syntax and encoding information.

Sources: [db/isa_x86.json:1-50](), [db/x86.js:1188-1234]()

## Instruction Group Structure

Each instruction group object in the database has the following structure:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `category` | string | Yes | Instruction category (e.g., "GP", "SIMD", "FPU") |
| `ext` | string | No | Required CPU extension(s) (e.g., "AVX", "BMI", "SSE4_1") |
| `volatile` | boolean | No | Marks instructions with side effects (I/O, system state) |
| `privilege` | string | No | Privilege level ("L0" for ring 0 only) |
| `instructions` | array | Yes | Array of instruction records |

Example group from [db/isa_x86.json:454-467]():

```json
{
  "category": "GP GP_EXT",
  "ext": "BMI",
  "instructions": [
    {
      "any": "andn W:ry, R:ry, R:ry/my",
      "op": "[RVM] VEX.LZ.0F38.Wy F2 /r",
      "io": "OF=0 SF=W ZF=W AF=U PF=U CF=0"
    }
  ]
}
```

Sources: [db/isa_x86.json:3-50](), [db/x86.js:1161-1178](), [db/isa_x86.md:6-33]()

## Instruction Record Format

```mermaid
graph LR
    RECORD["Instruction Record"]
    
    ARCH["Architecture Selector<br/>any / x86 / x64 / apx"]
    SYNTAX["Instruction Syntax<br/>'add x:al, imm8'"]
    OP["Opcode Encoding<br/>'[OP] 04 ib'"]
    IO["Flag Effects<br/>'OF=W SF=W ZF=W ...'"]
    ATTRS["Attributes<br/>alt, volatile, privilege, tt"]
    
    RECORD --> ARCH
    RECORD --> SYNTAX
    RECORD --> OP
    RECORD --> IO
    RECORD --> ATTRS
    
    style RECORD stroke-width:2px
```

**Figure 2: Instruction Record Components**

Each instruction record contains:

| Field | Description | Example |
|-------|-------------|---------|
| Architecture key | `any`, `x86`, `x64`, or `apx` | `"any": "add x:al, imm8"` |
| `op` | Opcode encoding string | `"[OP] 04 ib"` |
| `io` | Flag input/output specification | `"OF=W SF=W ZF=W ..."` |
| `alt` | Alternate encoding flag | `"alt": true` |
| `volatile` | Has side effects flag | `"volatile": true` |
| `privilege` | Required privilege level | `"privilege": "L0"` |
| `tt` | AVX-512 tuple type | `"tt": "FV"` |

Sources: [db/isa_x86.json:4-50](), [db/x86.js:529-577](), [db/isa_x86.md:34-40]()

## Architecture Selection Keys

Each instruction record must have exactly one architecture selector key as defined in the database documentation [db/isa_x86.md:42-52]():

| Key | Description | Example Instructions |
|-----|-------------|---------------------|
| `any` | Valid in both 32-bit and 64-bit modes | `add`, `mov`, `jmp` |
| `x86` | 32-bit mode only | `dec r32` (short form), `push cs` |
| `x64` | 64-bit mode only | `movsxd`, `syscall` |
| `apx` | APX extension (64-bit mode) | EVEX-encoded GP instructions with NDD |

Example from [db/isa_x86.json:75-76]():

```json
{"x86": "dec x:r16", "op": "[OP] 66 48+r", "io": "OF=W SF=W ZF=W AF=W PF=W"},
{"x86": "dec X:r32", "op": "[OP] 48+r", "io": "OF=W SF=W ZF=W AF=W PF=W"}
```

The parser in [db/x86.js:1151-1159]() extracts this architecture key using the `findArch()` function.

Sources: [db/isa_x86.json:75-93](), [db/x86.js:1149-1159](), [db/isa_x86.md:42-52]()

## Operand Syntax Specification

The instruction syntax string follows a specific format to specify operands with their access patterns and types.

### Operand Prefix Notation

Operands can be prefixed with access modifiers [db/isa_x86.md:113-121]():

| Prefix | Meaning | Description |
|--------|---------|-------------|
| `R:` | Read | Operand is read only |
| `W:` | Write (zero-extend) | Operand is written, upper bits cleared |
| `w:` | Write (preserve) | Operand is written, upper bits preserved |
| `X:` | Read-Write (zero-extend) | Operand is read and written, upper bits cleared |
| `x:` | Read-Write (preserve) | Operand is read and written, upper bits preserved |

Example from [db/isa_x86.json:13]():
```json
{"any": "add x:al, imm8", "alt": true, "op": "[OP] 04 ib"}
```

Sources: [db/isa_x86.json:4-20](), [db/x86.js:328-336](), [db/isa_x86.md:113-121]()

### Operand Type Notation

```mermaid
graph TB
    OPERAND["Operand Type"]
    
    REG["Register<br/>r8, r16, r32, r64<br/>xmm, ymm, zmm<br/>st, mm, k, etc."]
    MEM["Memory<br/>m8, m16, m32, m64<br/>m128, m256, m512<br/>vm32x, vm64y"]
    IMM["Immediate<br/>imm8, imm16, imm32, imm64<br/>imms8, imms32<br/>immu16, immu32"]
    REL["Relative<br/>rel8, rel16, rel32"]
    
    OPERAND --> REG
    OPERAND --> MEM
    OPERAND --> IMM
    OPERAND --> REL
    
    style OPERAND stroke-width:2px
```

**Figure 3: Operand Type Categories**

Common operand types defined in [db/isa_x86.md:77-110]():

| Type | Description | Example |
|------|-------------|---------|
| `r8`, `r16`, `r32`, `r64` | General-purpose registers | `al`, `ax`, `eax`, `rax` |
| `rv` | Variable-size register (16/32/64) | Expands to 3 forms |
| `ry` | Variable-size register (32/64) | Expands to 2 forms |
| `m8`, `m32`, `m64`, etc. | Memory operands | Any memory location |
| `mv`, `my` | Variable-size memory | Matches `rv`, `ry` |
| `xmm`, `ymm`, `zmm` | Vector registers | 128/256/512-bit SIMD |
| `imm8`, `imm32`, etc. | Immediate values | Constant operands |
| `rel8`, `rel32` | Relative displacements | For branch instructions |

The [db/x86.js:218-233]() file contains utility functions to identify operand types.

Sources: [db/isa_x86.json:37-50](), [db/x86.js:218-233](), [db/x86.js:39-64](), [db/isa_x86.md:75-110]()

### Operand Group Substitution

To avoid duplication, the database uses operand groups that expand into multiple instruction forms. The groups are defined in [db/x86.js:39-64]():

| Group | Expands To | Use Case |
|-------|------------|----------|
| `rv` | `r16`, `r32`, `r64` | Instructions supporting 16/32/64-bit forms |
| `mv` | `m16`, `m32`, `m64` | Memory operands with 16/32/64-bit sizes |
| `ry` | `r32`, `r64` | Instructions supporting only 32/64-bit forms |
| `my` | `m32`, `m64` | Memory operands with 32/64-bit sizes |
| `xyz` | `xmm`, `ymm`, `zmm` | AVX/AVX-512 vector instructions |
| `mxyz` | `m128`, `m256`, `m512` | Vector memory operands |

Example from [db/isa_x86.json:455]():
```json
{"any": "andn W:ry, R:ry, R:ry/my", "op": "[RVM] VEX.LZ.0F38.Wy F2 /r"}
```

Sources: [db/isa_x86.json:455](), [db/x86.js:39-64](), [db/x86.js:310-320]()

## Opcode Encoding String Format

The `op` field specifies how the instruction is encoded. It consists of an encoding type in brackets followed by opcode components.

### Encoding Type Prefixes

| Encoding | Description | Operand Encoding |
|----------|-------------|------------------|
| `[OP]` | Opcode only | No ModR/M byte |
| `[M]` | ModR/M with reg field as opcode extension | ModR/M.rm = operand |
| `[MR]` | ModR/M reg-to-memory direction | ModR/M.reg = src, ModR/M.rm = dst |
| `[RM]` | ModR/M memory-to-reg direction | ModR/M.reg = dst, ModR/M.rm = src |
| `[RVM]` | VEX/EVEX 3-operand | VEX.vvvv = op2, ModR/M.reg = op1, ModR/M.rm = op3 |
| `[RMV]` | VEX/EVEX 3-operand variant | VEX.vvvv = op3, ModR/M.reg = op1, ModR/M.rm = op2 |
| `[VM]` | VEX/EVEX 2-operand | VEX.vvvv = op1, ModR/M.rm = op2 |

The encoding type is parsed in [db/x86.js:706-708]().

Sources: [db/isa_x86.json:15-21](), [db/x86.js:595-708]()

### Legacy Encoding Components

```mermaid
graph LR
    LEGACY["Legacy Encoding String"]
    
    PREFIX["Prefix Bytes<br/>66, F2, F3, REX.W"]
    MM["Opcode Map<br/>0F, 0F38, 0F3A"]
    OPCODE["Opcode Byte<br/>00-FF"]
    MODRM["ModR/M<br/>/r, /0-7"]
    IMM["Immediate<br/>ib, iw, id, iq"]
    DISP["Displacement<br/>cb, cw, cd"]
    
    LEGACY --> PREFIX
    PREFIX --> MM
    MM --> OPCODE
    OPCODE --> MODRM
    MODRM --> IMM
    MODRM --> DISP
    
    style LEGACY stroke-width:2px
```

**Figure 4: Legacy Instruction Encoding Components**

Component notation:

| Component | Description | Example |
|-----------|-------------|---------|
| `66`, `F2`, `F3` | Mandatory prefixes | Operand size override, REPNE, REP |
| `0F`, `0F38`, `0F3A` | Opcode escape sequences | Two-byte and three-byte opcodes |
| `REX.W` | REX prefix with W=1 (64-bit) | Forces 64-bit operation |
| `/r` | ModR/M with reg field as operand | Both reg and r/m used |
| `/0` - `/7` | ModR/M with reg field as opcode extension | Only r/m used as operand |
| `ib`, `iw`, `id`, `iq` | Immediate byte/word/dword/qword | 8/16/32/64-bit immediate |

Sources: [db/isa_x86.json:13-25](), [db/x86.js:805-969]()

### VEX/EVEX Encoding Components

VEX and EVEX encodings use a different format: `PREFIX.FIELDS OPCODE [/r|/0-7] [IMM]`

```mermaid
graph LR
    VEX["VEX/EVEX Encoding"]
    
    PREFIX["Prefix Type<br/>VEX, EVEX, XOP"]
    FIELDS["Encoding Fields"]
    
    LL["L/LL Field<br/>128, 256, 512, LZ, LIG"]
    PP["PP Field<br/>66, F2, F3, NP"]
    MM["MM Field<br/>0F, 0F38, 0F3A<br/>MAP4, MAP5, MAP6"]
    W["W Field<br/>W0, W1, WIG"]
    
    VEX --> PREFIX
    PREFIX --> FIELDS
    FIELDS --> LL
    FIELDS --> PP
    FIELDS --> MM
    FIELDS --> W
    
    style VEX stroke-width:2px
```

**Figure 5: VEX/EVEX Encoding Field Structure**

VEX/EVEX field notation:

| Field | Description | Values |
|-------|-------------|--------|
| L/LL | Vector length | `128`, `256`, `512`, `LZ`, `LIG` |
| PP | Prefix encoding | `66`, `F2`, `F3`, `NP` |
| MM/MAP | Opcode map | `0F`, `0F38`, `0F3A`, `MAP4`, `MAP5`, `MAP6` |
| W | Operand size bit | `W0`, `W1`, `WIG` |

Sources: [db/isa_x86.json:455-486](), [db/x86.js:715-803]()

## Flag Effects Specification

The `io` field specifies how instructions affect CPU flags. Format: `FLAG=ACCESS [FLAG=ACCESS ...]`

| Access | Meaning |
|--------|---------|
| `R` | Flag is read/tested |
| `W` | Flag is written/modified |
| `X` | Flag is both read and written |
| `0` | Flag is cleared to zero |
| `1` | Flag is set to one |
| `U` | Flag is undefined/unaffected |

Sources: [db/isa_x86.json:4-50](), [db/x86.js:613-666]()

## Instruction Prefixes

Instructions can specify allowed prefixes in brackets before the mnemonic [db/isa_x86.md:61-70]():

| Prefix | Description | Use Case |
|--------|-------------|----------|
| `lock` | LOCK prefix (F0) | Atomic memory operations |
| `rep` | REP prefix (F3) | String operation repeat |
| `xacqrel` | Both XACQUIRE and XRELEASE | TSX-enabled RMW operations |
| `repIgnore` | REP ignored | Instructions that ignore REP prefix (e.g. `rep ret`) |

Prefixes are parsed in [db/x86.js:182-186]() and stored in the instruction's `prefixes` dictionary.

Sources: [db/isa_x86.json:6-50](), [db/x86.js:180-203](), [db/isa_x86.md:61-70]()

## CPU Extension Requirements

The `ext` field specifies required CPU features [db/isa_x86.md:26]():

| Extension | Description | Example Instructions |
|-----------|-------------|---------------------|
| `SSE` | Streaming SIMD | Vector operations |
| `AVX`, `AVX2` | Advanced Vector | 256-bit vectors |
| `AVX512` | AVX-512 | 512-bit vectors |
| `BMI` | Bit manipulation | `andn`, `bzhi` |
| `APX_F` | Advanced Performance Extensions | EVEX-encoded GP with NDD/NF |

Sources: [db/isa_x86.json:433-486](), [db/x86.js:614-619](), [db/isa_x86.md:18-26]()

## Parsing and Validation

The [db/x86.js:529-1143]() file contains the `Instruction` class which parses and validates instruction records:

| Method | Purpose | Lines |
|--------|---------|-------|
| `assignData()` | Main entry point for parsing | [db/x86.js:588-611]() |
| `_assignOperands()` | Parse operand syntax string | [db/x86.js:668-704]() |
| `_assignOpcode()` | Parse opcode encoding string | [db/x86.js:710-982]() |
| `_assignAttribute()` | Handle special attributes | [db/x86.js:613-666]() |

The `Operand` class [db/x86.js:297-523]() handles individual operand parsing.

Sources: [db/x86.js:297-1143]()

---


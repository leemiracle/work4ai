<!-- source: DeepWiki mcp.deepwiki.com · repo bitdefender/bddisasm · extra page Instruction Formatting · fetched 2026-11-16 -->

# Instruction Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [bddisasm/bdx86_formatter.c](bddisasm/bdx86_formatter.c)
- [bddisasm_test/x86/apx/apx1_64.result](bddisasm_test/x86/apx/apx1_64.result)
- [bddisasm_test/x86/apx/apx3_64.result](bddisasm_test/x86/apx/apx3_64.result)
- [bddisasm_test/x86/apx/apx3_64.test](bddisasm_test/x86/apx/apx3_64.test)
- [bdshemu/bdshemu_x86.c](bdshemu/bdshemu_x86.c)
- [docs/source/index.rst](docs/source/index.rst)
- [inc/bdx86_registers.h](inc/bdx86_registers.h)

</details>



## Purpose and Scope

The instruction formatting system converts decoded x86/x64 instructions from their structured `INSTRUX` representation into human-readable assembly text. This system provides Intel/MASM-style disassembly output and supports both the full `INSTRUX` structure and the lightweight `INSTRUX_MINI` format.

For information about the instruction decoding process that precedes formatting, see [Instruction Decoding Engine](#2.1.1). For complete API documentation of the formatting functions, see [Core API Reference](#2.1.3).

## Formatting Architecture

The formatting system is built around a central internal function that processes decoded instructions through multiple stages to produce textual output.

### Core Formatting Flow

```mermaid
graph TB
    instrux["INSTRUX/INSTRUX_MINI"] --> internal["NdToTextInternal()"]
    operands["Operand Array"] --> internal
    
    internal --> prefixes["Format Prefixes<br/>(REP, LOCK, etc.)"]
    prefixes --> mnemonic["Add Mnemonic<br/>NdGetMnemonicMini()"]
    mnemonic --> dfv["Format Default Flags<br/>({dfv=...})"]
    dfv --> ops["Format Operands<br/>(REG, MEM, IMM, etc.)"]
    ops --> decorators["Add Decorators<br/>({k1}, {z}, {sae})"]
    decorators --> buffer["Final Text Buffer"]
    
    ndtotext["NdToText()"] --> internal
    ndtotextmini["NdToTextMini()"] --> internal
```

Sources: [bddisasm/bdx86_formatter.c:179-1041]()

### Function Interface Structure  

```mermaid
graph TB
    subgraph "Public API"
        ndtotext["NdToText()<br/>Full INSTRUX"]
        ndtotextmini["NdToTextMini()<br/>INSTRUX_MINI"]
    end
    
    subgraph "Internal Implementation"
        ndtotextinternal["NdToTextInternal()<br/>Core formatting logic"]
        ndsprintf["NdSprintf()<br/>String formatting helper"]
    end
    
    subgraph "Register Name Tables"
        reg8["gReg8Bit[]<br/>gReg8Bit64[]"]
        reg16["gReg16Bit[]"]
        reg32["gReg32Bit[]"]
        reg64["gReg64Bit[]"]
        regsse["gRegXmm[]<br/>gRegYmm[]<br/>gRegZmm[]"]
        regother["gRegSeg[]<br/>gRegMmx[]<br/>etc."]
    end
    
    ndtotext --> ndtotextinternal
    ndtotextmini --> ndtotextinternal
    ndtotextinternal --> ndsprintf
    ndtotextinternal --> reg8
    ndtotextinternal --> reg16
    ndtotextinternal --> reg32
    ndtotextinternal --> reg64
    ndtotextinternal --> regsse
    ndtotextinternal --> regother
```

Sources: [bddisasm/bdx86_formatter.c:1043-1064](), [bddisasm/bdx86_formatter.c:11-123]()

## Core Formatting Functions

### Primary API Functions

| Function | Purpose | Input | Output |
|----------|---------|-------|---------|
| `NdToText()` | Format full `INSTRUX` structure | `INSTRUX*`, RIP, buffer size, buffer | Formatted assembly text |
| `NdToTextMini()` | Format `INSTRUX_MINI` structure | `INSTRUX_MINI*`, RIP, buffer size, buffer | Formatted assembly text |
| `NdToTextInternal()` | Internal formatting implementation | `INSTRUX_MINI*`, operands, RIP, buffer | Core formatting logic |

Both public functions delegate to `NdToTextInternal()`, with `NdToText()` passing the embedded operand array and `NdToTextMini()` passing `NULL` to trigger on-demand operand retrieval via `NdGetOperandMini()`.

Sources: [bddisasm/bdx86_formatter.c:1043-1064](), [bddisasm/bdx86_formatter.c:179-186]()

### Conditional Compilation Support

The formatting system supports conditional compilation through the `BDDISASM_NO_MNEMONIC` and `BDDISASM_NO_FORMAT` macros. When these are defined, the formatting functions return empty strings but maintain API compatibility.

```c
#if !defined(BDDISASM_NO_MNEMONIC) && !defined(BDDISASM_NO_FORMAT)
// Full formatting implementation
#else
// Stub implementation returning empty strings
#endif
```

Sources: [bddisasm/bdx86_formatter.c:9-10](), [bddisasm/bdx86_formatter.c:1065-1109]()

## Operand Formatting System

### Operand Type Processing

The formatting system handles different operand types through a centralized switch statement that processes each operand based on its type field.

```mermaid
graph TB
    operand["Operand Processing"] --> switch["switch(pOp->Type)"]
    
    switch --> reg["ND_OP_REG<br/>Register Formatting"]
    switch --> mem["ND_OP_MEM<br/>Memory Formatting"]
    switch --> imm["ND_OP_IMM<br/>Immediate Formatting"]
    switch --> offs["ND_OP_OFFS<br/>Relative Offset"]
    switch --> addr_far["ND_OP_ADDR_FAR<br/>Far Address"]
    switch --> addr_near["ND_OP_ADDR_NEAR<br/>Near Address"]
    switch --> const["ND_OP_CONST<br/>Constant Value"]
    switch --> bank["ND_OP_BANK<br/>Register Bank"]
    
    reg --> regtype["Register Type Switch<br/>(GPR, SEG, FPU, etc.)"]
    mem --> memformat["Memory Address<br/>Formatting"]
    
    regtype --> gpr["ND_REG_GPR<br/>General Purpose"]
    regtype --> seg["ND_REG_SEG<br/>Segment"]
    regtype --> sse["ND_REG_SSE<br/>XMM/YMM/ZMM"]
    regtype --> other["Other Register Types"]
```

Sources: [bddisasm/bdx86_formatter.c:420-987]()

### Register Formatting Details

Register formatting uses pre-defined string tables and handles special cases like high-byte registers and extended register sets:

```mermaid
graph TB
    regformat["Register Formatting"] --> regsize["Check Register Size"]
    regsize --> size8["8-bit Registers"]
    regsize --> size16["16-bit Registers"]
    regsize --> size32["32-bit Registers"]  
    regsize --> size64["64-bit Registers"]
    
    size8 --> high8check["High 8-bit Check<br/>(AH, CH, DH, BH)"]
    high8check --> gReg8Bit["gReg8Bit[]<br/>Legacy mode"]
    high8check --> gReg8Bit64["gReg8Bit64[]<br/>64-bit mode"]
    
    size16 --> gReg16Bit["gReg16Bit[]"]
    size32 --> gReg32Bit["gReg32Bit[]"]
    size64 --> gReg64Bit["gReg64Bit[]"]
    
    subgraph "Special Registers"
        sse_regs["SSE: gRegXmm[]<br/>gRegYmm[]<br/>gRegZmm[]"]
        seg_regs["Segment: gRegSeg[]"]
        fpu_regs["FPU: gRegFpu[]"]
        mmx_regs["MMX: gRegMmx[]"]
    end
```

Sources: [bddisasm/bdx86_formatter.c:422-610](), [bddisasm/bdx86_formatter.c:11-123]()

### Memory Operand Formatting

Memory operands follow a structured format with size specifiers, segment overrides, and complex addressing modes:

| Component | Format | Example |
|-----------|--------|---------|
| Size specifier | `{size} ptr` | `dword ptr`, `qword ptr` |
| Segment override | `{seg}:` | `fs:`, `gs:` |
| Base register | `[{base}` | `[rax`, `[rbp` |
| Index + Scale | `+{index}*{scale}` | `+rsi*2`, `+r8*4` |
| Displacement | `+{disp}]` | `+0x10]`, `-0x8]` |
| Broadcast | `{1to{n}}` | `{1to4}`, `{1to8}` |

The complete memory formatting process handles RIP-relative addressing, VSIB (Vector SIB), and bitbase addressing for bit manipulation instructions.

Sources: [bddisasm/bdx86_formatter.c:722-982]()

## Prefix and Decorator Handling

### Instruction Prefixes

The formatter processes instruction prefixes in a specific order, checking enablement flags in the instruction structure:

```mermaid
graph TB
    prefixes["Prefix Processing"] --> repc["REP/REPZ/REPNZ<br/>IsRepcEnabled"]
    repc --> rep["REP<br/>IsRepEnabled"]  
    rep --> xacquire["XACQUIRE/XRELEASE<br/>IsXacquireEnabled"]
    xacquire --> lock["LOCK<br/>IsLockEnabled"]
    lock --> bnd["BND<br/>IsBndEnabled"]
    bnd --> bhint["Branch Hints<br/>IsBhintEnabled"]
    bhint --> dnt["DNT<br/>IsDntEnabled"]
    dnt --> mnemonic["Mnemonic Output"]
```

Sources: [bddisasm/bdx86_formatter.c:230-302]()

### Operand Decorators

EVEX instructions support various decorators that are applied after operand formatting:

| Decorator | Syntax | Condition |
|-----------|--------|-----------|
| Masking | `{k1}` to `{k7}` | `pOp->Decorator.HasMask` |
| Zeroing | `{z}` | `pOp->Decorator.HasZero && HasMask` |
| SAE | `{sae}` | `Instrux->HasSae && !HasEr` |
| Embedded Rounding | `{rn-sae}`, `{rd-sae}`, etc. | `Instrux->HasEr` |

Sources: [bddisasm/bdx86_formatter.c:989-1035](), [bddisasm/bdx86_formatter.c:124-127]()

### Default Flags Value (DFV) Formatting

APX instructions with conditional execution support default flags value formatting:

```mermaid
graph TB
    dfv["Default Flags Value"] --> hasdfv["HasDfv Check"]
    hasdfv --> flags["Check Flag Conditions"]
    
    flags --> of["EvexCond.OF<br/>Overflow Flag"]
    flags --> sf["EvexCond.SF<br/>Sign Flag"]
    flags --> zf["EvexCond.ZF<br/>Zero Flag"]
    flags --> cf["EvexCond.CF<br/>Carry Flag"]
    
    of --> format["{dfv=OF,SF,ZF,CF}"]
    sf --> format
    zf --> format
    cf --> format
```

Sources: [bddisasm/bdx86_formatter.c:311-341]()

---


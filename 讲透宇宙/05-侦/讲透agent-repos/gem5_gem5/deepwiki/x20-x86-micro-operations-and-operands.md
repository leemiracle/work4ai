<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · extra page x86 Micro-operations and Operands · fetched 2026-11-19 -->

# x86 Micro-operations and Operands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/arch/x86/insts/decode_fault.hh](src/arch/x86/insts/decode_fault.hh)
- [src/arch/x86/insts/microldstop.hh](src/arch/x86/insts/microldstop.hh)
- [src/arch/x86/insts/microop_args.hh](src/arch/x86/insts/microop_args.hh)
- [src/arch/x86/isa/decoder/one_byte_opcodes.isa](src/arch/x86/isa/decoder/one_byte_opcodes.isa)
- [src/arch/x86/isa/decoder/two_byte_opcodes.isa](src/arch/x86/isa/decoder/two_byte_opcodes.isa)
- [src/arch/x86/isa/formats/cond.isa](src/arch/x86/isa/formats/cond.isa)
- [src/arch/x86/isa/formats/cpuid.isa](src/arch/x86/isa/formats/cpuid.isa)
- [src/arch/x86/isa/formats/formats.isa](src/arch/x86/isa/formats/formats.isa)
- [src/arch/x86/isa/formats/multi.isa](src/arch/x86/isa/formats/multi.isa)
- [src/arch/x86/isa/formats/nop.isa](src/arch/x86/isa/formats/nop.isa)
- [src/arch/x86/isa/formats/string.isa](src/arch/x86/isa/formats/string.isa)
- [src/arch/x86/isa/includes.isa](src/arch/x86/isa/includes.isa)
- [src/arch/x86/isa/insts/general_purpose/control_transfer/call.py](src/arch/x86/isa/insts/general_purpose/control_transfer/call.py)
- [src/arch/x86/isa/insts/general_purpose/control_transfer/conditional_jump.py](src/arch/x86/isa/insts/general_purpose/control_transfer/conditional_jump.py)
- [src/arch/x86/isa/insts/general_purpose/control_transfer/interrupts_and_exceptions.py](src/arch/x86/isa/insts/general_purpose/control_transfer/interrupts_and_exceptions.py)
- [src/arch/x86/isa/insts/general_purpose/control_transfer/jump.py](src/arch/x86/isa/insts/general_purpose/control_transfer/jump.py)
- [src/arch/x86/isa/insts/general_purpose/control_transfer/loop.py](src/arch/x86/isa/insts/general_purpose/control_transfer/loop.py)
- [src/arch/x86/isa/insts/general_purpose/control_transfer/xreturn.py](src/arch/x86/isa/insts/general_purpose/control_transfer/xreturn.py)
- [src/arch/x86/isa/insts/general_purpose/data_conversion/sign_extension.py](src/arch/x86/isa/insts/general_purpose/data_conversion/sign_extension.py)
- [src/arch/x86/isa/insts/general_purpose/data_conversion/translate.py](src/arch/x86/isa/insts/general_purpose/data_conversion/translate.py)
- [src/arch/x86/isa/insts/general_purpose/data_transfer/move.py](src/arch/x86/isa/insts/general_purpose/data_transfer/move.py)
- [src/arch/x86/isa/insts/general_purpose/data_transfer/stack_operations.py](src/arch/x86/isa/insts/general_purpose/data_transfer/stack_operations.py)
- [src/arch/x86/isa/insts/general_purpose/flags/load_and_store.py](src/arch/x86/isa/insts/general_purpose/flags/load_and_store.py)
- [src/arch/x86/isa/insts/general_purpose/flags/push_and_pop.py](src/arch/x86/isa/insts/general_purpose/flags/push_and_pop.py)
- [src/arch/x86/isa/insts/general_purpose/input_output/general_io.py](src/arch/x86/isa/insts/general_purpose/input_output/general_io.py)
- [src/arch/x86/isa/insts/general_purpose/input_output/string_io.py](src/arch/x86/isa/insts/general_purpose/input_output/string_io.py)
- [src/arch/x86/isa/insts/general_purpose/string/move_string.py](src/arch/x86/isa/insts/general_purpose/string/move_string.py)
- [src/arch/x86/isa/insts/general_purpose/string/store_string.py](src/arch/x86/isa/insts/general_purpose/string/store_string.py)
- [src/arch/x86/isa/insts/simd128/floating_point/data_reordering/unpack_and_interleave.py](src/arch/x86/isa/insts/simd128/floating_point/data_reordering/unpack_and_interleave.py)
- [src/arch/x86/isa/insts/simd128/integer/data_reordering/unpack_and_interleave.py](src/arch/x86/isa/insts/simd128/integer/data_reordering/unpack_and_interleave.py)
- [src/arch/x86/isa/insts/simd128/integer/data_transfer/move.py](src/arch/x86/isa/insts/simd128/integer/data_transfer/move.py)
- [src/arch/x86/isa/insts/simd128/integer/save_and_restore_state/save_and_restore_control_and_status.py](src/arch/x86/isa/insts/simd128/integer/save_and_restore_state/save_and_restore_control_and_status.py)
- [src/arch/x86/isa/insts/simd128/integer/save_and_restore_state/save_and_restore_state.py](src/arch/x86/isa/insts/simd128/integer/save_and_restore_state/save_and_restore_state.py)
- [src/arch/x86/isa/insts/simd64/integer/data_reordering/unpack_and_interleave.py](src/arch/x86/isa/insts/simd64/integer/data_reordering/unpack_and_interleave.py)
- [src/arch/x86/isa/insts/simd64/integer/data_transfer/move.py](src/arch/x86/isa/insts/simd64/integer/data_transfer/move.py)
- [src/arch/x86/isa/insts/system/invlpg.py](src/arch/x86/isa/insts/system/invlpg.py)
- [src/arch/x86/isa/insts/system/msrs.py](src/arch/x86/isa/insts/system/msrs.py)
- [src/arch/x86/isa/insts/system/segmentation.py](src/arch/x86/isa/insts/system/segmentation.py)
- [src/arch/x86/isa/insts/x87/control/save_and_restore_x87_environment.py](src/arch/x86/isa/insts/x87/control/save_and_restore_x87_environment.py)
- [src/arch/x86/isa/macroop.isa](src/arch/x86/isa/macroop.isa)
- [src/arch/x86/isa/main.isa](src/arch/x86/isa/main.isa)
- [src/arch/x86/isa/microasm.isa](src/arch/x86/isa/microasm.isa)
- [src/arch/x86/isa/microops/base.isa](src/arch/x86/isa/microops/base.isa)
- [src/arch/x86/isa/microops/debug.isa](src/arch/x86/isa/microops/debug.isa)
- [src/arch/x86/isa/microops/fpop.isa](src/arch/x86/isa/microops/fpop.isa)
- [src/arch/x86/isa/microops/ldstop.isa](src/arch/x86/isa/microops/ldstop.isa)
- [src/arch/x86/isa/microops/limmop.isa](src/arch/x86/isa/microops/limmop.isa)
- [src/arch/x86/isa/microops/mediaop.isa](src/arch/x86/isa/microops/mediaop.isa)
- [src/arch/x86/isa/microops/microops.isa](src/arch/x86/isa/microops/microops.isa)
- [src/arch/x86/isa/microops/regop.isa](src/arch/x86/isa/microops/regop.isa)
- [src/arch/x86/isa/microops/seqop.isa](src/arch/x86/isa/microops/seqop.isa)
- [src/arch/x86/isa/microops/specop.isa](src/arch/x86/isa/microops/specop.isa)
- [src/arch/x86/isa/operands.isa](src/arch/x86/isa/operands.isa)
- [src/arch/x86/isa/specialize.isa](src/arch/x86/isa/specialize.isa)
- [src/arch/x86/ldstflags.hh](src/arch/x86/ldstflags.hh)
- [src/arch/x86/regs/misc.hh](src/arch/x86/regs/misc.hh)
- [src/arch/x86/x86_traits.hh](src/arch/x86/x86_traits.hh)

</details>



## Purpose and Scope

This page documents the x86 micro-operations (micro-ops) and their operand types in gem5's x86 ISA implementation. After x86 macro-instructions are decoded (see [x86 Instruction Decoding and Microcode](#6.2.1)), they are decomposed into sequences of micro-ops that execute within the CPU pipeline. This page describes the four major micro-op categories—`RegOp`, `MediaOp`, `LdStOp`, and `FpOp`—and their associated operand classes. For general x86 architecture support, see [x86 Architecture](#6.2).

---

## x86 Micro-operation Type Hierarchy

The x86 ISA implementation defines four primary categories of micro-operations, each specialized for different instruction classes and data types.

```mermaid
graph TD
    X86Microop["X86Microop<br/>(Base Class)"]
    
    X86Microop --> RegOp["RegOp<br/>Register Operations<br/>ALU, Logic, Arithmetic"]
    X86Microop --> MediaOp["MediaOp<br/>Media/SIMD Operations<br/>SSE, MMX Instructions"]
    X86Microop --> MemOp["MemOp<br/>Base Memory Operations"]
    X86Microop --> FpOp["FpOp<br/>x87 FPU Operations<br/>Stack-based FP"]
    
    MemOp --> LdStOp["LdStOp<br/>Load/Store Operations<br/>Memory Access"]
    MemOp --> LdStFpOp["LdStFpOp<br/>FP Load/Store"]
    MemOp --> LdStSplitOp["LdStSplitOp<br/>Split Register Access"]
    
    RegOp --> BasicRegOp["BasicRegOp<br/>3-operand ALU"]
    RegOp --> LogicRegOp["LogicRegOp<br/>Bitwise Operations"]
    RegOp --> FlagRegOp["FlagRegOp<br/>Flag-updating Ops"]
    RegOp --> SubRegOp["SubRegOp<br/>Subtraction Ops"]
    RegOp --> CondRegOp["CondRegOp<br/>Conditional Ops"]
    
    MediaOp --> Media0Op["Media0Op<br/>0 operands"]
    MediaOp --> Media2Op["Media2Op<br/>2 operands"]
    MediaOp --> Media3Op["Media3Op<br/>3 operands"]
    
    BasicRegOp --> Add["Add, Or, Adc"]
    BasicRegOp --> Sbb["Sbb, And, Sub"]
    LogicRegOp --> Xor["Xor"]
    CondRegOp --> Mov["Mov (conditional)"]
    
    Media3Op --> Mxor["Mxor, Mor, Mand"]
    Media3Op --> Unpack["Unpack, Pack"]
    Media3Op --> Shuffle["shuffle, Maskmov"]
```

**Sources:** [src/arch/x86/isa/microops/base.isa:38-99](), [src/arch/x86/isa/microops/regop.isa:333-617](), [src/arch/x86/isa/microops/mediaop.isa:153-205](), [src/arch/x86/isa/microops/ldstop.isa:295-439](), [src/arch/x86/isa/microops/fpop.isa:207-223]()

---

## Register Operations (RegOp)

Register operations form the core of x86 integer computation, implementing ALU operations, logical operations, and data movement between registers.

### RegOp Class Structure

```mermaid
graph LR
    RegOpMeta["RegOpMeta<br/>(Python Metaclass)<br/>Code Generation"]
    RegOpBase["RegOp<br/>(Abstract Base)"]
    
    RegOpMeta -->|"builds C++ from"| RegOpBase
    
    RegOpBase --> Templates["Template Generation"]
    
    Templates --> MicroRegOpDeclare["MicroRegOpDeclare<br/>Class Declaration"]
    Templates --> MicroRegOpExecute["MicroRegOpExecute<br/>execute() Method"]
    Templates --> MicroRegOpBranchDeclare["MicroRegOpBranchDeclare<br/>Branch Variant"]
    
    RegOpBase --> Variants["Code Variants"]
    Variants --> RegVersion["Register Version<br/>op2 = PSrcReg2"]
    Variants --> ImmVersion["Immediate Version<br/>op2 = imm8"]
    Variants --> FlagsVersion["Flags Version<br/>Updates RFLAGS"]
    
    MicroRegOpDeclare --> CppClass["X86ISA::RegOpT<DestOp, Src1Op, Src2Op>"]
```

**Sources:** [src/arch/x86/isa/microops/regop.isa:70-99](), [src/arch/x86/isa/microops/regop.isa:190-331]()

### RegOp Operand Types

The `RegOp` class uses a sophisticated operand type system that supports partial register updates and immediate operands:

| Operand Type | Description | Typical Use |
|--------------|-------------|-------------|
| `FoldedDestOp` | Destination register with folding support | Result storage |
| `FoldedSrc1Op` | First source register with folding | Primary operand |
| `Op2` | Dual-type second operand (register or immediate) | Secondary operand |
| `PSrcReg1`, `PSrcReg2` | "Picked" source registers | Partial register reads |
| `SPSrcReg1`, `SPSrcReg2` | Signed picked source registers | Sign-extended reads |

**Sources:** [src/arch/x86/isa/microops/regop.isa:405-477](), [src/arch/x86/isa/operands.isa:136-149]()

### Common RegOp Micro-operations

```mermaid
graph TB
    subgraph "Arithmetic RegOps"
        Add["Add<br/>dest = src1 + op2<br/>FlagRegOp"]
        Adc["Adc<br/>dest = src1 + op2 + CF<br/>FlagRegOp"]
        Sub["Sub<br/>dest = src1 - op2<br/>SubRegOp"]
        Sbb["Sbb<br/>dest = src1 - op2 - CF<br/>SubRegOp"]
    end
    
    subgraph "Logical RegOps"
        And["And<br/>dest = src1 & op2<br/>LogicRegOp"]
        Or["Or<br/>dest = src1 | op2<br/>LogicRegOp"]
        Xor["Xor<br/>dest = src1 ^ op2<br/>LogicRegOp"]
    end
    
    subgraph "Multiply/Divide RegOps"
        Mul1s["Mul1s<br/>Signed multiply<br/>ProdHi, ProdLow"]
        Mul1u["Mul1u<br/>Unsigned multiply<br/>ProdHi, ProdLow"]
        Div1["Div1<br/>Start division<br/>Quotient, Remainder"]
        Div2["Div2<br/>Division step<br/>Iterative"]
    end
    
    subgraph "Data Movement"
        Mov["Mov<br/>dest = op2<br/>CondRegOp"]
        Sll["Sll<br/>dest = src1 << op2<br/>Shift left"]
        Srl["Srl<br/>dest = src1 >> op2<br/>Shift right logical"]
        Sra["Sra<br/>dest = src1 >> op2<br/>Shift right arithmetic"]
    end
    
    FlagCode["Flag Code Generation<br/>genFlags()"] -.->|"updates"| Add
    FlagCode -.->|"updates"| Sub
    FlagCode -.->|"clears CF/OF"| And
```

**Sources:** [src/arch/x86/isa/microops/regop.isa:478-1276]()

### RegOp Code Generation and Immediate Variants

The `RegOpMeta` metaclass automatically generates both register and immediate variants of operations that reference `op2`:

```mermaid
graph TD
    SourceCode["Python RegOp Definition<br/>code = 'result = PSrcReg1 + op2'"]
    
    SourceCode --> Matcher["Regex Matcher<br/>r'op2(?P<typeQual>_[^\\W_]+)?'"]
    
    Matcher -->|"found op2"| RegVariant["Register Version<br/>op2 → PSrcReg2<br/>name = 'add'"]
    Matcher -->|"found op2"| ImmVariant["Immediate Version<br/>op2 → imm8<br/>name = 'addi'"]
    
    RegVariant --> RegCpp["C++ Class: Add<br/>operand_types = [DestOp, Src1Op, RegOp]"]
    ImmVariant --> ImmCpp["C++ Class: AddImm<br/>operand_types = [DestOp, Src1Op, ImmOp]"]
    
    RegCpp --> MicroopDict["microopClasses['add'] = Add"]
    ImmCpp --> MicroopDictI["microopClasses['addi'] = AddImm"]
```

**Sources:** [src/arch/x86/isa/microops/regop.isa:190-242](), [src/arch/x86/isa/microops/regop.isa:324-329]()

---

## Media Operations (MediaOp)

Media operations implement SIMD (Single Instruction, Multiple Data) functionality for MMX and SSE instructions, operating on packed data in XMM and MMX registers.

### MediaOp Architecture

```mermaid
graph TB
    MediaOpMeta["MediaOpMeta<br/>(Python Metaclass)"]
    MediaOp["MediaOp<br/>(Abstract Base)<br/>srcSize, destSize"]
    
    MediaOpMeta -->|"builds"| MediaOp
    
    MediaOp --> Media0Op["Media0Op<br/>0 operands<br/>operand_types = ()"]
    MediaOp --> Media2Op["Media2Op<br/>2 operands<br/>FloatDestOp, FloatSrc1Op"]
    MediaOp --> Media3Op["Media3Op<br/>3 operands<br/>FloatDestOp, FloatSrc1Op, FloatSrc2Op"]
    
    Media3Op --> DataMove["Data Movement"]
    Media3Op --> Bitwise["Bitwise Operations"]
    Media3Op --> Shuffle["Shuffling/Reordering"]
    Media3Op --> Pack["Packing/Unpacking"]
    
    DataMove --> Mov2int["Mov2int<br/>XMM → Int Register"]
    DataMove --> Mov2fp["Mov2fp<br/>Int Register → XMM"]
    DataMove --> Movsign["Movsign<br/>Extract sign bits"]
    
    Bitwise --> Mxor["Mxor<br/>FpDest = FpSrc1 ^ FpSrc2"]
    Bitwise --> Mor["Mor<br/>FpDest = FpSrc1 | FpSrc2"]
    Bitwise --> Mand["Mand<br/>FpDest = FpSrc1 & FpSrc2"]
    Bitwise --> Mandn["Mandn<br/>FpDest = ~FpSrc1 & FpSrc2"]
    
    Shuffle --> ShuffleOp["shuffle<br/>Reorder elements<br/>by encoding"]
    
    Pack --> Unpack["Unpack<br/>Interleave elements"]
    Pack --> PackOp["Pack<br/>Saturating pack"]
```

**Sources:** [src/arch/x86/isa/microops/mediaop.isa:153-205](), [src/arch/x86/isa/microops/mediaop.isa:206-451]()

### MediaOp Element Processing

Media operations process multiple data elements within a single register. The element size is determined by `srcSize` and `destSize` parameters:

```mermaid
graph LR
    subgraph "MediaOp Parameters"
        SrcSize["srcSize<br/>(bytes per element)"]
        DestSize["destSize<br/>(bytes per element)"]
        Ext["ext<br/>(operation flags)"]
    end
    
    subgraph "XMM Register Layout (128-bit)"
        E0["Element 0<br/>bits[0:N-1]"]
        E1["Element 1<br/>bits[N:2N-1]"]
        E2["Element 2<br/>bits[2N:3N-1]"]
        E3["Element 3<br/>bits[3N:4N-1]"]
    end
    
    SrcSize -.->|"determines N"| E0
    
    subgraph "Operation Examples"
        Byte["size=1: 16 bytes"]
        Word["size=2: 8 words"]
        Dword["size=4: 4 dwords"]
        Qword["size=8: 2 qwords"]
    end
```

**Sources:** [src/arch/x86/isa/microops/mediaop.isa:157-177]()

### Key MediaOp Operations

**Shuffle Operation** ([src/arch/x86/isa/microops/mediaop.isa:299-349]()):
- Reorders elements based on selection encoding
- PSHUFB uses 8-bit selectors with high bit = zero
- PSHUFD/PSHUFW uses 2-bit selectors per element

**Unpack Operation** ([src/arch/x86/isa/microops/mediaop.isa:351-376]()):
- Interleave elements from two source registers
- `ext` flag determines high/low half processing

**Pack Operation** ([src/arch/x86/isa/microops/mediaop.isa:378-450]()):
- Converts larger elements to smaller with saturation
- Handles signed and unsigned saturation differently
- `srcSize = destSize * 2` requirement

---

## Load/Store Operations (LdStOp)

Load and store operations handle all memory access, including address calculation using the x86 addressing modes (scale-index-base-displacement).

### LdStOp Class Hierarchy

```mermaid
graph TD
    MemOp["MemOp<br/>(Base Memory Op)<br/>dataSize, addressSize"]
    
    MemOp --> LdStOp["LdStOp<br/>InstOperands<MemOp, FoldedDataOp, AddrOp><br/>Single register"]
    MemOp --> LdStFpOp["LdStFpOp<br/>InstOperands<MemOp, FloatDataOp, AddrOp><br/>Floating-point register"]
    MemOp --> LdStSplitOp["LdStSplitOp<br/>Dual register (64-bit pairs)<br/>CMPXCHG8B/16B"]
    
    LdStOp --> LeaOp["LeaOp<br/>Load Effective Address<br/>No memory access"]
    LdStOp --> LoadOp["Load Operations<br/>Memory → Register"]
    LdStOp --> StoreOp["Store Operations<br/>Register → Memory"]
    
    LoadOp --> Load["ld<br/>Standard load"]
    LoadOp --> LoadFp["ldfp<br/>FP load"]
    LoadOp --> LoadSplit["ldstl/ldsth<br/>Split load"]
    
    StoreOp --> Store["st<br/>Standard store"]
    StoreOp --> StoreFp["stfp<br/>FP store"]
    StoreOp --> StoreSplit["ststl/ststh<br/>Split store"]
    
    LeaOp --> Lea["lea<br/>Address calculation only"]
```

**Sources:** [src/arch/x86/insts/microldstop.hh:57-164](), [src/arch/x86/isa/microops/ldstop.isa:295-410]()

### Address Calculation

x86 addressing modes use the scale-index-base-displacement format:

```
EA = SegBase + scale * Index + Base + disp
```

```mermaid
graph LR
    subgraph "Address Components"
        SegBase["SegBase<br/>Segment base register"]
        Scale["scale<br/>1, 2, 4, or 8"]
        Index["Index<br/>Index register"]
        Base["Base<br/>Base register"]
        Disp["disp<br/>Displacement (immediate)"]
    end
    
    subgraph "Address Calculation"
        Mult["scale * Index"]
        Add1["+ Base"]
        Add2["+ disp"]
        FinalAdd["+ SegBase"]
    end
    
    Scale --> Mult
    Index --> Mult
    Mult --> Add1
    Base --> Add1
    Add1 --> Add2
    Disp --> Add2
    Add2 --> FinalAdd
    SegBase --> FinalAdd
    FinalAdd --> EA["EA<br/>(Effective Address)"]
    
    EA --> MemAccess["Memory Access"]
```

**Sources:** [src/arch/x86/isa/microops/ldstop.isa:450-453]()

### LdStOp Memory Flags

Load/store operations support various memory access flags:

| Flag | Purpose | Source |
|------|---------|--------|
| `Request::PREFETCH` | Non-faulting prefetch | [src/arch/x86/isa/microops/ldstop.isa:110-112]() |
| `Request::UNCACHEABLE` | Bypass cache | [src/arch/x86/ldstflags.hh:44]() |
| `CPL0FlagBit` | Privilege level 0 required | [src/arch/x86/ldstflags.hh:54]() |
| `AddrSizeFlagMask` | Address size encoding | [src/arch/x86/ldstflags.hh:47]() |

### LdStOp Execution Templates

```mermaid
graph TD
    subgraph "Atomic Execution"
        LoadEx["MicroLoadExecute<br/>execute()"]
        StoreEx["MicroStoreExecute<br/>execute()"]
        
        LoadEx --> CalcEA1["Calculate EA"]
        CalcEA1 --> ReadMem["readMemAtomic()"]
        ReadMem --> ExecCode["Execute code"]
        
        StoreEx --> CalcEA2["Calculate EA"]
        CalcEA2 --> ExecCode2["Execute code"]
        ExecCode2 --> WriteMem["writeMemAtomic()"]
    end
    
    subgraph "Timing Execution (Split)"
        InitiateLoad["MicroLoadInitiateAcc<br/>initiateAcc()"]
        CompleteLoad["MicroLoadCompleteAcc<br/>completeAcc()"]
        
        InitiateStore["MicroStoreInitiateAcc<br/>initiateAcc()"]
        CompleteStore["MicroStoreCompleteAcc<br/>completeAcc()"]
        
        InitiateLoad --> InitRead["initiateMemRead()"]
        CompleteLoad --> GetMem["getMem(pkt)"]
        
        InitiateStore --> ExecCode3["Execute code"]
        ExecCode3 --> WriteTiming["writeMemTiming()"]
        CompleteStore --> Writeback["Writeback"]
    end
```

**Sources:** [src/arch/x86/isa/microops/ldstop.isa:93-161](), [src/arch/x86/isa/microops/ldstop.isa:165-226]()

---

## Floating Point Operations (FpOp)

Floating point operations implement the x87 FPU instruction set, which uses a register stack model with 8 floating-point registers (ST(0) through ST(7)).

### FpOp Stack Management

```mermaid
graph TB
    subgraph "x87 Register Stack"
        ST0["ST(0)<br/>Top of Stack"]
        ST1["ST(1)"]
        ST2["ST(2)"]
        ST3["ST(3)"]
        ST4["ST(4)"]
        ST5["ST(5)"]
        ST6["ST(6)"]
        ST7["ST(7)"]
    end
    
    TOP["TOP Register<br/>Stack Pointer<br/>(3-bit value)"]
    FTW["FTW Register<br/>Tag Word<br/>(16-bit)"]
    
    TOP -.->|"points to"| ST0
    
    subgraph "FpOp Variants"
        Base["Base FpOp<br/>No side effects"]
        TopVariant["FpOpTop<br/>Updates TOP"]
        TopTagVariant["FpOpTopTag<br/>Updates TOP & FTW"]
    end
    
    TopVariant -->|"TOP = (TOP + spm + 8) % 8"| TOP
    TopTagVariant -->|"TOP = (TOP + spm + 8) % 8"| TOP
    TopTagVariant -->|"FTW = genX87Tags()"| FTW
    
    SPM["spm<br/>(Stack Pointer Movement)<br/>+1, 0, or -1"]
    
    SPM -.->|"controls"| TopVariant
    SPM -.->|"controls"| TopTagVariant
```

**Sources:** [src/arch/x86/isa/microops/fpop.isa:207-223](), [src/arch/x86/isa/microops/fpop.isa:140-174]()

### FpOp Code Generation

The `FpOpMeta` metaclass generates three variants for each FP operation:

```mermaid
graph LR
    FpCode["FP Operation Code<br/>'FpDestReg = FpSrcReg1 + FpSrcReg2'"]
    
    FpCode --> Gen1["Generate FpOpTopTag<br/>Updates TOP & FTW"]
    FpCode --> Gen2["Generate FpOpTop<br/>Updates TOP only"]
    FpCode --> Gen3["Generate FpOp<br/>No updates"]
    
    Gen1 --> Tag["tag_code =<br/>'FTW = genX87Tags(FTW, TOP, spm);'"]
    Gen1 --> TopCode1["top_code =<br/>'TOP = (TOP + spm + 8) % 8;'"]
    
    Gen2 --> NoTag["tag_code = ';'"]
    Gen2 --> TopCode2["top_code =<br/>'TOP = (TOP + spm + 8) % 8;'"]
    
    Gen3 --> NoTag2["tag_code = ';'"]
    Gen3 --> NoTop["top_code = ';'"]
```

**Sources:** [src/arch/x86/isa/microops/fpop.isa:110-174]()

### Common FpOp Micro-operations

Common x87 FPU operations include arithmetic, comparison, and data movement:

| Operation | Description | SPM | Updates FTW |
|-----------|-------------|-----|-------------|
| `Addf`, `Subf`, `Mulf`, `Divf` | Arithmetic operations | 0 or -1 | Optional |
| `Compf`, `Comif` | Comparison | 0 or -2 | Optional |
| `Sqrtf`, `Absf` | Unary operations | 0 | Optional |
| `ldfp`, `stfp` | Load/store FP | +1 or -1 | Yes |
| `Fxch` | Exchange stack registers | 0 | No |

**Sources:** [src/arch/x86/isa/microops/fpop.isa:224-463]()

---

## Operand Type System

The operand type system defines how micro-operations specify their register and immediate operands.

### Core Operand Classes

```mermaid
graph TD
    Operand["Operand<br/>(Base Class)"]
    
    Operand --> IntegerOps["Integer Operands"]
    Operand --> FloatOps["Floating-Point Operands"]
    Operand --> ControlOps["Control/Status Operands"]
    Operand --> MemOps["Memory Operands"]
    
    IntegerOps --> IntReg["IntReg<br/>Standard integer register"]
    IntegerOps --> PickedReg["PickedReg<br/>pick() for partial reads"]
    IntegerOps --> SignedPickedReg["SignedPickedReg<br/>signedPick() for sign-extend"]
    IntegerOps --> FoldedDestOp["FoldedDestOp<br/>Destination with folding"]
    IntegerOps --> FoldedSrc1Op["FoldedSrc1Op<br/>Source with folding"]
    
    FloatOps --> FloatReg["FloatReg<br/>XMM/FP register"]
    FloatOps --> FloatDestOp["FloatDestOp<br/>FP destination"]
    FloatOps --> FloatSrc1Op["FloatSrc1Op<br/>FP source 1"]
    FloatOps --> FloatSrc2Op["FloatSrc2Op<br/>FP source 2"]
    
    ControlOps --> CCReg["CCReg<br/>Condition code register"]
    ControlOps --> CCRegPred["CCRegPred<br/>Predicated CC register"]
    ControlOps --> ControlReg["ControlReg<br/>System/control register"]
    
    MemOps --> MemOp["MemOp<br/>Memory operand"]
    MemOps --> AddrOp["AddrOp<br/>Address operand"]
```

**Sources:** [src/arch/x86/isa/operands.isa:57-133](), [src/arch/x86/isa/microops/base.isa:51-163](), [src/arch/x86/insts/microop_args.hh:49-435]()

### Operand Type Definitions

Key operand types defined in [src/arch/x86/isa/operands.isa:135-264]():

| Operand Name | Type | Index | Description |
|--------------|------|-------|-------------|
| `SrcReg1` | `IntReg` | src1 | First source register |
| `PSrcReg1` | `PickedReg` | src1 | Picked first source (partial) |
| `SPSrcReg1` | `SignedPickedReg` | src1 | Sign-extended first source |
| `DestReg` | `IntReg` | dest | Destination register |
| `FpSrcReg1` | `FloatReg` | src1 | FP source register 1 |
| `FpDestReg` | `FloatReg` | dest | FP destination register |
| `ccFlagBits` | `CCReg` | Zaps | Condition code flags |
| `PredccFlagBits` | `CCRegPred` | Zaps | Predicated CC flags |
| `Mem` | `MemOp` | - | Memory operand |

### Dual-Type Operands

Some operand types support both register and immediate variants (dual-type operands):

```mermaid
graph LR
    Op2["Op2<br/>(Dual-Type Operand)"]
    
    Op2 -->|"isDual() = True"| RegType["RegType<br/>PSrcReg2<br/>(Register operand)"]
    Op2 -->|"isDual() = True"| ImmType["ImmType<br/>imm8<br/>(Immediate operand)"]
    
    Context["Code Generation Context"]
    
    Context -->|"register version"| RegType
    Context -->|"immediate version"| ImmType
    
    Example["Example: 'add' and 'addi'"]
```

**Sources:** [src/arch/x86/isa/microops/base.isa:114-136](), [src/arch/x86/isa/microops/regop.isa:208-242]()

---

## Microop Execution Model

### Execution Flow

```mermaid
graph TD
    MacroOp["MacroOp<br/>(x86 Instruction)"]
    
    MacroOp -->|"decoded into"| UopSeq["Micro-op Sequence"]
    
    UopSeq --> Uop1["Micro-op 1"]
    UopSeq --> Uop2["Micro-op 2"]
    UopSeq --> UopN["Micro-op N"]
    
    Uop1 --> Exec1["execute(xc, traceData)"]
    
    Exec1 --> OpDecl["op_decl<br/>Declare operands"]
    OpDecl --> OpRd["op_rd<br/>Read source operands"]
    OpRd --> Code["code<br/>Execute operation"]
    Code --> FlagCode["flag_code<br/>Update flags (optional)"]
    FlagCode --> OpWb["op_wb<br/>Write destination operands"]
    
    OpWb --> RetFault["return Fault"]
    
    subgraph "Operand Read"
        OpRd --> ReadInt["Read integer registers"]
        OpRd --> ReadFloat["Read float registers"]
        OpRd --> ReadCC["Read condition codes"]
    end
    
    subgraph "Operand Write"
        OpWb --> WriteInt["Write integer registers"]
        OpWb --> WriteFloat["Write float registers"]
        OpWb --> WriteCC["Write condition codes"]
    end
```

**Sources:** [src/arch/x86/isa/microops/regop.isa:42-68](), [src/arch/x86/isa/microops/mediaop.isa:29-47](), [src/arch/x86/isa/microops/fpop.isa:45-71]()

### Template Parameters and Code Snippets

Each micro-op type uses ISA description templates that generate C++ code:

```mermaid
graph LR
    subgraph "ISA Description"
        PyClass["Python Microop Class<br/>e.g., Add(FlagRegOp)"]
        
        PyClass --> CodeAttr["code attribute<br/>'result = PSrcReg1 + op2'"]
        PyClass --> FlagCodeAttr["flag_code attribute<br/>'genFlags(...)'"]
        PyClass --> OpClassAttr["op_class attribute<br/>'IntAluOp'"]
    end
    
    subgraph "Template Substitution"
        Template["MicroRegOpExecute"]
        
        Template --> SubstCode["%(code)s"]
        Template --> SubstFlag["%(flag_code)s"]
        Template --> SubstOpClass["%(op_class)s"]
    end
    
    subgraph "Generated C++ Code"
        CppClass["class Add : public RegOpT<...>"]
        
        CppClass --> ExecuteMethod["Fault execute(...) {"]
        ExecuteMethod --> ExecBody["  result = PSrcReg1 + op2;<br/>  genFlags(...);<br/>  return fault;<br>}"]
    end
    
    CodeAttr --> SubstCode
    FlagCodeAttr --> SubstFlag
    OpClassAttr --> SubstOpClass
    
    SubstCode --> ExecuteMethod
    SubstFlag --> ExecuteMethod
```

**Sources:** [src/arch/x86/isa/microops/regop.isa:42-100](), [src/arch/x86/isa/microops/regop.isa:263-285]()

### Operand Invalidation for Register Independence

To reduce false register dependencies in out-of-order execution, certain micro-ops invalidate unused source registers:

```mermaid
graph TD
    MovInst["Mov Microop<br/>32-bit or 64-bit"]
    
    MovInst --> Check["dataSize == 4 || dataSize == 8?"]
    
    Check -->|"Yes"| Invalidate["setSrcRegIdx(0, RegId())<br/>setSrcRegIdx(2, RegId())"]
    Check -->|"No"| KeepDeps["Keep dependencies<br/>(8-bit/16-bit need merge)"]
    
    Invalidate --> Reason["Reason: Full register overwrite<br/>No dependency on old dest value"]
    KeepDeps --> Reason2["Reason: Partial register update<br/>Must read old dest value"]
    
    Example1["Example: mov rax, rbx<br/>No dependency on old rax"]
    Example2["Example: mov al, bl<br/>Depends on old rax[63:8]"]
    
    Invalidate -.-> Example1
    KeepDeps -.-> Example2
```

**Sources:** [src/arch/x86/isa/microops/regop.isa:88-95]()

---

## Microop Constructor Argument Flow

### Argument Passing Mechanism

```mermaid
graph TD
    subgraph "Python Microassembler"
        PythonCall["Python: Add(dest, src1, src2, flags=...)"]
        
        PythonCall --> GetAlloc["getAllocator(microFlags)"]
    end
    
    subgraph "C++ Constructor Call"
        GetAlloc --> AllocString["new Add(machInst, macrocodeBlock,<br/>flags, dataSize, ext,<br/>dest, src1, src2)"]
        
        AllocString --> CppCtor["template <typename ...Args><br/>Add(ExtMachInst, const char*, uint64_t,<br/>uint8_t, uint16_t, Args... args)"]
    end
    
    subgraph "Base Class Initialization"
        CppCtor --> BaseInit["RegOpT(machInst, mnemonic, inst_mnem,<br/>set_flags, op_class,<br/>{ args... }, data_size, ext)"]
        
        BaseInit --> InstOps["InstOperands<RegOp, DestOp, Src1Op, Src2Op>"]
    end
    
    subgraph "Register Index Array"
        InstOps --> SetRegIdx["%(set_reg_idx_arr)s"]
        
        SetRegIdx --> FlattenReg["Flatten operand constructors<br/>into register index array"]
    end
```

**Sources:** [src/arch/x86/isa/microops/regop.isa:70-99](), [src/arch/x86/isa/microops/regop.isa:346-403](), [src/arch/x86/insts/microop_args.hh:187-349]()

### Operand Type Resolution Example

For a `RegOp` with dual-type `Op2` operand:

```mermaid
graph LR
    Input["User writes: add(rax, rbx, rcx)"]
    
    Input --> Python["Python: self.mnemonic checks"]
    
    Python -->|"mnemonic == 'add'"| RegVersion["Register version:<br/>Op2 → Op2.RegType<br/>= PSrcReg2"]
    Python -->|"mnemonic == 'addi'"| ImmVersion["Immediate version:<br/>Op2 → Op2.ImmType<br/>= Imm8Op"]
    
    RegVersion --> CtorArgs1["ctor_args() for PSrcReg2<br/>= PSrcReg2Op(src2).ctor_args()<br/>= 'PSrcReg2Op(rcx)'"]
    
    ImmVersion --> CtorArgs2["ctor_args() for Imm8Op<br/>= Imm8Op(imm8).ctor_args()<br/>= 'Imm8Op(42)'"]
```

**Sources:** [src/arch/x86/isa/microops/regop.isa:358-403](), [src/arch/x86/isa/microops/base.isa:114-163]()

---

## Summary of Microop Types

| Microop Type | Primary Use | Operand Classes | File Location |
|--------------|-------------|-----------------|---------------|
| `RegOp` | Integer ALU, logic, data movement | `FoldedDestOp`, `FoldedSrc1Op`, `Op2` | [src/arch/x86/isa/microops/regop.isa:1-40]() |
| `MediaOp` | SIMD/SSE operations on XMM/MMX | `FloatDestOp`, `FloatSrc1Op`, `FloatSrc2Op` | [src/arch/x86/isa/microops/mediaop.isa:1-28]() |
| `LdStOp` | Memory loads/stores | `FoldedDataOp`, `AddrOp` | [src/arch/x86/isa/microops/ldstop.isa:1-39]() |
| `FpOp` | x87 FPU stack operations | `FloatReg`, `ControlReg` (TOP, FTW) | [src/arch/x86/isa/microops/fpop.isa:1-38]() |

All micro-operations inherit from `X86Microop` and are generated using Python metaclasses that create C++ template instantiations based on operand type combinations.

**Sources:** [src/arch/x86/isa/microops/regop.isa:333-344](), [src/arch/x86/isa/microops/mediaop.isa:153-155](), [src/arch/x86/isa/microops/ldstop.isa:295-383](), [src/arch/x86/isa/microops/fpop.isa:207-217]()

---


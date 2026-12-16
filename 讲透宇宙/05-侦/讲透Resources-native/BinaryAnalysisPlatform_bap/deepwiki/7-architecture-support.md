<!-- source: DeepWiki mcp.deepwiki.com · repo BinaryAnalysisPlatform/bap · page 7 Architecture Support · fetched 2026-11-16 -->

# Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/arm/arm_insn.ml](lib/arm/arm_insn.ml)
- [lib/arm/arm_shift.ml](lib/arm/arm_shift.ml)
- [lib/arm/arm_target.ml](lib/arm/arm_target.ml)
- [lib/arm/arm_target.mli](lib/arm/arm_target.mli)
- [lib/arm/arm_utils.ml](lib/arm/arm_utils.ml)
- [lib/bap_build/bap_build.mli](lib/bap_build/bap_build.mli)
- [lib/bap_c/bap_c_abi.ml](lib/bap_c/bap_c_abi.ml)
- [lib/bap_c/bap_c_abi.mli](lib/bap_c/bap_c_abi.mli)
- [lib/bap_c/bap_c_size.ml](lib/bap_c/bap_c_size.ml)
- [lib/bap_c/bap_c_size.mli](lib/bap_c/bap_c_size.mli)
- [lib/bap_c/bap_c_type_mapper.ml](lib/bap_c/bap_c_type_mapper.ml)
- [lib/bare/bare.ml](lib/bare/bare.ml)
- [lib/bare/bare.mli](lib/bare/bare.mli)
- [lib/text_tags/text_tags.mli](lib/text_tags/text_tags.mli)
- [oasis/abi](oasis/abi)
- [oasis/frontc-parser](oasis/frontc-parser)
- [plugins/arm/arm_gnueabi.ml](plugins/arm/arm_gnueabi.ml)
- [plugins/arm/arm_main.ml](plugins/arm/arm_main.ml)
- [plugins/arm/semantics/arm-bits.lisp](plugins/arm/semantics/arm-bits.lisp)
- [plugins/arm/semantics/thumb.lisp](plugins/arm/semantics/thumb.lisp)
- [plugins/frontc_parser/frontc_parser_main.ml](plugins/frontc_parser/frontc_parser_main.ml)

</details>



This page covers BAP's framework for supporting different CPU architectures and their associated Application Binary Interfaces (ABIs). Architecture support in BAP encompasses target definition, instruction semantics, calling conventions, and data layout specifications. For information about the broader binary processing pipeline, see [Binary Processing Pipeline](#4). For details about specific intermediate representations, see [Intermediate Representations](#5).

## Target Architecture Framework

BAP uses a hierarchical target system built on `Theory.Target.t` to represent different processor architectures, their variants, and execution environments. The target system defines register files, instruction encodings, memory models, and various architectural properties.

```mermaid
graph TD
    Target["Theory.Target.t"] --> Properties["Target Properties"]
    Target --> Hierarchy["Target Hierarchy"]
    Target --> Languages["Instruction Languages"]
    
    Properties --> Bits["bits: word size"]
    Properties --> Endian["endianness"]
    Properties --> Alignment["data_alignment"]
    Properties --> ABI["abi: calling convention"]
    Properties --> System["system: OS"]
    Properties --> Filetype["filetype: binary format"]
    
    Hierarchy --> Parent["parent targets"]
    Hierarchy --> Family["target families"]
    Hierarchy --> Variants["architecture variants"]
    
    Languages --> LLVM["LLVM disassemblers"]
    Languages --> Ghidra["Ghidra/P-Code"]
    Languages --> Custom["Custom lifters"]
    
    Target --> Registers["Register Model"]
    Registers --> Roles["register roles"]
    Registers --> Aliases["register aliases"]
    Registers --> Variables["theory variables"]
```

**Target Registration and Discovery**

The target system supports automatic target detection from binary file specifications and explicit target registration for specific combinations of architecture, ABI, and system properties.

```mermaid
graph LR
    Binary["Binary File"] --> Loader["Image Loader"]
    Loader --> Spec["Image.Spec.slot"]
    Spec --> Rules["KB Rules"]
    Rules --> Target["Theory.Target.t"]
    
    Manual["Manual Registration"] --> Subtargets["install_subtargets"]
    Subtargets --> Registry["Target Registry"]
    Registry --> Target
    
    Target --> Disasm["Disassembler Backend"]
    Target --> ABI_Proc["ABI Processor"]
    Target --> DataModel["Data Model"]
```

Sources: [lib/arm/arm_target.ml:405-451](), [lib/arm/arm_target.ml:588-591]()

## ARM Architecture Family

The ARM architecture family demonstrates BAP's comprehensive architecture support, covering multiple instruction sets, execution modes, and architectural versions from ARMv4 to ARMv9.

**ARM Target Hierarchy**

```mermaid
graph TD
    Parent["arm-family"] --> LE["Little Endian Family"]
    Parent --> EB["Big Endian Family"] 
    Parent --> Bi["Bi-Endian Family"]
    
    LE --> V4["armv4"]
    V4 --> V4T["armv4t (Thumb)"]
    V4 --> V5["armv5"]
    V5 --> V5T["armv5t"]
    V5T --> V5TE["armv5te"]
    V5TE --> V5TEJ["armv5tej"]
    V5TEJ --> V6["armv6"]
    V6 --> V6T2["armv6t2"]
    V6 --> V6M["armv6-m"]
    V6T2 --> V7["armv7"]
    V7 --> V7A["armv7-a"]
    V7 --> V7M["armv7-m"]
    V7A --> V7AFP["armv7-a+fp"]
    V7AFP --> AARCH32["aarch32 (generic 32-bit)"]
    
    V7 --> V8A32["armv8-a+aarch32"]
    V7 --> V8_64["armv8 (64-bit)"]
    V8_64 --> V8A["armv8-a"]
    V8A --> V81A["armv8.1-a"]
    V81A --> V82A["armv8.2-a"]
    V82A --> V83A["armv8.3-a"]
    V83A --> V84A["armv8.4-a"]
    V84A --> V85A["armv8.5-a"]
    V85A --> V86A["armv8.6-a"]
    V86A --> AARCH64["aarch64 (generic 64-bit)"]
    V86A --> V9A["armv9-a"]
```

**Instruction Set Encodings**

```mermaid
graph LR
    Target["ARM Target"] --> Mode["Execution Mode"]
    Mode --> A32["A32 (ARM)"]
    Mode --> T32["T32 (Thumb)"] 
    Mode --> A64["A64 (AArch64)"]
    
    A32 --> LLVM_A32["llvm_a32"]
    T32 --> LLVM_T32["llvm_t32"]
    A64 --> LLVM_A64["llvm_a64"]
    
    LLVM_A32 --> Backend_ARM["LLVM armv7"]
    LLVM_T32 --> Backend_THUMB["LLVM thumbv7"]
    LLVM_A64 --> Backend_A64["LLVM aarch64"]
    
    Target --> PCode["P-Code Support"]
    PCode --> Ghidra_ARM["ARM:LE:32:v7"]
    PCode --> Ghidra_A64["AARCH64:LE:64:v8A"]
    
    Target --> Semantics["Lisp Semantics"]
    Semantics --> ARM_Lisp["arm-bits.lisp"]
    Semantics --> Thumb_Lisp["thumb.lisp"]
```

**Register Model**

ARM targets define comprehensive register models with role-based classification for ABI processing:

```mermaid
graph TD
    Registers["ARM Register Model"] --> GP["General Purpose"]
    Registers --> Status["Status Registers"]
    Registers --> Special["Special Purpose"]
    Registers --> FP["Floating Point"]
    
    GP --> R0_R3["R0-R3 (args/return)"]
    GP --> R4_R11["R4-R11 (callee-saved)"]
    GP --> R12["R12 (IP, scratch)"]
    GP --> R13["R13 (SP)"]
    GP --> R14["R14 (LR)"]
    GP --> R15["R15 (PC)"]
    
    Status --> NZCV["NF, ZF, CF, VF"]
    Status --> QF["QF (saturation)"]
    
    Special --> Thumb_Role["thumb role"]
    Special --> Stack_Role["stack_pointer role"]
    Special --> Frame_Role["frame_pointer role"]
    
    FP --> VFP2["VFP2 (D0-D15)"]
    FP --> VFP3["VFP3 (D0-D31)"]
    
    AArch64 --> X_Regs["X0-X30 (64-bit)"]
    AArch64 --> W_Regs["W0-W30 (32-bit)"]
    AArch64 --> V_Regs["V0-V31 (SIMD)"]
```

Sources: [lib/arm/arm_target.ml:84-160](), [lib/arm/arm_target.ml:142-186]()

## C Language Integration

BAP provides comprehensive C language integration through ABI processors that handle calling conventions, data layouts, and type systems for different target architectures.

**ABI Processing Pipeline**

```mermaid
graph LR
    CHeader["C Header Files"] --> Parser["C.Parser"]
    Parser --> Gamma["Type Environment"]
    Gamma --> Prototype["Function Prototypes"]
    
    Prototype --> ABI["ABI Processor"]
    ABI --> Args["Argument Specification"]
    Args --> Reify["Reification"]
    Reify --> BIL["BIL Arguments"]
    
    SubTerm["sub term"] --> ABI
    Attrs["C Attributes"] --> ABI
    Target["Theory.Target.t"] --> ABI
    
    ABI --> Insert["insert_args"]
    ABI --> Apply["apply_attrs"]
    
    Insert --> Hidden["hidden arguments"]
    Insert --> Params["parameter arguments"] 
    Insert --> Return["return argument"]
```

**Argument Passing DSL**

The `Arg` module provides a monadic DSL for specifying argument passing semantics:

```mermaid
graph TD
    DSL["Arg DSL"] --> Arenas["Arena Management"]
    DSL --> Primitives["Primitive Operations"]
    DSL --> Combinators["High-level Combinators"]
    
    Arenas --> IArgs["iargs (integer registers)"]
    Arenas --> IReturns["irets (integer returns)"]
    Arenas --> FArgs["fargs (float registers)"]
    Arenas --> FReturns["frets (float returns)"]
    Arenas --> Stack["stack allocation"]
    
    Primitives --> Register["register t"]
    Primitives --> Memory["memory t"]
    Primitives --> Reference["reference arena t"]
    Primitives --> Split["split_with_memory"]
    
    Combinators --> Sequence["sequence commands"]
    Combinators --> Select["select commands"] 
    Combinators --> Choice["choice options"]
    Combinators --> Case["case classifier"]
    
    Language["Language.V1"] --> Install["install target"]
    Install --> Declare["declare function"]
    Declare --> ReturnSpec["return specification"]
    Declare --> ArgSpec["argument specification"]
```

**ARM GNU EABI Implementation**

```mermaid
graph LR
    AAPCS32["AAPCS32"] --> ILP32["ILP32 data model"]
    ILP32 --> Args32["32-bit arguments"]
    Args32 --> Reg4["R0-R3 registers"]
    Args32 --> Stack32["stack overflow"]
    Args32 --> Align64["64-bit alignment"]
    
    AAPCS64["AAPCS64"] --> LP64["LP64 data model"]
    LP64 --> Args64["64-bit arguments"]
    Args64 --> Reg8["X0-X7 registers"]
    Args64 --> FRegs["V0-V7 float regs"]
    Args64 --> Stack64["stack overflow"]
    Args64 --> X8Ref["X8 indirect returns"]
    
    Both["Both ABIs"] --> Composite["composite types"]
    Both --> Reference_["reference passing"]
    Both --> Endian["endianness handling"]
    
    Composite --> Split_Mem["split with memory"]
    Reference_ --> Hidden_Ptr["hidden pointers"]
```

Sources: [plugins/arm/arm_gnueabi.ml:20-99](), [lib/bap_c/bap_c_abi.ml:276-833]()

## Data Models and Size Calculations

BAP implements comprehensive data model support for computing sizes, alignments, and layouts of C data types across different architectures.

**Size Calculation Framework**

```mermaid
graph TD
    DataModel["Data Model"] --> Models["Standard Models"]
    DataModel --> Calculator["Size Calculator"]
    DataModel --> Alignment["Alignment Rules"]
    
    Models --> LP32["LP32 (32-bit long/pointer)"]
    Models --> ILP32["ILP32 (32-bit int/long/pointer)"]
    Models --> LLP64["LLP64 (64-bit long long/pointer)"]
    Models --> LP64["LP64 (64-bit long/pointer)"]
    
    Calculator --> Basic["basic types"]
    Calculator --> Composite["composite types"]
    Calculator --> Arrays["array types"]
    Calculator --> Pointers["pointer types"]
    
    Basic --> Integer["integer sizes"]
    Basic --> Float["floating sizes"]
    Basic --> Enum["enumeration sizes"]
    
    Composite --> Struct["structure layout"]
    Composite --> Union["union layout"]
    Composite --> Padding["padding calculation"]
    
    Alignment --> Natural["natural alignment"]
    Alignment --> Packed["packed structures"]
    Alignment --> Target_Align["target requirements"]
```

**Data Layout Generation**

```mermaid
graph LR
    CType["C.Type.t"] --> Layout["layout function"]
    Layout --> DataLayout["Data.layout"]
    DataLayout --> Memory["memory representation"]
    
    Layout --> Size["size calculation"]
    Layout --> Align["alignment calculation"]  
    Layout --> Padding_["padding insertion"]
    
    Memory --> Fields["field offsets"]
    Memory --> Variants["union variants"]
    Memory --> Arrays_["array elements"]
    
    BIL_Gen["BIL Generation"] --> Load["load expressions"]
    BIL_Gen --> Store["store expressions"]
    BIL_Gen --> Addr["address calculations"]
    
    Stack_["Stack.create"] --> SP["stack pointer"]
    Stack_ --> Offsets["slot offsets"]
    Stack_ --> Growth["stack direction"]
```

Sources: [lib/bap_c/bap_c_size.ml:29-127](), [lib/bap_c/bap_c_abi.ml:61-151]()

## Plugin Architecture

Architecture support in BAP is implemented through a plugin-based system that allows modular addition of new architectures and ABI specifications.

**Plugin Integration Points**

```mermaid
graph TD
    Main["arm_main.ml"] --> Config["Configuration"]
    Main --> Registration["Target Registration"]
    Main --> ABI_Setup["ABI Setup"]
    
    Config --> Interworking["interworking mode"]
    Config --> Backend["backend selection"]
    Config --> Features["target features"]
    
    Registration --> Family["register target family"]
    Registration --> Arch_Map["Arch.t mapping"]
    Registration --> Load["Arm_target.load"]
    
    ABI_Setup --> GNU_EABI["Arm_gnueabi.setup"]
    ABI_Setup --> Processors["ABI processors"]
    ABI_Setup --> API["API processing"]
    
    Load --> Rules["KB rules"]
    Load --> Encodings["instruction encodings"]
    Load --> Disasm["disassembler backends"]
    Load --> Semantics_["semantic definitions"]
    
    Rules --> Auto_Detect["automatic detection"]
    Rules --> Spec_Parse["spec parsing"]
    Rules --> Target_Select["target selection"]
```

Sources: [plugins/arm/arm_main.ml:45-53](), [lib/arm/arm_target.ml:812-819]()

---


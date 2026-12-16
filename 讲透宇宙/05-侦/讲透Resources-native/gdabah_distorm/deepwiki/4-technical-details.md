<!-- source: DeepWiki mcp.deepwiki.com · repo gdabah/distorm · page 4 Technical Details · fetched 2026-11-16 -->

# Technical Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mnemonics.h](include/mnemonics.h)
- [src/instructions.c](src/instructions.c)
- [src/insts.c](src/insts.c)
- [src/operands.c](src/operands.c)
- [src/operands.h](src/operands.h)
- [src/prefix.c](src/prefix.c)

</details>



This page provides an in-depth exploration of the internal architecture and implementation details of the diStorm3 disassembler. It explains how diStorm3 processes machine code bytes and converts them into structured instruction data. For information about the public API and usage patterns, see [API Documentation](#3).

## Instruction Representation Model

diStorm3 uses a sophisticated representation model to handle the complexity of the x86/AMD64 instruction set. It processes raw machine code bytes into structured data that accurately represents instructions with their operands, addressing modes, and other attributes.

### Internal Instruction Format

Instructions are represented internally using the `_DInst` structure, which contains all necessary information about a disassembled instruction:

```
_DInst {
    imm: _Value            // Immediate value if used
    disp: uint64_t         // Displacement value if used
    addr: offset           // Instruction address/offset
    flags: uint16_t        // Instruction flags (LOCK, REP, etc.)
    opcode: uint16_t       // The instruction opcode
    ops[4]: _Operand       // Up to 4 operands per instruction
    opsNo: uint8_t         // Number of operands used
    size: uint8_t          // Instruction size in bytes
    meta: uint16_t         // Additional metadata
}
```

The `_Operand` structure describes each operand with its type, register index, and size, allowing for comprehensive representation of complex addressing modes.

Sources: [src/operands.c:44-57](), [src/operands.h:20-24]()

### Instruction Tables Organization

diStorm3 organizes the x86/AMD64 instruction set in a table-driven approach using a trie data structure for efficient lookup:

```mermaid
graph TD
    subgraph "Instruction Tables Structure"
        rootTable[FirstByteTable]
        secondByte[SecondByteTable]
        thirdByte[ThirdByteTable]
        prefixed[PrefixedTable]
        groupTable[GroupTable]
        divided[DividedTable]
        instInfo[InstInfo]
        
        rootTable -->|"Opcode Byte (0-255)"| secondByte
        rootTable -->|"Special (0F)"| thirdByte
        rootTable -->|"Group Instructions"| groupTable
        rootTable -->|"Divided Instructions"| divided
        
        secondByte -->|"Second Byte"| instInfo
        thirdByte -->|"Third Byte"| prefixed
        prefixed -->|"Prefix (None/66/F3/F2)"| instInfo
        groupTable -->|"ModR/M Reg Field (0-7)"| instInfo
        divided -->|"ModR/M < 0xC0"| instInfo
        divided -->|"ModR/M >= 0xC0"| instInfo
    end
```

The instruction tables are defined in [src/insts.c]() and organized hierarchically to allow for efficient lookup of instructions based on their opcode bytes and other characteristics.

Sources: [src/insts.c:132-136](), [src/instructions.c:17-23]()

## Disassembly Process Flow

The disassembly process in diStorm3 follows a pipeline architecture, where each stage handles a specific aspect of the instruction decoding.

```mermaid
flowchart TD
    subgraph "diStorm3 Disassembly Pipeline"
        code["Machine Code Bytes"]
        
        prefixes["prefixes_decode()\nProcess instruction prefixes"]
        lookup["inst_lookup()\nIdentify instruction"]
        extract["operands_extract()\nExtract operands"]
        format["distorm_format()\nFormat instruction"]
        
        code --> prefixes
        prefixes --> lookup
        lookup --> extract
        extract --> format
        
        result["Structured Instruction Data\n(_DInst or _DecodedInst)"]
        format --> result
    end
```

This pipeline approach allows diStorm3 to handle the complexity of the x86/AMD64 instruction set efficiently, with each stage focused on a specific aspect of the decoding process.

Sources: [src/prefix.c:126-146](), [src/instructions.c:322-532](), [src/operands.c:365-456]()

## Prefix Handling

Prefixes are special bytes that modify the behavior of the x86/AMD64 instructions. diStorm3 has a dedicated subsystem for handling instruction prefixes.

### Types of Prefixes

diStorm3 categorizes prefixes into several types:

| Prefix Type | Examples | Effect | Flags |
|-------------|----------|--------|-------|
| Segment Override | CS (0x2E), DS (0x3E), ES (0x26), SS (0x36), FS (0x64), GS (0x65) | Specifies segment register | INST_PRE_SEGOVRD_MASK |
| Lock and Repeat | LOCK (0xF0), REP (0xF3), REPNZ (0xF2) | Controls atomic operations or string repetition | INST_PRE_LOKREP_MASK |
| Operand Size | 0x66 | Toggles between 16/32 bit operand size | INST_PRE_OP_SIZE |
| Address Size | 0x67 | Toggles between 16/32/64 bit address size | INST_PRE_ADDR_SIZE |
| REX | 0x40-0x4F | Extends registers in 64-bit mode | INST_PRE_REX |
| VEX | 0xC4, 0xC5 | Vector extensions | INST_PRE_VEX |

The prefix decoder scans up to 15 bytes looking for these prefixes and records which ones were found into the `_PrefixState` structure.

```mermaid
graph TD
    subgraph "Prefix Decoding Process"
        start["Begin prefix decoding"]
        scan["Scan byte from instruction stream"]
        checkType["Check prefix type"]
        
        segOvr["Process segment override"]
        lockRep["Process LOCK/REP prefix"]
        opSize["Process operand size prefix"]
        addrSize["Process address size prefix"]
        rex["Process REX prefix"]
        vex["Process VEX prefix"]
        
        record["Record in _PrefixState"]
        nextByte["Move to next byte"]
        end["End prefix decoding"]
        
        start --> scan
        scan --> checkType
        
        checkType --> segOvr
        checkType --> lockRep
        checkType --> opSize
        checkType --> addrSize
        checkType --> rex
        checkType --> vex
        checkType --> end
        
        segOvr --> record
        lockRep --> record
        opSize --> record
        addrSize --> record
        rex --> record
        vex --> record
        
        record --> nextByte
        nextByte --> scan
    end
```

The prefix decoder not only identifies which prefixes are present but also tracks which ones are actually used by the instruction, allowing for detection of redundant or illegal prefix combinations.

Sources: [src/prefix.c:126-337](), [src/prefix.c:25-61]()

## Operand Extraction System

The operand extraction system is responsible for decoding the ModR/M and SIB bytes that follow the instruction opcode to determine the operands.

### ModR/M Byte Decoding

The ModR/M byte is a fundamental part of x86/AMD64 instruction encoding that specifies addressing modes:

```mermaid
graph TD
    subgraph "ModR/M Byte Structure"
        modrmByte["ModR/M Byte"]
        mod["MOD (2 bits)"]
        reg["REG (3 bits)"]
        rm["R/M (3 bits)"]
        
        modrmByte --> mod
        modrmByte --> reg
        modrmByte --> rm
        
        modValue0["00: Memory mode without displacement"]
        modValue1["01: Memory mode with 8-bit displacement"]
        modValue2["10: Memory mode with 32-bit displacement"]
        modValue3["11: Register mode"]
        
        mod --> modValue0
        mod --> modValue1
        mod --> modValue2
        mod --> modValue3
    end
```

The operand extraction system uses the ModR/M byte to determine the operand type (register or memory) and, in the case of memory operands, to determine additional displacement and addressing mode information.

Sources: [src/operands.c:232-348]()

### SIB Byte Decoding

The SIB (Scale-Index-Base) byte is used when the ModR/M byte indicates a complex addressing mode:

```mermaid
graph TD
    subgraph "SIB Byte Structure"
        sibByte["SIB Byte"]
        scale["Scale (2 bits)"]
        index["Index (3 bits)"]
        base["Base (3 bits)"]
        
        sibByte --> scale
        sibByte --> index
        sibByte --> base
        
        scaleValue0["00: Scale = 1"]
        scaleValue1["01: Scale = 2"]
        scaleValue2["10: Scale = 4"]
        scaleValue3["11: Scale = 8"]
        
        scale --> scaleValue0
        scale --> scaleValue1
        scale --> scaleValue2
        scale --> scaleValue3
    end
```

The SIB byte allows for complex memory addressing expressions like `[base + index*scale + displacement]`.

Sources: [src/operands.c:147-218]()

## Instruction Lookup and Decoding

diStorm3 uses a multi-level trie data structure to efficiently look up instructions based on their opcode bytes.

### Trie-Based Instruction Lookup

The instruction lookup process traverses a trie data structure where each level corresponds to a byte of the instruction encoding:

```mermaid
flowchart TD
    subgraph "Instruction Lookup Process"
        start["Begin instruction lookup"]
        readByte1["Read first opcode byte"]
        checkWait["Check for WAIT prefix (0x9B)"]
        
        lookupFirstByte["Look up in root table"]
        checkNodeType["Check node type"]
        
        info["Instruction info\n(1-byte instruction)"]
        group["Group table\n(+ModR/M reg field)"]
        divided["Divided table\n(ModR/M < 0xC0 or >= 0xC0)"]
        full["Full table\n(+second byte)"]
        
        readByte2["Read second opcode byte"]
        lookupSecondByte["Look up in second-level table"]
        
        prefixed["Prefixed table\n(+prefix type)"]
        
        handlePrefix["Handle instruction prefixes"]
        
        result["Return instruction info"]
        
        start --> readByte1
        readByte1 --> checkWait
        checkWait --> lookupFirstByte
        
        lookupFirstByte --> checkNodeType
        
        checkNodeType --> info
        checkNodeType --> group
        checkNodeType --> divided
        checkNodeType --> full
        
        group --> result
        divided --> result
        
        full --> readByte2
        readByte2 --> lookupSecondByte
        
        lookupSecondByte --> prefixed
        prefixed --> handlePrefix
        handlePrefix --> result
        
        info --> result
    end
```

This trie structure allows diStorm3 to efficiently handle the complex encoding schemes of the x86/AMD64 instruction set, including escape sequences, prefix bytes, and ModR/M-dependent encodings.

Sources: [src/instructions.c:322-532](), [src/insts.c:132-136]()

### VEX Instruction Handling

VEX instructions (used in AVX and newer instruction sets) are handled by a specialized lookup process:

```mermaid
flowchart TD
    subgraph "VEX Instruction Lookup"
        start["Begin VEX instruction lookup"]
        checkVEX["Check VEX prefix type\n(2-byte or 3-byte)"]
        
        vex2["Process 2-byte VEX (0xC5)"]
        vex3["Process 3-byte VEX (0xC4)"]
        
        extractFields["Extract VEX fields\n(pp, L, W, vvvv, etc.)"]
        
        determineStart["Determine instruction table\n(0F, 0F38, or 0F3A)"]
        
        readOpcode["Read opcode byte"]
        lookup["Lookup in appropriate table"]
        
        checkMod["Check if instruction\ndepends on MOD field"]
        
        result["Return VEX instruction info"]
        
        start --> checkVEX
        checkVEX --> vex2
        checkVEX --> vex3
        
        vex2 --> extractFields
        vex3 --> extractFields
        
        extractFields --> determineStart
        determineStart --> readOpcode
        readOpcode --> lookup
        
        lookup --> checkMod
        checkMod --> result
    end
```

The VEX prefix extends the instruction set to support vector operations and provides fields to encode register operands and operation variants.

Sources: [src/instructions.c:224-320](), [src/prefix.c:247-312]()

## Core Data Structures and Components

diStorm3 uses several key data structures to represent and process instructions.

### Instruction Information Structures

The instruction information is stored in structured arrays:

| Structure | Purpose | Key Components |
|-----------|---------|---------------|
| `_InstInfo` | Basic instruction information | Shared index, opcode ID |
| `_InstInfoEx` | Extended instruction information | Additional flags for complex instructions |
| `_InstNode` | Node in the instruction trie | Type and index to next level or instruction info |
| `_iflags` | Instruction flags | Encoded bit fields indicating instruction properties |

These structures form the foundation of the instruction database that diStorm3 uses to decode machine code.

Sources: [src/insts.c:21-130](), [src/instructions.c:22-26]()

### Register Classification and Mapping

diStorm3 maintains a mapping between register indices and register classes to track register usage:

```mermaid
graph TD
    subgraph "Register Classification System"
        reg["Register Index\n(R_RAX, R_EBX, etc.)"]
        regClass["Register Class\n(RM_AX, RM_CX, etc.)"]
        usedMask["Used Registers Mask"]
        
        reg -->|"_REGISTERTORCLASS[]"| regClass
        regClass -->|"Accumulate"| usedMask
    end
```

This system allows diStorm3 to track which registers are used by an instruction, which is important for dependency analysis and other applications.

Sources: [src/operands.c:20-34](), [src/operands.c:51-57]()

## Safe Stream Reading

diStorm3 implements safe reading from the instruction byte stream to prevent buffer overruns:

```mermaid
flowchart TD
    subgraph "Safe Stream Reading System"
        start["Begin read operation"]
        checkLength["Check if enough bytes remain"]
        
        notEnough["Return FALSE\n(not enough bytes)"]
        readValue["Read value from stream"]
        updatePointers["Update code pointer and length"]
        
        result["Return TRUE\n(successful read)"]
        
        start --> checkLength
        checkLength -->|"codeLen < required"| notEnough
        checkLength -->|"codeLen >= required"| readValue
        readValue --> updatePointers
        updatePointers --> result
    end
```

This approach ensures that the library never attempts to read beyond the bounds of the provided input buffer, enhancing security and stability.

Sources: [src/operands.c:60-97]()

## Instruction Representation Flow

The overall flow of converting raw bytes to a structured instruction representation involves multiple stages:

```mermaid
flowchart LR
    subgraph "Instruction Representation Flow"
        bytes["Raw Machine Code Bytes"]
        codeInfo["_CodeInfo\nInput parameters"]
        
        prefixState["_PrefixState\nTracked prefixes"]
        instInfo["_InstInfo\nInstruction metadata"]
        
        dInst["_DInst\nDecomposed instruction"]
        decodedInst["_DecodedInst\nFormatted instruction"]
        
        bytes --> codeInfo
        codeInfo --> prefixState
        prefixState --> instInfo
        instInfo --> dInst
        dInst --> decodedInst
    end
```

This multi-stage approach separates the concerns of instruction decoding from formatting and presentation, allowing for flexibility in how the decoded instructions are used and displayed.

Sources: [src/prefix.c:126-337](), [src/instructions.c:322-532](), [src/operands.c:365-456]()

## Memory Handling and Indirection

One of the more complex aspects of x86/AMD64 instruction decoding is handling memory operands and indirection:

```mermaid
flowchart TD
    subgraph "Memory Operand Handling"
        modrm["ModR/M Byte"]
        
        direct["Direct Operand\n(Register or Immediate)"]
        indirect["Indirect Operand\n(Memory Reference)"]
        
        mod11["MOD=11\nRegister Mode"]
        modLess["MOD<11\nMemory Mode"]
        
        sibCheck["Check if R/M=4\n(SIB Required)"]
        
        dispOnly["Displacement Only\n(R/M=5, MOD=00)"]
        basePlusDisp["Base + Displacement"]
        sibParse["Parse SIB Byte"]
        
        complexAddr["Complex Addressing\n[Base + Index*Scale + Disp]"]
        
        modrm --> mod11
        modrm --> modLess
        
        mod11 --> direct
        modLess --> indirect
        
        indirect --> sibCheck
        indirect --> dispOnly
        indirect --> basePlusDisp
        
        sibCheck -->|"R/M=4"| sibParse
        sibParse --> complexAddr
    end
```

diStorm3 carefully handles all the various addressing modes supported by the x86/AMD64 architecture, including the complex cases involving SIB bytes and various displacement sizes.

Sources: [src/operands.c:130-218](), [src/operands.c:232-348]()

This technical documentation covers the core internal components and mechanisms of diStorm3, explaining how it parses and represents x86/AMD64 instructions. Understanding these details is essential for anyone working on the disassembler's codebase or building tools that integrate deeply with diStorm3.

---


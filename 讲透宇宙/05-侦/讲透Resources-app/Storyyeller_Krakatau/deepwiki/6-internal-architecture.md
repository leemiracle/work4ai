<!-- source: DeepWiki mcp.deepwiki.com · repo Storyyeller/Krakatau · page 6 Internal Architecture · fetched 2026-11-16 -->

# Internal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/classfile/attrs.rs](src/lib/classfile/attrs.rs)
- [src/lib/classfile/code.rs](src/lib/classfile/code.rs)
- [src/lib/disassemble/disassembler.rs](src/lib/disassemble/disassembler.rs)
- [src/lib/disassemble/flags.rs](src/lib/disassemble/flags.rs)

</details>



This document provides a comprehensive overview of Krakatau's internal architecture, focusing on the core data structures, processing pipelines, and subsystem interactions that power the bytecode manipulation capabilities. This covers the foundational components that implement the disassembly, assembly, and parsing functionality.

For detailed information about class file parsing mechanisms and bytecode validation, see [Class File Parsing](#6.1). For constant pool management during assembly operations, see [Constant Pool Management](#6.2).

## System Overview

Krakatau's internal architecture is built around a modular design that separates concerns between different aspects of Java bytecode manipulation. The system is organized into several key layers that handle different aspects of the processing pipeline.

### Core Architectural Layers

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["Command Line Interface<br/>main.rs"]
        DIS_MAIN["Disassemble Main<br/>dis_main.rs"]
        ASM_MAIN["Assemble Main<br/>ass_main.rs"]
    end
    
    subgraph "Processing Layer"
        DISASM["Disassembler<br/>lib/disassemble/disassembler.rs"]
        ASM_LIB["Assembly Library<br/>lib/assemble/"]
        REF_PRINTER["RefPrinter<br/>lib/disassemble/refprinter.rs"]
    end
    
    subgraph "Core Data Layer"
        CLASSFILE["Class File Parser<br/>lib/classfile/parse.rs"]
        CODE["Code Attribute Handler<br/>lib/classfile/code.rs"]
        ATTRS["Attribute Parser<br/>lib/classfile/attrs.rs"]
        CPOOL["Constant Pool<br/>lib/classfile/cpool.rs"]
    end
    
    subgraph "Utility Layer"
        FLAGS["Flags Formatter<br/>lib/disassemble/flags.rs"]
        READER["Binary Reader<br/>lib/classfile/reader.rs"]
        WRITER["Output Writer<br/>lib/writer.rs"]
    end
    
    CLI --> DIS_MAIN
    CLI --> ASM_MAIN
    
    DIS_MAIN --> DISASM
    ASM_MAIN --> ASM_LIB
    
    DISASM --> REF_PRINTER
    DISASM --> FLAGS
    DISASM --> WRITER
    
    REF_PRINTER --> CPOOL
    DISASM --> CLASSFILE
    
    CLASSFILE --> CODE
    CLASSFILE --> ATTRS
    CLASSFILE --> CPOOL
    
    CODE --> READER
    ATTRS --> READER
```

Sources: [src/lib/disassemble/disassembler.rs:1-922](), [src/lib/classfile/code.rs:1-916](), [src/lib/classfile/attrs.rs:1-467]()

## Core Data Structures

The architecture is built around several fundamental data structures that represent different aspects of Java class files and bytecode.

### Class File Representation

```mermaid
graph TB
    subgraph "Class Structure"
        CLASS["Class<br/>parse.rs"]
        FIELD["Field<br/>parse.rs"]
        METHOD["Method<br/>parse.rs"]
    end
    
    subgraph "Code Structure"
        CODE["Code<'a><br/>code.rs:766"]
        BYTECODE["Bytecode<br/>code.rs:716"]
        INSTR["Instr<br/>code.rs:256"]
        POS["Pos<br/>code.rs:15"]
    end
    
    subgraph "Attribute System"
        ATTR["Attribute<'a><br/>attrs.rs:399"]
        ATTR_BODY["AttrBody<'a><br/>attrs.rs:281"]
        STACK_MAP["StackMapTable<br/>code.rs:896"]
    end
    
    subgraph "Exception Handling"
        EXCEPT["Except<br/>code.rs:748"]
        SWITCH_ARENA["SwitchArena<br/>code.rs:147"]
    end
    
    CLASS --> FIELD
    CLASS --> METHOD
    CLASS --> ATTR
    
    METHOD --> CODE
    CODE --> BYTECODE
    CODE --> EXCEPT
    CODE --> ATTR
    
    BYTECODE --> INSTR
    BYTECODE --> POS
    BYTECODE --> SWITCH_ARENA
    
    ATTR --> ATTR_BODY
    ATTR_BODY --> STACK_MAP
```

Sources: [src/lib/classfile/code.rs:15-35](), [src/lib/classfile/code.rs:256-915](), [src/lib/classfile/attrs.rs:281-396](), [src/lib/classfile/attrs.rs:399-466]()

### Processing Context Types

The system uses several key configuration and context types to control processing behavior:

| Type | Location | Purpose |
|------|----------|---------|
| `DisassemblerOptions` | [disassembler.rs:28-31]() | Controls roundtrip mode behavior |
| `CodeOptions` | [code.rs:10-12]() | Enables short code attribute parsing |
| `ParserOptions` | Referenced in parsing | Controls various parsing behaviors |

## Processing Pipelines

### Disassembly Pipeline

The disassembly process follows a structured pipeline that transforms binary class file data into readable assembly syntax.

```mermaid
flowchart LR
    subgraph "Input Processing"
        BINARY["Binary Class Data"]
        READER["Reader<br/>reader.rs"]
        CLASS_PARSE["Class Parser<br/>parse.rs"]
    end
    
    subgraph "Core Processing"
        DISASM_CTX["Disassembler<br/>disassembler.rs:33"]
        REF_PRINTER["RefPrinter<br/>refprinter.rs"]
        FLAGS_FMT["Flags<br/>flags.rs:119"]
    end
    
    subgraph "Output Generation"
        WRITER_IMPL["Writer Implementation"]
        ASM_SYNTAX["Assembly Syntax Output"]
    end
    
    subgraph "Component Processing"
        FIELD_PROC["field()<br/>disassembler.rs:66"]
        METHOD_PROC["method()<br/>disassembler.rs:111"]
        ATTR_PROC["attr()<br/>disassembler.rs:125"]
        CODE_PROC["code()<br/>disassembler.rs:604"]
    end
    
    BINARY --> READER
    READER --> CLASS_PARSE
    CLASS_PARSE --> DISASM_CTX
    
    DISASM_CTX --> REF_PRINTER
    DISASM_CTX --> FLAGS_FMT
    
    DISASM_CTX --> FIELD_PROC
    DISASM_CTX --> METHOD_PROC
    DISASM_CTX --> ATTR_PROC
    
    METHOD_PROC --> CODE_PROC
    
    FIELD_PROC --> WRITER_IMPL
    METHOD_PROC --> WRITER_IMPL
    ATTR_PROC --> WRITER_IMPL
    CODE_PROC --> WRITER_IMPL
    
    WRITER_IMPL --> ASM_SYNTAX
```

Sources: [src/lib/disassemble/disassembler.rs:33-51](), [src/lib/disassemble/disassembler.rs:66-109](), [src/lib/disassemble/disassembler.rs:111-123](), [src/lib/disassemble/disassembler.rs:125-248](), [src/lib/disassemble/disassembler.rs:604-649]()

### Bytecode Processing Architecture

The bytecode processing system handles the complex task of parsing, validating, and representing Java bytecode instructions.

```mermaid
graph TB
    subgraph "Bytecode Parsing"
        BYTECODE_NEW["Bytecode::new()<br/>code.rs:718"]
        INSTR_NEW["Instr::new()<br/>code.rs:461"]
        POS_TRACKING["PosSet<br/>code.rs:42"]
    end
    
    subgraph "Instruction Types"
        SIMPLE_INSTR["Simple Instructions<br/>Nop, Iconst0, etc."]
        BRANCH_INSTR["Branch Instructions<br/>Ifeq, Goto, etc."]
        SWITCH_INSTR["Switch Instructions<br/>Tableswitch, Lookupswitch"]
        WIDE_INSTR["Wide Instructions<br/>WideInstr:218"]
    end
    
    subgraph "Validation System"
        POS_VALIDATE["Position Validation<br/>MaybePosSet:65"]
        INSTR_VALIDATE["instr.validate()<br/>code.rs:672"]
        SWITCH_VALIDATE["Switch Validation"]
    end
    
    subgraph "Storage Structures"
        SWITCH_ARENA["SwitchArena<br/>code.rs:147"]
        SWITCH_TABLE["SwitchTable<br/>code.rs:98"]
        SWITCH_MAP["SwitchMap<br/>code.rs:124"]
    end
    
    BYTECODE_NEW --> INSTR_NEW
    INSTR_NEW --> SIMPLE_INSTR
    INSTR_NEW --> BRANCH_INSTR
    INSTR_NEW --> SWITCH_INSTR
    INSTR_NEW --> WIDE_INSTR
    
    BYTECODE_NEW --> POS_TRACKING
    POS_TRACKING --> POS_VALIDATE
    
    SWITCH_INSTR --> SWITCH_ARENA
    SWITCH_ARENA --> SWITCH_TABLE
    SWITCH_ARENA --> SWITCH_MAP
    
    INSTR_NEW --> INSTR_VALIDATE
    INSTR_VALIDATE --> POS_VALIDATE
```

Sources: [src/lib/classfile/code.rs:42-63](), [src/lib/classfile/code.rs:65-95](), [src/lib/classfile/code.rs:98-171](), [src/lib/classfile/code.rs:218-253](), [src/lib/classfile/code.rs:461-670](), [src/lib/classfile/code.rs:672-713](), [src/lib/classfile/code.rs:718-744]()

## Attribute Processing System

The attribute processing system handles the diverse set of attributes that can be attached to classes, fields, methods, and code.

### Attribute Type Hierarchy

```mermaid
graph TB
    subgraph "Core Attribute Types"
        ATTR["Attribute<'a><br/>attrs.rs:399"]
        ATTR_BODY["AttrBody<'a><br/>attrs.rs:281"]
    end
    
    subgraph "Code Attributes"
        CODE_ATTR["Code<br/>attrs.rs:284"]
        STACK_MAP_ATTR["StackMapTable<br/>attrs.rs:312"]
        LINE_NUM["LineNumberTable<br/>attrs.rs:290"]
        LOCAL_VAR["LocalVariableTable<br/>attrs.rs:291"]
    end
    
    subgraph "Annotation Attributes"
        RUNTIME_VISIBLE["RuntimeVisibleAnnotations<br/>attrs.rs:305"]
        RUNTIME_INVISIBLE["RuntimeInvisibleAnnotations<br/>attrs.rs:302"]
        TYPE_ANNOTATIONS["TypeAnnotations<br/>attrs.rs:304,307"]
    end
    
    subgraph "Class Structure Attributes"
        INNER_CLASSES["InnerClasses<br/>attrs.rs:289"]
        ENCLOSING_METHOD["EnclosingMethod<br/>attrs.rs:287"]
        SIGNATURE["Signature<br/>attrs.rs:309"]
        SOURCE_FILE["SourceFile<br/>attrs.rs:311"]
    end
    
    subgraph "Module System"
        MODULE["Module<br/>attrs.rs:294"]
        MODULE_MAIN["ModuleMainClass<br/>attrs.rs:295"]
        MODULE_PACKAGES["ModulePackages<br/>attrs.rs:296"]
    end
    
    ATTR --> ATTR_BODY
    
    ATTR_BODY --> CODE_ATTR
    ATTR_BODY --> STACK_MAP_ATTR
    ATTR_BODY --> LINE_NUM
    ATTR_BODY --> LOCAL_VAR
    
    ATTR_BODY --> RUNTIME_VISIBLE
    ATTR_BODY --> RUNTIME_INVISIBLE
    ATTR_BODY --> TYPE_ANNOTATIONS
    
    ATTR_BODY --> INNER_CLASSES
    ATTR_BODY --> ENCLOSING_METHOD
    ATTR_BODY --> SIGNATURE
    ATTR_BODY --> SOURCE_FILE
    
    ATTR_BODY --> MODULE
    ATTR_BODY --> MODULE_MAIN
    ATTR_BODY --> MODULE_PACKAGES
```

Sources: [src/lib/classfile/attrs.rs:281-316](), [src/lib/classfile/attrs.rs:399-406]()

## Output Formatting System

The disassembler uses a sophisticated formatting system to produce readable assembly output with proper indentation and structure.

### Formatting Control Flow

```mermaid
graph LR
    subgraph "Context Management"
        DISASM_STRUCT["Disassembler<W><br/>disassembler.rs:33"]
        INDENT_LEVEL["indentlevel: usize<br/>disassembler.rs:38"]
        SOL["sol: &'static str<br/>disassembler.rs:39"]
    end
    
    subgraph "Indentation Control"
        ENTER_BLOCK["enter_block()<br/>disassembler.rs:53"]
        EXIT_BLOCK["exit_block()<br/>disassembler.rs:58"]
        INDENT_BUF["INDENT_BUF<br/>disassembler.rs:16"]
    end
    
    subgraph "Content Formatting"
        REF_PRINTER["RefPrinter<br/>refprinter.rs"]
        FLAGS_FORMAT["Flags::Display<br/>flags.rs:120"]
        CONST_DEFS["print_const_defs()<br/>refprinter.rs"]
    end
    
    DISASM_STRUCT --> INDENT_LEVEL
    DISASM_STRUCT --> SOL
    
    INDENT_LEVEL --> ENTER_BLOCK
    INDENT_LEVEL --> EXIT_BLOCK
    ENTER_BLOCK --> INDENT_BUF
    EXIT_BLOCK --> INDENT_BUF
    
    DISASM_STRUCT --> REF_PRINTER
    DISASM_STRUCT --> FLAGS_FORMAT
    REF_PRINTER --> CONST_DEFS
```

Sources: [src/lib/disassemble/disassembler.rs:16](), [src/lib/disassemble/disassembler.rs:33-40](), [src/lib/disassemble/disassembler.rs:53-64](), [src/lib/disassemble/flags.rs:120-130]()

## Key Subsystems

### Position Tracking and Validation

The system maintains strict tracking of bytecode positions to ensure valid branch targets and exception handlers.

| Component | Type | Purpose |
|-----------|------|---------|
| `Pos` | [code.rs:15]() | Represents a position in bytecode |
| `PosSet` | [code.rs:42]() | Tracks valid bytecode positions |
| `MaybePosSet` | [code.rs:65]() | Validates position references |

### Exception and Control Flow

Exception handling and control flow instructions require special processing:

| Component | Location | Purpose |
|-----------|----------|---------|
| `Except` | [code.rs:748]() | Exception table entry |
| `SwitchArena` | [code.rs:147]() | Storage for switch instruction data |
| `SwitchTable` | [code.rs:98]() | Table switch instruction data |
| `SwitchMap` | [code.rs:124]() | Lookup switch instruction data |

### Code Attribute Handling

The `Code` attribute requires special processing due to its complexity:

```mermaid
graph TB
    subgraph "Code Attribute Structure"
        CODE_STRUCT["Code<'a><br/>code.rs:766"]
        IS_SHORT["is_short: bool<br/>code.rs:767"]
        STACK["stack: u16<br/>code.rs:768"]
        LOCALS["locals: u16<br/>code.rs:769"]
        BYTECODE_FIELD["bytecode: Bytecode<br/>code.rs:770"]
        EXCEPTIONS["exceptions: Vec<Except><br/>code.rs:771"]
        ATTRS["attrs: Vec<Attribute><br/>code.rs:772"]
    end
    
    subgraph "Parsing Options"
        CODE_OPTIONS["CodeOptions<br/>code.rs:10"]
        ALLOW_SHORT["allow_short: bool<br/>code.rs:11"]
    end
    
    subgraph "Dual Parsing"
        PARSE_SHORT["Parse as short format"]
        PARSE_LONG["Parse as long format"]
        AMBIGUOUS_DETECTION["Ambiguous short code detection"]
    end
    
    CODE_OPTIONS --> ALLOW_SHORT
    ALLOW_SHORT --> PARSE_SHORT
    ALLOW_SHORT --> PARSE_LONG
    
    PARSE_SHORT --> AMBIGUOUS_DETECTION
    PARSE_LONG --> AMBIGUOUS_DETECTION
    
    CODE_STRUCT --> IS_SHORT
    CODE_STRUCT --> STACK
    CODE_STRUCT --> LOCALS
    CODE_STRUCT --> BYTECODE_FIELD
    CODE_STRUCT --> EXCEPTIONS
    CODE_STRUCT --> ATTRS
```

Sources: [src/lib/classfile/code.rs:10-12](), [src/lib/classfile/code.rs:766-823]()

This internal architecture provides the foundation for all of Krakatau's bytecode manipulation capabilities, with clear separation of concerns and robust validation mechanisms throughout the processing pipeline.

---


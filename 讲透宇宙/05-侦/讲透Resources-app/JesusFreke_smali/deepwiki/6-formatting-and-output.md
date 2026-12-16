<!-- source: DeepWiki mcp.deepwiki.com · repo JesusFreke/smali · page 6 Formatting and Output · fetched 2026-11-16 -->

# Formatting and Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [baksmali/src/main/java/org/jf/baksmali/Adaptors/AnnotationFormatter.java](baksmali/src/main/java/org/jf/baksmali/Adaptors/AnnotationFormatter.java)
- [baksmali/src/main/java/org/jf/baksmali/Adaptors/BlankMethodItem.java](baksmali/src/main/java/org/jf/baksmali/Adaptors/BlankMethodItem.java)
- [baksmali/src/main/java/org/jf/baksmali/Adaptors/CatchMethodItem.java](baksmali/src/main/java/org/jf/baksmali/Adaptors/CatchMethodItem.java)
- [baksmali/src/main/java/org/jf/baksmali/Adaptors/ClassDefinition.java](baksmali/src/main/java/org/jf/baksmali/Adaptors/ClassDefinition.java)
- [baksmali/src/main/java/org/jf/baksmali/Adaptors/CommentMethodItem.java](baksmali/src/main/java/org/jf/baksmali/Adaptors/CommentMethodItem.java)
- [baksmali/src/main/java/org/jf/baksmali/Adaptors/CommentedOutMethodItem.java](baksmali/src/main/java/org/jf/baksmali/Adaptors/CommentedOutMethodItem.java)
- [baksmali/src/main/java/org/jf/baksmali/Adaptors/EndTryLabelMethodItem.java](baksmali/src/main/java/org/jf/baksmali/Adaptors/EndTryLabelMethodItem.java)
- [baksmali/src/main/java/org/jf/baksmali/Adaptors/FieldDefinition.java](baksmali/src/main/java/org/jf/baksmali/Adaptors/FieldDefinition.java)
- [baksmali/src/main/java/org/jf/baksmali/Adaptors/Format/ArrayDataMethodItem.java](baksmali/src/main/java/org/jf/baksmali/Adaptors/Format/ArrayDataMethodItem.java)
- [baksmali/src/main/java/org/jf/baksmali/Adaptors/Format/InstructionMethodItem.java](baksmali/src/main/java/org/jf/baksmali/Adaptors/Format/InstructionMethodItem.java)
- [baksmali/src/main/java/org/jf/baksmali/Adaptors/Format/InstructionMethodItemFactory.java](baksmali/src/main/java/org/jf/baksmali/Adaptors/Format/InstructionMethodItemFactory.java)
- [baksmali/src/main/java/org/jf/baksmali/Adaptors/Format/OffsetInstructionFormatMethodItem.java](baksmali/src/main/java/org/jf/baksmali/Adaptors/Format/OffsetInstructionFormatMethodItem.java)
- [baksmali/src/main/java/org/jf/baksmali/Adaptors/Format/PackedSwitchMethodItem.java](baksmali/src/main/java/org/jf/baksmali/Adaptors/Format/PackedSwitchMethodItem.java)
- [baksmali/src/main/java/org/jf/baksmali/Adaptors/Format/SparseSwitchMethodItem.java](baksmali/src/main/java/org/jf/baksmali/Adaptors/Format/SparseSwitchMethodItem.java)
- [baksmali/src/main/java/org/jf/baksmali/Adaptors/LabelMethodItem.java](baksmali/src/main/java/org/jf/baksmali/Adaptors/LabelMethodItem.java)
- [baksmali/src/main/java/org/jf/baksmali/Adaptors/MethodItem.java](baksmali/src/main/java/org/jf/baksmali/Adaptors/MethodItem.java)
- [baksmali/src/main/java/org/jf/baksmali/Adaptors/PostInstructionRegisterInfoMethodItem.java](baksmali/src/main/java/org/jf/baksmali/Adaptors/PostInstructionRegisterInfoMethodItem.java)
- [baksmali/src/main/java/org/jf/baksmali/Adaptors/PreInstructionRegisterInfoMethodItem.java](baksmali/src/main/java/org/jf/baksmali/Adaptors/PreInstructionRegisterInfoMethodItem.java)
- [baksmali/src/main/java/org/jf/baksmali/Adaptors/RegisterFormatter.java](baksmali/src/main/java/org/jf/baksmali/Adaptors/RegisterFormatter.java)
- [baksmali/src/test/smali/baksmali_test_class.smali](baksmali/src/test/smali/baksmali_test_class.smali)

</details>



This document describes how smali/baksmali formats and outputs code during the disassembly and assembly processes. It covers the formatting components, class structure formatting, method formatting, instruction formatting, special elements, and register representation. For information about command-line usage, see [Command-line Usage](#5).

## Overview of the Formatting System

The formatting system in baksmali is responsible for converting the internal representation of DEX files into human-readable smali assembly code. It handles proper indentation, syntax, comments, and specialized formatting for various code constructs like instructions, registers, and annotations.

The system is organized around a hierarchy of formatters and methods that work together to produce consistent output across all disassembled components.

Sources: [baksmali/src/main/java/org/jf/baksmali/Adaptors/ClassDefinition.java:106-116](), [baksmali/src/main/java/org/jf/baksmali/Adaptors/Format/InstructionMethodItem.java:83-387]()

## Core Formatting Components

The key components in the formatting system include:

```mermaid
classDiagram
    class BaksmaliWriter {
        +write(char)
        +write(String)
        +writeType(String)
        +writeQuotedString(String)
        +writeEncodedValue(EncodedValue)
        +writeSignedIntAsDec(int)
        +writeUnsignedLongAsHex(long)
        +writeSignedIntOrLongTo(long)
        +writeReference(Reference)
        +indent(int)
        +deindent(int)
    }
    
    class MethodItem {
        <<abstract>>
        #codeAddress: int
        +getCodeAddress(): int
        +getSortOrder(): double
        +writeTo(BaksmaliWriter): boolean
    }
    
    class InstructionMethodItem {
        -instruction: Instruction
        +writeTo(BaksmaliWriter): boolean
        #writeOpcode(BaksmaliWriter)
        #writeRegisters(BaksmaliWriter)
        #writeLiteral(BaksmaliWriter)
    }
    
    class LabelMethodItem {
        -labelPrefix: String
        -labelSequence: int
        +writeTo(BaksmaliWriter): boolean
    }
    
    class CatchMethodItem {
        -exceptionType: String
        -tryStartLabel: LabelMethodItem
        -tryEndLabel: LabelMethodItem
        -handlerLabel: LabelMethodItem
        +writeTo(BaksmaliWriter): boolean
    }
    
    class CommentMethodItem {
        -comment: String
        +writeTo(BaksmaliWriter): boolean
    }
    
    class ClassDefinition {
        -classDef: ClassDef
        +writeTo(BaksmaliWriter)
        -writeClass(BaksmaliWriter)
        -writeAccessFlags(BaksmaliWriter)
        -writeSuper(BaksmaliWriter)
        -writeInterfaces(BaksmaliWriter)
        -writeAnnotations(BaksmaliWriter)
        -writeStaticFields(BaksmaliWriter)
        -writeInstanceFields(BaksmaliWriter)
        -writeDirectMethods(BaksmaliWriter)
        -writeVirtualMethods(BaksmaliWriter)
    }
    
    class RegisterFormatter {
        +writeRegisterRange(BaksmaliWriter, int, int)
        +writeTo(BaksmaliWriter, int)
    }
    
    MethodItem <|-- InstructionMethodItem
    MethodItem <|-- LabelMethodItem
    MethodItem <|-- CatchMethodItem
    MethodItem <|-- CommentMethodItem
    
    ClassDefinition --> BaksmaliWriter : "writes to"
    InstructionMethodItem --> BaksmaliWriter : "writes to"
    LabelMethodItem --> BaksmaliWriter : "writes to"
    CatchMethodItem --> BaksmaliWriter : "writes to"
    CommentMethodItem --> BaksmaliWriter : "writes to"
    InstructionMethodItem --> RegisterFormatter : "uses"
```

### BaksmaliWriter

The `BaksmaliWriter` is the core component responsible for writing formatted output. It provides methods for writing different types of elements like registers, types, references, and encoded values with proper formatting.

### MethodItem Hierarchy

`MethodItem` is an abstract class that represents various elements within a method that need to be formatted. Specific implementations handle different types of elements:

- `InstructionMethodItem`: Formats instructions
- `LabelMethodItem`: Formats labels (e.g., for branches)
- `CatchMethodItem`: Formats try/catch blocks
- `CommentMethodItem`: Formats comments

Each `MethodItem` has a code address and a sort order that determine its position within the method output.

### RegisterFormatter

The `RegisterFormatter` handles formatting of registers, including converting between numeric register references and the v/p register naming convention.

Sources: [baksmali/src/main/java/org/jf/baksmali/Adaptors/MethodItem.java:35-59](), [baksmali/src/main/java/org/jf/baksmali/Adaptors/RegisterFormatter.java:40-100](), [baksmali/src/main/java/org/jf/baksmali/Adaptors/Format/InstructionMethodItem.java:50-558]()

## Output Flow Process

```mermaid
flowchart TD
    subgraph "Input Processing"
        A["ClassDef object from DEX"] --> B["ClassDefinition constructor"]
        B --> C["MethodDefinition for each method"]
        C --> D["MethodItems created for each element"]
    end
    
    subgraph "Output Generation"
        D --> E["Sort MethodItems by address and sort order"]
        E --> F["Call writeTo() on each item"]
        F --> G["BaksmaliWriter formats and outputs"]
    end
    
    subgraph "MethodItem Types"
        MI["MethodItem"] --> I["InstructionMethodItem"]
        MI --> L["LabelMethodItem"]
        MI --> CA["CatchMethodItem"]
        MI --> CO["CommentMethodItem"]
        MI --> BL["BlankMethodItem"]
        I --> OSI["OffsetInstructionFormatMethodItem"]
        I --> PSI["PackedSwitchMethodItem"]
        I --> SSI["SparseSwitchMethodItem"]
        I --> ADI["ArrayDataMethodItem"]
    end
    
    C --> MI
```

The output process flows from the DEX representation to formatted smali code through a series of adaptors and formatters. Each component in the system has a specific role in ensuring the output is correctly formatted according to smali syntax.

Sources: [baksmali/src/main/java/org/jf/baksmali/Adaptors/ClassDefinition.java:57-104](), [baksmali/src/main/java/org/jf/baksmali/Adaptors/Format/InstructionMethodItemFactory.java:43-66]()

## Class Structure Formatting

The `ClassDefinition` class is responsible for formatting the overall structure of a class. It handles:

1. Class declaration (.class directive)
2. Access flags
3. Superclass (.super directive)
4. Source file (.source directive)
5. Implemented interfaces (.implements directive)
6. Annotations
7. Fields (both static and instance)
8. Methods (both direct and virtual)

Example of class output structure:

```
.class <access-flags> <class-name>
.super <superclass-name>
.source "<source-file>"

# interfaces
.implements <interface-name>
...

# annotations
.annotation <visibility> <annotation-type>
    ...
.end annotation
...

# static fields
.field <access-flags> <field-name>:<field-type> [= <initial-value>]
...

# instance fields
.field <access-flags> <field-name>:<field-type>
...

# direct methods
.method <access-flags> <method-name>(<parameters>)<return-type>
    ...
.end method
...

# virtual methods
.method <access-flags> <method-name>(<parameters>)<return-type>
    ...
.end method
...
```

The `ClassDefinition.writeTo()` method orchestrates writing these components in the correct order and format.

Sources: [baksmali/src/main/java/org/jf/baksmali/Adaptors/ClassDefinition.java:106-327](), [baksmali/src/test/smali/baksmali_test_class.smali:1-20]()

## Field Formatting

Fields are formatted by the `FieldDefinition` class, which outputs field directives with their access flags, name, type, and optional initial value.

```
.field <access-flags> <field-name>:<field-type> [= <initial-value>]
```

The field formatting handles special cases such as:
- Static final fields that might be set in the static constructor
- Fields with annotations
- Hidden API restrictions

Sources: [baksmali/src/main/java/org/jf/baksmali/Adaptors/FieldDefinition.java:44-96](), [baksmali/src/test/smali/baksmali_test_class.smali:23-78]()

## Method Body Formatting

The method body is formatted as a sequence of `MethodItem` objects that are sorted by their code address and sort order. This ensures that elements like labels, instructions, comments, and try/catch blocks appear in the correct order.

The method output includes:
1. Method signature (.method directive)
2. Register count (.registers directive)
3. Annotations
4. Method body (instructions, labels, etc.)
5. End method (.end method directive)

A method is written in this format:

```
.method <access-flags> <method-name>(<parameters>)<return-type>
    .registers <register-count>
    
    [.annotation directives]
    
    [instructions and other method items]
    
.end method
```

Sources: [baksmali/src/test/smali/baksmali_test_class.smali:82-148]()

## Instruction Formatting

Instruction formatting is handled by the `InstructionMethodItem` class and its subclasses. The format varies based on the instruction type:

```mermaid
flowchart TB
    A["InstructionMethodItem.writeTo()"] --> B{"Determine instruction type"}
    B -->|"Format10t/20t/30t"| C["Write opcode + target label"]
    B -->|"Format11n"| D["Write opcode + register + literal"]
    B -->|"Format11x"| E["Write opcode + register"]
    B -->|"Format12x"| F["Write opcode + two registers"]
    B -->|"Format21c/31c"| G["Write opcode + register + reference"]
    B -->|"Format21s/31i/51l"| H["Write opcode + register + literal + comments"]
    B -->|"Format22c"| I["Write opcode + two registers + reference"]
    B -->|"Format35c"| J["Write opcode + register set + reference"]
    B -->|"Special formats"| K["Write instruction-specific format"]
```

The instruction formatter handles various special cases:
- Register formatting (using `RegisterFormatter`)
- Literal value formatting with comments for possible meanings (e.g., showing float/double values for their bit patterns)
- Reference formatting for fields, methods, and types
- Offset formatting for branches and switches
- Error handling for invalid instructions or references

Sources: [baksmali/src/main/java/org/jf/baksmali/Adaptors/Format/InstructionMethodItem.java:83-387]()

## Special Element Formatting

### Switch Statements

Switch statements are formatted using special directives:

1. Packed Switch:
```
.packed-switch <first-key>
    <target-label>
    <target-label>
    ...
.end packed-switch
```

2. Sparse Switch:
```
.sparse-switch
    <key> -> <target-label>
    <key> -> <target-label>
    ...
.end sparse-switch
```

Sources: [baksmali/src/main/java/org/jf/baksmali/Adaptors/Format/PackedSwitchMethodItem.java:83-101](), [baksmali/src/main/java/org/jf/baksmali/Adaptors/Format/SparseSwitchMethodItem.java:70-87]()

### Array Data

Array data is formatted using the `.array-data` directive:

```
.array-data <element-width>
    <element>
    <element>
    ...
.end array-data
```

The formatter adds appropriate suffixes for different element widths (e.g., "t" for bytes, "s" for shorts) and includes comments for values that might represent floats, doubles, or resource IDs.

Sources: [baksmali/src/main/java/org/jf/baksmali/Adaptors/Format/ArrayDataMethodItem.java:43-79](), [baksmali/src/test/smali/baksmali_test_class.smali:124-126]()

### Try/Catch Blocks

Try/catch blocks are formatted using labels and the `.catch` or `.catchall` directive:

```
<try-start-label>
<instructions>
<try-end-label>
.catch <exception-type> {<try-start-label> .. <try-end-label>} <handler-label>
```

or for catch-all:

```
<try-start-label>
<instructions>
<try-end-label>
.catchall {<try-start-label> .. <try-end-label>} <handler-label>
```

Sources: [baksmali/src/main/java/org/jf/baksmali/Adaptors/CatchMethodItem.java:82-95](), [baksmali/src/test/smali/baksmali_test_class.smali:106-166]()

## Register Formatting

Registers are formatted according to baksmali's register naming convention, which has two formats:

1. `v<n>` format for local registers
2. `p<n>` format for parameter registers (when the `-p` option is enabled)

The `RegisterFormatter` class handles this conversion, taking into account the register count and parameter count to determine the appropriate format.

For instructions that operate on a range of registers, formatting is done as:

```
{v0 .. v2}  # For local registers
{p0 .. p2}  # For parameter registers
```

The decision to use p-registers or v-registers depends on:
1. The `-p` command-line option (stored as `options.parameterRegisters`)
2. Whether the register is actually a parameter register

Sources: [baksmali/src/main/java/org/jf/baksmali/Adaptors/RegisterFormatter.java:60-99]()

## Comment Formatting

Comments are used extensively throughout the formatted output to provide additional information:

1. Regular comments start with `#` and can appear on their own line or at the end of an instruction
2. Special value comments for numeric literals, indicating possible float/double values
3. Resource ID comments for numeric values that match known resource IDs
4. Error comments for invalid instructions or references
5. Register type comments for showing register contents when debugging options are enabled

Sources: [baksmali/src/main/java/org/jf/baksmali/Adaptors/Format/InstructionMethodItem.java:477-542](), [baksmali/src/main/java/org/jf/baksmali/Adaptors/CommentMethodItem.java:35-55](), [baksmali/src/main/java/org/jf/baksmali/Adaptors/PreInstructionRegisterInfoMethodItem.java:66-243]()

## Debugging Information Formatting

When baksmali is run with debug information enabled, additional directives are included in the output:

1. `.prologue` and `.epilogue` directives to mark the start and end of the debug scope
2. `.line` directives to indicate source code line numbers
3. `.local` and `.end local` directives for local variable information
4. `.restart local` directive to reuse a previously defined local variable
5. `.source` directives to indicate source file changes within a method

Sources: [baksmali/src/test/smali/baksmali_test_class.smali:190-216]()

## Formatting Options Impact

The baksmali command-line options affect the formatting output in several ways:

| Option | Impact on Formatting |
|--------|---------------------|
| `-p` / `--parameter-registers` | Uses p registers instead of v registers for parameters |
| `-l` / `--sequential-labels` | Uses sequential numbering for labels instead of address-based |
| `-n` / `--no-debug-info` | Excludes debugging directives (line numbers, local variables) |
| `-R` / `--register-info` | Includes register type information as comments |
| `--implicit-references` | References don't need to be fully qualified inside their own class |
| `-c` / `--comments` | Includes additional comments in the output |
| `--offset` | Shows the code offset before each instruction |

These options can be configured through the `BaksmaliOptions` class, which is passed to the various formatters during the disassembly process.

Sources: [baksmali/src/main/java/org/jf/baksmali/Adaptors/ClassDefinition.java:57-62](), [baksmali/src/main/java/org/jf/baksmali/Adaptors/RegisterFormatter.java:45-49](), [baksmali/src/main/java/org/jf/baksmali/Adaptors/LabelMethodItem.java:77-83]()

---


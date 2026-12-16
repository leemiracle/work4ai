<!-- source: DeepWiki mcp.deepwiki.com · repo JesusFreke/smali · page 4 Instruction Set and Analysis · fetched 2026-11-16 -->

# Instruction Set and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [baksmali/src/test/java/org/jf/baksmali/SwitchTest.java](baksmali/src/test/java/org/jf/baksmali/SwitchTest.java)
- [baksmali/src/test/resources/SwitchTest/UnorderedSparseSwitchInput.smali](baksmali/src/test/resources/SwitchTest/UnorderedSparseSwitchInput.smali)
- [baksmali/src/test/resources/SwitchTest/UnorderedSparseSwitchOutput.smali](baksmali/src/test/resources/SwitchTest/UnorderedSparseSwitchOutput.smali)
- [dexlib2/src/main/java/org/jf/dexlib2/Opcode.java](dexlib2/src/main/java/org/jf/dexlib2/Opcode.java)
- [dexlib2/src/main/java/org/jf/dexlib2/Opcodes.java](dexlib2/src/main/java/org/jf/dexlib2/Opcodes.java)
- [dexlib2/src/main/java/org/jf/dexlib2/VersionMap.java](dexlib2/src/main/java/org/jf/dexlib2/VersionMap.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/instruction/DexBackedInstruction.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/instruction/DexBackedInstruction.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/CodeItem.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/CodeItem.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/reference/DexBackedReference.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/reference/DexBackedReference.java)
- [dexlib2/src/main/java/org/jf/dexlib2/iface/instruction/formats/PackedSwitchPayload.java](dexlib2/src/main/java/org/jf/dexlib2/iface/instruction/formats/PackedSwitchPayload.java)
- [dexlib2/src/main/java/org/jf/dexlib2/immutable/instruction/ImmutableArrayPayload.java](dexlib2/src/main/java/org/jf/dexlib2/immutable/instruction/ImmutableArrayPayload.java)
- [dexlib2/src/main/java/org/jf/dexlib2/immutable/instruction/ImmutableInstruction.java](dexlib2/src/main/java/org/jf/dexlib2/immutable/instruction/ImmutableInstruction.java)
- [dexlib2/src/main/java/org/jf/dexlib2/immutable/instruction/ImmutableInstruction45cc.java](dexlib2/src/main/java/org/jf/dexlib2/immutable/instruction/ImmutableInstruction45cc.java)
- [dexlib2/src/main/java/org/jf/dexlib2/immutable/instruction/ImmutableInstruction4rcc.java](dexlib2/src/main/java/org/jf/dexlib2/immutable/instruction/ImmutableInstruction4rcc.java)
- [dexlib2/src/main/java/org/jf/dexlib2/immutable/instruction/ImmutablePackedSwitchPayload.java](dexlib2/src/main/java/org/jf/dexlib2/immutable/instruction/ImmutablePackedSwitchPayload.java)
- [dexlib2/src/main/java/org/jf/dexlib2/immutable/instruction/ImmutableSparseSwitchPayload.java](dexlib2/src/main/java/org/jf/dexlib2/immutable/instruction/ImmutableSparseSwitchPayload.java)
- [dexlib2/src/main/java/org/jf/dexlib2/immutable/instruction/ImmutableSwitchElement.java](dexlib2/src/main/java/org/jf/dexlib2/immutable/instruction/ImmutableSwitchElement.java)
- [dexlib2/src/main/java/org/jf/dexlib2/util/Preconditions.java](dexlib2/src/main/java/org/jf/dexlib2/util/Preconditions.java)
- [dexlib2/src/main/java/org/jf/dexlib2/writer/InstructionWriter.java](dexlib2/src/main/java/org/jf/dexlib2/writer/InstructionWriter.java)
- [dexlib2/src/test/java/org/jf/util/PreconditionsTest.java](dexlib2/src/test/java/org/jf/util/PreconditionsTest.java)

</details>



This page documents the Dalvik Virtual Machine instruction set as implemented in the Smali/Baksmali project, and the analysis components used for processing and validating these instructions. These components form a core part of both the smali assembler and baksmali disassembler functionalities.

For more detailed information about method analysis specifically, see [Method Analysis](#4.1). For details about output formatting, see [Instruction Formatting](#6.1).

## Opcode System

The Dalvik VM uses a register-based instruction set (unlike JVM's stack-based approach). Smali/Baksmali represents these instructions through a comprehensive opcode system defined in the `Opcode` enum.

```mermaid
classDiagram
    class Opcode {
        +int value
        +String name
        +ReferenceType referenceType
        +Format format
        +int flags
        +apiToValueMap: RangeMap
        +artVersionToValueMap: RangeMap
    }
    
    class Format {
        +int size
        +boolean isPayloadFormat
    }
    
    class ReferenceType {
        +NONE: int
        +STRING: int
        +TYPE: int
        +FIELD: int
        +METHOD: int
        +METHOD_PROTO: int
        +METHOD_HANDLE: int
        +CALL_SITE: int
    }
    
    Opcode --> Format
    Opcode --> ReferenceType
```

Each opcode contains:
- **Value**: Numeric value of the opcode in the DEX file
- **Name**: Human-readable name (e.g., "move", "const-string")
- **Reference Type**: Type of reference it uses (if any)
- **Format**: Instruction format defining its structure
- **Flags**: Bit flags indicating behavior (can throw, sets register, etc.)
- **Version maps**: Mappings for different Android API levels and ART versions

For example, the `CONST_STRING` opcode is defined as:
```java
CONST_STRING(0x1a, "const-string", ReferenceType.STRING, Format.Format21c, 
    Opcode.CAN_THROW | Opcode.CAN_CONTINUE | Opcode.SETS_REGISTER)
```

Sources: [dexlib2/src/main/java/org/jf/dexlib2/Opcode.java:42-262]()

## Instruction Formats

Dalvik instructions are encoded in various formats depending on their operand types and counts. Each format defines the structure and size of an instruction.

### Format Naming Convention

The format naming follows a pattern:
- First digit: Number of 16-bit code units (size)
- Second character: Instruction type or operand format
- Additional characters: Specific variant information

### Common Formats

| Format | Size (units) | Description | Example Opcodes |
|--------|--------------|-------------|-----------------|
| 10x    | 1            | No operands | nop, return-void |
| 11x    | 1            | Single 8-bit register | move-result, return |
| 12x    | 1            | Two 4-bit registers | move, add-int/2addr |
| 21c    | 2            | 8-bit register, 16-bit constant pool index | const-string, sget |
| 23x    | 2            | Three 8-bit registers | add-int, div-float |
| 35c    | 3            | Up to 5 registers and a reference | invoke-virtual |
| 3rc    | 3            | Range of registers and a reference | invoke-virtual/range |

### Special Payload Formats

Three specialized formats handle larger data structures:

- **PackedSwitchPayload**: For dense, sequential case keys
- **SparseSwitchPayload**: For sparse, non-sequential case keys
- **ArrayPayload**: For array initialization data

Sources: [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/instruction/DexBackedInstruction.java:76-156](), [dexlib2/src/main/java/org/jf/dexlib2/immutable/instruction/ImmutableInstruction.java:58-136]()

## Instruction Representation

The system uses a dual hierarchy of interfaces and implementations to represent instructions:

```mermaid
classDiagram
    class Instruction {
        +getOpcode(): Opcode
        +getCodeUnits(): int
    }
    
    class DexBackedInstruction {
        +DexBackedDexFile dexFile
        +Opcode opcode
        +int instructionStart
        +readFrom(dexFile, reader): Instruction
    }
    
    class ImmutableInstruction {
        +Opcode opcode
        +of(instruction): ImmutableInstruction
        +getFormat(): Format
    }
    
    class FormatSpecificInstruction {
        +getRegisterA(): int
        +getReference(): Reference
        +getNarrowLiteral(): int
        +etc...
    }
    
    Instruction <|-- DexBackedInstruction
    Instruction <|-- ImmutableInstruction
    Instruction <|-- FormatSpecificInstruction
    DexBackedInstruction <|-- DexBackedInstruction10x
    DexBackedInstruction <|-- DexBackedInstruction12x
    DexBackedInstruction <|-- DexBackedInstructionOthers
    ImmutableInstruction <|-- ImmutableInstruction10x
    ImmutableInstruction <|-- ImmutableInstruction12x
    ImmutableInstruction <|-- ImmutableInstructionOthers
```

### Two Implementation Types

1. **DexBackedInstruction**: Used when reading instructions from DEX files
   - Lazily evaluates values directly from the DEX buffer
   - Minimizes memory footprint

2. **ImmutableInstruction**: Used for analysis and writing
   - Stores all data in memory
   - Provides immutability guarantees for safety

### Reading Instructions

Instructions are read from DEX files using a factory method:

```java
public static Instruction readFrom(DexBackedDexFile dexFile, DexReader reader) {
    int opcodeValue = reader.peekUbyte();
    
    if (opcodeValue == 0) {
        opcodeValue = reader.peekUshort(); // For extended opcodes
    }
    
    Opcode opcode = dexFile.getOpcodes().getOpcodeByValue(opcodeValue);
    
    Instruction instruction = buildInstruction(dexFile, opcode, ...);
    reader.moveRelative(instruction.getCodeUnits()*2);
    return instruction;
}
```

Sources: [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/instruction/DexBackedInstruction.java:59-74]()

## Instruction Validation

The `Preconditions` class validates instruction operands to ensure correctness according to VM specifications.

### Register Validation

Registers are validated based on the format's requirements:
- **Nibble registers** (0-15): For formats using 4 bits for registers
- **Byte registers** (0-255): For formats using 8 bits for registers
- **Short registers** (0-65535): For formats using 16 bits for registers

```java
public static int checkNibbleRegister(int register) {
    if ((register & 0xFFFFFFF0) != 0) {
        throw new IllegalArgumentException(
                String.format("Invalid register: v%d. Must be between v0 and v15, inclusive.", register));
    }
    return register;
}
```

### Literal and Reference Validation

The system also validates:
- **Literal values**: Ensuring they fit within allowed ranges
- **Code offsets**: For branch instructions
- **Reference types**: Matching the opcode's expected reference type
- **Array data**: Element width and value ranges
- **Switch keys**: Ensuring proper ordering for packed switches

Sources: [dexlib2/src/main/java/org/jf/dexlib2/util/Preconditions.java:52-278]()

## Code Item Structure

Instructions in a method are stored in the code_item structure in the DEX file:

```mermaid
graph TD
    subgraph "code_item"
        A["registers_size (2 bytes)"]
        B["ins_size (2 bytes)"]
        C["outs_size (2 bytes)"]
        D["tries_size (2 bytes)"]
        E["debug_info_offset (4 bytes)"]
        F["insns_size (4 bytes)"]
        G["insns (variable size)"]
        H["padding (0-2 bytes, if needed)"]
        I["tries (if tries_size > 0)"]
        J["handlers (if tries_size > 0)"]
        
        A --> B --> C --> D --> E --> F --> G
        G --> H --> I --> J
    end
```

The structure includes:
- **registers_size**: Total registers used
- **ins_size**: Number of parameter registers
- **outs_size**: Maximum registers for method calls
- **insns**: The actual instruction array
- **tries/handlers**: Exception handling information

Sources: [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/CodeItem.java:57-63]()

## Version Mapping System

Smali/Baksmali supports different instruction sets across Android API levels through a version mapping system:

```mermaid
graph TD
    A["API Level"] -->|mapApiToArtVersion| B["ART Version"]
    B -->|mapArtVersionToApi| A
    A -->|mapApiToDexVersion| C["DEX Version"]
    C -->|mapDexVersionToApi| A
```

This mapping allows the system to:
- Determine valid opcodes for specific Android versions
- Properly read/write DEX files targeting different versions
- Handle ART-specific opcodes and extensions

Sources: [dexlib2/src/main/java/org/jf/dexlib2/VersionMap.java:37-123](), [dexlib2/src/main/java/org/jf/dexlib2/Opcodes.java:57-156]()

## Special Instruction Types

### Switch Instructions

Switch statements are implemented as:
1. A branch instruction (`packed-switch` or `sparse-switch`) pointing to a payload
2. A payload instruction containing the case keys and branch targets

```
sparse-switch v0, :switch_data
...
:switch_data
.sparse-switch
  0xa -> :case_a
  0xd -> :case_d
  0xf -> :case_f
.end sparse-switch
```

### Array Data Instructions

Array initialization uses:
1. A `fill-array-data` instruction pointing to a payload
2. An `array-payload` instruction containing the element width and values

### Invoke Instructions

Method invocation has multiple variants:
- **invoke-virtual**: For virtual method calls
- **invoke-direct**: For direct method calls (constructors, private)
- **invoke-static**: For static methods
- **invoke-interface**: For interface methods
- **Range variants**: When using contiguous register ranges

Sources: [dexlib2/src/main/java/org/jf/dexlib2/immutable/instruction/ImmutableArrayPayload.java:51-80](), [dexlib2/src/main/java/org/jf/dexlib2/immutable/instruction/ImmutablePackedSwitchPayload.java:51-74](), [dexlib2/src/main/java/org/jf/dexlib2/immutable/instruction/ImmutableSparseSwitchPayload.java:51-74]()

## Writing Instructions

Writing instructions is handled by the `InstructionWriter` class, which:
1. Determines the opcode value for the target API level
2. Writes the instruction in its specified format
3. Handles references by converting them to indices in the appropriate sections
4. Provides special handling for payload instructions

```java
public void write(Instruction21c instruction) {
    try {
        writer.write(getOpcodeValue(instruction.getOpcode()));
        writer.write(instruction.getRegisterA());
        writer.writeUshort(getReferenceIndex(instruction));
    } catch (IOException ex) {
        throw new RuntimeException(ex);
    }
}
```

Sources: [dexlib2/src/main/java/org/jf/dexlib2/writer/InstructionWriter.java:179-187]()

## Reference Resolution

Instructions that refer to strings, types, fields, or methods have their references resolved through a reference system:

```mermaid
graph TD
    A["ReferenceInstruction"] --> B["getReferenceType()"]
    A --> C["getReference()"]
    
    B --> D["ReferenceType (enum)"]
    C --> E["Reference (interface)"]
    
    E --> F["StringReference"]
    E --> G["TypeReference"]
    E --> H["FieldReference"]
    E --> I["MethodReference"]
    E --> J["MethodProtoReference"]
    E --> K["MethodHandleReference"]
    E --> L["CallSiteReference"]
    
    M["DexBackedReference.makeReference()"] --> E
```

This system allows instructions to reference different kinds of items from the DEX file's constant pools.

Sources: [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/reference/DexBackedReference.java:42-61]()

## Conclusion

The instruction set and analysis components form the foundation of Smali/Baksmali's ability to work with Dalvik bytecode. The system provides comprehensive support for:

- All Dalvik VM instructions across Android versions
- Multiple instruction formats and their encodings
- Reading instructions from DEX files
- Writing instructions back to DEX files
- Validating instruction operands and structures
- Special instruction payloads for arrays and switches

These components are essential for accurately disassembling, analyzing, and reassembling Android applications.

---


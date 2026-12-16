<!-- source: DeepWiki mcp.deepwiki.com · repo JesusFreke/smali · page 3 DEX File Structure · fetched 2026-11-16 -->

# DEX File Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedAnnotation.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedAnnotation.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedAnnotationElement.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedAnnotationElement.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedCatchAllExceptionHandler.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedCatchAllExceptionHandler.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedClassDef.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedClassDef.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedDexFile.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedDexFile.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedExceptionHandler.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedExceptionHandler.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedField.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedField.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedMethod.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedMethod.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedMethodImplementation.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedMethodImplementation.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedOdexFile.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedOdexFile.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedTryBlock.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedTryBlock.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBuffer.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBuffer.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexReader.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexReader.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/ClassDataItem.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/ClassDataItem.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/ClassDefItem.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/ClassDefItem.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/FieldIdItem.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/FieldIdItem.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/HeaderItem.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/HeaderItem.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/MethodIdItem.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/MethodIdItem.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/ProtoIdItem.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/ProtoIdItem.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/SectionAnnotator.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/SectionAnnotator.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/StringIdItem.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/StringIdItem.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/TypeIdItem.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/TypeIdItem.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/TypeListItem.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/TypeListItem.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/util/DexAnnotator.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/util/DexAnnotator.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/util/AnnotationsDirectory.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/util/AnnotationsDirectory.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/util/DebugInfo.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/util/DebugInfo.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/util/VariableSizeList.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/util/VariableSizeList.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/util/VariableSizeLookaheadIterator.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/util/VariableSizeLookaheadIterator.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/value/DexBackedAnnotationEncodedValue.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/value/DexBackedAnnotationEncodedValue.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/value/DexBackedArrayEncodedValue.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/value/DexBackedArrayEncodedValue.java)
- [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/value/DexBackedEncodedValue.java](dexlib2/src/main/java/org/jf/dexlib2/dexbacked/value/DexBackedEncodedValue.java)
- [dexlib2/src/main/java/org/jf/dexlib2/util/AnnotatedBytes.java](dexlib2/src/main/java/org/jf/dexlib2/util/AnnotatedBytes.java)
- [dexlib2/src/test/java/org/jf/dexlib2/dexbacked/BaseDexBufferTest.java](dexlib2/src/test/java/org/jf/dexlib2/dexbacked/BaseDexBufferTest.java)
- [dexlib2/src/test/java/org/jf/dexlib2/dexbacked/BaseDexReaderTest.java](dexlib2/src/test/java/org/jf/dexlib2/dexbacked/BaseDexReaderTest.java)

</details>



This document describes the structure of DEX (Dalvik Executable) files, which are used by Android to store compiled application code. It explains the binary format and how the dexlib2 library represents and processes DEX files. For information about reading DEX files in the library, see [Reading DEX Files](#3.1), and for information about writing DEX files, see [Writing DEX Files](#3.2).

## What is a DEX File?

A DEX file is a platform-specific compiled code format used by the Android runtime. It contains compiled classes, methods, fields, and other application resources in a highly optimized format. Unlike Java JAR files which contain multiple class files, a DEX file consolidates all classes into a single file with shared data structures to reduce redundancy.

## DEX File Header

Every DEX file begins with a fixed-size header (112 bytes) containing metadata and offsets to various sections within the file.

```mermaid
classDiagram
    class HeaderItem {
        +ITEM_SIZE: 0x70 (112 bytes)
        +MAGIC_VALUE: "dex\n035\0" (DEX version)
        +CHECKSUM_OFFSET: 8 (Adler32 checksum)
        +SIGNATURE_OFFSET: 12 (SHA-1 hash)
        +FILE_SIZE_OFFSET: 32
        +HEADER_SIZE_OFFSET: 36
        +ENDIAN_TAG_OFFSET: 40
        +STRING_COUNT_OFFSET: 56
        +STRING_START_OFFSET: 60
        +TYPE_COUNT_OFFSET: 64
        +TYPE_START_OFFSET: 68
        +PROTO_COUNT_OFFSET: 72
        +PROTO_START_OFFSET: 76
        +FIELD_COUNT_OFFSET: 80
        +FIELD_START_OFFSET: 84
        +METHOD_COUNT_OFFSET: 88
        +METHOD_START_OFFSET: 92
        +CLASS_COUNT_OFFSET: 96
        +CLASS_START_OFFSET: 100
        +DATA_SIZE_OFFSET: 104
        +DATA_START_OFFSET: 108
    }
```

Sources: [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/HeaderItem.java:32-321]()

### Header Fields

The header includes:

| Field | Size | Description |
|-------|------|-------------|
| Magic | 8 bytes | Identifies the file as a DEX file and specifies the version (e.g., "dex\n035\0") |
| Checksum | 4 bytes | Adler32 checksum of the file (excluding magic and checksum) |
| Signature | 20 bytes | SHA-1 hash of the file (excluding magic, checksum, and signature) |
| File Size | 4 bytes | Total size of the DEX file in bytes |
| Header Size | 4 bytes | Size of the header (112 bytes) |
| Endian Tag | 4 bytes | Indicates byte order (0x12345678 for little-endian, 0x78563412 for big-endian) |
| Map Offset | 4 bytes | Offset to the map section |
| String IDs | 8 bytes | Count and offset of string identifiers |
| Type IDs | 8 bytes | Count and offset of type identifiers |
| Proto IDs | 8 bytes | Count and offset of prototype identifiers |
| Field IDs | 8 bytes | Count and offset of field identifiers |
| Method IDs | 8 bytes | Count and offset of method identifiers |
| Class Defs | 8 bytes | Count and offset of class definitions |
| Data | 8 bytes | Size and offset of data section |

Sources: [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/HeaderItem.java:46-108]()

## DEX File Sections

A DEX file consists of several interconnected sections, each serving a specific purpose.

```mermaid
graph TD
    subgraph "Header"
        header["Header (112 bytes)"]
    end
    
    subgraph "ID Sections"
        string_ids["String IDs"]
        type_ids["Type IDs"]
        proto_ids["Proto IDs"]
        field_ids["Field IDs"]
        method_ids["Method IDs"]
        class_defs["Class Definitions"]
    end
    
    subgraph "Data Sections"
        string_data["String Data"]
        type_lists["Type Lists"]
        class_data["Class Data"]
        code_items["Code Items"]
        debug_info["Debug Info"]
        annotations["Annotations"]
        encoded_arrays["Encoded Arrays"]
    end
    
    header --> string_ids
    header --> type_ids
    header --> proto_ids
    header --> field_ids
    header --> method_ids
    header --> class_defs
    
    string_ids --> string_data
    type_ids --> string_data
    proto_ids --> type_ids
    proto_ids --> type_lists
    field_ids --> type_ids
    field_ids --> string_ids
    method_ids --> type_ids
    method_ids --> proto_ids
    method_ids --> string_ids
    
    class_defs --> type_ids
    class_defs --> class_data
    class_defs --> annotations
    class_defs --> encoded_arrays
    
    class_data --> code_items
    code_items --> debug_info
```

Sources: [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedDexFile.java:56-74](), [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/DexAnnotator.java:51-84]()

### String Section

The string section contains all strings used in the DEX file, including class names, method names, field names, type descriptors, and string literals.

It consists of two parts:
1. **String IDs**: An array of offsets pointing to string data items
2. **String Data**: Each string is stored as a MUTF-8 (Modified UTF-8) encoded string with its length

```mermaid
classDiagram
    class StringIdItem {
        +ITEM_SIZE: 4
        -string_data_off: uint
    }
    
    class StringDataItem {
        -utf16_size: uleb128
        -data: ubyte[] (MUTF-8 encoded)
    }
    
    StringIdItem --> StringDataItem: points to
```

Sources: [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedDexFile.java:308-344](), [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/StringIdItem.java:32-102]()

### Type Section

The type section maps type descriptors to their string representations. Each type ID is a 4-byte index into the string section.

```mermaid
classDiagram
    class TypeIdItem {
        +ITEM_SIZE: 4
        -descriptor_idx: uint (index into string IDs)
    }
    
    TypeIdItem --> StringIdItem: references
```

Sources: [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedDexFile.java:346-380](), [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/TypeIdItem.java:32-77]()

### Field Section

The field section contains information about all fields defined in the DEX file. Each field ID item is 8 bytes and includes:

```mermaid
classDiagram
    class FieldIdItem {
        +ITEM_SIZE: 8
        +CLASS_OFFSET: 0
        +TYPE_OFFSET: 2
        +NAME_OFFSET: 4
        -class_idx: ushort (index into type IDs)
        -type_idx: ushort (index into type IDs)
        -name_idx: uint (index into string IDs)
    }
    
    FieldIdItem --> TypeIdItem: class_idx
    FieldIdItem --> TypeIdItem: type_idx
    FieldIdItem --> StringIdItem: name_idx
```

Sources: [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedDexFile.java:382-406](), [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/FieldIdItem.java:32-108]()

### Method Section

The method section contains information about all methods defined in the DEX file. Each method ID item is 8 bytes and includes:

```mermaid
classDiagram
    class MethodIdItem {
        +ITEM_SIZE: 8
        +CLASS_OFFSET: 0
        +PROTO_OFFSET: 2
        +NAME_OFFSET: 4
        -class_idx: ushort (index into type IDs)
        -proto_idx: ushort (index into proto IDs)
        -name_idx: uint (index into string IDs)
    }
    
    MethodIdItem --> TypeIdItem: class_idx
    MethodIdItem --> ProtoIdItem: proto_idx
    MethodIdItem --> StringIdItem: name_idx
```

Sources: [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedDexFile.java:408-432](), [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/MethodIdItem.java:32-147]()

### Proto Section

The proto section describes method prototypes, containing return types and parameter types. Each proto ID item is 12 bytes:

```mermaid
classDiagram
    class ProtoIdItem {
        +ITEM_SIZE: 12
        +SHORTY_OFFSET: 0
        +RETURN_TYPE_OFFSET: 4
        +PARAMETERS_OFFSET: 8
        -shorty_idx: uint (index into string IDs)
        -return_type_idx: uint (index into type IDs)
        -parameters_off: uint (offset to type_list)
    }
    
    class TypeListItem {
        -size: uint
        -list: ushort[] (indices into type IDs)
    }
    
    ProtoIdItem --> StringIdItem: shorty_idx
    ProtoIdItem --> TypeIdItem: return_type_idx
    ProtoIdItem --> TypeListItem: parameters_off
```

Sources: [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedDexFile.java:434-459]()

### Class Definition Section

The class definition section contains information about all classes in the DEX file. Each class definition is 32 bytes:

```mermaid
classDiagram
    class ClassDefItem {
        +ITEM_SIZE: 32
        +CLASS_OFFSET: 0
        +ACCESS_FLAGS_OFFSET: 4
        +SUPERCLASS_OFFSET: 8
        +INTERFACES_OFFSET: 12
        +SOURCE_FILE_OFFSET: 16
        +ANNOTATIONS_OFFSET: 20
        +CLASS_DATA_OFFSET: 24
        +STATIC_VALUES_OFFSET: 28
        -class_idx: uint (index into type IDs)
        -access_flags: uint
        -superclass_idx: uint (index into type IDs)
        -interfaces_off: uint (offset to type_list)
        -source_file_idx: uint (index into string IDs)
        -annotations_off: uint (offset to annotations_directory_item)
        -class_data_off: uint (offset to class_data_item)
        -static_values_off: uint (offset to encoded_array_item)
    }
    
    ClassDefItem --> TypeIdItem: class_idx
    ClassDefItem --> TypeIdItem: superclass_idx
    ClassDefItem --> TypeListItem: interfaces_off
    ClassDefItem --> StringIdItem: source_file_idx
    ClassDefItem --> AnnotationsDirectory: annotations_off
    ClassDefItem --> ClassDataItem: class_data_off
    ClassDefItem --> EncodedArrayItem: static_values_off
```

Sources: [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedDexFile.java:461-486](), [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/ClassDefItem.java:32-140]()

### Class Data Section

Class data items contain the actual definitions of fields and methods for a class. The structure is encoded using variable-length quantities:

```mermaid
classDiagram
    class ClassDataItem {
        -static_fields_size: uleb128
        -instance_fields_size: uleb128
        -direct_methods_size: uleb128
        -virtual_methods_size: uleb128
        -static_fields: encoded_field[]
        -instance_fields: encoded_field[]
        -direct_methods: encoded_method[]
        -virtual_methods: encoded_method[]
    }
    
    class EncodedField {
        -field_idx_diff: uleb128
        -access_flags: uleb128
    }
    
    class EncodedMethod {
        -method_idx_diff: uleb128
        -access_flags: uleb128
        -code_off: uleb128
    }
    
    ClassDataItem --> EncodedField: contains
    ClassDataItem --> EncodedMethod: contains
    EncodedMethod --> CodeItem: code_off
```

Sources: [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedClassDef.java:32-663](), [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/raw/ClassDataItem.java:32-185]()

### Method Implementation (Code Item)

Method implementations contain the actual bytecode and other related information:

```mermaid
classDiagram
    class CodeItem {
        -registers_size: ushort
        -ins_size: ushort
        -outs_size: ushort
        -tries_size: ushort
        -debug_info_off: uint
        -insns_size: uint
        -insns: ushort[]
        -tries: try_item[] (optional)
        -handlers: encoded_catch_handler_list (optional)
    }
    
    class DebugInfoItem {
        -line_start: uleb128
        -parameters_size: uleb128
        -parameter_names: uleb128[]
        -debug_instructions: ubyte[]
    }
    
    class TryItem {
        -start_addr: uint
        -insn_count: ushort
        -handler_off: ushort
    }
    
    CodeItem --> DebugInfoItem: debug_info_off
    CodeItem --> TryItem: contains
```

Sources: [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedMethodImplementation.java:32-201](), [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/util/DebugInfo.java:32-306](), [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedTryBlock.java:32-97]()

## Special Data Formats

DEX files use several special data formats for efficient storage:

### LEB128 Encoding

LEB128 (Little Endian Base 128) is a variable-length encoding used for integers:

1. **ULEB128** (Unsigned LEB128): Used for non-negative integers
2. **SLEB128** (Signed LEB128): Used for signed integers

LEB128 encoding uses one or more bytes, where the high bit of each byte indicates whether more bytes follow.

Sources: [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexReader.java:117-165](), [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexReader.java:86-116]()

### Encoded Values

Encoded values provide a compact representation of constants:

```mermaid
classDiagram
    class EncodedValue {
        -value_type: ubyte (lower 5 bits)
        -value_arg: ubyte (upper 3 bits)
        -value: varying size based on value_arg
    }
    
    EncodedValue <|-- EncodedByte
    EncodedValue <|-- EncodedShort
    EncodedValue <|-- EncodedChar
    EncodedValue <|-- EncodedInt
    EncodedValue <|-- EncodedLong
    EncodedValue <|-- EncodedFloat
    EncodedValue <|-- EncodedDouble
    EncodedValue <|-- EncodedString
    EncodedValue <|-- EncodedType
    EncodedValue <|-- EncodedField
    EncodedValue <|-- EncodedMethod
    EncodedValue <|-- EncodedEnum
    EncodedValue <|-- EncodedArray
    EncodedValue <|-- EncodedAnnotation
    EncodedValue <|-- EncodedNull
    EncodedValue <|-- EncodedBoolean
```

Sources: [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/value/DexBackedEncodedValue.java:32-164]()

## In-Memory Representation

In the dexlib2 library, a DEX file is represented by the `DexBackedDexFile` class, which provides access to all sections:

```mermaid
classDiagram
    class DexBackedDexFile {
        +dexBuffer: DexBuffer
        +dataBuffer: DexBuffer
        +opcodes: Opcodes
        +stringCount: int
        +typeCount: int
        +protoCount: int
        +fieldCount: int
        +methodCount: int
        +classCount: int
        +getClasses(): Set~DexBackedClassDef~
        +getStringSection(): OptionalIndexedSection~String~
        +getTypeSection(): OptionalIndexedSection~String~
        +getFieldSection(): IndexedSection~DexBackedFieldReference~
        +getMethodSection(): IndexedSection~DexBackedMethodReference~
        +getProtoSection(): IndexedSection~DexBackedMethodProtoReference~
        +getClassSection(): IndexedSection~DexBackedClassDef~
    }
    
    class DexBackedClassDef {
        +dexFile: DexBackedDexFile
        +accessFlags: int
        +getType(): String
        +getSuperclass(): String
        +getInterfaces(): List~String~
        +getAnnotations(): Set~DexBackedAnnotation~
        +getStaticFields(): Iterable~DexBackedField~
        +getInstanceFields(): Iterable~DexBackedField~
        +getDirectMethods(): Iterable~DexBackedMethod~
        +getVirtualMethods(): Iterable~DexBackedMethod~
    }
    
    class DexBackedMethod {
        +dexFile: DexBackedDexFile
        +classDef: DexBackedClassDef
        +accessFlags: int
        +codeOffset: int
        +methodIndex: int
        +getName(): String
        +getReturnType(): String
        +getParameters(): List~MethodParameter~
        +getImplementation(): DexBackedMethodImplementation
    }
    
    class DexBackedField {
        +dexFile: DexBackedDexFile
        +classDef: ClassDef
        +accessFlags: int
        +initialValue: EncodedValue
        +getName(): String
        +getType(): String
    }
    
    class DexBackedMethodImplementation {
        +dexFile: DexBackedDexFile
        +method: DexBackedMethod
        +getRegisterCount(): int
        +getInstructions(): Iterable~Instruction~
        +getTryBlocks(): List~DexBackedTryBlock~
        +getDebugItems(): Iterable~DebugItem~
    }
    
    DexBackedDexFile --> DexBackedClassDef: contains
    DexBackedClassDef --> DexBackedMethod: contains
    DexBackedClassDef --> DexBackedField: contains
    DexBackedMethod --> DexBackedMethodImplementation: has
```

Sources: [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedDexFile.java:55-588](), [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedClassDef.java:59-663](), [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedMethod.java:57-281](), [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexMethodImplementation.java:52-201]()

## Variant DEX Formats

### ODEX Files

ODEX (Optimized DEX) files are pre-processed DEX files with additional optimizations for specific device configurations. They include an ODEX header before the standard DEX header:

```mermaid
classDiagram
    class OdexHeader {
        +magic: ubyte[8]
        +dex_offset: uint
        +dex_length: uint
        +deps_offset: uint
        +deps_length: uint
        +opt_offset: uint
        +opt_length: uint
        +flags: uint
        +checksum: uint
    }
    
    OdexHeader --> DexBackedDexFile: contains
```

Sources: [dexlib2/src/main/java/org/jf/dexlib2/dexbacked/DexBackedOdexFile.java:32-121]()

## Summary

The DEX file format is a highly optimized container for compiled Android applications. It uses a structured layout with interconnected sections to efficiently represent classes, methods, fields, and other program elements. The dexlib2 library provides a comprehensive API for reading and manipulating DEX files through a hierarchy of classes that mirror the DEX file structure.

---


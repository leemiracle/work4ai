<!-- source: DeepWiki mcp.deepwiki.com · repo gtker/wow_messages · page 5 Data Structures · fetched 2026-11-16 -->

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [intermediate_representation_schema.json](intermediate_representation_schema.json)
- [wow_message_parser/src/doc_printer/container.rs](wow_message_parser/src/doc_printer/container.rs)
- [wow_message_parser/src/doc_printer/update_mask.rs](wow_message_parser/src/doc_printer/update_mask.rs)
- [wow_message_parser/src/ir_printer/container.rs](wow_message_parser/src/ir_printer/container.rs)
- [wow_message_parser/src/ir_printer/definer.rs](wow_message_parser/src/ir_printer/definer.rs)
- [wow_message_parser/src/ir_printer/mod.rs](wow_message_parser/src/ir_printer/mod.rs)
- [wow_message_parser/src/ir_printer/update_mask.rs](wow_message_parser/src/ir_printer/update_mask.rs)
- [wow_message_parser/src/parser/types/container.rs](wow_message_parser/src/parser/types/container.rs)
- [wow_message_parser/src/parser/types/if_statement.rs](wow_message_parser/src/parser/types/if_statement.rs)
- [wow_message_parser/src/parser/types/objects/conversion/container.rs](wow_message_parser/src/parser/types/objects/conversion/container.rs)
- [wow_message_parser/src/parser/types/objects/conversion/mod.rs](wow_message_parser/src/parser/types/objects/conversion/mod.rs)
- [wow_message_parser/src/parser/types/objects/mod.rs](wow_message_parser/src/parser/types/objects/mod.rs)
- [wow_message_parser/src/parser/types/optional.rs](wow_message_parser/src/parser/types/optional.rs)
- [wow_message_parser/src/parser/types/parsed/mod.rs](wow_message_parser/src/parser/types/parsed/mod.rs)
- [wow_message_parser/src/parser/types/parsed/parsed_container.rs](wow_message_parser/src/parser/types/parsed/parsed_container.rs)
- [wow_message_parser/src/parser/types/parsed/parsed_if_statement.rs](wow_message_parser/src/parser/types/parsed/parsed_if_statement.rs)
- [wow_message_parser/src/parser/types/parsed/parsed_optional.rs](wow_message_parser/src/parser/types/parsed/parsed_optional.rs)
- [wow_message_parser/src/parser/types/parsed/parsed_struct_member.rs](wow_message_parser/src/parser/types/parsed/parsed_struct_member.rs)
- [wow_message_parser/src/parser/types/parsed/parsed_ty.rs](wow_message_parser/src/parser/types/parsed/parsed_ty.rs)
- [wow_message_parser/src/parser/types/sizes.rs](wow_message_parser/src/parser/types/sizes.rs)
- [wow_message_parser/src/parser/types/struct_member.rs](wow_message_parser/src/parser/types/struct_member.rs)
- [wow_message_parser/src/parser/types/ty.rs](wow_message_parser/src/parser/types/ty.rs)
- [wow_message_parser/src/rust_printer/structs/print_common_impls/mod.rs](wow_message_parser/src/rust_printer/structs/print_common_impls/mod.rs)
- [wow_message_parser/src/rust_printer/structs/print_common_impls/print_read.rs](wow_message_parser/src/rust_printer/structs/print_common_impls/print_read.rs)
- [wow_message_parser/src/rust_printer/structs/print_common_impls/print_write.rs](wow_message_parser/src/rust_printer/structs/print_common_impls/print_write.rs)
- [wow_message_parser/src/rust_printer/update_mask/mod.rs](wow_message_parser/src/rust_printer/update_mask/mod.rs)
- [wow_message_parser/src/rust_printer/update_mask/tbc_fields.rs](wow_message_parser/src/rust_printer/update_mask/tbc_fields.rs)
- [wow_message_parser/src/rust_printer/update_mask/vanilla_fields.rs](wow_message_parser/src/rust_printer/update_mask/vanilla_fields.rs)
- [wow_message_parser/src/rust_printer/update_mask/wrath_fields.rs](wow_message_parser/src/rust_printer/update_mask/wrath_fields.rs)
- [wow_message_parser/src/wireshark_printer/mod.rs](wow_message_parser/src/wireshark_printer/mod.rs)
- [wow_message_parser/src/wireshark_printer/printer.rs](wow_message_parser/src/wireshark_printer/printer.rs)
- [wow_message_parser/src/wireshark_printer/types.rs](wow_message_parser/src/wireshark_printer/types.rs)
- [wow_message_parser/src/wowm_printer/mod.rs](wow_message_parser/src/wowm_printer/mod.rs)
- [wow_world_messages/src/helper/tbc/update_mask/impls.rs](wow_world_messages/src/helper/tbc/update_mask/impls.rs)
- [wow_world_messages/src/helper/tbc/update_mask/indices.rs](wow_world_messages/src/helper/tbc/update_mask/indices.rs)
- [wow_world_messages/src/helper/tbc/update_mask/mod.rs](wow_world_messages/src/helper/tbc/update_mask/mod.rs)
- [wow_world_messages/src/helper/update_mask_common/inners.rs](wow_world_messages/src/helper/update_mask_common/inners.rs)
- [wow_world_messages/src/helper/update_mask_common/mod.rs](wow_world_messages/src/helper/update_mask_common/mod.rs)
- [wow_world_messages/src/helper/vanilla/update_mask/impls.rs](wow_world_messages/src/helper/vanilla/update_mask/impls.rs)
- [wow_world_messages/src/helper/vanilla/update_mask/indices.rs](wow_world_messages/src/helper/vanilla/update_mask/indices.rs)
- [wow_world_messages/src/helper/vanilla/update_mask/mod.rs](wow_world_messages/src/helper/vanilla/update_mask/mod.rs)
- [wow_world_messages/src/helper/wrath/update_mask/impls.rs](wow_world_messages/src/helper/wrath/update_mask/impls.rs)
- [wow_world_messages/src/helper/wrath/update_mask/indices.rs](wow_world_messages/src/helper/wrath/update_mask/indices.rs)
- [wow_world_messages/src/helper/wrath/update_mask/mod.rs](wow_world_messages/src/helper/wrath/update_mask/mod.rs)

</details>



This page provides an overview of the core data structures used in the wow_messages codebase. These structures are fundamental to how World of Warcraft network messages are represented, parsed, and handled throughout the system.

For more specific details on containers and messages, see [Containers and Messages](#5.1). For details about the update mask system, see [Update Masks](#5.2). For information about enumeration types and bit flags, see [Enums and Flags](#5.3).

## Core Data Structure Relationships

The wow_messages codebase is organized around several key data structures that work together to represent, parse, and generate code for World of Warcraft network messages.

```mermaid
classDiagram
    class Container {
        +name: String
        +object_type: ContainerType
        +members: Vec~StructMember~
        +tags: ObjectTags
        +sizes: Sizes
        +rust_object: RustObject
    }
    
    class Type {
        <<enumeration>>
        +Integer
        +Bool
        +FloatingPoint
        +CString
        +String
        +Array
        +Enum
        +Flag
        +Struct
        +UpdateMask
        +PackedGuid
        +Guid
        +...
    }
    
    class StructMember {
        <<enumeration>>
        +Definition
        +IfStatement
        +OptionalStatement
    }

    class StructMemberDefinition {
        +name: String
        +data_type: Type
        +constant_value: Option~ContainerValue~
        +used_as_size_in: Option~String~
    }
    
    class Definer {
        +name: String
        +definer_type: DefinerType
        +fields: Vec~DefinerField~
        +integer_type: IntegerType
    }

    class UpdateMask {
        +members: Vec~UpdateMaskMember~
    }
    
    Container --> "0..*" StructMember
    StructMember --|> StructMemberDefinition
    StructMemberDefinition --> Type
    Type --> Definer : refers to
    Type --> Container : can contain
    Type --> UpdateMask : specialized type
```

Sources: [wow_message_parser/src/parser/types/container.rs:51-829]()", "[wow_message_parser/src/parser/types/struct_member.rs:1-369]()", "[wow_message_parser/src/parser/types/ty.rs:10-578]()", "[wow_message_parser/src/ir_printer/container.rs:102-236]()"

## Container Structure

Containers are the fundamental building blocks in wow_messages. They represent message structures that can be parsed from or serialized to binary network packets.

```mermaid
classDiagram
    class Container {
        +name: String
        +object_type: ContainerType
        +sizes: Sizes
        +members: Vec~StructMember~
        +tags: ObjectTags
        +file_info: FileInfo
        +rust_object_view: RustObject
    }
    
    class ContainerType {
        <<enumeration>>
        +Struct
        +CLogin(u16)
        +SLogin(u16)
        +Msg(u16)
        +CMsg(u16)
        +SMsg(u16)
    }
    
    class StructMember {
        <<enumeration>>
    }
    
    class Definition {
        +name: String
        +ty: Type
        +value: Option~ContainerValue~
        +used_as_size_in: Option~String~
    }
    
    class IfStatement {
        +variable_name: String
        +equation: Equation
        +members: Vec~StructMember~
        +else_ifs: Vec~IfStatement~
    }
    
    class OptionalStatement {
        +name: String
        +members: Vec~StructMember~
    }
    
    Container --> ContainerType
    Container --> "0..*" StructMember
    StructMember --|> Definition
    StructMember --|> IfStatement
    StructMember --|> OptionalStatement
```

### Container Types

1. **Struct**: A basic data structure
2. **Message Types**:
   - **Client Login (CLogin)**: Messages sent from client to server during login
   - **Server Login (SLogin)**: Messages sent from server to client during login
   - **Generic Message (Msg)**: Messages that can be sent in either direction
   - **Client Message (CMsg)**: Messages sent from client to server during gameplay
   - **Server Message (SMsg)**: Messages sent from server to client during gameplay

Each message type (except for Struct) includes an opcode (u16) that identifies the message type on the network.

Sources: [wow_message_parser/src/parser/types/container.rs:27-47]()", "[wow_message_parser/src/parser/types/container.rs:86-109]()"

## Type System

The type system in wow_messages is extensive, supporting a wide range of data types to represent the various fields in WoW network messages.

```mermaid
classDiagram
    class Type {
        <<enumeration>>
    }
    
    class PrimitiveTypes {
        +Integer(IntegerType)
        +Bool(IntegerType)
        +FloatingPoint
        +DateTime
    }
    
    class StringTypes {
        +CString
        +SizedCString
        +String
    }
    
    class ComplexTypes {
        +Array(Array)
        +Enum{e: Definer, upcast: Option~IntegerType~}
        +Flag{e: Definer, upcast: Option~IntegerType~}
        +Struct{e: Container}
    }
    
    class GameSpecificTypes {
        +PackedGuid
        +Guid
        +NamedGuid
        +UpdateMask{max_size: i128}
        +AuraMask
        +MonsterMoveSplines
        +Gold
        +Level
        +Spell
        +Item
        +...others...
    }
    
    class Array {
        +inner_type: ArrayType
        +size: ArraySize
        +compressed: bool
    }
    
    class ArraySize {
        <<enumeration>>
        +Fixed(String)
        +Variable(String)
        +Endless
    }
    
    Type --|> PrimitiveTypes
    Type --|> StringTypes
    Type --|> ComplexTypes
    Type --|> GameSpecificTypes
    ComplexTypes --> Array
    Array --> ArraySize
```

### Built-in Types

* **Integer Types**: u8, u16, u32, u64, i8, i16, i32, i64, u48
* **Boolean**: Represented as integers of different sizes
* **Floating Point**: f32
* **String Types**: CString (null-terminated), SizedCString (length-prefixed), String (fixed length)
* **Date/Time**: Unix timestamp representation

### Complex Types

* **Arrays**: Fixed size, variable size (using another field for length), or endless
* **Enums**: Value sets with mutually exclusive options
* **Flags**: Bit flags where multiple values can be combined
* **Structs**: Nested container structures

### Game-Specific Types

* **Guid/PackedGuid**: Game object identifiers
* **UpdateMask**: Efficient representation of object updates
* **Special Types**: Gold, Level, Spell, Item, etc.

Sources: [wow_message_parser/src/parser/types/ty.rs:10-578]()", "[wow_message_parser/src/ir_printer/container.rs:426-553]()"

## Struct Members

Struct members define the fields within a container. There are three types of struct members:

### Definition

A basic field definition with a name and type. May include a constant value and can be referenced as a size field for variable-length arrays.

```
// Example Definition (in .wowm syntax)
u32 size;          // Basic field
u32 opcode = 0x01; // Field with constant value
```

### If Statement

Conditional logic that allows different fields to be present based on the value of another field. Supports enum matching and flag bit testing.

```
// Example If Statement (in .wowm syntax)
if (status == STATUS_ONLINE) {
    u32 player_guid;
    u8 level;
} else if (status == STATUS_OFFLINE) {
    u32 last_logout_time;
}
```

### Optional Statement

Fields that may or may not be present in the message, typically at the end of a message and detected by comparing the actual message size to the expected size without the optional fields.

```
// Example Optional Statement (in .wowm syntax)
optional extra {
    u32 achievement_id;
    u32 timestamp;
}
```

Sources: [wow_message_parser/src/parser/types/struct_member.rs:1-369]()", "[wow_message_parser/src/parser/types/if_statement.rs:1-270]()"

## Reading and Writing

Containers provide methods for reading from binary data and writing to binary format. These operations handle the complexities of different data types, conditional logic, and version differences.

```mermaid
flowchart LR
    subgraph "Binary Format"
        BinaryData["Network Packet Bytes"]
    end
    
    subgraph "Container Operations"
        Read["read() - Parse binary into structure"]
        Write["write_into_vec() - Serialize structure to binary"]
    end
    
    subgraph "Rust Objects"
        MessageStruct["Message struct instance"]
    end
    
    BinaryData -->|"Parsing"| Read
    Read -->|"Creates"| MessageStruct
    MessageStruct -->|"Serializes via"| Write
    Write -->|"Produces"| BinaryData
```

### Reading Process

1. **Field Parsing**: Each field is read according to its type
2. **Conditional Logic**: If statements are evaluated based on field values
3. **Size Handling**: Variable-sized arrays use referenced size fields
4. **Type Conversion**: Binary data is converted to appropriate Rust types
5. **Validation**: Constant values are checked, sizes are validated

### Writing Process

1. **Field Serialization**: Each field is written according to its type
2. **Conditional Logic**: Only fields matching if conditions are written
3. **Size Population**: Size fields are calculated and written
4. **Type Conversion**: Rust types are converted to appropriate binary representation

Sources: [wow_message_parser/src/rust_printer/structs/print_common_impls/print_read.rs:20-903]()", "[wow_message_parser/src/rust_printer/structs/print_common_impls/print_write.rs:12-511]()"

## Intermediate Representation

The system uses a JSON-based intermediate representation (IR) to standardize message definitions across different outputs. This allows the same message definition to be used for generating Rust code, documentation, and Wireshark dissectors.

```mermaid
flowchart TD
    subgraph "Source Definition"
        WOWM[".wowm Files"]
    end
    
    subgraph "Parsing & IR"
        Parser["Parser"]
        Objects["Objects (In-Memory)"]
        IR["intermediate_representation.json"]
    end
    
    subgraph "Code Generation"
        RustPrinter["Rust Code Generator"]
        DocPrinter["Documentation Generator"]
        WiresharkPrinter["Wireshark Dissector Generator"]
    end
    
    subgraph "Output"
        RustCode["Rust Libraries"]
        Docs["Documentation"]
        Wireshark["Wireshark Dissectors"]
    end
    
    WOWM --> Parser
    Parser --> Objects
    Objects --> IR
    IR --> RustPrinter
    IR --> DocPrinter
    IR --> WiresharkPrinter
    RustPrinter --> RustCode
    DocPrinter --> Docs
    WiresharkPrinter --> Wireshark
```

The IR includes detailed information about:
- Container definitions
- Member fields and types
- Conditional logic
- Type definitions (enums, flags)
- Metadata like tags and versioning information

Sources: [wow_message_parser/src/ir_printer/mod.rs:1-649]()", "[wow_message_parser/src/ir_printer/container.rs:1-829]()", "[intermediate_representation_schema.json:1-728]()"

## UpdateMask System

The UpdateMask system is a specialized mechanism in World of Warcraft for efficiently transmitting object state changes.

```mermaid
classDiagram
    class UpdateMask {
        +data: Vec~u8~
        +write_into_vec()
        +size()
    }
    
    class UpdateMaskObjectType {
        <<enumeration>>
        +Object
        +Item
        +Unit
        +Player
        +Container
        +GameObject
        +DynamicObject
        +Corpse
    }
    
    class UpdateMaskMember {
        +object_ty: UpdateMaskObjectType
        +offset: i32
        +size: i32
        +ty: UpdateMaskDataType
    }
    
    class UpdateMaskDataType {
        <<enumeration>>
        +Guid
        +Int
        +Float
        +TwoShort
        +Bytes
        +ArrayOfStruct
        +GuidArrayUsingEnum
    }
    
    UpdateMask --> "many" UpdateMaskMember
    UpdateMaskMember --> UpdateMaskObjectType
    UpdateMaskMember --> UpdateMaskDataType
```

### How UpdateMasks Work

1. **Field Tracking**: UpdateMasks track which fields of an object have changed
2. **Bit Flags**: A bit field indicates which values are included in the update
3. **Field Values**: Only changed fields are sent, reducing network traffic
4. **Object Hierarchy**: Different object types (Player, Unit, Item, etc.) have different fields
5. **Version Differences**: Field layouts vary across game versions (Vanilla, TBC, Wrath)

Each game version (Vanilla, TBC, Wrath) has a different set of predefined fields that can be updated, reflecting changes to the game's object model over time.

Sources: [wow_message_parser/src/rust_printer/update_mask/mod.rs:1-685]()", "[wow_world_messages/src/helper/vanilla/update_mask/mod.rs:1-85]()", "[wow_world_messages/src/helper/vanilla/update_mask/impls.rs:1-128000]()"

## Data Structure Processing

The following diagram shows how data structures flow through the system from definition to generated code:

```mermaid
flowchart LR
    WOWM[".wowm Files"] --> ParsedObjects["Parsed Objects"]
    ParsedObjects --> Objects["Internal Objects Model"]
    Objects --> IR["Intermediate Representation"]
    
    IR --> RustStructs["Rust Struct Definitions"]
    IR --> RustEnums["Rust Enum Definitions"]
    IR --> RustTraits["Rust Trait Implementations"]
    IR --> RustRead["Read Implementation"]
    IR --> RustWrite["Write Implementation"]
    IR --> Wireshark["Wireshark Dissector Code"]
    IR --> Documentation["HTML/Markdown Documentation"]
    
    subgraph "Source"
        WOWM
    end
    
    subgraph "Processing"
        ParsedObjects
        Objects
        IR
    end
    
    subgraph "Generated Output"
        RustStructs
        RustEnums
        RustTraits
        RustRead
        RustWrite
        Wireshark
        Documentation
    end
```

The system provides a complete pipeline from message definitions to generated code:

1. **Parsing**: WOWM files are parsed into an internal object model
2. **Validation**: Objects are validated for correctness and consistency
3. **IR Generation**: Objects are converted to a standardized intermediate representation
4. **Code Generation**: The IR is used to generate various outputs including Rust code, documentation, and Wireshark dissectors

Sources: [wow_message_parser/src/parser/types/objects/mod.rs:1-250]()", "[wow_message_parser/src/parser/types/objects/conversion/mod.rs:1-275]()", "[wow_message_parser/src/parser/types/objects/conversion/container.rs:1-476]()"

## Summary

The data structures in the wow_messages system form a comprehensive framework for defining, parsing, and generating code for World of Warcraft network messages. The key components include:

1. **Containers**: The fundamental structure for representing messages and data types
2. **Type System**: A rich set of types to represent various message fields
3. **Struct Members**: Field definitions, conditional logic, and optional fields
4. **UpdateMask**: A specialized system for efficiently transmitting object changes
5. **Intermediate Representation**: A standardized format for representing messages

These components work together to provide a robust system for handling WoW network messages across different game versions and with different output targets.

Sources: [wow_message_parser/src/ir_printer/container.rs:1-829]()", "[wow_message_parser/src/parser/types/container.rs:1-700]()", "[wow_message_parser/src/parser/types/ty.rs:1-200]()"

---


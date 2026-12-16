# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [examples/tbc_server/Cargo.toml](examples/tbc_server/Cargo.toml)
- [examples/tbc_server/src/auth.rs](examples/tbc_server/src/auth.rs)
- [examples/tbc_server/src/world.rs](examples/tbc_server/src/world.rs)
- [examples/vanilla_client/Cargo.toml](examples/vanilla_client/Cargo.toml)
- [examples/vanilla_client/src/auth.rs](examples/vanilla_client/src/auth.rs)
- [examples/vanilla_client/src/server.rs](examples/vanilla_client/src/server.rs)
- [examples/vanilla_server/Cargo.toml](examples/vanilla_server/Cargo.toml)
- [examples/vanilla_server/src/auth.rs](examples/vanilla_server/src/auth.rs)
- [examples/vanilla_server/src/world.rs](examples/vanilla_server/src/world.rs)
- [examples/wrath_server/Cargo.toml](examples/wrath_server/Cargo.toml)
- [examples/wrath_server/src/auth.rs](examples/wrath_server/src/auth.rs)
- [examples/wrath_server/src/world.rs](examples/wrath_server/src/world.rs)
- [intermediate_representation.json](intermediate_representation.json)
- [wow_items/CHANGELOG.md](wow_items/CHANGELOG.md)
- [wow_items/Cargo.toml](wow_items/Cargo.toml)
- [wow_items/src/lib.rs](wow_items/src/lib.rs)
- [wow_login_messages/CHANGELOG.md](wow_login_messages/CHANGELOG.md)
- [wow_login_messages/Cargo.toml](wow_login_messages/Cargo.toml)
- [wow_message_parser/Cargo.toml](wow_message_parser/Cargo.toml)
- [wow_message_parser/tests/wireshark/enums.txt](wow_message_parser/tests/wireshark/enums.txt)
- [wow_message_parser/tests/wireshark/imports.txt](wow_message_parser/tests/wireshark/imports.txt)
- [wow_message_parser/tests/wireshark/parser.txt](wow_message_parser/tests/wireshark/parser.txt)
- [wow_message_parser/tests/wireshark/register.txt](wow_message_parser/tests/wireshark/register.txt)
- [wow_message_parser/wowm/world/character_screen/cmsg_auth_session.wowm](wow_message_parser/wowm/world/character_screen/cmsg_auth_session.wowm)
- [wow_spells/CHANGELOG.md](wow_spells/CHANGELOG.md)
- [wow_spells/Cargo.toml](wow_spells/Cargo.toml)
- [wow_spells/src/lib.rs](wow_spells/src/lib.rs)
- [wow_world_base/CHANGELOG.md](wow_world_base/CHANGELOG.md)
- [wow_world_base/Cargo.toml](wow_world_base/Cargo.toml)
- [wow_world_base/src/lib.rs](wow_world_base/src/lib.rs)
- [wow_world_messages/CHANGELOG.md](wow_world_messages/CHANGELOG.md)
- [wow_world_messages/Cargo.toml](wow_world_messages/Cargo.toml)
- [wow_world_messages/src/manual/vanilla/aura_mask.rs](wow_world_messages/src/manual/vanilla/aura_mask.rs)
- [wow_world_messages/src/manual/wrath/enchant_mask.rs](wow_world_messages/src/manual/wrath/enchant_mask.rs)
- [wow_world_messages/src/manual/wrath/inspect_talent_gear_mask.rs](wow_world_messages/src/manual/wrath/inspect_talent_gear_mask.rs)
- [wow_world_messages/src/world/shared/mod.rs](wow_world_messages/src/world/shared/mod.rs)
- [wow_world_messages/src/world/tbc/mod.rs](wow_world_messages/src/world/tbc/mod.rs)
- [wow_world_messages/src/world/tbc/opcodes.rs](wow_world_messages/src/world/tbc/opcodes.rs)
- [wow_world_messages/src/world/vanilla/mod.rs](wow_world_messages/src/world/vanilla/mod.rs)
- [wow_world_messages/src/world/vanilla/opcodes.rs](wow_world_messages/src/world/vanilla/opcodes.rs)
- [wow_world_messages/src/world/wrath/mod.rs](wow_world_messages/src/world/wrath/mod.rs)
- [wow_world_messages/src/world/wrath/opcodes.rs](wow_world_messages/src/world/wrath/opcodes.rs)
- [wowm_language/src/SUMMARY.md](wowm_language/src/SUMMARY.md)
- [wowm_language/src/docs/cmsg_auth_session.md](wowm_language/src/docs/cmsg_auth_session.md)

</details>



The `wow_messages` repository is a comprehensive framework for parsing and code-generating World of Warcraft network protocol implementations. It provides a domain-specific language for defining message structures, parsers for processing these definitions, and generators that output type-safe Rust libraries for handling WoW network communications across multiple game versions.

## Purpose and Scope

This system enables developers to:

1. Define WoW network protocols using a domain-specific language (`.wowm` files)
2. Generate strongly-typed Rust code for handling these protocols
3. Support multiple WoW versions (Vanilla, The Burning Crusade, Wrath of the Lich King)
4. Ensure type safety and correct message handling
5. Generate documentation and Wireshark dissectors for protocol analysis

For detailed information about the message definition language itself, see [WOWM Language Specification](#2.1).

## System Architecture

```mermaid
graph TD
    subgraph "Message Definition"
        WOWM[".wowm Files"]
    end
    
    subgraph "WoW Message Parser"
        Parser["Parser"]
        IR["Intermediate Representation"]
        CodeGen["Code Generator"]
    end
    
    subgraph "Generated Libraries"
        WLD["wow_login_messages"]
        WWM["wow_world_messages"]
        WWB["wow_world_base"]
        WI["wow_items"]
        WS["wow_spells"]
    end
    
    WOWM --> Parser
    Parser --> IR
    IR --> CodeGen
    CodeGen --> WLD
    CodeGen --> WWM
    CodeGen --> WWB
    CodeGen --> WI
    CodeGen --> WS
    
    WWB --> WWM
    WWB --> WI
    WWB --> WS

    class IR,Parser,CodeGen emphasis;
```

Sources: [intermediate_representation.json](), [wow_login_messages/Cargo.toml](), [wow_world_messages/Cargo.toml](), [wow_world_base/Cargo.toml](), [Cargo.toml]()

## Message Parsing Pipeline

```mermaid
flowchart LR
    WOWM[".wowm Files"] --> Parser
    Parser --> ParsedObjects
    ParsedObjects --> Objects
    Objects --> IR["intermediate_representation.json"]
    IR --> RustPrinter
    IR --> DocPrinter
    IR --> WiresharkPrinter
    
    RustPrinter --> WorldMessages
    RustPrinter --> LoginMessages
    RustPrinter --> WorldBase
    RustPrinter --> ItemsSpells["Items and Spells"]
    
    DocPrinter --> Documentation
    WiresharkPrinter --> WiresharkDissector
    
    class IR,Objects,ParsedObjects emphasis;
```

Sources: [intermediate_representation.json](), [wow_message_parser/tests/wireshark/parser.txt](), [wow_message_parser/tests/wireshark/register.txt](), [wow_message_parser/tests/wireshark/imports.txt](), [wow_message_parser/tests/wireshark/enums.txt]()

## Main Components

### 1. Message Definition Files (.wowm)

These are files written in a domain-specific language specifically designed for defining WoW message structures. They define the format of packets exchanged between clients and servers.

Example of a message definition:

```
struct CMSG_AUTH_SESSION {
    u32 build;
    u32 server_id;
    CString username;
    u32 client_seed;
    u8[20] client_proof;
    u32 decompressed_size;
    // Additional compressed addon data...
}
```

Sources: [wow_message_parser/wowm/world/character_screen/cmsg_auth_session.wowm]()

### 2. Message Parser (wow_message_parser)

Parses `.wowm` files and converts them into an intermediate representation (IR). This component:
- Validates the syntax of `.wowm` files
- Resolves dependencies between message definitions
- Creates a standardized representation of all messages

Sources: [wow_message_parser/Cargo.toml]()

### 3. Intermediate Representation (IR)

A JSON-based format that serves as the canonical representation of all message structures. This is used as input for all code generators.

Sources: [intermediate_representation.json]()

### 4. Code Generator

Takes the IR and generates various outputs:
- Rust code for different libraries
- Documentation
- Wireshark dissectors for packet analysis

### 5. Generated Libraries

The system generates several Rust libraries:

- **wow_login_messages**: Authentication server messages for login, authentication, and realm selection
- **wow_world_messages**: World server messages for gameplay, character actions, etc.
- **wow_world_base**: Shared base types and enums used by both login and world messages
- **wow_items**: Item data structures
- **wow_spells**: Spell data structures

Sources: [wow_login_messages/Cargo.toml](), [wow_world_messages/Cargo.toml](), [wow_world_base/Cargo.toml]()

## Version Support

```mermaid
graph TD
    subgraph "Version Support"
        V["Versions"]
        V --> Vanilla
        V --> TBC["The Burning Crusade"]
        V --> Wrath["Wrath of the Lich King"]
    end
    
    subgraph "Message Categories"
        M["Messages"]
        M --> Login
        M --> World
    end
    
    subgraph "Data Types"
        DT["Data Types"]
        DT --> Container["Container/Struct"]
        DT --> Definer["Enum/Flag"]
        DT --> UpdateMask
        DT --> Items
        DT --> Spells
    end
    
    Vanilla --> Login
    Vanilla --> World
    TBC --> Login
    TBC --> World
    Wrath --> Login
    Wrath --> World
    
    Login --> Container
    World --> Container
    Login --> Definer
    World --> Definer
    World --> UpdateMask
    
    class UpdateMask,Container,Definer emphasis;
```

Sources: [wow_world_messages/src/world/vanilla/mod.rs](), [wow_world_messages/src/world/tbc/mod.rs](), [wow_world_messages/src/world/wrath/mod.rs](), [wow_world_messages/src/world/shared/mod.rs]()

The system supports three major versions of World of Warcraft:
- **Vanilla**: Version 1.12.x
- **The Burning Crusade (TBC)**: Version 2.4.3
- **Wrath of the Lich King (Wrath)**: Version 3.3.5

Each version has its own module structure, opcode definitions, and message formats. The code generation system handles these differences automatically based on version tags in the `.wowm` files.

## Network Message Handling

```mermaid
sequenceDiagram
    participant Client
    participant LoginServer
    participant WorldServer
    
    Client->>LoginServer: CMD_AUTH_LOGON_CHALLENGE
    LoginServer->>Client: CMD_AUTH_LOGON_CHALLENGE_Server
    Client->>LoginServer: CMD_AUTH_LOGON_PROOF
    LoginServer->>Client: CMD_AUTH_LOGON_PROOF_Server
    Client->>LoginServer: CMD_REALM_LIST
    LoginServer->>Client: CMD_REALM_LIST_Server
    
    Note over Client,WorldServer: After selecting realm
    
    Client->>WorldServer: CMSG_AUTH_SESSION
    WorldServer->>Client: SMSG_AUTH_RESPONSE
    
    Note over Client,WorldServer: Encrypted communication begins
    
    Client->>WorldServer: CMSG_PLAYER_LOGIN
    WorldServer->>Client: SMSG_UPDATE_OBJECT
    
    class SMSG_UPDATE_OBJECT,CMSG_AUTH_SESSION emphasis;
```

Sources: [wow_login_messages/CHANGELOG.md](), [wow_world_messages/CHANGELOG.md](), [wow_world_messages/src/world/wrath/opcodes.rs](), [wow_world_messages/src/world/tbc/opcodes.rs](), [wow_world_messages/src/world/vanilla/opcodes.rs]()

This diagram shows a typical message flow:
1. **Login Authentication**: Client authenticates with the login server
2. **Realm Selection**: Client receives and selects from available game realms
3. **World Authentication**: Client connects to a world server and establishes a session
4. **Character Login**: Client logs in with a character and begins receiving world updates

## Technical Features

### Opcodes System

Each message type has a unique opcode identifier. The system generates comprehensive enums containing all opcodes for each version:

```rust
// Example from wow_world_messages/src/world/wrath/opcodes.rs
pub enum ClientOpcodeMessage {
    CMSG_AUTH_SESSION(Box<CMSG_AUTH_SESSION>),
    CMSG_PLAYER_LOGIN(CMSG_PLAYER_LOGIN),
    // Many more opcodes...
}
```

Sources: [wow_world_messages/src/world/wrath/opcodes.rs:12-456]()

### Type Safety

The generated code provides strong type safety for packet handling:
- Proper Rust types for all fields
- Enums for enumerated values
- Version-specific message variants
- Error handling for invalid data

### Serialization/Deserialization

Each message comes with read and write methods for binary serialization:
- Reading from network buffers
- Writing to network buffers
- Error handling for malformed data
- Support for encryption where needed

## Library Organization

Generated code is organized by WoW version and message type:

| Library | Purpose | Key Components |
|---------|---------|----------------|
| wow_login_messages | Authentication server messages | Challenge/response packets, realm listing |
| wow_world_messages | World server messages | Character, movement, combat, chat, etc. |
| wow_world_base | Shared types and enums | Classes, races, stats, common enums |
| wow_items | Item data structures | Item definitions |
| wow_spells | Spell data structures | Spell definitions |

Sources: [wow_world_base/src/lib.rs](), [wow_world_messages/Cargo.toml](), [wow_login_messages/Cargo.toml]()

## Usage Example

```rust
// Example of creating and serializing a login message
use wow_login_messages::all::CMD_AUTH_LOGON_CHALLENGE_Client;
use wow_login_messages::all::Locale;
use wow_login_messages::all::Os;
use wow_login_messages::all::Platform;
use wow_login_messages::all::ProtocolVersion;

// Create a login challenge message
let challenge = CMD_AUTH_LOGON_CHALLENGE_Client {
    protocol_version: ProtocolVersion::THREE,
    platform: Platform::X86,
    os: Os::WINDOWS,
    locale: Locale::EN_US,
    utc_timezone_offset: 0,
    client_ip_address: [127, 0, 0, 1],
    account_name: "username".to_string(),
};

// Serialize the message
let mut buffer = Vec::new();
challenge.write_unencrypted_client(&mut buffer).unwrap();

// Send the buffer over the network...
```

Sources: [examples/vanilla_client/Cargo.toml](), [examples/vanilla_server/Cargo.toml](), [examples/wrath_server/src/auth.rs]()

## Related Documentation

- For details on the WOWM language syntax, see [WOWM Language Specification](#2.1)
- For information about the parser implementation, see [Parser Workflow](#3.1)
- For documentation of specific message types, see [Generated Libraries](#4)

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [intermediate_representation.json](intermediate_representation.json)
- [intermediate_representation_schema.json](intermediate_representation_schema.json)
- [wow_message_parser/src/doc_printer/container.rs](wow_message_parser/src/doc_printer/container.rs)
- [wow_message_parser/src/doc_printer/definer.rs](wow_message_parser/src/doc_printer/definer.rs)
- [wow_message_parser/src/doc_printer/mod.rs](wow_message_parser/src/doc_printer/mod.rs)
- [wow_message_parser/src/error_printer/mod.rs](wow_message_parser/src/error_printer/mod.rs)
- [wow_message_parser/src/error_printer/writer.rs](wow_message_parser/src/error_printer/writer.rs)
- [wow_message_parser/src/file_info.rs](wow_message_parser/src/file_info.rs)
- [wow_message_parser/src/ir_printer/container.rs](wow_message_parser/src/ir_printer/container.rs)
- [wow_message_parser/src/ir_printer/definer.rs](wow_message_parser/src/ir_printer/definer.rs)
- [wow_message_parser/src/ir_printer/mod.rs](wow_message_parser/src/ir_printer/mod.rs)
- [wow_message_parser/src/main.rs](wow_message_parser/src/main.rs)
- [wow_message_parser/src/parser/mod.rs](wow_message_parser/src/parser/mod.rs)
- [wow_message_parser/src/parser/types/container.rs](wow_message_parser/src/parser/types/container.rs)
- [wow_message_parser/src/parser/types/definer.rs](wow_message_parser/src/parser/types/definer.rs)
- [wow_message_parser/src/parser/types/if_statement.rs](wow_message_parser/src/parser/types/if_statement.rs)
- [wow_message_parser/src/parser/types/mod.rs](wow_message_parser/src/parser/types/mod.rs)
- [wow_message_parser/src/parser/types/objects/conversion/container.rs](wow_message_parser/src/parser/types/objects/conversion/container.rs)
- [wow_message_parser/src/parser/types/objects/conversion/mod.rs](wow_message_parser/src/parser/types/objects/conversion/mod.rs)
- [wow_message_parser/src/parser/types/objects/mod.rs](wow_message_parser/src/parser/types/objects/mod.rs)
- [wow_message_parser/src/parser/types/optional.rs](wow_message_parser/src/parser/types/optional.rs)
- [wow_message_parser/src/parser/types/parsed/mod.rs](wow_message_parser/src/parser/types/parsed/mod.rs)
- [wow_message_parser/src/parser/types/parsed/parsed_container.rs](wow_message_parser/src/parser/types/parsed/parsed_container.rs)
- [wow_message_parser/src/parser/types/parsed/parsed_if_statement.rs](wow_message_parser/src/parser/types/parsed/parsed_if_statement.rs)
- [wow_message_parser/src/parser/types/parsed/parsed_optional.rs](wow_message_parser/src/parser/types/parsed/parsed_optional.rs)
- [wow_message_parser/src/parser/types/parsed/parsed_struct_member.rs](wow_message_parser/src/parser/types/parsed/parsed_struct_member.rs)
- [wow_message_parser/src/parser/types/parsed/parsed_tags.rs](wow_message_parser/src/parser/types/parsed/parsed_tags.rs)
- [wow_message_parser/src/parser/types/parsed/parsed_ty.rs](wow_message_parser/src/parser/types/parsed/parsed_ty.rs)
- [wow_message_parser/src/parser/types/sizes.rs](wow_message_parser/src/parser/types/sizes.rs)
- [wow_message_parser/src/parser/types/struct_member.rs](wow_message_parser/src/parser/types/struct_member.rs)
- [wow_message_parser/src/parser/types/tags.rs](wow_message_parser/src/parser/types/tags.rs)
- [wow_message_parser/src/parser/types/test_case.rs](wow_message_parser/src/parser/types/test_case.rs)
- [wow_message_parser/src/parser/types/ty.rs](wow_message_parser/src/parser/types/ty.rs)
- [wow_message_parser/src/parser/types/version.rs](wow_message_parser/src/parser/types/version.rs)
- [wow_message_parser/src/path_utils.rs](wow_message_parser/src/path_utils.rs)
- [wow_message_parser/src/rust_printer/mod.rs](wow_message_parser/src/rust_printer/mod.rs)
- [wow_message_parser/src/rust_printer/structs/mod.rs](wow_message_parser/src/rust_printer/structs/mod.rs)
- [wow_message_parser/src/rust_printer/structs/print_common_impls/mod.rs](wow_message_parser/src/rust_printer/structs/print_common_impls/mod.rs)
- [wow_message_parser/src/rust_printer/structs/print_common_impls/print_read.rs](wow_message_parser/src/rust_printer/structs/print_common_impls/print_read.rs)
- [wow_message_parser/src/rust_printer/structs/print_common_impls/print_write.rs](wow_message_parser/src/rust_printer/structs/print_common_impls/print_write.rs)
- [wow_message_parser/src/rust_printer/structs/print_tests.rs](wow_message_parser/src/rust_printer/structs/print_tests.rs)
- [wow_message_parser/src/test.rs](wow_message_parser/src/test.rs)
- [wow_message_parser/src/wireshark_printer/mod.rs](wow_message_parser/src/wireshark_printer/mod.rs)
- [wow_message_parser/src/wireshark_printer/printer.rs](wow_message_parser/src/wireshark_printer/printer.rs)
- [wow_message_parser/src/wireshark_printer/types.rs](wow_message_parser/src/wireshark_printer/types.rs)
- [wow_message_parser/src/wowm_printer/mod.rs](wow_message_parser/src/wowm_printer/mod.rs)
- [wow_message_parser/tests/wireshark/enums.txt](wow_message_parser/tests/wireshark/enums.txt)
- [wow_message_parser/tests/wireshark/imports.txt](wow_message_parser/tests/wireshark/imports.txt)
- [wow_message_parser/tests/wireshark/parser.txt](wow_message_parser/tests/wireshark/parser.txt)
- [wow_message_parser/tests/wireshark/register.txt](wow_message_parser/tests/wireshark/register.txt)
- [wow_world_messages/src/world/shared/mod.rs](wow_world_messages/src/world/shared/mod.rs)
- [wow_world_messages/src/world/tbc/mod.rs](wow_world_messages/src/world/tbc/mod.rs)
- [wow_world_messages/src/world/tbc/opcodes.rs](wow_world_messages/src/world/tbc/opcodes.rs)
- [wow_world_messages/src/world/vanilla/mod.rs](wow_world_messages/src/world/vanilla/mod.rs)
- [wow_world_messages/src/world/vanilla/opcodes.rs](wow_world_messages/src/world/vanilla/opcodes.rs)
- [wow_world_messages/src/world/wrath/mod.rs](wow_world_messages/src/world/wrath/mod.rs)
- [wow_world_messages/src/world/wrath/opcodes.rs](wow_world_messages/src/world/wrath/opcodes.rs)
- [wowm_language/src/SUMMARY.md](wowm_language/src/SUMMARY.md)

</details>



This document outlines the architectural design of the wow_messages system, which provides a comprehensive framework for defining, parsing, generating, and handling World of Warcraft network protocol messages across multiple game versions.

For information about the domain-specific language used to define messages, see [WOWM Language Specification](#2.1). For details on the intermediate representation format, see [Intermediate Representation](#2.2).

## High-Level Architecture

The wow_messages system is built around a transformation pipeline that converts message definitions (.wowm files) into usable Rust code for handling World of Warcraft network protocols.

```mermaid
graph TD
    subgraph "Message Definition"
        WOWM[".wowm Files"]
    end
    
    subgraph "WoW Message Parser"
        Parser["Parser"]
        IR["Intermediate Representation"]
        CodeGen["Code Generator"]
    end
    
    subgraph "Generated Libraries"
        WLD["wow_login_messages"]
        WWM["wow_world_messages"]
        WWB["wow_world_base"]
        WI["wow_items"]
        WS["wow_spells"]
    end
    
    WOWM --> Parser
    Parser --> IR
    IR --> CodeGen
    CodeGen --> WLD
    CodeGen --> WWM
    CodeGen --> WWB
    CodeGen --> WI
    CodeGen --> WS
    
    WWB --> WWM
    WWB --> WI
    WWB --> WS

    class IR,Parser,CodeGen emphasis;
```

The architecture consists of these key components:

1. **Message Definition Language (.wowm)**: A domain-specific language for defining WoW network message structures
2. **Parser**: Reads .wowm files and converts them to an intermediate representation
3. **Intermediate Representation (IR)**: A JSON-based format that serves as the central data model
4. **Code Generator**: Transforms the IR into various output formats
5. **Generated Libraries**: Rust crates that provide message handling functionality

Sources:
- [wow_message_parser/src/main.rs:114-215]()
- [intermediate_representation.json:1-1221]()

## Message Processing Pipeline

The message processing pipeline takes .wowm files through several transformation stages before producing usable Rust code:

```mermaid
flowchart LR
    WOWM[".wowm Files"] --> Parser
    Parser --> ParsedObjects
    ParsedObjects --> Objects
    Objects --> IR["intermediate_representation.json"]
    IR --> RustPrinter
    IR --> DocPrinter
    IR --> WiresharkPrinter
    
    RustPrinter --> WorldMessages
    RustPrinter --> LoginMessages
    RustPrinter --> WorldBase
    RustPrinter --> ItemsSpells[Items and Spells]
    
    DocPrinter --> Documentation
    WiresharkPrinter --> WiresharkDissector
    
    class IR,Objects,ParsedObjects emphasis;
```

This pipeline ensures that changes to message definitions propagate through the entire system, maintaining consistency across all outputs.

Sources:
- [wow_message_parser/src/main.rs:114-215]()
- [wow_message_parser/src/parser/types/objects/mod.rs:1-9]()
- [wow_message_parser/src/ir_printer/mod.rs:1-5]()

## Parser Component

The parser is responsible for reading .wowm files and converting them into a structured representation. It uses Pest, a PEG parser generator for Rust, to parse the .wowm syntax.

The parsing process involves:
1. Reading .wowm files
2. Parsing them into a structured AST (Abstract Syntax Tree)
3. Converting the AST into `ParsedObjects`
4. Converting `ParsedObjects` to `Objects`
5. Serializing `Objects` to the intermediate representation JSON

Each message definition goes through validation, type checking, and conversion stages to ensure correctness before generating the final IR.

Sources:
- [wow_message_parser/src/parser/mod.rs:1-12]()
- [wow_message_parser/src/parser/types/objects/conversion/container.rs:1-75]()

## Intermediate Representation

The intermediate representation (IR) is the central data model that bridges parsing and code generation. It's stored as a JSON file that contains complete definitions of all message structures, including their fields, types, sizes, and versioning information.

The IR structure includes:

| Section      | Purpose                                          |
|--------------|-------------------------------------------------|
| `version`    | IR schema version information                    |
| `login`      | Login message and structure definitions          |
| `world`      | World message definitions by game version        |
| `flags`      | Flag (bitfield) enum definitions                 |
| `enums`      | Enumeration type definitions                     |
| `structs`    | Container and message struct definitions         |

Each struct in the IR includes fields like:
- `name`: The structure's identifier
- `object_type`: Type categorization (struct, client message, server message)
- `sizes`: Information about message size constraints
- `members`: Field definitions
- `tags`: Version and feature tags
- `file_info`: Source file location information

Sources:
- [intermediate_representation.json:1-356]()
- [intermediate_representation_schema.json:1-19]()
- [wow_message_parser/src/ir_printer/container.rs:23-53]()

## Code Generation

The code generator transforms the intermediate representation into several outputs, primarily Rust code for handling WoW messages, but also documentation and Wireshark dissectors.

```mermaid
graph TD
    subgraph "Message Parser Components"
        IR[Intermediate Representation]
        RustPrinter[Rust Printer]
        DocPrinter[Documentation Printer]
        WiresharkPrinter[Wireshark Printer]
        OpcodePrinter[Opcode Printer]
        BasePrinter[Base Printer]
        UpdateMaskPrinter[Update Mask Printer]
    end
    
    IR --> RustPrinter
    IR --> DocPrinter
    IR --> WiresharkPrinter
    IR --> OpcodePrinter
    IR --> BasePrinter
    IR --> UpdateMaskPrinter
    
    RustPrinter --> EnumPrinter
    RustPrinter --> FlagPrinter
    RustPrinter --> StructPrinter
    
    OpcodePrinter --> WorldOpcodes
    OpcodePrinter --> LoginOpcodes
    
    BasePrinter --> ItemGen[Item Data Generator]
    BasePrinter --> SpellGen[Spell Data Generator]
    
    class IR,RustPrinter,UpdateMaskPrinter emphasis;
```

The code generation process handles:
- Generating Rust structs for messages and containers
- Implementing serialization/deserialization
- Creating enum and flag types
- Generating opcode mappings
- Creating specialized types like UpdateMasks

Sources:
- [wow_message_parser/src/rust_printer/mod.rs:1-28]()
- [wow_message_parser/src/rust_printer/structs/mod.rs:1-9]()
- [wow_message_parser/src/rust_printer/structs/print_common_impls/mod.rs:1-49]()
- [wow_message_parser/src/rust_printer/structs/print_common_impls/print_read.rs:1-20]()
- [wow_message_parser/src/rust_printer/structs/print_common_impls/print_write.rs:1-12]()

## Version Support

The system supports multiple World of Warcraft versions (Vanilla, The Burning Crusade, Wrath of the Lich King) through a versioning system that allows message definitions to be tagged with specific versions.

```mermaid
graph TD
    subgraph "Version Support"
        V["Versions"]
        V --> Vanilla
        V --> TBC["The Burning Crusade"]
        V --> Wrath["Wrath of the Lich King"]
    end
    
    subgraph "Message Categories"
        M["Messages"]
        M --> Login
        M --> World
    end
    
    subgraph "Data Types"
        DT["Data Types"]
        DT --> Container["Container/Struct"]
        DT --> Definer["Enum/Flag"]
        DT --> UpdateMask
        DT --> Items
        DT --> Spells
    end
    
    Vanilla --> Login
    Vanilla --> World
    TBC --> Login
    TBC --> World
    Wrath --> Login
    Wrath --> World
    
    Login --> Container
    World --> Container
    Login --> Definer
    World --> Definer
    World --> UpdateMask
    
    class UpdateMask,Container,Definer emphasis;
```

The versioning system allows:
- Defining version-specific message formats
- Sharing common structures across versions
- Handling differences in message formats between versions

Each generated Rust crate includes version-specific modules that contain the appropriate message definitions for that version.

Sources:
- [wow_message_parser/src/parser/types/tags.rs:1-26]()
- [wow_world_messages/src/world/vanilla/mod.rs:1-20]()
- [wow_world_messages/src/world/tbc/mod.rs:1-20]()
- [wow_world_messages/src/world/wrath/mod.rs:1-20]()
- [wow_world_messages/src/world/shared/mod.rs:1-20]()

## Generated Library Structure

The code generator produces several Rust crates:

1. **wow_login_messages**: Handles login server communication
2. **wow_world_messages**: Handles world server communication
3. **wow_world_base**: Provides shared base types and structures
4. **wow_items**: Handles item data structures
5. **wow_spells**: Handles spell data structures

These crates are organized by WoW version and message type:

```mermaid
graph TD
    subgraph "Library Structure"
        WWM["wow_world_messages"]
        WLD["wow_login_messages"]
        WWB["wow_world_base"]
    end
    
    WWM --> Vanilla["vanilla module"]
    WWM --> TBC["tbc module"]
    WWM --> Wrath["wrath module"]
    WWM --> Shared["shared module"]
    
    Vanilla --> VOpcodes["opcodes.rs"]
    Vanilla --> VMessages["message modules"]
    
    TBC --> TOpcodes["opcodes.rs"]
    TBC --> TMessages["message modules"]
    
    Wrath --> WOpcodes["opcodes.rs"]
    Wrath --> WMessages["message modules"]
    
    WLD --> LoginOpcodes["opcodes.rs"]
    WLD --> LoginMessages["message modules"]
    
    WWB --> WWBVanilla["vanilla module"]
    WWB --> WWBTBC["tbc module"]
    WWB --> WWBWrath["wrath module"]
    WWB --> WWBShared["shared module"]
```

Each module contains:
- Opcode enums for message identification
- Message structs with serialization/deserialization
- Associated helper functions and traits

The versioned modules make extensive use of Rust's `pub use` feature to re-export shared types, creating a clean API despite the complex internal structure.

Sources:
- [wow_world_messages/src/world/vanilla/mod.rs:1-159]()
- [wow_world_messages/src/world/tbc/mod.rs:1-138]()
- [wow_world_messages/src/world/wrath/mod.rs:1-112]()
- [wow_world_messages/src/world/shared/mod.rs:1-88]()

### Opcode Handling

A critical component of the library structure is the opcode handling system, which maps numeric opcodes to message types:

```mermaid
graph TD
    subgraph "Opcode System"
        Opcode["Opcode"]
        ClientOpcodeMessage["ClientOpcodeMessage Enum"]
        ServerOpcodeMessage["ServerOpcodeMessage Enum"]
        MessageTraits["Message Traits"]
    end
    
    Opcode --> ClientOpcodeMessage
    Opcode --> ServerOpcodeMessage
    
    ClientOpcodeMessage --> ClientMessage["ClientMessage Trait"]
    ServerOpcodeMessage --> ServerMessage["ServerMessage Trait"]
    
    ClientMessage --> MessageTraits
    ServerMessage --> MessageTraits
    
    MessageTraits --> Read["Read Implementation"]
    MessageTraits --> Write["Write Implementation"]
    MessageTraits --> Size["Size Calculation"]
```

The opcode system consists of:
1. Numeric opcode constants
2. Enum variants for each message type
3. Traits for client and server messages
4. Read/write implementations that use opcodes for message identification

Sources:
- [wow_world_messages/src/world/wrath/opcodes.rs:1-456]()
- [wow_world_messages/src/world/tbc/opcodes.rs:1-456]()
- [wow_message_parser/src/rust_printer/opcodes.rs]()

## Network Message Flow

The generated libraries enable handling of the complete WoW network protocol flow:

```mermaid
sequenceDiagram
    participant Client
    participant LoginServer
    participant WorldServer
    
    Client->>LoginServer: CMD_AUTH_LOGON_CHALLENGE
    LoginServer->>Client: CMD_AUTH_LOGON_CHALLENGE_Server
    Client->>LoginServer: CMD_AUTH_LOGON_PROOF
    LoginServer->>Client: CMD_AUTH_LOGON_PROOF_Server
    Client->>LoginServer: CMD_REALM_LIST
    LoginServer->>Client: CMD_REALM_LIST_Server
    
    Note over Client,WorldServer: After selecting realm
    
    Client->>WorldServer: CMSG_AUTH_SESSION
    WorldServer->>Client: SMSG_AUTH_RESPONSE
    
    Note over Client,WorldServer: Encrypted communication begins
    
    Client->>WorldServer: CMSG_PLAYER_LOGIN
    WorldServer->>Client: SMSG_UPDATE_OBJECT
    
    class SMSG_UPDATE_OBJECT,CMSG_AUTH_SESSION emphasis;
```

This sequence illustrates the typical flow of message handling between client and server. The generated code provides the necessary structures and functions to serialize, send, receive, and deserialize these messages.

For each message type, the generated code includes:

1. **Struct Definition**: Fields, types, and constraints
2. **Read Implementation**: Deserialization from network bytes
3. **Write Implementation**: Serialization to network bytes
4. **Size Calculation**: Computing message size
5. **Opcode Handling**: Mapping between opcodes and message types

Sources:
- [wow_world_messages/src/world/wrath/cmsg_auth_session.rs]()
- [wow_message_parser/src/rust_printer/structs/print_common_impls/print_read.rs:20-104]()
- [wow_message_parser/src/rust_printer/structs/print_common_impls/print_write.rs:12-50]()

## Special Message Handling Systems

### UpdateMask System

UpdateMask is a specialized component for efficiently transmitting object state changes in the WoW protocol:

```mermaid
graph TD
    subgraph "UpdateMask System"
        UM["UpdateMask"]
        UM --> Parser["UpdateMask Parser"]
        UM --> Generator["UpdateMask Generator"]
        Generator --> PlayerUpdateFields["Player Update Fields"]
        Generator --> UnitUpdateFields["Unit Update Fields"]
        Generator --> GameObjectUpdateFields["GameObject Update Fields"]
    end
    
    Parser --> ReadImplementation["Read Implementation"]
    Parser --> WriteImplementation["Write Implementation"]
    
    PlayerUpdateFields --> SMSG_UPDATE_OBJECT["SMSG_UPDATE_OBJECT"]
    UnitUpdateFields --> SMSG_UPDATE_OBJECT
    GameObjectUpdateFields --> SMSG_UPDATE_OBJECT
```

The UpdateMask system allows efficient transmission of only changed fields in complex objects, reducing network bandwidth requirements.

Sources:
- [wow_message_parser/src/rust_printer/update_mask.rs]()
- [wow_message_parser/src/ir_printer/update_mask.rs]()

### Compression Handling

The system supports compressed message formats, which are particularly important for larger messages like SMSG_UPDATE_OBJECT:

```mermaid
graph TD
    subgraph "Compression System"
        Message["Message Data"]
        CompressionFlag["Compression Flag"]
        DecompressedSize["Decompressed Size Field"]
        ZlibCompression["Zlib Compression"]
        CompressedData["Compressed Data"]
    end
    
    Message --> |If compression tagged| ZlibCompression
    Message --> |If not compressed| RawData["Raw Data"]
    
    ZlibCompression --> DecompressedSize
    ZlibCompression --> CompressedData
    
    DecompressedSize --> FinalMessage["Final Network Message"]
    CompressedData --> FinalMessage
    RawData --> FinalMessage
    
    FinalMessage --> NetworkTransmission["Network Transmission"]
```

The compression system reduces bandwidth usage for large messages, with the decompressed size being transmitted to allow efficient memory allocation on the receiving end.

Sources:
- [wow_message_parser/src/rust_printer/structs/print_common_impls/print_read.rs:104-120]()
- [wow_message_parser/src/rust_printer/structs/print_common_impls/print_write.rs:20-40]()

## Development Tools

### Wireshark Integration

The system generates Wireshark dissectors for debugging and analyzing WoW network traffic:

```mermaid
graph TD
    subgraph "Wireshark Integration"
        IR["Intermediate Representation"]
        WiresharkPrinter["Wireshark Printer"]
        Parser["Parser Component"]
        Register["Register Component"]
        Imports["Imports Component"]
    end
    
    IR --> WiresharkPrinter
    WiresharkPrinter --> Parser
    WiresharkPrinter --> Register
    WiresharkPrinter --> Imports
    
    Parser --> WiresharkDissector["wireshark_dissector.lua"]
    Register --> WiresharkDissector
    Imports --> WiresharkDissector
    
    WiresharkDissector --> WiresharkApplication["Wireshark Application"]
```

The Wireshark integration allows detailed analysis of WoW network traffic, displaying fields, values, and message structures in the Wireshark UI.

Sources:
- [wow_message_parser/src/wireshark_printer/printer.rs:1-39]()
- [wow_message_parser/tests/wireshark/parser.txt:1-105]()
- [wow_message_parser/tests/wireshark/register.txt:1-7]()
- [wow_message_parser/tests/wireshark/imports.txt:1-3]()

### Documentation Generation

The system also generates documentation for message formats to assist developers:

```mermaid
graph TD
    subgraph "Documentation Generation"
        IR["Intermediate Representation"]
        DocPrinter["Documentation Printer"]
        MarkdownGenerator["Markdown Generator"]
        ExampleGenerator["Example Generator"]
    end
    
    IR --> DocPrinter
    DocPrinter --> MarkdownGenerator
    DocPrinter --> ExampleGenerator
    
    MarkdownGenerator --> MarkdownDocs["Markdown Documentation"]
    ExampleGenerator --> ExampleCode["Example Usage Code"]
    
    MarkdownDocs --> Documentation["Final Documentation"]
    ExampleCode --> Documentation
```

The documentation generation creates comprehensive reference material for all message formats, including field descriptions, version information, and usage examples.

Sources:
- [wow_message_parser/src/doc_printer/container.rs:1-13]()
- [wowm_language/src/SUMMARY.md:1-39]()

## Conclusion

The wow_messages architecture provides a comprehensive system for defining, generating, and handling World of Warcraft network protocol messages. Its pipeline design, with the intermediate representation as a central hub, allows for flexibility, maintainability, and version-specific customization.

The system's key strengths include:
1. A declarative message definition language (.wowm)
2. Support for multiple WoW versions in a single codebase
3. Efficient code generation with strong type safety
4. A comprehensive message handling library with serialization/deserialization
5. Tools for debugging, analysis, and documentation

This architecture enables developers to work with WoW network messages in a type-safe, efficient manner, significantly simplifying the development of applications that interact with WoW servers.

Sources:
- [wow_message_parser/src/main.rs:114-215]()
- [wowm_language/src/SUMMARY.md:1-117]()

---

# Page: Version Support

# Version Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [wow_items/CHANGELOG.md](wow_items/CHANGELOG.md)
- [wow_items/Cargo.toml](wow_items/Cargo.toml)
- [wow_items/src/lib.rs](wow_items/src/lib.rs)
- [wow_login_messages/CHANGELOG.md](wow_login_messages/CHANGELOG.md)
- [wow_login_messages/Cargo.toml](wow_login_messages/Cargo.toml)
- [wow_message_parser/src/file_utils/mod_files.rs](wow_message_parser/src/file_utils/mod_files.rs)
- [wow_spells/CHANGELOG.md](wow_spells/CHANGELOG.md)
- [wow_spells/Cargo.toml](wow_spells/Cargo.toml)
- [wow_spells/src/lib.rs](wow_spells/src/lib.rs)
- [wow_world_base/CHANGELOG.md](wow_world_base/CHANGELOG.md)
- [wow_world_base/Cargo.toml](wow_world_base/Cargo.toml)
- [wow_world_base/src/extended/tbc/mod.rs](wow_world_base/src/extended/tbc/mod.rs)
- [wow_world_base/src/extended/vanilla/mod.rs](wow_world_base/src/extended/vanilla/mod.rs)
- [wow_world_base/src/extended/wrath/mod.rs](wow_world_base/src/extended/wrath/mod.rs)
- [wow_world_base/src/inner/shared/mod.rs](wow_world_base/src/inner/shared/mod.rs)
- [wow_world_base/src/inner/tbc/mod.rs](wow_world_base/src/inner/tbc/mod.rs)
- [wow_world_base/src/inner/vanilla/mod.rs](wow_world_base/src/inner/vanilla/mod.rs)
- [wow_world_base/src/inner/wrath/mod.rs](wow_world_base/src/inner/wrath/mod.rs)
- [wow_world_base/src/lib.rs](wow_world_base/src/lib.rs)
- [wow_world_messages/CHANGELOG.md](wow_world_messages/CHANGELOG.md)
- [wow_world_messages/src/helper/mod.rs](wow_world_messages/src/helper/mod.rs)
- [wow_world_messages/src/helper/tbc/mod.rs](wow_world_messages/src/helper/tbc/mod.rs)
- [wow_world_messages/src/helper/vanilla/mod.rs](wow_world_messages/src/helper/vanilla/mod.rs)
- [wow_world_messages/src/helper/wrath/mod.rs](wow_world_messages/src/helper/wrath/mod.rs)
- [wow_world_messages/src/manual/tbc/mod.rs](wow_world_messages/src/manual/tbc/mod.rs)
- [wow_world_messages/src/manual/vanilla/aura_mask.rs](wow_world_messages/src/manual/vanilla/aura_mask.rs)
- [wow_world_messages/src/manual/vanilla/mod.rs](wow_world_messages/src/manual/vanilla/mod.rs)
- [wow_world_messages/src/manual/wrath/enchant_mask.rs](wow_world_messages/src/manual/wrath/enchant_mask.rs)
- [wow_world_messages/src/manual/wrath/inspect_talent_gear_mask.rs](wow_world_messages/src/manual/wrath/inspect_talent_gear_mask.rs)
- [wow_world_messages/src/manual/wrath/mod.rs](wow_world_messages/src/manual/wrath/mod.rs)

</details>



This page documents how the wow_messages framework handles different World of Warcraft game versions. The system provides comprehensive support for three major versions of the game, each with its own message formats, opcodes, and data structures. Understanding how version support is implemented is essential for developers working with different client versions.

For information about specific message types within each version, see [Message Definition System](#2).

## Supported World of Warcraft Versions

The framework supports the following major World of Warcraft client versions:

| Version Name | Client Version | Feature Flag | Description |
|--------------|----------------|--------------|-------------|
| Vanilla | 1.12.x | `vanilla` | The original release of World of Warcraft |
| The Burning Crusade (TBC) | 2.4.3.8606 | `tbc` | The first expansion |
| Wrath of the Lich King (Wrath) | 3.3.5.12340 | `wrath` | The second expansion |

Sources: [wow_world_base/src/lib.rs:13-16](), [wow_world_base/Cargo.toml:16-20]()

### Version Architecture

```mermaid
graph TD
    subgraph "Feature Flags"
        V["vanilla"]
        T["tbc"] 
        W["wrath"]
        S["shared"]
    end
    
    subgraph "Generated Libraries"
        Login["wow_login_messages"]
        World["wow_world_messages"]
        Base["wow_world_base"]
        Items["wow_items"]
        Spells["wow_spells"]
    end
    
    V --> Base
    T --> Base
    W --> Base
    S --> Base
    
    V --> World
    T --> World
    W --> World
    
    V --> Items
    T --> Items
    W --> Items
    
    V --> Spells
    T --> Spells
    W --> Spells
    
    Base --> World
    Base --> Items
    Base --> Spells
```

Sources: [Cargo.toml:1-14](), [README.md:7-21](), [wow_world_base/Cargo.toml:15-21]()

## Feature Flag System

Each version is implemented as a feature flag that can be enabled in the library. This allows applications to include only the necessary version support, reducing compile times and binary size.

```mermaid
graph TD
    subgraph "Library Module Structure"
        Base["wow_world_base"]
        BaseV["vanilla module"]
        BaseT["tbc module"]
        BaseW["wrath module"]
        BaseS["shared module"]
        
        World["wow_world_messages"]
        WorldV["vanilla module"]
        WorldT["tbc module"]
        WorldW["wrath module"]
        WorldS["shared module"]
        
        Base --> BaseV
        Base --> BaseT
        Base --> BaseW
        Base --> BaseS
        
        World --> WorldV
        World --> WorldT
        World --> WorldW
        World --> WorldS
        
        BaseV --> WorldV
        BaseT --> WorldT
        BaseW --> WorldW
        BaseS --> WorldS
    end
```

Sources: [wow_world_base/src/lib.rs:11-19](), [wow_world_messages/src/helper/mod.rs:1-11]()

## Shared Types vs. Version-Specific Types

The framework uses a carefully designed module structure to handle shared and version-specific types:

### Shared Types

Types that are identical across multiple versions are placed in the `shared` module with naming patterns that indicate which versions they apply to:

- `*_vanilla_tbc_wrath`: Types shared across all versions
- `*_tbc_wrath`: Types shared between TBC and Wrath only
- `*_vanilla_tbc`: Types shared between Vanilla and TBC only

Sources: [wow_world_base/src/inner/shared/mod.rs:1-287]()

### Version-Specific Types

Each version has its own module with version-specific types:

```mermaid
flowchart LR
    subgraph "Version Modules"
        direction TB
        
        subgraph "vanilla"
            VClasses["Classes"]
            VRaces["Races"]
            VItems["Items"]
            VSpells["Spells"]
            VMaps["Maps"]
        end
        
        subgraph "tbc"
            TClasses["Classes"]
            TRaces["Races"]
            TItems["Items"]
            TSpells["Spells"]
            TMaps["Maps"]
        end
        
        subgraph "wrath"
            WClasses["Classes"]
            WRaces["Races"]
            WItems["Items"]
            WSpells["Spells"]
            WMaps["Maps"]
        end
    end
    
    subgraph "shared"
        STypes["Shared Types"]
    end
    
    vanilla --> STypes
    tbc --> STypes
    wrath --> STypes
```

Sources: [wow_world_base/src/inner/vanilla/mod.rs](), [wow_world_base/src/inner/tbc/mod.rs](), [wow_world_base/src/inner/wrath/mod.rs]()

## Module Import Pattern

The system follows a consistent pattern for importing modules across versions. Each version-specific module imports:

1. Version-specific manual implementations
2. Extended functionality (via feature flag)
3. Shared types that apply to that version
4. Version-specific generated types

This pattern ensures that each version has access to all the types it needs while keeping the versions properly separated.

```mermaid
graph TD
    subgraph "Module Import Pattern"
        Manual["manual/version/*"]
        Extended["extended/version/*"]
        Shared["shared/*_version_*"]
        Generated["inner/version/*"]
        
        Module["version module"]
        
        Manual --> Module
        Extended --> Module
        Shared --> Module
        Generated --> Module
    end
```

Sources: [wow_world_base/src/inner/vanilla/mod.rs:1-9](), [wow_world_base/src/inner/tbc/mod.rs:1-9](), [wow_world_base/src/inner/wrath/mod.rs:1-9]()

## Authentication Protocol Versions

The login system (`wow_login_messages`) supports multiple authentication protocol versions:

| Protocol Version | Features | Supported In |
|-----------------|----------|--------------|
| 5 | Basic authentication, Matrix cards | Early clients |
| 6 | Basic authentication, Matrix cards | Mid-era clients |
| 7 | Basic authentication, Matrix cards | Later clients |
| 8 | PIN, Matrix cards, Authenticator | Modern clients |

Each protocol version has its own set of messages and capabilities that can be detected at runtime:

```rust
use wow_login_messages::ProtocolVersion;

fn check_auth_capabilities(protocol_version: ProtocolVersion) {
    let supports_pin = protocol_version.supports_pin();
    let supports_matrix_card = protocol_version.supports_matrix_card();
    let supports_authenticator = protocol_version.supports_authenticator();
}
```

Sources: [wow_login_messages/CHANGELOG.md:20-32]()

## Game Version Differences

Different game versions have significant differences in their:

1. Available player races and classes
2. Item and spell data
3. World maps and zones
4. Network message formats
5. Object update structures

The framework handles these differences through version-specific module implementations:

```mermaid
graph TD
    subgraph "Version-Specific Components"
        Classes["Classes"]
        Races["Races"]
        Items["Items"]
        Spells["Spells"]
        Messages["Network Messages"]
        Updates["Object Updates"]
    end
    
    subgraph "Vanilla"
        VClasses["9 Classes"]
        VRaces["8 Races"]
        VItems["Vanilla Items"]
        VSpells["Vanilla Spells"]
        VMessages["Vanilla Messages"]
        VUpdates["Vanilla Updates"]
    end
    
    subgraph "TBC"
        TClasses["9 Classes"]
        TRaces["10 Races"]
        TItems["TBC Items"]
        TSpells["TBC Spells"]
        TMessages["TBC Messages"]
        TUpdates["TBC Updates"]
    end
    
    subgraph "Wrath"
        WClasses["10 Classes"]
        WRaces["10 Races"]
        WItems["Wrath Items"]
        WSpells["Wrath Spells"]
        WMessages["Wrath Messages"]
        WUpdates["Wrath Updates"]
    end
    
    Classes --> VClasses
    Classes --> TClasses
    Classes --> WClasses
    
    Races --> VRaces
    Races --> TRaces
    Races --> WRaces
    
    Items --> VItems
    Items --> TItems
    Items --> WItems
    
    Spells --> VSpells
    Spells --> TSpells
    Spells --> WSpells
    
    Messages --> VMessages
    Messages --> TMessages
    Messages --> WMessages
    
    Updates --> VUpdates
    Updates --> TUpdates
    Updates --> WUpdates
```

Sources: [wow_world_base/src/extended/vanilla/mod.rs](), [wow_world_base/src/extended/tbc/mod.rs](), [wow_world_base/src/extended/wrath/mod.rs]()

## Update Masks and Version Differences

One of the most significant differences between versions is how object updates are handled. Each version has its own `UpdateMask` implementation that handles the specific fields available for that version:

| Version | Update Mask Structure | Notable Differences |
|---------|----------------------|---------------------|
| Vanilla | Basic fields structure | Original field set |
| TBC | Extended fields | Additional race/class fields, arena fields |
| Wrath | Further extended fields | Death Knight fields, achievement fields |

The system provides version-specific helpers for manipulating these update masks:

Sources: [wow_world_messages/src/helper/vanilla/update_mask.rs](), [wow_world_messages/src/helper/tbc/update_mask.rs](), [wow_world_messages/src/helper/wrath/update_mask.rs]()

## Version-Specific Aura Handling

Another area with significant version differences is aura handling. Each version has its own aura types and implementation:

| Version | Aura Structure | Features |
|---------|----------------|----------|
| Vanilla | Basic aura mask | Up to 32 auras |
| TBC | Extended aura system | Enhanced aura types |
| Wrath | Advanced aura system | Additional aura flags and effects |

Sources: [wow_world_messages/src/manual/vanilla/aura_mask.rs](), [wow_world_messages/src/manual/tbc/aura_mask.rs](), [wow_world_messages/src/manual/wrath/aura_mask.rs]()

## Item and Spell Differences

The `wow_items` and `wow_spells` crates provide version-specific item and spell data:

```mermaid
graph TD
    subgraph "Data Crates"
        Items["wow_items"]
        Spells["wow_spells"]
    end
    
    subgraph "Version-Specific Data"
        VItems["vanilla::all_items()"]
        VSpells["vanilla::all_spells()"]
        
        TItems["tbc::all_items()"]
        TSpells["tbc::all_spells()"]
        
        WItems["wrath::all_items()"]
        WSpells["wrath::all_spells()"]
        
        ItemLookup["lookup_item(id)"]
        SpellLookup["lookup_spell(id)"]
    end
    
    Items --> VItems
    Items --> TItems
    Items --> WItems
    
    Spells --> VSpells
    Spells --> TSpells
    Spells --> WSpells
    
    VItems --> ItemLookup
    TItems --> ItemLookup
    WItems --> ItemLookup
    
    VSpells --> SpellLookup
    TSpells --> SpellLookup
    WSpells --> SpellLookup
```

Sources: [wow_items/src/lib.rs:12-15](), [wow_spells/src/lib.rs:12-15]()

## Using the Version System

To use a specific version of World of Warcraft in your application, enable the appropriate feature flags in your `Cargo.toml`:

```toml
[dependencies]
wow_login_messages = "0.5.0"
wow_world_messages = { version = "0.3.0", features = ["vanilla"] }
wow_world_base = { version = "0.3.0", features = ["vanilla"] }
wow_items = { version = "0.2.0", features = ["vanilla"] }
wow_spells = { version = "0.2.0", features = ["vanilla"] }
```

For multiple versions:

```toml
[dependencies]
wow_login_messages = "0.5.0"
wow_world_messages = { version = "0.3.0", features = ["vanilla", "tbc", "wrath"] }
wow_world_base = { version = "0.3.0", features = ["vanilla", "tbc", "wrath"] }
wow_items = { version = "0.2.0", features = ["vanilla", "tbc", "wrath"] }
wow_spells = { version = "0.2.0", features = ["vanilla", "tbc", "wrath"] }
```

Then in your code, you can use conditional compilation to handle different versions:

```rust
#[cfg(feature = "vanilla")]
use wow_world_messages::vanilla::MSG_MOVE_START_FORWARD;

#[cfg(feature = "tbc")]
use wow_world_messages::tbc::MSG_MOVE_START_FORWARD;

#[cfg(feature = "wrath")]
use wow_world_messages::wrath::MSG_MOVE_START_FORWARD;

fn handle_movement_message() {
    #[cfg(feature = "vanilla")]
    {
        // Vanilla-specific handling
    }
    
    #[cfg(feature = "tbc")]
    {
        // TBC-specific handling
    }
    
    #[cfg(feature = "wrath")]
    {
        // Wrath-specific handling
    }
}
```

Sources: [wow_world_base/Cargo.toml:15-21](), [wow_login_messages/Cargo.toml:16-18]()

## Code Generation and Version Support

The system uses a sophisticated code generation system to create version-specific implementations from `.wowm` files. The module file generator handles the creation of version-specific modules:

```mermaid
graph TD
    subgraph "Code Generation Pipeline"
        WOWM["WOWM Files"]
        Parser["Parser"]
        IR["Intermediate Representation"]
        ModFiles["ModFiles Generator"]
        
        WOWM --> Parser
        Parser --> IR
        IR --> ModFiles
        
        ModFiles --> LoginMods["Login Version Modules"]
        ModFiles --> BaseMods["Base Version Modules"]
        ModFiles --> WorldMods["World Version Modules"]
        ModFiles --> SharedMods["Shared Modules"]
    end
```

Sources: [wow_message_parser/src/file_utils/mod_files.rs:14-383]()

## Conclusion

The wow_messages framework provides comprehensive version support for three major World of Warcraft versions through a modular architecture with feature flags. Each version has its own set of types, messages, and data, with shared components reused across versions where appropriate.

This design allows developers to target specific WoW versions or support multiple versions simultaneously in a type-safe manner. The system handles the complexities of version differences in message formats, data structures, and protocol details, providing a consistent API for each supported version.

For more information on specific aspects of the system, refer to:
- [Message Definition System](#2) for details on how messages are defined
- [Generated Libraries](#4) for information on the specific libraries
- [Data Structures](#5) for details on the core data types

---

# Page: Message Definition System

# Message Definition System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [intermediate_representation.json](intermediate_representation.json)
- [wow_message_parser/src/doc_printer/implementation_types.rs](wow_message_parser/src/doc_printer/implementation_types.rs)
- [wow_message_parser/tests/wireshark/enums.txt](wow_message_parser/tests/wireshark/enums.txt)
- [wow_message_parser/tests/wireshark/imports.txt](wow_message_parser/tests/wireshark/imports.txt)
- [wow_message_parser/tests/wireshark/parser.txt](wow_message_parser/tests/wireshark/parser.txt)
- [wow_message_parser/tests/wireshark/register.txt](wow_message_parser/tests/wireshark/register.txt)
- [wow_world_messages/src/world/shared/mod.rs](wow_world_messages/src/world/shared/mod.rs)
- [wow_world_messages/src/world/tbc/mod.rs](wow_world_messages/src/world/tbc/mod.rs)
- [wow_world_messages/src/world/tbc/opcodes.rs](wow_world_messages/src/world/tbc/opcodes.rs)
- [wow_world_messages/src/world/vanilla/mod.rs](wow_world_messages/src/world/vanilla/mod.rs)
- [wow_world_messages/src/world/vanilla/opcodes.rs](wow_world_messages/src/world/vanilla/opcodes.rs)
- [wow_world_messages/src/world/wrath/mod.rs](wow_world_messages/src/world/wrath/mod.rs)
- [wow_world_messages/src/world/wrath/opcodes.rs](wow_world_messages/src/world/wrath/opcodes.rs)
- [wowm_language/src/SUMMARY.md](wowm_language/src/SUMMARY.md)
- [wowm_language/src/ir/implementing_login.md](wowm_language/src/ir/implementing_login.md)
- [wowm_language/src/ir/implementing_world.md](wowm_language/src/ir/implementing_world.md)
- [wowm_language/src/ir/introduction.md](wowm_language/src/ir/introduction.md)
- [wowm_language/src/spec/lang-spec.md](wowm_language/src/spec/lang-spec.md)
- [wowm_language/src/types/aura-mask.md](wowm_language/src/types/aura-mask.md)
- [wowm_language/src/types/enchant-mask.md](wowm_language/src/types/enchant-mask.md)
- [wowm_language/src/types/inspect-talent-gear-mask.md](wowm_language/src/types/inspect-talent-gear-mask.md)

</details>



The Message Definition System is the foundation of the wow_messages framework, providing a domain-specific language for defining World of Warcraft network protocol messages. This system uses `.wowm` files to describe message structures in a precise, version-specific way that can be parsed and transformed into code across multiple supported languages. This page explains the structure and capabilities of the message definition language and how it fits into the overall message parsing pipeline.

For information about the parser that processes these message definitions, see [Message Parser](#3).

## WOWM File Structure and Syntax

The `.wowm` files use a custom domain-specific language designed specifically for defining WoW network messages. Each file consists of two main sections:

1. **Commands** - Prefixed with `#`, these appear at the beginning of the file
2. **Statements** - Define the actual message structures and appear after all commands

A typical `.wowm` file follows this pattern:

```
#command1 parameters;
#command2 parameters;

statement1 {
    // fields and definitions
}

statement2 {
    // fields and definitions
}
```

Commands must come before any statements, and each command ends with a semicolon. Commands typically define metadata about the file or set global attributes like versioning information.

Sources: [wowm_language/src/spec/lang-spec.md:1-17]()

### Commands

Commands are used to set file-wide properties and provide metadata. Common commands include:

- `#tag_all` - Apply a tag to all definitions in the file
- `#version` - Specify which WoW client version this file targets
- `#import` - Import definitions from another file

For example:

```
#tag_all versions "1.12";
#import "common.wowm";
```

Sources: [wowm_language/src/spec/lang-spec.md:11-20]()

### Statements

Statements define the actual message structures, which can be:

- **Enums** - Define named constants
- **Flags** - Define bit flags
- **Structs/Messages** - Define message structures

Each statement type has its own syntax and serves different purposes in the message definition system.

## Message Definition Components

```mermaid
classDiagram
    class "WOWM File" {
        Commands
        Statements
    }
    
    class "Commands" {
        #tag_all
        #version
        #import
    }
    
    class "Statements" {
        Enums
        Flags
        Structs/Messages
    }
    
    class "Enums" {
        name
        integer_type
        enumerators[]
        tags{}
    }
    
    class "Flags" {
        name
        integer_type
        enumerators[]
        tags{}
    }
    
    class "Structs/Messages" {
        name
        members[]
        tags{}
    }
    
    "WOWM File" --> "Commands"
    "WOWM File" --> "Statements"
    "Statements" --> "Enums"
    "Statements" --> "Flags"
    "Statements" --> "Structs/Messages"
```

Sources: [intermediate_representation.json:7-226](), [wowm_language/src/spec/lang-spec.md:24-38]()

### Built-in Types

The message definition system supports several built-in types that are used to define data structures:

| Type | Description | C Equivalent |
|------|-------------|--------------|
| `u8` | Unsigned 8-bit integer (0-255) | `unsigned char` |
| `u16` | Unsigned 16-bit integer (0-65535) | `unsigned short` |
| `u32` | Unsigned 32-bit integer (0-4294967295) | `unsigned int` |
| `u64` | Unsigned 64-bit integer (0-18446744073709551615) | `unsigned long long` |
| `f32` | 32-bit floating point number | `float` |
| `String` | Length-prefixed UTF-8 string | Custom implementation |
| `CString` | Null-terminated UTF-8 string | `char*` |
| `SizedCString` | Size-prefixed null-terminated string | Custom implementation |

All integer types are serialized as little-endian in the network protocol.

Sources: [wowm_language/src/spec/lang-spec.md:23-37](), [wow_message_parser/src/doc_printer/implementation_types.rs:11-32]()

### Advanced Types

The system also includes specialized types for specific WoW protocol features:

- **PackedGuid** - Compressed GUID format used in world messages
- **UpdateMask** - Efficient object field change tracking
- **AuraMask** - Special mask for aura spell effects
- **DateTime** - Date and time representation

Sources: [wowm_language/src/types/aura-mask.md:1-47](), [wowm_language/src/types/enchant-mask.md:1-5](), [wowm_language/src/types/inspect-talent-gear-mask.md:1-5]()

## Message Definition Process

```mermaid
flowchart TD
    WOWM[".wowm Files"] --> Parser["Parser Module"]
    Parser --> IR["Intermediate Representation\n(intermediate_representation.json)"]
    IR --> CodeGen["Code Generators"]
    CodeGen --> RustCode["Rust Code"]
    CodeGen --> Wireshark["Wireshark Dissectors"]
    CodeGen --> Docs["Documentation"]
    
    subgraph "Message Definition Layer"
        WOWM
    end
    
    subgraph "Processing Layer"
        Parser
        IR
        CodeGen
    end
    
    subgraph "Output Layer"
        RustCode
        Wireshark
        Docs
    end
```

Sources: [intermediate_representation.json:1-6]()

### Versioning System

A critical aspect of the message definition system is its handling of different WoW protocol versions. Messages can be tagged with specific version information to support multiple client versions:

```mermaid
graph TD
    Message["Message Definition"] --> VersionTag["Version Tag"]
    VersionTag --> LoginVersion["Login Version"]
    VersionTag --> WorldVersion["World Version"]
    
    LoginVersion --> AllVersions["All Versions"]
    LoginVersion --> SpecificVersions["Specific Versions\n(2, 3, 5, 6, 7, 8)"]
    
    WorldVersion --> VanillaWow["Vanilla\n(1.12.x)"]
    WorldVersion --> TBC["The Burning Crusade\n(2.4.3)"]
    WorldVersion --> Wrath["Wrath of the Lich King\n(3.3.5)"]
    
    class Message,VersionTag,LoginVersion,WorldVersion,AllVersions,SpecificVersions,VanillaWow,TBC,Wrath interface;
```

Sources: [intermediate_representation.json:7-227](), [intermediate_representation.json:1029-1015]()

The version tag system allows:
- Defining message structures for specific game versions
- Handling protocol differences between versions
- Supporting the full range from Vanilla to Wrath of the Lich King

## Intermediate Representation

The `.wowm` files are parsed into an intermediate representation stored as JSON in `intermediate_representation.json`. This IR contains detailed information about all message structures, including:

- Login messages (enums, flags, structs)
- World messages (enums, flags, structs)
- Versioning information
- Member details
- File references and positions

The IR serves as the source of truth for code generation and is structured to make it easy to generate code for different languages and purposes.

### IR Structure Example

Here's a simplified view of how a flag definition appears in the IR:

```json
{
  "name": "RealmFlag",
  "definer_type": "Flag",
  "enumerators": [
    {
      "name": "NONE",
      "value": {
        "value": "0",
        "original_string": "0x00"
      },
      "tags": {}
    },
    {
      "name": "INVALID",
      "value": {
        "value": "1",
        "original_string": "0x01"
      },
      "tags": {}
    }
  ],
  "integer_type": "U8",
  "tags": {
    "version": {
      "version_type_tag": "login",
      "version_type": {
        "login_version_tag": "specific",
        "versions": [2, 3, 5, 6, 7]
      }
    }
  }
}
```

Sources: [intermediate_representation.json:62-142]()

## Code Generation From Message Definitions

The message definitions in `.wowm` files and their intermediate representation are used to generate code for various purposes:

1. **Rust Libraries**: 
   - `wow_login_messages` - Login server protocol
   - `wow_world_messages` - World server protocol
   - `wow_world_base` - Shared base types
   - `wow_items` - Item data structures
   - `wow_spells` - Spell data structures

2. **Documentation**: Generated markdown documentation for each message type

3. **Wireshark Dissectors**: Packet analysis tools for network debugging

Each message definition is transformed into the appropriate structures for serialization, deserialization, and processing according to the WoW protocol specifications.

```mermaid
flowchart LR
    IR["intermediate_representation.json"] --> RustGen["Rust Code Generator"]
    IR --> DocGen["Documentation Generator"]
    IR --> WireGen["Wireshark Generator"]
    
    RustGen --> LoginMsgs["wow_login_messages"]
    RustGen --> WorldMsgs["wow_world_messages"]
    RustGen --> WorldBase["wow_world_base"]
    RustGen --> ItemsLib["wow_items"]
    RustGen --> SpellsLib["wow_spells"]
    
    DocGen --> MsgDocs["Message Documentation"]
    WireGen --> Dissectors["Wireshark Dissectors"]
    
    subgraph "Generated Code"
        LoginMsgs
        WorldMsgs
        WorldBase
        ItemsLib
        SpellsLib
        MsgDocs
        Dissectors
    end
```

Sources: [wow_world_messages/src/world/wrath/mod.rs:1-290](), [wow_world_messages/src/world/tbc/mod.rs:1-290](), [wow_world_messages/src/world/shared/mod.rs:1-50](), [wow_world_messages/src/world/vanilla/mod.rs:1-90]()

## Message Definition Examples

Let's examine the structure of some typical message definitions:

### Enums

Enums define named constant values used in messages:

```
enum ProtocolVersion : u8 {
    TWO = 2;
    THREE = 3;
    FIVE = 5;
    SIX = 6;
    SEVEN = 7;
    EIGHT = 8;
}
```

Sources: [intermediate_representation.json:943-1005]()

### Flags

Flags define bit flags that can be combined:

```
flag RealmFlag : u8 {
    NONE = 0x00;
    INVALID = 0x01;
    OFFLINE = 0x02;
    SPECIFY_BUILD = 0x04;
    FORCE_BLUE_RECOMMENDED = 0x20;
    FORCE_GREEN_RECOMMENDED = 0x40;
    FORCE_RED_FULL = 0x80;
}
```

Sources: [intermediate_representation.json:144-203]()

### Struct/Message Definitions

Structs define complete message structures:

```
struct CMD_AUTH_LOGON_CHALLENGE_Client {
    u8 protocol_version;
    u16 size;
    u32 game_name;
    u8 version_major;
    u8 version_minor;
    u8 version_patch;
    u16 build;
    u32 platform;
    u32 os;
    u32 locale;
    u32 timezone_bias;
    u32 ip;
    CString account_name;
}
```

Sources: [wowm_language/src/SUMMARY.md:77-81]()

## Integration with Message Parser

The Message Definition System provides the input to the Message Parser, which processes the `.wowm` files and generates the intermediate representation. The message parser:

1. Reads `.wowm` files
2. Parses the commands and statements
3. Validates the message definitions
4. Constructs the intermediate representation
5. Outputs the IR as JSON

The parser is designed to handle the specific syntax and semantics of the `.wowm` language and provide detailed error messages for invalid definitions.

Sources: [wow_message_parser/tests/wireshark/parser.txt:1-131](), [wow_message_parser/tests/wireshark/register.txt:1-120]()

## Summary

The Message Definition System provides a structured way to define WoW network protocol messages using a domain-specific language. The `.wowm` files contain commands for metadata and statements that define the actual message structures. These definitions are parsed into an intermediate representation that serves as the foundation for code generation across multiple target languages.

Key features include:
- Support for multiple WoW versions (Vanilla, TBC, Wrath)
- Rich type system with built-in and advanced types
- Versioning tags for version-specific message structures
- Generation of Rust libraries, documentation, and Wireshark dissectors

The system's intermediate representation ensures consistency across all generated outputs and provides a single source of truth for WoW protocol definitions.

Sources: [wowm_language/src/ir/introduction.md:1-15](), [wowm_language/src/ir/implementing_login.md:1-25](), [wowm_language/src/ir/implementing_world.md:1-23]()

---

# Page: WOWM Language Specification

# WOWM Language Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wow_message_parser/src/doc_printer/implementation_types.rs](wow_message_parser/src/doc_printer/implementation_types.rs)
- [wowm_language/src/ir/implementing_login.md](wowm_language/src/ir/implementing_login.md)
- [wowm_language/src/ir/implementing_world.md](wowm_language/src/ir/implementing_world.md)
- [wowm_language/src/ir/introduction.md](wowm_language/src/ir/introduction.md)
- [wowm_language/src/spec/lang-spec.md](wowm_language/src/spec/lang-spec.md)
- [wowm_language/src/types/aura-mask.md](wowm_language/src/types/aura-mask.md)
- [wowm_language/src/types/enchant-mask.md](wowm_language/src/types/enchant-mask.md)
- [wowm_language/src/types/inspect-talent-gear-mask.md](wowm_language/src/types/inspect-talent-gear-mask.md)

</details>



## Purpose and Scope

This document provides a detailed specification of the WOWM language, a domain-specific language (DSL) used to define World of Warcraft network message structures. WOWM allows for the precise definition of message formats, enabling automatic code generation for various programming languages.

For information about the parser implementation that processes WOWM files, see [Message Parser](#3). For details about the intermediate representation generated from WOWM files, see [Intermediate Representation](#2.2).

## File Structure and Organization

A `.wowm` file consists of two main sections:
1. Commands (0 or more) - always appear at the beginning, prefixed with `#`
2. Statements (0 or more) - definitions that start with an object keyword (enum, flag, struct, etc.)

```mermaid
graph TD
    A["WOWM File"] --> B["Commands Section"]
    A --> C["Statements Section"]
    
    B --> D["#command parameters;"]
    B --> E["#tag_all versions '1.12';"]
    
    C --> F["Definer (enum/flag)"]
    C --> G["Container (struct/msg)"]
    C --> H["Test"]
    
    F --> I["enum/flag name : basic_type { enumerators }"]
    G --> J["keyword name [= opcode] { declarations }"]
    H --> K["test name { fields } [ bytes ]"]
```

Sources: [wowm_language/src/spec/lang-spec.md:3-5](), [wowm_language/src/spec/lang-spec.md:6-22]()

## Commands

Commands must appear at the beginning of the file, before any statements. They take the form of `#<command> <command_parameters>;`.

Example:
```
#tag_all versions "1.12";
```

Commands are used to set global properties that apply to the entire file or to specify metadata used by the parser.

Sources: [wowm_language/src/spec/lang-spec.md:6-22]()

## Built-in Types

WOWM provides a rich set of built-in types that represent the various data formats used in WoW network messages.

### Basic Types

| Type | Description | C Equivalent |
|------|-------------|--------------|
| `u8` | Unsigned 8-bit integer (0-256) | `unsigned char` |
| `u16` | Unsigned 16-bit integer (0-65536) | `unsigned short` |
| `u32` | Unsigned 32-bit integer (0-4294967296) | `unsigned int` |
| `u64` | Unsigned 64-bit integer | `unsigned long long` |
| `i32` | Signed 32-bit integer | `signed int` |
| `f32` | 32-bit floating point | `float` |

### String Types

| Type | Description | C Equivalent |
|------|-------------|--------------|
| `String` | Size-prefixed UTF-8 string | `unsigned char` + `char*` |
| `CString` | Null-terminated UTF-8 string | `char*` |
| `SizedCString` | A `u32` followed by a `CString` | `unsigned int` + `char*` |

### Special Types

| Type | Description |
|------|-------------|
| `Guid` | 64-bit entity identifier |
| `PackedGuid` | Compressed guid format |
| `NamedGuid` | A `Guid` followed by a `CString` if the guid is not 0 |
| `DateTime` | Time value in a special format |
| `UpdateMask` | Complex mask format for update values |

For a complete list of built-in types, see the table in the specification.

Sources: [wowm_language/src/spec/lang-spec.md:23-78](), [wow_message_parser/src/doc_printer/implementation_types.rs:11-217]()

### Arrays

Arrays are defined using the syntax `<type>[<length>]`, where:
- `<type>` is any built-in or user-defined type
- `<length>` can be:
  - A constant integer
  - A previous integer field in the same object
  - The character `-` for "endless" arrays

Endless arrays deduce their length from the total message size.

Sources: [wowm_language/src/spec/lang-spec.md:81-89]()

## WOWM Language Structure

```mermaid
graph LR
    A["WOWM Language"] --> B["Commands"]
    A --> C["Statements"]
    
    C --> D["Definers"]
    C --> E["Containers"]
    C --> F["Tests"]
    
    D --> G["enum"]
    D --> H["flag"]
    
    E --> I["struct"]
    E --> J["msg/cmsg/smsg"]
    E --> K["clogin/slogin"]
    
    I --> L["Fields"]
    J --> L
    K --> L
    
    L --> M["Declarations"]
    L --> N["If Statements"]
    L --> O["Optional Statements"]
    
    subgraph "Code Generation"
        P["Parser"]
        Q["Intermediate\nRepresentation"]
        R["Code Generator"]
    end
    
    A --> P
    P --> Q
    Q --> R
```

Sources: [wowm_language/src/spec/lang-spec.md:90-105]()

## Statements

Statements define the structures in the WOWM language. Each statement can optionally be followed by tags that provide additional metadata.

### Definer Statements

Definers (enums and flags) give names to integer values:

```
enum <name> : <basic_type> {
    <identifier> = <value>;
    <identifier> = <value>;
    ...
}
```

```
flag <name> : <basic_type> {
    <identifier> = <value>;
    <identifier> = <value>;
    ...
}
```

The difference between enums and flags:
- Enums can only have one value active at a time
- Flags can have multiple values active (bitwise OR)
- Flags can only use unsigned types

Allowed value formats:
- Integer: `22`
- Hexadecimal: `0xFF`
- Binary: `0b0101`
- String: `"\0AB"` (special case: `\0` is replaced with a zero byte)

Sources: [wowm_language/src/spec/lang-spec.md:124-154]()

### Container Statements

Containers define structures that hold fields:

```
<keyword> <name> [= <opcode>] {
    <declarations>
}
```

Container keywords:
- `struct` - A general-purpose structure
- `clogin` - Login message sent from client
- `slogin` - Login message sent from server
- `msg` - World message (bidirectional)
- `smsg` - World message sent from server
- `cmsg` - World message sent from client

All containers except `struct` require an opcode value.

Sources: [wowm_language/src/spec/lang-spec.md:159-186]()

### Declaration Syntax

Declarations define fields within containers:

```
[<upcast>]<type> <identifier> [= <constant_value>];
```

Where:
- `<upcast>` (optional) - Forces an enum to be sent as a different size
- `<type>` - Any built-in or user-defined type
- `<identifier>` - A legal identifier
- `<constant_value>` (optional) - Default value for padding fields

Sources: [wowm_language/src/spec/lang-spec.md:188-208]()

### If Statements

If statements provide conditional logic in container definitions:

```
if (<variable_name> <operator> <definer_enumerator>
    [|| <variable_name> <operator> <definer_enumerator>]*) {
    <declarations>
} [ else if (...) {
    <declarations>
}]* [ else {
    <declarations>
}]?
```

Where:
- `<variable_name>` - Name of a previously declared variable
- `<operator>` - Either `==`, `&`, or `!=`
- `<definer_enumerator>` - Valid enumerator in the type of `<variable_name>`

Restrictions:
- `!=` can't have `else if` or `||` options

Sources: [wowm_language/src/spec/lang-spec.md:209-233]()

### Optional Statements

Optional statements define fields that may or may not be present:

```
optional <identifier> {
    <declarations>
}
```

Optional statements can only occur as the last element of a message.

Sources: [wowm_language/src/spec/lang-spec.md:235-249]()

## WOWM to Code Generation Pipeline

```mermaid
flowchart TD
    A[".wowm Files"] --> B["Parser"]
    B --> C["Parsed Objects"]
    C --> D["Objects"]
    D --> E["Intermediate Representation"]
    
    E --> F["Login Messages"]
    E --> G["World Messages"]
    E --> H["Documentation"]
    E --> I["Wireshark Dissector"]
    
    subgraph "Language Entities"
        J["Built-in Types"]
        K["Definers (enum/flag)"]
        L["Containers (struct/msg)"]
        M["Tests"]
    end
    
    A --> J
    A --> K
    A --> L
    A --> M
```

Sources: [wowm_language/src/ir/introduction.md:1-13]()

## Test Statements

Tests validate message definitions by specifying expected values and byte representations:

```
test <name> {
    <field> = <value>;
    <field> = [<array_values>];
    <field> = {<subobject_fields>};
} [
    <bytes>
]
```

Where:
- `<name>` - Name of an existing container
- `<field>` - Field in the container
- `<value>` - Expected value for the field
- `<array_values>` - Values for array elements
- `<subobject_fields>` - Fields in a nested object
- `<bytes>` - Raw byte values sent over the network

Sources: [wowm_language/src/spec/lang-spec.md:251-276]()

## Tags System

Tags provide additional metadata for statements:

```
{
    <tag_name> = "<tag_value>";
    <tag_name> = "<tag_value>";
}
```

Tags can be applied to any statement and are used to provide version information, documentation, and other metadata.

Example:
```
cmsg CMSG_PLAYER_LOGIN = 0x3D {
    Guid guid;
} {
    versions = "1.12.1";
    status = "implemented";
}
```

Sources: [wowm_language/src/spec/lang-spec.md:106-123]()

## Special Types and Implementation Details

### Mask Types

Several specialized mask types exist for efficient transmission of specific data:

| Type | Description |
|------|-------------|
| `AuraMask` | Pattern of 32 or 64 bits for representing auras |
| `EnchantMask` | Pattern of 16 bits with 16-bit members (Wrath only) |
| `InspectTalentGearMask` | 32-bit pattern for talent gear inspection (Wrath only) |
| `CacheMask` | For client information |

Sources: [wowm_language/src/types/aura-mask.md:1-65](), [wowm_language/src/types/enchant-mask.md:1-5](), [wowm_language/src/types/inspect-talent-gear-mask.md:1-5]()

## Message Implementation Process

When implementing parsers for WOWM-defined messages, developers should:

1. Use the intermediate representation to generate language bindings
2. Implement different message types according to their protocol version
3. Handle both reading (server-side) and writing (client-side) functionality
4. Properly manage size calculations for messages
5. Implement bit masks and special types according to specifications

Sources: [wowm_language/src/ir/implementing_login.md:1-489](), [wowm_language/src/ir/implementing_world.md:1-131]()

## Library Structure Recommendations

When implementing a library based on WOWM definitions, consider:

- Organizing code by protocol version
- Separating login and world message handling
- Creating proper abstractions for enums, flags, and containers
- Implementing proper size calculation and serialization
- Providing utilities for common operations

```mermaid
classDiagram
    class "WOWM Parser" {
        +parse_file(filename)
        +generate_ir()
        +generate_code()
    }
    
    class "Container" {
        +name: String
        +opcode: int
        +fields: Declaration[]
        +read()
        +write()
        +size()
    }
    
    class "Definer" {
        +name: String
        +type: String
        +values: Map<String, int>
    }
    
    class "Declaration" {
        +type: Type
        +name: String
        +default_value: any
    }
    
    class "IfStatement" {
        +condition: Condition
        +true_branch: Declaration[]
        +false_branch: Declaration[]
    }
    
    "WOWM Parser" --> "Container" : generates
    "WOWM Parser" --> "Definer" : generates
    "Container" --> "Declaration" : contains
    "Container" --> "IfStatement" : contains
```

Sources: [wowm_language/src/ir/implementing_login.md:61-95](), [wowm_language/src/ir/implementing_world.md:111-130]()

## Conclusion

The WOWM language provides a powerful, declarative way to define World of Warcraft network message structures. By using this domain-specific language, developers can create consistent implementations of the WoW protocol across different programming languages and ensure compatibility between client and server implementations.

This specification serves as a reference for both using the WOWM language to define new message structures and implementing parsers/generators that process WOWM files.

---

# Page: Intermediate Representation

# Intermediate Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [intermediate_representation.json](intermediate_representation.json)
- [intermediate_representation_schema.json](intermediate_representation_schema.json)
- [wow_message_parser/src/doc_printer/container.rs](wow_message_parser/src/doc_printer/container.rs)
- [wow_message_parser/src/ir_printer/container.rs](wow_message_parser/src/ir_printer/container.rs)
- [wow_message_parser/src/ir_printer/definer.rs](wow_message_parser/src/ir_printer/definer.rs)
- [wow_message_parser/src/ir_printer/mod.rs](wow_message_parser/src/ir_printer/mod.rs)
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
- [wow_message_parser/src/wireshark_printer/mod.rs](wow_message_parser/src/wireshark_printer/mod.rs)
- [wow_message_parser/src/wireshark_printer/printer.rs](wow_message_parser/src/wireshark_printer/printer.rs)
- [wow_message_parser/src/wireshark_printer/types.rs](wow_message_parser/src/wireshark_printer/types.rs)
- [wow_message_parser/src/wowm_printer/mod.rs](wow_message_parser/src/wowm_printer/mod.rs)
- [wow_message_parser/tests/wireshark/enums.txt](wow_message_parser/tests/wireshark/enums.txt)
- [wow_message_parser/tests/wireshark/imports.txt](wow_message_parser/tests/wireshark/imports.txt)
- [wow_message_parser/tests/wireshark/parser.txt](wow_message_parser/tests/wireshark/parser.txt)
- [wow_message_parser/tests/wireshark/register.txt](wow_message_parser/tests/wireshark/register.txt)
- [wow_world_messages/src/world/shared/mod.rs](wow_world_messages/src/world/shared/mod.rs)
- [wow_world_messages/src/world/tbc/mod.rs](wow_world_messages/src/world/tbc/mod.rs)
- [wow_world_messages/src/world/tbc/opcodes.rs](wow_world_messages/src/world/tbc/opcodes.rs)
- [wow_world_messages/src/world/vanilla/mod.rs](wow_world_messages/src/world/vanilla/mod.rs)
- [wow_world_messages/src/world/vanilla/opcodes.rs](wow_world_messages/src/world/vanilla/opcodes.rs)
- [wow_world_messages/src/world/wrath/mod.rs](wow_world_messages/src/world/wrath/mod.rs)
- [wow_world_messages/src/world/wrath/opcodes.rs](wow_world_messages/src/world/wrath/opcodes.rs)
- [wowm_language/src/SUMMARY.md](wowm_language/src/SUMMARY.md)

</details>



The Intermediate Representation (IR) serves as the central component in the WoW Messages system, bridging the gap between `.wowm` message definitions and generated code libraries. This document explains how the IR is structured, how it's generated from `.wowm` files, and how it's used by the various code generators to produce Rust libraries for different World of Warcraft versions.

For information about the syntax of `.wowm` files, see [WOWM Language Specification](#2.1).
For information about the code generation process, see [Code Generation](#3.2).

## IR in the Processing Pipeline

The Intermediate Representation is a structured JSON format that represents all parsed message definitions with their fields, types, and metadata. It serves as the "source of truth" for the code generators and makes it possible to separate parsing logic from code generation.

```mermaid
flowchart TD
    subgraph "Input"
        wowm["WOWM Files (.wowm)"]
    end

    subgraph "Parsing"
        parser["Parser"]
        po["ParsedObjects"]
        objects["Objects"]
    end

    subgraph "IR Generation"
        irp["IR Printer"]
        ir["intermediate_representation.json"]
    end

    subgraph "Code Generation"
        rustprint["Rust Printer"]
        docprint["Documentation Printer"]
        wireprint["Wireshark Printer"]
    end

    subgraph "Output"
        rustcrate["Rust Crates"]
        docs["Documentation"]
        wirefiles["Wireshark Dissectors"]
    end

    wowm --> parser
    parser --> po
    po --> objects
    objects --> irp
    irp --> ir
    ir --> rustprint
    ir --> docprint
    ir --> wireprint
    rustprint --> rustcrate
    docprint --> docs
    wireprint --> wirefiles
```

Sources: [wow_message_parser/src/ir_printer/mod.rs](), [wow_message_parser/src/parser/types/objects/mod.rs]()

## IR Structure and Components

The Intermediate Representation is structured as a JSON document containing hierarchical definitions of all message components. The main sections include login messages, world messages, enums, flags, and update masks.

```mermaid
classDiagram
    class IntermediateRepresentation {
        version: VersionInfo
        login: LoginMessages
        world: WorldMessages
        vanilla_update_mask: UpdateMaskObjects[]
        tbc_update_mask: UpdateMaskObjects[]
        wrath_update_mask: UpdateMaskObjects[]
    }

    class VersionInfo {
        major: number
        minor: number 
        patch: number
    }

    class LoginMessages {
        flags: DefinerObject[]
        enums: DefinerObject[]
        structs: ContainerObject[]
    }

    class WorldMessages {
        flags: DefinerObject[]
        enums: DefinerObject[]
        structs: ContainerObject[]
    }

    class DefinerObject {
        name: string
        definer_type: "Enum"|"Flag"
        enumerators: EnumeratorObject[]
        integer_type: string
        tags: TagsObject
        objects_used_in: UsageInfo[]
        file_info: FileInfo
    }

    class ContainerObject {
        name: string
        object_type: ContainerType
        sizes: SizesInfo
        members: StructMember[]
        tags: TagsObject
        tests: TestCase[]
        file_info: FileInfo
    }

    class UpdateMaskObjects {
        name: string
        sizes: SizesInfo
        members: UpdateMaskMember[][]
        tags: TagsObject
        file_info: FileInfo
    }

    IntermediateRepresentation --> VersionInfo
    IntermediateRepresentation --> LoginMessages
    IntermediateRepresentation --> WorldMessages
    IntermediateRepresentation --> UpdateMaskObjects
    LoginMessages --> DefinerObject
    LoginMessages --> ContainerObject
    WorldMessages --> DefinerObject
    WorldMessages --> ContainerObject
```

Sources: [intermediate_representation.json](), [intermediate_representation_schema.json]()

### Key Components

1. **Containers**: Message structures that represent complete network messages or reusable component structures.
2. **Definers**: Enums and flags that define constants and bit flags used throughout the messages.
3. **Tags**: Version and feature metadata that indicates when each structure should be used.
4. **UpdateMasks**: Special data structures for efficiently transmitting changed object state.

## IR Generation Process

The IR generation process involves parsing `.wowm` files, constructing an in-memory representation, and then serializing it to JSON.

```mermaid
flowchart LR
    subgraph "WOWM Parsing"
        wowmfiles["WOWM Files"]
        parsedobj["ParsedObjects"]
        obj["Objects"]
    end

    subgraph "IR Conversion"
        ircont["containers_to_ir()"]
        irdef["definers_to_ir()"]
        irupdate["update_mask_to_ir()"]
        irjson["JSON Serialization"]
    end

    subgraph "Output"
        irfile["intermediate_representation.json"]
    end

    wowmfiles --> parsedobj
    parsedobj --> obj
    obj --> ircont
    obj --> irdef
    obj --> irupdate
    ircont --> irjson
    irdef --> irjson
    irupdate --> irjson
    irjson --> irfile
```

Sources: [wow_message_parser/src/ir_printer/container.rs](), [wow_message_parser/src/ir_printer/definer.rs](), [wow_message_parser/src/ir_printer/update_mask.rs]()

The process follows these steps:

1. Parse the `.wowm` files into `ParsedObjects`
2. Convert `ParsedObjects` to `Objects`, validating references and types
3. Convert `Objects` to IR components:
   - Containers (message structures)
   - Definers (enums and flags)
   - UpdateMasks (for tracking object changes)
4. Serialize the IR components to JSON

## Container Representation

Containers are the main message structures in the IR. They represent complete network messages or reusable component structures.

### Container Types

- **Struct**: Basic structure for organizing fields
- **CLogin/SLogin**: Login messages (Client/Server)
- **CMsg/SMsg**: World messages (Client/Server)
- **Msg**: Bidirectional messages

### Container Structure

Each container in the IR includes:

| Field | Description |
|-------|-------------|
| `name` | Name of the message/structure |
| `object_type` | Type of container (Struct, CMsg, SMsg, etc.) |
| `sizes` | Size information (min/max/constant) |
| `members` | Field definitions |
| `tags` | Version and feature tags |
| `tests` | Test cases for validation |
| `file_info` | Source file location |

Sources: [wow_message_parser/src/ir_printer/container.rs:102-127]()

## Definer Representation

Definers are enums and flags used throughout the messages.

### Definer Types

- **Enum**: Simple enumeration with mutually exclusive values
- **Flag**: Bit flags that can be combined

### Definer Structure

Each definer in the IR includes:

| Field | Description |
|-------|-------------|
| `name` | Name of the enum or flag |
| `definer_type` | Type (Enum or Flag) |
| `enumerators` | Individual values/options |
| `integer_type` | Underlying numeric type |
| `tags` | Version and feature tags |
| `objects_used_in` | Where this definer is used |
| `file_info` | Source file location |

Sources: [wow_message_parser/src/ir_printer/definer.rs]()

## Versioning in the IR

One of the critical aspects of the IR is its handling of different World of Warcraft protocol versions. Each structure includes version tags that indicate when it should be used.

```mermaid
flowchart TD
    subgraph "Version Tags"
        vtag["Version Tag"]
        vtag --> world["World Version"]
        vtag --> login["Login Version"]
        
        world --> all_world["All Versions"]
        world --> major["Major Version"]
        world --> specific_world["Specific Version"]
        
        login --> all_login["All Versions"]
        login --> specific_login["Specific Version"]
        
        major --> vanilla["Vanilla"]
        major --> tbc["The Burning Crusade"]
        major --> wrath["Wrath of the Lich King"]
        
        specific_login --> v2["Version 2"]
        specific_login --> v3["Version 3"]
        specific_login --> v5["Version 5"]
        specific_login --> v6["Version 6"]
        specific_login --> v7["Version 7"]
        specific_login --> v8["Version 8"]
    end
```

Sources: [intermediate_representation.json:117-130](), [intermediate_representation.json:206-214]()

### Version-specific Structures

The IR contains different definitions for the same message across different versions, allowing the code generators to produce version-specific code. For example, the `LoginResult` enum has different definitions for different login protocol versions:

```
LoginResult (Login Protocol Version 2-7):
- SUCCESS
- FAIL_UNKNOWN0
- ...
- FAIL_PARENTALCONTROL

LoginResult (Login Protocol Version 8):
- SUCCESS
- FAIL_UNKNOWN0
- ...
- FAIL_PARENTALCONTROL
- FAIL_LOCKED_ENFORCED
```

Sources: [intermediate_representation.json:633-672](), [intermediate_representation.json:814-825]()

## IR Usage in Code Generation

The IR serves as the input for various code generators (printers) that produce different outputs:

### Code Generation Process

```mermaid
flowchart LR
    subgraph "IR Source"
        ir["intermediate_representation.json"]
    end

    subgraph "Code Generation"
        subgraph "Rust Code"
            rp["RustPrinter"]
            login["wow_login_messages"]
            world["wow_world_messages"]
            base["wow_world_base"]
            items["wow_items"]
            spells["wow_spells"]
        end
        
        subgraph "Documentation"
            dp["DocPrinter"]
            docs["Markdown Docs"]
        end
        
        subgraph "Wireshark"
            wp["WiresharkPrinter"]
            dissector["Wireshark Dissectors"]
        end
    end

    ir --> rp
    ir --> dp
    ir --> wp
    
    rp --> login
    rp --> world
    rp --> base
    rp --> items
    rp --> spells
    
    dp --> docs
    wp --> dissector
```

Sources: [wow_message_parser/src/rust_printer/structs/print_common_impls/mod.rs](), [wow_message_parser/src/wireshark_printer/printer.rs](), [wow_message_parser/src/doc_printer/container.rs]()

Each printer processes the IR and generates code for its target:

1. **Rust Printer**: Generates Rust code for the messages, including serialization/deserialization logic.
2. **Documentation Printer**: Generates documentation about the messages in Markdown format.
3. **Wireshark Printer**: Generates Wireshark dissectors for protocol analysis.

## Simple IR Example

To understand the IR better, let's look at a simplified example of how a message is represented in the IR:

```json
{
  "name": "CMD_AUTH_LOGON_CHALLENGE_Client",
  "object_type": {
    "container_type_tag": "CLogin",
    "opcode": 0
  },
  "sizes": {
    "constant_sized": false,
    "minimum_size": 34,
    "maximum_size": 65
  },
  "members": [
    {
      "struct_member_tag": "Definition",
      "struct_member_content": {
        "name": "protocol_version",
        "data_type": {
          "data_type_tag": "Enum",
          "type_name": "ProtocolVersion",
          "integer_type": "U8"
        }
      }
    },
    // Other members...
  ],
  "tags": {
    "version": {
      "version_type_tag": "login",
      "version_type": {
        "login_version_tag": "all"
      }
    }
  }
}
```

The IR allows for a clean separation between parsing message definitions and generating code. It serves as a complete and structured representation of all the message types, making it easier to maintain and extend the codebase.

Sources: [intermediate_representation.json:77-116]()

## Working with the IR

For developers extending the WoW Messages system, understanding the IR is essential for:

1. **Adding New Message Types**: New message definitions need to be properly represented in the IR.
2. **Supporting New Versions**: Version-specific structures in the IR allow for handling different protocol versions.
3. **Creating New Code Generators**: New code generators can use the IR as input without having to understand the `.wowm` parsing logic.

The IR provides a stable and well-defined interface between the parsing system and the code generation system, making the codebase more maintainable and extensible.

---

# Page: Message Parser

# Message Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wow_message_parser/src/base_printer/data/mod.rs](wow_message_parser/src/base_printer/data/mod.rs)
- [wow_message_parser/src/base_printer/data/pet_names.rs](wow_message_parser/src/base_printer/data/pet_names.rs)
- [wow_message_parser/src/base_printer/data/spells/mod.rs](wow_message_parser/src/base_printer/data/spells/mod.rs)
- [wow_message_parser/src/base_printer/data/spells/tbc.rs](wow_message_parser/src/base_printer/data/spells/tbc.rs)
- [wow_message_parser/src/base_printer/data/spells/vanilla.rs](wow_message_parser/src/base_printer/data/spells/vanilla.rs)
- [wow_message_parser/src/base_printer/data/spells/wrath.rs](wow_message_parser/src/base_printer/data/spells/wrath.rs)
- [wow_message_parser/src/base_printer/mod.rs](wow_message_parser/src/base_printer/mod.rs)
- [wow_message_parser/src/doc_printer/definer.rs](wow_message_parser/src/doc_printer/definer.rs)
- [wow_message_parser/src/doc_printer/mod.rs](wow_message_parser/src/doc_printer/mod.rs)
- [wow_message_parser/src/error_printer/mod.rs](wow_message_parser/src/error_printer/mod.rs)
- [wow_message_parser/src/error_printer/writer.rs](wow_message_parser/src/error_printer/writer.rs)
- [wow_message_parser/src/file_info.rs](wow_message_parser/src/file_info.rs)
- [wow_message_parser/src/main.rs](wow_message_parser/src/main.rs)
- [wow_message_parser/src/parser/mod.rs](wow_message_parser/src/parser/mod.rs)
- [wow_message_parser/src/parser/types/definer.rs](wow_message_parser/src/parser/types/definer.rs)
- [wow_message_parser/src/parser/types/mod.rs](wow_message_parser/src/parser/types/mod.rs)
- [wow_message_parser/src/parser/types/parsed/parsed_tags.rs](wow_message_parser/src/parser/types/parsed/parsed_tags.rs)
- [wow_message_parser/src/parser/types/tags.rs](wow_message_parser/src/parser/types/tags.rs)
- [wow_message_parser/src/parser/types/test_case.rs](wow_message_parser/src/parser/types/test_case.rs)
- [wow_message_parser/src/parser/types/version.rs](wow_message_parser/src/parser/types/version.rs)
- [wow_message_parser/src/path_utils.rs](wow_message_parser/src/path_utils.rs)
- [wow_message_parser/src/rust_printer/mod.rs](wow_message_parser/src/rust_printer/mod.rs)
- [wow_message_parser/src/rust_printer/structs/mod.rs](wow_message_parser/src/rust_printer/structs/mod.rs)
- [wow_message_parser/src/rust_printer/structs/print_tests.rs](wow_message_parser/src/rust_printer/structs/print_tests.rs)
- [wow_message_parser/src/test.rs](wow_message_parser/src/test.rs)
- [wow_world_base/src/extended/shared/mod.rs](wow_world_base/src/extended/shared/mod.rs)
- [wow_world_base/src/extended/tbc/creature_family.rs](wow_world_base/src/extended/tbc/creature_family.rs)
- [wow_world_base/src/extended/tbc/trigger/triggers.rs](wow_world_base/src/extended/tbc/trigger/triggers.rs)
- [wow_world_base/src/extended/vanilla/creature_family.rs](wow_world_base/src/extended/vanilla/creature_family.rs)
- [wow_world_base/src/extended/vanilla/trigger/triggers.rs](wow_world_base/src/extended/vanilla/trigger/triggers.rs)
- [wow_world_base/src/extended/wrath/creature_family.rs](wow_world_base/src/extended/wrath/creature_family.rs)
- [wow_world_base/src/extended/wrath/trigger/triggers.rs](wow_world_base/src/extended/wrath/trigger/triggers.rs)

</details>



The Message Parser is the core component of the WoW Messages system responsible for parsing `.wowm` message definition files and generating code for different target languages and formats. It serves as the bridge between the human-readable domain-specific language (WOWM) and the generated output code that implements World of Warcraft network message handling. For information about the WOWM language specification itself, see [WOWM Language Specification](#2.1).

## Parser Architecture

The Message Parser is designed as a multi-stage pipeline that processes message definitions into various output formats. It consists of several key components working together to transform WoW message definitions into usable code.

```mermaid
flowchart TD
    subgraph "Input"
        WOWM[".wowm Files"]
    end
    
    subgraph "Parser Components"
        Parser["Parser<br>(AuthParser)"]
        ParsedObjects["ParsedObjects"]
        Objects["Objects"]
        IR["intermediate_representation.json"]
        
        Parser -->|"parse_file()"| ParsedObjects
        ParsedObjects -->|"into_objects()"| Objects
        Objects -->|"write_intermediate_representation()"| IR
    end
    
    subgraph "Code Generators"
        RustPrinter["rust_printer"]
        DocPrinter["doc_printer"]
        WiresharkPrinter["wireshark_printer"]
        BasePrinter["base_printer"]
    end
    
    subgraph "Output"
        RustCode["Rust Code<br>(Multiple Crates)"]
        Documentation["Documentation"]
        Wireshark["Wireshark Dissectors"]
        BaseData["Base Data<br>(Items, Spells, etc.)"]
    end
    
    WOWM --> Parser
    Objects --> RustPrinter
    Objects --> DocPrinter
    Objects --> WiresharkPrinter
    
    RustPrinter --> RustCode
    DocPrinter --> Documentation
    WiresharkPrinter --> Wireshark
    BasePrinter --> BaseData
```

Sources:
- [wow_message_parser/src/main.rs:114-149]()
- [wow_message_parser/src/parser/mod.rs:104-107]()
- [wow_message_parser/src/parser/types/objects.rs]()
- [wow_message_parser/src/ir_printer.rs]()

## Parsing Pipeline

The Message Parser's workflow involves several transformation steps that convert the raw WOWM definitions into usable code. The main processing pipeline is defined in the `main.rs` file and consists of the following steps:

```mermaid
sequenceDiagram
    participant WOWM as .wowm Files
    participant Parser as Parser Module
    participant ParsedObjs as ParsedObjects
    participant Objs as Objects
    participant IR as IR JSON
    participant Printers as Code Generators
    participant Output as Generated Files
    
    WOWM->>Parser: Load from directory
    Parser->>ParsedObjs: Parse syntax
    ParsedObjs->>Objs: Transform to semantic model
    Objs->>IR: Serialize to JSON
    
    Objs->>Printers: Feed to generators
    
    Printers-->>Output: Generate Rust code
    Printers-->>Output: Generate documentation
    Printers-->>Output: Generate Wireshark dissectors
    Printers-->>Output: Generate base types
```

Sources:
- [wow_message_parser/src/main.rs:122-149]()
- [wow_message_parser/src/ir_printer.rs]()

## Parser Components

The parser system is composed of several key modules that each handle different aspects of the parsing and code generation process:

| Component | Responsibility | Key Files |
|-----------|---------------|-----------|
| Parser | Parse WOWM files using Pest grammar | `parser/mod.rs` |
| ParsedObjects | Initial parsed representation | `parser/types/parsed/parsed_object.rs` |
| Objects | Semantically structured representation | `parser/types/objects.rs` |
| RustPrinter | Generate Rust code | `rust_printer/mod.rs` |
| DocPrinter | Generate documentation | `doc_printer/mod.rs` |
| WiresharkPrinter | Generate Wireshark dissectors | `wireshark_printer/mod.rs` |
| BasePrinter | Generate base utilities and data | `base_printer/mod.rs` |

Sources:
- [wow_message_parser/src/parser/mod.rs]()
- [wow_message_parser/src/rust_printer/mod.rs]()
- [wow_message_parser/src/doc_printer/mod.rs]()
- [wow_message_parser/src/wireshark_printer/mod.rs]()
- [wow_message_parser/src/base_printer/mod.rs]()

## WOWM Parsing Process

The parser uses the Pest parsing library to implement a PEG (Parsing Expression Grammar) parser for the WOWM language. The parsing process occurs in multiple stages:

1. **Lexical Analysis**: The Pest grammar in `auth.pest` defines the lexical structure of the WOWM language
2. **Syntax Parsing**: The `parse_file` function parses a WOWM file into a structured syntax tree
3. **Semantic Analysis**: The parsed syntax is converted into semantic `ParsedObjects`
4. **Object Transformation**: `ParsedObjects` are transformed into the final `Objects` representation

```mermaid
flowchart LR
    WOWMFile["WOWM File<br>(Text)"] --> PestParser["Pest Parser<br>(AuthParser)"]
    PestParser --> ParsedStatements["Parsed<br>Statements"]
    ParsedStatements --> ParsedObjects["ParsedObjects<br>(Initial Representation)"]
    ParsedObjects --> Objects["Objects<br>(Semantic Model)"]
    
    subgraph "Semantic Objects"
        Container["Containers<br>(structs, messages)"]
        Definer["Definers<br>(enums, flags)"]
        TestCase["Test Cases"]
    end
    
    Objects --> Container
    Objects --> Definer
    Objects --> TestCase
```

Sources:
- [wow_message_parser/src/parser/mod.rs:80-102]()
- [wow_message_parser/src/parser/mod.rs:104-107]()
- [wow_message_parser/src/parser/types/parsed/parsed_object.rs]()
- [wow_message_parser/src/parser/types/objects.rs]()

## Parsing Implementation Details

The parsing system handles various types of message definitions including containers (structs, messages), definers (enums, flags), and test cases. Each parsed object type is represented by specialized structures that capture their semantics.

### Key Parsing Functions

| Function | Purpose | File |
|----------|---------|------|
| `parse_file` | Parse a WOWM file into ParsedObjects | `parser/mod.rs` |
| `parse_contents` | Parse WOWM text content | `parser/mod.rs` |
| `parse_statements` | Parse individual statements | `parser/mod.rs` |
| `parse_struct` | Parse struct/message definitions | `parser/mod.rs` |
| `parse_enum` | Parse enum/flag definitions | `parser/mod.rs` |
| `parse_test` | Parse test case definitions | `parser/mod.rs` |

The parser also implements robust error handling to provide clear and actionable feedback when parsing fails:

```mermaid
flowchart TD
    ParsingError["Parsing Error"]
    
    ParsingError --> ComplexNotFound["Complex Type Not Found"]
    ParsingError --> RecursiveType["Recursive Type"]
    ParsingError --> MissingEnumerator["Missing Enumerator"]
    ParsingError --> EnumHasBitwiseAnd["Enum Has Bitwise And"]
    ParsingError --> FlagHasEquals["Flag Has Equals"]
    ParsingError --> NoVersions["No Versions"]
    ParsingError --> IncorrectOpcode["Incorrect Opcode"]
    ParsingError --> InvalidSelfSize["Invalid Self Size"]
    ParsingError --> InvalidDefinerValue["Invalid Definer Value"]
    
    ComplexNotFound --> ErrorPrinter["Error Printer"]
    RecursiveType --> ErrorPrinter
    MissingEnumerator --> ErrorPrinter
    EnumHasBitwiseAnd --> ErrorPrinter
    FlagHasEquals --> ErrorPrinter
    NoVersions --> ErrorPrinter
    IncorrectOpcode --> ErrorPrinter
    InvalidSelfSize --> ErrorPrinter
    InvalidDefinerValue --> ErrorPrinter
    
    ErrorPrinter --> ExitCode["Exit with Error Code"]
```

Sources:
- [wow_message_parser/src/parser/mod.rs:104-107]()
- [wow_message_parser/src/parser/mod.rs:274-373]()
- [wow_message_parser/src/parser/mod.rs:242-273]()
- [wow_message_parser/src/parser/mod.rs:567-648]()
- [wow_message_parser/src/error_printer/mod.rs]()

## Object Model

After parsing, the WOWM files are represented as a structured object model. The core abstractions in this model are:

### Containers
Represent message and struct definitions, containing fields and defining how data is structured.

### Definers
Represent enums and flags, defining value sets and bit flags used in messages.

### Tags
Represent metadata associated with objects, such as version information and comments.

```mermaid
classDiagram
    class Objects {
        containers: Vec~Container~
        enums: Vec~Definer~
        flags: Vec~Definer~
        tests: Vec~TestCase~
        get_tags_of_object()
        all_containers()
        all_definers()
    }
    
    class Container {
        name: String
        container_type: ContainerType
        members: Vec~StructMember~
        tags: ObjectTags
        file_info: FileInfo
    }
    
    class Definer {
        name: String
        definer_ty: DefinerType
        fields: Vec~DefinerField~
        basic_type: IntegerType
        tags: ObjectTags
        file_info: FileInfo
    }
    
    class ObjectTags {
        all_versions: AllVersions
        rust_versions: AllRustVersions
        comment: Option~TagString~
        compressed: bool
        is_test: bool
        skip: bool
    }
    
    Objects --> "many" Container
    Objects --> "many" Definer
    Container --> "1" ObjectTags
    Definer --> "1" ObjectTags
```

Sources:
- [wow_message_parser/src/parser/types/objects.rs]()
- [wow_message_parser/src/parser/types/container.rs]()
- [wow_message_parser/src/parser/types/definer.rs]()
- [wow_message_parser/src/parser/types/tags.rs]()

## Code Generation

The Message Parser generates several types of output from the parsed object model:

### Rust Code Generation

The `rust_printer` module generates Rust code implementations for containers and definers. It handles:

- Struct definitions
- Enum and flag definitions
- Read/write implementations
- Message traits
- Test cases

The generated code properly handles different WoW versions (Vanilla, TBC, Wrath) and supports both sync and async I/O.

```mermaid
flowchart TD
    Objects["Objects"] --> Structs["Structs"]
    Objects --> Enums["Enums"]
    Objects --> Flags["Flags"]
    
    Structs --> StructPrinter["print_struct()"]
    Enums --> EnumPrinter["print_enum()"]
    Flags --> FlagPrinter["print_flag()"]
    
    StructPrinter --> |"generates"| StructImpl["Struct Implementation<br>with Read/Write"]
    EnumPrinter --> |"generates"| EnumImpl["Enum Implementation<br>with TryFrom"]
    FlagPrinter --> |"generates"| FlagImpl["Flag Implementation<br>with bitflags!"]
    
    StructImpl --> Files["Generated Files"]
    EnumImpl --> Files
    FlagImpl --> Files
```

Sources:
- [wow_message_parser/src/rust_printer/mod.rs]()
- [wow_message_parser/src/rust_printer/structs/mod.rs]()
- [wow_message_parser/src/rust_printer/structs/print_tests.rs]()

### Documentation Generation

The `doc_printer` module generates Markdown documentation for all types defined in the WOWM files, including:

- Message and struct documentation
- Enum and flag value documentation
- Version support information
- Examples and usage notes

Sources:
- [wow_message_parser/src/doc_printer/mod.rs]()
- [wow_message_parser/src/doc_printer/container.rs]()
- [wow_message_parser/src/doc_printer/definer.rs]()

### Wireshark Dissector Generation

The system also generates Wireshark dissectors for packet analysis, allowing the inspection of WoW network traffic using standard tools.

### Base Data Generation

The `base_printer` module generates base game data structures like:

- Item definitions
- Spell definitions
- Game world data
- NPC and object definitions

Sources:
- [wow_message_parser/src/base_printer/mod.rs]()
- [wow_message_parser/src/base_printer/data/items.rs]()
- [wow_message_parser/src/base_printer/data/spells/mod.rs]()

## Version Support

The parser handles multiple versions of the World of Warcraft protocol, tracking which objects are available in which versions. This is managed through the tagging system:

```mermaid
classDiagram
    class AllVersions {
        <<enumeration>>
        Login(BTreeSet~LoginVersion~)
        World(BTreeSet~WorldVersion~)
    }
    
    class LoginVersion {
        <<enumeration>>
        Specific(u8)
        All
    }
    
    class WorldVersion {
        <<enumeration>>
        Major(u8)
        Minor(u8, u8)
        Patch(u8, u8, u8)
        Exact(u8, u8, u8, u16)
        All
        overlaps(other: WorldVersion)
        covers(other: WorldVersion)
    }
    
    class MajorWorldVersion {
        <<enumeration>>
        Vanilla
        BurningCrusade
        Wrath
        module_name()
        update_mask()
    }
    
    AllVersions --> LoginVersion
    AllVersions --> WorldVersion
    WorldVersion --> MajorWorldVersion : tries to convert to
```

Sources:
- [wow_message_parser/src/parser/types/version.rs]()
- [wow_message_parser/src/parser/types/parsed/parsed_tags.rs]()
- [wow_message_parser/src/parser/types/tags.rs]()

## Tests and Validation

The parser includes a comprehensive test suite to ensure correct functionality. Tests validate:

- Parsing of different message types
- Error handling
- Code generation
- Encoder/decoder round-trip tests

Sources:
- [wow_message_parser/src/test.rs]()
- [wow_message_parser/src/rust_printer/structs/print_tests.rs]()

## Conclusion

The Message Parser forms the foundation of the WoW Messages system, translating the human-readable WOWM language into functional code that can handle World of Warcraft network protocols. It provides a robust and extensible system for working with WoW network messages across multiple game versions, with support for both synchronous and asynchronous I/O patterns.

---

# Page: Parser Workflow

# Parser Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wow_message_parser/src/doc_printer/definer.rs](wow_message_parser/src/doc_printer/definer.rs)
- [wow_message_parser/src/doc_printer/mod.rs](wow_message_parser/src/doc_printer/mod.rs)
- [wow_message_parser/src/error_printer/mod.rs](wow_message_parser/src/error_printer/mod.rs)
- [wow_message_parser/src/error_printer/writer.rs](wow_message_parser/src/error_printer/writer.rs)
- [wow_message_parser/src/file_info.rs](wow_message_parser/src/file_info.rs)
- [wow_message_parser/src/main.rs](wow_message_parser/src/main.rs)
- [wow_message_parser/src/parser/mod.rs](wow_message_parser/src/parser/mod.rs)
- [wow_message_parser/src/parser/stats/mod.rs](wow_message_parser/src/parser/stats/mod.rs)
- [wow_message_parser/src/parser/stats/tbc_messages.rs](wow_message_parser/src/parser/stats/tbc_messages.rs)
- [wow_message_parser/src/parser/stats/vanilla_messages.rs](wow_message_parser/src/parser/stats/vanilla_messages.rs)
- [wow_message_parser/src/parser/stats/wrath_messages.rs](wow_message_parser/src/parser/stats/wrath_messages.rs)
- [wow_message_parser/src/parser/types/definer.rs](wow_message_parser/src/parser/types/definer.rs)
- [wow_message_parser/src/parser/types/mod.rs](wow_message_parser/src/parser/types/mod.rs)
- [wow_message_parser/src/parser/types/parsed/parsed_tags.rs](wow_message_parser/src/parser/types/parsed/parsed_tags.rs)
- [wow_message_parser/src/parser/types/tags.rs](wow_message_parser/src/parser/types/tags.rs)
- [wow_message_parser/src/parser/types/test_case.rs](wow_message_parser/src/parser/types/test_case.rs)
- [wow_message_parser/src/parser/types/version.rs](wow_message_parser/src/parser/types/version.rs)
- [wow_message_parser/src/path_utils.rs](wow_message_parser/src/path_utils.rs)
- [wow_message_parser/src/rust_printer/mod.rs](wow_message_parser/src/rust_printer/mod.rs)
- [wow_message_parser/src/rust_printer/structs/mod.rs](wow_message_parser/src/rust_printer/structs/mod.rs)
- [wow_message_parser/src/rust_printer/structs/print_tests.rs](wow_message_parser/src/rust_printer/structs/print_tests.rs)
- [wow_message_parser/src/test.rs](wow_message_parser/src/test.rs)
- [wow_world_messages/src/helper/tbc/opcode_to_name.rs](wow_world_messages/src/helper/tbc/opcode_to_name.rs)
- [wow_world_messages/src/helper/vanilla/opcode_to_name.rs](wow_world_messages/src/helper/vanilla/opcode_to_name.rs)
- [wow_world_messages/src/helper/wrath/opcode_to_name.rs](wow_world_messages/src/helper/wrath/opcode_to_name.rs)

</details>



This page documents the workflow of the wow_message_parser system, explaining how it processes `.wowm` files through parsing, validation, and code generation to produce the various output libraries. For information about the language itself, see [WOWM Language Specification](#2.1). For details about the intermediate representation, see [Intermediate Representation](#2.2).

## Overview of the Parser Workflow

The wow_message_parser is responsible for converting message definitions written in the WOWM domain-specific language into usable Rust code. The parser follows a multi-stage pipeline that includes parsing input files, creating intermediate data structures, validating the definitions, and generating the final output code.

```mermaid
flowchart TD
    subgraph "Input Files"
        WOWM[".wowm files"]
    end

    subgraph "Parser System"
        Parse["parse_file()"]
        Objects["ParsedObjects"]
        ValidObjs["Objects"]
        IR["Intermediate Representation"]
        CodeGen["Code Generation"]
    end

    subgraph "Generated Output"
        RustCode["Rust Libraries"]
        Wireshark["Wireshark Dissectors"]
        Docs["Documentation"]
    end

    WOWM --> Parse
    Parse --> Objects
    Objects --> ValidObjs
    ValidObjs --> IR
    IR --> CodeGen
    CodeGen --> RustCode
    CodeGen --> Wireshark
    CodeGen --> Docs
    
    class Parse,Objects,ValidObjs,IR,CodeGen emphasis;
```

Sources: [wow_message_parser/src/main.rs:114-120](), [wow_message_parser/src/parser/mod.rs:80-107]()

## Parsing Process

The first stage of the workflow involves reading and parsing `.wowm` files using the Pest parser library. The parsing process handles the syntax of the WOWM language and creates initial data structures.

```mermaid
flowchart LR
    subgraph "File Loading"
        WOWMFiles[".wowm Files"]
        ReadFile["read_to_string()"]
    end

    subgraph "Pest Parser"
        AuthParser["AuthParser::parse()"]
        CommandExtract["extract commands"]
        StatementExtract["extract statements"]
    end

    subgraph "Parsed Structures"
        ParseCmd["parse_commands()"]
        ParseStmt["parse_statements()"]
        ParsedObjs["ParsedObjects"]
    end

    WOWMFiles --> ReadFile
    ReadFile --> AuthParser
    AuthParser --> CommandExtract
    AuthParser --> StatementExtract
    CommandExtract --> ParseCmd
    StatementExtract --> ParseStmt
    ParseCmd --> ParseStmt
    ParseStmt --> ParsedObjs
```

Sources: [wow_message_parser/src/parser/mod.rs:104-107](), [wow_message_parser/src/parser/mod.rs:80-102](), [wow_message_parser/src/main.rs:122-127]()

### Loading and Parsing Files

The parser begins by loading all `.wowm` files from the login and world directories. Each file is read and passed to the parser:

1. The `load_files()` function iterates through all `.wowm` files in the specified directories
2. Each file is passed to `parse_file()`, which reads the file contents and passes them to `parse_contents()`
3. The `parse_contents()` function uses the Pest parser to parse the file according to the grammar defined in `auth.pest`
4. The parsed content is then processed to extract commands and statements

Sources: [wow_message_parser/src/main.rs:122-127](), [wow_message_parser/src/parser/mod.rs:104-107](), [wow_message_parser/src/parser/mod.rs:80-102](), [wow_message_parser/src/main.rs:262-270]()

### Parsing Statements

After the initial parsing, the parser processes the extracted statements to create `ParsedObjects`. This involves handling different types of statements:

- **Descriptive Comments**: Comments that describe the entities
- **Definers**: Enum and flag definitions
- **Containers**: Structs and messages (CMSG, SMSG, etc.)
- **Tests**: Test cases for the entities

The parser creates appropriate objects for each type of statement, adding them to the `ParsedObjects` collection.

```mermaid
flowchart TB
    subgraph "Statement Types"
        DescComment["Descriptive Comments"]
        Definer["Definer (enum/flag)"]
        Container["Container (struct/message)"]
        Test["Test Case"]
    end

    subgraph "Parser Functions"
        ParseEnum["parse_enum()"]
        ParseFlag["parse_enum()"]
        ParseStruct["parse_struct()"]
        ParseTest["parse_test()"]
    end

    subgraph "ParsedObjects"
        Enums["enums"]
        Flags["flags"]
        Structs["structs"]
        Messages["messages"]
        Tests["tests"]
    end

    DescComment --> ParseEnum
    DescComment --> ParseStruct
    Definer --> ParseEnum
    Definer --> ParseFlag
    Container --> ParseStruct
    Test --> ParseTest

    ParseEnum --> Enums
    ParseFlag --> Flags
    ParseStruct --> Structs
    ParseStruct --> Messages
    ParseTest --> Tests
```

Sources: [wow_message_parser/src/parser/mod.rs:109-291]()

## Object Creation and Validation

After parsing, the `ParsedObjects` are converted into `Objects`, which provides a strongly-typed representation of the parsed entities. This conversion includes validating the parsed data to ensure correctness.

### Converting ParsedObjects to Objects

The conversion process includes:

1. Converting parsed tags into object tags
2. Converting parsed definers (enums and flags) into typed definers
3. Converting parsed containers (structs and messages) into typed containers
4. Converting parsed test cases into typed test cases

During this conversion, various validations are performed to ensure the correctness of the data.

```mermaid
flowchart LR
    subgraph "ParsedObjects"
        PE["ParsedEnums"]
        PF["ParsedFlags"]
        PC["ParsedContainers"]
        PT["ParsedTests"]
    end

    subgraph "Conversion Process"
        CE["Convert Enums"]
        CF["Convert Flags"]
        CC["Convert Containers"]
        CT["Convert Tests"]
        Valid["Validation"]
    end

    subgraph "Objects"
        E["Enums"]
        F["Flags"]
        C["Containers"]
        T["Tests"]
    end

    PE --> CE --> Valid --> E
    PF --> CF --> Valid --> F
    PC --> CC --> Valid --> C
    PT --> CT --> Valid --> T
```

Sources: [wow_message_parser/src/main.rs:128](), [wow_message_parser/src/parser/types/parsed/parsed_object.rs]()

### Validation Process

The validation process includes checking for various errors:

- Type validation (complex types, recursive types)
- Value validation (duplicate values, invalid values)
- Version validation (overlapping versions, missing versions)
- Opcode validation (correct opcodes for messages)
- Field validation (duplicate field names)

If any validation fails, the parser will report an error with a specific error code.

Sources: [wow_message_parser/src/error_printer/mod.rs:11-32](), [wow_message_parser/src/parser/stats/mod.rs:91-130]()

## Intermediate Representation and Code Generation

After creating and validating the `Objects`, the parser generates an intermediate representation (IR) in JSON format. This IR serves as the source of truth for the code generation process.

### Creating the Intermediate Representation

The intermediate representation is a JSON structure that contains all the information needed to generate code. It includes:

- Message definitions
- Enum and flag definitions
- Type information
- Version information
- Opcode mappings

```mermaid
flowchart TD
    Objects["Objects"] --> IR["write_intermediate_representation()"]
    IR --> JSON["intermediate_representation.json"]
    
    subgraph "Intermediate Representation"
        JSON --> MessageDefs["Message Definitions"]
        JSON --> EnumDefs["Enum/Flag Definitions"]
        JSON --> TypeInfo["Type Information"]
        JSON --> VersionInfo["Version Information"]
        JSON --> OpcodeInfo["Opcode Mappings"]
    end
```

Sources: [wow_message_parser/src/main.rs:138](), [wow_message_parser/src/ir_printer.rs]()

### Code Generation

The final stage of the parser workflow is code generation. The parser generates several types of outputs:

1. **Rust Libraries**: Generated Rust code for login messages, world messages, and base types
2. **Wireshark Dissectors**: Generated Lua code for Wireshark packet analysis
3. **Documentation**: Generated documentation for the message formats

This process involves various printer components that use the `Objects` to generate code:

```mermaid
flowchart LR
    subgraph "Objects"
        O["Objects"]
    end

    subgraph "Code Generation"
        MT["print_main_types()"]
        LO["write_login_opcodes()"]
        WO["write_world_opcodes()"]
        WS["wireshark_printer::print_wireshark()"]
        UM["print_update_mask()"]
        RW["print_read_write_base_structs()"]
        ON["print_opcode_to_name()"]
        MS["print_message_stats()"]
    end

    subgraph "Generated Code"
        RL["Rust Libraries"]
        WD["Wireshark Dissectors"]
        Doc["Documentation"]
        Stats["Message Statistics"]
    end

    O --> MT --> RL
    O --> LO --> RL
    O --> WO --> RL
    O --> WS --> WD
    O --> UM --> RL
    O --> RW --> RL
    O --> ON --> RL
    O --> MS --> Stats
```

Sources: [wow_message_parser/src/main.rs:130-148](), [wow_message_parser/src/rust_printer/mod.rs:1-64]()

## Printer Components

The parser includes various printer components responsible for generating different parts of the output:

1. **Rust Printer**: Generates Rust code for structs, enums, flags, etc.
2. **Wireshark Printer**: Generates Wireshark dissector code
3. **Documentation Printer**: Generates documentation for the message formats
4. **Opcode Printer**: Generates opcode mappings for login and world messages
5. **Base Printer**: Generates base types and utility functions

Each printer component takes the `Objects` as input and produces specific output files.

```mermaid
flowchart TD
    subgraph "Printer Components"
        RP["Rust Printer"]
        WP["Wireshark Printer"]
        DP["Documentation Printer"]
        OP["Opcode Printer"]
        BP["Base Printer"]
    end

    subgraph "Generated Files"
        RC["Rust Structs, Enums, Flags"]
        WD["Wireshark Dissectors"]
        Doc["Documentation"]
        OM["Opcode Mappings"]
        BT["Base Types and Utilities"]
    end

    RP --> RC
    WP --> WD
    DP --> Doc
    OP --> OM
    BP --> BT
```

Sources: [wow_message_parser/src/rust_printer/mod.rs:3-8](), [wow_message_parser/src/wireshark_printer.rs](), [wow_message_parser/src/doc_printer/mod.rs]()

## Version Support

The parser supports multiple versions of World of Warcraft protocols:

- **Vanilla (1.12)**
- **The Burning Crusade (2.4.3)**
- **Wrath of the Lich King (3.3.5)**

Each message definition in the `.wowm` files includes version tags that specify which game versions it applies to. The parser uses these version tags to generate version-specific code.

```mermaid
flowchart TD
    subgraph "Version System"
        VT["Version Tags"]
        LV["Login Versions"]
        WV["World Versions"]
        AV["All Versions"]
    end

    subgraph "World Versions"
        Van["Vanilla (1.12)"]
        TBC["The Burning Crusade (2.4.3)"]
        Wrath["Wrath of the Lich King (3.3.5)"]
    end

    VT --> LV
    VT --> WV
    WV --> Van
    WV --> TBC
    WV --> Wrath
    LV --> AV
    WV --> AV
```

Sources: [wow_message_parser/src/parser/types/version.rs:8-10](), [wow_message_parser/src/parser/types/tags.rs:12-77]()

## Error Handling and Validation

The parser includes robust error handling and validation to ensure the correctness of the generated code. When errors are detected, the parser provides specific error messages and error codes.

### Validation Checks

The parser performs various validation checks, including:

1. **Type Validation**: Ensuring types are correctly defined and referenced
2. **Value Validation**: Checking for duplicate or invalid values
3. **Version Validation**: Verifying version tags are correctly specified
4. **Opcode Validation**: Ensuring opcodes are correctly defined for messages
5. **Field Validation**: Checking for duplicate field names

### Error Reporting

When validation fails, the parser reports errors with specific error codes and descriptive messages. In test mode, it emits error codes for automated testing, while in normal mode, it prints detailed error messages.

```mermaid
flowchart TD
    subgraph "Validation Error Types"
        TE["Type Errors"]
        VE["Value Errors"]
        VVE["Version Errors"]
        OE["Opcode Errors"]
        FE["Field Errors"]
    end

    subgraph "Error Handling"
        EP["error_printer"]
        EW["ErrorWriter"]
        EC["Error Codes"]
    end

    subgraph "Output"
        EM["Error Messages"]
        Exit["Exit Code"]
    end

    TE --> EP
    VE --> EP
    VVE --> EP
    OE --> EP
    FE --> EP
    EP --> EW
    EW --> EM
    EP --> EC
    EC --> Exit
```

Sources: [wow_message_parser/src/error_printer/mod.rs:11-32](), [wow_message_parser/src/error_printer/mod.rs:34-46]()

## Message Statistics

As a final step in the parser workflow, the system generates statistics about the parsed messages. These statistics help track which messages are implemented and which need more work.

### Statistics Collection

The parser collects information about:

- Implemented messages
- Missing messages
- Message test coverage
- Opcodes that are not yet implemented

This information is used to track the completeness of the message definitions and guide future development.

```mermaid
flowchart TD
    subgraph "Message Data"
        VM["Vanilla Messages"]
        TM["TBC Messages"]
        WM["Wrath Messages"]
    end

    subgraph "Stats Processing"
        GD["get_data_for()"]
        PMD["print_missing_definitions()"]
        SF["stats_for()"]
    end

    subgraph "Stats Output"
        Missing["Missing Definitions"]
        Coverage["Test Coverage"]
        Implementation["Implementation Status"]
    end

    VM --> GD
    TM --> GD
    WM --> GD
    GD --> PMD --> Missing
    GD --> SF --> Coverage
    SF --> Implementation
```

Sources: [wow_message_parser/src/parser/stats/mod.rs:91-130](), [wow_message_parser/src/parser/stats/mod.rs:132-175]()

## Conclusion

The Parser Workflow is a complex multi-stage process that transforms WOWM definitions into usable Rust code. The workflow includes:

1. Loading and parsing WOWM files
2. Creating and validating strongly-typed objects
3. Generating an intermediate representation
4. Producing various outputs including Rust code, Wireshark dissectors, and documentation

This structured workflow ensures that the generated code is correct, consistent, and efficient, providing a solid foundation for implementing World of Warcraft protocol handling in Rust.

Sources: [wow_message_parser/src/main.rs:114-148]()

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wow_login_messages/src/logon/version_2/opcodes.rs](wow_login_messages/src/logon/version_2/opcodes.rs)
- [wow_login_messages/src/logon/version_2/realm_flag.rs](wow_login_messages/src/logon/version_2/realm_flag.rs)
- [wow_login_messages/src/logon/version_3/opcodes.rs](wow_login_messages/src/logon/version_3/opcodes.rs)
- [wow_login_messages/src/logon/version_5/opcodes.rs](wow_login_messages/src/logon/version_5/opcodes.rs)
- [wow_login_messages/src/logon/version_6/opcodes.rs](wow_login_messages/src/logon/version_6/opcodes.rs)
- [wow_login_messages/src/logon/version_7/opcodes.rs](wow_login_messages/src/logon/version_7/opcodes.rs)
- [wow_login_messages/src/logon/version_8/account_flag.rs](wow_login_messages/src/logon/version_8/account_flag.rs)
- [wow_login_messages/src/logon/version_8/cmd_auth_logon_challenge_server.rs](wow_login_messages/src/logon/version_8/cmd_auth_logon_challenge_server.rs)
- [wow_login_messages/src/logon/version_8/cmd_auth_logon_proof_client.rs](wow_login_messages/src/logon/version_8/cmd_auth_logon_proof_client.rs)
- [wow_login_messages/src/logon/version_8/opcodes.rs](wow_login_messages/src/logon/version_8/opcodes.rs)
- [wow_login_messages/src/logon/version_8/realm.rs](wow_login_messages/src/logon/version_8/realm.rs)
- [wow_login_messages/src/logon/version_8/realm_flag.rs](wow_login_messages/src/logon/version_8/realm_flag.rs)
- [wow_login_messages/src/logon/version_8/security_flag.rs](wow_login_messages/src/logon/version_8/security_flag.rs)
- [wow_message_parser/src/rust_printer/enums.rs](wow_message_parser/src/rust_printer/enums.rs)
- [wow_message_parser/src/rust_printer/flags.rs](wow_message_parser/src/rust_printer/flags.rs)
- [wow_message_parser/src/rust_printer/opcodes.rs](wow_message_parser/src/rust_printer/opcodes.rs)
- [wow_message_parser/src/rust_printer/structs/print_new_types.rs](wow_message_parser/src/rust_printer/structs/print_new_types.rs)
- [wow_message_parser/tests/flag_if_else_if.txt](wow_message_parser/tests/flag_if_else_if.txt)
- [wow_message_parser/tests/simple_flag.txt](wow_message_parser/tests/simple_flag.txt)
- [wow_message_parser/tests/simple_if_flag.txt](wow_message_parser/tests/simple_if_flag.txt)

</details>



This page documents the code generation system in wow_messages, which transforms the `.wowm` message definitions into usable Rust code. The code generator is responsible for creating type-safe, efficient, and feature-complete implementations of World of Warcraft network protocol messages.

For information about the intermediate representation that feeds the code generation system, see [Intermediate Representation](#2.2). For details on how these messages are parsed from `.wowm` files, see [Parser Workflow](#3.1).

## Overview

The code generation subsystem takes the parsed intermediate representation of message definitions and outputs Rust source code files that implement the World of Warcraft message protocol. The generated code includes message structures, enumerations, flags, opcodes, and all necessary read/write functionality with proper error handling.

The code generator creates several types of output:

- **Message structures** - Rust structs representing protocol messages
- **Enumerations** - For typed values with discrete options
- **Flags** - For bitfield-like structures
- **Opcodes** - For message identification
- **Serialization/deserialization** - Functions to read and write messages

The generated code provides support for both synchronous and asynchronous I/O via feature flags, and handles different World of Warcraft versions with appropriate conditional code.

Sources: [wow_message_parser/src/rust_printer/opcodes.rs:17-37](), [wow_message_parser/src/rust_printer/structs/print_new_types.rs:12-47]()

## Code Generation Architecture

```mermaid
flowchart TB
    subgraph "Intermediate Representation"
        IR["IR Data Structures"]
    end

    subgraph "Code Generators"
        RP["RustPrinter"]
        EP["EnumPrinter"]
        FP["FlagPrinter"]
        SP["StructPrinter"]
        OP["OpcodePrinter"]
        CPP["CommonPrinterParts"]
        NTP["NewTypesPrinter"]
    end

    subgraph "Generated Code"
        MSG["Message Structs"]
        ENUM["Enumerations"]
        FLAG["Flags"]
        OPC["Opcode Handlers"]
        COMM["Common Traits"]
    end

    IR --> RP
    RP --> EP
    RP --> FP
    RP --> SP
    RP --> OP
    RP --> NTP
    
    EP --> ENUM
    FP --> FLAG
    SP --> MSG
    OP --> OPC
    CPP --> COMM
    NTP --> MSG
    
    style IR fill:#f5f5f5,stroke:#333,stroke-width:2px
    style RP fill:#f5f5f5,stroke:#333,stroke-width:2px
```

The code generator architecture consists of specialized printer components that convert the intermediate representation into specific code artifacts. The `RustPrinter` coordinates specialized printers for different kinds of output.

Sources: [wow_message_parser/src/rust_printer/enums.rs:12-38](), [wow_message_parser/src/rust_printer/flags.rs:11-33](), [wow_message_parser/src/rust_printer/opcodes.rs:17-67]()

## Code Generation Process

```mermaid
sequenceDiagram
    participant IR as "Intermediate Representation"
    participant Generator as "Code Generator"
    participant Printer as "Type-Specific Printer"
    participant Writer as "Writer"
    participant Output as "Generated Files"
    
    IR->>Generator: Provide container/definer definitions
    Generator->>Printer: Pass objects for generation
    
    alt Enum Generation
        Printer->>Writer: Generate enum declaration
        Printer->>Writer: Generate common impls
        Printer->>Writer: Generate try_from conversions
    else Flag Generation
        Printer->>Writer: Generate flag declaration
        Printer->>Writer: Generate bitwise operations
        Printer->>Writer: Generate helpers (is_x, set_x)
    else Struct Generation
        Printer->>Writer: Generate struct declaration
        Printer->>Writer: Generate read/write methods
        Printer->>Writer: Generate size calculation
    else Opcode Generation
        Printer->>Writer: Generate opcode enum
        Printer->>Writer: Generate read opcodes method
        Printer->>Writer: Generate message traits
    end
    
    Writer->>Output: Write generated code to files
```

The code generation process begins by processing the intermediate representation through a series of specialized printers that generate different aspects of the message code. Each printer focuses on specific data types and functionality, while a coordinating system ensures the final code is coherent and complete.

Sources: [wow_message_parser/src/rust_printer/structs/print_new_types.rs:12-512](), [wow_message_parser/src/rust_printer/enums.rs:39-200]()

## Generated Code Types

### Message Structures

The generator creates Rust structures that represent the message formats defined in the `.wowm` files. These can range from simple message structures to complex ones with conditional fields.

For example, a login challenge message is generated with all its fields, proper documentation, and serialization methods:

```
pub enum CMD_AUTH_LOGON_CHALLENGE_Server {
    Success {
        crc_salt: [u8; 16],
        generator: Vec<u8>,
        large_safe_prime: Vec<u8>,
        salt: [u8; 32],
        security_flag: CMD_AUTH_LOGON_CHALLENGE_Server_SecurityFlag,
        server_public_key: [u8; 32],
    },
    FailUnknown0,
    FailUnknown1,
    // ...other variants
}
```

Sources: [wow_login_messages/src/logon/version_8/cmd_auth_logon_challenge_server.rs:41-66](), [wow_login_messages/src/logon/version_8/cmd_auth_logon_proof_client.rs:31-37]()

### Flag Types

Bitfield-like structures are generated as `Flag` types with helper methods for checking, setting, and clearing individual bits:

```mermaid
classDiagram
    class SecurityFlag {
        inner: u8
        +new(inner: u8) SecurityFlag
        +empty() SecurityFlag
        +is_empty() bool
        +is_pin() bool
        +new_pin() SecurityFlag
        +set_pin() SecurityFlag
        +clear_pin() SecurityFlag
        ... more flag methods ...
        +as_int() u8
    }
    
    class RealmFlag {
        inner: u8
        +new(inner: u8) RealmFlag
        +empty() RealmFlag
        +is_empty() bool
        +is_invalid() bool
        +new_invalid() RealmFlag
        ... more flag methods ...
        +as_int() u8
    }
```

Flag types include methods for each bit flag with operations to check, set, and clear the flag. They also provide bitwise operations and conversions to/from integer types.

Sources: [wow_login_messages/src/logon/version_8/security_flag.rs:1-102](), [wow_login_messages/src/logon/version_8/account_flag.rs:1-97]()

### Complex Conditionals

The generator handles complex conditional structures in the `.wowm` definition and produces Rust enums and nested types to represent them:

```mermaid
flowchart TD
    FlagIfElseIf["FlagIfElseIf"]
    FlagIfElseIf_UpdateFlag["FlagIfElseIf_UpdateFlag"]
    FlagIfElseIf_UpdateFlag_OneIf["FlagIfElseIf_UpdateFlag_OneIf"]
    FlagIfElseIf_SimpleFlag["FlagIfElseIf_SimpleFlag"]
    
    FlagIfElseIf --> FlagIfElseIf_UpdateFlag
    FlagIfElseIf_UpdateFlag --> FlagIfElseIf_UpdateFlag_OneIf
    FlagIfElseIf_UpdateFlag_OneIf --> |"TwoElseif variant"| FlagIfElseIf_SimpleFlag
```

The system generates nested types to represent complex conditional structures in the protocol, including if-else-if chains and nested conditions.

Sources: [wow_message_parser/tests/flag_if_else_if.txt:28-422](), [wow_message_parser/tests/simple_if_flag.txt:15-162]()

## Opcode Handling

```mermaid
classDiagram
    class ClientOpcodeMessage {
        +write_into_vec(w: impl Write) Result
        +read(r: R) Result~Self, ExpectedOpcodeError~
        +tokio_read(r: R) Result~Self, ExpectedOpcodeError~
        +astd_read(r: R) Result~Self, ExpectedOpcodeError~
    }
    
    class ServerOpcodeMessage {
        +write_into_vec(w: impl Write) Result
        +read(r: R) Result~Self, ExpectedOpcodeError~
        +tokio_read(r: R) Result~Self, ExpectedOpcodeError~
        +astd_read(r: R) Result~Self, ExpectedOpcodeError~
    }
    
    CMD_AUTH_LOGON_CHALLENGE_Client --> ClientOpcodeMessage : From
    CMD_AUTH_LOGON_PROOF_Client --> ClientOpcodeMessage : From
    CMD_REALM_LIST_Client --> ClientOpcodeMessage : From
    
    CMD_AUTH_LOGON_CHALLENGE_Server --> ServerOpcodeMessage : From
    CMD_AUTH_LOGON_PROOF_Server --> ServerOpcodeMessage : From
    CMD_REALM_LIST_Server --> ServerOpcodeMessage : From
```

The code generator creates opcode handling structures that act as wrappers for individual message types. These provide uniform interfaces for reading and writing messages based on their opcodes, with support for different I/O paradigms (sync, tokio, async-std).

Sources: [wow_login_messages/src/logon/version_8/opcodes.rs:7-147](), [wow_login_messages/src/logon/version_3/opcodes.rs:7-84]()

## Serialization and Deserialization

Every generated message includes methods for serialization (`write_into_vec`) and deserialization (`read`, `tokio_read`, `astd_read`):

```mermaid
flowchart LR
    subgraph "Message Serialization"
        W["write_into_vec()"]
        WUC["write_unencrypted_client()"]
        WEC["write_encrypted_client()"]
    end
    
    subgraph "Message Deserialization"
        RI["read_inner()"]
        RTI["tokio_read_inner()"]
        ATI["astd_read_inner()"]
    end
    
    subgraph "Public API"
        R["read()"]
        TR["tokio_read()"]
        AR["astd_read()"]
        Write["write()"]
    end
    
    R --> RI
    TR --> RTI
    AR --> ATI
    Write --> W
    Write --> WUC
    Write --> WEC
```

The code generator creates methods for both serialization and deserialization with support for different I/O paradigms through feature flags. For encrypted protocols, it generates special methods to handle encryption and decryption during the reading/writing process.

Sources: [wow_login_messages/src/logon/version_8/cmd_auth_logon_challenge_server.rs:83-175](), [wow_login_messages/src/logon/version_8/cmd_auth_logon_proof_client.rs:40-99]()

## Read/Write Method Generation

The code generator creates specialized read and write methods for different message types. For read methods, it handles parsing the message data and constructing the appropriate Rust structure:

```mermaid
flowchart TB
    Read["read()"]
    ReadInner["read_inner()"]
    ReadHeader["Parse message header"]
    ReadFields["Parse individual fields"]
    HandleConditions["Handle conditional fields"]
    ConstructResult["Construct result structure"]
    
    Read --> ReadInner
    ReadInner --> ReadHeader
    ReadHeader --> ReadFields
    ReadFields --> HandleConditions
    HandleConditions --> ConstructResult
```

The write methods serialize the Rust structure back to the binary protocol format:

```mermaid
flowchart TB
    Write["write()"]
    WriteIntoVec["write_into_vec()"]
    WriteHeader["Write message header"]
    WriteFields["Write individual fields"]
    HandleConditions["Handle conditional fields"]
    
    Write --> WriteIntoVec
    WriteIntoVec --> WriteHeader
    WriteHeader --> WriteFields
    WriteFields --> HandleConditions
```

These methods are carefully generated to handle all the edge cases, conditional fields, and version-specific behaviors defined in the `.wowm` files.

Sources: [wow_login_messages/src/logon/version_8/cmd_auth_logon_challenge_server.rs:183-492](), [wow_login_messages/src/logon/version_8/cmd_auth_logon_proof_client.rs:105-432]()

## Handling Complexity

### Conditional Fields

The code generation system handles conditional fields (using if/else statements in `.wowm` files) by generating optional fields and nested types in the Rust code:

```mermaid
flowchart TB
    Message["Message with conditionals"]
    Flag["Flag Type (e.g., SecurityFlag)"]
    ConditionalField1["Optional Field 1<br>(e.g., pin: Option<...>)"]
    ConditionalField2["Optional Field 2<br>(e.g., matrix_card: Option<...>)"]
    ConditionalType1["Conditional Type 1<br>(e.g., SecurityFlag_Pin)"]
    ConditionalType2["Conditional Type 2<br>(e.g., SecurityFlag_MatrixCard)"]
    
    Message --> Flag
    Flag --> ConditionalField1
    Flag --> ConditionalField2
    ConditionalField1 --> ConditionalType1
    ConditionalField2 --> ConditionalType2
```

For complex conditions like if-else-if chains, the generator creates enum variants to represent the different possible states.

Sources: [wow_login_messages/src/logon/version_8/realm.rs:32-486](), [wow_message_parser/tests/flag_if_else_if.txt:28-427]()

### Version Support

The generator handles different World of Warcraft versions by creating version-specific modules and conditional compilation when needed:

```
// Example of version-specific handling in generated code
match version {
    Version::Login(_) => {
        // Login version-specific code
    }
    Version::World(_) => {
        // World version-specific code
    }
}
```

Sources: [wow_message_parser/src/rust_printer/opcodes.rs:140-148](), [wow_message_parser/src/rust_printer/opcodes.rs:87-135]()

## Conclusion

The code generation system in wow_messages transforms the abstract message definitions in `.wowm` files into fully-functional Rust code that implements the World of Warcraft protocol. It handles complex message structures, conditional fields, version differences, and provides both synchronous and asynchronous I/O support.

The generated code is type-safe, efficiently serializes and deserializes messages, and provides helpful debugging and display capabilities. The system's modular design allows for extending it to support new message types, protocol versions, or even output languages beyond Rust.

---

# Page: Generated Libraries

# Generated Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [wow_items/CHANGELOG.md](wow_items/CHANGELOG.md)
- [wow_items/Cargo.toml](wow_items/Cargo.toml)
- [wow_items/src/lib.rs](wow_items/src/lib.rs)
- [wow_login_messages/CHANGELOG.md](wow_login_messages/CHANGELOG.md)
- [wow_login_messages/Cargo.toml](wow_login_messages/Cargo.toml)
- [wow_login_messages/src/lib.rs](wow_login_messages/src/lib.rs)
- [wow_spells/CHANGELOG.md](wow_spells/CHANGELOG.md)
- [wow_spells/Cargo.toml](wow_spells/Cargo.toml)
- [wow_spells/src/lib.rs](wow_spells/src/lib.rs)
- [wow_world_base/CHANGELOG.md](wow_world_base/CHANGELOG.md)
- [wow_world_base/Cargo.toml](wow_world_base/Cargo.toml)
- [wow_world_base/src/lib.rs](wow_world_base/src/lib.rs)
- [wow_world_messages/CHANGELOG.md](wow_world_messages/CHANGELOG.md)
- [wow_world_messages/src/lib.rs](wow_world_messages/src/lib.rs)
- [wow_world_messages/src/manual/vanilla/aura_mask.rs](wow_world_messages/src/manual/vanilla/aura_mask.rs)
- [wow_world_messages/src/manual/wrath/enchant_mask.rs](wow_world_messages/src/manual/wrath/enchant_mask.rs)
- [wow_world_messages/src/manual/wrath/inspect_talent_gear_mask.rs](wow_world_messages/src/manual/wrath/inspect_talent_gear_mask.rs)
- [wow_world_messages/src/util/async_std_impl.rs](wow_world_messages/src/util/async_std_impl.rs)
- [wow_world_messages/src/util/mod.rs](wow_world_messages/src/util/mod.rs)
- [wow_world_messages/src/util/tokio_impl.rs](wow_world_messages/src/util/tokio_impl.rs)

</details>



This page provides documentation for the libraries that are generated by the wow_messages system. These libraries serve as the primary interfaces for developers working with World of Warcraft network protocols, providing strongly-typed representations of game packets for various WoW versions.

## Introduction

The generated libraries form the core API that developers interact with when implementing WoW client or server applications. Each library is automatically produced by the WoW Message Parser (see [Message Parser](#3)) from `.wowm` definition files and focuses on a specific aspect of WoW network communication or game data.

```mermaid
graph TD
    subgraph "Generated Libraries"
        WLM["wow_login_messages"]
        WWM["wow_world_messages"]
        WWB["wow_world_base"]
        WI["wow_items"]
        WS["wow_spells"]
    end
    
    subgraph "Usage"
        Server["Server Implementation"]
        Client["Client Implementation"]
        Tools["Tool Development"]
    end
    
    WLM --> Server
    WLM --> Client
    WLM --> Tools
    
    WWM --> Server
    WWM --> Client
    WWM --> Tools
    
    WWB --> WWM
    WWB --> WI
    WWB --> WS
    
    WI --> Server
    WI --> Client
    
    WS --> Server
    WS --> Client
```

Sources: [README.md:8-19](), [Cargo.toml:3-11]()

## Library Overview

The wow_messages system generates five primary libraries, each serving a specific purpose:

| Library | Description | Primary Usage |
|---------|-------------|---------------|
| wow_login_messages | Handles authentication and login protocols | Implementing auth servers or client auth |
| wow_world_messages | Manages world server communication | Game world state and actions |
| wow_world_base | Provides base types and definitions | Common data structures and enums |
| wow_items | Contains item definitions | Item database and properties |
| wow_spells | Contains spell definitions | Spell database and properties |

Each library is designed to be used independently or together with others depending on the needs of your implementation.

### Library Dependencies

```mermaid
flowchart TD
    subgraph "Application Dependencies"
        Client["Client Application"]
        AuthServer["Auth Server"]
        WorldServer["World Server"]
    end
    
    subgraph "Generated Libraries"
        WLM["wow_login_messages"]
        WWM["wow_world_messages"]
        WWB["wow_world_base"]
        WI["wow_items"]
        WS["wow_spells"]
    end
    
    Client --> WLM
    Client --> WWM
    Client --> WI
    Client --> WS
    
    AuthServer --> WLM
    
    WorldServer --> WWM
    WorldServer --> WI
    WorldServer --> WS
    
    WWM --> WWB
    WI --> WWB
    WS --> WWB
```

Sources: [README.md:8-19](), [wow_world_messages/Cargo.toml:16-17](), [wow_items/Cargo.toml:16-17](), [wow_spells/Cargo.toml:15-16]()

## Login Messages Library

The `wow_login_messages` library implements the network protocol used between WoW authentication/login servers and clients, supporting game versions from 1.0.0 (Vanilla) to 3.3.5 (Wrath of the Lich King).

### Key Features

- Support for all login protocol versions (2-8)
- Complete implementation of authentication messages
- Realm list handling
- Support for synchronous and asynchronous (tokio, async-std) network operations

### Usage

To use the library, add it to your Cargo.toml with the appropriate features:

```bash
cargo add --features 'sync tokio async-std' wow_login_messages
```

The library allows reading and writing login messages:

```mermaid
sequenceDiagram
    participant Client
    participant Server
    
    Client->>Server: CMD_AUTH_LOGON_CHALLENGE_Client
    Note right of Server: Process challenge
    Server->>Client: CMD_AUTH_LOGON_CHALLENGE_Server
    
    Client->>Server: CMD_AUTH_LOGON_PROOF_Client
    Note right of Server: Verify credentials
    Server->>Client: CMD_AUTH_LOGON_PROOF_Server
    
    Client->>Server: CMD_REALM_LIST_Client
    Server->>Client: CMD_REALM_LIST_Server
```

Sources: [wow_login_messages/src/lib.rs:1-58](), [wow_login_messages/src/lib.rs:139-203]()

## World Messages Library

The `wow_world_messages` library handles the network protocol used for game world communication between WoW clients and servers, supporting game versions 1.12.x (Vanilla), 2.4.3 (The Burning Crusade), and 3.3.5 (Wrath of the Lich King).

### Key Features

- Version-specific messages with appropriate opcodes
- Support for object updates and state changes
- Character movement and actions
- Game mechanics such as combat, spells, and items
- Support for synchronous and asynchronous (tokio, async-std) network operations

### Version Support

The library is organized by WoW version:

```mermaid
graph LR
    subgraph "wow_world_messages"
        V["vanilla"]
        T["tbc"]
        W["wrath"]
        S["shared"]
    end
    
    V --> Messages1["CMSG/SMSG Messages"]
    V --> Updates1["Update Objects"]
    
    T --> Messages2["CMSG/SMSG Messages"]
    T --> Updates2["Update Objects"]
    
    W --> Messages3["CMSG/SMSG Messages"]
    W --> Updates3["Update Objects"]
    
    S --> CommonTypes["Common Types"]
    S --> SharedMessages["Shared Messages"]
```

Sources: [wow_world_messages/src/lib.rs:1-20](), [wow_world_messages/src/lib.rs:72-96]()

### Usage

To use the library, add it to your Cargo.toml with the appropriate features:

```bash
cargo add wow_world_messages --features 'vanilla tbc wrath sync tokio async-std flate2 chrono'
```

## World Base Library

The `wow_world_base` library provides common enumerators, flags, and structs that are used across different WoW versions. This library serves as a foundation for other libraries like `wow_world_messages`, `wow_items`, and `wow_spells`.

### Key Features

- Common enums like Class, Race, Gender, etc.
- Base structures for game data
- Version-specific variations of common types
- Shared functionality that spans multiple WoW versions

### Structure

```mermaid
graph TD
    subgraph "wow_world_base"
        V["vanilla"]
        T["tbc"]
        W["wrath"]
        S["shared"]
        E["extended"]
    end
    
    V --> Enums1["Vanilla Enums"]
    V --> Flags1["Vanilla Flags"]
    
    T --> Enums2["TBC Enums"]
    T --> Flags2["TBC Flags"]
    
    W --> Enums3["Wrath Enums"]
    W --> Flags3["Wrath Flags"]
    
    S --> CommonEnums["Common Enums"]
    S --> CommonFlags["Common Flags"]
    S --> Guid["Guid"]
    S --> DateTime["DateTime"]
    
    E --> UtilFunctions["Utility Functions"]
    E --> AdditionalData["Additional Data"]
```

Sources: [wow_world_base/src/lib.rs:1-31](), [wow_world_base/Cargo.toml:15-21]()

## Game Data Libraries

The `wow_items` and `wow_spells` libraries provide comprehensive databases of items and spells for different WoW versions.

### Items Library

The `wow_items` library contains item definitions for WoW versions 1.12.x (Vanilla), 2.4.3 (TBC), and 3.3.5 (Wrath).

Key features:
- Complete database of all game items
- Efficient lookup functions
- Item properties and attributes

### Spells Library

The `wow_spells` library contains spell definitions for the same WoW versions.

Key features:
- Complete database of all game spells
- Efficient lookup functions
- Spell properties and attributes

These libraries are useful for implementing game mechanics that require knowledge of item or spell properties.

Sources: [wow_items/src/lib.rs:1-37](), [wow_spells/src/lib.rs:1-37]()

## Supported Features

The generated libraries support various features that can be enabled or disabled based on your needs:

### Version Support

Each library supports multiple WoW versions:

| Library | Vanilla (1.12.x) | TBC (2.4.3) | Wrath (3.3.5) |
|---------|------------------|-------------|---------------|
| wow_login_messages | ✓ | ✓ | ✓ |
| wow_world_messages | ✓ | ✓ | ✓ |
| wow_world_base | ✓ | ✓ | ✓ |
| wow_items | ✓ | ✓ | ✓ |
| wow_spells | ✓ | ✓ | ✓ |

### Asynchronous Support

Both `wow_login_messages` and `wow_world_messages` support:

- Synchronous I/O (via `sync` feature)
- Tokio async I/O (via `tokio` feature)
- async-std I/O (via `async-std` feature)

```mermaid
flowchart LR
    subgraph "I/O Support"
        Sync["Synchronous I/O"]
        Tokio["Tokio Async I/O"]
        AsyncStd["async-std I/O"]
    end
    
    subgraph "Libraries"
        WLM["wow_login_messages"]
        WWM["wow_world_messages"]
    end
    
    WLM --> Sync
    WLM --> Tokio
    WLM --> AsyncStd
    
    WWM --> Sync
    WWM --> Tokio
    WWM --> AsyncStd
```

Sources: [wow_login_messages/src/lib.rs:112-118](), [wow_world_messages/src/util/mod.rs:1-9](), [wow_world_messages/src/util/async_std_impl.rs:1-21](), [wow_world_messages/src/util/tokio_impl.rs:1-19]()

### Additional Features

The libraries also support optional features:

- `chrono` - Support for date/time handling using the chrono crate
- `flate2` - Support for message compression
- `encryption` - Support for packet encryption/decryption
- `extended` - Additional utility functions and data in `wow_world_base`

## Technical Implementation Details

### Message Traits

Both libraries define a `Message` trait that all message types implement:

```mermaid
classDiagram
    class Message {
        <<trait>>
        +OPCODE: u8
        +read(r: Read) -> Result<Self, ParseError>
        +write(w: Write) -> Result<(), Error>
        +tokio_read(r: AsyncReadExt) -> Future<Result<Self, ParseError>>
        +tokio_write(w: AsyncWriteExt) -> Future<Result<(), Error>>
        +astd_read(r: ReadExt) -> Future<Result<Self, ParseError>>
        +astd_write(w: WriteExt) -> Future<Result<(), Error>>
    }
    
    class ClientMessage {
        <<trait>>
    }
    
    class ServerMessage {
        <<trait>>
    }
    
    ClientMessage --|> Message
    ServerMessage --|> Message
    
    class ConcreteClientMessage {
        +fields...
        +methods...
    }
    
    class ConcreteServerMessage {
        +fields...
        +methods...
    }
    
    ConcreteClientMessage ..|> ClientMessage
    ConcreteServerMessage ..|> ServerMessage
```

Sources: [wow_login_messages/src/lib.rs:139-203](), [wow_world_messages/src/lib.rs:98-100]()

### Update Masks and Data Structures

The world messages library includes specialized data structures for efficient state updates:

```mermaid
graph TD
    subgraph "Update Objects"
        UM["UpdateMask"]
        AU["AuraMask"]
        EM["EnchantMask"]
        ITG["InspectTalentGearMask"]
    end
    
    UM --> PlayerUpdate["Player Updates"]
    UM --> ObjectUpdate["Object Updates"]
    UM --> UnitUpdate["Unit Updates"]
    UM --> GameObjectUpdate["GameObject Updates"]
    
    AU --> AuraState["Aura States"]
    EM --> ItemEnchants["Item Enchantments"]
    ITG --> TalentInfo["Talent Information"]
```

Sources: [wow_world_messages/src/manual/vanilla/aura_mask.rs:1-91](), [wow_world_messages/src/manual/wrath/enchant_mask.rs:1-76](), [wow_world_messages/src/manual/wrath/inspect_talent_gear_mask.rs:1-71]()

## Auto-Generation Process

Each library is partially auto-generated from the `.wowm` files in the repository. The generated code provides strongly-typed message definitions with proper serialization and deserialization.

```mermaid
flowchart LR
    subgraph "Parser Input"
        WOWM[".wowm Files"]
        IR["intermediate_representation.json"]
    end
    
    subgraph "Generated Code"
        LM["wow_login_messages"]
        WM["wow_world_messages"]
        WB["wow_world_base"]
        II["wow_items"]
        SS["wow_spells"]
    end
    
    WOWM --> IR
    IR --> LM
    IR --> WM
    IR --> WB
    IR --> II
    IR --> SS
```

Sources: [wow_login_messages/src/lib.rs:75-79](), [wow_world_messages/src/lib.rs:48-51](), [wow_world_base/src/lib.rs:35-37]()

## Conclusion

The generated libraries provide a comprehensive, strongly-typed API for working with World of Warcraft network protocols and game data. By using these libraries, developers can implement WoW servers, clients, or tools with confidence that they're correctly handling the complex protocols and data structures of the game.

To learn more about how to use these libraries in your implementations, see the [Developer Guide](#9) and specifically [Using Generated Libraries](#9.2).

---

# Page: Login Messages

# Login Messages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [wow_items/CHANGELOG.md](wow_items/CHANGELOG.md)
- [wow_items/Cargo.toml](wow_items/Cargo.toml)
- [wow_items/src/lib.rs](wow_items/src/lib.rs)
- [wow_login_messages/CHANGELOG.md](wow_login_messages/CHANGELOG.md)
- [wow_login_messages/Cargo.toml](wow_login_messages/Cargo.toml)
- [wow_login_messages/src/logon/version_2/cmd_auth_logon_challenge_server.rs](wow_login_messages/src/logon/version_2/cmd_auth_logon_challenge_server.rs)
- [wow_login_messages/src/logon/version_2/cmd_auth_logon_proof_client.rs](wow_login_messages/src/logon/version_2/cmd_auth_logon_proof_client.rs)
- [wow_login_messages/src/logon/version_2/cmd_auth_logon_proof_server.rs](wow_login_messages/src/logon/version_2/cmd_auth_logon_proof_server.rs)
- [wow_login_messages/src/logon/version_2/cmd_auth_reconnect_challenge_server.rs](wow_login_messages/src/logon/version_2/cmd_auth_reconnect_challenge_server.rs)
- [wow_login_messages/src/logon/version_3/cmd_auth_logon_challenge_server.rs](wow_login_messages/src/logon/version_3/cmd_auth_logon_challenge_server.rs)
- [wow_login_messages/src/logon/version_3/cmd_auth_logon_proof_client.rs](wow_login_messages/src/logon/version_3/cmd_auth_logon_proof_client.rs)
- [wow_login_messages/src/logon/version_5/cmd_auth_logon_proof_server.rs](wow_login_messages/src/logon/version_5/cmd_auth_logon_proof_server.rs)
- [wow_login_messages/src/logon/version_8/cmd_auth_logon_proof_server.rs](wow_login_messages/src/logon/version_8/cmd_auth_logon_proof_server.rs)
- [wow_login_messages/src/logon/version_8/cmd_auth_reconnect_challenge_server.rs](wow_login_messages/src/logon/version_8/cmd_auth_reconnect_challenge_server.rs)
- [wow_spells/CHANGELOG.md](wow_spells/CHANGELOG.md)
- [wow_spells/Cargo.toml](wow_spells/Cargo.toml)
- [wow_spells/src/lib.rs](wow_spells/src/lib.rs)
- [wow_world_base/CHANGELOG.md](wow_world_base/CHANGELOG.md)
- [wow_world_base/Cargo.toml](wow_world_base/Cargo.toml)
- [wow_world_base/src/lib.rs](wow_world_base/src/lib.rs)
- [wow_world_messages/CHANGELOG.md](wow_world_messages/CHANGELOG.md)
- [wow_world_messages/src/manual/vanilla/aura_mask.rs](wow_world_messages/src/manual/vanilla/aura_mask.rs)
- [wow_world_messages/src/manual/wrath/enchant_mask.rs](wow_world_messages/src/manual/wrath/enchant_mask.rs)
- [wow_world_messages/src/manual/wrath/inspect_talent_gear_mask.rs](wow_world_messages/src/manual/wrath/inspect_talent_gear_mask.rs)

</details>



The Login Messages system is a critical component of the wow_messages framework, providing message structures for client-server authentication in World of Warcraft. This page details the login protocol, message structures, and authentication flow used for establishing connections between WoW clients and authentication servers.

For information about in-game messaging after authentication, see [World Messages](#4.2). For specifics on message handling and processing, see [Message Handling](#4.3).

## Overview

The Login Messages library (`wow_login_messages`) implements the protocol used by World of Warcraft clients to authenticate with login servers. This process occurs before a client connects to a world server for gameplay. The library supports multiple protocol versions (2, 3, 5, 6, 7, and 8) corresponding to different WoW client versions, and implements security features like PIN authentication, matrix cards, and authenticators.

```mermaid
graph TD
    subgraph "Authentication Flow"
        Client["WoW Client"]
        AuthServer["Authentication Server"]
        RealmList["Realm List"]
        WorldServer["World Server"]
        
        Client -->|"1. AUTH_LOGON_CHALLENGE"| AuthServer
        AuthServer -->|"2. AUTH_LOGON_CHALLENGE_Server"| Client
        Client -->|"3. AUTH_LOGON_PROOF"| AuthServer
        AuthServer -->|"4. AUTH_LOGON_PROOF_Server"| Client
        Client -->|"5. REALM_LIST"| AuthServer
        AuthServer -->|"6. REALM_LIST_Server"| Client
        Client -->|"7. Select Realm"| RealmList
        Client -->|"8. Connect to World Server"| WorldServer
    end
```

Sources: [wow_login_messages/src/logon/version_2/cmd_auth_logon_challenge_server.rs](), [wow_login_messages/src/logon/version_2/cmd_auth_logon_proof_server.rs](), [wow_login_messages/src/logon/version_8/cmd_auth_logon_proof_server.rs]()

## Architecture

The Login Messages system is designed around a series of message structures that define the protocol between clients and servers. These messages are divided into client messages (sent from client to server) and server messages (sent from server to client).

```mermaid
classDiagram
    class Message {
        <<trait>>
        +OPCODE: u8
        +read()
        +write()
        +tokio_read()
        +tokio_write()
        +astd_read()
        +astd_write()
    }
    
    class ClientMessage {
        <<trait>>
    }
    
    class ServerMessage {
        <<trait>>
    }
    
    class CMD_AUTH_LOGON_CHALLENGE_Client {
        +protocol_version: ProtocolVersion
        +account_name: String
        +client_seed: [u8; 4]
        +security_type: u8
        +...other fields
    }
    
    class CMD_AUTH_LOGON_CHALLENGE_Server {
        +enum Success { ... }
        +enum FailUnknown0
        +enum FailBanned
        +...other variants
    }
    
    class CMD_AUTH_LOGON_PROOF_Client {
        +client_public_key: [u8; 32]
        +client_proof: [u8; 20]
        +crc_hash: [u8; 20]
        +...other fields
    }
    
    class CMD_AUTH_LOGON_PROOF_Server {
        +enum Success { ... }
        +enum FailUnknown0
        +enum FailBanned
        +...other variants
    }
    
    Message <|-- ClientMessage
    Message <|-- ServerMessage
    ClientMessage <|.. CMD_AUTH_LOGON_CHALLENGE_Client
    ServerMessage <|.. CMD_AUTH_LOGON_CHALLENGE_Server
    ClientMessage <|.. CMD_AUTH_LOGON_PROOF_Client
    ServerMessage <|.. CMD_AUTH_LOGON_PROOF_Server
```

Sources: [wow_login_messages/src/logon/version_2/cmd_auth_logon_challenge_server.rs](), [wow_login_messages/src/logon/version_2/cmd_auth_logon_proof_server.rs](), [wow_login_messages/src/logon/version_3/cmd_auth_logon_challenge_server.rs](), [wow_login_messages/src/logon/version_3/cmd_auth_logon_proof_client.rs]()

## Protocol Versions

The Login Messages library supports multiple protocol versions, each corresponding to different World of Warcraft client versions. The protocol version is specified by the client during the initial challenge.

| Version | Client Version | Features |
|---------|---------------|----------|
| 2 | Early vanilla | Basic authentication |
| 3 | Vanilla | Added PIN security |
| 5 | TBC | Added matrix cards |
| 6 | TBC | Further security improvements |
| 7 | Early WotLK | Modified security features |
| 8 | WotLK | Added authenticator, locked enforcement |

Sources: [wow_login_messages/CHANGELOG.md:30-31](), [wow_login_messages/Cargo.toml]()

## Authentication Flow

The authentication process follows a specific sequence of messages, which we'll outline below:

1. **Challenge Initiation**: The client sends a `CMD_AUTH_LOGON_CHALLENGE` message to the server containing the account name and client information.

2. **Server Challenge**: The server responds with a `CMD_AUTH_LOGON_CHALLENGE_Server` message containing cryptographic challenge data for the client.

3. **Proof Submission**: The client computes a proof using the server's challenge and sends a `CMD_AUTH_LOGON_PROOF` message containing this proof.

4. **Authentication Result**: The server validates the proof and responds with a `CMD_AUTH_LOGON_PROOF_Server` message indicating success or the reason for failure.

5. **Realm List Request**: Upon successful authentication, the client sends a `CMD_REALM_LIST` message to request available game realms.

6. **Realm Selection**: After receiving the realm list, the client selects a realm and connects to the appropriate world server.

Let's look at this flow in more detail:

```mermaid
sequenceDiagram
    participant Client as "WoW Client"
    participant Auth as "Authentication Server"
    
    Client->>Auth: CMD_AUTH_LOGON_CHALLENGE (Opcode 0x00)
    Note over Client,Auth: Contains account name, client info, protocol version
    
    Auth->>Client: CMD_AUTH_LOGON_CHALLENGE_Server (Opcode 0x00)
    Note over Client,Auth: If success: Contains server_public_key, salt, security flags
    
    alt PIN Security Enabled
        Client->>Auth: CMD_AUTH_LOGON_PROOF (Opcode 0x01) with PIN data
    else No PIN Security
        Client->>Auth: CMD_AUTH_LOGON_PROOF (Opcode 0x01) without PIN data
    end
    Note over Client,Auth: Contains client proof, generated from challenge
    
    Auth->>Client: CMD_AUTH_LOGON_PROOF_Server (Opcode 0x01)
    Note over Client,Auth: If success: Contains server_proof, hardware_survey_id
    
    Client->>Auth: CMD_REALM_LIST (Opcode 0x10)
    Auth->>Client: CMD_REALM_LIST_Server (Opcode 0x10)
    Note over Client,Auth: Contains list of available realms
    
    opt Reconnect Later
        Client->>Auth: CMD_AUTH_RECONNECT_CHALLENGE (Opcode 0x02)
        Auth->>Client: CMD_AUTH_RECONNECT_CHALLENGE_Server (Opcode 0x02)
        Client->>Auth: CMD_AUTH_RECONNECT_PROOF (Opcode 0x03)
        Auth->>Client: CMD_AUTH_RECONNECT_PROOF_Server (Opcode 0x03)
    end
```

Sources: [wow_login_messages/src/logon/version_2/cmd_auth_logon_challenge_server.rs:7-23](), [wow_login_messages/src/logon/version_2/cmd_auth_logon_proof_server.rs:7-17](), [wow_login_messages/src/logon/version_2/cmd_auth_reconnect_challenge_server.rs:7-17]()

## Message Structures

The login messages are structured in a specific way to facilitate the authentication protocol. Here we'll look at the key messages and their structures.

### Challenge Messages

The challenge messages initiate the authentication process.

#### CMD_AUTH_LOGON_CHALLENGE_Client

This message is sent from the client to the server to start authentication:

| Field | Type | Description |
|-------|------|-------------|
| protocol_version | ProtocolVersion | Client protocol version |
| account_name | String | Account name for login |
| client_seed | [u8; 4] | Random seed from client |
| build | u16 | Client build number |
| platform | Platform | Operating system platform |
| os | OS | Operating system type |
| locale | Locale | Client locale (language) |
| utc_timezone_offset | i32 | Client timezone |
| ip_address | [u8; 4] | Client IP address |

#### CMD_AUTH_LOGON_CHALLENGE_Server

Server response to the challenge:

```mermaid
graph TD
    subgraph "CMD_AUTH_LOGON_CHALLENGE_Server"
        Result["LoginResult"]
        Success["Success {
            server_public_key: [u8; 32],
            generator: Vec<u8>,
            large_safe_prime: Vec<u8>,
            salt: [u8; 32],
            crc_salt: [u8; 16],
            security_flag: SecurityFlag
        }"]
        Failure["Failure Variants:
            FailUnknown0,
            FailBanned,
            FailUnknownAccount,
            FailIncorrectPassword,
            ...etc
        "]
        
        Result --> Success
        Result --> Failure
        
        SecurityFlag["SecurityFlag"]
        None["None"]
        Pin["Pin {
            pin_grid_seed: u32,
            pin_salt: [u8; 16]
        }"]
        
        SecurityFlag --> None
        SecurityFlag --> Pin
    end
```

Sources: [wow_login_messages/src/logon/version_2/cmd_auth_logon_challenge_server.rs:23-48](), [wow_login_messages/src/logon/version_3/cmd_auth_logon_challenge_server.rs:30-55]()

### Proof Messages

After the challenge, proof messages are exchanged to complete authentication.

#### CMD_AUTH_LOGON_PROOF_Client

Client proof of identity:

| Field | Type | Description |
|-------|------|-------------|
| client_public_key | [u8; 32] | Public key generated by client |
| client_proof | [u8; 20] | Proof of password knowledge |
| crc_hash | [u8; 20] | Hash for verification |
| telemetry_keys | Vec<TelemetryKey> | Telemetry information |
| security_flag | SecurityFlag | Optional security features |

#### CMD_AUTH_LOGON_PROOF_Server

Server response to proof:

```mermaid
graph TD
    subgraph "CMD_AUTH_LOGON_PROOF_Server"
        Result["LoginResult"]
        Success["Success {
            server_proof: [u8; 20],
            hardware_survey_id: u32,
            account_flag: AccountFlag (v8 only),
            unknown: u16 (v5+ only)
        }"]
        Failure["Failure Variants:
            FailUnknown0,
            FailBanned,
            FailUnknownAccount,
            FailIncorrectPassword,
            ...etc
        "]
        
        Result --> Success
        Result --> Failure
    end
```

Sources: [wow_login_messages/src/logon/version_2/cmd_auth_logon_proof_client.rs:18-24](), [wow_login_messages/src/logon/version_2/cmd_auth_logon_proof_server.rs:19-39](), [wow_login_messages/src/logon/version_5/cmd_auth_logon_proof_server.rs:20-40](), [wow_login_messages/src/logon/version_8/cmd_auth_logon_proof_server.rs:25-47]()

## Security Features

The login messages system supports multiple security features that have evolved across protocol versions.

### PIN Authentication

Available in protocol version 3+:

```mermaid
graph TD
    subgraph "PIN Authentication"
        Challenge["Server sends:
            SecurityFlag::Pin {
                pin_grid_seed: u32,
                pin_salt: [u8; 16]
            }
        "]
        
        Response["Client responds:
            SecurityFlag::Pin {
                pin_hash: [u8; 20],
                pin_salt: [u8; 16]
            }
        "]
        
        Challenge --> Response
    end
```

### Matrix Card

Added in protocol version 5+, it's a grid-based authentication system.

### Authenticator

Added in protocol version 8, it's an additional authentication factor.

Sources: [wow_login_messages/src/logon/version_3/cmd_auth_logon_challenge_server.rs:586-619](), [wow_login_messages/src/logon/version_3/cmd_auth_logon_proof_client.rs:24-31](), [wow_login_messages/CHANGELOG.md:30-31]()

## Implementation Details

The login message system implements several key features to support different environments:

### Async Support

The library supports both synchronous and asynchronous I/O through feature flags:

- `sync`: Enables synchronous Read/Write functions
- `tokio`: Enables async I/O using Tokio
- `async-std`: Enables async I/O using async-std

```rust
// Synchronous reading
fn read<R: std::io::Read, I: private::Sealed>(r: R) -> Result<Self, ParseError>

// Tokio async reading
fn tokio_read<'async_trait, R, I: private::Sealed>(
    r: R,
) -> Pin<Box<dyn Future<Output = Result<Self, ParseError>> + Send + 'async_trait>>

// Async-std reading
fn astd_read<'async_trait, R, I: private::Sealed>(
    r: R,
) -> Pin<Box<dyn Future<Output = Result<Self, ParseError>> + Send + 'async_trait>>
```

Sources: [wow_login_messages/src/logon/version_2/cmd_auth_logon_proof_server.rs:204-278](), [wow_login_messages/Cargo.toml:16-30]()

### Error Handling

The system uses specific error types:

- `ParseError`: Contains information about errors during message parsing
- `ParseErrorKind`: Specific error variants
- `EnumError`: Errors when converting between numeric values and enums

Sources: [wow_login_messages/CHANGELOG.md:58-60](), [wow_login_messages/CHANGELOG.md:69-71]()

## Using Login Messages

To use the login messages in your code, you need to:

1. Include the `wow_login_messages` crate with appropriate features
2. Create and send messages in the correct sequence
3. Process responses based on the message type

Example of message handling (pseudocode):

```rust
// Reading a server message
let message = ServerOpcodeMessage::read(&mut stream)?;
match message {
    ServerOpcodeMessage::CMD_AUTH_LOGON_CHALLENGE(challenge) => {
        // Process challenge
        match challenge {
            CMD_AUTH_LOGON_CHALLENGE_Server::Success { server_public_key, salt, .. } => {
                // Use the challenge data to create a proof
                let proof = create_proof(server_public_key, salt, password);
                // Send proof message
            },
            CMD_AUTH_LOGON_CHALLENGE_Server::FailBanned => {
                // Handle banned account
            },
            // Handle other failure cases
        }
    },
    // Handle other message types
}
```

Sources: [wow_login_messages/src/logon/version_2/cmd_auth_logon_proof_server.rs:378-392](), [wow_login_messages/src/logon/version_8/cmd_auth_logon_proof_server.rs:593-604]()

## Message Version Differences

The login message protocol has evolved across different WoW versions, with changes to message structures and authentication mechanisms.

| Feature | v2 (Early Vanilla) | v3 (Vanilla) | v5-7 (TBC) | v8 (WotLK) |
|---------|-------------------|-------------|------------|------------|
| Basic Auth | ✓ | ✓ | ✓ | ✓ |
| PIN Security | ✗ | ✓ | ✓ | ✓ |
| Matrix Card | ✗ | ✗ | ✓ | ✓ |
| Authenticator | ✗ | ✗ | ✗ | ✓ |
| AccountFlag | ✗ | ✗ | ✗ | ✓ |
| LockedEnforced error | ✗ | ✗ | ✗ | ✓ |

Most notably, protocol version 8 adds the `AccountFlag` field to successful authentication responses and introduces a new `FailLockedEnforced` error type.

Sources: [wow_login_messages/CHANGELOG.md:30-31](), [wow_login_messages/src/logon/version_8/cmd_auth_logon_proof_server.rs:25-47](), [wow_login_messages/src/logon/version_2/cmd_auth_logon_proof_server.rs:19-39]()

## Conclusion

The Login Messages system provides a comprehensive implementation of the World of Warcraft authentication protocol, supporting multiple client versions and security features. It is designed to be used with the rest of the `wow_messages` ecosystem to create fully functional WoW authentication and game servers.

---

# Page: World Messages

# World Messages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tbc_server/Cargo.toml](examples/tbc_server/Cargo.toml)
- [examples/tbc_server/src/auth.rs](examples/tbc_server/src/auth.rs)
- [examples/tbc_server/src/world.rs](examples/tbc_server/src/world.rs)
- [examples/vanilla_client/Cargo.toml](examples/vanilla_client/Cargo.toml)
- [examples/vanilla_client/src/auth.rs](examples/vanilla_client/src/auth.rs)
- [examples/vanilla_client/src/server.rs](examples/vanilla_client/src/server.rs)
- [examples/vanilla_server/Cargo.toml](examples/vanilla_server/Cargo.toml)
- [examples/vanilla_server/src/auth.rs](examples/vanilla_server/src/auth.rs)
- [examples/vanilla_server/src/world.rs](examples/vanilla_server/src/world.rs)
- [examples/wrath_server/Cargo.toml](examples/wrath_server/Cargo.toml)
- [examples/wrath_server/src/auth.rs](examples/wrath_server/src/auth.rs)
- [examples/wrath_server/src/world.rs](examples/wrath_server/src/world.rs)
- [wow_login_messages/src/lib.rs](wow_login_messages/src/lib.rs)
- [wow_message_parser/Cargo.toml](wow_message_parser/Cargo.toml)
- [wow_message_parser/wowm/world/character_screen/cmsg_auth_session.wowm](wow_message_parser/wowm/world/character_screen/cmsg_auth_session.wowm)
- [wow_world_messages/Cargo.toml](wow_world_messages/Cargo.toml)
- [wow_world_messages/src/lib.rs](wow_world_messages/src/lib.rs)
- [wow_world_messages/src/util/async_std_impl.rs](wow_world_messages/src/util/async_std_impl.rs)
- [wow_world_messages/src/util/mod.rs](wow_world_messages/src/util/mod.rs)
- [wow_world_messages/src/util/tokio_impl.rs](wow_world_messages/src/util/tokio_impl.rs)
- [wowm_language/src/docs/cmsg_auth_session.md](wowm_language/src/docs/cmsg_auth_session.md)

</details>



This page explains the World of Warcraft world message system used for gameplay communication between clients and servers. World messages are used after a client has authenticated with the login server and is connecting to a world server to interact with the game world. For information about the authentication process that occurs before world server communication, see [Login Messages](#4.1).

## Overview

World messages constitute the protocol used by World of Warcraft clients and servers to communicate game state and player actions. The `wow_world_messages` crate provides implementations of this protocol for multiple game versions, with type-safe message definitions and handling utilities.

```mermaid
flowchart TB
    Client["WoW Client"]
    LoginServer["Login Server"]
    WorldServer["World Server"]
    
    Client -- "Login Messages" --> LoginServer
    LoginServer -- "Realm List" --> Client
    Client -- "World Messages" --> WorldServer
    WorldServer -- "World Messages" --> Client
    
    subgraph "World Message Types"
        Auth["Authentication Messages"]
        Character["Character Screen Messages"]
        Gameplay["Gameplay Messages"]
        Movement["Movement Messages"]
        Chat["Chat Messages"]
        Updates["World Updates"]
    end
    
    WorldServer --- Auth
    WorldServer --- Character
    WorldServer --- Gameplay
    WorldServer --- Movement
    WorldServer --- Chat
    WorldServer --- Updates
    
    class Auth,Character,Gameplay,Movement,Chat,Updates emphasize;
```

Sources: [wow_world_messages/src/lib.rs:1-110](), [examples/vanilla_server/src/world.rs:1-226](), [examples/wrath_server/src/world.rs:1-226]()

## Version Support

The `wow_world_messages` crate supports three major World of Warcraft versions:

| Version | Game Version | Feature Flag |
|---------|-------------|--------------|
| Vanilla | 1.12.x | `vanilla` |
| TBC | 2.4.3.8606 | `tbc` |
| Wrath | 3.3.5.12340 | `wrath` |

Each version has its own module containing version-specific message definitions and utilities. The crate uses feature flags to control which versions are available at compile time.

```mermaid
graph TD
    subgraph "Version Support"
        WW["wow_world_messages"]
        WW --> Vanilla["Vanilla (1.12.x)"]
        WW --> TBC["The Burning Crusade (2.4.3)"]
        WW --> Wrath["Wrath of the Lich King (3.3.5)"]
    end
    
    subgraph "API Features"
        Features["Feature Flags"]
        Features --> FVanilla["vanilla"]
        Features --> FTBC["tbc"]
        Features --> FWrath["wrath"]
        Features --> FSync["sync"]
        Features --> FEncrypt["encryption"]
        Features --> FTokio["tokio"]
        Features --> FAsyncStd["async-std"]
    end
    
    Vanilla --- FVanilla
    TBC --- FTBC
    Wrath --- FWrath
```

Sources: [wow_world_messages/src/lib.rs:16-20](), [wow_world_messages/Cargo.toml:16-22]()

## Message Structure and Communication Flow

World messages follow a specific protocol structure with headers and body content. After initial authentication, all messages are encrypted for security.

### World Server Communication Flow

```mermaid
sequenceDiagram
    participant Client
    participant WorldServer
    
    Note over Client,WorldServer: After selecting realm from login server
    
    Client->>WorldServer: SMSG_AUTH_CHALLENGE (unencrypted)
    WorldServer->>Client: CMSG_AUTH_SESSION (unencrypted)
    Client->>WorldServer: SMSG_AUTH_RESPONSE (encrypted)
    
    Note over Client,WorldServer: Authentication complete
    
    Client->>WorldServer: CMSG_CHAR_ENUM
    WorldServer->>Client: SMSG_CHAR_ENUM
    
    alt Character Creation
        Client->>WorldServer: CMSG_CHAR_CREATE
        WorldServer->>Client: SMSG_CHAR_CREATE
    end
    
    Client->>WorldServer: CMSG_PLAYER_LOGIN
    WorldServer->>Client: SMSG_LOGIN_VERIFY_WORLD
    WorldServer->>Client: SMSG_TUTORIAL_FLAGS
    WorldServer->>Client: SMSG_UPDATE_OBJECT
    
    Note over Client,WorldServer: Ongoing gameplay
    
    Client->>WorldServer: CMSG_PING
    WorldServer->>Client: SMSG_PONG
    
    Client->>WorldServer: Various gameplay messages
    WorldServer->>Client: Various state updates
```

Sources: [examples/vanilla_server/src/world.rs:24-226](), [examples/vanilla_client/src/server.rs:1-71](), [wow_message_parser/wowm/world/character_screen/cmsg_auth_session.wowm:1-162]()

### Message Structure and Handling

The crate uses a trait-based system for message handling:

```mermaid
classDiagram
    class Message {
        <<trait>>
        +write()
        +read()
        +tokio_write()
        +tokio_read()
        +astd_write()
        +astd_read()
    }
    
    class ClientMessage {
        <<trait>>
    }
    
    class ServerMessage {
        <<trait>>
    }
    
    class CMSG_AUTH_SESSION {
        +build: u32
        +server_id: u32
        +username: String
        +client_seed: u32
        +client_proof: [u8; 20]
        +addon_info: Vec<AddonInfo>
    }
    
    class SMSG_AUTH_RESPONSE {
        +variant: AuthOk/AuthFailed
    }
    
    Message <|-- ClientMessage
    Message <|-- ServerMessage
    ClientMessage <|.. CMSG_AUTH_SESSION
    ServerMessage <|.. SMSG_AUTH_RESPONSE
```

Sources: [wow_world_messages/src/lib.rs:98-102](), [wow_message_parser/wowm/world/character_screen/cmsg_auth_session.wowm:13-140]()

## Key Message Types

World messages are categorized into several types based on their purpose:

### Authentication Messages

Used to establish a secure connection with the world server.

- `SMSG_AUTH_CHALLENGE`: Sent by the server to initiate authentication
- `CMSG_AUTH_SESSION`: Client response with authentication proof
- `SMSG_AUTH_RESPONSE`: Server's authentication verdict

### Character Screen Messages

Used for character management before entering the world.

- `CMSG_CHAR_ENUM`: Request character list
- `SMSG_CHAR_ENUM`: Response with character information
- `CMSG_CHAR_CREATE`: Create a new character
- `SMSG_CHAR_CREATE`: Result of character creation
- `CMSG_PLAYER_LOGIN`: Select a character to play

### World State Messages

Used to synchronize game state between server and client.

- `SMSG_LOGIN_VERIFY_WORLD`: Initial world information
- `SMSG_UPDATE_OBJECT`: Updates for game objects, NPCs, and players
- `SMSG_COMPRESSED_UPDATE_OBJECT`: Compressed version of update object

Sources: [examples/vanilla_server/src/world.rs:24-226](), [examples/wrath_server/src/world.rs:1-226](), [examples/tbc_server/src/world.rs:1-234]()

## Implementation Details

### Message Encoding and Decoding

All messages implement the `Message` trait, which provides methods for reading and writing the message. The crate supports both synchronous and asynchronous APIs, with the latter available for both Tokio and async-std runtimes.

```mermaid
graph TD
    subgraph "Message I/O Options"
        Message["Message Trait"]
        Message --> Sync["Synchronous (std)"]
        Message --> Async["Asynchronous"]
        Async --> Tokio["Tokio"]
        Async --> AsyncStd["async-std"]
    end
    
    subgraph "Encryption & Compression"
        Crypto["Encryption"]
        Compress["Compression"]
        Crypto --> HeaderCrypto["Header Crypto"]
        Crypto --> SMSG["Server Messages"]
        Crypto --> CMSG["Client Messages"]
        Compress --> Flate2["flate2 Integration"]
    end
    
    Message --- Crypto
    Message --- Compress
```

Sources: [wow_world_messages/src/util/mod.rs:1-36](), [wow_world_messages/src/util/tokio_impl.rs:1-20](), [wow_world_messages/src/util/async_std_impl.rs:1-22]()

### Encryption

After the initial authentication, all messages are encrypted using the session key established during the login process. The crate supports encryption through the `wow_srp` crate, with version-specific encryption implementations.

### Compression

Some messages, especially large update messages, can be compressed to reduce bandwidth usage. The crate supports compression through the `flate2` crate.

Sources: [wow_world_messages/Cargo.toml:37-42]()

## Usage

To use world messages in your application:

1. Add the crate to your dependencies with appropriate feature flags:

```
cargo add wow_world_messages --features 'sync vanilla tbc wrath'
```

2. Import the version-specific modules you need:

```rust
use wow_world_messages::vanilla::{CMSG_AUTH_SESSION, SMSG_AUTH_RESPONSE};
```

3. Read and write messages using the provided methods:

For synchronous code:
```rust
// Read a message
let message = SMSG_AUTH_RESPONSE::read(&mut stream)?;

// Write a message
CMSG_AUTH_SESSION { /* fields */ }.write(&mut stream)?;
```

For asynchronous code with Tokio:
```rust
// Read a message
let message = SMSG_AUTH_RESPONSE::tokio_read(&mut stream).await?;

// Write a message
CMSG_AUTH_SESSION { /* fields */ }.tokio_write(&mut stream).await?;
```

Sources: [wow_world_messages/src/lib.rs:7-13](), [examples/vanilla_server/src/world.rs:30-40](), [examples/vanilla_client/src/server.rs:20-44]()

## World Message Handling Example

The following diagram shows how a typical world server handles incoming messages:

```mermaid
flowchart TB
    Client["Client"]
    Server["World Server"]
    
    Client -->|"CMSG_AUTH_SESSION"| Server
    Server -->|"Validate Credentials"| Auth["Authentication"]
    Auth -->|"Success"| Encrypt["Setup Encryption"]
    Encrypt --> Response["Send SMSG_AUTH_RESPONSE"]
    Response --> Handler["Message Handler Loop"]
    
    Handler --> Read["Read Encrypted Message"]
    Read --> Decode["Decode Opcode"]
    Decode --> Process["Process Message"]
    Process --> Write["Write Encrypted Response"]
    Write --> Handler
    
    subgraph "Message Processing"
        Process --> CharEnum["Handle CMSG_CHAR_ENUM"]
        Process --> CharCreate["Handle CMSG_CHAR_CREATE"]
        Process --> PlayerLogin["Handle CMSG_PLAYER_LOGIN"]
        Process --> Ping["Handle CMSG_PING"]
        Process --> Other["Handle Other Messages"]
    end
    
    CharEnum --> SendCharList["Send SMSG_CHAR_ENUM"]
    CharCreate --> SendResult["Send SMSG_CHAR_CREATE"]
    PlayerLogin --> EnterWorld["Send World State"]
    Ping --> SendPong["Send SMSG_PONG"]
```

Sources: [examples/vanilla_server/src/world.rs:24-226](), [examples/wrath_server/src/world.rs:24-226](), [examples/tbc_server/src/world.rs:24-234]()

## Integration with Login System

World messages are used after the login process is complete. The typical flow is:

1. Client authenticates with the login server
2. Login server provides a list of available realm servers
3. Client selects a realm and connects to the corresponding world server
4. Client and world server establish a secure connection using the session key from the login process
5. Client and world server exchange world messages for gameplay

This process ensures a secure connection between the client and server for gameplay.

```mermaid
graph TD
    subgraph "Authentication Flow"
        Login["Login Server"]
        Client["Client"]
        World["World Server"]
        
        Client -->|"1. Login Request"| Login
        Login -->|"2. Authentication"| Client
        Login -->|"3. Realm List"| Client
        Client -->|"4. Select Realm"| Client
        Client -->|"5. Connect to World Server"| World
        World -->|"6. Challenge"| Client
        Client -->|"7. Session Proof"| World
        World -->|"8. Auth Response"| Client
    end
    
    subgraph "World Gameplay"
        Client -->|"9. CMSG Messages"| World
        World -->|"10. SMSG Messages"| Client
    end
```

Sources: [examples/vanilla_client/src/auth.rs:1-88](), [examples/vanilla_client/src/server.rs:1-71](), [examples/vanilla_server/src/auth.rs:1-376](), [examples/vanilla_server/src/world.rs:1-226]()

## Conclusion

The world message system is the backbone of client-server communication in World of Warcraft gameplay. The `wow_world_messages` crate provides a type-safe, efficient implementation of this protocol for multiple game versions, supporting both synchronous and asynchronous usage patterns, encryption, and compression.

By understanding the structure and flow of world messages, developers can implement custom clients or servers that interact with the World of Warcraft protocol effectively.

---

# Page: Message Handling

# Message Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wow_login_messages/src/lib.rs](wow_login_messages/src/lib.rs)
- [wow_message_parser/src/rust_printer/base_structs.rs](wow_message_parser/src/rust_printer/base_structs.rs)
- [wow_message_parser/src/rust_printer/expected.rs](wow_message_parser/src/rust_printer/expected.rs)
- [wow_message_parser/src/rust_printer/writer.rs](wow_message_parser/src/rust_printer/writer.rs)
- [wow_world_base/src/inner/tbc/aura.rs](wow_world_base/src/inner/tbc/aura.rs)
- [wow_world_base/src/inner/wrath/aura.rs](wow_world_base/src/inner/wrath/aura.rs)
- [wow_world_messages/src/helper/tbc/expected.rs](wow_world_messages/src/helper/tbc/expected.rs)
- [wow_world_messages/src/helper/vanilla/expected.rs](wow_world_messages/src/helper/vanilla/expected.rs)
- [wow_world_messages/src/helper/wrath/expected.rs](wow_world_messages/src/helper/wrath/expected.rs)
- [wow_world_messages/src/lib.rs](wow_world_messages/src/lib.rs)
- [wow_world_messages/src/util/async_std_impl.rs](wow_world_messages/src/util/async_std_impl.rs)
- [wow_world_messages/src/util/functions/shared.rs](wow_world_messages/src/util/functions/shared.rs)
- [wow_world_messages/src/util/mod.rs](wow_world_messages/src/util/mod.rs)
- [wow_world_messages/src/util/tokio_impl.rs](wow_world_messages/src/util/tokio_impl.rs)

</details>



This page documents how network messages are read, processed, and written in the wow_messages system. The message handling system provides a consistent interface for working with World of Warcraft network protocol messages across different game versions, while supporting both synchronous and asynchronous I/O operations. For information about specific message types, see [Login Messages](#4.1) and [World Messages](#4.2).

## Message Structure

World of Warcraft uses different message formats for client-to-server and server-to-client communication, as well as slightly different formats across game versions.

```mermaid
classDiagram
    class "Message" {
        <<trait>>
        +OPCODE: u8
        +read()
        +write()
        +astd_read()
        +astd_write()
        +tokio_read()
        +tokio_write()
    }
    
    class "ClientMessage" {
        <<trait>>
    }
    
    class "ServerMessage" {
        <<trait>>
    }
    
    class "ClientHeader" {
        +size: u16
        +opcode: u32
        +from_array(b: [u8; 6])
    }
    
    class "ServerHeader" {
        +size: u32
        +opcode: u16
        +from_array(b: [u8; 4])
        +from_large_array(b: [u8; 5])
    }
    
    Message <|-- ClientMessage
    Message <|-- ServerMessage
```

Sources: [wow_login_messages/src/lib.rs:143-147](), [wow_login_messages/src/lib.rs:199-203](), [wow_world_messages/src/util/functions/shared.rs:6-46]()

### Headers

Messages begin with a header that includes the message size and opcode:

1. **Client Message Headers** (messages sent FROM the client TO the server):
   - 6 bytes total
   - Size (2 bytes, big-endian)
   - Opcode (4 bytes, little-endian)

2. **Server Message Headers** (messages sent FROM the server TO the client):
   - Vanilla/TBC: 4 bytes total
     - Size (2 bytes, big-endian)
     - Opcode (2 bytes, little-endian)
   - Wrath: 4 or 5 bytes 
     - If the high bit of the first byte is set, it's a 5-byte header
     - Size (2 or 3 bytes, big-endian)
     - Opcode (2 bytes, little-endian)

```mermaid
graph LR
    subgraph "Client Message Header"
        C1["Size (2 bytes BE)"]
        C2["Opcode (4 bytes LE)"]
    end
    
    subgraph "Server Message Header (Vanilla/TBC)"
        S1["Size (2 bytes BE)"]
        S2["Opcode (2 bytes LE)"]
    end
    
    subgraph "Server Message Header (Wrath)"
        W1["Size (2-3 bytes BE)"]
        W2["Opcode (2 bytes LE)"]
    end
    
    C1 --> C2
    S1 --> S2
    W1 --> W2
```

Sources: [wow_world_messages/src/util/functions/shared.rs:6-46](), [wow_world_messages/src/helper/wrath/expected.rs:6-14]()

## Message Reading Process

Reading a message involves parsing the header, determining the message type based on the opcode, and then parsing the message body. The system provides helper functions for reading expected message types.

```mermaid
sequenceDiagram
    participant Client
    participant expect_server_message as "expect_server_message()"
    participant ServerHeader as "ServerHeader::from_array()"
    participant read_body as "read_server_body()"
    participant Msg as "Message Implementation"
    
    Client->>expect_server_message: Read message
    expect_server_message->>expect_server_message: Read header bytes
    expect_server_message->>ServerHeader: Parse header
    ServerHeader-->>expect_server_message: Return header info
    expect_server_message->>expect_server_message: Read message body bytes based on size
    expect_server_message->>read_body: Parse body bytes
    read_body->>read_body: Check if opcode matches expected message
    read_body->>Msg: read_body()
    Msg-->>read_body: Parsed message or error
    read_body-->>expect_server_message: Return message or error
    expect_server_message-->>Client: Return message or error
```

Sources: [wow_world_messages/src/helper/vanilla/expected.rs:1-27](), [wow_world_messages/src/helper/wrath/expected.rs:1-20]()

### Header Parsing

Headers are parsed differently depending on the message direction (client/server) and game version:

```rust
// Server header parsing (Vanilla/TBC)
let mut header = [0_u8; 4];
r.read_exact(&mut header)?;
let d = crate::util::ServerHeader::from_array(header);

// Server header parsing (Wrath)
let mut buf = [0_u8; 4];
r.read_exact(&mut buf)?;
let d = if buf[0] & 0x80 != 0 {
    let mut lsb = [0_u8; 1];
    r.read_exact(&mut lsb)?;
    let buf = [buf[0], buf[1], buf[2], buf[3], lsb[0]];
    crate::util::ServerHeader::from_large_array(buf)
} else {
    crate::util::ServerHeader::from_array(buf)
};

// Client header parsing
let mut header = [0_u8; 6];
r.read_exact(&mut header)?;
let d = crate::util::ClientHeader::from_array(header);
```

Sources: [wow_world_messages/src/helper/vanilla/expected.rs:5-7](), [wow_world_messages/src/helper/wrath/expected.rs:77-86](), [wow_world_messages/src/helper/vanilla/expected.rs:19-21]()

### Message Body Parsing

After reading the header, the system reads the message body based on the size information from the header and passes it to the appropriate message parser:

```rust
let mut buf = vec![0_u8; d.size.saturating_sub(2) as usize];
r.read_exact(&mut buf)?;

read_server_body(&mut buf.as_slice(), d.size, d.opcode.into())
```

The `read_server_body` and `read_client_body` functions verify that the opcode matches the expected message type and then call the message's `read_body` method:

```rust
fn read_server_body<M: crate::vanilla::ServerMessage>(
    buf: &mut &[u8],
    size: u32,
    opcode: u32,
) -> Result<M, crate::errors::ExpectedOpcodeError> {
    // Unable to match on associated const M::OPCODE, so we do if
    if opcode == M::OPCODE {
        let m = M::read_body::<crate::traits::private::Internal>(
            buf,
            size.saturating_sub(2),
        );
        match m {
            Ok(m) => Ok(m),
            Err(e) => Err(e.into()),
        }
    } else {
        Err(crate::errors::ExpectedOpcodeError::Opcode {
            opcode,
            name: crate::vanilla::opcode_to_name(opcode),
            size,
        })
    }
}
```

Sources: [wow_world_messages/src/helper/vanilla/expected.rs:9-12](), [wow_world_messages/src/helper/vanilla/expected.rs:176-198]()

## Message Writing Process

Writing a message involves serializing the message body, creating a header with the appropriate opcode and size, and writing both to the output stream.

```mermaid
flowchart TD
    A["Client code creates Message"] --> B["Call message.write(stream)"]
    B --> C["Message serializes itself to bytes"]
    C --> D["Write header with size and opcode"]
    D --> E["Write message body bytes"]
    E --> F["Return success or error"]
```

Sources: [wow_login_messages/src/lib.rs:158](), [wow_world_messages/src/util/functions/shared.rs:522-533]()

## I/O Support

The system supports multiple I/O paradigms:

1. **Synchronous I/O** (Standard library) - Using `std::io::Read` and `std::io::Write`
2. **Tokio Async I/O** - Using `tokio::io::AsyncReadExt` and `tokio::io::AsyncWriteExt`
3. **async-std Async I/O** - Using `async_std::io::ReadExt` and `async_std::io::WriteExt`

These are gated behind feature flags:
- `sync` for synchronous operations
- `tokio` for Tokio async support
- `async-std` for async-std support

```mermaid
graph TD
    subgraph "Message Trait"
        S["Synchronous Methods"]
        T["Tokio Async Methods"]
        A["async-std Methods"]
    end
    
    subgraph "Feature Flags"
        FS["sync"]
        FT["tokio"]
        FA["async-std"]
    end
    
    FS -->|enables| S
    FT -->|enables| T
    FA -->|enables| A
    
    S -->|uses| SR["std::io::Read/Write"]
    T -->|uses| TR["tokio::io::AsyncReadExt/AsyncWriteExt"]
    A -->|uses| AR["async_std::io::ReadExt/WriteExt"]
```

Sources: [wow_login_messages/src/lib.rs:154-196](), [wow_world_messages/src/lib.rs:31-36]()

## Encrypted Messages

The system supports encrypted message handling through the `encryption` feature. When enabled, additional helper functions are available that use decrypter halves from the `wow_srp` crate to decrypt message headers:

```mermaid
sequenceDiagram
    participant Client
    participant expect_server_message_encryption as "expect_server_message_encryption()"
    participant DecrypterHalf as "wow_srp::DecrypterHalf"
    participant read_body as "read_server_body()"
    
    Client->>expect_server_message_encryption: Read encrypted message
    expect_server_message_encryption->>expect_server_message_encryption: Read encrypted header bytes
    expect_server_message_encryption->>DecrypterHalf: decrypt_server_header(header)
    DecrypterHalf-->>expect_server_message_encryption: Decrypted header
    expect_server_message_encryption->>expect_server_message_encryption: Read encrypted body bytes
    expect_server_message_encryption->>read_body: Parse body with decrypted header info
    read_body-->>expect_server_message_encryption: Return message or error
    expect_server_message_encryption-->>Client: Return message or error
```

Sources: [wow_world_messages/src/helper/vanilla/expected.rs:29-57](), [wow_world_messages/src/helper/wrath/expected.rs:36-71]()

Different game versions use different decrypter implementations:
- Vanilla/TBC: `DecrypterHalf`
- Wrath: `ClientDecrypterHalf` and `ServerDecrypterHalf`

## Helper Functions

The crate provides several helper functions for common message handling tasks:

### Expected Message Readers

For each game version and I/O type, there are helper functions to read a specific expected message type:

- `expect_client_message<M: ClientMessage>(r: &mut R) -> Result<M, ExpectedOpcodeError>`
- `expect_server_message<M: ServerMessage>(r: &mut R) -> Result<M, ExpectedOpcodeError>`
- `expect_client_message_encryption<M: ClientMessage>(r: &mut R, d: &mut DecrypterHalf) -> Result<M, ExpectedOpcodeError>`
- `expect_server_message_encryption<M: ServerMessage>(r: &mut R, d: &mut DecrypterHalf) -> Result<M, ExpectedOpcodeError>`

And their async variants:
- `tokio_expect_client_message`, `tokio_expect_server_message`, etc.
- `astd_expect_client_message`, `astd_expect_server_message`, etc.

These functions handle all the details of reading the header, checking the opcode, and parsing the message body.

```mermaid
graph TD
    subgraph "Vanilla Helpers"
        V1["expect_client_message"]
        V2["expect_server_message"]
        V3["expect_client_message_encryption"]
        V4["expect_server_message_encryption"]
    end
    
    subgraph "TBC Helpers"
        T1["expect_client_message"]
        T2["expect_server_message"]
        T3["expect_client_message_encryption"]
        T4["expect_server_message_encryption"]
    end
    
    subgraph "Wrath Helpers"
        W1["expect_client_message"]
        W2["expect_server_message"]
        W3["expect_client_message_encryption"]
        W4["expect_server_message_encryption"]
    end
    
    subgraph "Async Variants"
        A1["tokio_expect_*"]
        A2["astd_expect_*"]
    end
    
    V1 -.-> ClientHeader
    V2 -.-> ServerHeader
    T1 -.-> ClientHeader
    T2 -.-> ServerHeader
    W1 -.-> ClientHeader
    W2 -.-> ServerHeader
    
    V3 -.-> VDE["vanilla_header::DecrypterHalf"]
    V4 -.-> VDE
    T3 -.-> TDE["tbc_header::DecrypterHalf"]
    T4 -.-> TDE
    W3 -.-> WDE1["wrath_header::ServerDecrypterHalf"]
    W4 -.-> WDE2["wrath_header::ClientDecrypterHalf"]
```

Sources: [wow_world_messages/src/helper/vanilla/expected.rs](), [wow_world_messages/src/helper/tbc/expected.rs](), [wow_world_messages/src/helper/wrath/expected.rs]()

## Message Trait Implementations

All messages in the system implement the `Message` trait, which provides the core functionality for reading and writing messages:

```rust
pub trait Message: Sized + private::Sealed {
    const OPCODE: u8;

    #[cfg(feature = "sync")]
    fn read<R: std::io::Read, I: private::Sealed>(r: R) -> Result<Self, errors::ParseError>;

    #[cfg(feature = "sync")]
    fn write<W: std::io::Write>(&self, w: W) -> Result<(), std::io::Error>;

    #[cfg(feature = "async-std")]
    fn astd_read<'async_trait, R, I: private::Sealed>(
        r: R,
    ) -> Pin<Box<dyn Future<Output = Result<Self, errors::ParseError>> + Send + 'async_trait>>
    where
        R: 'async_trait + ReadExt + Unpin + Send,
        Self: 'async_trait;

    #[cfg(feature = "async-std")]
    fn astd_write<'life0, 'async_trait, W>(
        &'life0 self,
        w: W,
    ) -> Pin<Box<dyn Future<Output = Result<(), std::io::Error>> + Send + 'async_trait>>
    where
        W: 'async_trait + WriteExt + Unpin + Send,
        'life0: 'async_trait,
        Self: 'async_trait;

    #[cfg(feature = "tokio")]
    fn tokio_read<'async_trait, R, I: private::Sealed>(
        r: R,
    ) -> Pin<Box<dyn Future<Output = Result<Self, errors::ParseError>> + Send + 'async_trait>>
    where
        R: 'async_trait + AsyncReadExt + Unpin + Send,
        Self: 'async_trait;

    #[cfg(feature = "tokio")]
    fn tokio_write<'life0, 'async_trait, W>(
        &'life0 self,
        w: W,
    ) -> Pin<Box<dyn Future<Output = Result<(), std::io::Error>> + Send + 'async_trait>>
    where
        W: 'async_trait + AsyncWriteExt + Unpin + Send,
        'life0: 'async_trait,
        Self: 'async_trait;
}
```

Client messages further implement the `ClientMessage` trait, and server messages implement the `ServerMessage` trait. These are marker traits that help differentiate the message direction.

Sources: [wow_login_messages/src/lib.rs:149-196](), [wow_login_messages/src/lib.rs:199-203]()

## Version-Specific Differences

Each supported WoW version (Vanilla, TBC, Wrath) has its own module containing version-specific message implementations and utility functions. The key differences in message handling include:

1. **Header Format**:
   - Wrath can use large headers for server messages
   
2. **Encryption**:
   - Wrath uses separate `ClientDecrypterHalf` and `ServerDecrypterHalf` types
   - Vanilla and TBC use a single `DecrypterHalf` type

3. **Data Structures**:
   - Version-specific data structures like `Aura` have different fields:
     - TBC: `aura: u16, unknown: u8`
     - Wrath: `aura: u32, unknown: u8`

```mermaid
graph TD
    subgraph "Game Versions"
        V["Vanilla (1.12.x)"]
        T["TBC (2.4.3)"]
        W["Wrath (3.3.5)"]
    end
    
    subgraph "Version-Specific Modules"
        VM["vanilla module"]
        TM["tbc module"]
        WM["wrath module"]
    end
    
    subgraph "Header Handling"
        VH["4-byte server header"]
        TH["4-byte server header"]
        WH["4-5 byte server header"]
    end
    
    V --> VM --> VH
    T --> TM --> TH
    W --> WM --> WH
```

Sources: [wow_world_base/src/inner/tbc/aura.rs](), [wow_world_base/src/inner/wrath/aura.rs](), [wow_world_messages/src/helper/wrath/expected.rs:77-86]()

## Best Practices for Message Handling

When working with the message system, follow these best practices:

1. **Use the appropriate helper functions**:
   - Use `expect_client_message` and `expect_server_message` when you know the expected message type
   - Use the async variants when working with async code

2. **Handle errors appropriately**:
   - `ExpectedOpcodeError` indicates that the received opcode did not match what was expected
   - `ParseError` indicates an issue while parsing the message body

3. **Version-specific code**:
   - Always use the appropriate version-specific modules and traits
   - Be aware of differences in message formats between versions

4. **Encryption support**:
   - Use the `_encryption` variants of helper functions when working with encrypted connections
   - Ensure the appropriate `DecrypterHalf` is provided

5. **Feature flags**:
   - Enable only the required features to minimize dependencies
   - At least one of `sync`, `tokio`, or `async-std` must be enabled

## Summary

The message handling system in wow_messages provides a flexible and efficient way to read and write World of Warcraft network messages across different game versions and I/O paradigms. By understanding the message structure, reading and writing processes, and version-specific differences, you can effectively work with the WoW network protocol in your applications.

---

# Page: Data Structures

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

# Page: Containers and Messages

# Containers and Messages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [intermediate_representation.json](intermediate_representation.json)
- [intermediate_representation_schema.json](intermediate_representation_schema.json)
- [wow_message_parser/src/doc_printer/container.rs](wow_message_parser/src/doc_printer/container.rs)
- [wow_message_parser/src/ir_printer/container.rs](wow_message_parser/src/ir_printer/container.rs)
- [wow_message_parser/src/ir_printer/definer.rs](wow_message_parser/src/ir_printer/definer.rs)
- [wow_message_parser/src/ir_printer/mod.rs](wow_message_parser/src/ir_printer/mod.rs)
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
- [wow_message_parser/src/wireshark_printer/mod.rs](wow_message_parser/src/wireshark_printer/mod.rs)
- [wow_message_parser/src/wireshark_printer/printer.rs](wow_message_parser/src/wireshark_printer/printer.rs)
- [wow_message_parser/src/wireshark_printer/types.rs](wow_message_parser/src/wireshark_printer/types.rs)
- [wow_message_parser/src/wowm_printer/mod.rs](wow_message_parser/src/wowm_printer/mod.rs)
- [wow_message_parser/tests/wireshark/enums.txt](wow_message_parser/tests/wireshark/enums.txt)
- [wow_message_parser/tests/wireshark/imports.txt](wow_message_parser/tests/wireshark/imports.txt)
- [wow_message_parser/tests/wireshark/parser.txt](wow_message_parser/tests/wireshark/parser.txt)
- [wow_message_parser/tests/wireshark/register.txt](wow_message_parser/tests/wireshark/register.txt)
- [wow_world_messages/src/world/shared/mod.rs](wow_world_messages/src/world/shared/mod.rs)
- [wow_world_messages/src/world/tbc/mod.rs](wow_world_messages/src/world/tbc/mod.rs)
- [wow_world_messages/src/world/tbc/opcodes.rs](wow_world_messages/src/world/tbc/opcodes.rs)
- [wow_world_messages/src/world/vanilla/mod.rs](wow_world_messages/src/world/vanilla/mod.rs)
- [wow_world_messages/src/world/vanilla/opcodes.rs](wow_world_messages/src/world/vanilla/opcodes.rs)
- [wow_world_messages/src/world/wrath/mod.rs](wow_world_messages/src/world/wrath/mod.rs)
- [wow_world_messages/src/world/wrath/opcodes.rs](wow_world_messages/src/world/wrath/opcodes.rs)
- [wowm_language/src/SUMMARY.md](wowm_language/src/SUMMARY.md)

</details>



This page explains the fundamental data structures in the wow_messages system: Containers and Messages. These structures form the backbone of World of Warcraft network protocol implementation, allowing the serialization and deserialization of data exchanged between client and server.

For information about update masks (another key data structure), see [Update Masks](#5.2). For information about enums and flags used within containers, see [Enums and Flags](#5.3).

## Core Concepts

Containers are structured data types that organize fields in a specific layout. Messages are a specialized form of containers with associated opcodes, used for network communication. In the wow_messages system:

- **Containers** define the structure and layout of data
- **Messages** are containers used specifically for network transmission with an associated opcode

The system parses container definitions from `.wowm` files, creates intermediate representations, and generates Rust code for efficient handling of World of Warcraft protocol data.

Sources: [wow_message_parser/src/parser/types/container.rs:27-35](), [intermediate_representation.json:1-50]()

## Container Structure and Types

### Container Types

Containers in the system are categorized into distinct types based on their purpose:

```mermaid
classDiagram
    class ContainerType {
        <<enum>>
        Struct
        CLogin(u16)
        SLogin(u16)
        Msg(u16)
        CMsg(u16)
        SMsg(u16)
    }
    
    class Container {
        name: String
        container_type: ContainerType
        members: [StructMember]
        tags: ObjectTags
        sizes: Sizes
    }
    
    ContainerType <-- Container
```

- **Struct**: Basic data structure used to organize related fields
- **CLogin**: Client-to-server login message with an opcode
- **SLogin**: Server-to-client login message with an opcode
- **Msg**: Message that can be sent in either direction
- **CMsg**: Client-to-server world message with an opcode
- **SMsg**: Server-to-client world message with an opcode

Sources: [wow_message_parser/src/parser/types/container.rs:27-35](), [wow_message_parser/src/parser/types/container.rs:1-26]()

### Container Members

Containers are composed of members, which define the fields within the container:

```mermaid
classDiagram
    class StructMember {
        <<enum>>
        Definition(StructMemberDefinition)
        IfStatement(IfStatement)
        OptionalStatement(OptionalStatement)
    }
    
    class StructMemberDefinition {
        name: String
        data_type: Type
        constant_value: Option
        used_as_size_in: Option
        size_of_fields_before_size: Option
        used_in_if: bool
    }
    
    class Type {
        <<enum>>
        Integer(IntegerType)
        Guid
        CString
        String(ArraySize)
        Array(Array)
        Struct(String)
        Enum(String)
        Flag(String)
        PackedGuid
        Spell
        Bool
        UpdateMask(String, UpdateMaskObjectType)
        AuraMask
        DateTime
        Vector3d
        MonsterMoveSpline
        CacheMask
        AddonArray
        EnchantMask
        AchievementDoneArray
        AchievementInProgressArray
        InspectTalentGearMask
        Variable
    }
    
    StructMember --> StructMemberDefinition
    StructMemberDefinition --> Type
```

Each `StructMemberDefinition` represents a field in the container with:
- A name
- A data type (various primitive and complex types)
- Optional metadata like constant values or size relationships

Sources: [wow_message_parser/src/parser/types/struct_member.rs](), [wow_message_parser/src/parser/types/ty.rs]()

### Container Sizes

Each container has size information which helps in memory allocation and validation:

- **constant_sized**: Whether the container has a fixed size
- **minimum_size**: Smallest possible size in bytes
- **maximum_size**: Largest possible size in bytes

Sources: [wow_message_parser/src/ir_printer/container.rs:126-151]()

## Messages and Opcodes

Messages are containers that correspond to specific network operations in the World of Warcraft protocol. Each message type has an associated opcode (operation code) that identifies its purpose.

### Message Categories

The system organizes messages into two main categories:

```mermaid
flowchart TD
    subgraph "Network Messages"
        M["Messages"]
        M --> Login["Login Messages"]
        M --> World["World Messages"]
        
        Login --> CL["Client Login (CLogin)"]
        Login --> SL["Server Login (SLogin)"]
        
        World --> CM["Client World (CMsg)"]
        World --> SM["Server World (SMsg)"]
        World --> Bi["Bidirectional (Msg)"]
    end
```

- **Login Messages**: Used during authentication (CMD_AUTH_LOGON_CHALLENGE, CMD_REALM_LIST, etc.)
- **World Messages**: Used during gameplay (CMSG_PLAYER_LOGIN, SMSG_UPDATE_OBJECT, etc.)

Sources: [wow_world_messages/src/world/wrath/opcodes.rs:1-9](), [wow_world_messages/src/world/tbc/opcodes.rs:1-5](), [wow_world_messages/src/world/vanilla/opcodes.rs:1-3]()

### Opcode Handling

Messages have associated opcodes that identify them in the network protocol:

```mermaid
flowchart LR
    subgraph "Message Handling"
        IN["Binary Data\nwith Header"]
        OP["Extract Opcode"]
        SW["Switch on Opcode"]
        PD["Parse Message Data"]
        MS["Message Structure"]
        
        IN --> OP
        OP --> SW
        SW --> PD
        PD --> MS
    end
```

The system generates code to handle the conversion between binary data and structured message objects based on opcodes. This is visible in the Rust enums like `ClientOpcodeMessage` which map opcodes to concrete message types.

Sources: [wow_world_messages/src/world/wrath/opcodes.rs:11-456](), [wow_message_parser/src/wireshark_printer/printer.rs:23-33]()

## Container Serialization and Deserialization

Containers need to be serialized to binary data for network transmission and deserialized when received. The system generates efficient code for these operations.

### Reading (Deserialization)

When reading a container from binary data:

```mermaid
flowchart LR
    subgraph "Container Deserialization"
        direction TB
        BR["Binary Reader"] --> FB["Fixed-size\nFields"]
        FB --> VF["Variable-length\nFields"]
        VF --> AR["Arrays"]
        AR --> IF["Conditional\nFields"]
        IF --> OP["Optional\nFields"]
        OP --> SC["Structured\nContainer"]
    end
```

Different field types require specialized reading logic:
- Integer fields are read with appropriate endianness
- Strings are read with terminating null characters
- Arrays may have fixed or variable sizes
- Some fields might be compressed and require decompression

Sources: [wow_message_parser/src/rust_printer/structs/print_common_impls/print_read.rs:1-98]()

### Writing (Serialization)

When writing a container to binary data:

```mermaid
flowchart LR
    subgraph "Container Serialization"
        direction TB
        SC["Structured\nContainer"] --> FB["Write Fixed\nFields"]
        FB --> VF["Write Variable\nFields"]
        VF --> AR["Write Arrays"]
        AR --> IF["Write Conditional\nFields"]
        IF --> OP["Write Optional\nFields"]
        OP --> BD["Binary Data"]
    end
```

The system handles special cases:
- Array compression for efficient network transmission
- Size field calculation for variable-length containers
- Proper ordering of fields to ensure valid data

Sources: [wow_message_parser/src/rust_printer/structs/print_common_impls/print_write.rs:1-62]()

## Container Definition and Code Generation

### The .wowm Definition Language

Containers are defined using a domain-specific language in `.wowm` files. These definitions specify:
- Container name and type
- Fields and their data types
- Version-specific behavior through tags
- Conditional fields and optional elements

Sources: [wowm_language/src/SUMMARY.md:10-14]()

### Intermediate Representation

The system parses `.wowm` files into an intermediate representation (IR) stored in JSON format:

```mermaid
flowchart LR
    subgraph "Code Generation Pipeline"
        WM[".wowm Files"] --> PS["Parser"]
        PS --> IR["Intermediate\nRepresentation"]
        IR --> RG["Rust Code\nGenerator"]
        IR --> WG["Wireshark\nGenerator"]
        IR --> DG["Documentation\nGenerator"]
        
        RG --> WLD["wow_login_messages"]
        RG --> WWM["wow_world_messages"]
        WG --> WD["Wireshark\nDissectors"]
        DG --> MD["Markdown\nDocumentation"]
    end
```

The intermediate representation preserves all the necessary information for code generation:
- Container structure and members
- Versioning information
- Tags and metadata
- Size information

Sources: [intermediate_representation.json:1-50](), [wow_message_parser/src/ir_printer/mod.rs:1-16]()

### Generated Code Structure

For each container, the system generates:

1. A Rust struct with appropriate fields
2. `Read` implementation for deserialization
3. `Write` implementation for serialization
4. `Message` trait implementation for messages
5. Size calculation methods
6. Other utility functions

This generated code handles all the complexity of the World of Warcraft protocol, including version differences, ensuring type safety and efficiency.

Sources: [wow_message_parser/src/rust_printer/structs/print_common_impls/mod.rs:1-49]()

## Container Relationships

Containers exist within a rich ecosystem of related types:

```mermaid
flowchart TD
    subgraph "Container Hierarchy"
        C["Container"]
        M["Message"]
        S["Struct"]
        
        C --> S
        C --> M
        
        M --> CL["Client Login"]
        M --> SL["Server Login"]
        M --> CW["Client World"]
        M --> SW["Server World"]
        
        S --> BT["Basic Types"]
        S --> CT["Complex Types"]
        
        CT --> UD["Update Data"]
        CT --> GD["Game Data"]
    end
```

This hierarchy allows for:
- Reuse of common structures across different messages
- Version-specific implementations
- Type-safe handling of protocol data

The system also generates shared containers that are used across multiple game versions, optimizing code reuse.

Sources: [wow_world_messages/src/world/shared/mod.rs:1-39]()

## Example: A Simple Container

Here's a simplified example of how a container might be defined and used:

1. Definition in a `.wowm` file:
```
struct ItemData {
    u32 entry;
    u8 item_slot;
    u32 item_guid;
    u8 quality;
    if (quality > 0) {
        u32 random_property_id;
    }
}
```

2. Generated Rust structure:
```rust
pub struct ItemData {
    pub entry: u32,
    pub item_slot: u8,
    pub item_guid: u32,
    pub quality: u8,
    pub random_property_id: Option<u32>,
}
```

3. Usage in a message:
```rust
pub struct SMSG_ITEM_PUSH_RESULT {
    pub guid: Guid,
    pub received: u8,
    pub created: u8,
    pub item: ItemData,
    pub count: u32,
}
```

The system handles all the serialization, deserialization, and proper transmission of these structures.

## Conclusion

Containers and Messages form the foundation of the wow_messages system. They provide a structured way to define, parse, and generate code for the World of Warcraft network protocol. Through the use of an intermediate representation and code generation, the system handles the complexity of multiple game versions and protocol variations, ensuring type safety and efficient network communication.

---

# Page: Update Masks

# Update Masks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wow_message_parser/src/doc_printer/update_mask.rs](wow_message_parser/src/doc_printer/update_mask.rs)
- [wow_message_parser/src/ir_printer/update_mask.rs](wow_message_parser/src/ir_printer/update_mask.rs)
- [wow_message_parser/src/rust_printer/update_mask/mod.rs](wow_message_parser/src/rust_printer/update_mask/mod.rs)
- [wow_message_parser/src/rust_printer/update_mask/tbc_fields.rs](wow_message_parser/src/rust_printer/update_mask/tbc_fields.rs)
- [wow_message_parser/src/rust_printer/update_mask/vanilla_fields.rs](wow_message_parser/src/rust_printer/update_mask/vanilla_fields.rs)
- [wow_message_parser/src/rust_printer/update_mask/wrath_fields.rs](wow_message_parser/src/rust_printer/update_mask/wrath_fields.rs)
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



Update Masks are a critical data structure in the World of Warcraft protocol that efficiently transmit object state changes between server and client. They provide a bitfield-based mechanism to indicate which fields of an object have changed and need to be updated, along with the new values for those fields.

## Core Concepts

Update Masks work by maintaining three key components:

1. A **header** - a bitfield indicating which object fields exist
2. A **dirty mask** - a bitfield indicating which fields have changed 
3. **Values** - the actual data for each field

When the server needs to update an object (like a player, item, or creature), it generates an update mask containing only the changed values, rather than sending the entire object state. This significantly reduces network traffic.

Sources:
- [wow_world_messages/src/helper/update_mask_common/mod.rs:119-141]()
- [wow_world_messages/src/helper/update_mask_common/inners.rs:4-13]()

## Update Mask Types

The system defines different update mask types corresponding to WoW's object hierarchy. Each object type has specific fields that can be updated.

```mermaid
classDiagram
    class "UpdateMask" {
        header: Vec~u32~
        dirty_mask: Vec~u32~ 
        values: BTreeMap~u16, u32~
    }
    
    UpdateMask <|-- "Object"
    Object <|-- "Item" 
    Item <|-- "Container"
    Object <|-- "Unit"
    Unit <|-- "Player"
    Object <|-- "GameObject"
    Object <|-- "DynamicObject"
    Object <|-- "Corpse"
    
    class "UpdateMaskObjectType" {
        +Object
        +Item
        +Container
        +Unit
        +Player
        +GameObject
        +DynamicObject
        +Corpse
    }
```

Each object type has its own builder (`UpdateItemBuilder`, `UpdatePlayerBuilder`, etc.) and implementation (`UpdateItem`, `UpdatePlayer`, etc.) with type-specific field setters and getters.

Sources:
- [wow_message_parser/src/rust_printer/update_mask/mod.rs:437-481]()
- [wow_world_messages/src/helper/vanilla/update_mask/mod.rs:13-24]()
- [wow_world_messages/src/helper/tbc/update_mask/mod.rs:13-24]()
- [wow_world_messages/src/helper/wrath/update_mask/mod.rs:12-24]()

## Field Representation

Each field in an update mask is defined by:

- **Object Type**: The type of object this field belongs to (Player, Item, etc.)
- **Name**: The field's name (e.g., "GUID", "HEALTH", "LEVEL")
- **Offset**: The bit position within the update mask where the field starts
- **Size**: The number of bits the field occupies
- **Data Type**: The field's data type (e.g., GUID, int, float, bytes)

```mermaid
flowchart LR
    subgraph "UpdateMaskMember"
        M["Member"] --> OT["object_ty: UpdateMaskObjectType"]
        M --> N["name: &'static str"]
        M --> O["offset: i32"]
        M --> S["size: i32"]
        M --> T["ty: UpdateMaskDataType"]
    end
    
    subgraph "UpdateMaskDataType"
        T --> Guid["Guid"]
        T --> Int["Int"]
        T --> Float["Float"]
        T --> TS["TwoShort(first, second)"]
        T --> B["Bytes(first, second, third, fourth)"]
        T --> AOS["ArrayOfStruct{name, variable_name, size}"]
        T --> GAUE["GuidArrayUsingEnum{name, variable_name}"]
    end
```

Fields are defined in version-specific files like `vanilla_fields.rs`, `tbc_fields.rs`, and `wrath_fields.rs`.

Sources:
- [wow_message_parser/src/rust_printer/update_mask/mod.rs:688-727]() 
- [wow_message_parser/src/rust_printer/update_mask/vanilla_fields.rs:3-83]()
- [wow_message_parser/src/rust_printer/update_mask/tbc_fields.rs:3-83]()
- [wow_message_parser/src/rust_printer/update_mask/wrath_fields.rs:3-83]()

## Building and Manipulating Update Masks

The system provides a builder pattern for creating update masks and setting their values:

### Creating Update Masks

```
let update_mask = UpdatePlayer::builder()
    .set_object_guid(Guid::new(4))
    .set_unit_bytes_0(Race::Human, Class::Warrior, Gender::Female, Power::Rage)
    .set_unit_health(100)
    .set_unit_maxhealth(100)
    .set_unit_level(1)
    .finalize();
```

Sources:
- [wow_world_messages/src/helper/vanilla/update_mask/mod.rs:52-69]()
- [wow_world_messages/src/helper/update_mask_common/mod.rs:21-116]()

### Field Access Methods

Update masks provide methods to get and set field values:

1. **Setters**: `set_<object_type>_<field_name>(value)`
2. **Getters**: `<object_type>_<field_name>()`
3. **Builder Setters**: `set_<object_type>_<field_name>(value) -> Self`

Sources:
- [wow_message_parser/src/rust_printer/update_mask/mod.rs:240-347]() (Getters)
- [wow_message_parser/src/rust_printer/update_mask/mod.rs:350-361]() (Setters)
- [wow_message_parser/src/rust_printer/update_mask/mod.rs:423-434]() (Builder Setters)

## Update Mask Serialization

When transmitting update masks, the system follows this process:

```mermaid
flowchart LR
    subgraph "Serialization"
        direction TB
        A["Write mask length (# of blocks)"]
        B["Write dirty fields (header & dirty_mask)"]
        C["Write values for dirty fields"]
    end
    
    subgraph "Deserialization"
        direction TB
        D["Read mask length"]
        E["Read mask blocks"] 
        F["Read field values"]
    end
    
    A --> B --> C
    D --> E --> F
```

The serialized format begins with the number of blocks (1 byte), followed by blocks of bits representing which fields are present, followed by the values of those fields.

Sources:
- [wow_world_messages/src/helper/update_mask_common/inners.rs:199-246]()
- [wow_world_messages/src/helper/vanilla/update_mask/test.rs:36-69]()

## Dirty Bit Tracking

A key feature of update masks is the ability to track which fields have changed (are "dirty") and need to be sent to clients:

1. `dirty_reset()` - Clears all dirty flags
2. `mark_fully_dirty()` - Marks all fields as dirty 
3. `has_any_dirty_fields()` - Checks if any fields are dirty

This allows the system to send only modified fields, optimizing network traffic.

Sources:
- [wow_world_messages/src/helper/vanilla/update_mask/test.rs:150-179]() (Reset example)
- [wow_world_messages/src/helper/vanilla/update_mask/test.rs:224-273]() (Mark fully dirty example)

## Update Mask Field Tables

Each WoW version has its own set of fields for each object type. Here's a comparison of the Object fields across versions:

| Field Name | Version | Offset | Size | Type |
|------------|---------|--------|------|------|
| GUID | All | 0x0000 | 2 | GUID |
| TYPE | All | 0x0002 | 1 | INT |
| ENTRY | All | 0x0003 | 1 | INT |
| SCALE_X | All | 0x0004 | 1 | FLOAT |

For complete field listings across all object types and versions, see the corresponding fields.rs files.

Sources:
- [wow_message_parser/src/doc_printer/update_mask.rs:10-44]()
- [wow_message_parser/src/rust_printer/update_mask/vanilla_fields.rs:3-31]()
- [wow_message_parser/src/rust_printer/update_mask/tbc_fields.rs:3-31]()
- [wow_message_parser/src/rust_printer/update_mask/wrath_fields.rs:3-31]()

## Special Field Types

Update masks support several specialized field types:

### Bytes Fields
Used to store 4 bytes in a single field, often used for bitfields or enums.

```
set_unit_bytes_0(race: Race, class: Class, gender: Gender, power: Power)
```

### ArrayOfStruct Fields
Used for array-like structures with repeating patterns, like inventory slots or skills.

```
set_player_skill_info(skill_info: SkillInfo, index: SkillInfoIndex)
```

### GuidArrayUsingEnum Fields
Used for storing arrays of GUIDs indexed by an enum type.

Sources:
- [wow_message_parser/src/rust_printer/update_mask/mod.rs:581-642]() (Data Types)
- [wow_world_messages/src/helper/vanilla/update_mask/test.rs:82-114]() (Skill Info example)

## Version Differences

The update mask system adapts to different WoW versions (Vanilla, TBC, Wrath) with version-specific field definitions:

1. **Vanilla (1.12)**: The original implementation with basic field definitions
2. **TBC (2.4.3)**: Added more fields and reorganized some field layouts
3. **Wrath (3.3.5)**: Added even more fields and further layout changes

Each version is defined in its own files and supported by the same underlying infrastructure.

Sources:
- [wow_message_parser/src/rust_printer/update_mask/mod.rs:228-237]()
- [wow_message_parser/src/rust_printer/update_mask/vanilla_fields.rs]()
- [wow_message_parser/src/rust_printer/update_mask/tbc_fields.rs]()
- [wow_message_parser/src/rust_printer/update_mask/wrath_fields.rs]()

## Real-World Example: Player Update

Here's a typical usage of an update mask to transmit player data:

```mermaid
sequenceDiagram
    participant Client
    participant Server
    
    Server->>Server: Create UpdatePlayer mask
    Server->>Server: Set player fields (guid, health, stats)
    Server->>Server: Mark changed fields as dirty
    Server->>Client: Send SMSG_UPDATE_OBJECT with mask
    Client->>Client: Parse update mask
    Client->>Client: Apply changes to player object
```

The `SMSG_UPDATE_OBJECT` message contains update masks for game objects that have changed, allowing clients to efficiently update their local game state.

Sources:
- [wow_world_messages/src/helper/vanilla/update_mask/test.rs:183-221]()

## Relationship with Object System

Update masks are closely tied to WoW's object system. Each object type (Player, Item, etc.) has a corresponding update mask type. The fields in the update masks directly correspond to the properties of game objects.

```mermaid
flowchart TD
    subgraph "Game World"
        P["Player Object"]
        I["Item Object"]
        M["Monster Object"]
    end
    
    subgraph "Network Layer"
        UP["UpdatePlayer"]
        UI["UpdateItem"]
        UU["UpdateUnit"]
    end
    
    P <--"Properties"--> UP
    I <--"Properties"--> UI
    M <--"Properties"--> UU
    
    UP -->|"SMSG_UPDATE_OBJECT"| Client
    UI -->|"SMSG_UPDATE_OBJECT"| Client
    UU -->|"SMSG_UPDATE_OBJECT"| Client
```

Sources:
- [wow_world_messages/src/helper/vanilla/update_mask/test.rs:36-69]()
- [wow_world_messages/src/helper/update_mask_common/mod.rs:3-10]()

## Internal Implementation

Internally, update masks use:

1. A `Vec<u32>` for the header bitfield
2. A `Vec<u32>` for the dirty mask bitfield
3. A `BTreeMap<u16, u32>` to store the actual values

Each bit in the header and dirty mask corresponds to a field. When a field is updated, its bit in both the header and dirty mask is set, and its value is stored in the values map.

Sources:
- [wow_world_messages/src/helper/update_mask_common/mod.rs:119-141]()
- [wow_world_messages/src/helper/update_mask_common/inners.rs:15-54]()

## Conclusion

Update Masks are a sophisticated system for efficiently transmitting object state changes in the World of Warcraft protocol. By tracking which fields have changed and sending only those changes, the system minimizes network bandwidth requirements while providing a flexible and powerful mechanism for updating game state.

---

# Page: Enums and Flags

# Enums and Flags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wow_login_messages/src/logon/version_2/realm_flag.rs](wow_login_messages/src/logon/version_2/realm_flag.rs)
- [wow_login_messages/src/logon/version_8/account_flag.rs](wow_login_messages/src/logon/version_8/account_flag.rs)
- [wow_login_messages/src/logon/version_8/realm_flag.rs](wow_login_messages/src/logon/version_8/realm_flag.rs)
- [wow_login_messages/src/logon/version_8/security_flag.rs](wow_login_messages/src/logon/version_8/security_flag.rs)
- [wow_message_parser/src/rust_printer/enums.rs](wow_message_parser/src/rust_printer/enums.rs)
- [wow_message_parser/src/rust_printer/flags.rs](wow_message_parser/src/rust_printer/flags.rs)
- [wow_message_parser/tests/simple_flag.txt](wow_message_parser/tests/simple_flag.txt)

</details>



This page documents the Enum and Flag data structures in the wow_messages system, explaining how they are defined, generated into Rust code, and what functionality they provide. For information about other core data structures, see [Containers and Messages](#5.1) and [Update Masks](#5.2).

## Overview

Enums and Flags are two fundamental "Definer" types in the wow_messages system that represent discrete values in different ways:

1. **Enums** represent a set of named values where only one value can be selected at a time (mutually exclusive options)
2. **Flags** represent bit fields where multiple values can be simultaneously active (combinable options)

Both are defined in the `.wowm` domain-specific language and are generated into Rust code with specialized functionality for the World of Warcraft network protocol.

**Diagram: Enum and Flag Generation Process**
```mermaid
graph TD
    WOWM[".wowm Definition"]
    Parser["Parser"]
    IR["Intermediate Representation"]
    
    EnumGen["print_enum() function"]
    FlagGen["print_flag() function"]
    
    EnumRust["Generated Enum Code"]
    FlagRust["Generated Flag Code"]
    
    WOWM --> Parser
    Parser --> IR
    IR --> EnumGen
    IR --> FlagGen
    EnumGen --> EnumRust
    FlagGen --> FlagRust
```

Sources: [wow_message_parser/src/rust_printer/enums.rs:15-17](), [wow_message_parser/src/rust_printer/flags.rs:11-18]()

## Defining Enums and Flags in WOWM

The `.wowm` language provides specific syntax for defining both enums and flags:

### Enum Definition

Enums are defined using the `enum` keyword followed by a name, an integer type, and a set of named values:

```
enum RealmType : u8 {
    NORMAL = 0;
    PVP = 1;
    RP = 6;
    RPPVP = 8;
}
```

### Flag Definition

Flags are defined using the `flag` keyword followed by a name, an integer type, and a set of bit values:

```
flag SecurityFlag : u8 {
    NONE = 0x00;
    PIN = 0x01;
    MATRIX_CARD = 0x02;
    AUTHENTICATOR = 0x04;
}
```

The fundamental difference is in how the values are used: enum values are mutually exclusive (only one can be active), while flag values can be combined using bitwise operations.

Sources: [wow_login_messages/src/logon/version_8/security_flag.rs:1-9]()

## Generated Enum Implementation

Enums are generated as standard Rust enums with additional methods and trait implementations:

**Diagram: Enum Structure and Functionality**
```mermaid
classDiagram
    class "Generated Enum" {
        +from_int(value: integer_type) Result<Self, EnumError>
        +as_int() integer_type
        +variants() [Self]
    }
    
    class "Common Traits" {
        +Debug
        +PartialEq, Eq
        +Hash
        +Ord, PartialOrd
        +Copy, Clone
        +Default
        +Display
        +TryFrom<various integer types>
    }
    
    "Generated Enum" --> "Common Traits" : implements
```

Sources: [wow_message_parser/src/rust_printer/enums.rs:40-58](), [wow_message_parser/src/rust_printer/enums.rs:69-135]()

### Key Enum Features

| Feature | Description | Implementation |
|---------|-------------|----------------|
| Value Conversion | Convert between enum and integer values | `from_int()`, `as_int()` |
| Iteration | Get all possible enum variants | `variants()` |
| Error Handling | Handle invalid integer conversions | Returns `EnumError` |
| Default Value | First defined value is used as default | `impl Default` |
| Display | Human-readable string representation | `impl Display` |
| Type Conversion | Convert from various integer types | `impl TryFrom` for multiple types |

Sources: [wow_message_parser/src/rust_printer/enums.rs:92-110](), [wow_message_parser/src/rust_printer/enums.rs:77-90](), [wow_message_parser/src/rust_printer/enums.rs:158-164](), [wow_message_parser/src/rust_printer/enums.rs:166-187](), [wow_message_parser/src/rust_printer/enums.rs:189-259]()

## Generated Flag Implementation

Flags are generated as wrapper structs around integer types with comprehensive bit manipulation methods:

**Diagram: Flag Structure and Functionality**
```mermaid
classDiagram
    class "Generated Flag" {
        -inner: integer_type
        +new(inner: integer_type) Self
        +empty() Self
        +all() Self
        +is_empty() bool
        +is_specific_flag() bool
        +new_specific_flag() Self
        +set_specific_flag() Self
        +clear_specific_flag() Self
        +as_int() integer_type
    }
    
    class "Trait Implementations" {
        +Debug, PartialEq, Eq
        +Hash, Ord, PartialOrd
        +Copy, Clone, Default
        +UpperHex, LowerHex
        +Octal, Binary
        +BitAnd, BitOr, BitXor
        +BitAndAssign, BitOrAssign, BitXorAssign
        +From/TryFrom<integer types>
    }
    
    "Generated Flag" --> "Trait Implementations" : implements
```

Sources: [wow_message_parser/src/rust_printer/flags.rs:21-28](), [wow_login_messages/src/logon/version_8/security_flag.rs:10-13]()

### Flag Fields and Methods

For each flag defined in the `.wowm` file, the generated code includes:

1. A constant with the flag's bit value
2. Methods to check, set, clear, and create with that flag

For example, a flag named `PIN` generates:

- `const PIN: u8 = 0x01;` - The bit value
- `is_pin()` - Check if the flag is set
- `new_pin()` - Create a new instance with only this flag set
- `set_pin()` - Set the flag on this instance
- `clear_pin()` - Clear the flag on this instance

Sources: [wow_message_parser/src/rust_printer/flags.rs:203-266](), [wow_login_messages/src/logon/version_8/security_flag.rs:20-96]()

### Flag Bitwise Operations

Flags implement standard bitwise operations, making it easy to combine and manipulate them:

**Diagram: Flag Bitwise Operations**
```mermaid
graph TD
    subgraph "SecurityFlag Example"
        F1["PIN (0x01)"]
        F2["MATRIX_CARD (0x02)"]
        F3["AUTHENTICATOR (0x04)"]
        
        OR["OR Operation (|)"]
        AND["AND Operation (&)"]
        NOT["Complement (clear)"]
        
        Result1["PIN | MATRIX_CARD (0x03)"]
        Result2["Test: (flag & PIN) != 0"]
        Result3["Clear: flag &= PIN.reverse_bits()"]
    end
    
    F1 --> OR
    F2 --> OR
    OR --> Result1
    
    Result1 --> AND
    F1 --> AND
    AND --> Result2
    
    F1 --> NOT
    NOT --> Result3
```

Sources: [wow_message_parser/src/rust_printer/flags.rs:97-126](), [wow_login_messages/src/logon/version_8/security_flag.rs:123-165]()

## Example: AccountFlag Implementation

This table shows the complete interface of the `AccountFlag` type, which is a concrete implementation of a flag:

| Flag Constant | Value    | Check Method    | Creation Method  | Set Method    | Clear Method    |
|---------------|----------|-----------------|------------------|---------------|-----------------|
| GM            | 0x01     | is_gm()         | new_gm()         | set_gm()      | clear_gm()      |
| TRIAL         | 0x08     | is_trial()      | new_trial()      | set_trial()   | clear_trial()   |
| PROPASS       | 0x800000 | is_propass()    | new_propass()    | set_propass() | clear_propass() |

Common methods available on all flags:
- `empty()` - Create with no flags set
- `all()` - Create with all flags set
- `is_empty()` - Check if no flags are set
- `as_int()` - Get the underlying integer value

Sources: [wow_login_messages/src/logon/version_8/account_flag.rs:19-95]()

## Type Conversion

Both enums and flags include comprehensive type conversion capabilities:

1. **Enums**:
   - `TryFrom<integer_type>` implementations for converting from integers
   - Conversion fails with `EnumError` if the integer doesn't match a valid enum value

2. **Flags**:
   - `From<compatible_integer_type>` for infallible conversions
   - `TryFrom<other_integer_type>` for fallible conversions
   - Handles signed/unsigned conversions and different bit widths

This allows for safe, explicit conversion between various numeric types and the type-safe enum and flag representations.

Sources: [wow_message_parser/src/rust_printer/enums.rs:189-259](), [wow_message_parser/src/rust_printer/flags.rs:130-200]()

## Usage Examples

### Using Enums

```rust
// Convert from integer
let realm_type = RealmType::from_int(1).expect("Invalid realm type");

// Get integer value
let type_id = realm_type.as_int();

// Compare enum values
if realm_type == RealmType::PVP {
    // Process PVP realm
}

// Iterate through all variants
for variant in RealmType::variants() {
    println!("Realm type: {}", variant);
}
```

### Using Flags

```rust
// Create empty flags
let flags = RealmFlag::empty();

// Create with specific flags set
let flags = RealmFlag::new_invalid().set_offline();

// Check if specific flags are set
if flags.is_invalid() && flags.is_offline() {
    // Handle invalid and offline flags
}

// Combine flags
let combined = flags | RealmFlag::new_force_red_full();

// Clear flags
let cleared = flags.clear_invalid();

// Get all flags
let all_flags = RealmFlag::all();
```

Sources: [wow_login_messages/src/logon/version_2/realm_flag.rs:17-137](), [wow_login_messages/src/logon/version_8/realm_flag.rs:17-162]()

## Implementation Details

The enum and flag generation code is implemented in two primary files:

- **Enum generation**: [wow_message_parser/src/rust_printer/enums.rs]()
  - `print_enum()` - Main function to generate enum code
  - `print_enum_inner()` - Internal implementation with visibility control
  - Supporting functions for various features (declaration, trait implementations, etc.)

- **Flag generation**: [wow_message_parser/src/rust_printer/flags.rs]()
  - `print_flag()` - Main function to generate flag code
  - Supporting functions for flag declaration, common implementations, bitwise operations, etc.

These generators process the intermediate representation of `.wowm` definitions and produce Rust code with all the functionality described in this document.

Sources: [wow_message_parser/src/rust_printer/enums.rs:11-38](), [wow_message_parser/src/rust_printer/flags.rs:11-18]()

---

# Page: Game Data

# Game Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wow_items/src/tbc/constructors.rs](wow_items/src/tbc/constructors.rs)
- [wow_items/src/tbc/data.rs](wow_items/src/tbc/data.rs)
- [wow_items/src/vanilla/constructors.rs](wow_items/src/vanilla/constructors.rs)
- [wow_items/src/vanilla/data.rs](wow_items/src/vanilla/data.rs)
- [wow_items/src/wrath/constructors.rs](wow_items/src/wrath/constructors.rs)
- [wow_items/src/wrath/data.rs](wow_items/src/wrath/data.rs)
- [wow_message_parser/src/base_printer/data/items/mod.rs](wow_message_parser/src/base_printer/data/items/mod.rs)
- [wow_message_parser/src/base_printer/data/items/tbc.rs](wow_message_parser/src/base_printer/data/items/tbc.rs)
- [wow_message_parser/src/base_printer/data/items/vanilla.rs](wow_message_parser/src/base_printer/data/items/vanilla.rs)
- [wow_message_parser/src/base_printer/data/items/wrath.rs](wow_message_parser/src/base_printer/data/items/wrath.rs)
- [wow_message_parser/src/base_printer/write/items/all_items.rs](wow_message_parser/src/base_printer/write/items/all_items.rs)
- [wow_message_parser/src/base_printer/write/items/constructor.rs](wow_message_parser/src/base_printer/write/items/constructor.rs)
- [wow_message_parser/src/base_printer/write/items/definition.rs](wow_message_parser/src/base_printer/write/items/definition.rs)
- [wow_message_parser/src/base_printer/write/items/mod.rs](wow_message_parser/src/base_printer/write/items/mod.rs)
- [wow_spells/src/tbc/data.rs](wow_spells/src/tbc/data.rs)
- [wow_spells/src/vanilla/data.rs](wow_spells/src/vanilla/data.rs)
- [wow_spells/src/wrath/data.rs](wow_spells/src/wrath/data.rs)
- [wow_world_base/src/extended/tbc/mod.rs](wow_world_base/src/extended/tbc/mod.rs)
- [wow_world_base/src/extended/vanilla/mod.rs](wow_world_base/src/extended/vanilla/mod.rs)
- [wow_world_base/src/extended/wrath/mod.rs](wow_world_base/src/extended/wrath/mod.rs)
- [wow_world_messages/src/manual/tbc/mod.rs](wow_world_messages/src/manual/tbc/mod.rs)
- [wow_world_messages/src/manual/vanilla/mod.rs](wow_world_messages/src/manual/vanilla/mod.rs)
- [wow_world_messages/src/manual/wrath/mod.rs](wow_world_messages/src/manual/wrath/mod.rs)

</details>



## Purpose and Scope

This page documents the game data representation system in the wow_messages codebase. The system provides efficient, type-safe access to World of Warcraft game data such as items and spells across different game versions (Vanilla, TBC, and Wrath of the Lich King). 

For information about message handling between client and server, see [Message Handling](#4.3). For details about specific data types like update masks, see [Data Structures](#5).

## Game Data Overview

The codebase provides dedicated libraries for accessing game data:
- `wow_items` - Contains all item definitions and lookup functions
- `wow_spells` - Contains all spell definitions and lookup functions

These libraries are automatically generated from the message parser system using optimization techniques to ensure efficient memory usage and fast lookup performance. Each library supports all three WoW versions (Vanilla, TBC, and Wrath) with version-specific type definitions.

```mermaid
graph TD
    subgraph "Game Data Libraries"
        Items["wow_items"]
        Spells["wow_spells"]
    end
    
    subgraph "Version Support"
        Vanilla["Vanilla Data"]
        TBC["TBC Data"]
        Wrath["Wrath Data"]
    end
    
    Items --> Vanilla
    Items --> TBC
    Items --> Wrath
    Spells --> Vanilla
    Spells --> TBC
    Spells --> Wrath
    
    subgraph "Access Methods"
        Lookup["lookup_* Functions"]
        All["all_* Functions"]
        Search["Search by Name"]
    end
    
    Items --> Lookup
    Items --> All
    Items --> Search
    Spells --> Lookup
    Spells --> All
    Spells --> Search
```

Sources:
- [wow_items/src/vanilla/data.rs]()
- [wow_items/src/tbc/data.rs]()
- [wow_items/src/wrath/data.rs]()
- [wow_spells/src/vanilla/data.rs]()
- [wow_spells/src/tbc/data.rs]()
- [wow_spells/src/wrath/data.rs]()

## Data Structure

Game data is represented using optimized data structures with several key components:

### GenericThing Structure

The core structure for representing game data (items or spells) is the `GenericThing` structure:

```mermaid
classDiagram
    class GenericThing {
        +u32 entry
        +i32 extra_flags
        +String name
        +Vec~Field~ fields
        +Vec~Array~ arrays
        +constructor_name() String
        +types_that_are_defaulted() BTreeSet
    }
    
    class Field {
        +&'static str name
        +Value value
    }
    
    class Array {
        +&'static str variable_name
        +&'static str type_name
        +ArrayInstances instances
        +bool import_only
        +is_default() bool
    }
    
    class Value {
        +type_name() &'static str
        +is_default() bool
        +to_string_value() String
    }
    
    GenericThing "1" --> "*" Field : contains
    GenericThing "1" --> "*" Array : contains
    Field "1" --> "1" Value : has
```

Sources:
- [wow_message_parser/src/base_printer/write/items/mod.rs:30-91]()
- [wow_message_parser/src/base_printer/data/items/mod.rs:345-354]()
- [wow_message_parser/src/base_printer/data/items/mod.rs:213-247]()

### Item and Spell Specialized Structures

Version-specific structures define the actual data layout for items and spells:

```mermaid
graph TD
    subgraph "Item Structures"
        VanillaItem["Item (Vanilla)"]
        TBCItem["Item (TBC)"]
        WrathItem["Item (Wrath)"]
    end
    
    subgraph "Common Item Properties"
        Entry["entry: u32"]
        Name["name: &'static str"]
        ClassSubclass["class_and_sub_class: ItemClassAndSubClass"]
        Quality["quality: ItemQuality"]
        InventoryType["inventory_type: InventoryType"]
    end
    
    subgraph "Item Arrays"
        Stats["stats: &[ItemStat]"]
        Damage["damage: &[ItemDamageType]"]
        Spells["spells: &[Spells]"]
        Sockets["sockets: &[ItemSocket]"]
    end
    
    VanillaItem --> Entry
    VanillaItem --> Name
    VanillaItem --> ClassSubclass
    VanillaItem --> Quality
    VanillaItem --> InventoryType
    
    TBCItem --> Entry
    TBCItem --> Name
    TBCItem --> ClassSubclass
    TBCItem --> Quality
    TBCItem --> InventoryType
    
    WrathItem --> Entry
    WrathItem --> Name
    WrathItem --> ClassSubclass
    WrathItem --> Quality
    WrathItem --> InventoryType
    
    VanillaItem --> Stats
    VanillaItem --> Damage
    VanillaItem --> Spells
    
    TBCItem --> Stats
    TBCItem --> Damage
    TBCItem --> Spells
    TBCItem --> Sockets
    
    WrathItem --> Stats
    WrathItem --> Damage
    WrathItem --> Spells
    WrathItem --> Sockets
```

Sources:
- [wow_message_parser/src/base_printer/data/items/vanilla.rs:19-183]()
- [wow_message_parser/src/base_printer/data/items/tbc.rs:13-191]()
- [wow_message_parser/src/base_printer/data/items/wrath.rs:13-198]()

## Data Storage and Optimization

The system uses several optimization techniques to minimize memory usage while maintaining fast lookup performance:

### Memory Optimization

1. **Constant Array Reuse**: Common arrays of data are defined as constants with short names and reused across items.
2. **Integer Size Optimization**: Fields use the smallest possible integer type (u8, u16, etc.) based on the actual data range.
3. **Field Optimization**: Fields with consistent values use baseline values with deviations or constant values when possible.

```mermaid
flowchart TD
    subgraph "Memory Optimization Techniques"
        A["Constant Array Reuse"]
        B["Integer Size Optimization"]
        C["Field Optimization"]
    end
    
    subgraph "Constant Arrays"
        CA["const A:&[ItemSocket]=&[ItemSocket{color: 4,content: 0,},];"]
        CB["const AA:&[Spells]=&[Spells{spell: 14127,...}];"]
    end
    
    subgraph "Field Optimization Types"
        None["None - No optimization"]
        Constant["ConstantValue - Same for all items"]
        Baseline["Baseline - Default with deviations"]
    end
    
    A --> CA
    A --> CB
    
    C --> None
    C --> Constant
    C --> Baseline
```

Sources:
- [wow_message_parser/src/base_printer/data/items/mod.rs:20-132]()
- [wow_items/src/wrath/data.rs:1-20]()
- [wow_spells/src/wrath/data.rs:1-20]()

### Naming and Structure Optimization

The system uses a clever naming strategy for constant arrays that ensures:
1. Most frequently used constants get the shortest names (A, AA, AAA, etc.)
2. Constants are organized based on usage frequency to optimize memory

```
const A:&[ItemSocket]=&[ItemSocket{color: 4,content: 0,},];
const AA:&[Spells]=&[Spells{spell: 14127,spell_trigger: SpellTriggerType::OnEquip,...}];
const AAA:&[ItemStat]=&[ItemStat{stat_type: 7,value: 15,},ItemStat{stat_type: 4,value: 10,},...];
```

Sources:
- [wow_message_parser/src/base_printer/write/items/mod.rs:287-361]()
- [wow_items/src/wrath/data.rs:1-10]()

## Data Access and Lookup

The generated libraries provide efficient lookup functions for accessing game data:

### Lookup Functions

Each game data library provides several ways to access data:

1. **Lookup by ID**: Fastest method using optimized lookup arrays
   ```rust
   pub const fn lookup_item(id: u32) -> Option<&'static Item>
   ```

2. **Get All Items/Spells**: Access to the complete data set
   ```rust
   pub const fn all_items() -> &'static [Item]
   ```

3. **Search by Name**: Find items/spells by name (case-insensitive)
   ```rust
   pub fn lookup_items_by_name(needle: &str) -> impl Iterator<Item = &'static Item>
   pub fn lookup_item_by_name(needle: &str) -> Option<&'static Item>
   ```

```mermaid
sequenceDiagram
    participant Client as "Game Code"
    participant Lookup as "lookup_item()"
    participant Data as "Item Data Array"
    
    Client->>Lookup: lookup_item(12345)
    Lookup->>Lookup: Check ID bounds
    
    alt ID out of bounds
        Lookup-->>Client: None
    else ID within bounds
        Lookup->>Lookup: Calculate lookup index
        Lookup->>Data: Get item at index
        
        alt Item exists
            Data-->>Lookup: &Item
            Lookup-->>Client: Some(&Item)
        else No item at index
            Data-->>Lookup: Invalid index
            Lookup-->>Client: None
        end
    end
```

Sources:
- [wow_message_parser/src/base_printer/write/items/mod.rs:133-215]()

## Code Generation Process

The game data libraries are generated through a sophisticated code generation pipeline:

```mermaid
flowchart LR
    subgraph "Input Sources"
        CSV["CSV Data Files"]
        WOWM[".wowm Files"]
    end
    
    subgraph "Parser Components"
        Parser["Message Parser"]
        DataReader["CSV Data Reader"]
        IR["Intermediate Representation"]
    end
    
    subgraph "Code Generation"
        Optimizations["Field Optimizations"]
        TypeSize["Type Size Calculation"]
        ConstGen["Constant Generator"]
        Definition["Definition Generator"]
        Constructor["Constructor Generator"]
        Printer["Rust Printer"]
    end
    
    subgraph "Output Libraries"
        ItemsLib["wow_items"]
        SpellsLib["wow_spells"]
    end
    
    CSV --> DataReader
    WOWM --> Parser
    DataReader --> IR
    Parser --> IR
    
    IR --> Optimizations
    Optimizations --> TypeSize
    Optimizations --> ConstGen
    IR --> Definition
    IR --> Constructor
    
    TypeSize --> Printer
    ConstGen --> Printer
    Definition --> Printer
    Constructor --> Printer
    
    Printer --> ItemsLib
    Printer --> SpellsLib
```

Sources:
- [wow_message_parser/src/base_printer/write/items/mod.rs:94-132]()
- [wow_message_parser/src/base_printer/write/items/mod.rs:251-285]()
- [wow_message_parser/src/base_printer/write/items/definition.rs:1-31]()

## Data Type Relationships

The game data system relies on enums and constants defined in the `wow_world_base` module, which provides the foundation for all the game data structures:

```mermaid
graph TD
    subgraph "Version-Specific Modules"
        VanillaBase["wow_world_base::vanilla"]
        TBCBase["wow_world_base::tbc"]
        WrathBase["wow_world_base::wrath"]
    end
    
    subgraph "Shared Base Types"
        SharedBase["wow_world_base::shared"]
    end
    
    subgraph "Game Data Types"
        ItemClass["ItemClassAndSubClass"]
        Quality["ItemQuality"]
        InventoryType["InventoryType"]
        AllowedClass["AllowedClass"]
        AllowedRace["AllowedRace"]
        SpellSchool["SpellSchool"]
        AuraMod["AuraMod"]
    end
    
    VanillaBase --> ItemClass
    VanillaBase --> Quality
    VanillaBase --> AllowedClass
    VanillaBase --> AllowedRace
    VanillaBase --> AuraMod
    
    TBCBase --> ItemClass
    TBCBase --> Quality
    TBCBase --> AllowedClass
    TBCBase --> AllowedRace
    TBCBase --> AuraMod
    
    WrathBase --> ItemClass
    WrathBase --> Quality
    WrathBase --> AllowedClass
    WrathBase --> AllowedRace
    WrathBase --> AuraMod
    
    SharedBase --> InventoryType
    SharedBase --> SpellSchool
```

Sources:
- [wow_world_base/src/extended/vanilla/mod.rs]()
- [wow_world_base/src/extended/tbc/mod.rs]()
- [wow_world_base/src/extended/wrath/mod.rs]()
- [wow_message_parser/src/base_printer/data/items/mod.rs:357-436]()

## Usage Examples

### Looking Up Items

```rust
// Looking up an item by ID
if let Some(item) = lookup_item(12345) {
    println!("Found item: {}", item.name());
    
    // Access item properties
    println!("Quality: {:?}", item.quality());
    println!("Level: {}", item.item_level());
    
    // Access item stats
    for stat in item.stats() {
        println!("Stat type: {:?}, value: {}", stat.stat_type, stat.value);
    }
}

// Searching for items by name
for item in lookup_items_by_name("sword") {
    println!("Found sword: {} (ID: {})", item.name(), item.entry());
}
```

### Looking Up Spells

```rust
// Looking up a spell by ID
if let Some(spell) = lookup_spell(8056) {
    println!("Found spell: {}", spell.spell_name());
    
    // Access spell properties
    println!("School: {:?}", spell.school());
    println!("Cast time: {}ms", spell.cast_time());
    
    // Access spell effects
    for effect in spell.effects() {
        println!("Effect type: {:?}, value: {}", effect.effect, effect.base_points);
    }
}
```

## Important Considerations

1. **Memory Efficiency**: The game data is optimized for memory usage, with constants representing common values.

2. **Lookup Performance**: The lookup functions use optimized arrays to provide O(1) access time for item and spell data.

3. **Version Compatibility**: Each version (Vanilla, TBC, Wrath) has its own data definitions to maintain accurate game data representation.

4. **Immutability**: All game data is immutable (using `const` and `&'static` references), ensuring thread safety and preventing accidental modification.

5. **Generated Code**: The game data libraries are generated, so manual modifications will be lost when regenerating the code.

## Related Systems

The game data system integrates with other parts of the codebase:

1. **World Messages**: Game data is referenced in various world messages for item and spell interactions.

2. **Update Masks**: Game object updates may include references to items and spells.

3. **Manual Structures**: Some version-specific structures manually integrate with the game data system.

```mermaid
graph TD
    subgraph "Game Data System"
        Items["wow_items"]
        Spells["wow_spells"]
    end
    
    subgraph "Message System"
        World["wow_world_messages"]
        Login["wow_login_messages"]
    end
    
    subgraph "Base Definitions"
        Base["wow_world_base"]
    end
    
    Items --> Base
    Spells --> Base
    World --> Items
    World --> Spells
    
    subgraph "Manual Extensions"
        NamedGuid["NamedGuid"]
        ItemProperty["VariableItemRandomProperty"]
        AuraMask["AuraMask"]
    end
    
    World --> NamedGuid
    World --> ItemProperty
    World --> AuraMask
```

Sources:
- [wow_world_messages/src/manual/wrath/mod.rs]()
- [wow_world_messages/src/manual/tbc/mod.rs]()
- [wow_world_messages/src/manual/vanilla/mod.rs]()

---

# Page: Item System

# Item System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wow_items/src/tbc/constructors.rs](wow_items/src/tbc/constructors.rs)
- [wow_items/src/tbc/data.rs](wow_items/src/tbc/data.rs)
- [wow_items/src/vanilla/constructors.rs](wow_items/src/vanilla/constructors.rs)
- [wow_items/src/vanilla/data.rs](wow_items/src/vanilla/data.rs)
- [wow_items/src/wrath/constructors.rs](wow_items/src/wrath/constructors.rs)
- [wow_items/src/wrath/data.rs](wow_items/src/wrath/data.rs)
- [wow_message_parser/src/base_printer/data/items/mod.rs](wow_message_parser/src/base_printer/data/items/mod.rs)
- [wow_message_parser/src/base_printer/data/items/tbc.rs](wow_message_parser/src/base_printer/data/items/tbc.rs)
- [wow_message_parser/src/base_printer/data/items/vanilla.rs](wow_message_parser/src/base_printer/data/items/vanilla.rs)
- [wow_message_parser/src/base_printer/data/items/wrath.rs](wow_message_parser/src/base_printer/data/items/wrath.rs)
- [wow_message_parser/src/base_printer/data/mod.rs](wow_message_parser/src/base_printer/data/mod.rs)
- [wow_message_parser/src/base_printer/data/pet_names.rs](wow_message_parser/src/base_printer/data/pet_names.rs)
- [wow_message_parser/src/base_printer/data/spells/mod.rs](wow_message_parser/src/base_printer/data/spells/mod.rs)
- [wow_message_parser/src/base_printer/data/spells/tbc.rs](wow_message_parser/src/base_printer/data/spells/tbc.rs)
- [wow_message_parser/src/base_printer/data/spells/vanilla.rs](wow_message_parser/src/base_printer/data/spells/vanilla.rs)
- [wow_message_parser/src/base_printer/data/spells/wrath.rs](wow_message_parser/src/base_printer/data/spells/wrath.rs)
- [wow_message_parser/src/base_printer/mod.rs](wow_message_parser/src/base_printer/mod.rs)
- [wow_message_parser/src/base_printer/write/items/all_items.rs](wow_message_parser/src/base_printer/write/items/all_items.rs)
- [wow_message_parser/src/base_printer/write/items/constructor.rs](wow_message_parser/src/base_printer/write/items/constructor.rs)
- [wow_message_parser/src/base_printer/write/items/definition.rs](wow_message_parser/src/base_printer/write/items/definition.rs)
- [wow_message_parser/src/base_printer/write/items/mod.rs](wow_message_parser/src/base_printer/write/items/mod.rs)
- [wow_spells/src/tbc/data.rs](wow_spells/src/tbc/data.rs)
- [wow_spells/src/vanilla/data.rs](wow_spells/src/vanilla/data.rs)
- [wow_spells/src/wrath/data.rs](wow_spells/src/wrath/data.rs)
- [wow_world_base/src/extended/shared/mod.rs](wow_world_base/src/extended/shared/mod.rs)
- [wow_world_base/src/extended/tbc/creature_family.rs](wow_world_base/src/extended/tbc/creature_family.rs)
- [wow_world_base/src/extended/tbc/trigger/triggers.rs](wow_world_base/src/extended/tbc/trigger/triggers.rs)
- [wow_world_base/src/extended/vanilla/creature_family.rs](wow_world_base/src/extended/vanilla/creature_family.rs)
- [wow_world_base/src/extended/vanilla/trigger/triggers.rs](wow_world_base/src/extended/vanilla/trigger/triggers.rs)
- [wow_world_base/src/extended/wrath/creature_family.rs](wow_world_base/src/extended/wrath/creature_family.rs)
- [wow_world_base/src/extended/wrath/trigger/triggers.rs](wow_world_base/src/extended/wrath/trigger/triggers.rs)

</details>



The Item System in the `wow_messages` repository provides a comprehensive framework for representing, storing, and accessing World of Warcraft item data. This system efficiently handles item definitions across multiple WoW expansions (Vanilla, The Burning Crusade, and Wrath of the Lich King) with a focus on memory optimization and performance. For information on spell data, see [Spell System](#6.2).

## System Overview

The Item System consists of several components:

1. **Item Definition Structure** - A Rust struct that efficiently represents item data
2. **Code Generation Pipeline** - Converts raw item data from CSV files into optimized Rust code
3. **Item Lookup System** - Fast access to items by ID and other properties
4. **Data Representation** - Handles item properties, stats, spells, and other attributes

```mermaid
flowchart TD
    subgraph "Data Sources"
        CSV["CSV Files"]
    end

    subgraph "Item Generation System"
        Parser["Item Data Parser"]
        Optimizer["Data Optimizer"]
        CodeGen["Code Generator"]
    end

    subgraph "Generated Items Library"
        ItemDef["Item Definition"]
        ItemData["Item Data Arrays"]
        ItemLookup["Lookup Functions"]
    end

    CSV --> Parser
    Parser --> Optimizer
    Optimizer --> CodeGen
    CodeGen --> ItemDef
    CodeGen --> ItemData
    CodeGen --> ItemLookup

    User["Application Code"] --> ItemLookup
```

Sources: [wow_message_parser/src/base_printer/data/items/mod.rs](), [wow_message_parser/src/base_printer/mod.rs](), [wow_message_parser/src/base_printer/write/items/mod.rs]()

## Item Definition Structure

The Item System represents items using a highly optimized `Item` struct, with specific implementations for each WoW expansion. The structure is designed to be memory-efficient while providing all necessary item properties.

```mermaid
classDiagram
    class Item {
        +entry: u16
        +name: &str
        +class_and_sub_class: ItemClassAndSubClass
        +display_id: u16
        +quality: ItemQuality
        +flags: u32
        +buy_price: u32
        +sell_price: u32
        +inventory_type: InventoryType
        +item_level: i16
        +stats: &[ItemStat]
        +damage_types: &[ItemDamageType]
        +spells: &[Spells]
        +sockets: &[ItemSocket]
        +entry() u32
        +name() &str
        +lookup_item(id) Option~&Item~
        +lookup_items_by_name(name) Iterator
    }

    class ItemStat {
        +stat_type: u8
        +value: i32
    }

    class ItemDamageType {
        +damage_minimum: f32
        +damage_maximum: f32
        +school: SpellSchool
    }

    class Spells {
        +spell: u32
        +spell_trigger: SpellTriggerType
        +spell_charges: i32
        +spell_ppm_rate: f32
        +spell_cooldown: i32
    }

    Item --> "0..*" ItemStat : contains
    Item --> "0..*" ItemDamageType : contains
    Item --> "0..*" Spells : contains
```

The `Item` struct varies slightly between expansions, with fields added or modified to accommodate expansion-specific features. The system uses type safety to ensure each expansion's items have the correct structure.

Sources: [wow_message_parser/src/base_printer/write/items/definition.rs](), [wow_items/src/wrath/data.rs](), [wow_items/src/tbc/data.rs](), [wow_items/src/vanilla/data.rs]()

## Data Representation and Memory Optimization

The Item System employs several innovative techniques to optimize memory usage while preserving all necessary data:

1. **Field Optimization** - Common field values are stored once and referenced
2. **Type Optimization** - Uses the smallest possible integer type for fields
3. **Array Deduplication** - Shared arrays (like spells, stats) are defined once and referenced
4. **Constant Arrays** - Auto-generated compact constant arrays for item properties

```mermaid
flowchart TD
    subgraph "Memory Optimization System"
        Analyzer["Field Analyzer"]
        TypeOpt["Type Optimizer"]
        Deduplicator["Array Deduplicator"]
        ConstGen["Constant Generator"]
    end

    subgraph "Optimization Outputs"
        OptimizedFields["Optimized Fields"]
        SmallestTypes["Optimized Types"]
        SharedArrays["Shared Arrays"]
        Constants["Item Constants"]
    end

    RawData["Raw Item Data"] --> Analyzer
    Analyzer --> OptimizedFields
    
    OptimizedFields --> TypeOpt
    TypeOpt --> SmallestTypes
    
    OptimizedFields --> Deduplicator
    Deduplicator --> SharedArrays
    
    SharedArrays --> ConstGen
    ConstGen --> Constants
    
    OptimizedFields --> ItemStruct["Item Structure"]
    SmallestTypes --> ItemStruct
    SharedArrays --> ItemData["Item Data"]
    Constants --> ItemData
```

The system automatically analyzes the full dataset to determine optimal types and structures. For example, if all items in a field use values that fit in `u8`, the system will use that type instead of `u32`, saving significant memory.

Sources: [wow_message_parser/src/base_printer/data/items/mod.rs:20-211](), [wow_message_parser/src/base_printer/write/items/mod.rs:261-285]()

## Item Generation Pipeline

The Item System uses a sophisticated pipeline to convert raw data into optimized Rust code:

1. **Data Retrieval** - Reads item data from CSV files
2. **Analysis and Optimization** - Determines optimal representation
3. **Code Generation** - Produces efficient Rust code
4. **Library Creation** - Compiles into usable libraries for different expansions

```mermaid
flowchart LR
    subgraph "Data Sources"
        SQLite["SQLite Database"]
        CSV["CSV Files"]
    end

    subgraph "Processing Pipeline"
        CsvReader["CSV Reader"]
        Analyzer["Data Analyzer"]
        Optimizer["Optimizations"]
        DataGen["Item Data Generator"]
        DefGen["Definition Generator"]
        ConstGen["Constructor Generator"]
        PubGen["Public Interface Generator"]
    end

    subgraph "Output Files"
        DataFile["data.rs"]
        DefFile["definition.rs"]
        ConstFile["constructors.rs"]
        ModFile["mod.rs"]
    end

    SQLite --> CSV
    CSV --> CsvReader
    CsvReader --> Analyzer
    Analyzer --> Optimizer
    
    Optimizer --> DataGen
    Optimizer --> DefGen
    Optimizer --> ConstGen
    Optimizer --> PubGen
    
    DataGen --> DataFile
    DefGen --> DefFile
    ConstGen --> ConstFile
    PubGen --> ModFile
```

This pipeline runs during the build process, generating version-specific item libraries for Vanilla, TBC, and Wrath expansions. The generated code is automatically optimized for both memory efficiency and lookup performance.

Sources: [wow_message_parser/src/base_printer/mod.rs:144-266](), [wow_message_parser/src/base_printer/data/mod.rs:43-79]()

## Item Lookup System

The Item System provides efficient lookup capabilities through several optimized functions:

1. **`lookup_item(id)`** - Fast O(1) lookup by item ID
2. **`lookup_items_by_name(needle)`** - Returns items containing the given string in their name
3. **`lookup_item_by_name(needle)`** - Returns the first item matching the name query
4. **`all_items()`** - Returns a reference to all items

```mermaid
flowchart TD
    User["Application Code"] --> LookupById["lookup_item(id)"]
    User --> LookupByName["lookup_items_by_name(needle)"]
    User --> FirstByName["lookup_item_by_name(needle)"]
    User --> AllItems["all_items()"]
    
    subgraph "Item Data Storage"
        ItemsArray["Z________DATA: &[Item]"]
        LookupArray["Z________LOOKUP: &[u16/u8]"]
    end
    
    LookupById --> LookupLogic["1. Check range\n2. Get index from LOOKUP\n3. Return item from DATA"]
    LookupLogic --> LookupArray
    LookupLogic --> ItemsArray
    
    LookupByName --> NameSearchLogic["Filter items with\nname containing needle"]
    NameSearchLogic --> ItemsArray
    
    FirstByName --> FirstMatchLogic["Find first item with\nname containing needle"]
    FirstMatchLogic --> ItemsArray
    
    AllItems --> ItemsArray
```

The lookup system uses a special optimized array that maps item IDs to array indices, providing O(1) lookup performance without requiring a full hash map. This approach conserves memory while maintaining excellent performance characteristics.

Sources: [wow_message_parser/src/base_printer/write/items/mod.rs:133-214](), [wow_message_parser/src/base_printer/write/items/all_items.rs:10-68]()

## Item Components and Properties

Items consist of several components that represent their various attributes:

### Item Stats

Stats define the attribute bonuses an item provides (strength, agility, etc.). They're represented as an array of `ItemStat` structures associated with each item.

### Item Spells

Spells define special effects that items can trigger (on equip, on use, etc.). They're represented as an array of `Spells` structures.

### Item Sockets

Sockets allow gems to be inserted into items (in TBC and Wrath). They're represented as an array of `ItemSocket` structures.

### Item Damage

Weapon damage values, represented as an array of `ItemDamageType` structures with minimum/maximum values and damage school.

```mermaid
flowchart TD
    Item["Item"] --> Stats["ItemStat[]"]
    Item --> Spells["Spells[]"]
    Item --> Sockets["ItemSocket[]"]
    Item --> Damage["ItemDamageType[]"]
    
    subgraph "ItemStat Properties"
        StatType["stat_type: u8"]
        StatValue["value: i32"]
    end
    
    subgraph "Spells Properties"
        SpellId["spell: u32"]
        SpellTrigger["spell_trigger: SpellTriggerType"]
        SpellCharges["spell_charges: i32"]
        SpellPpm["spell_ppm_rate: f32"]
        SpellCooldown["spell_cooldown: i32"]
    end
    
    subgraph "ItemSocket Properties"
        SocketColor["color: u8"]
        SocketContent["content: u8"]
    end
    
    subgraph "ItemDamageType Properties"
        DamageMin["damage_minimum: f32"]
        DamageMax["damage_maximum: f32"]
        DamageSchool["school: SpellSchool"]
    end
    
    Stats --> StatType
    Stats --> StatValue
    
    Spells --> SpellId
    Spells --> SpellTrigger
    Spells --> SpellCharges
    Spells --> SpellPpm
    Spells --> SpellCooldown
    
    Sockets --> SocketColor
    Sockets --> SocketContent
    
    Damage --> DamageMin
    Damage --> DamageMax
    Damage --> DamageSchool
```

These components are implemented as separate structures to optimize memory usage. Many items share identical arrays of these components, so the system stores these arrays once and references them from multiple items.

Sources: [wow_message_parser/src/base_printer/data/items/mod.rs:212-442](), [wow_items/src/wrath/data.rs:1-69](), [wow_items/src/tbc/data.rs:1-64]()

## Cross-Expansion Compatibility

The Item System handles differences between WoW expansions through version-specific implementations:

| Feature | Vanilla | TBC | Wrath |
|---------|---------|-----|-------|
| Item Stats | ✓ | ✓ | ✓ |
| Item Spells | ✓ | ✓ | ✓ |
| Item Sockets | ✗ | ✓ | ✓ |
| Item Flags2 | ✗ | ✗ | ✓ |
| Socket Bonus | ✗ | ✓ | ✓ |
| Gem Properties | ✗ | ✓ | ✓ |

Each expansion has its own module with appropriate data structures and implementations. The system uses Rust's module system to ensure type safety between different expansion's items.

Sources: [wow_message_parser/src/base_printer/mod.rs:24-51](), [wow_message_parser/src/base_printer/data/items/vanilla.rs](), [wow_message_parser/src/base_printer/data/items/tbc.rs](), [wow_message_parser/src/base_printer/data/items/wrath.rs]()

## Usage Examples

### Looking Up Items by ID

```rust
use wow_items::wrath::lookup_item;

// Get an item by ID
if let Some(item) = lookup_item(12345) {
    println!("Found item: {} (level {})", item.name(), item.item_level());
}
```

### Searching Items by Name

```rust
use wow_items::wrath::lookup_items_by_name;

// Find all items containing "sword" in the name
for item in lookup_items_by_name("sword") {
    println!("Found sword: {} (ID: {})", item.name(), item.entry());
}
```

### Accessing Item Properties

```rust
use wow_items::wrath::lookup_item;

if let Some(item) = lookup_item(12345) {
    // Access basic properties
    println!("Item: {}", item.name());
    println!("Quality: {:?}", item.quality());
    println!("Class: {:?}", item.class_and_sub_class());
    
    // Access stats
    for stat in item.stats() {
        println!("Stat: {:?} = {}", stat.stat_type(), stat.value());
    }
    
    // Access spells
    for spell in item.spells() {
        println!("Spell: {} (trigger: {:?})", spell.spell(), spell.spell_trigger());
    }
}
```

Sources: [wow_message_parser/src/base_printer/write/items/mod.rs:139-213]()

## Conclusion

The Item System provides a robust, efficient, and flexible way to work with World of Warcraft item data. Through careful optimization and code generation, it offers excellent performance while maintaining a clean and usable API. The system handles the complexity of different expansions, complex item properties, and efficient storage, allowing developers to focus on using the item data rather than managing it.

Sources: [wow_message_parser/src/base_printer/mod.rs](), [wow_message_parser/src/base_printer/write/items/mod.rs](), [wow_message_parser/src/base_printer/data/items/mod.rs]()

---

# Page: Spell System

# Spell System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wow_items/src/tbc/constructors.rs](wow_items/src/tbc/constructors.rs)
- [wow_items/src/tbc/data.rs](wow_items/src/tbc/data.rs)
- [wow_items/src/vanilla/constructors.rs](wow_items/src/vanilla/constructors.rs)
- [wow_items/src/vanilla/data.rs](wow_items/src/vanilla/data.rs)
- [wow_items/src/wrath/constructors.rs](wow_items/src/wrath/constructors.rs)
- [wow_items/src/wrath/data.rs](wow_items/src/wrath/data.rs)
- [wow_message_parser/src/base_printer/data/items/mod.rs](wow_message_parser/src/base_printer/data/items/mod.rs)
- [wow_message_parser/src/base_printer/data/items/tbc.rs](wow_message_parser/src/base_printer/data/items/tbc.rs)
- [wow_message_parser/src/base_printer/data/items/vanilla.rs](wow_message_parser/src/base_printer/data/items/vanilla.rs)
- [wow_message_parser/src/base_printer/data/items/wrath.rs](wow_message_parser/src/base_printer/data/items/wrath.rs)
- [wow_message_parser/src/base_printer/write/items/all_items.rs](wow_message_parser/src/base_printer/write/items/all_items.rs)
- [wow_message_parser/src/base_printer/write/items/constructor.rs](wow_message_parser/src/base_printer/write/items/constructor.rs)
- [wow_message_parser/src/base_printer/write/items/definition.rs](wow_message_parser/src/base_printer/write/items/definition.rs)
- [wow_message_parser/src/base_printer/write/items/mod.rs](wow_message_parser/src/base_printer/write/items/mod.rs)
- [wow_spells/src/tbc/data.rs](wow_spells/src/tbc/data.rs)
- [wow_spells/src/vanilla/data.rs](wow_spells/src/vanilla/data.rs)
- [wow_spells/src/wrath/data.rs](wow_spells/src/wrath/data.rs)
- [wow_world_base/src/extended/tbc/mod.rs](wow_world_base/src/extended/tbc/mod.rs)
- [wow_world_base/src/extended/vanilla/mod.rs](wow_world_base/src/extended/vanilla/mod.rs)
- [wow_world_base/src/extended/wrath/mod.rs](wow_world_base/src/extended/wrath/mod.rs)
- [wow_world_messages/src/manual/tbc/mod.rs](wow_world_messages/src/manual/tbc/mod.rs)
- [wow_world_messages/src/manual/vanilla/mod.rs](wow_world_messages/src/manual/vanilla/mod.rs)
- [wow_world_messages/src/manual/wrath/mod.rs](wow_world_messages/src/manual/wrath/mod.rs)

</details>



The Spell System in the WoW Messages project provides a comprehensive representation of World of Warcraft spell data for different game versions (Vanilla, The Burning Crusade, and Wrath of the Lich King). This component manages spell definitions, effects, and related attributes in a structured format for use in game client and server implementations. For information about the item system that interacts with spells, see [Item System](#6.1).

## Architecture Overview

The Spell System is built upon the WoW Messages framework, which parses `.wowm` definition files into intermediate representations and generates Rust code. The spell data is stored in version-specific structures that capture all the properties needed to accurately represent WoW spells.

### Spell System in WoW Messages Architecture

```mermaid
graph TD
    subgraph "Message Definition"
        WOWM[".wowm Files"]
    end
    
    subgraph "WoW Message Parser"
        Parser["Parser"]
        IR["Intermediate Representation"]
        CodeGen["Code Generator"]
    end
    
    subgraph "Generated Libraries"
        WS["wow_spells"]
        WI["wow_items"]
        WWB["wow_world_base"]
    end
    
    WOWM --> Parser
    Parser --> IR
    IR --> CodeGen
    CodeGen --> WS
    CodeGen --> WI
    CodeGen --> WWB
    
    WWB --> WS
    
    subgraph "Expansion Versions"
        V["Vanilla"]
        TBC["The Burning Crusade"]
        Wrath["Wrath of the Lich King"]
    end
    
    WS --> V
    WS --> TBC
    WS --> Wrath
```

Sources: [wow_message_parser/src/base_printer/write/items/mod.rs:31-92]()

## Core Data Structures

The Spell System is built around several key data structures that define how spell data is represented and manipulated.

### Key Data Structures

```mermaid
graph TD
    Spell["Spell"] -->|"has"| SpellEffects["SpellEffects"]
    SpellEffects -->|"uses"| AuraMod["AuraMod"]
    SpellData["SpellData Constants"] -->|"contains"| SpellEffects
    
    SpellEntry["entry: u32"] --- Spell
    SpellName["spell_name: &str"] --- Spell
    
    EffectType["effect: u32"] --- SpellEffects
    DieSides["die_sides: int"] --- SpellEffects
    BasePoints["base_points: int"] --- SpellEffects
    DicePerLevel["dice_per_level: float"] --- SpellEffects
    Mechanic["mechanic: int"] --- SpellEffects
    TargetA["implicit_target_a: int"] --- SpellEffects
    TargetB["implicit_target_b: int"] --- SpellEffects
    AuraName["apply_aura_name: AuraMod"] --- SpellEffects
    DamageMultiplier["damage_multiplier: float"] --- SpellEffects
    TriggerSpell["trigger_spell: int"] --- SpellEffects
    
    AuraDummy["Dummy"] --- AuraMod
    AuraStun["ModStun"] --- AuraMod
    AuraHaste["ModMeleeHaste"] --- AuraMod 
    AuraHealth["ModIncreaseHealthPercent"] --- AuraMod
    AuraDmg["ModDamagePercentDone"] --- AuraMod
    AuraTransform["Transform"] --- AuraMod
```

Sources: [wow_spells/src/tbc/data.rs:1-57](), [wow_spells/src/wrath/data.rs:1-62]()

### SpellEffects Structure

The `SpellEffects` structure is the core component of the spell system, defining all properties of a spell effect:

| Field Name | Type | Description |
|------------|------|-------------|
| effect | u32 | Defines the type of effect (damage, heal, summon, etc.) |
| die_sides | i32 | Dice sides for random damage/healing |
| base_dice | i32 | Base dice value for calculations |
| dice_per_level | f32 | Scaling factor per character level |
| base_points | i32 | Base value for the effect |
| mechanic | i32 | Effect mechanic type |
| implicit_target_a | i32 | Primary target designation |
| implicit_target_b | i32 | Secondary target designation |
| radius_index | i32 | References radius value for AoE effects |
| apply_aura_name | AuraMod | Type of aura to apply |
| amplitude | i32 | Periodicity for periodic effects (in ms) |
| multiple_value | f32 | Multiplier for effect calculations |
| chain_target | i32 | Number of targets for chain effects |
| item_type | i32 | Item requirement or creation |
| misc_value | i32 | Miscellaneous value depends on effect type |
| misc_value_b | i32 | Additional miscellaneous value |
| trigger_spell | i32 | ID of spell to trigger |
| points_per_combo_point | f32 | Scaling per combo point |
| damage_multiplier | f32 | Direct multiplier for damage effects |

Additional fields in Wrath version:
| Field Name | Type | Description |
|------------|------|-------------|
| spell_class_mask1-3 | u32 | Spell class restrictions |
| bonus_coefficient | f32 | Spell power coefficient |

Sources: [wow_spells/src/tbc/data.rs:1-57](), [wow_spells/src/wrath/data.rs:1-62]()

### AuraMod Enumeration

The `AuraMod` enumeration defines all possible aura modifications a spell can apply. This is a comprehensive list that includes effects like:

- `Dummy`: Placeholder effect handled by custom code
- `ModStun`: Stun effect
- `ModMeleeHaste`: Attack speed modification
- `ModHealingDone`: Healing power modification
- `ModIncreaseHealthPercent`: Percentage health increase
- `ModDamagePercentTaken`: Damage taken modifier
- `Transform`: Visual transformation
- `WaterWalk`: Water walking ability
- `FeatherFall`: Slow fall ability
- `ModRegen`: Health regeneration modifier
- `ModPowerRegen`: Mana/energy regeneration modifier

In total, there are over 200 different aura modifications available, with some differences between game versions.

Sources: [wow_spells/src/tbc/data.rs:1-57](), [wow_world_base/src/extended/vanilla/mod.rs:1-74](), [wow_world_base/src/extended/tbc/mod.rs:1-67](), [wow_world_base/src/extended/wrath/mod.rs:1-97]()

## Spell Data Storage and Generation

Spell data is stored in version-specific Rust files as constant arrays. The naming convention uses alphabetic patterns (A, AA, AAA, etc.) to optimize the space required for storage.

### Data Generation Pipeline

```mermaid
flowchart LR
    WOWM[".wowm Files"] --> Parser["Parser"]
    Parser --> IR["Intermediate Representation"]
    IR --> BasePrinter["Base Printer"]
    BasePrinter --> SpellGen["Spell Data Generator"]
    SpellGen --> ConstArrays["Constant Array Declaration"]
    SpellGen --> LookupMethods["Lookup Methods"]
    
    ConstArrays --> DataFile["data.rs Files"]
    LookupMethods --> PublicAPI["Public API"]
    
    DataFile --> SpellsLib["wow_spells Library"]
    PublicAPI --> SpellsLib
    
    subgraph "Example Constant Array"
        Example["const AAA: &[SpellEffects] = &[SpellEffects{...}];"]
    end
```

Sources: [wow_message_parser/src/base_printer/write/items/mod.rs:251-285](), [wow_message_parser/src/base_printer/data/items/mod.rs:87-124]()

## Version Differences

The Spell System maintains separate implementations for each supported World of Warcraft version. Key differences include:

### Vanilla (1.12.x)

- Basic spell effect structure
- Limited aura modifications
- Simpler targeting system

### The Burning Crusade (2.4.3)

- Expanded aura modification types
- Additional spell effect fields
- More complex targeting options
- Enhanced data for spell mechanics

### Wrath of the Lich King (3.3.5)

- Additional fields:
  - `spell_class_mask1`, `spell_class_mask2`, `spell_class_mask3`: For class-specific spell interactions
  - `bonus_coefficient`: Improved spell power scaling
- Expanded aura types for Death Knight class and new mechanics
- Enhanced integration with achievement system

Sources: [wow_spells/src/vanilla/data.rs:1-60](), [wow_spells/src/tbc/data.rs:1-57](), [wow_spells/src/wrath/data.rs:1-62]()

## Spell Data Organization

The spell data is stored in a space-optimized format where identical spell effect arrays are reused through constant references. This approach significantly reduces the binary size and memory footprint of the library.

### Constant Naming Strategy

```mermaid
graph TD
    SpellData["Spell Data"]
    SpellData --> UniqueEffects["Unique Effect Arrays"]
    SpellData --> CommonEffects["Common Effect Arrays"]
    
    UniqueEffects --> SingleUse["Used by one spell"]
    CommonEffects --> MultiUse["Used by multiple spells"]
    
    SingleUse --> LongNames["Longer constant names (AABC, AABCZ, etc.)"]
    MultiUse --> ShortNames["Shorter constant names (A, AB, AAB, etc.)"]
    
    subgraph "Constant Reference Example"
        Spell1["Spell ID 123"] -->|"references"| ConstA["const AAB"]
        Spell2["Spell ID 456"] -->|"references"| ConstA
        Spell3["Spell ID 789"] -->|"references"| ConstB["const AABCZ"]
    end
```

Sources: [wow_message_parser/src/base_printer/write/items/mod.rs:287-347](), [wow_spells/src/tbc/data.rs:1-13](), [wow_spells/src/wrath/data.rs:1-17]()

## Lookup and Access Methods

The Spell System provides efficient lookup methods for retrieving spell data:

```rust
// Look up a spell by ID
pub const fn lookup_spell(id: u32) -> Option<&'static Spell>

// Get all spells
pub const fn all_spells() -> &'static [Spell]

// Find spells by name (case-insensitive search)
pub fn lookup_spells_by_name(needle: &str) -> impl Iterator<Item = &'static Spell>

// Find first spell matching name
pub fn lookup_spell_by_name(needle: &str) -> Option<&'static Spell>
```

These methods provide a convenient interface for accessing spell data in client or server applications. The lookup is optimized using pre-computed arrays that enable O(1) access time for ID-based lookups.

Sources: [wow_message_parser/src/base_printer/write/items/mod.rs:133-215]()

## Integration with Other Systems

The Spell System integrates with several other components of the WoW Messages framework:

### Item System Integration

Spells often reference items (through the `item_type` field) and can be triggered by items. The Item System maintains references to spells that can be cast from items.

### World Message Integration

Spell data is used in various world messages, including:
- Spell casting messages
- Aura application and removal
- Character stats and buffs
- Combat logs
- Visual effects

### Multi-Version Support

The code generation system creates version-specific implementations, allowing applications to support multiple WoW versions while maintaining type safety and correct behavior for each version.

Sources: [wow_world_base/src/extended/vanilla/mod.rs:15-19](), [wow_world_base/src/extended/tbc/mod.rs:15-19](), [wow_world_base/src/extended/wrath/mod.rs:19-23](), [wow_world_messages/src/manual/vanilla/mod.rs:3-4](), [wow_world_messages/src/manual/tbc/mod.rs:3-4](), [wow_world_messages/src/manual/wrath/mod.rs:7-8]()

## Usage Example

Accessing spell data from code:

```rust
// Look up a spell by ID
if let Some(spell) = lookup_spell(12345) {
    println!("Spell name: {}", spell.spell_name());
    
    // Access effects
    for effect in spell.effects() {
        if effect.apply_aura_name == AuraMod::ModDamagePercentDone {
            println!("Damage modifier: {}%", effect.base_points + 1);
        }
    }
}

// Find spells by name
for spell in lookup_spells_by_name("fireball") {
    println!("Found spell: {} (ID: {})", spell.spell_name(), spell.entry());
}
```

This approach provides type-safe access to spell data with proper handling of version-specific differences.

---

# Page: Authentication and Communication

# Authentication and Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tbc_server/Cargo.toml](examples/tbc_server/Cargo.toml)
- [examples/tbc_server/src/auth.rs](examples/tbc_server/src/auth.rs)
- [examples/tbc_server/src/world.rs](examples/tbc_server/src/world.rs)
- [examples/vanilla_client/Cargo.toml](examples/vanilla_client/Cargo.toml)
- [examples/vanilla_client/src/auth.rs](examples/vanilla_client/src/auth.rs)
- [examples/vanilla_client/src/server.rs](examples/vanilla_client/src/server.rs)
- [examples/vanilla_server/Cargo.toml](examples/vanilla_server/Cargo.toml)
- [examples/vanilla_server/src/auth.rs](examples/vanilla_server/src/auth.rs)
- [examples/vanilla_server/src/world.rs](examples/vanilla_server/src/world.rs)
- [examples/wrath_server/Cargo.toml](examples/wrath_server/Cargo.toml)
- [examples/wrath_server/src/auth.rs](examples/wrath_server/src/auth.rs)
- [examples/wrath_server/src/world.rs](examples/wrath_server/src/world.rs)
- [wow_login_messages/src/logon/version_2/cmd_auth_logon_challenge_server.rs](wow_login_messages/src/logon/version_2/cmd_auth_logon_challenge_server.rs)
- [wow_login_messages/src/logon/version_2/cmd_auth_logon_proof_client.rs](wow_login_messages/src/logon/version_2/cmd_auth_logon_proof_client.rs)
- [wow_login_messages/src/logon/version_2/cmd_auth_logon_proof_server.rs](wow_login_messages/src/logon/version_2/cmd_auth_logon_proof_server.rs)
- [wow_login_messages/src/logon/version_2/cmd_auth_reconnect_challenge_server.rs](wow_login_messages/src/logon/version_2/cmd_auth_reconnect_challenge_server.rs)
- [wow_login_messages/src/logon/version_3/cmd_auth_logon_challenge_server.rs](wow_login_messages/src/logon/version_3/cmd_auth_logon_challenge_server.rs)
- [wow_login_messages/src/logon/version_3/cmd_auth_logon_proof_client.rs](wow_login_messages/src/logon/version_3/cmd_auth_logon_proof_client.rs)
- [wow_login_messages/src/logon/version_5/cmd_auth_logon_proof_server.rs](wow_login_messages/src/logon/version_5/cmd_auth_logon_proof_server.rs)
- [wow_login_messages/src/logon/version_8/cmd_auth_logon_proof_server.rs](wow_login_messages/src/logon/version_8/cmd_auth_logon_proof_server.rs)
- [wow_login_messages/src/logon/version_8/cmd_auth_reconnect_challenge_server.rs](wow_login_messages/src/logon/version_8/cmd_auth_reconnect_challenge_server.rs)
- [wow_message_parser/Cargo.toml](wow_message_parser/Cargo.toml)
- [wow_message_parser/wowm/world/character_screen/cmsg_auth_session.wowm](wow_message_parser/wowm/world/character_screen/cmsg_auth_session.wowm)
- [wow_world_messages/Cargo.toml](wow_world_messages/Cargo.toml)
- [wowm_language/src/docs/cmsg_auth_session.md](wowm_language/src/docs/cmsg_auth_session.md)

</details>



This page documents the authentication and communication protocols used within the `wow_messages` system. It covers how clients and servers exchange messages to authenticate users and establish secure encrypted communication channels for World of Warcraft game traffic.

## Authentication Flow Overview

The authentication process in World of Warcraft consists of two distinct phases:

1. **Login Server Authentication** - Uses the Secure Remote Password (SRP) protocol to authenticate the user without transmitting passwords
2. **World Server Authentication** - Establishes a secure connection between client and game world server

```mermaid
sequenceDiagram
    participant "Client" as C
    participant "Login Server" as LS
    participant "World Server" as WS
    
    C->>LS: CMD_AUTH_LOGON_CHALLENGE_Client
    Note over C,LS: Contains username, client version
    LS->>C: CMD_AUTH_LOGON_CHALLENGE_Server
    Note over LS,C: Contains server key, salt, prime
    C->>LS: CMD_AUTH_LOGON_PROOF_Client
    Note over C,LS: Contains client proof
    LS->>C: CMD_AUTH_LOGON_PROOF_Server
    Note over LS,C: Confirms auth success
    C->>LS: CMD_REALM_LIST_Client
    LS->>C: CMD_REALM_LIST_Server
    Note over LS,C: List of available realms

    C->>WS: CMSG_AUTH_SESSION
    Note over C,WS: Contains username, client proof
    WS->>C: SMSG_AUTH_RESPONSE
    Note over WS,C: Confirms auth successful

    Note over C,WS: Begin encrypted communication
    C->>WS: CMSG_PLAYER_LOGIN
    WS->>C: SMSG_UPDATE_OBJECT
```

Sources:
- [examples/wrath_server/src/auth.rs:1-199]()
- [examples/vanilla_client/src/auth.rs:1-88]()
- [examples/vanilla_server/src/auth.rs:1-359]()

## Login Server Authentication

The login authentication uses the Secure Remote Password (SRP6) protocol, which is a cryptographic authentication system that allows secure verification without sending passwords over the network.

### SRP Authentication Flow

```mermaid
graph TD
    subgraph "Client-side"
        A["CMD_AUTH_LOGON_CHALLENGE_Client"]
        D["CMD_AUTH_LOGON_PROOF_Client"]
        F["Verify Server Proof"]
        G["Generate Session Key"]
    end
    
    subgraph "Server-side"
        B["CMD_AUTH_LOGON_CHALLENGE_Server"]
        C["Generate Server Proof"]
        E["CMD_AUTH_LOGON_PROOF_Server"]
        H["Verify Client Proof"]
    end
    
    A --> B
    B --> D
    D --> H
    H --> C
    C --> E
    E --> F
    F --> G
```

Sources:
- [wow_login_messages/src/logon/version_2/cmd_auth_logon_challenge_server.rs:1-179]()
- [wow_login_messages/src/logon/version_3/cmd_auth_logon_challenge_server.rs:1-450]()
- [wow_login_messages/src/logon/version_2/cmd_auth_logon_proof_server.rs:1-350]()

### Challenge Phase

The challenge phase starts the authentication process:

1. The client sends username, client version, and other system information
2. The server responds with cryptographic parameters:
   - Server public key
   - Generator
   - Large safe prime
   - Salt (from user's password)
   - CRC salt (for integrity verification)

### Proof Phase

The proof phase allows the client and server to verify each other:

1. The client calculates and sends its proof based on:
   - Client public key
   - Client proof (hash of shared secrets)
   - CRC hash for integrity verification
2. The server verifies the client proof and responds with:
   - Server proof
   - Hardware survey ID
   - (Optional) Account flags

The message structure varies slightly between versions, with Version 8 (used in Wrath of the Lich King) including additional fields like `account_flag` and `unknown` parameters.

Sources:
- [wow_login_messages/src/logon/version_8/cmd_auth_logon_proof_server.rs:1-570]()
- [wow_login_messages/src/logon/version_2/cmd_auth_logon_proof_client.rs:1-390]()

### Realm Selection

After authentication, the client can request a list of available realms:

1. Client sends `CMD_REALM_LIST_Client`
2. Server responds with `CMD_REALM_LIST_Server` containing realm information:
   - Realm type (PvE, PvP, etc.)
   - Population status
   - Address and port
   - Number of characters
   - Realm category and ID

Sources:
- [examples/vanilla_server/src/auth.rs:170-199]()
- [examples/wrath_server/src/auth.rs:174-199]()

## Version Support

The authentication system supports different protocol versions for various WoW releases:

| Protocol Version | WoW Client Version | Notable Differences |
|------------------|-------------------|---------------------|
| Version 2        | Vanilla (1.2-1.11)| Basic SRP authentication |
| Version 3        | Vanilla (1.12)    | Added security flag support |
| Version 5        | TBC Pre-patch     | Additional fields in proof response |
| Version 8        | TBC, Wrath        | Added locked enforcement and PIN support |

Sources:
- [wow_login_messages/src/logon/version_2/cmd_auth_logon_challenge_server.rs]()
- [wow_login_messages/src/logon/version_3/cmd_auth_logon_challenge_server.rs]()
- [wow_login_messages/src/logon/version_8/cmd_auth_logon_proof_server.rs]()

## World Server Authentication

After completing login server authentication, the client must authenticate with the world server:

```mermaid
sequenceDiagram
    participant "Client" as C
    participant "World Server" as W
    
    W->>C: SMSG_AUTH_CHALLENGE
    Note over W,C: Contains server seed
    C->>W: CMSG_AUTH_SESSION
    Note over C,W: Username, client seed, proof
    W->>W: Verify with session key
    W->>C: SMSG_AUTH_RESPONSE
    Note over W,C: Success or failure
    
    alt Authentication succeeds
        Note over C,W: Begin encrypted communication
        C->>W: CMSG_CHAR_ENUM
        W->>C: SMSG_CHAR_ENUM
        C->>W: CMSG_PLAYER_LOGIN
        W->>C: SMSG_UPDATE_OBJECT
    else Authentication fails
        W->>C: Error response
    end
```

The `CMSG_AUTH_SESSION` message structure varies between WoW versions:

### Vanilla/TBC:
```
- build (u32)
- server_id (u32)
- username (CString)
- client_seed (u32)
- client_proof (u8[20])
- addon_info (AddonInfo[])
```

### Wrath:
```
- client_build (u32)
- login_server_id (u32)
- username (CString)
- login_server_type (u32)
- client_seed (u32)
- region_id (u32)
- battleground_id (u32)
- realm_id (u32)
- dos_response (u64)
- client_proof (u8[20])
- addon_info (u8[])
```

Sources:
- [examples/vanilla_server/src/world.rs:1-65]()
- [wow_message_parser/wowm/world/character_screen/cmsg_auth_session.wowm:1-162]()
- [wowm_language/src/docs/cmsg_auth_session.md:1-160]()

## Encryption Mechanism

After successful authentication, all subsequent communication is encrypted. The encryption is based on the RC4 algorithm with the session key established during authentication:

```mermaid
graph TD
    subgraph "Key Generation"
        A["SRP Authentication"]
        B["Session Key"]
        C["Client Seed"]
        D["Server Seed"]
    end
    
    subgraph "Client-side"
        E["ProofSeed"]
        F["Client Header Crypto"]
        G["Message Encryption"]
    end
    
    subgraph "Server-side"
        H["ProofSeed"]
        I["Server Header Crypto"]
        J["Message Decryption"]
    end
    
    A --> B
    B --> F
    B --> I
    C --> F
    D --> I
    E --> F
    H --> I
    F --> G
    I --> J
```

Key components in the encryption process:

1. **Session Key**: Derived from SRP authentication
2. **Client/Server Seeds**: Random values exchanged during authentication
3. **ProofSeed**: Used to initialize encryption
4. **Header Crypto**: Handles the encryption/decryption of message headers
5. **Message Encryption**: Encrypts the entire message payload

The implementation varies slightly between different WoW versions, with specific classes handling each version:

- Vanilla: `vanilla_header::ProofSeed`
- TBC: `tbc_header::ProofSeed`
- Wrath: `wrath_header::ProofSeed`

Sources:
- [examples/vanilla_server/src/world.rs:24-70]()
- [examples/vanilla_client/src/server.rs:15-50]()
- [examples/wrath_server/src/world.rs:24-65]()
- [wow_world_messages/Cargo.toml:15-22]()

## Message Structure

Messages follow a specific format with different structures for login messages and world messages.

### Login Messages

Login messages use a simple header structure:

```
- OPCODE (u8): Identifies the message type
- [Message-specific fields]
```

For example, `CMD_AUTH_LOGON_CHALLENGE_Server` has:
```
- OPCODE: 0x00
- protocol_version: u8 (always 0)
- result: LoginResult
- (if success) server_public_key, generator, etc.
```

### World Messages

World messages have a more complex header structure:

```
- Size (u16, big-endian): Size of the message including opcode
- OPCODE (u32, little-endian): Identifies the message type
- [Message-specific fields]
```

After authentication, this header is encrypted using the session key.

### Message Handling

The repository provides methods for reading and writing messages with support for:

1. Synchronous I/O (`sync` feature)
2. Tokio async I/O (`tokio` feature)
3. Async-std I/O (`async-std` feature)

Each message type implements the `Message` trait with methods for reading and writing:

```rust
// Synchronous
fn read<R: std::io::Read>(r: R) -> Result<Self, ParseError>;
fn write<W: std::io::Write>(&self, w: W) -> Result<(), std::io::Error>;

// Tokio async
fn tokio_read<R: tokio::io::AsyncReadExt>(r: R) -> Future<Result<Self, ParseError>>;
fn tokio_write<W: tokio::io::AsyncWriteExt>(&self, w: W) -> Future<Result<(), std::io::Error>>;

// Async-std
fn astd_read<R: async_std::io::ReadExt>(r: R) -> Future<Result<Self, ParseError>>;
fn astd_write<W: async_std::io::WriteExt>(&self, w: W) -> Future<Result<(), std::io::Error>>;
```

Additionally, helper functions provide more convenient message handling:
- `expect_client_message`/`expect_server_message`: Read and parse specific message types
- `read_initial_message`: Special handling for the initial authentication message

Sources:
- [wow_login_messages/src/logon/version_2/cmd_auth_logon_proof_server.rs:201-431]()
- [wow_login_messages/src/logon/version_8/cmd_auth_logon_proof_server.rs:353-433]()
- [examples/wrath_server/src/auth.rs:27-59]()

## Reconnection

The system also supports client reconnection to a previously authenticated session:

```mermaid
sequenceDiagram
    participant "Client" as C
    participant "Login Server" as LS
    
    C->>LS: CMD_AUTH_RECONNECT_CHALLENGE_Client
    Note over C,LS: Contains username
    LS->>C: CMD_AUTH_RECONNECT_CHALLENGE_Server
    Note over LS,C: Contains challenge data
    C->>LS: CMD_AUTH_RECONNECT_PROOF_Client
    Note over C,LS: Contains proof data
    LS->>C: CMD_AUTH_RECONNECT_PROOF_Server
    Note over LS,C: Success or failure
    
    Note over C,LS: If successful, continue with realm list
```

The reconnection process uses the session key from the previous authentication to verify the client's identity without requiring a full SRP authentication.

Sources:
- [examples/vanilla_server/src/auth.rs:117-171]()
- [wow_login_messages/src/logon/version_2/cmd_auth_reconnect_challenge_server.rs:1-200]()
- [wow_login_messages/src/logon/version_8/cmd_auth_reconnect_challenge_server.rs:1-200]()

## Implementation Examples

The repository includes example clients and servers demonstrating the authentication flow:

### Server Examples:
- `vanilla_server`: Implements login and world server for vanilla WoW
- `tbc_server`: Implements login and world server for TBC
- `wrath_server`: Implements login and world server for Wrath of the Lich King

### Client Examples:
- `vanilla_client`: Implements a client for vanilla WoW

These examples show the complete authentication and communication flow, including:
1. Login server authentication
2. Realm selection
3. World server authentication
4. Encrypted communication

Sources:
- [examples/vanilla_client/Cargo.toml:1-14]()
- [examples/vanilla_server/Cargo.toml:1-17]()
- [examples/tbc_server/Cargo.toml:1-17]()
- [examples/wrath_server/Cargo.toml:1-15]()

## Error Handling

The authentication system includes comprehensive error handling for various failure conditions:

- `LoginResult` enumeration with error codes like:
  - `FailUnknownAccount`
  - `FailIncorrectPassword`
  - `FailAlreadyOnline`
  - `FailNoTime` (subscription expired)
  - `FailBanned`
  - And many others

These error codes are returned in the authentication response messages to inform the client of authentication failures.

Sources:
- [wow_login_messages/src/logon/version_8/cmd_auth_logon_proof_server.rs:25-47]()
- [wow_login_messages/src/logon/version_2/cmd_auth_logon_challenge_server.rs:33-47]()

---

# Page: Authentication Flow

# Authentication Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wow_login_messages/src/logon/version_2/cmd_auth_logon_challenge_server.rs](wow_login_messages/src/logon/version_2/cmd_auth_logon_challenge_server.rs)
- [wow_login_messages/src/logon/version_2/cmd_auth_logon_proof_client.rs](wow_login_messages/src/logon/version_2/cmd_auth_logon_proof_client.rs)
- [wow_login_messages/src/logon/version_2/cmd_auth_logon_proof_server.rs](wow_login_messages/src/logon/version_2/cmd_auth_logon_proof_server.rs)
- [wow_login_messages/src/logon/version_2/cmd_auth_reconnect_challenge_server.rs](wow_login_messages/src/logon/version_2/cmd_auth_reconnect_challenge_server.rs)
- [wow_login_messages/src/logon/version_3/cmd_auth_logon_challenge_server.rs](wow_login_messages/src/logon/version_3/cmd_auth_logon_challenge_server.rs)
- [wow_login_messages/src/logon/version_3/cmd_auth_logon_proof_client.rs](wow_login_messages/src/logon/version_3/cmd_auth_logon_proof_client.rs)
- [wow_login_messages/src/logon/version_5/cmd_auth_logon_proof_server.rs](wow_login_messages/src/logon/version_5/cmd_auth_logon_proof_server.rs)
- [wow_login_messages/src/logon/version_8/cmd_auth_logon_proof_server.rs](wow_login_messages/src/logon/version_8/cmd_auth_logon_proof_server.rs)
- [wow_login_messages/src/logon/version_8/cmd_auth_reconnect_challenge_server.rs](wow_login_messages/src/logon/version_8/cmd_auth_reconnect_challenge_server.rs)

</details>



This document details the authentication process used in World of Warcraft client-server communication. It explains the sequence of messages exchanged between a client and authentication server during login and reconnection phases. For information about encrypted world server communication after authentication, see [World Communication](#7.2).

## Overview of Authentication

The World of Warcraft authentication system uses a challenge-response protocol with Secure Remote Password (SRP6) to establish secure sessions. The process varies slightly between initial login and reconnection scenarios, but both follow a similar overall pattern.

```mermaid
sequenceDiagram
    participant "Client" as C
    participant "Login Server" as L
    participant "World Server" as W
    
    C->>L: CMD_AUTH_LOGON_CHALLENGE_Client
    L->>C: CMD_AUTH_LOGON_CHALLENGE_Server
    C->>L: CMD_AUTH_LOGON_PROOF_Client
    L->>C: CMD_AUTH_LOGON_PROOF_Server
    
    C->>L: CMD_REALM_LIST
    L->>C: CMD_REALM_LIST_Server
    
    Note over C,W: After selecting realm
    
    C->>W: CMSG_AUTH_SESSION
    W->>C: SMSG_AUTH_RESPONSE
    
    Note over C,W: Encrypted communication begins
```

Sources:
- [wow_login_messages/src/logon/version_2/cmd_auth_logon_challenge_server.rs:1-118]()
- [wow_login_messages/src/logon/version_2/cmd_auth_logon_proof_server.rs:1-42]()

## Initial Authentication Flow

The initial authentication process consists of two main exchanges: the challenge and the proof.

### 1. Login Challenge Exchange

The authentication begins when the client sends a login challenge to the server.

```mermaid
sequenceDiagram
    participant "Client" as C
    participant "Login Server" as L
    
    C->>L: "CMD_AUTH_LOGON_CHALLENGE_Client"
    Note right of C: "Contains account name, client build, etc."
    
    L->>C: "CMD_AUTH_LOGON_CHALLENGE_Server"
    Note left of L: "On success: Contains server public key, generator, salt, etc.<br>On failure: Contains error code"
```

In a successful challenge response, the server provides cryptographic parameters needed for the client to calculate its proof:

| Field | Description |
|-------|-------------|
| `server_public_key` | 32-byte public key from the server |
| `generator` | Prime number generator (usually 7) |
| `large_safe_prime` | Safe prime number used in SRP6 |
| `salt` | 32-byte random salt for password hashing |
| `crc_salt` | 16-byte salt for CRC hash calculation |
| `security_flag` | Optional security features (e.g., PIN) |

If the server cannot process the challenge (unknown account, banned, etc.), it returns an appropriate error code.

Sources:
- [wow_login_messages/src/logon/version_2/cmd_auth_logon_challenge_server.rs:24-48]()
- [wow_login_messages/src/logon/version_3/cmd_auth_logon_challenge_server.rs:32-55]()

### 2. Login Proof Exchange

After receiving the challenge response, the client calculates a proof and sends it to the server.

```mermaid
sequenceDiagram
    participant "Client" as C
    participant "Login Server" as L
    
    C->>L: "CMD_AUTH_LOGON_PROOF_Client"
    Note right of C: "Contains client public key, client proof, CRC hash, etc."
    
    L->>C: "CMD_AUTH_LOGON_PROOF_Server"
    Note left of L: "On success: Contains server proof<br>On failure: Contains error code"
```

The client proof packet contains:

| Field | Description |
|-------|-------------|
| `client_public_key` | 32-byte public key from client |
| `client_proof` | 20-byte proof calculated using challenge data and password |
| `crc_hash` | 20-byte hash verifying client files |
| `telemetry_keys` | Optional telemetry information |
| `security_flag` | Optional security features (e.g., PIN) |

If the proof is correct, the server responds with its own proof, which the client can verify to ensure it's talking to the genuine server.

Sources:
- [wow_login_messages/src/logon/version_3/cmd_auth_logon_proof_client.rs:24-31]()
- [wow_login_messages/src/logon/version_2/cmd_auth_logon_proof_server.rs:18-39]()
- [wow_login_messages/src/logon/version_8/cmd_auth_logon_proof_server.rs:25-47]()

## Reconnection Authentication Flow

The reconnection flow is a streamlined process for clients that have previously authenticated and need to reconnect:

### 1. Reconnect Challenge Exchange

```mermaid
sequenceDiagram
    participant "Client" as C
    participant "Login Server" as L
    
    C->>L: "CMD_AUTH_RECONNECT_CHALLENGE_Client"
    Note right of C: "Contains account name"
    
    L->>C: "CMD_AUTH_RECONNECT_CHALLENGE_Server"
    Note left of L: "On success: Contains challenge data, checksum salt<br>On failure: Contains error code"
```

The reconnect challenge is simpler than the initial challenge, as the server already has the user's credentials from the previous session.

Sources:
- [wow_login_messages/src/logon/version_2/cmd_auth_reconnect_challenge_server.rs:18-39]()
- [wow_login_messages/src/logon/version_8/cmd_auth_reconnect_challenge_server.rs:18-40]()

### 2. Reconnect Proof Exchange

```mermaid
flowchart LR
    A["Client"] --> |"CMD_AUTH_RECONNECT_PROOF_Client"| B["Login Server"]
    B --> |"CMD_AUTH_RECONNECT_PROOF_Server"| A
    
    subgraph "Client Proof Data"
        CP["client_proof[16]"]
        CR["client_checksum[20]"]
        KN["key_count (usually 0)"]
    end
    
    subgraph "Server Response"
        SR["result (success/failure)"]
    end
    
    A --- CP
    A --- CR
    A --- KN
    B --- SR
```

The reconnect proof exchange is faster than the initial proof exchange, as it uses data from the previous session to authenticate the client quickly.

Sources:
- [wow_login_messages/src/logon/version_2/cmd_auth_reconnect_challenge_server.rs:18-39]()

## Version-Specific Authentication Differences

The authentication protocol has evolved across different versions of World of Warcraft. The codebase supports multiple versions with slightly different message structures.

### Version Comparison

| Version | Key Differences |
|---------|----------------|
| Version 2 | Basic authentication with SRP6 |
| Version 3 | Added security flags for PIN protection |
| Version 5/6 | Added `unknown` field in proof response |
| Version 8 | Added `FailLockedEnforced` error code and account flags |

```mermaid
graph TD
    A["Authentication Protocol"] --> B["Version 2"]
    A --> C["Version 3"]
    A --> D["Version 5/6"]
    A --> E["Version 8"]
    
    B --> F["CMD_AUTH_LOGON_CHALLENGE_Server"]
    B --> G["CMD_AUTH_LOGON_PROOF_Server"]
    
    C --> H["CMD_AUTH_LOGON_CHALLENGE_Server<br>+SecurityFlag"]
    C --> I["CMD_AUTH_LOGON_PROOF_Client<br>+SecurityFlag"]
    
    D --> J["CMD_AUTH_LOGON_PROOF_Server<br>+unknown field"]
    
    E --> K["CMD_AUTH_LOGON_PROOF_Server<br>+account_flag"]
    E --> L["Additional error codes"]
```

Sources:
- [wow_login_messages/src/logon/version_2/cmd_auth_logon_proof_server.rs:18-39]()
- [wow_login_messages/src/logon/version_8/cmd_auth_logon_proof_server.rs:25-47]()
- [wow_login_messages/src/logon/version_5/cmd_auth_logon_proof_server.rs:20-41]()

## Login Result Codes

Authentication responses include a result code indicating success or the specific reason for failure:

| Code | Result | Description |
|------|--------|-------------|
| 0 | Success | Authentication successful |
| 1-2 | FailUnknown | Generic failure codes |
| 3 | FailBanned | Account is banned |
| 4 | FailUnknownAccount | Account does not exist |
| 5 | FailIncorrectPassword | Wrong password |
| 6 | FailAlreadyOnline | Account is already logged in |
| 7 | FailNoTime | No play time remaining |
| 8 | FailDbBusy | Database is busy |
| 9 | FailVersionInvalid | Client version not supported |
| 10 | LoginDownloadFile | Client needs to download a file |
| 11 | FailInvalidServer | Invalid server |
| 12 | FailSuspended | Account suspended |
| 13 | FailNoAccess | No access |
| 14 | SuccessSurvey | Success but survey needed |
| 15 | FailParentalcontrol | Parental controls active |
| 16* | FailLockedEnforced | Account locked (Version 8 only) |

*Not available in all versions

Sources:
- [wow_login_messages/src/logon/version_2/cmd_auth_logon_proof_server.rs:24-39]()
- [wow_login_messages/src/logon/version_8/cmd_auth_logon_proof_server.rs:25-47]()

## Authentication Message Structure

The authentication messages are implemented as Rust enums and structs in the codebase. Here's a simplified view of the key message structures:

```mermaid
classDiagram
    class "CMD_AUTH_LOGON_CHALLENGE_Server" {
        <<enum>>
        Success {crc_salt, generator, large_safe_prime, salt, server_public_key}
        FailUnknown0
        FailUnknown1
        FailBanned
        FailUnknownAccount
        FailIncorrectPassword
        FailAlreadyOnline
        FailNoTime
        FailDbBusy
        FailVersionInvalid
        LoginDownloadFile
        FailInvalidServer
        FailSuspended
        FailNoAccess
        SuccessSurvey
        FailParentalcontrol
    }
    
    class "CMD_AUTH_LOGON_PROOF_Client" {
        <<struct>>
        client_public_key: [u8; 32]
        client_proof: [u8; 20]
        crc_hash: [u8; 20]
        telemetry_keys: Vec<TelemetryKey>
        security_flag: SecurityFlag
    }
    
    class "CMD_AUTH_LOGON_PROOF_Server" {
        <<enum>>
        Success {hardware_survey_id, server_proof, unknown?}
        FailUnknown0
        FailUnknown1
        FailBanned
        FailUnknownAccount
        FailIncorrectPassword
        FailAlreadyOnline
        FailNoTime
        FailDbBusy
        FailVersionInvalid
        LoginDownloadFile
        FailInvalidServer
        FailSuspended
        FailNoAccess
        SuccessSurvey
        FailParentalcontrol
    }
    
    class "TelemetryKey" {
        <<struct>>
        unknown1: u8
        unknown2: u32
        unknown3: [u8; 4]
        cd_key_proof: [u8; 20]
    }
    
    "CMD_AUTH_LOGON_PROOF_Client" --> "TelemetryKey" : contains
```

Sources:
- [wow_login_messages/src/logon/version_2/cmd_auth_logon_challenge_server.rs:24-48]()
- [wow_login_messages/src/logon/version_3/cmd_auth_logon_proof_client.rs:24-31]()
- [wow_login_messages/src/logon/version_2/cmd_auth_logon_proof_server.rs:18-39]()

## Integration with World Server

After successful authentication with the login server, the client can connect to a world server:

```mermaid
sequenceDiagram
    participant "Client" as C
    participant "Login Server" as L
    participant "World Server" as W
    
    Note over C,L: Authentication completed successfully
    
    C->>L: "CMD_REALM_LIST"
    L->>C: "CMD_REALM_LIST_Server"
    Note right of C: "Client selects a realm (world server)"
    
    C->>W: "CMSG_AUTH_SESSION"
    Note right of C: "Contains session key from login auth"
    
    W->>C: "SMSG_AUTH_RESPONSE"
    Note left of W: "Success or failure"
    
    Note over C,W: "If successful, encrypted communication begins"
```

The world server communication uses the session key established during login authentication to create an encrypted channel for all further communication.

Sources:
- [wow_login_messages/src/logon/version_8/cmd_auth_logon_proof_server.rs:25-47]()

## Implementation Details

The authentication messages are implemented as strongly-typed Rust enums and structs. Each message includes:

1. Message serialization/deserialization methods
2. Proper error handling
3. Support for synchronous and asynchronous I/O
4. Version-specific variants

The implementation follows the Message trait pattern which provides a consistent interface for all message types:

```rust
impl Message for CMD_AUTH_LOGON_PROOF_Server {
    const OPCODE: u8 = 0x01;
    
    // Read/write methods for different I/O types
    fn read<R: std::io::Read>(r: R) -> Result<Self, ParseError> { ... }
    fn write<W: std::io::Write>(&self, w: W) -> Result<(), std::io::Error> { ... }
    
    // Async versions are also available
    fn tokio_read<R: tokio::io::AsyncReadExt + Unpin + Send>(r: R) -> Future<...> { ... }
    fn astd_read<R: async_std::io::ReadExt + Unpin + Send>(r: R) -> Future<...> { ... }
}
```

Sources:
- [wow_login_messages/src/logon/version_8/cmd_auth_logon_proof_server.rs:201-432]()
- [wow_login_messages/src/logon/version_2/cmd_auth_logon_challenge_server.rs:379-457]()

---

# Page: World Communication

# World Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tbc_server/Cargo.toml](examples/tbc_server/Cargo.toml)
- [examples/tbc_server/src/auth.rs](examples/tbc_server/src/auth.rs)
- [examples/tbc_server/src/world.rs](examples/tbc_server/src/world.rs)
- [examples/vanilla_client/Cargo.toml](examples/vanilla_client/Cargo.toml)
- [examples/vanilla_client/src/auth.rs](examples/vanilla_client/src/auth.rs)
- [examples/vanilla_client/src/server.rs](examples/vanilla_client/src/server.rs)
- [examples/vanilla_server/Cargo.toml](examples/vanilla_server/Cargo.toml)
- [examples/vanilla_server/src/auth.rs](examples/vanilla_server/src/auth.rs)
- [examples/vanilla_server/src/world.rs](examples/vanilla_server/src/world.rs)
- [examples/wrath_server/Cargo.toml](examples/wrath_server/Cargo.toml)
- [examples/wrath_server/src/auth.rs](examples/wrath_server/src/auth.rs)
- [examples/wrath_server/src/world.rs](examples/wrath_server/src/world.rs)
- [wow_message_parser/Cargo.toml](wow_message_parser/Cargo.toml)
- [wow_message_parser/src/rust_printer/base_structs.rs](wow_message_parser/src/rust_printer/base_structs.rs)
- [wow_message_parser/src/rust_printer/expected.rs](wow_message_parser/src/rust_printer/expected.rs)
- [wow_message_parser/src/rust_printer/writer.rs](wow_message_parser/src/rust_printer/writer.rs)
- [wow_message_parser/wowm/world/character_screen/cmsg_auth_session.wowm](wow_message_parser/wowm/world/character_screen/cmsg_auth_session.wowm)
- [wow_world_base/src/inner/tbc/aura.rs](wow_world_base/src/inner/tbc/aura.rs)
- [wow_world_base/src/inner/wrath/aura.rs](wow_world_base/src/inner/wrath/aura.rs)
- [wow_world_messages/Cargo.toml](wow_world_messages/Cargo.toml)
- [wow_world_messages/src/helper/tbc/expected.rs](wow_world_messages/src/helper/tbc/expected.rs)
- [wow_world_messages/src/helper/vanilla/expected.rs](wow_world_messages/src/helper/vanilla/expected.rs)
- [wow_world_messages/src/helper/wrath/expected.rs](wow_world_messages/src/helper/wrath/expected.rs)
- [wow_world_messages/src/util/functions/shared.rs](wow_world_messages/src/util/functions/shared.rs)
- [wowm_language/src/docs/cmsg_auth_session.md](wowm_language/src/docs/cmsg_auth_session.md)

</details>



## Introduction

This document details the network communication protocols used between World of Warcraft clients and servers after successful authentication. It explains how encrypted message exchange works throughout a player's game session, focusing on the packet structure, encryption mechanisms, and API patterns. For details about the initial authentication process itself, see [Authentication Flow](#7.1).

The World Communication system handles all gameplay-related network traffic after a player has been authenticated, including character movement, combat, chat, and other game mechanics.

Sources: [wow_world_messages/Cargo.toml:15-22]()

## Message Structure

World of Warcraft uses a binary protocol with specific header formats for client-to-server and server-to-client communications. These headers contain critical information such as message size and operation code (opcode) that identifies the message type.

```mermaid
graph TD
    subgraph "Server Message Structure"
        SH["ServerHeader"] --> SM["Message Body"]
        SH --> |"Contains"| SHC["Size (2 bytes BE)<br>Opcode (2 bytes LE)"]
    end
    
    subgraph "Client Message Structure"
        CH["ClientHeader"] --> CM["Message Body"]
        CH --> |"Contains"| CHC["Size (2 bytes BE)<br>Opcode (4 bytes LE)"]
    end
    
    subgraph "Wrath Server Large Header"
        WLH["Large ServerHeader"] --> WLHC["Size (3 bytes BE)<br>Opcode (2 bytes LE)"]
        WLH --> WSM["Message Body"]
    end
    
    note["BE = Big Endian<br>LE = Little Endian"]
```

### Server Header

Server messages begin with a header that includes:
- **Size** (2 bytes, big-endian): The size of the rest of the message, including the opcode
- **Opcode** (2 bytes, little-endian): Identifies the type of message

For Wrath of the Lich King, there's also support for larger messages with a special header format that includes an additional size byte.

### Client Header

Client messages begin with a header that includes:
- **Size** (2 bytes, big-endian): The size of the rest of the message, including the opcode
- **Opcode** (4 bytes, little-endian): Identifies the type of message

Sources: [wow_world_messages/src/util/functions/shared.rs:6-46]()

## Communication Flow

After authentication, a client and server establish encrypted communication using the session key derived during authentication. The high-level communication flow follows this pattern:

```mermaid
sequenceDiagram
    participant Client
    participant Server
    
    Server->>Client: SMSG_AUTH_CHALLENGE
    Client->>Server: CMSG_AUTH_SESSION (unencrypted)
    note right of Client: Contains client proof
    Server->>Client: SMSG_AUTH_RESPONSE (encrypted)
    
    note over Client,Server: Encrypted Communication Established
    
    Client->>Server: Encrypted CMSG messages
    Server->>Client: Encrypted SMSG messages
```

The encryption is initialized using:
1. The session key from the authentication process
2. The client proof sent in CMSG_AUTH_SESSION
3. Seeds exchanged between client and server

After this setup, all subsequent messages are encrypted using the established encryption context.

Sources: [wow_message_parser/wowm/world/character_screen/cmsg_auth_session.wowm:10-13](), [examples/vanilla_server/src/world.rs:24-60]()

## Message Encryption

The World of Warcraft protocol uses a custom encryption scheme based on the RC4 algorithm, with different implementations for each game version (Vanilla, TBC, Wrath). The encryption is handled by the `wow_srp` crate which provides appropriate encrypters and decrypters.

```mermaid
graph TD
    subgraph "Encryption Components"
        SK["Session Key"] --> |"Input to"| EC["Encryption Context"]
        CS["Client Seed"] --> |"Input to"| EC
        SS["Server Seed"] --> |"Input to"| EC
        CP["Client Proof"] --> |"Input to"| EC
        
        EC --> EH["Encrypter Half"]
        EC --> DH["Decrypter Half"]
    end
    
    subgraph "Message Processing"
        RH["Raw Header"] --> DH
        DH --> DHP["Decrypted Header"]
        DHP --> |"Extract size<br>and opcode"| RM["Read Message Body"]
        
        MB["Message Body"] --> EH
        EH --> EMB["Encrypted Message Body"]
    end
```

Each game version (Vanilla, TBC, Wrath) has its own implementation of the encryption, with Wrath having the most complex version that handles large server headers differently.

Sources: [wow_world_messages/src/helper/vanilla/expected.rs:29-57](), [wow_world_messages/src/helper/tbc/expected.rs:29-57](), [wow_world_messages/src/helper/wrath/expected.rs:36-143]()

## API Structure

The system provides a comprehensive API for handling world messages, supporting both synchronous and asynchronous I/O models, with and without encryption.

```mermaid
graph TD
    subgraph "World Communication API"
        subgraph "Synchronous API"
            SP["expect_server_message"] --- SC["expect_client_message"]
            SPE["expect_server_message_encryption"] --- SCE["expect_client_message_encryption"]
        end
        
        subgraph "Tokio Async API"
            TSP["tokio_expect_server_message"] --- TSC["tokio_expect_client_message"]
            TSPE["tokio_expect_server_message_encryption"] --- TSCE["tokio_expect_client_message_encryption"]
        end
        
        subgraph "Async-std API"
            ASP["astd_expect_server_message"] --- ASC["astd_expect_client_message"]
            ASPE["astd_expect_server_message_encryption"] --- ASCE["astd_expect_client_message_encryption"]
        end
    end
```

### Function Types

The API provides specialized functions for different use cases:

| Function Pattern | Purpose |
|------------------|---------|
| `expect_*_message` | Synchronously reads an unencrypted message of a specific type |
| `expect_*_message_encryption` | Synchronously reads an encrypted message using the provided decrypter |
| `tokio_expect_*_message` | Asynchronously reads an unencrypted message using Tokio |
| `tokio_expect_*_message_encryption` | Asynchronously reads an encrypted message using Tokio and the provided decrypter |
| `astd_expect_*_message` | Asynchronously reads an unencrypted message using async-std |
| `astd_expect_*_message_encryption` | Asynchronously reads an encrypted message using async-std and the provided decrypter |

Each function accepts a generic type parameter `M` that specifies the expected message type, and returns a `Result<M, ExpectedOpcodeError>`.

Sources: [wow_world_messages/src/helper/vanilla/expected.rs:1-27](), [wow_world_messages/src/helper/tbc/expected.rs:1-27](), [wow_world_messages/src/helper/wrath/expected.rs:1-35]()

## Version Differences

The world communication system supports three major World of Warcraft versions, with specific differences in their implementation:

```mermaid
graph TD
    subgraph "Vanilla (1.12.x)"
        V["Vanilla Communication"] --> VH["Simple Headers"]
        V --> VE["Basic RC4 Encryption"]
    end
    
    subgraph "The Burning Crusade (2.4.3)"
        TBC["TBC Communication"] --> TBCH["Simple Headers"]
        TBC --> TBCE["Enhanced RC4 Encryption"]
    end
    
    subgraph "Wrath of the Lich King (3.3.5)"
        WOTLK["Wrath Communication"] --> WOTLKH["Support for Large Headers"]
        WOTLKH --> LH["First byte & 0x80 indicates<br>large header format"]
        WOTLK --> WOTLKE["Advanced RC4 Encryption"]
        WOTLK --> SA["Separate Client/Server<br>Encryption Halves"]
    end
```

### Key Differences

1. **Header Format**:
   - Vanilla and TBC use the same basic header formats
   - Wrath introduces a large header format for server messages where the high bit of the first byte is set

2. **Encryption**:
   - Each version uses a slightly different encryption scheme
   - Wrath has separate `ClientDecrypterHalf` and `ServerDecrypterHalf` types
   - Vanilla and TBC use a unified `DecrypterHalf` type

3. **Message Formats**:
   - The CMSG_AUTH_SESSION message has version-specific differences
   - Wrath adds additional fields like region_id, battleground_id, and dos_response

Sources: [wow_world_messages/src/helper/wrath/expected.rs:43-48](), [wow_message_parser/wowm/world/character_screen/cmsg_auth_session.wowm:13-162]()

## Message Processing Flow

When processing incoming messages, the system follows this general pattern:

```mermaid
flowchart TD
    RS["Read Header"] --> DE{Decrypt?}
    DE -->|Yes| DH["Decrypt Header"]
    DE -->|No| EH["Extract Header Info"]
    DH --> EH
    
    EH --> RA["Read Message Body"]
    RA --> DM{Decrypt?}
    DM -->|Yes| DMB["Decrypt Message Body"]
    DM -->|No| PMB["Parse Message Body"]
    DMB --> PMB
    
    PMB --> CO{Correct Opcode?}
    CO -->|Yes| RM["Return Message"]
    CO -->|No| RE["Return Error"]
```

The processing differs slightly between client and server messages:

1. Read the appropriate header size (4 bytes for server, 6 bytes for client)
2. If encrypted, decrypt the header
3. Extract the message size and opcode
4. Read the appropriate number of bytes for the message body
5. Verify the opcode matches the expected message type
6. Parse the message body and return the result

Sources: [wow_world_messages/src/helper/vanilla/expected.rs:175-223](), [wow_world_messages/src/helper/tbc/expected.rs:175-223](), [wow_world_messages/src/helper/wrath/expected.rs:217-265]()

## Example Usage

Here are the common patterns for using the world communication system:

### Server-Side Message Handling

```
1. Set up authentication challenge
2. Receive and process CMSG_AUTH_SESSION
3. Create encryption context using session key and client proof
4. Send encrypted SMSG_AUTH_RESPONSE
5. Enter message loop:
   - Read encrypted client messages
   - Process message based on opcode
   - Send encrypted server responses
```

### Client-Side Message Handling

```
1. Receive SMSG_AUTH_CHALLENGE
2. Send CMSG_AUTH_SESSION with client proof
3. Receive and verify encrypted SMSG_AUTH_RESPONSE
4. Enter message loop:
   - Send encrypted client messages
   - Process encrypted server responses
```

Sources: [examples/vanilla_server/src/world.rs:24-226](), [examples/vanilla_client/src/server.rs:15-71]()

## Conclusion

The World Communication system handles all network traffic between WoW clients and servers after authentication. It provides a robust framework for encrypted message exchange with support for different game versions and I/O models. The system's design accommodates the specific header formats and encryption schemes of each supported WoW version.

Understanding this system is essential for implementing WoW server emulators or client tools that need to interact with WoW servers.

---

# Page: Message Statistics and Analysis

# Message Statistics and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wow_message_parser/src/parser/stats/mod.rs](wow_message_parser/src/parser/stats/mod.rs)
- [wow_message_parser/src/parser/stats/tbc_messages.rs](wow_message_parser/src/parser/stats/tbc_messages.rs)
- [wow_message_parser/src/parser/stats/vanilla_messages.rs](wow_message_parser/src/parser/stats/vanilla_messages.rs)
- [wow_message_parser/src/parser/stats/wrath_messages.rs](wow_message_parser/src/parser/stats/wrath_messages.rs)
- [wow_world_messages/src/helper/tbc/opcode_to_name.rs](wow_world_messages/src/helper/tbc/opcode_to_name.rs)
- [wow_world_messages/src/helper/vanilla/opcode_to_name.rs](wow_world_messages/src/helper/vanilla/opcode_to_name.rs)
- [wow_world_messages/src/helper/wrath/opcode_to_name.rs](wow_world_messages/src/helper/wrath/opcode_to_name.rs)

</details>



This page documents the systems that track and analyze the completeness of World of Warcraft (WoW) message definitions in the wow_messages repository. It covers how the project monitors which network messages have been implemented, tests that verify their correctness, and tools for developers to identify which messages still need work.

## Overview of Message Tracking

The wow_messages project provides detailed tracking of message implementation status across all supported WoW versions (Vanilla, The Burning Crusade, and Wrath of the Lich King). This system allows developers to understand the project's current coverage of the WoW network protocol and identify which messages still need implementation.

```mermaid
flowchart TD
    subgraph "Message Definition Sources"
        WOWM["WOWM Files"]
        VanillaList["Vanilla Message List<br>(.wowm and stats/vanilla_messages.rs)"]
        TBCList["TBC Message List<br>(.wowm and stats/tbc_messages.rs)"]
        WrathList["Wrath Message List<br>(.wowm and stats/wrath_messages.rs)"]
    end

    subgraph "Message Analysis System"
        Stats["Message Statistics Module<br>(stats/mod.rs)"]
        StatsGen["Statistics Generation"]
        Tracking["Message Tracking"]
    end

    subgraph "Output"
        ImplementedStats["Implementation Statistics<br>(by Version)"]
        TestStats["Test Coverage Statistics<br>(by Version)"]
        NextMessage["Next Message to Implement"]
    end

    WOWM --> Stats
    VanillaList --> Stats
    TBCList --> Stats
    WrathList --> Stats
    
    Stats --> StatsGen
    Stats --> Tracking
    
    StatsGen --> ImplementedStats
    StatsGen --> TestStats
    Tracking --> NextMessage
```

Sources: [wow_message_parser/src/parser/stats/mod.rs:90-130](), [wow_message_parser/src/parser/stats/vanilla_messages.rs:1-3](), [wow_message_parser/src/parser/stats/tbc_messages.rs:1-3](), [wow_message_parser/src/parser/stats/wrath_messages.rs:1-3]()

## Message Data Structure

Each message in the WoW protocol is tracked using a `Data` structure that holds vital information about the message's implementation status. This allows the system to generate comprehensive statistics about protocol implementation completeness.

```mermaid
classDiagram
    class Data {
        +name: &'static str
        +opcode: usize
        +definition: bool
        +tests: usize
        +reason: Reason
        +new(name, opcode) Data
        +nyi(name, opcode) Data
        +needs_work() bool
    }
    
    class Reason {
        <<enumeration>>
        None
        NotImplementedInAnyEmulator
        +is_none() bool
        +is_some() bool
    }
    
    class MessageType {
        <<enumeration>>
        Cmsg
        Smsg
        Msg
        +wowm_str() &'static str
    }
    
    Data --> Reason
    MessageType --> "used with" Data
```

The `Data` structure captures:

- **name**: The message's name (e.g., "CMSG_CHAR_ENUM")
- **opcode**: The numeric identifier for the message
- **definition**: Whether the message has been implemented
- **tests**: The number of tests for this message
- **reason**: If not implemented, an optional reason (e.g., not implemented in any emulator)

Sources: [wow_message_parser/src/parser/stats/mod.rs:12-41](), [wow_message_parser/src/parser/stats/mod.rs:45-89]()

## Message Tracking Process

The message tracking system compares the defined message list for each version against the actual implemented messages in the `.wowm` files. This allows it to generate statistics and identify which messages still need implementation work.

```mermaid
flowchart LR
    subgraph "Input"
        Objects["Objects from WOWM Files"]
        VersionData["Version-Specific Messages<br>(Reference List)"]
    end

    subgraph "Processing"
        GetData["get_data_for()"]
        MatchDefinitions["Match Definitions"]
        CheckOpcodes["Validate Opcodes"]
        CountStats["Calculate Statistics"]
    end

    subgraph "Output"
        MissingDefs["Messages without Definition"]
        Stats["Version Statistics"]
    end

    Objects --> GetData
    VersionData --> GetData
    
    GetData --> MatchDefinitions
    MatchDefinitions --> CheckOpcodes
    CheckOpcodes --> CountStats
    
    CountStats --> MissingDefs
    CountStats --> Stats
```

This process:

1. Takes WOWM objects and a reference list of expected messages
2. Matches implemented messages against the reference list
3. Validates opcodes match between implementation and reference
4. Calculates statistics about implementation status
5. Outputs missing definitions and status by version

Sources: [wow_message_parser/src/parser/stats/mod.rs:91-130](), [wow_message_parser/src/parser/stats/mod.rs:132-175](), [wow_message_parser/src/parser/stats/mod.rs:177-221]()

## Version-Specific Message Lists

The system maintains separate reference lists for each supported WoW version. These lists serve as the "source of truth" for which messages should exist in each version of the protocol. 

Here's a table showing the size of each reference list:

| Version | File Path | Number of Messages |
|---------|-----------|-------------------|
| Vanilla | vanilla_messages.rs | ~567 messages |
| TBC | tbc_messages.rs | ~800 messages |
| Wrath | wrath_messages.rs | ~840 messages |

Each version list contains message entries like:

```
Data::new("CMSG_CHAR_CREATE", 0x036)
Data::new("SMSG_CHAR_ENUM", 0x03B)
Data::new("MSG_MOVE_START_FORWARD", 0x0B5)
```

Sources: [wow_message_parser/src/parser/stats/vanilla_messages.rs:3-567](), [wow_message_parser/src/parser/stats/tbc_messages.rs:3-476](), [wow_message_parser/src/parser/stats/wrath_messages.rs:3-802]()

## Analyzing Message Completeness

The system generates comprehensive statistics about the implementation status of messages for each supported version. These metrics help developers understand:

1. How much of the protocol has been implemented
2. Which messages have tests
3. Which messages still need work

```mermaid
flowchart LR
    subgraph "Message Data"
        Data["Message Data Entries"]
    end

    subgraph "Analysis"
        CountDef["Count Messages with Definition"]
        CountReason["Count Messages with Implementation Reason"]
        CountTest["Count Messages with Tests"]
        CalcPercent["Calculate Percentages"]
    end

    subgraph "Statistics Output"
        DefStats["Definition Statistics"]
        TestStats["Test Coverage Statistics"]
        WorkLeft["Work Remaining"]
    end

    Data --> CountDef
    Data --> CountReason
    Data --> CountTest
    
    CountDef --> CalcPercent
    CountReason --> CalcPercent
    CountTest --> CalcPercent
    
    CalcPercent --> DefStats
    CalcPercent --> TestStats
    CalcPercent --> WorkLeft
```

The output statistics include:
- Total messages with definitions vs. total messages (with percentage)
- Messages remaining to be implemented
- Messages with implementation reasons (e.g., not implemented in any emulator)
- Total messages with tests vs. total messages (with percentage)

Sources: [wow_message_parser/src/parser/stats/mod.rs:177-221]()

## Finding Messages That Need Work

The system provides functionality to identify which messages still need implementation. This helps developers quickly find the next message to work on.

```
Wrath Messages without definition:
    CMSG_BOOTME: Not implemented in any emulator yet
    CMSG_DBLOOKUP: Not implemented in any emulator yet
    [additional messages listed...]
```

The system can also be configured to output just a single message that needs work, which is helpful for developers looking for their next task:

```
CMSG_NEXT_MESSAGE_NEEDED 0x123 Wrath
```

Sources: [wow_message_parser/src/parser/stats/mod.rs:91-121](), [wow_message_parser/src/parser/stats/mod.rs:177-188]()

## Message Types and Prefixes

All WoW protocol messages follow a naming pattern that indicates the direction of the message:

```mermaid
flowchart LR
    subgraph "Message Types"
        CMSG["CMSG_ (Client to Server)"]
        SMSG["SMSG_ (Server to Client)"]
        MSG["MSG_ (Bidirectional)"]
    end
    
    subgraph "MessageType Enum"
        MessageType["MessageType Enum<br>- Cmsg<br>- Smsg<br>- Msg"]
    end
    
    CMSG --> "represented by" MessageType
    SMSG --> "represented by" MessageType
    MSG --> "represented by" MessageType
```

- **CMSG_**: Client to Server messages (e.g., `CMSG_CHAR_ENUM`)
- **SMSG_**: Server to Client messages (e.g., `SMSG_CHAR_CREATE`)
- **MSG_**: Bidirectional messages that can flow both ways (e.g., `MSG_MOVE_HEARTBEAT`)

The `MessageType` enum in the codebase categorizes these message types, which helps with generating appropriate code for each type of message.

Sources: [wow_message_parser/src/parser/stats/mod.rs:12-17](), [wow_message_parser/src/parser/stats/mod.rs:35-43]()

## Opcode Mapping 

The system also includes mapping between numeric opcodes and their string names. These maps are maintained in the `opcode_to_name.rs` files for each version.

```mermaid
flowchart TD
    subgraph "Opcode Mapping Files"
        VanillaMap["Vanilla opcode_to_name.rs"]
        TBCMap["TBC opcode_to_name.rs"]
        WrathMap["Wrath opcode_to_name.rs"]
    end
    
    subgraph "Function"
        OpcodeToName["opcode_to_name(opcode: u32)"]
    end
    
    subgraph "Usage"
        LookupByOpcode["Lookup Message by Opcode"]
        NameValidation["Name Validation"]
        ErrorReporting["Error Reporting"]
    end
    
    VanillaMap --> OpcodeToName
    TBCMap --> OpcodeToName
    WrathMap --> OpcodeToName
    
    OpcodeToName --> LookupByOpcode
    OpcodeToName --> NameValidation
    OpcodeToName --> ErrorReporting
```

These mapping files serve several purposes:
1. Provide a way to look up message names from opcodes
2. Ensure consistency between opcode values and message names
3. Aid in error reporting when inconsistencies are found

Sources: [wow_world_messages/src/helper/tbc/opcode_to_name.rs:1-487](), [wow_world_messages/src/helper/wrath/opcode_to_name.rs:1-775]()

## Practical Use

For developers working on the project, the message statistics system serves several practical purposes:

1. **Progress Tracking**: Monitor how much of the WoW protocol has been implemented
2. **Work Prioritization**: Identify messages that still need implementation
3. **Quality Assurance**: Track test coverage for implemented messages
4. **Validation**: Verify opcodes match between implementation and reference
5. **Documentation**: Provide insight into which messages exist in each version

To access these statistics, developers can examine the output of the message parser which will print comprehensive statistics about message implementation status across all versions.

Sources: [wow_message_parser/src/parser/stats/mod.rs:91-130]()

---

# Page: Message Completeness

# Message Completeness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wow_message_parser/src/parser/stats/mod.rs](wow_message_parser/src/parser/stats/mod.rs)
- [wow_message_parser/src/parser/stats/tbc_messages.rs](wow_message_parser/src/parser/stats/tbc_messages.rs)
- [wow_message_parser/src/parser/stats/vanilla_messages.rs](wow_message_parser/src/parser/stats/vanilla_messages.rs)
- [wow_message_parser/src/parser/stats/wrath_messages.rs](wow_message_parser/src/parser/stats/wrath_messages.rs)
- [wow_world_messages/src/helper/tbc/opcode_to_name.rs](wow_world_messages/src/helper/tbc/opcode_to_name.rs)
- [wow_world_messages/src/helper/vanilla/opcode_to_name.rs](wow_world_messages/src/helper/vanilla/opcode_to_name.rs)
- [wow_world_messages/src/helper/wrath/opcode_to_name.rs](wow_world_messages/src/helper/wrath/opcode_to_name.rs)

</details>



## Purpose and Scope

This document details the message completeness tracking system in the WoW Messages codebase. This system monitors which network protocol messages are fully implemented, which need work, and provides statistics on implementation status across different World of Warcraft versions (Vanilla, The Burning Crusade, and Wrath of the Lich King). 

The message completeness system helps developers prioritize work on missing message implementations and track overall project progress. It's primarily a development tool rather than a runtime component.

## System Overview

The message completeness tracking system compares message definitions in the codebase against known message lists for each WoW version. It then generates statistics on implementation status and identifies messages that need work.

```mermaid
flowchart TD
    subgraph "Message References"
        VM["Vanilla Message List"]
        TM["TBC Message List"]
        WM["Wrath Message List"]
    end

    subgraph "Implementation Tracking"
        A[".wowm Definitions"] --> |Parser| B["Object Representation"]
        B --> |Compare with reference lists| C["Implementation Status"]
        VM --> C
        TM --> C
        WM --> C
        C --> D["Statistics Generation"]
        D --> E["Missing Message Report"]
        D --> F["Coverage Statistics"]
    end

    classDef references fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef tracking fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class VM,TM,WM references;
    class A,B,C,D,E,F tracking;
```

Sources:
- [wow_message_parser/src/parser/stats/mod.rs:91-130]()
- [wow_message_parser/src/parser/stats/vanilla_messages.rs:3-4]()
- [wow_message_parser/src/parser/stats/tbc_messages.rs:3-4]()
- [wow_message_parser/src/parser/stats/wrath_messages.rs:3-4]()

## Message Reference Lists

The system maintains reference lists of all known message opcodes for each supported WoW version. These lists contain:

1. Message name (e.g., "CMSG_CHAR_ENUM")
2. Opcode value (e.g., 0x037)
3. Implementation status tracking

```mermaid
classDiagram
    class Data {
        +name: &'static str
        +opcode: usize
        +definition: bool
        +tests: usize
        +reason: Reason
        +new(name, opcode)
        +nyi(name, opcode)
        +needs_work() bool
    }
    
    class MessageType {
        +Cmsg
        +Smsg
        +Msg
        +wowm_str() &'static str
    }
    
    class Reason {
        +None
        +NotImplementedInAnyEmulator
        +is_none() bool
        +is_some() bool
    }
    
    Data --> Reason
```

Each WoW version has its own comprehensive list of messages stored in separate files:

| WoW Version | File Path | Message Count |
|-------------|-----------|--------------|
| Vanilla | vanilla_messages.rs | ~800 messages |
| The Burning Crusade | tbc_messages.rs | ~1000 messages |
| Wrath of the Lich King | wrath_messages.rs | ~1300 messages |

Sources:
- [wow_message_parser/src/parser/stats/mod.rs:12-89]()
- [wow_message_parser/src/parser/stats/vanilla_messages.rs]()
- [wow_message_parser/src/parser/stats/tbc_messages.rs]()
- [wow_message_parser/src/parser/stats/wrath_messages.rs]()

## Implementation Status Tracking

The system determines if a message is implemented by examining:

1. Whether a corresponding `.wowm` definition exists in the codebase
2. Whether the definition is marked as "unimplemented" with a tag
3. Whether there are tests for the message implementation

For messages that haven't been implemented, the system can track a reason, such as "NotImplementedInAnyEmulator" to indicate messages that don't need to be prioritized.

```mermaid
flowchart TD
    A[".wowm Definitions"] --> B["Parse Definitions"]
    B --> C["For each WoW Version"]
    C --> D{"Message in\nreference list?"}
    D -- Yes --> E{"Opcode matches?"}
    D -- No --> F["Log message not in index"]
    E -- Yes --> G["Update implementation status"]
    E -- No --> H["Log incorrect opcode"]
    G --> I{"Is unimplemented\ntag present?"}
    I -- No --> J["Mark as implemented"]
    I -- Yes --> K["Mark as needing work"]
    J --> L["Count tests for message"]
```

The system generates detailed statistics about message implementation status for each version:

```
Vanilla Messages with definition: 350 / 800 (43.75%) (420 left, 30 without implementation excluded with reason)
    with tests: 280 / 800 (35.00%)
```

Sources:
- [wow_message_parser/src/parser/stats/mod.rs:132-175]()
- [wow_message_parser/src/parser/stats/mod.rs:192-221]()

## Identifying Messages That Need Work

For developers, the system can identify which messages still need implementation work:

1. Message listings showing all unimplemented messages for a version
2. A command-line option to output a single message that needs work, for developers looking for a new task

```
Vanilla Messages without definition:
    CMSG_BOOTME: Not implemented in any emulator
    CMSG_DBLOOKUP: Not implemented in any emulator
    ...
```

For development workflows, the system can be used to:

1. Identify the next message to implement
2. Verify that newly implemented messages have sufficient test coverage
3. Track overall project progress

Sources:
- [wow_message_parser/src/parser/stats/mod.rs:177-190]()
- [wow_message_parser/src/parser/stats/mod.rs:105-121]()

## Technical Implementation Details

### Data Structure

The core of the system is the `Data` struct which tracks:

- `name`: Message name (e.g., "CMSG_CHAR_ENUM")
- `opcode`: Numeric opcode value
- `definition`: Boolean indicating if message is implemented
- `tests`: Count of tests for this message
- `reason`: Optional reason for non-implementation

This data structure is used to track implementation status for each message in the system.

### Message Type Classification

Messages are classified into three types:

- `CMSG`: Client-to-server messages
- `SMSG`: Server-to-client messages 
- `MSG`: Bidirectional messages

This classification helps organize the message definitions and ensures proper implementation in client and server code.

### Version-Specific Tracking

The system separately tracks implementation status for each supported WoW version:

1. **Vanilla** (World of Warcraft 1.12)
2. **The Burning Crusade** (WoW 2.4.3)
3. **Wrath of the Lich King** (WoW 3.3.5)

This allows developers to focus on specific WoW versions and track progress for each version independently.

Sources:
- [wow_message_parser/src/parser/stats/mod.rs:46-89]()
- [wow_message_parser/src/parser/stats/mod.rs:35-42]()
- [wow_world_messages/src/helper/tbc/opcode_to_name.rs]()
- [wow_world_messages/src/helper/wrath/opcode_to_name.rs]()

## Integration with Development Process

### Command Line Options

The message completeness system can be controlled with environment variables:

- `WOWM_ONLY_PRINT_NAME_OF_SINGLE_MESSAGE`: When set, only outputs a single message needing work, useful for developers picking up a new task

### Validation Functions

Several validation functions help ensure message integrity:

- `incorrect_opcode_for_message`: Warns if a message has the wrong opcode
- `message_not_in_index`: Flags messages that are implemented but not in reference list
- `opcode_has_incorrect_name`: Detects name mismatches between implementation and reference

### Development Workflow

A typical workflow using the message completeness system:

1. Run the completeness checker to identify a message needing implementation
2. Create a new `.wowm` definition for the message
3. Implement tests for the message
4. Run the completeness checker again to verify implementation status

Sources:
- [wow_message_parser/src/parser/stats/mod.rs:105-121]()
- [wow_message_parser/src/parser/stats/mod.rs:5-7]()

## Summary

The message completeness tracking system provides a critical development tool for the WoW Messages project. It enables:

1. Clear visibility into project progress across WoW versions
2. Identification of messages needing implementation
3. Validation of message definitions against known references
4. Tracking of test coverage for message implementations

This system helps maintain the quality and completeness of the message protocol implementation, ensuring compatibility with different World of Warcraft versions.

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tbc_server/Cargo.toml](examples/tbc_server/Cargo.toml)
- [examples/tbc_server/src/auth.rs](examples/tbc_server/src/auth.rs)
- [examples/tbc_server/src/world.rs](examples/tbc_server/src/world.rs)
- [examples/vanilla_client/Cargo.toml](examples/vanilla_client/Cargo.toml)
- [examples/vanilla_client/src/auth.rs](examples/vanilla_client/src/auth.rs)
- [examples/vanilla_client/src/server.rs](examples/vanilla_client/src/server.rs)
- [examples/vanilla_server/Cargo.toml](examples/vanilla_server/Cargo.toml)
- [examples/vanilla_server/src/auth.rs](examples/vanilla_server/src/auth.rs)
- [examples/vanilla_server/src/world.rs](examples/vanilla_server/src/world.rs)
- [examples/wrath_server/Cargo.toml](examples/wrath_server/Cargo.toml)
- [examples/wrath_server/src/auth.rs](examples/wrath_server/src/auth.rs)
- [examples/wrath_server/src/world.rs](examples/wrath_server/src/world.rs)
- [wow_message_parser/Cargo.toml](wow_message_parser/Cargo.toml)
- [wow_message_parser/src/doc_printer/definer.rs](wow_message_parser/src/doc_printer/definer.rs)
- [wow_message_parser/src/doc_printer/implementation_types.rs](wow_message_parser/src/doc_printer/implementation_types.rs)
- [wow_message_parser/src/doc_printer/mod.rs](wow_message_parser/src/doc_printer/mod.rs)
- [wow_message_parser/src/error_printer/mod.rs](wow_message_parser/src/error_printer/mod.rs)
- [wow_message_parser/src/error_printer/writer.rs](wow_message_parser/src/error_printer/writer.rs)
- [wow_message_parser/src/file_info.rs](wow_message_parser/src/file_info.rs)
- [wow_message_parser/src/main.rs](wow_message_parser/src/main.rs)
- [wow_message_parser/src/parser/mod.rs](wow_message_parser/src/parser/mod.rs)
- [wow_message_parser/src/parser/types/definer.rs](wow_message_parser/src/parser/types/definer.rs)
- [wow_message_parser/src/parser/types/mod.rs](wow_message_parser/src/parser/types/mod.rs)
- [wow_message_parser/src/parser/types/parsed/parsed_tags.rs](wow_message_parser/src/parser/types/parsed/parsed_tags.rs)
- [wow_message_parser/src/parser/types/tags.rs](wow_message_parser/src/parser/types/tags.rs)
- [wow_message_parser/src/parser/types/test_case.rs](wow_message_parser/src/parser/types/test_case.rs)
- [wow_message_parser/src/parser/types/version.rs](wow_message_parser/src/parser/types/version.rs)
- [wow_message_parser/src/path_utils.rs](wow_message_parser/src/path_utils.rs)
- [wow_message_parser/src/rust_printer/mod.rs](wow_message_parser/src/rust_printer/mod.rs)
- [wow_message_parser/src/rust_printer/structs/mod.rs](wow_message_parser/src/rust_printer/structs/mod.rs)
- [wow_message_parser/src/rust_printer/structs/print_tests.rs](wow_message_parser/src/rust_printer/structs/print_tests.rs)
- [wow_message_parser/src/test.rs](wow_message_parser/src/test.rs)
- [wow_message_parser/wowm/world/character_screen/cmsg_auth_session.wowm](wow_message_parser/wowm/world/character_screen/cmsg_auth_session.wowm)
- [wow_world_messages/Cargo.toml](wow_world_messages/Cargo.toml)
- [wowm_language/src/docs/cmsg_auth_session.md](wowm_language/src/docs/cmsg_auth_session.md)
- [wowm_language/src/ir/implementing_login.md](wowm_language/src/ir/implementing_login.md)
- [wowm_language/src/ir/implementing_world.md](wowm_language/src/ir/implementing_world.md)
- [wowm_language/src/ir/introduction.md](wowm_language/src/ir/introduction.md)
- [wowm_language/src/spec/lang-spec.md](wowm_language/src/spec/lang-spec.md)
- [wowm_language/src/types/aura-mask.md](wowm_language/src/types/aura-mask.md)
- [wowm_language/src/types/enchant-mask.md](wowm_language/src/types/enchant-mask.md)
- [wowm_language/src/types/inspect-talent-gear-mask.md](wowm_language/src/types/inspect-talent-gear-mask.md)

</details>



The Developer Guide provides practical guidance for developers working with the `wow_messages` system, which is a framework for defining, parsing, and generating code for World of Warcraft network messages. This guide focuses on how to create new message definitions, use the generated libraries, and understand the overall architecture of the system. For information about the WOWM language specification itself, see [WOWM Language Specification](#2.1).

## Overview

The `wow_messages` system allows developers to define World of Warcraft network messages using a domain-specific language called WOWM, which are then transformed into code for multiple programming languages (primarily Rust). The system supports various World of Warcraft versions (Vanilla, The Burning Crusade, Wrath of the Lich King) and handles both login and world message protocols.

### System Architecture

```mermaid
graph TD
    subgraph "Development Process"
        A["WOWM Files<br/>(.wowm)"] --> B["Parser"]
        B --> C["Intermediate<br/>Representation"]
        C --> D["Code Generator"]
        D --> E["Generated Libraries"]
        
        F["Manual Edits"] -.-> A
        G["Run Parser"] -.-> B
        H["Use Libraries"] -.-> E
    end
    
    subgraph "Generated Output"
        E --> I["wow_login_messages"]
        E --> J["wow_world_messages"]
        E --> K["wow_world_base"]
    end

    class A,B,C,D,E emphasis
```

Sources: [wow_message_parser/src/main.rs:114-149]()

## Creating New Message Definitions

To define new messages or modify existing ones, you'll work with WOWM files located in the repository.

### WOWM File Structure

WOWM files are organized in directories:
- `login/`: Contains login-related message definitions
- `world/`: Contains world-related message definitions

Each WOWM file contains definitions for messages, enums, flags, and structs, along with test cases.

```mermaid
graph LR
    subgraph "WOWM File Components"
        A["Commands<br/>#tag_all"] --> B["Object Definitions"]
        B --> C["enum/flag<br/>definitions"]
        B --> D["struct<br/>definitions"]
        B --> E["message<br/>definitions"]
        B --> F["test<br/>definitions"]
    end
    
    subgraph "Message Types"
        E --> G["clogin"]
        E --> H["slogin"] 
        E --> I["cmsg"]
        E --> J["smsg"]
        E --> K["msg"]
    end
```

Sources: [wow_message_parser/src/parser/mod.rs:79-107](), [wowm_language/src/spec/lang-spec.md:91-102]()

### Steps to Create a New Message

1. **Identify the Message Type**: Determine if your message is a login message (clogin/slogin) or world message (cmsg/smsg/msg).

2. **Create or Modify a WOWM File**: Either create a new file or modify an existing one in the appropriate directory.

3. **Define the Message Structure**: Use the WOWM syntax to define your message structure.

   ```
   cmsg CMSG_EXAMPLE_MESSAGE = 0x123 {
       u32 some_field;
       CString some_string;
       u8[20] some_array;
   } {
       versions = "1 2";  // Vanilla and TBC
   }
   ```

4. **Add Tests**: Define test cases for your message to ensure it encodes/decodes correctly.

   ```
   test CMSG_EXAMPLE_MESSAGE {
       some_field = 42;
       some_string = "Test";
       some_array = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20];
   } [
       0x00, 0x29,  // size (41 bytes)
       0x23, 0x01, 0x00, 0x00,  // opcode (0x123)
       0x2A, 0x00, 0x00, 0x00,  // some_field (42)
       0x54, 0x65, 0x73, 0x74, 0x00,  // some_string ("Test\0")
       0x01, 0x02, 0x03, 0x04, 0x05,  // some_array (first 5 bytes)
       0x06, 0x07, 0x08, 0x09, 0x0A,  // some_array (next 5 bytes)
       0x0B, 0x0C, 0x0D, 0x0E, 0x0F,  // some_array (next 5 bytes)
       0x10, 0x11, 0x12, 0x13, 0x14   // some_array (last 5 bytes)
   ]
   ```

5. **Regenerate Code**: Run the parser to regenerate the code.

   ```bash
   cargo run --bin wow_message_parser
   ```

Sources: [wow_message_parser/src/parser/mod.rs:155-177](), [wow_message_parser/wowm/world/character_screen/cmsg_auth_session.wowm:13-25]()

## Message Type Tags

Tags control various aspects of message behavior and specify which versions they apply to:

| Tag | Description | Example |
|-----|-------------|---------|
| `versions` | Specifies which WoW versions the message applies to | `versions = "1 2 3"` |
| `comment` | Documentation comment | `comment = "This is a login message"` |
| `compressed` | Indicates if message data is compressed | `compressed = "true"` |
| `rust_base_type` | Indicates this type should be in the base library | `rust_base_type = "true"` |
| `test` | Mark as test-only, not for production | `test = "true"` |
| `skip_codegen` | Exclude from code generation | `skip_codegen = "true"` |

Sources: [wow_message_parser/src/parser/types/tags.rs:43-61](), [wow_message_parser/src/main.rs:64-84]()

## Testing Messages

Tests are crucial for ensuring messages are encoded and decoded correctly. Each test contains:

1. **Field values**: The values to use for each field
2. **Raw bytes**: The expected binary representation

```
test CMSG_AUTH_SESSION {
    build = 5875;
    server_id = 0;
    username = "A";
    client_seed = 1238893192;
    client_proof = [136, 157, 239, 5, 37, 187, 193, 171, 167, 138,
                   219, 164, 251, 163, 231, 126, 103, 172, 234, 198];
    addon_info = [...];
} [
    0x00, 0xac, /* size */
    0xed, 0x01, 0x00, 0x00, /* opcode */
    ...
]
```

The test system automatically verifies that:
1. The message encodes to the expected bytes
2. The encoded bytes can be decoded back into the original message
3. The size of the message matches what was expected

Sources: [wow_message_parser/src/parser/mod.rs:193-273](), [wow_message_parser/src/rust_printer/structs/print_tests.rs:61-312]()

## Using Generated Libraries

The parser generates Rust libraries that you can use in your projects.

### Message Handling Pattern

```mermaid
sequenceDiagram
    participant App as "Your Application"
    participant Lib as "wow_*_messages Library"
    participant Network as "Network Connection"
    
    App->>Lib: Create message
    Lib-->>App: Message object
    
    App->>Lib: message.write()
    Lib->>Network: Send bytes
    
    Network->>Lib: Receive bytes
    Lib->>Lib: Parse message
    Lib-->>App: Parsed message
```

Sources: [examples/vanilla_client/src/auth.rs](), [examples/vanilla_server/src/auth.rs]()

### Client Example

Here's a simplified example of using the login messages library to authenticate with a server:

```rust
// Create a login challenge message
let challenge = CMD_AUTH_LOGON_CHALLENGE_Client {
    protocol_version: ProtocolVersion::TWO,
    game_name: 0x00576f57, // "WoW"
    version_major: 1,
    version_minor: 12,
    version_patch: 1,
    build: 5875,
    platform: Platform::X86,
    os: Os::Windows,
    locale: Locale::EnGb,
    timezone_bias: 0,
    ip: Ipv4Addr::new(127, 0, 0, 1),
    account_name: "USERNAME".to_string(),
};

// Send the message to the server
challenge.write_unencrypted(&mut stream)?;

// Read the server's response
let response = ServerOpcodeMessage::read_unencrypted(&mut stream)?;
match response {
    ServerOpcodeMessage::CMD_AUTH_LOGON_CHALLENGE_Server(challenge_response) => {
        // Process the response...
    }
    _ => {
        // Handle unexpected message...
    }
}
```

Sources: [examples/vanilla_client/src/auth.rs]()

### Server Example

Here's a simplified example of handling a world server connection:

```rust
// Accept a connection
let (mut stream, _) = listener.accept().await?;

// Read the initial unencrypted authentication message
let message = ClientOpcodeMessage::tokio_read_unencrypted(&mut stream).await?;
match message {
    ClientOpcodeMessage::CMSG_AUTH_SESSION(auth) => {
        // Verify authentication...
        
        // Send response
        let response = SMSG_AUTH_RESPONSE {
            response_code: LoginResult::Success,
            // ...other fields
        };
        response.tokio_write_unencrypted_server(&mut stream).await?;
        
        // Set up encryption for future messages
        let mut crypto = ProofSeed::from_session_key(&session_key)
            .into_header_crypto(auth.client_seed, server_seed);
            
        // Read encrypted messages
        loop {
            let message = ClientOpcodeMessage::tokio_read(
                &mut stream, &mut crypto
            ).await?;
            // Process message...
        }
    }
    _ => {
        // Handle unexpected message...
    }
}
```

Sources: [examples/vanilla_server/src/world.rs](), [examples/wrath_server/src/world.rs]()

## Working with Multiple Versions

The system supports multiple WoW versions (Vanilla/1.x, TBC/2.x, Wrath/3.x). Here's how to handle version-specific code:

### In WOWM Files

Use the `versions` tag to specify which versions a message applies to:

```
cmsg CMSG_EXAMPLE = 0x123 {
    // Fields...
} {
    versions = "1"; // Vanilla only
}

cmsg CMSG_EXAMPLE = 0x123 {
    // Fields with TBC-specific changes...
} {
    versions = "2"; // TBC only
}
```

### In Generated Code

The generated libraries include version-specific features:

```rust
// Cargo.toml
[dependencies]
wow_world_messages = { version = "0.3.0", features = ["vanilla"] }
// OR
wow_world_messages = { version = "0.3.0", features = ["tbc"] }
// OR
wow_world_messages = { version = "0.3.0", features = ["wrath"] }
```

Then import the appropriate module:

```rust
// For Vanilla
use wow_world_messages::vanilla::*;

// For TBC
use wow_world_messages::tbc::*;

// For Wrath
use wow_world_messages::wrath::*;
```

Sources: [wow_message_parser/src/parser/types/version.rs:112-192](), [wow_world_messages/Cargo.toml:18-21]()

## Understanding Message Encryption

World of Warcraft uses header encryption for world messages after authentication. Login messages are never encrypted.

```mermaid
sequenceDiagram
    participant Client
    participant Server
    
    note over Client,Server: Unencrypted Messages
    Client->>Server: CMSG_AUTH_SESSION
    Server->>Client: SMSG_AUTH_RESPONSE
    
    note over Client,Server: Encryption Keys Established
    
    note over Client,Server: Encrypted Messages
    Client->>Server: CMSG_PLAYER_LOGIN (encrypted)
    Server->>Client: SMSG_LOGIN_VERIFY_WORLD (encrypted)
    Server->>Client: SMSG_ACCOUNT_DATA_TIMES (encrypted)
    Server->>Client: SMSG_UPDATE_OBJECT (encrypted)
```

### Encryption Flow:

1. Client sends unencrypted `CMSG_AUTH_SESSION` with client seed
2. Server responds with unencrypted `SMSG_AUTH_RESPONSE`
3. Both sides initialize header crypto using:
   - Session key (from SRP authentication)
   - Client seed (from `CMSG_AUTH_SESSION`)
   - Server seed (from `SMSG_AUTH_CHALLENGE`)
4. All subsequent messages use header encryption

### Using Encryption in Code:

```rust
// Create header crypto
let mut header_crypto = ProofSeed::from_session_key(&session_key)
    .into_header_crypto(client_seed, server_seed);

// Writing encrypted messages
my_message.tokio_write(&mut stream, &mut header_crypto).await?;

// Reading encrypted messages
let message = ServerOpcodeMessage::tokio_read(&mut stream, &mut header_crypto).await?;
```

Sources: [examples/vanilla_server/src/world.rs](), [examples/wrath_server/src/world.rs]()

## Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Parser fails on WOWM file | Check syntax, especially braces and semicolons |
| Message size mismatch in tests | Ensure all fields are accounted for in raw bytes |
| Incompatible versions | Check `versions` tag matches your target WoW version |
| Encryption failures | Verify correct session key, client seed, and server seed |
| Large messages failing | Check if you need to handle compression |

Sources: [wow_message_parser/src/test.rs:394-566]()

## Message Parser Commands

The message parser can be run with various commands:

```bash
# Generate all code
cargo run --bin wow_message_parser

# Run tests
cargo test --package wow_message_parser
```

Sources: [wow_message_parser/src/main.rs:114-149]()

## Best Practices

1. **Always add tests** for new or modified messages
2. **Keep version tags accurate** to avoid compatibility issues
3. **Document complex fields** with comments
4. **Check generated code** after making changes
5. **Use compression** for large messages with many fields

Sources: [wow_message_parser/src/parser/mod.rs:155-177](), [wow_message_parser/wowm/world/character_screen/cmsg_auth_session.wowm:10-12]()

## Contributing New Message Definitions

When adding new message definitions:

1. **Follow existing patterns** - Look at similar messages for guidance
2. **Add comprehensive tests** - Include all edge cases
3. **Document the message purpose** - Add comments explaining what the message does
4. **Specify versions correctly** - Use the `versions` tag appropriately
5. **Validate with Wireshark captures** if possible

Sources: [wow_message_parser/src/parser/mod.rs:155-177]()

---

# Page: Creating New Messages

# Creating New Messages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wow_message_parser/src/doc_printer/definer.rs](wow_message_parser/src/doc_printer/definer.rs)
- [wow_message_parser/src/doc_printer/implementation_types.rs](wow_message_parser/src/doc_printer/implementation_types.rs)
- [wow_message_parser/src/doc_printer/mod.rs](wow_message_parser/src/doc_printer/mod.rs)
- [wow_message_parser/src/error_printer/mod.rs](wow_message_parser/src/error_printer/mod.rs)
- [wow_message_parser/src/error_printer/writer.rs](wow_message_parser/src/error_printer/writer.rs)
- [wow_message_parser/src/file_info.rs](wow_message_parser/src/file_info.rs)
- [wow_message_parser/src/main.rs](wow_message_parser/src/main.rs)
- [wow_message_parser/src/parser/mod.rs](wow_message_parser/src/parser/mod.rs)
- [wow_message_parser/src/parser/types/definer.rs](wow_message_parser/src/parser/types/definer.rs)
- [wow_message_parser/src/parser/types/mod.rs](wow_message_parser/src/parser/types/mod.rs)
- [wow_message_parser/src/parser/types/parsed/parsed_tags.rs](wow_message_parser/src/parser/types/parsed/parsed_tags.rs)
- [wow_message_parser/src/parser/types/tags.rs](wow_message_parser/src/parser/types/tags.rs)
- [wow_message_parser/src/parser/types/test_case.rs](wow_message_parser/src/parser/types/test_case.rs)
- [wow_message_parser/src/parser/types/version.rs](wow_message_parser/src/parser/types/version.rs)
- [wow_message_parser/src/path_utils.rs](wow_message_parser/src/path_utils.rs)
- [wow_message_parser/src/rust_printer/mod.rs](wow_message_parser/src/rust_printer/mod.rs)
- [wow_message_parser/src/rust_printer/structs/mod.rs](wow_message_parser/src/rust_printer/structs/mod.rs)
- [wow_message_parser/src/rust_printer/structs/print_tests.rs](wow_message_parser/src/rust_printer/structs/print_tests.rs)
- [wow_message_parser/src/test.rs](wow_message_parser/src/test.rs)
- [wowm_language/src/ir/implementing_login.md](wowm_language/src/ir/implementing_login.md)
- [wowm_language/src/ir/implementing_world.md](wowm_language/src/ir/implementing_world.md)
- [wowm_language/src/ir/introduction.md](wowm_language/src/ir/introduction.md)
- [wowm_language/src/spec/lang-spec.md](wowm_language/src/spec/lang-spec.md)
- [wowm_language/src/types/aura-mask.md](wowm_language/src/types/aura-mask.md)
- [wowm_language/src/types/enchant-mask.md](wowm_language/src/types/enchant-mask.md)
- [wowm_language/src/types/inspect-talent-gear-mask.md](wowm_language/src/types/inspect-talent-gear-mask.md)

</details>



This document provides a step-by-step guide to defining new network message structures in the wow_messages system. It covers the process of writing `.wowm` message definitions, testing them, and integrating them into the codebase. For information about using existing message definitions in your application, see [Using Generated Libraries](#9.2).

## Overview of the Message Creation Process

Creating a new message in the wow_messages system involves several distinct steps:

```mermaid
flowchart TD
    A["1. Identify Message Requirements"] --> B["2. Create .wowm Definition File"]
    B --> C["3. Define Message Structure"]
    C --> D["4. Add Test Cases"]
    D --> E["5. Run Parser to Generate Code"]
    E --> F["6. Verify Generated Code"]
    F --> G["7. Use in Application"]
    
    class C,D emphasis;
```

Sources: [wow_message_parser/src/main.rs:114-149](), [wow_message_parser/src/parser/mod.rs:79-107]()

## The .wowm Language Structure

The `.wowm` language is a domain-specific language designed to define World of Warcraft network messages. Understanding its structure is essential for creating new messages.

```mermaid
classDiagram
    class WowmFile {
        commands
        statements
    }
    
    class Command {
        #tag_all
    }
    
    class Statement {
        enum
        flag
        struct
        clogin
        slogin
        msg
        cmsg
        smsg
        test
    }
    
    class Tags {
        versions
        comment
        compressed
        login_versions
        paste_versions
    }
    
    WowmFile "1" *-- "*" Command
    WowmFile "1" *-- "*" Statement
    Statement "1" *-- "0..1" Tags

    class Statement emphasis;
```

Sources: [wowm_language/src/spec/lang-spec.md:1-79](), [wow_message_parser/src/parser/types/tags.rs:10-272]()

## Message Types and Their Purpose

Different message types serve specific roles in the WoW protocol:

| Message Type | Description | Direction | Example |
|-------------|-------------|-----------|---------|
| `clogin` | Login message sent from client | Client → Server | Authentication challenge |
| `slogin` | Login message sent from server | Server → Client | Authentication response |
| `cmsg` | World message sent from client | Client → Server | Player movement, chat |
| `smsg` | World message sent from server | Server → Client | Object updates, chat |
| `msg` | World message sent by both | Bidirectional | System notifications |
| `struct` | Data structure (not a message) | N/A | Component used in messages |

Sources: [wowm_language/src/spec/lang-spec.md:91-102](), [wow_message_parser/src/parser/mod.rs:155-161]()

## Writing a New Message Definition

### Step 1: Choose the Appropriate File Location

Message definitions are stored in the `wow_message_parser/wowm` directory, organized by their category:

- Login messages: `wow_message_parser/wowm/login/`
- World messages: `wow_message_parser/wowm/world/`

Choose the appropriate subdirectory based on your message's purpose.

Sources: [wow_message_parser/src/path_utils.rs:99-104]()

### Step 2: Define the Message Structure

Here's the basic structure of a message definition in `.wowm`:

```
// Command section (optional)
#tag_all versions "1.12 2.4.3 3.3.5";

// Message definition
cmsg MY_NEW_MESSAGE = 0x123 {
    u8 some_field;
    u32 another_field;
    Guid target_guid;
    
    // Optional metadata tags
    {
        comment = "This is a new message that does something useful.";
        versions = "1.12 2.4.3";
    }
}

// Test case (recommended)
test MY_NEW_MESSAGE {
    some_field = 1;
    another_field = 0x1234ABCD;
    target_guid = 0xDEADBEEFCAFEBABE;
} [
    0x00, 0x10, // Size
    0x23, 0x01, 0x00, 0x00, // Opcode
    0x01, // some_field
    0xCD, 0xAB, 0x34, 0x12, // another_field
    0xBE, 0xBA, 0xFE, 0xCA, 0xEF, 0xBE, 0xAD, 0xDE // target_guid
]
```

Sources: [wowm_language/src/spec/lang-spec.md:91-276](), [wow_message_parser/src/parser/mod.rs:275-278]()

### Step 3: Select the Correct Message Type

Choose the appropriate message type based on the direction of communication:

```mermaid
flowchart TD
    A["Is it a login message?"] -->|Yes| B["Is it sent by client?"]
    A -->|No| C["Is it sent by both client and server?"]
    
    B -->|Yes| D["Use 'clogin'"]
    B -->|No| E["Use 'slogin'"]
    
    C -->|Yes| F["Use 'msg'"]
    C -->|No| G["Is it sent by client?"]
    
    G -->|Yes| H["Use 'cmsg'"]
    G -->|No| I["Use 'smsg'"]
    
    class D,E,F,H,I emphasis;
```

Sources: [wowm_language/src/spec/lang-spec.md:96-100](), [wow_message_parser/src/parser/mod.rs:155-161]()

### Step 4: Define Tags

Tags provide additional metadata and behavior for messages:

| Tag | Purpose | Example |
|-----|---------|---------|
| `versions` | Specifies which WoW versions the message is for | `versions = "1.12 2.4.3";` |
| `login_versions` | Specifies which login protocol versions the message is for | `login_versions = "8";` |
| `comment` | Adds documentation for the message | `comment = "Sent when player logs in";` |
| `compressed` | Indicates if the message is compressed | `compressed = "true";` |
| `test` | Marks the message for testing only | `test = "true";` |

Sources: [wow_message_parser/src/parser/types/tags.rs:10-272](), [wow_message_parser/src/parser/types/parsed/parsed_tags.rs:231-259]()

## Example: Creating a Login Message

Here's a complete example of creating a new login message:

```
clogin CMD_NEW_LOGIN_MESSAGE = 0x45 {
    u8 protocol_version;
    CString username;
    u32 client_seed;
    
    {
        comment = "A new login message sent by the client.";
        login_versions = "8";
    }
}

test CMD_NEW_LOGIN_MESSAGE {
    protocol_version = 8;
    username = "PlayerName";
    client_seed = 0x12345678;
} [
    0x45, // Opcode
    0x08, // protocol_version
    0x50, 0x6C, 0x61, 0x79, 0x65, 0x72, 0x4E, 0x61, 0x6D, 0x65, 0x00, // username ("PlayerName\0")
    0x78, 0x56, 0x34, 0x12 // client_seed (little-endian)
]
```

Sources: [wowm_language/src/ir/implementing_login.md:1-123]()

## Example: Creating a World Message

Here's a complete example of creating a new world message:

```
cmsg CMSG_NEW_WORLD_MESSAGE = 0x456 {
    PackedGuid unit_guid;
    u32 spell_id;
    u8 cast_flags;
    
    {
        comment = "Sent by the client when casting a spell.";
        versions = "1.12 2.4.3";
    }
}

test CMSG_NEW_WORLD_MESSAGE {
    unit_guid = 0xDEADBEEF;
    spell_id = 12345;
    cast_flags = 0x1;
} [
    0x00, 0x0E, // Size
    0x56, 0x04, 0x00, 0x00, // Opcode
    0x01, 0xEF, 0xBE, 0xAD, 0xDE, // unit_guid (packed)
    0x39, 0x30, 0x00, 0x00, // spell_id
    0x01 // cast_flags
]
```

Sources: [wowm_language/src/ir/implementing_world.md:1-70]()

## Adding Test Cases

Test cases are essential for verifying that your message definitions are correct. They define:

1. Expected field values
2. Raw bytes that should be parsed to produce those values

```mermaid
flowchart LR
    A["Raw Bytes"] -->|Parse| B["Message Object"]
    B -->|Serialize| C["Generated Bytes"]
    C -- "Should Equal" --> A
    
    subgraph "Message Test"
        A
        B
        C
    end
    
    class B emphasis;
```

Sources: [wow_message_parser/src/rust_printer/structs/print_tests.rs:20-311](), [wow_message_parser/src/parser/types/test_case.rs:1-167]()

### Test Case Structure

A test case consists of:

1. The message name
2. Field values
3. Raw byte representation

```
test MESSAGE_NAME {
    field1 = value1;
    field2 = value2;
    // ...
} [
    // Raw bytes in hexadecimal
    0x01, 0x02, 0x03, // ...
]
```

Sources: [wowm_language/src/spec/lang-spec.md:250-261](), [wow_message_parser/src/parser/mod.rs:242-274]()

## Running the Parser to Generate Code

After creating your `.wowm` file, run the parser to generate the Rust code:

```bash
cd wow_messages
cargo run -p wow_message_parser
```

The parser will:
1. Load all `.wowm` files
2. Parse them into intermediate objects
3. Generate Rust code for the defined messages
4. Update the intermediate representation JSON file

Sources: [wow_message_parser/src/main.rs:114-149]()

## Generated Code Structure

The generated code follows this pattern:

```mermaid
flowchart TD
    subgraph "Generated Code"
        A["struct MessageName"] --> B["impl Message for MessageName"]
        
        B --> C["fn read(...)"]
        B --> D["fn write(...)"]
        B --> E["fn size()"]
        
        F["impl ClientMessage/ServerMessage for MessageName"] --> G["fn opcode()"]
    end
    
    class A,B emphasis;
```

Sources: [wow_message_parser/src/rust_printer/structs/mod.rs:1-224](), [wow_message_parser/src/rust_printer/structs/print_common_impls.rs:1-501]()

## Best Practices

1. **Version Specificity**: Always specify which game versions your message is for using the `versions` tag.
2. **Documentation**: Add comprehensive comments to explain the purpose and behavior of the message.
3. **Test Cases**: Include at least one test case for each message to verify parsing and serialization.
4. **Field Naming**: Use clear, descriptive names for fields that match the convention in similar messages.
5. **Reuse Types**: Use existing types where appropriate instead of creating new ones.

Sources: [wow_message_parser/src/parser/types/tags.rs:10-272](), [wow_message_parser/src/doc_printer/mod.rs:1-249]()

## Common Errors and Troubleshooting

| Error | Description | Solution |
|-------|-------------|----------|
| COMPLEX_NOT_FOUND | Referenced type cannot be found | Ensure the type exists and is spelled correctly |
| RECURSIVE_TYPE | Type contains itself | Break circular dependencies |
| MISSING_ENUMERATOR | Referenced enum value not found | Ensure the enum value exists |
| NO_VERSIONS | No version specified | Add `versions` or `login_versions` tag |
| DUPLICATE_FIELD_NAMES | Multiple fields with same name | Rename one of the fields |

Sources: [wow_message_parser/src/error_printer/mod.rs:1-479](), [wow_message_parser/src/test.rs:395-567]()

## Validation Process

After creating a new message:

1. Run the parser to generate code
2. Check for any parsing errors
3. Verify the generated code meets your requirements
4. Run tests to ensure correct parsing and serialization
5. Update any related documentation

Sources: [wow_message_parser/src/main.rs:114-149](), [wow_message_parser/src/parser/mod.rs:79-107]()

## Advanced Features

### Conditional Fields with If Statements

For complex messages with conditional fields:

```
cmsg COMPLEX_MESSAGE = 0x789 {
    u8 message_type;
    
    if (message_type == MESSAGE_TYPE_A) {
        u32 data_a;
    }
    else if (message_type == MESSAGE_TYPE_B) {
        u16 data_b;
        Guid target_b;
    }
    else {
        u8 fallback_data;
    }
}
```

Sources: [wowm_language/src/spec/lang-spec.md:208-222]()

### Optional Fields

For messages with optional trailing fields:

```
cmsg MESSAGE_WITH_OPTIONAL = 0xABC {
    u32 required_field;
    
    optional optional_part {
        u8 optional_field1;
        u16 optional_field2;
    }
}
```

Sources: [wowm_language/src/spec/lang-spec.md:236-243]()

## Conclusion

Creating new messages in the wow_messages system involves writing `.wowm` definition files, testing them, and generating code. By following the guidelines in this document, you can effectively extend the system with new message types that integrate seamlessly with the existing codebase.

---

# Page: Using Generated Libraries

# Using Generated Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [examples/tbc_server/Cargo.toml](examples/tbc_server/Cargo.toml)
- [examples/tbc_server/src/auth.rs](examples/tbc_server/src/auth.rs)
- [examples/tbc_server/src/world.rs](examples/tbc_server/src/world.rs)
- [examples/vanilla_client/Cargo.toml](examples/vanilla_client/Cargo.toml)
- [examples/vanilla_client/src/auth.rs](examples/vanilla_client/src/auth.rs)
- [examples/vanilla_client/src/server.rs](examples/vanilla_client/src/server.rs)
- [examples/vanilla_server/Cargo.toml](examples/vanilla_server/Cargo.toml)
- [examples/vanilla_server/src/auth.rs](examples/vanilla_server/src/auth.rs)
- [examples/vanilla_server/src/world.rs](examples/vanilla_server/src/world.rs)
- [examples/wrath_server/Cargo.toml](examples/wrath_server/Cargo.toml)
- [examples/wrath_server/src/auth.rs](examples/wrath_server/src/auth.rs)
- [examples/wrath_server/src/world.rs](examples/wrath_server/src/world.rs)
- [wow_items/CHANGELOG.md](wow_items/CHANGELOG.md)
- [wow_items/Cargo.toml](wow_items/Cargo.toml)
- [wow_items/src/lib.rs](wow_items/src/lib.rs)
- [wow_login_messages/CHANGELOG.md](wow_login_messages/CHANGELOG.md)
- [wow_login_messages/Cargo.toml](wow_login_messages/Cargo.toml)
- [wow_message_parser/Cargo.toml](wow_message_parser/Cargo.toml)
- [wow_message_parser/wowm/world/character_screen/cmsg_auth_session.wowm](wow_message_parser/wowm/world/character_screen/cmsg_auth_session.wowm)
- [wow_spells/CHANGELOG.md](wow_spells/CHANGELOG.md)
- [wow_spells/Cargo.toml](wow_spells/Cargo.toml)
- [wow_spells/src/lib.rs](wow_spells/src/lib.rs)
- [wow_world_base/CHANGELOG.md](wow_world_base/CHANGELOG.md)
- [wow_world_base/Cargo.toml](wow_world_base/Cargo.toml)
- [wow_world_base/src/lib.rs](wow_world_base/src/lib.rs)
- [wow_world_messages/CHANGELOG.md](wow_world_messages/CHANGELOG.md)
- [wow_world_messages/Cargo.toml](wow_world_messages/Cargo.toml)
- [wow_world_messages/src/manual/vanilla/aura_mask.rs](wow_world_messages/src/manual/vanilla/aura_mask.rs)
- [wow_world_messages/src/manual/wrath/enchant_mask.rs](wow_world_messages/src/manual/wrath/enchant_mask.rs)
- [wow_world_messages/src/manual/wrath/inspect_talent_gear_mask.rs](wow_world_messages/src/manual/wrath/inspect_talent_gear_mask.rs)
- [wowm_language/src/docs/cmsg_auth_session.md](wowm_language/src/docs/cmsg_auth_session.md)

</details>



This guide explains how to use the libraries generated by the wow_messages system in your World of Warcraft server or client implementations. The focus is on practical usage of the generated code for networking, authentication, and game communication.

For information about creating new message definitions, see [Creating New Messages](#9.1).

## Library Structure

The wow_messages system generates several specialized Rust libraries for different aspects of WoW protocol communication:

```mermaid
graph TD
    subgraph "Generated Libraries"
        WLD["wow_login_messages"]
        WWM["wow_world_messages"]
        WWB["wow_world_base"]
        WI["wow_items"]
        WS["wow_spells"]
    end
    
    subgraph "Library Purposes"
        Auth["Authentication and Login"]
        World["World Communication"]
        Base["Base Types and Enums"]
        Items["Item Definitions"]
        Spells["Spell Definitions"]
    end
    
    WLD --> Auth
    WWM --> World
    WWB --> Base
    WI --> Items
    WS --> Spells
    WWB --> WWM
    WWB --> WI
    WWB --> WS
```

Sources: [README.md:1-19](), [Cargo.toml:1-20]()

## Adding Libraries to Your Project

### Basic Setup

To use the generated libraries in your project, add them to your `Cargo.toml` with appropriate features:

For a vanilla WoW client or server:

```toml
[dependencies]
wow_login_messages = { version = "0.5.0", features = ["sync"] }
wow_world_messages = { version = "0.3.0", features = ["sync", "vanilla"] }
```

For a TBC or Wrath implementation:

```toml
[dependencies]
wow_login_messages = { version = "0.5.0", features = ["tokio"] }
wow_world_messages = { version = "0.3.0", features = ["tokio", "tbc"] }  # or "wrath"
```

You may also want to add the SRP library for authentication:

```toml
[dependencies.wow_srp]
version = "0.7.0"
```

Sources: [examples/vanilla_client/Cargo.toml:1-15](), [examples/vanilla_server/Cargo.toml:1-16](), [examples/tbc_server/Cargo.toml:1-16](), [examples/wrath_server/Cargo.toml:1-14]()

### Feature Flags

The libraries support several feature flags:

| Library | Feature | Purpose |
|---------|---------|---------|
| wow_login_messages | `sync` | Synchronous I/O support |
| wow_login_messages | `tokio` | Tokio async support |
| wow_login_messages | `async-std` | Async-std support |
| wow_world_messages | `vanilla` | Vanilla WoW support (1.12.x) |
| wow_world_messages | `tbc` | TBC support (2.4.3) |
| wow_world_messages | `wrath` | Wrath support (3.3.5) |
| wow_world_messages | `encryption` | Encryption support (default) |
| wow_world_base | `vanilla`/`tbc`/`wrath` | Version-specific types |
| wow_items/wow_spells | `vanilla`/`tbc`/`wrath` | Version-specific data |

Sources: [wow_login_messages/Cargo.toml:15-30](), [wow_world_messages/Cargo.toml:15-22](), [wow_world_base/Cargo.toml:15-21](), [wow_items/Cargo.toml:18-22](), [wow_spells/Cargo.toml:17-21]()

## Authentication Flow

The authentication process uses the `wow_login_messages` library and follows a specific sequence:

```mermaid
sequenceDiagram
    participant Client
    participant Auth as "Auth Server"
    participant World as "World Server"
    
    Client->>Auth: CMD_AUTH_LOGON_CHALLENGE_Client
    Auth->>Client: CMD_AUTH_LOGON_CHALLENGE_Server
    Client->>Auth: CMD_AUTH_LOGON_PROOF_Client
    Auth->>Client: CMD_AUTH_LOGON_PROOF_Server
    Client->>Auth: CMD_REALM_LIST_Client
    Auth->>Client: CMD_REALM_LIST_Server
    
    Note over Client,World: Client selects realm
    
    Client->>World: SMSG_AUTH_CHALLENGE
    World->>Client: CMSG_AUTH_SESSION
    World->>Client: SMSG_AUTH_RESPONSE
    
    Note over Client,World: Authentication complete
    
    Client->>World: CMSG_CHAR_ENUM
    World->>Client: SMSG_CHAR_ENUM
    Client->>World: CMSG_PLAYER_LOGIN
    World->>Client: SMSG_UPDATE_OBJECT
```

Sources: [examples/vanilla_client/src/auth.rs:1-88](), [examples/vanilla_server/src/auth.rs:1-376](), [examples/wrath_server/src/auth.rs:1-199]()

### Authentication Implementation Example

Here's how to use the libraries for authentication in a client:

1. Import the required types:
```rust
use wow_login_messages::all::{CMD_AUTH_LOGON_CHALLENGE_Client, ProtocolVersion};
use wow_login_messages::helper::expect_server_message;
use wow_login_messages::version_3::{CMD_AUTH_LOGON_CHALLENGE_Server, CMD_AUTH_LOGON_PROOF_Client};
use wow_srp::client::SrpClientChallenge;
```

2. Send the login challenge:
```rust
// Create and send the auth challenge
let challenge = CMD_AUTH_LOGON_CHALLENGE_Client {
    protocol_version: ProtocolVersion::Three, // For vanilla
    // Other fields...
};
challenge.write(&mut auth_server).unwrap();

// Read the server response
let server_challenge = expect_server_message::<CMD_AUTH_LOGON_CHALLENGE_Server, _>(&mut auth_server).unwrap();
```

3. Handle the SRP authentication:
```rust
// Extract challenge data and create SRP client
let client_challenge = SrpClientChallenge::new(
    username, password, generator, large_safe_prime, 
    server_public_key, salt
);

// Send the proof
CMD_AUTH_LOGON_PROOF_Client {
    client_public_key: *client_challenge.client_public_key(),
    client_proof: *client_challenge.client_proof(),
    // Other fields...
}.write(&mut auth_server).unwrap();
```

Sources: [examples/vanilla_client/src/auth.rs:1-88]()

For a server, the process is similar but reversed:

```rust
use wow_login_messages::helper::{tokio_expect_client_message, tokio_read_initial_message};
use wow_srp::server::{SrpProof, SrpServer};

// Read the initial challenge
let opcode = tokio_read_initial_message(&mut stream).await.unwrap();

// Create SRP proof
let proof = get_proof(&username);

// Send the challenge response
CMD_AUTH_LOGON_CHALLENGE_Server::Success {
    server_public_key: *proof.server_public_key(),
    generator: vec![GENERATOR],
    large_safe_prime: LARGE_SAFE_PRIME_LITTLE_ENDIAN.into(),
    salt: *proof.salt(),
    // Other fields...
}.tokio_write(&mut stream).await.unwrap();

// Verify client proof
let client_proof = tokio_expect_client_message::<CMD_AUTH_LOGON_PROOF_Client, _>(&mut stream).await.unwrap();
```

Sources: [examples/vanilla_server/src/auth.rs:173-217](), [examples/wrath_server/src/auth.rs:123-171]()

## World Communication

After authentication, the client and server communicate using the `wow_world_messages` library:

```mermaid
graph TD
    subgraph "World Communication"
        ClientMsg["ClientMessage Trait"]
        ServerMsg["ServerMessage Trait"]
        CM["Client Messages (CMSG_*)"]
        SM["Server Messages (SMSG_*)"]
        EM["Encryption Management"]
    end
    
    subgraph "Message Processing"
        Read["read/tokio_read_*"]
        Write["write/tokio_write_*"]
        Expect["expect_*/tokio_expect_*"]
        Opcodes["ClientOpcodeMessage/ServerOpcodeMessage"]
    end
    
    CM --> ClientMsg
    SM --> ServerMsg
    ClientMsg --> Read
    ClientMsg --> Write
    ServerMsg --> Read
    ServerMsg --> Write
    Read --> Expect
    Read --> Opcodes
    EM --> Read
    EM --> Write
```

Sources: [examples/vanilla_server/src/world.rs:1-226](), [examples/vanilla_client/src/server.rs:1-71]()

### Handling World Messages

1. Import the required types for your version:
```rust
use wow_world_messages::vanilla::opcodes::{ClientOpcodeMessage, ServerOpcodeMessage};
use wow_world_messages::vanilla::{ServerMessage, ClientMessage};
use wow_world_messages::vanilla::{CMSG_AUTH_SESSION, SMSG_AUTH_RESPONSE};
```

2. Setup encryption after authentication:
```rust
// Receive auth challenge
let auth_challenge = expect_server_message::<SMSG_AUTH_CHALLENGE, _>(&mut stream).unwrap();

// Create encryption
let seed = ProofSeed::new();
let (client_proof, crypto) = seed.into_client_header_crypto(
    &username,
    session_key,
    auth_challenge.server_seed
);

// Send auth session
CMSG_AUTH_SESSION {
    // Fields...
}.write_unencrypted_client(&mut stream).unwrap();

// Use encryption for subsequent messages
let auth_response = expect_server_message_encryption::<SMSG_AUTH_RESPONSE, _>(
    &mut stream, 
    crypto.decrypter()
).unwrap();
```

3. Send and receive encrypted messages:
```rust
// Send a message
CMSG_CHAR_ENUM {}.write_encrypted_client(&mut stream, crypto.encrypter()).unwrap();

// Receive a specific message
let char_enum = expect_server_message_encryption::<SMSG_CHAR_ENUM, _>(
    &mut stream, 
    crypto.decrypter()
).unwrap();

// Or receive any message
let opcode = ServerOpcodeMessage::read_encrypted(&mut stream, crypto.decrypter()).unwrap();
```

Sources: [examples/vanilla_client/src/server.rs:1-71]()

### Server-Side Message Handling

For server implementations, the pattern is similar:

```rust
// Listen for specific message
let auth_session = tokio_expect_client_message::<CMSG_AUTH_SESSION, _>(&mut stream).await.unwrap();

// Setup encryption
let mut encryption = seed.into_server_header_crypto(
    &username,
    session_key,
    auth_session.client_proof,
    auth_session.client_seed
).unwrap();

// Send encrypted response
SMSG_AUTH_RESPONSE::AuthOk {
    // Fields...
}.tokio_write_encrypted_server(&mut stream, encryption.encrypter()).await.unwrap();

// Listen for any message
let opcode = ClientOpcodeMessage::tokio_read_encrypted(&mut stream, encryption.decrypter()).await.unwrap();
```

Sources: [examples/vanilla_server/src/world.rs:24-75](), [examples/wrath_server/src/world.rs:24-75]()

## Message Reading and Writing Mechanisms

The libraries provide several methods for reading and writing messages:

```mermaid
flowchart LR
    subgraph "Message Reading"
        direction TB
        SR["Specific Reading"]
        SR --> ESM["expect_server_message()"]
        SR --> ECM["expect_client_message()"]
        GR["Generic Reading"]
        GR --> COM["ClientOpcodeMessage::read()"]
        GR --> SOM["ServerOpcodeMessage::read()"]
    end
    
    subgraph "Message Writing"
        direction TB
        WU["Unencrypted"]
        WU --> WUC["write_unencrypted_client()"]
        WU --> WUS["write_unencrypted_server()"]
        WE["Encrypted"]
        WE --> WEC["write_encrypted_client()"]
        WE --> WES["write_encrypted_server()"]
    end
    
    subgraph "IO Variants"
        direction TB
        SY["Sync (feature = 'sync')"]
        TO["Tokio (feature = 'tokio')"]
        AS["Async-std (feature = 'async-std')"]
    end
    
    SY --> SR
    SY --> GR
    SY --> WU
    SY --> WE
    TO --> |"tokio_expect_*"| SR
    TO --> |"tokio_read_*"| GR
    TO --> |"tokio_write_*"| WU
    TO --> |"tokio_write_*"| WE
    AS --> |"async_std_expect_*"| SR
    AS --> |"async_std_read_*"| GR
    AS --> |"async_std_write_*"| WU
    AS --> |"async_std_write_*"| WE
```

Sources: [wow_login_messages/CHANGELOG.md:83-95](), [examples/vanilla_client/src/server.rs:1-71](), [examples/vanilla_server/src/world.rs:1-226]()

### Reading Messages

There are two main ways to read messages:

1. **Expect specific message**: Wait for a specific message type and return it directly.
   ```rust
   // Synchronous
   let message = expect_server_message::<SMSG_AUTH_CHALLENGE, _>(&mut stream).unwrap();
   
   // Asynchronous (Tokio)
   let message = tokio_expect_client_message::<CMSG_AUTH_SESSION, _>(&mut stream).await.unwrap();
   ```

2. **Read any message**: Read the next message and handle it based on its type.
   ```rust
   // Synchronous
   let opcode = ServerOpcodeMessage::read_encrypted(&mut stream, crypto.decrypter()).unwrap();
   
   // Asynchronous (Tokio)
   let opcode = ClientOpcodeMessage::tokio_read_encrypted(&mut stream, encryption.decrypter()).await.unwrap();
   
   // Handle different message types
   match opcode {
       ClientOpcodeMessage::CMSG_PING(c) => {
           // Handle ping
       },
       ClientOpcodeMessage::CMSG_CHAR_ENUM => {
           // Handle character enum request
       },
       // ...
   }
   ```

Sources: [examples/vanilla_client/src/server.rs:20-71](), [examples/vanilla_server/src/world.rs:76-149]()

### Writing Messages

Messages are written using methods on the message struct:

1. **Unencrypted writing**: Used before encryption is established.
   ```rust
   // Synchronous
   CMSG_AUTH_SESSION { /* fields */ }.write_unencrypted_client(&mut stream).unwrap();
   
   // Asynchronous (Tokio)
   SMSG_AUTH_CHALLENGE { /* fields */ }.tokio_write_unencrypted_server(&mut stream).await.unwrap();
   ```

2. **Encrypted writing**: Used after encryption is established.
   ```rust
   // Synchronous
   CMSG_CHAR_ENUM {}.write_encrypted_client(&mut stream, crypto.encrypter()).unwrap();
   
   // Asynchronous (Tokio)
   SMSG_AUTH_RESPONSE::AuthOk { /* fields */ }
       .tokio_write_encrypted_server(&mut stream, encryption.encrypter())
       .await
       .unwrap();
   ```

Sources: [examples/vanilla_client/src/server.rs:29-55](), [examples/vanilla_server/src/world.rs:55-218]()

## Version Support

The libraries support multiple World of Warcraft versions through feature flags and version-specific modules:

```mermaid
graph TD
    subgraph "Version Support"
        Versions["Versions"]
        Versions --> Vanilla["Vanilla (1.12.x)"]
        Versions --> TBC["The Burning Crusade (2.4.3)"]
        Versions --> Wrath["Wrath of the Lich King (3.3.5)"]
    end
    
    subgraph "Library Versioning"
        Login["wow_login_messages"]
        World["wow_world_messages"]
        Base["wow_world_base"]
        Items["wow_items"]
        Spells["wow_spells"]
    end
    
    subgraph "Version-Specific Modules"
        LV["Login Versions 2, 3, 5, 6, 7, 8"]
        WV["World Versions vanilla, tbc, wrath"]
        BV["Base Types vanilla, tbc, wrath, shared"]
    end
    
    Vanilla --> LV
    TBC --> LV
    Wrath --> LV
    
    Vanilla --> WV
    TBC --> WV
    Wrath --> WV
    
    Vanilla --> BV
    TBC --> BV
    Wrath --> BV
    
    LV --> Login
    WV --> World
    BV --> Base
    BV --> Items
    BV --> Spells
```

Sources: [wow_world_base/src/lib.rs:1-32](), [wow_items/src/lib.rs:1-52](), [wow_spells/src/lib.rs:1-52]()

### Using Version-Specific Code

When working with multiple versions, you'll need to use the appropriate modules:

1. Import the version-specific module:
   ```rust
   // For login messages
   use wow_login_messages::version_2::*;   // Version 2
   use wow_login_messages::version_8::*;   // Version 8
   
   // For world messages
   use wow_world_messages::vanilla::*;     // Vanilla WoW
   use wow_world_messages::tbc::*;         // TBC
   use wow_world_messages::wrath::*;       // Wrath
   ```

2. Match protocol versions for login messages:
   ```rust
   match client_challenge.protocol_version {
       ProtocolVersion::Two => login_version_2(stream, client_challenge, users).await,
       ProtocolVersion::Three => login_version_3(stream, client_challenge, users).await,
       ProtocolVersion::Eight => login_version_8(stream, client_challenge, users).await,
       _ => {}
   }
   ```

Sources: [examples/vanilla_server/src/auth.rs:47-58](), [examples/wrath_server/src/auth.rs:47-57]()

3. Use version-specific messages and fields:
   ```rust
   // Vanilla
   SMSG_AUTH_RESPONSE::AuthOk {
       billing_flags: 0,
       billing_rested: 0,
       billing_time: 0,
   }
   
   // TBC/Wrath
   SMSG_AUTH_RESPONSE::AuthOk {
       billing_flags: BillingPlanFlags::empty(),
       billing_rested: 0,
       billing_time: 0,
       expansion: Expansion::TheBurningCrusade, // or Expansion::WrathOfTheLichKing
   }
   ```

Sources: [examples/vanilla_server/src/world.rs:52-56](), [examples/tbc_server/src/world.rs:52-59](), [examples/wrath_server/src/world.rs:54-60]()

## Working with Game Data

The libraries also provide access to game data through the `wow_items` and `wow_spells` crates:

### Items

```rust
// Import the appropriate version module
use wow_items::vanilla;

// Look up an item by ID
if let Some(item) = vanilla::lookup_item(12640) { // Lionheart Helm
    println!("Item name: {}", item.name());
    println!("Strength: {}", item.strength());
    println!("Agility: {}", item.agility());
}
```

Sources: [wow_items/src/lib.rs:1-52]()

### Spells

```rust
// Import the appropriate version module
use wow_spells::vanilla;

// Look up a spell by ID
if let Some(spell) = vanilla::lookup_spell(7598) { // Increased Critical 2
    println!("Spell name: {}", spell.spell_name());
    println!("Spell description: {}", spell.spell_description());
}
```

Sources: [wow_spells/src/lib.rs:1-52]()

## Common Use Patterns

### Server Implementation Pattern

A typical server implementation follows this pattern:

1. Start the authentication server to handle login requests
2. Start the world server to handle game messages
3. Share authentication data between them using a shared data structure

```rust
// Main server startup
async fn main() {
    // Shared user data between auth and world servers
    let users = Arc::new(Mutex::new(HashMap::new()));
    
    // Start auth server in separate task
    let auth_users = users.clone();
    tokio::spawn(async move {
        auth::auth(auth_users).await;
    });
    
    // Start world server in main task
    world::world(users).await;
}
```

```rust
// Authentication server
pub async fn auth(users: Arc<Mutex<HashMap<String, SrpServer>>>) {
    let listener = TcpListener::bind("0.0.0.0:3724").await.unwrap();
    
    loop {
        let (stream, _) = listener.accept().await.unwrap();
        tokio::spawn(handle_auth_client(stream, users.clone()));
    }
}

// World server
pub async fn world(users: Arc<Mutex<HashMap<String, SrpServer>>>) {
    let listener = TcpListener::bind("0.0.0.0:8085").await.unwrap();
    
    loop {
        let (stream, _) = listener.accept().await.unwrap();
        tokio::spawn(handle_world_client(stream, users.clone()));
    }
}
```

Sources: [examples/vanilla_server/src/auth.rs:16-24](), [examples/vanilla_server/src/world.rs:14-21]()

### Client Implementation Pattern

A typical client implementation follows this pattern:

1. Connect to the authentication server and authenticate
2. Retrieve the realm list and select a realm
3. Connect to the world server for the selected realm
4. Send player login and handle game messages

```rust
fn main() {
    // Connect to auth server
    let mut auth_server = TcpStream::connect("127.0.0.1:3724").unwrap();
    
    // Authenticate and get session key and realms
    let (session_key, realms) = auth::auth(&mut auth_server);
    
    // Connect to world server for selected realm
    let mut world_server = TcpStream::connect(realms.realms[0].address.clone()).unwrap();
    
    // Handle world server communication
    server::server(&mut world_server, session_key, realms.realms[0].realm_id);
}
```

Sources: [examples/vanilla_client/src/auth.rs:1-88](), [examples/vanilla_client/src/server.rs:1-71]()

## Conclusion

The generated libraries provide a comprehensive, type-safe way to implement WoW clients and servers. By understanding the message flow and using the appropriate version-specific modules, you can create robust WoW emulation software with minimal boilerplate code.

The examples in this guide demonstrate common patterns that you can adapt for your own implementations. For more details, refer to the example projects in the repository, which show complete implementations for vanilla, TBC, and Wrath clients and servers.

Sources: [examples/vanilla_client/Cargo.toml:1-15](), [examples/vanilla_server/Cargo.toml:1-16](), [examples/tbc_server/Cargo.toml:1-16](), [examples/wrath_server/Cargo.toml:1-14]()
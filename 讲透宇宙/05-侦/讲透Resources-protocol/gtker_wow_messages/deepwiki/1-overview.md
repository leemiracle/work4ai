<!-- source: DeepWiki mcp.deepwiki.com · repo gtker/wow_messages · page 1 Overview · fetched 2026-11-16 -->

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


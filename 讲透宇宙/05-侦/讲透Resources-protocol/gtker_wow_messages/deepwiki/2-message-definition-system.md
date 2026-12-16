<!-- source: DeepWiki mcp.deepwiki.com · repo gtker/wow_messages · page 2 Message Definition System · fetched 2026-11-16 -->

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


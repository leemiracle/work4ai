<!-- source: DeepWiki mcp.deepwiki.com · repo gtker/wow_messages · page 9 Developer Guide · fetched 2026-11-16 -->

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


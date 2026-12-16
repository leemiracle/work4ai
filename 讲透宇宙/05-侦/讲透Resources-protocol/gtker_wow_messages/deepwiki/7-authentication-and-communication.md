<!-- source: DeepWiki mcp.deepwiki.com · repo gtker/wow_messages · page 7 Authentication and Communication · fetched 2026-11-16 -->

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


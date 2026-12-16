<!-- source: DeepWiki mcp.deepwiki.com · repo fortra/impacket · page 6 Server Implementations · fetched 2026-11-16 -->

# Server Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/smbserver.py](examples/smbserver.py)
- [impacket/smb3structs.py](impacket/smb3structs.py)
- [impacket/smbserver.py](impacket/smbserver.py)

</details>



## Purpose and Scope

This page provides an overview of server-side protocol implementations in Impacket. While Impacket is primarily known for its client-side tools and protocol implementations, it also includes server components that emulate Windows network services. These server implementations serve multiple purposes: credential capture during security assessments, protocol testing and development, and creating controlled testing environments.

The primary server implementation in Impacket is the SMB Server, which emulates SMB/SMB2/SMB3 protocol behavior for file sharing. For detailed information about the SMB Server implementation, including configuration, command dispatchers, and file system operations, see [SMB Server](#6.1).

For lower-level network service emulations such as DNS, DHCP, or MQTT, see [Network Protocol Implementations](#6.2).

**Sources:** [impacket/smbserver.py:1-64](), [examples/smbserver.py:1-112]()

## Server Components Overview

Impacket provides several server implementations for different layers of the network stack:

| Server | Protocol | Primary Use Cases | Main Module |
|--------|----------|-------------------|-------------|
| `SimpleSMBServer` | SMB/SMB2/SMB3 | Credential capture, file sharing, relay attacks, testing | [impacket/smbserver.py:648-650]() |
| `DNSServer` | DNS | Name resolution for testing/red teaming | [impacket/nameservers.py]() |
| `DHCPServer` | DHCP | Network configuration testing | [impacket/dhcp.py]() |

The SMB Server implementation is production-ready and widely used in penetration testing scenarios, particularly for capturing NTLM authentication attempts and serving files to Windows clients.

**Sources:** [impacket/smbserver.py:1-64](), [examples/smbserver.py:27-112]()

## High-Level Server Architecture

The server implementations in Impacket follow a layered architecture that separates protocol handling, authentication, and backend operations (like file system access):

### SMB Server Component Architecture
Title: SMB Server Entity Mapping
```mermaid
graph TB
    subgraph "Server Interface Layer"
        SimpleSMBServer["[class] SimpleSMBServer<br/>Configuration & Lifecycle"]
        ServerConfig["Server Configuration<br/>Shares, Credentials, Logging"]
    end
    
    subgraph "Protocol Handler Layer"
        PacketHandler["Packet Reception<br/>SMB/SMB2 Protocol Parsing"]
        CommandDispatch["[class] TRANSCommands<br/>[class] TRANS2Commands<br/>[class] NTTRANSCommands"]
    end
    
    subgraph "Authentication Layer"
        AuthHandler["[func] computeNTLMv2<br/>Challenge Generation"]
        CredCapture["[func] outputToJohnFormat<br/>[func] writeJohnOutputToFile"]
    end
    
    subgraph "File System Layer"
        FSOperations["[func] openFile<br/>[func] findFirst2"]
        SecurityCheck["[func] isInFileJail<br/>[func] normalize_path"]
    end
    
    SimpleSMBServer --> ServerConfig
    SimpleSMBServer --> PacketHandler
    PacketHandler --> CommandDispatch
    PacketHandler --> AuthHandler
    CommandDispatch --> FSOperations
    AuthHandler --> CredCapture
    FSOperations --> SecurityCheck
    
```

**Architecture Overview:**

1. **Server Interface Layer**: The `SimpleSMBServer` class provides the public API for server configuration and lifecycle management, including share definitions via `addShare()` [impacket/smbserver.py:87]().

2. **Protocol Handler Layer**: Receives and parses SMB packets, then dispatches them to appropriate command handlers based on the command type (TRANS, TRANS2, NTTRANS) [impacket/smbserver.py:654-861]().

3. **Authentication Layer**: Handles NTLM authentication negotiation, validates credentials, and captures authentication attempts for offline cracking via `computeNTLMv2()` [impacket/smbserver.py:88-140]().

4. **File System Layer**: Implements file and directory operations, mapping SMB commands to local filesystem operations while enforcing security boundaries via `isInFileJail()` [impacket/smbserver.py:276-318]().

**Sources:** [impacket/smbserver.py:648-861](), [examples/smbserver.py:72-108]()

## Server Command Processing Flow

The following diagram illustrates how an SMB client request flows through the server implementation, mapping protocol actions to specific code functions:

Title: SMB Server Request Processing Flow
```mermaid
sequenceDiagram
    participant Client as "SMB Client"
    participant Server as "SimpleSMBServer"
    participant Auth as "Authentication Logic"
    participant FS as "File System Layer"
    
    Client->>Server: "SMB SESSION_SETUP (NTLM)"
    Server->>Auth: "computeNTLMv2()"
    Auth->>Auth: "outputToJohnFormat()"
    Auth->>Auth: "writeJohnOutputToFile()"
    Auth-->>Server: "STATUS_SUCCESS"
    
    Client->>Server: "SMB TRANS2 FIND_FIRST2"
    Server->>FS: "findFirst2()"
    FS->>FS: "isInFileJail()"
    FS-->>Server: "Directory Results"
    
    Client->>Server: "SMB CREATE"
    Server->>FS: "openFile()"
    FS->>FS: "normalize_path()"
    FS->>FS: "isInFileJail()"
    FS-->>Server: "File ID (FID)"
```

**Request Processing Stages:**

1. **Authentication**: NTLM handshake is processed through `computeNTLMv2()`, with credentials captured via `outputToJohnFormat()` and written to disk for offline cracking [impacket/smbserver.py:88-191]().

2. **Command Dispatch**: SMB commands are routed to appropriate handlers (`TRANSCommands`, `TRANS2Commands`, `NTTRANSCommands`) based on command type [impacket/smbserver.py:654-861]().

3. **File Operations**: Commands are translated to filesystem operations with security validation via `isInFileJail()` to prevent path traversal attacks [impacket/smbserver.py:276-318]().

**Sources:** [impacket/smbserver.py:88-191](), [impacket/smbserver.py:276-318](), [impacket/smbserver.py:654-861]()

## Core Server Classes and Functions

### Server Configuration

The server implementation exposes the following primary classes and utility functions:

| Class/Function | Purpose | Location |
|----------------|---------|----------|
| `SimpleSMBServer` | Main server class for configuration and lifecycle | [impacket/smbserver.py:648-650]() |
| `getShares()` | Retrieve configured shares for a connection | [impacket/smbserver.py:217-225]() |
| `searchShare()` | Find specific share configuration | [impacket/smbserver.py:228-234]() |

### Authentication and Credential Capture

- **`computeNTLMv2()`**: Validates NTLMv2 authentication by computing the expected response and comparing it with the client's response. Returns `STATUS_SUCCESS` or `STATUS_LOGON_FAILURE` [impacket/smbserver.py:88-140]().
- **`outputToJohnFormat()`**: Formats captured NTLM authentication attempts into John the Ripper compatible hash strings [impacket/smbserver.py:143-178]().
- **`writeJohnOutputToFile()`**: Writes captured hashes to separate files for offline cracking [impacket/smbserver.py:181-191]().

**Sources:** [impacket/smbserver.py:88-191]()

### File System Operations and Security

The server implements file system operations with built-in security validation:

| Function | Purpose | Security Feature |
|----------|---------|------------------|
| `normalize_path()` | Canonicalize path separators | [impacket/smbserver.py:237-273]() |
| `isInFileJail()` | Validate file is within share boundary | [impacket/smbserver.py:276-318]() |
| `openFile()` | Open file with access control | [impacket/smbserver.py:375-504]() |

**Sources:** [impacket/smbserver.py:237-504]()

## Common Use Cases

### Credential Capture
The SMB Server's primary use in penetration testing is capturing authentication attempts. The `examples/smbserver.py` script demonstrates how to launch a server that automatically captures NTLM hashes in a format ready for password crackers like John the Ripper or Hashcat [examples/smbserver.py:81-112]().

### Testing and Development
Server implementations provide controlled environments for:
- **Protocol Testing**: Validate SMB client implementations against known server behavior.
- **Relay Targets**: Serve as relay destinations in NTLM relay attacks (see [NTLM Relay Framework](#4.1)).
- **File Sharing**: Provide temporary file shares during assessments via `addShare()` [examples/smbserver.py:87]().

## Next Steps

For detailed information about specific server implementations, see:
- [SMB Server](#6.1) — Detailed documentation on `SimpleSMBServer`, share configuration, and dispatchers.
- [Network Protocol Implementations](#6.2) — Documentation for lower-level protocol servers and packet crafting.

**Sources:** [impacket/smbserver.py:1-861](), [examples/smbserver.py:1-112]()

---


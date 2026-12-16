<!-- source: DeepWiki mcp.deepwiki.com · repo SteamRE/SteamKit · page 3 Steam Network Protocol · fetched 2026-11-16 -->

# Steam Network Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Resources/Misc/emsg_list_detailed.txt](Resources/Misc/emsg_list_detailed.txt)
- [Resources/SteamLanguage/emsg.steamd](Resources/SteamLanguage/emsg.steamd)
- [Resources/SteamLanguage/enums.steamd](Resources/SteamLanguage/enums.steamd)
- [Resources/SteamLanguage/eresult.steamd](Resources/SteamLanguage/eresult.steamd)
- [Resources/SteamLanguage/gamecoordinator.steamd](Resources/SteamLanguage/gamecoordinator.steamd)
- [Resources/SteamLanguage/header.steamd](Resources/SteamLanguage/header.steamd)
- [Resources/SteamLanguage/netheader.steamd](Resources/SteamLanguage/netheader.steamd)
- [Resources/SteamLanguage/steammsg.steamd](Resources/SteamLanguage/steammsg.steamd)
- [SteamKit2/SteamKit2/Base/Generated/SteamLanguage.cs](SteamKit2/SteamKit2/Base/Generated/SteamLanguage.cs)
- [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs](SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs)

</details>



## Purpose and Scope

This page provides an overview of Steam's network protocol as implemented in SteamKit2. It covers the fundamental structure of messages exchanged with Steam servers, the distinction between legacy binary messages and modern protobuf-based messages, and the code generation pipeline that produces C# protocol definitions from `.steamd` DSL files.

For information about specific message types and the EMsg enumeration, see [Message Types (EMsg)](#3.1). For details on serialization mechanisms and header types, see [Message Serialization](#3.2). For the layered network stack including UDP/TCP/WebSocket transport, see [Network Protocol Stack](#3.3).

---

## Protocol Overview

The Steam network protocol defines how messages are structured, serialized, and exchanged between clients and various Steam server types (CM servers, game coordinators, etc.). The protocol has evolved over time, resulting in two primary message formats:

1. **Legacy Binary Messages** - Older message format with fixed binary structures.
2. **Protobuf Messages** - Modern format using Protocol Buffers for flexible serialization.

All messages include a header that identifies the message type (`EMsg`) and routing information (job IDs), followed by the message payload. SteamKit2 uses code generation to create C# classes from protocol definitions, ensuring type-safe message handling.

Title: Steam Message Flow
```mermaid
graph TB
    SteamServer["Steam Server<br/>(CM/GC/etc)"]
    NetworkLayer["Network Layer<br/>TcpConnection/UdpConnection/WebSocket"]
    Encryption["EnvelopeEncryption"]
    Deserialize["Message Deserialization"]
    Header["Header Parsing<br/>MsgHdr/ExtendedClientMsgHdr/MsgHdrProtoBuf"]
    Body["Body Parsing<br/>ISteamSerializable or Protobuf"]
    Dispatcher["SteamClient Dispatcher"]
    
    SteamServer -->|"Encrypted Bytes"| NetworkLayer
    NetworkLayer --> Encryption
    Encryption -->|"Decrypted Bytes"| Deserialize
    Deserialize --> Header
    Deserialize --> Body
    Header --> Dispatcher
    Body --> Dispatcher
    Dispatcher -->|"Typed Message"| Handlers["ClientMsgHandler instances"]
```

**Sources:** [SteamKit2/SteamKit2/Base/Generated/SteamLanguage.cs:12-50](), [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs:12-32]()

---

## Message Format Structure

Every Steam protocol message consists of two parts: a **header** and a **body**. The header format varies depending on the message type, but all headers share the purpose of identifying the message and providing routing information.

### Message Header Types

SteamKit2 supports three distinct header types, represented by classes implementing `ISteamSerializableHeader` [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs:17-20]():

| Header Type | Class | Used For | Size | Key Fields |
|------------|-------|----------|------|------------|
| Basic | `MsgHdr` | Simple legacy messages | 20 bytes | `Msg`, `TargetJobID`, `SourceJobID` |
| Extended | `ExtendedClientMsgHdr` | Client messages with session info | 36 bytes | `Msg`, `SteamID`, `SessionID`, Job IDs |
| Protobuf | `MsgHdrProtoBuf` | Modern protobuf messages | Variable | `Msg`, `HeaderLength`, `Proto` (CMsgProtoBufHeader) |

**Sources:** [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs:228-372](), [Resources/SteamLanguage/header.steamd:6-37]()

### Header Field Layout

Title: Header Structure Comparison
```mermaid
graph LR
    subgraph "MsgHdr [SteamLanguageInternal.cs:228]"
        M1["EMsg (4)"]
        T1["TargetJobID (8)"]
        S1["SourceJobID (8)"]
    end
    
    subgraph "ExtendedClientMsgHdr [SteamLanguageInternal.cs:267]"
        M2["EMsg (4)"]
        HS["HeaderSize (1)"]
        HV["HeaderVersion (2)"]
        T2["TargetJobID (8)"]
        S2["SourceJobID (8)"]
        HC["HeaderCanary (1)"]
        SI["SteamID (8)"]
        SE["SessionID (4)"]
    end
    
    subgraph "MsgHdrProtoBuf [SteamLanguageInternal.cs:332]"
        M3["EMsg | 0x80000000 (4)"]
        HL["HeaderLength (4)"]
        PB["CMsgProtoBufHeader (variable)"]
    end
```

**Sources:** [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs:228-372]()

---

## Binary vs Protobuf Messages

The Steam protocol distinguishes between binary and protobuf messages using a bitmask on the `EMsg` value [Resources/SteamLanguage/header.steamd:33](). This allows the protocol to support both legacy and modern message formats simultaneously.

### EMsg Encoding

The `EMsg` field uses bit 31 (`0x80000000`) as a protobuf flag. If this bit is set, the message uses `MsgHdrProtoBuf` and contains a protobuf-serialized body.

### Message Type Comparison

| Aspect | Binary Messages | Protobuf Messages |
|--------|----------------|-------------------|
| **Header** | `MsgHdr` or `ExtendedClientMsgHdr` | `MsgHdrProtoBuf` |
| **Body** | Implements `ISteamSerializable` | Protobuf message class |
| **Serialization** | Manual binary read/write | protobuf-net library |
| **Flexibility** | Fixed structure | Extensible with backward compatibility |
| **Example EMsg** | `ClientLogOn` (751) | `ServiceMethodCallFromClient` (151 \| 0x80000000) |

**Sources:** [SteamKit2/SteamKit2/Base/Generated/SteamLanguage.cs:12-16](), [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs:332-372](), [Resources/SteamLanguage/emsg.steamd:1-41]()

---

## Code Generation Pipeline

SteamKit2's protocol implementation is largely generated from custom `.steamd` files, which use a domain-specific language to define message structures. This ensures consistency and reduces manual coding errors.

Title: SteamKit2 Code Generation Pipeline
```mermaid
flowchart LR
    subgraph "Protocol Definitions"
        STEAMD["*.steamd files<br/>emsg.steamd<br/>enums.steamd<br/>steammsg.steamd<br/>header.steamd"]
        PROTO["*.proto files<br/>Protobuf definitions"]
    end
    
    subgraph "Code Generators"
        SLP["SteamLanguageParser<br/>C# code generator"]
        PBN["protobuf-net<br/>Protobuf compiler"]
    end
    
    subgraph "Generated Code"
        EMSG["EMsg enumeration<br/>SteamLanguage.cs<br/>~5000 message types"]
        STRUCTS["Message structures<br/>SteamLanguageInternal.cs<br/>ISteamSerializable classes"]
        PBMSG["Protobuf classes<br/>*.cs<br/>IExtensible classes"]
    end
    
    STEAMD -->|"Parse DSL"| SLP
    SLP --> EMSG
    SLP --> STRUCTS
    PROTO -->|"Compile"| PBN
    PBN --> PBMSG
```

**Sources:** [Resources/SteamLanguage/emsg.steamd:1-50](), [Resources/SteamLanguage/steammsg.steamd:1-50](), [SteamKit2/SteamKit2/Base/Generated/SteamLanguage.cs:1-12]()

### SteamLanguage DSL Syntax

The `.steamd` files use a custom syntax to define protocol structures. For example, `steammsg.steamd` defines the `MsgClientLogon` structure [Resources/SteamLanguage/steammsg.steamd:44-75]().

### Generated Output

The `SteamLanguageParser` tool processes these files and generates two primary C# files:

1. **SteamLanguage.cs** - Contains the `EMsg` enumeration with all ~5000+ message type identifiers [SteamKit2/SteamKit2/Base/Generated/SteamLanguage.cs:12-13]().
2. **SteamLanguageInternal.cs** - Contains the `ISteamSerializable` interface and concrete message classes like `UdpHeader` [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs:12-109]().

---

## Serialization System

### ISteamSerializable Interface

Legacy binary messages implement the `ISteamSerializable` interface, which requires manual serialization logic [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs:12-16]():

```csharp
public interface ISteamSerializable
{
    void Serialize(Stream stream);
    void Deserialize(Stream stream);
}
```

The `MsgHdr` class demonstrates binary serialization using `BinaryWriter` and `BinaryReader` [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs:246-264]().

### Protobuf Serialization

Modern protobuf messages use the `protobuf-net` library. The `MsgHdrProtoBuf` class handles the header portion of these messages, including the `CMsgProtoBufHeader` [Resources/SteamLanguage/header.steamd:31-37]().

---

## Message Type Organization

The `EMsg` enumeration organizes message types into logical ranges using base values [Resources/SteamLanguage/emsg.steamd:7-140]().

### EMsg Base Ranges

| Base Name | Value | Purpose |
|-----------|-------|---------|
| `BaseGeneral` | 100 | General messages for all server types |
| `BaseShell` | 200 | Shell/infrastructure messages |
| `BaseGM` | 300 | Game Master server messages |
| `BaseClient` | 700 | Client-to-CM messages |
| `BaseGameServer` | 900 | Game server messages |

**Sources:** [SteamKit2/SteamKit2/Base/Generated/SteamLanguage.cs:17-110](), [Resources/SteamLanguage/emsg.steamd:7-140]()

---

## Summary

The Steam Network Protocol in SteamKit2 provides a comprehensive framework for message exchange:

1. **Dual Format Support** - Handles both legacy binary and modern protobuf messages.
2. **Code Generation** - Uses `.steamd` DSL files to generate type-safe C# protocol definitions.
3. **Header Variety** - Supports multiple header types for different use cases.
4. **Organized Message Types** - Thousands of message types organized by base ranges.

For information on the specific bits and bytes of the network transport, see [Network Protocol Stack](#3.3).

**Sources:** [SteamKit2/SteamKit2/Base/Generated/SteamLanguage.cs:1-100](), [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs:1-400](), [Resources/SteamLanguage/emsg.steamd:1-100]()

---


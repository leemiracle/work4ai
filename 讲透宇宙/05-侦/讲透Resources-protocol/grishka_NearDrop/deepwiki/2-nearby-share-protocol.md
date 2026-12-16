<!-- source: DeepWiki mcp.deepwiki.com · repo grishka/NearDrop · page 2 Nearby Share Protocol · fetched 2026-11-16 -->

# Nearby Share Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NearDrop.xcodeproj/xcshareddata/xcschemes/ShareExtension.xcscheme](NearDrop.xcodeproj/xcshareddata/xcschemes/ShareExtension.xcscheme)
- [NearbyShare/Data+Extensions.swift](NearbyShare/Data+Extensions.swift)
- [NearbyShare/GenerateProtobuf.sh](NearbyShare/GenerateProtobuf.sh)
- [NearbyShare/NearbyConnectionManager.swift](NearbyShare/NearbyConnectionManager.swift)
- [PROTOCOL.md](PROTOCOL.md)

</details>



This document provides a comprehensive overview of Google's Nearby Share protocol as implemented in NearDrop. It covers the protocol architecture, communication layers, message structures, and operational flow. For information about specific implementation components, see [Device Discovery](#2.1), [Secure Connection Establishment](#2.2), and [File Transfer Protocol](#2.3).

## Protocol Overview

Nearby Share is a peer-to-peer, end-to-end encrypted file transfer protocol designed by Google. While originally designed to operate over multiple transport mediums (Bluetooth, WiFi Direct, etc.), NearDrop specifically implements the WiFi LAN variant.

The protocol consists of several distinct layers:

1. Device discovery using multicast DNS (mDNS)
2. Connection establishment and UKEY2 key exchange
3. Encrypted message transport layer
4. Payload transfer layer for file transmission

```mermaid
flowchart TD
    subgraph "Protocol Layers"
        discovery["1. Device Discovery (mDNS)"]
        connection["2. Connection Establishment (TCP)"]
        encryption["3. UKEY2 Key Exchange"]
        secure["4. Secure Message Layer"]
        payload["5. Payload Transfer Layer"]
        filetransfer["6. File Transfer"]
    end
    
    discovery --> connection
    connection --> encryption
    encryption --> secure
    secure --> payload
    payload --> filetransfer
```

Sources: [PROTOCOL.md:5-16](), [NearbyConnectionManager.swift:151-165]()

## Device Roles

In the Nearby Share protocol, devices have specific roles that determine their behavior:

```mermaid
graph LR
    subgraph "Server (Receiver)"
        ServerTCP["TCP Listener"]
        ServerMDNS["mDNS Advertiser"]
        ServerConsent["User Consent UI"]
    end
    
    subgraph "Client (Sender)"
        ClientMDNS["mDNS Browser"]
        ClientTCP["TCP Client"]
        ClientFiles["File Selection"]
    end
    
    ClientMDNS --"Discovers"--> ServerMDNS
    ClientTCP --"Connects to"--> ServerTCP
    ServerConsent --"Accepts/Rejects"--> ClientTCP
    ClientFiles --"Sends to"--> ServerTCP
```

- **Server (Receiver)**: Listens on a TCP port and advertises an mDNS service. The server accepts incoming connections and file transfers.
- **Client (Sender)**: Discovers the mDNS service, connects to the server's TCP port, and initiates the file transfer.

Sources: [PROTOCOL.md:18-25](), [NearbyConnectionManager.swift:167-180]()

## Protocol Flow

The overall sequence of operations in the Nearby Share protocol is:

```mermaid
sequenceDiagram
    participant Sender as "Sender Device"
    participant Receiver as "Receiver Device"
    
    Note over Receiver: Becomes visible by advertising mDNS service
    Sender->>+Receiver: Discovers via mDNS
    Sender->>+Receiver: Establishes TCP connection
    Sender->>Receiver: Connection Request (with endpoint info)
    Note over Sender,Receiver: UKEY2 Key Exchange
    Sender->>Receiver: UKEY2 ClientInit
    Receiver->>Sender: UKEY2 ServerInit
    Sender->>Receiver: UKEY2 ClientFinish
    Receiver->>Sender: Connection Response
    Sender->>Receiver: Connection Response
    
    Note over Sender,Receiver: All following messages are encrypted
    
    Sender->>Receiver: Paired Key Encryption
    Receiver->>Sender: Paired Key Encryption
    Sender->>Receiver: Paired Key Result
    Receiver->>Sender: Paired Key Result
    
    Sender->>Receiver: Introduction (transfer metadata)
    
    Note over Receiver: User prompted to accept/reject
    
    alt User Accepts
        Receiver->>Sender: Accept Response
        loop For each file chunk
            Sender->>Receiver: Encrypted File Chunks
        end
        Sender->>Receiver: End of Transfer
    else User Rejects
        Receiver->>Sender: Reject Response
    end
    
    Sender-->>-Receiver: Disconnection
```

Sources: [PROTOCOL.md:57-81](), [NearbyConnectionManager.swift:220-234]()

## Device Discovery

Device discovery is handled through multicast DNS (mDNS) with specific service parameters:

- **Domain**: Empty
- **Type**: `_FC9F5ED42C8A._tcp.`
- **Name**: URL-safe base64 encoded data containing:
  - PCP byte (0x23)
  - 4-byte endpoint ID (random alphanumeric characters)
  - 3-byte service ID (0xFC, 0x9F, 0x5E)
  - 2 zero bytes

The service also includes a TXT record with key `n` containing endpoint information:
- Device type (phone, tablet, laptop, etc.)
- Device visibility state
- Device name

```mermaid
graph TD
    subgraph "NearbyConnectionManager" 
        becomeVisible["becomeVisible()"]
        startTCPListener["startTCPListener()"]
        initMDNS["initMDNS()"]
    end
    
    subgraph "mDNS Service Parameters"
        serviceType["Type: _FC9F5ED42C8A._tcp."]
        serviceName["Name: Base64(PCP + EndpointID + ServiceID + zeros)"]
        txtRecord["TXT Record: n=Base64(EndpointInfo)"]
    end
    
    becomeVisible --> startTCPListener
    startTCPListener --> initMDNS
    initMDNS --> serviceType
    initMDNS --> serviceName
    initMDNS --> txtRecord
```

Sources: [PROTOCOL.md:26-47](), [NearbyConnectionManager.swift:172-217]()

## Secure Connection Establishment

After discovery, the connection establishment process combines TCP socket connection with the UKEY2 key exchange protocol:

1. The client connects to the server's TCP port and sends a Connection Request
2. The client initiates the UKEY2 key exchange by sending a ClientInit message
3. The server responds with a ServerInit message containing its public key
4. The client completes the exchange with a ClientFinish message
5. Both sides derive shared encryption keys from the exchange

The result of the key exchange is two sets of cryptographic keys:
- Decrypt/Receive keys (for receiving encrypted messages)
- Encrypt/Send keys (for sending encrypted messages)

Sources: [PROTOCOL.md:99-144]()

## Message Encryption

After the UKEY2 key exchange, all subsequent messages are encrypted using the derived keys:

```mermaid
graph TD
    subgraph "Message Format"
        secureMessage["SecureMessage"]
        headerAndBody["HeaderAndBody"]
        header["Header (IV, Metadata)"]
        encryptedBody["Encrypted Body"]
        signature["HMAC Signature"]
    end
    
    subgraph "Decryption Process"
        verifySignature["Verify HMAC Signature"]
        decryptBody["Decrypt Body with AES-CBC"]
        parseMessage["Parse DeviceToDeviceMessage"]
        extractFrame["Extract Offline Frame"]
    end
    
    secureMessage --> headerAndBody
    secureMessage --> signature
    headerAndBody --> header
    headerAndBody --> encryptedBody
    
    signature --> verifySignature
    verifySignature --> decryptBody
    decryptBody --> parseMessage
    parseMessage --> extractFrame
```

Each encrypted message follows this structure:
1. A SecureMessage containing HeaderAndBody and signature
2. HeaderAndBody containing the IV and encrypted payload
3. The encrypted payload contains a DeviceToDeviceMessage
4. The DeviceToDeviceMessage contains a sequence number and an OfflineFrame

Sources: [PROTOCOL.md:147-156]()

## Payload Transfer

The payload transfer layer handles the actual file data transmission:

```mermaid
graph TD
    subgraph "Payload Structure"
        payloadFrame["PayloadTransferFrame"]
        header["Header (ID, Type, Size)"]
        chunk["Chunk"]
        offset["Offset"]
        flags["Flags (LAST_CHUNK)"]
        body["Body (Data)"]
    end
    
    payloadFrame --> header
    payloadFrame --> chunk
    chunk --> offset
    chunk --> flags
    chunk --> body
```

Key components of the payload transfer:
- **Payload ID**: Identifies the specific transfer within the connection
- **Payload Type**: Either BYTES (for protocol messages) or FILE (for actual files)
- **Chunk Offset**: Position of the chunk within the overall payload
- **Flags**: Indicates if this is the last chunk of the payload
- **Body**: The actual data being transferred

Sources: [PROTOCOL.md:158-174]()

## Transfer Metadata and User Consent

Before transferring files, the protocol exchanges metadata and requires user consent:

1. The sender sends an "Introduction" frame containing file metadata (names, sizes, types)
2. The receiver displays this information to the user and requests approval
3. The user accepts or rejects the transfer
4. The receiver sends a response frame (ACCEPT or REJECT)
5. If accepted, file transfer begins; if rejected, the connection is terminated

```mermaid
classDiagram
    class TransferMetadata {
        +files: [FileMetadata]
        +id: String
        +pinCode: String?
        +textDescription: String?
    }
    
    class FileMetadata {
        +name: String
        +size: Int64
        +mimeType: String
    }
    
    class RemoteDeviceInfo {
        +name: String
        +type: DeviceType
        +id: String?
    }
    
    TransferMetadata "1" *-- "*" FileMetadata : contains
    RemoteDeviceInfo -- TransferMetadata : associated with
```

Sources: [NearbyConnectionManager.swift:12-82](), [PROTOCOL.md:182-198]()

## Connection Management Implementation

The central component managing Nearby Share connections in NearDrop is the `NearbyConnectionManager`:

```mermaid
classDiagram
    class NearbyConnectionManager {
        -tcpListener: NWListener
        -endpointID: [UInt8]
        -mdnsService: NetService?
        -activeConnections: [String:InboundNearbyConnection]
        -foundServices: [String:FoundServiceInfo]
        +becomeVisible()
        +startDeviceDiscovery()
        +stopDeviceDiscovery()
        +startOutgoingTransfer()
        +submitUserConsent()
    }
    
    class InboundNearbyConnection {
        -connection: NWConnection
        -id: String
        -delegate: InboundNearbyConnectionDelegate?
        +submitUserConsent(accepted: Bool)
    }
    
    class OutboundNearbyConnection {
        -connection: NWConnection
        -id: String
        -urlsToSend: [URL]
        -delegate: OutboundNearbyConnectionDelegate?
        +start()
        +cancel()
    }
    
    NearbyConnectionManager "1" *-- "*" InboundNearbyConnection : manages
    NearbyConnectionManager "1" *-- "*" OutboundNearbyConnection : creates
```

The `NearbyConnectionManager` serves as the central coordinator:
- Manages both inbound (receiving) and outbound (sending) connections
- Handles device discovery through mDNS
- Processes user consent for incoming transfers
- Tracks transfer progress and completion

Sources: [NearbyConnectionManager.swift:151-387]()

## Protocol Limitations and Considerations

There are several practical considerations for using the Nearby Share protocol:

1. **Keep-alive Messages**: The protocol requires periodic keep-alive messages every 10 seconds to maintain the connection
2. **Multiple Mediums**: While the full protocol supports multiple communication mediums (Bluetooth, WiFi Direct, etc.), NearDrop implements only the WiFi LAN variant
3. **Authentication Model**: The protocol uses a PIN code verification system for security, displayed to both sender and receiver
4. **Visibility Control**: Google's implementation uses BLE advertising for visibility control, which isn't possible on macOS due to API limitations

Sources: [PROTOCOL.md:201-210]()

## Nearby Share Protocol Interfaces

The protocol implementation exposes these primary interfaces for application interaction:

| Interface | Purpose | Key Methods |
|-----------|---------|-------------|
| `MainAppDelegate` | Handles interactions for the receiving app | `obtainUserConsent()`, `incomingTransferDidFinish()` |
| `ShareExtensionDelegate` | Handles interactions for the sending extension | `addDevice()`, `transferProgress()`, `transferFinished()` |
| `NearbyConnectionManager` | Central management of all connections | `becomeVisible()`, `startDeviceDiscovery()`, `startOutgoingTransfer()` |

Sources: [NearbyConnectionManager.swift:136-149]()

---


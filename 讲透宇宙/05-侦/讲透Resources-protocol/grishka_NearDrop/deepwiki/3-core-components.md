<!-- source: DeepWiki mcp.deepwiki.com · repo grishka/NearDrop · page 3 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NearDrop.xcodeproj/project.pbxproj](NearDrop.xcodeproj/project.pbxproj)
- [NearbyShare/NearbyConnectionManager.swift](NearbyShare/NearbyConnectionManager.swift)

</details>



This document provides a technical overview of the primary software components that form the foundation of NearDrop. It covers the core classes and interfaces that implement the Nearby Share protocol and enable file sharing between devices. For information about the high-level architecture, see [Architecture](#1.1), and for details on specific protocol implementation, see [Nearby Share Protocol](#2).

## Core Component Architecture

The core components of NearDrop consist of a central connection manager that coordinates device discovery and transfers, an abstract connection base class, and specialized connection classes for inbound and outbound transfers.

```mermaid
classDiagram
    class "NearbyConnectionManager" {
        +shared: NearbyConnectionManager
        +becomeVisible()
        +startDeviceDiscovery()
        +stopDeviceDiscovery()
        +startOutgoingTransfer()
        +submitUserConsent()
    }
    
    class "NearbyConnection" {
        <<abstract>>
        #connection: NWConnection
        #encryptionDone: bool
        +start()
        +processReceivedFrame()
        +isServer()
    }
    
    class "InboundNearbyConnection" {
        -currentState: State
        +submitUserConsent()
        -processUkey2ClientInit()
        -processFileChunk()
    }
    
    class "OutboundNearbyConnection" {
        -currentState: State
        -urlsToSend: [URL]
        +cancel()
        -sendConnectionRequest()
        -sendUkey2ClientInit()
    }
    
    class "RemoteDeviceInfo" {
        +name: String
        +type: DeviceType
        +id: String
    }
    
    "NearbyConnectionManager" "1" *-- "*" "RemoteDeviceInfo" : discovers
    "NearbyConnectionManager" "1" *-- "*" "InboundNearbyConnection" : manages
    "NearbyConnectionManager" "1" *-- "*" "OutboundNearbyConnection" : creates
    
    "NearbyConnection" <|-- "InboundNearbyConnection" : extends
    "NearbyConnection" <|-- "OutboundNearbyConnection" : extends
```

Sources: [NearbyShare/NearbyConnectionManager.swift:151-388](), [NearbyShare/NearbyConnection.swift](), [NearbyShare/InboundNearbyConnection.swift](), [NearbyShare/OutboundNearbyConnection.swift]()

## NearbyConnectionManager

The `NearbyConnectionManager` is the central singleton that coordinates all connection-related activities in the system. It implements service advertisement, device discovery, and transfer coordination.

### Responsibilities

- Advertising device availability via mDNS
- Discovering nearby devices
- Managing inbound connections
- Initiating outbound connections
- Coordinating user consent for transfers
- Notifying delegates of connection events

```mermaid
flowchart TD
    subgraph "NearbyConnectionManager"
        direction TB
        A["becomeVisible()"] --> B["startTCPListener()"]
        B --> C["initMDNS()"]
        D["startDeviceDiscovery()"] --> E["NWBrowser.start()"]
        F["startOutgoingTransfer()"] --> G["create OutboundNearbyConnection"]
        H["submitUserConsent()"] --> I["conn.submitUserConsent()"]
    end
    
    subgraph "Discovery System"
        E --> J["maybeAddFoundDevice()"]
        J --> K["create RemoteDeviceInfo"]
        K --> L["notify ShareExtensionDelegates"]
    end
    
    subgraph "Inbound System"
        C --> M["Listen for connections"]
        M --> N["create InboundNearbyConnection"]
        N --> O["obtainUserConsent()"]
        O --> P["Show notification to user"]
    end
    
    subgraph "Outbound System"
        G --> Q["connection.start()"]
        Q --> R["UKEY2 exchange"]
        R --> S["Send files"]
        S --> T["Report transfer progress"]
    end
```

Sources: [NearbyShare/NearbyConnectionManager.swift:151-388]()

### Key Data Structures

The connection manager defines several important data structures:

```mermaid
classDiagram
    class "RemoteDeviceInfo" {
        +name: String
        +type: DeviceType
        +id: String
    }
    
    class "DeviceType" {
        <<enum>>
        unknown = 0
        phone = 1
        tablet = 2
        computer = 3
    }
    
    class "TransferMetadata" {
        +files: [FileMetadata]
        +id: String
        +pinCode: String?
        +textDescription: String?
    }
    
    class "FileMetadata" {
        +name: String
        +size: Int64
        +mimeType: String
    }
    
    "RemoteDeviceInfo" --> "DeviceType" : has
    "TransferMetadata" --> "FileMetadata" : contains
```

Sources: [NearbyShare/NearbyConnectionManager.swift:12-82]()

### Delegate Protocols

The manager works with two main delegate protocols:

1. `MainAppDelegate` - For the main application to handle incoming transfers
2. `ShareExtensionDelegate` - For the share extension to handle outgoing transfers

| Protocol | Method | Purpose |
|----------|--------|---------|
| `MainAppDelegate` | `obtainUserConsent(for:from:)` | Request user permission for incoming transfer |
| `MainAppDelegate` | `incomingTransfer(id:didFinishWith:)` | Notify when a transfer completes |
| `ShareExtensionDelegate` | `addDevice(device:)` | Notify when a device is discovered |
| `ShareExtensionDelegate` | `removeDevice(id:)` | Notify when a device disappears |
| `ShareExtensionDelegate` | `connectionWasEstablished(pinCode:)` | Connection established with pin code |
| `ShareExtensionDelegate` | `transferAccepted()` | Remote device accepted transfer |
| `ShareExtensionDelegate` | `transferProgress(progress:)` | Update on transfer progress |
| `ShareExtensionDelegate` | `transferFinished()` | Transfer completed successfully |

Sources: [NearbyShare/NearbyConnectionManager.swift:136-149]()

## Connection System

The connection system is built around the abstract `NearbyConnection` class, which provides common functionality for both inbound and outbound connections.

### Connection Lifecycle

```mermaid
stateDiagram-v2
    [*] --> "CREATED"
    "CREATED" --> "CONNECTING": start()
    "CONNECTING" --> "KEY_EXCHANGE": connection established
    "KEY_EXCHANGE" --> "AUTHENTICATED": UKEY2 exchange complete
    "AUTHENTICATED" --> "INTRODUCTION": secure channel established
    "INTRODUCTION" --> "DATA_TRANSFER": metadata exchanged
    "DATA_TRANSFER" --> "COMPLETED": all data transferred
    "DATA_TRANSFER" --> "ERROR": transfer failed
    "COMPLETED" --> [*]
    "ERROR" --> [*]
```

Sources: [NearbyShare/NearbyConnection.swift](), [NearbyShare/InboundNearbyConnection.swift](), [NearbyShare/OutboundNearbyConnection.swift]()

### NearbyConnection Base Class

The abstract `NearbyConnection` class provides:

- Network connection setup and management
- Frame parsing and serialization
- Secure channel establishment using UKEY2
- Common error handling

Sources: [NearbyShare/NearbyConnection.swift]()

## Inbound Connections

The `InboundNearbyConnection` class handles incoming file transfers from other devices.

### Inbound Transfer Flow

```mermaid
sequenceDiagram
    participant "Sender" as S
    participant "InboundNearbyConnection" as I
    participant "NearbyConnectionManager" as N
    participant "MainAppDelegate" as D
    participant "User" as U
    
    S->>I: TCP Connection
    S->>I: Connection Request
    S->>I: UKEY2 ClientInit
    I->>S: UKEY2 ServerInit
    S->>I: UKEY2 ClientFinish
    Note over S,I: Secure Channel Established
    S->>I: Introduction (File Metadata)
    I->>N: obtainUserConsent()
    N->>D: obtainUserConsent()
    D->>U: Show notification
    U->>D: Accept/Reject
    D->>N: submitUserConsent()
    N->>I: submitUserConsent()
    
    alt User Accepts
        I->>S: Accept Response
        loop For each chunk
            S->>I: File Data Chunk
            I->>I: Write to filesystem
        end
        S->>I: End of Transfer
        I->>N: connectionWasTerminated()
        N->>D: incomingTransfer(id:didFinishWith:)
    else User Rejects
        I->>S: Reject Response
        I->>N: connectionWasTerminated()
        N->>D: incomingTransfer(id:didFinishWith:)
    end
```

Sources: [NearbyShare/InboundNearbyConnection.swift](), [NearbyShare/NearbyConnectionManager.swift:220-234]()

## Outbound Connections

The `OutboundNearbyConnection` class handles sending files to other devices.

### Outbound Transfer Flow

```mermaid
sequenceDiagram
    participant "ShareExtensionDelegate" as D
    participant "NearbyConnectionManager" as N
    participant "OutboundNearbyConnection" as O
    participant "Receiver" as R
    
    D->>N: startOutgoingTransfer(deviceID:delegate:urls:)
    N->>O: create and start
    O->>R: TCP Connection
    O->>R: Connection Request
    O->>R: UKEY2 ClientInit
    R->>O: UKEY2 ServerInit
    O->>R: UKEY2 ClientFinish
    Note over O,R: Secure Channel Established
    O->>N: outboundConnectionWasEstablished()
    N->>D: connectionWasEstablished(pinCode:)
    O->>R: Introduction (File Metadata)
    R->>O: Accept Response
    O->>N: outboundConnectionTransferAccepted()
    N->>D: transferAccepted()
    
    loop For each file
        loop For each chunk
            O->>R: File Data Chunk
            O->>N: outboundConnection(transferProgress:)
            N->>D: transferProgress(progress:)
        end
    end
    
    O->>R: End of Transfer
    O->>N: outboundConnectionTransferFinished()
    N->>D: transferFinished()
```

Sources: [NearbyShare/OutboundNearbyConnection.swift](), [NearbyShare/NearbyConnectionManager.swift:340-387]()

## Error Handling

The core components include a comprehensive error handling system through the `NearbyError` enum:

| Error Type | Description |
|------------|-------------|
| `protocolError` | Issues with the Nearby Share protocol format |
| `requiredFieldMissing` | Missing required data in protocol messages |
| `ukey2` | Errors during UKEY2 key exchange |
| `inputOutput` | File system or network I/O errors |
| `canceled` | Transfer canceled with specific reason |

Cancellation reasons include:
- User rejection
- User cancellation
- Insufficient disk space
- Unsupported file type
- Connection timeout

Sources: [NearbyShare/NearbyConnectionManager.swift:52-62]()

## Integration with System Frameworks

The core components are built on top of several key system frameworks:

- **Network.framework** - Used for TCP connections and service discovery
- **SwiftProtobuf** - For serializing and deserializing protocol messages
- **SwiftECC** - For cryptographic operations in the secure channel
- **Foundation** - For file operations and URL handling

Sources: [NearDrop.xcodeproj/project.pbxproj:234-238]()

## Component Initialization Flow

The initialization of the core components follows this sequence:

1. `NearbyConnectionManager` singleton is created at app startup
2. TCP listener is started when `becomeVisible()` is called
3. mDNS service is published when TCP listener is ready
4. Device discovery begins when `startDeviceDiscovery()` is called
5. Inbound connections are created as TCP connections are received
6. Outbound connections are created when `startOutgoingTransfer()` is called

Sources: [NearbyShare/NearbyConnectionManager.swift:167-190]()

---


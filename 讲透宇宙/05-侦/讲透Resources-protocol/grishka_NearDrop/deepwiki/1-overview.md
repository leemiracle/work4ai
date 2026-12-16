<!-- source: DeepWiki mcp.deepwiki.com · repo grishka/NearDrop · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NearDrop.xcodeproj/project.pbxproj](NearDrop.xcodeproj/project.pbxproj)
- [NearDrop.xcodeproj/xcshareddata/xcschemes/ShareExtension.xcscheme](NearDrop.xcodeproj/xcshareddata/xcschemes/ShareExtension.xcscheme)
- [NearDrop/AppDelegate.swift](NearDrop/AppDelegate.swift)
- [NearbyShare/Data+Extensions.swift](NearbyShare/Data+Extensions.swift)
- [NearbyShare/GenerateProtobuf.sh](NearbyShare/GenerateProtobuf.sh)
- [PROTOCOL.md](PROTOCOL.md)

</details>



NearDrop is a macOS implementation of Google's Nearby Share protocol, enabling seamless file sharing between macOS and Android devices. This document provides a high-level understanding of the NearDrop system, its components, and how they work together to enable cross-platform file transfer.

For detailed information about the protocol implementation, see [Nearby Share Protocol](#2). For specific component documentation, refer to [Core Components](#3).

## Purpose

NearDrop serves two primary functions:

1. **Receive files from Android devices** - The main application runs as a menu bar utility that makes your Mac visible to nearby Android devices for file transfer.

2. **Send files to Android devices** - The share extension integrates with macOS share sheets, allowing you to send files directly from Finder or other applications.

Both functions utilize the same underlying protocol and library to ensure compatibility with Google's Nearby Share implementation.

Sources: [NearDrop/AppDelegate.swift:1-45](), [PROTOCOL.md:1-15]()

## System Architecture

```mermaid
graph TD
    subgraph "User Interaction"
        User1["User receiving files"]
        User2["User sending files"]
    end
    
    subgraph "Application Components"
        MenuBar["Menu Bar App<br>(NearDrop.app)"]
        ShareExt["Share Extension<br>(ShareExtension.appex)"]
    end
    
    subgraph "Core Library"
        NearbyShareLib["NearbyShare<br>(libNearbyShare.dylib)"]
    end
    
    subgraph "Protocol Implementation"
        Discovery["Device Discovery<br>(MDNS)"]
        Security["UKEY2 Key Exchange"]
        Transfer["Secure File Transfer"]
    end
    
    subgraph "External Dependencies"
        SwiftProto["SwiftProtobuf"]
        SwiftECC["SwiftECC"]
    end
    
    User1 -->|"Uses"| MenuBar
    User2 -->|"Uses system share sheet"| ShareExt
    
    MenuBar -->|"Embeds"| NearbyShareLib
    ShareExt -->|"Embeds"| NearbyShareLib
    
    NearbyShareLib -->|"Implements"| Discovery
    NearbyShareLib -->|"Implements"| Security
    NearbyShareLib -->|"Implements"| Transfer
    
    NearbyShareLib -->|"Depends on"| SwiftProto
    NearbyShareLib -->|"Depends on"| SwiftECC
```

NearDrop is organized into distinct components that work together to provide a complete implementation of the Nearby Share protocol. The application uses a layered architecture with clear separation of concerns between the user interface, core library, and protocol implementation.

Sources: [NearDrop.xcodeproj/project.pbxproj:241-332]()

## Core Components and Data Flow

```mermaid
classDiagram
    class NearbyConnectionManager {
        +shared: NearbyConnectionManager
        +becomeVisible()
        +startDeviceDiscovery()
        +stopDeviceDiscovery()
        +startOutgoingTransfer()
        +submitUserConsent()
    }
    
    class NearbyConnection {
        <<abstract>>
        #connection: NWConnection
        #encryptionDone: bool
        +start()
        +processReceivedFrame()
    }
    
    class InboundNearbyConnection {
        -currentState: State
        +submitUserConsent()
    }
    
    class OutboundNearbyConnection {
        -currentState: State
        -urlsToSend: [URL]
        +cancel()
    }
    
    class AppDelegate {
        -statusItem: NSStatusItem
        -activeIncomingTransfers: [String:TransferInfo]
        +obtainUserConsent()
        +incomingTransferDidFinish()
    }
    
    class ShareViewController {
        -deviceTableView: NSTableView
        -progressIndicator: NSProgressIndicator
        +selectDevice()
        +beginSendingFiles()
    }
    
    NearbyConnectionManager "1" *-- "*" InboundNearbyConnection : manages
    NearbyConnectionManager "1" *-- "*" OutboundNearbyConnection : creates
    NearbyConnection <|-- InboundNearbyConnection : extends
    NearbyConnection <|-- OutboundNearbyConnection : extends
    AppDelegate --> NearbyConnectionManager : uses
    ShareViewController --> NearbyConnectionManager : uses
```

The diagram above shows the key classes in NearDrop and their relationships. The `NearbyConnectionManager` is the central component coordinating all network communication and transfers.

Sources: [NearbyShare/NearbyConnectionManager.swift](), [NearbyShare/NearbyConnection.swift](), [NearbyShare/InboundNearbyConnection.swift](), [NearbyShare/OutboundNearbyConnection.swift](), [NearDrop/AppDelegate.swift:13-46]()

## File Transfer Protocol Flow

```mermaid
sequenceDiagram
    participant Android as "Android Device"
    participant NearDrop as "NearDrop"
    participant User as "macOS User"
    
    Android->>NearDrop: Discovers via MDNS
    Android->>NearDrop: Establishes TCP connection
    
    Note over Android,NearDrop: UKEY2 Key Exchange
    Android->>NearDrop: UKEY2 ClientInit
    NearDrop->>Android: UKEY2 ServerInit
    Android->>NearDrop: UKEY2 ClientFinish
    
    Note over Android,NearDrop: Secure Channel Established
    
    Android->>NearDrop: Paired key encryption
    NearDrop->>Android: Paired key result
    
    Android->>NearDrop: Introduction (file metadata)
    
    NearDrop->>User: Shows notification with PIN code
    User->>NearDrop: Accepts or declines transfer
    
    alt User Accepts
        NearDrop->>Android: Accept Response
        
        loop For each file
            Android->>NearDrop: Encrypted file chunks
            NearDrop->>NearDrop: Writes to destination
        end
        
    else User Declines
        NearDrop->>Android: Decline Response
    end
    
    Note over Android,NearDrop: Connection closed
```

The above sequence diagram illustrates the protocol flow when receiving files from an Android device. The process begins with device discovery via MDNS, followed by a secure key exchange using UKEY2, and then the actual file transfer after user consent.

Sources: [PROTOCOL.md:57-81](), [PROTOCOL.md:100-148]()

## Components in Detail

### Main Application

The main NearDrop application runs as a menu bar utility that:

1. Advertises its presence via MDNS to nearby Android devices
2. Processes incoming file transfer requests
3. Displays notifications for incoming transfers
4. Handles user consent (accept/decline)
5. Manages the reception and storage of received files

The menu bar interface provides simple controls for visibility settings and displays the device name.

Sources: [NearDrop/AppDelegate.swift:14-45]()

### Share Extension

The Share Extension integrates with the macOS system share sheet, allowing users to:

1. Share files directly from Finder or other applications
2. Select nearby Android devices as share targets
3. Monitor transfer progress
4. Cancel in-progress transfers if needed

The extension uses the same core protocol library as the main application.

Sources: [NearDrop.xcodeproj/project.pbxproj:251-266]()

### NearbyShare Library

The core functionality is implemented in a dynamic library (`libNearbyShare.dylib`) that encapsulates:

1. Device discovery and presence advertising via MDNS
2. Secure connection establishment with UKEY2 key exchange
3. Encrypted file transfer protocols
4. Serialization and deserialization of protocol messages using Protocol Buffers

This modular design allows both the main app and share extension to use the same protocol implementation.

Sources: [NearDrop.xcodeproj/project.pbxproj:319-330]()

## Security Model

NearDrop implements the same security model as Google's Nearby Share, featuring:

1. **End-to-end encryption** using UKEY2 key exchange protocol
2. **PIN code verification** to prevent man-in-the-middle attacks
3. **User consent** requirement for all file transfers
4. **Secure storage** of received files

The implementation follows the security practices outlined in the Nearby Share protocol, ensuring compatibility and security when communicating with Android devices.

Sources: [PROTOCOL.md:100-153]()

## Project Structure

NearDrop is organized as an Xcode project with three main targets:

| Target | Type | Purpose |
|--------|------|---------|
| NearDrop | Application | Main menu bar app for receiving files |
| ShareExtension | App Extension | System share sheet integration for sending files |
| NearbyShare | Dynamic Library | Core protocol implementation shared by both |

The project also includes comprehensive internationalization support with over 15 languages.

Sources: [NearDrop.xcodeproj/project.pbxproj:344-409](), [NearDrop.xcodeproj/project.pbxproj:430-454]()

For more detailed information about the project structure and dependencies, see [Project Structure and Dependencies](#1.2).

---


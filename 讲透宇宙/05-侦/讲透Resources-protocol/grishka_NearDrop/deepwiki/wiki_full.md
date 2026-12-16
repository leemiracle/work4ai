# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NearDrop.xcodeproj/project.pbxproj](NearDrop.xcodeproj/project.pbxproj)
- [NearDrop/AppDelegate.swift](NearDrop/AppDelegate.swift)
- [NearbyShare/NearbyConnectionManager.swift](NearbyShare/NearbyConnectionManager.swift)

</details>



This document describes the high-level architecture of NearDrop, explaining how the main components are organized and interact with each other. It covers the application structure, core library components, and their integration. For details about specific protocol implementations, see [Nearby Share Protocol](#2).

## System Overview

NearDrop is structured as a macOS application that implements Google's Nearby Share protocol, enabling file sharing between macOS and other platforms (primarily Android devices). The system is composed of three main components: the main application, a share extension, and a core library that implements the Nearby Share protocol.

```mermaid
graph TD
    subgraph "Application Components"
        App["Main Application (NearDrop)"]
        ShareExt["Share Extension"]
    end
    
    subgraph "Core Library"
        NearbyLib["NearbyShare Library"]
    end
    
    subgraph "Protocol Implementation"
        Discovery["Device Discovery (MDNS)"]
        Security["Secure Connection (UKEY2)"]
        Transfer["File Transfer Protocol"]
    end
    
    App -->|"Embeds and uses"| NearbyLib
    ShareExt -->|"Embeds and uses"| NearbyLib
    
    NearbyLib -->|"Implements"| Discovery
    NearbyLib -->|"Implements"| Security
    NearbyLib -->|"Implements"| Transfer
```

Sources: [NearDrop.xcodeproj/project.pbxproj:241-331](), [NearbyShare/NearbyConnectionManager.swift:1-7]()

## Project Structure

NearDrop consists of three main targets in the Xcode project:

1. **NearDrop** - Main application that runs in the background and appears as a status item in the menu bar
2. **ShareExtension** - System share extension that allows sending files from other applications
3. **NearbyShare** - Dynamic library (dylib) that contains the core protocol implementation

The project structure is reflected in the folder organization:

```mermaid
flowchart TD
    Root["Root Project"]
    NearDrop["NearDrop/
    Main Application"]
    ShareExt["ShareExtension/
    System Share Extension"]
    NearbyShareLib["NearbyShare/
    Core Library"]
    Protobuf["NearbyShare/Protobuf/
    Protocol Definitions"]
    
    Root --> NearDrop
    Root --> ShareExt
    Root --> NearbyShareLib
    NearbyShareLib --> Protobuf
```

Sources: [NearDrop.xcodeproj/project.pbxproj:241-331]()

## Architecture Components and Data Flow

### Core Architecture

The system is built around a central connection manager that coordinates both inbound (receiving) and outbound (sending) file transfers.

```mermaid
classDiagram
    class NearbyConnectionManager {
        +shared: NearbyConnectionManager
        -tcpListener: NWListener
        -mdnsService: NetService
        -activeConnections: [String:InboundNearbyConnection]
        -outgoingTransfers: [String:OutgoingTransferInfo]
        +mainAppDelegate: MainAppDelegate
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
        -delegate: InboundNearbyConnectionDelegate
        -currentState: State
        +submitUserConsent()
    }
    
    class OutboundNearbyConnection {
        -delegate: OutboundNearbyConnectionDelegate
        -urlsToSend: [URL]
        -currentState: State
        +cancel()
    }
    
    class AppDelegate {
        -statusItem: NSStatusItem
        -activeIncomingTransfers: [String:TransferInfo]
        +obtainUserConsent()
        +incomingTransfer()
    }
    
    class ShareViewController {
        -delegate: ShareExtensionDelegate
        +viewDidLoad()
        +selectDevice()
        +cancelTransfer()
    }
    
    NearbyConnectionManager "1" --* "*" InboundNearbyConnection : manages
    NearbyConnectionManager "1" --* "*" OutboundNearbyConnection : creates
    NearbyConnection <|-- InboundNearbyConnection : extends
    NearbyConnection <|-- OutboundNearbyConnection : extends
    AppDelegate ..|> "implements" MainAppDelegate : implements
    ShareViewController ..|> "implements" ShareExtensionDelegate : implements
    NearbyConnectionManager --o AppDelegate : references
    NearbyConnectionManager --o ShareViewController : references
```

Sources: [NearbyShare/NearbyConnectionManager.swift:151-388](), [NearDrop/AppDelegate.swift:13-134]()

### Connection Manager

The `NearbyConnectionManager` is the central component that coordinates all aspects of device discovery and file transfers. It is implemented as a singleton accessible via `NearbyConnectionManager.shared`.

Key responsibilities:
- Managing TCP listening for incoming connections
- Publishing the MDNS service for discovery
- Discovering other devices via MDNS
- Creating and managing connections (both inbound and outbound)
- Delegating user consent requests to the main application
- Providing transfer status updates to the share extension

```mermaid
sequenceDiagram
    participant App as "AppDelegate"
    participant Manager as "NearbyConnectionManager"
    participant MDNS as "MDNS Service"
    participant Inbound as "InboundNearbyConnection"
    participant Remote as "Remote Device"

    App->>Manager: applicationDidFinishLaunching
    Manager->>Manager: becomeVisible()
    Manager->>Manager: startTCPListener()
    Manager->>MDNS: initMDNS()
    Remote->>MDNS: Discovers service
    Remote->>Manager: Connects to TCP port
    Manager->>Inbound: Creates connection
    Inbound->>Remote: Begin protocol handshake
    Inbound->>Manager: Request user consent
    Manager->>App: obtainUserConsent()
    App->>App: Display notification
    App->>Manager: submitUserConsent()
    Manager->>Inbound: submitUserConsent()
    Inbound->>Remote: Accept/decline transfer
    alt Transfer accepted
        Remote->>Inbound: Send file data
        Inbound->>Inbound: Write to destination
        Inbound->>Manager: Transfer complete
        Manager->>App: incomingTransfer(didFinishWith: nil)
    else Transfer declined or error
        Inbound->>Manager: Transfer failed
        Manager->>App: incomingTransfer(didFinishWith: error)
    end
```

Sources: [NearbyShare/NearbyConnectionManager.swift:151-221](), [NearbyShare/NearbyConnectionManager.swift:220-239]()

### Connection System

The connection system is built on Swift's Network framework (`NWConnection`), with a base abstract class `NearbyConnection` that provides common functionality for both inbound and outbound connections.

```mermaid
graph TD
    subgraph "Connection Architecture"
        NWConnection["NWConnection
        (System Framework)"]
        
        NearbyConnection["NearbyConnection
        (Abstract Base Class)"]
        
        InboundConnection["InboundNearbyConnection
        (Receives Files)"]
        
        OutboundConnection["OutboundNearbyConnection
        (Sends Files)"]
    end
    
    NearbyConnection -->|"Wraps"| NWConnection
    InboundConnection -->|"Extends"| NearbyConnection
    OutboundConnection -->|"Extends"| NearbyConnection
    
    subgraph "Connection States"
        IdleState["Idle"]
        HandshakeState["UKEY2 Handshake"]
        AuthState["Authentication"]
        IntroductionState["Introduction (File Metadata)"]
        TransferState["File Transfer"]
        CompletedState["Completed"]
    end
    
    InboundConnection -.->|"Progresses through"| IdleState
    OutboundConnection -.->|"Progresses through"| IdleState
    IdleState -->|"Start"| HandshakeState
    HandshakeState -->|"Secure channel established"| AuthState
    AuthState -->|"Authentication complete"| IntroductionState
    IntroductionState -->|"User accepts"| TransferState
    TransferState -->|"All data sent/received"| CompletedState
```

Sources: [NearbyShare/NearbyConnectionManager.swift:135-150]()

## Main Application Component

The main application is designed to run as a menu bar app with no visible windows. It provides:
- A status item in the menu bar
- System notifications for incoming transfer requests
- User consent handling through notification actions

The `AppDelegate` class serves as the entry point and implements the `MainAppDelegate` protocol, which allows it to receive callbacks from the `NearbyConnectionManager`.

```mermaid
flowchart TD
    AppDelegate["AppDelegate
    (Main App Entry Point)"]
    NSApp["NSApplication"]
    StatusItem["NSStatusItem
    (Menu Bar Icon)"]
    NotificationCenter["UNUserNotificationCenter
    (System Notifications)"]
    ConnectionManager["NearbyConnectionManager
    (Shared Instance)"]
    
    NSApp -->|"Launches"| AppDelegate
    AppDelegate -->|"Creates"| StatusItem
    AppDelegate -->|"Configures"| NotificationCenter
    AppDelegate -->|"Sets as delegate"| ConnectionManager
    ConnectionManager -->|"Calls methods on"| AppDelegate
    NotificationCenter -->|"User notification responses"| AppDelegate
    AppDelegate -->|"Passes user consent to"| ConnectionManager
```

Sources: [NearDrop/AppDelegate.swift:12-58](), [NearDrop/AppDelegate.swift:74-107]()

## Share Extension Component

The share extension allows users to send files directly from other applications using the system share sheet. It:
- Displays a list of available nearby devices
- Shows transfer progress
- Manages the outbound transfer process

The `ShareViewController` implements the `ShareExtensionDelegate` protocol to receive updates from the `NearbyConnectionManager`.

```mermaid
flowchart TD
    ShareExt["ShareViewController
    (Extension Entry Point)"]
    SystemShareSheet["System Share Sheet"]
    DeviceList["Device List View"]
    ProgressView["Transfer Progress View"]
    ConnectionManager["NearbyConnectionManager
    (Shared Instance)"]
    
    SystemShareSheet -->|"Activates"| ShareExt
    ShareExt -->|"Displays"| DeviceList
    ShareExt -->|"Shows when transferring"| ProgressView
    ShareExt -->|"Sets as delegate"| ConnectionManager
    ShareExt -->|"Initiates transfer"| ConnectionManager
    ConnectionManager -->|"Device discovery updates"| ShareExt
    ConnectionManager -->|"Transfer progress updates"| ShareExt
```

Sources: [NearDrop.xcodeproj/project.pbxproj:241-266]()

## Communication Between Components

The system uses a delegate pattern to facilitate communication between the components:

| Delegate Protocol | Implemented By | Used By | Purpose |
|---|---|---|---|
| `MainAppDelegate` | `AppDelegate` | `NearbyConnectionManager` | Handles user consent and transfer completion for the main app |
| `ShareExtensionDelegate` | `ShareViewController` | `NearbyConnectionManager` | Provides device discovery and transfer status updates to the share extension |
| `InboundNearbyConnectionDelegate` | `NearbyConnectionManager` | `InboundNearbyConnection` | Reports status of incoming connections |
| `OutboundNearbyConnectionDelegate` | `NearbyConnectionManager` | `OutboundNearbyConnection` | Reports status of outgoing connections |

Sources: [NearbyShare/NearbyConnectionManager.swift:136-149](), [NearDrop/AppDelegate.swift:13-14]()

## Dependency Management

NearDrop has two primary external dependencies:

1. **SwiftProtobuf** - Used for protocol buffer serialization/deserialization
2. **SwiftECC** - Used for cryptographic operations in the secure channel

These dependencies are embedded in the `NearbyShare` library, which is then linked to both the main app and share extension.

```mermaid
graph TD
    subgraph "External Dependencies"
        SwiftProtobuf["SwiftProtobuf"]
        SwiftECC["SwiftECC"]
    end
    
    subgraph "Project Components"
        NearbyShare["NearbyShare Library"]
        NearDrop["Main Application"]
        ShareExtension["Share Extension"]
    end
    
    SwiftProtobuf -->|"Used by"| NearbyShare
    SwiftECC -->|"Used by"| NearbyShare
    
    NearbyShare -->|"Embedded in"| NearDrop
    NearbyShare -->|"Embedded in"| ShareExtension
```

Sources: [NearDrop.xcodeproj/project.pbxproj:979-995]()

## Conclusion

NearDrop's architecture follows a clear separation of concerns, with a central core library implementing the protocol details, a main application that handles receiving files, and a share extension for sending files. The system uses delegates extensively for communication between components, allowing each part to focus on its specific responsibilities.

The modular design allows the complex protocol implementation to be reused between the main app and share extension, while ensuring that each component can operate independently with its own user interface and lifecycle.

---

# Page: Project Structure and Dependencies

# Project Structure and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NearDrop.xcodeproj/project.pbxproj](NearDrop.xcodeproj/project.pbxproj)
- [NearDrop.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved](NearDrop.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved)

</details>



This page provides detailed information about the NearDrop project organization, its targets, directory structure, and external dependencies. For information about the high-level architecture of the application, please refer to [Architecture](#1.1).

## Project Overview

NearDrop is structured as an Xcode project with three main targets and uses Swift Package Manager for dependency management. The codebase is organized into distinct modules that separate the core functionality from the user interface components.

```mermaid
graph TD
    subgraph "NearDrop Project"
        MainApp["NearDrop.app"]
        ShareExt["ShareExtension.appex"]
        CoreLib["libNearbyShare.dylib"]
    end
    
    MainApp -->|embeds| CoreLib
    ShareExt -->|embeds| CoreLib
    
    subgraph "External Dependencies"
        SwiftProto["SwiftProtobuf"]
        SwiftECC["SwiftECC"]
        ASN1["ASN1 (indirect)"]
        BigInt["BigInt (indirect)"]
    end
    
    CoreLib -->|depends on| SwiftProto
    CoreLib -->|depends on| SwiftECC
    SwiftECC -->|depends on| ASN1
    SwiftECC -->|depends on| BigInt
```

Sources: [NearDrop.xcodeproj/project.pbxproj:364-408](), [NearDrop.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved:1-41]()

## Project Targets

NearDrop consists of three main targets that work together to provide the complete functionality:

| Target | Type | Purpose |
|--------|------|---------|
| NearDrop | Application | The main macOS application providing a status bar interface |
| ShareExtension | App Extension | Enables sharing files directly from other applications |
| NearbyShare | Dynamic Library | Contains the core protocol implementation and connection logic |

### NearDrop (Main Application)

The main application runs as a lightweight status bar utility that allows receiving files from Android devices through the Nearby Share protocol. It manages device discovery, user notifications, and handles incoming file transfers.

Sources: [NearDrop.xcodeproj/project.pbxproj:364-387](), [NearDrop.xcodeproj/project.pbxproj:290-304]()

### ShareExtension

The share extension integrates with macOS's native share menu, allowing files to be sent to Android devices directly from Finder or other applications. It provides a user interface for selecting destination devices and displaying transfer progress.

Sources: [NearDrop.xcodeproj/project.pbxproj:345-363](), [NearDrop.xcodeproj/project.pbxproj:251-267]()

### NearbyShare Library

This dynamic library contains the core implementation of the Nearby Share protocol. It handles device discovery, secure connection establishment, and the file transfer protocol. By separating this functionality into a library, it can be reused by both the main app and the share extension.

Sources: [NearDrop.xcodeproj/project.pbxproj:388-408](), [NearDrop.xcodeproj/project.pbxproj:319-330]()

## File Structure

The project's directory structure aligns with the target organization:

```mermaid
graph TD
    Root["NearDrop Repository"]
    
    Root --> NearDrop["NearDrop/
    Main application files"]
    
    Root --> ShareExt["ShareExtension/
    Share extension files"]
    
    Root --> NearbyShare["NearbyShare/
    Core library files"]
    
    NearDrop --> AppDelegate["AppDelegate.swift
    Main entry point"]
    
    NearDrop --> MainMenu["MainMenu.xib
    UI definition"]
    
    NearDrop --> LocalizationFiles["Localization files
    (.strings, .stringsdict)"]
    
    ShareExt --> ShareVC["ShareViewController.swift
    Extension entry point"]
    
    ShareExt --> DeviceList["DeviceListCell.swift
    DeviceListCell.xib
    Device selection UI"]
    
    ShareExt --> ShareLocalization["Localization files
    for extension"]
    
    NearbyShare --> Manager["NearbyConnectionManager.swift
    Connection coordinator"]
    
    NearbyShare --> ConnectionBase["NearbyConnection.swift
    Abstract connection class"]
    
    NearbyShare --> Inbound["InboundNearbyConnection.swift
    Receiving files"]
    
    NearbyShare --> Outbound["OutboundNearbyConnection.swift
    Sending files"]
    
    NearbyShare --> ProtoFiles["Protobuf/
    Protocol implementation files"]
    
    ProtoFiles --> Wire["wire_format.pb.swift"]
    ProtoFiles --> Device["device_to_device_messages.pb.swift"]
    ProtoFiles --> Ukey["ukey.pb.swift"]
    ProtoFiles --> SecureMsg["securemessage.pb.swift"]
```

Sources: [NearDrop.xcodeproj/project.pbxproj:268-331]()

### Key Files by Target

#### Main Application

- **AppDelegate.swift**: The entry point of the application that sets up the status bar item and initializes the core functionality
- **MainMenu.xib**: The UI definition for the status bar menu
- **NDNotificationCenterHackery.m/h**: Objective-C files for customized notification handling

Sources: [NearDrop.xcodeproj/project.pbxproj:290-304]()

#### Share Extension

- **ShareViewController.swift**: Controls the share extension UI and workflow
- **ShareViewController.xib**: UI layout for the share extension
- **DeviceListCell.swift/xib**: UI components for displaying nearby devices

Sources: [NearDrop.xcodeproj/project.pbxproj:251-267]()

#### NearbyShare Library

- **NearbyConnectionManager.swift**: Singleton class that manages device discovery and coordinates connections
- **NearbyConnection.swift**: Abstract base class defining common connection behavior
- **InboundNearbyConnection.swift**: Handles incoming file transfers
- **OutboundNearbyConnection.swift**: Manages outgoing file transfers
- **Data+Extensions.swift**: Extensions to the Data type for protocol-specific operations
- **Protobuf/*.pb.swift**: Generated Swift files from Protocol Buffer definitions

Sources: [NearDrop.xcodeproj/project.pbxproj:319-330]()

## External Dependencies

NearDrop relies on two primary external dependencies, both managed through Swift Package Manager:

```mermaid
flowchart TD
    subgraph "NearbyShare Library"
        CoreCode["Connection and transfer code"]
    end
    
    subgraph "Direct Dependencies"
        SwiftProtobuf["SwiftProtobuf
        Message serialization/deserialization"]
        
        SwiftECC["SwiftECC
        Elliptic curve cryptography"]
    end
    
    subgraph "Indirect Dependencies"
        ASN1["ASN1
        ASN.1 encoding/decoding"]
        
        BigInt["BigInt
        Large integer operations"]
    end
    
    CoreCode -->|"uses for protocol messages"| SwiftProtobuf
    CoreCode -->|"uses for key exchange"| SwiftECC
    
    SwiftECC -->|depends on| ASN1
    SwiftECC -->|depends on| BigInt
```

Sources: [NearDrop.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved:1-41](), [NearDrop.xcodeproj/project.pbxproj:979-1008]()

### SwiftProtobuf

**Purpose**: Provides Swift code for serializing and deserializing Protocol Buffer messages
**Version**: 1.21.0
**Repository**: https://github.com/apple/swift-protobuf.git

SwiftProtobuf is used to implement the Nearby Share protocol, which is defined using Protocol Buffers. The `.pb.swift` files in the Protobuf directory are generated from these definitions and used for communication with Android devices.

Sources: [NearDrop.xcodeproj/project.pbxproj:979-987](), [NearDrop.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved:21-29]()

### SwiftECC

**Purpose**: Implements elliptic curve cryptography algorithms
**Version**: 3.5.3
**Repository**: https://github.com/leif-ibsen/SwiftECC

SwiftECC is used for the UKEY2 key exchange protocol, which establishes secure connections between devices. This dependency enables the cryptographic operations required for the secure channel.

Sources: [NearDrop.xcodeproj/project.pbxproj:988-995](), [NearDrop.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved:30-38]()

## Build Configuration

NearDrop is configured to support macOS 10.15 and later, accommodating a wide range of macOS versions. The project includes comprehensive build phases for each target:

### Main Application Build Configuration

- **Minimum macOS Version**: 10.15 (Catalina)
- **Current Version**: 2.1.0 (Build 9)
- **Embedded Components**: ShareExtension.appex, libNearbyShare.dylib

Sources: [NearDrop.xcodeproj/project.pbxproj:843-905]()

### Share Extension Build Configuration

- **Minimum macOS Version**: 10.15 (Catalina)
- **Current Version**: 2.0.2 (Build 6)
- **Embedded Components**: libNearbyShare.dylib

Sources: [NearDrop.xcodeproj/project.pbxproj:676-727]()

### NearbyShare Library Build Configuration

- **Library Type**: Dynamic Library (.dylib)
- **Installation Name Base**: @executable_path/../Frameworks
- **Minimum macOS Version**: 10.15 (Catalina)

Sources: [NearDrop.xcodeproj/project.pbxproj:906-937]()

## Internationalization Support

The project includes comprehensive internationalization support with localization files for multiple languages. Both the main application and the share extension have their own sets of localization resources.

Supported languages include:
- English (Base)
- Russian (ru)
- Italian (it)
- German (de)
- Spanish (es)
- Thai (th)
- Portuguese (Brazil) (pt-BR)
- Portuguese (Portugal) (pt-PT)
- Hungarian (hu)
- Dutch (nl)
- Chinese (Simplified) (zh-Hans)
- Korean (ko)
- Japanese (ja)
- Ukrainian (uk)
- French (fr)
- Arabic (ar)
- Romanian (ro)

Sources: [NearDrop.xcodeproj/project.pbxproj:434-453](), [NearDrop.xcodeproj/project.pbxproj:557-672]()

## Library Integration Architecture

The following diagram illustrates how the dynamic library is integrated with both the main application and the share extension:

```mermaid
classDiagram
    class NearDrop {
        AppDelegate
        +StatusBarItem
        +NotificationHandling
    }
    
    class ShareExtension {
        ShareViewController
        +DeviceListCell
        +TransferProgressUI
    }
    
    class NearbyShareLib {
        <<dynamic library>>
        +NearbyConnectionManager
        +NearbyConnection
        +InboundNearbyConnection
        +OutboundNearbyConnection
    }
    
    class SwiftProtobuf {
        <<external library>>
    }
    
    class SwiftECC {
        <<external library>>
    }
    
    NearDrop ..> NearbyShareLib : uses
    ShareExtension ..> NearbyShareLib : uses
    NearbyShareLib ..> SwiftProtobuf : depends on
    NearbyShareLib ..> SwiftECC : depends on
```

Sources: [NearDrop.xcodeproj/project.pbxproj:29-42](), [NearDrop.xcodeproj/project.pbxproj:398-407]()

This architecture enables code reuse between the main application and the share extension, with all the core functionality consolidated in the `NearbyShare` dynamic library.

---

# Page: Nearby Share Protocol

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

# Page: Device Discovery

# Device Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NearDrop.xcodeproj/xcshareddata/xcschemes/ShareExtension.xcscheme](NearDrop.xcodeproj/xcshareddata/xcschemes/ShareExtension.xcscheme)
- [NearbyShare/Data+Extensions.swift](NearbyShare/Data+Extensions.swift)
- [NearbyShare/GenerateProtobuf.sh](NearbyShare/GenerateProtobuf.sh)
- [NearbyShare/NearbyConnectionManager.swift](NearbyShare/NearbyConnectionManager.swift)
- [PROTOCOL.md](PROTOCOL.md)

</details>



This document details how NearDrop implements device discovery using Multicast DNS (MDNS) to locate and communicate with Android devices running Google's Nearby Share. Device discovery is the first step in the file sharing process, establishing the foundation for subsequent secure connection establishment (covered in [Secure Connection Establishment](#2.2)) and file transfer (covered in [File Transfer Protocol](#2.3)).

## Overview

NearDrop uses a client-server model for device discovery:

- **Server (Receiver)**: Advertises an MDNS service and listens on a TCP port to receive files
- **Client (Sender)**: Scans for MDNS services to find potential receivers

The discovery protocol follows Google's Nearby Share specifications, using specific service types and data formats to ensure compatibility with Android devices.

```mermaid
flowchart TD
    subgraph "Device Discovery"
        A["Server (macOS)"] -->|"1. Publishes"| B["MDNS Service<br>_FC9F5ED42C8A._tcp."]
        C["Client (Android)"] -->|"2. Discovers"| B
        C -->|"3. Connects to TCP port"| A
        A -->|"4. Accept Connection"| C
    end
    subgraph "Next Steps"
        C -->|"5. Begin Key Exchange"| D["Security Handshake<br>(UKEY2)"]
    end
```

Sources: [NearbyShare/NearbyConnectionManager.swift:172-217](), [PROTOCOL.md:19-56]()

## Service Advertisement (Server Side)

When a macOS device running NearDrop becomes visible to receive files, it:

1. Creates a TCP listener on an available port
2. Advertises an MDNS service with specific parameters
3. Includes device information in a TXT record

### MDNS Service Configuration

The MDNS service advertisement follows this structure:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Domain    | "" (empty) | Standard for local services |
| Type      | "_FC9F5ED42C8A._tcp." | Derived from SHA256("NearbySharing") |
| Name      | Encoded 10-byte sequence | Contains endpoint ID and service ID |
| Port      | Dynamic | The TCP port where the server listens |
| TXT Record | Key "n" with encoded device info | Contains device name and type |

The MDNS service name is a URL-safe base64 encoded sequence with:
- 0x23 (PCP byte)
- 4-byte endpoint ID (random alphanumeric characters)
- 3-byte service ID (0xFC, 0x9F, 0x5E)
- 2 zero bytes

```mermaid
classDiagram
    class NearbyConnectionManager {
        +becomeVisible()
        -startTCPListener()
        -initMDNS()
    }
    
    class NetService {
        +publish()
        +setTXTRecord()
    }
    
    class EndpointInfo {
        +name: String
        +deviceType: DeviceType
        +serialize(): Data
    }
    
    class NWListener {
        +port: NWEndpoint.Port
        +start()
    }
    
    NearbyConnectionManager --> NetService : creates
    NearbyConnectionManager --> NWListener : configures
    NearbyConnectionManager --> EndpointInfo : generates
    NetService ..> EndpointInfo : includes data from
```

Sources: [NearbyShare/NearbyConnectionManager.swift:172-217](), [PROTOCOL.md:26-47]()

## Endpoint Information Format

The TXT record with key "n" contains device information in a specific format:

1. A byte with bit fields for version, visibility, device type, and reserved bits
2. 16 bytes of random data
3. Device name in UTF-8, prefixed with a 1-byte length

This is implemented in the `EndpointInfo` struct that handles serialization and deserialization of this data format:

```mermaid
flowchart LR
    A["EndpointInfo Object"] -->|"serialize()"| B["Endpoint Info Data"]
    B -->|"URL-safe Base64 encode"| C["TXT Record Value"]
    
    subgraph "Endpoint Info Structure"
        B1["Bit field<br>(Version/Visibility/DeviceType)"] --> B
        B2["16 random bytes"] --> B
        B3["Device name length (1 byte)"] --> B
        B4["Device name (UTF-8)"] --> B
    end
```

Sources: [NearbyShare/NearbyConnectionManager.swift:96-134](), [PROTOCOL.md:38-46]()

## Service Discovery (Client Side)

When searching for devices to send files to, NearDrop:

1. Creates an `NWBrowser` to discover MDNS services of type "_FC9F5ED42C8A._tcp."
2. Processes discovery results to extract device information
3. Notifies delegates of discovered devices

The discovery process is reference-counted, allowing multiple components to request discovery while efficiently managing system resources.

```mermaid
sequenceDiagram
    participant App as "NearDrop App"
    participant Manager as "NearbyConnectionManager"
    participant Browser as "NWBrowser"
    participant Delegate as "ShareExtensionDelegate"
    
    App->>Manager: startDeviceDiscovery()
    activate Manager
    Manager->>Browser: create and start
    activate Browser
    Browser-->>Manager: browseResultsChangedHandler
    
    loop For each discovered service
        Browser->>Manager: added(result)
        Manager->>Manager: maybeAddFoundDevice(service)
        Manager->>Manager: Extract EndpointInfo from TXT record
        Manager->>Manager: Create RemoteDeviceInfo
        
        loop For each delegate
            Manager->>Delegate: addDevice(device)
        end
    end
    
    App->>Manager: stopDeviceDiscovery()
    Manager->>Browser: cancel()
    deactivate Browser
    deactivate Manager
```

Sources: [NearbyShare/NearbyConnectionManager.swift:236-338]()

## Remote Device Processing

When a device is discovered, NearDrop:

1. Validates the service parameters
2. Extracts the endpoint ID from the service name
3. Parses the device information from the TXT record
4. Creates a `RemoteDeviceInfo` object with the device name, type, and ID
5. Stores the device in the `foundServices` dictionary
6. Notifies all registered delegates

Similarly, when devices disappear from the network, NearDrop removes them from its internal registry and notifies delegates.

```mermaid
classDiagram
    class RemoteDeviceInfo {
        +name: String
        +type: DeviceType
        +id: String?
    }
    
    class FoundServiceInfo {
        +service: NWBrowser.Result
        +device: RemoteDeviceInfo?
    }
    
    class NearbyConnectionManager {
        -foundServices: [String:FoundServiceInfo]
        +startDeviceDiscovery()
        +stopDeviceDiscovery()
        -maybeAddFoundDevice()
        -maybeRemoveFoundDevice()
        -endpointID()
    }
    
    class ShareExtensionDelegate {
        <<interface>>
        +addDevice()
        +removeDevice()
    }
    
    NearbyConnectionManager "1" o-- "*" FoundServiceInfo : stores
    FoundServiceInfo "1" o-- "0..1" RemoteDeviceInfo : contains
    NearbyConnectionManager "1" --> "*" ShareExtensionDelegate : notifies
```

Sources: [NearbyShare/NearbyConnectionManager.swift:12-49](), [NearbyShare/NearbyConnectionManager.swift:84-87](), [NearbyShare/NearbyConnectionManager.swift:297-338]()

## Device Type Identification

NearDrop identifies different device types to display appropriate icons and information to users:

| Value | Device Type | Description |
|-------|------------|-------------|
| 0 | Unknown | Default for unrecognized devices |
| 1 | Phone | Android phone |
| 2 | Tablet | Android tablet |
| 3 | Computer | Laptop or desktop computer |

This information is extracted from the first byte of the endpoint information and used to create the appropriate `RemoteDeviceInfo` object.

Sources: [NearbyShare/NearbyConnectionManager.swift:28-48](), [PROTOCOL.md:40-44]()

## URL-Safe Base64 Encoding

Both the service name and TXT record values use URL-safe Base64 encoding, which replaces standard Base64 characters that could cause issues in URLs:

- "+" is replaced with "-"
- "/" is replaced with "_"
- "=" padding is removed

NearDrop implements these encoding and decoding functions in the `Data` extension to ensure compatibility with Google's implementation.

Sources: [NearbyShare/Data+Extensions.swift:11-47](), [PROTOCOL.md:30]()

## Connection Establishment After Discovery

Once a device is discovered, the actual connection establishment process begins:

1. A TCP connection is established to the service endpoint
2. The UKEY2 key exchange protocol is initiated
3. The secure channel is established for file transfer

The `startOutgoingTransfer` method in `NearbyConnectionManager` initiates this process after a user selects a discovered device to send files to.

Sources: [NearbyShare/NearbyConnectionManager.swift:340-350](), [PROTOCOL.md:58-81]()

## Implementation Considerations

1. **Loopback Detection**: NearDrop ignores services advertised on the loopback interface to prevent discovering itself
2. **Reference Counting**: Device discovery is reference-counted to efficiently manage system resources
3. **Endpoint ID Extraction**: Special parsing logic is used to extract the endpoint ID from the service name
4. **Delegate Pattern**: Multiple UI components can be notified of device discovery events through the delegate pattern

Sources: [NearbyShare/NearbyConnectionManager.swift:236-259](), [NearbyShare/NearbyConnectionManager.swift:297-312]()

---

# Page: Secure Connection Establishment

# Secure Connection Establishment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NearDrop.xcodeproj/xcshareddata/xcschemes/ShareExtension.xcscheme](NearDrop.xcodeproj/xcshareddata/xcschemes/ShareExtension.xcscheme)
- [NearbyShare/Data+Extensions.swift](NearbyShare/Data+Extensions.swift)
- [NearbyShare/GenerateProtobuf.sh](NearbyShare/GenerateProtobuf.sh)
- [NearbyShare/NearbyConnection.swift](NearbyShare/NearbyConnection.swift)
- [PROTOCOL.md](PROTOCOL.md)

</details>



## Overview

This document details the secure connection establishment process in NearDrop, which implements the Nearby Share protocol for secure file transfer. It focuses on the end-to-end encryption mechanism and key exchange protocols that establish a secure channel between devices prior to any file transfer.

For information about how devices discover each other before establishing connections, see [Device Discovery](#2.1). For details on how actual file transfers occur after a secure connection is established, see [File Transfer Protocol](#2.3).

## Connection Architecture

The secure connection establishment in NearDrop follows a client-server model with clearly defined roles:

- The **receiving device** acts as the **server**, listening on a TCP port
- The **sending device** acts as the **client**, initiating the connection

This architecture ensures proper separation of responsibilities during the connection process.

```mermaid
flowchart TB
    subgraph "Device Roles"
        Client["Client (Sender)"]
        Server["Server (Receiver)"]
    end
    
    subgraph "NearbyConnection Classes"
        NC["NearbyConnection (Base Class)"]
        ONC["OutboundNearbyConnection"]
        INC["InboundNearbyConnection"]
    end
    
    Client -->|"implements"| ONC
    Server -->|"implements"| INC
    ONC -->|"extends"| NC
    INC -->|"extends"| NC
```

Sources: [NearbyShare/NearbyConnection.swift:17-450](), [PROTOCOL.md:18-24]()

## Connection Sequence

The secure connection establishment follows a precise sequence of message exchanges to create an encrypted channel:

```mermaid
sequenceDiagram
    participant Client as "Client (Sender)"
    participant Server as "Server (Receiver)"
    
    Client->>Server: TCP Connection
    Client->>Server: Connection Request
    
    Note over Client,Server: UKEY2 Key Exchange
    Client->>Server: UKEY2 ClientInit
    Server->>Client: UKEY2 ServerInit
    Client->>Server: UKEY2 ClientFinish
    
    Note over Client,Server: Encryption Established
    
    Server->>Client: Connection Response
    Client->>Server: Connection Response
    
    Note over Client,Server: All further messages encrypted
    
    Server->>Client: Paired Key Encryption
    Client->>Server: Paired Key Encryption
    Server->>Client: Paired Key Result
    Client->>Server: Paired Key Result
    
    Note over Client,Server: PIN verification occurs out-of-band
```

This sequence diagram illustrates the chronological steps required to establish a secure connection before any file transfer can begin.

Sources: [PROTOCOL.md:58-81](), [NearbyShare/NearbyConnection.swift:30-45]()

## UKEY2 Key Exchange

NearDrop implements Google's UKEY2 key exchange protocol to securely establish encryption keys. The protocol is designed to prevent man-in-the-middle attacks through both cryptographic measures and out-of-band verification.

### Key Exchange Process

```mermaid
flowchart TD
    subgraph "Key Exchange"
        ClientInit["1. ClientInit (with ECDSA public key)"]
        ServerInit["2. ServerInit (with ECDSA public key)"]
        ClientFinish["3. ClientFinish"]
        ECDH["4. ECDH Key Derivation"]
        SecretDerivation["5. Derive Next Protocol Secret & Auth String"]
    end
    
    subgraph "Key Derivation"
        D2DKeys["6. Derive D2D Client & Server Keys"]
        EncryptKeys["7. Derive 4 Encryption/HMAC Keys"]
    end
    
    ClientInit --> ServerInit
    ServerInit --> ClientFinish
    ClientFinish --> ECDH
    ECDH --> SecretDerivation
    SecretDerivation --> D2DKeys
    D2DKeys --> EncryptKeys
```

The protocol results in four critical keys that enable secure bidirectional communication:
- Encrypt key (for sending encrypted data)
- Decrypt key (for reading encrypted data)
- Send HMAC key (for authenticating sent messages) 
- Receive HMAC key (for verifying received messages)

Sources: [NearbyShare/NearbyConnection.swift:346-401](), [PROTOCOL.md:100-136]()

## Encryption Implementation

After key exchange, all subsequent messages are encrypted using AES-CBC with PKCS7 padding and authenticated with HMAC-SHA256.

### Encryption Flow

```mermaid
flowchart LR
    subgraph "Encryption Process"
        Message["Protocol Message"]
        D2D["DeviceToDeviceMessage (with sequence number)"]
        AES["AES-CBC Encryption"]
        HMAC["HMAC-SHA256 Signature"]
        SecureMsg["SecureMessage (Final Payload)"]
    end
    
    Message -->|"wrapped in"| D2D
    D2D -->|"encrypted with AES-CBC"| AES
    AES -->|"authenticated with"| HMAC
    HMAC -->|"packaged as"| SecureMsg
```

Each message is assigned a sequential number to prevent replay attacks. The client and server maintain independent sequence counters.

Sources: [NearbyShare/NearbyConnection.swift:164-204](), [NearbyShare/NearbyConnection.swift:234-304](), [PROTOCOL.md:147-162]()

## Key Derivation Details

The key derivation process follows a rigorous, multi-step approach:

1. After ECDH key agreement, a shared secret is established
2. This secret is used to derive:
   - The next protocol secret
   - The authentication string (used for PIN generation)
3. From the next protocol secret, D2D keys are derived
4. From D2D keys, encryption and HMAC keys are derived

```mermaid
flowchart TD
    SharedSecret["ECDH Shared Secret"]
    
    subgraph "HKDF Derivation"
        NextProtocolSecret["Next Protocol Secret"]
        AuthString["Authentication String"]
        
        D2DClientKey["D2D Client Key"]
        D2DServerKey["D2D Server Key"]
        
        DecryptKey["Decrypt Key"]
        EncryptKey["Encrypt Key"]
        RecvHmacKey["Receive HMAC Key"]
        SendHmacKey["Send HMAC Key"]
    end
    
    SharedSecret --> NextProtocolSecret
    SharedSecret --> AuthString
    
    NextProtocolSecret -->|"HKDF with 'client' info"| D2DClientKey
    NextProtocolSecret -->|"HKDF with 'server' info"| D2DServerKey
    
    D2DClientKey -->|"HKDF with 'ENC:2' info"| DecryptKey
    D2DClientKey -->|"HKDF with 'SIG:1' info"| RecvHmacKey
    D2DServerKey -->|"HKDF with 'ENC:2' info"| EncryptKey
    D2DServerKey -->|"HKDF with 'SIG:1' info"| SendHmacKey
    
    AuthString -->|"PIN code algorithm"| PINCode["4-digit PIN Code"]
```

All key derivation utilizes HKDF-SHA256 with specific salt and info parameters as defined in the protocol.

Sources: [NearbyShare/NearbyConnection.swift:370-400](), [PROTOCOL.md:125-136]()

## PIN Code Verification

A 4-digit PIN code is derived from the authentication string to allow users to verify they're connecting to the intended device:

1. The authentication string (a symmetric key) is processed through a hash function
2. The resulting hash is modulated to produce a 4-digit number
3. This PIN is displayed on both devices for the user to verify

```mermaid
flowchart LR
    AuthKey["Authentication Key"]
    HashFunction["Hash Function (via multiplier)"]
    ModuloOp["Modulo Operation (9973)"]
    FormatOp["Format as 4 digits"]
    PIN["4-digit PIN Code"]
    
    AuthKey -->|"byte-by-byte processing"| HashFunction
    HashFunction --> ModuloOp
    ModuloOp -->|"abs() function"| FormatOp
    FormatOp --> PIN
```

This algorithm is implemented in the `pinCodeFromAuthKey` method in NearbyConnection.

Sources: [NearbyShare/NearbyConnection.swift:306-320](), [PROTOCOL.md:137-140]()

## Technical Implementation

The secure connection establishment is primarily implemented in the `NearbyConnection` class, which provides the following key methods:

| Method | Purpose |
|--------|---------|
| `finalizeKeyExchange` | Completes the UKEY2 exchange and derives encryption keys |
| `encryptAndSendOfflineFrame` | Encrypts and sends a message using the established keys |
| `decryptAndProcessReceivedSecureMessage` | Verifies and decrypts incoming messages |
| `pinCodeFromAuthKey` | Generates the verification PIN from the auth key |

The connection uses an asymmetric approach where:
- The client (sender) initiates the connection and key exchange
- The server (receiver) responds and completes the key derivation
- Both sides verify message authenticity with HMAC
- Both sides encrypt message content with AES

Sources: [NearbyShare/NearbyConnection.swift:17-450]()

## Security Considerations

The secure connection implementation provides several security guarantees:

1. **Forward secrecy**: New keys are derived for each connection
2. **Authentication**: HMAC-SHA256 ensures message authenticity
3. **Confidentiality**: AES-CBC encryption protects message content
4. **Integrity**: Sequence numbers prevent replay attacks
5. **Verification**: PIN codes allow out-of-band verification

These mechanisms ensure that the file transfer can proceed with confidence that the connection is secure against potential attacks.

Sources: [PROTOCOL.md:100-136](), [NearbyShare/NearbyConnection.swift:346-401]()

---

# Page: File Transfer Protocol

# File Transfer Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NearDrop.xcodeproj/xcshareddata/xcschemes/ShareExtension.xcscheme](NearDrop.xcodeproj/xcshareddata/xcschemes/ShareExtension.xcscheme)
- [NearbyShare/Data+Extensions.swift](NearbyShare/Data+Extensions.swift)
- [NearbyShare/GenerateProtobuf.sh](NearbyShare/GenerateProtobuf.sh)
- [NearbyShare/InboundNearbyConnection.swift](NearbyShare/InboundNearbyConnection.swift)
- [NearbyShare/OutboundNearbyConnection.swift](NearbyShare/OutboundNearbyConnection.swift)
- [PROTOCOL.md](PROTOCOL.md)

</details>



## Purpose and Scope

This document details the file transfer protocol implemented by NearDrop, which handles the secure transmission of files between devices after a secure connection has been established. It covers how file metadata is exchanged, user consent is obtained, file data is transferred, and transfer progress is monitored and reported.

This protocol operates on top of the secure encrypted channel established through the [Secure Connection Establishment](#2.2) process and assumes device discovery has already occurred as described in [Device Discovery](#2.1).

## Protocol Overview

The file transfer protocol is the final phase of the Nearby Share communication process, occurring after encryption keys have been exchanged and a secure channel has been established.

```mermaid
sequenceDiagram
    participant "Sender" as S
    participant "Receiver" as R
    
    Note over S,R: Secure connection already established
    
    S->>R: Paired Key Encryption Frame
    R->>S: Paired Key Encryption Frame
    S->>R: Paired Key Result Frame
    R->>S: Paired Key Result Frame
    
    S->>R: Introduction Frame (file metadata)
    Note over R: Prompts user for consent
    
    alt User accepts
        R->>S: Response Frame (Accept)
        
        loop For each file
            loop For each chunk
                S->>R: Payload Transfer Frame (file chunk)
            end
            S->>R: Payload Transfer Frame (LAST_CHUNK flag)
        end
        
        S->>S: Transfer complete
        S->>R: Disconnection Frame
    else User rejects
        R->>S: Response Frame (Reject)
        R->>S: Disconnection Frame
    end
```

Sources: [PROTOCOL.md:58-81](), [InboundNearbyConnection.swift:141-344](), [OutboundNearbyConnection.swift:105-127]()

## Role-Based Connection Types

NearDrop implements the file transfer protocol through two specialized connection classes that handle different roles in the transfer:

```mermaid
classDiagram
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
        -processFileChunk()
        -acceptTransfer()
        -rejectTransfer()
    }

    class "OutboundNearbyConnection" {
        -currentState: State
        -urlsToSend: [URL]
        +cancel()
        -sendNextFileChunk()
    }

    NearbyConnection <|-- InboundNearbyConnection
    NearbyConnection <|-- OutboundNearbyConnection
```

Sources: [InboundNearbyConnection.swift:18-45](), [OutboundNearbyConnection.swift:18-51]()

## File Metadata Exchange

Before file transfer begins, the sender transmits metadata about files to be transferred through an "Introduction Frame." This enables the receiver to present information to the user and prepare for the incoming files.

### Introduction Frame Structure

```mermaid
classDiagram
    class "Introduction Frame" {
        +version: Version
        +v1: V1Frame
    }
    
    class "V1Frame" {
        +type: FrameType
        +introduction: IntroductionFrame
    }
    
    class "IntroductionFrame" {
        +fileMetadata: [FileMetadata]
        +textMetadata: [TextMetadata]
    }
    
    class "FileMetadata" {
        +name: String
        +size: Int64
        +mimeType: String
        +payloadID: Int64
        +type: FileType
    }
    
    class "TextMetadata" {
        +type: TextType
        +textTitle: String
        +size: Int64
        +payloadID: Int64
    }
    
    "Introduction Frame" *-- "V1Frame"
    "V1Frame" *-- "IntroductionFrame"
    "IntroductionFrame" o-- "FileMetadata"
    "IntroductionFrame" o-- "TextMetadata"
```

For file transfers, the sender populates the `fileMetadata` array with details about each file, including:
- Filename (sanitized to remove problematic characters)
- File size
- MIME type (determined from file extension or system type identifiers)
- Payload ID (a unique identifier used to track this file throughout the transfer)

For URLs or text content, the `textMetadata` array is used instead.

Sources: [OutboundNearbyConnection.swift:257-313](), [InboundNearbyConnection.swift:302-344]()

## User Consent Mechanism

A critical security feature of the protocol is obtaining explicit user consent before accepting any files.

```mermaid
sequenceDiagram
    participant "InboundConnection" as IC
    participant "Delegate" as D
    participant "User" as U
    
    IC->>IC: Process introduction frame
    IC->>IC: Extract file metadata
    IC->>IC: Create TransferMetadata
    IC->>D: obtainUserConsent(metadata, device, connection)
    D->>U: Display notification with file details
    U->>D: Accept or reject transfer
    D->>IC: submitUserConsent(accepted)
    
    alt User accepted
        IC->>IC: acceptTransfer()
        Note over IC: Create destination files
        IC->>IC: Send Accept Response
    else User rejected
        IC->>IC: rejectTransfer()
        IC->>IC: Send Reject Response
        IC->>IC: Disconnect
    end
```

When the receiver gets an introduction frame:
1. It creates a `TransferMetadata` object containing all file information
2. Calls the delegate method `obtainUserConsent` to prompt the user
3. The user's response is submitted back via `submitUserConsent(accepted:)`
4. Based on the user's decision, the connection either prepares to receive files or sends a rejection

Sources: [InboundNearbyConnection.swift:302-344](), [InboundNearbyConnection.swift:346-396]()

## Payload Transfer

### Payload Frame Structure

The actual file data is transferred using Payload Transfer Frames, which are wrapped in the protocol's encryption layer.

```mermaid
classDiagram
    class "OfflineFrame" {
        +version: Version
        +v1: V1Frame
    }
    
    class "V1Frame" {
        +type: PayloadTransfer
        +payloadTransfer: PayloadTransferFrame
    }
    
    class "PayloadTransferFrame" {
        +packetType: Type
        +payloadHeader: PayloadHeader
        +payloadChunk: PayloadChunk
    }
    
    class "PayloadHeader" {
        +id: Int64
        +type: Type
        +totalSize: Int64
        +isSensitive: Bool
    }
    
    class "PayloadChunk" {
        +offset: Int64
        +flags: UInt8
        +body: Data
    }
    
    "OfflineFrame" *-- "V1Frame"
    "V1Frame" *-- "PayloadTransferFrame"
    "PayloadTransferFrame" *-- "PayloadHeader"
    "PayloadTransferFrame" *-- "PayloadChunk"
```

Key components:
- **PayloadHeader**: Contains metadata including the payload ID that matches the one in the introduction frame
- **PayloadChunk**: Contains the actual data bytes, the offset where they should be placed, and flags
- **Flags**: A bit field where bit 0 (LAST_CHUNK) indicates the end of a file when set to 1

Sources: [PROTOCOL.md:164-173](), [OutboundNearbyConnection.swift:376-386]()

### File Chunking

Files are sent in chunks of up to 512KB to keep memory usage reasonable and provide opportunities for progress updates.

```mermaid
flowchart TD
    A["Start sending files"] --> B{"More files to send?"}
    B -->|Yes| C["Open next file"]
    B -->|No| D["Send disconnection, finish"]
    
    C --> E["Read chunk (max 512KB)"]
    E --> F["Create payload transfer frame"]
    F --> G["Send encrypted frame"]
    G --> H["Update progress"]
    
    H --> I{"End of file?"}
    I -->|No| E
    I -->|Yes| J["Send frame with LAST_CHUNK flag"]
    J --> B
```

Sources: [OutboundNearbyConnection.swift:348-428]()

## File Handling on Receiver Side

### Destination Path Creation

When receiving files, the system:
1. Uses the Downloads directory as the destination
2. Handles filename conflicts by appending numbers (e.g., "file (1).txt")
3. Creates empty files and opens file handles for writing

```mermaid
flowchart TD
    A["Process introduction frame"] --> B["Get Downloads directory"]
    B --> C["For each file in metadata"]
    C --> D["Create destination URL"]
    D --> E{"File exists?"}
    
    E -->|Yes| F["Add number suffix until unique"]
    E -->|No| G["Use original name"]
    
    F --> H["Store destination in transfer info"]
    G --> H
    
    subgraph "When user accepts transfer"
        I["For each file"] --> J["Create empty file"]
        J --> K["Open file handle for writing"]
        K --> L["Create Progress object"]
        L --> M["Mark file as created"]
    end
```

Sources: [InboundNearbyConnection.swift:283-299](), [InboundNearbyConnection.swift:356-369]()

### Processing Incoming Chunks

```mermaid
flowchart TD
    A["Receive payload frame"] --> B["Extract payload ID"]
    B --> C{"Validate file exists in registry"}
    C -->|No| D["Protocol error"]
    C -->|Yes| E["Validate chunk offset matches expected position"]
    
    E --> F["Write chunk data to destination file"]
    F --> G["Update bytes transferred count"]
    G --> H["Update progress indicator"]
    
    H --> I{"Has LAST_CHUNK flag?"}
    I -->|Yes| J["Close file handle"]
    J --> K["Remove file from registry"]
    K --> L{"All files received?"}
    L -->|Yes| M["Send disconnection"]
    
    I -->|No| N["Wait for next chunk"]
```

The receiver validates each incoming chunk to ensure:
- The payload ID matches a known file
- The chunk offset matches the expected position in the file
- The total file size doesn't exceed what was declared in metadata

Sources: [InboundNearbyConnection.swift:95-118]()

## Special Content Types

The protocol handles several types of content differently:

### URL Sharing

When sharing a URL:
1. The sender creates a text metadata entry with type "url"
2. The payload contains the URL string encoded as UTF-8
3. Upon receipt, the receiver automatically opens the URL in the default browser

### Text Sharing

For plain text:
1. A text file is created with timestamp in the filename
2. The text content is written to the file

### File Type Detection

For regular files, NearDrop attempts to detect the proper MIME type and categorizes files as:
- Image
- Video
- Audio
- App (APK files)
- Unknown (default)

This categorization is primarily used by Android to display appropriate icons.

Sources: [OutboundNearbyConnection.swift:264-302](), [InboundNearbyConnection.swift:120-139]()

## Transfer State Management

Both inbound and outbound connections use state machines to track progress through the protocol:

### Inbound States

```mermaid
stateDiagram-v2
    [*] --> "initial"
    "initial" --> "receivedConnectionRequest"
    "receivedConnectionRequest" --> "sentUkeyServerInit"
    "sentUkeyServerInit" --> "receivedUkeyClientFinish"
    "receivedUkeyClientFinish" --> "sentConnectionResponse"
    "sentConnectionResponse" --> "sentPairedKeyResult"
    "sentPairedKeyResult" --> "receivedPairedKeyResult"
    "receivedPairedKeyResult" --> "waitingForUserConsent"
    
    "waitingForUserConsent" --> "receivingFiles": User accepts
    "waitingForUserConsent" --> "disconnected": User rejects
    
    "receivingFiles" --> "disconnected": Transfer complete
```

Sources: [InboundNearbyConnection.swift:26-28]()

### Outbound States

```mermaid
stateDiagram-v2
    [*] --> "initial"
    "initial" --> "sentUkeyClientInit"
    "sentUkeyClientInit" --> "sentUkeyClientFinish"
    "sentUkeyClientFinish" --> "sentPairedKeyEncryption"
    "sentPairedKeyEncryption" --> "sentPairedKeyResult"
    "sentPairedKeyResult" --> "sentIntroduction"
    
    "sentIntroduction" --> "sendingFiles": Recipient accepts
    "sentIntroduction" --> [*]: Recipient rejects
    
    "sendingFiles" --> [*]: Transfer complete
```

Sources: [OutboundNearbyConnection.swift:30-32]()

## Error Handling and Cleanup

The protocol includes several mechanisms for handling errors and ensuring proper cleanup:

1. **Transfer Cancellation**: Either side can cancel the transfer by sending a cancel frame
2. **Connection Termination**: Proper disconnection includes sending a disconnection frame
3. **Partial Transfer Cleanup**: If a transfer is interrupted, partially received files are deleted
4. **Resource Release**: File handles are properly closed regardless of transfer outcome

Sources: [InboundNearbyConnection.swift:34-45](), [InboundNearbyConnection.swift:398-403](), [OutboundNearbyConnection.swift:52-62]()

## Progress Reporting

File transfer progress is tracked and reported differently depending on the transfer direction:

- **Inbound**: Uses the system `Progress` API to publish progress that's visible in Finder
- **Outbound**: Reports progress through delegate callbacks as a percentage of total bytes

Sources: [InboundNearbyConnection.swift:361-367](), [OutboundNearbyConnection.swift:405]()

---

# Page: Core Components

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

# Page: NearbyConnectionManager

# NearbyConnectionManager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NearbyShare/NearbyConnectionManager.swift](NearbyShare/NearbyConnectionManager.swift)

</details>



## Purpose and Scope

The `NearbyConnectionManager` is the central coordination component in NearDrop that manages device discovery, connection establishment, and file transfers. It implements the core logic of the Nearby Share protocol and serves as the bridge between user interfaces (main app and share extension) and the underlying network communication. For information about specific connection handling, see [Connection System](#3.2), [Inbound Connections](#3.3), and [Outbound Connections](#3.4).

Sources: [NearbyShare/NearbyConnectionManager.swift:151-388]()

## Key Responsibilities

`NearbyConnectionManager` functions as a singleton that handles:

- Device visibility: Making the local device discoverable to other Nearby Share devices
- Device discovery: Finding other devices that are ready to receive files
- Connection management: Establishing and maintaining connections for both incoming and outgoing transfers
- User consent coordination: Managing user permission for incoming transfers
- Transfer state tracking: Monitoring the progress and completion of file transfers

Sources: [NearbyShare/NearbyConnectionManager.swift:151-166]()

## Class Architecture

```mermaid
classDiagram
    class NearbyConnectionManager {
        +shared: NearbyConnectionManager
        -tcpListener: NWListener
        -endpointID: [UInt8]
        -mdnsService: NetService?
        -activeConnections: [String:InboundNearbyConnection]
        -foundServices: [String:FoundServiceInfo]
        -shareExtensionDelegates: [ShareExtensionDelegate]
        -outgoingTransfers: [String:OutgoingTransferInfo]
        -browser: NWBrowser?
        -discoveryRefCount: Int
        +mainAppDelegate: MainAppDelegate?
        +becomeVisible()
        +startDeviceDiscovery()
        +stopDeviceDiscovery()
        +submitUserConsent(transferID:String, accept:Bool)
        +addShareExtensionDelegate(ShareExtensionDelegate)
        +removeShareExtensionDelegate(ShareExtensionDelegate)
        +startOutgoingTransfer(deviceID:String, delegate:ShareExtensionDelegate, urls:[URL])
        +cancelOutgoingTransfer(id:String)
    }
```

Sources: [NearbyShare/NearbyConnectionManager.swift:151-388]()

## Data Structures

`NearbyConnectionManager` uses several supporting data structures:

### RemoteDeviceInfo

Represents discovered devices with identifying information.

```mermaid
classDiagram
    class RemoteDeviceInfo {
        +name: String
        +type: DeviceType
        +id: String?
    }
    
    class DeviceType {
        <<enumeration>>
        unknown
        phone
        tablet
        computer
    }
    
    RemoteDeviceInfo --> DeviceType
```

Sources: [NearbyShare/NearbyConnectionManager.swift:12-49]()

### Supporting Structures

```mermaid
classDiagram
    class FoundServiceInfo {
        +service: NWBrowser.Result
        +device: RemoteDeviceInfo?
    }
    
    class OutgoingTransferInfo {
        +service: NWBrowser.Result
        +device: RemoteDeviceInfo
        +connection: OutboundNearbyConnection
        +delegate: ShareExtensionDelegate
    }
    
    class EndpointInfo {
        +name: String
        +deviceType: RemoteDeviceInfo.DeviceType
        +serialize(): Data
    }
    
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
```

Sources: [NearbyShare/NearbyConnectionManager.swift:64-134]()

## System Integration

### Component Relationships

```mermaid
graph TD
    subgraph "NearbyConnectionManager"
        NCM["NearbyConnectionManager"]
    end

    subgraph "Connection Types"
        IC["InboundNearbyConnection"]
        OC["OutboundNearbyConnection"]
    end

    subgraph "Data Structures"
        RDI["RemoteDeviceInfo"]
        FSI["FoundServiceInfo"]
        OTI["OutgoingTransferInfo"]
        EI["EndpointInfo"]
    end

    subgraph "Delegates"
        MAD["MainAppDelegate"]
        SED["ShareExtensionDelegate"]
    end

    subgraph "Network Services"
        NWL["NWListener"]
        NWB["NWBrowser"]
        NS["NetService"]
    end

    NCM -->|"manages"| RDI
    NCM -->|"handles via activeConnections"| IC
    NCM -->|"creates for outgoingTransfers"| OC
    NCM -->|"tracks via foundServices"| FSI
    NCM -->|"stores in outgoingTransfers"| OTI
    NCM -->|"notifies"| MAD
    NCM -->|"notifies"| SED
    NCM -->|"uses tcpListener"| NWL
    NCM -->|"uses browser"| NWB
    NCM -->|"uses mdnsService"| NS
    NCM -->|"uses for device info"| EI
```

Sources: [NearbyShare/NearbyConnectionManager.swift:151-388]()

### Delegation System

The manager communicates with two types of delegates:

1. **MainAppDelegate**: For handling incoming transfers and user consent
2. **ShareExtensionDelegate**: For device discovery and outgoing transfer status

```mermaid
classDiagram
    class MainAppDelegate {
        <<interface>>
        +obtainUserConsent(for:TransferMetadata, from:RemoteDeviceInfo)
        +incomingTransfer(id:String, didFinishWith:Error?)
    }
    
    class ShareExtensionDelegate {
        <<interface>>
        +addDevice(device:RemoteDeviceInfo)
        +removeDevice(id:String)
        +connectionWasEstablished(pinCode:String)
        +connectionFailed(with:Error)
        +transferAccepted()
        +transferProgress(progress:Double)
        +transferFinished()
    }
    
    class NearbyConnectionManager {
        +mainAppDelegate: MainAppDelegate?
        -shareExtensionDelegates: [ShareExtensionDelegate]
    }
    
    NearbyConnectionManager --> MainAppDelegate : notifies
    NearbyConnectionManager --> ShareExtensionDelegate : notifies
```

Sources: [NearbyShare/NearbyConnectionManager.swift:136-149]()

## Key Workflows

### Device Visibility

The `becomeVisible()` method makes the device discoverable to other Nearby Share devices.

```mermaid
sequenceDiagram
    participant "App" as Application
    participant "NCM" as NearbyConnectionManager
    participant "TCP" as TCP Listener
    participant "MDNS" as MDNS Service

    Application->>NearbyConnectionManager: becomeVisible()
    NearbyConnectionManager->>TCP: startTCPListener()
    TCP-->>NearbyConnectionManager: listener ready
    NearbyConnectionManager->>MDNS: initMDNS()
    NearbyConnectionManager->>MDNS: setTXTRecord with EndpointInfo
    NearbyConnectionManager->>MDNS: publish()
```

Sources: [NearbyShare/NearbyConnectionManager.swift:172-217]()

### Device Discovery

The discovery process uses Network Framework's `NWBrowser` to find nearby devices.

```mermaid
sequenceDiagram
    participant "App" as Application
    participant "NCM" as NearbyConnectionManager
    participant "Browser" as NWBrowser

    Application->>NearbyConnectionManager: startDeviceDiscovery()
    alt First discovery request
        NearbyConnectionManager->>Browser: create browser for "_FC9F5ED42C8A._tcp." service
        NearbyConnectionManager->>Browser: set browseResultsChangedHandler
        NearbyConnectionManager->>Browser: start(queue: .main)
    end
    Browser-->>NearbyConnectionManager: device found (.added)
    NearbyConnectionManager->>NearbyConnectionManager: maybeAddFoundDevice()
    NearbyConnectionManager->>Application: notifies all ShareExtensionDelegates

    Application->>NearbyConnectionManager: stopDeviceDiscovery()
    alt No more discovery requests
        NearbyConnectionManager->>Browser: cancel()
    end
```

Sources: [NearbyShare/NearbyConnectionManager.swift:236-335]()

### Outgoing File Transfer

```mermaid
sequenceDiagram
    participant "ShareExt" as Share Extension
    participant "NCM" as NearbyConnectionManager
    participant "OC" as OutboundNearbyConnection
    participant "Remote" as Remote Device

    Share Extension->>NearbyConnectionManager: startOutgoingTransfer(deviceID, delegate, urls)
    NearbyConnectionManager->>NearbyConnectionManager: find device in foundServices
    NearbyConnectionManager->>OutboundNearbyConnection: create connection with urls
    NearbyConnectionManager->>OutboundNearbyConnection: start()
    OutboundNearbyConnection->>Remote: establish connection
    OutboundNearbyConnection->>Remote: perform key exchange
    OutboundNearbyConnection-->>NearbyConnectionManager: outboundConnectionWasEstablished()
    NearbyConnectionManager-->>Share Extension: connectionWasEstablished(pinCode)
    Remote-->>OutboundNearbyConnection: accept transfer
    OutboundNearbyConnection-->>NearbyConnectionManager: outboundConnectionTransferAccepted()
    NearbyConnectionManager-->>Share Extension: transferAccepted()
    OutboundNearbyConnection->>Remote: send files
    OutboundNearbyConnection-->>NearbyConnectionManager: outboundConnection(transferProgress)
    NearbyConnectionManager-->>Share Extension: transferProgress(progress)
    OutboundNearbyConnection->>Remote: complete transfer
    OutboundNearbyConnection-->>NearbyConnectionManager: outboundConnectionTransferFinished()
    NearbyConnectionManager-->>Share Extension: transferFinished()
    NearbyConnectionManager->>NearbyConnectionManager: remove from outgoingTransfers
```

Sources: [NearbyShare/NearbyConnectionManager.swift:340-387]()

### Incoming File Transfer

```mermaid
sequenceDiagram
    participant "Remote" as Remote Device
    participant "TCP" as TCP Listener
    participant "NCM" as NearbyConnectionManager
    participant "IC" as InboundNearbyConnection
    participant "App" as Main App

    Remote->>TCP: connect
    TCP-->>NearbyConnectionManager: newConnectionHandler
    NearbyConnectionManager->>InboundNearbyConnection: create connection
    NearbyConnectionManager->>InboundNearbyConnection: start()
    Remote->>InboundNearbyConnection: process protocol messages
    InboundNearbyConnection-->>NearbyConnectionManager: obtainUserConsent(transfer, device)
    NearbyConnectionManager-->>Main App: obtainUserConsent(transfer, device)
    Main App->>NearbyConnectionManager: submitUserConsent(transferID, accept)
    NearbyConnectionManager->>InboundNearbyConnection: submitUserConsent(accepted)
    alt User Accepted
        InboundNearbyConnection->>Remote: accept transfer
        Remote->>InboundNearbyConnection: send file data
    else User Declined
        InboundNearbyConnection->>Remote: reject transfer
    end
    InboundNearbyConnection-->>NearbyConnectionManager: connectionWasTerminated(error)
    NearbyConnectionManager-->>Main App: incomingTransfer(id, error)
    NearbyConnectionManager->>NearbyConnectionManager: remove from activeConnections
```

Sources: [NearbyShare/NearbyConnectionManager.swift:182-234]()

## Implementation Details

### Reference Counting for Discovery

The manager uses a reference counting system (`discoveryRefCount`) to manage device discovery, ensuring the browser is only active when needed and properly cleaned up when not in use.

```
discoveryRefCount+=1  // In startDeviceDiscovery()
discoveryRefCount-=1  // In stopDeviceDiscovery()
```

Sources: [NearbyShare/NearbyConnectionManager.swift:236-266]()

### Device Identification

Each device is identified by an endpoint ID, which is generated as a 4-character string using alphanumeric characters:

```
private static func generateEndpointID()->[UInt8]{
    var id:[UInt8]=[]
    let alphabet="0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"...
    for _ in 0...3{
        id.append(alphabet[Int.random(in: 0..<alphabet.count)])
    }
    return id
}
```

Sources: [NearbyShare/NearbyConnectionManager.swift:192-199]()

### Error Handling

The system defines a custom error type `NearbyError` to handle various failure scenarios:

| Error Type | Description |
|------------|-------------|
| `.protocolError` | Protocol violations or unexpected messages |
| `.requiredFieldMissing` | Missing required data in protocol messages |
| `.ukey2` | Errors during UKEY2 key exchange |
| `.inputOutput` | I/O errors during file operations |
| `.canceled(reason:)` | Transfer canceled with specific reason |

Sources: [NearbyShare/NearbyConnectionManager.swift:52-62]()

## Integration with Application UI

### Main Application

- Sets `mainAppDelegate` to receive notifications about incoming transfers
- Calls `becomeVisible()` to make the device discoverable
- Calls `submitUserConsent()` to respond to transfer requests

### Share Extension

- Registers delegates via `addShareExtensionDelegate()`
- Calls `startDeviceDiscovery()` and `stopDeviceDiscovery()` to manage device search
- Initiates transfers with `startOutgoingTransfer()`
- Receives updates through delegate callbacks

Sources: [NearbyShare/NearbyConnectionManager.swift:136-149]()

---

# Page: Connection System

# Connection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NearbyShare/NearbyConnection.swift](NearbyShare/NearbyConnection.swift)

</details>



The Connection System in NearDrop forms the foundational layer for establishing, securing, and maintaining communication channels between devices. This page documents the core connection architecture and encryption mechanisms used to establish secure file transfers. For details about the broader connection management, see [NearbyConnectionManager](#3.1), and for specifics on handling incoming or outgoing transfers, see [Inbound Connections](#3.3) and [Outbound Connections](#3.4).

## Connection Architecture

The `NearbyConnection` class serves as the abstract base for all connection types in NearDrop, providing the core functionality for secure communication between devices.

```mermaid
classDiagram
    class NearbyConnection {
        #connection: NWConnection
        #remoteDeviceInfo: RemoteDeviceInfo?
        #encryptionDone: Bool
        #transferredFiles: [Int64:InternalFileInfo]
        #id: String
        #sendFrameAsync(Data)
        #receiveFrameAsync()
        #processReceivedFrame(frameData:Data)
        #finalizeKeyExchange()
        #disconnect()
    }
    
    class InboundNearbyConnection {
        -currentState: State
        +submitUserConsent()
    }
    
    class OutboundNearbyConnection {
        -currentState: State
        -urlsToSend: [URL]
        +sendTransfer()
    }
    
    NearbyConnection <|-- InboundNearbyConnection : extends
    NearbyConnection <|-- OutboundNearbyConnection : extends
    
    note for NearbyConnection "Abstract base class that provides\ncore connection functionality"
```

Sources: [NearbyShare/NearbyConnection.swift:17-450]()

### Connection Lifecycle

NearDrop's connection system handles the entire lifecycle of connections from initialization to termination:

1. **Initialization**: A `NearbyConnection` is created with an underlying `NWConnection` (Apple's Network framework)
2. **Start**: The connection is started and enters a waiting state
3. **Ready**: When the underlying connection becomes ready, data exchange begins
4. **Data Exchange**: Frames are sent and received through the connection
5. **Termination**: The connection is closed either normally or due to errors

```mermaid
stateDiagram-v2
    [*] --> Initialized: "init(connection:NWConnection, id:String)"
    Initialized --> Started: "start()"
    Started --> Ready: "connection.stateUpdateHandler"
    Ready --> DataExchange: "connectionReady()"
    DataExchange --> DataExchange: "processReceivedFrame()"
    DataExchange --> Terminating: "disconnect()"
    DataExchange --> Terminating: "error or peer disconnect"
    Terminating --> [*]: "handleConnectionClosure()"
```

Sources: [NearbyShare/NearbyConnection.swift:48-66](), [NearbyShare/NearbyConnection.swift:98-142](), [NearbyShare/NearbyConnection.swift:403-408]()

## Security Architecture

The Connection System implements a multi-layered security architecture to ensure confidential and authenticated file transfers.

### UKEY2 Key Exchange

NearDrop uses UKEY2 (Ukey2 v1), a variant of the SIGMA protocol, for secure key exchange between devices:

```mermaid
sequenceDiagram
    participant Client
    participant Server
    
    Client->>Server: "UKEY2 ClientInit (with ECC public key)"
    Server->>Client: "UKEY2 ServerInit (with ECC public key)"
    Client->>Server: "UKEY2 ClientFinish"
    
    Note over Client,Server: "Both sides derive shared secret"
    Note over Client,Server: "PIN code generated for verification"
    
    Note over Client,Server: "Encryption keys derived:"
    Note over Client,Server: "- encryptKey"
    Note over Client,Server: "- decryptKey" 
    Note over Client,Server: "- sendHmacKey"
    Note over Client,Server: "- recvHmacKey"
```

Sources: [NearbyShare/NearbyConnection.swift:30-40](), [NearbyShare/NearbyConnection.swift:347-401]()

### Secure Message Encryption

After key exchange is complete, all messages are encrypted using AES-256-CBC with HMAC-SHA256 for authentication:

1. The payload is encrypted with AES-256-CBC using the `encryptKey` and a random IV
2. A header containing metadata and the IV is created
3. An HMAC signature is generated over the header and encrypted payload
4. The message is sent as a `SecureMessage` protobuf structure

When receiving, this process is reversed, with sequence numbers verified to prevent replay attacks.

Sources: [NearbyShare/NearbyConnection.swift:164-203](), [NearbyShare/NearbyConnection.swift:234-304]()

### Key Derivation

The system uses HKDF (HMAC-based Key Derivation Function) to derive multiple cryptographic keys from the initial shared secret:

```mermaid
flowchart TD
    DHS["DH Shared Secret"] --> DerivedSecret["SHA-256(DHS)"]
    DerivedSecret --> AuthString["HKDF(salt='UKEY2 v1 auth', info=messages)"]
    DerivedSecret --> NextSecret["HKDF(salt='UKEY2 v1 next', info=messages)"]
    
    AuthString --> PinCode["Pin Code (4 digits)"]
    
    NextSecret --> D2DClientKey["D2D Client Key"]
    NextSecret --> D2DServerKey["D2D Server Key"]
    
    D2DClientKey --> ClientEncKey["Client Encryption Key"]
    D2DClientKey --> ClientHmacKey["Client HMAC Key"]
    
    D2DServerKey --> ServerEncKey["Server Encryption Key"]
    D2DServerKey --> ServerHmacKey["Server HMAC Key"]
```

Sources: [NearbyShare/NearbyConnection.swift:339-345](), [NearbyShare/NearbyConnection.swift:360-400]()

## Frame Processing System

The connection system uses a length-prefixed framing protocol for data exchange:

```mermaid
graph TD
    subgraph "Frame Structure"
        LengthPrefix["4-byte Length Prefix"]
        FrameData["Frame Data (variable length)"]
    end
    
    LengthPrefix --> FrameData
    
    subgraph "Processing Logic"
        ReadLength["Read 4 bytes length prefix"]
        ValidateLength["Validate length < SANE_FRAME_LENGTH"]
        ReadFrame["Read frame data of specified length"]
        ProcessFrame["Process frame based on type"]
    end
    
    ReadLength --> ValidateLength
    ValidateLength --> ReadFrame
    ReadFrame --> ProcessFrame
```

Sources: [NearbyShare/NearbyConnection.swift:98-142](), [NearbyShare/NearbyConnection.swift:144-162]()

### Frame Types

The connection system handles several frame types:

| Frame Type | Purpose | Handler Method |
|------------|---------|----------------|
| UKEY2 Messages | Key exchange | Subclass implementation |
| OfflineFrame.PayloadTransfer | File or bytes transfer | `processFileChunk()`/`processBytesPayload()` |
| OfflineFrame.KeepAlive | Connection maintenance | Handled internally |
| OfflineFrame.Disconnection | Graceful disconnection | Handled internally |

Sources: [NearbyShare/NearbyConnection.swift:78-96](), [NearbyShare/NearbyConnection.swift:234-304]()

## Core Components and Properties

The `NearbyConnection` class maintains several important state properties:

### Cryptographic State

```mermaid
classDiagram
    class "NearbyConnection" {
        #publicKey: ECPublicKey?
        #privateKey: ECPrivateKey?
        #ukeyClientInitMsgData: Data?
        #ukeyServerInitMsgData: Data?
        #decryptKey: [UInt8]?
        #encryptKey: [UInt8]?
        #recvHmacKey: SymmetricKey?
        #sendHmacKey: SymmetricKey?
        #serverSeq: Int32
        #clientSeq: Int32
        #pinCode: String?
    }
```

Sources: [NearbyShare/NearbyConnection.swift:30-46]()

### Connection State

```mermaid
classDiagram
    class "NearbyConnection" {
        #connection: NWConnection
        #remoteDeviceInfo: RemoteDeviceInfo?
        #encryptionDone: Bool
        #payloadBuffers: [Int64:NSMutableData]
        #transferredFiles: [Int64:InternalFileInfo]
        #id: String
        #lastError: Error?
        #connectionClosed: Bool
    }
```

Sources: [NearbyShare/NearbyConnection.swift:21-28]()

## Key Methods

The `NearbyConnection` class provides several key methods that form the backbone of the connection system:

### Connection Management

- `start()`: Initializes the connection and sets up state handlers
- `disconnect()`: Gracefully closes the connection
- `sendDisconnectionAndDisconnect()`: Sends a disconnection frame before closing
- `sendKeepAlive(ack:)`: Sends a keep-alive message to maintain the connection

Sources: [NearbyShare/NearbyConnection.swift:53-66](), [NearbyShare/NearbyConnection.swift:403-449]()

### Frame Processing

- `sendFrameAsync(_:completion:)`: Sends a length-prefixed frame
- `receiveFrameAsync()`: Asynchronously receives frames
- `processReceivedFrame(frameData:)`: Abstract method implemented by subclasses to process frames
- `encryptAndSendOfflineFrame(_:completion:)`: Encrypts and sends an OfflineFrame

Sources: [NearbyShare/NearbyConnection.swift:98-203]()

### Cryptographic Operations

- `finalizeKeyExchange(peerKey:)`: Completes the UKEY2 key exchange and derives encryption keys
- `decryptAndProcessReceivedSecureMessage(_:)`: Decrypts and validates secure messages
- `hkdf(inputKeyMaterial:salt:info:outputByteCount:)`: Derives cryptographic keys using HKDF
- `pinCodeFromAuthKey(_:)`: Generates a 4-digit PIN code for user verification

Sources: [NearbyShare/NearbyConnection.swift:306-320](), [NearbyShare/NearbyConnection.swift:322-345](), [NearbyShare/NearbyConnection.swift:347-401]()

## Conclusion

The Connection System provides the foundational layer for NearDrop's secure file transfer capabilities. By implementing industry-standard cryptographic protocols like UKEY2 and AES-256-CBC with HMAC authentication, it ensures that files are transferred securely between devices. The abstract `NearbyConnection` class defines the core functionality, while platform-specific implementations handle the details of inbound and outbound transfers.

---

# Page: Inbound Connections

# Inbound Connections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NearbyShare/InboundNearbyConnection.swift](NearbyShare/InboundNearbyConnection.swift)

</details>



## Purpose and Scope

This document describes the inbound connection system in NearDrop, which handles the receiving side of Nearby Share file transfers. It details how incoming connection requests are processed, how secure channels are established, and how files are received and stored. For information about sending files to other devices, see [Outbound Connections](#3.4).

## System Overview

The inbound connection system is responsible for:
1. Accepting connection requests from remote devices
2. Establishing secure encrypted channels
3. Receiving file metadata and obtaining user consent
4. Managing the reception and storage of transferred files
5. Tracking transfer progress and handling errors

```mermaid
classDiagram
    class NearbyConnection {
        <<abstract>>
        #connection: NWConnection
        #encryptionDone: bool
        +start()
        +processReceivedFrame()
        +isServer()
    }
    
    class InboundNearbyConnection {
        -currentState: State
        +delegate: InboundNearbyConnectionDelegate
        +submitUserConsent()
        -processConnectionRequestFrame()
        -processUkey2ClientInit()
        -processFileChunk()
    }
    
    class InboundNearbyConnectionDelegate {
        <<interface>>
        +obtainUserConsent()
        +connectionWasTerminated()
    }
    
    class NearbyConnectionManager {
        +shared: NearbyConnectionManager
        -handleServiceResolved()
    }
    
    NearbyConnection <|-- InboundNearbyConnection : inherits
    InboundNearbyConnection --> InboundNearbyConnectionDelegate : notifies
    NearbyConnectionManager --> InboundNearbyConnection : creates and manages
```

Sources: [NearbyShare/InboundNearbyConnection.swift:18-45](), [NearbyShare/InboundNearbyConnection.swift:406-409]()

## Connection State Machine

The `InboundNearbyConnection` class implements a state machine to track the progress of an incoming connection through various phases. This ensures proper sequencing of the handshake, encryption setup, and file transfer operations.

```mermaid
stateDiagram-v2
    [*] --> "initial"
    "initial" --> "receivedConnectionRequest": Process connection request
    "receivedConnectionRequest" --> "sentUkeyServerInit": Send UKEY2 server init
    "sentUkeyServerInit" --> "receivedUkeyClientFinish": Process UKEY2 client finish
    "receivedUkeyClientFinish" --> "sentConnectionResponse": Send connection response
    "sentConnectionResponse" --> "sentPairedKeyResult": Process paired key encryption
    "sentPairedKeyResult" --> "receivedPairedKeyResult": Process paired key result
    "receivedPairedKeyResult" --> "waitingForUserConsent": Process introduction frame
    "waitingForUserConsent" --> "receivingFiles": User accepts
    "waitingForUserConsent" --> "disconnected": User rejects
    "receivingFiles" --> "disconnected": Transfer complete
    "disconnected" --> [*]
```

Sources: [NearbyShare/InboundNearbyConnection.swift:26-28](), [NearbyShare/InboundNearbyConnection.swift:48-73]()

## Connection Establishment

When a remote device initiates a file transfer, the following sequence takes place:

1. The remote device sends a connection request
2. The inbound connection extracts device information, including device name and type
3. The connection enters the secure key exchange process using UKEY2 protocol
4. Once the secure channel is established, the connection is ready to receive file metadata

```mermaid
sequenceDiagram
    participant Sender as "Remote Device"
    participant Receiver as "InboundNearbyConnection"
    
    Sender->>Receiver: Connection Request Frame
    Note over Receiver: Extract device info
    Receiver->>Sender: UKEY2 Server Init
    Sender->>Receiver: UKEY2 Client Finish
    Note over Receiver: Finalizes key exchange
    Receiver->>Sender: Connection Response (Accept)
    Sender->>Receiver: Paired Key Encryption Frame
    Receiver->>Sender: Paired Key Result Frame
    Sender->>Receiver: Introduction Frame (file metadata)
```

Sources: [NearbyShare/InboundNearbyConnection.swift:141-151](), [NearbyShare/InboundNearbyConnection.swift:154-190](), [NearbyShare/InboundNearbyConnection.swift:218-232](), [NearbyShare/InboundNearbyConnection.swift:235-281]()

## User Consent Flow

When file metadata is received, the system requires explicit user approval before accepting the transfer:

1. The introduction frame containing file metadata is processed
2. For each file, destination paths are prepared in the Downloads directory
3. The delegate is notified to obtain user consent, typically by displaying a notification
4. The user's decision (accept/reject) is submitted back to the connection
5. If accepted, file handles are created and the transfer begins
6. If rejected, a rejection response is sent and the connection is closed

```mermaid
sequenceDiagram
    participant Remote as "Remote Device"
    participant Connection as "InboundNearbyConnection"
    participant Delegate as "InboundNearbyConnectionDelegate"
    participant User as "User"
    participant FileSystem as "File System"
    
    Remote->>Connection: Introduction Frame (file metadata)
    Connection->>FileSystem: Prepare destination paths
    Connection->>Delegate: obtainUserConsent(metadata, device, connection)
    Delegate->>User: Show transfer notification
    User->>Delegate: Accept/Reject decision
    Delegate->>Connection: submitUserConsent(accepted)
    
    alt User Accepted
        Connection->>FileSystem: Create destination files
        Connection->>Remote: Accept Response
        Note over Connection, Remote: File transfer begins
    else User Rejected
        Connection->>Remote: Reject Response
        Connection->>Remote: Disconnection
    end
```

Sources: [NearbyShare/InboundNearbyConnection.swift:302-344](), [NearbyShare/InboundNearbyConnection.swift:346-353](), [NearbyShare/InboundNearbyConnection.swift:356-382](), [NearbyShare/InboundNearbyConnection.swift:384-396]()

## File Reception Process

After user consent is granted, the system handles file reception:

1. Destination files are created in the Downloads directory
2. Progress objects are created and published for system integration
3. File chunks are received and written to disk
4. Progress is updated as chunks arrive
5. When a file is complete, its resources are cleaned up
6. When all files are transferred, the connection is closed

### File Naming and Conflict Resolution

The system automatically handles file naming conflicts by appending a counter to filenames that already exist:
- If "document.pdf" exists, the new file will be named "document (1).pdf"
- The counter increments until a unique name is found

Sources: [NearbyShare/InboundNearbyConnection.swift:283-300](), [NearbyShare/InboundNearbyConnection.swift:99-118](), [NearbyShare/InboundNearbyConnection.swift:356-382]()

## Text and URL Handling

In addition to files, NearDrop can receive special text payloads:

1. URL links: When received, they are automatically opened in the default browser
2. Text content: Saved as a timestamped text file in the Downloads folder

Sources: [NearbyShare/InboundNearbyConnection.swift:120-139](), [NearbyShare/InboundNearbyConnection.swift:318-340]()

## Error Handling and Cleanup

The inbound connection system includes robust error handling:

1. If the connection is terminated prematurely, partially received files are deleted
2. Protocol errors result in disconnection and resource cleanup
3. When files are successfully transferred, all temporary resources are properly released

```mermaid
flowchart TD
    A["Connection Error/Termination"] --> B["handleConnectionClosure()"]
    B --> C["Set state to .disconnected"]
    C --> D["Delete partially received files"]
    D --> E["Notify delegate"]
    
    F["Protocol Error"] --> G["Disconnect"]
    G --> B
    
    H["Transfer Complete"] --> I["Close file handles"]
    I --> J["Unpublish progress"]
    J --> K["Send disconnection"]
```

Sources: [NearbyShare/InboundNearbyConnection.swift:34-45](), [NearbyShare/InboundNearbyConnection.swift:398-403]()

## Implementation Details

### Key Components

| Component | Description |
|-----------|-------------|
| `InboundNearbyConnection` | Main class handling all incoming connections |
| `State` | Enum tracking the current state of the connection |
| `InboundNearbyConnectionDelegate` | Interface for obtaining user consent and reporting connection termination |
| `InternalFileInfo` | Tracks file metadata, handles, and progress for transfers |

### Key Methods

| Method | Purpose |
|--------|---------|
| `processReceivedFrame` | Dispatches incoming data frames based on current state |
| `processFileChunk` | Handles writing incoming file chunks to disk |
| `submitUserConsent` | Allows the delegate to provide the user's decision |
| `acceptTransfer` | Prepares file resources and sends acceptance |
| `rejectTransfer` | Sends rejection and terminates connection |

Sources: [NearbyShare/InboundNearbyConnection.swift:18-404]()

### Security Considerations

The inbound connection implements several security measures:
1. UKEY2 cryptographic key exchange protocol
2. Verification of cipher commitments
3. Encrypted channel for all file transfers
4. Explicit user consent requirement before accepting any transfers

Sources: [NearbyShare/InboundNearbyConnection.swift:154-232]()

---

# Page: Outbound Connections

# Outbound Connections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NearbyShare/OutboundNearbyConnection.swift](NearbyShare/OutboundNearbyConnection.swift)

</details>



## Purpose and Scope

This document describes the outbound connection system in NearDrop, which is responsible for initiating and managing file transfers from the local device to remote devices. It covers the connection establishment process, file transfer protocol implementation, and progress tracking mechanisms. For information about receiving files from other devices, see [Inbound Connections](#3.3).

## Overview

The outbound connection system handles all aspects of sending files to other devices, including:

1. Establishing a secure connection with the recipient
2. Preparing file metadata
3. Obtaining user consent from the recipient
4. Sending file data in chunks
5. Monitoring and reporting transfer progress
6. Handling errors and cancellation requests

```mermaid
flowchart TD
    subgraph "Outbound Connection System"
        OutConn["OutboundNearbyConnection"]
        OCDelegate["OutboundNearbyConnectionDelegate"]
        FileQueue["Queue of OutgoingFileTransfer"]
    end

    subgraph "External Components"
        NCManager["NearbyConnectionManager"]
        UI["User Interface"]
        Files["Local Files"]
    end

    NCManager -->|"Creates and manages"| OutConn
    OutConn -->|"Reports events via"| OCDelegate
    OCDelegate -->|"Implemented by"| UI
    OutConn -->|"Maintains"| FileQueue
    Files -->|"Read by"| OutConn
    OutConn -->|"Encrypts and sends"| Network["Network Connection"]
```

Sources: [NearbyShare/OutboundNearbyConnection.swift:18-449]()

## Architecture

The outbound connection system is built around the `OutboundNearbyConnection` class, which inherits from the base `NearbyConnection` class. It implements a state machine pattern to manage the various stages of connection establishment and file transfer.

```mermaid
classDiagram
    class NearbyConnection {
        <<abstract>>
        #connection: NWConnection
        #encryptionDone: bool
        +start()
        +processReceivedFrame()
        +isServer()
    }
    
    class OutboundNearbyConnection {
        -currentState: State
        -urlsToSend: [URL]
        -queue: [OutgoingFileTransfer]
        -currentTransfer: OutgoingFileTransfer?
        -totalBytesToSend: Int64
        -totalBytesSent: Int64
        +delegate: OutboundNearbyConnectionDelegate?
        +init(connection, id, urlsToSend)
        +cancel()
        -sendConnectionRequest()
        -sendUkey2ClientInit()
        -sendNextFileChunk()
    }
    
    class OutgoingFileTransfer {
        +url: URL
        +payloadID: Int64
        +handle: FileHandle?
        +totalBytes: Int64
        +currentOffset: Int64
    }
    
    class OutboundNearbyConnectionDelegate {
        <<interface>>
        +outboundConnectionWasEstablished()
        +outboundConnection(transferProgress)
        +outboundConnectionTransferAccepted()
        +outboundConnection(failedWithError)
        +outboundConnectionTransferFinished()
    }
    
    NearbyConnection <|-- OutboundNearbyConnection
    OutboundNearbyConnection --> OutgoingFileTransfer : creates
    OutboundNearbyConnection --> OutboundNearbyConnectionDelegate : notifies
```

Sources: [NearbyShare/OutboundNearbyConnection.swift:18-34](), [NearbyShare/OutboundNearbyConnection.swift:435-441](), [NearbyShare/OutboundNearbyConnection.swift:443-449]()

## State Machine

The outbound connection follows a strict state machine to ensure proper protocol flow. Each state represents a different stage in the connection establishment and file transfer process.

```mermaid
stateDiagram-v2
    [*] --> initial
    initial --> sentUkeyClientInit: sendUkey2ClientInit()
    sentUkeyClientInit --> sentUkeyClientFinish: processUkey2ServerInit()
    sentUkeyClientFinish --> sentPairedKeyEncryption: processConnectionResponse()
    sentPairedKeyEncryption --> sentPairedKeyResult: processPairedKeyEncryption()
    sentPairedKeyResult --> sentIntroduction: processPairedKeyResult()
    sentIntroduction --> sendingFiles: processConsent(accept)
    sendingFiles --> [*]: All files sent
    
    sentIntroduction --> [*]: processConsent(reject)
    
    state "Any State" as any
    any --> [*]: cancel() or error
```

Sources: [NearbyShare/OutboundNearbyConnection.swift:30-32](), [NearbyShare/OutboundNearbyConnection.swift:80-126]()

## Connection Establishment

The connection establishment process follows a multi-step protocol to create a secure channel between devices.

### 1. Initial Connection Request

The process begins by sending a connection request to the remote device with basic information about the local device.

```mermaid
sequenceDiagram
    participant Sender as OutboundNearbyConnection
    participant Receiver as Remote Device
    
    Sender->>Receiver: ConnectionRequestFrame
    Note over Sender,Receiver: Includes endpoint ID, device name, and device type
```

Sources: [NearbyShare/OutboundNearbyConnection.swift:133-145]()

### 2. UKEY2 Key Exchange

Next, the UKEY2 cryptographic key exchange protocol is used to establish a secure channel.

```mermaid
sequenceDiagram
    participant Sender as OutboundNearbyConnection
    participant Receiver as Remote Device
    
    Sender->>Receiver: UKEY2 ClientInit
    Receiver->>Sender: UKEY2 ServerInit
    Sender->>Receiver: UKEY2 ClientFinish
    Note over Sender,Receiver: Secure channel established
```

Sources: [NearbyShare/OutboundNearbyConnection.swift:147-208](), [NearbyShare/OutboundNearbyConnection.swift:184-209]()

### 3. Paired Key Exchange

After the secure channel is established, additional cryptographic handshaking occurs:

```mermaid
sequenceDiagram
    participant Sender as OutboundNearbyConnection
    participant Receiver as Remote Device
    
    Sender->>Receiver: PairedKeyEncryptionFrame
    Receiver->>Sender: PairedKeyEncryptionFrame
    Sender->>Receiver: PairedKeyResultFrame
    Receiver->>Sender: PairedKeyResultFrame
```

Sources: [NearbyShare/OutboundNearbyConnection.swift:245-258]()

## File Transfer Protocol

### File Metadata Preparation

Before sending actual file data, the connection sends metadata about all files to be transferred:

1. For text/URL transfers: Sends URL metadata with type, title, and size
2. For file transfers: Sends detailed file metadata including name, size, MIME type, and file type classification

The connection creates `OutgoingFileTransfer` objects for each file and adds them to a queue for processing.

Sources: [NearbyShare/OutboundNearbyConnection.swift:260-314](), [NearbyShare/OutboundNearbyConnection.swift:435-441]()

### User Consent

The file transfer does not proceed until the receiving device provides explicit user consent:

```mermaid
sequenceDiagram
    participant Sender as OutboundNearbyConnection
    participant Receiver as Remote Device
    participant User as Receiver's User
    
    Sender->>Receiver: Introduction (file metadata)
    Receiver->>User: Displays consent prompt
    User->>Receiver: Accepts or rejects
    Receiver->>Sender: Response (accept/reject)
    
    alt Accept
        Note over Sender: Begins file transfer
    else Reject
        Note over Sender: Terminates connection
    end
```

Sources: [NearbyShare/OutboundNearbyConnection.swift:316-340]()

### File Transfer Process

For file transfers, the system sends each file in chunks:

1. Each file is read in chunks of up to 512KB
2. Each chunk is sent in a `PayloadTransferFrame` with metadata
3. A special frame with a flag is sent to signal the end of each file
4. Progress is tracked and reported through the delegate

For URL transfers, the URL string is sent as a single payload.

```mermaid
flowchart TD
    Start["Start Transfer"] --> HasMore{"More files?"}
    HasMore -->|"Yes"| GetNext["Get next file from queue"]
    HasMore -->|"No"| End["End Transfer"]
    
    GetNext --> ReadChunk["Read file chunk (512KB max)"]
    ReadChunk --> SendChunk["Send chunk as PayloadTransferFrame"]
    SendChunk --> UpdateProgress["Update progress"]
    UpdateProgress --> IsEOF{"End of file?"}
    
    IsEOF -->|"No"| ReadChunk
    IsEOF -->|"Yes"| SendEOF["Send EOF frame"]
    SendEOF --> HasMore
```

Sources: [NearbyShare/OutboundNearbyConnection.swift:342-428]()

## Error Handling and Cancellation

The outbound connection system includes robust error handling and cancellation support:

1. Users can cancel transfers by calling the `cancel()` method
2. The system handles protocol errors and notifies the delegate
3. The remote device can also cancel transfers

When a transfer is canceled, the connection:
1. Sends a cancel frame if encryption is established
2. Closes any open file handles
3. Sends a disconnection frame
4. Notifies the delegate of failure with an error

Sources: [NearbyShare/OutboundNearbyConnection.swift:53-63](), [NearbyShare/OutboundNearbyConnection.swift:128-131]()

## Delegate Protocol

The `OutboundNearbyConnectionDelegate` protocol allows the connection to notify other components about events during the transfer process:

| Method | Purpose |
|--------|---------|
| `outboundConnectionWasEstablished()` | Called when the secure connection is established |
| `outboundConnection(transferProgress:)` | Called periodically with updated transfer progress (0.0-1.0) |
| `outboundConnectionTransferAccepted()` | Called when the recipient accepts the transfer |
| `outboundConnection(failedWithError:)` | Called when an error occurs |
| `outboundConnectionTransferFinished()` | Called when all files have been transferred successfully |

Sources: [NearbyShare/OutboundNearbyConnection.swift:443-449]()

## Integration with NearbyConnectionManager

The `OutboundNearbyConnection` class is created and managed by the `NearbyConnectionManager` singleton, which handles:

1. Creating outbound connections when a user initiates a transfer
2. Providing the network connection object
3. Tracking active connections
4. Implementing the delegate interface to update the UI with progress information

For more details on how the connection manager orchestrates the entire connection process, see [NearbyConnectionManager](#3.1).

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NearDrop/AppDelegate.swift](NearDrop/AppDelegate.swift)
- [NearDrop/MainMenu.xib](NearDrop/MainMenu.xib)
- [ShareExtension/ShareViewController.swift](ShareExtension/ShareViewController.swift)

</details>



This document provides a technical overview of the NearDrop application's user interface components. NearDrop implements a minimalist macOS interface for Google's Nearby Share protocol, focusing on two primary interaction models: receiving files via the main application and sending files through the share extension. For details about the underlying connection management and protocols, see [Nearby Share Protocol](#2).

## UI Architecture Overview

NearDrop employs a two-part UI architecture common to many macOS sharing applications:

```mermaid
graph TD
    subgraph "User Interface Components"
        MainApp["Main Application UI"]
        ShareExt["Share Extension UI"]
    end
    
    subgraph "Main Application Components"
        StatusItem["Status Bar Item"]
        NotificationUI["Notification System"]
    end
    
    subgraph "Share Extension Components"
        DeviceList["Device Discovery View"]
        Progress["Transfer Progress View"]
    end
    
    MainApp --> StatusItem
    MainApp --> NotificationUI
    ShareExt --> DeviceList
    ShareExt --> Progress
    
    StatusItem -->|"Controls visibility"| NearbyConnectionManager["NearbyConnectionManager"]
    NotificationUI -->|"Shows transfer requests"| InboundConnections["Inbound Connections"]
    DeviceList -->|"Initiates transfers with"| OutboundConnections["Outbound Connections"]
    Progress -->|"Displays progress of"| OutboundConnections
```

Sources: [NearDrop/AppDelegate.swift:13-27](), [ShareExtension/ShareViewController.swift:12-106]()

## Main Application UI

The main application uses a minimalist UI approach with two primary components:

1. A status bar menu item
2. System notifications for receiving files

### Status Bar Item

The main application is implemented as a macOS menu bar app with no main window. It displays a status item in the menu bar with a custom icon that provides basic controls and status information.

```mermaid
graph TD
    subgraph "Status Bar Menu"
        MenuItem1["Visible to everyone"]
        MenuItem2["Device name: {hostname}"]
        Separator["---"]
        QuitItem["Quit NearDrop"]
    end
    
    StatusBarIcon["Menu Bar Icon"] --> MenuItem1
    StatusBarIcon --> MenuItem2
    StatusBarIcon --> Separator
    StatusBarIcon --> QuitItem
    
    QuitItem -->|"Action"| Terminate["NSApplication.terminate()"]
```

The status bar item is created during application launch and displays basic information about the device's visibility status.

Sources: [NearDrop/AppDelegate.swift:17-27]()

### Notification System

For receiving files, NearDrop relies entirely on the macOS notification system to interact with users. The app requests notification permissions at startup and registers two notification categories:

1. `INCOMING_TRANSFERS` - For incoming file transfer requests with Accept/Decline actions
2. `ERRORS` - For displaying transfer errors

```mermaid
sequenceDiagram
    participant User
    participant NearDrop as "NearDrop App"
    participant NC as "Notification Center"
    participant NM as "NearbyConnectionManager"
    
    NearDrop->>NC: "Register notification categories"
    NearDrop->>NC: "Request notification permissions"
    
    alt Permissions denied
        NC-->>NearDrop: "Permission denied"
        NearDrop->>User: "Show permissions alert"
        User->>NearDrop: "Open settings or quit"
    end
    
    NM->>NearDrop: "Incoming transfer request"
    NearDrop->>NC: "Display transfer notification with PIN"
    NC-->>User: "Show notification with Accept/Decline options"
    
    alt User accepts
        User->>NC: "Click Accept"
        NC->>NearDrop: "Notification response (Accept)"
        NearDrop->>NM: "submitUserConsent(accept: true)"
    else User declines
        User->>NC: "Click Decline"
        NC->>NearDrop: "Notification response (Decline)"
        NearDrop->>NM: "submitUserConsent(accept: false)"
    end
    
    alt Transfer completes
        NM->>NearDrop: "Transfer finished"
        NearDrop->>NC: "Remove notification"
    else Transfer fails
        NM->>NearDrop: "Transfer failed with error"
        NearDrop->>NC: "Display error notification"
        NC-->>User: "Show error details"
    end
```

When an incoming transfer is detected, the app:
1. Creates a notification with the sender's name, file information, and a PIN code for verification
2. Displays Accept/Decline actions
3. Processes the user's response to either accept or decline the transfer
4. Shows transfer outcome (success or failure)

Sources: [NearDrop/AppDelegate.swift:27-135]()

### Notification Permission Flow

Permission to display notifications is critical for the application's functionality. If permissions are denied, the app displays an alert offering to open system settings:

| Alert Property | Value |
|---------------|-------|
| Alert Style | Critical |
| Title | "Notification Permission Required" |
| Message | "NearDrop needs to be able to display notifications for incoming file transfers. Please allow notifications in System Settings." |
| Primary Button | "Open settings" |
| Secondary Button | "Quit NearDrop" |

Sources: [NearDrop/AppDelegate.swift:60-73]()

## Share Extension UI

The share extension provides a more complex interface for sending files to other devices. It consists of multiple views that guide the user through the file-sharing process.

### UI Components and Flow

```mermaid
stateDiagram-v2
    [*] --> DeviceDiscovery: "Share initiated"
    
    state DeviceDiscovery {
        [*] --> SearchingDevices: "Loading overlay visible"
        SearchingDevices --> DeviceList: "Devices found"
        DeviceList --> SearchingDevices: "All devices disappeared"
    }
    
    DeviceDiscovery --> DeviceSelected: "User selects device"
    
    state DeviceSelected {
        [*] --> Connecting: "Show progress view"
        Connecting --> PinVerification: "Connection established"
        PinVerification --> Sending: "Transfer accepted"
        Sending --> TransferComplete: "Transfer finishes"
        
        Connecting --> TransferFailed: "Connection error"
        PinVerification --> TransferRejected: "Recipient declined"
        Sending --> TransferCanceled: "Transfer canceled"
    }
    
    DeviceSelected --> [*]: "Complete or dismiss"
```

The Share Extension UI consists of the following key components:

1. **File Information Display**
   - Shows icon and name for single file
   - Shows count for multiple files
   - Custom icon based on content type

2. **Device Discovery View**
   - Collection view of discovered devices
   - Each cell shows device icon and name
   - Loading overlay when no devices found

3. **Transfer Progress View**
   - Device icon and name
   - Status message (Connecting, PIN code, Sending, etc.)
   - Progress bar for transfer status
   - Secondary icon for error states

Sources: [ShareExtension/ShareViewController.swift:18-33](), [ShareExtension/ShareViewController.swift:73-90]()

### Device Selection and Transfer UI

When the share extension is activated, it displays discovered Nearby Share devices in a grid layout. Each device is represented with an appropriate icon based on its device type (phone, tablet, or computer).

```mermaid
graph TD
    subgraph "Device Selection View"
        PhoneDevice["iPhone Device\nIcon + Name"]
        TabletDevice["iPad Device\nIcon + Name"]
        ComputerDevice["Mac Device\nIcon + Name"]
    end
    
    PhoneDevice -->|"User selects"| ProgressView
    TabletDevice -->|"User selects"| ProgressView
    ComputerDevice -->|"User selects"| ProgressView
    
    subgraph "Progress View States"
        Connecting["Connecting..."]
        PinDisplay["PIN: XXXX"]
        Sending["Sending..."]
        Complete["Transfer finished"]
        Error["Error state\n(Declined/Canceled/etc.)"]
    end
    
    ProgressView -->|"Initial state"| Connecting
    Connecting -->|"Connection established"| PinDisplay
    PinDisplay -->|"Recipient accepts"| Sending
    Sending -->|"Transfer completes"| Complete
    
    Connecting -->|"Connection fails"| Error
    PinDisplay -->|"Recipient declines"| Error
    Sending -->|"Transfer interrupted"| Error
```

The UI dynamically updates to show the current state of the transfer process, including PIN verification codes and transfer progress.

Sources: [ShareExtension/ShareViewController.swift:165-222](), [ShareExtension/ShareViewController.swift:223-243]()

### Device Icons and Visual Representation

The share extension uses system device icons to represent different device types discovered through the Nearby Share protocol:

| Device Type | Icon Path | 
|-------------|-----------|
| Phone | `/System/Library/CoreServices/CoreTypes.bundle/Contents/Resources/com.apple.iphone.icns` |
| Tablet | `/System/Library/CoreServices/CoreTypes.bundle/Contents/Resources/com.apple.ipad.icns` |
| Computer | `/System/Library/CoreServices/CoreTypes.bundle/Contents/Resources/com.apple.macbookpro-13-unibody.icns` |

These icons are displayed in both the device selection grid and the transfer progress view.

Sources: [ShareExtension/ShareViewController.swift:246-257]()

## UI-Protocol Interaction

The UI components interact with the `NearbyConnectionManager` singleton, which serves as the bridge between the user interface and the underlying Nearby Share protocol:

```mermaid
graph TD
    subgraph "UI Layer"
        AppDelegate["AppDelegate"]
        ShareVC["ShareViewController"]
    end
    
    subgraph "Protocol Layer"
        NCM["NearbyConnectionManager.shared"]
        Inbound["InboundNearbyConnection"]
        Outbound["OutboundNearbyConnection"]
    end
    
    AppDelegate -->|"mainAppDelegate = self"| NCM
    AppDelegate -->|"becomeVisible()"| NCM
    AppDelegate -->|"submitUserConsent()"| NCM
    
    ShareVC -->|"startDeviceDiscovery()"| NCM
    ShareVC -->|"stopDeviceDiscovery()"| NCM
    ShareVC -->|"startOutgoingTransfer()"| NCM
    ShareVC -->|"cancelOutgoingTransfer()"| NCM
    
    NCM -->|"obtainUserConsent()"| AppDelegate
    NCM -->|"incomingTransfer(didFinishWith:)"| AppDelegate
    
    NCM -->|"addDevice()"| ShareVC
    NCM -->|"removeDevice()"| ShareVC
    NCM -->|"connectionWasEstablished()"| ShareVC
    NCM -->|"transferProgress()"| ShareVC
```

This architecture separates the UI concerns from the protocol implementation, allowing the two primary interfaces (menu bar app and share extension) to leverage the same underlying connection manager.

Sources: [NearDrop/AppDelegate.swift:43-44](), [NearDrop/AppDelegate.swift:75-134](), [ShareExtension/ShareViewController.swift:104-108](), [ShareExtension/ShareViewController.swift:232]()

## Summary

NearDrop's user interface consists of two primary components:

1. **Main Application**: A lightweight menu bar app that provides visibility controls and receives files through system notifications
2. **Share Extension**: A more complex UI for selecting target devices and monitoring file transfer progress

Both interfaces integrate with the underlying `NearbyConnectionManager` to implement the Nearby Share protocol while providing a native macOS user experience. The application prioritizes simplicity and platform integration, using standard system UI elements like notifications and share sheets rather than custom windows.

---

# Page: Main Application

# Main Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NearDrop/AppDelegate.swift](NearDrop/AppDelegate.swift)
- [NearDrop/MainMenu.xib](NearDrop/MainMenu.xib)

</details>



The Main Application is the primary user-facing component of NearDrop, providing a minimalist interface through the macOS status bar and notification system. This page documents the architecture and functionality of the main application. For information about the Share Extension that allows sending files from other applications, see [Share Extension](#4.2).

## Overview

NearDrop's main application is designed to run unobtrusively in the background, appearing as a status bar icon in the macOS menu bar. It serves as the receiver component of the Nearby Share protocol, allowing users to accept incoming file transfers from Android and other devices. The application manages user consent through system notifications and handles the complete lifecycle of incoming file transfers.

```mermaid
graph TD
    subgraph "Main Application Components"
        AppDelegate["AppDelegate"]
        StatusBarItem["Status Bar Item"]
        NotificationSystem["Notification System"]
        UserConsentFlow["User Consent Flow"]
    end
    
    subgraph "Core System"
        NearbyConnectionManager["NearbyConnectionManager"]
    end
    
    AppDelegate -->|"Controls"| StatusBarItem
    AppDelegate -->|"Manages"| NotificationSystem
    AppDelegate -->|"Implements"| UserConsentFlow
    AppDelegate <-->|"Interfaces with\n(mainAppDelegate)"| NearbyConnectionManager
    
    User["User"] -->|"Interacts with"| StatusBarItem
    User -->|"Responds to"| NotificationSystem
    
    NearbyConnectionManager -->|"Triggers\nobtainUserConsent()"| UserConsentFlow
    UserConsentFlow -->|"Calls\nsubmitUserConsent()"| NearbyConnectionManager
```

Sources: [NearDrop/AppDelegate.swift:13-135]()

## Application Structure

The main application is structured around the `AppDelegate` class, which serves as the central controller for the application. It implements multiple protocols to handle different aspects of the application's functionality:

| Protocol | Purpose |
|----------|---------|
| `NSApplicationDelegate` | Handles application lifecycle events |
| `UNUserNotificationCenterDelegate` | Processes notification responses |
| `MainAppDelegate` | Interfaces with the NearbyConnectionManager |

When the application starts, it initializes the status bar item, sets up the notification system, and makes the device visible to nearby devices for file transfers.

Sources: [NearDrop/AppDelegate.swift:13-58]()

## Status Bar Interface

The status bar interface provides a minimal UI for users to interact with NearDrop. It consists of a menu bar icon with a dropdown menu containing basic information and controls.

```mermaid
graph TD
    subgraph "Status Bar Interface"
        StatusItem["Status Item"]
        Menu["Dropdown Menu"]
        VisibilityLabel["Visibility Status Label"]
        DeviceNameLabel["Device Name Label"]
        Separator["Separator"]
        QuitButton["Quit Button"]
    end
    
    StatusItem -->|"Contains"| Menu
    Menu -->|"Contains"| VisibilityLabel
    Menu -->|"Contains"| DeviceNameLabel
    Menu -->|"Contains"| Separator
    Menu -->|"Contains"| QuitButton
    
    QuitButton -->|"Triggers"| AppTermination["Application Termination"]
```

The status bar item is created during application launch and configured with:
- An icon image
- A dropdown menu with:
  - A label showing visibility status ("Visible to everyone")
  - A label showing the device name
  - A separator
  - A "Quit NearDrop" option

Sources: [NearDrop/AppDelegate.swift:17-26](), [NearDrop/MainMenu.xib:1-19]()

## Notification System

The notification system is a critical component of the main application, responsible for:
1. Requesting notification permissions from the user
2. Displaying notifications for incoming file transfers
3. Providing accept/decline actions for user consent
4. Showing error notifications when transfers fail

```mermaid
sequenceDiagram
    participant User
    participant AppDelegate
    participant UNUserNotificationCenter as NotificationCenter
    participant NearbyConnectionManager
    
    Note over AppDelegate: Application starts
    AppDelegate->>NotificationCenter: requestAuthorization()
    
    alt Permissions Denied
        NotificationCenter-->>AppDelegate: granted=false
        AppDelegate->>User: Show permissions alert
        User->>AppDelegate: "Open Settings" or "Quit"
        
        alt User selects "Open Settings"
            AppDelegate->>System: Open notification settings
        else User selects "Quit"
            AppDelegate->>System: Terminate application
        end
    end
    
    Note over AppDelegate: Later, incoming transfer
    NearbyConnectionManager->>AppDelegate: obtainUserConsent()
    AppDelegate->>NotificationCenter: Create and show notification
    NotificationCenter->>User: Display transfer notification
    
    User->>NotificationCenter: Select Accept or Decline
    NotificationCenter->>AppDelegate: didReceive response
    AppDelegate->>NearbyConnectionManager: submitUserConsent()
    
    alt Transfer completes with error
        NearbyConnectionManager->>AppDelegate: incomingTransfer(didFinishWith: error)
        AppDelegate->>NotificationCenter: Show error notification
    else Transfer completes successfully
        NearbyConnectionManager->>AppDelegate: incomingTransfer(didFinishWith: nil)
        AppDelegate->>NotificationCenter: Remove transfer notification
    end
```

The notification system is set up during application launch, with two notification categories:
- `INCOMING_TRANSFERS`: For displaying incoming file transfer requests with Accept and Decline actions
- `ERRORS`: For displaying error notifications when transfers fail

Sources: [NearDrop/AppDelegate.swift:27-44](), [NearDrop/AppDelegate.swift:75-134]()

## User Consent Flow

A key responsibility of the main application is obtaining and processing user consent for incoming file transfers. This flow is implemented through the notification system and consists of the following steps:

1. When a file transfer is initiated, `NearbyConnectionManager` calls `obtainUserConsent` on the `AppDelegate`
2. The `AppDelegate` creates and displays a notification with:
   - The sending device name
   - The PIN code for verification
   - File information (single file name or number of files)
   - Accept and Decline actions
3. When the user responds to the notification, the response is processed by `didReceive response` and forwarded to `NearbyConnectionManager` via `submitUserConsent`
4. When the transfer completes, `incomingTransfer(didFinishWith:)` is called to clean up and potentially show error notifications

```mermaid
graph TD
    subgraph "User Consent Data Flow"
        Consent["obtainUserConsent()"]
        Notification["Create Notification"]
        Response["didReceive response"]
        Submit["submitUserConsent()"]
        Finish["incomingTransfer(didFinishWith:)"]
    end
    
    Transfer["Incoming Transfer Request"] -->|"Triggers"| Consent
    Consent -->|"Creates"| Notification
    Notification -->|"User Responds"| Response
    Response -->|"Calls"| Submit
    Submit -->|"Accepts/Declines Transfer"| TransferProcess["Transfer Processing"]
    TransferProcess -->|"Completion"| Finish
    Finish -->|"Success/Error"| Cleanup["Clean Up Notifications"]
```

The `AppDelegate` maintains a dictionary of active incoming transfers (`activeIncomingTransfers`) to track the state of each transfer and properly handle completion and cleanup.

Sources: [NearDrop/AppDelegate.swift:84-134]()

## Integration with NearbyConnectionManager

The main application integrates with the core functionality through the `NearbyConnectionManager`. This integration is bidirectional:

1. `AppDelegate` sets itself as the `mainAppDelegate` of the `NearbyConnectionManager`
2. `NearbyConnectionManager` calls methods on the `AppDelegate` to request user consent and notify of transfer completion
3. `AppDelegate` calls methods on the `NearbyConnectionManager` to submit user decisions and initiate visibility

This design follows a delegate pattern, where the application logic is separated from the core protocol implementation.

```mermaid
classDiagram
    class AppDelegate {
        -statusItem: NSStatusItem
        -activeIncomingTransfers: [String:TransferInfo]
        +applicationDidFinishLaunching()
        +showNotificationsDeniedAlert()
        +obtainUserConsent()
        +incomingTransfer(didFinishWith:)
    }
    
    class MainAppDelegate {
        <<interface>>
        +obtainUserConsent()
        +incomingTransfer(didFinishWith:)
    }
    
    class NearbyConnectionManager {
        -mainAppDelegate: MainAppDelegate
        +shared: NearbyConnectionManager
        +becomeVisible()
        +submitUserConsent()
    }
    
    class TransferInfo {
        +device: RemoteDeviceInfo
        +transfer: TransferMetadata
    }
    
    AppDelegate ..|> MainAppDelegate : implements
    NearbyConnectionManager --> MainAppDelegate : calls
    AppDelegate --> NearbyConnectionManager : uses
    AppDelegate --> TransferInfo : manages
```

The `MainAppDelegate` protocol defines the interface that `NearbyConnectionManager` uses to communicate with the main application, ensuring a clean separation of concerns.

Sources: [NearDrop/AppDelegate.swift:13-44](), [NearDrop/AppDelegate.swift:84-106](), [NearDrop/AppDelegate.swift:137-140]()

## Application Lifecycle

The main application manages its lifecycle through the `NSApplicationDelegate` methods:

1. `applicationDidFinishLaunching`: Sets up the status bar item, notification system, and initiates device visibility
2. `applicationShouldHandleReopen`: Ensures the status bar item is visible when the application is reopened
3. `applicationWillTerminate`: Cleans up by removing all delivered notifications
4. `applicationSupportsSecureRestorableState`: Indicates support for secure state restoration

This lifecycle management ensures the application can run continuously in the background while providing a minimal interface when needed.

Sources: [NearDrop/AppDelegate.swift:17-58]()

## Error Handling

The main application handles various error scenarios, including:

1. Notification permissions denied: Shows an alert with options to open system settings or quit
2. Transfer errors: Displays error notifications with context-specific messages

Error handling is integrated into the notification system, providing users with clear feedback when issues occur.

```mermaid
graph TD
    subgraph "Error Handling Flows"
        PermissionError["Notification Permissions Denied"]
        TransferError["Transfer Error"]
    end
    
    PermissionError -->|"Triggers"| PermissionAlert["showNotificationsDeniedAlert()"]
    PermissionAlert -->|"User chooses"| OpenSettings["Open System Settings"]
    PermissionAlert -->|"User chooses"| QuitApp["Quit Application"]
    
    TransferError -->|"Triggers"| ErrorNotification["Error Notification"]
    ErrorNotification -->|"Shows"| ErrorType["Error Type and Description"]
```

The application categorizes errors and provides appropriate messages based on the error type, making troubleshooting clearer for users.

Sources: [NearDrop/AppDelegate.swift:60-72](), [NearDrop/AppDelegate.swift:108-134]()

---

# Page: Share Extension

# Share Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ShareExtension/Base.lproj/ShareViewController.xib](ShareExtension/Base.lproj/ShareViewController.xib)
- [ShareExtension/ShareViewController.swift](ShareExtension/ShareViewController.swift)

</details>



The Share Extension is a key component of NearDrop that enables users to share files and links directly from other macOS applications to nearby Android devices. This extension integrates with the system-wide Share menu, allowing users to initiate file transfers without needing to open the main NearDrop application. For information about the main application interface, see [Main Application](#4.1).

## Overview and Purpose

The Share Extension provides a streamlined interface for:
- Receiving content shared from other applications
- Discovering available nearby devices
- Selecting a target device for file transfer
- Displaying transfer progress and status

```mermaid
graph TD
    subgraph "macOS System"
        SystemShareMenu["System Share Menu"]
        OtherApps["Other Applications"]
    end

    subgraph "NearDrop Components"
        ShareExt["ShareViewController"]
        NCM["NearbyConnectionManager"]
        OutConn["OutboundNearbyConnection"]
    end

    OtherApps -->|"Shares content"| SystemShareMenu
    SystemShareMenu -->|"Activates"| ShareExt
    ShareExt -->|"Processes URLs"| ShareExt
    ShareExt -->|"Discovers devices\nstartDeviceDiscovery()"| NCM
    ShareExt -->|"Initiates transfer\nstartOutgoingTransfer()"| NCM
    NCM -->|"Creates"| OutConn
    OutConn -->|"Transfers files"| AndroidDevice["Android Device"]
    
    ShareExt -.->|"Reports progress"| User
```

Sources: [ShareExtension/ShareViewController.swift:106-107](), [ShareExtension/ShareViewController.swift:232]()

## Architecture and Components

The Share Extension consists of these main components:

1. **ShareViewController** - Core controller handling the extension's lifecycle and user interactions
2. **UI Components** - Device list, progress indicators, and status displays
3. **Integration with NearbyConnectionManager** - For device discovery and transfer management

```mermaid
classDiagram
    class ShareViewController {
        -urls: [URL]
        -foundDevices: [RemoteDeviceInfo]
        -chosenDevice: RemoteDeviceInfo?
        +urlsReady()
        +selectDevice()
        +dismissDelayed()
    }
    
    class ShareExtensionDelegate {
        +addDevice()
        +removeDevice()
        +connectionWasEstablished()
        +connectionFailed()
        +transferAccepted()
        +transferProgress()
        +transferFinished()
    }
    
    class NSCollectionViewDataSource {
        +numberOfSections()
        +numberOfItemsInSection()
        +itemForRepresentedObjectAt()
    }
    
    class DeviceListCell {
        +clickHandler: () -> Void
    }
    
    class NearbyConnectionManager {
        +startDeviceDiscovery()
        +stopDeviceDiscovery()
        +startOutgoingTransfer()
        +cancelOutgoingTransfer()
    }
    
    ShareViewController --|> NSViewController
    ShareViewController ..|> ShareExtensionDelegate
    ShareViewController ..|> NSCollectionViewDataSource
    
    ShareViewController --> DeviceListCell: "creates and configures"
    ShareViewController --> NearbyConnectionManager: "uses"
```

Sources: [ShareExtension/ShareViewController.swift:12](), [ShareExtension/ShareViewController.swift:259-280]()

## User Interface Components

The Share Extension UI consists of multiple views that are shown at different stages of the sharing process:

1. **File Information View**
   - Displays information about files/links being shared
   - Shows appropriate icon based on content type

2. **Device Discovery View**
   - Collection view of discovered nearby devices
   - Loading indicator while searching for devices
   - Informational text guiding the user

3. **Progress View**
   - Shows selected device icon and name
   - Displays progress bar for the transfer
   - Shows status messages (connecting, PIN code, progress)
   - Indicates completion or error states

Sources: [ShareExtension/Base.lproj/ShareViewController.xib:30-114](), [ShareExtension/Base.lproj/ShareViewController.xib:155-231]()

## User Flow and Operation

### 1. Initialization and Content Loading

When a user selects NearDrop from the Share menu in another application:

1. The Share Extension activates and receives input items
2. The extension loads URLs from the attachments
3. Content information is displayed to the user
4. Device discovery begins automatically

```mermaid
sequenceDiagram
    participant User
    participant SourceApp as "Source Application"
    participant ShareMenu as "System Share Menu"
    participant ShareExt as "ShareViewController"
    participant NCM as "NearbyConnectionManager"
    
    User->>SourceApp: Selects content to share
    User->>ShareMenu: Activates Share menu
    User->>ShareMenu: Selects NearDrop
    ShareMenu->>ShareExt: Activates extension
    ShareExt->>ShareExt: loadView()
    ShareExt->>ShareExt: Extract URLs from input items
    Note over ShareExt: Process URLs and prepare UI
    ShareExt->>ShareExt: urlsReady()
    ShareExt->>NCM: startDeviceDiscovery()
    NCM-->>ShareExt: addDevice() callbacks
    ShareExt->>ShareExt: Update device list UI
```

Sources: [ShareExtension/ShareViewController.swift:38-102](), [ShareExtension/ShareViewController.swift:125-148]()

### 2. Device Selection and Transfer

When the user selects a device:

1. Device discovery stops
2. Connection to the selected device is initiated
3. Progress view is shown with device information
4. Transfer process begins
5. Status updates are displayed to the user

```mermaid
sequenceDiagram
    participant User
    participant ShareExt as "ShareViewController"
    participant NCM as "NearbyConnectionManager"
    participant Android as "Android Device"
    
    User->>ShareExt: Selects device
    ShareExt->>NCM: stopDeviceDiscovery()
    ShareExt->>ShareExt: Update UI to progress view
    ShareExt->>NCM: startOutgoingTransfer()
    NCM->>Android: Establish connection
    Android-->>NCM: Connection response
    NCM-->>ShareExt: connectionWasEstablished(pinCode:)
    ShareExt->>ShareExt: Display PIN code
    
    opt User accepts on Android
        Android-->>NCM: Accept transfer
        NCM-->>ShareExt: transferAccepted()
        ShareExt->>ShareExt: Update status to "Sending..."
        loop For each file chunk
            NCM-->>ShareExt: transferProgress()
            ShareExt->>ShareExt: Update progress bar
        end
        NCM-->>ShareExt: transferFinished()
        ShareExt->>ShareExt: Update status and dismiss
    end
    
    opt User rejects or error occurs
        NCM-->>ShareExt: connectionFailed(with:)
        ShareExt->>ShareExt: Display error state
        ShareExt->>ShareExt: dismissDelayed()
    end
```

Sources: [ShareExtension/ShareViewController.swift:223-243](), [ShareExtension/ShareViewController.swift:175-222]()

## ShareExtensionDelegate Protocol

The Share Extension communicates with the core NearbyShare library through the `ShareExtensionDelegate` protocol, which provides callbacks for various events:

| Method | Purpose |
|--------|---------|
| `addDevice()` | Called when a new nearby device is discovered |
| `removeDevice()` | Called when a device is no longer available |
| `connectionWasEstablished()` | Called when a connection is established and includes the PIN code |
| `connectionFailed()` | Called when connection fails with an error |
| `transferAccepted()` | Called when the receiver accepts the transfer |
| `transferProgress()` | Called with progress updates during transfer |
| `transferFinished()` | Called when transfer completes successfully |

Sources: [ShareExtension/ShareViewController.swift:151-221]()

## Error Handling

The Share Extension handles various error scenarios:

1. **User Cancellation**
   - User can cancel at any point using the Cancel button
   - Cancels outgoing transfer if in progress

2. **Transfer Rejection**
   - Shows appropriate message when receiver declines transfer

3. **Technical Errors**
   - Displays error alerts for technical issues
   - Shows contextual error messages for specific error types (timeout, space issues, etc.)

Sources: [ShareExtension/ShareViewController.swift:117-123](), [ShareExtension/ShareViewController.swift:182-208]()

## Integration with System

The Share Extension is integrated into macOS through the standard extension mechanism and appears in the system Share menu of compatible applications. It can receive:

- File URLs from applications like Finder
- Web URLs from browsers
- Other content types that can be resolved to URLs

When a transfer completes or fails, the extension:
1. Shows a status message for a short period
2. Completes or cancels the extension request
3. Returns control to the originating application

Sources: [ShareExtension/ShareViewController.swift:41-70](), [ShareExtension/ShareViewController.swift:235-243]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NearDrop/Base.lproj/Localizable.strings](NearDrop/Base.lproj/Localizable.strings)
- [NearDrop/ja.lproj/Localizable.stringsdict](NearDrop/ja.lproj/Localizable.stringsdict)
- [NearDrop/ru.lproj/Localizable.strings](NearDrop/ru.lproj/Localizable.strings)
- [ShareExtension/ja.lproj/Localizable.strings](ShareExtension/ja.lproj/Localizable.strings)
- [ShareExtension/ja.lproj/Localizable.stringsdict](ShareExtension/ja.lproj/Localizable.stringsdict)
- [ShareExtension/ja.lproj/ShareViewController.strings](ShareExtension/ja.lproj/ShareViewController.strings)

</details>



This document outlines the internationalization (i18n) and localization (l10n) system implemented in NearDrop. It explains how the application supports multiple languages, the file structure for localized resources, and the mechanisms used to display text in the user's preferred language. For specific details about the localization implementation across the application, see [Localization System](#5.1), and for a comprehensive list of supported languages, see [Supported Languages](#5.2).

## Internationalization Architecture

NearDrop follows Apple's standard localization approach for macOS applications. The system is structured around language-specific resource bundles (`.lproj` directories) containing localized strings and interface elements.

```mermaid
graph TD
    subgraph "Code Access Points"
        NSLocalizedString["NSLocalizedString()"]
        InterfaceBuilder["Interface Builder Elements"]
    end

    subgraph "Resource Structure"
        Base["Base.lproj (Default)"]
        LanguageBundles["Language-specific .lproj"]
    end

    subgraph "Resource File Types"
        StringsFiles["Localizable.strings"]
        StringsDictFiles["Localizable.stringsdict"]
        XIBFiles["XIB Files (Interface)"]
    end

    NSLocalizedString -->|"Looks up"| StringsFiles
    NSLocalizedString -->|"Pluralization"| StringsDictFiles
    InterfaceBuilder -->|"Localized UI"| XIBFiles
    
    Base -->|"Contains"| StringsFiles
    Base -->|"Contains"| StringsDictFiles
    Base -->|"Contains"| XIBFiles
    
    LanguageBundles -->|"Override"| StringsFiles
    LanguageBundles -->|"Override"| StringsDictFiles
    LanguageBundles -->|"Override"| XIBFiles
```

Sources: [NearDrop/Base.lproj/Localizable.strings:1-41](), [NearDrop/ja.lproj/Localizable.stringsdict:1-22]()

The localization system works at two main levels:

1. **Code level**: Uses the `NSLocalizedString()` function to look up translations
2. **Interface level**: Uses localized XIB files for interface elements

When a user runs the application, the system automatically selects resources matching their preferred language.

## Localization File Types

NearDrop uses three primary file types for localization:

### 1. Localizable.strings

These files contain key-value pairs for translating text strings:

```
"KeyName" = "Translated Text";
```

For example, in the base (English) strings file:
```
"Accept" = "Accept";
```

And in the Russian localization:
```
"Accept" = "Принять";
```

Sources: [NearDrop/Base.lproj/Localizable.strings:1-41](), [NearDrop/ru.lproj/Localizable.strings:1-41]()

### 2. Localizable.stringsdict

These XML property list files handle pluralization rules, which vary across languages:

```mermaid
graph LR
    subgraph "Pluralization Logic"
        NSLocalizedString["NSLocalizedString()"] -->|"Format with count"| StringsDict["Localizable.stringsdict"]
        StringsDict -->|"Language-specific rules"| PluralForms["Plural Forms"]
        PluralForms -->|"one"| SingularForm["Singular Form"]
        PluralForms -->|"other"| PluralForm["Plural Form"]
        PluralForms -->|"Language-specific forms"| OtherForms["Other Forms (if needed)"]
    end
```

Sources: [NearDrop/ja.lproj/Localizable.stringsdict:1-22](), [ShareExtension/ja.lproj/Localizable.stringsdict:1-22]()

For example, the Japanese `.stringsdict` file defines pluralization for files:

```xml
<key>NFiles</key>
<dict>
    <key>NSStringLocalizedFormatKey</key>
    <string>%#@files@</string>
    <key>files</key>
    <dict>
        <key>NSStringFormatSpecTypeKey</key>
        <string>NSStringPluralRuleType</string>
        <key>NSStringFormatValueTypeKey</key>
        <string>d</string>
        <key>one</key>
        <string>%dつのファイル</string>
        <key>other</key>
        <string>%dつのファイル</string>
    </dict>
</dict>
```

This allows proper handling of numeric expressions with correct grammatical forms.

### 3. Localized Interface Files (.strings for XIB)

These files localize UI elements created in Interface Builder:

```
/* Class = "NSButtonCell"; title = "Cancel"; ObjectID = "6Up-t3-mwm"; */
"6Up-t3-mwm.title" = "キャンセル";
```

Sources: [ShareExtension/ja.lproj/ShareViewController.strings:1-12]()

## Localization Implementation Flow

The following diagram illustrates how localization is implemented in NearDrop, from code to user interface:

```mermaid
sequenceDiagram
    participant Code as "Source Code"
    participant System as "macOS Localization System"
    participant Resources as "Language Bundles"
    participant UI as "User Interface"
    
    Code->>System: NSLocalizedString("Accept", comment: "")
    System->>System: Determine user's preferred language
    System->>Resources: Look up "Accept" in appropriate .lproj
    alt Language bundle exists
        Resources->>System: Return localized string
    else Fallback to Base
        Resources->>System: Return string from Base.lproj
    end
    System->>UI: Display localized text
    
    Note over Code,UI: For Interface Builder elements
    Code->>System: Load XIB/Storyboard
    System->>Resources: Look up localizations for UI elements
    Resources->>UI: Apply translated labels, buttons, etc.
```

Sources: [NearDrop/Base.lproj/Localizable.strings:1-41](), [ShareExtension/ja.lproj/ShareViewController.strings:1-12]()

## Key Localization Areas

NearDrop localizes several key areas across both the main application and share extension:

| Area | Localization Scope | Example Keys |
|------|-------------------|--------------|
| UI Controls | Buttons, labels, status text | "Accept", "Decline", "Cancel" |
| Notifications | System notifications for file transfers | "DeviceSendingFiles" |
| Status Messages | Connection and transfer status | "Connecting", "Sending", "TransferFinished" |
| Error Messages | User-facing error notifications | "Error.Crypto", "NotEnoughSpace" |
| Device Information | Device details and metadata | "DeviceName", "PinCode" |

Sources: [NearDrop/Base.lproj/Localizable.strings:1-41](), [ShareExtension/ja.lproj/Localizable.strings:1-31]()

## String Format Patterns

NearDrop uses several string formatting patterns for dynamic content:

```mermaid
graph TD
    subgraph "String Format Patterns"
        SimpleParam["%@ Simple parameter"] -->|"Example"| DeviceName["DeviceName = \"Device name: %@\""]
        
        PositionalParam["%n$@ Positional parameter"] -->|"Example"| DeviceSending["DeviceSendingFiles = \"%1$@ is sending you %2$@\""]
        
        PluralizationParam["%d with stringsdict"] -->|"Example"| FileCount["NFiles pluralization"]
    end
```

Sources: [NearDrop/Base.lproj/Localizable.strings:1-41](), [NearDrop/ja.lproj/Localizable.stringsdict:1-22]()

## Resource Organization

The codebase organizes localized resources in a standardized structure across both main application and share extension targets:

```mermaid
graph TD
    subgraph "Project Structure"
        AppTarget["NearDrop App Target"]
        ShareTarget["ShareExtension Target"]
    end
    
    subgraph "Resource Bundles"
        AppBase["NearDrop/Base.lproj/"]
        AppLang["NearDrop/[lang].lproj/"]
        ShareBase["ShareExtension/Base.lproj/"]
        ShareLang["ShareExtension/[lang].lproj/"]
    end
    
    AppTarget -->|"Contains"| AppBase
    AppTarget -->|"Contains"| AppLang
    ShareTarget -->|"Contains"| ShareBase
    ShareTarget -->|"Contains"| ShareLang
    
    AppBase -->|"Default resources"| AppStrings["Localizable.strings"]
    AppBase -->|"Default resources"| AppDict["Localizable.stringsdict"]
    
    AppLang -->|"Translated resources"| LangStrings["Localizable.strings"]
    AppLang -->|"Translated resources"| LangDict["Localizable.stringsdict"]
    
    ShareBase -->|"Default resources"| ShareStrings["Localizable.strings"]
    ShareLang -->|"Translated resources"| ShareLangStrings["Localizable.strings"]
    ShareLang -->|"Interface"| ShareLangXIB["ShareViewController.strings"]
```

Sources: [NearDrop/Base.lproj/Localizable.strings:1-41](), [ShareExtension/ja.lproj/ShareViewController.strings:1-12](), [ShareExtension/ja.lproj/Localizable.strings:1-31]()

## Localization Best Practices

The NearDrop codebase follows several localization best practices:

1. **String separation**: UI text is separated from code into dedicated resource files
2. **Context comments**: Some strings include comments to provide context for translators
3. **Pluralization handling**: Proper handling of plural forms using `.stringsdict` files
4. **Format specifiers**: Consistent use of format specifiers for variables
5. **Positional parameters**: Using numbered parameters (%1$@) to support languages with different word order

Sources: [NearDrop/Base.lproj/Localizable.strings:1-41](), [NearDrop/ja.lproj/Localizable.stringsdict:1-22]()

This architecture ensures that NearDrop can be easily translated to additional languages and provides users with a native experience regardless of their preferred language.

---

# Page: Localization System

# Localization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NearDrop/Base.lproj/Localizable.strings](NearDrop/Base.lproj/Localizable.strings)
- [NearDrop/Base.lproj/Localizable.stringsdict](NearDrop/Base.lproj/Localizable.stringsdict)
- [NearDrop/it.lproj/Localizable.stringsdict](NearDrop/it.lproj/Localizable.stringsdict)
- [NearDrop/ru.lproj/Localizable.strings](NearDrop/ru.lproj/Localizable.strings)

</details>



## Purpose and Scope

This document details the localization system used in NearDrop to support multiple languages and regional settings. It covers the architecture of the localization system, implementation details, and how localized strings are managed and accessed throughout the application. For information about the specific languages supported, see [Supported Languages](#5.2).

## Localization Architecture

NearDrop implements localization using Apple's standard internationalization framework, organizing language resources into language-specific bundles and using the NSLocalizedString API for string lookup.

```mermaid
graph TD
    subgraph "App Components"
        MainApp["Main App Components"]
        ShareExt["Share Extension Components"]
        NSLocalizedString["NSLocalizedString Calls"]
    end
    
    subgraph "Localization Resources"
        LProjBundles["Language .lproj Bundles"]
        Base["Base.lproj (English)"]
        Other["Other Language Bundles"]
    end
    
    subgraph "Resource Types"
        StringsFiles["Localizable.strings Files"]
        StringsDictFiles["Localizable.stringsdict Files"]
    end
    
    MainApp -->|"Uses"| NSLocalizedString
    ShareExt -->|"Uses"| NSLocalizedString
    NSLocalizedString -->|"Looks up in"| LProjBundles
    
    LProjBundles --- Base
    LProjBundles --- Other
    
    Base -->|"Contains"| StringsFiles
    Base -->|"Contains"| StringsDictFiles
    Other -->|"Contains"| StringsFiles
    Other -->|"Contains"| StringsDictFiles
```

Sources: [NearDrop/Base.lproj/Localizable.strings](), [NearDrop/Base.lproj/Localizable.stringsdict](), [NearDrop/ru.lproj/Localizable.strings](), [NearDrop/it.lproj/Localizable.stringsdict]()

### File Structure

NearDrop's localization resources are organized into language-specific directories with `.lproj` extension:

```mermaid
flowchart LR
    subgraph "NearDrop Root"
        Base["Base.lproj"]
        IT["it.lproj"]
        RU["ru.lproj"]
        OtherLangs["Other Language Bundles"]
    end
    
    subgraph "Resource Files"
        Base --> BaseStrings["Localizable.strings"]
        Base --> BaseDict["Localizable.stringsdict"]
        
        IT --> ITStrings["Localizable.strings"]
        IT --> ITDict["Localizable.stringsdict"]
        
        RU --> RUStrings["Localizable.strings"]
        
        OtherLangs --> OtherFiles["Language-specific files"]
    end
```

Sources: [NearDrop/Base.lproj/Localizable.strings](), [NearDrop/Base.lproj/Localizable.stringsdict](), [NearDrop/ru.lproj/Localizable.strings](), [NearDrop/it.lproj/Localizable.stringsdict]()

## Implementation Details

### String Localization

The core of the localization system uses `Localizable.strings` files, which contain key-value pairs mapping string identifiers to their localized versions. Each supported language has its own version of this file.

#### Base (English) Example:

```
"Accept" = "Accept";
"Decline" = "Decline";
"DeviceName" = "Device name: %@";
"Quit" = "Quit NearDrop";
```

#### Russian Example:

```
"Accept" = "Принять";
"Decline" = "Отклонить";
"DeviceName" = "Имя устройства: %@";
"Quit" = "Завершить NearDrop";
```

The format uses the original string identifier as the key (left side) and the translated version as the value (right side). Format specifiers like `%@` or `%d` are maintained across translations.

Sources: [NearDrop/Base.lproj/Localizable.strings:2-5](), [NearDrop/ru.lproj/Localizable.strings:2-5]()

### Pluralization Support

For strings that need to handle plurality (e.g., "1 file" vs "2 files"), NearDrop uses `Localizable.stringsdict` files, which are XML property lists with rules for different plural cases:

```mermaid
graph TD
    StringsDict["Localizable.stringsdict"]
    NFilesKey["Key: NFiles"]
    FormatKey["NSStringLocalizedFormatKey"]
    FormatValue["Value: %#@files@"]
    
    PluralDict["Plural Rules Dictionary"]
    FormatType["NSStringFormatSpecTypeKey: NSStringPluralRuleType"]
    ValueType["NSStringFormatValueTypeKey: d"]
    
    OneCase["Case: one"]
    OneValue["Value: %d file"]
    
    OtherCase["Case: other"]
    OtherValue["Value: %d files"]
    
    StringsDict --> NFilesKey
    NFilesKey --> FormatKey
    NFilesKey --> PluralDict
    
    FormatKey --> FormatValue
    
    PluralDict --> FormatType
    PluralDict --> ValueType
    PluralDict --> OneCase
    PluralDict --> OtherCase
    
    OneCase --> OneValue
    OtherCase --> OtherValue
```

Sources: [NearDrop/Base.lproj/Localizable.stringsdict:5-20](), [NearDrop/it.lproj/Localizable.stringsdict:5-20]()

The stringsdict file handles different plural forms for various languages, as plural rules vary across languages. For example:

- English: "1 file" (singular), "2 files" (plural)
- Some languages have more complex rules with multiple plural forms

### String Formatting with Parameters

For strings that include variable data, format specifiers are used:

| Key | English Format | Purpose |
|-----|----------------|---------|
| `DeviceName` | `Device name: %@` | Displays a device name |
| `DeviceSendingFiles` | `%1$@ is sending you %2$@` | Shows sender and file count |
| `PinCode` | `PIN: %@` | Shows a PIN code |
| `TransferError` | `Failed to receive files from %@` | Shows error with device name |

The numbered format specifiers (`%1$@`, `%2$@`) allow changing the order of parameters in translations, which is important since different languages may have different grammatical structures.

Sources: [NearDrop/Base.lproj/Localizable.strings:8-11](), [NearDrop/ru.lproj/Localizable.strings:8-11]()

## Resource Management and Selection

The macOS localization system automatically selects the appropriate language resources based on the user's system preferences:

```mermaid
sequenceDiagram
    participant User as "User"
    participant System as "macOS System"
    participant App as "NearDrop App"
    participant Bundle as "App Bundle"
    
    User->>System: Sets language preference
    App->>System: Requests locale information
    System->>App: Returns current locale
    
    App->>Bundle: NSLocalizedString("key")
    
    alt Language bundle exists
        Bundle->>App: Returns localized string from matching .lproj
    else No matching language
        Bundle->>App: Falls back to Base.lproj
    end
    
    App->>User: Displays localized UI
```

Sources: [NearDrop/Base.lproj/Localizable.strings](), [NearDrop/ru.lproj/Localizable.strings]()

## Usage Examples

### Simple String Localization

When the application needs a localized string, it uses the `NSLocalizedString` macro:

```swift
let acceptButtonTitle = NSLocalizedString("Accept", comment: "")
let declineButtonTitle = NSLocalizedString("Decline", comment: "")
```

### Format Strings with Parameters

For strings with parameters, the localized format string is used with `String(format:)`:

```swift
// For "DeviceName" = "Device name: %@";
let deviceNameText = String(format: NSLocalizedString("DeviceName", comment: ""), deviceName)

// For "DeviceSendingFiles" = "%1$@ is sending you %2$@";
let messageText = String(format: NSLocalizedString("DeviceSendingFiles", comment: ""), 
                        senderName, 
                        String(format: NSLocalizedString("NFiles", comment: ""), fileCount))
```

### Pluralization

For pluralized strings, the system automatically uses the appropriate form from the stringsdict file:

```swift
// This will use the correct plural form from the stringsdict file
let filesCountText = String.localizedStringWithFormat(NSLocalizedString("NFiles", comment: ""), numberOfFiles)
```

Sources: [NearDrop/Base.lproj/Localizable.strings](), [NearDrop/Base.lproj/Localizable.stringsdict]()

## Notification Strings

NearDrop includes specialized localized strings for notification-related messages:

| Key | Purpose |
|-----|---------|
| `NotificationsDenied.Title` | Title for notification permission dialog |
| `NotificationsDenied.Message` | Message explaining why notifications are needed |
| `NotificationsDenied.OpenSettings` | Button text to open system settings |

These strings are crucial for the application's ability to request notification permissions to alert users about incoming file transfers.

Sources: [NearDrop/Base.lproj/Localizable.strings:22-29](), [NearDrop/ru.lproj/Localizable.strings:34-41]()

## Adding New Languages

To add support for a new language in NearDrop:

1. Create a new directory `[language_code].lproj` in the project
2. Add a `Localizable.strings` file with translated key-value pairs
3. Add a `Localizable.stringsdict` file for pluralization support if needed
4. Make sure all strings from the base localization are translated

The system will automatically use the new language resources when a user whose system is set to that language runs the application.

---

# Page: Supported Languages

# Supported Languages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NearDrop/de.lproj/Localizable.strings](NearDrop/de.lproj/Localizable.strings)
- [NearDrop/es.lproj/Localizable.strings](NearDrop/es.lproj/Localizable.strings)
- [NearDrop/ja.lproj/Localizable.strings](NearDrop/ja.lproj/Localizable.strings)
- [NearDrop/ja.lproj/Localizable.stringsdict](NearDrop/ja.lproj/Localizable.stringsdict)
- [NearDrop/ko.lproj/Localizable.strings](NearDrop/ko.lproj/Localizable.strings)
- [NearDrop/nl.lproj/Localizable.strings](NearDrop/nl.lproj/Localizable.strings)
- [NearDrop/nl.lproj/Localizable.stringsdict](NearDrop/nl.lproj/Localizable.stringsdict)
- [NearDrop/pt-PT.lproj/Localizable.strings](NearDrop/pt-PT.lproj/Localizable.strings)
- [NearDrop/pt-PT.lproj/Localizable.stringsdict](NearDrop/pt-PT.lproj/Localizable.stringsdict)
- [NearDrop/ro.lproj/Localizable.strings](NearDrop/ro.lproj/Localizable.strings)
- [NearDrop/ro.lproj/Localizable.stringsdict](NearDrop/ro.lproj/Localizable.stringsdict)
- [NearDrop/th.lproj/Localizable.strings](NearDrop/th.lproj/Localizable.strings)
- [NearDrop/uk.lproj/Localizable.strings](NearDrop/uk.lproj/Localizable.strings)
- [NearDrop/uk.lproj/Localizable.stringsdict](NearDrop/uk.lproj/Localizable.stringsdict)
- [ShareExtension/ar.lproj/Localizable.strings](ShareExtension/ar.lproj/Localizable.strings)
- [ShareExtension/ar.lproj/Localizable.stringsdict](ShareExtension/ar.lproj/Localizable.stringsdict)
- [ShareExtension/ja.lproj/Localizable.strings](ShareExtension/ja.lproj/Localizable.strings)
- [ShareExtension/ja.lproj/Localizable.stringsdict](ShareExtension/ja.lproj/Localizable.stringsdict)
- [ShareExtension/ja.lproj/ShareViewController.strings](ShareExtension/ja.lproj/ShareViewController.strings)
- [ShareExtension/nl.lproj/Localizable.strings](ShareExtension/nl.lproj/Localizable.strings)
- [ShareExtension/nl.lproj/Localizable.stringsdict](ShareExtension/nl.lproj/Localizable.stringsdict)
- [ShareExtension/nl.lproj/ShareViewController.strings](ShareExtension/nl.lproj/ShareViewController.strings)
- [ShareExtension/pt-PT.lproj/Localizable.strings](ShareExtension/pt-PT.lproj/Localizable.strings)
- [ShareExtension/pt-PT.lproj/Localizable.stringsdict](ShareExtension/pt-PT.lproj/Localizable.stringsdict)
- [ShareExtension/pt-PT.lproj/ShareViewController.strings](ShareExtension/pt-PT.lproj/ShareViewController.strings)
- [ShareExtension/ro.lproj/Localizable.strings](ShareExtension/ro.lproj/Localizable.strings)
- [ShareExtension/ro.lproj/Localizable.stringsdict](ShareExtension/ro.lproj/Localizable.stringsdict)
- [ShareExtension/ro.lproj/ShareViewController.strings](ShareExtension/ro.lproj/ShareViewController.strings)
- [ShareExtension/uk.lproj/Localizable.strings](ShareExtension/uk.lproj/Localizable.strings)
- [ShareExtension/uk.lproj/Localizable.stringsdict](ShareExtension/uk.lproj/Localizable.stringsdict)
- [ShareExtension/uk.lproj/ShareViewController.strings](ShareExtension/uk.lproj/ShareViewController.strings)

</details>



This document provides a comprehensive overview of the languages supported by NearDrop, detailing the internationalization architecture and localization status across different components of the application. For information about how the localization system is implemented, see [Localization System](#5.1).

## Overview of Language Support

NearDrop has been localized into multiple languages, providing a native experience to users across different regions. The application uses standard macOS/iOS localization methods, with resource bundles organized by language code in `.lproj` directories.

### Supported Languages Table

The following table lists all languages currently supported in NearDrop and their implementation status across different components:

| Language | Code | Main App | Share Extension | Pluralization Support | Special Features |
|----------|------|:--------:|:---------------:|:---------------------:|------------------|
| English (Base) | en | ✅ | ✅ | ✅ | Default fallback language |
| Japanese | ja | ✅ | ✅ | ✅ | CJK character support |
| Dutch | nl | ✅ | ✅ | ✅ | - |
| Spanish | es | ✅ | ✅ | ❌ | - |
| Thai | th | ✅ | ❌ | ❌ | Complex script support |
| German | de | ✅ | ❌ | ❌ | - |
| Ukrainian | uk | ✅ | ✅ | ✅ | Cyrillic script support |
| Romanian | ro | ✅ | ✅ | ✅ | - |
| Arabic | ar | ✅ | ✅ | ✅ | Right-to-left text support |
| Korean | ko | ✅ | ❌ | ❌ | CJK character support |
| Portuguese (Portugal) | pt-PT | ✅ | ✅ | ✅ | - |

Sources: [NearDrop/ja.lproj/Localizable.strings](), [ShareExtension/ja.lproj/Localizable.stringsdict](), [NearDrop/nl.lproj/Localizable.strings](), [NearDrop/es.lproj/Localizable.strings](), [NearDrop/th.lproj/Localizable.strings](), [NearDrop/de.lproj/Localizable.strings](), [NearDrop/uk.lproj/Localizable.strings](), [NearDrop/ro.lproj/Localizable.strings](), [ShareExtension/ar.lproj/Localizable.strings](), [NearDrop/ko.lproj/Localizable.strings](), [NearDrop/pt-PT.lproj/Localizable.strings]()

## Resource Organization

NearDrop's localization resources are organized by language in the standard Apple localization format.

### Language Resource Structure

```mermaid
graph TD
    subgraph "Project Structure"
        MainApp["NearDrop Application"]
        ShareExt["Share Extension"]
    end
    
    MainApp -->|Contains| MainLang["Language Resources"]
    ShareExt -->|Contains| ShareLang["Language Resources"]
    
    MainLang -->|Includes| MainLangBundles["Language Bundles<br/>(ja.lproj, nl.lproj, etc.)"]
    ShareLang -->|Includes| ShareLangBundles["Language Bundles<br/>(subset of main app)"]
    
    MainLangBundles -->|Contains| MainStrings["Localizable.strings<br/>(Key-value translations)"]
    MainLangBundles -->|May contain| MainDict["Localizable.stringsdict<br/>(Pluralization rules)"]
    
    ShareLangBundles -->|Contains| ShareStrings["Localizable.strings"]
    ShareLangBundles -->|May contain| ShareDict["Localizable.stringsdict"]
    ShareLangBundles -->|Contains| ShareUI["ShareViewController.strings<br/>(UI element translations)"]
```

Sources: [NearDrop/ja.lproj/Localizable.strings](), [ShareExtension/ja.lproj/Localizable.stringsdict](), [ShareExtension/ja.lproj/ShareViewController.strings]()

## Localization Runtime Flow

The following diagram illustrates how the localization system works at runtime, from code to displayed text:

```mermaid
sequenceDiagram
    participant App as "NearDrop Code"
    participant System as "macOS Localization System"
    participant Bundle as "Language Bundle"
    participant File as "String Resources"
    
    App->>System: NSLocalizedString("Accept", comment:)
    System->>System: Determine user's preferred language
    System->>Bundle: Select best matching language bundle
    Note over Bundle: e.g., ja.lproj for Japanese users
    Bundle->>File: Look up "Accept" in Localizable.strings
    
    alt Simple String
        File->>Bundle: Return translated string (e.g., "受け入れる")
    else Pluralized String
        Bundle->>File: Look up in Localizable.stringsdict
        File->>Bundle: Return pluralized form based on count
    end
    
    Bundle->>System: Return localized string
    System->>App: Return result to code
    App->>App: Display translated UI
```

Sources: [NearDrop/ja.lproj/Localizable.strings](), [ShareExtension/ja.lproj/Localizable.stringsdict]()

## String Format Examples

### Basic String Localization

Examples of the same string translated in different languages:

| Key | English (Base) | Japanese | German | Arabic |
|-----|----------------|----------|--------|--------|
| Accept | "Accept" | "受け入れる" | "Akzeptieren" | "قبول" |
| Decline | "Decline" | "拒否する" | "Ablehnen" | "رفض" |
| DeviceName | "Device Name: %@" | "機器名: %@" | "Gerätename: %@" | "اسم الجهاز: %@" |

Sources: [NearDrop/ja.lproj/Localizable.strings:2-5](), [NearDrop/de.lproj/Localizable.strings:2-5](), [ShareExtension/ar.lproj/Localizable.strings]()

### Pluralization Support

NearDrop uses `.stringsdict` files to handle language-specific pluralization rules. Below is an example of how the pluralization differs between languages:

#### English (2 forms)
```xml
<key>one</key>
<string>%d file</string>
<key>other</key>
<string>%d files</string>
```

#### Ukrainian (4 forms)
```xml
<key>one</key>
<string>%d файл</string>
<key>few</key>
<string>%d файли</string>
<key>many</key>
<string>%d файлів</string>
<key>other</key>
<string>%d файлів</string>
```

#### Japanese (only needs 1 form due to language rules)
```xml
<key>one</key>
<string>%dつのファイル</string>
<key>other</key>
<string>%dつのファイル</string>
```

Sources: [ShareExtension/uk.lproj/Localizable.stringsdict:15-22](), [NearDrop/ja.lproj/Localizable.stringsdict:15-19]()

## Special Language Considerations

### Right-to-Left Languages

Arabic is fully supported with right-to-left text rendering. The UI automatically adjusts layout direction based on the language's writing system.

### Complex Scripts

Languages with complex scripts such as Thai and the CJK languages (Chinese, Japanese, Korean) are properly rendered using the underlying text rendering capabilities of macOS.

### Pluralization Rules

Different languages have different pluralization rules:
- English: singular (one) and plural (other)
- Ukrainian: has one, few, many, and other forms
- Japanese: grammatically doesn't distinguish count forms the same way
- Arabic: has complex rules with six possible forms (zero, one, two, few, many, other)

Sources: [NearDrop/uk.lproj/Localizable.stringsdict](), [NearDrop/ja.lproj/Localizable.stringsdict](), [ShareExtension/ar.lproj/Localizable.stringsdict]()

## Localization Coverage

### Main Application vs. Share Extension

The main NearDrop application has more complete language coverage than the Share Extension. All supported languages are implemented in the main application, while the Share Extension supports a subset of these languages.

### Fully Localized Languages

Languages with complete localization across both main app and share extension, including pluralization support:
- English (Base)
- Japanese
- Dutch
- Romanian
- Arabic
- Portuguese (Portugal)
- Ukrainian

Sources: [NearDrop/ja.lproj/Localizable.strings](), [ShareExtension/ja.lproj/Localizable.stringsdict](), [NearDrop/nl.lproj/Localizable.strings](), [NearDrop/ro.lproj/Localizable.strings](), [ShareExtension/ar.lproj/Localizable.strings](), [NearDrop/pt-PT.lproj/Localizable.strings](), [NearDrop/uk.lproj/Localizable.strings]()

### Partially Localized Languages

Languages with partial localization (main app only or missing pluralization):
- Spanish
- Thai
- German
- Korean

Sources: [NearDrop/es.lproj/Localizable.strings](), [NearDrop/th.lproj/Localizable.strings](), [NearDrop/de.lproj/Localizable.strings](), [NearDrop/ko.lproj/Localizable.strings]()

## Localized UI Elements

The application localizes various UI elements including:
- Dialog buttons (Accept/Decline)
- Status messages
- Error messages
- Device information
- Transfer status notifications

For the Share Extension, additional localized elements include:
- ShareViewController interface elements
- Transfer progress indicators
- Connection status messages

Sources: [ShareExtension/ja.lproj/ShareViewController.strings](), [ShareExtension/ro.lproj/ShareViewController.strings:6-9]()
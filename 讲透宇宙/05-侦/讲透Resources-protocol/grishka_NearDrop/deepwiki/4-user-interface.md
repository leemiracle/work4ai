<!-- source: DeepWiki mcp.deepwiki.com · repo grishka/NearDrop · page 4 User Interface · fetched 2026-11-16 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo 1jehuang/jcode · page 13 iOS Client and Mobile Gateway · fetched 2026-11-19 -->

# iOS Client and Mobile Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ios/.gitignore](ios/.gitignore)
- [ios/Package.swift](ios/Package.swift)
- [ios/Sources/JCodeKit/CredentialStore.swift](ios/Sources/JCodeKit/CredentialStore.swift)
- [ios/Sources/JCodeKit/Pairing.swift](ios/Sources/JCodeKit/Pairing.swift)
- [ios/Sources/JCodeMobile/AppModel.swift](ios/Sources/JCodeMobile/AppModel.swift)
- [ios/Sources/JCodeMobile/Assets.xcassets/AppIcon.appiconset/AppIcon.png](ios/Sources/JCodeMobile/Assets.xcassets/AppIcon.appiconset/AppIcon.png)
- [ios/Sources/JCodeMobile/Assets.xcassets/AppIcon.appiconset/Contents.json](ios/Sources/JCodeMobile/Assets.xcassets/AppIcon.appiconset/Contents.json)
- [ios/Sources/JCodeMobile/Assets.xcassets/Contents.json](ios/Sources/JCodeMobile/Assets.xcassets/Contents.json)
- [ios/Sources/JCodeMobile/Assets.xcassets/LaunchBackground.colorset/Contents.json](ios/Sources/JCodeMobile/Assets.xcassets/LaunchBackground.colorset/Contents.json)
- [ios/Sources/JCodeMobile/Info.plist](ios/Sources/JCodeMobile/Info.plist)
- [ios/Sources/JCodeMobile/QRScannerView.swift](ios/Sources/JCodeMobile/QRScannerView.swift)
- [ios/project.yml](ios/project.yml)

</details>



The native iOS application and `JCodeKit` SDK provide remote access to `jcode` servers [ios/Sources/JCodeMobile/AppModel.swift:10-12](). While resource-intensive operations such as LLM inference, shell execution, and file manipulation occur on the host system, the iOS app enables interactive conversation, background monitoring, and approval workflows. 

For deep technical details on the SwiftUI codebase, theme engine, and TestFlight deployment, see [JCodeKit SDK and iOS App](#13.1). For details on mock gateways, test fixtures, and protocol testing, see [iOS Test Harness and Gateway Protocol](#13.2).

## System Architecture

The iOS client connects to the `jcode` server through a WebSocket gateway [ios/Sources/JCodeMobile/AppModel.swift:87-101](). Security is typically established by deploying the gateway over a private network tunnel such as Tailscale [ios/Sources/JCodeMobile/Info.plist:53-54]().

### Component Mapping

| Natural Language Concept | Code Entity / File | Responsibility |
| :--- | :--- | :--- |
| **App State Manager** | `AppModel` [ios/Sources/JCodeMobile/AppModel.swift:10-12]() | `MainActor` observable glue connecting `JCodeKit` to SwiftUI views. |
| **Credential Store** | `KeychainCredentialStore` [ios/Sources/JCodeKit/CredentialStore.swift:49-51]() | Keychain-backed secure store for pairing tokens and server hosts. |
| **QR Code Scanner** | `QRScannerView` [ios/Sources/JCodeMobile/QRScannerView.swift:5-11]() | `UIViewControllerRepresentable` wrapping `AVCaptureMetadataOutput` for pairing. |
| **Pairing Client** | `PairingClient` [ios/Sources/JCodeKit/Pairing.swift:4-15]() | Exchanges 6-digit setup codes for long-lived authentication tokens via `POST /pair` [ios/Sources/JCodeKit/Pairing.swift:3-3](). |

Sources: [ios/Sources/JCodeMobile/AppModel.swift:10-12](), [ios/Sources/JCodeMobile/QRScannerView.swift:5-11](), [ios/Sources/JCodeKit/CredentialStore.swift:49-51](), [ios/Sources/JCodeKit/Pairing.swift:4-15]()

### Architecture Flow: Client to Gateway

```mermaid
graph LR
    subgraph "Client Side (JCodeMobile)"
        V["SwiftUI Views"] --> AM["AppModel"]
        AM -- "intent" --> SR["SessionReducer"]
        AM -- "send()" --> CN["Connection"]
    end

    subgraph "Server Side"
        GW["WebSocket Gateway"]
        AR["Agent Runtime"]
        
        GW -- "NDJSON Stream" --> AR
    end

    CN -- "WebSocket Frame" --> GW
```
Sources: [ios/Sources/JCodeMobile/AppModel.swift:84-101](), [ios/Sources/JCodeMobile/AppModel.swift:175-184]()

## Gateway Pairing and Connection

Pairing links a mobile device to a host instance by scanning a terminal-rendered QR code [ios/Sources/JCodeMobile/Info.plist:42-43](). The `PairingClient` executes a `POST` request to exchange the code for an authentication token [ios/Sources/JCodeKit/Pairing.swift:29-34]().

### Pairing Sequence

```mermaid
sequenceDiagram
    participant U as UserTerminal
    participant S as jcodeServer
    participant I as QRScannerView
    participant AM as AppModel
    
    U->>S: jcode pair
    S-->>U: Display QR
    I->>I: metadataOutput()
    I->>AM: pair(gateway, code)
    AM->>S: PairingClient.pair()
    S-->>AM: Response(token)
    AM->>AM: KeychainCredentialStore.save()
    AM->>S: Connection.start()
```
Sources: [ios/Sources/JCodeMobile/QRScannerView.swift:79-92](), [ios/Sources/JCodeMobile/AppModel.swift:40-59](), [ios/Sources/JCodeKit/CredentialStore.swift:73-77](), [ios/Sources/JCodeKit/Pairing.swift:29-66]()

## Build Configuration and Project Layout

The iOS application is defined using `XcodeGen` via `project.yml`, targeting iOS 17.0+ with Swift 6 strict concurrency enabled [ios/project.yml:1-12]().

- **Target Definition**: The `JCodeMobile` target binds the binary bundle identifier `com.jcode.mobile` with the local package dependency `JCodeKit` [ios/project.yml:18-37]().
- **Permissions & URL Schemes**: `Info.plist` configures local network usage descriptions, camera access for pairing, and the `jcode://` deep-linking URL scheme [ios/Sources/JCodeMobile/Info.plist:31-54]().

Sources: [ios/project.yml:1-37](), [ios/Sources/JCodeMobile/Info.plist:1-55]()

---


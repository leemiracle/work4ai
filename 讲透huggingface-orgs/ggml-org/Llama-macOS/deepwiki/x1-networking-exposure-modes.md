<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/Llama-macOS · extra page Networking & Exposure Modes · fetched 2026-11-18 -->

# Networking & Exposure Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/Common/QRCode.swift](Llama/Common/QRCode.swift)
- [Llama/Server/LocalNetwork.swift](Llama/Server/LocalNetwork.swift)
- [Llama/Server/NetworkExposureGuard.swift](Llama/Server/NetworkExposureGuard.swift)
- [Llama/Server/NetworkIdentity.swift](Llama/Server/NetworkIdentity.swift)
- [Llama/Server/TailscaleInterface.swift](Llama/Server/TailscaleInterface.swift)

</details>



## Purpose and Scope
This document covers the networking subsystem responsible for bind address resolution, network exposure guards, identity fingerprinting, and device-to-device sharing mechanics in the Llama for macOS application. Because the underlying process (`llama-server`) lacks an authentication layer [Llama/Server/TailscaleInterface.swift:1-11](), the application implements strict safety boundaries via interface classification, network identity verification, and automatic exposure withdrawal when the machine changes physical or virtual networks [Llama/Server/NetworkExposureGuard.swift:7-15]().

---

## 1. Network Discovery & Fact Extraction (`LocalNetwork`)
The `LocalNetwork` enum provides read-only inspection of the host Mac's networking state. It avoids hardcoded interface names (such as the legacy assumption of `en0`) by querying macOS dynamic store properties and active interface flags [Llama/Server/LocalNetwork.swift:4-28]().

*   `routerAddress()`: Queries `SCDynamicStore` for `State:/Network/Global/IPv4` to resolve the default gateway IPv4 address [Llama/Server/LocalNetwork.swift:9-20]().
*   `primaryInterfaceName()`: Extracts the primary interface carrying the default route from dynamic store properties [Llama/Server/LocalNetwork.swift:26-28]().
*   `ipv4Addresses()`: Iterates over system interfaces using `getifaddrs`, filtering for active (`IFF_UP`), non-loopback (`!IFF_LOOPBACK`) IPv4 (`AF_INET`) sockets and translating them via `getnameinfo` [Llama/Server/LocalNetwork.swift:49-93]().
*   `ipAddress()`: Resolves a preferred IPv4 address, prioritizing the interface bound to the default route and falling back to a sorted stable pick if no default route exists [Llama/Server/LocalNetwork.swift:37-45]().

```mermaid
graph TD
    A["LocalNetwork.ipAddress()"] --> B["LocalNetwork.ipv4Addresses()"]
    B --> C["getifaddrs()"]
    C --> D["Filter AF_INET & IFF_UP & !IFF_LOOPBACK"]
    D --> E["getnameinfo()"]
    A --> F["LocalNetwork.primaryInterfaceName()"]
    F --> G["SCDynamicStoreCopyValue State:/Network/Global/IPv4"]
    E & G --> H["Select Primary or Sorted Fallback IP"]

    subgraph "Sources"
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
    style H fill:none
    end
```
Sources: `[Llama/Server/LocalNetwork.swift:1-94]()`

---

## 2. Tailscale Overlay Binding (`TailscaleInterface`)
To allow remote access from other devices without exposing the server to untrusted local Wi-Fi networks, the app supports binding exclusively to a Tailscale overlay interface [Llama/Server/TailscaleInterface.swift:5-11](). 

*   `isTailscaleAddress(_:)`: Validates whether an IP address belongs to the CGNAT range assigned by Tailscale (`100.64.0.0/10`) [Llama/Server/TailscaleInterface.swift:23-28]().
*   `address()`: Scans active interfaces for a `utun` prefix coupled with a valid Tailscale CGNAT address, ensuring the server never accidentally binds to a provider's carrier-grade NAT [Llama/Server/TailscaleInterface.swift:37-43]().
*   `isCurrentAddress(_:)`: Verifies whether a previously configured bind address matches the live tailnet configuration [Llama/Server/TailscaleInterface.swift:47-49]().

Sources: `[Llama/Server/TailscaleInterface.swift:1-50]()`

---

## 3. Network Identity & Fingerprinting (`NetworkIdentity`)
Because local network exposure grants access to any client on the current subnet, the app fingerprints the connected network to verify that the user's implicit trust does not automatically travel to arbitrary public or corporate networks [Llama/Server/NetworkIdentity.swift:4-16]().

*   `currentFingerprint()`: Combines the default gateway IP with its hardware (MAC) address, preventing collisions where different networks share identical gateway subnets (e.g., `192.168.1.1`) [Llama/Server/NetworkIdentity.swift:26-36]().
*   `hardwareAddress(for:)`: Queries the kernel's routing table via `sysctl` (`CTL_NET`, `PF_ROUTE`, `RTF_LLINFO`) to inspect the ARP cache for the target gateway's physical MAC address (`sockaddr_dl`) [Llama/Server/NetworkIdentity.swift:38-86]().

```mermaid
graph TD
    A["NetworkIdentity.currentFingerprint()"] --> B["LocalNetwork.routerAddress()"]
    B --> C["NetworkIdentity.hardwareAddress()"]
    C --> D["sysctl NET_RT_FLAGS RTF_LLINFO"]
    D --> E["Parse rt_msghdr & sockaddr_inarp"]
    E --> F["Match Gateway IP"]
    F --> G["Extract sockaddr_dl MAC Address"]
    G --> H["Return RouterIP|MAC Fingerprint"]

    subgraph "Sources"
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
    style H fill:none
    end
```
Sources: `[Llama/Server/NetworkIdentity.swift:1-87]()`

---

## 4. Exposure Protection & Dynamic Guard (`NetworkExposureGuard`)
The `@MainActor` `NetworkExposureGuard` monitors path connectivity via `NWPathMonitor` to automatically revoke unauthenticated network exposure when the host machine changes locations [Llama/Server/NetworkExposureGuard.swift:16-35]().

*   **Path Change Handling**: Triggers an asynchronous check 3 seconds after a path update to allow ARP entries to settle [Llama/Server/NetworkExposureGuard.swift:21-29]().
*   **Stale Tailscale Withdrawal**: If network access is configured as `.tailscale` but the stored address no longer matches live tailnet interfaces, exposure is turned off and a notification hint is posted [Llama/Server/NetworkExposureGuard.swift:51-62]().
*   **Local Network Fingerprint Check**: For `.localNetwork` exposure, compares the current network fingerprint against the granted fingerprint recorded when exposure was enabled. If they mismatch, network access is safely dropped to `.off` [Llama/Server/NetworkExposureGuard.swift:64-93]().

```mermaid
graph TD
    A["NWPathMonitor.pathUpdateHandler"] --> B["DispatchAfter 3s Link Settle"]
    B --> C["NetworkExposureGuard.check()"]
    C --> D["withdrawStaleTailscaleBind()"]
    D --> E{"UserSettings.networkAccess == .localNetwork?"}
    E -- Yes --> F["Compare currentFingerprint vs exposeToNetworkFingerprint"]
    F --> G{"Fingerprints Match?"}
    G -- No --> H["Set UserSettings.networkAccess = .off"]
    H --> Post["Post .LBShowMenuHint Notification"]
    G -- Yes --> I["Maintain Exposure State"]
    E -- No --> I

    subgraph "Sources"
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
    style H fill:none
    style Post fill:none
    style I fill:none
    end
```
Sources: `[Llama/Server/NetworkExposureGuard.swift:1-94](), [Llama/Server/TailscaleInterface.swift:1-50](), [Llama/Server/NetworkIdentity.swift:1-87]()`

---

## 5. QR Code Sharing (`QRCode`)
To simplify connecting external devices (such as mobile phones) to the running model server, the application generates scannable QR codes representing the server endpoint URI [Llama/Common/QRCode.swift:5-10]().

*   `image(for:size:dark:scale:)`: Uses CoreImage’s `CIFilter.qrCodeGenerator()` with medium error correction (`"M"`) to encode the target URL [Llama/Common/QRCode.swift:30-36]().
*   **Color Processing**: Applies `CIFilter.falseColor()` to dynamically adapt module contrast against light or dark UI surfaces without embedding a solid white background [Llama/Common/QRCode.swift:53-61]().
*   **Cropping and Scaling**: Strips the built-in quiet zone (`cropped(to:)`) and scales the rasterized output to match Retina display scale factors (`size * scale`) for sharp edge rendering [Llama/Common/QRCode.swift:67-82]().

Sources: `[Llama/Common/QRCode.swift:1-84]()`

---

## Security Implications of Exposure Modes
The application implements three primary exposure states with distinct security profiles:

1.  **Loopback (`127.0.0.1` / `localhost`)**: The server is only accessible from the local Mac. Zero external attack surface.
2.  **Tailscale (`100.64.0.0/10`)**: The server binds to the secure overlay network interface. Traffic is encrypted and authenticated at the tailnet layer, allowing remote access from authorized devices without requiring application-level credentials [Llama/Server/TailscaleInterface.swift:5-11]().
3.  **Local Network (`0.0.0.0` or local subnet IP)**: Binds to local interfaces, allowing any device on the physical subnet to query the model server. Secured dynamically via `NetworkExposureGuard` to ensure accidental exposure does not persist when changing physical locations [Llama/Server/NetworkExposureGuard.swift:7-15]().

---


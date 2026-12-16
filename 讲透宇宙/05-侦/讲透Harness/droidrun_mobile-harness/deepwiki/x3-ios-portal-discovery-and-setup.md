<!-- source: DeepWiki mcp.deepwiki.com · repo droidrun/mobile-harness · extra page iOS Portal Discovery and Setup · fetched 2026-11-13 -->

# iOS Portal Discovery and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/android/com.ebay.mobile/CARD.md](apps/android/com.ebay.mobile/CARD.md)
- [platforms/ios/GUIDE.md](platforms/ios/GUIDE.md)
- [platforms/ios/recovery/GUIDE.md](platforms/ios/recovery/GUIDE.md)

</details>



This page details the technical mechanics of discovering, probing, and initializing local iOS backends in `mobile-harness`. It covers the architectural divergence between the `ios-portal` app and the host-side `mobilerun-ios --local` server, endpoint probing logic, port forwarding via `iproxy`, and execution of environment setup scripts (`simulator.sh` and `device.sh`).

---

## 1. Architectural Distinction: `ios-portal` vs `mobilerun-ios --local`

The harness interacts with two distinct local iOS servers that expose incompatible HTTP contracts. Mistaking one for the other causes connection failures because `backend="local-ios-http"` can exclusively drive the `ios-portal` application contract.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["iOS Portal App"] --> B["Host Server CLI"]
    end
    subgraph "CodeEntitySpace"
        C["local-ios-http"] --> D["ios-portal (6643-6652)"]
        E["mobilerun-ios --local"] --> F["mobilerun-ios (8080-8089)"]
    end
    D --> G["GET /device/date"]
    D --> H["GET /state"]
    D --> I["GET /vision/screenshot"]
    F --> J["GET /version"]
    F --> K["GET /state_full"]
    F --> L["GET /screenshot"]
```
*Sources: [platforms/ios/GUIDE.md:84-97](), [platforms/ios/recovery/GUIDE.md:19-30]()*

The two implementations differ across port bindings, authentication requirements, and endpoint contracts:
* **`ios-portal` (iOS Portal App)**: Operates on ports `6643–6652` (one port per attached device). It requires no bearer token and implements endpoints such as `/device/date`, `/state`, and `/vision/screenshot` [platforms/ios/GUIDE.md:88-91](). This is the sole target for `Mobilerun(backend="local-ios-http")` [platforms/ios/GUIDE.md:16-18]().
* **`mobilerun-ios --local <udid>`**: Operates on ports `8080–8089` (one port per attached device). It speaks an Android-Portal-style contract (`/ping`, `/version`, `/state_full`, `/screenshot`) [platforms/ios/GUIDE.md:92-95](). It is token-protected if started with `--local-token` (mandatory for non-loopback binds), requiring an `Authorization: Bearer` header [platforms/ios/GUIDE.md:96-97](). `mobilerun_core` cannot drive this backend directly [platforms/ios/GUIDE.md:16-18]().

Sources: [platforms/ios/GUIDE.md:84-99](), [platforms/ios/recovery/GUIDE.md:19-30]()

---

## 2. Endpoint Probing and Server Identification

When determining the active state of local iOS endpoints, the harness executes a diagnostic port-scanning sequence across both port ranges using `curl` [platforms/ios/GUIDE.md:100-108]().

```bash
for p in $(seq 8080 8089); do curl -sS --max-time 3 -w " [%{http_code}] <- $p\n" "http://127.0.0.1:$p/version"; done
for p in $(seq 6643 6652); do curl -sS --max-time 3 -w " [%{http_code}] <- $p\n" "http://127.0.0.1:$p/device/date"; done
```
*Sources: [platforms/ios/GUIDE.md:102-105](), [platforms/ios/recovery/GUIDE.md:28-29]*

```mermaid
graph TD
    subgraph "ProbingWorkflow"
        P1["ScanPorts 8080-8089 /version"] -->|Returns iosportal prefix| R1["Identify mobilerun-ios --local"]
        P2["ScanPorts 6643-6652 /device/date"] -->|Returns JSON with date| R2["Identify ios-portal App"]
        P3["Check HTTP 401/403"] -->|GET /ping returns pong| R3["Token-Protected or Forwarded Portal"]
        P4["Process Correlation"] -->|ps ax grep xcodebuild/iproxy| R4["Determine Target UDID"]
    end
```
*Sources: [platforms/ios/GUIDE.md:112-140](), [platforms/ios/recovery/GUIDE.md:35-52]()*

### Probe Interpretation Rules
1. **`mobilerun-ios --local` detection**: A HTTP `200` response on `/version` containing a `result` field starting with `iosportal(` confirms a `--local` server instance [platforms/ios/GUIDE.md:112-114]().
2. **`ios-portal` detection**: A HTTP `200` JSON response containing a `date` field on `/device/date` confirms the Portal app [platforms/ios/GUIDE.md:115-118]().
3. **Authentication handling**: HTTP `401` or `403` responses count as a portal *only* if the same port responds to `GET /ping` with the unauthenticated `pong` envelope (both portals exempt `/ping` from auth) [platforms/ios/GUIDE.md:119-125]().
4. **Multi-Device Correlation**: Because neither `/version` nor `/device/date` exposes device UDIDs directly, multi-device hosts require process inspection via `ps` [platforms/ios/GUIDE.md:129-134]():
   ```bash
   ps ax -o pid,command | grep -E "mobilerun-ios|iproxy|xcodebuild" | grep -v grep
   ```
   * `--local` server arguments reveal target UDIDs or startup logs [platforms/ios/GUIDE.md:136-137]().
   * `iproxy` arguments reveal the forwarded Portal app port mappings [platforms/ios/GUIDE.md:137-138]().
   * `xcodebuild` arguments identify simulator names or device IDs via `-destination` parameters [platforms/ios/GUIDE.md:138-140]().

Sources: [platforms/ios/GUIDE.md:110-140](), [platforms/ios/recovery/GUIDE.md:35-67]()

---

## 3. Setup Scripts: `simulator.sh` and `device.sh`

When local portal discovery fails or no matching portal is detected for the target device, the harness executes platform-specific shell scripts located in the `ios-portal` repository [platforms/ios/recovery/GUIDE.md:70-85]().

### Simulator Setup
For iOS Simulators, invoke `simulator.sh` with the target simulator name, which starts the XCTest harness and binds to port `6643`:
```bash
cd /path/to/ios-portal
./simulator.sh "<simulator-name>"
curl -fsS http://127.0.0.1:6643/device/date
```
*Sources: [platforms/ios/recovery/GUIDE.md:72-76]()*

### Physical Device Setup and Port Forwarding (`iproxy`)
For physical iOS devices, use `device.sh` paired with `iproxy` to forward the local port over USB:
```bash
cd /path/to/ios-portal
./device.sh <device-udid>
iproxy -u <device-udid> -s 127.0.0.1 6643:6643
curl -fsS http://127.0.0.1:6643/device/date
```
*Sources: [platforms/ios/recovery/GUIDE.md:80-85]()*

### Port Collision and Conflict Rules
* If a port is occupied by another device's healthy portal, do not terminate it; instead, request a clean port assignment from the user [platforms/ios/recovery/GUIDE.md:87]().
* If the port is held by a stale process associated with the *target* device, terminate the stale process before re-running setup [platforms/ios/recovery/GUIDE.md:87]().

Sources: [platforms/ios/recovery/GUIDE.md:68-88]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo droidrun/mobile-harness · extra page iOS Recovery · fetched 2026-11-13 -->

# iOS Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/android/com.ebay.mobile/CARD.md](apps/android/com.ebay.mobile/CARD.md)
- [platforms/ios/recovery/GUIDE.md](platforms/ios/recovery/GUIDE.md)

</details>



## Purpose and Scope

This page defines the systematic failure taxonomy and recovery workflows for the iOS platform execution backend within `mobile-harness`. It covers portal triage, port collision resolution, setup recovery via `simulator.sh` and `device.sh`, XCTest session drops, state/screenshot extraction failures, action recovery loops, and app-blocked handling.

Sources: `[platforms/ios/recovery/GUIDE.md:1-102]()`

---

## Failure Classification

When interacting with iOS devices via `mobilerun_core` and the iOS Portal HTTP server, failures are categorized into distinct operational failure modes:

- **No iOS Portal**: `MOBILERUN_IOS_PORTAL_URL` is unconfigured or `/device/date` is unreachable. Requires Portal Triage followed by Setup Recovery.
- **Portal Server Exited**: Requests start failing after initial success, typically caused by an underlying XCTest runner termination or simulator crash.
- **State Extraction Failure**: `/state` returns HTTP 200, but critical state fields are missing or repeatedly empty while the target UI remains stable.
- **Screenshot Failure**: `/vision/screenshot` returns non-PNG data, zero-byte payloads, or times out.
- **Input Failure**: Action execution (`tap_node`, `type`, etc.) reports success, but the UI hierarchy and visual state do not change.
- **App Blocked**: The application has crashed, frozen, or entered an unrecoverable modal state.

Sources: `[platforms/ios/recovery/GUIDe.md:10-18]()`

---

## Portal Triage and Port Probing

A failed `/device/date` probe does not necessarily indicate the absence of a running portal server. The harness must distinguish between `mobilerun-ios --local <udid>` instances and the `ios-portal` HTTP application server by probing distinct port ranges.

### Port Range Mapping
- **`8080-8089`**: Reserved for `mobilerun-ios --local <udid>` servers. These do not expose `/device/date`, `/state`, or `/vision/screenshot`.
- **`6643-6652`**: Reserved for the companion `ios-portal` app instances.

```bash
for p in $(seq 8080 8089); do curl -sS --max-time 3 -w " [%{http_code}] <- $p\n" "http://127.0.0.1:$p/version"; done
for p in $(seq 6643 6652); do curl -sS --max-time 3 -w " [%{http_code}] <- $p\n" "http://127.0.0.1:$p/device/date"; done
```

### Process Correlation
When port bindings or service ownership are ambiguous, correlate active ports with system processes using process inspection:

```bash
ps ax -o pid,command | grep -E "mobilerun-ios|iproxy|xcodebuild"
```

- `--local` server arguments reveal target UDIDs and assigned local URLs.
- `iproxy` processes reveal the target UDID bound to a specific forwarded Portal port.
- `xcodebuild` invocations expose simulator names or device IDs within `-destination` arguments.

```mermaid
graph TD
    Start["Probe Ports"] --> ScanLocal["Scan ports 8080-8089 (/version)"]
    Start --> ScanPortal["Scan ports 6643-6652 (/device/date)"]
    ScanLocal --> CheckLocal{"Result starts with iosportal(?"}
    ScanPortal --> CheckPortal{"HTTP 200 / valid date?"}
    CheckLocal -- Yes --> MatchLocal["Identify mobilerun-ios --local instance"]
    CheckPortal -- Yes --> MatchPortal["Identify active ios-portal instance"]
    MatchLocal --> Correlate["Run ps ax / iproxy check"]
    MatchPortal --> Connect["Connect via backend=local-ios-http"]
    CheckLocal -- No --> TriageFail["Proceed to Setup Recovery"]
    CheckPortal -- No --> TriageFail
```
*Diagram 1: Portal Triage and Port Probing Data Flow*

Sources: `[platforms/ios/recovery/GUIDE.md:19-67]()`

---

## Setup Recovery

If portal triage determines that no valid portal is serving the target device, or if a stale process is wedged, execute the corresponding setup recovery procedure.

### Simulator Portal Recovery
```bash
cd /path/to/ios-portal
./simulator.sh "<simulator-name>"
curl -fsS http://127.0.0.1:6643/device/date
```

### Physical Device Portal Recovery
```bash
cd /path/to/ios-portal
./device.sh <device-udid>
iproxy -u <device-udid> -s 127.0.0.1 6643:6643
curl -fsS http://127.0.0.1:6643/device/date
```

### Port Conflict Rules
- If a port is occupied by another device's healthy portal, **do not terminate it**. Request a clean port configuration from the user.
- If the port is held by a stale process for the targeted device, terminate the stale process. Never guess or substitute a different device.

```mermaid
graph TD
    SetupStart["Initialize Setup Recovery"] --> TargetType{"Simulator or Physical?"}
    TargetType -->|Simulator| RunSim["Execute simulator.sh"]
    TargetType -->|Physical| RunDev["Execute device.sh and iproxy"]
    RunSim --> Verify["Probe http://127.0.0.1:6643/device/date"]
    RunDev --> Verify
    Verify --> VerifyCheck{"Success?"}
    VerifyCheck -- Yes --> Ready["Portal Ready for Harness Connection"]
    VerifyCheck -- No --> PortConflict{"Port in use by other device?"}
    PortConflict -- Yes --> AskUser["Prompt user for clean port assignment"]
    PortConflict -- No --> KillStale["Terminate stale process and retry"]
```
*Diagram 2: Setup Recovery Execution Flow*

Sources: `[platforms/ios/recovery/GUIDE.md:68-88]()`

---

## Action Recovery and App-Blocked Handling

When execution actions (such as tap, swipe, type, app launch, or key injection) fail to produce the expected state transition, the agent must follow a strict recovery sequence before declaring a blocker.

### Action Recovery Sequence
1. **Re-observe State**: Query the current device state via `/state`.
2. **Evaluate Context**: Verify whether an application backgrounding event or unexpected screen transition occurred.
3. **Use Accessibility Bounds**: Fall back to explicit accessibility node bounding boxes when relative coordinate tapping fails.
4. **Capture Vision Verification**: Use `/vision/screenshot` to inspect visual artifacts.
5. **Alternative Action**: Attempt exactly one alternative interaction path.
6. **Escalate**: If the interaction remains stuck, halt execution and report the precise blocking condition.

### Credential and Human-Gated Screens
If the encountered blocker involves Apple ID authentication, system passcodes, OTP inputs, API key provisioning, payment dialogs, or destructive consent prompts, consult the credentials policy guide (`core/credentials`) and prompt the user for intervention unless explicit authorization is present in the current harness context.

Sources: `[platforms/ios/recovery/GUIDE.md:89-102]()`

---


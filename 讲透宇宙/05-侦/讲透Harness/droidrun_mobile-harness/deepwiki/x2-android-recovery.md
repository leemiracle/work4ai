<!-- source: DeepWiki mcp.deepwiki.com · repo droidrun/mobile-harness · extra page Android Recovery · fetched 2026-11-13 -->

# Android Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [platforms/android/recovery/GUIDE.md](platforms/android/recovery/GUIDE.md)

</details>



## Purpose and Scope
This page defines the failure taxonomy and remediation procedures for Android platform operations within `mobile-harness`. It covers diagnostics and recovery actions for ADB connection drops, missing or unconfigured Portal packages and content providers, HTTP communication errors, authentication tokens, accessibility services, custom input method editors (IMEs), and runtime action failures.

```
+-------------------------------------------------------------------------+
|                  Natural Language Space: Failure Event                  |
|  ("No ADB", "Bad Token", "Accessibility Disabled", "Input Failed")      |
+-------------------------------------------------------------------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
|                Code Entity Space: Resolution Route & Shell              |
|  - platforms/android/recovery/GUIDE.md                                  |
|  - adb -s <serial> shell content insert                                 |
|  - adb -s <serial> shell settings put secure enabled_accessibility_...  |
|  - adb -s <serial> shell ime set                                        |
+-------------------------------------------------------------------------+
```
Sources: `platforms/android/recovery/GUIDE.md:1-90`

---

## Failure Taxonomy

When an execution step fails on an Android backend, the agent or harness inspects the error conditions and maps them to the following classification:

| Failure Mode | Indicator / Symptom | Primary Remediation |
| :--- | :--- | :--- |
| **No ADB** | `adb devices -l` missing, unauthorized, offline, or empty. | Verify device connection; request human intervention for unauthorized states. |
| **No Portal package** | `pm list packages com.mobilerun.portal` returns nothing. | Reinstall or verify Portal package deployment. |
| **No Portal provider** | Content query returns provider not found. | Verify package installation and provider manifest. |
| **No Portal HTTP** | `/ping` fails or socket port is unreachable. | Enable socket server via content provider and configure port forwarding. |
| **Bad token** | `/ping` succeeds but `/version` returns `401`. | Request valid bearer token from the operator; do not brute-force. |
| **No accessibility state** | HTTP or content provider returns accessibility unavailable/empty. | Append Portal service to `enabled_accessibility_services` and enable `accessibility_enabled`. |
| **Input failed** | Tap or type reports success, but UI state remains unchanged. | Re-observe UI tree/screenshots, handle overlays, retry alternative action. |
| **App blocked** | Permission dialog, login wall, credential screen, crash, or frozen UI. | Invoke credential gate protocols or handle application-level blocks. |

Sources: `platforms/android/recovery/GUIDE.md:10-20`

---

## ADB and Service Recovery

If ADB reports unauthorized, offline, or missing states, the harness halts execution and reports the exact serial output without guessing [platforms/android/recovery/GUIDE.md:21-23].

### Portal HTTP Socket Recovery
When the Portal package is installed but its internal HTTP socket server is disabled, execute the content provider toggle and establish port forwarding:

```bash
adb -s <serial> shell content insert --uri content://com.mobilerun.portal/toggle_socket_server --bind enabled:b:true --bind port:i:8080
adb -s <serial> forward tcp:18080 tcp:8080
```
Sources: `platforms/android/recovery/GUIDE.md:25-30`

### Accessibility Service Recovery
If accessibility checks fail, inspect current services before appending the Mobilerun service to avoid overwriting existing configurations [platforms/android/recovery/GUIDE.md:32-37]. Single-quote values and escape `$` characters as `\$` to prevent host/device shell expansion [platforms/android/recovery/GUIDE.md:41-42].

```bash
adb -s <serial> shell settings get secure enabled_accessibility_services
adb -s <serial> shell settings put secure enabled_accessibility_services '<existing-list>:com.mobilerun.portal/.service.MobilerunAccessibilityService'
adb -s <serial> shell settings put secure accessibility_enabled 1
```
Android silently drops services that are not installed, so re-reading the property is required to verify successful registration [platforms/android/recovery/GUIDE.md:50-51].

Sources: `platforms/android/recovery/GUIDE.md:32-52`

### Keyboard IME Recovery
For automated text input via the custom keyboard, record the active IME, enable the Mobilerun IME, perform input, and restore the previous IME [platforms/android/recovery/GUIDE.md:53-67]:

```bash
adb -s <serial> shell settings get secure default_input_method
adb -s <serial> shell ime enable com.mobilerun.portal/.input.MobilerunKeyboardIME
adb -s <serial> shell ime set com.mobilerun.portal/.input.MobilerunKeyboardIME

# [Perform input operations]

adb -s <serial> shell ime set '<previous-ime-id>'
```
Sources: `platforms/android/recovery/GUIDE.md:53-67`

---

## Portal HTTP and Token Recovery

HTTP communication troubleshooting involves validating endpoints sequentially:
1. **`/ping`**: If unreachable, verify base URL and network connectivity [platforms/android/recovery/GUIDE.md:69-71].
2. **`/version`**: If this returns `401 Unauthorized`, query the operator for the active bearer token [platforms/android/recovery/GUIDE.md:72-73]. Token scraping, guessing, or hardcoding is prohibited.
3. **`/state_full`**: If authentication succeeds (`/version` passes) but state retrieval fails, verify that device accessibility permissions and ADB bindings are fully provisioned [platforms/android/recovery/GUIDE.md:75-76].

Sources: `platforms/android/recovery/GUIDE.md:69-76`

---

## Action Recovery and Guardrails

When high-level UI actions (tap, type, scroll) fail, the harness follows a strict recovery flow before aborting.

```mermaid
graph TD
    A["ActionFailed"] --> B["ObserveAgain"]
    B --> C{"CheckBlocker"}
    C -->|PermissionDialogOrLogin| D["CredentialOrHumanGate"]
    C -->|NormalUITreeDrift| E["InspectBoundsOrScreenshots"]
    E --> F["TryAlternativeAction"]
    F --> G{"Success?"}
    G -->|Yes| H["ResumeExecution"]
    G -->|No| I["StopAndReportBlocker"]
    
    subgraph RecoveryFlow ["platforms/android/recovery/GUIDE.md"]
        B
        C
        E
        F
    end
```
Sources: `platforms/android/recovery/GUIDE.md:77-85`

### Credential and Human-Gated Screens
If recovery encounters a login wall, API key prompt, payment interface, account recovery flow, or destructive action consent dialog, execution halts [platforms/android/recovery/GUIDE.md:87-90]. The agent must consult the core credentials guide under `core/credentials` and request explicit human authorization unless pre-authorized [platforms/android/recovery/GUIDE.md:87-90].

Sources: `platforms/android/recovery/GUIDE.md:87-90`

---


<!-- source: DeepWiki mcp.deepwiki.com · repo droidrun/mobile-harness · page 6 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/benchmark-results.png](assets/benchmark-results.png)
- [assets/mobile-harness-logo.png](assets/mobile-harness-logo.png)

</details>



This page provides exact technical definitions, data flows, and code references for harness-specific terminology used across `mobile-harness` and `mobilerun_core`.

## Harness-Specific Terms and Definitions

### harness-root
The absolute directory path containing the primary repository files, including `AGENTS.md`, `install.md`, `UPDATE.md`, and core platform directories (`core/`, `platforms/`, `apps/`). Agents resolve the installation base relative to this path.
- **File Pointer**: `AGENTS.md:11-12`

### state-root
The working directory where mutable runtime state, virtual environments (`.venv/`), and local modifications (`local/`) are stored. By default, `<state-root>` is identical to `<harness-root>` unless overridden by an agent plugin manifest or skill configuration (`SKILL.md`).
- **File Pointer**: `AGENTS.md:11-12`, `README.md:70-71`

### app card
A modular Markdown file containing package/bundle-specific selectors, known UI flows, common traps, and navigation rules for a targeted application. Shipped cards reside under `apps/android/<package>/CARD.md` or `apps/ios/<bundle-id>/CARD.md`, while user overrides reside under `<state-root>/local/apps/`.
- **File Pointer**: `AGENTS.md:27-30`

### Portal
The Android Companion application (`com.mobilerun.portal`) installed on target devices to expose high-performance HTTP endpoints (`/ping`, `/version`, `/state_full`, `/screenshot`) alongside ADB control wrappers. Used when connecting via local HTTP backends.
- **File Pointer**: `README.md:49`, `AGENTS.md:50`

### ios-portal
The local HTTP daemon companion designed for iOS environments, operating within port range `6643-6652` to bridge automation commands to the simulator or physical device via `iproxy` or XCTest sessions.
- **File Pointer**: `README.md:50`, `AGENTS.md:52`

### Backend IDs
Strings passed to `Mobilerun.connect(backend=...)` that select the underlying device communication channel and driver implementation. Supported IDs include:
- `cloud`: Remote hosted device infrastructure via `mobilerun-sdk`.
- `local-android-adb`: Direct ADB interface for Android control.
- `local-android-http`: HTTP protocol connection targeting the Android Portal server.
- `local-ios-http`: HTTP protocol connection targeting `ios-portal`.
- **File Pointer**: `README.md:108-115`

### observe-act-verify
The mandatory execution feedback loop wherein an agent queries accessibility trees (`device.ui()` or `device.find_nodes()`), executes an interaction action (`device.tap_node()`, `device.scroll()`), and explicitly re-verifies screen state or viewport displacement before proceeding.
- **File Pointer**: `README.md:135-157`, `AGENTS.md:31`

### Credential Gate
The automated and policy-enforced stop condition triggered when an active screen displays authentication prompts, payment fields, 2FA/OTP inputs, passcodes, or destructive consent dialogs. Agents must immediately halt execution unless explicit user authorization for the exact operation is present.
- **File Pointer**: `AGENTS.md:32`, `AGENTS.md:44`

### Soft/Force Update
Update strategies governing package lifecycles. **Soft updates** preserve local state (`local/`, `.venv/`) and only run when requested or blocked by confirmed compatibility failures. **Force updates** or dependency changes require explicit user authorization and bypass existing pinned versions.
- **File Pointer**: `README.md:94-96`, `AGENTS.md:17-20`

### Capability Codes and Unsupported Operations
Runtime check patterns used via `device.capabilities` and `device.supports("<feature>")` to verify whether a connected backend supports specialized methods (such as `device.execute_script("<js>")` on cloud Chrome tabs). Incompatible executions raise `UnsupportedOperation`.
- **File Pointer**: `README.md:122-130`

---

## Architecture and Terminology Resolution Diagram

The following diagram illustrates how the runtime resolves harness components, paths, and backend targets.

```mermaid
graph TD
    UserReq["User Request"] --> AgentsMD["AGENTS.md"]
    AgentsMD --> ResolveRoot["Resolve harness-root & state-root"]
    
    subgraph "Root Context"
        ResolveRoot --> HarnessRoot["<harness-root>: AGENTS.md, core/, platforms/"]
        ResolveRoot --> StateRoot["<state-root>: .venv/, local/memory/, local/credentials/"]
    end
    
    AgentsMD --> Connect["Mobilerun.connect()"]
    
    subgraph "Backend Routing"
        Connect --> Cloud["backend='cloud'"]
        Connect --> ADB["backend='local-android-adb'"]
        Connect --> AndroidHTTP["backend='local-android-http' (Portal)"]
        Connect --> IOSHTTP["backend='local-ios-http' (ios-portal)"]
    end
    
    AndroidHTTP --> OAV["Observe-Act-Verify Loop"]
    IOSHTTP --> OAV
    ADB --> OAV
    Cloud --> OAV
    
    OAV --> CredGate["Credential Gate Check"]
    CredGate --> AppCard["App Card Resolution (apps/android/ or local/)"]
    
    Sources: AGENTS.md:11-34, README.md:105-120
```

Sources: `AGENTS.md:11-34`, `README.md:105-120`
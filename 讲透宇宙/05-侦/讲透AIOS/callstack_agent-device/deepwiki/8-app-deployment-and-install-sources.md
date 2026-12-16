<!-- source: DeepWiki mcp.deepwiki.com · repo callstack/agent-device · page 8 App Deployment and Install Sources · fetched 2026-11-16 -->

# App Deployment and Install Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/smoke-ios-run/action.yml](.github/actions/smoke-ios-run/action.yml)
- [docs/evidence/android-long-scroll-2026-10-19-results.json](docs/evidence/android-long-scroll-2026-10-19-results.json)
- [docs/evidence/android-long-scroll-2026-10-19.md](docs/evidence/android-long-scroll-2026-10-19.md)
- [packages/ad-script/src/internal/__tests__/script-utils.test.ts](packages/ad-script/src/internal/__tests__/script-utils.test.ts)
- [packages/ad-script/src/internal/__tests__/script.test.ts](packages/ad-script/src/internal/__tests__/script.test.ts)
- [packages/ad-script/src/internal/script-utils.ts](packages/ad-script/src/internal/script-utils.ts)
- [packages/ad-script/src/internal/script.ts](packages/ad-script/src/internal/script.ts)
- [packages/contracts/src/cli-flags.ts](packages/contracts/src/cli-flags.ts)
- [packages/contracts/src/client-app.ts](packages/contracts/src/client-app.ts)
- [packages/contracts/src/request-envelope.ts](packages/contracts/src/request-envelope.ts)
- [packages/daemon/src/core/context.ts](packages/daemon/src/core/context.ts)
- [packages/daemon/src/sessions/handlers/session-prepare.ts](packages/daemon/src/sessions/handlers/session-prepare.ts)
- [packages/host-kit/src/internal/diagnostics.test.ts](packages/host-kit/src/internal/diagnostics.test.ts)
- [packages/host-kit/src/internal/diagnostics.ts](packages/host-kit/src/internal/diagnostics.ts)
- [packages/host-kit/src/internal/exec-trace.test.ts](packages/host-kit/src/internal/exec-trace.test.ts)
- [packages/host-kit/src/internal/exec-trace.ts](packages/host-kit/src/internal/exec-trace.ts)
- [packages/host-kit/src/internal/exec.test.ts](packages/host-kit/src/internal/exec.test.ts)
- [packages/host-kit/src/internal/exec.ts](packages/host-kit/src/internal/exec.ts)
- [packages/maestro/package.json](packages/maestro/package.json)
- [packages/platform-android/src/deployment/native.ts](packages/platform-android/src/deployment/native.ts)
- [packages/platform-android/src/deployment/runtime.ts](packages/platform-android/src/deployment/runtime.ts)
- [packages/platform-apple/src/core/__tests__/simulator.test.ts](packages/platform-apple/src/core/__tests__/simulator.test.ts)
- [packages/platform-apple/src/core/simulator.ts](packages/platform-apple/src/core/simulator.ts)
- [packages/platform-apple/src/lifecycle-prepare-diagnostics.test.ts](packages/platform-apple/src/lifecycle-prepare-diagnostics.test.ts)
- [packages/platform-apple/src/lifecycle.ts](packages/platform-apple/src/lifecycle.ts)
- [packages/platform-apple/src/os/macos/helper-build.test.ts](packages/platform-apple/src/os/macos/helper-build.test.ts)
- [packages/platform-apple/src/readiness/runtime.test.ts](packages/platform-apple/src/readiness/runtime.test.ts)
- [packages/platform-apple/src/readiness/runtime.ts](packages/platform-apple/src/readiness/runtime.ts)
- [packages/platform-apple/src/shutdown/runtime.test.ts](packages/platform-apple/src/shutdown/runtime.test.ts)
- [packages/platform-apple/src/shutdown/runtime.ts](packages/platform-apple/src/shutdown/runtime.ts)
- [packages/platform-apple/src/simulator-state.ts](packages/platform-apple/src/simulator-state.ts)
- [packages/provider-limrun/package.json](packages/provider-limrun/package.json)
- [packages/provider-limrun/src/client-options.test.ts](packages/provider-limrun/src/client-options.test.ts)
- [packages/provision-kit/package.json](packages/provision-kit/package.json)
- [scripts/integration-progress-model.ts](scripts/integration-progress-model.ts)
- [src/client/client-normalizers.test.ts](src/client/client-normalizers.test.ts)
- [src/client/client-normalizers.ts](src/client/client-normalizers.ts)
- [src/commands/command-flags.ts](src/commands/command-flags.ts)
- [src/commands/management/app.ts](src/commands/management/app.ts)
- [src/commands/management/output.test.ts](src/commands/management/output.test.ts)
- [src/commands/management/output.ts](src/commands/management/output.ts)
- [src/commands/schema/cli-help-gestures.ts](src/commands/schema/cli-help-gestures.ts)

</details>



This page details the mechanisms for deploying applications to devices, covering local path resolution, remote artifact orchestration, and the materialization of installable binaries from various sources like URLs, local paths, and GitHub Actions artifacts.

## Overview

App deployment in `agent-device` is handled primarily through command interfaces such as `install` and `install_source` [src/commands/management/app.ts:1-24](). The system supports local filesystem paths, remote URLs, and cloud-hosted artifacts. When operating against a remote daemon, the client handles hashing, preflight checks, and artifact streaming.

### Data Flow: Local vs. Remote Deployment

The deployment pipeline adapts based on whether the client communicates with a local daemon or a remote daemon via network boundaries:

1. **Local Daemon**: The client sends the local file path directly. The daemon resolves the path and invokes platform-specific management tools (`simctl`, `adb`, etc.).
2. **Remote Daemon**:
   - **Preflight**: The client computes a hash of the local artifact and verifies cache presence.
   - **Upload**: If a cache miss occurs, the client streams the binary to the daemon upload endpoints.
   - **Execution**: The daemon tracks the uploaded asset via an artifact identifier, materializes it into a working directory, and proceeds with platform installation.

Sources: `[packages/contracts/src/cli-flags.ts:130-131]()`, `[src/commands/management/app.ts:1-24]()`

## Install Source Resolution

The installation source subsystem resolves high-level descriptors (`InstallSource`) into materialized paths (`MaterializedInstallable`) suitable for device ingestion.

### Supported Source Types
* **Path**: Local filesystem paths with home-directory expansion (`~`).
* **URL**: Downloads binaries from authorized HTTP/HTTPS endpoints.
* **GitHub Actions Artifact**: Integrates with GitHub API structures to fetch artifacts directly within CI/CD pipelines [packages/contracts/src/cli-flags.ts:130-131]().

### Security and Validation
To mitigate vulnerabilities such as Server-Side Request Forgery (SSRF), URL download validators enforce strict criteria:
* **Protocol Restrictions**: Only `http:` and `https:` schemes are permitted.
* **Network Blocking**: Rejects loopback addresses, `localhost`, and private IP blocks.
* **Trusted Services**: Specialized extraction features are restricted to vetted domains.

### Deployment Logic Flow

Title: Install Source Materialization Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserSource[""https://github.com/.../app.zip""]
    end

    subgraph "Code Entity Space"
        H["handleInstallFromSourceCommand"] -- "calls" --> R["resolveInstallSource"]
        R -- "uses" --> M["materializeInstallablePath"]
        
        M -- "if URL" --> D["downloadToTempFile"]
        M -- "if Archive" --> E["resolveInstallableCandidate"]
        
        E -- "extracts" --> ZIP["unzip / ditto"]
        
        M -- "returns" --> MAT["MaterializedInstallable"]
        
        MAT -- "passed to" --> P["prepareIosInstallArtifact / prepareAndroidInstallArtifact"]
    end

    UserSource -.-> H
```
Sources: `[packages/contracts/src/cli-flags.ts:130-131]`, `[src/commands/management/app.ts:1-24]()`

## Platform-Specific Handling

Once a binary is materialized, platform modules execute the target installation sequence.

### iOS (.ipa / .app)
* **Materialization**: Zipped archives or `.ipa` files are decompressed, locating the nested `.app` bundle [packages/platform-apple/src/lifecycle.ts:1-15]()`.
* **Installation**: Deploys via `installIosApp`, leveraging `simctl` for simulators and `devicectl` for physical hardware [packages/platform-apple/src/lifecycle.ts:78-114]()`.

### Android (.apk / .aab)
* **Bundletool**: Android App Bundles (`.aab`) are processed via `bundletool` to generate device-targeted `.apks` sets.
* **Manifest Parsing**: Extracts package identifiers directly from `AndroidManifest.xml` inside the APK structure to maintain session state accuracy.
* **Installation**: Invokes `installAndroidApp`, wrapping standard `adb install` commands.

Sources: `[packages/platform-apple/src/lifecycle.ts:1-114]`, `[packages/host-kit/src/internal/exec.ts:1-40]()`

## Remote Artifact Orchestration

Client requests handling local files leverage remote artifact helpers to ensure dependencies are synchronized before command execution.

Title: Remote Artifact Upload Sequence
```mermaid
sequenceDiagram
    participant C as AgentDeviceClient
    participant DA as daemon-artifacts.ts
    participant UC as upload-client.ts
    participant RD as Remote Daemon

    C->>DA: prepareRemoteRequestArtifacts(req)
    DA->>DA: resolveLocalInstallPath()
    DA->>UC: uploadArtifact(localPath)
    
    UC->>RD: POST /upload/preflight (hash)
    alt Cache Hit
        RD-->>UC: { ok: true, cacheHit: true, uploadId: "..." }
    else Cache Miss
        RD-->>UC: { ok: true, cacheHit: false }
        UC->>RD: POST /upload (stream bytes)
        RD-->>UC: { ok: true, uploadId: "..." }
    end
    
    UC-->>DA: uploadId
    DA-->>C: req with meta.uploadedArtifactId
    C->>RD: POST /rpc (command with uploadId)
```

### Artifact Lifecycle in Daemon
1. **Tracking**: Transferred files occupy temporary directories managed by explicit artifact identifiers.
2. **Cleanup**: Post-execution hooks guarantee temporary deployment files are purged upon command completion or failure.
3. **Retention**: Callers can request path retention options for multi-step workflows.

Sources: `[packages/host-kit/src/internal/exec.ts:1-40]`, `[packages/contracts/src/cli-flags.ts:1-50]()`

## Summary of Key Components

| Component | Responsibility | File Reference |
| :--- | :--- | :--- |
| `runCmd` | Executes local subprocesses and toolchain commands. | `[packages/host-kit/src/internal/exec.ts:160-168]()` |
| `bindAppleApplicationLifecycle` | Coordinates Apple app launch and lifecycle hooks. | `[packages/platform-apple/src/lifecycle.ts:62-114]()` |
| `normalizeInstallFromSourceResult` | Normalizes install source payloads in the client SDK. | `[src/client/client-normalizers.ts:70-95]()` |
| `openCommandMetadata` | Defines open/install command schema properties. | `[src/commands/management/app.ts:36-83]()` |

Sources: `[packages/host-kit/src/internal/exec.ts:160-168]`, `[packages/platform-apple/src/lifecycle.ts:62-114]`, `[src/client/client-normalizers.ts:70-95]`, `[src/commands/management/app.ts:36-83]()`

---


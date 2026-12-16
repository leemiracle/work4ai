<!-- source: DeepWiki mcp.deepwiki.com · repo esengine/DeepSeek-Reasonix · page 9 Remote, Cloud & Mobile Access · fetched 2026-11-13 -->

# Remote, Cloud & Mobile Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/src/i18n/en_remote.ts](desktop/frontend-next/src/i18n/en_remote.ts)
- [desktop/frontend-next/src/port/cloud_link.test.ts](desktop/frontend-next/src/port/cloud_link.test.ts)
- [desktop/frontend-next/src/port/cloud_link.ts](desktop/frontend-next/src/port/cloud_link.ts)
- [desktop/frontend-next/src/port/cloud_remote.test.ts](desktop/frontend-next/src/port/cloud_remote.test.ts)
- [desktop/frontend-next/src/port/cloud_remote.ts](desktop/frontend-next/src/port/cloud_remote.ts)
- [desktop/frontend-next/src/port/share.ts](desktop/frontend-next/src/port/share.ts)
- [desktop/frontend-next/src/ui/PhoneAccess.tsx](desktop/frontend-next/src/ui/PhoneAccess.tsx)
- [desktop/frontend-next/src/ui/PhonePop.interaction.test.tsx](desktop/frontend-next/src/ui/PhonePop.interaction.test.tsx)
- [desktop/frontend-next/src/ui/PhonePop.tsx](desktop/frontend-next/src/ui/PhonePop.tsx)
- [desktop/frontend-next/src/ui/listen.ts](desktop/frontend-next/src/ui/listen.ts)
- [desktop/frontend-next/src/ui/roots-abort-signal.test.ts](desktop/frontend-next/src/ui/roots-abort-signal.test.ts)
- [desktop/frontend-next/src/ui/roots.ts](desktop/frontend-next/src/ui/roots.ts)
- [desktop/frontend-next/wrangler.jsonc](desktop/frontend-next/wrangler.jsonc)
- [internal/frontend/serve/cloud_desktop.go](internal/frontend/serve/cloud_desktop.go)
- [internal/frontend/serve/cloud_desktop_test.go](internal/frontend/serve/cloud_desktop_test.go)
- [internal/frontend/serve/cloud_presence.go](internal/frontend/serve/cloud_presence.go)
- [internal/frontend/serve/cloud_presence_test.go](internal/frontend/serve/cloud_presence_test.go)
- [internal/frontend/serve/cloud_tasks.go](internal/frontend/serve/cloud_tasks.go)
- [internal/frontend/serve/cloud_tasks_test.go](internal/frontend/serve/cloud_tasks_test.go)
- [internal/frontend/serve/device_share.go](internal/frontend/serve/device_share.go)
- [internal/platform/account/remote.go](internal/platform/account/remote.go)
- [internal/platform/account/remote_test.go](internal/platform/account/remote_test.go)
- [internal/platform/remotecloud/gateway_binding_test.go](internal/platform/remotecloud/gateway_binding_test.go)
- [internal/platform/remotecloud/host.go](internal/platform/remotecloud/host.go)
- [internal/platform/remotecloud/host_test.go](internal/platform/remotecloud/host_test.go)
- [internal/platform/remotecloud/relay_link.go](internal/platform/remotecloud/relay_link.go)
- [internal/platform/remotecloud/relay_link_test.go](internal/platform/remotecloud/relay_link_test.go)
- [internal/platform/remotecloud/upload.go](internal/platform/remotecloud/upload.go)
- [internal/platform/remotecloud/upload_test.go](internal/platform/remotecloud/upload_test.go)

</details>



## Purpose and Scope

The Remote, Cloud & Mobile Access subsystem extends Reasonix beyond local execution, enabling developers to run and control agents across remote SSH infrastructure, securely access active Studio instances through the cloud relay network, share workspaces with mobile devices, and run the system natively via the Android mobile shell. This parent page provides a high-level architectural overview of remote SSH host bootstrapping, encrypted cloud relay tunneling, device sharing, and mobile integration.

For comprehensive technical implementation details, refer to the child pages:
- [SSH Transport & Remote Bootstrap](#9.1) — Host resolution, authentication, shell bootstrap, workspace resolution, and SFTP access.
- [Cloud Relay, Device Share & Remote UI](#9.2) — Relay links, end-to-end encryption, QR pairing, proxying through `CloudDesktop`, and remote UI components (`PhonePop`, `PhoneAccess`).
- [Android Mobile Shell](#9.3) — Gradle application embedding the Go kernel as `libreasonix.so`, build chain, and mobile pairing.

---

## SSH Transport & Remote Bootstrap

The remote infrastructure relies on internal platform packages to handle SSH connectivity, host key verification, environment detection, and detached process supervision. When connecting to a remote machine, bootstrap routines inspect the target operating system (supporting both POSIX and Windows environments), locate or automatically install the `reasonix` binary, and launch a detached background serve process bound to a loopback address with a file-based pre-shared token. Workspace paths are normalized securely across platforms to account for differing path conventions and home directory structures.

**Natural Language to Code Entity: Remote SSH Bootstrap & Workspace Resolution**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        direction TB
        "RemoteHostDetection"["Remote Host OS Detection"]
        "ServiceBootstrap"["Detached Serve Bootstrap & Reuse"]
        "WorkspacePathResolution"["Workspace Path Normalization"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        "remoteFor"["remoteFor (internal/platform/remote/bootstrap/remoteos.go:48-59)"]
        "EnsureServe"["EnsureServe (internal/platform/remote/bootstrap/bootstrap.go:118-141)"]
        "resolveWorkspace"["resolveWorkspace (internal/platform/remote/bootstrap/resolve_workspace_test.go:5-44)"]
    end

    "RemoteHostDetection" --> "remoteFor"
    "ServiceBootstrap" --> "EnsureServe"
    "WorkspacePathResolution" --> "resolveWorkspace"
```
Sources: [internal/platform/remote/bootstrap/remoteos.go:48-59](), [internal/platform/remote/bootstrap/bootstrap.go:118-141](), [internal/platform/remote/bootstrap/resolve_workspace_test.go:5-44]()

For details on host resolution, authentication credentials, SFTP filesystem mounting, and hardening, see [SSH Transport & Remote Bootstrap](#9.1).

---

## Cloud Relay, Device Share & Remote UI

The cloud relay subsystem (`internal/platform/remotecloud`) establishes an end-to-end encrypted WebSocket tunnel between signed-in Studio instances and the Reasonix message gateway (`wss://remote.reasonix.io`) [internal/platform/remotecloud/host.go:1-28](). The `Host` struct manages client identity registration, session encryption via `encryptedChannel`, and command dispatch [desktop/frontend-next/src/port/cloud_remote.ts:103-147](). Inbound UI requests from mobile devices or web browsers are filtered and safely executed against the local HTTP serve hub through `CloudDesktop`, ensuring live streaming routes are blocked while device-safe API surfaces remain accessible [internal/frontend/serve/cloud_desktop.go:50-80](). Additionally, `DeviceShare` manages local network access, pairing states, and device registries [internal/frontend/serve/device_share.go:39-65]().

**Natural Language to Code Entity: Cloud Relay & Device Reach**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        direction TB
        "EncryptedRelayClient"["Encrypted Gateway Host Client"]
        "SafeDesktopSurface"["Device-Safe Desktop Proxy"]
        "DeviceSharingService"["Local Device Share & Registry"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        "Host"["Host (internal/platform/remotecloud/host.go:57-73)"]
        "CloudDesktop"["CloudDesktop (internal/frontend/serve/cloud_desktop.go:50-80)"]
        "DeviceShare"["DeviceShare (internal/frontend/serve/device_share.go:39-65)"]
    end

    "EncryptedRelayClient" --> "Host"
    "SafeDesktopSurface" --> "CloudDesktop"
    "DeviceSharingService" --> "DeviceShare"
```
Sources: [internal/platform/remotecloud/host.go:57-73](), [internal/frontend/serve/cloud_desktop.go:50-80](), [internal/frontend/serve/device_share.go:39-65]()

For complete details on QR pairing, relay links, presence reporting, and frontend UI components like `PhonePop`, see [Cloud Relay, Device Share & Remote UI](#9.2).

---

## Android Mobile Shell

The Android mobile shell embeds the core Go engine as a shared library (`libreasonix.so`) within an Android Gradle application package. It boots the kernel locally on the mobile device and serves the shared `frontend-next` web interface inside a mobile container. The build chain compiles the Go kernel, syncs frontend assets, and packages release builds subject to SDK/JDK toolchain requirements and build input guards. Users can pair their mobile app with desktop instances over SSH or cloud relay.

For build instructions, NDK/SDK configuration, and mobile pairing specifics, see [Android Mobile Shell](#9.3).

---


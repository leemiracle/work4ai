<!-- source: DeepWiki mcp.deepwiki.com · repo trycua/cua · page 12 Cua Spaces Platform · fetched 2026-11-19 -->

# Cua Spaces Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-installers.yml](.github/workflows/ci-installers.yml)
- [.github/workflows/docs-compile-lanes.yml](.github/workflows/docs-compile-lanes.yml)
- [.release-please-manifest.json](.release-please-manifest.json)
- [apps/cua-spaces-desktop/package.json](apps/cua-spaces-desktop/package.json)
- [apps/cua-spaces-macos/CHANGELOG.md](apps/cua-spaces-macos/CHANGELOG.md)
- [apps/cua-spaces-macos/Support/Info.plist](apps/cua-spaces-macos/Support/Info.plist)
- [apps/cua-spaces-macos/VERSION](apps/cua-spaces-macos/VERSION)
- [apps/cua-spaces-web/src/bridge/join.ts](apps/cua-spaces-web/src/bridge/join.ts)
- [apps/cua-spaces/package.json](apps/cua-spaces/package.json)
- [apps/cua-spaces/src-tauri/Cargo.lock](apps/cua-spaces/src-tauri/Cargo.lock)
- [apps/cua-spaces/src-tauri/Cargo.toml](apps/cua-spaces/src-tauri/Cargo.toml)
- [apps/cua-spaces/src-tauri/tauri.conf.json](apps/cua-spaces/src-tauri/tauri.conf.json)
- [apps/cua-spaces/src/components/InstallerFlow.tsx](apps/cua-spaces/src/components/InstallerFlow.tsx)
- [apps/cua-spaces/src/model/onboarding.ts](apps/cua-spaces/src/model/onboarding.ts)
- [docs/code-block-policy.json](docs/code-block-policy.json)
- [docs/content/docs/cua-sdk/guides/desktop.mdx](docs/content/docs/cua-sdk/guides/desktop.mdx)
- [docs/content/docs/cua-sdk/guides/meta.json](docs/content/docs/cua-sdk/guides/meta.json)
- [docs/content/docs/cua-sdk/guides/own-harness.mdx](docs/content/docs/cua-sdk/guides/own-harness.mdx)
- [docs/content/docs/cua-sdk/index.mdx](docs/content/docs/cua-sdk/index.mdx)
- [docs/content/docs/spaces/index.mdx](docs/content/docs/spaces/index.mdx)
- [docs/public/img/cua-sdk/own-harness-screen.png](docs/public/img/cua-sdk/own-harness-screen.png)

</details>



Cua Spaces provides full desktop environments for both human users and AI agents. This platform encompasses desktop applications for user interaction, a daemon running within the virtual machines (VMs) to expose desktop functionalities, and a relay service for secure device enrollment and communication. This page offers a high-level overview of these components, with detailed technical information available in their respective child pages.

## Cua Spaces Applications

The Cua Spaces applications are the primary user-facing interfaces for managing and interacting with Spaces. These applications are built for different operating systems to provide a native and intuitive experience.

The Tauri/TypeScript application, located at `apps/cua-spaces` [apps/cua-spaces/src-tauri/tauri.conf.json:1-121](), serves as a cross-platform prototype, offering a notch fleet portal and viewers. It integrates with the core Cua SDK to manage Spaces, streams, files, and agents [apps/cua-spaces/src-tauri/Cargo.toml:48-57](). The application also includes features like Teleport for moving signed-in apps into a Space [apps/cua-spaces/src-tauri/Cargo.toml:66-67]() and Keyvault integration for secure credential management [apps/cua-spaces/src-tauri/Cargo.toml:72-73]().

For macOS users, a dedicated SwiftUI application, `apps/cua-spaces-macos`, provides a highly optimized native experience. This application shares core view models and state machines with the Tauri app, covering functionalities such as Spaces listing, new Space creation, Teleport, Keyvault, onboarding, and the notch interface [apps/cua-spaces/src-tauri/Cargo.toml:69-71](). It also handles host setup, including service installation and relay registration [apps/cua-spaces/src-tauri/Cargo.toml:77-78](). The macOS app is responsible for driving Cua Spaces releases and manages its own versioning [apps/cua-spaces-macos/CHANGELOG.md:3-8]() as seen in its `VERSION` file [apps/cua-spaces-macos/VERSION:1]().

An Electron-based desktop application, `apps/cua-spaces-desktop`, also exists, providing a desktop shell for Cua Spaces [apps/cua-spaces-desktop/package.json:7](). This application uses `electron-updater` for updates and integrates with Sentry for error reporting [apps/cua-spaces-desktop/package.json:32-33]().

For details on the application architecture, UI components, and release workflows, see [Cua Spaces Applications](#12.1).

Sources:
- [apps/cua-spaces/src-tauri/tauri.conf.json:1-121]()
- [apps/cua-spaces/src-tauri/Cargo.toml:48-57]()
- [apps/cua-spaces/src-tauri/Cargo.toml:66-67]()
- [apps/cua-spaces/src-tauri/Cargo.toml:69-71]()
- [apps/cua-spaces/src-tauri/Cargo.toml:72-73]()
- [apps/cua-spaces/src-tauri/Cargo.toml:77-78]()
- [apps/cua-spaces-macos/CHANGELOG.md:3-8]()
- [apps/cua-spaces-macos/VERSION:1]()
- [apps/cua-spaces-desktop/package.json:7]()
- [apps/cua-spaces-desktop/package.json:32-33]()

## Spaces Web UI and Bridge

The Cua Spaces Web UI, located at `apps/cua-spaces-web`, is a React Single Page Application (SPA) that provides the user interface for interacting with Spaces. This web UI is designed to be embedded within the desktop applications (Tauri, Electron) and also potentially accessible via a web browser.

It implements a bridge protocol with adapters and contracts to communicate with the underlying native application or daemon. Key features include hooks and a Redux-like store for state management, onboarding and first-run experiences, an "ask-first" home screen, and dedicated pages for managing spaces, computers, and agents. The UI also handles stream surfaces for displaying desktop environments and aims for app-core parity goldens to ensure consistent behavior across platforms.

For details on the web UI's architecture, bridge protocol, and specific features, see [Spaces Web UI and Bridge](#12.2).

Sources:
- [apps/cua-spaces-web/src/bridge/join.ts]()

## cua-spacesd Daemon

The `cua-spacesd` daemon is a critical component that runs within each Cua Space VM. Its primary role is to expose the desktop environment's functionalities to external clients, including the Cua Spaces applications and AI agents. This daemon is implemented in Rust within the `libs/cua-spacesd` workspace.

Key services offered by `cua-spacesd` include process management, file system access, screenshot capture, input injection, and low-latency desktop video/audio streaming. It provides these functionalities via gRPC services [docs/content/docs/cua-sdk/guides/desktop.mdx:9-10](). The daemon also manages sessions, handles SOCKS proxy functionality, and provides a provider-agnostic API for VM interactions. It incorporates "doctor" checks for diagnostics, supports the Teleport import mechanism for migrating application sessions into a Space, and handles its own packaging and end-to-end tests.

For a comprehensive understanding of the daemon's architecture, gRPC services, and operational details, see [cua-spacesd Daemon](#12.3).

Sources:
- [docs/content/docs/cua-sdk/guides/desktop.mdx:9-10]()
- [libs/cua-spacesd/src/main.rs]()

## Relay, Devices, and Machine Enrollment

The Cua Spaces platform leverages a relay service, `cua-relay`, to facilitate secure communication and management of devices and machines. This service is essential for enabling Spaces to run on various hosts, including local Macs and other machines owned by the user.

The `cua-relay` handles OpenID Connect (OIDC) validation for user authentication and manages the enrollment process for devices. This includes tracking device approval states, issuing machine tokens, and managing re-registration workflows. It also supports share links and team sharing functionalities. It maintains sessions and logs audit and authentication events for security and compliance. The Cua Spaces applications integrate with this system to provide a user-friendly enrollment experience, allowing users to designate their machines as hosts for Spaces, enabling remote access and management.

For in-depth information on the relay's role, device management, and machine enrollment processes, see [Relay, Devices and Machine Enrollment](#12.4).

Sources:
- [apps/cua-spaces/src-tauri/Cargo.toml:77-78]()

## Space Creation, Persistence and Mobile App

The Cua Spaces platform supports the creation and management of persistent Spaces, including features like sleep and thread management through `cua-spaces-ext` [apps/cua-spaces/src-tauri/Cargo.toml:64-65](). The `NewSpaceWizard` guides users through the Space creation flow, handling potential failures gracefully.

In addition to desktop clients, a mobile application, `apps/cua-spaces-mobile`, built with React Native, provides access to Cua Spaces functionalities on mobile devices. This extends the reach of the platform, allowing users to manage and interact with their Spaces from anywhere.

For details on Space creation workflows, persistence mechanisms, and the mobile client, see [Space Creation, Persistence and Mobile App](#12.5).

Sources:
- [apps/cua-spaces/src-tauri/Cargo.toml:64-65]()

## Cua Spaces Platform Architecture

The following diagram illustrates the high-level architecture of the Cua Spaces Platform, showing the interaction between the user applications, the in-VM daemon, and the relay service.

```mermaid
graph TD
    subgraph "User Interface Layer"
        A[apps/cua-spaces-macos: "macOS App (SwiftUI)"]
        B[apps/cua-spaces: "Cross-Platform App (Tauri/TS)"]
        C[apps/cua-spaces-desktop: "Desktop App (Electron)"]
        D[apps/cua-spaces-mobile: "Mobile App (React Native)"]
        E[apps/cua-spaces-web: "Web UI (React SPA)"]
    end

    subgraph "Cua Spaces Platform Core"
        F[cua-relay: "Relay Service"]
        G[libs/cua/crates/cua-spaces-app-core: "App Core (Rust)"]
        H[libs/cua/crates/cua-host: "Host Setup (Rust)"]
        I[libs/cua/crates/cua-teleport: "Teleport Core (Rust)"]
        J[libs/cua/crates/cua-keyvault: "Keyvault (Rust)"]
        K[libs/cua/crates/cua-auth: "Auth (Rust)"]
        L[libs/cua/crates/cua-spaces-ext: "Spaces Extensions (Persistence)"]
    end

    subgraph "Cua Space VM"
        M[libs/cua-spacesd: "cua-spacesd Daemon (Rust)"]
        N[DesktopEnvironment: "Full Desktop Environment"]
        O[gRPC_Services: "gRPC Services (Process, Files, Screenshot, Input, Streaming)"]
    end

    subgraph "External Services"
        P[OIDC_Provider: "OIDC Provider"]
    end

    A --> G
    B --> G
    C --> G
    D --> G
    E --> G
    G --> I
    G --> J
    G --> K
    G --> H
    H --> F
    A -- "HostModel, AppModel" --> G
    A -- "Login Item, Updates" --> G
    F -- "OIDC Validation" --> P
    F -- "Device Enrollment, Machine Tokens" --> M
    M -- "Desktop Functionality" --> N
    M -- "gRPC API" --> O
    O -- "Streaming" --> E
    O -- "Streaming" --> A
    O -- "Streaming" --> B
    O -- "Streaming" --> C
    I -- "Teleport Import" --> M
    J -- "Credential Management" --> M
    K -- "User Authentication" --> F
    L -- "Persistent Spaces, Sleep, Threads" --> M
```
Sources:
- [apps/cua-spaces/src-tauri/Cargo.toml:48-86]()
- [apps/cua-spaces/src-tauri/Cargo.toml:64-65]()
- [apps/cua-spaces-desktop/package.json:1-52]()
- [apps/cua-spaces-web/src/bridge/join.ts]()
- [libs/cua-spacesd/src/main.rs]()

## Code Entity to System Name Mapping

This diagram illustrates how the high-level system components of the Cua Spaces Platform map to specific code entities within the codebase.

```mermaid
graph TD
    subgraph "Cua Spaces Platform"
        A["Cua Spaces Applications"]
        B["Spaces Web UI and Bridge"]
        C["cua-spacesd Daemon"]
        D["Relay, Devices and Machine Enrollment"]
        E["Space Creation, Persistence and Mobile App"]
    end

    subgraph "Code Entities"
        A --> A1["apps/cua-spaces (Tauri/TypeScript)"]
        A --> A2["apps/cua-spaces-macos (SwiftUI)"]
        A --> A3["apps/cua-spaces-desktop (Electron)"]
        A1 --> A1_1["src-tauri/tauri.conf.json"]
        A1 --> A1_2["src-tauri/Cargo.toml::cua-spaces-app"]
        A2 --> A2_1["Support/Info.plist"]
        A2 --> A2_2["src/AppModel.swift"]
        A2 --> A2_3["src/HostModel.swift"]
        A3 --> A3_1["package.json"]
        A3 --> A3_2["main.js (Electron entry)"]

        B --> B1["apps/cua-spaces-web (React SPA)"]
        B1 --> B1_1["src/bridge/ (protocol, adapters, contracts)"]
        B1 --> B1_2["src/store/ (hooks, store)"]
        B1 --> B1_3["src/pages/ (onboarding, spaces, computers, agents)"]

        C --> C1["libs/cua-spacesd (Rust workspace)"]
        C1 --> C1_1["src/server.rs"]
        C1 --> C1_2["src/services/desktop.rs (gRPC services)"]
        C1 --> C1_3["src/session.rs"]
        C1 --> C1_4["src/socks.rs"]

        D --> D1["cua-relay (Rust)"]
        D1 --> D1_1["src/auth.rs (OIDC validation)"]
        D1 --> D1_2["src/device_manager.rs (Device enrollment)"]
        D1 --> D1_3["src/machine_tokens.rs"]
        D1 --> D1_4["src/share_links.rs"]

        E --> E1["libs/cua/crates/cua-spaces-ext"]
        E1 --> E1_1["src/persistent_spaces.rs"]
        E1 --> E1_2["src/sleep_management.rs"]
        E1 --> E1_3["src/threads.rs"]
        E --> E2["apps/cua-spaces-mobile (React Native)"]
        E2 --> E2_1["src/NewSpaceWizard.tsx"]
    end
```
Sources:
- [apps/cua-spaces/src-tauri/tauri.conf.json:1-121]()
- [apps/cua-spaces/src-tauri/Cargo.toml:1-164]()
- [apps/cua-spaces-macos/Support/Info.plist:1-46]()
- [apps/cua-spaces-macos/src/AppModel.swift]()
- [apps/cua-spaces-macos/src/HostModel.swift]()
- [apps/cua-spaces-desktop/package.json:1-52]()
- [apps/cua-spaces-desktop/main.js]()
- [apps/cua-spaces-web/src/bridge/join.ts]()
- [apps/cua-spaces-web/src/store/index.ts]()
- [apps/cua-spaces-web/src/pages/spaces/index.tsx]()
- [libs/cua-spacesd/src/server.rs]()
- [libs/cua-spacesd/src/services/desktop.rs]()
- [libs/cua-spacesd/src/session.rs]()
- [libs/cua-spacesd/src/socks.rs]()
- [libs/cua/crates/cua-relay/src/auth.rs]()
- [libs/cua/crates/cua-relay/src/device_manager.rs]()
- [libs/cua/crates/cua-relay/src/machine_tokens.rs]()
- [libs/cua/crates/cua-relay/src/share_links.rs]()
- [libs/cua/crates/cua-spaces-ext/src/persistent_spaces.rs]()
- [libs/cua/crates/cua-spaces-ext/src/sleep_management.rs]()
- [libs/cua/crates/cua-spaces-ext/src/threads.rs]()
- [apps/cua-spaces-mobile/src/NewSpaceWizard.tsx]()

---


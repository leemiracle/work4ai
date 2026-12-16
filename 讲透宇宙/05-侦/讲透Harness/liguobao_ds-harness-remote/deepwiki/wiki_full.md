# Page: Overview

# 1. Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release-notes.md](.github/release-notes.md)
- [AGENTS.md](AGENTS.md)
- [README.en.md](README.en.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [docs/CHANGELOG.md](docs/CHANGELOG.md)
- [docs/README.md](docs/README.md)
- [docs/TODO.md](docs/TODO.md)
- [packages/plugin/README.md](packages/plugin/README.md)

</details>



## Purpose and Scope
`ds-harness-remote` provides secure, end-to-end encrypted (E2EE) remote access to DeepSeek Harness instances, allowing users to connect to their local workspaces, terminals, and AI sessions from mobile devices, web browsers, or secondary computers without exposing listening ports or public IP addresses [README.md:30-51](). 

This parent page introduces the high-level architecture, monorepo layout, and core concepts of the codebase. Detailed technical specifications are delegated to child pages covering installation, monorepo tooling, protocols, and design documents.

Sources: `README.md:30-51`, `docs/README.md:5-13`

---

## High-Level Architecture and Core Concepts

The system operates across a host-client model where a Host running inside DeepSeek Harness ([packages/plugin]()) coordinates with remote clients via an adaptive transport layer ([packages/webrtc]()) secured by Noise protocol encryption ([packages/crypto]()). The self-hosted or managed relay server ([apps/server]()) acts strictly as a blind packet forwarder, preserving end-to-end cryptographic isolation.

```mermaid
graph TD
    Client["Client App (apps/android, apps/vscode, Web)"] -->| "Noise_IK Secure Channel" | Transport["Adaptive Transport (packages/webrtc)"]
    Transport -->| "Control & Data Frames" | HostPlugin["Host Plugin Runtime (packages/plugin)"]
    HostPlugin -->| "Typert Carrier / Session V3" | HarnessCore["DeepSeek Harness Core"]
    HostPlugin -->| "ACP Gateway" | AgentBackends["Agent Backends (CodeX, Cursor, Antigravity)"]
    
    subgraph "Blind Relay Plane"
      Server["Relay / Signaling Server (apps/server)"]
    end
    
    Transport -.->| "Encrypted Signaling / Relay" | Server
```
*Figure 1: High-level architectural flow connecting client interfaces to the host plugin runtime through cryptographic and transport layers.*

Sources: `README.md:181-185`, `docs/README.md:5-17`

---

## Monorepo Layout and Core Packages

The project is structured as a pnpm workspace containing shared core packages under `packages/` and client/server applications under `apps/`. 

```mermaid
graph LR
    Root["ds-harness-remote Root"] --> Pkg["packages/"]
    Root --> App["apps/"]
    
    Pkg --> Proto["protocol/"]
    Pkg --> Crypto["crypto/"]
    Pkg --> WebRTC["webrtc/"]
    Pkg --> Core["client-core/"]
    Pkg --> Plugin["plugin/"]
    
    App --> Server["server/"]
    App --> Android["android/"]
    App --> VSCode["vscode/"]
    App --> Browser["browser/"]
```
*Figure 2: Monorepo workspace hierarchy mapping directory structures to functional entities.*

Sources: `docs/README.md:5-13`

---

## Child Pages and Navigation

For comprehensive details on specific system boundaries, refer to the following child pages:

- [Installation and Getting Started](#1.1) — Covers plugin installation via `dsh`, the `install.sh` setup script, Node.js environment baselines, and version compatibility matrices. For details, see [README.md:88-105]() and `docs/CHANGELOG.md:7-11`.
- [Repository Layout and Monorepo Tooling](#1.2) — Details pnpm workspaces, package manifests, Cordis integration patches, build scripts, and mock-host test fixtures. For details, see `docs/README.md:5-15`.
- [Design Documents and Roadmap](#1.3) — Summarizes architectural design docs, functional requirements, changelogs, and the development roadmap. For details, see `docs/README.md:18-36` and `docs/CHANGELOG.md:1-25`.

Sources: `README.md:88-105`, `docs/README.md:5-36`, `docs/CHANGELOG.md:1-25`

---

# Page: Installation and Getting Started

# Installation and Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/compatibility.md](docs/compatibility.md)
- [docs/compatibility.zh.md](docs/compatibility.zh.md)
- [docs/installation.md](docs/installation.md)
- [docs/installation.zh.md](docs/installation.zh.md)
- [packages/plugin/src/harness-version.ts](packages/plugin/src/harness-version.ts)
- [packages/plugin/tests/harness-version.test.ts](packages/plugin/tests/harness-version.test.ts)
- [scripts/install.sh](scripts/install.sh)

</details>



## Purpose and Scope
This page details the installation procedures, bootstrap logic, environment configuration options, compatibility baselines, and version discovery mechanisms for `ds-harness-remote`. It targets administrators and developers setting up host runtimes, configuring system services, or integrating the plugin with specific DeepSeek Harness versions.

---

## 1. Installation via `dsh` and the `install.sh` Script

The primary installation entrypoint for automated and remote deployments is `scripts/install.sh`. On Linux, the script enforces root execution, provisions an isolated private runtime under `/opt/dsh-remote`, configures Node.js and pnpm binaries, handles optional one-time host registration tokens, and sets up a systemd system service (`dsh-remote-<profile>.service`). On macOS, it reuses existing Desktop app bundles or standard CLI installations without modifying system binaries or creating services.

```mermaid
graph TD
    Start["User Execution"] --> CheckOS["scripts/install.sh:24 (uname -s)"]
    CheckOS -->|Linux| CheckRoot["Verify EUID=0"]
    CheckOS -->|Darwin| LocateDesktop["Locate ~/Applications or /Applications"]
    CheckRoot --> BootstrapNode["Download Node.js 24.9.0 & pnpm 9.15.4"]
    BootstrapNode --> VerifySHA["Check SHA-256 via sha256sum"]
    VerifySHA --> SetupWrapper["Create /opt/dsh-remote/bin/dsh"]
    SetupWrapper --> TokenExchange["Redeem DSH_REMOTE_REGISTRATION_TOKEN"]
    TokenExchange --> SystemdConfig["Configure /etc/systemd/system/dsh-remote-<profile>.service"]
    LocateDesktop --> PluginInstall["Execute dsh plugin add"]
    SystemdConfig --> PluginInstall
    
    sub5["Code Entities"]
    style Start fill:#f9f,stroke:#333,stroke-width:2px
```
*Diagram 1: Installation script lifecycle and bootstrap sequence mapping to `scripts/install.sh`.*

**Sources:** `scripts/install.sh:1-120`, `docs/installation.md:5-51`

---

## 2. Environment Variables and Installation Options

The installation and runtime behavior are controlled by environment variables processed by `scripts/install.sh` and the underlying DSH CLI:

| Variable | Scope | Meaning / Action |
| --- | --- | --- |
| `DSH_COMMAND` | Linux/macOS | Path to an existing `dsh` launcher; invalid explicit selections abort installation [scripts/install.sh:43-52](). |
| `DSH_PROFILE` | Linux/macOS | Target profile; defaults to `web` for standalone CLI and `desktop` for macOS app bundles [scripts/install.sh:90-94](). |
| `DSH_HOME` | Linux/macOS | Preserves or sets the configuration home directory (typically root's `.dsh` on Linux) [docs/installation.md:99](). |
| `REMOTE_VERSION` | Plugin | Version of `ds-harness-remote` to install from npm; defaults to `latest` [scripts/install.sh:96](). |
| `INTELLIGENT_UI` | Plugin | Set to `1` to co-install the Intelligent UI companion package [scripts/install.sh:99](). |
| `DSH_REMOTE_REGISTRATION_TOKEN` | Auth | One-time registration token exchanged for persistent device credentials during bootstrap [docs/installation.md:45](). |
| `DSH_INSTALL_ROOT` | Linux | Absolute root path for private runtime installations; defaults to `/opt/dsh-remote` [scripts/install.sh:29](). |
| `DSH_REMOTE_AUTOSTART` | Linux | Set to `0` to skip systemd service creation in containerized environments [docs/installation.md:48](). |

**Sources:** `scripts/install.sh:6-102`, `docs/installation.md:93-104`

---

## 3. Compatibility Matrix and Version Requirements

The plugin relies on strict version baselines for DeepSeek Harness (`@deepseek-ai/dsh`), Cordis, and Node.js. 

### Version Baselines
- **Node.js**: Requires `>=24.9.0` (pinned to `24.9.0` in private Linux bootstraps) [docs/compatibility.md:9]().
- **DeepSeek Harness**: Primary development baselines include `dsh-v0.2.2-rc.1` and `dsh-v0.2.1-rc.5` [docs/compatibility.md:5]().
- **Session Wire Generations**: Determined dynamically based on the detected Harness distribution version, splitting between `legacy` (v0.1.2) and `v3` (v0.1.5 through v0.2.2+) [packages/plugin/src/harness-version.ts:21-30]().

```mermaid
graph TD
    Entrypoint["readHarnessDistributionVersion(entrypoint)"] --> ResolvePath["Realpath Entrypoint / Ascendant Walk"]
    ResolvePath --> ReadManifest["readHarnessManifestVersion(manifestPath)"]
    ReadManifest --> Normalize["normalizeHarnessVersion(manifest.version)"]
    Normalize --> EvaluateGen["harnessSessionGeneration(version)"]
    EvaluateGen -->|Major=0, Minor=1 & Patch>=5 or Minor=2| V3["Return 'v3' Session Generation"]
    EvaluateGen -->|Fallback / Other| Legacy["Return 'legacy' Session Generation"]

    subgraph Code Entities
        ReadManifest
        Normalize
        EvaluateGen
    end
```
*Diagram 2: Harness version discovery and session generation resolution mapping to `packages/plugin/src/harness-version.ts`.*

**Sources:** `docs/compatibility.md:3-16`, `packages/plugin/src/harness-version.ts:9-85`, `packages/plugin/tests/harness-version.test.ts:1-27`

---

## 4. Plugin Update Lifecycle and Maintenance

Once installed, plugin updates are managed either through official DSH plugin management interfaces or explicit CLI commands.

- **Online Updates**: Starting with DSH `0.2.2`, plugins installed via npm can check for updates directly under **Extensions / Plugin management → ds-harness-remote** [docs/installation.md:7-10](). The official plugin manager handles hot reloading, stopping the legacy runtime, and attempting automatic rollbacks if installation fails.
- **Manual CLI Switch**: To migrate custom installations or switch sources to npm, invoke the launcher explicitly:
  ```sh
  dsh plugin --profile desktop add -w ds-harness-remote@latest
  ```
- **Service Management**: On Linux, managed systemd units enforce ownership via `DSH_HOME` markers and can be queried or controlled via standard systemctl interfaces:
  ```sh
  sudo systemctl status dsh-remote-web.service
  sudo systemctl disable --now dsh-remote-web.service
  ```

**Sources:** `docs/installation.md:7-19`, `docs/installation.zh.md:113-125`

---

# Page: Repository Layout and Monorepo Tooling

# Repository Layout and Monorepo Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/server/package.json](apps/server/package.json)
- [cordis.patch.yml](cordis.patch.yml)
- [examples/mock-host/index.ts](examples/mock-host/index.ts)
- [examples/mock-host/package.json](examples/mock-host/package.json)
- [examples/mock-host/smoke-client.ts](examples/mock-host/smoke-client.ts)
- [fixtures/protocol/v1/README.md](fixtures/protocol/v1/README.md)
- [fixtures/protocol/v1/control/errors.json](fixtures/protocol/v1/control/errors.json)
- [fixtures/protocol/v1/control/limits.json](fixtures/protocol/v1/control/limits.json)
- [fixtures/protocol/v1/manifest.json](fixtures/protocol/v1/manifest.json)
- [packages/client-core/package.json](packages/client-core/package.json)
- [packages/crypto/package.json](packages/crypto/package.json)
- [packages/plugin/cordis.patch.yml](packages/plugin/cordis.patch.yml)
- [packages/plugin/scripts/build-bundles.mjs](packages/plugin/scripts/build-bundles.mjs)
- [packages/protocol/package.json](packages/protocol/package.json)
- [packages/protocol/tests/conformance-fixture-loader.ts](packages/protocol/tests/conformance-fixture-loader.ts)
- [packages/protocol/tests/conformance-fixtures.test.ts](packages/protocol/tests/conformance-fixtures.test.ts)
- [packages/webrtc/package.json](packages/webrtc/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This section covers the repository layout, workspace configuration, package manifests, plugin patching mechanisms, build scripts, mock-host implementations, and conformance test fixtures of `ds-harness-remote`.

## Monorepo Layout and pnpm Workspaces

The repository is organized as a pnpm monorepo consisting of core libraries under `packages/`, client/server applications under `apps/`, and conformance test fixtures under `fixtures/`. Workspace relationships are defined by `pnpm-lock.yaml` and individual `package.json` manifests across modules.

The core packages establish strict separation of concerns:
- `@dsh-remote/protocol` (`[packages/protocol/package.json:1-28]()`): Defines protocol schemas, control frame structures, and validation rules using Zod.
- `@dsh-remote/crypto` (`[packages/crypto/package.json:1-28]()`): Implements Noise IK sessions (`NoiseIkSession`), key generation, and cryptographic primitives using `@noble/curves` and `@lukeburns/clatterjs`.
- `@dsh-remote/webrtc` and `@dsh-remote/client-core`: Provide WebRTC data channels, transport wrappers, and client-side core state management.
- Applications like `apps/android` (`[pnpm-lock.yaml:113-163]()`) and `apps/server` (`[apps/server/package.json:1-36]()`) consume workspace packages via `workspace:*` specifiers.

```mermaid
graph TD
    sub5[""apps/server""]:::node
    sub6[""apps/android""]:::node
    pkgProto[""@dsh-remote/protocol""]:::node
    pkgCrypto[""@dsh-remote/crypto""]:::node
    pkgWebRTC[""@dsh-remote/webrtc""]:::node
    pkgClientCore[""@dsh-remote/client-core""]:::node

    sub5 --> pkgProto
    sub6 --> pkgProto
    sub6 --> pkgCrypto
    sub6 --> pkgWebRTC
    sub6 --> pkgClientCore
    pkgClientCore --> pkgProto
    pkgClientCore --> pkgCrypto
    pkgClientCore --> pkgWebRTC

    classDef node stroke:#333,stroke-width:2px;
```
*Figure 1.2.1: Monorepo package dependency graph bridging workspace names to underlying module boundaries.*

Sources: `[pnpm-lock.yaml:1-163]`, `[packages/protocol/package.json:1-28]`, `[packages/crypto/package.json:1-29]`, `[apps/server/package.json:1-36]()`.

## Cordis Plugin Patches

The system relies on Cordis for dependency injection, container composition, and plugin lifecycle orchestration. The root `cordis.patch.yml` and `packages/plugin/cordis.patch.yml` files configure runtime entry points for DeepSeek Harness hosts.

Key patching behaviors specified in `cordis.patch.yml`:
- Injects the `ds-harness-remote` plugin ID into the `webServer` scope (`[cordis.patch.yml:7-11]()`).
- Sets default runtime configuration values, including enabling the host role, pointing to the default signaling server (`serverUrl: https://dsh.r2049.cn`), and enabling the Codex subprocess integration (`[cordis.patch.yml:12-18]()`).
- The package-level patch (`[packages/plugin/cordis.patch.yml:1-12]()`) mirrors these configurations for plugin-specific bundle installations.

Sources: `[cordis.patch.yml:1-19]`, `[packages/plugin/cordis.patch.yml:1-12]()`.

## Build Bundles and Esbuild Tooling

The plugin build system is orchestrated by `packages/plugin/scripts/build-bundles.mjs`. It uses `esbuild` to compile TypeScript source files into optimized distribution bundles for both Node.js (Host runtime) and browser environments.

```mermaid
graph TD
    entryNode[""src/index.ts""]:::node --> esbuildNode[""buildBundle()""]:::node
    entryClient[""src/client.ts""]:::node --> esbuildBrowser[""buildBundle(browser)""]:::node
    esbuildNode --> outHost[""dist/index.js""]:::node
    esbuildBrowser --> outClient[""dist/client.js""]:::node
    esbuildBrowser --> outClientGithub[""dist/client.github.js""]:::node

    classDef node stroke:#333,stroke-width:2px;
```
*Figure 1.2.2: Build bundle generation workflow mapping esbuild entry points to output bundle files.*

Script implementation details:
- Cleans retired output modules from `dist/` before rebuilding (`[packages/plugin/scripts/build-bundles.mjs:8-16]()`).
- Compiles the host entrypoint `src/index.ts` as an ES module targeting Node, externalizing `@deepseek-ai/dsh-client-connection` and `@roamhq/wrtc` while inlining other runtime dependencies like `ws` and cryptographic modules (`[packages/plugin/scripts/build-bundles.mjs:35-58]()`).
- Injects a compatibility CommonJS `require` banner via `__dshCreateRequire` to support inlined CJS dependencies under pure ESM runtime environments (`[packages/plugin/scripts/build-bundles.mjs:53-57]()`).
- Compiles browser client bundles (`dist/client.js`, `dist/client.github.js`) as IIFE modules with syntax minification (`[packages/plugin/scripts/build-bundles.mjs:60-75]()`).

Sources: `[packages/plugin/scripts/build-bundles.mjs:1-75]()`.

## Mock-Host Examples and Conformance Fixtures

To validate end-to-end connectivity and protocol compliance without requiring a full desktop deployment, the repository provides runnable examples under `examples/mock-host/` and comprehensive test fixtures under `fixtures/protocol/v1/`.

- **Mock Host Server (`[examples/mock-host/index.ts:1-193]()`)**: Implements a standalone WebSocket client/host daemon that connects to a signaling server, handles `connect.incoming` control frames (`[examples/mock-host/index.ts:80-164]()`), executes Noise IK handshakes via `NoiseIkSession` (`[examples/mock-host/index.ts:166-187]()`), and processes relay frames.
- **Smoke Client (`[examples/mock-host/smoke-client.ts:1-171]()`)**: Exercises device registration, account login, secure transport initialization, and RPC multiplexing over the relay transport (`[examples/mock-host/smoke-client.ts:27-151]()`).
- **Protocol Conformance Fixtures (`[fixtures/protocol/v1/manifest.json:1-43]()`)**: Defines declarative test suites covering control frame parsing, capability negotiation, version selection, and error payload validation. These fixtures are executed by Vitest test suites (`[packages/protocol/tests/conformance-fixtures.test.ts:1-131]()`) to ensure cross-implementation protocol compatibility.

Sources: `[examples/mock-host/index.ts:1-193]`, `[examples/mock-host/smoke-client.ts:1-172]`, `[fixtures/protocol/v1/manifest.json:1-43]`, `[packages/protocol/tests/conformance-fixtures.test.ts:1-131]()`.

---

# Page: Design Documents and Roadmap

# Design Documents and Roadmap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release-notes.md](.github/release-notes.md)
- [docs/CHANGELOG.md](docs/CHANGELOG.md)
- [docs/TODO.md](docs/TODO.md)
- [docs/design/README.md](docs/design/README.md)
- [docs/design/codex-session-history-projection-prompt.md](docs/design/codex-session-history-projection-prompt.md)
- [docs/design/plugin/functional-design.md](docs/design/plugin/functional-design.md)
- [docs/design/plugin/product-design.md](docs/design/plugin/product-design.md)
- [docs/design/shared-foundation.md](docs/design/shared-foundation.md)

</details>



## Purpose and Scope

This document provides a comprehensive summary of the architecture design documents (`docs/design/`), product specifications, functional boundaries, release changelogs (`docs/CHANGELOG.md`), and the TODO roadmap (`docs/TODO.md`) for the `ds-harness-remote` repository. It outlines the core architectural principles, domain separation guidelines, security boundaries, and milestone tracking for the remote client-host synchronization protocol.

Sources: `[docs/design/README.md:1-22]()`, `[docs/TODO.md:1-15]()`

---

## Architectural Navigation and Design Summaries

The design specifications are maintained within `docs/design/` and define the operational boundaries of the monorepo packages (`packages/plugin`, `packages/protocol`, `packages/crypto`, `packages/client-core`, and `apps/`) [docs/design/shared-foundation.md:5-17]().

```
docs/design/
├── PRODUCT.md                               # User goals, product scope, boundaries
├── DESIGN.md                                # UI design system, Android theme/navigation
├── shared-foundation.md                     # Identity, auth, crypto, transport sharing
├── protocol-schema-alignment.md             # Schema specs, fixtures, version boundaries
├── plugin/
│   ├── product-design.md                    # Host/Remote workflows, entry points
│   └── functional-design.md                 # Lifecycle, data plane, allowlists, tools
├── codex-session-history-projection-prompt.md # CodeX App Server memory projection design
└── acp-session-archive.md                   # OpenCode / ACP HTTP API, directory sync
```

The system is organized around independent business domains sharing a common secure cryptographic channel (`Noise_IK_25519_ChaChaPoly_SHA256`) but strictly isolated business logic, authority rules, and Remote RPC allowlists [docs/design/shared-foundation.md:18-38]().

Sources: `[docs/design/README.md:9-21](), [docs/design/shared-foundation.md:5-17]()`

---

## Functional Components and Code Entity Mapping

To bridge natural language requirements to concrete codebase entities, the following diagram maps functional subsystem descriptions to their corresponding runtime classes and module paths within `packages/plugin` and `packages/client-core`.

Title: "Plugin Subsystem and Code Entity Mapping"
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        HostRuntime["Host Runtime Manager"]
        HarnessBridge["Harness Typert Bridge"]
        CodeXDomain["CodeX App Server Domain"]
        ACPBackend["ACP Agent Gateway"]
        SecureChannel["E2EE Noise IK Transport"]
    end

    subgraph CodeSpace["Code Entity Space"]
        PluginApply["packages/plugin/src/index.ts"]
        HarnessRemoteBridge["packages/plugin/src/harness-remote-bridge.ts"]
        CodexRemoteDomain["packages/plugin/src/codex/codex-remote-domain.ts"]
        AcpRemoteGateway["packages/plugin/src/acp/acp-remote-gateway.ts"]
        NoiseCodec["packages/crypto/src/secure-message-codec.ts"]
    end

    HostRuntime --> PluginApply
    HarnessBridge --> HarnessRemoteBridge
    CodeXDomain --> CodexRemoteDomain
    ACPBackend --> AcpRemoteGateway
    SecureChannel --> NoiseCodec
```
Sources: `[docs/design/plugin/functional-design.md:19-36](), [docs/design/shared-foundation.md:5-17]()`

---

## Data Planes and Security Boundaries

The remote runtime isolates execution across multiple independent domains, ensuring that unverified inputs cannot cross privilege boundaries or invoke unauthorized host processes [docs/design/plugin/functional-design.md:5-18]().

Title: "Domain Data Planes and Authorization Flow"
```mermaid
graph LR
    subgraph ClientLayer["Client Layer"]
        ClientCore["packages/client-core"]
    end

    subgraph TransportLayer["Transport & Crypto Layer"]
        NoiseIK["packages/crypto Noise IK"]
        ServerRelay["apps/server Relay Gateway"]
    end

    subgraph HostDomains["Host Plugin Domains"]
        HarnessDomain["HarnessRemoteBridge"]
        CodeXDomain["CodexRemoteDomain"]
        ACPDomain["AcpRemoteGateway"]
        FileViewer["fileviewer.call"]
    end

    ClientCore --> NoiseIK
    NoiseIK --> ServerRelay
    ServerRelay --> HarnessDomain
    ServerRelay --> CodeXDomain
    ServerRelay --> ACPDomain
    ServerRelay --> FileViewer
```

### Key Functional Rules
- **Harness Typert (`harness.remote.*`)**: Relies exclusively on official Typert invoke, stream, and `$events` endpoints. Legacy `ApiProxy` support has been fully removed [docs/design/plugin/functional-design.md:5-10]().
- **CodeX (`codex.app.*`)**: Interacts with a stdio App Server. Projects and Threads maintain strict absolute path validations (`realpath`) without persisting unauthorized files or writing to local DSH SessionStores [docs/design/codex-session-history-projection-prompt.md:15-28]().
- **ACP Gateways (`agent.acp.*`)**: Handles backend adapters (Cursor, Antigravity, Pi, OpenCode, Claude) with isolated tool scopes and secure temporary image caches [docs/design/plugin/functional-design.md:10-15]().
- **Loopback Preview (`loopback.call`)**: Restricts out-bound TCP connections strictly to explicitly whitelisted `127.0.0.1` ports on the Host machine [docs/design/plugin/functional-design.md:78-81]().

Sources: `[docs/design/plugin/functional-design.md:5-18](), [docs/design/codex-session-history-projection-prompt.md:15-28]()`

---

## Changelog and Version History Summary

Recent releases focus on DeepSeek Harness compatibility, runtime enforcement, and protocol robustness [docs/CHANGELOG.md:1-48]().

### v0.6.3 Summary (Android Build 71)
- **Harness Baseline**: Validated against and supports DeepSeek Harness `0.2.2-rc.1` while preserving backward compatibility with `0.2.1-rc.5` [docs/CHANGELOG.md:7-9]().
- **Node.js Requirement**: Enforces Node.js `>=24.9` matching the Harness runtime baseline [docs/CHANGELOG.md:9-11]().
- **Self-Hosted Server Features**: Added optional LAN/P2P/TURN signaling coordination (`DSH_SERVER_STUN_URLS`, `DSH_SERVER_TURN_URLS`, `DSH_SERVER_TURN_SECRET`) along with trusted proxy IP rate-limiting [docs/CHANGELOG.md:20-22]().
- **Dependency Inlining**: Inlines host runtime dependencies to resolve local-path link failures (`Cannot find package 'ws'`) [docs/CHANGELOG.md:11-13]().

Sources: `[docs/CHANGELOG.md:1-48](), [.github/release-notes.md:1-25]()`

---

## Roadmap and TODO Tracking

The project roadmap prioritizes protocol schema alignment, cross-device security verification, and advanced agent backend integrations [docs/TODO.md:1-110]().

### Active Roadmap Priorities
1. **P0 - Protocol & Security**: Finalize schema alignments, strict array bounds checks, and untrusted input validation (`zod` upgrade hardening) [docs/TODO.md:68-70]().
2. **P0 - Cross-Device Verification**: Real-device smoke tests for Harness `0.2.2-rc.1` image attachments, CodeX/ACP projection frames, and Trajectory raw JSON results [docs/TODO.md:23-28]().
3. **P1 - Network Resilience**: Enhance mobile connection recovery, state restoration after reconnect, and background FGS keep-alive stabilization [docs/TODO.md:55-66]().
4. **P1 - Agent Integrations**: Expand Pi Agent ACP (`pi-acp`) and Claude Code ACP (`claude`) workspace projection features and permission approval flows [docs/TODO.md:79-94]().

Sources: `[docs/TODO.md:1-110]()`

---

# Page: Protocol and Cryptography

# Protocol and Cryptography

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/protocol.md](docs/protocol.md)
- [packages/plugin/src/service.ts](packages/plugin/src/service.ts)
- [packages/protocol/src/index.ts](packages/protocol/src/index.ts)
- [packages/protocol/tests/control-frame.test.ts](packages/protocol/tests/control-frame.test.ts)
- [packages/protocol/tests/protocol.test.ts](packages/protocol/tests/protocol.test.ts)

</details>



This page covers section 2 of the `ds-harness-remote` wiki, providing an overview of DSH Remote Protocol v1, its control plane framing, and the secure communication channel [docs/protocol.md:1]().

## Purpose and Scope

The DSH Remote Protocol v1 defines the interoperability boundary between Host Plugins, DSH Remote Servers, and Remote Clients [docs/protocol.md:30](). It governs device registration, account membership, control channel WebSocket handshakes, WebRTC signaling, and the encrypted end-to-end secure channel [docs/protocol.md:30](). 

As a parent page, this document provides a high-level architectural view of the protocol layers and cryptographic design. Detailed technical specifications, schemas, golden vectors, and conformance tests are maintained in the child pages linked below.

## Protocol Layers

The protocol architecture is layered from transport signaling up to Harness business logic tunnels:

```mermaid
graph TD
    subgraph "Natural Language Space: Protocol Layers"
        HTTPS["HTTPS REST API"] --> WSS["WSS Control Channel"]
        WSS --> SecureChannel["Noise IK Secure Channel"]
        SecureChannel --> RemoteProtocol["Remote Protocol (RPC / Events)"]
        RemoteProtocol --> BusinessTunnel["Harness Business Tunnel"]
    end
    subgraph "Code Entity Space"
        HTTPS_Code["HostServerApi / server-api.ts"] --> WSS_Code["HostServerConnection / server-connection.ts"]
        WSS_Code --> Crypto_Code["SecureMessageCodec / crypto.ts"]
        Crypto_Code --> Protocol_Code["RpcRouter / rpc-router.ts"]
        Protocol_Code --> Bridge_Code["HarnessRemoteBridge / harness-remote-bridge.ts"]
    end
    HTTPS -.-> HTTPS_Code
    WSS -.-> WSS_Code
    SecureChannel -.-> Crypto_Code
    RemoteProtocol -.-> Protocol_Code
    BusinessTunnel -.-> Bridge_Code

    style HTTPS fill:none,stroke:#000,stroke-width:1px
    style WSS fill:none,stroke:#000,stroke-width:1px
    style SecureChannel fill:none,stroke:#000,stroke-width:1px
    style RemoteProtocol fill:none,stroke:#000,stroke-width:1px
    style BusinessTunnel fill:none,stroke:#000,stroke-width:1px
    style HTTPS_Code fill:none,stroke:#000,stroke-width:1px
    style WSS_Code fill:none,stroke:#000,stroke-width:1px
    style Crypto_Code fill:none,stroke:#000,stroke-width:1px
    style Protocol_Code fill:none,stroke:#000,stroke-width:1px
    style Bridge_Code fill:none,stroke:#000,stroke-width:1px
```

*Sources: [docs/protocol.md:66-81](), [packages/protocol/src/index.ts:1](), [packages/plugin/src/service.ts:1]() *

## Sub-Topics and Child Pages

- [Control Frames, RPC and Schemas](#2.1) — Covers `packages/protocol` schemas, control frame encoding/decoding (`parseControlFrame`), RPC request/response structures, close semantics, frame size limits, and error codes [packages/protocol/src/index.ts:34-150]().
- [Noise IK Secure Channel](#2.2) — Covers the `packages/crypto` `Noise_IK_25519_ChaChaPoly_SHA256` implementation, cryptographic golden vectors, and `SecureMessageCodec` payload fragmentation [packages/protocol/tests/protocol.test.ts:73-92]().
- [Conformance Fixtures](#2.3) — Covers `fixtures/protocol` and `fixtures/crypto` manifests, loaders, and automated test harnesses verifying protocol compliance.

---
Sources: [docs/protocol.md:1](), [packages/protocol/src/index.ts:34-150](), [packages/protocol/tests/protocol.test.ts:73-92]()

---

# Page: Control Frames, RPC and Schemas

# Control Frames, securely managed RPC and Schemas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/protocol.md](docs/protocol.md)
- [packages/plugin/src/service.ts](packages/plugin/src/service.ts)
- [packages/protocol/src/close-semantics.ts](packages/protocol/src/close-semantics.ts)
- [packages/protocol/src/index.ts](packages/protocol/src/index.ts)
- [packages/protocol/tests/close-semantics.test.ts](packages/protocol/tests/close-semantics.test.ts)
- [packages/protocol/tests/control-frame.test.ts](packages/protocol/tests/control-frame.test.ts)
- [packages/protocol/tests/frame-limits.test.ts](packages/protocol/tests/frame-limits.test.ts)
- [packages/protocol/tests/protocol.test.ts](packages/protocol/tests/protocol.test.ts)

</details>



## Purpose and Scope

This document specifies the lower-level protocol implementation within `packages/protocol`, which governs the wire communication format between hosts, remote clients, and relay servers in the DSH Remote system [docs/protocol.md:30-46](). It details control frame serialization, RPC message routing schemas, secure message fragmentation, frame size limitations, and WebSocket close semantics [packages/protocol/src/index.ts:30-146]().

---

## Control Frame Architecture and Wire Envelopes

The WebSocket control channel uses structured JSON frames for signaling, handshaking, and transport routing [docs/protocol.md:70-72](). Every control frame is wrapped in a standardized envelope enforced by validation helpers [packages/protocol/tests/control-frame.test.ts:61-100]().

The core control frame types defined in the protocol are enumerated in `controlFrameTypes`:
- `hello` and `hello.ack`: Initial handshake and version/capability negotiation [packages/protocol/tests/control-frame.test.ts:37-38]().
- `connect.request`, `connect.incoming`, `connect.accepted`, `connect.rejected`: Peer connection establishment workflows [packages/protocol/tests/control-frame.test.ts:39-42]().
- `secure.handshake` and `relay`: Noise IK secure channel establishment and opaque transport relays [packages/protocol/tests/control-frame.test.ts:43-44]().
- `signal.offer`, `signal.answer`, `signal.ice`: WebRTC ICE candidate and SDP signaling [packages/protocol/tests/control-frame.test.ts:45-47]().
- `connection.lease.request`, `connection.lease.ack`, `connection.lease.close`: Session lease and continuity tracking [packages/protocol/tests/control-frame.test.ts:49-51]().
- `ping`, `pong`, and `error`: Heartbeat monitoring and protocol-level errors [packages/protocol/tests/control-eror/ping]().

```mermaid
graph TD
  ClientSession ["Client WebSocket Channel"] -->| "createControlFrame()" | ParseCheck["parseControlFrame() Validation"]
  ParseCheck -->| "v === 1 & valid payload" | RouteDispatcher["Control Route Dispatcher"]
  RouteDispatcher -->| "hello / hello.ack" | HandshakeStage ["Identity & Capability Negotiation"]
  RouteDispatcher -->| "relay / secure.handshake" | CryptoChannel ["Noise IK / Secure Channel"]
  RouteDispatcher -->| "signal.*" | WebRtcSignaling ["WebRTC Peer Connection Setup"]

  classDef default stroke:#000,fill:none;
```
*Figure 2.1.1: Control Frame Parsing and Dispatch Flow*

Sources: `[packages/protocol/src/index.ts:127-146]`, `[packages/protocol/tests/control-frame.test.ts:25-55]`, `[docs/protocol.md:70-72]()`.

---

## RPC Request/Response and Message Schemas

Once the secure channel is established, inner business messages flow over encrypted payloads [docs/protocol.md:73-81](). These messages are categorized by `messageTypes` (`rpc.request`, `rpc.response`, `rpc.error`, `event`) [packages/protocol/src/index.ts:120-125]().

Remote operations are invoked via RPC methods defined in `rpcMethods` [packages/protocol/tests/protocol.test.ts:24-36](). These include workspace file operations, terminal management, and bridge methods like `harness.api.call` and `codex.app.call` [packages/protocol/tests/protocol.test.ts:30-44]().

```mermaid
graph TD
  AppLayer ["Application Layer Client/Plugin"] -->| "createRpcRequest()" | Serializer ["encodeMessage() JSON Wire Format"]
  Serializer -->| "Ciphertext Payload" | CodecEngine ["SecureMessageCodec() Fragmenter"]
  CodecEngine -->| "DSHF Binary Chunks" | TransportLayer ["Adaptive Transport / WebSocket"]
  TransportLayer -->| "Decode & Verify" | ReceiverEngine ["decodeMessage() / parseRemoteMessage()"]
  ReceiverEngine -->| "Dispatch" | RpcRouterTarget ["RpcRouter / Method Dispatcher"]

  classDef default stroke:#000,fill:none;
```
*Figure 2.1.2: Remote Message Serialization and RPC Routing Pipeline*

Sources: `[packages/protocol/src/index.ts:120-150]`, `[packages/protocol/tests/protocol.test.ts:24-44]`, `[packages/plugin/src/service.ts:140-151]()`.

---

## Frame Limits and Secure Message Fragmentation

To prevent memory exhaustion attacks and manage packet sizing across WebRTC data channels or WebSocket relay tunnels, the protocol enforces strict byte limits and chunking budgets:
- `MAX_CONTROL_FRAME_BYTES`: `64 * 1024` (64 KiB) maximum control frame size [packages/protocol/src/index.ts:34]().
- `MAX_RELAY_FRAME_BYTES`: `1024 * 1024` (1 MiB) maximum relay envelope size [packages/protocol/src/index.ts:35]().
- `SECURE_FRAGMENT_CHUNK_BYTES`: `48 * 1024` (48 KiB) per-fragment payload size inside `SecureMessageCodec` [packages/protocol/src/index.ts:36]().
- `MAX_SECURE_MESSAGE_BYTES`: `4 * 1024 * 1024` (4 MiB) reassembly limit for raw decrypted secure messages [packages/protocol/src/index.ts:37]().
- Independent domain transfer limits (such as `MAX_HARNESS_API_TRANSFER_BYTES`, `MAX_CODEX_APP_TRANSFER_BYTES`, and `MAX_AGENT_ACP_TRANSFER_BYTES`) are bounded at `288 * 1024 * 1024` (288 MiB) to support large source image payloads while maintaining reassembly safety boundaries [packages/protocol/src/index.ts:49-51]().

The `SecureMessageCodec` class splits oversized binary plaintexts into chunks prefixed with the `DSHF` magic header (`0x44, 0x53, 0x48, 0x46`), version byte, message ID, sequence index, total chunk count, and chunk length [packages/protocol/src/index.ts:115-118](). Reassembly enforces strict sequential ordering and bounds concurrent in-flight fragments to `MAX_IN_FLIGHT_SECURE_MESSAGES = 8` [packages/protocol/tests/protocol.test.ts:73-92](), `[packages/protocol/tests/frame-limits.test.ts:83-98]()`.

Sources: `[packages/protocol/src/index.ts:34-59]`, `[packages/protocol/tests/protocol.test.ts:73-92]`, `[packages/protocol/tests/frame-limits.test.ts:16-145]()`.

---

## WebSocket Close Semantics and Classification

Different server implementations (e.g., self-hosted `apps/server` vs. hosted production hubs) assign varying close codes for identical network conditions [packages/protocol/src/close-semantics.ts:9-21](). To handle this, endpoints classify WebSocket close events using `classifyControlClose()`, which evaluates both the numeric close code and the capability-independent `reason` string [packages/protocol/src/close-semantics.ts:104-114]().

Key classification functions:
- `isServerShutdownClose()`: Detects intentional server maintenance shutdowns (such as code `4009` or legacy `4001` paired with `SERVER_SHUTDOWN_REASON = 'server shutdown'`), gating lease-backed session retention [packages/protocol/src/close-semantics.ts:56-59]().
- `isHeartbeatTimeoutClose()`: Identifies peer heartbeat expiry (`HEARTBEAT_TIMEOUT_REASON = 'heartbeat timeout'`), distinguishing network timeouts from server restart events [packages/protocol/src/close-semantics.ts:67-70]().
- `classifyControlClose()`: Returns a `ControlCloseClassification` structure containing flags for `serverShutdown`, `heartbeatTimeout`, `retryable`, and `replaced` [packages/protocol/src/close-semantics.ts:78-114]().

Sources: `[packages/protocol/src/close-semantics.ts:1-114]`, `[packages/protocol/tests/close-semantics.test.ts:1-76]()`.

---

# Page: Noise IK Secure Channel

# Noise IK Secure Channel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/protocol.md](docs/protocol.md)
- [fixtures/crypto/v1/README.md](fixtures/crypto/v1/README.md)
- [fixtures/crypto/v1/noise-ik.json](fixtures/crypto/v1/noise-ik.json)
- [fixtures/protocol/v1/control/connect.json](fixtures/protocol/v1/control/connect.json)
- [fixtures/protocol/v1/control/handshake.json](fixtures/protocol/v1/control/handshake.json)
- [fixtures/protocol/v1/control/relay.json](fixtures/protocol/v1/control/relay.json)
- [packages/crypto/src/noise.ts](packages/crypto/src/noise.ts)
- [packages/crypto/tests/noise-golden-vectors.test.ts](packages/crypto/tests/noise-golden-vectors.test.ts)
- [packages/crypto/tests/noise.test.ts](packages/crypto/tests/noise.test.ts)
- [packages/plugin/src/service.ts](packages/plugin/src/service.ts)
- [packages/protocol/src/index.ts](packages/protocol/src/index.ts)
- [packages/protocol/tests/control-frame.test.ts](packages/protocol/tests/control-frame.test.ts)
- [packages/protocol/tests/protocol.test.ts](packages/protocol/tests/protocol.test.ts)

</details>



## Purpose and Scope

This section documents the end-to-end cryptographic secure channel established between Hosts and Clients in the DSH Remote protocol. It covers the implementation of the `Noise_IK_25519_ChaChaPoly_SHA256` handshake and transport encryption via `NoiseIkSession` in `packages/crypto`, the cryptographic conformance test suite and golden vectors, and the message framing/fragmentation layer handled by `SecureMessageCodec` in `packages/protocol`.

Sources: `packages/crypto/src/noise.ts:1-162` [packages/crypto/src/noise.ts](), `packages/protocol/src/index.ts:33-51` [packages/protocol/src/index.ts](), `fixtures/crypto/v1/noise-ik.json:1-86` [fixtures/crypto/v1/noise-ik.json]()

---

## 1. Noise IK Protocol and `NoiseIkSession`

The secure channel relies on the Noise IK handshake pattern (`Noise_IK_25519_ChaChaPoly_SHA256`), which provides mutual authentication when the initiator already knows the responder's static public key. In the DSH Remote architecture, the Client acts as the initiator and the Host acts as the responder.

### Key Classes and Functions

- `NoiseIkSession`: Manages the state machine for the Noise IK handshake, static identity validation, and subsequent symmetric transport encryption/decryption (`packages/crypto/src/noise.ts:28-135` [packages/crypto/src/noise.ts]()).
- `NOISE_IK_PROTOCOL`: Evaluates to the strict cipher suite string `'Noise_IK_25519_ChaChaPoly_SHA256'` (`packages/crypto/src/noise.ts:11` [packages/crypto/src/noise.ts]()).
- `createNoisePrologue()`: Builds the mandatory context-binding byte array containing the connection ID, host device ID, and client device ID (`packages/crypto/src/noise.ts:141-148` [packages/crypto/src/noise.ts]()).

```mermaid
graph TD
    sub5["NoiseIkSession"]
    sub6["createNoisePrologue"]
    sub7["NqHandshake"]
    sub8["TransportState"]

    sub5 -->|"invokes"| sub6
    sub5 -->|"instantiates"| sub7
    sub7 -->|"finalizes into"| sub8
    sub5 -->|"encrypt/decrypt via"| sub8
```
Sources: `packages/crypto/src/noise.ts:11-148` [packages/crypto/src/noise.ts]()

### Handshake Sequence and Invariants

1. **Prologue Binding**: Before initiating messages, both peers construct the prologue using `createNoisePrologue()` (`packages/crypto/src/noise.ts:141-148` [packages/crypto/src/noise.ts]()). This cryptographically binds the session to a specific `connectionId`, `hostDeviceId`, and `clientDeviceId`.
2. **Handshake Execution**:
   - The Initiator (Client) sends Message 1, containing its ephemeral public key and encrypted static public key/payload.
   - The Responder (Host) reads Message 1, verifies the initiator parameters, and writes Message 2 containing its ephemeral public key and encrypted payload.
   - The Initiator reads Message 2.
3. **Static Key Verification**: Upon completing the handshake steps, `NoiseIkSession` invokes `verifyRemoteStatic()` to ensure the peer's verified static public key matches the expected trust anchor, preventing MitM attacks (`packages/crypto/src/noise.ts:116-122` [packages/crypto/src/noise.ts]()).
4. **Transport Mode**: Once the handshake completes (`complete` getter returns `true`), symmetric encryption transitions to ChaCha20-Poly1305 with SHA-256 hashing via `encrypt()` and `decrypt()` (`packages/crypto/src/noise.ts:79-89` [packages/crypto/src/noise.ts]()).

Sources: `packages/crypto/src/noise.ts:53-89` [packages/crypto/src/noise.ts]()

---

## 2. Golden Vectors and Cryptographic Conformance

Interoperability across different language runtimes and platforms is enforced through static test vectors stored in `fixtures/crypto/v1/noise-ik.json` and validated by `packages/crypto/tests/noise-golden-vectors.test.ts`.

```mermaid
graph TD
    sub9["NoiseVectorFile"]
    sub10["noise-ik.json"]
    sub11["noise-golden-vectors.test.ts"]
    sub12["NoiseIkSession"]

    sub10 -->|"defines fixture data"| sub9
    sub11 -->|"loads fixtures"| sub9
    sub11 -->|"asserts deterministic output"| sub12
```
Sources: `packages/crypto/tests/noise-golden-vectors.test.ts:56-117` [packages/crypto/tests/noise-golden-vectors.test.ts](), `fixtures/crypto/v1/noise-ik.json:1-86` [fixtures/crypto/v1/noise-ik.json]()

### Vector Structure

The golden vector file specifies:
- Fixed static X25519 key pairs for both initiator and responder (`fixtures/crypto/v1/noise-ik.json:10-19` [fixtures/crypto/v1/noise-ik.json]()).
- Deterministic ephemeral private keys for testing (`fixtures/crypto/v1/noise-ik.json:20-23` [fixtures/crypto/v1/noise-ik.json]()).
- Expected prologue bytes and string representation (`fixtures/crypto/v1/noise-ik.json:24-29` [fixtures/crypto/v1/noise-ik.json]()).
- Handshake messages 1 and 2 payload and wire outputs (`fixtures/crypto/v1/noise-ik.json:30-41` [fixtures/crypto/v1/noise-ik.json]()).
- Post-handshake counter states and sequential transport plaintext/ciphertext pairs with updated message counters (`fixtures/crypto/v1/noise-ik.json:48-82` [fixtures/crypto/v1/noise-ik.json]()).

Sources: `fixtures/crypto/v1/noise-ik.json:1-86` [fixtures/crypto/v1/noise-ik.json]()

---

## 3. Secure Message Codec and Fragmentation

Once the Noise transport session is established, higher-level remote messages (RPC requests, responses, and events) can exceed standard WebSocket or WebRTC transport MTUs. `SecureMessageCodec` handles fragmentation, framing, and strict sequential reassembly.

### Constants and Limits

- `SECURE_FRAGMENT_CHUNK_BYTES`: Set to `48 * 1024` (48 KiB) per payload chunk (`packages/protocol/src/index.ts:36` [packages/protocol/src/index.ts]()).
- `MAX_SECURE_MESSAGE_BYTES`: Set to `4 * 1024 * 1024` (4 MiB) total reassembled message limit (`packages/protocol/src/index.ts:37` [packages/protocol/src/index.ts]()).
- Magic bytes: `0x44, 0x53, 0x48, 0x46` (`DSHF`) (`packages/protocol/src/index.ts:115` [packages/protocol/src/index.ts]()).

```mermaid
graph TD
    sub13["SecureMessageCodec"]
    sub14["encode"]
    sub15["decode"]
    sub16["SECURE_FRAGMENT_CHUNK_BYTES"]

    sub13 -->|"splits plaintext via"| sub14
    sub14 -->|"uses chunk size"| sub16
    sub13 -->|"reassembles frames via"| sub15
```
Sources: `packages/protocol/src/index.ts:36-118` [packages/protocol/src/index.ts](), `packages/protocol/tests/protocol.test.ts:73-92` [packages/protocol/tests/protocol.test.ts]()

### Fragmentation and Reassembly Rules

1. **Fragmentation**: `SecureMessageCodec.encode()` breaks large binary payloads into chunks bounded by `SECURE_FRAGMENT_CHUNK_BYTES`, prefixing each fragment with the `DSHF` magic, version header, sequence identifiers, and length indicators (`packages/protocol/src/index.ts:115-118` [packages/protocol/src/index.ts](), `packages/protocol/tests/protocol.test.ts:73-81` [packages/protocol/tests/protocol.test.ts]()).
2. **Sequential Ordering**: `SecureMessageCodec.decode()` processes incoming fragments and enforces strict ordering. Out-of-order or skipped fragment indices trigger an immediate error (`Secure fragment sequence is invalid`) (`packages/protocol/tests/protocol.test.ts:88-89` [packages/protocol/tests/protocol.test.ts]()).
3. **Completion**: When the final fragment of a message arrives, `decode()` returns the fully reassembled binary payload; intermediate fragments return `undefined` (`packages/protocol/tests/protocol.test.ts:83-86` [packages/protocol/tests/protocol.test.ts]()).

Sources: `packages/protocol/src/index.ts:115-118` [packages/protocol/src/index.ts](), `packages/protocol/tests/protocol.test.ts:73-92` [packages/protocol/tests/protocol.test.ts]()

---

# Page: Conformance Fixtures

# Conformance Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fixtures/crypto/v1/README.md](fixtures/crypto/v1/README.md)
- [fixtures/crypto/v1/noise-ik.json](fixtures/crypto/v1/noise-ik.json)
- [fixtures/protocol/v1/README.md](fixtures/protocol/v1/README.md)
- [fixtures/protocol/v1/control/errors.json](fixtures/protocol/v1/control/errors.json)
- [fixtures/protocol/v1/control/limits.json](fixtures/protocol/v1/control/limits.json)
- [fixtures/protocol/v1/manifest.json](fixtures/protocol/v1/manifest.json)
- [packages/crypto/tests/noise-golden-vectors.test.ts](packages/crypto/tests/noise-golden-vectors.test.ts)
- [packages/protocol/tests/conformance-fixture-loader.ts](packages/protocol/tests/conformance-fixture-loader.ts)
- [packages/protocol/tests/conformance-fixtures.test.ts](packages/protocol/tests/conformance-fixtures.test.ts)

</details>



## Purpose and Scope
This page details the conformance testing architecture for the `ds-harness-remote` project, covering both protocol serialization/deserialization suites (`fixtures/protocol/`) and cryptographic golden vectors (`fixtures/crypto/`). These fixtures guarantee wire-protocol compatibility, deterministic handshake behavior, and strict enforcement of security and payload limits across different client and host implementations.

---

## 1. Protocol Conformance Architecture & Manifest (`fixtures/protocol/v1/`)

The protocol conformance test suite is anchored by `fixtures/protocol/v1/manifest.json`, which lists all active test suites and validates the fixture format version against protocol version `1` [fixtures/protocol/v1/manifest.json:1-43]. Each suite target addresses a distinct area of the control plane or authorization lifecycle, such as control frames, capability negotiation, and account authorization [fixtures/protocol/v1/manifest.json:5-42].

```mermaid
graph TD
    subcode["Code Entities"]
        Manifest["fixtures/protocol/v1/manifest.json"] --> Loader["loadProtocolFixtures() in conformance-fixture-loader.ts"]
        Loader --> Suites["ProtocolFixtureSuite[]"]
        Suites --> TestRunner["conformance-fixtures.test.ts"]
        TestRunner --> OpExec["executeFixture(testCase)"]
    end

    subgraph "Fixture Suites"
        Envelope["control/envelope.json"]
        Hello["control/hello.json"]
        Connect["control/connect.json"]
        Handshake["control/handshake.json"]
        Relay["control/relay.json"]
        Errors["control/errors.json"]
        Limits["control/limits.json"]
        Capabilities["negotiation/capabilities.json"]
        Authorization["account/authorization.json"]
    end

    Manifest --> Envelope
    Manifest --> Hello
    Manifest --> Connect
    Manifest --> Handshake
    Manifest --> Relay
    Manifest --> Errors
    Manifest --> Limits
    Manifest --> Capabilities
    Manifest --> Authorization
```

Sources: [fixtures/protocol/v1/manifest.json:1-43](), [fixtures/protocol/v1/README.md:1-35]()

---

## 2. Protocol Fixture Loader and Execution (`packages/protocol/tests/`)

The loader implementation in `packages/protocol/tests/conformance-fixture-loader.ts` reads the manifest, verifies relative paths, and parses individual test cases [packages/protocol/tests/conformance-fixture-loader.ts:55-66]. Each test case specifies an `operation`, an `input` object, and an `expect` block dictating whether the case is expected to be `accepted` or rejected [packages/protocol/tests/conformance-fixture-loader.ts:18-23].

Supported operations include control frame parsing, version selection, capability negotiation, and limit enforcement [packages/protocol/tests/conformance-fixture-loader.ts:3-16].

```mermaid
graph TD
    subgraph "Execution Pipeline"
        Load["loadProtocolFixtures()"] --> Group["Group by Operation/Contract"]
        Group --> Run["runScenarios()"]
        Run --> Exec["executeFixture(testCase)"]
        Exec --> Check{{"expect.accepted"}}
        Check -- "true" --> Validate["Compare 'value' or 'selected'"]
        Check -- "false" --> Throw["Expect toThrow()"]
    end
```

The test runner iterates through all loaded suites, groups test cases by operation contract, and invokes Vitest assertions via `runScenarios` [packages/protocol/tests/conformance-fixtures.test.ts:22-52]. For instance, testing control limits ensures frames exceeding `maxControlFrameBytes` or UTF-8 byte limits throw decoding/encoding errors [fixtures/protocol/v1/control/limits.json:29-80].

Sources: [packages/protocol/tests/conformance-fixture-loader.ts:1-123](), [packages/protocol/tests/conformance-fixtures.test.ts:1-54](), [fixtures/protocol/v1/control/limits.json:1-160]()

---

## 3. Cryptographic Golden Vectors (`fixtures/crypto/v1/`)

Cryptographic wire compatibility for the Noise protocol variant (`Noise_IK_25519_ChaChaPoly_SHA256`) is validated using golden vectors defined in `fixtures/crypto/v1/noise-ik.json` [fixtures/crypto/v1/noise-ik.json:1-85]. 

The vector schema fixes the following inputs and outputs:
- Static X25519 key pairs for both initiator and responder [fixtures/crypto/v1/noise-ik.json:10-19].
- Ephemeral X25519 private keys injected or adapted via custom RNG [fixtures/crypto/v1/noise-ik.json:20-23].
- The connection prologue bytes containing `connectionId`, `hostDeviceId`, and `clientDeviceId` [fixtures/crypto/v1/noise-ik.json:24-29].
- Handshake messages 1 and 2 payloads and ciphertexts [fixtures/crypto/v1/noise-ik.json:30-41].
- Sequential transport ciphertexts and sending/receiving cipher state counters [fixtures/crypto/v1/noise-ik.json:48-82].

Sources: [fixtures/crypto/v1/noise-ik.json:1-85](), [fixtures/crypto/v1/README.md:1-26]()

---

## 4. Crypto Test Harness (`packages/crypto/tests/`)

The test suite in `packages/crypto/tests/noise-golden-vectors.test.ts` loads `noise-ik.json` to verify runtime encryption implementation against the frozen baseline [packages/crypto/tests/noise-golden-vectors.test.ts:56-58].

```mermaid
graph TD
    subgraph "Crypto Test Architecture"
        VectorFile["fixtures/crypto/v1/noise-ik.json"] --> TestFile["noise-golden-vectors.test.ts"]
        TestFile --> SessionInit["createSession('initiator' / 'responder')"]
        SessionInit --> Prologue["createNoisePrologue()"]
        Prologue --> HandshakeStep["writeHandshake() / readHandshake()"]
        HandshakeStep --> TransportStep["encrypt() / decrypt()"]
        TransportStep --> CounterCheck["expectCounters()"]
    end
```

Key functions within the test runner include:
- `ephemeralPrivateKeyRandom`: Adapts static vector strings into deterministic entropy sources without fixing RNG read boundaries [packages/crypto/tests/noise-golden-vectors.test.ts:168-185].
- `createSession`: Instantiates `NoiseIkSession` with predefined keys and prologue [packages/crypto/tests/noise-golden-vectors.test.ts:120-136].
- `expectHandshake`: Asserts that initiator and responder handshake generation and parsing yield matching payloads and wire bytes [packages/crypto/tests/noise-golden-vectors.test.ts:138-149].

Sources: [packages/crypto/tests/noise-golden-vectors.test.ts:1-185]()

---

# Page: Transport Layer

# Transport Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/android/src/services/secure-transport.ts](apps/android/src/services/secure-transport.ts)
- [docs/plugin-integration.md](docs/plugin-integration.md)
- [packages/plugin/src/client-secure-transport.ts](packages/plugin/src/client-secure-transport.ts)
- [packages/plugin/src/server-api.ts](packages/plugin/src/server-api.ts)
- [packages/plugin/src/server-connection.ts](packages/plugin/src/server-connection.ts)
- [packages/plugin/tests/client-secure-transport.test.ts](packages/plugin/tests/client-secure-transport.test.ts)
- [packages/plugin/tests/server-api.test.ts](packages/plugin/tests/server-api.test.ts)
- [packages/plugin/tests/server-connection.test.ts](packages/plugin/tests/server-connection.test.ts)
- [packages/webrtc/src/adaptive-transport.ts](packages/webrtc/src/adaptive-transport.ts)
- [packages/webrtc/src/index.ts](packages/webrtc/src/index.ts)
- [packages/webrtc/tests/relay-transport.test.ts](packages/webrtc/tests/relay-transport.test.ts)

</details>



The Transport Layer manages the connectivity, routing, and data transmission infrastructure between DeepSeek Harness hosts and remote clients. It implements an adaptive transport strategy prioritizing direct LAN and P2P (WebRTC) channels, falling back through TURN relay servers to a WebSocket-based relay carrier when direct traversal fails. Control messages flow over a persistent WebSocket connection authenticated via device tokens, while encrypted application payloads traverse secure channels established via Noise IK.

Sources: `packages/plugin/src/server-connection.ts:92-120`(), `packages/webrtc/src/adaptive-transport.ts:89-98`()

---

## 3.1 Host Server Connection and Server API

The host-side server connection runtime manages the primary control channel WebSocket connecting the host plugin to the remote signaling server. It handles authentication lifecycle events through `HostServerApi`, processes incoming connection requests, and coordinates credential rotation or recovery when tokens expire.

For details, see [Host Server Connection and Server API](#3.1).

Sources: `packages/plugin/src/server-connection.ts:92-185`(), `packages/plugin/src/server-api.ts:69-93`()

---

## 3.2 WebRTC Data Channels and Chunking

WebRTC integration is driven by browser and Node-side adapters leveraging `werift` for peer-to-peer data channels. The transport stack handles SDP offer/answer exchanges, ICE candidate gathering, connection state diagnostics, and message chunking to fit within data channel size constraints.

For details, see [WebRTC Data Channels and Chunking](#3.2).

Sources: `packages/webrtc/src/adaptive-transport.ts:26-38`(), `packages/webrtc/src/index.ts:21-26`()

---

## 3.3 Adaptive Transport, Relay and Reconnection

The client-side `AdaptiveTransport` coordinates the connection fallback chain (`LAN -> P2P -> TURN -> Relay`). If direct WebRTC connection attempts time out or fail, it seamlessly attaches to the assigned WebSocket relay channel, manages control lease recovery, and executes automatic client reconnection logic.

For details, see [Adaptive Transport, Relay and Reconnection](#3.3).

Sources: `packages/webrtc/src/adaptive-transport.ts:89-139`(), `packages/webrtc/src/index.ts:39-60`()

---

## 3.4 Bundled WebSocket Implementation

The plugin distribution relies on a bundled, `ws`-derived WebSocket implementation handling frame encoding, decoding, receiver/sender state machines, and per-message deflate compression within the compiled plugin artifacts.

For details, see [Bundled WebSocket Implementation](#3.4).

Sources: `packages/plugin/src/server-connection.ts:54-63`(), `packages/webrtc/src/websocket-backpressure.ts:1-20`()

---

### Diagram: Transport Layer Architecture to Code Mapping

```mermaid
graph TD
    Client["Client App"] -->|AdaptiveTransport| Adaptive["AdaptiveTransport (packages/webrtc/src/adaptive-transport.ts)"]
    Adaptive -->|Control Ch| Server["Signaling Server"]
    Adaptive -->|P2P / TURN| RTC["RtcDataChannelTransport (packages/webrtc/src/rtc-data-channel.ts)"]
    Adaptive -->|Relay Fallback| Relay["RelayTransport (packages/webrtc/src/index.ts)"]
    Host["Host Plugin"] -->|Control Loop| HConn["HostServerConnection (packages/plugin/src/server-connection.ts)"]
    HConn -->|REST / Auth| HApi["HostServerApi (packages/plugin/src/server-api.ts)"]
```
Sources: `packages/webrtc/src/adaptive-transport.ts:89-139`(), `packages/plugin/src/server-connection.ts:92-120`(), `packages/plugin/src/server-api.ts:69-93`()

---

### Diagram: Adaptive Fallback and Security Flow

```mermaid
graph TD
    Start[ConnectRequest] --> TryLAN["Try LAN / P2P"]
    TryLAN -->|Success| RTCOpen["Open DataChannel"]
    TryLAN -->|Timeout / Fail| TryTURN["Try TURN Relay"]
    TryTURN -->|Success| RTCOpen
    TryTURN -->|Fail| TryRelay["WebSocket Relay Attach"]
    RTCOpen --> Noise["Noise_IK Secure Channel (packages/crypto)"]
    TryRelay --> Noise
    Noise --> AppReady["Encrypted Remote Transport Ready"]
```
Sources: `packages/webrtc/src/adaptive-transport.ts:89-98`(), `packages/plugin/src/client-secure-transport.ts:8-57`()

---

# Page: Host Server Connection and Server API

# Host Server Connection and Server API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plugin-integration.md](docs/plugin-integration.md)
- [packages/plugin/src/identity-store.ts](packages/plugin/src/identity-store.ts)
- [packages/plugin/src/server-api.ts](packages/plugin/src/server-api.ts)
- [packages/plugin/src/server-connection.ts](packages/plugin/src/server-connection.ts)
- [packages/plugin/tests/identity-store-process.test.ts](packages/plugin/tests/identity-store-process.test.ts)
- [packages/plugin/tests/identity-store.test.ts](packages/plugin/tests/identity-store.test.ts)
- [packages/plugin/tests/server-api.test.ts](packages/plugin/tests/server-api.test.ts)
- [packages/plugin/tests/server-connection.test.ts](packages/plugin/tests/server-connection.test.ts)
- [packages/webrtc/src/adaptive-transport.ts](packages/webrtc/src/adaptive-transport.ts)
- [packages/webrtc/tests/relay-transport.test.ts](packages/webrtc/tests/relay-transport.test.ts)

</details>



## Purpose and Scope

This page documents the host-side remote communication and control plane architecture of `ds-harness-remote`. It focuses on the WebSocket control channel lifecycle managed by `HostServerConnection`, the initial handshake protocols (`hello`, `hello.ack`, `connect.incoming`), and REST operations handled by `HostServerApi` for authentication, device registration, and credential management.

---

## 1. HostServerConnection Lifecycle and WebSocket Control Channel

The `HostServerConnection` class is the central control plane manager on the host plugin runtime. It coordinates connection retries, manages pending tunnels (`PendingTunnel`), interfaces with `ConnectionController`, and interacts with the remote signaling server via a persistent WebSocket connection.

### Implementation and Control Methods

`HostServerConnection` is instantiated with runtime dependencies including resolved configuration, host identity, identity store, API client, and connection controller [packages/plugin/src/server-connection.ts:109-120](). Its state machine operates across several key methods:

- `start()`: Initializes the main background run loop if not already running [packages/plugin/src/server-connection.ts:122-126]().
- `resume()`: Clears terminal errors and re-queues startup execution if the runtime was suspended [packages/plugin/src/server-connection.ts:128-141]().
- `stop()`: Marks the connection as stopped, closes active tunnels, and terminates the underlying WebSocket [packages/plugin/src/server-connection.ts:143-152]().
- `reconnect()`: Forces a manual disconnection and restarts the connection loop [packages/plugin/src/server-connection.ts:170-185]().

```mermaid
graph TD
    subcode["HostServerConnection Control Lifecycle"]
    Start[HostServerConnection.start] --> RunLoop["HostServerConnection.run"]
    RunLoop --> Connect["ConnectOnceWebSocket"]
    Connect -->|Success| Online["online = true"]
    Connect -->|Failure| Retry["Backoff & Retry"]
    Resume[HostServerConnection.resume] --> Start
    Reconnect[HostServerConnection.reconnect] --> StopSocket["Close WebSocket(4000)"]
    StopSocket --> Start
    Stop[HostServerConnection.stop] --> TearDown["Drop Tunnels & Close Socket"]

    style Start fill:#f9f9f9,stroke:#333,stroke-width:1px
    style RunLoop fill:#f9f9f9,stroke:#333,stroke-width:1px
```
*Sources: [packages/plugin/src/server-connection.ts:92-185]()*

---

## 2. Handshake Protocol: `hello`, `hello.ack`, and `connect.incoming` Frames

When the control WebSocket opens, `HostServerConnection` initiates the connection protocol by transmitting a canonical `hello` control frame containing protocol version, role (`host`), device ID, and authentication tokens.

### Control Frame Flow

```mermaid
sequenceDiagram
    participant HSC as HostServerConnection
    participant WS as WebSocketLike
    participant Server as RemoteServer
    participant CC as ConnectionController

    HSC->>WS: send(hello frame)
    Server->>WS: receive(hello.ack)
    Note over HSC,Server: Server acknowledges protocol & capabilities
    Server->>WS: receive(connect.incoming)
    Note over HSC: PendingTunnel created with connectionId
    HSC->>CC: accept/negotiate transport & Noise IK
    HSC->>WS: send(secure.handshake / signal.answer)
```
*Sources: [packages/plugin/src/server-connection.ts:92-120](), [packages/plugin/tests/server-connection.test.ts:67-75]*

Upon receiving `connect.incoming`, the host creates a `PendingTunnel` entry tracking connection parameters, peer identity, and preferred transports [packages/plugin/src/server-connection.ts:69-88]().

Sources:
- [packages/plugin/src/server-connection.ts:1-120]()
- [packages/plugin/tests/server-connection.test.ts:67-88]()

---

## 3. HostServerApi, Authentication, and Credential Rotation

The `HostServerApi` class manages REST communication with the remote server, handling account authentication, device registration, and credential persistence via `ServerCredentialStore`.

### API Client Structure and Operations

`HostServerApi` is initialized with a base URL, credential store, fetch implementation, and runtime role [packages/plugin/src/server-api.ts:69-84]().

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `authorizeWithAccount` | `POST /api/v1/auth/login` | Authenticates via email/password to retrieve an account token [docs/plugin-integration.md:50-58]() |
| `register` | `POST /api/v1/devices/register` | Registers a host device descriptor using an account token [docs/plugin-integration.md:160-174]() |
| `revokeCurrentDevice` | `DELETE /api/v1/devices/self` | Revokes the current device authorization and clears local credentials [packages/plugin/src/server-api.ts:115-126]() |
| `oauthProviders` | `GET /api/v1/auth/oauth/providers` | Retrieves available OAuth authentication providers [docs/plugin-integration.md:85-87]() |

Sources:
- [packages/plugin/src/server-api.ts:69-166]()
- [docs/plugin-integration.md:47-186]()

---

## 4. Device Identity Management and Security

Host device persistence and cryptographic identities are managed by `IdentityStore` [packages/plugin/src/identity-store.ts:63-72](). 

### Identity Initialization and Storage

When starting up, the host loads or creates its X25519 static identity key pair and device ID [packages/plugin/src/identity-store.ts:74-83]():

- `device.json`: Stores public schema version, `deviceId`, friendly name, and public key [packages/plugin/src/identity-store.ts:9-14]().
- `device.key`: Stores the private key file securely with `0o600` file permissions [packages/plugin/src/identity-store.ts:97-99]().

```mermaid
graph TD
    subcode["IdentityStore Initialization Flow"]
    LoadOrCreate[IdentityStore.loadOrCreate] --> Lock["withIdentityLock"]
    Lock --> Check["Check device.json & device.key existence"]
    Check -->|Missing| Generate["generateKeyPair() & uuidV7()"]
    Generate --> WriteKey["Atomic write device.key (0o600)"]
    WriteKey --> WriteJson["Atomic write device.json"]
    Check -->|Exists| ReadValidate["readIdentity() & verify public/private match"]
    ReadValidate --> StoreReady["Return HostIdentity"]

    style LoadOrCreate fill:#f9f9f9,stroke:#333,stroke-width:1px
    style ReadValidate fill:#f9f9f9,stroke:#333,stroke-width:1px
```
*Sources: [packages/plugin/src/identity-store.ts:74-131]*

Sources:
- [packages/plugin/src/identity-store.ts:63-131]()
- [packages/plugin/tests/identity-store.test.ts:14-23]()

---

# Page: WebRTC Data Channels and Chunking

# WebRTC Data Channels and Chunking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/vscode/src/werift-rtc.ts](apps/vscode/src/werift-rtc.ts)
- [packages/plugin/src/native-rtc-helper.ts](packages/plugin/src/native-rtc-helper.ts)
- [packages/plugin/src/werift-rtc.ts](packages/plugin/src/werift-rtc.ts)
- [packages/plugin/tests/native-rtc-node-probe.test.ts](packages/plugin/tests/native-rtc-node-probe.test.ts)
- [packages/plugin/tests/werift-rtc.test.ts](packages/plugin/tests/werift-rtc.test.ts)
- [packages/webrtc/src/rtc-adapter.ts](packages/webrtc/src/rtc-adapter.ts)
- [packages/webrtc/src/rtc-chunking.ts](packages/webrtc/src/rtc-chunking.ts)
- [packages/webrtc/src/rtc-data-channel.ts](packages/webrtc/src/rtc-data-channel.ts)
- [packages/webrtc/tests/rtc-chunking.test.ts](packages/webrtc/tests/rtc-chunking.test.ts)
- [packages/webrtc/tests/rtc-data-channel.test.ts](packages/webrtc/tests/rtc-data-channel.test.ts)

</details>



This wiki page covers the implementation of WebRTC data channels, environment-agnostic abstractions, transport-level chunking, and Node.js backend integration within `packages/webrtc` and associated plugin modules. 

The WebRTC transport layer provides low-latency, reliable, and secure message conveyance for the DSH Remote protocol when direct LAN or P2P connections are established, falling back to TURN relay connections when direct connectivity fails.

---

## 1. Environment-Agnostic RTC Adapter (`rtc-adapter.ts`)

To allow the same connection state machine to operate seamlessly across browser environments, Node.js hosts, and desktop plugins without depending on browser globals, `packages/webrtc` defines abstract interfaces mirroring the standard WebRTC API.

Key interfaces include `RtcPeerConnection`, `RtcDataChannel`, and `RtcPeerConnectionFactory` [packages/webrtc/src/rtc-adapter.ts:50-99](). The browser implementation wraps the global `RTCPeerConnection` inside `browserRtcFactory()` [packages/webrtc/src/rtc-adapter.ts:109-141]().

Helper functions such as `summarizeIceCandidate()` parse raw SDP candidate strings to extract candidate types (`host`, `srflx`, `prflx`, `relay`), address families (`ipv4`, `ipv6`), and address scopes (`private`, `public`, `loopback`) for telemetry and path selection without exposing sensitive local network topology [packages/webrtc/src/rtc-adapter.ts:143-160]().

```mermaid
graph TD
    sub5["RtcPeerConnectionFactory"] -->|"creates"| sub6["RtcPeerConnection"]
    sub6 -->|"creates"| sub7["RtcDataChannel"]
    sub8["browserRtcFactory"] -.->|"implements"| sub5
    sub9["ExternalNativePeerConnection"] -.->|"implements"| sub5

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Adapter pattern decoupling business logic from browser or native WebRTC runtimes.*

Sources: `packages/webrtc/src/rtc-adapter.ts` [packages/webrtc/src/rtc-adapter.ts:1-160]()

---

## 2. Data Channel Transport State Machine (`rtc-data-channel.ts`)

The `RtcDataChannelTransport` class implements the complete WebRTC DataChannel connection lifecycle [packages/webrtc/src/rtc-data-channel.ts:150-184](). It owns a single `RTCPeerConnection` and an ordered data channel labeled `dsh`.

- **Signaling**: Emits local offers, answers, and ICE candidates via the `onSignal` callback, and accepts remote signals through `handleSignal()`.
- **Path Detection**: Inspects ICE stats (`getStats()`) to classify active transport paths into `lan`, `p2p`, or `turn` modes.
- **Diagnostics**: Emits telemetry events (`RtcDiagnosticEvent`) regarding candidates, candidate pairs, and state changes.

```mermaid
graph TD
    sub1["RtcDataChannelTransport"] -->|"invokes"| sub2["RtcPeerConnection"]
    sub1 -->|"encodes/decodes via"| sub3["RtcChunkCodec"]
    sub1 -->|"emits signals"| sub4["onSignal"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Component interaction inside `RtcDataChannelTransport`.*

Sources: `packages/webrtc/src/rtc-data-channel.ts` [packages/webrtc/src/rtc-data-channel.ts:1-184](), `packages/webrtc/tests/rtc-data-channel.test.ts` [packages/webrtc/tests/rtc-data-channel.test.ts:1-157]()

---

## 3. SCTP Message Chunking & Reassembly (`rtc-chunking.ts`)

Some WebRTC implementations (such as werift) block SCTP `send()` until an entire message is acknowledged through the congestion window, which stalls large messages when communicating with Chromium. To prevent head-of-line blocking, `RtcChunkCodec` splits large Noise ciphertext frames *below* the DataChannel layer and *above* Noise [packages/webrtc/src/rtc-chunking.ts:1-20]().

### Chunk Frame Layout
When a message exceeds `RTC_CHUNK_PAYLOAD_BYTES` (8 KiB), it is broken down into frames with a 12-byte header:
- **Magic**: 4 bytes (`"RTCH"`, `0x52, 0x54, 0x43, 0x48`) [packages/webrtc/src/rtc-chunking.ts:14-21]()
- **Message ID**: 4 bytes (`uint32`) [packages/webrtc/src/rtc-chunking.ts:15]()
- **Index**: 2 bytes (`uint16`, chunk index) [packages/webrtc/src/rtc-chunking.ts:16]()
- **Total**: 2 bytes (`uint16`, total chunks) [packages/webrtc/src/rtc-chunking.ts:17]()
- **Payload**: Up to `RTC_CHUNK_PAYLOAD_BYTES` bytes [packages/webrtc/src/rtc-chunking.ts:18]()

```mermaid
graph TD
    sub1["NoiseCiphertext"] -->|"passed to"| sub2["RtcChunkCodec.encode"]
    sub2 -->|"splits into"| sub3["ChunkFrames"]
    sub3 -->|"sent over"| sub4["RtcDataChannel"]
    sub4 -->|"received by peer"| sub5["RtcChunkCodec.decode"]
    sub5 -->|"reassembles"| sub6["NoiseCiphertext"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Chunking and reassembly pipeline.*

Sources: `packages/webrtc/src/rtc-chunking.ts` [packages/webrtc/src/rtc-chunking.ts:1-138](), `packages/webrtc/tests/rtc-chunking.test.ts` [packages/webrtc/tests/rtc-chunking.test.ts:1-184]()

---

## 4. Node.js werift and Native Addon Integration (`werift-rtc.ts`, `native-rtc-helper.ts`)

In Node.js environments (such as the host plugin or VS Code extension), WebRTC capabilities are loaded lazily via `loadNodeRtcFactory()` [packages/plugin/src/werift-rtc.ts:133-144]().

1. **Native Addon (`@roamhq/wrtc`)**: Preferred when available because its ICE behavior closely matches browser WebRTC engines [packages/plugin/src/werift-rtc.ts:2-8]().
2. **External Native Helper**: Spawns an external Node or Electron runtime helper process (`native-rtc-helper.ts`) to resolve native modules without corrupting the main process execution context [packages/plugin/src/native-rtc-helper.ts:62-81]().
3. **werift Fallback**: Pure-TypeScript WebRTC implementation used when no native addon can be loaded [packages/plugin/src/werift-rtc.ts:147-161]().

```mermaid
graph TD
    sub1["loadNodeRtcFactory"] -->|"checks"| sub2["isElectronRuntime"]
    sub2 -->|"yes"| sub3["loadExternalNativeRtcFactory"]
    sub2 -->|"no"| sub4["loadNativeRtcFactory"]
    sub3 -->|"fails"| sub5["loadWeriftFactory"]
    sub4 -->|"fails"| sub5
    sub3 -->|"success"| sub6["NativePeerConnection"]
    sub4 -->|"success"| sub6
    sub5 -->|"success"| sub7["WeriftPeerConnection"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 4: RTC factory resolution hierarchy in Node environments.*

Sources: `packages/plugin/src/werift-rtc.ts` [packages/plugin/src/werift-rtc.ts:1-176](), `packages/plugin/src/native-rtc-helper.ts` [packages/plugin/src/native-rtc-helper.ts:1-182]()

---

# Page: Adaptive Transport, Relay and Reconnection

# Adaptive Transport, Relay and Reconnection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/android/src/services/secure-transport.ts](apps/android/src/services/secure-transport.ts)
- [docs/design/webrtc-control-recovery.md](docs/design/webrtc-control-recovery.md)
- [packages/plugin/src/client-connection.ts](packages/plugin/src/client-connection.ts)
- [packages/plugin/src/client-reconnect.ts](packages/plugin/src/client-reconnect.ts)
- [packages/plugin/src/client-secure-transport.ts](packages/plugin/src/client-secure-transport.ts)
- [packages/plugin/tests/client-reconnect-relay.test.ts](packages/plugin/tests/client-reconnect-relay.test.ts)
- [packages/plugin/tests/client-reconnect.test.ts](packages/plugin/tests/client-reconnect.test.ts)
- [packages/plugin/tests/client-secure-transport.test.ts](packages/plugin/tests/client-secure-transport.test.ts)
- [packages/webrtc/src/index.ts](packages/webrtc/src/index.ts)
- [packages/webrtc/src/transport.ts](packages/webrtc/src/transport.ts)
- [packages/webrtc/tests/adaptive-transport.test.ts](packages/webrtc/tests/adaptive-transport.test.ts)

</details>



This page documents the transport layer's adaptive fallback architecture, the Relay transport mechanism, control lease recovery specifications, and the client-side reconnection strategy in `ds-harness-remote`.

---

## 1. Adaptive Transport Fallback Chain

The transport subsystem attempts connections using a prioritized fallback chain: direct WebRTC (LAN/P2P), TURN, and finally WebSocket-based Relay (`packages/plugin/src/client-connection.ts:116-118`). 

`ClientConnection` initializes an `AdaptiveTransport` instance for each candidate transport attempt `[packages/plugin/src/client-connection.ts:84-114]`. If a direct WebRTC connection fails negotiation or times out, the transport triggers `onWebRtcFallback`, falling back to TURN and eventually Relay `[packages/plugin/src/client-connection.ts:97-113]`.

```mermaid
graph TD
  Start["ClientConnection.connect"] --> CheckForce["Config.forceRelay?"]
  CheckForce -->|Yes| TryRelay["Attempt: Relay"]
  CheckForce -->|No| TryDirect["Attempt: Direct WebRTC"]
  
  TryDirect -->|Success| Connected["Connected Remote"]
  TryDirect -->|Failure / Timeout| TryTurn["Attempt: TURN"]
  
  TryTurn -->|Success| Connected
  TryTurn -->|Failure| TryRelay
  
  TryRelay -->|Success| Connected
  TryRelay -->|Failure| Fail["Throw Connection Error"]

  sub-graph CodeEntities
    ClientConnection["ClientConnection [packages/plugin/src/client-connection.ts:43-253]"]
    AdaptiveTransport["AdaptiveTransport [packages/webrtc/src/adaptive-transport.js]"]
    ClientSecureTransport["ClientSecureTransport [packages/plugin/src/client-secure-transport.ts:8-118]"]
  end
```
*Figure 1: Adaptive Transport Fallback Chain Mapping to Code Entities*

Sources: `packages/plugin/src/client-connection.ts:43-253`, `packages/webrtc/src/adaptive-transport.js`

---

## 2. Relay Transport and Capability Negotiation

When direct connections are unavailable or `forceRelay` is enabled, `RelayTransport` manages a WebSocket control channel to the relay server `[packages/webrtc/src/index.ts:39-96]`.

Upon opening the WebSocket connection, the client sends a `hello` control frame specifying its role, device ID, access token, supported protocol versions, and capabilities (`transport.relay`, `transport.relay.attach`) `[packages/webrtc/src/index.ts:78-86]`. Upon receiving `hello.ack`, the client verifies the negotiated capabilities and protocol version, then dispatches a `connect.request` frame targeting the remote host `[packages/webrtc/src/index.ts:166-181]`.

```mermaid
sequenceDiagram
  participant Client as RelayTransport [packages/webrtc/src/index.ts:39]
  participant Server as WebSocket Relay
  
  Client->>Server: WebSocket Open
  Client->>Server: sendControl("hello", { role, deviceId, accessToken, capabilities })
  Server-->>Client: handleSocketMessage("hello.ack", { protocol, capabilities })
  Client->>Server: sendControl("connect.request", { hostDeviceId, preferredTransports })
  Server-->>Client: "connect.accepted" ({ connectionId })
  Note over Client,Server: Secure Noise IK Handshake & Encrypted Relay Frames
```
*Figure 2: Relay Connection and Capability Negotiation*

Sources: `packages/webrtc/src/index.ts:39-183`

---

## 3. Control Lease and Recovery

Bounded control-plane recovery for authenticated Noise sessions is governed by the specification in `docs/design/webrtc-control-recovery.md:1-38`. 

* **Lease Duration:** A connection-scoped authorization lease lasts at most `300000` ms, renewed every `25000` ms while both endpoints confirm the same connection `[docs/design/webrtc-control-recovery.md:11]`.
* **Lease Frames:** `connection.lease.request` carries the `connectionId`, `requestId`, and a Server-signed recovery ticket. `connection.lease.ack` echoes the `requestId` and returns a replacement ticket and `leaseMs=300000` `[docs/design/webrtc-control-recovery.md:13]`.
* **Security Scope:** Recovery tickets are memory-only endpoint secrets bound to the logical connection, device IDs, and identity keys. They restore control routing only and never permit data decryption or reset Noise counters `[docs/design/webrtc-control-recovery.md:13]`.

Sources: `docs/design/webrtc-control-recovery.md:1-38`

---

## 4. Client Reconnection Logic

When carrier transport fails unexpectedly, `ClientReconnect` manages bounded background recovery without replaying in-flight user mutations or RPC requests `[packages/plugin/src/client-reconnect.ts:4-49]`.

* **Backoff Strategy:** Retries draw a delay using full jitter over `[0, maxDelayMs]` (`[packages/plugin/src/client-reconnect.ts:30]`). The first retry also respects this window.
* **Error Filtering:** `canReconnect(error)` evaluates whether a failure is retryable `[packages/plugin/src/client-reconnect.ts:51-61]`. Explicit authentication or revocation errors (such as missing membership or invalid device state) fail closed, while transient network exceptions (`TypeError`, `TRANSPORT_CLOSED`, `CONNECTION_FAILED`) trigger reconnection attempts `[packages/plugin/src/client-reconnect.ts:51-61]`.

Sources: `packages/plugin/src/client-reconnect.ts:1-61`

---

# Page: Bundled WebSocket Implementation

# Bundled WebSocket Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [packages/plugin/dist/index.js](packages/plugin/dist/index.js)
- [packages/plugin/package.json](packages/plugin/package.json)
- [packages/plugin/src/version.ts](packages/plugin/src/version.ts)

</details>



## Purpose and Scope

This page details the bundled WebSocket implementation embedded within `packages/plugin/dist/index.js`. Because the plugin runs in environments where dependency loading or network-fetched modules may be restricted or require self-contained distribution bundles, core components from the upstream `ws` library are bundled directly into the plugin build output. This includes constant definitions, optimized buffer manipulation routines (masking and unmasking), concurrency limiters for pending tasks, and per-message deflate extension handlers.

Sources: `packages/plugin/dist/index.js:1-194`, `packages/plugin/package.json:31-41`

---

## Bundled Module Hierarchy in `index.js`

The build output in `packages/plugin/dist/index.js` encapsulates several discrete CommonJS modules derived from `ws` via `__commonJS` wrappers. These modules establish the runtime constants, buffer utilities, task schedulers, and compression handlers required for handling WebSocket control and data frames.

```mermaid
graph TD
    subgraph "Bundle Entry"
      IndexJS["packages/plugin/dist/index.js"]
    end

    subgraph "Bundled ws Modules"
      Constants["require_constants\npackages/plugin/dist/index.js:42-63"]
      BufferUtil["require_buffer_util\npackages/plugin/dist/index.js:65-138"]
      Limiter["require_limiter\npackages/plugin/dist/index.js:140-188"]
      PerMessageDeflate["require_permessage_deflate\npackages/plugin/dist/index.js:190-194"]
    end

    IndexJS --> Constants
    IndexJS --> BufferUtil
    IndexJS --> Limiter
    IndexJS --> PerMessageDeflate
```

Sources: `packages/plugin/dist/index.js:42-194`

---

## Buffer Utilities and Frame Masking

The buffer utility layer (`require_buffer_util`) provides high-performance operations for concatenating buffers, converting arbitrary data types into Node.js `Buffer` instances, and applying or removing WebSocket frame masking using XOR operations against a 4-byte mask key.

### Key Functions
- `concat(list, totalLength)`: Efficiently merges an array of buffers into a single buffer or returns `EMPTY_BUFFER` if empty [packages/plugin/dist/index.js:71-85]().
- `_mask(source, mask, output, offset, length)` / `_unmask(buffer, mask)`: Performs in-place or output-buffered XOR masking using index-modulo-4 keys (`mask[i & 3]`) [packages/plugin/dist/index.js:86-95]().
- `toBuffer(data)`: Normalizes input data (whether `ArrayBuffer`, ArrayBuffer views, or existing Buffers) into a fast-allocation buffer species [packages/plugin/dist/index.js:102-115]().

An optional native binding check attempts to load the `bufferutil` module at runtime; if present and frame lengths exceed specific thresholds (48 bytes for masking, 32 bytes for unmasking), optimized native routines are invoked instead of pure JavaScript loops [packages/plugin/dist/index.js:123-136]().

```mermaid
graph TD
    subgraph "Buffer Processing Pipeline"
      InputData["Raw Data Input"] --> ToBuffer["toBuffer\npackages/plugin/dist/index.js:102-115"]
      ToBuffer --> CheckNative{"Native bufferutil available?"}
      CheckNative -- "Yes & length >= threshold" --> NativeOp["Native bufferutil mask/unmask"]
      CheckNative -- "No or small payload" --> FallbackOp["JavaScript XOR Loop\npackages/plugin/dist/index.js:86-95"]
      NativeOp --> OutputFrame["Processed Frame Buffer"]
      FallbackOp --> OutputFrame
    end
```

Sources: `packages/plugin/dist/index.js:65-138`

---

## Concurrency Limiting (`Limiter`)

The `Limiter` class manages queued execution of asynchronous or synchronous tasks with a configurable concurrency ceiling. This is utilized internally during connection handshakes, stream processing, or frame queue flushing where unthrottled concurrent execution could exhaust file descriptors or memory.

### Class Structure
- `constructor(concurrency)`: Initializes a limiter with a max concurrency value (defaulting to `Infinity`) and an empty job array [packages/plugin/dist/index.js:146-161]().
- `add(job)`: Pushes a new job function onto the internal queue and triggers execution [packages/plugin/dist/index.js:168-171]().
- `[kRun]()`: Internal private runner that checks pending jobs against concurrency limits and executes next items [packages/plugin/dist/index.js:177-184]().

Sources: `packages/plugin/dist/index.js:140-188`

---

## Per-Message Deflate Extension

The per-message deflate module (`require_permessage_deflate`) integrates with Node.js's built-in `zlib` module to negotiate and execute frame compression and decompression extensions, reducing payload size across the WebSocket transport [packages/plugin/dist/index.js:190-194]().

Sources: `packages/plugin/dist/index.js:190-194`

---

# Page: Host Plugin Runtime

# Host Plugin Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/protocol.md](docs/protocol.md)
- [packages/plugin/src/index.ts](packages/plugin/src/index.ts)
- [packages/plugin/src/service.ts](packages/plugin/src/service.ts)
- [packages/plugin/tests/plugin-lifecycle.test.ts](packages/plugin/tests/plugin-lifecycle.test.ts)
- [packages/protocol/src/index.ts](packages/protocol/src/index.ts)
- [packages/protocol/tests/control-frame.test.ts](packages/protocol/tests/control-frame.test.ts)
- [packages/protocol/tests/protocol.test.ts](packages/protocol/tests/protocol.test.ts)
- [scripts/verify-dsh-plugin.mjs](scripts/verify-dsh-plugin.mjs)

</details>



## Purpose and Scope

The Host Plugin Runtime (`HostPluginRuntime`) serves as the core server-side execution environment for `ds-harness-remote`, embedding within the DeepSeek Harness Cordis container architecture. It manages peer connection lifecycles, cryptographic identity verification, RPC message routing, and delegates workspace interactions to domain-specific bridges including Harness, CodeX, and Agent Client Protocol (ACP) backends. 

This is a parent overview page. For granular details regarding lifecycle execution, connection routing, gateway integration, and remote tools, refer to the child sections linked throughout this document.

---

## Architecture Overview

```mermaid
graph TD
    sub5["Cordis Container"]
    sub5 -->|apply| nodeApp["apply(ctx, entry) packages/plugin/src/index.ts:103-154"]
    nodeApp -->|activate| nodeRuntime["HostPluginRuntime packages/plugin/src/service.ts:64-82"]
    
    nodeRuntime --> nodeConn["ConnectionController packages/plugin/src/service.ts:65"]
    nodeConn -->|per-peer| nodeRouter["RpcRouter packages/plugin/src/service.ts:140-152"]
    
    nodeRouter --> nodeHarness["HarnessRemoteBridge packages/plugin/src/service.ts:101-121"]
    nodeRouter --> nodeCodex["CodexRemoteDomain packages/plugin/src/service.ts:97"]
    nodeRouter --> nodeAcp["AcpRemoteGateway packages/plugin/src/service.ts:98"]
    nodeRouter --> nodeFiles["RemoteFileViewerBridge packages/plugin/src/service.ts:123-126"]
```
*Sources: `packages/plugin/src/index.ts:103-154`, `packages/plugin/src/service.ts:64-152`*

---

## 4.1 Plugin Lifecycle, CLI and Configuration

The plugin initializes via the Cordis plugin entrypoint `apply()` and activates when the underlying `typertGateway` and `connection` services become available (`packages/plugin/src/index.ts:103-154`). It enforces manifest integrity through build verification scripts (`scripts/verify-dsh-plugin.mjs:1-35`), validates `dsh-plugin.json` configurations, manages Hot Module Replacement (HMR) safe settings bindings, and exposes a CLI for administrative workflows.

For full details on manifest verification, configuration schemas, control runtimes, and startup sequences, see [Plugin Lifecycle, CLI and Configuration](#4.1).

*Sources: `packages/plugin/src/index.ts:103-154`, `scripts/verify-dsh-plugin.mjs:1-35`*

---

## 4.2 Connection Controller and RPC Routing

The `ConnectionController` (`packages/plugin/src/service.ts:65`) coordinates multiple authenticated client peer channels, maintaining isolated state per connection. Incoming RPC payloads and events are dispatched through the `RpcRouter` (`packages/plugin/src/service.ts:140-152`), which handles loopback control routes, streaming telemetry, and protocol version enforcement.

For details on multi-client isolation, per-peer channels, and loopback dispatch, see [Connection Controller and RPC Routing](#4.2).

*Sources: `packages/plugin/src/service.ts:65-152`*

---

## 4.3 Harness Bridges and Typert Gateway

To support DeepSeek Harness workspaces, the host runtime leverages `HarnessRemoteBridge` alongside `TypertGatewaySwitch` and `LocalTypertGateway` (`packages/plugin/src/service.ts:101-122`, `packages/plugin/src/index.ts:124-151`). This subsystem translates remote protocol requests into native gateway operations while ensuring session format compatibility across remote plugin boundaries.

For details on protocol translation, gateways, and session wrappers, see [Harness Bridges and Typert Gateway](#4.3).

*Sources: `packages/plugin/src/service.ts:101-122`, `packages/plugin/src/index.ts:124-151`*

---

## 4.4 Files, Terminals and Remote Tools

The host plugin runtime provides remote tool handlers such as workspace file upload/download bounds, terminal session policies, and remote file content providers (`packages/plugin/src/service.ts:123-154`). These tools operate under strict access controls enforced by terminal owners and path authority resolvers.

For details on agent remote tools, file transfer size limits, and workspace integration, see [Files, Terminals and Remote Tools](#4.4).

*Sources: `packages/plugin/src/service.ts:123-154`, `packages/plugin/src/remote-tools.js`*

---

# Page: Plugin Lifecycle, CLI and Configuration

# Plugin Lifecycle, CLI and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/android/app.json](apps/android/app.json)
- [apps/android/package.json](apps/android/package.json)
- [dsh-plugin.json](dsh-plugin.json)
- [packages/plugin/dsh-plugin.json](packages/plugin/dsh-plugin.json)
- [packages/plugin/src/cli.ts](packages/plugin/src/cli.ts)
- [packages/plugin/src/config.ts](packages/plugin/src/config.ts)
- [packages/plugin/src/control-runtime.ts](packages/plugin/src/control-runtime.ts)
- [packages/plugin/src/hmr-safe-settings.ts](packages/plugin/src/hmr-safe-settings.ts)
- [packages/plugin/src/index.ts](packages/plugin/src/index.ts)
- [packages/plugin/tests/cli.test.ts](packages/plugin/tests/cli.test.ts)
- [packages/plugin/tests/config.test.ts](packages/plugin/tests/config.test.ts)
- [packages/plugin/tests/control-runtime.test.ts](packages/plugin/tests/control-runtime.test.ts)
- [packages/plugin/tests/hmr-safe-settings.test.ts](packages/plugin/tests/hmr-safe-settings.test.ts)
- [packages/plugin/tests/plugin-lifecycle.test.ts](packages/plugin/tests/plugin-lifecycle.test.ts)
- [scripts/verify-dsh-plugin.mjs](scripts/verify-dsh-plugin.mjs)

</details>



## Purpose and Scope

This page details the host-side plugin runtime entrypoint, Cordis integration framework, schema validation, manifest verification rules, control plane routing, HMR-safe settings, and CLI administration utilities implemented in `packages/plugin/`. It covers how the plugin bootstraps within the DeepSeek Harness (DSH) host environment, manages user configuration, dispatches loopback control commands, and provides administrative commands via the command-line interface.

---

## 1. Plugin Entrypoint, Cordis Context, and Activation Flow

The plugin entrypoint is exported from `packages/plugin/src/index.ts` [packages/plugin/src/index.ts:45]() as `name = 'ds-harness-remote'` [packages/plugin/src/index.ts:45]() with the primary initialization function `apply` [packages/plugin/src/index.ts:103](). 

When the DSH host loads the plugin, it calls `apply(ctx, entry)` [packages/plugin/src/index.ts:103] within a Cordis `Context` [packages/plugin/src/index.ts:37](). The activation sequence inspects the active transport carrier via `TypertGatewaySwitch` [packages/plugin/src/index.ts:147]() and evaluates whether an official Harness `connection` and `webServer` are available [packages/plugin/src/index.ts:124](). If the carrier is not yet ready, a pending control runtime (`PluginControlRuntime`) [packages/plugin/src/index.ts:132]() is installed to handle bootstrap loopback requests until full activation proceeds via `activate()` [packages/plugin/src/index.ts:145]().

```mermaid
graph TD
    sub5["Cordis Context & Apply Entrypoint"]
    sub5 --> A["apply(ctx, entry)\npackages/plugin/src/index.ts:103"]
    A --> B["locateEntryId(ctx)\npackages/plugin/src/index.ts:105"]
    B --> C["ctx.inject(['settings', 'connection', 'typertGateway'], activateWhenCarrierReady)\npackages/plugin/src/index.ts:153"]
    C --> D{"TypertGatewaySwitch.supportsCarrier()\npackages/plugin/src/index.ts:147"}
    D -- "No" --> E["installPendingControl()\npackages/plugin/src/index.ts:129"]
    E --> F["New PluginControlRuntime()\npackages/plugin/src/control-runtime.ts:59"]
    D -- "Yes" --> G["startActiveRuntime()\npackages/plugin/src/index.ts:143"]
    G --> H["activate(activeContext, readConfig, entryId)\npackages/plugin/src/index.ts:156"]
```
*Sources: [packages/plugin/src/index.ts:37-180](), [packages/plugin/tests/plugin-lifecycle.test.ts:19-128]()*

---

## 2. Manifest Verification and Component Standards

The plugin declares its metadata, dependencies, and facets through two main component manifests: the root-level `dsh-plugin.json` and the package-level `packages/plugin/dsh-plugin.json`. Both follow the DSH plugin specification `0.15` [packages/plugin/dsh-plugin.json:2]().

| Manifest Field | Value / Path | Description |
|---|---|---|
| `$schema` | `https://dsh.community/schemas/dsh-plugin-0.15.json` | DSH component schema reference [packages/plugin/dsh-plugin.json:2]() |
| `id` | `com.r2049.ds-harness-remote` | Canonical plugin installation identifier [packages/plugin/dsh-plugin.json:3]() |
| `name` | `ds-harness-remote` | Package name [packages/plugin/dsh-plugin.json:4]() |
| `version` | `0.6.3` | Semver version string [packages/plugin/dsh-plugin.json:5]() |
| `facets.host.entry` | `dist/index.js` (npm) / `index.js` (root) | Host-side compiled bundle entrypoint [packages/plugin/dsh-plugin.json:8-11](), [dsh-plugin.json:8-11]() |

Build verification scripts such as `scripts/verify-dsh-plugin.mjs` validate that package manifests, version numbers, export paths, and Cordis patches (`cordis.patch.yml`) remain synchronized and do not reference deprecated TUI command hooks [scripts/verify-dsh-plugin.mjs:1-125]().

```mermaid
graph TD
    sub6["Manifest Verification Pipeline"]
    sub6 --> A["scripts/verify-dsh-plugin.mjs\nscripts/verify-dsh-plugin.mjs:8"]
    A --> B["Read package.json\nscripts/verify-dsh-plugin.mjs:9"]
    A --> C["Read packages/plugin/package.json\nscripts/verify-dsh-plugin.mjs:10"]
    A --> D["Read dsh-plugin.json & packages/plugin/dsh-plugin.json\nscripts/verify-dsh-plugin.mjs:11"]
    B --> E["Assert Uniform Names & Versions\nscripts/verify-dsh-plugin.mjs:14"]
    C --> E
    D --> E
    E --> F["Assert Host Facet Entry Points\nscripts/verify-dsh-plugin.mjs:21"]
    F --> G["Assert Absence of Retired TUI Subscriptions\nscripts/verify-dsh-plugin.mjs:23"]
```
*Sources: [packages/plugin/dsh-plugin.json:1-18](), [dsh-plugin.json:1-18](), [scripts/verify-dsh-plugin.mjs:1-125]()*

---

## 3. Configuration Schema, Volatile State and Resolution

The plugin configuration is defined in `packages/plugin/src/config.ts` [packages/plugin/src/config.ts:8](). It provides type definitions for `Config`, `ResolvedConfig` [packages/plugin/src/config.ts:69](), and validation schemas implemented via Schemastery (`entryConfigSchema`) [packages/plugin/src/config.ts:107]() and Zod (`configSchema`) [packages/plugin/src/config.ts:163]().

On DSH 0.1.7-rc.1 and newer, the settings schema leverages `.volatile()` [packages/plugin/src/config.ts:145](), allowing the entry configuration to be live-editable without restarting the harness instance. Edits are persisted in the active profile's `cordis.patch.yml` under the entry id.

### Default Configuration Properties

```ts
export interface ResolvedConfig {
  enabled: boolean
  role: 'host' | 'client' | 'both'
  serverUrl?: string
  deviceName: string
  forceRelay: boolean
  rotatePinnedPeerKey: boolean
  logLevel: 'debug' | 'info' | 'warn' | 'error'
  reconnect: {
    enabled: boolean
    initialDelayMs: number
    maxDelayMs: number
    jitter: number
  }
  terminal: { enabled: boolean }
  remoteTools?: { enabled: boolean }
  sidebar: { entry: 'standard' | 'compact' }
  hostControl?: { enabled: boolean }
  loopback: { ports: number[] }
  codex: ResolvedCodexConfig
  cursor: ResolvedCursorConfig
  acp?: ResolvedAcpConfig
}
```
*Sources: [packages/plugin/src/config.ts:1-184](), [packages/plugin/tests/config.test.ts:1-87]()*

---

## 4. Control Runtime and Local API Loopback

The loopback control runtime (`PluginControlRuntime`) manages administrative calls and settings synchronization over local IPC routes [packages/plugin/src/control-runtime.ts:59](). It registers endpoints with the host web server and RPC dispatcher (`registerControlRoute`) [packages/plugin/src/control-runtime.ts:77]().

```mermaid
graph TD
    sub7["Control Runtime Endpoint Dispatch"]
    sub7 --> A["PluginControlRuntime.handle(endpoint, payload, signal)\npackages/plugin/src/control-runtime.ts:98"]
    A --> B{"Endpoint Name"}
    B -- "settings.get" --> C["this.settingsView()\npackages/plugin/src/control-runtime.ts:104"]
    B -- "settings.server.set" --> D["this.setServer(payload)\npackages/plugin/src/control-runtime.ts:106"]
    B -- "settings.role.set" --> E["this.setRole(payload)\npackages/plugin/src/control-runtime.ts:107"]
    B -- "host.reconnect" --> F["this.host.reconnectHost()\npackages/plugin/src/control-runtime.ts:127"]
    B -- "settings.logout" --> G["this.logout()\npackages/plugin/src/control-runtime.ts:114"]
    B -- "status" --> H["ControlStatusStream\npackages/plugin/src/control-runtime.ts:130"]
```
*Sources: [packages/plugin/src/control-runtime.ts:1-143](), [packages/plugin/tests/control-runtime.test.ts:1-131]()*

---

## 5. HMR-Safe Settings and Lifecycle Recovery

Hot Module Replacement (HMR) safety is implemented in `packages/plugin/src/hmr-safe-settings.ts` [packages/plugin/src/index.ts:28](). It ensures that when plugin modules are reloaded during development or configuration updates, underlying cryptographic identities (`IdentityStore`), active peer connections, and credential stores [packages/plugin/src/server-credentials.ts:1]() are preserved without requiring a full harness process restart.

*Sources: [packages/plugin/src/index.ts:28](), [packages/plugin/src/hmr-safe-settings.ts:1]()*

---

## 6. Remote CLI Implementation

The command-line interface logic is implemented in `packages/plugin/src/cli.ts` and tested via `packages/plugin/tests/cli.test.ts` [packages/plugin/tests/cli.test.ts:16](). It exposes administrative commands including `login` [packages/plugin/tests/cli.test.ts:17](), `logout` [packages/plugin/tests/cli.test.ts:105](), and `status` [packages/plugin/tests/cli.test.ts:145]().

The CLI interacts with `HostServerApi` [packages/plugin/src/server-api.ts:1]() to perform QR-based OAuth flows against the remote signaling server, store session tokens securely in `ServerCredentialStore`, and manage local device identities (`IdentityStore`) [packages/plugin/src/identity-store.ts:1]().

*Sources: [packages/plugin/src/cli.ts:1](), [packages/plugin/tests/cli.test.ts:16-152](), [packages/plugin/src/server-api.ts:1]()*

---

# Page: Connection Controller and RPC Routing

# Connection Controller and RPC Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/client-core/src/index.ts](packages/client-core/src/index.ts)
- [packages/client-core/src/remote-gateway.ts](packages/client-core/src/remote-gateway.ts)
- [packages/client-core/tests/client-core.test.ts](packages/client-core/tests/client-core.test.ts)
- [packages/plugin/src/connection-controller.ts](packages/plugin/src/connection-controller.ts)
- [packages/plugin/src/control-route.ts](packages/plugin/src/control-route.ts)
- [packages/plugin/src/control-stream.ts](packages/plugin/src/control-stream.ts)
- [packages/plugin/src/rpc-router.ts](packages/plugin/src/rpc-router.ts)
- [packages/plugin/src/status-stream.ts](packages/plugin/src/status-stream.ts)
- [packages/plugin/tests/connection-controller.test.ts](packages/plugin/tests/connection-controller.test.ts)
- [packages/plugin/tests/control-stream.test.ts](packages/plugin/tests/control-stream.test.ts)
- [packages/plugin/tests/multi-client-runtime.test.ts](packages/plugin/tests/multi-client-runtime.test.ts)
- [packages/plugin/tests/rpc-router.test.ts](packages/plugin/tests/rpc-router.test.ts)
- [packages/plugin/tests/status-stream.test.ts](packages/plugin/tests/status-stream.test.ts)
- [packages/protocol/tests/error-codes.test.ts](packages/protocol/tests/error-codes.test.ts)

</details>



## Purpose and Scope
This page covers the implementation and data flow of the host-side connection management and message routing sub-system within `ds-harness-remote`. It details how `ConnectionController` manages concurrent per-peer secure channels, how `RpcRouter` validates and dispatches remote procedure calls (RPCs) across various host bridges (such as CodeX, ACP, and Harness remote gateways), how multi-client isolation is enforced, and how loopback control routes and status event streams (`ControlStatusStream`) operate.

Sources: `packages/plugin/src/connection-controller.ts:1-52()`, `packages/plugin/src/rpc-router.ts:75-90()`, `packages/plugin/src/control-route.ts:47-76()`

---

## Per-Peer Channels and `ConnectionController`

The `ConnectionController` class is responsible for managing active client connections on the host plugin runtime [packages/plugin/src/connection-controller.ts:44-52()]. When a peer establishes a transport layer connection, it must complete a Noise IK handshake and present valid membership identifiers.

### Key Lifecycle Operations
1. **Acceptance & Validation**: `ConnectionController.accept(channel)` verifies that the incoming `AuthenticatedPeerChannel` uses `Noise_IK_25519_ChaChaPoly_SHA256`, contains non-empty `connectionId` and `membershipId`, and that the peer's device identity is recognized as trusted by the local `IdentityStore` [packages/plugin/src/connection-controller.ts:60-70()].
2. **Connection Collision & Replacement**: If a connection with the same `connectionId` or from the same `peerDeviceId` already exists, the controller disconnects the older session with code `CONNECTION_REPLACED` before registering the new session [packages/plugin/src/connection-controller.ts:71-90()].
3. **Channel Message Binding**: An `ActiveConnection` is stored in an internal map (`active`), binding the channel, its dedicated `RpcRouter`, and an incoming message listener (`channel.onMessage`) [packages/plugin/src/connection-controller.ts:91-112()].

```mermaid
classDiagram
    class ConnectionController {
        -Map~string,ActiveConnection~ active
        -Promise~void~ acceptQueue
        +accept(channel: AuthenticatedPeerChannel) Promise~void~
        +isOnline() boolean
        +connectionCount() number
        +connectedPeers() ConnectedPeer[]
        +revoke(deviceId: string) Promise~void~
        +closeConnection(connectionId: string, code: string) Promise~boolean~
        -acceptOne(channel: AuthenticatedPeerChannel) Promise~void~
        -disconnect(connection: ActiveConnection, code: string) Promise~void~
    }

    class ActiveConnection {
        +AuthenticatedPeerChannel channel
        +RpcRouter router
        +unsubscribe() void
    }

    class AuthenticatedPeerChannel {
        +string peerDeviceId
        +string peerIdentityKey
        +string mode
        +SecurityContext security
        +close(code: string) Promise~void~
        +onMessage(handler: fn) void
    }

    ConnectionController --> ActiveConnection : "manages"
    ActiveConnection --> AuthenticatedPeerChannel : "wraps"
```
*Figure 1: `ConnectionController` and `ActiveConnection` entity relationships.*

Sources: `packages/plugin/src/connection-controller.ts:44-112()`, `packages/plugin/tests/connection-controller.test.ts:10-75()`

---

## RPC Dispatch and `RpcRouter`

The `RpcRouter` class handles the execution and dispatch of incoming wire messages of type `rpc.request` [packages/plugin/src/rpc-router.ts:75-105()]. 

### Request Validation and Flow
1. **Message Type Checking**: Only messages of type `rpc.request` are processed on the host business channel; others yield an `INVALID_MESSAGE` error [packages/plugin/src/rpc-router.ts:102-105()].
2. **Schema and Method Allowlisting**: The wire request payload is validated against `wireRequestSchema`, and the method must exist within the global `apiMethods` registry (e.g., `harness.transport.describe`, `harness.remote.call`, `codex.app.call`, `agent.acp.call`) [packages/plugin/src/rpc-router.ts:106-110()].
3. **Concurrency Limiting**: If pending requests exceed `maxPending` (default 128), a `RATE_LIMITED` error response is returned with a retryable flag [packages/plugin/src/rpc-router.ts:79-80(), 112-114()].
4. **Subsystem Routing (`invoke`)**: Methods are routed to their respective bridges:
   - `harness.transport.describe`: Returns capabilities and available workspace types [packages/plugin/src/rpc-router.ts:149-166()].
   - `remote.history.configure`: Toggles history compaction across active bridges [packages/plugin/src/rpc-router.ts:167-173()].
   - `harness.remote.*`: Routed to `HarnessRemoteBridge` [packages/plugin/src/rpc-router.ts:174-175()].
   - `codex.app.*`: Routed to `CodexPeerBridge` [packages/plugin/src/rpc-router.ts:39-47()].
   - `agent.acp.*`: Routed to `AcpPeerBridge` [packages/plugin/src/rpc-router.ts:48-56()].

```mermaid
sequenceDiagram
    participant Client as RemoteClientCore
    participant CC as ConnectionController
    participant Router as RpcRouter
    participant Bridge as HarnessRemoteBridge

    Client->>CC: Send RemoteMessage (rpc.request)
    CC->>Router: handle(message)
    Router->>Router: Validate wireRequestSchema & apiMethods
    alt Exceeds maxPending
        Router-->>Client: rpc.error (RATE_LIMITED)
    else Valid Request
        Router->>Bridge: invoke method (e.g., harness.remote.call)
        Bridge-->>Router: Result data / error
        Router-->>Client: rpc.response / rpc.error
    end
```
*Figure 2: RPC message flow from client through `ConnectionController` and `RpcRouter`.*

Sources: `packages/plugin/src/rpc-router.ts:75-180()`, `packages/client-core/src/index.ts:73-122()`

---

## Multi-Client Isolation

`ConnectionController` maintains independent active channels for multiple authenticated client devices (e.g., a phone and a desktop client simultaneously) [packages/plugin/tests/connection-controller.test.ts:21-75()]. 

- **Independent Routers**: Each accepted peer channel instantiates its own `RpcRouter` via `RpcRouterFactory` [packages/plugin/src/connection-controller.ts:39-42(), 91-94()].
- **Targeted Dispatches**: When a client sends an RPC request, the response or outbound stream event is pushed strictly back through that specific client's secure channel wrapper, preventing cross-talk or data leakage between clients [packages/plugin/tests/connection-controller.test.ts:118-142()].

Sources: `packages/plugin/src/connection-controller.ts:112-150()`, `packages/plugin/tests/connection-controller.test.ts:21-145()`

---

## Control/Status Streams and Loopback Control Routes

Local plugin control operations and browser UI status feeds communicate via loopback control routes mounted under a designated prefix [packages/plugin/src/control-route.ts:4-12()].

### Loopback Routes and Endpoints
- **Prefix Path**: `CONTROL_RPC_PREFIX` (`/ds-harness-remote`) defines the namespace for loopback operations [packages/plugin/src/control-route.ts:5()].
- **Status Stream**: `STATUS_STREAM_PATH` (`/ds-harness-remote/status.events`) provides a Server-Sent Events (SSE) stream (`ControlStatusStream`) that pushes connection status baselines and live state changes to subscribers [packages/plugin/src/control-route.ts:8-11(), packages/plugin/tests/control-stream.test.ts:37-60()].
- **Route Registration**: `registerControlRoute` binds handlers either to an internal HTTP web server (`HostWebServerLike`) or falls back to legacy unary RPC handle mechanisms [packages/plugin/src/control-route.ts:47-76()].

Sources: `packages/plugin/src/control-route.ts:1-76()`, `packages/plugin/tests/control-stream.test.ts:37-115()`

---

# Page: Harness Bridges and Typert Gateway

# Harness Bridges and Typert Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/plugin/src/harness-remote-bridge.ts](packages/plugin/src/harness-remote-bridge.ts)
- [packages/plugin/src/plugin-route-bridge.ts](packages/plugin/src/plugin-route-bridge.ts)
- [packages/plugin/src/plugin-route-client.ts](packages/plugin/src/plugin-route-client.ts)
- [packages/plugin/src/remote-typert-gateway.ts](packages/plugin/src/remote-typert-gateway.ts)
- [packages/plugin/src/session-format-compat.ts](packages/plugin/src/session-format-compat.ts)
- [packages/plugin/src/typert-gateway-contract.ts](packages/plugin/src/typert-gateway-contract.ts)
- [packages/plugin/src/typert-gateway-switch.ts](packages/plugin/src/typert-gateway-switch.ts)
- [packages/plugin/tests/harness-remote-bridge.test.ts](packages/plugin/tests/harness-remote-bridge.test.ts)
- [packages/plugin/tests/native-stream-recovery.test.ts](packages/plugin/tests/native-stream-recovery.test.ts)
- [packages/plugin/tests/plugin-route-bridge.test.ts](packages/plugin/tests/plugin-route-bridge.test.ts)
- [packages/plugin/tests/plugin-route-client.test.ts](packages/plugin/tests/plugin-route-client.test.ts)
- [packages/plugin/tests/plugin-route-dispatcher.test.ts](packages/plugin/tests/plugin-route-dispatcher.test.ts)
- [packages/plugin/tests/remote-typert-gateway.test.ts](packages/plugin/tests/remote-typert-gateway.test.ts)
- [packages/plugin/tests/typert-gateway-switch.test.ts](packages/plugin/tests/typert-gateway-switch.test.ts)

</details>



This page covers the core host-side and client-side integration components that bridge remote peer requests into DeepSeek Harness services. It details `HarnessRemoteBridge`, the runtime `TypertGatewaySwitch`, `RemoteTypertGateway`, session format compatibility layers, and plugin route bridging mechanisms.

---

## 1. Harness Remote Bridge (`HarnessRemoteBridge`)

`HarnessRemoteBridge` exposes a strictly controlled subset of the DeepSeek Harness Typert API to authenticated remote peers [packages/plugin/src/harness-remote-bridge.ts:33-1284](). It acts as the primary validation and routing gate for remote RPC calls, streams, and chunked binary transfers.

### Allowlisting and Validation
All incoming requests are validated against `HARNESS_REMOTE_ALLOWLIST`, a fixed set of permitted Typert namespaces and methods [packages/plugin/src/harness-remote-bridge.ts:112-206](). Operations that could bypass security or modify protected runtime settings (such as remote updates to the `ds-harness-remote` plugin itself) are strictly intercepted and rejected with `PERMISSION_DENIED` [packages/plugin/tests/harness-remote-bridge.test.ts:32-105]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    Client["RemoteClientCore"] -->|"harness.remote.call"| Bridge["HarnessRemoteBridge"]
    Bridge -->|"Zod schema validation"| Schema["callSchema"]
    Schema -->|"Check allowlist"| Allow["HARNESS_REMOTE_ALLOWLIST"]
    Allow -->|"Dispatch"| Gateway["TypertGatewayLike"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for `HarnessRemoteBridge` request validation.*

Sources: [packages/plugin/src/harness-remote-bridge.ts:61-206](), [packages/plugin/tests/harness-remote-bridge.test.ts:32-105]()

### Binary and Chunked Transfers
For large payloads exceeding standard message sizes, `HarnessRemoteBridge` handles chunked assembly via `MAX_HARNESS_API_TRANSFER_BYTES` and `MAX_ACTIVE_TRANSFERS_PER_DIRECTION`, ensuring bounded memory usage during file uploads, downloads, and rendering operations [packages/plugin/src/harness-remote-bridge.ts:20-26]().

Sources: [packages/plugin/src/harness-remote-bridge.ts:1-26]()

---

## 2. Typert Gateway Switch (`TypertGatewaySwitch`)

`TypertGatewaySwitch` maintains a stable reference to the official Typert `gateway` service while dynamically switching its underlying execution target between local handlers (`LocalTypertGateway`) and remote host connections (`RemoteTypertGateway`) [packages/plugin/src/typert-gateway-switch.ts:46-123]().

### Local vs Remote Dispatch
When operating in local mode, calls use the gateway's native dispatcher while preserving the calling peer's identity and abort signal [packages/plugin/tests/typert-gateway-switch.test.ts:11-60](). When a remote target is selected via `selectRemote()`, dispatch calls are routed over the encrypted remote channel without executing local handlers [packages/plugin/tests/typert-gateway-switch.test.ts:37-46]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    Caller["RuntimeGateway"] -->|"invoke / dispatchRpc"| Switch["TypertGatewaySwitch"]
    Switch -->|"remoteTarget === undefined"| Local["localDispatch"]
    Switch -->|"remoteTarget !== undefined"| Remote["RemoteTypertGateway.dispatch"]
    Local -->|"Execute"| LocalGateway["TypertGatewayLike"]
    Remote -->|"Tunnel"| SecureChannel["RemoteClientCore"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Execution routing inside `TypertGatewaySwitch`.*

Sources: [packages/plugin/src/typert-gateway-switch.ts:47-145](), [packages/plugin/tests/typert-gateway-switch.test.ts:11-110]()

Sources: [packages/plugin/src/typert-gateway-switch.ts:1-349](), [packages/plugin/tests/typert-gateway-switch.test.ts:1-120]()

---

## 3. Remote Typert Gateway Client (`RemoteTypertGateway`)

`RemoteTypertGateway` implements the client-side alpha Gateway carrier over the authenticated remote channel [packages/plugin/src/remote-typert-gateway.ts:29-38]().

### Direct and Transferred Calls
`RemoteTypertGateway` attempts direct RPC invocation via `harness.remote.call` if the payload size is below `DIRECT_REMOTE_CALL_BYTES` [packages/plugin/src/remote-typert-gateway.ts:23-70](). If the response or request triggers a `RESPONSE_TOO_LARGE` error, it automatically falls back to bounded chunked transfers (`harness.remote.transfer.*`) [packages/plugin/src/remote-typert-gateway.ts:61-70](), [packages/plugin/tests/remote-typert-gateway.test.ts:95-124]().

Sources: [packages/plugin/src/remote-typert-gateway.ts:1-488](), [packages/plugin/tests/remote-typert-gateway.test.ts:1-164]()

---

## 4. Session Format Compatibility Layer

To support older host instances and compatibility modes (such as `legacy-to-v3`), `session-format-compat.ts` normalizes session records, event types, and assistant message streams [packages/plugin/src/session-format-compat.ts:1-16]().

- **Event Type Mapping**: Translates legacy codes like `tool/code-dispatch` to `tool/ptc-dispatch` [packages/plugin/src/session-format-compat.ts:118-122]().
- **Gap Insertion**: Inserts `legacy/session-gap` synthetic events when sequence numbers contain gaps [packages/plugin/src/session-format-compat.ts:36-52]().
- **Header Normalization**: Ensures delegation depth and version fields conform to target spec v3 [packages/plugin/src/session-format-compat.ts:88-96]().

Sources: [packages/plugin/src/session-format-compat.ts:1-193]()

---

## 5. Plugin Route Bridge and Client

`PluginRouteBridge` and its corresponding client component forward bounded HTTP-style POST requests to local plugin web routes (such as ds-bot's `api/bot`) over the secure remote tunnel [packages/plugin/src/plugin-route-bridge.ts:7-49]().

### Route and Operation Allowlisting
Only exact routes listed in `PLUGIN_ROUTE_ALLOWLIST` (e.g. `api/bot`) and explicitly reviewed operations in `BOT_REMOTE_OPERATIONS` (such as `state`, `send`, `approval-answer`) are permitted [packages/plugin/src/plugin-route-bridge.ts:8-17](). All unreviewed endpoints, administrative actions, and malformed structures are rejected with `INVALID_MESSAGE` [packages/plugin/tests/plugin-route-bridge.test.ts:23-85]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    Caller["Client UI Shell"] -->|"PluginRouteCallParams"| Bridge["PluginRouteBridge.call"]
    Bridge -->|"zod parse"| Schema["callSchema"]
    Schema -->|"Validate route"| AllowList["PLUGIN_ROUTE_ALLOWLIST"]
    Schema -->|"Validate op"| Ops["BOT_REMOTE_OPERATIONS"]
    AllowList -->|"Dispatch"| Dispatcher["PluginRouteDispatcher"]
    Ops -->|"Dispatch"| Dispatcher

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 3: Validation and routing flow inside `PluginRouteBridge`.*

Sources: [packages/plugin/src/plugin-route-bridge.ts:1-93](), [packages/plugin/tests/plugin-route-bridge.test.ts:1-114]()

---

# Page: Files, Terminals and Remote Tools

# Files, Terminals and Remote Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/plugin/src/acp/peer-bridge.ts](packages/plugin/src/acp/peer-bridge.ts)
- [packages/plugin/src/codex-workspace-bridge.ts](packages/plugin/src/codex-workspace-bridge.ts)
- [packages/plugin/src/remote-file-content-provider.ts](packages/plugin/src/remote-file-content-provider.ts)
- [packages/plugin/src/remote-file-upload.ts](packages/plugin/src/remote-file-upload.ts)
- [packages/plugin/src/remote-session-tools.ts](packages/plugin/src/remote-session-tools.ts)
- [packages/plugin/src/remote-tools.ts](packages/plugin/src/remote-tools.ts)
- [packages/plugin/src/workspace-bridge.ts](packages/plugin/src/workspace-bridge.ts)
- [packages/plugin/tests/acp-connection-isolation.test.ts](packages/plugin/tests/acp-connection-isolation.test.ts)
- [packages/plugin/tests/codex-workspace-bridge.test.ts](packages/plugin/tests/codex-workspace-bridge.test.ts)
- [packages/plugin/tests/remote-file-content-provider.test.ts](packages/plugin/tests/remote-file-content-provider.test.ts)
- [packages/plugin/tests/remote-file-upload.test.ts](packages/plugin/tests/remote-file-upload.test.ts)

</details>



## Purpose and Scope

This page documents the technical implementation of remote files, terminal execution, and agent tool integrations within the `liguobao/ds-harness-remote` plugin runtime. It details the `remote_*` agent tools, file upload/download limits, remote file content providers, and workspace bridges that mediate file and terminal access across security boundaries.

Sources: `packages/plugin/src/remote-tools.ts:1-162` [packages/plugin/src/remote-tools.ts](), `packages/plugin/src/remote-session-tools.ts:1-386` [packages/plugin/src/remote-session-tools.ts]()

---

## 1. Remote Agent Tools and Session Operations Architecture

The remote tooling layer exposes structured JSON-RPC-backed operations to connected agents via `remoteSessionTools` and `remoteDiscoveryTools` [packages/plugin/src/remote-tools.ts:31-83] [packages/plugin/src/remote-tools.ts:85-161](). Mutations use an `operationId` parameter and an internal `ledger` map inside `RemoteSessionTools` to guarantee idempotency and prevent duplicate executions under network partitions or retries [packages/plugin/src/remote-session-tools.ts:57-62] [packages/plugin/src/remote-session-tools.ts:77-83]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_UPLOAD["User Requests File Upload"]
        NL_DISCOVER["Agent Discovers Hosts"]
    end

    subgraph "CodeEntitySpace"
        RT_TOOLS["remoteDiscoveryTools()"]
        ST_RUN["RemoteSessionTools.run()"]
        LEDGER["RemoteSessionTools.ledger Map"]
        UP_FILE["uploadRemoteFile()"]
        
        NL_DISCOVER --> RT_TOOLS
        NL_UPLOAD --> ST_RUN
        ST_RUN --> LEDGER
        LEDGER -->|Miss| UP_FILE
        LEDGER -->|Hit & Fingerprint Match| ST_RUN
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Natural Language Space to Code Entity Space bridge for tool discovery and idempotent session mutation.*

Sources: `packages/plugin/src/remote-tools.ts:31-83` [packages/plugin/src/remote-tools.ts](), `packages/plugin/src/remote-session-tools.ts:57-105` [packages/plugin/src/remote-session-tools.ts]()

---

## 2. File Upload and Download Limits & Protocols

File transfers enforce strict byte limitations dependent on the underlying transport mechanism. The transport layer checks whether the link uses direct LAN, P2P, or routed relay channels.

| Transport Mode | Max Upload Limit (`workspaceUploadMaxBytes`) | Max File Save-As Limit (`remoteFileSaveAsMaxBytes`) |
| :--- | :--- | :--- |
| **LAN / P2P** | 1 GiB (`REMOTE_FILE_FAST_SAVE_AS_MAX_BYTES`) | 1 GiB (`REMOTE_FILE_FAST_SAVE_AS_MAX_BYTES`) |
| **TURN / Relay / Unknown** | 20 MiB (`REMOTE_FILE_SAVE_AS_MAX_BYTES`) | 100 MiB (`REMOTE_FILE_SAVE_AS_MAX_BYTES`) |

The client-side upload protocol (`uploadRemoteFile`) handles streaming chunks of `64 * 1024` bytes [packages/plugin/src/remote-file-upload.ts:8-50](). If an upload fails midway or connection authority changes, the host cleans up temporary `.part` files via `workspace.upload.abort` [packages/plugin/src/remote-file-upload.ts:58-62]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_DL["Download Remote Workspace File"]
    end

    subgraph "CodeEntitySpace"
        RST["RemoteSessionTools.execute()"]
        GW["RemoteTypertGateway"]
        DOWN["downloadRemoteFile()"]
        VIEWER["RemoteFileContentProvider.read()"]
        RANGE["fileviewer.readRange"]
        
        NL_DL --> RST
        RST -->|verify session| GW
        RST --> DOWN
        DOWN --> VIEWER
        VIEWER -->|chunked base64 stream| RANGE
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Data flow for bounded remote file range reads and downloads.*

Sources: `packages/plugin/src/remote-file-content-provider.ts:49-60` [packages/plugin/src/remote-file-content-provider.ts](), `packages/plugin/src/remote-file-upload.ts:1-63` [packages/plugin/src/remote-file-upload.ts](), `packages/plugin/src/remote-session-tools.ts:106-115` [packages/plugin/src/remote-session-tools.ts]()

---

## 3. Workspace Bridges and File Content Providers

Workspace access across distinct backends (such as native Harness and CodeX) is standardized through `WorkspaceBridge` and domain-specific extensions like `CodexWorkspaceBridge` [packages/plugin/src/codex-workspace-bridge.ts:8-16] [packages/plugin/src/workspace-bridge.ts:38-50](). 

### File Read and Traversal Protections
* **Path Validation:** `safePath` resolves paths relative to the root, rejecting symbolic links and parent directory traversals (`..`) [packages/plugin/src/workspace-bridge.ts:98-108]().
* **Allocation Bounds:** File reads are capped by `MAX_READ_BYTES` (`4 * 1024 * 1024` bytes) to prevent out-of-memory errors on sparse or multi-gigabyte files [packages/plugin/src/workspace-bridge.ts:9:9] [packages/plugin/src/workspace-bridge.ts:117-118]().
* **File Content Provider:** The browser-side component (`createRemoteFileContentProvider`) interacts with `dsh-file-viewer`, querying stats, directory listings, and base64-encoded chunks over RPC [packages/plugin/src/remote-file-content-provider.ts:92-148]().

Sources: `packages/plugin/src/codex-workspace-bridge.ts:8-16` [packages/plugin/src/codex-workspace-bridge.ts](), `packages/plugin/src/remote-file-content-provider.ts:92-148` [packages/plugin/src/remote-file-content-provider.ts](), `packages/plugin/src/workspace-bridge.ts:38-134` [packages/plugin/src/workspace-bridge.ts]()

---

## 4. Remote Terminal and Stream Spawning

Remote terminal access is coordinated via `RemoteTerminalController` under `WorkspaceBridge`, relying on pluggable terminal spawners (`pipeTerminalSpawner`) [packages/plugin/src/workspace-bridge.ts:39-50]().

* **Lifecycle and Retention:** Terminal processes persist across transient transport disconnections, allowing clients to re-attach using `terminal/retain` or `terminal/follow` [packages/plugin/src/workspace-bridge.ts:78-82] [packages/plugin/src/workspace-bridge.ts:86-92]().
* **Security Checks:** Terminal calls verify that terminal capabilities are enabled on the host (`terminalEnabled()`) and validate thread scope authorizations before executing command requests [packages/plugin/src/workspace-bridge.ts:62-68]().

Sources: `packages/plugin/src/workspace-bridge.ts:38-92` [packages/plugin/src/workspace-bridge.ts]()

---

# Page: Agent Backends: ACP and CodeX

# Agent Backends: ACP and CodeX

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/android/src/services/cursor.ts](apps/android/src/services/cursor.ts)
- [apps/android/tests/cursor-frame.test.ts](apps/android/tests/cursor-frame.test.ts)
- [docs/acp-integration.md](docs/acp-integration.md)
- [packages/client-core/src/acp-client.ts](packages/client-core/src/acp-client.ts)
- [packages/plugin/src/acp/gateway.ts](packages/plugin/src/acp/gateway.ts)
- [packages/plugin/src/acp/method-policy.ts](packages/plugin/src/acp/method-policy.ts)
- [packages/plugin/src/acp/virtual-contract.ts](packages/plugin/src/acp/virtual-contract.ts)
- [packages/plugin/src/acp/virtual-harness.ts](packages/plugin/src/acp/virtual-harness.ts)
- [packages/plugin/tests/acp-gateway.test.ts](packages/plugin/tests/acp-gateway.test.ts)
- [packages/plugin/tests/acp-method-policy.test.ts](packages/plugin/tests/acp-method-policy.test.ts)
- [packages/plugin/tests/acp-virtual-harness.test.ts](packages/plugin/tests/acp-virtual-harness.test.ts)

</details>



## Purpose and Scope
This page provides a high-level overview of agent integrations beyond the native Harness in `ds-harness-remote`, covering the Agent Client Protocol (ACP) gateway, per-backend adapters, the CodeX domain, and virtual harness projections. 

For technical details, see the respective child pages:
- [ACP Gateway and Virtual Harness](#5.1)
- [ACP Backend Adapters](#5.2)
- [CodeX Domain](#5.3)

---

## 5.1 ACP Gateway and Virtual Harness
The Host-side ACP gateway (`AcpRemoteGateway`) reuses the authenticated remote channel and delegates requests to independently configured agent adapters (Cursor, Antigravity, Pi, OpenCode, Claude, and Hermes) [packages/plugin/src/acp/gateway.ts:95-100](). It handles method policy enforcement [packages/plugin/src/acp/method-policy.ts:77-79](), session ownership tracking, streaming subscriptions, and permission/approval handles.

The browser-safe, in-memory `AcpVirtualHarness` projects `cwd` workspaces and ACP sessions onto the native DSH workspace, session, and composer surface without writing to the DSH `SessionStore` [packages/plugin/src/acp/virtual-harness.ts:46-50]().

For details, see [ACP Gateway and Virtual Harness](#5.1).

*Sources:* `packages/plugin/src/acp/gateway.ts`, `packages/plugin/src/acp/method-policy.ts`, `packages/plugin/src/acp/virtual-harness.ts`

---

## 5.2 ACP Backend Adapters
The integration layer implements specific adapters for each supported backend to bridge process execution, transcript loading/watching, and tool execution:
- **Antigravity**: Process management, transcript loading, and execution [packages/plugin/src/acp/gateway.ts:147-148]()
- **OpenCode**: Native session archiving (`dsh/sessionArchive`) [packages/client-core/src/acp-client.ts:42-44]()
- **Claude & Hermes**: Independent agent processes adhering to the ACP standard
- **Pi & Cursor**: Specialized process wrappers and protocol handlers

For details, see [ACP Backend Adapters](#5.2).

*Sources:* `packages/plugin/src/acp/gateway.ts`, `packages/client-core/src/acp-client.ts`, `docs/acp-integration.md`

---

## 5.3 CodeX Domain
The CodeX integration (`CodexRemoteDomain`) manages the app-server client connection, virtual harness history, live projections, method policies, and workspace bridges, maintaining a dedicated data plane distinct from the generic ACP domain.

For details, see [CodeX Domain](#5.3).

*Sources:* `docs/acp-integration.md`

---

# Page: ACP Gateway and Virtual Harness

# ACP Gateway and Virtual Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/android/src/services/cursor.ts](apps/android/src/services/cursor.ts)
- [apps/android/tests/cursor-frame.test.ts](apps/android/tests/cursor-frame.test.ts)
- [packages/client-core/src/acp-client.ts](packages/client-core/src/acp-client.ts)
- [packages/plugin/src/acp/backend-installer.ts](packages/plugin/src/acp/backend-installer.ts)
- [packages/plugin/src/acp/gateway.ts](packages/plugin/src/acp/gateway.ts)
- [packages/plugin/src/acp/method-policy.ts](packages/plugin/src/acp/method-policy.ts)
- [packages/plugin/src/acp/virtual-contract.ts](packages/plugin/src/acp/virtual-contract.ts)
- [packages/plugin/src/acp/virtual-harness.ts](packages/plugin/src/acp/virtual-harness.ts)
- [packages/plugin/tests/acp-gateway.test.ts](packages/plugin/tests/acp-gateway.test.ts)
- [packages/plugin/tests/acp-install-configure.test.ts](packages/plugin/tests/acp-install-configure.test.ts)
- [packages/plugin/tests/acp-method-policy.test.ts](packages/plugin/tests/acp-method-policy.test.ts)
- [packages/plugin/tests/acp-virtual-harness.test.ts](packages/plugin/tests/acp-virtual-harness.test.ts)
- [packages/plugin/tests/acp-workspace-controls.test.ts](packages/plugin/tests/acp-workspace-controls.test.ts)
- [packages/plugin/tests/settings-inline-signin.test.ts](packages/plugin/tests/settings-inline-signin.test.ts)

</details>



## Purpose and Scope

This document details the architecture and implementation of the Agent Client Protocol (ACP) integration within `ds-harness-remote`. It covers the host-side `AcpRemoteGateway` lifecycle, secure method policy allowlists, the browser-safe `AcpVirtualHarness` projection layer, workspace containment controls, and the backend installer subsystem.

---

## 1. AcpRemoteGateway Lifecycle and Management

The `AcpRemoteGateway` (`packages/plugin/src/acp/gateway.ts:100-142`) manages independent agent subprocesses (such as Cursor, Antigravity, Claude, Hermes, Pi, and OpenCode) on the host machine. It acts as an isolation and routing boundary, handling process spawn errors, automatic restart backoffs, and stream/tool ownership per connection.

```mermaid
graph TD
    subgraph "Natural Language Space: Host Gateway"
        A["ClientPeerRequest"] --> B["AcpRemoteGateway"]
        B --> C["MethodPolicyCheck"]
        C --> D["CursorProcessAdapter"]
        C --> E["AntigravityProcessAdapter"]
        C --> F["OpencodeProcessAdapter"]
    end
    subgraph "Code Entity Space"
        B -.-> G["packages/plugin/src/acp/gateway.ts: AcpRemoteGateway"]
        C -.-> H["packages/plugin/src/acp/method-policy.ts: parseAcpCall"]
        D -.-> I["packages/plugin/src/acp/adapters/cursor-process.ts"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: AcpRemoteGateway Routing and Process Management Architecture*

Sources: `packages/plugin/src/acp/gateway.ts:100-142` [packages/plugin/src/acp/gateway.ts:100-142](), `packages/plugin/src/acp/method-policy.ts:25-80` [packages/plugin/src/acp/method-policy.ts:25-80]()

---

## 2. Method Policy and Security Allowlists

To prevent arbitrary command execution or unauthorized process manipulation, all incoming ACP messages are validated against a strict Zod-backed allowlist defined in `packages/plugin/src/acp/method-policy.ts:25-80`.

The allowlist explicitly exposes methods like `initialize`, `session/new`, `session/load`, `session/prompt`, `session/cancel`, and namespaced extension methods under `dsh/` such as `dsh/toolCall`, `dsh/selectModel`, and `dsh/sessionArchive`.

```mermaid
graph TD
    subgraph "Natural Language Space: RPC Security"
        A["IncomingRpcRequest"] --> B["parseAcpCall"]
        B --> C{"AllowedInAllowlist?"}
        C -->|Yes| D["ZodSchemaValidation"]
        C -->|No| E["RpcError_METHOD_NOT_ALLOWED"]
        D -->|Valid| F["ExecuteBackendCall"]
        D -->|Invalid| G["RpcError_INVALID_MESSAGE"]
    end
    subgraph "Code Entity Space"
        B -.-> H["packages/plugin/src/acp/method-policy.ts: parseAcpCall"]
        D -.-> I["packages/plugin/src/acp/method-policy.ts: schemas"]
        E -.-> J["packages/plugin/src/safe-error.ts: RpcError"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: ACP Method Policy Validation Pipeline*

Sources: `packages/plugin/src/acp/method-policy.ts:25-94` [packages/plugin/src/acp/method-policy.ts:25-94]()

---

## 3. Virtual Harness and In-Memory Projections

The `AcpVirtualHarness` class (`packages/plugin/src/acp/virtual-harness.ts:50-85`) provides a browser-safe, in-memory Harness projection for independent Agent ACP domains. It projects current-working-directory (cwd) workspaces and ACP sessions onto the native DSH Workspace, Session, and Composer UI surfaces without writing to the persistent DSH `SessionStore`.

It coordinates with `AcpLiveProjection` and `AcpEventCarrier` to handle state updates, model selection projections, and asynchronous history loading.

Sources: `packages/plugin/src/acp/virtual-harness.ts:50-140` [packages/plugin/src/acp/virtual-harness.ts:50-140]()

---

## 4. Workspace Controls and Backend Installer

Workspace bridges (`packages/plugin/src/workspace-bridge.ts`) and `AcpWorkspaceTools` enforce absolute path containment and restrict file and terminal operations to the designated working directory of the active session. The backend installer (`packages/plugin/src/acp/backend-installer.ts`) handles automated acquisition, verification, and deployment of required agent binaries on the host system.

Sources: `packages/plugin/src/acp/gateway.ts:1-30` [packages/plugin/src/acp/gateway.ts:1-30](), `packages/plugin/src/acp/backend-installer.ts` [packages/plugin/src/acp/backend-installer.ts]()

---

# Page: ACP Backend Adapters

# ACP Backend Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/acp-remote.md](docs/acp-remote.md)
- [packages/plugin/src/acp.ts](packages/plugin/src/acp.ts)
- [packages/plugin/src/acp/adapters/antigravity-process.ts](packages/plugin/src/acp/adapters/antigravity-process.ts)
- [packages/plugin/src/acp/adapters/antigravity.ts](packages/plugin/src/acp/adapters/antigravity.ts)
- [packages/plugin/src/acp/adapters/antigravity/executor.ts](packages/plugin/src/acp/adapters/antigravity/executor.ts)
- [packages/plugin/src/acp/adapters/antigravity/index.ts](packages/plugin/src/acp/adapters/antigravity/index.ts)
- [packages/plugin/src/acp/adapters/antigravity/service.ts](packages/plugin/src/acp/adapters/antigravity/service.ts)
- [packages/plugin/src/acp/adapters/antigravity/transcript-loader.ts](packages/plugin/src/acp/adapters/antigravity/transcript-loader.ts)
- [packages/plugin/src/acp/adapters/antigravity/transcript-watcher.ts](packages/plugin/src/acp/adapters/antigravity/transcript-watcher.ts)
- [packages/plugin/src/acp/adapters/antigravity/types.ts](packages/plugin/src/acp/adapters/antigravity/types.ts)
- [packages/plugin/src/acp/adapters/opencode-process.ts](packages/plugin/src/acp/adapters/opencode-process.ts)
- [packages/plugin/tests/acp-antigravity-process.test.ts](packages/plugin/tests/acp-antigravity-process.test.ts)
- [packages/plugin/tests/acp-opencode-process.test.ts](packages/plugin/tests/acp-opencode-process.test.ts)
- [packages/plugin/tests/antigravity-transcript-loader.test.ts](packages/plugin/tests/antigravity-transcript-loader.test.ts)
- [packages/plugin/tests/antigravity-transcript-watcher.test.ts](packages/plugin/tests/antigravity-transcript-watcher.test.ts)

</details>



## Purpose and Scope
This page details the implementation of per-backend Agent Client Protocol (ACP) adapters in `ds-harness-remote`. These adapters bridge the backend-neutral `AcpBackendAdapter` contract [packages/plugin/src/acp.ts:4-14]() to concrete host-local CLI agent binaries, including Google Antigravity (`agy`), OpenCode, Claude, Hermes, Pi, and Cursor. Each adapter manages child process lifecycles, NDJSON or JSON-RPC stdio streaming, conversation isolation, and transcript history persistence.

---

## 1. Antigravity Backend Integration

The Google Antigravity backend (`agy`) communicates via stream-json NDJSON events (`--input-format stream-json --output-format stream-json`) over host stdio [packages/plugin/src/acp/adapters/antigravity-process.ts:53-57](). It is managed across three primary modules: the process client (`AntigravityAcpClient`), the durable log parser (`loadTranscriptEvents`), and the non-interactive/streaming executor (`AntigravityExecutor`).

### Antigravity Process Client (`AntigravityAcpClient`)
The `AntigravityAcpClient` class spawns the `agy` binary and maps incoming stream-json events (such as `step_update` and `result`) into standard ACP notification structures [packages/plugin/src/acp/adapters/antigravity-process.ts:57-108]().

- **Binary Resolution**: `resolveAntigravityBinary` checks preferred paths, defaults to `/var/lib/dsh/.local/bin/agy`, or falls back to system PATH `agy` [packages/plugin/src/acp/adapters/antigravity-process.ts:31-40]().
- **Session Workers**: To prevent process-level model settings from cross-contaminating conversations, active sessions spawn isolated worker instances via `prepareSession()` [packages/plugin/src/acp/adapters/antigravity-process.ts:119-142]().
- **Pre-warming**: The client maintains a prewarmed spare session worker (`prewarmSession()`) to minimize latency on subsequent session creations [packages/plugin/src/acp/adapters/antigravity-process.ts:144-159]().

```typescript
// Core client initialization pattern
export class AntigravityAcpClient implements CursorAcpLike {
  constructor(
    private readonly binary: string = 'agy',
    private readonly logger?: SafeLogger,
    private readonly spawnAcp: SpawnAntigravityAcp = ...,
    options: AntigravityAcpClientOptions = {},
  ) { ... }
}
```
*Sources: `packages/plugin/src/acp/adapters/antigravity-process.ts:31-108`*

### Durable Transcript Hydration and Watcher
Antigravity stores session logs and transcripts inside the brain directory (`~/.gemini/antigravity-cli/brain`) [packages/plugin/src/acp/adapters/antigravity/transcript-loader.ts:34-38](). 
- `loadTranscriptEvents()` parses durable NDJSON records (`USER_INPUT`, `PLANNER_RESPONSE`) into hydrated session events (`HydratedSessionEvent`) with strict byte limits (`MAX_AGENT_ACP_TRANSFER_BYTES`) [packages/plugin/src/acp/adapters/antigravity/transcript-loader.ts:34-46]().
- `TranscriptWatcher` incrementally tails `transcript.jsonl` files, emitting real-time events for thinking steps (`thinking`), tool calls (`toolCall`), and message chunks (`message`) [packages/plugin/src/acp/adapters/antigravity/transcript-watcher.ts:23-72]().

```
Antigravity Subsystem Architecture Bridge

[NLP Workspace Query] --> (loadTranscriptEvents)
                                 |
                                 v
[Brain Storage Directory] --> [transcript.jsonl] ---> [TranscriptWatcher] ---> (Emitter: thinking, toolCall, message)
                                                                                       |
                                                                                       v
[Antigravity CLI Binary] ---> (AntigravityAcpClient) ---> [Stream-JSON NDJSON] ---> [AcpGateway]
```
*Sources: `packages/plugin/src/acp/adapters/antigravity-process.ts:53-57`, `packages/plugin/src/acp/adapters/antigravity/transcript-loader.ts:34-46`, `packages/plugin/src/acp/adapters/antigravity/transcript-watcher.ts:23-72`*

### Antigravity Non-Interactive Executor (`AntigravityExecutor`)
For single, non-interactive execution passes (`agy -p "<prompt>" --output-format json`), `AntigravityExecutor` handles argument assembly, timeout enforcement via `SIGTERM`, and JSON payload parsing [packages/plugin/src/acp/adapters/antigravity/executor.ts:11-89](). It also exposes `spawnStreamSession()` for continuous interactive streams [packages/plugin/src/acp/adapters/antigravity/executor.ts:92-113]().

*Sources: `packages/plugin/src/acp/adapters/antigravity/executor.ts:11-121`*

---

## 2. OpenCode Backend Integration

The OpenCode backend integrates through `OpencodeAcpClient`, supporting standard ACP over stdio alongside an optional native loopback API for advanced operations like session archiving [packages/plugin/src/acp/adapters/opencode-process.ts:53-57]().

### Opencode Client and Native API
- **Process Management**: `OpencodeAcpClient` spawns the `opencode` binary with `acp` arguments [packages/plugin/src/acp/adapters/opencode-process.ts:76-81]().
- **Native Archiving**: When private loopback flags (`--hostname`, `--port`, `--mdns`) are supported, `OpencodeNativeApi` connects directly to the OpenCode native HTTP service to mark sessions as archived (`archiveSession()`) [packages/plugin/src/acp/adapters/opencode-process.ts:92-108]().
- **Isolated History Readers**: To avoid interrupting live agent turns, history replays spawn temporary, single-use `OpencodeAcpClient` instances that consume `session/load` updates and project them via `acpHistoryEvents` [packages/plugin/src/acp/adapters/opencode-process.ts:115-158]().

```
OpenCode Native vs Stdio Data Flow Bridge

[Client App Request] ---> (archiveSession)
                             |
         +-------------------+-------------------+
         |                                       |
         v (Has Native API / Flags)              v (Stdio Only)
[OpencodeNativeApi HTTP]               [Throws OPENCODE_ARCHIVE_UNAVAILABLE]
         |
         v
[OpenCode Native Server] ---> [time.archived set]
```
*Sources: `packages/plugin/src/acp/adapters/opencode-process.ts:57-108`, `packages/plugin/src/acp/adapters/opencode-process.ts:115-158`*

---

## 3. Other Agent Adapters (Cursor, Claude, Hermes, Pi)

Other backends follow uniform stdio JSON-RPC or specialized process wrappers conforming to `AcpBackendAdapter` [packages/plugin/src/acp.ts:4-14]().

| Adapter | Binary / Command | Transport & Protocol Details |
| :--- | :--- | :--- |
| **Cursor** | `agent` | Spawns `agent acp` over stdio; uses process-per-session isolation to prevent model setting collisions [docs/acp-remote.md:38](). |
| **Claude** | `claude` | Standard ACP stdio binding; display names unified as Claude, reading catalog session states [docs/acp-remote.md:38](). |
| **Pi** | `pi-acp` | Configured via `DEFAULT_ACP_IDES` constant mapping command stubs to stdio JSON-RPC channels [packages/plugin/src/acp.ts:31-36](). |
| **Hermes** | Custom / Binary | Standard ACP wrapper utilizing `StdioAcpAdapter` for general agent process control [packages/plugin/src/acp.ts:39-54](). |

*Sources: `packages/plugin/src/acp.ts:31-54`, `docs/acp-remote.md:38`*

---

## 4. Architecture & Data Flow

The following sequence diagram outlines how the `AcpGateway` routes prompts and initializes requests across the different backend adapters.

```mermaid
sequenceDiagram
    participant Client as "RemoteClient"
    participant Gateway as "AcpGateway"
    participant Antigravity as "AntigravityAcpClient"
    participant OpenCode as "OpencodeAcpClient"

    Client->>Gateway: initialize(params)
    Gateway->>Antigravity: initialize(params)
    Gateway->>OpenCode: initialize(params)
    Antigravity-->>Gateway: AcpInitializeResult
    OpenCode-->>Gateway: AcpInitializeResult
    Gateway-->>Client: Consolidated Capabilities

    Client->>Gateway: prompt({ backend: 'antigravity', ... })
    Gateway->>Antigravity: prompt(params, emit)
    Antigravity-->>Gateway: stream NDJSON updates
    Gateway-->>Client: AcpSessionUpdate
```
*Sources: `packages/plugin/src/acp.ts:16-26`, `packages/plugin/src/acp/adapters/antigravity-process.ts:57-163`, `packages/plugin/src/acp/adapters/opencode-process.ts:57-88`*

---

# Page: CodeX Domain

# CodeX Domain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/android/src/services/codex.ts](apps/android/src/services/codex.ts)
- [apps/android/tests/codex.test.ts](apps/android/tests/codex.test.ts)
- [packages/client-core/src/codex-client.ts](packages/client-core/src/codex-client.ts)
- [packages/client-core/tests/codex-client.test.ts](packages/client-core/tests/codex-client.test.ts)
- [packages/plugin/src/codex/app-server.ts](packages/plugin/src/codex/app-server.ts)
- [packages/plugin/src/codex/domain.ts](packages/plugin/src/codex/domain.ts)
- [packages/plugin/src/codex/method-policy.ts](packages/plugin/src/codex/method-policy.ts)
- [packages/plugin/src/codex/virtual-harness.ts](packages/plugin/src/codex/virtual-harness.ts)
- [packages/plugin/src/codex/virtual-history.ts](packages/plugin/src/codex/virtual-history.ts)
- [packages/plugin/src/codex/virtual-live.ts](packages/plugin/src/codex/virtual-live.ts)
- [packages/plugin/tests/codex-app-server.test.ts](packages/plugin/tests/codex-app-server.test.ts)
- [packages/plugin/tests/codex-domain.test.ts](packages/plugin/tests/codex-domain.test.ts)
- [packages/plugin/tests/codex-virtual-harness.test.ts](packages/plugin/tests/codex-virtual-harness.test.ts)

</details>



## Purpose and Scope

The CodeX Domain provides an optional, isolated business domain within the `ds-harness-remote` host plugin [packages/plugin/src/codex/domain.ts:72-76](). It manages a host-local CodeX `app-server` process via stdio [packages/plugin/src/codex/app-server.ts:53-57](), enforces strict method allowlists and workspace authority policies, and projects CodeX threads, turns, and workspaces into virtual Harness sessions (`CodexVirtualHarness`) [packages/plugin/src/codex/virtual-harness.ts:80-84](). This allows clients (Web/Desktop, Android, and browser/VS Code extensions) to interact with CodeX agent backends using the exact same DSH Typert carrier and event projection pipeline used for native DeepSeek Harness sessions.

Sources:
- `packages/plugin/src/codex/domain.ts:72-76`
- `packages/plugin/src/codex/app-server.ts:53-57`
- `packages/plugin/src/codex/virtual-harness.ts:80-84`

---

## Domain Architecture and Lifecycle (`CodexRemoteDomain`)

The `CodexRemoteDomain` class owns the lifecycle of the CodeX `app-server` subprocess, tracks active peer bridge connections (`CodexPeerBridge`), maintains pending user approvals for tool/command executions, and validates workspace boundaries [packages/plugin/src/codex/domain.ts:77-114]().

```mermaid
graph TD
    sub53["Client RPC Request"] -->|"codex.app.call"| CPB["CodexPeerBridge\npackages/plugin/src/codex/peer-bridge.ts"]
    CPB -->|"parseCodexCall\npackages/plugin/src/codex/method-policy.ts"| MP["Method Policy\nCODEX_APP_ALLOWLIST"]
    MP -->|"Validated Payload"| CRD["CodexRemoteDomain\npackages/plugin/src/codex/domain.ts"]
    CRD -->|"JSON-RPC / stdio"| ASC["CodexAppServerClient\npackages/plugin/src/codex/app-server.ts"]
    ASC -->|"ChildProcess\nspawn(binary, ['app-server'])"| CAS["CodeX App Server Binary"]
```

### Key Lifecycle Operations

- **Startup (`start()` / `startOnce()`)**: Validates if CodeX remote features are enabled in `ResolvedCodexConfig`. If enabled, it launches the underlying app-server subprocess; if unavailable or missing, it enters an `unavailable` state without crashing the parent plugin runtime [packages/plugin/src/codex/domain.ts:118-136]().
- **Workspace Authority**: Revalidates project roots and thread `cwd` paths dynamically against declared CodeX project authorities to ensure fail-closed security [packages/plugin/src/codex/domain.ts:51-55,91-97]().
- **Peer Bridging (`createPeer()`)**: Instantiates a per-connection `CodexPeerBridge` for incoming remote client sockets, routing method calls and inbound server notifications [packages/plugin/src/codex/domain.ts:172-174]().

Sources:
- `packages/plugin/src/codex/domain.ts:51-114,118-136,172-174`
- `packages/plugin/src/codex/app-server.ts:53-57`

---

## App-Server Transport and Client (`CodexAppServerClient`)

`CodexAppServerClient` manages communication with the local CodeX binary over standard input and output streams using JSON-RPC 2.0 message framing [packages/plugin/src/codex/app-server.ts:53-78]().

```mermaid
graph TD
    sub53A["CodexRemoteDomain"] -->|"call(method, params)"| ASC_C["CodexAppServerClient\npackages/plugin/src/codex/app-server.ts"]
    ASC_C -->|"write(JSON)"| STDIN["ChildProcess.stdin"]
    STDIN --> BIN["CodeX App Server Process"]
    BIN --> STDOUT["ChildProcess.stdout"]
    STDOUT --> CONSUME["consumeStdout()\nLine / Chunk Parser"]
    CONSUME --> RESOLVE["PendingRequest Map\n(Correlation ID)"]
```

### Implementation Details

- **Initialization Handshake**: Upon spawning, `startOnce()` sends an `initialize` request with client capabilities and metadata, followed by an `initialized` notification [packages/plugin/src/codex/app-server.ts:165-176]().
- **Timeout and Cleanup**: Enforces a default request timeout (`APP_SERVER_REQUEST_TIMEOUT_MS` = 60s) and handles graceful termination via `SIGTERM` followed by `SIGKILL` if the process fails to exit [packages/plugin/src/codex/app-server.ts:6-7,112-132]().
- **Stderr Drainage**: Drains `stderr` bytes into bounded buffers while stripping sensitive path information from logs [packages/plugin/src/codex/app-server.ts:144-147]().

Sources:
- `packages/plugin/src/codex/app-server.ts:6-7,53-184`

---

## Virtual Harness and Projections (`CodexVirtualHarness`)

To prevent client-side fragmentation, `CodexVirtualHarness` projects CodeX threads and turns into virtual Harness sessions that conform to the `RemoteTypertGatewayTarget` contract [packages/plugin/src/codex/virtual-harness.ts:80-85]().

```mermaid
graph TD
    sub53B["CodexRemoteClient\npackages/client-core/src/codex-client.ts"] -->|"RPC Requests"| CVH["CodexVirtualHarness\npackages/plugin/src/codex/virtual-harness.ts"]
    CVH -->|"readHistoryPage"| VHIST["projectCodexNativeHistory\npackages/plugin/src/codex/virtual-history.ts"]
    CVH -->|"subscribe"| VLIVE["CodexLiveProjection\npackages/plugin/src/codex/virtual-live.ts"]
    VHIST -->|"Native Events"| DSH_UI["DSH Client UI / Timeline"]
    VLIVE -->|"Streamed Frames"| DSH_UI
```

### Projection Components

- **`projectCodexNativeHistory`**: Transforms raw CodeX thread turns, message blocks, and tool executions into sequential native history events (`turn/start`, `step/start`, `tool/call`, `tool/result`, `step/end`, `turn/end`) [packages/plugin/src/codex/virtual-history.ts:61-166]().
- **`CodexLiveProjection`**: Manages real-time session follow streams (`session/follow`), translating live app-server notifications (`thread/name/updated`, `thread/settings/updated`) into sequenced DSH projection events [packages/plugin/src/codex/virtual-live.ts:58-118,138-151]().

Sources:
- `packages/plugin/src/codex/virtual-harness.ts:80-85`
- `packages/plugin/src/codex/virtual-history.ts:61-166`
- `packages/plugin/src/codex/virtual-live.ts:58-118,138-151`

---

## Method Policy and Security Allowlist

The domain implements a strict security boundary via `parseCodexCall` and Zod schemas in `packages/plugin/src/codex/method-policy.ts` [packages/plugin/src/codex/method-policy.ts:1-116](). Only allowlisted methods can be invoked by remote clients.

### Allowlisted Method Categories

- **Account & Models**: `account/read`, `model/list` [packages/plugin/src/codex/method-policy.ts:30-35]()
- **Projects & Workspaces**: `project/list`, `project/create`, `dsh/directoryList` [packages/plugin/src/codex/method-policy.ts:36-44,69-71]()
- **Threads**: `thread/list`, `thread/read`, `thread/start`, `thread/resume`, `thread/fork`, `thread/name/set`, `thread/archive`, `thread/unarchive`, `thread/unsubscribe` [packages/plugin/src/codex/method-policy.ts:45-91]()
- **Turns**: `turn/start`, `turn/steer`, `turn/interrupt` [packages/plugin/src/codex/method-policy.ts:92-102]()

Unvetted shell commands or arbitrary app-server methods are rejected with `METHOD_NOT_ALLOWED` or `INVALID_MESSAGE` error codes [packages/plugin/src/codex/method-policy.ts:108-115]().

Sources:
- `packages/plugin/src/codex/method-policy.ts:1-116`

---

## Workspace Bridge and Client Layer (`CodexRemoteClient`)

Clients interact with the CodeX domain using `CodexRemoteClient`, which normalizes remote transport calls and handles image/attachment chunk transfers [packages/client-core/src/codex-client.ts:101-118]().

### Client-Side Capabilities

- **Catalog Loading**: `loadCodexCatalog` queries project lists and threads, falling back to deterministic cwd workspace derivation (`deriveCodexCwdWorkspaces`) when project listings are unavailable [packages/plugin/src/codex/virtual-harness.ts:1-26](), [apps/android/src/services/codex.ts:63-96]().
- **Timeline Projection**: Projects complex thread states into unified display sessions and display history items for rendering in React/React Native chat interfaces [packages/client-core/src/codex-client.ts:16-89]().

Sources:
- `packages/client-core/src/codex-client.ts:16-118`
- `packages/plugin/src/codex/virtual-harness.ts:1-26`
- `apps/android/src/services/codex.ts:63-96`

---

# Page: Desktop/Web Client Plugin (client mode)

# Desktop/Web Client Plugin (client mode)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/plugin/dist/client.github.js](packages/plugin/dist/client.github.js)
- [packages/plugin/src/client-runtime.ts](packages/plugin/src/client-runtime.ts)
- [packages/plugin/src/client.ts](packages/plugin/src/client.ts)
- [packages/plugin/tests/client-runtime.test.ts](packages/plugin/tests/client-runtime.test.ts)

</details>



This page provides an architectural overview of the browser-side client plugin mode within `ds-harness-remote`. The client plugin injects into the DeepSeek Harness web interface via dynamic module loading, offering UI slot injection, remote session management, mode switching, and secure control routing back to remote host servers.

For comprehensive details on specific subsystems, refer to the child pages:
- [ClientModeRuntime](#6.1) — Mode switching, host authorization, remote/codex/ACP workspace opening, status feed, and control routing.
- [Client UI Shell, Settings and Workspaces](#6.2) — Shell components, presentation helpers, settings configuration, and locale catalogs in `packages/plugin/src/client/`.
- [Client Core Library](#6.3) — The `@dsh-remote/client-core` package providing remote gateway logic, ACP clients, Codex clients, and harness alpha clients.

---

## High-Level Architecture and Component Interaction

The client plugin initializes inside the browser environment by registering with the host application's module loader (`__ModuleLoader__`). It overrides standard fetch behaviors to handle plugin route catalogs and injects custom UI widgets, headers, workspace selectors, and progress views into host slots.

```mermaid
graph TD
    ClientEntry["packages/plugin/src/client.ts"] -->|injects slots & headers| HostUI["DeepSeek Harness UI"]
    ClientEntry -->|instantiates| Runtime["ClientModeRuntime\npackages/plugin/src/client-runtime.ts"]
    Runtime -->|manages control & stream| Control["ClientControl / ClientConnection"]
    Runtime -->|uses core gateway| CoreClient["@dsh-remote/client-core"]
    
    subgraph "Natural Language Space: Browser Client Integration"
        HostUI -->|"UI Slot Injection"| Action["RemoteModeAction / RemoteWorkspaceAction"]
        Runtime -->|"State & Routing"| Remote["Remote Host Connection"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for the browser client plugin.*

Sources: `[packages/plugin/src/client.ts:1-155]()`, `[packages/plugin/src/client-runtime.ts:56-131]()`

---

## 6.1 ClientModeRuntime

The `ClientModeRuntime` class [packages/plugin/src/client-runtime.ts:56]() serves as the central orchestrator for client-side operations. It handles state transitions between local and remote modes, manages host authorization credentials, coordinates peer-to-peer or relay connections via `ClientConnection`, and handles control RPC dispatch through `ClientControl`.

For detailed information regarding mode switching flows, host registration, workspace discovery (including Codex and ACP virtual workspaces), and status feeds, see [ClientModeRuntime](#6.1).

Sources: `[packages/plugin/src/client-runtime.ts:56-125]()`

---

## 6.2 Client UI Shell, Settings and Workspaces

Located under `packages/plugin/src/client/`, the client UI layer provides React components, style installers, portals, header actions, and settings panels. It integrates deeply with the host's plugin architecture by consuming localization catalogs (`en`, `zh`) and rendering custom workspace pickers and progress indicators.

```mermaid
graph TD
    ClientTS["packages/plugin/src/client.ts"] --> Portal["portal.ts"]
    ClientTS --> Header["header.ts"]
    ClientTS --> Settings["settings.ts"]
    ClientTS --> Shell["shell.ts"]
    ClientTS --> Workspaces["workspaces.ts"]
    
    subgraph "UI Subsystem Components"
        Portal -->|renders body portal| HostDOM["DOM Root"]
        Header -->|session actions| Action["RemoteSessionHeaderAction"]
        Settings -->|plugin options| Options["RemotePluginOptions"]
        Shell -->|styles & notices| Style["installStyle"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 2: Component layout of the client UI shell and presentation helpers.*

For detailed documentation on UI layout rendering, settings configuration, workspace state management, and localization catalogs, see [Client UI Shell, Settings and Workspaces](#6.2).

Sources: `[packages/plugin/src/client.ts:1-39]()`

---

## 6.3 Client Core Library

The `@dsh-remote/client-core` package supplies shared client primitives utilized across all client implementations (browser extension, desktop client, and mobile application). It encapsulates the remote gateway protocol, ACP client bindings, Codex app-server clients, and harness alpha clients.

For deep dives into the underlying gateway protocols, client state machines, and transport interaction abstractions, see [Client Core Library](#6.3).

Sources: `[packages/plugin/src/client-runtime.ts:2-4]()`

---

# Page: ClientModeRuntime

# ClientModeRuntime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/client-core/src/index.ts](packages/client-core/src/index.ts)
- [packages/client-core/src/remote-gateway.ts](packages/client-core/src/remote-gateway.ts)
- [packages/client-core/tests/client-core.test.ts](packages/client-core/tests/client-core.test.ts)
- [packages/plugin/dist/client.github.js](packages/plugin/dist/client.github.js)
- [packages/plugin/src/client-runtime.ts](packages/plugin/src/client-runtime.ts)
- [packages/plugin/src/client.ts](packages/plugin/src/client.ts)
- [packages/plugin/src/connection-controller.ts](packages/plugin/src/connection-controller.ts)
- [packages/plugin/src/rpc-router.ts](packages/plugin/src/rpc-router.ts)
- [packages/plugin/tests/client-runtime.test.ts](packages/plugin/tests/client-runtime.test.ts)
- [packages/plugin/tests/connection-controller.test.ts](packages/plugin/tests/connection-controller.test.ts)
- [packages/plugin/tests/rpc-router.test.ts](packages/plugin/tests/rpc-router.test.ts)
- [packages/protocol/tests/error-codes.test.ts](packages/protocol/tests/error-codes.test.ts)

</details>



## Purpose and Scope

The `ClientModeRuntime` serves as the core orchestration engine for the browser and desktop client plugin mode within `ds-harness-remote`. It manages mode switching between local and remote operations, handles host authorization and device discovery, coordinates remote, Codex, and ACP workspace opening, drives the status feed, and routes control messages to connected remote hosts. 

```
Sources: [packages/plugin/src/client-runtime.ts:56-1030](), [packages/plugin/src/client.ts:1-155]()
```

---

## Core Architecture and Lifecycle

The `ClientModeRuntime` class is instantiated with configuration parameters, identity stores, and server APIs [packages/plugin/src/client-runtime.ts:123-131](). It coordinates several auxiliary subsystems:
- **`ClientConnection`**: Manages underlying transport channels and reconnection logic.
- **`ClientControl`**: Routes control endpoints such as `status` and `devices`.
- **`TypertGatewaySwitch`**: Switches between local and remote gateway projections.
- **`RemoteSessionTools`**: Executes tool operations against active remote sessions [packages/plugin/src/client-runtime.ts:115-121]().

```
Sources: [packages/plugin/src/client-runtime.ts:56-141](), [packages/plugin/tests/client-runtime.test.ts:34-116]()
```

---

## Connection Management and Device Discovery

When establishing a connection to a target remote device, `ClientModeRuntime.connect()` enforces lifespan limits, checks abort signals, and verifies transport readiness before attaching close handlers [packages/plugin/src/client-runtime.ts:57-77]().

```mermaid
graph TD
    A["ClientModeRuntime.connect"] --> B["AbortSignal.any"]
    B --> C["ClientConnection.connect"]
    C --> D{"Connected?"}
    D -- Yes --> E["Verify client.getStats()"]
    D -- No --> F["Throw ClientModeError"]
    E --> G["Attach onClose handler"]
    G --> H["Return ConnectedRemote"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Connection initialization and validation flow within `ClientModeRuntime`.*

```
Sources: [packages/plugin/src/client-runtime.ts:57-77](), [packages/plugin/src/connection-controller.ts:44-112]()
```

---

## Remote, Codex, and ACP Workspace Opening

`ClientModeRuntime` projects multiple backend domains onto unified workspace views:
- **Remote Typert Gateway (`RemoteTypertGateway`)**: Handles remote JSON-RPC calls over the secure channel [packages/client-core/src/remote-gateway.ts:149-186]() with support for large payloads via transfer streams.
- **Codex Virtual Harness (`CodexVirtualHarness`)**: Manages Codex application server projections, stream bridges, and workspace discovery [packages/plugin/src/client-runtime.ts:31-36]().
- **ACP Virtual Harness (`AcpVirtualHarness`)**: Manages ACP backend sessions (such as Cursor, Antigravity, Pi, and OpenCode) [packages/plugin/src/client-runtime.ts:5-6]() and policy allowlists.

```mermaid
graph TD
    subgraph "Code Entity Space"
        CMR["ClientModeRuntime"]
        RTG["RemoteTypertGateway"]
        CVH["CodexVirtualHarness"]
        AVH["AcpVirtualHarness"]
        RCC["RemoteClientCore"]
    end

    CMR --> RTG
    CMR --> CVH
    CMR --> AVH
    RTG --> RCC
    CVH --> RCC
    AVH --> RCC

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Component mapping between `ClientModeRuntime` and client-core gateway entities.*

```
Sources: [packages/plugin/src/client-runtime.ts:1-55](), [packages/client-core/src/remote-gateway.ts:149-186]()
```

---

## Status Feed and Control Routing

Control message routing and status streaming are coordinated through `ClientControl` and `RpcRouter`. Incoming messages are dispatched based on method schemas, enforcing rate limits and max pending request thresholds [packages/plugin/src/rpc-router.ts:75-114]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        CMR2["ClientModeRuntime.handleControl"]
        CC["ClientControl"]
        RR["RpcRouter"]
        TC["ConnectedPeerChannel"]
    end

    CMR2 --> CC
    CC --> RR
    RR --> TC

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 3: Control routing pathway from `ClientModeRuntime` to `RpcRouter`.*

```
Sources: [packages/plugin/src/client-runtime.ts:79-81](), [packages/plugin/src/rpc-router.ts:75-145]()
```

---

# Page: Client UI Shell, Settings and Workspaces

# Client UI Shell, Settings and Workspaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [locale/en.json](locale/en.json)
- [locale/zh.json](locale/zh.json)
- [packages/plugin/locale/en.json](packages/plugin/locale/en.json)
- [packages/plugin/locale/zh.json](packages/plugin/locale/zh.json)
- [packages/plugin/src/client-locale.ts](packages/plugin/src/client-locale.ts)
- [packages/plugin/src/client/presentation.ts](packages/plugin/src/client/presentation.ts)
- [packages/plugin/src/client/settings.ts](packages/plugin/src/client/settings.ts)
- [packages/plugin/src/client/shell.ts](packages/plugin/src/client/shell.ts)
- [packages/plugin/src/client/types.ts](packages/plugin/src/client/types.ts)
- [packages/plugin/src/client/workspaces.ts](packages/plugin/src/client/workspaces.ts)

</details>



This page documents the client-side presentation layer of the DeepSeek Harness Remote plugin (`packages/plugin/src/client/`), which runs inside the browser or desktop client environment. It covers the UI shell styling injection, plugin settings and authorization views, remote workspace selection drawers, shared type definitions, and localization/presentation utilities.

---

## 1. UI Shell and Style Injection

The UI shell is responsible for injecting custom CSS rules into the host browser DOM, establishing custom layouts for the sidebar entry point (`dshRemoteSidebarEntry`), compact account row integration (`dshRemoteAccountEntry`), and hiding native UI elements that conflict with remote workspace selection.

The primary function for styling setup is `installStyle(clientModuleId)` defined in `packages/plugin/src/client/shell.ts:5-46`. It creates a `<style>` element keyed by the plugin client module ID and appends custom classes such as `.dshRemoteConnectedPanelHeader`, `.dshRemoteModeButton`, and `.dshRemoteSidebarEntry`.

```mermaid
title "UI Shell Style Injection and DOM Integration"
graph TD
  A["ClientModeRuntime"] -->|calls| B["installStyle(clientModuleId)"]
  B -->|creates| C["HTMLStyleElement"]
  C -->|sets| D[".dataset.plugin = clientModuleId"]
  C -->|injects| E[".dshRemoteSidebarEntry"]
  C -->|injects| F[".dshRemoteAccountEntry"]
  C -->|injects| G[".dshRemoteConnectedPanelHeader"]
  E -->|mountsIn| H["Host Sidebar Footer Slot"]
  F -->|portalsTo| I["Host Account Row"]

  style A fill:none,stroke:#000,stroke-width:2px
  style B fill:none,stroke:#000,stroke-width:2px
  style C fill:none,stroke:#000,stroke-width:2px
  style D fill:none,stroke:#000,stroke-width:2px
  style E fill:none,stroke:#000,stroke-width:2px
  style F fill:none,stroke:#000,stroke-width:2px
  style G fill:none,stroke:#000,stroke-width:2px
  style H fill:none,stroke:#000,stroke-width:2px
  style I fill:none,stroke:#000,stroke-width:2px
```

Sources: `packages/plugin/src/client/shell.ts:5-46`

---

## 2. Settings Management and Authorization

Settings management is implemented via `createRemotePluginOptions(React)` in `packages/plugin/src/client/settings.ts:32-801`. It manages plugin configuration fields such as `serverUrl`, terminal access, remote tools, ACP backends, and sidebar entry preferences (`standard` vs `compact`).

```mermaid
title "Settings Management Flow and Control Endpoints"
graph TD
  A["RemotePluginOptions"] -->|loadsView| B["control('settings.get')"]
  B -->|returns| C["PluginSettingsView"]
  C -->|populates| D["React State"]
  D -->|serverUrl| E["setServerUrl()"]
  D -->|terminalEnabled| F["setTerminalEnabled()"]
  D -->|sidebarEntry| G["setSidebarEntry()"]
  A -->|subscribes| H["statusFeed.subscribe()"]
  H -->|updates| I["RemoteStatus State"]

  style A fill:none,stroke:#000,stroke-width:2px
  style B fill:none,stroke:#000,stroke-width:2px
  style C fill:none,stroke:#000,stroke-width:2px
  style D fill:none,stroke:#000,stroke-width:2px
  style E fill:none,stroke:#000,stroke-width:2px
  style F fill:none,stroke:#000,stroke-width:2px
  style G fill:none,stroke:#000,stroke-width:2px
  style H fill:none,stroke:#000,stroke-width:2px
  style I fill:none,stroke:#000,stroke-width:2px
```

The component also integrates inline sign-in workflows, supporting password authentication and QR code authorization flows (`OAuthQrSession`), updating association records (`PluginAssociation`) and handling device registration.

Sources: `packages/plugin/src/client/settings.ts:1-801`

---

## 3. Workspace Actions and Selection Flow

The remote workspace action component (`createRemoteWorkspaceAction` in `packages/plugin/src/client/workspaces.ts:31-1865`) handles discovery of remote devices, listing working directories, managing workspaces across multiple backends (Harness, CodeX, Cursor, Antigravity, Pi, OpenCode, Claude, Hermes), and initiating P2P/Relay connections.

It provides `RemoteAccountEntry` to portal compact entry points into the host account row (`packages/plugin/src/client/workspaces.ts:41-90`) and orchestrates connection progress screens.

Sources: `packages/plugin/src/client/workspaces.ts:31-1865`

---

## 4. Data Structures and Type Definitions

Shared TypeScript interfaces for the client modules are defined in `packages/plugin/src/client/types.ts:1-291`. Key data structures include:
- `RemoteStatus`: Encapsulates connection mode, active backend, target device, connection progress, feature flags, and host status (`packages/plugin/src/client/types.ts:16-77`).
- `RemoteNetworkDetails`: Details transport stats, ICE connection states, WebRTC metrics, and control channel state (`packages/plugin/src/client/types.ts:79-104`).
- `RemoteDevice`: Describes discovered hosts (`packages/plugin/src/client/types.ts:106-113`).
- `RemoteWorkspaceView` / `CodexWorkspaceView` / `CursorWorkspaceView`: Workspace metadata representations (`packages/plugin/src/client/types.ts:143-156`).

Sources: `packages/plugin/src/client/types.ts:1-291`

---

## 5. Presentation Helpers and Localization Catalogs

Presentation formatters (`packages/plugin/src/client/presentation.ts:1-206`) provide utility functions for time formatting (`formatLocalTime`), file size formatting (`formatByteSize`), bitrate calculation (`formatBitrate`), device ID shortening (`shortDeviceId`), transport labeling (`transportLabel`), and connection error mapping (`connectionErrorMessage`).

Localization dictionaries are maintained in `packages/plugin/src/client-locale.ts` and `locale/en.json` / `locale/zh.json`, providing string catalogs for English and Chinese user interfaces.

Sources: `packages/plugin/src/client/presentation.ts:1-206`, `packages/plugin/src/client-locale.ts:1-125`, `locale/en.json:1-7`

---

# Page: Client Core Library

# Client Core Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/client-core/src/harness-alpha-client.ts](packages/client-core/src/harness-alpha-client.ts)
- [packages/client-core/src/index.ts](packages/client-core/src/index.ts)
- [packages/client-core/src/remote-gateway.ts](packages/client-core/src/remote-gateway.ts)
- [packages/client-core/tests/client-core.test.ts](packages/client-core/tests/client-core.test.ts)
- [packages/plugin/src/connection-controller.ts](packages/plugin/src/connection-controller.ts)
- [packages/plugin/src/rpc-router.ts](packages/plugin/src/rpc-router.ts)
- [packages/plugin/tests/connection-controller.test.ts](packages/plugin/tests/connection-controller.test.ts)
- [packages/plugin/tests/rpc-router.test.ts](packages/plugin/tests/rpc-router.test.ts)
- [packages/protocol/tests/error-codes.test.ts](packages/protocol/tests/error-codes.test.ts)

</details>



## Purpose and Scope
The `packages/client-core` package provides the foundational communication, RPC management, capability negotiation, and domain-specific client wrappers (`RemoteClientCore`, `RemoteTypertGateway`, `HarnessAlphaClient`, alongside ACP and CodeX integrations) utilized by all remote client implementations—including the desktop plugin shell, Android client, VS Code extension, and browser extension. It sits directly atop the transport and protocol layers to offer a robust asynchronous API over secure E2EE channels.

Sources: [packages/client-core/src/index.ts:1-54](), [packages/client-core/src/remote-gateway.ts:1-42]()

---

## Core Client Transport and RPC Multiplexing (`RemoteClientCore`)

The `RemoteClientCore` class manages the lifecycle of an authenticated connection, multiplexing outgoing RPC requests and incoming responses, events, and errors over any implementation of `RemoteTransport` (such as WebRTC data channels or relay connections).

```
Client Application Space           packages/client-core Space             packages/webrtc / Protocol Space
+-----------------------+          +-----------------------+              +---------------------------+
| Client UI / View Model| -------->| RemoteClientCore      | ---------->  | BaseTransport /           |
|                       |          | .rpc(method, params)  |              | RemoteTransport           |
+-----------------------+          +-----------------------+              +---------------------------+
                                              |                                         |
                                    (Pending Map & Timer)                     (Binary Frame Encoding)
                                              |                                         |
                                              v                                         v
                                    [RemoteClientError]                    [encodes via @dsh-remote/protocol]
```
*Figure 1: `RemoteClientCore` RPC Dispatch and Multiplexing Architecture.*

Sources: [packages/client-core/src/index.ts:44-122](), [packages/client-core/tests/client-core.test.ts:41-62]()

### Key Classes and Responsibilities

- **`RemoteClientCore`**: Coordinates message ingestion, matching incoming `rpc.response` or `rpc.error` messages to pending futures by `requestId`, dispatching asynchronous events to registered handlers, and managing timeouts.
  - **RPC Timeouts**: Enforces a default timeout (30,000ms) or per-call `timeoutMs` override via `RemoteRpcOptions`, rejecting pending calls with a `RPC_TIMEOUT` error code [packages/client-core/src/index.ts:84-92](), [packages/client-core/tests/client-core.test.ts:135-177]().
  - **Abort Support**: Listens to `AbortSignal` instances to abort pending RPC calls cleanly (`RPC_ABORTED`) [packages/client-core/src/index.ts:99-106]().
  - **Terminal States**: Tracks terminal closure reasons (`TRANSPORT_CLOSED` or `CLIENT_CLOSED`), ensuring subsequent RPC attempts fail immediately and unhandled cleanups do not spawn lingering timers [packages/client-core/src/index.ts:51-53](), [packages/client-core/src/index.ts:138-163]().

- **`RemoteClientError`**: Custom error class capturing client-side execution failures with explicit error codes: `RPC_TIMEOUT`, `RPC_ABORTED`, `TRANSPORT_CLOSED`, and `CLIENT_CLOSED` [packages/client-core/src/index.ts:14-29]().

Sources: [packages/client-core/src/index.ts:14-163](), [packages/client-core/tests/client-core.test.ts:41-127]()

---

## Remote Gateway and Capability Probing (`RemoteTypertGateway`)

To bridge high-level client operations with heterogeneous remote host versions, `packages/client-core` implements capability discovery and protocol gateways.

```
Feature Probing Space              packages/client-core Gateway          Host RpcRouter Space
+-----------------------+          +-----------------------+             +----------------------+
| probeRemoteHostFeatures| ------->| harness.transport.    | --------->  | RpcRouter            |
|                       |          | describe              |             | .handle(request)     |
+-----------------------+          +-----------------------+             +----------------------+
            |                                  |                                     |
    (Parses Capabilities)             (Routes Payload or Chunked)            (Invokes Bridge/Agent)
            |                                  |                                     |
            v                                  v                                     v
   [RemoteHostFeatures]              [RemoteTypertGateway]                 [Plugin/Harness Bridges]
```
*Figure 2: Remote Host Feature Probing and Gateway Dispatch.*

Sources: [packages/client-core/src/remote-gateway.ts:30-146](), [packages/client-core/src/remote-gateway.ts:149-186]()

### Feature Probing (`probeRemoteHostFeatures`)
Before invoking advanced operations, clients query the host using `probeRemoteHostFeatures()` [packages/client-core/src/remote-gateway.ts:103-146](). It issues an `harness.transport.describe` RPC call to inspect host-advertised capabilities (such as `harness.remote.v1`, `harness.remote.v3`, `fileviewer.read.v1`, and `plugin.route.v1`) [packages/client-core/src/remote-gateway.ts:110-146](). It returns a structured `RemoteHostFeatures` profile dictating which endpoints and stream types are supported [packages/client-core/src/remote-gateway.ts:30-41]().

### Gateway Dispatch (`RemoteTypertGateway`)
The `RemoteTypertGateway` wraps `RemoteClientCore` to provide typed invocation of namespaced remote operations [packages/client-core/src/remote-gateway.ts:149-186]().
- **Payload Size Management**: If an encoded payload exceeds `DIRECT_REMOTE_CALL_BYTES` (2MB), the gateway automatically fragments and routes the call through transfer mechanisms (`callTransferred`) [packages/client-core/src/remote-gateway.ts:16-184]().
- **Error Mapping**: Converts raw remote failures into structured `RemoteGatewayError` instances containing error codes, messages, and diagnostic details [packages/client-core/src/remote-gateway.ts:77-87](), [packages/client-core/src/remote-gateway.ts:159-170]().

Sources: [packages/client-core/src/remote-gateway.ts:30-186]()

---

## Harness Alpha Client & Domain Models (`HarnessAlphaClient`)

The `HarnessAlphaClient` and accompanying data contracts define the domain interfaces required to interact with DeepSeek Harness remote workspaces, execution sessions, model provider rosters, and scheduled prompt configurations.

### Key Data Structures and Types

| Interface / Type | Description |
| :--- | :--- |
| `HarnessRemoteSession` | Represents a running or suspended agent execution session (`sessionId`, `running`, `cwd`, `title`, `projections`) [packages/client-core/src/harness-alpha-client.ts:43-57]() |
| `HarnessModelSelection` / `HarnessSessionModels` | Manages active model provider configurations, reasoning efforts, and routable model groups [packages/client-core/src/harness-alpha-client.ts:16-41]() |
| `ScheduleCatalogEntry` / `ScheduleCreateRequest` | Handles scheduled prompt deliveries (`kind: 'after' \| 'at' \| 'every' \| 'daily' \| 'weekly' \| 'cron'`) [packages/client-core/src/harness-alpha-client.ts:86-130]() |
| `HarnessDirectoryListing` / `HarnessDirectoryEntry` | Powers remote file exploration, breadcrumbs, and directory navigation [packages/client-core/src/harness-alpha-client.ts:193-205]() |
| `HarnessSessionEvent` | Streams sequence-ordered event trajectories and surface operations (`append`, `replace`) from remote execution sessions [packages/client-core/src/harness-alpha-client.ts:226-240]() |

Sources: [packages/client-core/src/harness-alpha-client.ts:5-242]()

---

---

# Page: Android Client

# Android Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/android/App.tsx](apps/android/App.tsx)
- [apps/android/README.md](apps/android/README.md)
- [apps/android/src/screens/connection-hero.tsx](apps/android/src/screens/connection-hero.tsx)
- [apps/android/src/screens/device-screens.tsx](apps/android/src/screens/device-screens.tsx)
- [apps/android/src/screens/setup-screens.tsx](apps/android/src/screens/setup-screens.tsx)
- [apps/android/src/screens/workspaces-screen.tsx](apps/android/src/screens/workspaces-screen.tsx)
- [apps/android/src/services/storage.ts](apps/android/src/services/storage.ts)
- [apps/android/src/state/store.ts](apps/android/src/state/store.ts)
- [apps/android/src/types.ts](apps/android/src/types.ts)
- [apps/android/src/ui/components.tsx](apps/android/src/ui/components.tsx)

</details>



The Android client (`apps/android/`) is a React Native and Expo SDK mobile application providing secure, end-to-end encrypted remote access to DeepSeek Harness workspaces and Codex app-server domains [apps/android/README.md:1-5](). It handles identity persistence, device credential management, adaptive transport negotiation, and multi-backend chat sessions from mobile devices [apps/android/README.md:9-50]().

Sources: `[apps/android/README.md:1-50]()`

## Architecture and Navigation Overview

The application bootstrap initializes localized strings, verifies browse memory, and mounts the root navigation container [apps/android/App.tsx:47-65](). The routing state machine transitions between server setup, device discovery, host workspaces, and chat screens [apps/android/App.tsx:36-46](). 

### Diagram: Mobile App Architecture and State Flow
```mermaid
graph TD
    AppRoot["App.tsx:App"] --> AppShell["App.tsx:AppShell"]
    AppShell --> Navigator["App.tsx:AppNavigator"]
    Navigator --> StateStore["store.ts:useAppStore"]
    StateStore --> Runtime["store.ts:SessionRuntime"]
    Runtime --> Connection["connection.ts:ConnectionManager"]
```
Sources: `[apps/android/App.tsx:47-78](), [apps/android/src/state/store.ts:18-31]()`

### Diagram: Screen Navigation Flow
```mermaid
graph LR
    Setup["setup-screens.tsx:ServerSetupScreen"] --> Devices["device-screens.tsx:DevicesScreen"]
    Devices --> Connecting["App.tsx:Route-connecting"]
    Connecting --> Workspaces["workspaces-screen.tsx:WorkspacesScreen"]
    Workspaces --> Chat["chat-screen.tsx:ChatScreen"]
```
Sources: `[apps/android/App.tsx:36-46](), [apps/android/src/screens/device-screens.tsx:34-39](), [apps/android/src/screens/workspaces-screen.tsx:32-44]()`

---

## 7.1. App Shell, Navigation and State Store

The application shell establishes safe area contexts, theme providers, and the top-level route stack inside `App.tsx` [apps/android/App.tsx:47-78](). Global application state is managed by Zustand via `useAppStore` in `apps/android/src/state/store.ts`, combining slices for connections, sessions, accounts, workspaces, and preferences [apps/android/src/state/store.ts:31-48]().

For details, see [App Shell, Navigation and State Store](#7.1).

Sources: `[apps/android/App.tsx:47-78](), [apps/android/src/state/store.ts:31-48]()`

---

## 7.2. Chat Experience

The chat interface coordinates active conversation threads, streaming transcripts, message composers, and rich UI cards [apps/android/README.md:35-44](). It processes native session events, tool calls, reasoning traces, and image attachments across multiple agent backends including Harness and CodeX [apps/android/README.md:45-50]().

For details, see [Chat Experience](#7.2).

Sources: `[apps/android/README.md:35-50]()`

---

## 7.3. Devices, Hosts and Workspaces Screens

The device management and workspace screens handle server authentication, device discovery, host renaming, session drawers, and file/terminal panels [apps/android/README.md:26-39](). Users can browse directory trees, preview markdown and PDF files, and switch between active workspaces and remote hosts [apps/android/README.md:35-41]().

For details, see [Devices, Hosts and Workspaces Screens](#7.3).

Sources: `[apps/android/README.md:26-41]()`

---

## 7.4. Android Services and Connectivity

The connectivity layer implements connection management, remote runtimes, connection recovery, and API integrations [apps/android/README.md:33-52](). It manages network routes, browse memory persistence, auto-connect logic, and session tools for remote interaction [apps/android/README.md:51-52]().

For details, see [Android Services and Connectivity](#7.4).

Sources: `[apps/android/README.md:33-52]()`

---

## 7.5. Native Modules, Theming and Localization

The native integration layer provides Expo configuration plugins (`with-remote-foreground-service`), Kotlin-based foreground services for live-task notifications, a dynamic theme system, markdown/code rendering engines, and localized language catalogs [apps/android/README.md:52-62]().

For details, see [Native Modules, Theming and Localization](#7.5).

Sources: `[apps/android/README.md:52-62]()`

---

# Page: App Shell, Navigation and State Store

# App Shell, Navigation and State Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/android/App.tsx](apps/android/App.tsx)
- [apps/android/assets/splash-brand.png](apps/android/assets/splash-brand.png)
- [apps/android/src/screens/connection-hero.tsx](apps/android/src/screens/connection-hero.tsx)
- [apps/android/src/screens/device-screens.tsx](apps/android/src/screens/device-screens.tsx)
- [apps/android/src/screens/message-actions.tsx](apps/android/src/screens/message-actions.tsx)
- [apps/android/src/screens/setup-screens.tsx](apps/android/src/screens/setup-screens.tsx)
- [apps/android/src/screens/workspaces-screen.tsx](apps/android/src/screens/workspaces-screen.tsx)
- [apps/android/src/services/storage.ts](apps/android/src/services/storage.ts)
- [apps/android/src/state/account-actions.ts](apps/android/src/state/account-actions.ts)
- [apps/android/src/state/connection-actions.ts](apps/android/src/state/connection-actions.ts)
- [apps/android/src/state/event-reducer.ts](apps/android/src/state/event-reducer.ts)
- [apps/android/src/state/message-helpers.ts](apps/android/src/state/message-helpers.ts)
- [apps/android/src/state/session-actions.ts](apps/android/src/state/session-actions.ts)
- [apps/android/src/state/store-state.ts](apps/android/src/state/store-state.ts)
- [apps/android/src/state/store.ts](apps/android/src/state/store.ts)
- [apps/android/src/state/workspace-actions.ts](apps/android/src/state/workspace-actions.ts)
- [apps/android/src/types.ts](apps/android/src/types.ts)
- [apps/android/src/ui/components.tsx](apps/android/src/ui/components.tsx)
- [apps/android/tests/event-reducer.test.ts](apps/android/tests/event-reducer.test.ts)
- [apps/android/tests/session-recovery.test.ts](apps/android/tests/session-recovery.test.ts)
- [apps/android/tests/state-operation-isolation.test.ts](apps/android/tests/state-operation-isolation.test.ts)

</details>



## Purpose and Scope
This page documents the architecture of the Android client's application shell, routing engine, Zustand state management store, modular action slices, event reducer, and local persistence layer. It outlines how `apps/android/App.tsx` coordinates window framing and stack navigation, how `apps/android/src/state/store.ts` initializes the global Zustand store and `SessionRuntime`, how state slices and actions manage lifecycle events, and how `apps/android/src/services/storage.ts` provides secure and robust client-side caching.

---

## 1. App Shell and Navigation Routing

The Android client entry point (`apps/android/App.tsx`) wraps the application in a theme provider and safe area provider, initializing system locale synchronization [apps/android/App.tsx:47-65](). The application shell (`AppShell`) manages the themed status bar and safe area bounds before rendering the core navigation component (`AppNavigator`) [apps/android/App.tsx:67-78]().

`AppNavigator` maintains an array-based navigation stack of discriminated union `Route` objects (`{ name: 'server' }`, `{ name: 'devices' }`, `{ name: 'workspaces' }`, `{ name: 'chat' }`, etc.) [apps/android/App.tsx:36-46](). Stack operations (`push`, `replace`, `pop`, `reset`) manipulate this array to control screen transitions [apps/android/App.tsx:125-129]().

```mermaid
graph TD
    subgraph "Navigation Engine"
        A["AppNavigator"] --> B["routes: Route[]"]
        B --> C["push(next: Route)"]
        B --> D["replace(next: Route)"]
        B --> E["pop()"]
        B --> F["reset(next: Route)"]
    end
    subgraph "Screens & Shell"
        F --> G["ServerSetupScreen ('server')"]
        F --> H["DevicesScreen ('devices')"]
        F --> I["WorkspacesScreen ('workspaces')"]
        F --> J["ChatScreen ('chat')"]
        F --> K["SettingsScreen ('settings')"]
    end
    
    style A fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
    style J fill:none,stroke:#000,stroke-width:1px
    style K fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Navigation routing architecture linking `AppNavigator` stack operations to screen components.*

Sources: `apps/android/App.tsx:36-150()`

---

## 2. Zustand State Store and Architecture

The global state store is defined in `apps/android/src/state/store.ts` using Zustand (`create<AppState>`) [apps/android/src/state/store.ts:31](). It coordinates a single `SessionRuntime` instance that bridges store state access and network connections [apps/android/src/state/store.ts:18-21]().

To prevent circular dependencies and maintain clean separation of concerns, proxy and tool access helpers are exported directly from the store module:
* `requireProxy()`: Exposes the authenticated native carrier of the current connection [apps/android/src/state/store.ts:23-24]().
* `requireSessionTools(sessionId)`: Retrieves session-specific tools [apps/android/src/state/store.ts:25]().
* `requireBotClient()`: Accesses the bot client instance [apps/android/src/state/store.ts:26]().
* `requireConnectionRpc()`: Executes low-level RPC calls across the active connection [apps/android/src/state/store.ts:27]().

Sources: `apps/android/src/state/store.ts:1-35()`

---

## 3. Store State Slices and Action Modularity

The state store (`AppState`) in `apps/android/src/state/store-state.ts` aggregates state flags, catalogs, active session references, and transport preferences [apps/android/src/state/store-state.ts:55-168](). State modification logic is partitioned into dedicated action builders:
* `createConnectionActions`: Manages device connection, disconnection, and reconnection flows [apps/android/src/state/store.ts:32]().
* `createSessionActions`: Handles session opening, creation, and lifecycle management [apps/android/src/state/store.ts:33]().
* `createWorkspaceActions`: Controls workspace catalogs, creation, renaming, and file tree operations [apps/android/src/state/store.ts:44-48]().
* `createAccountActions` & `createPreferenceActions`: Handle user authentication phase and UI theme/language settings [apps/android/src/state/store.ts:36-37]().

```mermaid
graph TD
    subgraph "Zustand Store"
        A["useAppStore()"] --> B["AppState (store-state.ts)"]
    end
    subgraph "Action Slices"
        B --> C["createConnectionActions()"]
        B --> D["createSessionActions()"]
        B --> E["createWorkspaceActions()"]
        B --> F["createAccountActions()"]
        B --> G["createPreferenceActions()"]
    end
    subgraph "Runtime & Services"
        C --> H["SessionRuntime"]
        D --> H
        E --> H
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Modular state store action composition feeding into `useAppStore` and `SessionRuntime`.*

Sources: `apps/android/src/state/store.ts:31-48()`, `apps/android/src/state/store-state.ts:55-168()`

---

## 4. Event Reducer and Mux Stream Folding

`apps/android/src/state/event-reducer.ts` implements functional reduction of raw session history events and multiplexed stream frames into structured chat items (`ChatItem[]`) [apps/android/src/state/event-reducer.ts:10-39]().

Key reducer utilities include:
* `foldHistory(events, sessionId, captureContext)`: Iterates over historical log entries, applying `applyNativeEvent` to reconstruct message timelines [apps/android/src/state/event-reducer.ts:10-16]().
* `applyMuxFrame(current, frame, captureContext)`: Processes live multiplexed stream frames (`session/event`, `approval/requested`, `question/requested`, etc.) in real-time [apps/android/src/state/event-reducer.ts:18-39]().
* `sessionRunningForMuxFrame(frame)`: Inspects turn lifecycle markers (`turn/start`, `turn/end`) to determine whether an agent session is actively generating output [apps/android/src/state/event-reducer.ts:47-53]().

Sources: `apps/android/src/state/event-reducer.ts:10-66()`

---

## 5. Persistence and Secure Storage

The persistence layer (`apps/android/src/services/storage.ts`) interfaces with Expo SecureStore (`expo-secure-store`) and local JSON storage to preserve user credentials, identity keys, and application preferences across app restarts [apps/android/src/services/storage.ts:1-37]().

Key persistence functions include:
* `loadOrCreateIdentity()`: Loads or generates cryptographic Ed25519/X25519 device identity keys [apps/android/src/services/storage.ts:47-64]().
* `loadDeviceCredentials()` / `saveDeviceCredentials()`: Secures OAuth tokens and server credentials with keychain accessibility flags (`WHEN_UNLOCKED_THIS_DEVICE_ONLY`) [apps/android/src/services/storage.ts:35-83]().
* `loadFavoriteWorkspaces()` / `loadRecentWorkspaces()`: Retrieves locally cached workspace shortcuts [apps/android/src/services/storage.ts:119-134]().

Sources: `apps/android/src/services/storage.ts:12-142()`

---

# Page: Chat Experience

# Chat Experience

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/android/src/locales/en-US.ts](apps/android/src/locales/en-US.ts)
- [apps/android/src/locales/zh-CN.ts](apps/android/src/locales/zh-CN.ts)
- [apps/android/src/screens/bot/conversation.tsx](apps/android/src/screens/bot/conversation.tsx)
- [apps/android/src/screens/bot/replies.ts](apps/android/src/screens/bot/replies.ts)
- [apps/android/src/screens/chat-files.ts](apps/android/src/screens/chat-files.ts)
- [apps/android/src/screens/chat-images.ts](apps/android/src/screens/chat-images.ts)
- [apps/android/src/screens/chat-screen.tsx](apps/android/src/screens/chat-screen.tsx)
- [apps/android/src/screens/chat/agents.tsx](apps/android/src/screens/chat/agents.tsx)
- [apps/android/src/screens/chat/composer.tsx](apps/android/src/screens/chat/composer.tsx)
- [apps/android/src/screens/chat/messages.tsx](apps/android/src/screens/chat/messages.tsx)
- [apps/android/src/screens/chat/styles.ts](apps/android/src/screens/chat/styles.ts)
- [apps/android/src/screens/chat/use-chat-transcript.ts](apps/android/src/screens/chat/use-chat-transcript.ts)
- [apps/android/src/screens/chat/use-session-ui-artifacts.ts](apps/android/src/screens/chat/use-session-ui-artifacts.ts)
- [apps/android/src/screens/intelligent-ui-card.tsx](apps/android/src/screens/intelligent-ui-card.tsx)
- [apps/android/src/services/attachment-cache.ts](apps/android/src/services/attachment-cache.ts)
- [apps/android/src/state/ui-artifacts.ts](apps/android/src/state/ui-artifacts.ts)
- [apps/android/src/ui/mention-helpers.ts](apps/android/src/ui/mention-helpers.ts)
- [apps/android/src/ui/mention-popover.tsx](apps/android/src/ui/mention-popover.tsx)
- [apps/android/tests/agents-cards.test.ts](apps/android/tests/agents-cards.test.ts)
- [apps/android/tests/bot-intelligent-ui.test.ts](apps/android/tests/bot-intelligent-ui.test.ts)
- [apps/android/tests/bot-replies.test.ts](apps/android/tests/bot-replies.test.ts)
- [apps/android/tests/chat-files.test.ts](apps/android/tests/chat-files.test.ts)
- [apps/android/tests/chat-images-preview.test.ts](apps/android/tests/chat-images-preview.test.ts)
- [apps/android/tests/chat-quote-and-composer.test.ts](apps/android/tests/chat-quote-and-composer.test.ts)
- [apps/android/tests/ui-artifacts.test.ts](apps/android/tests/ui-artifacts.test.ts)
- [docs/intelligent-ui-android.md](docs/intelligent-ui-android.md)
- [packages/plugin/src/acp/image-content.ts](packages/plugin/src/acp/image-content.ts)
- [packages/plugin/tests/acp-hermes-process.test.ts](packages/plugin/tests/acp-hermes-process.test.ts)

</details>



The chat experience in the Android client (`ds-harness-remote`) is orchestrated by `ChatScreen` (`[apps/android/src/screens/chat-screen.tsx:109-144]()`), providing real-time streaming transcripts, multimodal attachments, sandboxed intelligent UI components, mention support, and specialized bot/agent workflows.

---

## 1. ChatScreen Orchestration and Lifecycle

`ChatScreen` connects the UI layer to the global Zustand store (`[apps/android/src/state/store]()`). It tracks the active session (`[apps/android/src/screens/chat-screen.tsx:112-113]()`), device context (`[apps/android/src/screens/chat-screen.tsx:114-115]()`), and message items (`[apps/android/src/screens/chat-screen.tsx:116]()`). 

The screen integrates multiple specialized hooks for scrolling (`useChatScroll`), transcript management (`useChatTranscript`), mentions (`useChatMentions` via `[apps/android/src/screens/chat/use-chat-mentions.ts]()`), and attachments (`useChatAttachments` via `[apps/android/src/screens/chat/use-chat-attachments.ts]()`). It wraps rendering inside `ChatErrorBoundary` (`[apps/android/src/screens/chat-error-boundary.ts]()`) and manages subagent session states (`[apps/android/src/lib/session-kind.ts]()`).

```mermaid
graph TD
    subcode ["Code Entity Space"]
        CS["ChatScreen"] --> AS["useAppStore"]
        CS --> CC["ChatComposer"]
        CS --> MP["MentionPopover"]
        CS --> IUC["IntelligentUiCard"]
        CS --> CPG["ChatProcessGroup"]
        AS --> SC["selectedSession"]
        AS --> MS["messages"]
        CPG --> PSA["projectUiArtifacts"]
    end

    subgraph "Natural Language Space"
        direction TB
        "Main Chat View" --> "Zustand State Store"
        "Input Area" --> "Mention & Prompt System"
        "UI Artifacts" --> "Sandboxed WebView Renderer"
    end

    CS --- "Main Orchestration"
    CC --- "Composer & Prompts"
    IUC --- "Portable UI Cards"

    style CS fill:#none,stroke:#333,stroke-width:2px
    style AS fill:#none,stroke:#333,stroke-width:2px
    style CPG fill:#none,stroke:#333,stroke-width:2px
```

Sources:
- `[apps/android/src/screens/chat-screen.tsx:1-144]()`
- `[apps/android/src/screens/chat/styles.ts:1-100]()`

---

## 2. Transcript Hooks and Message Rendering

Messages are structured into turns and sections using `chatSections` and rendered via `ChatProcessGroup` (`[apps/android/src/screens/chat/messages.tsx:52-133]`). The transcript collapses intermediary tool execution details into foldable activity segments while ensuring spoken assistant responses and completion outcomes remain visible (`[apps/android/src/screens/chat/messages.tsx:51-52]()`).

Tool outputs corresponding to `group_relay` or specialized replies are parsed into `BotReplies` views (`[apps/android/src/screens/chat/messages.tsx:78-84]()`). File modifications generated by tool calls (such as `write`, `edit`, or `str_replace_editor`) are dynamically aggregated and badged (`[apps/android/src/screens/chat/messages.tsx:100-130]()`).

```
| Message Component | Role / Target                  | Key Code References                        |
|-------------------|--------------------------------|--------------------------------------------|
| `ChatProcessGroup`| Foldable activity & responses  | `[apps/android/src/screens/chat/messages.tsx:52-133]()` |
| `ChatItemView`    | Individual message items       | `[apps/android/src/screens/chat/messages.tsx:65]()`     |
| `QueueDock`       | Queued user message indicator  | `[apps/android/src/screens/chat/messages.tsx:68]()`     |
| `WelcomeMessage`  | Empty state / greeting banner  | `[apps/android/src/screens/chat/messages.tsx:69]()`     |
```

Sources:
- `[apps/android/src/screens/chat/messages.tsx:52-133]()`
- `[apps/android/src/state/message-helpers.ts]()`

---

## 3. Intelligent UI Cards & Portable Artifact Projection

DeepSeek Harness tool payloads (`ui_render`, `ui_patch`, `ui_render_widget`, `ui_compose`) are projected into versioned `UiArtifact` definitions by `projectUiArtifacts` (`[apps/android/tests/ui-artifacts.test.ts:68-121]()`, `[docs/intelligent-ui-android.md:1-3]()`).

The `IntelligentUiCard` component mounts an isolated `WebView` instance (`[apps/android/src/screens/intelligent-ui-card.tsx:68-120]()`) utilizing a localized bootstrap script (`INTELLIGENT_UI_RENDERER_CODE`, `[apps/android/src/generated/intelligent-ui-renderer-code.ts]()`). Security is enforced via Content Security Policy (CSP) locks (`[apps/android/src/screens/intelligent-ui-card.tsx:41-42]()`), single-use nonce validation, and native user confirmation boundaries for any model-directed actions (`[docs/intelligent-ui-android.md:21-25]()`).

```mermaid
graph TD
    subcode ["Code Entity Space"]
        TRA["projectUiArtifacts"] --> ART["UiArtifact"]
        ART --> IUC["IntelligentUiCard"]
        IUC --> WV["WebView"]
        WV --> IRC["INTELLIGENT_UI_RENDERER_CODE"]
        IUC --> UAG["UiActionGuard"]
        UAG --> SMS["sendMessage"]
    end

    subgraph "Natural Language Space"
        direction TB
        "Host Tool Payload" --> "Artifact Projection"
        "Sandboxed Widget" --> "CSP & Nonce Validation"
        "User Action" --> "Native Confirmation Flow"
    end

    TRA --- "Projects tool states"
    IUC --- "Host component wrapper"
    UAG --- "Guards inbound/outbound bridge"

    style TRA fill:#none,stroke:#333,stroke-width:2px
    style IUC fill:#none,stroke:#333,stroke-width:2px
    style UAG fill:#none,stroke:#333,stroke-width:2px
```

Sources:
- `[apps/android/src/screens/intelligent-ui-card.tsx:1-120]()`
- `[apps/android/tests/ui-artifacts.test.ts:68-121]()`
- `[docs/intelligent-ui-android.md:1-28]()`

---

## 4. Composer, Mentions, and Quote Snippets

The `ChatComposer` component (`[apps/android/src/screens/chat/composer.tsx:63-124]()`) provides text input, prompt picker triggers, attachment actions, and stream cancellation controls (`[apps/android/src/screens/chat/composer.tsx:98-102]()`). 

- **Mentions**: Triggered via `/` or `@`, rendering the `MentionPopover` (`[apps/android/src/ui/mention-popover.tsx:29-109]()`) which filters groups with hardware back-button interception (`[apps/android/src/ui/mention-popover.tsx:38-44]()`).
- **Quote Snippets**: Selected message text is formatted via helper functions (`formatQuoteDraftSnippet`, `formatQuoteText`) ensuring truncation and markdown blockquote structures (`[apps/android/tests/chat-quote-and-composer.test.ts:1-25]()`).

Sources:
- `[apps/android/src/screens/chat/composer.tsx:63-124]()`
- `[apps/android/src/ui/mention-popover.tsx:29-109]()`
- `[apps/android/tests/chat-quote-and-composer.test.ts:1-25]()`

---

## 5. Bot Mode and Agent Backends

When interacting with agent backends or bot teams (`[apps/android/src/screens/bot/conversation.tsx:35-87]()`), conversations stream progress updates via specialized client endpoints (`[apps/android/src/screens/bot/conversation.tsx:89-102]`). 

Mentions are transformed dynamically via `linkBotMentions` (`[apps/android/src/screens/bot/conversation.tsx:39]()`), and replies from bot catalog objects are parsed using `parseBotReplies` (`[apps/android/src/screens/chat/messages.tsx:75-76]()`). Group relays manage multi-bot coordination with session pause/resume semantics (`[apps/android/src/locales/zh-CN.ts:12-13]()`).

Sources:
- `[apps/android/src/screens/bot/conversation.tsx:35-87]()`
- `[apps/android/src/screens/chat/messages.tsx:75-76]()`

---

## 6. Images, Files, and Attachments

Files and images are managed through attachment helpers and workspace upload utilities (`[apps/android/src/screens/chat-files.tsx:52-58]()`). 

Images leverage session-scoped loaders (`sessionChatImageLoader`) bound to the active connection generation state (`[apps/android/src/state/store:120-122]()`). Staged files are checked against size boundaries (`MAX_TOTAL_FILES_BYTES`, `[apps/android/src/screens/chat-files.tsx:55]()`) before being uploaded to the remote workspace via `uploadStagedFilesToWorkspace` (`[apps/android/src/screens/chat-files.tsx:56]()`).

Sources:
- `[apps/android/src/screens/chat-file.tsx]()`
- `[apps/android/src/state/store:120-122]()`

---

# Page: Devices, Hosts and Workspaces Screens

# Devices, Hosts and Workspaces Screens

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/android/.gitignore](apps/android/.gitignore)
- [apps/android/scripts/build-pdf.mjs](apps/android/scripts/build-pdf.mjs)
- [apps/android/scripts/pdf-viewer.js](apps/android/scripts/pdf-viewer.js)
- [apps/android/src/lib/device-display.ts](apps/android/src/lib/device-display.ts)
- [apps/android/src/locales/de-DE.ts](apps/android/src/locales/de-DE.ts)
- [apps/android/src/locales/es-ES.ts](apps/android/src/locales/es-ES.ts)
- [apps/android/src/locales/fr-FR.ts](apps/android/src/locales/fr-FR.ts)
- [apps/android/src/locales/ja-JP.ts](apps/android/src/locales/ja-JP.ts)
- [apps/android/src/locales/zh-TW.ts](apps/android/src/locales/zh-TW.ts)
- [apps/android/src/screens/chat/pickers.tsx](apps/android/src/screens/chat/pickers.tsx)
- [apps/android/src/screens/chat/session-activity.tsx](apps/android/src/screens/chat/session-activity.tsx)
- [apps/android/src/screens/device-rename-modal.tsx](apps/android/src/screens/device-rename-modal.tsx)
- [apps/android/src/screens/host-sessions-drawer.tsx](apps/android/src/screens/host-sessions-drawer.tsx)
- [apps/android/src/screens/host-switcher-sheet.tsx](apps/android/src/screens/host-switcher-sheet.tsx)
- [apps/android/src/screens/pdf-preview.tsx](apps/android/src/screens/pdf-preview.tsx)
- [apps/android/src/screens/remote-hosts-screen.tsx](apps/android/src/screens/remote-hosts-screen.tsx)
- [apps/android/src/screens/session-tools-panel.tsx](apps/android/src/screens/session-tools-panel.tsx)
- [apps/android/src/screens/terminal-panel.tsx](apps/android/src/screens/terminal-panel.tsx)
- [apps/android/src/screens/workspace-files-panel.tsx](apps/android/src/screens/workspace-files-panel.tsx)
- [apps/android/src/services/terminal-attachment.ts](apps/android/src/services/terminal-attachment.ts)
- [apps/android/src/ui/dsh-icons.tsx](apps/android/src/ui/dsh-icons.tsx)
- [apps/android/src/ui/keyboard-inset.tsx](apps/android/src/ui/keyboard-inset.tsx)
- [apps/android/tests/drawer-back-navigation.test.ts](apps/android/tests/drawer-back-navigation.test.ts)
- [docs/design/DESIGN.md](docs/design/DESIGN.md)

</details>



## Purpose and Scope

This page details the implementation, state management, and interaction flows of the device discovery, host management, host switcher, sessions drawer, workspaces, and tool panels (Files, Terminal, and Activity Docks) within the Android client (`apps/android/src/`). It covers how remote connections are selected, how workspaces are hierarchically organized, and how system resources like remote file explorers and interactive terminal WebViews communicate with the host runtime.

Sources: `docs/design/DESIGN.md` [docs/design/DESIGN.md:1-154](), `apps/android/src/screens/remote-hosts-screen.tsx` [apps/android/src/screens/remote-hosts-screen.tsx:1-157]()

---

## 1. Setup, Login and Device Discovery

The device discovery layer is anchored by `RemoteHostsScreen`, which handles account identity rendering, remote device listing, and reachability presence checks `[apps/android/src/screens/remote-hosts-screen.tsx:25-45]()`. The screen uses `useAppStore` to query the global application state for connected devices, authentication tokens, and server configurations `[apps/android/src/screens/remote-hosts-screen.tsx:33-41]()`.

Device metadata formatting (such as determining version compatibility and platform icons) relies on helper utilities defined in `apps/android/src/lib/device-display.ts` [apps/android/src/screens/remote-hosts-screen.tsx:7](). Presence status is categorized into online, connecting, and offline using `hostStatus()`, which evaluates the device connection phase and network reachability flags `[apps/android/src/screens/host-switcher-sheet.tsx:137-144]()`.

```mermaid
title "Device Discovery and Selection Flow"
graph TD
  Start["User Opens RemoteHostsScreen"] --> CheckState["Read devices and account from useAppStore"]
  CheckState --> RenderList["Map over RemoteDevice[] items"]
  RenderList --> UserAction{"User Selects Device"}
  UserAction -->|Trusted & Online & Disconnected| Select["Call onSelectDevice(device)"]
  UserAction -->|Offline or Current| Detail["Call onOpenDeviceDetail(device)"]
  Select --> Connect["Initialize Noise IK Handshake & Control Channel"]
```
Sources: `apps/android/src/screens/remote-hosts-screen.tsx` [apps/android/src/screens/remote-hosts-screen.tsx:15-157](), `apps/android/src/screens/host-switcher-sheet.tsx` [apps/android/src/screens/host-switcher-sheet.tsx:132-144]()

---

## 2. Host Switcher and Multi-Device Management

When a user needs to jump between active remote environments without navigating back to the full device list, the `HostSwitcherSheet` component provides a bottom half-sheet container `[apps/android/src/screens/host-switcher-sheet.tsx:30-46]()`.

The sheet queries the presence store upon opening to ensure UI status indicators are current `[apps/android/src/screens/host-switcher-sheet.tsx:42-46]()`. Each row uses a `GroupRow` component with a dedicated check slot (`checkSlot`) to preserve horizontal alignment of status text across variable device names `[apps/android/src/screens/host-switcher-sheet.tsx:84-110]`.

```mermaid
title "Host Switcher Component Architecture"
graph TD
  HostSwitcherSheet --> ModalContainer["Modal (visible, transparent)"]
  ModalContainer --> Backdrop["Pressable Backdrop"]
  ModalContainer --> Sheet["Sheet View (maxHeight constrained)"]
  Sheet --> Header["Sheet Header (Title & Close Button)"]
  Sheet --> Scroll["ScrollView (List of RemoteDevice)"]
  Scroll --> GroupCard["GroupCard Container"]
  GroupCard --> GroupRow["GroupRow per Device"]
  GroupRow --> Accessory["Accessory Slot (Status Dot & Check)"]
  Sheet --> BottomCard["Bottom Management Action (onManageHosts)"]
```
Sources: `apps/android/src/screens/host-switcher-sheet.tsx` [apps/android/src/screens/host-switcher-sheet.tsx:30-127]()

---

## 3. Host Sessions Drawer and Workspace Organization

The `HostSessionsDrawer` serves as the primary navigation hub for managing workspaces, sessions, and agent backends once connected to a remote host `[apps/android/src/screens/host-sessions-drawer.tsx:125-149]()`.

### State and Data Flow
The drawer aggregates session records, lifecycle events (`sessionLifecycles`), pinned items (`pinnedSessionIds`), and archived lists (`archivedSessionIds`) from the Zustand store (`useAppStore`) `[apps/android/src/screens/host-sessions-drawer.tsx:150-178]()`. It supports multi-backend filtering (`availableBackends`), rendering distinct options for DeepSeek Harness, CodeX, Claude, Hermes, Cursor, Antigravity, OpenCode, and Pi `[apps/android/src/screens/host-sessions-drawer.tsx:94-123]()`.

```mermaid
title "HostSessionsDrawer State Integration"
graph TD
  Store["useAppStore"] --> Sessions["RemoteSession[]"]
  Store --> Lifecycles["sessionLifecycles"]
  Store --> Workspaces["workspaces"]
  Store --> Pinned["pinnedSessionIds"]
  Store --> Backends["availableBackends"]
  Sessions --> Drawer["HostSessionsDrawer"]
  Lifecycles --> Drawer
  Workspaces --> Drawer
  Pinned --> Drawer
  Backends --> Drawer
  Drawer --> Tree["buildTreeSections() / applyManualOrder()"]
  Tree --> SectionList["SectionList Component"]
```
Sources: `apps/android/src/screens/host-sessions-drawer.tsx` [apps/android/src/screens/host-sessions-drawer.tsx:1-187]()

---

## 4. Workspace Panels: Files, Terminal and Tool Integration

Interaction with workspace files and interactive shell sessions is handled through dedicated modal panels that communicate with remote tool providers via RPC bridges.

### Files Panel (`WorkspaceFilesPanel`)
The `WorkspaceFilesPanel` component lists remote directories, previews files, and manages file downloads `[apps/android/src/screens/workspace-files-panel.tsx:24-38]()`. It classifies file types using `classifyWorkspaceFile()` and handles chunked downloads through `loadWorkspaceDownload()` with cancellation support via `AbortController` `[apps/android/src/screens/workspace-files-panel.tsx:39-60]()`. Native Android download integration is provided by the `DshRemoteDownloads` native module when supported `[apps/android/src/screens/workspace-files-panel.tsx:18-22]()`.

### Terminal Panel (`TerminalPanel`)
The `TerminalPanel` component hosts an interactive terminal interface inside a React Native `WebView` executing bundled terminal HTML (`terminalHtml`) `[apps/android/src/screens/terminal-panel.tsx:9-18]()`. 

```mermaid
title "Terminal Tool RPC and Attachment Flow"
graph TD
  TerminalPanel --> WebView["WebView (terminalHtml)"]
  TerminalPanel --> ListTerms["requireSessionTools().listTerminals()"]
  ListTerms --> CheckTerms{"Terminals Empty?"}
  CheckTerms -->|Yes| CreateTerm["createTerminal() RPC"]
  CheckTerms -->|No| Attach["New TerminalAttachment()"]
  CreateTerm --> Attach
  Attach --> Env["terminalEnvironment() (Max Cols/Rows/Bytes)"]
  Env --> Stream["Stream Terminal Data Buffer"]
  Stream --> Render["WebView receive({ type: 'write', data })"]
```
Sources: `apps/android/src/screens/workspace-files-panel.tsx` [apps/android/src/screens/workspace-files-panel.tsx:24-108](), `apps/android/src/screens/terminal-panel.tsx` [apps/android/src/screens/terminal-panel.tsx:18-98]()

---

## 5. Session Activity Dock and Projections

The session view incorporates a real-time activity dock (`SessionActivityDock`) that renders host projections including background jobs, todo checklists, goal states, and sub-agent hierarchies `[apps/android/src/screens/chat/session-activity.tsx:43-69]()`.

It watches background job rosters via remote event streams (`watchJobs`) provided by session tools, maintaining reactive state for running background processes `[apps/android/src/screens/chat/session-activity.tsx:71-98]()`.

```mermaid
title "Session Activity Dock Projections"
graph TD
  SessionActivityDock --> Projections["session.projections.values"]
  Projections --> Todos["todosFrom() -> TaskProgressChecklist"]
  Projections --> Goal["goal projection -> Disclosure View"]
  SessionActivityDock --> WatchJobs["requireSessionTools().watchJobs()"]
  WatchJobs --> Stream["RemoteGatewayStream Frame Iterator"]
  Stream --> Jobs["jobsFrom() -> BackgroundJobsCard"]
```
Sources: `apps/android/src/screens/chat/session-activity.tsx` [apps/android/src/screens/chat/session-activity.tsx:43-139]()

---

## Sources
- `docs/design/DESIGN.md` [docs/design/DESIGN.md:1-154]()
- `apps/android/src/screens/host-sessions-drawer.tsx` [apps/android/src/screens/host-sessions-drawer.tsx:1-187]()
- `apps/android/src/screens/remote-hosts-screen.tsx` [apps/android/src/screens/remote-hosts-screen.tsx:1-157]()
- `apps/android/src/screens/host-switcher-sheet.tsx` [apps/android/src/screens/host-switcher-sheet.tsx:1-127]()
- `apps/android/src/screens/workspace-files-panel.tsx` [apps/android/src/screens/workspace-files-panel.tsx:1-108]()
- `apps/android/src/screens/terminal-panel.tsx` [apps/android/src/screens/terminal-panel.tsx:1-98]()
- `apps/android/src/screens/chat/session-activity.tsx` [apps/android/src/screens/chat/session-activity.tsx:43-139]()

---

# Page: Android Services and Connectivity

# Android Services and Connectivity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/android/src/lib/auto-connect.ts](apps/android/src/lib/auto-connect.ts)
- [apps/android/src/lib/backend-groups.ts](apps/android/src/lib/backend-groups.ts)
- [apps/android/src/lib/errors.ts](apps/android/src/lib/errors.ts)
- [apps/android/src/lib/network-route.ts](apps/android/src/lib/network-route.ts)
- [apps/android/src/services/api.ts](apps/android/src/services/api.ts)
- [apps/android/src/services/browse-memory.ts](apps/android/src/services/browse-memory.ts)
- [apps/android/src/services/connection-recovery.ts](apps/android/src/services/connection-recovery.ts)
- [apps/android/src/services/connection.ts](apps/android/src/services/connection.ts)
- [apps/android/src/services/image-preview-metadata.ts](apps/android/src/services/image-preview-metadata.ts)
- [apps/android/src/services/remote-runtime.ts](apps/android/src/services/remote-runtime.ts)
- [apps/android/src/services/session-tools.ts](apps/android/src/services/session-tools.ts)
- [apps/android/src/services/workspace-file-preview.ts](apps/android/src/services/workspace-file-preview.ts)
- [apps/android/src/state/prompt-actions.ts](apps/android/src/state/prompt-actions.ts)
- [apps/android/src/state/session-event-actions.ts](apps/android/src/state/session-event-actions.ts)
- [apps/android/src/state/session-runtime.ts](apps/android/src/state/session-runtime.ts)
- [apps/android/tests/api.test.ts](apps/android/tests/api.test.ts)
- [apps/android/tests/auto-connect.test.ts](apps/android/tests/auto-connect.test.ts)
- [apps/android/tests/browse-memory.test.ts](apps/android/tests/browse-memory.test.ts)
- [apps/android/tests/connection-recovery.test.ts](apps/android/tests/connection-recovery.test.ts)
- [apps/android/tests/connection.test.ts](apps/android/tests/connection.test.ts)
- [apps/android/tests/fast-browse.test.ts](apps/android/tests/fast-browse.test.ts)
- [apps/android/tests/network-route.test.ts](apps/android/tests/network-route.test.ts)
- [apps/android/tests/session-auth.test.ts](apps/android/tests/session-auth.test.ts)
- [apps/android/tests/session-tools.test.ts](apps/android/tests/session-tools.test.ts)
- [apps/android/tests/workspace-file-preview.test.ts](apps/android/tests/workspace-file-preview.test.ts)

</details>



## Purpose and Scope
This page details the implementation of connectivity, services, API clients, and persistence layers within the Android mobile client (`apps/android`). It covers the core connection lifecycle managed by `AndroidRemoteConnection` [apps/android/src/services/connection.ts:25-148](), lifecycle orchestration via `AndroidRemoteRuntime` [apps/android/src/services/remote-runtime.ts:7-121](), HTTP signaling through `RemoteServerApi` [apps/android/src/services/api.ts:68-183](), workspace tool gateways via `HarnessSessionTools` [apps/android/src/services/session-tools.ts:107-144](), encrypted local browse caching (`useBrowseMemory`) [apps/android/src/services/browse-memory.ts:21-21](), and error resilience (`friendlyError`, `isRecoverableTransportError`) [apps/android/src/lib/errors.ts:37-77]().

Sources:
- [apps/android/src/services/connection.ts:1-449]()
- [apps/android/src/services/remote-runtime.ts:1-121]()
- [apps/android/src/services/api.ts:1-465]()
- [apps/android/src/services/session-tools.ts:1-287]()
- [apps/android/src/services/browse-memory.ts:1-131]()
- [apps/android/src/lib/errors.ts:1-77]()

---

## 1. Connection Architecture and `AndroidRemoteConnection`

The `AndroidRemoteConnection` class [apps/android/src/services/connection.ts:25-148]() establishes and maintains an authenticated, encrypted data tunnel to a remote Host device. It encapsulates `AdaptiveTransport` [apps/android/src/services/connection.ts:69-112]() and wraps raw transport streams with `RemoteClientCore` [apps/android/src/services/connection.ts:118-121]() and `SecureTransport` [apps/android/src/services/connection.ts:119-119]().

```mermaid
title "Android Connection and Transport Architecture"
graph TD
    subcode["Code Entity Space"]
    ARC[AndroidRemoteConnection] --> AT[AdaptiveTransport]
    ARC --> RCC[RemoteClientCore]
    RCC --> ST[SecureTransport]
    AT --> WSS["websocketUrl()"]
    
    subnl["Natural Language Space"]
    ClientApp -->|Connects To Host| ARC
    AT -->|Fallback Chain| NetworkRoute["LAN -> P2P -> TURN -> Relay"]
    RCC -->|Encrypted RPC| RemoteHost["Remote Host Plugin"]

    style ARC fill:#fff,stroke:#333,stroke-width:1px
    style AT fill:#fff,stroke:#333,stroke-width:1px
    style RCC fill:#fff,stroke:#333,stroke-width:1px
    style ST fill:#fff,stroke:#333,stroke-width:1px
```

Sources:
- [apps/android/src/services/connection.ts:25-148]()

---

## 2. Remote Runtime Lifecycle Management

`AndroidRemoteRuntime` [apps/android/src/services/remote-runtime.ts:7-121]() manages the connection independent of React UI lifecycles. It coordinates foreground Android service notifications (`connecting`, `connected`, `reconnecting`) via generation counters to discard superseded connection attempts [apps/android/src/services/remote-runtime.ts:16-57]().

```mermaid
title "Runtime Lifecycle State Machine"
graph TD
    subcode["Code Entity Space"]
    ARR[AndroidRemoteRuntime] --> ARC2[AndroidRemoteConnection]
    ARR --> FS[foregroundService]
    
    subflow["Data Flow"]
    Start[prepareConnection] -->|Generation Increment| GenCheck[Verify Generation Match]
    GenCheck -->|Start Foreground| Connect[connect Method]
    Connect -->|Success| ConnectedState[Status: connected]
    Connect -->|Failure / Close| RecoverCheck{Retryable Error?}
    RecoverCheck -->|Yes| ReconnectingState[Status: reconnecting]
    RecoverCheck -->|No| StopService[Stop Foreground Service]

    style ARR fill:#fff,stroke:#333,stroke-width:1px
    style FS fill:#fff,stroke:#333,stroke-width:1px
```

Sources:
- [apps/android/src/services/remote-runtime.ts:7-121]()

---

## 3. Server API Client (`RemoteServerApi`)

`RemoteServerApi` [apps/android/src/services/api.ts:68-183]() handles communication with the remote server infrastructure over HTTP. Key responsibilities include health checks, OAuth status discovery [apps/android/src/services/api.ts:80-92](), QR sign-in sessions [apps/android/src/services/api.ts:155-180](), device registration [apps/android/tests/api.test.ts:66-87](), and account authentication [apps/android/tests/api.test.ts:89-105]().

```mermaid
title "Server API Gateway Integration"
graph TD
    subcode["Code Entity Space"]
    RSA[RemoteServerApi] --> Req["request() method"]
    RSA --> Reg["registerDevice()"]
    RSA --> OAuth["oauthProviders()"]

    subflow["Natural Language Space"]
    ClientApp -->|HTTP Fetch| RSA
    RSA -->|Base URL Normalization| Srv[Remote Server Endpoints]

    style RSA fill:#fff,stroke:#333,stroke-width:1px
```

Sources:
- [apps/android/src/services/api.ts:68-183]()
- [apps/android/tests/api.test.ts:66-105]()

---

## 4. Session Tools and Gateway Abstractions

`HarnessSessionTools` [apps/android/src/services/session-tools.ts:107-144]() implements the `SessionTools` [apps/android/src/services/session-tools.ts:84-105]() interface, routing calls over `RemoteTypertGateway` [apps/android/src/services/session-tools.ts:108-108](). It provides access to workspace file inspection, process management (`watchJobs`, `killJob`) [apps/android/src/services/session-tools.ts:110-124](), permission catalogs [apps/android/src/services/session-tools.ts:126-132](), and skill listings [apps/android/src/services/session-tools.ts:134-144]().

```mermaid
title "Session Tools and Typert Gateway Routing"
graph TD
    subcode["Code Entity Space"]
    HST[HarnessSessionTools] --> RTG[RemoteTypertGateway]
    RTG --> RC[RemoteClientCore RPC]
    
    subflow["Operation Mapping"]
    HST -->|job/list| WatchJobs[Watch Background Jobs]
    HST -->|job/kill| KillJob[Terminate Background Job]
    HST -->|permissionPresets/catalog| Perms[Fetch Permission Options]
    HST -->|workspaceFiles/list| Files[List Workspace Entries]

    style HST fill:#fff,stroke:#333,stroke-width:1px
    style RTG fill:#fff,stroke:#333,stroke-width:1px
```

Sources:
- [apps/android/src/services/session-tools.ts:84-144]()

---

## 5. Persistence and Browse Memory

The browse memory module (`useBrowseMemory`) [apps/android/src/services/browse-memory.ts:21-21]() provides a Zustand-based state store backed by an encrypted file (`remote-browse.enc`) [apps/android/src/services/browse-memory.ts:30-30]() via `expo-file-system/legacy` [apps/android/src/services/browse-memory.ts:3-3]() and `expo-secure-store` [apps/android/src/services/browse-memory.ts:85-85](). Frames are encrypted using `encryptFrame` and `decryptFrame` from `@dsh-remote/crypto` [apps/android/src/services/browse-memory.ts:4-4]().

```mermaid
title "Browse Memory Encryption and Persistence Pipeline"
graph TD
    subcode["Code Entity Space"]
    UBM[useBrowseMemory Store] --> Flush[flushBrowseMemory]
    Flush --> Enc[encryptFrame / decryptFrame]
    Flush --> FS["expo-file-system/legacy"]
    Hydrate[hydrateBrowseMemory] --> SS["expo-secure-store"]

    subflow["Natural Language Space"]
    StateUpdate[App State Change] -->|Scheduled Debounce 600ms| Flush
    Flush -->|Write Encrypted Blob| DiskStorage["remote-browse.enc"]

    style UBM fill:#fff,stroke:#333,stroke-width:1px
    style Flush fill:#fff,stroke:#333,stroke-width:1px
```

Sources:
- [apps/android/src/services/browse-memory.ts:21-104]()

---

## 6. Error Handling, Recovery, and Auto-Connect

Error handling utilities in `apps/android/src/lib/errors.ts` [apps/android/src/lib/errors.ts:1-77]() normalize exceptions across API requests, network failures, and RPC timeouts. `friendlyError` [apps/android/src/lib/errors.ts:37-52]() translates error codes (such as session ownership conflicts or authentication invalidation) into localized user messages. `isRecoverableTransportError` [apps/android/src/lib/errors.ts:73-77]() detects transient transport closure states allowing automatic carrier recovery.

Sources:
- [apps/android/src/lib/errors.ts:1-77]()

---

# Page: Native Modules, Theming and Localization

# Native Modules, Theming and Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/android/AGENTS.md](apps/android/AGENTS.md)
- [apps/android/assets/android-icon-foreground-adaptive.png](apps/android/assets/android-icon-foreground-adaptive.png)
- [apps/android/assets/icon.png](apps/android/assets/icon.png)
- [apps/android/plugins/remote-foreground-service/RemoteForegroundService.kt](apps/android/plugins/remote-foreground-service/RemoteForegroundService.kt)
- [apps/android/plugins/remote-foreground-service/RemoteForegroundServiceModule.kt](apps/android/plugins/remote-foreground-service/RemoteForegroundServiceModule.kt)
- [apps/android/plugins/remote-foreground-service/res/layout/notification_live_task.xml](apps/android/plugins/remote-foreground-service/res/layout/notification_live_task.xml)
- [apps/android/plugins/remote-foreground-service/res/layout/notification_live_task_collapsed.xml](apps/android/plugins/remote-foreground-service/res/layout/notification_live_task_collapsed.xml)
- [apps/android/plugins/with-remote-foreground-service.js](apps/android/plugins/with-remote-foreground-service.js)
- [apps/android/src/screens/chat/action-menu.tsx](apps/android/src/screens/chat/action-menu.tsx)
- [apps/android/src/screens/chat/use-chat-attachments.ts](apps/android/src/screens/chat/use-chat-attachments.ts)
- [apps/android/src/screens/chat/use-chat-back-handler.ts](apps/android/src/screens/chat/use-chat-back-handler.ts)
- [apps/android/src/screens/chat/use-chat-mentions.ts](apps/android/src/screens/chat/use-chat-mentions.ts)
- [apps/android/src/services/browse-tracking.ts](apps/android/src/services/browse-tracking.ts)
- [apps/android/src/services/foreground-service.ts](apps/android/src/services/foreground-service.ts)
- [apps/android/src/ui/code-block.tsx](apps/android/src/ui/code-block.tsx)
- [apps/android/src/ui/file-glyph.ts](apps/android/src/ui/file-glyph.ts)
- [apps/android/src/ui/link-helpers.ts](apps/android/src/ui/link-helpers.ts)
- [apps/android/src/ui/markdown-helpers.ts](apps/android/src/ui/markdown-helpers.ts)
- [apps/android/src/ui/markdown.tsx](apps/android/src/ui/markdown.tsx)
- [apps/android/src/ui/theme-context.tsx](apps/android/src/ui/theme-context.tsx)
- [apps/android/src/ui/theme.ts](apps/android/src/ui/theme.ts)
- [apps/android/src/ui/use-themed-styles.ts](apps/android/src/ui/use-themed-styles.ts)
- [apps/android/tests/chat-session-links.test.ts](apps/android/tests/chat-session-links.test.ts)
- [apps/android/tests/chat-session-typography-and-rich-components.test.ts](apps/android/tests/chat-session-typography-and-rich-components.test.ts)
- [apps/android/tests/live-task-notification.test.ts](apps/android/tests/live-task-notification.test.ts)
- [apps/android/tests/markdown-links.test.ts](apps/android/tests/markdown-links.test.ts)
- [icon.png](icon.png)
- [packages/plugin/icon.png](packages/plugin/icon.png)

</details>



This page covers the technical implementation of the Android native integration, including the Expo config plugin `with-remote-foreground-service`, the Kotlin `RemoteForegroundService` and live-task notification pipelines, the dynamic theme system, custom Markdown/code rendering engines, file link resolution utilities, and localization catalogs.

---

## 1. Expo Config Plugin and Native Android Foreground Service

The Android client maintains a persistent background connection and continuous task execution state via an Expo config plugin (`with-remote-foreground-service.js`) and a native Kotlin foreground service (`RemoteForegroundService.kt`).

The config plugin automatically patches the Android manifest during prebuilds. It injects required permissions (`FOREGROUND_SERVICE`, `FOREGROUND_SERVICE_REMOTE_MESSAGING`, `POST_NOTIFICATIONS`, `WAKE_LOCK`, `ACCESS_WIFI_STATE`, `REQUEST_IGNORE_BATTERY_OPTIMIZATIONS`), registers `.RemoteForegroundService` with `foregroundServiceType="remoteMessaging"`, and adds an activity alias for text selection toolbar integration (`.AskAgentProcessTextActivity`) [apps/android/plugins/with-remote-foreground-service.js:98-152]().

The Kotlin service `RemoteForegroundService` manages partial wake locks and high-performance Wi-Fi locks to ensure reliable background message delivery and timer execution. It boots a React Native Headless JS task (`DshRemoteConnection`) to keep the background WebSocket and WebRTC channels alive [apps/android/plugins/remote-foreground-service/RemoteForegroundService.kt:50-128]().

```mermaid
graph TD
    ConfigPlugin["withRemoteForegroundService()"] -->|Injects Manifest| AndroidManifest["AndroidManifest.xml"]
    AndroidManifest -->|Starts| FGS["RemoteForegroundService.kt"]
    FGS -->|Acquires| WakeLock["PowerManager.WakeLock"]
    FGS -->|Acquires| WifiLock["WifiManager.WifiLock"]
    FGS -->|Starts Task| HeadlessTask["DshRemoteConnection HeadlessJS Task"]
```
*Diagram: Foreground service bootstrap sequence connecting natural language configuration to native Android runtime classes.*

Sources: `apps/android/plugins/with-remote-foreground-service.js`, `apps/android/plugins/remote-foreground-service/RemoteForegroundService.kt`

---

## 2. Native Module Bridge and Live-Task Notifications

To allow JavaScript code in React Native to interact with the foreground service, the native module `RemoteForegroundServiceModule.kt` exposes a React Native bridge named `DshRemoteForegroundService` [apps/android/plugins/remote-foreground-service/RemoteForegroundServiceModule.kt:14-17]().

The TypeScript wrapper `foreground-service.ts` provides a safe platform-guarded interface for starting/stopping the service, updating connection status, and pushing live task notifications [apps/android/src/services/foreground-service.ts:30-110]().

Active agent sessions are tracked via `browse-tracking.ts`, which evaluates running sessions or tasks awaiting user input (`isWaitingInput`), maps backend types to single-letter notification badges via `backendBadge()`, and pushes updates via `updateLiveTask()` [apps/android/src/services/browse-tracking.ts:8-129]().

```mermaid
graph TD
    Store["useAppStore() State"] -->|Evaluates Sessions| Evaluator["pickActiveLiveTask()"]
    Evaluator -->|Task Data| Tracker["startBrowseTracking()"]
    Tracker -->|Calls| TSBridge["foregroundService.updateLiveTask()"]
    TSBridge -->|Native Module| NativeMod["DshRemoteForegroundServiceModule.kt"]
    NativeMod -->|Foreground Push| KotlinFGS["RemoteForegroundService.kt"]
```
*Diagram: Live-task tracking bridge from store state down to Android notification cards.*

Sources: `apps/android/plugins/remote-foreground-service/RemoteForegroundServiceModule.kt`, `apps/android/src/services/foreground-service.ts`, `apps/android/src/services/browse-tracking.ts`

---

## 3. Theming System and Typography Density

The mobile application implements a flexible theme system supporting light, dark, and system color schemes with customizable typography densities [apps/android/src/ui/theme.ts:1-13]().

`theme.ts` defines the complete `ThemeColors` palette contract covering canvas backgrounds, opaque cards, borders, semantic status colors (success, warning, danger), and scrims [apps/android/src/ui/theme.ts:23-63](). The DeepSeek-inspired palette uses neutral deep-ink tones (`#0F0F0F` / `#F2F4F7`), soft canvas backgrounds (`#F8F8F8` / `#0B0D11`), and vibrant blue accents (`#4D6BFE` / `#6F89FF`) [apps/android/src/ui/theme.ts:65-133]().

Typography is split into `standardType` and `compactType` scale configurations, providing granular control over font sizes, line heights, and letter spacing across density modes [apps/android/src/ui/theme.ts:179-205]().

Sources: `apps/android/src/ui/theme.ts`

---

## 4. Markdown Parsing, Code Rendering and File Link Resolvers

Remote messages are processed securely without raw HTML execution or remote image leaks. `NativeMarkdown` renders parsed Markdown blocks incrementally using `markdown-it` combined with memoization [apps/android/src/ui/markdown.tsx:53-79]().

Block-level parsing avoids full re-renders on streaming text appends by caching closed blocks and parsing only the message tail [apps/android/src/ui/markdown.tsx:170-172](). In addition, `extractReferencedFiles()` walks the AST to aggregate referenced files into a interactive card group [apps/android/src/ui/markdown.tsx:80-110]().

File link handling, workspace target validation, and category classification are handled by `file-glyph.ts`:
- `parseDshFileLink()`: Unwraps angle brackets, parses line number anchors (`#L24`), and enforces strict security constraints against absolute POSIX/UNC paths or path traversal (`..`) [apps/android/src/ui/file-glyph.ts:42-105]().
- `parseWorkspaceTarget()`: Validates relative workspace paths and rejects drive letters [apps/android/src/ui/file-glyph.ts:130-159]().
- `classifyDshFileType()`: Categorizes files into image, code, markdown, excel, pdf, and other types [apps/android/src/ui/file-glyph.ts:181-195]().

```mermaid
graph TD
    RawText["Raw Markdown Stream"] -->|Parsed By| Parser["createMarkdownParser()"]
    Parser -->|AST Nodes| BlockCache["parseBlocks() Cache"]
    BlockCache -->|Renders| NativeMD["NativeMarkdown Memo"]
    NativeMD -->|Extracts Hrefs| FileLink["parseDshFileLink()"]
    FileLink -->|Valid Path & Line| Target["Workspace / File Viewer"]
```
*Diagram: Markdown rendering and file link resolution pipeline.*

Sources: `apps/android/src/ui/markdown.tsx`, `apps/android/src/ui/file-glyph.ts`

---

## 5. Localization Catalogs and Assets

The Android application embeds localized string catalogs directly within the Expo config plugin (`with-remote-foreground-service.js`) and runtime locale files. 

The config plugin provisions Android resource directories (`values`, `values-zh`, `values-zh-rCN`, `values-zh-rTW`, `values-zh-rHK`, `values-ja`, `values-es`, `values-fr`, `values-de`) with native string resources for foreground notifications, live task statuses, and text selection action sheet items (`ask_agent_process_text`, `live_task_time_just_now`, `live_task_status_running`) [apps/android/plugins/with-remote-foreground-service.js:14-96]().

Sources: `apps/android/plugins/with-remote-foreground-service.js`

---

# Page: Other Clients and Relay Server

# Other Clients and Relay Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/server/src/server.ts](apps/server/src/server.ts)
- [apps/server/src/store.ts](apps/server/src/store.ts)
- [apps/server/web/index.html](apps/server/web/index.html)
- [apps/server/web/src/DevicesPage.tsx](apps/server/web/src/DevicesPage.tsx)
- [apps/server/web/src/SiteFooter.tsx](apps/server/web/src/SiteFooter.tsx)
- [apps/server/web/src/main.tsx](apps/server/web/src/main.tsx)
- [apps/vscode/src/extension.ts](apps/vscode/src/extension.ts)
- [apps/vscode/src/remote.ts](apps/vscode/src/remote.ts)
- [apps/vscode/tests/controller.test.ts](apps/vscode/tests/controller.test.ts)
- [apps/vscode/tests/remote.test.ts](apps/vscode/tests/remote.test.ts)
- [apps/vscode/tests/server-api.test.ts](apps/vscode/tests/server-api.test.ts)
- [apps/vscode/tests/sign-out.test.ts](apps/vscode/tests/sign-out.test.ts)

</details>



This page provides an overview of the secondary client applications and the self-hosted infrastructure components in the `ds-harness-remote` ecosystem. This includes the VS Code extension (`apps/vscode`), the browser extension (`apps/browser`), and the self-hosted relay and signaling server (`apps/server`). These components allow users to securely interact with remote DeepSeek Harness workspaces from IDE environments and web browsers, backed by an orchestrating signaling and relay gateway.

For deep technical details, see the child pages:
- [VS Code Extension](#8.1)
- [Browser Extension](#8.2)
- [Relay/Signaling Server](#8.3)

---

## 8.1 VS Code Extension

The VS Code extension (`apps/vscode`) integrates remote DeepSeek Harness workspaces directly into the Visual Studio Code sidebar and command palette. Upon activation, it initializes an extension context, registers tree data providers for remote hosts, and sets up a webview login panel [apps/vscode/src/extension.ts:16-36]().

Key architectural components include:
- **`Controller`**: Manages the extension's lifecycle, user authentication state (`ServerApi`), active host connections, and command routing [apps/vscode/src/extension.ts:44-72]().
- **`RemoteConnection`**: Coordinates secure end-to-end transport sessions with remote hosts using `AdaptiveTransport` and `RemoteClientCore` [apps/vscode/src/remote.ts:22-52](). It uses `werift`-backed WebRTC factories via `loadNodeRtcFactory` when direct or TURN connectivity is available, falling back to relay routing when necessary [apps/vscode/src/remote.ts:36-53]().
- **`ServerApi`**: Handles user login, QR code authentication polling, and device authorization against the relay server [apps/vscode/src/extension.ts:94-117]().

For detailed information on extension activation, remote controllers, server APIs, werift RTC integration, and packaging, see [VS Code Extension](#8.1).

Sources:
- `apps/vscode/src/extension.ts:16-149` [apps/vscode/src/extension.ts:16-149]()
- `apps/vscode/src/remote.ts:22-85` [apps/vscode/src/remote.ts:22-85]()

---

## 8.2 Browser Extension

The browser extension (`apps/browser`) provides lightweight access to remote workspaces directly from web browsers. It packages a background service worker, extension manifest configurations, and a web-based UI client that communicates with the remote server API.

The extension enables users to inspect online devices, check workspace availability, and manage authentication credentials without requiring a dedicated desktop or mobile installation.

For detailed information on the browser extension manifest, background worker logic, UI components, and API client implementation, see [Browser Extension](#8.2).

---

## 8.3 Relay/Signaling Server

The self-hosted relay and signaling server (`apps/server`) acts as the central coordinator for all P2P connection attempts, device registrations, and authentication flows between remote hosts and clients. 

Key architectural components include:
- **`createRemoteServer`**: Initializes the Node.js HTTP server, configures trusted proxy validation, and loads static assets for the web admin UI [apps/server/src/server.ts:154-161]().
- **`Store`**: Manages single-process persistence for registered device descriptors, token hashes, and scrypt-hashed account verifiers [apps/server/src/store.ts:19-31](). It issues short-lived access tokens and refresh tokens [apps/server/src/store.ts:54-63]().
- **Web Admin UI**: Built with React and Ant Design (`apps/server/web/`), providing pages like `DevicesPage` for viewing online host status, renaming devices, and managing authentication state [apps/server/web/src/DevicesPage.tsx:10-70](), [apps/server/web/src/main.tsx:19-67]().

### Diagram: Relay Server and Client Interaction Architecture

```mermaid
graph TD
    subgraph "Clients"
        VSCode["Controller (apps/vscode/src/extension.ts)"]
        Browser["BrowserExt (apps/browser)"]
    end

    subgraph "Relay Server"
        Server["Server (apps/server/src/server.ts)"]
        Store["Store (apps/server/src/store.ts)"]
        Gateway["Gateway (apps/server/src/gateway.ts)"]
    end

    VSCode -->|"ServerApi REST / WebSocket"| Server
    Browser -->|"API Client"| Server
    Server -->|"Reads/Writes Device & Token State"| Store
    Server -->|"Signaling & Relay Transport"| Gateway
```

Sources:
- `apps/server/src/server.ts:1-161` [apps/server/src/server.ts:1-161]()
- `apps/server/src/store.ts:19-96` [apps/server/src/store.ts:19-96]()
- `apps/server/web/src/DevicesPage.tsx:10-72` [apps/server/web/src/DevicesPage.tsx:10-72]()
- `apps/server/web/src/main.tsx:1-68` [apps/server/web/src/main.tsx:1-68]()

For detailed information on gateway routing, ICE/TURN configurations, environment variables, Docker deployment, and the web admin UI, see [Relay/Signaling Server](#8.3).

---

# Page: VS Code Extension

# VS Code Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/browser/manifest.json](apps/browser/manifest.json)
- [apps/browser/package.json](apps/browser/package.json)
- [apps/browser/src/server-api.ts](apps/browser/src/server-api.ts)
- [apps/vscode/README.md](apps/vscode/README.md)
- [apps/vscode/package.json](apps/vscode/package.json)
- [apps/vscode/src/extension.ts](apps/vscode/src/extension.ts)
- [apps/vscode/src/remote.ts](apps/vscode/src/remote.ts)
- [apps/vscode/src/server-api.ts](apps/vscode/src/server-api.ts)
- [apps/vscode/tests/controller.test.ts](apps/vscode/tests/controller.test.ts)
- [apps/vscode/tests/remote.test.ts](apps/vscode/tests/remote.test.ts)
- [apps/vscode/tests/server-api.test.ts](apps/vscode/tests/server-api.test.ts)
- [apps/vscode/tests/sign-out.test.ts](apps/vscode/tests/sign-out.test.ts)

</details>



## Purpose and Scope

The `apps/vscode` package provides the official Visual Studio Code extension (`deepseek-harness-remote-vscode`) for DeepSeek Harness Remote [apps/vscode/package.json:1-3](). It enables developers to securely authenticate via QR code or password, discover online DeepSeek Harness hosts through the server control plane, and establish an end-to-end encrypted (E2EE) Noise IK secure channel over an adaptive transport layer (LAN, P2P, TURN, or Relay) [apps/vscode/README.md:1-24](). This page documents extension activation, the `Controller` and `RemoteConnection` runtime architecture, server API integration, WebRTC setup via `werift`, and packaging specifications.

Sources: `apps/vscode/package.json:1-3`, `apps/vscode/README.md:1-24`

---

## 1. Extension Activation and Lifecycle

The extension entry point is defined in `src/extension.ts`, exporting standard VS Code extension lifecycle functions: `activate` and `deactivate` [apps/vscode/src/extension.ts:16-38](). 

During `activate`, the global `WebSocket` implementation is monkey-patched using the Node `ws` library if absent from `globalThis` [apps/vscode/src/extension.ts:17](). It initializes the central `Controller` instance, registers UI view providers (`RemoteExplorerProvider` for host trees and `LoginViewProvider` for authentication webviews), and binds all extension commands to VS Code's command palette and context menus [apps/vscode/src/extension.ts:18-34]().

```mermaid
graph TD
    sub0["Natural Language Space"] --- sub1["Code Entity Space"]
    
    sub0_1["Extension Entrypoint"] --> sub1_1["activate(context: vscode.ExtensionContext) in apps/vscode/src/extension.ts:16"]
    sub0_2["Remote Controller State"] --> sub1_2["Controller in apps/vscode/src/extension.ts:44"]
    sub0_3["Host Tree Data Provider"] --> sub1_3["RemoteExplorerProvider in apps/vscode/src/extension.ts:45"]
    sub0_4["Authentication Webview"] --> sub1_4["LoginViewProvider in apps/vscode/src/extension.ts:19"]

    sub1_1 --> sub1_2
    sub1_2 --> sub1_3
    sub1_1 --> sub1_4

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Natural Language to Code Entity Mapping for Extension Activation.*

Sources: `apps/vscode/src/extension.ts:16-38`

---

## 2. Remote Controller and Session Management

The `Controller` class manages local device identity, credentials storage (`SecretStorage`), host lists, active workspace mappings, and connection polling loops [apps/vscode/src/extension.ts:44-72](). 

When a user selects a host and initiates a connection (`Controller.connect`), delegation occurs via `RemoteConnection` (`src/remote.ts`) [apps/vscode/src/remote.ts:22-85](). `RemoteConnection` manages the establishment of `AdaptiveTransport`, wraps it in `SecureTransport`, instantiates `RemoteClientCore`, and probes remote host capabilities to handle fallback between legacy mux streams and the Typert Alpha client [apps/vscode/src/remote.ts:39-78]().

```mermaid
graph TD
    sub0["Natural Language Space"] --- sub1["Code Entity Space"]

    sub0_1["User Selects Host & Connects"] --> sub1_1["Controller.connect(host?: RemoteHost) in apps/vscode/src/extension.ts:28"]
    sub0_2["Remote Connection Manager"] --> sub1_2["RemoteConnection.connect(...) in apps/vscode/src/remote.ts:32"]
    sub0_3["Adaptive Network Layer"] --> sub1_3["AdaptiveTransport in apps/vscode/src/remote.ts:40"]
    sub0_4["E2EE Secure Framing"] --> sub1_4["SecureTransport in apps/vscode/src/remote.ts:51"]
    sub0_5["Core RPC Dispatcher"] --> sub1_5["RemoteClientCore in apps/vscode/src/remote.ts:23"]

    sub1_1 --> sub1_2
    sub1_2 --> sub1_3
    sub1_3 --> sub1_4
    sub1_4 --> sub1_5

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Natural Language to Code Entity Mapping for Connection Orchestration.*

Sources: `apps/vscode/src/extension.ts:28`, `apps/vscode/src/remote.ts:22-85`

---

## 3. Server API and Authentication

Communication with the DS Harness Remote Server is encapsulated within the `ServerApi` class (`src/server-api.ts`) [apps/vscode/src/server-api.ts:10-109](). 

Key operations supported by `ServerApi`:
* `login(email, password)`: Authenticates against `/api/v1/auth/login` [apps/vscode/src/server-api.ts:17-22]().
* `authorizeClient(identity, token, account)`: Registers client device credentials at `/api/v1/devices/register` [apps/vscode/src/server-api.ts:25-31]().
* `startQrLogin()` & `pollQrLogin(qrId)`: Coordinates Zhihu QR code authentication flows [apps/vscode/src/server-api.ts:33-48]().
* `hosts()`: Queries registered devices, resolves presence live states, and filters active hosts [apps/vscode/src/server-api.ts:59-88]().
* `turnCredentials(connectionId)`: Fetches dynamic ICE/TURN server configurations [apps/vscode/src/server-api.ts:103-109]().

Sources: `apps/vscode/src/server-api.ts:10-109`

---

## 4. WebRTC, werift RTC, and Secure Channel

To establish direct peer-to-peer or relayed data channels in Node.js, the extension leverages the `werift` WebRTC library via `loadNodeRtcFactory` [apps/vscode/src/remote.ts:13,36](). 

The WebRTC factory configures ICE candidates, handles SDP exchanges over the WebSocket control channel (`/ws/v1/connect`), and provisions cryptographic channels through `@dsh-remote/crypto` (`NoiseIkSession`) [apps/vscode/src/remote.ts:34-41](). If direct connection attempts fail or are explicitly overridden via configuration (`dshRemote.forceRelay`), the connection gracefully falls back to TURN or relay paths [apps/vscode/src/remote.ts:44-53]().

Sources: `apps/vscode/src/remote.ts:13-53`

---

## 5. Packaging, Dependencies, and Build Script

The extension bundle is built using `esbuild` and packaged using `vsce` [apps/vscode/package.json:164,167]().

### Key Dependencies
* **Monorepo Packages**: `@dsh-remote/client-core`, `@dsh-remote/crypto`, `@dsh-remote/protocol`, and `@dsh-remote/webrtc` [apps/vscode/package.json:170-173]().
* **External Runtimes**: `werift` (v0.26.0) for WebRTC stack in Node.js, `ws` (v8.18.0) for WebSocket client framing, and `markdown-it` for rendering conversation previews [apps/vscode/package.json:174-177]().

Sources: `apps/vscode/package.json:163-192`

---

# Page: Browser Extension

# Browser Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/browser/manifest.json](apps/browser/manifest.json)
- [apps/browser/package.json](apps/browser/package.json)
- [apps/browser/src/background.ts](apps/browser/src/background.ts)
- [apps/browser/src/server-api.ts](apps/browser/src/server-api.ts)
- [apps/browser/src/ui.ts](apps/browser/src/ui.ts)
- [apps/browser/styles.css](apps/browser/styles.css)
- [apps/vscode/README.md](apps/vscode/README.md)
- [apps/vscode/package.json](apps/vscode/package.json)
- [apps/vscode/src/server-api.ts](apps/vscode/src/server-api.ts)

</details>



The browser extension (`@dsh-remote/browser` located in `apps/browser`) serves as a lightweight browser launcher for DeepSeek Harness Remote [apps/browser/package.json:1-29](), [apps/browser/manifest.json:1-22](). It allows users to authorize directly from an active web session, inspect online DeepSeek Harness hosts, and transition into remote web workspaces without requiring full IDE integration for quick machine monitoring.

---

## 1. Extension Manifest Architecture

The browser extension uses Manifest Version 3 (`manifest_version: 3`) [apps/browser/manifest.json:1-22](). It defines a localized extension framework (`default_locale: "en"`) with an extension action popup (`popup.html`) and an isolated background service worker (`dist/background.js`) [apps/browser/manifest.json:1-22]().

The required security permissions include:
- `storage`: For persisting device identity (`dshRemote.identity.v1`) and credentials (`dshRemote.credentials.v1`) locally via `chrome.storage.local` [apps/browser/manifest.json:20](), [apps/browser/src/background.ts:14-15]().
- `scripting`: For executing host-bound page automation or integration hooks [apps/browser/manifest.json:20]().
- `host_permissions`: Restricted to the primary remote server origin (`https://dsh.r2049.cn/*`) [apps/browser/manifest.json:21]().

```mermaid
graph TD
    sub5["Manifest V3 (apps/browser/manifest.json)"]
    sub5 -->|Declares| SW["Background Service Worker (dist/background.js)"]
    sub5 -->|Declares| AC["Action Popup (popup.html)"]
    sub5 -->|Requests| PM["Permissions: storage, scripting"]
    sub5 -->|Restricts| HP["Host Permissions: https://dsh.r2049.cn/*"]

    Sources: apps/browser/manifest.json:1-22
```

Sources: `apps/browser/manifest.json:1-22`

---

## 2. Background Worker Service

The core background logic is encapsulated inside the `Background` class (`apps/browser/src/background.ts`), which manages initialization, token persistence, event broadcasting, and command routing from the popup UI [apps/browser/src/background.ts:27-72]().

### State Lifecycle and Command Dispatch
The service worker maintains an `AppState` object containing authorization flags, account handles, host rosters, and notice messages [apps/browser/src/background.ts:28-46](). 

When the extension boots, `Background.start()` loads device keys and credentials from local storage [apps/browser/src/background.ts:35-46](). It processes user commands received via `chrome.runtime.sendMessage` through `Background.command()` [apps/browser/src/background.ts:55-72]():
- `authorizeFromWeb`: Exchanges an active web session token for dedicated browser device credentials via `ServerApi.exchangeBrowserAuthorization()` [apps/browser/src/background.ts:57-58](), [apps/browser/src/server-api.ts:18-36]().
- `signOut`: Revokes device registration on the remote server and purges local storage keys [apps/browser/src/background.ts:60-62](), [apps/browser/src/background.ts:118-135]().
- `refresh`: Checks token expiration thresholds (refreshing if within 30 seconds of expiry) and fetches the latest online `RemoteHost` collection [apps/browser/src/background.ts:63-64](), [apps/browser/src/background.ts:159-176]().
- `openHost`: Triggers connection provisioning or opens the selected host workspace [apps/browser/src/background.ts:66-68](), [apps/browser/src/background.ts:178-184]().

```mermaid
graph TD
    sub6["Background Service Worker (apps/browser/src/background.ts)"]
    sub6 -->|Calls| LS["chrome.storage.local"]
    sub6 -->|Handles| BC["Background.command()"]
    BC -->|authorizeFromweb| EX["runWebAuthorization()"]
    BC -->|signOut| SO["signOut()"]
    BC -->|refresh| RF["runRefresh()"]
    BC -->|openHost| OH["openHost()"]
    EX -->|Uses| API["ServerApi"]

    Sources: apps/browser/src/background.ts:27-184
```

Sources: `apps/browser/src/background.ts:27-184`

---

## 3. Server API Client

The `ServerApi` client (`apps/browser/src/server-api.ts`) communicates with the remote server's REST endpoints [apps/browser/src/server-api.ts:10-100](). It guarantees strict input validation using Zod schemas from `@dsh-remote/protocol` [apps/browser/src/server-api.ts:1-5]().

### Key Methods
- `exchangeBrowserAuthorization(identity: DeviceIdentity)`: Posts a request to `/api/v1/auth/browser-authorizations/exchange` containing device metadata (ID, platform, public identity key, client version) to provision a dedicated device token pair validated by `browserAuthorizationExchangeResponseSchema` [apps/browser/src/server-api.ts:18-36]().
- `refresh(deviceId: string, refreshToken: string, account: string)`: Renews expired access tokens via `/api/v1/auth/refresh` [apps/browser/src/server-api.ts:38-41]().
- `hosts()`: Queries `/api/v1/devices` to fetch device lists, filtering for active hosts (`item.role === 'host'`) [apps/browser/src/server-api.ts:47-50](). For each host, it checks live presence status via `presence(deviceId)` [apps/browser/src/server-api.ts:51-68]().
- `presence(deviceId)`: Queries `/api/v1/devices/{deviceId}/presence` to retrieve authoritative online state and last seen timestamps [apps/browser/src/server-api.ts:71-82]().

```mermaid
graph TD
    sub7["Server API Client (apps/browser/src/server-api.ts)"]
    sub7 -->|POST /api/v1/auth/browser-authorizations/exchange| EXCH["ServerApi.exchangeBrowserAuthorization()"]
    sub7 -->|POST /api/v1/auth/refresh| REF["ServerApi.refresh()"]
    sub7 -->|GET /api/v1/devices| HST["ServerApi.hosts()"]
    sub7 -->|GET /api/v1/devices/{id}/presence| PRS["ServerApi.presence()"]
    EXCH -->|Validates via| SCH["browserAuthorizationExchangeResponseSchema"]

    Sources: apps/browser/src/server-api.ts:10-100
```

Sources: `apps/browser/src/server-api.ts:10-100`

---

## 4. User Interface and View Rendering

The popup UI (`apps/browser/src/ui.ts` and `apps/browser/styles.css`) renders either an authorization view or a device launcher view depending on session state [apps/browser/src/ui.ts:42-48](), [apps/browser/styles.css:1-393]().

### Ui Class Lifecycle
- `Ui.start()`: Attaches a `chrome.runtime.onMessage` listener to catch broadcasted `AppState` updates from the background worker and triggers immediate re-renders [apps/browser/src/ui.ts:27-32](). It also initiates a 15-second polling interval to refresh host status when authorized [apps/browser/src/ui.ts:37-40]().
- `render()`: Inspects `this.state.authorized`. If false, renders `renderAuthorization()`, prompting the user to authorize via web session integration [apps/browser/src/ui.ts:45](), [apps/browser/src/ui.ts:87-99](). If true, renders `renderLauncher()`, displaying online hosts, machine details, hardware platform labels, and status dots styled via `apps/browser/styles.css` [apps/browser/src/ui.ts:45](), [apps/browser/src/ui.ts:50-85](), [apps/browser/styles.css:1-303]().
- Icons are powered by `lucide` icon sets (`ExternalLink`, `Laptop`, `LogOut`, `RefreshCw`, `Server`, `WifiOff`) [apps/browser/src/ui.ts:1-16]().

```mermaid
graph TD
    sub8["User Interface Shell (apps/browser/src/ui.ts)"]
    sub8 -->|Listens to| MSG["chrome.runtime.onMessage"]
    MSG -->|State Update| REN["Ui.render()"]
    REN -->|Authorized: false| R_AUTH["renderAuthorization()"]
    REN -->|Authorized: true| R_LAUNCH["renderLauncher()"]
    R_LAUNCH -->|Renders| HOSTS["Host Rows & Status Indicators"]

    Sources: apps/browser/src/ui.ts:23-124
```

Sources: `apps/browser/src/ui.ts:23-124`, `apps/browser/styles.css:1-303`

---

# Page: Relay/Signaling Server

# Relay/Signaling Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/server/.env.example](apps/server/.env.example)
- [apps/server/Dockerfile](apps/server/Dockerfile)
- [apps/server/README.md](apps/server/README.md)
- [apps/server/README.zh.md](apps/server/README.zh.md)
- [apps/server/compose.yaml](apps/server/compose.yaml)
- [apps/server/src/config.ts](apps/server/src/config.ts)
- [apps/server/src/gateway.ts](apps/server/src/gateway.ts)
- [apps/server/src/ice.ts](apps/server/src/ice.ts)
- [apps/server/src/logger.ts](apps/server/src/logger.ts)
- [apps/server/src/main.ts](apps/server/src/main.ts)
- [apps/server/src/server.ts](apps/server/src/server.ts)
- [apps/server/src/store.ts](apps/server/src/store.ts)
- [apps/server/tests/server.test.ts](apps/server/tests/server.test.ts)
- [apps/server/web/index.html](apps/server/web/index.html)
- [apps/server/web/src/DevicesPage.tsx](apps/server/web/src/DevicesPage.tsx)
- [apps/server/web/src/HomePage.tsx](apps/server/web/src/HomePage.tsx)
- [apps/server/web/src/SiteFooter.tsx](apps/server/web/src/SiteFooter.tsx)
- [apps/server/web/src/main.tsx](apps/server/web/src/main.tsx)
- [docs/server.md](docs/server.md)

</details>



## Purpose and Scope

The `apps/server` package provides a self-hosted coordination, signaling, and relay gateway for `ds-harness-remote`. It handles device registration under a single configured account, WebSocket connection multiplexing, WebRTC signaling (offers, answers, ICE candidates), dynamic short-lived STUN/TURN credential issuance via coturn REST API, and end-to-end encrypted relay forwarding (`transport.relay`) when direct P2P or TURN paths are unavailable. It also serves a static administration and device status web interface.

Sources: `apps/server/README.md [1-10]`, `docs/server.md [1-15]()`

---

## Gateway and WebSocket Multiplexing

The WebSocket gateway is managed by the `Gateway` class located in `apps/server/src/gateway.ts`. It listens for WebSocket upgrade requests at the exact route `/ws/v1/connect`, validates connection headers, origins, and enforces connection concurrency ceilings.

### Connection Lifecycle and States

Connections transition through distinct states to prevent unauthenticated frames from interacting with the persistence store or replacing active sessions prematurely.

```mermaid
graph TD
    sub5["WebSocket Upgrade [/ws/v1/connect]"] -->|"gateway.ts:accept()"| nodeAwait["awaiting_hello"]
    nodeAwait -->|"hello control frame"| nodeAuth["authenticated"]
    nodeAwait -->|"hello timeout / error"| nodeClosing["closing"]
    nodeAuth -->|"heartbeat timeout / replacement"| nodeClosing
    nodeClosing --> nodeClosed["closed"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: Gateway WebSocket connection state machine linking conceptual stages to methods in `apps/server/src/gateway.ts`.*

Sources: `apps/server/src/gateway.ts [30-36]`, `apps/server/src/gateway.ts [127-150]()`

### Key Gateway Functions and Classes

| Class / Function | File Path | Role |
| --- | --- | --- |
| `Gateway` | `apps/server/src/gateway.ts [101-533]()` | Manages active WebSocket `peers`, logical `links`, WebRTC signaling, and heartbeat timers. |
| `Gateway.accept()` | `apps/server/src/gateway.ts [150-250]()` | Validates incoming WebSocket upgrade and attaches message handlers. |
| `clientAddress()` | `apps/server/src/server.ts [146-153]()` | Resolves rate-limiting peer address, honoring `X-Forwarded-For` exclusively for trusted proxies. |
| `normalizeTrustedProxyIps()` | `apps/server/src/server.ts [118-128]()` | Parses and validates the configured `DSH_SERVER_TRUSTED_PROXY_IPS` list at startup. |

Sources: `apps/server/src/gateway.ts [101-160]`, `apps/server/src/server.ts [118-153]()`

---

## State, Store and Persistence

Device registration, access tokens, refresh tokens, and device metadata are managed by the `Store` class. The server persists all application state to a local JSON file specified by the configuration.

```mermaid
graph LR
    subgraph StoreLayer["apps/server/src/store.ts"]
        Store["Store Class"] --> Read["readState()"]
        Store --> Write["writeState()"]
        Store --> Invalidate["onInvalidate callback"]
    end

    subgraph ServerLayer["apps/server/src/server.ts"]
        CreateServer["createRemoteServer()"] --> Store
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: Persistence architecture associating `Store` methods with `server.ts` initialization.*

Sources: `apps/server/src/store.ts [1-100]()`, `apps/server/src/server.ts [154-161]()`

---

## ICE/TURN Configuration and Credential Signing

WebRTC connectivity fallback relies on STUN and TURN configurations parsed by `apps/server/src/ice.ts`. When TURN is enabled using a shared secret (`DSH_SERVER_TURN_SECRET`), the server dynamically computes short-lived credentials via the coturn REST API specification.

```mermaid
graph TD
    subgraph IceModule["apps/server/src/ice.ts"]
        Parse["parseIceConfig()"] --> Build["buildIceServers()"]
        Build --> CheckSecret{"turnSecret present?"}
        CheckSecret -->|"Yes"| Sign["HMAC-SHA1 Signature<br/>username = expiry:deviceId"]
        CheckSecret -->|"No"| Static["Use Static turnUsername/Password"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 3: ICE server generation and coturn REST API signature flow in `apps/server/src/ice.ts`.*

### ICE Configuration Parameters

| Parameter | Default | Description |
| --- | --- | --- |
| `DSH_SERVER_STUN_URLS` | `""` | Comma-separated list of STUN URLs. |
| `DSH_SERVER_TURN_URLS` | `""` | Comma-separated list of TURN URLs. |
| `DSH_SERVER_TURN_SECRET` | `""` | Coturn REST API shared secret. |
| `DSH_SERVER_TURN_TTL_SECONDS` | `300` | Expiration window in seconds (60–3600). |

Sources: `apps/server/src/ice.ts [57-108]`, `apps/server/.env.example [38-57]()`

---

## Environment Variables and Configuration Bounds

All timing and network constraints are validated and normalized to prevent invalid bounds or misconfigurations.

```typescript
export function parseHelloTimeout(val: string | undefined): number {
  return normalizeHelloTimeoutMs(val)
}

export function parseHeartbeatInterval(val: string | undefined): number {
  return normalizeHeartbeatIntervalMs(val)
}
```
*Snippet: Timing parsers exported from `apps/server/src/server.ts [45-55]()`.*

### Configuration Reference Table

| Environment Variable | Validation Bounds / Type | Default |
| --- | --- | --- |
| `DSH_SERVER_ACCOUNT` | Required string (email format recommended) | N/A |
| `DSH_SERVER_PASSWORD` | Required string, minimum 12 characters | N/A |
| `DSH_SERVER_PUBLIC_URL` | Valid HTTP(S) origin URL | `http://localhost:8080` |
| `DSH_SERVER_HELLO_TIMEOUT_MS` | Integer 1000–60000 | `5000` |
| `DSH_SERVER_HEARTBEAT_INTERVAL_MS` | Integer 5000–120000 | `25000` |
| `DSH_SERVER_HEARTBEAT_DISCONNECT_MS` | Integer >= `HEARTBEAT_INTERVAL_MS * 2`, max 600000 | `75000` |

Sources: `apps/server/src/server.ts [25-72]`, `apps/server/.env.example [1-37]()`

---

## Docker and Compose Deployment

The relay server runs as a containerized single-process Node.js application. The container build packages compiled protocol artifacts and mounts a persistent volume for state storage.

```yaml
services:
  server:
    build:
      context: ../..
      dockerfile: apps/server/Dockerfile
    ports:
      - "${DSH_SERVER_HOST:-127.0.0.1}:${DSH_SERVER_PORT:-8080}:8080"
    volumes:
      - server-data:/data
    restart: unless-stopped
    init: true

volumes:
  server-data:
```
*Snippet: Service definition from `apps/server/compose.yaml [1-31]()`.*

Sources: `apps/server/compose.yaml [1-31]`, `apps/server/README.md [13-47]()`

---

## Web Admin and Device Status UI

The server hosts a React-based single-page application built into `dist/public/`. It provides landing pages, login flows, and authenticated device status monitoring.

```typescript
export function DevicesPage({ account, onSignedOut }: { account: string; onSignedOut: () => void }) {
  const [result, setResult] = useState<DeviceList>()
  const [loading, setLoading] = useState(true)
  ...
}
```
*Snippet: Device management dashboard component from `apps/server/web/src/DevicesPage.tsx [10-24]()`.*

Sources: `apps/server/web/src/HomePage.tsx [1-26]`, `apps/server/web/src/DevicesPage.tsx [1-72]()`

---

# Page: Build, Test and Release

# Build, Test and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



## Purpose and Scope
This page provides an overview of the CI/CD pipelines, verification scripts, and testing strategies implemented in `ds-harness-remote`. The repository utilizes GitHub Actions for continuous integration, automated plugin bundling checks, container image builds, and release workflows. 

For deep technical details, see the child pages:
- [CI/CD Pipelines and Release Process](#9.1)
- [Build and Verification Scripts](#9.2)
- [Testing Strategy](#9.3)

---

## CI/CD Pipelines and Overview
Continuous integration and release workflows are defined under `.github/workflows/`. The main CI workflow ([.github/workflows/ci.yml:1-306]()) manages dependency caching via `pnpm`, workspace builds, static type checks (`pnpm -r check`), and test suites (`pnpm -r test`). The release pipeline ([.github/workflows/release.yml:1-263]()) enforces version synchronization across the monorepo packages before publishing artifacts to npm, GitHub Packages, and GitHub Releases.

```mermaid
graph TD
    A[Push / PR] --> B[ci.yml: changes & quality]
    B --> C[pnpm install --frozen-lockfile]
    C --> D[pnpm --filter './packages/**' -r build]
    D --> E[Verify Plugin Bundles & scripts]
    E --> F[pnpm -r test]
    
    G[Tag v* Push] --> H[release.yml: Validate version tag]
    H --> I[Build Workspace & Package Assets]
    I --> J[Publish to npm & GitHub Packages]
    I --> K[Attach Android APK & Browser Extension]

    style A fill:none,stroke:#333,stroke-width:2px
    style G fill:none,stroke:#333,stroke-width:2px
```
*Figure 9.1: CI/CD High-Level Pipeline Flow*

Sources:
- `.github/workflows/ci.yml:1-110`
- `.github/workflows/release.yml:1-90`

---

## Build and Verification Scripts
The `scripts/` directory contains automation utilities used locally and within CI pipelines to guarantee bundle integrity and host fallback closures. Key scripts verify packed WebRTC modules, check generated plugin distributions, and handle installation.

```mermaid
graph LR
    A[scripts/] --> B[verify-dsh-plugin.mjs]
    A --> C[verify-packed-webrtc.mjs]
    A --> D[install.sh]
    
    B --> E[Check Plugin Bundle Match]
    C --> D2[Verify Host WebRTC Fallback]

    style A fill:none,stroke:#333,stroke-width:2px
```
*Figure 9.2: Verification Script Components*

For details on script execution, bundle targets, and Android renderer builds, see [Build and Verification Scripts](#9.2).

Sources:
- [.github/workflows/ci.yml:90-109`]()

---

## Testing Strategy
The testing architecture spans multiple packages, employing `Vitest` for unit and integration verification. Test suites cover protocol frame parsing, Noise IK cryptographic exchanges, WebRTC data channel behaviors, and Android state management.

```mermaid
graph TD
    A[pnpm -r test] --> B[packages/protocol/tests]
    A --> C[packages/crypto/tests]
    A --> D[packages/webrtc/tests]
    A --> E[packages/plugin/tests]
    A --> F[apps/android/tests]
    
    style A fill:none,stroke:#333,stroke-width:2px
```
*Figure 9.3: Vitest Workspace Testing Layout*

For details on conformance fixtures, test suites, and mock host smoke tests, see [Testing Strategy](#9.3).

Sources:
- [.github/workflows/ci.yml:94-95`]()
- [.github/workflows/release.yml:76-77`]()

---

# Page: CI/CD Pipelines and Release Process

# CI/CD Pipelines and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release-notes.md](.github/release-notes.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [docs/CHANGELOG.md](docs/CHANGELOG.md)
- [docs/TODO.md](docs/TODO.md)

</details>



This page documents the continuous integration, continuous deployment (CI/CD), and release management infrastructure for `ds-harness-remote`. It covers the structure and execution flow of GitHub Actions workflows (`ci.yml` and `release.yml`), version sync enforcement across monorepo packages, automated bundle verifications, and multi-channel artifact distribution.

Sources: [.github/workflows/ci.yml:1-100](), [.github/workflows/release.yml:1-66]()

---

## 1. Continuous Integration Pipeline (`ci.yml`)

The continuous integration pipeline is defined in `.github/workflows/ci.yml`. It is triggered on pushes to the `main` branch, tags starting with `v`, pull requests, and manual dispatches (`workflow_dispatch`).

The pipeline uses concurrent execution groups to cancel outdated runs on the same branch/PR and is structured into multiple jobs:
- **`changes`**: Detects whether modifications affect Android, crypto, protocol, or core workspace configurations by inspecting modified PR files using the GitHub API [.github/workflows/ci.yml:24-58]().
- **`quality`**: Runs type checking, unit tests, workspace builds, and strict bundle verifications on Ubuntu [.github/workflows/ci.yml:59-109]().
- **`plugin-package`**: Packs workspace packages and builds the browser extension into downloadable artifacts [.github/workflows/ci.yml:110-171]().
- **`server-image`**: Builds and pushes the self-hosted server Docker container to the GitHub Container Registry (`ghcr.io`) on version tags [.github/workflows/ci.yml:172-216]().
- **`android-apk`**: Packages the Expo/React Native Android APK when Android changes are detected or on release tags.

```mermaid
graph TD
    Trigger["Workflow Trigger (Push / PR / Tag)"] --> Changes["Job: changes (Detects Android Changes)"]
    Changes --> Quality["Job: quality (Check, Test, Build)"]
    Quality --> PluginPkg["Job: plugin-package (Pack npm & Browser Ext)"]
    Quality --> ServerImg["Job: server-image (Build Docker Container)"]
    Quality --> AndroidApk["Job: android-apk (Package APK)"]

    subgraph QualitySteps ["Quality Checks"]
        Install["pnpm install --frozen-lockfile"] --> BuildPkg["pnpm --filter ./packages/** -r build"]
        BuildPkg --> GitDiff["Verify committed Plugin bundles"]
        GitDiff --> TypeCheck["pnpm -r check"]
        TypeCheck --> VerifyPlugin["node scripts/verify-dsh-plugin.mjs"]
        VerifyPlugin --> RunTests["pnpm -r test"]
        RunTests --> ProdBuild["NODE_ENV=production pnpm build"]
        ProdBuild --> VerifyPacked["node scripts/verify-packed-webrtc.mjs"]
    end

    Quality --> QualitySteps
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 1: CI Pipeline execution flow from trigger through quality verification and packaging.*

Sources: [.github/workflows/ci.yml:1-221]()

---

## 2. Release Pipeline and Publishing (`release.yml`)

The release process is triggered exclusively when a git tag matching `v*` is pushed. It runs on Ubuntu and orchestrates version validation, strict test suites, production bundling, asset staging, SHA256 checksum generation, and publishing across multiple registries and platforms.

The release workflow consists of:
1. **Version Validation**: Executed via an inline Node.js ESM script that inspects version parity [.github/workflows/release.yml:42-66]().
2. **Build and Quality Gate**: Installs dependencies, runs type checks, executes test suites, and builds production bundles with concurrency serialization (`--workspace-concurrency=1`) to prevent race conditions during TypeScript compilation and bundling [.github/workflows/release.yml:68-88]().
3. **Asset Packaging**: Packs the npm plugin (`packages/plugin`), builds the browser extension zip package (`apps/browser`), and generates SHA-256 checksum digests into `SHA256SUMS.txt` [.github/workflows/release.yml:89-111]().
4. **Publishing**:
   - **npm**: Publishes `packages/plugin` to the public npm registry (`registry.npmjs.org`), tolerating pre-existing versions gracefully [.github/workflows/release.yml:112-128]().
   - **GitHub Packages**: Rewrites package scope and metadata to publish scoped packages (`@owner/ds-harness-remote`) to `npm.pkg.github.com` [.github/workflows/release.yml:129-167]().
   - **GitHub Releases**: Creates a GitHub Release using `softprops/action-gh-release@v2`, uploading bundled tarballs, zip files, checksums, and release notes from `.github/release-notes.md` [.github/workflows/release.yml:168-177]().
   - **Android APK**: Triggers the downstream Android build job to compile and attach the signed release APK [docs/CHANGELOG.md:1-50]().

```mermaid
graph TD
    Tag["Push Git Tag (v*)"] --> Val["Validate Version & Manifests"]
    Val --> Build["Run Tests, Type Checks & Prod Build"]
    Build --> Stage["Stage Release Assets & Compute SHA256"]
    Stage --> PubNpm["Publish to npm registry"]
    Stage --> PubGH["Publish to GitHub Packages"]
    Stage --> PubRel["Create GitHub Release & Upload Artifacts"]
    PubRel --> Android["Build & Attach Android APK"]

    subgraph ValidationLogic ["Version Validation (release.yml)"]
        VRoot["root package.json"] --> Cmp["Compare Versions"]
        VPlugin["packages/plugin/package.json"] --> Cmp
        VAndroidPkg["apps/android/package.json"] --> Cmp
        VAndroidApp["apps/android/app.json"] --> Cmp
        Cmp --> CheckTag["Verify GITHUB_REF_NAME matches v${version}"]
    end

    Val --> ValidationLogic

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Release pipeline data flow and validation sequence.*

Sources: [.github/workflows/release.yml:1-180](), [docs/CHANGELOG.md:1-50]()

---

## 3. Version Sync Enforcement and Validation

To prevent configuration drift across the monorepo's multi-platform clients and host plugins, the release workflow enforces strict version synchronization. 

The validation step [lib/.github/workflows/release.yml:42-66]() reads four separate manifest files:
1. Root configuration: `package.json`
2. Host plugin package: `packages/plugin/package.json`
3. Android React Native package: `apps/android/package.json`
4. Expo app configuration: `apps/android/app.json`

The validator ensures that:
- All versions extracted from `root.version`, `plugin.version`, `androidPackage.version`, and `androidApp.expo?.version` are identical (i.e., `versions.size === 1`) [.github/workflows/release.yml:52-57]().
- The git tag (`GITHUB_REF_NAME`) strictly matches `v${plugin.version}` [.github/workflows/release.yml:53-65]().
- Android `versionCode` and iOS `buildNumber` in `apps/android/app.json` are present and equal [.github/workflows/release.yml:58-62]().

If any discrepancy is detected, the workflow fails immediately before building or publishing any artifacts.

Sources: [.github/workflows/release.yml:42-66]()

---

## 4. Verification Scripts and Quality Gates

In addition to standard Vitest unit test suites (`pnpm -r test`) and TypeScript type checks (`pnpm -r check`), the CI and release pipelines enforce specialized build verifications:

- **`scripts/verify-dsh-plugin.mjs`**: Validates the structure, export signatures, and runtime dependency encapsulation of built plugin bundles (`packages/plugin/dist/index.js` and `client.github.js`) [.github/workflows/ci.yml:90-93]().
- **`scripts/verify-packed-webrtc.mjs`**: Confirms that packed host bundles correctly support WebRTC fallback mechanics and installation closures without missing runtime dependencies (such as `ws`) [.github/workflows/ci.yml:107-108](), [docs/CHANGELOG.md:10-12]().
- **Git Diff Assertions**: Automatically checks `git diff --exit-code` on committed bundles to guarantee that local build artifacts match committed source expectations [.github/workflows/ci.yml:84-86]().

Sources: [.github/workflows/ci.yml:84-109](), [docs/CHANGELOG.md:10-12]()

---

# Page: Build and Verification Scripts

# Build and Verification Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [packages/plugin/scripts/build-bundles.mjs](packages/plugin/scripts/build-bundles.mjs)
- [packages/plugin/src/index.ts](packages/plugin/src/index.ts)
- [packages/plugin/tests/plugin-lifecycle.test.ts](packages/plugin/tests/plugin-lifecycle.test.ts)
- [scripts/install.sh](scripts/install.sh)
- [scripts/verify-dsh-plugin.mjs](scripts/verify-dsh-plugin.mjs)
- [scripts/verify-packed-webrtc-runtime.mjs](scripts/verify-packed-webrtc-runtime.mjs)
- [scripts/verify-packed-webrtc.mjs](scripts/verify-packed-webrtc.mjs)

</details>



## Purpose and Scope

This page documents the build processes, packaging scripts, installation bootstrap routines, and verification test suites for `ds-harness-remote`. These tools ensure that the host runtime, client bundles, and WebRTC transport layers are correctly compiled, packaged, cross-referenced across monorepo manifests, and validated under both native and fallback conditions.

Sources:
- `scripts/install.sh:1-120`
- `packages/plugin/scripts/build-bundles.mjs:1-76`
- `scripts/verify-dsh-plugin.mjs:1-125`
- `scripts/verify-packed-webrtc.mjs:1-87`

---

## 1. Installation and Bootstrap Script (`install.sh`)

The `scripts/install.sh` script automates the installation of the remote host plugin on Linux and macOS environments. It handles private runtime bootstrapping, environment verification, command resolution, and Cordis profile configuration.

### Key Implementation Details
- **Token Handling**: Cleans and secures the registration token via `DSH_REMOTE_REGISTRATION_TOKEN` or command-line flags (`--token`), scrubbing it from subprocess environments [scripts/install.sh:5-23]().
- **Platform & Privilege Checks**: Restricts installation to `Linux` and `Darwin`. Enforces `root` execution on Linux when systemd services or private runtimes are initialized [scripts/install.sh:24-28]().
- **Private Node.js Bootstrap**: On Linux environments lacking an existing `dsh` command, the script downloads a private Node.js 24.9.0 release, verifies its SHA-256 checksum (`d57d6c2...` for x64, `dab232a...` for arm64), and installs `@deepseek-ai/dsh` and `pnpm` under `DSH_INSTALL_ROOT` [scripts/install.sh:61-78]().
- **Command Resolution**: Resolves the `dsh` binary path from Desktop application resources, system paths, or the private installation wrapper, establishing absolute execution roots for systemd service files [scripts/install.sh:43-88]().

Sources:
- `scripts/install.sh:1-120`

---

## 2. Plugin Bundle Build Pipeline (`build-bundles.mjs`)

The plugin packaging process is orchestrated via `packages/plugin/scripts/build-bundles.mjs` using `esbuild`. It builds both the Node.js-targeted Host plugin runtime bundle and the browser-targeted client UI bundles.

### Build Configuration & Transformation
- **Host Bundle (`dist/index.js`)**: Compiles `src/index.ts` into a platform-node, ESM-formatted bundle. It marks `@deepseek-ai/dsh-client-connection` and `@roamhq/wrtc` as external dependencies while bundling all other internal workspace dependencies and third-party modules (such as `ws`) [packages/plugin/scripts/build-bundles.mjs:35-58]().
- **Lexical Require Injection**: Injects a banner defining `__dshCreateRequire` to support `require` calls in inlined CommonJS modules running under pure ESM [packages/plugin/scripts/build-bundles.mjs:53-57]().
- **Comment Normalization**: Strips physical dependency paths from esbuild module headers to guarantee deterministic hashing across isolated and hoisted `pnpm` installations [packages/plugin/scripts/build-bundles.mjs:21-33]().
- **Client Bundles (`dist/client.js`, `dist/client.github.js`)**: Compiles `src/client.ts` into browser IIFE bundles with syntax minification and `DSH_REMOTE_CLIENT_MODULE_ID` definitions [packages/plugin/scripts/build-bundles.mjs:60-75]().

### Diagram: Build and Packaging Pipeline

```mermaid
graph TD
  SrcIndex["packages/plugin/src/index.ts"] --> EsbuildHost["esbuild build() (platform: node, format: esm)"]
  SrcClient["packages/plugin/src/client.ts"] --> EsbuildClient["esbuild build() (platform: browser, format: iife)"]
  EsbuildHost --> Normalize["Comment & Hash Normalization"]
  Normalize --> HostDist["packages/plugin/dist/index.js"]
  EsbuildClient --> ClientDist["packages/plugin/dist/client.github.js"]
  HostDist --> VerifyPlugin["scripts/verify-dsh-plugin.mjs"]
  ClientDist --> VerifyPlugin
```
Sources:
- `packages/plugin/scripts/build-bundles.mjs:1-76`
- `scripts/verify-dsh-plugin.mjs:1-125`

---

## 3. Manifest and Artifact Verification (`verify-dsh-plugin.mjs`)

The `scripts/verify-dsh-plugin.mjs` script performs strict assertions across monorepo manifests, built outputs, and Cordis patch configurations to prevent release regressions.

### Key Assertions
- **Manifest Synchronization**: Asserts that root `package.json`, `packages/plugin/package.json`, root `dsh-plugin.json`, and `packages/plugin/dsh-plugin.json` share unified names, versions, homepages, bug trackers, and author fields [scripts/verify-dsh-plugin.mjs:9-20]().
- **Entry Point Integrity**: Verifies that root component manifests expose `index.js` while npm package manifests expose `dist/index.js`, and ensures deprecated contracts (such as `dsh-TUI` requirements or `/remote` commands) are absent [scripts/verify-dsh-plugin.mjs:21-34]().
- **Bundle Content Inspection**: Inspects `packages/plugin/dist/index.js` to confirm that unpublished workspace packages [scripts/verify-dsh-plugin.mjs:114-115]() and external `ws` modules are fully inlined [scripts/verify-dsh-plugin.mjs:121-124](), and that `dsh-TUI` service references are absent [scripts/verify-dsh-plugin.mjs:116-119]().
- **Patch Verification**: Inspects `cordis.patch.yml` to verify that instance identifiers (`ds-harness-remote`) and required web server injections are correctly declared [scripts/verify-dsh-plugin.mjs:87-98]().

Sources:
- `scripts/verify-dsh-plugin.mjs:1-125`

---

## 4. Packed WebRTC and Fallback Closure Verification (`verify-packed-webrtc.mjs`)

The WebRTC verification suite (`scripts/verify-packed-webrtc.mjs` and `scripts/verify-packed-webrtc-runtime.mjs`) validates that packed plugin distributions resolve their dependency closures correctly and fall back smoothly when native WebRTC binaries (`@roamhq/wrtc`) are absent.

### Verification Flow
1. **Staging & Packing**: Packs the plugin into a temporary directory using `npm pack` [scripts/verify-packed-webrtc.mjs:61-68]().
2. **Closure Traversal (`verifyClosure`)**: Installs the packed artifact into a test generation directory and recursively walks `node_modules` to assert that all production dependencies resolve within the generation or installation closure, and that `werift` does not leak into production trees [scripts/verify-packed-webrtc.mjs:22-51]().
3. **Runtime Hook Interception (`verify-packed-webrtc-runtime.mjs`)**: Uses Node.js module hooks (`registerHooks`) to intentionally intercept `@roamhq/wrtc` imports, throwing an error to force fallback initialization [scripts/verify-packed-webrtc-runtime.mjs:11-19]().
4. **DataChannel Transport Smoke Test**: Instantiates dual `RtcDataChannelTransport` peers using lazy `werift` factories, establishing bidirectional messaging and validating frame transmission integrity across 8 iterative roundtrips [scripts/verify-packed-webrtc-runtime.mjs:43-70]().

### Diagram: Packed WebRTC Verification Architecture

```mermaid
graph TD
  NpmPack["npm pack (github/npm targets)"] --> GenInstall["Install in Isolated Generation Directory"]
  GenInstall --> ClosureVerify["verifyClosure() (Scans node_modules & package manifests)"]
  ClosureVerify --> RuntimeSmoke["Node.js ESM Hooks: registerHooks()"]
  RuntimeSmoke --> InterceptRtc["Intercept @roamhq/wrtc & Force Fallback"]
  InterceptRtc --> LoadWerift["loadWeriftFactory() (Lazy WERIFT Initialization)"]
  LoadWerift --> TransportTest["RtcDataChannelTransport Bidirectional Smoke Test"]
  TransportTest --> AssertData["Assert Ordered 8-Frame Echo & Close Stats"]
```
Sources:
- `scripts/verify-packed-webrtc.mjs:1-87`
- `scripts/verify-packed-webrtc-runtime.mjs:1-76`

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/server/package.json](apps/server/package.json)
- [examples/mock-host/index.ts](examples/mock-host/index.ts)
- [examples/mock-host/package.json](examples/mock-host/package.json)
- [examples/mock-host/smoke-client.ts](examples/mock-host/smoke-client.ts)
- [fixtures/protocol/v1/README.md](fixtures/protocol/v1/README.md)
- [fixtures/protocol/v1/control/errors.json](fixtures/protocol/v1/control/errors.json)
- [fixtures/protocol/v1/control/limits.json](fixtures/protocol/v1/control/limits.json)
- [fixtures/protocol/v1/manifest.json](fixtures/protocol/v1/manifest.json)
- [packages/client-core/package.json](packages/client-core/package.json)
- [packages/crypto/package.json](packages/crypto/package.json)
- [packages/plugin/tests/multi-client-runtime.test.ts](packages/plugin/tests/multi-client-runtime.test.ts)
- [packages/protocol/package.json](packages/protocol/package.json)
- [packages/protocol/tests/conformance-fixture-loader.ts](packages/protocol/tests/conformance-fixture-loader.ts)
- [packages/protocol/tests/conformance-fixtures.test.ts](packages/protocol/tests/conformance-fixtures.test.ts)
- [packages/webrtc/package.json](packages/webrtc/package.json)

</details>



## Purpose and Scope

This page documents the testing architecture of `ds-harness-remote`, which encompasses package-level unit test suites via Vitest across monorepo packages, protocol conformance fixture validation, runtime multi-client routing verification, and end-to-end smoke testing using the `mock-host` and `smoke-client` examples.

Sources: `packages/protocol/package.json:16-20` [packages/protocol/package.json:16-20](), `examples/mock-host/package.json:6-12` [examples/mock-host/package.json:6-12]()

---

## 1. Package-Level Vitest Test Suites

Each monorepo package maintains an isolated test runner configuration using Vitest (`vitest run`), executing unit tests that validate standalone protocols, cryptography, WebRTC wrappers, and client/server core layers.

*   `@dsh-remote/protocol`: Validates control frame parsing, Zod schemas, error structures, and frame limits (`packages/protocol/package.json:16-20`) [packages/protocol/package.json:16-20]().
*   `@dsh-remote/crypto`: Tests Noise IK session establishment, key generation, and cryptographic primitives (`packages/crypto/package.json:13-17`) [packages/crypto/package.json:13-17]().
*   `@dsh-remote/client-core`: Verifies remote gateway message handling and state coordination (`packages/client-core/package.json:13-17`) [packages/client-core/package.json:13-17]().
*   `@dsh-remote/server`: Tests self-hosted gateway relay rules, device store operations, and HTTP/WebSocket endpoints (`apps/server/package.json:6-12`) [apps/server/package.json:6-12]().

```mermaid
graph TD
  A["VitestRunner"] --> B["packages/protocol/tests"]
  A --> C["packages/crypto/tests"]
  A --> D["packages/client-core/tests"]
  A --> E["apps/server/tests"]
  B --> F["conformance-fixtures.test.ts"]
  C --> G["noise-ik.test.ts"]
  D --> H["client-core.test.ts"]
  E --> I["server-gateway.test.ts"]
```
Sources: `packages/protocol/package.json:16-20` [packages/protocol/package.json:16-20](), `packages/crypto/package.json:13-17` [packages/crypto/package.json:13-17](), `apps/server/package.json:6-12` [apps/server/package.json:6-12]()

---

## 2. Protocol Conformance Fixtures

Protocol v1 implementations use a shared JSON fixture suite located in `fixtures/protocol/v1/` governed by `manifest.json`. The loader `loadProtocolFixtures` parses these files to run standardized test assertions across cross-platform implementations without language-specific code drift.

Key conformance test operations include:
*   `parseControlFrame`: Validates control frame serialization and Zod schemas.
*   `selectProtocolVersion`: Tests highest-common version negotiation.
*   `selectCapabilities` / `acceptNegotiatedCapabilities`: Validates capability array filtering.
*   `encodeControlFrameWithLimits` / `decodeControlFrameWithLimits`: Tests frame size boundaries and security checks.

```mermaid
graph TD
  M["manifest.json"] --> L["loadProtocolFixtures"]
  L --> S["ProtocolFixtureSuite"]
  S --> T["conformance-fixtures.test.ts"]
  T --> E["executeFixture"]
  E --> P["parseControlFrame"]
  E --> V["selectProtocolVersion"]
  E --> C["selectCapabilities"]
```
Sources: `fixtures/protocol/v1/manifest.json:1-43` [fixtures/protocol/v1/manifest.json:1-43](), `packages/protocol/tests/conformance-fixture-loader.ts:55-66` [packages/protocol/tests/conformance-fixture-loader.ts:55-66](), `packages/protocol/tests/conformance-fixtures.test.ts:20-54` [packages/protocol/tests/conformance-fixtures.test.ts:20-54]()

---

## 3. Host Plugin Runtime & Multi-Client Routing Tests

Host-side plugin behavior, authentication gates, capability advertisement, and multi-client channel separation are tested in `packages/plugin/tests/multi-client-runtime.test.ts`. These suites test scenarios such as startup with control disabled, CodeX readiness states, and authenticated peer connections.

```mermaid
graph TD
  RT["HostPluginRuntime"] --> SC["HostServerConnection"]
  RT --> CD["CodexRemoteDomain"]
  CD --> AS["CodexAppServerLike"]
  RT --> APC["acceptAuthenticatedPeer"]
  APC --> CH["AuthenticatedPeerChannel"]
  CH --> DR["harness.transport.describe"]
```
Sources: `packages/plugin/tests/multi-client-runtime.test.ts:18-32` [packages/plugin/tests/multi-client-runtime.test.ts:18-32](), `packages/plugin/tests/multi-client-runtime.test.ts:34-143` [packages/plugin/tests/multi-client-runtime.test.ts:34-143]()

---

## 4. Mock Host and Smoke Testing

End-to-end integration is verified using the `@dsh-remote/mock-host` package. It couples `examples/mock-host/index.ts` (acting as a remote host daemon) with `examples/mock-host/smoke-client.ts` (simulating an Android client connection).

The smoke client performs:
1. REST authentication login against `/api/v1/auth/login`.
2. Device registration under `/api/v1/devices/register`.
3. WebSocket connection through `RelayTransport`.
4. Secure channel establishment using `SecureTransport` and `NoiseIkSession`.
5. Tunneling `RemoteClientCore` RPC requests (`harness.api.stream.open`, `session.list`, `session.prompt`).

```mermaid
graph TD
  SC["smoke-client.ts"] --> RT["RelayTransport"]
  SC --> ST["SecureTransport"]
  SC --> RCC["RemoteClientCore"]
  ST --> NIS["NoiseIkSession"]
  RT --> WS["WebSocketServer"]
  WS --> MH["mock-host/index.ts"]
  MH --> API["apiRequest"]
```
Sources: `examples/mock-host/index.ts:28-62` [examples/mock-host/index.ts:28-62](), `examples/mock-host/smoke-client.ts:28-113` [examples/mock-host/smoke-client.ts:28-113]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.en.md](README.en.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [apps/android/src/services/cursor.ts](apps/android/src/services/cursor.ts)
- [apps/android/tests/cursor-frame.test.ts](apps/android/tests/cursor-frame.test.ts)
- [docs/plugin-integration.md](docs/plugin-integration.md)
- [docs/protocol.md](docs/protocol.md)
- [packages/client-core/src/acp-client.ts](packages/client-core/src/acp-client.ts)
- [packages/plugin/README.md](packages/plugin/README.md)
- [packages/plugin/src/acp/gateway.ts](packages/plugin/src/acp/gateway.ts)
- [packages/plugin/src/acp/method-policy.ts](packages/plugin/src/acp/method-policy.ts)
- [packages/plugin/src/acp/virtual-contract.ts](packages/plugin/src/acp/virtual-contract.ts)
- [packages/plugin/src/acp/virtual-harness.ts](packages/plugin/src/acp/virtual-harness.ts)
- [packages/plugin/src/server-api.ts](packages/plugin/src/server-api.ts)
- [packages/plugin/src/server-connection.ts](packages/plugin/src/server-connection.ts)
- [packages/plugin/src/service.ts](packages/plugin/src/service.ts)
- [packages/plugin/tests/acp-gateway.test.ts](packages/plugin/tests/acp-gateway.test.ts)
- [packages/plugin/tests/acp-method-policy.test.ts](packages/plugin/tests/acp-method-policy.test.ts)
- [packages/plugin/tests/acp-virtual-harness.test.ts](packages/plugin/tests/acp-virtual-harness.test.ts)
- [packages/plugin/tests/server-api.test.ts](packages/plugin/tests/server-api.test.ts)
- [packages/plugin/tests/server-connection.test.ts](packages/plugin/tests/server-connection.test.ts)
- [packages/protocol/src/index.ts](packages/protocol/src/index.ts)
- [packages/protocol/tests/control-frame.test.ts](packages/protocol/tests/control-frame.test.ts)
- [packages/protocol/tests/protocol.test.ts](packages/protocol/tests/protocol.test.ts)
- [packages/webrtc/src/adaptive-transport.ts](packages/webrtc/src/adaptive-transport.ts)
- [packages/webrtc/tests/relay-transport.test.ts](packages/webrtc/tests/relay-transport.test.ts)

</details>



## Purpose and Scope

This glossary defines core architectural concepts, security primitives, protocol elements, transport mechanisms, and agent integration domains used across the `ds-harness-remote` codebase. It serves as a reference linking natural language domain concepts to their concrete code entities, classes, and file paths.

Sources: [README.md:1-124](), [docs/protocol.md:1-65]()

---

## 1. Core System & Entity Terms

### Host
The computer running DeepSeek Harness alongside the remote plugin runtime (`HostPluginRuntime`). It acts as a secure server that exposes local workspaces, terminals, and agent tools to authorized clients without requiring a public IP or listening port.
- Code entity: `HostPluginRuntime` [packages/plugin/src/service.ts:64-579]()

### Client
A remote controller application (such as the DSH Desktop plugin sidebar, Web application, or Android native app) that connects to a Host via an end-to-end encrypted channel to control sessions and workspaces.
- Code entity: `HostConnectedClient` [packages/plugin/src/service.ts:43-48]()

### Peer
A cryptographic and organizational record representing a trusted remote device (Host or Client) bound by account membership and a public identity key.
- Code entity: `TrustedPeer` [packages/plugin/src/identity-store.ts:1-50]()

### Connection Controller
The runtime component responsible for managing multiple concurrent client connections, enforcing multi-client isolation, and dispatching events per connection.
- Code entity: `ConnectionController` [packages/plugin/src/connection-controller.ts:1-100]()

### RpcRouter
The message router that multiplexes incoming remote procedure call (RPC) requests from a connected peer and routes them to appropriate domain handlers (such as Harness bridges, Codex, ACP, or file viewers).
- Code entity: `RpcRouter` [packages/plugin/src/rpc-router.ts:1-80]()

Sources: [packages/plugin/src/service.ts:43-64](), [packages/plugin/src/connection-controller.ts:1-100](), [packages/plugin/src/rpc-router.ts:1-80]()

---

## 2. Cryptography & Security Terms

### Noise IK
The fixed cryptographic handshake and secure channel protocol (`Noise_IK_25519_ChaChaPoly_SHA256`) used for all end-to-end encrypted business traffic between Client and Host.
- Code entity: `NoiseIkSession` [packages/crypto/src/noise.ts:1-120]()

### SecureMessageCodec
The codec responsible for framing, encryption, decryption, and fragmentation of business messages over the transport layer.
- Code entity: `SecureMessageCodec` [packages/crypto/src/codec.ts:1-100]()

### HostServerApi
The REST client used by the Host plugin to authenticate with the remote control server, fetch device metadata, and manage credentials.
- Code entity: `HostServerApi` [packages/plugin/src/server-api.ts:1-100]()

Sources: [packages/crypto/src/noise.ts:1-120](), [packages/crypto/src/codec.ts:1-100](), [packages/plugin/src/server-api.ts:1-100]()

---

## 3. Transport & Networking Terms

### Adaptive Transport
The multi-tier fallback connection mechanism that negotiates network paths in the order of `LAN -> P2P -> TURN -> Relay`.
- Code entity: `AdaptiveTransport` [packages/webrtc/src/adaptive-transport.ts:1-150]()

### Relay
An opaque server-side fallback mechanism that forwards encrypted control frames and data payloads when direct P2P or TURN connections cannot be established.
- Code entity: `RelayPayload`, `HostServerConnection` [packages/plugin/src/server-connection.ts:65-90]()

### Control Lease
A lease management mechanism that tracks connection liveness and preserves state during temporary network disconnections or session recovery windows.
- Code entity: `ControlLease` [packages/webrtc/src/lease.ts:1-80]()

### HostServerConnection
The persistent WebSocket control connection maintained by the Host plugin to receive incoming client connection requests, handle WebRTC signaling, and coordinate transport selection.
- Code entity: `HostServerConnection` [packages/plugin/src/server-connection.ts:92-140]()

Sources: [packages/webrtc/src/adaptive-transport.ts:1-150](), [packages/plugin/src/server-connection.ts:65-140]()

---

## 4. Harness Business & Agent Integration Terms

### Typert Remote carrier
The official session and transport protocol carrier (`v3`) used to tunnel DeepSeek Harness RPC calls, streams, and events over the secure channel.
- Code entity: `HarnessRemoteBridge` [packages/plugin/src/harness-remote-bridge.ts:1-100]()

### ACP (Agent Client Protocol)
The protocol (`agent.acp.v1`) and integration gateway that enables native remote workspace and tool access for external AI coding tools (such as Cursor, Claude, Hermes, and OpenCode).
- Code entity: `AcpRemoteGateway` [packages/plugin/src/acp/gateway.ts:1-100]()

### Virtual Harness
A browser-safe, in-memory Harness projection layer that maps non-Harness backend workspaces (like ACP or Codex) onto the native DSH workspace, session, and composer UI surface.
- Code entity: `AcpVirtualHarness` [packages/plugin/src/acp/virtual-harness.ts:45-85]()

### Workspace
A project or directory container managed either by DeepSeek Harness or projected through an ACP/Codex backend integration.
- Code entity: `AcpVirtualWorkspaceView` [packages/plugin/src/acp/virtual-catalog.ts:1-50]()

### Trajectory (Session History)
Bounded conversation histories, event streams, and transcripts read or synchronized from active remote sessions.
- Code entity: `AcpLiveProjection` [packages/plugin/src/acp/virtual-live.ts:1-60]()

### Bot mode
A specialized mobile client execution mode powered by external companion integrations to streamline automated prompts and responses.
- Code entity: `README.md` [README.md:106-110]()

### CodexRemoteDomain
The domain manager and app-server client that projects Codex project threads and workspaces into the remote control UI.
- Code entity: `CodexRemoteDomain` [packages/plugin/src/codex/domain.ts:1-80]()

### LoopbackHost
A security-governed proxy service that exposes authorized local development-service previews through the remote session.
- Code entity: `LoopbackHost` [packages/plugin/src/loopback-host.ts:1-70]()

### FileViewerBridge
The bridge component that exposes workspace file hierarchies, directory stats, and bounded read-only file content previews to remote clients.
- Code entity: `RemoteFileViewerBridge` [packages/plugin/src/file-viewer-bridge.ts:1-60]()

Sources: [packages/plugin/src/harness-remote-bridge.ts:1-100](), [packages/plugin/src/acp/gateway.ts:1-100](), [packages/plugin/src/acp/virtual-harness.ts:45-85](), [packages/plugin/src/codex/domain.ts:1-80](), [packages/plugin/src/loopback-host.ts:1-70](), [packages/plugin/src/file-viewer-bridge.ts:1-60]()

---

## 5. Architectural & Entity Mapping Diagrams

### Diagram 1: Control Plane and Routing Architecture
This diagram maps high-level control concepts (HostServerConnection, ConnectionController, RpcRouter) to their concrete codebase implementation classes.

```mermaid
graph TD
    subgraph "Control Plane"
        HSC["HostServerConnection"] --> CC["ConnectionController"]
        CC --> AC["AuthenticatedPeerChannel"]
    end
    subgraph "Routing and Isolation"
        AC --> RR["RpcRouter"]
        RR --> HRB["HarnessRemoteBridge"]
        RR --> CRD["CodexRemoteDomain"]
        RR --> ARG["AcpRemoteGateway"]
        RR --> RFB["RemoteFileViewerBridge"]
    end
    classDef default stroke:#333,stroke-width:2px;
```
Sources: [packages/plugin/src/service.ts:64-154](), [packages/plugin/src/server-connection.ts:92-140](), [packages/plugin/src/connection-controller.ts:1-100](), [packages/plugin/src/rpc-router.ts:1-80]()

### Diagram 2: Agent and Workspace Projection Pipeline
This diagram illustrates how external agent backends and virtual harness projections bridge natural language concepts to runtime classes like `AcpVirtualHarness` and `CodexWorkspaceBridge`.

```mermaid
graph TD
    subgraph "Agent Integration Space"
        ACP["AcpRemoteGateway"] --> AVH["AcpVirtualHarness"]
        AVH --> ALP["AcpLiveProjection"]
        AVH --> AEC["AcpEventCarrier"]
    end
    subgraph "Codex Domain Space"
        CDX["CodexRemoteDomain"] --> CWB["CodexWorkspaceBridge"]
    end
    AVH --> Rer["RemoteTypertGatewayTarget"]
    CWB --> Rer
    classDef default stroke:#333,stroke-width:2px;
```
Sources: [packages/plugin/src/service.ts:75-99](), [packages/plugin/src/acp/virtual-harness.ts:45-140](), [packages/plugin/src/codex-workspace-bridge.ts:1-16]()
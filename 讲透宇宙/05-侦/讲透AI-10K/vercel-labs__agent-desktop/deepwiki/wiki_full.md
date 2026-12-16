# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [apps/docs/public/desktop/diagrams/architecture/index.html](apps/docs/public/desktop/diagrams/architecture/index.html)
- [docs/install.md](docs/install.md)
- [npm/package.json](npm/package.json)
- [scripts/checkout-release-source.sh](scripts/checkout-release-source.sh)
- [skills/agent-desktop-ffi/references/build-and-link.md](skills/agent-desktop-ffi/references/build-and-link.md)
- [tests/native-install/homebrew.sh](tests/native-install/homebrew.sh)
- [tests/release/prepare.test.js](tests/release/prepare.test.js)

</details>



## Purpose and Scope

`agent-desktop` is a native Rust command-line interface (CLI) and C Foreign Function Interface (FFI) library designed to let AI agents observe and operate desktop applications through native operating system accessibility trees [README.md:1-3] [CONTRIBUTING.md:3]. It abstracts macOS (Accessibility AX), Windows (UI Automation UIA), and Linux (AT-SPI) into a unified JSON-based query and action contract [README.md:14] [AGENTS.md:87-91]. 

This wiki page provides a high-level architectural overview of the repository, its directory layout, and its core subsystems. For detailed technical specifications, refer to the child pages linked below.

- **Getting Started & Installation:** For package managers, native binaries, permissions setup, and initial workflows, see [Getting Started & Installation](#1.1).
- **Core Concepts:** For snapshots, element references (`RefStore`), skeleton views, surfaces, sessions, and JSON envelopes, see [Core Concepts](#1.2).
- **Contributing & Engineering Standards:** For Cargo workspace scoping (`HOST_PKGS`), layering rules, MSRV, and pre-commit requirements, see [Contributing & Engineering Standards](#1.3).

Sources: [README.md:1-15](), [CONTRIBUTING.md:3-10](), [AGENTS.md:87-95]()

---

## High-Level Architecture

The system relies on a platform-agnostic core crate (`agent-desktop-core`) that defines the abstract `PlatformAdapter` trait and data models [AGENTS.md:87]. Platform-specific crates implement this trait using native OS APIs: macOS uses CoreAccessibility (`agent-desktop-macos`), Windows uses UI Automation (`agent-desktop-windows`), and Linux uses AT-SPI (`agent-desktop-linux`) [AGENTS.md:89-91]. The CLI binary (`src/`) and the FFI library (`crates/ffi/`) wire these adapters together into executable interfaces [AGENTS.md:105].

```mermaid
graph TD
    User[""AI Agent / CLI User""] --> CLI[""Binary entrypoint src/""]
    User --> FFI[""C FFI library crates/ffi/""]
    CLI --> Core[""agent-desktop-core crates/core/""]
    FFI --> Core
    Core --> Adapter[""PlatformAdapter trait crates/core/src/adapter/""]
    Adapter --> Mac[""agent-desktop-macos crates/macos/""]
    Adapter --> Win[""agent-desktop-windows crates/windows/""]
    Adapter --> Lin[""agent-desktop-linux crates/linux/""]
```
Sources: [AGENTS.md:87-105](), [Cargo.toml:1-3]()

---

## Repository Layout and Workspace Structure

The repository is structured as a Cargo workspace containing the core engine, platform adapters, binary interface, FFI bindings, and documentation tools [Cargo.toml:1-4] [AGENTS.md:87-99]. 

```mermaid
graph LR
    Root[""Cargo.toml workspace""] --> Core[""crates/core (agent-desktop-core)""]
    Root --> Macos[""crates/macos (agent-desktop-macos)""]
    Root --> Windows[""crates/windows (agent-desktop-windows)""]
    Root --> Linux[""crates/linux (agent-desktop-linux)""]
    Root --> Ffi[""crates/ffi (agent-desktop-ffi)""]
    Root --> Bin[""src/ (agent-desktop CLI)""]
```
Sources: [Cargo.toml:1-4](), [AGENTS.md:87-95]()

The key workspace directories and their responsibilities include:
- `crates/core/`: Platform-agnostic domain logic, commands, reference tracking, and the `PlatformAdapter` trait definition [AGENTS.md:87].
- `crates/macos/`: macOS native implementation utilizing the Accessibility (AX) framework [AGENTS.md:89].
- `crates/windows/`: Windows implementation utilizing UI Automation (UIA) [AGENTS.md:90].
- `crates/linux/`: Linux implementation utilizing AT-SPI and D-Bus [AGENTS.md:91].
- `crates/ffi/`: C ABI dynamic library (`cdylib`) and generated header `include/agent_desktop.h` [AGENTS.md:92].
- `src/`: Binary application source, argument routing (`cli/`), dispatch logic, and private command host processes [AGENTS.md:93].
- `skills/`: Embedded agent skills and command references [AGENTS.md:95].

Sources: [Cargo.toml:1-4](), [AGENTS.md:87-95]()

---

## Child Pages & Detailed Topics

For deeper technical dives into specific areas of the codebase, navigate to the following child pages:

- **1.1. Getting Started & Installation** — Covers global npm installation, package verification, release archives, permission setup on macOS/Windows/Linux, and the initial snapshot/click workflow [README.md:20-41] [docs/install.md:1-79].
- **1.2. Core Concepts** — Covers snapshot structures, `RefStore` reference mechanics, element drill-down, sessions, error recovery, and JSON envelope contracts [README.md:44-109].
- **1.3. Contributing & Engineering Standards** — Covers `HOST_PKGS` cargo scoping arrays, pre-commit hooks, file-size limits, the 1.89 MSRV policy, and strict dependency inversion rules between core and platform crates [CONTRIBUTING.md:19-112] [AGENTS.md:101-105].

Sources: [README.md:20-109](), [CONTRIBUTING.md:19-112](), [docs/install.md:1-79](), [AGENTS.md:101-105]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/docs/components/geistdocs/mdx-components.tsx](apps/docs/components/geistdocs/mdx-components.tsx)
- [apps/docs/content/docs/index.mdx](apps/docs/content/docs/index.mdx)
- [apps/docs/content/docs/installation.mdx](apps/docs/content/docs/installation.mdx)
- [apps/docs/content/docs/meta.json](apps/docs/content/docs/meta.json)
- [apps/docs/proxy.ts](apps/docs/proxy.ts)
- [docs/install.md](docs/install.md)
- [npm/bin/agent-desktop](npm/bin/agent-desktop)
- [npm/scripts/postinstall.js](npm/scripts/postinstall.js)
- [scripts/check-npm-package.js](scripts/check-npm-package.js)
- [scripts/ci-npm-wrapper-smoke.sh](scripts/ci-npm-wrapper-smoke.sh)
- [skills/agent-desktop-ffi/references/build-and-link.md](skills/agent-desktop-ffi/references/build-and-link.md)
- [tests/native-install/homebrew.sh](tests/native-install/homebrew.sh)
- [tests/npm/helpers.js](tests/npm/helpers.js)
- [tests/npm/postinstall.test.js](tests/npm/postinstall.test.js)
- [tests/npm/wrapper.test.js](tests/npm/wrapper.test.js)
- [tests/release/prepare.test.js](tests/release/prepare.test.js)

</details>



## Purpose and Scope

This page covers the technical mechanisms for installing, verifying, and running `agent-desktop`. It details the npm postinstall pipeline, native binary distribution, platform helper sidecars (`agent-desktop-macos-helper` and `agent-desktop-linux-clipboard-owner`), platform-specific permissions requirements (macOS TCC, Windows UIPI, Linux AT-SPI), and the initial snapshot-and-click command workflow.

---

## Installation Channels and Postinstall Pipeline

The primary distribution channel is the `agent-desktop` npm package, which bundles native binaries and platform-specific helper executables for x64 and ARM64 architectures across macOS, Windows, and Linux [README.md:29](), [docs/install.md:3](). 

When executed via `npm install -g agent-desktop`, the package executes `npm/scripts/postinstall.js` to extract, verify, and link the platform-specific native executable and helper sidecars [npm/scripts/postinstall.js:1](), [npm/scripts/postinstall.js:141](). If install scripts are blocked or disabled by the package manager, execution falls back to the JavaScript launcher located at `npm/bin/agent-desktop` [docs/install.md:31](), [npm/bin/agent-desktop:1]().

```mermaid
title "Postinstall Binary Resolution and Linkage Flow"
graph TD
    A["npmInstallGlobal"] --> B["postinstall.js:installArchive"]
    B --> C["npm/lib/platform.js:resolve"]
    C --> D["VerifySha256Checksum"]
    D --> E["npm/scripts/postinstall.js:installExecutable"]
    E --> F{"Is Win32?"}
    F -- Yes --> G["npm/lib/windows-bin.js"]
    F -- No --> H["LinkNativeBinEntry"]
    H --> I["AgentDesktopNodeLauncher"]
    I --> J["NativeBinaryExecution"]
```
*Sources: [npm/scripts/postinstall.js:1-170](), [npm/bin/agent-desktop:1-138](), [npm/lib/platform.js:1-50]()*

The postinstall process performs strict validation:
1. **Archive Validation**: `validateArchive()` checks that archive contents exactly match the manifest expected for the target OS and CPU architecture [npm/scripts/postinstall.js:126]().
2. **Checksum Verification**: `verifyChecksum()` validates cryptographic integrity using sidecar `.sha256` files [npm/scripts/postinstall.js:68](), [npm/scripts/postinstall.js:96]().
3. **Executable Extraction**: `installExecutable()` writes files with `0755` permissions and validates output hashes before committing them to disk [npm/scripts/postinstall.js:86]().

---

## Native Binaries and Platform Helpers

Direct execution without the Node wrapper requires pairing the compiled Rust CLI binary with its mandatory platform helper. These helpers execute auxiliary background processes that manage OS-specific capabilities:

- **macOS (`agent-desktop-macos-helper`)**: Manages the private command host socket communication and object retention required to prevent stale references [README.md:1]() [README.md:16]().
- **Linux (`agent-desktop-linux-clipboard-owner`)**: Retains clipboard ownership and manages X11/Wayland selections independently of short-lived CLI invocations [tests/native-install/homebrew.sh:22]().
- **Windows (`agent_desktop_ffi.dll.lib` / executable)**: Operates entirely within standard UIA integrity boundaries [docs/install.md:68]().

```mermaid
title "Code Entity Binding and Helper Execution Flow"
graph TD
    A["UserCommandCLI"] --> B["npm/bin/agent-desktop:main"]
    B --> C["os:platform/arch check"]
    C --> D["VerifyBinaryExists"]
    D --> E["InjectEnvironmentVariables"]
    E --> F["agent-desktop (Rust Core)"]
    F --> G["agent-desktop-macos-helper"]
    F --> H["agent-desktop-linux-clipboard-owner"]
```
*Sources: [npm/bin/agent-desktop:34-136](), [tests/native-install/homebrew.sh:22-26]()*

---

## Permissions Setup

Each platform enforces distinct security constraints governing accessibility tree traversal and input synthesis:

### macOS
Requires explicit **Accessibility** permission in System Settings [README.md:36](), [docs/install.md:61](). Screenshots require **Screen Recording**, and Notification Center inspection requires **Automation** permission for System Events [docs/install.md:63](). 
- Inspect permission status: `agent-desktop permissions` [docs/install.md:63]()
- Request missing permissions interactively: `agent-desktop permissions --request` [docs/install.md:63]()
- Open settings GUI: `agent-desktop permissions --guide` [README.md:36](), [docs/install.md:63]()

### Windows
Requires no explicit grants for applications running at the same or lower integrity level as the user terminal [README.md:37](), [docs/install.md:68](). Elevated applications require an elevated CLI session to inject input [docs/install.md:68](). SmartScreen or Smart App Control may flag unsigned binaries downloaded directly via browsers; the npm distribution avoids this path [docs/install.md:69]().

### Linux
Targets Ubuntu 24.04+ (glibc 2.35 floor) running GNOME 46 within a graphical session backed by `at-spi2-core` [README.md:38](), [docs/install.md:73](). Headless TTY or SSH sessions lacking an active D-Bus accessibility session bus cannot query desktop elements [docs/install.md:73](). X11 actions require XTEST, Wayland actions require GNOME Mutter RemoteDesktop, and clipboard operations require `wl-clipboard` [docs/install.md:75]().

---

## First Snapshot and Click Workflow

The core interaction loop follows an observe-act-verify cycle [README.md:42](). Executing a snapshot queries the target application's accessibility hierarchy and returns a JSON envelope where every interactive node is assigned a unique reference ID (`ref_id`) scoped to that snapshot ID [README.md:45](), [README.md:61]().

```bash
agent-desktop snapshot --app Finder -i      # Observe interactive elements
agent-desktop click @s8f3k2p9:e8            # Act on a reference
agent-desktop snapshot --app Finder -i      # Verify state change
```
[README.md:47-51]()

### Execution State Machine

```mermaid
title "Command Execution and Reference Resolution Loop"
graph TD
    A["CLICommandLineInput"] --> B["agent-desktop:dispatch"]
    B --> C["PlatformAdapter:snapshot"]
    C --> D["RefStore:storeRefMap"]
    D --> E["JSONEnvelopeEmitter"]
    E --> F["AgentRefAction (@snapshot_id:ref_id)"]
    F --> G["StrictRefResolution"]
    G --> H{"Is Stale?"}
    H -- Yes --> I["Return STALE_REF Error"]
    H -- No --> J["ExecuteAccessibilityAction"]
```
*Sources: [README.md:42-84](), [docs/install.md:80-90]()*

- **Ref Scoping**: References are strictly tied to their generating snapshot. Bare references (e.g., `@e8`) are rejected with `INVALID_ARGS` [README.md:75]().
- **Stale References**: When the UI mutates between operations, actions return `STALE_REF` or `AMBIGUOUS_TARGET`, requiring a fresh snapshot [README.md:75]().
- **Headless Default**: Ref actions operate directly via accessibility APIs without changing window focus or moving the hardware pointer, unless the `--headed` flag is explicitly supplied [README.md:81]().

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONCEPTS.md](CONCEPTS.md)
- [apps/docs/content/docs/errors-and-recovery.mdx](apps/docs/content/docs/errors-and-recovery.mdx)
- [apps/docs/content/docs/json-output.mdx](apps/docs/content/docs/json-output.mdx)
- [apps/docs/content/docs/sessions.mdx](apps/docs/content/docs/sessions.mdx)
- [apps/docs/content/docs/skeleton-and-drill-down.mdx](apps/docs/content/docs/skeleton-and-drill-down.mdx)
- [apps/docs/content/docs/snapshots-and-refs.mdx](apps/docs/content/docs/snapshots-and-refs.mdx)
- [apps/docs/content/docs/surfaces.mdx](apps/docs/content/docs/surfaces.mdx)
- [apps/docs/public/desktop/diagrams/redrill-refs/index.html](apps/docs/public/desktop/diagrams/redrill-refs/index.html)
- [apps/docs/public/desktop/diagrams/ref-resolution/index.html](apps/docs/public/desktop/diagrams/ref-resolution/index.html)
- [apps/docs/public/desktop/diagrams/snapshot-loop/index.html](apps/docs/public/desktop/diagrams/snapshot-loop/index.html)
- [crates/core/src/commands/status_tests.rs](crates/core/src/commands/status_tests.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/core/src/session/mod.rs](crates/core/src/session/mod.rs)
- [skills/agent-desktop-ffi/SKILL.md](skills/agent-desktop-ffi/SKILL.md)
- [skills/agent-desktop-linux/SKILL.md](skills/agent-desktop-linux/SKILL.md)
- [skills/agent-desktop-macos/SKILL.md](skills/agent-desktop-macos/SKILL.md)
- [skills/agent-desktop-windows/SKILL.md](skills/agent-desktop-windows/SKILL.md)
- [skills/agent-desktop/SKILL.md](skills/agent-desktop/SKILL.md)
- [src/cli/help_after.txt](src/cli/help_after.txt)

</details>



This page documents the foundational data structures, state management mechanics, protocols, and error contracts implemented across `agent-desktop-core` (`crates/core/src/lib.rs`) and exposed through the CLI and C FFI layers.

---

## 1. Snapshots, Refs, and RefStore

Observation commands generate structured representations of platform accessibility trees (`AccessibilityNode`). To allow downstream actions to target specific UI nodes without relying on fragile raw coordinates or ephemeral handles, the core engine assigns stable, snapshot-scoped references (`ref_id`) to interactive elements.

A qualified reference takes the format `@<snapshot_id>:e<N>`, where `<snapshot_id>` is a unique random string representing the snapshot instance, and `e<N>` indexes the target `RefEntry` within that snapshot's map.

The backend storage is handled by `RefStore` and `RefMap`, which persist serialized JSON mappings under the session or global state root (`crates/core/src/refs/refs_store.rs`, `crates/core/src/refs/ref_map.rs`).

```mermaid
title "Natural-Language Reference to Code Entity Resolution"
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["User passes '@s8f3k2p9:e1'"]
    end
    subgraph "CodeEntitySpace"
        RS["RefStore::load_snapshot(snapshot_id)"] --> RM["RefMap::get(ref_key)"]
        RM --> RE["RefEntry { pid, role, path, identity, bounds }"]
        RE --> LE["PlatformAdapter::resolve_element_strict(RefEntry)"]
    end
    NL1 --> RS
```
*Sources: `crates/core/src/lib.rs:87-96]`, `skills/agent-desktop/SKILL.md:48-55]*

---

## 2. Skeleton and Drill-Down Mechanics

Dense applications (such as IDEs or Chromium/Electron clients) expose thousands of nodes. To prevent observation timeouts and token exhaustion, the core supports shallow snapshotting (`--skeleton`) and targeted region expansion (`--root`).

- **Skeleton Mode**: Clamps observation depth to 3 levels. Cut branches omit child arrays and populate `children_count` (`crates/core/src/locator/live_locator.rs`).
- **Drill-Down**: Using `snapshot --root <ref>` loads the stored `RefEntry` from `RefStore`, re-resolves it against the live tree, and reads its subtree up to `--max-depth` while retaining the existing `snapshot_id`.

```mermaid
title "Skeleton and Drill-Down Data Flow"
graph TD
    A["agent-desktop snapshot --skeleton"] --> B["AccessibilityNode Tree (Depth <= 3)"]
    B --> C["Cut Containers populate children_count"]
    C --> D["agent-desktop snapshot --root @snapshot_id:e1"]
    D --> E["RefStore fetches RefEntry"]
    E --> F["evaluate_locator_tree sub-traversal"]
    F --> G["RefMap updated in place, snapshot_id preserved"]
```
*Sources: `crates/core/src/lib.rs:67-75]`, `apps/docs/content/docs/skeleton-and-drill-down.mdx:7-19]*

---

## 3. Surfaces and Window Contexts

Desktop applications render content across multiple layers, including main windows, system menus, dropdowns, modal sheets, and popovers. The `SnapshotSurface` enum and `SurfaceInfo` structs classify these contexts (`crates/core/src/snapshot/snapshot_surface.rs`, `crates/core/src/system/surface_info.rs`).

| Surface Kind | Description |
|---|---|
| `window` | Standard top-level application window. |
| `focused` | The currently active focus container. |
| `menu` | Active application or context menu containing items. |
| `sheet` / `alert` | Modal dialogs or attached application sheets. |
| `menubar` | System menu bar or status item container. |

When a command opens an overlay, the response populates `data.surfaces`, prompting the agent to target the overlay surface explicitly.

```mermaid
title "Surface Routing and Code Mapping"
graph TD
    A["PlatformAdapter::list_surfaces()"] --> B["SurfaceInfo { id, kind, title, process }"]
    B --> C["SnapshotSurface::Window"]
    B --> D["SnapshotSurface::Menu"]
    B --> E["SnapshotSurface::Sheet"]
```
*Sources: `crates/core/src/lib.rs:112]`, `crates/core/src/lib.rs:131]*

---

## 4. Sessions and State Namespaces

A session is an isolated namespace under the state root that owns snapshot refmaps and trace logs (`crates/core/src/session/mod.rs`). 

- **Session Identification**: Scoped via `SessionAffinity` or the `AGENT_DESKTOP_SESSION` environment variable. Identifiers must be 1 to 64 ASCII alphanumeric characters, `-`, or `_`.
- **Process Lease**: `ProcessLeaseGuard` and `InteractionLease` coordinate concurrent access to accessibility adapters and prevent conflicting inputs across test harnesses or multi-agent environments (`crates/core/src/session/interaction_lease.rs`, `crates/core/src/session/process_lease_guard.rs`).

```mermaid
title "Session-to-CodeEntity State Namespace Mapping"
graph TD
    subgraph "NaturalLanguageSpace"
        S1["CLI flag --session my-run-1"]
    end
    subgraph "CodeEntitySpace"
        S1 --> SA["SessionAffinity::resolve()"]
        SA --> SR["StateRoot::validate_state_root_env()"]
        SR --> FL["FileLock under sessions/my-run-1/"]
        FL --> RS["RefStore namespace isolation"]
    end
```
*Sources: `crates/core/src/lib.rs:104-117]`, `apps/docs/content/docs/sessions.mdx:7-12]*

---

## 5. JSON Envelope and Response Structure

Every command prints exactly one JSON envelope to standard output (`crates/core/src/response/output.rs`). Log output is strictly routed to standard error.

```json
{
  "version": "2.5",
  "ok": true,
  "command": "click",
  "data": {
    "action": "click",
    "disposition": { "delivery": "delivered_unverified", "retry": "unsafe" }
  }
}
```

- **`version`**: Contract version string (currently `"2.5"`).
- **`ok`**: Boolean flag indicating success (`true`) or failure (`false`).
- **`data`**: Present only when `ok` is `true`. Contains command-specific payloads or an `OperationReport`.
- **`error`**: Present only when `ok` is `false`. Contains structured failure codes, suggestions, and recovery metadata.

*Sources: `crates/core/src/lib.rs:101]`, `apps/docs/content/docs/json-output.mdx:7-34]*

---

## 6. Dispositions and Delivery Semantics

Actions return a `DeliveryDisposition` (`crates/core/src/response/delivery_disposition.rs`) containing a `delivery` state and a `retry` safety flag (`crates/core/src/actions/delivery_semantics.rs`).

| Delivery State | Retry Safety | Meaning |
|---|---|---|
| `not_delivered` | `safe` | Input never reached the target application. Safe to retry. |
| `delivery_uncertain` | `unsafe` | Input transmission state cannot be confirmed. |
| `delivered_unverified` | `unsafe` | Dispatched, but post-action observation was not performed. |
| `delivered_verified` | `unsafe` | Dispatched and confirmed via readback. Repeating would duplicate effects. |
| `unknown` | `unknown` | Delivery status is indeterminate (e.g., timeout). |

*Sources: `crates/core/src/lib.rs:99]`, `apps/docs/content/docs/errors-and-recovery.mdx:73-86]*

---

## 7. Error Codes and Recovery Strategies

When a command fails, it returns an `ErrorPayload` governed by `ErrorCode` (`crates/core/src/response/error_code.rs`) and optional `RecoveryHint` structures (`crates/core/src/response/recovery_hint.rs`).

The 16 canonical error codes include:
- `PERM_DENIED`, `ELEMENT_NOT_FOUND`, `APP_NOT_FOUND`, `ACTION_FAILED`, `ACTION_NOT_SUPPORTED`
- `STALE_REF`, `AMBIGUOUS_TARGET`, `WINDOW_NOT_FOUND`, `PLATFORM_NOT_SUPPORTED`, `TIMEOUT`
- `INVALID_ARGS`, `NOTIFICATION_NOT_FOUND`, `SNAPSHOT_NOT_FOUND`, `POLICY_DENIED`, `APP_UNRESPONSIVE`, `INTERNAL`

Recovery hints dictate automated agent remediation loops (e.g., refreshing snapshots on `STALE_REF` or `SNAPSHOT_NOT_FOUND`).

```mermaid
title "Error Dispatch and Recovery Routing"
graph TD
    A["PlatformAdapter action execution"] --> B{Error Occurred?}
    B -->|Yes| C["ErrorCode mapping (e.g., STALE_REF)"]
    C --> D["RecoveryHint::refresh_snapshot_then_retry_original"]
    D --> E["Agent inspects error.disposition.retry"]
    E -->|safe| F["Re-run snapshot & retry"]
    E -->|unsafe| G["Halt or read state via get/is"]
    B -->|No| H["Return Response with ok: true"]
```
*Sources: `crates/core/src/lib.rs:97-103]`, `apps/docs/content/docs/errors-and-recovery.mdx:45-69]*

---

# Page: Contributing & Engineering Standards

# Contributing & Engineering Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/release-dry-run.yml](.github/workflows/release-dry-run.yml)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [SUPPORT.md](SUPPORT.md)
- [docs/faq.md](docs/faq.md)
- [docs/releasing.md](docs/releasing.md)

</details>



## Purpose and Scope

This page defines the engineering standards, architectural boundaries, dependency constraints, and local development workflows for contributing to `agent-desktop`. These rules bind both human contributors and automated coding agents to ensure code hygiene, deterministic builds, strict core platform isolation, and reliable cross-platform compatibility across macOS, Windows, and Linux.

---

## Cargo Scoping & `HOST_PKGS`

Because platform adapter crates (`agent-desktop-macos`, `agent-desktop-windows`, `agent-desktop-linux`) rely on host-specific operating system SDKs and APIs, they only compile on their native target operating system. Consequently, unscoped workspace commands like `cargo build --workspace` or `cargo test --workspace` will fail on any host machine [CONTRIBUTING.md:40-41] [AGENTS.md:12-13].

To target the correct packages for the local host environment, developers and scripts use a shell array variable named `HOST_PKGS`. This array expands to separate `-p` package flags required by both `bash` and `zsh` [CONTRIBUTING.md:57] [AGENTS.md:19]:

```bash
# macOS host package set configuration
HOST_PKGS=(-p agent-desktop-core -p agent-desktop-macos -p agent-desktop -p agent-desktop-ffi)

# Windows: replace agent-desktop-macos with agent-desktop-windows
# Linux: replace agent-desktop-macos with agent-desktop-linux

# Scoped build and test invocations
cargo build "${HOST_PKGS[@]}"
cargo test "${HOST_PKGS[@]}" --lib
```

Sources: [CONTRIBUTING.md:33-58](), [AGENTS.md:10-28]()

---

## Minimum Supported Rust Version (MSRV) & Toolchain

The project pins its Rust toolchain to version `1.89.0` via `rust-toolchain.toml`, with `rust-version` 1.89 established as the minimum supported Rust version (MSRV) [CONTRIBUTING.md:23]. `rustup` automatically provisions and selects the correct toolchain channel when navigating the repository [CONTRIBUTING.md:23]. 

- **macOS Requirements**: macOS 13+ with Xcode command-line tools [CONTRIBUTING.md:24].
- **Windows Requirements**: Native Windows environment with MSVC build tools [CONTRIBUTING.md:25].
- **Linux Requirements**: Native Linux environment with an active AT-SPI session for integration tests [CONTRIBUTING.md:26].

Sources: [CONTRIBUTING.md:19-30]()

---

## Dependency Inversion & Architecture Layering

The codebase enforces strict dependency inversion rules to ensure platform-agnostic core logic remains entirely isolated from operating-system-specific accessibility implementations [AGENTS.md:101-105].

```mermaid
graph TD
    subgraph "Application Layer"
        CLI["agent-desktop (src/)"]
        FFI["agent-desktop-ffi (crates/ffi/)"]
    end

    subgraph "Platform Adapters"
        MACOS["agent-desktop-macos (crates/macos/)"]
        WIN["agent-desktop-windows (crates/windows/)"]
        LINUX["agent-desktop-linux (crates/linux/)"]
    end

    subgraph "Platform-Agnostic Core"
        CORE["agent-desktop-core (crates/core/)"]
    end

    CLI --> CORE
    FFI --> CORE
    CLI --> MACOS
    CLI --> WIN
    CLI --> LINUX
    FFI --> MACOS
    FFI --> WIN
    FFI --> LINUX
    MACOS -.-> CORE
    WIN -.-> CORE
    LINUX -.-> CORE

    classDef core fill:none,stroke:#333,stroke-width:2px;
    class CORE core;
```
*Figure 1: Architectural dependency graph showing platform adapters and binaries depending inward upon `agent-desktop-core`.*

### Architectural Invariants
1. **Core Independence**: `agent-desktop-core` defines the `PlatformAdapter` trait and all shared domain types [AGENTS.md:87, 102]. It must never import a platform-specific crate [AGENTS.md:103].
2. **Platform Isolation**: Platform crates (`crates/macos/`, `crates/windows/`, `crates/linux/`) implement the adapter trait but never depend on one another [AGENTS.md:103].
3. **Wiring Boundaries**: Only the CLI binary (`src/`) and the FFI library (`crates/ffi/`) wire concrete platform implementations to `agent-desktop-core` [AGENTS.md:105].
4. **CI Verification**: CI and local validation suites enforce this invariant using `cargo tree -p agent-desktop-core`, which must output zero references to any platform crate [CONTRIBUTING.md:79-80] [AGENTS.md:31, 103-104].

Sources: [CONTRIBUTING.md:79-80](), [AGENTS.md:84-105]()

---

## Code Quality & Engineering Rules

All contributors must adhere to strict code hygiene standards enforced by automated source-rule scripts and CI gates [.github/PULL_REQUEST_TEMPLATE.md:32-40]:

- **File-Size Limit**: Every source file in `crates/`, `src/`, and `tests/` is capped at a strict maximum of **400 lines of code (LOC)** [CONTRIBUTING.md:107] [.github/PULL_REQUEST_TEMPLATE.md:39]. Checked via `scripts/check-rust-file-size.sh` [CONTRIBUTING.md:27, 94].
- **No Inline Comments**: Shipped source code must contain zero inline comments. Only `///` doc-comments on public items are permitted [.github/PULL_REQUEST_TEMPLATE.md:38].
- **Domain Structure**: Maintain a clean domain layout with **one domain type per file** [CONTRIBUTING.md:107].
- **Error Handling**: Non-test code must avoid adding `unwrap()` calls [.github/PULL_REQUEST_TEMPLATE.md:37].
- **Commit Messages**: Commits must follow Conventional Commits (`feat:`, `fix:`, `docs:`, `refactor:`, `perf:`, `test:`, `chore:`, `ci:`) with lowercase imperative summaries [AGENTS.md:78-79].

Sources: [CONTRIBUTING.md:104-109](), [AGENTS.md:73-82](), [.github/PULL_REQUEST_TEMPLATE.md:32-41]()

---

## Pre-Commit Hooks & Verification Pipeline

Local development relies on git hooks located in `.githooks/` to mirror CI validation gates before changes reach remote branches [CONTRIBUTING.md:94].

```mermaid
graph TD
    Commit["git commit"] --> Hook[".githooks/pre-commit"]
    Hook --> StageCheck{"Staged .rs or .toml?"}
    StageCheck -- Yes --> SourceRules["scripts/check-rust-file-size.sh<br/>scripts/check-no-phase-references.sh<br/>scripts/check-stale-ref-constructor-misuse.sh"]
    SourceRules --> Format["cargo fmt --all -- --check"]
    Format --> Clippy["cargo clippy HOST_PKGS -- -D warnings"]
    Clippy --> Tests["cargo test HOST_PKGS --lib"]
    StageCheck -- No --> BashCheck["Bash compatibility & reference checks"]
    Tests --> Success(["Commit Accepted"])
    BashCheck --> Success

    classDef process fill:none,stroke:#333,stroke-width:2px;
    class Hook,SourceRules,Format,Clippy,Tests process;
```
*Figure 2: Pre-commit hook execution flow and verification gate pipeline.*

### Isolated Home Execution
To protect local environments, testing and pre-commit pipelines execute via `scripts/cargo-test-isolated-home.sh`, which assigns cargo a throwaway `HOME` directory so that test runs and cache states never mutate `~/.agent-desktop` [CONTRIBUTING.md:86] [AGENTS.md:36-37].

### Emergency Bypass
In genuine emergencies, the pre-commit hook can be bypassed explicitly [CONTRIBUTING.md:96-102]:
```bash
git commit --no-verify
# or
SKIP_PRECOMMIT=1 git commit -m "chore: emergency bypass"
```

Sources: [CONTRIBUTING.md:92-102](), [AGENTS.md:36-43]()

---

# Page: Core Engine (agent-desktop-core)

# Core Engine (agent-desktop-core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONCEPTS.md](CONCEPTS.md)
- [crates/core/Cargo.toml](crates/core/Cargo.toml)
- [crates/core/src/adapter/observation.rs](crates/core/src/adapter/observation.rs)
- [crates/core/src/commands/status_tests.rs](crates/core/src/commands/status_tests.rs)
- [crates/core/src/commands/version.rs](crates/core/src/commands/version.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/core/src/session/mod.rs](crates/core/src/session/mod.rs)
- [crates/linux/Cargo.toml](crates/linux/Cargo.toml)
- [rust-toolchain.toml](rust-toolchain.toml)
- [src/cli/help_after.txt](src/cli/help_after.txt)

</details>



The `agent-desktop-core` crate (`crates/core/Cargo.toml:1-17`) serves as the platform-agnostic engine for the entire agent-desktop architecture. It defines the core data structures, session management logic, command processors, tree representations, and the unified `PlatformAdapter` trait contract (`crates/core/src/lib.rs:5,33`) implemented by platform-specific adapters (macOS, Windows, Linux). By abstracting operating system accessibility primitives into platform-neutral primitives, core allows AI agents to interact consistently across platforms using robust reference maps (`RefStore`) and high-level commands.

## Architecture Overview

The core engine sits between the CLI/FFI interface layers and the platform-specific native adapters. It processes commands, tracks active sessions, handles state storage under the state root, and resolves element references (`refs`).

```mermaid
graph TD
    subgraph "Natural Language & Interface Layer"
        CLI["CLI Command Dispatch"]
        FFI["C-ABI FFI Entrypoints"]
    end

    subgraph "Core Engine (agent-desktop-core)"
        CTX["CommandContext (crates/core/src/context.rs)"]
        RS["RefStore (crates/core/src/refs/refs_store.rs)"]
        SES["Session Management (crates/core/src/session/mod.rs)"]
        CMD["Command Modules (crates/core/src/commands/)"]
    end

    subgraph "Platform Abstraction"
        PA["PlatformAdapter Trait (crates/core/src/adapter/mod.rs)"]
    end

    CLI --> CTX
    FFI --> CTX
    CTX --> SES
    CMD --> RS
    CMD --> PA
    SES --> RS
```
*Sources: `crates/core/src/lib.rs:1-151`, `crates/core/Cargo.toml:1-17`*

---

## 2.1. Snapshots, Refs and Resolution

Core builds structured observation snapshots from accessibility trees and assigns qualified element references (`refs`) in depth-first order (`CONCEPTS.md:10-11`). The `RefStore` manages these reference mappings, ensuring elements can be retrieved safely across commands within a session namespace (`CONCEPTS.md:18-20`). Strict ref resolution and query predicates (`LocatorQuery`, `IdentityPredicate`, `StatePredicate`) allow agents to locate elements reliably while guarding against stale references or ambiguous targets (`crates/core/src/lib.rs:65-79`).

For complete details on snapshot building, refmap storage, strict ref resolution, and query locators, see [Snapshots, Refs and Resolution](#2.1).

*Sources: `crates/core/src/lib.rs:65-79`, `CONCEPTS.md:5-41`*

---

## 2.2. Actions and Actionability

Command execution involves evaluating interaction policies, actionability gates, and auto-wait conditions before executing actions like clicks, text entry, toggling, or expanding elements (`crates/core/src/lib.rs:23-32`). Action execution interacts with live platform elements via `ActionOps` and produces detailed `OperationReport` artifacts that record outcome telemetry (`crates/core/src/lib.rs:34,124`).

For detailed coverage of action command implementations, hit testing, auto-wait semantics, and operation reporting, see [Actions and Actionability](#2.2).

*Sources: `crates/core/src/lib.rs:23-32,34,124`, `crates/core/src/adapter/observation.rs:30-195`*

---

## 2.3. Waiting and Synchronization

To handle asynchronous UI updates and rendering latencies, core provides robust synchronization primitives through the `wait` command infrastructure (`crates/core/src/lib.rs:21,43`). This supports multiple wait modes—including sleep, element state, window availability, text presence, menus, notifications, and system events—backed by deadlines and retryable poll error handlers.

For details on wait command modes, deadlines, and selector waits, see [Waiting and Synchronization](#2.3).

*Sources: `crates/core/src/lib.rs:21,43`*

---

## 2.4. Pointer, Drag and Cursor Overlay Core

Core manages pointer interactions, including hover, drag-and-drop operations, and multi-modal input processing across headed and headless environments (`crates/core/src/lib.rs:8,44-64`). It also controls the cursor overlay subsystem, routing cursor motion profiles, highlight hold durations, and visual instruction payloads to platform overlay handlers.

For comprehensive information on pointer commands, input modes, and cursor overlay configuration, see [Pointer, Drag and Cursor Overlay Core](#2.4).

*Sources: `crates/core/src/lib.rs:8,44-64`*

---

## 2.5. System, Apps, Windows and Notifications

System-level operations—such as launching or closing applications, querying app inventories, manipulating windows, capturing screenshots, interacting with the system clipboard, and managing native notifications—are orchestrated through unified system modules (`crates/core/src/lib.rs:18,52-53,118-136`).

For details on system commands, surface handling, window filters, screenshots, and notification flows, see [System, Apps, Windows and Notifications](#2.5).

*Sources: `crates/core/src/lib.rs:18,52-53,118-136`*

---

# Page: Snapshots, Refs and Resolution

# Snapshots, Refs and Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/commands/find.rs](crates/core/src/commands/find.rs)
- [crates/core/src/commands/find_tests.rs](crates/core/src/commands/find_tests.rs)
- [crates/core/src/commands/helpers.rs](crates/core/src/commands/helpers.rs)
- [crates/core/src/commands/helpers_ref_action_wait_tests.rs](crates/core/src/commands/helpers_ref_action_wait_tests.rs)
- [crates/core/src/commands/is_check.rs](crates/core/src/commands/is_check.rs)
- [crates/core/src/commands/query_tests.rs](crates/core/src/commands/query_tests.rs)
- [crates/core/src/commands/right_click_tests.rs](crates/core/src/commands/right_click_tests.rs)
- [crates/core/src/commands/screenshot.rs](crates/core/src/commands/screenshot.rs)
- [crates/core/src/commands/snapshot.rs](crates/core/src/commands/snapshot.rs)
- [crates/core/src/commands/snapshot_tests.rs](crates/core/src/commands/snapshot_tests.rs)

</details>



## Purpose and Scope
This page details the core engine mechanisms responsible for capturing accessibility tree snapshots, mapping elements to stable references (`ref_id`), strictly resolving references against live operating system windows, and executing element queries (`find`, `is`). It covers the interaction between command inputs, tree filtering options, the `RefStore` storage layer, and adapter resolution contracts.

---

## 1. Snapshot Building and Tree Options

Snapshot generation converts a platform-specific accessibility tree into a normalized, serializable representation while assigning short-lived reference IDs (e.g., `@e1`, `@e2`) to interactive nodes. 

Arguments controlling the snapshot configuration are structured in `SnapshotArgs`, which dictate depth limits, inclusion of bounding boxes, compact formatting, and skeleton observation modes (`[crates/core/src/commands/snapshot.rs:12-32]()`).

```rust
pub struct SnapshotArgs {
    pub app: Option<String>,
    pub window_id: Option<String>,
    pub max_depth: u8,
    pub include_bounds: bool,
    pub interactive_only: bool,
    pub compact: bool,
    pub surface: SnapshotSurface,
    pub skeleton: bool,
    pub root_ref: Option<String>,
    pub timeout_ms: Option<u64>,
    pub force_electron_a11y: bool,
}
```

The function `tree_options` translates `SnapshotArgs` into the platform-agnostic `TreeOptions` struct, applying skeleton depth clamping (`max_depth.min(3)`) when skeleton mode applies without a root reference (`[crates/core/src/commands/snapshot.rs:34-51]()`).

```
Title: Snapshot Building Data Flow
flowchart TD
    A["SnapshotArgs"] --> B["tree_options()"]
    B --> C{"root_ref present?"}
    C -->|Yes| D["snapshot_ref::run_from_ref_with_context()"]
    C -->|No| E{"wait_selector present?"}
    E -->|Yes| F["wait_selector::execute()"]
    E -->|No| G["snapshot::run_with_context()"]
    D --> H["format_snapshot_fields()"]
    F --> H
    G --> H
```
Sources: `[crates/core/src/commands/snapshot.rs:12-119]()`

---

## 2. Reference Storage and RefMap

When a snapshot is executed, the core engine constructs a `RefMap` associating generated reference IDs (`RefEntry`) with their underlying native objects, process identifiers, roles, identities, geometry bounds, and capabilities (`[crates/core/src/commands/right_click_tests.rs:103-146]()`). 

The `RefStore` persists these mappings so that subsequent mutation or inspection commands can reference previously observed elements via strings formatted as `@{snapshot_id}:{ref_name}`.

Sources: `[crates/core/src/commands/helpers.rs:1-12](), [crates/core/src/commands/right_click_tests.rs:103-146]()`

---

## 3. Strict Reference Resolution and Errors

To perform an action on a referenced element, the core engine resolves the saved reference via `resolve_ref_with_context` and `resolve_ref_within_deadline` (`[crates/core/src/commands/helpers.rs:38-67]()`).

```
Title: Reference Resolution Pipeline
flowchart TD
    A["Ref ID String '@snapshot:ref'"] --> B["load_ref_entry()"]
    B --> C["resolve_ref_within_deadline()"]
    C --> D["adapter.resolve_element_strict()"]
    D -->|Success| E["NativeHandle"]
    D -->|Failure| F["AdapterError (STALE_REF / AMBIGUOUS_TARGET)"]
```
Sources: `[crates/core/src/commands/helpers.rs:38-79]()`

Strict resolution queries the live OS accessibility tree using cached node properties (such as native identifiers, roles, and bounds hashes). If the underlying UI element has disappeared, moved beyond recognition, or maps to multiple conflicting handles, the adapter returns specific error codes:
- **`STALE_REF`**: The DOM/AX node associated with the reference entry no longer exists or has drifted out of validity.
- **`AMBIGUOUS_TARGET`**: Multiple elements match the reference descriptor during strict live lookup.

Sources: `[crates/core/src/commands/helpers.rs:38-79]()`

---

## 4. Element Queries: Find and Is Checks

### Find Queries
The `find` command locates elements matching specific criteria without necessarily assigning persistent refs. Arguments are partitioned into `FindFilterArgs` (role, name, description, native ID, value, text, exact match) and `FindSelectionArgs` (count, first, last, nth, limit) (`[crates/core/src/commands/find.rs:15-44]()`).

`locator_query_from_args` maps these inputs into a `LocatorQuery` and `IdentityPredicate` structure (`[crates/core/src/commands/find.rs:102-120]()`):

```rust
fn locator_query_from_args(args: &FindArgs) -> Result<LocatorQuery, AppError> {
    Ok(LocatorQuery {
        identity: IdentityPredicate {
            role: args.filter.role.clone(),
            name: args.filter.name.as_deref().map(search_text::normalize),
            description: args.filter.description.as_deref().map(search_text::normalize),
            native_id: args.filter.native_id.clone(),
            value: args.filter.value.as_deref().map(search_text::normalize),
        },
        has_text: args.filter.text.as_deref().map(search_text::normalize),
        exact: args.filter.exact,
        states: args.states.clone(),
        ..LocatorQuery::default()
    })
}
```

```
Title: Natural Language Space to Code Entity Space for Locator Queries
flowchart TD
    NL1["User Query: 'Find button named Submit'"] --> Code1["FindArgs"]
    Code1 --> Code2["locator_query_from_args()"]
    Code2 --> Code3["LocatorQuery / IdentityPredicate"]
    Code3 --> Code4["find::live::execute()"]
    Code4 --> Code5["AccessibilityNode Matcher"]
```
Sources: `[crates/core/src/commands/find.rs:15-120]()`

### Is Property Checks
The `is` command evaluates boolean properties on a referenced element (`Visible`, `Enabled`, `Checked`, `Focused`, `Expanded`, `Selected`) via `is_check::execute` (`[crates/core/src/commands/is_check.rs:26-92]()`). It attempts a live read via `adapter.get_live_state` and `adapter.get_element_bounds`, falling back to static attributes stored in the `RefEntry` if live observation is unavailable.

Sources: `[crates/core/src/commands/is_check.rs:26-92]()`

---

# Page: Actions and Actionability

# Actions and Actionability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/actionability/mod.rs](crates/core/src/actionability/mod.rs)
- [crates/core/src/commands/check.rs](crates/core/src/commands/check.rs)
- [crates/core/src/commands/clear.rs](crates/core/src/commands/clear.rs)
- [crates/core/src/commands/click.rs](crates/core/src/commands/click.rs)
- [crates/core/src/commands/collapse.rs](crates/core/src/commands/collapse.rs)
- [crates/core/src/commands/double_click.rs](crates/core/src/commands/double_click.rs)
- [crates/core/src/commands/execute_by_ref.rs](crates/core/src/commands/execute_by_ref.rs)
- [crates/core/src/commands/execute_by_ref_tests.rs](crates/core/src/commands/execute_by_ref_tests.rs)
- [crates/core/src/commands/expand.rs](crates/core/src/commands/expand.rs)
- [crates/core/src/commands/focus.rs](crates/core/src/commands/focus.rs)
- [crates/core/src/commands/right_click.rs](crates/core/src/commands/right_click.rs)
- [crates/core/src/commands/scroll.rs](crates/core/src/commands/scroll.rs)
- [crates/core/src/commands/scroll_to.rs](crates/core/src/commands/scroll_to.rs)
- [crates/core/src/commands/select.rs](crates/core/src/commands/select.rs)
- [crates/core/src/commands/set_value.rs](crates/core/src/commands/set_value.rs)
- [crates/core/src/commands/toggle.rs](crates/core/src/commands/toggle.rs)
- [crates/core/src/commands/triple_click.rs](crates/core/src/commands/triple_click.rs)
- [crates/core/src/commands/type_text.rs](crates/core/src/commands/type_text.rs)
- [crates/core/src/commands/uncheck.rs](crates/core/src/commands/uncheck.rs)
- [crates/ffi/src/commands/execute_by_ref.rs](crates/ffi/src/commands/execute_by_ref.rs)

</details>



## Purpose and Scope
This page details the implementation of desktop user interface actions (`click`, `right_click`, `type_text`, `set_value`, `select`, `scroll`, etc.) within `agent-desktop-core` and its FFI boundary. It covers the canonical ref-action pipeline (`execute_by_ref`), actionability preflight gates, auto-wait retry loops, strict element resolution, hit testing, and structured reporting via `OperationReport`.

---

## 1. Action Command Implementations

Action commands are exposed as modules under `agent_desktop_core::commands`. Each module builds an appropriate `Action` variant, associates an interaction policy, and delegates execution to `execute_ref_action_with_context`.

- **`click`**: Dispatches a standard primary pointer click [crates/core/src/commands/click.rs:1-16]().
- **`right_click`**: Dispatches a secondary/context menu click using `Action::RightClick` [crates/core/src/commands/right_click.rs:1-18]().
- **`type_text`**: Validates text length against `MAX_TEXT_LEN` (10,000 characters) and computes a character-proportional timeout budget via `default_timeout_ms` [crates/core/src/commands/type_text.rs:1-50]().
- **`set_value`**: Sets element value properties directly without synthetic keyboard events when supported by the underlying platform accessibility provider [crates/core/src/commands/set_value.rs:1-31]().
- **`select`**: Enforces pointer capabilities if the request policy resolves to `Headed`, then dispatches `Action::Select` [crates/core/src/commands/select.rs:1-37]().
- **`scroll`**: Packages scrolling direction and integer amounts into `Action::Scroll` [crates/core/src/commands/scroll.rs:1-32]().

```mermaid
graph TD
    subcode ["Command Modules"]
    CLI["CLI / FFI Input"] --> ClickMod["crates/core/src/commands/click.rs"]
    CLI --> TypeMod["crates/core/src/commands/type_text.rs"]
    CLI --> SetMod["crates/core/src/commands/set_value.rs"]
    CLI --> ScrollMod["crates/core/src/commands/scroll.rs"]
    
    ClickMod --> Helper["crates/core/src/commands/helpers.rs"]
    TypeMod --> Helper
    SetMod --> Helper
    ScrollMod --> Helper
```
Sources: [crates/core/src/commands/click.rs:1-16](), [crates/core/src/commands/right_click.rs:1-18](), [crates/core/src/commands/type_text.rs:1-50](), [crates/core/src/commands/set_value.rs:1-31](), [crates/core/src/commands/select.rs:1-37](), [crates/core/src/commands/scroll.rs:1-32]()

---

## 2. The Ref-Action Pipeline (`execute_by_ref`)

The core execution path for element-targeted actions is anchored by `crates/core/src/commands/execute_by_ref.rs` and exposed to C clients via `crates/ffi/src/commands/execute_by_ref.rs`.

The pipeline enforces the following flow:
1. **Ref Resolution**: Loads the `RefStore`, looks up the snapshot-qualified ref ID (`@<snapshot_id>:eN`), and retrieves the corresponding `RefEntry`. Bare `@eN` refs are rejected with `INVALID_ARGS`.
2. **Policy Joining**: Combines the action's base interaction policy (`Action::base_interaction_policy()`) with the caller-supplied `InteractionPolicy` using `InteractionPolicy::join`. Semantic actions like `TypeText` default to strict headless, while explicit `PressKey` defaults to focus fallback.
3. **Strict Element Resolution**: Resolves the reference against the live OS accessibility tree up to the specified timeout deadline.
4. **Actionability Preflight & Dispatch**: Executes the action via the platform adapter's `ActionOps` and `ObservationOps` traits.

```mermaid
graph TD
    subcode ["Ref-Action Pipeline"]
    Call["execute_with_timeout()"] --> Policy["InteractionPolicy::join()"]
    Policy --> RefStore["RefStore & RefMap Lookup"]
    RefStore --> Resolve["PlatformAdapter::resolve_element_strict()"]
    Resolve --> Gate["Actionability Preflight Gate"]
    Gate --> Dispatch["ActionOps::execute_action()"]
```
Sources: [crates/core/src/commands/execute_by_ref.rs:1-62](), [crates/ffi/src/commands/execute_by_ref.rs:1-72](), [crates/core/src/commands/execute_by_ref_tests.rs:1-215]()

---

## 3. Actionability Gates and Auto-Wait

Before an action is dispatched to a resolved native handle, the engine verifies that the target element is actionable (e.g., enabled, visible, not offscreen, and possessing the required capabilities). 

- **Auto-Wait Budget**: The timeout argument controls how long the engine retries resolution and actionability checks when an element is temporarily stale or unready. A timeout of `0` normalizes to a single attempt with no retry budget [crates/core/src/commands/execute_by_ref_tests.rs:180-204]().
- **Retryable Errors**: Errors such as `STALE_REF` during live observation return retryable status flags, allowing the polling loop to continue until the deadline expires or the element stabilizes.

```mermaid
graph TD
    subcode ["Actionability and Auto-Wait Loop"]
    Start["Begin Action Request"] --> CheckDeadline{"Deadline Expired?"}
    CheckDeadline -- Yes --> Err["Return STALE_REF / TIMEOUT"]
    CheckDeadline -- No --> Resolve["resolve_element_strict()"]
    Resolve -- Err (Retryable) --> Wait["Poll Interval Backoff"]
    Wait --> CheckDeadline
    Resolve -- Ok --> Gate["Evaluate Actionability Gates"]
    Gate -- Not Ready --> Wait
    Gate -- Ready --> Exec["Execute Action via Adapter"]
```
Sources: [crates/core/src/commands/execute_by_ref_tests.rs:1-215]()

---

## 4. Hit Testing and Point Resolution

Actions that rely on coordinate-based interaction or point validation interact with hit-testing logic defined in command helpers and adapter observation ops.

- **Pointer Requirements**: Commands like `Select` or pointer-driven clicks verify that the underlying platform adapter exposes valid input operations and pointer capabilities (`require_pointer_capability`) [crates/core/src/commands/select.rs:1-37]().
- **Verified Points**: Action requests carry an optional `verified_point` field established during strict element resolution, ensuring synthetic cursor events land precisely within the bounding box of the resolved accessibility node.

```mermaid
graph TD
    subcode ["Hit Testing and Pointer Routing"]
    Req["ActionRequest"] --> PolicyCheck{Policy is Headed?}
    PolicyCheck -- Yes --> Cap["require_pointer_capability()"]
    Cap --> HitTest["Calculate Bounding Box & Center Point"]
    PolicyCheck -- No --> Direct["Direct AX API Dispatch"]
    HitTest --> NativeInput["Platform Input Dispatch"]
```
Sources: [crates/core/src/commands/select.rs:1-37](), [crates/core/src/commands/execute_by_ref.rs:1-62]()

---

## 5. OperationReport and Execution Results

Actions return serialized JSON envelopes containing execution status, metadata, and diagnostic reports.

- **Dispatch-Before-Serialize**: Actions are fully dispatched and side effects are committed before the result JSON is serialized, preventing state divergence if serialization encounters anomalous failures [crates/ffi/src/commands/execute_by_ref.rs:1-72]().
- **Error Envelopes**: Command-level errors (such as `STALE_REF` or `AMBIGUOUS_TARGET`) populate structured error JSON envelopes while correctly maintaining memory ownership contracts across the FFI boundary.

```mermaid
graph TD
    subcode ["Operation Report Lifecycle"]
    ActionExec["ActionOps::execute_action()"] --> Result["ActionResult / AdapterError"]
    Result -- Success --> Envelope["Build JSON Success Envelope"]
    Result -- Failure --> ErrEnvelope["Build Error JSON Envelope (STALE_REF / AMBIGUOUS_TARGET)"]
    Envelope --> Out["Return to CLI / FFI Pointer (*out)"]
    ErrEnvelope --> Out
```
Sources: [crates/ffi/src/commands/execute_by_ref.rs:1-72](), [crates/core/src/commands/execute_by_ref_tests.rs:1-215]()

---

# Page: Waiting and Synchronization

# Waiting and Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/guides/waiting.mdx](apps/docs/content/docs/guides/waiting.mdx)
- [crates/core/src/adapter/test_support.rs](crates/core/src/adapter/test_support.rs)
- [crates/core/src/commands/mod.rs](crates/core/src/commands/mod.rs)
- [crates/core/src/commands/wait.rs](crates/core/src/commands/wait.rs)
- [crates/core/src/commands/wait_resolution_tests.rs](crates/core/src/commands/wait_resolution_tests.rs)
- [crates/core/src/commands/wait_scenario_count_tests.rs](crates/core/src/commands/wait_scenario_count_tests.rs)
- [crates/core/src/commands/wait_scenario_menu_tests.rs](crates/core/src/commands/wait_scenario_menu_tests.rs)
- [crates/core/src/commands/wait_scenario_tests.rs](crates/core/src/commands/wait_scenario_tests.rs)
- [crates/core/src/commands/wait_selector.rs](crates/core/src/commands/wait_selector.rs)
- [crates/core/src/commands/wait_selector_inherited_deadline_tests.rs](crates/core/src/commands/wait_selector_inherited_deadline_tests.rs)
- [crates/core/src/commands/wait_selector_tests.rs](crates/core/src/commands/wait_selector_tests.rs)
- [crates/core/src/commands/wait_timeout.rs](crates/core/src/commands/wait_timeout.rs)
- [crates/macos/src/adapter.rs](crates/macos/src/adapter.rs)

</details>



## Purpose and Scope

This page documents the waiting and synchronization subsystem within `agent-desktop-core` (`crates/core/src/commands/wait.rs`), which provides non-blocking, polled observation of desktop application state changes. It covers the various wait command modes (`sleep`, `element`, `window`, `text`, `menu`, `notification`, and `event`), time-budget management via `Deadline`, retryable poll error handling, and specialized selector waits (`crates/core/src/commands/wait_selector.rs`).

---

## 1. Wait Modes and Dispatch Architecture

The core engine exposes a unified `execute` function for waiting operations, driven by `WaitArgs` and parsed into specific `WaitMode` handlers. 

### Data Structures and Entry Points
* `WaitArgs`: Configures the active mode, predicates, total timeout (`timeout_ms`), and optional target application scope [crates/core/src/commands/wait.rs:25-30]().
* `WaitModeArgs`: Holds optional parameters for different wait targets (milliseconds, element references, window titles, text strings, surface states, events, and window IDs) [crates/core/src/commands/wait.rs:32-41]().
* `execute`: Inspects the requested mode and branches to specialized synchronization logic [crates/core/src/commands/wait.rs:51-107]().

```mermaid
graph TD
    A["WaitArgs"] --> B["WaitMode::from_args"]
    B --> C["execute() crates/core/src/commands/wait.rs"]
    C --> D1["WaitMode::Sleep -> std::thread::sleep"]
    C --> D2["WaitMode::Menu -> wait_for_menu()"]
    C --> D3["WaitMode::Window -> wait_for_window()"]
    C --> D4["WaitMode::Element -> wait_for_element()"]
    C --> D5["WaitMode::Text -> wait_for_text()"]
    C --> D6["WaitMode::Event -> wait_for_event()"]
    C --> D7["WaitMode::Notification -> wait_for_notification()"]
```
*Sources: [crates/core/src/commands/wait.rs:25-107]()*.

---

## 2. Polling Loops, Deadlines, and Synchronization

Timeouts and polling intervals are tightly controlled using `crate::Deadline` and `WaitScheduler`.

### Window Polling
`wait_for_window` runs a continuous polling loop bounded by an absolute `Deadline` [crates/core/src/commands/wait.rs:142-187](). It queries available windows via `adapter.list_windows(&filter, deadline)` [crates/core/src/commands/wait.rs:161](). If a window title matches, it immediately returns elapsed timing and window metadata [crates/core/src/commands/wait.rs:163-166](). Otherwise, it sleeps for a fraction of the remaining deadline (up to 100 ms) before retrying [crates/core/src/commands/wait.rs:187]().

```mermaid
graph TD
    A["wait_for_window()"] --> B{"deadline.is_expired()?"}
    B -- Yes --> C["wait_timeout::window()"]
    B -- No --> D["adapter.list_windows()"]
    D -- Match Found --> E["Return Success (elapsed_ms, win)"]
    D -- No Match --> F["Sleep min(remaining, 100ms)"]
    F --> B
    D -- Retryable Error --> G["Record last_error"]
    G --> F
```
*Sources: [crates/core/src/commands/wait.rs:136-189](), [crates/core/src/commands/wait_selector.rs:35-133]()*.

---

## 3. Selector Waits and Materialization

Advanced waiting scenarios (such as waiting for elements matching complex selectors) are handled by `crates/core/src/commands/wait_selector.rs`. 

### Key Components
* `WaitSelectorInput`: Defines query strings, target application scope, window identifiers, tree options, and timeouts [crates/core/src/commands/wait_selector.rs:19-26]().
* `observe_selector`: Resolves window constraints and queries live accessibility trees [crates/core/src/commands/wait_selector.rs:180-195]().
* `timeout_response` / `persist_last_built`: When a timeout occurs, a diagnostic snapshot is built and saved via `RefStore::save_new_snapshot_detached` to ensure lock acquisition even under expired inherited deadlines [crates/core/src/commands/wait_selector.rs:135-178]().

```mermaid
graph TD
    A["wait_selector::execute()"] --> B["query::validate_selector()"]
    B --> C["WaitScheduler::new()"]
    C --> D{"Loop: observe_selector()"}
    D -- Match & Present --> E["build_materialization()"]
    E -- Success --> F["materialized_response()"]
    E -- Incomplete/Error --> G["Record last_error / last_built"]
    D -- Timeout / Expired --> H["timeout_response()"]
    H --> I["persist_last_built() -> SnapshotRefStore"]
    H --> J["wait_timeout::selector()"]
```
*Sources: [crates/core/src/commands/wait_selector.rs:28-165]()*.

---

## 4. Retryable Poll Errors and Error Recovery

During polling loops, transient adapter errors are captured rather than terminating the wait prematurely.

* **Retryable Error Categories**: Errors such as `AMBIGUOUS_TARGET`, `TIMEOUT`, `APP_NOT_FOUND`, or transient resolution failures are caught during element and window polling [crates/core/src/commands/wait_resolution_tests.rs:142-182]().
* **Process Exit Detection**: Menu waits against terminated processes invoke `with_exited_process_state` to diagnose process exit status instead of triggering standard reference failures [crates/core/src/commands/wait.rs:126-131](), [crates/core/src/commands/wait_scenario_menu_tests.rs:104-125]().
* **Diagnostic Payload Enrichment**: Timeout errors generated by `wait_timeout` modules enrich error responses with `last_observed` tree states, counts, and matched window titles to aid agent debugging [crates/core/src/commands/wait_scenario_tests.rs:141-197]().

```rust
// Example error classification logic in selector polling loops
Err(err) if err.code() == ErrorCode::Timeout.as_str()
    || is_transient_poll_error(&err)
    || is_target_gone_error(&err) =>
{
    last_error = Some(poll_error_json(&err));
}
```
*Sources: [crates/core/src/commands/wait_selector.rs:70-76](), [crates/core/src/commands/wait_resolution_tests.rs:142-206]()*.

---

# Page: Pointer, Drag and Cursor Overlay Core

# Pointer, Drag and Cursor Overlay Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/changelog.mdx](apps/docs/content/docs/changelog.mdx)
- [apps/docs/content/docs/ffi/api.mdx](apps/docs/content/docs/ffi/api.mdx)
- [apps/docs/content/docs/ffi/build-and-link.mdx](apps/docs/content/docs/ffi/build-and-link.mdx)
- [apps/docs/content/docs/ffi/index.mdx](apps/docs/content/docs/ffi/index.mdx)
- [apps/docs/content/docs/ffi/meta.json](apps/docs/content/docs/ffi/meta.json)
- [apps/docs/content/docs/ffi/ownership-and-threading.mdx](apps/docs/content/docs/ffi/ownership-and-threading.mdx)
- [apps/docs/content/docs/guides/batch.mdx](apps/docs/content/docs/guides/batch.mdx)
- [apps/docs/content/docs/guides/chromium-and-electron.mdx](apps/docs/content/docs/guides/chromium-and-electron.mdx)
- [apps/docs/content/docs/guides/headed-mode.mdx](apps/docs/content/docs/guides/headed-mode.mdx)
- [apps/docs/content/docs/guides/meta.json](apps/docs/content/docs/guides/meta.json)
- [crates/core/src/commands/drag.rs](crates/core/src/commands/drag.rs)
- [crates/core/src/commands/drag_occlusion_retry_tests.rs](crates/core/src/commands/drag_occlusion_retry_tests.rs)
- [crates/core/src/commands/drag_retry_tests.rs](crates/core/src/commands/drag_retry_tests.rs)
- [crates/core/src/commands/drag_tests.rs](crates/core/src/commands/drag_tests.rs)
- [crates/core/src/commands/drag_wait_scope_tests.rs](crates/core/src/commands/drag_wait_scope_tests.rs)
- [crates/core/src/commands/hover_preflight_tests.rs](crates/core/src/commands/hover_preflight_tests.rs)
- [crates/core/src/commands/hover_tests.rs](crates/core/src/commands/hover_tests.rs)
- [crates/core/src/commands/pointer_action_tests.rs](crates/core/src/commands/pointer_action_tests.rs)
- [crates/core/src/commands/pointer_single_shot_tests.rs](crates/core/src/commands/pointer_single_shot_tests.rs)
- [crates/core/src/cursor_overlay/mod.rs](crates/core/src/cursor_overlay/mod.rs)
- [crates/core/src/cursor_overlay/routing_tests.rs](crates/core/src/cursor_overlay/routing_tests.rs)
- [crates/core/src/cursor_overlay/submit.rs](crates/core/src/cursor_overlay/submit.rs)
- [src/cli_args/drag.rs](src/cli_args/drag.rs)

</details>



## Purpose and Scope
This document details the platform-agnostic core logic for pointer movements, drag-and-drop operations, headed versus headless input validation policies, and cursor overlay instruction routing/submission within `agent-desktop-core`. It bridges high-level command intentions with the internal Rust abstractions in `crates/core/src/commands/drag.rs` and `crates/core/src/cursor_overlay/submit.rs`.

---

## 1. Pointer & Drag Command Pipeline (`drag.rs`)

Drag operations are managed via `DragArgs`, which configure two endpoints (`from` and `to`), optional timing controls (`duration_ms`, `drop_delay_ms`, `timeout_ms`), and window verification scopes (`WaitForScope`) [crates/core/src/commands/drag.rs:37-44]().

```mermaid
graph TD
    A["CLI Drag Request"] --> B["crates/core/src/commands/drag.rs::execute"]
    B --> C["Require Cursor Policy & Adapter Pointer Capability"]
    C --> D["crates/core/src/commands/pointer_action.rs::wait_for_point_with_deadline"]
    D --> E["crates/core/src/commands/pointer_action.rs::focus_point_under_lease"]
    E --> F["Resolve Source & Destination Points under InteractionLease"]
    F --> G["crates/core/src/cursor_overlay/submit.rs::submit_travel"]
    G --> H["crates/core/src/cursor_overlay/submit.rs::submit_drag"]
    H --> I["PlatformAdapter::drag"]
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for drag execution and overlay integration.*

Sources: `crates/core/src/commands/drag.rs:37-148]`, `crates/core/src/cursor_overlay/submit.rs:28-98]()`.

---

## 2. Headed vs Headless Input Execution

Agent-desktop executes ref actions headless by default. Pointer and drag commands require explicit headed mode authorization via the global `--headed` flag because they involve physical OS focus changes and mouse manipulations [apps/docs/content/docs/guides/headed-mode.mdx:7-19]().

- **Policy Preflight:** Commands like `drag`, `hover`, and mouse interactions invoke `require_cursor_policy(context, "drag")`, which inspects whether the command context is headed [crates/core/src/commands/drag.rs:51](). If headless, it aborts early with `POLICY_DENIED` [apps/docs/content/docs/guides/headed-mode.mdx:64-74]().
- **Interaction Leases:** Validated physical actions acquire an `InteractionLease` from the platform adapter (`adapter.acquire_interaction_lease(deadline)`) to serialize mutations across processes for the current user [crates/core/src/commands/drag.rs:75]().
- **Delivery Semantics:** Physical actions generate unverified delivery outcomes (`delivered_unverified`) because modern window servers rarely provide synchronous round-trip proof for synthesized OS mouse events [crates/core/src/commands/drag.rs:175]() [apps/docs/content/docs/guides/headed-mode.mdx:29]().

Sources: `crates/core/src/commands/drag.rs:51-75]`, `apps/docs/content/docs/guides/headed-mode.mdx:7-29]`.

---

## 3. Cursor Overlay Routing and Submission Core (`submit.rs`)

The cursor overlay subsystem controls visual debug rendering (cursors, ripples, highlights) via Unix sockets managed by platform-specific helpers. The core engine constructs `CursorOverlayInstruction` payloads and submits them through `PlatformAdapter::update_cursor_overlay` [crates/core/src/cursor_overlay/submit.rs:38-177]().

```mermaid
graph TD
    A["Cursor Action Event"] --> B["crates/core/src/cursor_overlay/submit.rs::send"]
    B --> C{"CommandContext::is_multi_agent"}
    C -- "Ordinary Session" --> D["Default Socket / agent_id: None"]
    C -- "Multi-Agent Session" --> E["Per-Agent Socket / agent_id: Some(agent_id)"]
    D --> F["PlatformAdapter::update_cursor_overlay"]
    E --> F
    F --> G["Unix Socket Protocol / OS Renderer"]
```
*Diagram 2: Cursor Overlay Routing Data Flow differentiating ordinary vs multi-agent session destinations.*

### Key Submission Functions
- `submit_travel`: Moves the cursor icon to the departure point prior to action engagement, conditionally attaching the pointer image if configured [crates/core/src/cursor_overlay/submit.rs:28-47]().
- `submit_drag`: Initiates drag trajectory visualization by setting `CursorPhase::Drag` and threading the source point (`drag_from`) [crates/core/src/cursor_overlay/submit.rs:79-98]().
- `submit_drag_effect`: Triggers post-drop visual feedback (such as a ripple or completion flash) upon successful delivery [crates/core/src/cursor_overlay/submit.rs:100-115]().
- `cancel_drag`: Issues a hidden state control instruction to the active renderer socket to clear orphan cursor overlays [crates/core/src/cursor_overlay/submit.rs:117-129]().
- `dispatch_mouse_event_with_cursor`: Coordinates compound mouse flows by executing pre-travel animation, invoking `adapter.mouse_event`, and finalizing with effect phase animations [crates/core/src/cursor_overlay/submit.rs:180-201]().

Sources: `crates/core/src/cursor_overlay/submit.rs:28-201]`, `crates/core/src/cursor_overlay/routing_tests.rs:73-137]()`.

---

# Page: System, Apps, Windows and Notifications

# System, Apps, Windows and Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/commands/dismiss_notification.rs](crates/core/src/commands/dismiss_notification.rs)
- [crates/core/src/commands/focus_window.rs](crates/core/src/commands/focus_window.rs)
- [crates/core/src/commands/launch.rs](crates/core/src/commands/launch.rs)
- [crates/core/src/commands/list_apps.rs](crates/core/src/commands/list_apps.rs)
- [crates/core/src/commands/list_notifications.rs](crates/core/src/commands/list_notifications.rs)
- [crates/core/src/commands/list_surfaces.rs](crates/core/src/commands/list_surfaces.rs)
- [crates/core/src/commands/notification_action.rs](crates/core/src/commands/notification_action.rs)
- [crates/macos/src/system/cursor_overlay/child.rs](crates/macos/src/system/cursor_overlay/child.rs)
- [crates/macos/src/system/cursor_overlay/child_tests.rs](crates/macos/src/system/cursor_overlay/child_tests.rs)
- [crates/macos/src/system/cursor_overlay/cursor_overlay_bridge.m](crates/macos/src/system/cursor_overlay/cursor_overlay_bridge.m)
- [skills/agent-desktop/references/commands-system.md](skills/agent-desktop/references/commands-system.md)

</details>



## Purpose and Scope

This section covers the core engine implementation for system-level operations, application lifecycle management, OS window manipulation, accessibility surface discovery, clipboard interactions, notification subsystems, and headed cursor overlay integration. These commands bridge high-level agent intents to low-level platform adapter operations across macOS, Windows, and Linux.

Sources: `skills/agent-desktop/references/commands-system.md:1-91`()

---

## Application Lifecycle and Inventory Commands

The application lifecycle engine provides robust controls for launching applications (`launch`), terminating them (`close-app`), and inventorying running graphical user interfaces (`list-apps`).

### Launch Execution (`launch`)

The `launch` command is coordinated by `crates/core/src/commands/launch.rs` [crates/core/src/commands/launch.rs:19-56](). It validates timeout parameters, parses command arguments, checks for DevTools (CDP) port conflicts, and manages process startup semantics.

When `--cdp` is passed, `launch` intercepts conflicting remote debugging switches (`crates/core/src/commands/launch.rs:99-121`()) and verifies that target applications are not already running without an active debugging port (`crates/core/src/commands/launch.rs:130-154`()).

```mermaid
graph TD
    A["CLIInput"] -->|"--cdp flag"| B["launch::execute"]
    B -->|reject_conflicting_cdp_switch| C["LaunchOptions"]
    B -->|reject_if_already_running| D["PlatformAdapter::launch_app"]
    D -->|Verify Endpoint| E["LaunchResult"]
    
    subgraph "Code Entity Space"
    B
    C
    D
    E
    end
```
Sources: `crates/core/src/commands/launch.rs:19-154`()

### Application Inventory (`list-apps`)

Application discovery queries running UI processes through `crates/core/src/commands/list_apps.rs` [crates/core/src/commands/list_apps.rs:9-25](). It delegates inventory collection to `PlatformAdapter::query_app_inventory` and returns structured JSON containing PIDs, bundle identifiers, and presentation kinds.

```mermaid
graph TD
    A["UserCommand:list-apps"] -->|ListAppsArgs| B["list_apps::execute"]
    B -->|query_app_inventory| C["PlatformAdapter"]
    C -->|AppInventory| D["JSONOutput"]

    subgraph "Code Entity Space"
    B
    C
    end
```
Sources: `crates/core/src/commands/list_apps.rs:1-25`()

---

## Window Management Subsystem

Window commands manage OS-level window states, focusing, bounds, and layout geometry. 

### Focusing Windows (`focus-window`)

The `focus-window` command is implemented in `crates/core/src/commands/focus_window.rs` [crates/core/src/commands/focus_window.rs:12-49](). It queries available windows via the platform adapter, filters candidates by window identifier, title, or application name, and resolves ambiguity using `window_lookup::select_window`. Once a unique window is resolved, it acquires an interaction lease and enforces window focus.

```mermaid
graph TD
    A["UserCommand:focus-window"] -->|FocusWindowArgs| B["focus_window::execute"]
    B -->|adapter.list_windows| C["WindowFilter"]
    B -->|select_window| D["WindowCandidate"]
    D -->|focus_and_confirm| E["PlatformAdapter"]

    subgraph "Code Entity Space"
    B
    C
    D
    E
    end
```
Sources: `crates/core/src/commands/focus_window.rs:1-49`()

---

## Surface Querying

Surfaces represent distinct rendering layers or windows associated with an application process.

### Listing Surfaces (`list-surfaces`)

The `list-surfaces` command is handled in `crates/core/src/commands/list_surfaces.rs` [crates/core/src/commands/list_surfaces.rs:8-15](). It resolves the target application PID and queries the platform adapter for active surfaces.

Sources: `crates/core/src/commands/list_surfaces.rs:1-15`()

---

## Notification Subsystem

The notification subsystem drives native OS notification centers (macOS Notification Center, Windows Action Center, and GNOME Shell message lists).

### Listing and Filtering Notifications

`list-notifications` queries active notifications using a `NotificationFilter` structure. It is implemented in `crates/core/src/commands/list_notifications.rs` [crates/core/src/commands/list_notifications.rs:10-30]().

Sources: `crates/core/src/commands/list_notifications.rs:1-30`()

### Dismissing Notifications

The `dismiss-notification` command (`crates/core/src/commands/dismiss_notification.rs:11-32`()) enforces identity validation and invokes `PlatformAdapter::dismiss_notification` under an interaction lease.

Sources: `crates/core/src/commands/dismiss_notification.rs:1-32`()

### Triggering Notification Actions

`notification-action` (`crates/core/src/commands/notification_action.rs:11-30`()) executes specific action buttons or links associated with a notification index.

Sources: `crates/core/src/commands/notification_action.rs:1-30`()

---

## macOS Headed Cursor Overlay Architecture

On macOS, visual cursor movements and click ripples are rendered by a decoupled child process running an Objective-C CoreGraphics bridge.

### Child Process Control Flow

`crates/macos/src/system/cursor_overlay/child.rs` [crates/macos/src/system/cursor_overlay/child.rs:28-36]() initializes the child runtime from environment markers and listens for control commands over a local Unix domain socket.

```mermaid
graph TD
    A["entry_from_env"] -->|CheckMarker| B["run"]
    B -->|read_control| C["OverlayState"]
    C -->|UnixListener::bind| D["EventLoop"]
    D -->|handle| E["bridge::apply_style"]

    subgraph "Code Entity Space"
    A
    B
    C
    D
    E
    end
```
Sources: `crates/macos/src/system/cursor_overlay/child.rs:28-124`()

### Objective-C Bridge Integration

The cursor overlay rendering bridge (`crates/macos/src/system/cursor_overlay/cursor_overlay_bridge.m`) manages low-level CoreGraphics windows, animations, drag polling (`ADDragPoll`), and cursor icon styling (`ADTintPointer`).

Sources: `crates/macos/src/system/cursor_overlay/cursor_overlay_bridge.m:58-140`()

---

# Page: CLI Binary and Dispatch

# CLI Binary and Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/mod.rs](src/cli/mod.rs)
- [src/cli/root.rs](src/cli/root.rs)
- [src/cli/wait_for_cli_tests.rs](src/cli/wait_for_cli_tests.rs)
- [src/dispatch/system.rs](src/dispatch/system.rs)
- [src/main.rs](src/main.rs)

</details>



The `src/` directory houses the `agent-desktop` CLI binary. It acts as the primary user-facing orchestration layer, accepting command-line arguments, parsing them via `clap`, enforcing security policies, routing commands through session and batch contexts, communicating with the underlying native platform adapters, and managing auxiliary features like the private command host and visual debugging.

## High-Level Architecture

The following diagram illustrates how user requests flow from natural language command execution through CLI parsing, dispatch routing, policy validation, and core execution:

```mermaid
graph TD
    User[""User / AI Agent Invocation""] --> Cli[""Cli Parser src/cli/root.rs""]
    Cli --> Subcommands[""Commands Enum src/cli/mod.rs""]
    Subcommands --> Dispatch[""run() / execute() src/main.rs""]
    Dispatch --> Policy[""CommandPolicy Preflight src/command_policy.rs""]
    Dispatch --> Host[""command_host Process src/command_host.rs""]
    Dispatch --> Batch[""Batch Engine src/batch.rs""]
    Dispatch --> Core[""agent-desktop-core PlatformAdapter""]
```

Sources: `[src/main.rs:1-190]`, `[src/cli/root.rs:1-43]`, `[src/cli/mod.rs:1-155]()`

---

## CLI Argument Surface and Contracts

The command-line interface is structured around a root `Cli` struct and a comprehensive `Commands` subcommand enum. Argument definitions reside in `src/cli/` and `src/cli_args/`, defining global options (such as `--trace`, `--visual-debug`, and session identities) alongside fine-grained command flags for actions, navigation, system inspection, and waiting semantics. Contract tests ensure that help text formatting, argument constraints, and error summaries remain stable and free of drift.

For details, see [CLI Argument Surface and Contracts](#3.1).

Sources: `[src/cli/root.rs:1-43]`, `[src/cli/mod.rs:1-155]`, `[src/cli/wait_for_cli_tests.rs:1-209]()`

---

## Dispatch, Policy and Batch Execution

Once arguments are successfully parsed, the execution engine routes commands to the active session and platform adapter via `execute()` and `execute_with_deadline()`. Prior to execution, `CommandPolicy` preflight checks evaluate security constraints and state requirements (such as restricting certain physical mouse interactions to headed mode). The batch subsystem processes arrays of commands with transactional stop-on-error semantics, while the cursor overlay lifecycle manages visual feedback during pointer interactions.

For details, see [Dispatch, Policy and Batch Execution](#3.2).

Sources: `[src/main.rs:89-190]`, `[src/dispatch/system.rs:1-75]()`

---

## Command Host and Visual Debug

Operating system accessibility APIs often require process-local reference retention to maintain valid handles to native UI elements. On macOS, the private `command_host` module manages a background process and socket protocol to retain native AX objects across command invocations. In parallel, the `visual_debug` module provides option validation and diagnostic utilities for tracing agent actions visually.

For details, see [Command Host and Visual Debug](#3.3).

Sources: `[src/main.rs:35-72]`, `[src/cli/root.rs:21-22]()`

---

# Page: CLI Argument Surface and Contracts

# CLI Argument Surface and Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/commands/press.rs](crates/core/src/commands/press.rs)
- [crates/core/src/commands/press_tests.rs](crates/core/src/commands/press_tests.rs)
- [crates/core/src/commands/press_window_tests.rs](crates/core/src/commands/press_window_tests.rs)
- [crates/core/src/commands/wait_element.rs](crates/core/src/commands/wait_element.rs)
- [crates/core/src/commands/wait_element_tests.rs](crates/core/src/commands/wait_element_tests.rs)
- [skills/agent-desktop/references/commands-interaction.md](skills/agent-desktop/references/commands-interaction.md)
- [src/cli/contract_tests.rs](src/cli/contract_tests.rs)
- [src/cli/doc_literal_drift_tests.rs](src/cli/doc_literal_drift_tests.rs)
- [src/cli_args/actions.rs](src/cli_args/actions.rs)
- [src/dispatch/keyboard_mouse.rs](src/dispatch/keyboard_mouse.rs)

</details>



## Purpose and Scope
This page documents the CLI argument surface, structure of `src/cli` and `src/cli_args`, subcommand parsing configurations, help text rules, and the integration of doc-literal drift and contract tests. The CLI maps user invocation text into core domain commands via `clap` argument structures and typed dispatch functions.

---

## 1. Structure of `src/cli` and `src/cli_args`

The CLI interface layer is divided between command-line routing modules under `src/cli` and strongly typed argument definitions under `src/cli_args`. 

`src/cli_args/actions.rs` defines structural parsers like `TypeArgs`, `SetValueArgs`, `SelectArgs`, `ScrollArgs`, `PressArgs`, `KeyComboArgs`, and `HoverArgs` using `clap::Parser` and `serde::Deserialize` with `#[serde(deny_unknown_fields)]` [src/cli_args/actions.rs:24-25](). Default values for options such as scroll amounts, mouse buttons, click counts, and timeout metrics are implemented via helper functions [src/cli_args/actions.rs:4-22]().

Dispatch routines such as `src/dispatch/keyboard_mouse.rs` translate these parsed structures into core domain types (e.g., `press_command::PressArgs`, `hover_command::HoverArgs`) before invoking platform adapter logic [src/dispatch/keyboard_mouse.rs:20-185]().

```mermaid
graph TD
    User["User CLI Invocation"] --> Parser["Cli / Commands (src/cli)"]
    Parser --> Args["Typed Structs (src/cli_args/actions.rs)"]
    Args --> Dispatch["Dispatch Routing (src/dispatch/keyboard_mouse.rs)"]
    Dispatch --> CoreCmd["Core Execution (crates/core/src/commands/press.rs)"]

    subgraph "Natural Language Space"
        User
    end

    subgraph "Code Entity Space"
        Parser
        Args
        Dispatch
        CoreCmd
    end
```
*Diagram 1: Bridge from invocation terms to CLI parsing (`src/cli_args/actions.rs`), dispatch (`src/dispatch/keyboard_mouse.rs`), and core execution (`crates/core/src/commands/press.rs`).*

Sources: `src/cli_args/actions.rs`, `src/dispatch/keyboard_mouse.rs`, `crates/core/src/commands/press.rs`

---

## 2.clap Parsing and Argument Contracts

Argument structs enforce strict parsing boundaries. For instance, `TypeArgs` computes effective timeouts dynamically [src/cli_args/actions.rs:42-48](), while `PressArgs` captures key combinations alongside optional application filters and force flags [src/cli_args/actions.rs:121-145](). 

Key combination parsing and safety checks ensure dangerous key shortcuts are blocked unless `--force` is supplied, validated via core logic tests [crates/core/src/commands/press_tests.rs:157-190](). Window specificity and instance disambiguation (e.g., matching a `window_id` across multiple process instances) are handled prior to input delivery [crates/core/src/commands/press_window_tests.rs:141-191]().

Sources: `src/cli_args/actions.rs`, `crates/core/src/commands/press.rs`, `crates/core/src/commands/press_tests.rs`, `crates/core/src/commands/press_window_tests.rs`

---

## 3. Help Text Coverage and Curated Contracts

To maintain clear agent and user contracts, automated contract tests inspect the `clap` command tree. 

1. **Help Text Presence:** The test `every_visible_cli_argument_has_help_text` recursively traverses all visible subcommands and arguments via `Cli::command()` to assert that every argument defines non-empty help text [src/cli/contract_tests.rs:160-181]().
2. **Curated Help Surface:** The test `curated_help_exposes_new_surfaces_and_current_ref_contract` validates that long help output exposes expected terms like `mouse-wheel`, `list-displays`, `wait --event <kind>`, and session-scoped ref rules [src/cli/contract_tests.rs:183-198]().
3. **Deprecated Flag Rejection:** Contract tests explicitly verify that removed flags such as `--snapshot` on ref commands and `--agent-cursor` on action commands correctly yield `ErrorKind::UnknownArgument` [src/cli/contract_tests.rs:71-125]().

Sources: `src/cli/contract_tests.rs`

---

## 4. Doc-Literal Drift and Contract Tests

Doc-literal drift tests ensure that documentation files (`README.md`, `AGENTS.md`, and template files) remain synchronized with the actual codebase implementations.

```mermaid
graph TD
    TestRunner["doc_literal_drift_tests.rs"] --> EnvelopeCheck["documented_envelope_versions_match_the_code_constant()"]
    TestRunner --> ABICheck["documented_abi_major_matches_the_header()"]
    TestRunner --> CountCheck["documented_command_counts_match_the_cli()"]
    
    EnvelopeCheck --> CoreConst["agent_desktop_core::response::output::ENVELOPE_VERSION"]
    ABICheck --> Header["crates/ffi/include/agent_desktop.h"]
    CountCheck --> CLI["cli_command_names()"]

    subgraph "Natural Language Space"
        EnvelopeCheck
        ABICheck
        CountCheck
    end

    subgraph "Code Entity Space"
        TestRunner
        CoreConst
        Header
        CLI
    end
```
*Diagram 2: Bridge connecting documentation assertions in `src/cli/doc_literal_drift_tests.rs` to internal code entities, constants, and header definitions.*

`src/cli/doc_literal_drift_tests.rs` implements three primary drift verifications:
* **Envelope Version Sync:** Asserts that documentation files referencing the JSON envelope version match `ENVELOPE_VERSION` defined in core [src/cli/doc_literal_drift_tests.rs:52-71]().
* **ABI Major Sync:** Parses `AD_ABI_VERSION_MAJOR` from `crates/ffi/include/agent_desktop.h` and verifies that reference documents and guides state the correct major version [src/cli/doc_literal_drift_tests.rs:73-90]().
* **Command Count Sync:** Counts CLI command names from `cli_command_names()` (excluding help and held-input commands) and checks that `README.md` and `AGENTS.md` report exact operational command totals [src/cli/doc_literal_drift_tests.rs:93-115]().

Sources: `src/cli/doc_literal_drift_tests.rs`, `src/cli/contract_tests.rs`

---

# Page: Dispatch, Policy and Batch Execution

# Dispatch, Policy and Batch Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/commands/batch.rs](crates/core/src/commands/batch.rs)
- [crates/core/src/commands/get.rs](crates/core/src/commands/get.rs)
- [crates/core/src/commands/session.rs](crates/core/src/commands/session.rs)
- [crates/core/src/session/manifest.rs](crates/core/src/session/manifest.rs)
- [crates/macos/Cargo.toml](crates/macos/Cargo.toml)
- [crates/macos/src/actions/scroll_into_view.rs](crates/macos/src/actions/scroll_into_view.rs)
- [crates/macos/src/system/appkit_bridge.m](crates/macos/src/system/appkit_bridge.m)
- [crates/macos/src/system/cursor_overlay/spawn.rs](crates/macos/src/system/cursor_overlay/spawn.rs)
- [src/batch/baseline_tests.rs](src/batch/baseline_tests.rs)
- [src/batch/execution.rs](src/batch/execution.rs)
- [src/batch/execution_tests.rs](src/batch/execution_tests.rs)
- [src/batch/mod.rs](src/batch/mod.rs)
- [src/batch/tests.rs](src/batch/tests.rs)
- [src/cli_args/mod.rs](src/cli_args/mod.rs)
- [src/command_policy/mod.rs](src/command_policy/mod.rs)
- [src/dispatch/cursor_overlay_lifecycle_tests.rs](src/dispatch/cursor_overlay_lifecycle_tests.rs)
- [src/dispatch/mod.rs](src/dispatch/mod.rs)
- [src/tests/cli_process.rs](src/tests/cli_process.rs)
- [src/tests/command_host_process.rs](src/tests/command_host_process.rs)

</details>



## Purpose and Scope
This page details the CLI dispatch engine, command policy preflight checks, and batch execution semantics within the `agent-desktop` architecture. It covers how parsed commands are routed to core platform adapters via `dispatch()`, how safety policies and scopes are enforced prior to execution, how sequential JSON batches are validated and executed under deadlines with pre-action signal baselines, and how the cursor overlay lifecycle brackets mutating actions.

---

## 1. Dispatch Routing and Command Lifecycle

The CLI dispatch layer acts as the central router connecting parsed CLI arguments (`Commands`) to platform-agnostic core operations or platform-specific adapters. When a command is invoked, `dispatch()` determines whether it is mutating, initializes execution tracing and session scopes, manages the cursor overlay lifecycle for headed sessions, and settles error dispositions [src/dispatch/mod.rs:32-41]().

```mermaid
graph TD
    A["CLI Arguments Parser"] --> B["dispatch(Commands, PlatformAdapter, PermissionReport, CommandContext)"]
    B --> C{{"cmd.is_mutating() && headed && overlay_enabled"}}
    C -- "Yes" --> D["adapter.update_cursor_overlay(Hide)"]
    C -- "No" --> E["Acquire Command Scope"]
    D --> E
    E --> F{{"Match Commands Enum"}}
    F -->|"Observation (Snapshot/Get/Find)"| G["observation::*"]
    F -->|"Interaction (Click/Type/SetValue)"| H["interaction::*"]
    F -->|"Keyboard/Mouse (Press/Hover/Drag)"| I["keyboard_mouse::*"]
    F -->|"Batch"| J["batch::execute()"]
    F -->|"Session"| K["session::dispatch()"]
    G --> L["scope.complete(&result)"]
    H --> L
    I --> L
    J --> L
    K --> L
    D -.->|"On Completion"| M["adapter.update_cursor_overlay(Show)"]
    L --> M
    M --> N["Result<Value, AppError>"]
```

### Key Functions and Control Flow
* **`dispatch()`**: Entry point in `src/dispatch/mod.rs`. Computes whether the command is read-only (`!cmd.is_mutating()`), invokes `dispatch_command`, and settles unknown delivery semantics on failure [src/dispatch/mod.rs:32-41]().
* **`dispatch_command()`**: Handles scoping and wrapping. For mutating commands in a headed session with the cursor overlay enabled, it issues a `CursorOverlayControl::Hide` signal before dispatching and a `CursorOverlayControl::Show` signal upon completion [src/dispatch/mod.rs:43-67, 136-138]().
* **Scopes**: Every command acquires a command or mutating command scope via `CommandContext` to track metrics, trace events, and handle session boundaries [src/dispatch/mod.rs:56-64]().

Sources: `src/dispatch/mod.rs:32-141]()`

---

## 2. CommandPolicy Preflight

Before commands are dispatched, policy engines evaluate whether the current context, state root, and permission reports allow execution. 

```mermaid
graph TD
    A["Raw CLI Invocation"] --> B["Environment & State Root Checks"]
    B --> C["CommandPolicy Preflight"]
    C --> D{{"Permission Check (e.g. Accessibility / Screen Recording)"}}
    D -- "Denied" --> E["Return PERM_DENIED AppError"]
    D -- "Granted / NotRequired" --> F["Proceed to dispatch()"]
    B -->|"Invalid AGENT_DESKTOP_HOME"| G["Return INVALID_ARGS (Exit Code 1)"]
```

### Preflight Validation Guarantees
* **State Root Verification**: Environment variables like `AGENT_DESKTOP_HOME` are validated for absolute path correctness before dispatching any command. Relative or empty state roots fail immediately with `INVALID_ARGS` without creating directories [src/tests/cli_process.rs:54-109]().
* **Permission Reports**: System and accessibility permissions (such as macOS TCC accessibility or screen recording grants) are checked via `PermissionReport`. Unmet permissions short-circuit execution with structured error envelopes (`PERM_DENIED`) [src/batch/execution_tests.rs:75-96]().

Sources: `src/tests/cli_process.rs:54-173](), src/batch/execution_tests.rs:75-96]()`

---

## 3. Batch JSON Execution and Validation

The batch execution engine processes arrays of JSON command objects sequentially. It supports rich control flow, pre-action signal baselines for event waiting, bounded output size enforcement, and strict timeout semantics [src/batch/execution.rs:15-178]().

```mermaid
graph TD
    A["BatchArgs (JSON String & Timeout)"] --> B["Deadline::after(timeout_ms)"]
    B --> C["prepare() & Validation (Max Entries / Size)"]
    C --> D["Iterate Through Prepared Commands"]
    D --> E{{"Deadline Expired?"}}
    E -- "Yes" --> F["Record 'deadline' Not-Started Entry & Stop"]
    E -- "No" --> G{{"Next Command is Event Wait?"}}
    G -- "Yes" --> H["adapter.capture_signal_baseline()"]
    H -- "Capture Failed" --> I["Record 'pre_action_baseline_failed' & Stop"]
    G -- "No" --> J["Dispatch Command / Forward to Host"]
    J --> K["Bounded Output Check (MAX_BATCH_OUTPUT_BYTES)"]
    K --> L{{"Failed && stop_on_error?"}}
    L -- "Yes" --> M["Stop Batch Execution"]
    L -- "No" --> D
    M --> N["Return Batch JSON Response Envelope"]
    K --> N
```

### Core Batch Mechanics
* **Preparation (`prepare`)**: Parses JSON, checks `MAX_BATCH_ENTRIES` and `MAX_BATCH_JSON_BYTES`, and validates that each subcommand is supported inside a batch [src/batch/execution.rs:24](). Note that nested batches and `cursor-overlay` configuration commands are rejected during preparation [src/batch/mod.rs:103-111]().
* **Pre-Action Signal Baselines**: If an action is followed by a `wait` command targeting an event (such as `window-opened`), the engine captures a signal baseline using `adapter.capture_signal_baseline()` prior to executing the action, ensuring asynchronous window or UI state changes are tracked correctly [src/batch/execution.rs:61-95](), [src/batch/baseline_tests.rs:84-112]().
* **Output Bounding**: Results are collected in a vector and checked against `MAX_BATCH_OUTPUT_BYTES`. If serialized responses exceed output limits, execution halts with an `output_limit` stop reason [src/batch/execution.rs:138-150]().

Sources: `src/batch/execution.rs:1-178](), src/batch/mod.rs:41-117](), src/batch/baseline_tests.rs:84-112]()`

---

## 4. Stop-on-Error and Execution Semantics

Batch execution is strictly sequential and non-atomic (`atomic: false`) [src/batch/execution.rs:163-170](). 

### Semantics Summary Table

| Semantic Property | Value / Behavior | Description |
| :--- | :--- | :--- |
| **Atomicity** | `false` | Partial execution is allowed; earlier commands retain their side effects if a later command fails. |
| **Execution Order** | `sequential` | Commands run strictly in array index order. |
| **Stop-on-Error** | Configurable (`stop_on_error: bool`) | When `true`, execution halts immediately upon the first command failure or session end, marking subsequent entries as `not_started`. |
| **Retries** | `false` (at batch level) | Individual command retry contracts are preserved, but the batch itself is not re-attempted automatically [src/batch/execution.rs:163-170](). |

Sources: `src/batch/execution.rs:161-178](), src/batch/execution_tests.rs:100-116]()`

---

## 5. Cursor Overlay Lifecycle

For headed sessions with the cursor overlay enabled, mutating user-interaction commands (such as `Press`, `ClipboardSet`, `Click`, and `Type`) manage a visibility lifecycle to prevent the visual indicator overlay from interfering with coordinate-based hit testing or input synthesis [src/dispatch/mod.rs:50-67]().

```mermaid
sequenceDiagram
    participant CLI as CLI Dispatch
    participant Adapter as PlatformAdapter (SystemOps)
    participant Overlay as Cursor Overlay Process / Bridge

    CLI->>CLI: Check if cmd.is_mutating() && headed && overlay_enabled
    alt Mutating Headed Command
        CLI->>Adapter: update_cursor_overlay(Hide { session_id })
        Adapter->>Overlay: IPC Unix Socket / AX Hide Request
        Note over CLI,Overlay: Command Execution (Keyboard, Mouse, Clipboard)
        CLI->>Adapter: update_cursor_overlay(Show { session_id })
        Adapter->>Overlay: IPC Unix Socket / AX Show Request
    else Read-Only / Headless Command
        Note over CLI: Skip Overlay Control Brackets
        CLI->>Adapter: Execute Observation / Query
    end
```

### Implementation Details
* **Brackets**: Every mutating command is wrapped in a `Hide` and `Show` control sequence [src/dispatch/mod.rs:50-67, 136-138]().
* **Test Coverage**: The lifecycle is validated via `RecordingOverlayAdapter` tests, confirming that mutating keyboard and clipboard operations emit alternating `Hide` and `Show` `CursorOverlayControl` variants targeting the active session ID [src/dispatch/cursor_overlay_lifecycle_tests.rs:168-229]().

Sources: `src/dispatch/mod.rs:50-138](), src/dispatch/cursor_overlay_lifecycle_tests.rs:168-229]()`

---

# Page: Command Host and Visual Debug

# Command Host and Visual Debug

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/response/adapter_error.rs](crates/core/src/response/adapter_error.rs)
- [crates/macos/src/system/permissions/mod.rs](crates/macos/src/system/permissions/mod.rs)
- [crates/macos/src/system/permissions/permission_guide.rs](crates/macos/src/system/permissions/permission_guide.rs)
- [crates/macos/src/system/permissions/permission_guide_bridge.m](crates/macos/src/system/permissions/permission_guide_bridge.m)
- [crates/macos/src/system/renderer_kind.rs](crates/macos/src/system/renderer_kind.rs)
- [crates/macos/src/system/screenshot.rs](crates/macos/src/system/screenshot.rs)
- [skills/agent-desktop-macos/references/troubleshooting.md](skills/agent-desktop-macos/references/troubleshooting.md)
- [skills/agent-desktop/references/workflows.md](skills/agent-desktop/references/workflows.md)
- [src/command_host/command_host_socket.rs](src/command_host/command_host_socket.rs)
- [src/command_host/mod.rs](src/command_host/mod.rs)
- [src/visual_debug/viewer.js](src/visual_debug/viewer.js)
- [src/visual_debug/viewer_filter.js](src/visual_debug/viewer_filter.js)
- [src/visual_debug/viewer_filter.test.js](src/visual_debug/viewer_filter.test.js)

</details>



## Purpose and Scope

This page documents the internal architecture of the private **Command Host** process and its associated UNIX domain socket protocol, alongside the **Visual Debug** viewer tooling. The command host serves as a persistent sidecar process responsible for caching native accessibility (AX) references, managing request lifecycles, and enforcing connection security. The visual debug tooling provides web-based inspection of snapshot trees, bounding box coordinate overlays, and phase comparisons (`before` and `after` action states).

Sources: `[src/command_host/mod.rs:1-101]()`, `[src/command_host/command_host_socket.rs:1-47]()`, `[src/visual_debug/viewer.js:1-14]()`

---

## 1. Private Command Host Architecture

The command host is spawned as a private background process when executing agent commands that benefit from retained native object contexts. It is guarded by the environment variable check `is_host_process()` in `[src/command_host/mod.rs:13-15]()`. 

When invoked via `run()`, the host resolves the active session, initializes a platform-specific `RetainedRefSession`, and instantiates a `RefStore` [src/command_host/mod.rs:50-53](). It loops over incoming execution frames, periodically pruning retained object tokens based on a configured `RETAINED_PRUNE_INTERVAL` [src/command_host/mod.rs:59-68]().

```mermaid
graph TD
    A["CLI Entrypoint"] -->|"--host"| B["src/command_host/mod.rs::run"]
    B --> C["resolve_active_session"]
    B --> D["agent_desktop_macos::RetainedRefSession::start"]
    B --> E["RefStore::for_session"]
    D --> F["Retained Token Inventory & Pruning"]
    E --> G["socket::run or stdin/stdout serve_frames"]
    
    sub5["Sources: [src/command_host/mod.rs:49-101]()"]
    style sub5 fill:none,stroke:none
```
*Figure 1: Command Host Bootstrap and Initialization Flow bridging natural language command invocation to core Rust entities.*

Sources: `[src/command_host/mod.rs:13-101]()`

---

## 2. UNIX Domain Socket Protocol and IPC

IPC communication between the CLI client and the command host occurs over UNIX domain sockets when `AGENT_DESKTOP_INTERNAL_HOST_SOCKET` is set. The server implementation in `[src/command_host/command_host_socket.rs:9-47]()` enforces strict ownership and access constraints:

1. **Path Validation**: Verifies that the socket path is absolute and resides within a valid directory [src/command_host/command_host_socket.rs:49-55]().
2. **Owner Locking**: Acquires an exclusive file lock (`owner.lock`) to prevent concurrent host instances [src/command_host/command_host_socket.rs:15-19]().
3. **Permissions**: Binds the UNIX listener, then restricts file permissions to `0o600` via `std::fs::set_permissions` [src/command_host/command_host_socket.rs:23-24]().
4. **Peer Credential Checking**: Inside `serve_connection`, `libc::getpeereid` inspects the connecting client's UID/GID to guarantee that the peer process matches the current effective user (`geteuid`) [src/command_host/command_host_socket.rs:57-70]().

```mermaid
graph TD
    S1["UnixListener::bind"] --> S2["std::fs::set_permissions 0o600"]
    S2 --> S3["listener.accept stream"]
    S3 --> S4["libc::getpeereid validation"]
    S4 -->|UID Matches| S5["serve_frames request parsing"]
    S4 -->|UID Mismatch| S6["AppError::invalid_input Peer Mismatch"]

    sub6["Sources: [src/command_host/command_host_socket.rs:9-70]()"]
    style sub6 fill:none,stroke:none
```
*Figure 2: Socket security lifecycle and peer validation sequence.*

Sources: `[src/command_host/command_host_socket.rs:9-92]()`

---

## 3. Native AX Object Retention

Operating systems like macOS use accessibility identifiers and live object references (such as `AXUIElementRef`) that can become invalid or expensive to re-query across successive CLI dispatches. 

The command host bridges this gap by running a `RetainedRefSession` [src/command_host/mod.rs:52](). Periodically (every `RETAINED_PRUNE_INTERVAL` operations), it queries the `RefStore` for active tokens and updates its internal retention inventory via `owner.retain(&tokens)` [src/command_host/mod.rs:58-65](). This keeps underlying native OS accessibility objects alive in memory across stateless command boundaries, avoiding full tree re-traversals.

| Constant / Property | Value / Behavior | Purpose |
|---|---|---|
| `MAX_REQUEST_BYTES` | `1_048_576` bytes (1 MB) | Limits incoming request payloads over IPC [src/command_host/mod.rs:8]() |
| `RETAINED_PRUNE_INTERVAL` | `4_096` operations | Frequency of garbage collection sweeps on retained native tokens [src/command_host/mod.rs:9]() |
| `IDLE_TIMEOUT` | `900` seconds (15 mins) | Shuts down the host process if no activity occurs [src/command_host/mod.rs:10]() |
| `IO_TIMEOUT` | `5` seconds | Bounded socket read/write timeout [src/command_host/mod.rs:11]() |

Sources: `[src/command_host/mod.rs:8-12](), [src/command_host/mod.rs:52-69]()`

---

## 4. Visual Debug Viewer Tooling

The **Visual Debug** module provides visual inspection capabilities for desktop UI automation states. The browser-side script `[src/visual_debug/viewer.js:1-133]()` reads JSON debugging payloads (`debug-data`), parses bounding rectangles, and renders interactive overlays.

### Key Viewer Features
- **Phase Modes**: Toggles between `before` and `after` execution frames for `click` and action debugging [src/visual_debug/viewer.js:7-22]().
- **Role Grouping**: Categorizes captured nodes by UI role, allowing agents or developers to filter elements interactively (`groupNodes`) [src/visual_debug/viewer.js:3-102]().
- **Bounding Box Projection**: Clips node geometries using `visibleRect` to match the target window coordinates inside an SVG overlay (`<svg id="overlay">`) [src/visual_debug/viewer.js:45-70]().
- **Security Validation**: Filters and verifies image sources (`imageSource`) to accept strictly formatted base64 PNG data URIs, preventing script injection [src/visual_debug/viewer_filter.test.js:36-49]().

Sources: `[src/visual_debug/viewer.js:1-133](), [src/visual_debug/viewer_filter.test.js:1-49]()`

---

# Page: Platform Adapters

# Platform Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/adapter/observation.rs](crates/core/src/adapter/observation.rs)
- [skills/agent-desktop-ffi/SKILL.md](skills/agent-desktop-ffi/SKILL.md)
- [skills/agent-desktop-linux/SKILL.md](skills/agent-desktop-linux/SKILL.md)
- [skills/agent-desktop-macos/SKILL.md](skills/agent-desktop-macos/SKILL.md)
- [skills/agent-desktop-windows/SKILL.md](skills/agent-desktop-windows/SKILL.md)
- [skills/agent-desktop/SKILL.md](skills/agent-desktop/SKILL.md)

</details>



The `PlatformAdapter` abstraction provides the foundational interface through which `agent-desktop-core` interacts with underlying operating system accessibility layers. By defining unified traits for observation, interaction, and system control, the core engine remains platform-agnostic while delegating OS-specific API calls to specialized implementations for macOS AX, Windows UIA, and Linux AT-SPI. 

Sources: [crates/core/src/adapter/observation.rs:30-195]()

Title: "PlatformAdapter Abstraction Architecture"
```mermaid
graph TD
  Core[""AgentDesktopCoreEngine""] --> Adapter[""PlatformAdapterTrait""]
  Adapter --> ObsOps[""ObservationOps (crates/core/src/adapter/observation.rs)""]
  ObsOps --> Mac[""macOS AX Implementation""]
  ObsOps --> Win[""Windows UIA Implementation""]
  ObsOps --> Lin[""Linux AT-SPI Implementation""]
```
Sources: [crates/core/src/adapter/observation.rs:30-45]()

## 4.1. macOS Adapter

The macOS adapter interfaces with the macOS Accessibility (AX) framework. It handles AX tree reading, element role mapping, semantic and physical action dispatch, key sequence dispatch, and permission validation via TCC (Transparency, Consent, and Control). It also integrates native screen capture, clipboard helpers, and process state tracking.

Because this is a parent page, high-level boundaries are maintained here. For detailed exploration of AX tree structures, TCC flows, cursor overlays, and notification handling, refer to the following child sections:
- [macOS Adapter](#4.1)
- [macOS Cursor Overlay](#4.1.1)
- [macOS Notifications](#4.1.2)

Sources: [skills/agent-desktop-macos/SKILL.md:1-58]()

## 4.2. Windows Adapter

The Windows adapter leverages Microsoft UI Automation (UIA) to inspect window hierarchies, manage scroll ladders, synthesize keyboard and text inputs, and launch target processes. It manages restricted desktop boundaries, minimized window constraints, and UIPI (User Interface Privilege Isolation) execution limits.

For full implementation details on Windows shell surfaces, start menus, taskbars, and UIA constraints, see:
- [Windows Adapter](#4.2)
- [Windows Shell Surfaces and Cursor Overlay](#4.2.1)

Sources: [skills/agent-desktop-windows/SKILL.md:1-102]()

## 4.3. Linux Adapter

The Linux adapter communicates via D-Bus with the AT-SPI (Assistive Technology Service Provider Interface) registry. It traverses accessibility trees across X11 and Wayland display servers, performs process scanning, handles app launches, and interfaces with the system clipboard alongside GNOME Shell specific quirks.

For deep technical details regarding AT-SPI tree traversal and process scanning, see:
- [Linux Adapter](#4.3)

Sources: [skills/agent-desktop-linux/SKILL.md:1-79]()

Title: "Cross-Platform Command Dispatch Routing"
```mermaid
graph TD
  UserCmd[""User Command Execution Request""] --> CoreDispatch[""Core Dispatch Engine""]
  CoreDispatch --> Resolve[""resolve_element_strict (crates/core/src/adapter/observation.rs)""]
  Resolve --> MacAX[""macOS AX Implementation""]
  Resolve --> WinUIA[""Windows UIA Implementation""]
  Resolve --> LinATSPI[""Linux AT-SPI Implementation""]
```
Sources: [crates/core/src/adapter/observation.rs:130-136]()

---

# Page: macOS Adapter

# macOS Adapter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/platforms/macos.mdx](apps/docs/content/docs/platforms/macos.mdx)
- [crates/core/src/adapter/system.rs](crates/core/src/adapter/system.rs)
- [crates/core/src/commands/permissions.rs](crates/core/src/commands/permissions.rs)
- [crates/core/src/commands/status.rs](crates/core/src/commands/status.rs)
- [crates/core/src/trace/trace_tests.rs](crates/core/src/trace/trace_tests.rs)
- [crates/core/src/tree/renderer_accessibility_tests.rs](crates/core/src/tree/renderer_accessibility_tests.rs)
- [crates/linux/src/system/launch/launch_tests.rs](crates/linux/src/system/launch/launch_tests.rs)
- [crates/linux/src/system/process/proc_scan.rs](crates/linux/src/system/process/proc_scan.rs)
- [crates/linux/src/system/process/proc_scan_tests.rs](crates/linux/src/system/process/proc_scan_tests.rs)
- [crates/macos/build.rs](crates/macos/build.rs)
- [crates/macos/src/actions/ax_helpers.rs](crates/macos/src/actions/ax_helpers.rs)
- [crates/macos/src/actions/dispatch.rs](crates/macos/src/actions/dispatch.rs)
- [crates/macos/src/actions/extras.rs](crates/macos/src/actions/extras.rs)
- [crates/macos/src/actions/mod.rs](crates/macos/src/actions/mod.rs)
- [crates/macos/src/input/clipboard/clipboard_helper_process.rs](crates/macos/src/input/clipboard/clipboard_helper_process.rs)
- [crates/macos/src/lib.rs](crates/macos/src/lib.rs)
- [crates/macos/src/system/adapter.rs](crates/macos/src/system/adapter.rs)
- [crates/macos/src/system/key_dispatch.rs](crates/macos/src/system/key_dispatch.rs)
- [crates/macos/src/system/key_dispatch_menu.rs](crates/macos/src/system/key_dispatch_menu.rs)
- [crates/macos/src/system/key_dispatch_menu_tests.rs](crates/macos/src/system/key_dispatch_menu_tests.rs)
- [crates/macos/src/system/key_dispatch_tests.rs](crates/macos/src/system/key_dispatch_tests.rs)
- [crates/macos/src/system/mod.rs](crates/macos/src/system/mod.rs)
- [crates/macos/src/system/permissions/permission_helper_tests.rs](crates/macos/src/system/permissions/permission_helper_tests.rs)
- [crates/macos/src/system/process/process_state_tests.rs](crates/macos/src/system/process/process_state_tests.rs)
- [crates/macos/src/tree/mod.rs](crates/macos/src/tree/mod.rs)
- [crates/macos/src/tree/surfaces.rs](crates/macos/src/tree/surfaces.rs)
- [crates/windows/src/notifications/actions.rs](crates/windows/src/notifications/actions.rs)
- [src/cli_args/system.rs](src/cli_args/system.rs)

</details>



The macOS adapter crate (`crates/macos`) implements the platform-agnostic `PlatformAdapter` trait for macOS. It bridges the core engine to native macOS Accessibility (AX) APIs, CoreGraphics, AppKit, and TCC permissions [crates/macos/build.rs:1-174](). Objective-C bridging code is compiled at build time via `crates/macos/build.rs` to interface with macOS runtime subsystems.

---

## 1. Adapter Architecture and `MacOSAdapter`

The entry point for the macOS backend is `MacOSAdapter`, exported by `crates/macos/src/lib.rs` [crates/macos/src/lib.rs:10-10](). It coordinates accessibility tree traversals, input injection, window management, and application process inspection. 

```mermaid
title "Natural Language Command to Code Entity Space: macOS Action Routing"
graph TD
    UserCmd[""Natural Language Command (e.g. click ref)""] --> CoreEngine[""agent-desktop-core Dispatch Engine""]
    CoreEngine --> Adapter[""MacOSAdapter (crates/macos/src/adapter/adapter.rs)""]
    Adapter --> Dispatcher[""perform_action (crates/macos/src/actions/dispatch.rs)""]
    Dispatcher --> Chain[""ChainDef Execution (crates/macos/src/actions/chain/)""]
    Chain --> AXHelpers[""AX IPC & Mutation (crates/macos/src/actions/ax_helpers.rs)""]
    AXHelpers --> NativeAPI[""Native AXUIElement APIs""]
```
Sources: `crates/macos/src/lib.rs:1-16`, `crates/macos/src/actions/dispatch.rs:1-203`, `crates/macos/build.rs:1-174`

---

## 2. AX Tree Reading, Roles, and Surfaces

The accessibility tree subsystem inspects native Cocoa applications by wrapping `AXUIElement` references into `AXElement` structures [crates/macos/src/tree/surfaces.rs:1-15](). Surface resolution handles specialized windows, menus, sheets, popovers, and alerts:

* **Focused Windows & Menubars**: `focused_surface_for_pid()` and `menubar_for_pid()` inspect application windows and top-level menus [crates/macos/src/tree/surfaces.rs:8-28]().
* **Context & Dropdown Menus**: `menu_element_for_pid()` locates active dropdowns, popup menus, and context menus [crates/macos/src/tree/surfaces.rs:31-40]().
* **Sheet and Popover Inspection**: Window-owned modals like sheets, popovers, and alerts are traversed via `surface_in_window()` [crates/macos/src/tree/surfaces.rs:161-177]().

```mermaid
title "Natural Language Space to Code Entity Space: Surface Resolution"
graph TD
    SnapshotCmd[""snapshot --surface menubar/window/sheet""] --> SurfacesModule[""crates/macos/src/tree/surfaces.rs""]
    SurfacesModule --> MenubarFn[""menubar_for_pid() / focused_surface_for_pid()""]
    SurfacesModule --> MenuElFn[""menu_element_for_pid() / context_menu_from_app()""]
    SurfacesModule --> WindowSurfaceFn[""surface_in_window() (AXSheet / AXPopover / AXAlert)""]
    MenubarFn --> AXCore[""AXUIElement Tree Traversal""]
    MenuElFn --> AXCore
    WindowSurfaceFn --> AXCore
```
Sources: `crates/macos/src/tree/surfaces.rs:1-400`

---

## 3. Action Dispatch and Execution

Action dispatch translates high-level core commands (`Action::Click`, `Action::SetValue`, `Action::Scroll`, etc.) into low-level accessibility mutations or physical synthetic events [crates/macos/src/actions/dispatch.rs:16-203](). 

* **Mutation Chains**: Actions like clicking, expanding, and clearing execute via pre-defined sequences (`ChainDef`) in `crates/macos/src/actions/chain/` managed by `perform_action()` [crates/macos/src/actions/dispatch.rs:16-203]().
* **Attribute Coercion**: `set_ax_value_coerced()` inspects target types (`CFNumber`, `CFBoolean`, or `CFString`) before updating `AXValue` attributes [crates/macos/src/actions/ax_helpers.rs:123-189]().
* **Specialized Selectors**: `select_value()` routes selections based on element roles (comboboxes, popup buttons, collections, tables, outlines) [crates/macos/src/actions/extras.rs:8-32]().

Sources: `crates/macos/src/actions/dispatch.rs:1-255`, `crates/macos/src/actions/ax_helpers.rs:1-394`, `crates/macos/src/actions/extras.rs:1-155`

---

## 4. Key Dispatch and Input Synthesis

Keyboard interaction is handled by `press_for_app_impl()` in `crates/macos/src/system/key_dispatch.rs` [crates/macos/src/system/key_dispatch.rs:12-20](). 

* **Menu Shortcuts**: Shortcut key combinations with modifiers trigger `try_menu_bar_shortcut()` before falling back to PID-targeted key delivery [crates/macos/src/system/key_dispatch.rs:33-44]().
* **Simple Actions**: Enter/Return and Escape map directly to semantic actions like `AXConfirm` and `AXCancel` when supported by the focused element [crates/macos/src/system/key_dispatch.rs:45-49, 101-110]().
* **Synthetic Injection**: Physical keystrokes are dispatched via CoreGraphics event posting (`CGEventPostToPid`) when semantic focus and interaction policies permit [crates/macos/src/system/key_dispatch.rs:52-65]().

Sources: `crates/macos/src/system/key_dispatch.rs:1-196`

---

## 5. Permissions and TCC

macOS enforces strict Transparency, Consent, and Control (TCC) constraints for Accessibility, Screen Recording, and Automation. The adapter exposes helpers and guides to check and request permissions [crates/macos/src/lib.rs:13-14]().

* **Permission Guides**: Built against Objective-C bridges (`permission_guide_bridge.m`), interactive prompts instruct users on enabling accessibility flags in System Settings [crates/macos/build.rs:13, 158-163]().
* **Status Reports**: Integration with `PlatformAdapter::request_permissions` ensures the core engine can preflight commands against active OS security policies.

Sources: `crates/macos/src/lib.rs:1-16`, `crates/macos/build.rs:1-174`, `crates/core/src/commands/permissions.rs:1-30`

---

## 6. Screenshots and Clipboard Helper

Visual captures and clipboard operations utilize native macOS frameworks:
* **Screenshots**: Captured via CoreGraphics display APIs compiled through `screen_bridge.m` [crates/macos/build.rs:7, 142-147]().
* **Clipboard Helper**: Out-of-process clipboard handling is managed by `clipboard_helper_from_env` and helper worker processes to interact safely with pasteboards [crates/macos/src/lib.rs:11-11]().

Sources: `crates/macos/src/lib.rs:1-16`, `crates/macos/build.rs:1-174`

---

## 7. Process State and Lifecycle

Application launching, termination, and process identity resolution are handled under `crates/macos/src/system/process/`.
* **Multithreading**: Cocoa runtime initialization is enforced via `ensure_cocoa_multithreaded()` [crates/macos/src/lib.rs:12-12]().
* **App Launching**: `launch_bridge.m` manages app activation, workspace integration, and environment passing [crates/macos/build.rs:5, 126-131]().

Sources: `crates/macos/src/lib.rs:1-16`, `crates/macos/build.rs:1-174`

---

## 8. macOS Child Sub-Topics

Detailed technical specifications for specialized macOS subsystems are documented in the following child pages:

* [macOS Cursor Overlay](#4.1.1) — Covers the child overlay process, Unix socket protocol, motion frames, and Objective-C CoreGraphics bridges.
* [macOS Notifications](#4.1.2) — Covers the Notification Center session handling, message listing, and interactive notification actions on macOS.

Sources: `crates/macos/src/lib.rs:1-16`

---

# Page: macOS Cursor Overlay

# macOS Cursor Overlay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/macos/examples/ax_probe.rs](crates/macos/examples/ax_probe.rs)
- [crates/macos/src/system/cursor_overlay/child.rs](crates/macos/src/system/cursor_overlay/child.rs)
- [crates/macos/src/system/cursor_overlay/child_tests.rs](crates/macos/src/system/cursor_overlay/child_tests.rs)
- [crates/macos/src/system/cursor_overlay/cursor_overlay_bridge.m](crates/macos/src/system/cursor_overlay/cursor_overlay_bridge.m)
- [skills/agent-desktop/references/commands-system.md](skills/agent-desktop/references/commands-system.md)

</details>



## Purpose and Scope

The macOS cursor overlay subsystem provides visual feedback for agent-driven desktop interactions (such as pointer movement, clicking, dragging, and speech bubbles) on macOS. It runs as an independent child process communicating over an isolated Unix domain socket, decouples rendering from the core engine, samples fluid motion paths into discrete animation frames, and bridges Rust logic to native Objective-C CoreGraphics and Cocoa window layers.

Sources: [crates/macos/src/system/cursor_overlay/child.rs:1-124](), [crates/macos/src/system/cursor_overlay/cursor_overlay_bridge.m:1-200]()

---

## Child Process Architecture and Lifecycle

The cursor overlay operates as a separate helper process spawned by the macOS platform adapter. It detects its execution environment via an environment marker (`AGENT_DESKTOP_CURSOR_OVERLAY_CHILD`) and verifies the protocol version [crates/macos/src/system/cursor_overlay/child.rs:14-36]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Agent Action (Click/Move/Drag)"] --> B["macOS Platform Adapter"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        B --> C["entry_from_env() in child.rs"]
        C --> D["run() loop in child.rs"]
        D --> E["UnixListener::bind() on SOCKET_ENV"]
        E --> F["bridge::apply_style() & bridge::show()"]
    end

    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```

Sources: [crates/macos/src/system/cursor_overlay/child.rs:28-62]()

---

## Unix Socket Protocol and Request Handling

Once initialized, the child process listens on a secure Unix domain socket whose path is communicated via environment variables (`AGENT_DESKTOP_CURSOR_OVERLAY_SOCKET`) [crates/macos/src/system/cursor_overlay/child.rs:15-56](). 

The event loop uses non-blocking socket configuration combined with `libc::poll` to wake immediately upon receiving control instructions or fall back to idle states [crates/macos/src/system/cursor_overlay/child.rs:57-138]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        S1["Control Request Sent"] --> S2["Socket Connection Established"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        S2 --> L["listener.accept() in child.rs"]
        L --> P["prepare_stream() in child.rs"]
        P --> R["read_control() in child.rs"]
        R --> V["control.validate() in child.rs"]
        V --> H["handle() in child.rs"]
        H --> B["bridge functions in cursor_overlay_bridge.m"]
    end

    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```

Incoming controls validate session identifiers and agent IDs [crates/macos/src/system/cursor_overlay/child.rs:78-84](). Explicit disable commands tear down the listener, clean up socket files, and exit gracefully [crates/macos/src/system/cursor_overlay/child.rs:85-90](). When idle for longer than `CURSOR_IDLE_REST_MS`, the bridge triggers resting states [crates/macos/src/system/cursor_overlay/child.rs:104-114]().

Sources: [crates/macos/src/system/cursor_overlay/child.rs:49-138]()

---

## Motion Frames and Sampling

Cursor movement instructions are transformed into sampled motion paths. Tests in `child_tests.rs` verify that paths end precisely at requested destinations without exceeding visual step thresholds, and that click commands append ripple frames [crates/macos/src/system/cursor_overlay/child_tests.rs:54-110]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        M1["Destination Coordinate Requested"] --> M2["Sampled Animation Path"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        M2 --> F["motion_frames() in child_tests.rs"]
        F --> P["CursorPose generation"]
        P --> R["Ripple Frame Injection on Click"]
        R --> L["Landing Memory Update via apply_landing_memory()"]
    end

    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```

Landing memory tracks cursor positions across travel, drag, hide, and show phases to ensure continuous trajectory planning [crates/macos/src/system/cursor_overlay/child_tests.rs:141-197]().

Sources: [crates/macos/src/system/cursor_overlay/child_tests.rs:54-197]()

---

## Objective-C CoreGraphics and Cocoa Bridge

The low-level rendering is implemented in Objective-C via `cursor_overlay_bridge.m`. It manages overlay windows and CALayers (`ADCursorWindow`, `ADPointer`, `ADRipple`, `ADBubbleWindow`, `ADBubbleText`) [crates/macos/src/system/cursor_overlay/cursor_overlay_bridge.m:38-42]().

- `ADMoveCursor()` translates logical points into window origins accounting for main display height [crates/macos/src/system/cursor_overlay/cursor_overlay_bridge.m:156-158]().
- `ADDragPoll()` polls global button states via CoreGraphics event source APIs (`CGEventSourceButtonState`) to maintain active drag trails and bubble tracking during drag operations [crates/macos/src/system/cursor_overlay/cursor_overlay_bridge.m:58-106]().
- `agent_desktop_cursor_overlay_idle()` pumps the shared application run loop (`NSApplication.sharedApplication`) and polls drag state [crates/macos/src/system/cursor_overlay/cursor_overlay_bridge.m:175-180]().
- `agent_desktop_cursor_overlay_stop()` deactivates and releases all window resources and layers [crates/macos/src/system/cursor_overlay/cursor_overlay_bridge.m:182-194]().

Sources: [crates/macos/src/system/cursor_overlay/cursor_overlay_bridge.m:38-194]()

---

# Page: macOS Notifications

# macOS Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/commands/dismiss_all_notifications.rs](crates/core/src/commands/dismiss_all_notifications.rs)
- [crates/macos/src/notifications/actions.rs](crates/macos/src/notifications/actions.rs)
- [crates/macos/src/notifications/list.rs](crates/macos/src/notifications/list.rs)
- [crates/macos/src/notifications/mod.rs](crates/macos/src/notifications/mod.rs)
- [crates/macos/src/notifications/nc_session.rs](crates/macos/src/notifications/nc_session.rs)

</details>



## Purpose and Scope

Section 4.1.2 covers the macOS-specific subsystem for interacting with the macOS Notification Center (`agent-desktop-core` / `agent-macos`). This page details how the adapter manages Notification Center window sessions (`NcSession`), traverses and lists active notifications via accessibility trees (`list_notifications` and `list_entries`), and executes actions such as dismissal or button activation (`dismiss_notification`, `dismiss_all`, and `notification_action`).

---

## 1. Notification Center Session Management (`NcSession`)

The macOS Notification Center is not always frontmost or actively running a visible window panel. To read or mutate notifications, the adapter establishes a temporary or managed session using `NcSession`.

### `NcSession` Struct and Lifecycle

`NcSession` coordinates opening Notification Center, tracking its process ID (`pid`), preserving the user's previously active application (`previous_app`), and ensuring that the Notification Center panel is properly closed or restored when operations complete or fail.

```rust
pub(crate) struct NcSession {
    pid: i32,
    close_pending: bool,
    previous_app: Option<ProcessIdentity>,
    cleanup_on_drop: bool,
}
```
*Defined at `[crates/macos/src/notifications/nc_session.rs:27-32]()`.*

When an operation begins, `NcSession::open` checks if Notification Center is already open and running. If closed, it inspects the `InteractionPolicy`. If the policy is headless (`!policy.is_headed()`), it rejects the operation; otherwise, it records the frontmost application, asserts automation permissions, and launches/focuses the Notification Center [crates/macos/src/notifications/nc_session.rs:47-77]().

```mermaid
graph TD
    A["NcSession::open"] --> B{"Is NC Open & Running?"}
    B -- Yes --> C["Return Active NcSession"]
    B -- No --> D{"Policy is Headed?"}
    D -- No --> E["Err: closed_center_policy_error"]
    D -- Yes --> F["Capture frontmost_app"]
    F --> G["require_automation_permission"]
    G --> H["open_nc & wait_for_nc_ready"]
    H --> I["Return Managed NcSession"]

    style A fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
```
*Diagram: `NcSession` Activation Flow mapping Natural Language concepts to `NcSession::open`.*

Sources: `[crates/macos/src/notifications/nc_session.rs:27-77]()`

### Session Cleanup and Drop Safety

Session teardown is wrapped by `close_session`, which combines the primary operation result with cleanup routines [crates/macos/src/notifications/nc_session.rs:5-10](). If an operation fails or panics, `Drop` implementation calls `cleanup_with` to close the Notification Center interface and restore the user's previous frontmost application [crates/macos/src/notifications/nc_session.rs:113-176]().

Sources: `[crates/macos/src/notifications/nc_session.rs:5-176]()`

---

## 2. Notification Listing and Filtering

Discovering active notifications relies on querying the accessibility tree of the Notification Center process (`pid`) obtained from the active session.

### Entry Listing (`list_entries`)

The `list_notifications` function delegates to `list_from_nc`, which retrieves notification items via `list_entries` [crates/macos/src/notifications/list.rs:7-25](). 

```rust
pub(super) fn list_entries(
    filter: &NotificationFilter,
    pid: i32,
    deadline: Deadline,
) -> Result<Vec<NotificationEntry>, AdapterError> {
    let app = element_for_pid(pid);
    let windows = crate::notifications::read::children_for_attribute(&app, "AXWindows", deadline)?;
    if windows.is_empty() {
        return Ok(vec![]);
    }
    let mut scan = super::scan::NotificationScan::new(filter, deadline);
    for window in &windows {
        let top_children = crate::notifications::read::children(window, deadline)?;
        scan.collect(&top_children, 0)?;
        if scan.is_full() {
            break;
        }
    }
    Ok(scan.finish())
}
```
*Defined at `[crates/macos/src/notifications/list.rs:34-56]()`.*

### Text and App Filtering

Once raw accessibility elements are scanned, `matches_filters` evaluates whether an individual notification matches the user-supplied `app_filter` or text search query [crates/macos/src/notifications/list.rs:58-81]().

```mermaid
graph TD
    A["list_notifications"] --> B["NcSession::open"]
    B --> C["list_from_nc"]
    C --> D["list_entries"]
    D --> E["element_for_pid"]
    E --> F["Read AXWindows Attribute"]
    F --> G["NotificationScan::new"]
    G --> H["Scan Children Elements"]
    H --> I["matches_filters"]
    I --> J["Return Vec<NotificationInfo>"]

    style A fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
    style J fill:none,stroke:#000,stroke-width:1px
```
*Diagram: Notification Discovery Pipeline mapping query commands to `list_entries` and `NotificationScan`.*

Sources: `[crates/macos/src/notifications/list.rs:7-81]()`

---

## 3. Notification Actions and Dismissal

Users and AI agents can dismiss single notifications, dismiss all matching notifications, or invoke specific actions attached to a notification card.

### Dismissal Strategies (`dismiss_entry`)

When `dismiss_notification` or `dismiss_all` executes, `dismiss_impl` or `dismiss_all_impl` finds the target entry and invokes `dismiss_entry` [crates/macos/src/notifications/actions.rs:12-106](). 

`dismiss_entry` employs a tiered fallback strategy to ensure reliability across different macOS versions and notification types:
1. **Direct AX Actions**: Attempts `AXDismiss` and `AXRemoveFromParent` directly on the notification element [crates/macos/src/notifications/actions.rs:117-123]().
2. **Child Button Search**: Inspects notification child elements for an `AXButton` role whose title or description matches `"close"`, `"clear"`, or `"dismiss"`, executing `AXPress` [crates/macos/src/notifications/actions.rs:125-134, 165-199]().
3. **Hover-assisted Reveal**: If pointer movement is permitted by `InteractionPolicy` (`allow_cursor_move`), it hovers the cursor over the notification element to reveal hidden close controls, re-scans children, and presses the dismiss button [crates/macos/src/notifications/actions.rs:135-162]().

```rust
fn dismiss_entry(
    entry: &super::list::NotificationEntry,
    policy: InteractionPolicy,
    filter: &NotificationFilter,
    matching_before: usize,
    pid: i32,
    deadline: Deadline,
) -> Result<(), AdapterError> {
    for action in ["AXDismiss", "AXRemoveFromParent"] {
        let outcome =
            crate::actions::ax_helpers::try_ax_action_or_err(&entry.element, action, deadline);
        if strategy_verified(outcome, entry, filter, matching_before, pid, deadline)? {
            return Ok(());
        }
    }
    // ... falls back to child button inspection and cursor hover ...
}
```
*Defined at `[crates/macos/src/notifications/actions.rs:109-162]()`.*

Sources: `[crates/macos/src/notifications/actions.rs:1-199]()`

---

# Page: Windows Adapter

# Windows Adapter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/platforms/windows.mdx](apps/docs/content/docs/platforms/windows.mdx)
- [crates/windows/src/actions/scroll_into_view.rs](crates/windows/src/actions/scroll_into_view.rs)
- [crates/windows/src/actions/scroll_ladder.rs](crates/windows/src/actions/scroll_ladder.rs)
- [crates/windows/src/actions/scroll_ladder_tests.rs](crates/windows/src/actions/scroll_ladder_tests.rs)
- [crates/windows/src/input/keyboard/keyboard_text.rs](crates/windows/src/input/keyboard/keyboard_text.rs)
- [crates/windows/src/input/keyboard/keyboard_text_tests.rs](crates/windows/src/input/keyboard/keyboard_text_tests.rs)
- [crates/windows/src/system/capture/capture_envelope_parity_tests.rs](crates/windows/src/system/capture/capture_envelope_parity_tests.rs)
- [crates/windows/src/system/capture/capture_live_breadth_tests.rs](crates/windows/src/system/capture/capture_live_breadth_tests.rs)
- [crates/windows/src/system/capture/capture_test_support.rs](crates/windows/src/system/capture/capture_test_support.rs)
- [crates/windows/src/system/capture/capture_window_tests.rs](crates/windows/src/system/capture/capture_window_tests.rs)
- [crates/windows/src/system/capture/native_call.rs](crates/windows/src/system/capture/native_call.rs)
- [crates/windows/src/system/capture/screenshot_tests.rs](crates/windows/src/system/capture/screenshot_tests.rs)
- [crates/windows/src/system/launch.rs](crates/windows/src/system/launch.rs)
- [crates/windows/src/system/launch_path.rs](crates/windows/src/system/launch_path.rs)
- [crates/windows/src/tree/automation.rs](crates/windows/src/tree/automation.rs)
- [crates/windows/src/tree/live_read.rs](crates/windows/src/tree/live_read.rs)
- [crates/windows/src/tree/minimized.rs](crates/windows/src/tree/minimized.rs)
- [tests/e2e-windows/InteractionHeaded.ps1](tests/e2e-windows/InteractionHeaded.ps1)
- [tests/e2e-windows/InteractionPress.ps1](tests/e2e-windows/InteractionPress.ps1)
- [tests/e2e-windows/InteractionScroll.ps1](tests/e2e-windows/InteractionScroll.ps1)
- [tests/e2e-windows/scenarios/Interaction.ps1](tests/e2e-windows/scenarios/Interaction.ps1)
- [tests/fixture-app-windows/FixtureCardsClicks.cs](tests/fixture-app-windows/FixtureCardsClicks.cs)
- [tests/fixture-app-windows/FixtureCardsScroll.cs](tests/fixture-app-windows/FixtureCardsScroll.cs)

</details>



## Purpose and Scope

The Windows adapter (`crates/windows`) implements the platform-agnostic `PlatformAdapter` trait for Microsoft Windows. It leverages Microsoft UI Automation (UIA) for desktop accessibility tree traversal and element inspection, Win32 APIs for process lifecycle management and window operations, `SendInput` for keyboard/mouse synthesis, and modern graphics capture APIs (`Windows.Graphics.Capture` and `PrintWindow`) for screen capture. 

This page provides a high-level architectural overview of the Windows adapter components. For details regarding shell surfaces, taskbars, action centers, and the detached surface host renderer, see [Windows Shell Surfaces and Cursor Overlay](#4.2.1).

---

## UI Automation Tree and Element Resolution

The Windows adapter builds accessibility snapshots by querying the UIA client core (`crates/windows/src/tree/automation.rs`). Because UIA client initialization is non-re-entrant across threads, the adapter serializes initial touches via a thread-safe mutex and maintains thread-local client instances (`crates/windows/src/tree/automation.rs:119-156`).

When interacting with frozen or non-responsive applications, the adapter detects unresponsive window message loops and surfaces structured retryable errors containing explicit diagnostic metadata (`crates/windows/src/tree/automation.rs:45-57`).

```mermaid
graph TD
    sub:natural["Natural Language Space"]
    code:entity["Code Entity Space"]

    sub:init["UI Automation Initialization"] --> code:client["crates/windows/src/tree/automation.rs:automation_client"]
    sub:tree["Tree Traversal & Nodes"] --> code:element["crates/windows/src/tree/element.rs:UIAElement"]
    sub:unresponsive["Unresponsive Window Detection"] --> code:error["crates/windows/src/tree/automation.rs:unresponsive_window_error"]

    style sub:natural fill:none,stroke:#000
    style code:entity fill:none,stroke:#000
```
*Diagram 1: Bridging Natural Language concepts of Windows UIA management to code entities in `crates/windows/src/tree/automation.rs`.*

Sources: `crates/windows/src/tree/automation.rs:45-156`

---

## Scroll Ladder and Viewport Visibility

When executing `scroll-to` or related view positioning actions, if an element lacks `ScrollItemPattern` or leaves geometry unchanged, the adapter invokes an ancestor-scroll ladder (`crates/windows/src/actions/scroll_ladder.rs`). 

The ladder climbs up to `MAX_ANCESTOR_SCROLLS` (10) ancestor viewports, validating visibility through bounding box intersections, offscreen flags, and positive area checks before concluding delivery status (`crates/windows/src/actions/scroll_ladder.rs:15-84`).

```mermaid
graph TD
    sub:natural["Natural Language Space"]
    code:entity["Code Entity Space"]

    sub:ladder["Ancestor Scroll Ladder"] --> code:max["crates/windows/src/actions/scroll_ladder.rs:MAX_ANCESTOR_SCROLLS"]
    sub:metrics["Viewport Center Calculation"] --> code:percent["crates/windows/src/actions/scroll_ladder.rs:centered_scroll_percent"]
    sub:visibility["Visibility Verification"] --> code:verify["crates/windows/src/actions/scroll_ladder.rs:visibility_verified"]

    style sub:natural fill:none,stroke:#000
    style code:entity fill:none,stroke:#000
```
*Diagram 2: Mapping abstract scroll behaviors to code entities in `crates/windows/src/actions/scroll_ladder.rs`.*

Sources: `crates/windows/src/actions/scroll_ladder.rs:10-163`

---

## Keyboard Text Synthesis

Text input (`type_text`) is synthesized via low-level Win32 `SendInput` calls carrying `KEYEVENTF_UNICODE` flags (`crates/windows/src/input/keyboard/keyboard_text.rs`). To ensure strict deadline adherence and per-chunk delivery accounting, payloads are chunked into units of up to 32 UTF-16 code units without splitting surrogate pairs (`crates/windows/src/input/keyboard/keyboard_text.rs:20-57`). CR-LF pairs are normalized to single line breaks to prevent double-typing artifacts (`crates/windows/src/input/keyboard/keyboard_text.rs:163-172`).

Sources: `crates/windows/src/input/keyboard/keyboard_text.rs:1-179`

---

## Launch Paths and Process Management

Launching applications and managing windows is handled via `crates/windows/src/system/launch.rs` and `crates/windows/src/system/launch_path.rs`. The adapter resolves absolute paths or bare names against system directories (`crates/windows/src/system/launch_path.rs:53-82`), validates launch options and argument sizes against strict safety caps (`crates/windows/src/system/launch_path.rs:25-51`), and constructs safe environment blocks while sanitizing collision keys (`crates/windows/src/system/launch_path.rs:94-156`). 

During application startup, the adapter observes spawned window handles, filtering out unobservable race conditions while respecting overall timeouts (`crates/windows/src/system/launch.rs:22-68`).

Sources: `crates/windows/src/system/launch.rs:22-160`, `crates/windows/src/system/launch_path.rs:1-156`

---

## Screen Capture and Minimized Windows

Screen captures are performed using either legacy `PrintWindow` hooks or modern `Windows.Graphics.Capture` (WGC) sessions depending on OS support and capability flags (`crates/windows/src/system/capture/capture_live_breadth_tests.rs`). Minimized windows and occluded surfaces require specialized observation routines to ensure correct buffer allocation and dimension scaling (`crates/windows/src/system/capture/capture_envelope_parity_tests.rs`).

Sources: `crates/windows/src/system/capture/capture_live_breadth_tests.rs:1-113`, `crates/windows/src/system/capture/capture_envelope_parity_tests.rs:52-131`

---

## UIPI Constraints and Security Boundaries

Windows User Interface Privilege Isolation (UIPI) restricts lower-integrity processes from sending window messages or input synthetic commands to higher-integrity targets. The adapter enforces preflight policy checks (`CommandPolicy`) and returns explicit `POLICY_DENIED` errors with `not_delivered` dispositions when commands violate system integrity boundaries or attempt restricted hotkeys (e.g., blocked meta-key combinations) (`tests/e2e-windows/InteractionPress.ps1:63-75`).

Sources: `tests/e2e-windows/InteractionPress.ps1:63-75`

---

## Windows Shell Surfaces and Cursor Overlay

For details regarding Start menu, taskbar, action-center surfaces, the `SurfaceHost` detached renderer, multi-monitor coordinate translation, and cursor image overlays, see [Windows Shell Surfaces and Cursor Overlay](#4.2.1).

Sources: `apps/docs/content/docs/platforms/windows.mdx`

---

# Page: Windows Shell Surfaces and Cursor Overlay

# Windows Shell Surfaces and Cursor Overlay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/windows/Cargo.toml](crates/windows/Cargo.toml)
- [crates/windows/src/system/cursor_overlay/cursor_image.rs](crates/windows/src/system/cursor_overlay/cursor_image.rs)
- [crates/windows/src/system/cursor_overlay/cursor_image_tests.rs](crates/windows/src/system/cursor_overlay/cursor_image_tests.rs)
- [crates/windows/src/system/cursor_overlay/geometry.rs](crates/windows/src/system/cursor_overlay/geometry.rs)
- [crates/windows/src/system/cursor_overlay/mod.rs](crates/windows/src/system/cursor_overlay/mod.rs)
- [crates/windows/src/system/cursor_overlay/monitors.rs](crates/windows/src/system/cursor_overlay/monitors.rs)
- [crates/windows/src/system/cursor_overlay/monitors_tests.rs](crates/windows/src/system/cursor_overlay/monitors_tests.rs)
- [crates/windows/src/system/cursor_overlay/presentation.rs](crates/windows/src/system/cursor_overlay/presentation.rs)
- [crates/windows/src/system/cursor_overlay/render.rs](crates/windows/src/system/cursor_overlay/render.rs)
- [crates/windows/src/system/cursor_overlay/surface_host.rs](crates/windows/src/system/cursor_overlay/surface_host.rs)
- [crates/windows/src/system/cursor_overlay/window.rs](crates/windows/src/system/cursor_overlay/window.rs)
- [skills/agent-desktop-windows/references/shell-and-overlay.md](skills/agent-desktop-windows/references/shell-and-overlay.md)

</details>



## Purpose and Scope

This page documents the Windows-specific implementation details for OS shell surfaces (such as the Start menu, taskbar, system tray, and Action Center), the notification subsystem, and the detached cursor overlay renderer (`SurfaceHost`) managed by `agent-desktop-windows`. It covers how shell windows are raised and inspected via UI Automation (UIA), how the detached cursor renderer communicates over local pipes, and how frames are composed, layered, and presented using Win32 GDI and layered windows.

---

## 1. Windows Shell Surfaces and Notification Integration

The Windows platform adapter handles system-level shell surfaces that fall outside standard application window inventories. Surfaces are exposed via commands such as `open-system-surface --surface <kind>` and read via `snapshot --surface <kind>`.

### Shell Surface Kinds

The supported shell surface kinds and their behaviors are defined in shell reference documentation:
- `start-menu`: Invoked via virtual key equivalents or shell automation. Prior to Windows 11, it presents a search overlay rooted at a `SearchTextBox`.
- `taskbar`: Promoted notification area items and taskbar elements.
- `system-tray`: Promoted notification-area items.
- `system-tray-overflow`: Overflow flyout items. Requires raising the flyout first via `open-system-surface --surface system-tray-overflow` to satisfy occlusion checks.
- `action-center`: Houses quick actions and notifications. Replaces deprecated quick-settings.

Strict headless execution refuses system surface commands with `POLICY_DENIED` unless global `--headed` is specified. Window handles use the format `w-<hwnd>`.

### Notification Subsystem

Notifications are read and driven through UI Automation targeting the Action Center. The reader keys on specific landmark `AutomationId` values:
- `MainListView`: Present when notifications are available.
- Empty-state shape: Present when the center has zero notifications.
- `ClearAllButton`: Top-level control to clear notifications.

Read operations require the Action Center to be open. Under strict headless configurations, reading closed centers triggers `POLICY_DENIED`, whereas `--headed` automatically raises the center and restores desktop state afterward.

```
+-----------------------------------------------------------------+
| Natural Language Space: Action Center & Shell Surface Operations|
+-----------------------------------------------------------------+
                                |
                                v
+-----------------------------------------------------------------+
| Code Entity Space: UIA Landmarks & Shell Commands               |
| - open-system-surface [--surface <kind>]                        |
| - list-notifications / dismiss-notification                     |
| - UIA AutomationId: "MainListView", "ClearAllButton"            |
+-----------------------------------------------------------------+
```

Sources: `skills/agent-desktop-windows/references/shell-and-overlay.md:1-77`

---

## 2. Cursor Overlay Architecture and `SurfaceHost`

The Windows cursor overlay is implemented as a detached child process of the CLI binary that outlives individual short-lived CLI invocations. Communication occurs over a local control transport pipe.

### The `SurfaceHost` Lifecycle

The renderer state is managed by `SurfaceHost`, which samples a monotonic clock rather than counting frames to track motion trajectory (`CursorMotion`). Control processing is split into two phases to optimize responsiveness:

1. **`apply`**: Executes synchronously before answering the control sender. It adopts visual styles, updates captions, and repositions the cursor via travel logic so that the cursor is already at its destination when an action dispatches [crates/windows/src/system/cursor_overlay/surface_host.rs:72-105]().
2. **`settle`**: Executes asynchronously *after* the sender has been answered and the connection released. It handles non-blocking flourish animations, such as easing in the label card or rendering click ripples, while allowing subsequent control commands to be read concurrently [crates/windows/src/system/cursor_overlay/surface_host.rs:114-135]().

```mermaid
graph TD
    A["CursorOverlayControl"] -->|Dispatched| B["SurfaceHost::apply"]
    B -->|Adopt Style & Label| C["Cursor Travel / Position Update"]
    B -->|Acknowledge Sender| D["Client Action Unblocked"]
    D --> E["SurfaceHost::settle"]
    E -->|Asynchronous| F["Card Reveal & Click Ripple Effects"]
```
*Figure 1: Two-phase control processing in `SurfaceHost` bridging request acknowledgement and asynchronous flourish rendering.*

Sources: `crates/windows/src/system/cursor_overlay/mod.rs:1-51]`, `crates/windows/src/system/cursor_overlay/surface_host.rs:1-157]()`

---

## 3. Rendering Pipeline, Geometry, and `OverlayWindow`

The overlay relies on a specialized Win32 window (`OverlayWindow`) and a pure composition engine (`render::compose`) that produces alpha-blended buffers without requiring direct desktop interaction during layout tests.

### Window Extended Styles

`OverlayWindow::create` initializes a topmost, click-through, non-activating window using extended styles [crates/windows/src/system/cursor_overlay/window.rs:62-101]():
- `WS_EX_LAYERED`: Enables alpha-blended updates via `UpdateLayeredWindow`.
- `WS_EX_TRANSPARENT`: Guarantees click-through behavior (input events pass through the window to applications beneath).
- `WS_EX_TOOLWINDOW`: Prevents appearance in taskbar alt-tab menus.
- `WS_EX_NOACTIVATE`: Ensures the window never steals focus when created, shown, painted, or moved.
- `WS_EX_TOPMOST`: Keeps the overlay above standard windows.

### Frame Composition

The composition engine (`crates/windows/src/system/cursor_overlay/render.rs`) computes bounding boxes and draws UI elements into a transparent backing `Surface`:

| Module / Struct | File Path | Role |
| :--- | :--- | :--- |
| `SurfaceHost` | `crates/windows/src/system/cursor_overlay/surface_host.rs` | Coordinates renderer state, motion phases, and session end watches. |
| `OverlayWindow` | `crates/windows/src/system/cursor_overlay/window.rs` | Encapsulates Win32 window creation, message pumping, and `UpdateLayeredWindow` calls. |
| `Frame` & `Composed` | `crates/windows/src/system/cursor_overlay/render.rs` | Resolves tip position, styles, ripples, highlights, and label boxes into pixel surfaces. |
| `geometry` | `crates/windows/src/system/cursor_overlay/geometry.rs` | Provides pure coordinate calculations for glyphs, bubbles, and highlights. |

```
+-----------------------------------------------------------------+
| Natural Language Space: Detached Overlay Window & Presentation  |
+-----------------------------------------------------------------+
                                |
                                v
+-----------------------------------------------------------------+
| Code Entity Space: Win32 Integration & Composition              |
| - OverlayWindow::create() (WS_EX_LAYERED, WS_EX_TRANSPARENT)    |
| - render::compose(frame: &Frame<'_>) -> Composed                |
| - window::OverlayWindow::present(...)                           |
+-----------------------------------------------------------------+
```

Sources: `crates/windows/src/system/cursor_overlay/window.rs:1-174]`, `crates/windows/src/system/cursor_overlay/render.rs:1-136]()`

---

## 4. Monitors and Display Topology

Monitor topology and positioning are handled in `crates/windows/src/system/cursor_overlay/monitors.rs`. To allow unit testing of mixed-DPI or multi-monitor arrangements that cannot be physically observed on single-monitor runner rigs, monitor selection is decoupled from Win32 API calls via the `OverlayMonitor` struct.

### Key Functions

- `monitor_for_point(monitors: &[OverlayMonitor], point: &Point) -> Option<&OverlayMonitor>`: Determines which monitor contains a given physical pixel coordinate. If a point falls in the gap between non-adjacent monitors, it selects the nearest monitor deterministically based on squared distance to the monitor center [crates/windows/src/system/cursor_overlay/monitors.rs:33-51]().
- `resting_point(monitors: &[OverlayMonitor]) -> Option<Point>`: Computes the midpoint of the primary monitor's work area, serving as the initial resting coordinate for the cursor overlay before any action places it [crates/windows/src/system/cursor_overlay/monitors.rs:55-64]().

Sources: `crates/windows/src/system/cursor_overlay/monitors.rs:1-78]`, `crates/windows/src/system/cursor_overlay/monitors_tests.rs:1-115]()`

---

## 5. Cursor Image Pipeline and Caching

Custom cursor images (PNG files supplied via configuration) are decoded and cached per-thread to avoid redundant disk reads and decoding overhead.

### Caching and Premultiplication

- **`FileStamp`**: Tracks file length and modification time (`(u64, Option<SystemTime>)`) to invalidate cached decodes whenever the underlying PNG file is replaced or modified [crates/windows/src/system/cursor_overlay/cursor_image.rs:25-52]().
- **Premultiplied BGRA**: Decoded PNG pixels are converted into premultiplied BGRA format so that raster composition performs source-over alpha blending efficiently [crates/windows/src/system/cursor_overlay/cursor_image.rs:108-165]().
- **Error Resilience**: If a PNG file fails to decode (e.g., corrupted data or partial write), the failure is not permanently cached; subsequent render frames retry decoding once the file stamp changes [crates/windows/src/system/cursor_overlay/cursor_image_tests.rs:93-104]().

Sources: `crates/windows/src/system/cursor_overlay/cursor_image.rs:1-170]`, `crates/windows/src/system/cursor_overlay/cursor_image_tests.rs:1-105]()`

---

# Page: Linux Adapter

# Linux Adapter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/platforms/linux.mdx](apps/docs/content/docs/platforms/linux.mdx)
- [crates/core/src/trace/trace_tests.rs](crates/core/src/trace/trace_tests.rs)
- [crates/core/src/tree/renderer_accessibility_tests.rs](crates/core/src/tree/renderer_accessibility_tests.rs)
- [crates/linux/src/system/launch/launch_tests.rs](crates/linux/src/system/launch/launch_tests.rs)
- [crates/linux/src/system/process/proc_scan.rs](crates/linux/src/system/process/proc_scan.rs)
- [crates/linux/src/system/process/proc_scan_tests.rs](crates/linux/src/system/process/proc_scan_tests.rs)
- [crates/macos/src/input/clipboard/clipboard_helper_process.rs](crates/macos/src/input/clipboard/clipboard_helper_process.rs)
- [crates/macos/src/system/permissions/permission_helper_tests.rs](crates/macos/src/system/permissions/permission_helper_tests.rs)
- [crates/macos/src/system/process/process_state_tests.rs](crates/macos/src/system/process/process_state_tests.rs)
- [crates/windows/src/notifications/actions.rs](crates/windows/src/notifications/actions.rs)
- [docs/solutions/runtime-errors/a-gnome-shell-surface-can-pass-every-adapter-test-and-still-get-no-ref.md](docs/solutions/runtime-errors/a-gnome-shell-surface-can-pass-every-adapter-test-and-still-get-no-ref.md)
- [docs/solutions/runtime-errors/an-atspi-write-that-returns-success-has-not-changed-anything.md](docs/solutions/runtime-errors/an-atspi-write-that-returns-success-has-not-changed-anything.md)

</details>



The Linux adapter implements the platform-agnostic `PlatformAdapter` trait using AT-SPI2 (Assistive Technology Service Provider Interface) over D-Bus `[apps/docs/content/docs/platforms/linux.mdx:1-7]`. It handles accessibility tree traversal, process scanning, application launching, clipboard operations via native helpers, and GNOME Shell surface quirks across X11 and Wayland sessions `[apps/docs/content/docs/platforms/linux.mdx:1-16]`.

---

## 1. AT-SPI Tree Traversal and Write Verification

The adapter queries accessibility nodes via AT-SPI D-Bus interfaces. A primary challenge on Linux toolkits (GTK3, GTK4, Qt 6, Firefox, and Chromium) is that an AT-SPI write operation returning success does not guarantee that the target widget has updated its state `[docs/solutions/runtime-errors/an-atspi-write-that-returns-success-has-not-changed-anything.md:1-19]`.

To ensure reliability, the write pipeline implements strict pre-flight checks and post-write read-backs:
- **Editability Gates**: Before dispatching `EditableText.SetTextContents` or `Value` modifications, the adapter evaluates `writable` status using the `EDITABLE` and `READ_ONLY` state bits `[docs/solutions/runtime-errors/an-atspi-write-that-returns-success-has-not-changed-anything.md:28-31]`.
- **Read-Back Validation (`judge`)**: For standard fields, the adapter reads the value before the call, invokes the write, and reads it again `[docs/solutions/runtime-errors/an-atspi-write-that-returns-success-has-not-changed-anything.md:31-32]`. If the post-read matches the pre-read value, it classifies the result as `write_ignored` (`ACTION_FAILED`), preventing silent no-op failures.
- **Secure Fields**: Fields matching role number `40` (or flagged as secure) bypass read-backs to prevent leaking passwords into traces, replacing written text with `[withheld]` `[docs/solutions/runtime-errors/an-atspi-write-that-returns-success-has-not-changed-anything.md:33-35]`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["User requests text write"] --> B["Adapter checks editability & role"]
        B --> C["Send AT-SPI write request"]
        C --> D["Perform read-back validation"]
        D --> E["Verify if value changed"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        F["text_write::writable"] --> G["EditableText.SetTextContents"]
        G --> H["text_write::judge"]
        H --> I["mutation::classify_write"]
    end

    A -.-> F
    C -.-> G
    D -.-> H
    E -.-> I
```

Sources:
- `docs/solutions/runtime-errors/an-atspi-write-that-returns-success-has-not-changed-anything.md`
- `apps/docs/content/docs/platforms/linux.mdx`

---

## 2. Process Scanning and Session Isolation

The adapter locates running processes by scanning `/proc` directories and validating their environment variables to ensure they belong to the active user session `[crates/linux/src/system/process/proc_scan.rs:9-53]`.

The `SessionKey` struct isolates target processes by comparing session bus addresses and runtime directories:
- Reads `DBUS_SESSION_BUS_ADDRESS`, `DBUS_STARTER_ADDRESS`, and `XDG_RUNTIME_DIR` from `/proc/{pid}/environ` `[crates/linux/src/system/process/proc_scan.rs:30-45]`.
- Rejects processes from foreign desktop sessions or other users, even if their binary names match `[crates/linux/src/system/process/proc_scan.rs:27-30]`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Scan all PIDs in /proc"] --> B["Read candidate process environment"]
        B --> C["Compare session bus and runtime dir"]
        C --> D["Match application name against query"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        E["find_running"] --> F["SessionKey::of_this_process"]
        F --> G["SessionKey::owns"]
        G --> H["process_facts::read"]
        H --> I["name_matches"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> I
```

Sources:
- `crates/linux/src/system/process/proc_scan.rs`
- `crates/linux/src/system/process/proc_scan_tests.rs`

---

## 3. Process Launch Infrastructure

Application launch is handled via process isolation controls, setting up argv, environment variables, working directories, and standard stream redirection `[crates/linux/src/system/launch/launch_tests.rs:1-110]`.

Key mechanics include:
- **Argument & Environment Validation**: Strict validation rejects null bytes in arguments or environment keys before spawning `[crates/linux/src/system/launch/launch_tests.rs:66-85]`.
- **Stream Redirection**: Standard input, output, and error streams are redirected to `/dev/null` by default `[crates/linux/src/system/launch/launch_tests.rs:160-192]`.
- **Process Group Isolation**: Spawned children are assigned unique process groups to ensure clean cleanup and reaping behavior `[crates/linux/src/system/launch/launch_tests.rs:106-108]`.

Sources:
- `crates/linux/src/system/launch/launch_tests.rs`

---

## 4. Clipboard Owner Helper

On X11 sessions, clipboard management requires an external owner helper binary (`agent-desktop-linux-clipboard-owner`) to maintain clipboard contents when the CLI process exits or hands off data `[apps/docs/content/docs/platforms/linux.mdx:14]`.
- **Binary Requirements**: The binary must be located adjacent to the main `agent-desktop` executable or installed via workspace packaging `[apps/docs/content/docs/platforms/linux.mdx:14]`.
- **Wayland Alternative**: On Wayland sessions, clipboard interactions delegate directly to `wl-clipboard` utilities (`wl-copy` / `wl-paste`) `[apps/docs/content/docs/platforms/linux.mdx:13, 74]`.
- **Failure Modes**: Missing helper binaries or unavailable clipboard tools trigger a `PLATFORM_NOT_SUPPORTED` error code with specific delivery semantics `[apps/docs/content/docs/platforms/linux.mdx:74]`.

Sources:
- `apps/docs/content/docs/platforms/linux.mdx`
- `crates/macos/src/input/clipboard/clipboard_helper_process.rs` *(architecture parallel)*

---

## 5. GNOME Shell Quirks and Shell Surfaces

GNOME Shell surfaces (such as status notifier trays, quick settings, and notifications) exhibit structural behaviors that differ from standard desktop applications `[docs/solutions/runtime-errors/a-gnome-shell-surface-can-pass-every-adapter-test-and-still-get-no-ref.md:21-24]`.

| GNOME Shell Component | Observed Quirk | Adapter Handling |
| :--- | :--- | :--- |
| **Status Tray Items** | Tray items sit several levels below panel containers as nameless groups with unknown offscreen states `[docs/solutions/runtime-errors/a-gnome-shell-surface-can-pass-every-adapter-test-and-still-get-no-ref.md:28]`. | Avoid direct child lookups; use `RuntimeId` evidence for valid node identification `[docs/solutions/runtime-errors/a-gnome-shell-surface-can-pass-every-adapter-test-and-still-get-no-ref.md:27-28]`. |
| **Shell Popups** | Tray item popups do not expose standard application menu surfaces `[docs/solutions/runtime-errors/a-gnome-shell-surface-can-pass-every-adapter-test-and-still-get-no-ref.md:30]`. | Read entries via `dbusmenu` data sources and trigger actions through `Event(id, "clicked")` rather than waiting for menu surfaces `[docs/solutions/runtime-errors/a-gnome-shell-surface-can-pass-every-adapter-test-and-still-get-no-ref.md:30]`. |
| **Notifications** | Notification signals are emitted from shell-specific D-Bus unique names rather than `org.freedesktop.Notifications` `[docs/solutions/runtime-errors/a-gnome-shell-surface-can-pass-every-adapter-test-and-still-get-no-ref.md:29]`. | Monitor D-Bus interfaces directly (via `dbus-monitor`) matching the sender's unique name before triggering click actions `[docs/solutions/runtime-errors/a-gnome-shell-surface-can-pass-every-adapter-test-and-still-get-no-ref.md:29, 36]`. |

Sources:
- `docs/solutions/runtime-errors/a-gnome-shell-surface-can-pass-every-adapter-test-and-still-get-no-ref.md`
- `apps/docs/content/docs/platforms/linux.mdx`

---

# Page: FFI C Library

# FFI C Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.githooks/pre-commit](.githooks/pre-commit)
- [crates/core/src/actionability/evaluate.rs](crates/core/src/actionability/evaluate.rs)
- [crates/core/src/actionability/gates.rs](crates/core/src/actionability/gates.rs)
- [crates/core/src/actionability/requirements.rs](crates/core/src/actionability/requirements.rs)
- [crates/ffi/Cargo.toml](crates/ffi/Cargo.toml)
- [crates/ffi/include/agent_desktop.h](crates/ffi/include/agent_desktop.h)
- [crates/ffi/src/adapter.rs](crates/ffi/src/adapter.rs)
- [crates/ffi/src/commands/mod.rs](crates/ffi/src/commands/mod.rs)
- [crates/ffi/src/convert/string.rs](crates/ffi/src/convert/string.rs)
- [crates/ffi/src/types/policy_kind.rs](crates/ffi/src/types/policy_kind.rs)
- [crates/ffi/tests/c_abi_passthrough.rs](crates/ffi/tests/c_abi_passthrough.rs)
- [crates/macos/src/tree/query/child_read.rs](crates/macos/src/tree/query/child_read.rs)
- [crates/macos/src/tree/query/child_read_budget.rs](crates/macos/src/tree/query/child_read_budget.rs)

</details>



The `agent-desktop-ffi` crate (`crates/ffi/`) provides a stable C-ABI surface (`cdylib`) enabling non-Rust consumers—such as Python processes, C/C++ applications, and other foreign runtimes—to initialize platform adapters, observe accessibility trees, execute actions, and manage desktop automation sessions.

Sources: [crates/ffi/Cargo.toml:1-14](), [crates/ffi/include/agent_desktop.h:7-40]()

## Architecture and Overview

The FFI layer acts as a thin translation boundary between foreign callers and `agent-desktop-core`. It manages opaque handles (`AdAdapter`), enforces memory safety and string length bounds (`AD_MAX_STRING_BYTES`), traps Rust panics across FFI boundaries, and serializes command results into JSON envelopes or error codes (`AdResult`).

```mermaid
graph TD
    sub:Foreign["Foreign Client (Python/C)"] --> ffi["agent-desktop-ffi C-ABI (crates/ffi/src/adapter.rs)"]
    ffi --> core["agent-desktop-core"]
    core --> macos["agent-desktop-macos"]
    core --> windows["agent-desktop-windows"]
    core --> linux["agent-desktop-linux"]
```
*Diagram 1: FFI Architectural Routing and Boundaries*

Sources: [crates/ffi/src/adapter.rs:19-156](), [crates/ffi/include/agent_desktop.h:184-206]()

---

## 5.1 C API Reference and ABI Versioning

For details, see [C API Reference and ABI Versioning](#5.1).

The C API surface consists of `ad_*` prefixed functions covering adapter lifecycle management (`ad_adapter_create`, `ad_adapter_destroy`), snapshot observation (`ad_snapshot`), and element interaction (`ad_execute_by_ref`). Runtime compatibility is secured via the `AD_ABI_VERSION_MAJOR` constant and the `ad_init` handshake, protecting against header/dylib drift. 

Struct layouts are pinned via explicit byte size constants (e.g., `AD_ACTION_SIZE`, `AD_WAIT_ARGS_SIZE`) and verified through cbindgen header generation (`crates/ffi/include/agent_desktop.h`). Foreign strings are strictly bounded by `AD_MAX_STRING_BYTES` to prevent hostile memory traversal, and non-null allocated output strings must be explicitly freed using `ad_free_string()`.

Sources: [crates/ffi/include/agent_desktop.h:55-171](), [crates/ffi/src/adapter.rs:158-193](), [crates/ffi/src/convert/string.rs:56-64]()

---

## 5.2 FFI Testing and Build/Link Guidance

For details, see [FFI Testing and Build/Link Guidance](#5.2).

Testing the FFI crate involves layout assertions, roundtrip validation of C structs, panic-unwind safety probes, and stub-adapter passthrough test suites (`c_abi_passthrough.rs`). Integration is commonly tested via Python `ctypes` binding scripts.

The crate builds as both a `cdylib` and an `rlib`, allowing native linking into embedders or standalone dynamic library distribution. Development workflows rely on workspace pre-commit hooks to verify header synchronisation via `cbindgen --verify`.

```mermaid
graph TD
    rustSrc["Rust Source files (crates/ffi/src/)"] --> cbindgen["cbindgen Tooling"]
    cbindgen --> header["C Header (crates/ffi/include/agent_desktop.h)"]
    cargoBuild["Cargo Build (cdylib)"] --> dylib["libagent_desktop_ffi"]
    header --> ctypes["Python ctypes / Foreign Bindings"]
    dylib --> ctypes
```
*Diagram 2: FFI Build, Header Generation, and Binding Pipeline*

Sources: [crates/ffi/Cargo.toml:8-13](), [crates/ffi/tests/c_abi_passthrough.rs:1-35](), [.githooks/pre-commit:134-154]()

---

# Page: C API Reference and ABI Versioning

# C API Reference and ABI Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/changelog.mdx](apps/docs/content/docs/changelog.mdx)
- [apps/docs/content/docs/ffi/api.mdx](apps/docs/content/docs/ffi/api.mdx)
- [apps/docs/content/docs/ffi/build-and-link.mdx](apps/docs/content/docs/ffi/build-and-link.mdx)
- [apps/docs/content/docs/ffi/index.mdx](apps/docs/content/docs/ffi/index.mdx)
- [apps/docs/content/docs/ffi/meta.json](apps/docs/content/docs/ffi/meta.json)
- [apps/docs/content/docs/ffi/ownership-and-threading.mdx](apps/docs/content/docs/ffi/ownership-and-threading.mdx)
- [apps/docs/content/docs/guides/batch.mdx](apps/docs/content/docs/guides/batch.mdx)
- [apps/docs/content/docs/guides/chromium-and-electron.mdx](apps/docs/content/docs/guides/chromium-and-electron.mdx)
- [apps/docs/content/docs/guides/headed-mode.mdx](apps/docs/content/docs/guides/headed-mode.mdx)
- [apps/docs/content/docs/guides/meta.json](apps/docs/content/docs/guides/meta.json)
- [crates/core/src/actionability/evaluate.rs](crates/core/src/actionability/evaluate.rs)
- [crates/core/src/actionability/gates.rs](crates/core/src/actionability/gates.rs)
- [crates/core/src/actionability/requirements.rs](crates/core/src/actionability/requirements.rs)
- [crates/ffi/cbindgen.toml](crates/ffi/cbindgen.toml)
- [crates/ffi/include/agent_desktop.h](crates/ffi/include/agent_desktop.h)
- [crates/ffi/src/abi_version.rs](crates/ffi/src/abi_version.rs)
- [crates/ffi/src/windows/to_core.rs](crates/ffi/src/windows/to_core.rs)
- [crates/ffi/tests/c_abi_init.rs](crates/ffi/tests/c_abi_init.rs)
- [crates/ffi/tests/c_abi_layout.rs](crates/ffi/tests/c_abi_layout.rs)
- [crates/macos/src/tree/query/child_read.rs](crates/macos/src/tree/query/child_read.rs)
- [crates/macos/src/tree/query/child_read_budget.rs](crates/macos/src/tree/query/child_read_budget.rs)

</details>



## Purpose and Scope

This section covers the technical architecture, ABI versioning guarantees, struct size pinning, header generation contracts, error handling mechanisms, and memory ownership rules of `agent-desktop-ffi` (`libagent_desktop_ffi`). The FFI library exposes the platform-agnostic core (`agent-desktop-core`) and platform adapters to non-Rust host runtimes (such as C, C++, and Python via `ctypes`) through a strict C-compatible Application Binary Interface (ABI).

Sources: `[apps/docs/content/docs/ffi/index.mdx:1-44]()`, `[crates/ffi/include/agent_desktop.h:1-40]()`

---

## C ABI Architecture and Entrypoint Layering

Foreign callers interact with `libagent_desktop_ffi` through two distinct layers:
1. **JSON Entrypoints**: High-level commands (e.g., `ad_snapshot`, `ad_execute_by_ref`, `ad_wait`) that accept primitive arguments and return owned JSON envelope strings mirroring the CLI outputs [apps/docs/content/docs/ffi/index.mdx:18-28]().
2. **Struct-Based Exact APIs**: Low-level typed calls (e.g., `ad_list_windows_exact`, `ad_launch_app_exact`, `ad_find_exact`) that operate on versioned, size-pinned structs [apps/docs/content/docs/ffi/index.mdx:18-28]().

```mermaid
graph TD
    subgraph "Foreign Host Space"
        A["Python ctypes / C Host"]
    end

    subgraph "agent-desktop-ffi (libagent_desktop_ffi)"
        B["ad_init / ad_abi_version"]
        C["ad_snapshot / ad_execute_by_ref"]
        D["ad_list_windows_exact"]
    end

    subgraph "agent-desktop-core"
        E["PlatformAdapter Trait"]
        F["RefStore & Resolution"]
    end

    A -->|"Call ad_* FFI"| B
    A -->|"JSON Entrypoints"| C
    A -->|"Exact Struct APIs"| D
    C -->|"Core Dispatch"| E
    D -->|"Native Handle Query"| E
    E -->|"State Management"| F
```

Sources: `[apps/docs/content/docs/ffi/index.mdx:18-28]`, `[crates/ffi/include/agent_desktop.h:1-40]()`

---

## ABI Versioning and the `ad_init` Handshake

To prevent undefined behavior caused by header-to-binary layout mismatches, `agent-desktop-ffi` enforces a compile-time and runtime ABI handshake.

### The Major Version Constant
The major ABI version is defined as `AD_ABI_VERSION_MAJOR` in the public header [crates/ffi/include/agent_desktop.h:43-56]():

```c
#define AD_ABI_VERSION_MAJOR 6
```

#### Version-Bump Rules
- **Increment Required**: Whenever a breaking change is made to the C ABI (e.g., removing or incompatibly changing an `ad_*` symbol, or altering the layout/size of any `repr(C)` struct).
- **No Increment Required**: Additive changes such as introducing new `ad_*` symbols or new `AdResult` codes.

### The Runtime Handshake
Consumers should invoke `ad_init(AD_ABI_VERSION_MAJOR)` immediately after loading the shared library [apps/docs/content/docs/ffi/index.mdx:36-39]():

```c
uint32_t ad_abi_version(void);
AdResult ad_init(uint32_t expected_major);
```

If the loaded dylib's major version does not match `expected_major`, `ad_init` returns `AD_RESULT_ERR_INVALID_ARGS`, and the host application must abort initialization rather than risk layout corruption.

Sources: `[apps/docs/content/docs/ffi/index.mdx:36-39]()`, `[crates/ffi/include/agent_desktop.h:43-56]()`, `[apps/docs/content/docs/ffi/api.mdx:39-47]()`

---

## Struct Size Pinning and Layout Verification

Foreign runtimes whose struct packing rules may differ from C's must validate struct sizes prior to passing pointers to the library. The header exposes compile-time size macros (`AD_*_SIZE`) and runtime getters for every versioned structure [apps/docs/content/docs/ffi/build-and-link.mdx:94-99]().

### Size-Pinned Constants and Macros
Examples of pinned sizes exported in `agent_desktop.h`:
- `AD_ACTION_SIZE`: `96` bytes [crates/ffi/include/agent_desktop.h:68-68]()
- `AD_ACTION_RESULT_SIZE`: `56` bytes [crates/ffi/include/agent_desktop.h:70-70]()
- `AD_WAIT_ARGS_SIZE`: `104` bytes [crates/ffi/include/agent_desktop.h:167-170]()
- `AD_EXACT_REF_ENTRY_SIZE`: `224` bytes [crates/ffi/include/agent_desktop.h:84-86]()

### Three-Layer Layout Protection
1. **Rust Compile-Time Asserts**: Verified inside test files such as `[crates/ffi/tests/c_abi_layout.rs:1-50]()`.
2. **C Static Asserts**: The generated header concludes with `_Static_assert` guards verifying sizes and field offsets (bypassable by defining `AGENT_DESKTOP_ABI_ASSERTS`) [apps/docs/content/docs/ffi/build-and-link.mdx:35-38]().
3. **Runtime Getters**: Functions like `ad_action_size()` and `ad_wait_args_size()` return the exact byte size compiled into the Rust library [apps/docs/content/docs/ffi/build-and-link.mdx:94-99]().

Sources: `[crates/ffi/include/agent_desktop.h:68-175]`, `[apps/docs/content/docs/ffi/build-and-link.mdx:94-99]()`, `[crates/ffi/tests/c_abi_layout.rs:1-50]()`

---

## Header Generation via `cbindgen`

The C header `crates/ffi/include/agent_desktop.h` is strictly machine-generated and must not be edited manually [apps/docs/content/docs/ffi/build-and-link.mdx:35-38](). 

- **Tooling Configuration**: Governed by `[crates/ffi/cbindgen.toml]()`.
- **Regeneration Script**: Changes to Rust FFI types must be committed alongside a regenerated header via `[scripts/update-ffi-header.sh]()`.
- **CI Enforcement**: Continuous Integration pipelines automatically fail if there is any diff between the committed header and the output of `cbindgen`.

Sources: `[apps/docs/content/docs/ffi/build-and-link.mdx:35-38]`, `[crates/ffi/cbindgen.toml:1-50]()`

---

## Error Handling, Last-Error Slots, and Callbacks

### Thread-Local Last-Error Slots
Failing FFI functions return a negative `AdResult` code and populate a thread-local error slot on the calling thread (similar to POSIX `errno`) [apps/docs/content/docs/ffi/ownership-and-threading.mdx:62-96]().

```c
AdResult rc = ad_launch_app_exact(adapter, "gnome-calculator", 5000, &win);
if (rc != AD_RESULT_OK) {
    const char *msg = ad_last_error_message();
    const char *sug = ad_last_error_suggestion();
    // Handle error...
}
```

Available error accessors:
- `ad_last_error_code()`: Returns the numeric `AdResult` error code [apps/docs/content/docs/ffi/ownership-and-threading.mdx:79-91]().
- `ad_last_error_message()`: Returns a borrowed description string (or `NULL`) [apps/docs/content/docs/ffi/ownership-and-threading.mdx:79-91]().
- `ad_last_error_suggestion()`: Returns a recovery hint string (or `NULL`) [apps/docs/content/docs/ffi/ownership-and-threading.mdx:79-91]().
- `ad_last_error_platform_detail()`: Returns OS diagnostic context [apps/docs/content/docs/ffi/ownership-and-threading.mdx:79-91]().
- `ad_last_error_details()`: Returns structured JSON diagnostics [apps/docs/content/docs/ffi/ownership-and-threading.mdx:79-91]().
- `ad_last_error_delivery_semantics()`: Populates delivery and retry disposition structures [apps/docs/content/docs/ffi/ownership-and-threading.mdx:79-91]().

### Log and Diagnostic Callbacks
`agent-desktop-ffi` supports registering custom logging callbacks to intercept internal diagnostics. Callbacks may execute on any thread invoking an `ad_*` function and must never panic or unwind across the C ABI boundary [apps/docs/content/docs/ffi/ownership-and-threading.mdx:56-59]().

Sources: `[apps/docs/content/docs/ffi/ownership-and-threading.mdx:62-96]()`, `[apps/docs/content/docs/ffi/api.mdx:7-71]()`

---

## Memory Ownership and Resource Lifecycles

Because pointers returned by the library are allocated by Rust's allocator, host applications must never call standard `free()` on them. Every allocation category has a designated deallocation function [apps/docs/content/docs/ffi/ownership-and-threading.mdx:7-38]().

### Ownership Matrix

| Allocated By Entrypoint | Resource Type | Deallocation Function |
| :--- | :--- | :--- |
| `ad_snapshot`, `ad_execute_by_ref`, `ad_wait`, etc. | JSON Envelope Strings | `ad_free_string(out)` [apps/docs/content/docs/ffi/ownership-and-threading.mdx:13-16]() |
| `ad_adapter_create`, `ad_adapter_create_with_session` | Opaque Adapter Token | `ad_adapter_destroy(adapter)` [apps/docs/content/docs/ffi/ownership-and-threading.mdx:18-18]() |
| `ad_list_apps` | Application Lists | `ad_app_list_free(list)` [apps/docs/content/docs/ffi/ownership-and-threading.mdx:19-19]() |
| `ad_list_displays` | Display Lists | `ad_display_list_free(list)` [apps/docs/content/docs/ffi/ownership-and-threading.mdx:20-20]() |
| `ad_list_windows_exact` | Exact Window Lists | `ad_exact_window_list_free(list)` [apps/docs/content/docs/ffi/ownership-and-threading.mdx:21-21]() |
| `ad_screenshot`, `ad_screenshot_window_exact` | Image Buffers | `ad_image_buffer_free(buf)` [apps/docs/content/docs/ffi/ownership-and-threading.mdx:29-29]() |
| `ad_resolve_element_exact`, `ad_find_exact` | Native Accessibility Handles | `ad_free_handle(adapter, &handle)` [apps/docs/content/docs/ffi/ownership-and-threading.mdx:27-27]() |

### Core Safety Rules
1. **Null-Safety**: All free functions accept `NULL` pointers as no-ops [apps/docs/content/docs/ffi/ownership-and-threading.mdx:33-33]().
2. **Double-Free Prevention**: Freeing an image buffer or list handle twice causes undefined behavior; callers should nullify pointers immediately after deallocation [apps/docs/content/docs/ffi/ownership-and-threading.mdx:34-34]().
3. **Struct-Internal Strings**: Strings contained within a returned struct belong to that struct's lifecycle and must be released via struct-specific cleanups (e.g., `ad_release_exact_window_fields`) rather than individual string frees [apps/docs/content/docs/ffi/ownership-and-threading.mdx:36-36]().

Sources: `[apps/docs/content/docs/ffi/ownership-and-threading.mdx:7-38]()`

---

## FFI Execution Data Flow

```mermaid
sequenceDiagram
    participant "C Host" as "C Host Application"
    participant "FFI Layer" as "agent_desktop_ffi"
    participant "Core Engine" as "agent-desktop-core"
    participant "Platform Adapter" as "PlatformAdapter (AX/UIA/AT-SPI)"

    "C Host"->>"FFI Layer": ad_init(AD_ABI_VERSION_MAJOR)
    "FFI Layer"-->>"C Host": AD_RESULT_OK
    "C Host"->>"FFI Layer": ad_adapter_create_with_session("sess-1")
    "FFI Layer"->>"CoreEngine": Initialize Session & RefStore
    "CoreEngine"-->>"FFI Layer": Adapter Instance
    "FFI Layer"-->>"C Host": AdAdapter* pointer
    
    "C Host"->>"FFI Layer": ad_snapshot(adapter, app, ...)
    "FFI Layer"->>"CoreEngine": Build Tree & Register RefMap
    "CoreEngine"->>"PlatformAdapter": Read Accessibility Tree
    "PlatformAdapter"-->>"CoreEngine": Native Elements
    "CoreEngine"-->>"FFI Layer": JSON Envelope (Owned C-string)
    "FFI Layer"-->>"C Host": char* out (JSON)
    
    "C Host"->>"FFI Layer": ad_free_string(out)
    "C Host"->>"FFI Layer": ad_adapter_destroy(adapter)
    "FFI Layer"->>"CoreEngine": Drop State & Release Locks
```

Sources: `[apps/docs/content/docs/ffi/index.mdx:1-45]`, `[apps/docs/content/docs/ffi/ownership-and-threading.mdx:1-96]()`

---

# Page: FFI Testing and Build/Link Guidance

# FFI Testing and Build/Link Guidance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/locator-resolution/README.md](benchmarks/locator-resolution/README.md)
- [crates/core/src/actionability/mod.rs](crates/core/src/actionability/mod.rs)
- [crates/core/src/commands/execute_by_ref.rs](crates/core/src/commands/execute_by_ref.rs)
- [crates/core/src/commands/execute_by_ref_tests.rs](crates/core/src/commands/execute_by_ref_tests.rs)
- [crates/ffi/src/commands/execute_by_ref.rs](crates/ffi/src/commands/execute_by_ref.rs)
- [crates/ffi/tests/c_abi_roundtrip.rs](crates/ffi/tests/c_abi_roundtrip.rs)
- [docs/solutions/best-practices/a-test-that-cannot-fail-is-not-coverage.md](docs/solutions/best-practices/a-test-that-cannot-fail-is-not-coverage.md)
- [docs/solutions/best-practices/envelope-version-bump-contract-2026-05-13.md](docs/solutions/best-practices/envelope-version-bump-contract-2026-05-13.md)
- [docs/solutions/best-practices/ffi-repr-c-struct-size-pinning.md](docs/solutions/best-practices/ffi-repr-c-struct-size-pinning.md)
- [docs/solutions/best-practices/identity-fingerprint-against-os-reorder-2026-04-16.md](docs/solutions/best-practices/identity-fingerprint-against-os-reorder-2026-04-16.md)

</details>



## Purpose and Scope
This page covers the technical testing, layout validation, ABI stability guarantees, Python ctypes consumer integration, and build/linking workflows for `agent-desktop-ffi` (crates/ffi). It details how C-ABI roundtrip tests, `repr(C)` struct size pinning, header generation via `cbindgen`, and dynamic library distribution are enforced across the FFI boundary.

---

## 1. C-ABI Layout and Roundtrip Testing

Integration tests in `crates/ffi/tests/c_abi_roundtrip.rs` verify the `observe -> act` loop at the C boundary [crates/ffi/tests/c_abi_roundtrip.rs:1-18]. The suite is split into automated CI-safe negative assertions and ignored live interactive roundtrip probes [crates/ffi/tests/c_abi_roundtrip.rs:5-18].

### Error-Envelope and Stale Ref Contract Tests
The automated test `stale_ref_returns_ok_false_error_envelope` sets an empty temporary `HOME` directory, ensuring an empty `RefStore`, and invokes `ad_execute_by_ref` with a synthetic qualified ref like `@smissing:e1` [crates/ffi/tests/c_abi_roundtrip.rs:37-44]. It asserts that the resulting C string carries a JSON envelope where `ok` is `false`, `error.code` and `error.message` are strings, and `command` equals `"execute_by_ref"` [crates/ffi/tests/c_abi_roundtrip.rs:56-82].

```mermaid
graph TD
    A["stale_ref_returns_ok_false_error_envelope"] --> B["Temp HOME (Empty RefStore)"]
    B --> C["ad_execute_by_ref(adapter, ref_id, action, 0, &out)"]
    C --> D["Parse JSON Envelope"]
    D --> E["Assert ok: false"]
    D --> F["Assert error.code is string"]
    D --> G["Assert error.message is string"]
    D --> H["Assert command: 'execute_by_ref'"]
    
    classDef default font-family:monospace;
```
*Figure 1: FFI error-envelope contract verification flow.*

Sources: `crates/ffi/tests/c_abi_roundtrip.rs:37-85` [crates/ffi/tests/c_abi_roundtrip.rs:37-85]()

### Live Roundtrip Execution
The live roundtrip test `snapshot_execute_by_ref_live_roundtrip` performs a real `ad_snapshot` call, parses the JSON response to extract a valid `@<snapshot_id>:e<N>` reference, and drives `ad_execute_by_ref` against a live interactive application [crates/ffi/tests/c_abi_roundtrip.rs:106-164]. Because this requires Accessibility permissions, active OS window focus, and exclusive UI control, it is marked `#[ignore]` and omitted from headless CI [crates/ffi/tests/c_abi_roundtrip.rs:87-105].

Sources: `crates/ffi/tests/c_abi_roundtrip.rs:1-174` [crates/ffi/tests/c_abi_roundtrip.rs:1-173]()

---

## 2. Struct Size Pinning and ABI Stability

Nested `repr(C)` structs embedded by value can silently expand the size of outer structs, causing under-allocation bugs in C, Swift, Python, or Go consumers [docs/solutions/best-practices/ffi-repr-c-struct-size-pinning.md:28-33]. To prevent this, `agent-desktop-ffi` pins each `repr(C)` structure across four distinct layers [docs/solutions/best-practices/ffi-repr-c-struct-size-pinning.md:35-38]:

| Layer | Enforcement Mechanism | Implementation Location |
| :--- | :--- | :--- |
| **1. Rust** | `pub const` size, `const _` assertion on `size_of`, extern size getter | `crates/ffi/src/types/` |
| **2. C Header** | Emitted size macro & `_Static_assert` lines | `crates/ffi/cbindgen.toml` & generated header |
| **3. Integration Test** | Size, alignment, field offsets, zeroed-read check | `crates/ffi/tests/c_abi_layout.rs` |
| **4. Consumer Smoke Test** | Loads dylib via ctypes, validates getters against header macros | `tests/ffi-python/smoke.py` |

```mermaid
graph TD
    A["RustConstants (size_of + extern size getter)"] -->|cbindgen.toml| B["C Header (include/agent_desktop.h)"]
    B --> C["Static Assertions (_Static_assert)"]
    C --> D["Integration Tests (c_abi_layout.rs)"]
    D --> E["Python Smoke Tests (smoke.py via ctypes)"]

    classDef default font-family:monospace;
```
*Figure 2: The four-layer FFI struct size pinning pipeline.*

Sources: `docs/solutions/best-practices/ffi-repr-c-struct-size-pinning.md:1-59` [docs/solutions/best-practices/ffi-repr-c-struct-size-pinning.md:1-58]()

---

## 3. Python Dylib Bindings and Consumer Smoke Tests

Consumer smoke tests (such as `tests/ffi-python/smoke.py`) load the compiled dynamic library via Python `ctypes` [docs/solutions/best-practices/ffi-repr-c-struct-size-pinning.md:46-48]. The smoke harness exercises:
- Dynamic library loading (`ctypes.CDLL`).
- Invoking size getter functions exported by `agent-desktop-ffi`.
- Comparing runtime size getters against committed C header macros (`include/agent_desktop.h`) to guarantee that host-language bindings match the underlying Rust binary layout [docs/solutions/best-practices/ffi-repr-c-struct-size-pinning.md:46-48].

Sources: `docs/solutions/best-practices/ffi-repr-c-struct-size-pinning.md:1-59` [docs/solutions/best-practices/ffi-repr-c-struct-size-pinning.md:1-58]()

---

## 4. Building, Linking, and Header Generation

### Building the Dynamic Library
The FFI library is built using a dedicated Cargo profile (`release-ffi`) optimized for C-ABI distribution:
```bash
cargo build -p agent-desktop-ffi --profile release-ffi
```

### Header Generation via cbindgen
The committed C header (`crates/ffi/include/agent_desktop.h`) is maintained via `cbindgen` configuration in `crates/ffi/cbindgen.toml` [docs/solutions/best-practices/ffi-repr-c-struct-size-pinning.md:42-54]. 

Because the `trailer` section of `cbindgen.toml` contains static assertion blocks that are not automatically generated from Rust ASTs, any addition or resizing of a pinned struct requires manually updating `cbindgen.toml` before running the header update script [docs/solutions/best-practices/ffi-repr-c-struct-size-pinning.md:49-54]:
```bash
scripts/update-ffi-header.sh
```
CI verifies header freshness using `cbindgen --verify` in workflow pipelines [.github/workflows/ci.yml] [docs/solutions/best-practices/ffi-repr-c-struct-size-pinning.md:50-54].

Sources: `docs/solutions/best-practices/ffi-repr-c-struct-size-pinning.md:1-59` [docs/solutions/best-practices/ffi-repr-c-struct-size-pinning.md:1-58]()

---

# Page: Testing and Quality Infrastructure

# Testing and Quality Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/conformance/README.md](tests/conformance/README.md)
- [tests/e2e/run.sh](tests/e2e/run.sh)

</details>



The testing and quality infrastructure of `agent-desktop` provides a multi-layered verification framework ensuring uniform behavioral contracts across macOS (`AX`), Windows (`UIA`), and Linux (`AT-SPI`) platform adapters. The test suite spans platform-agnostic unit tests, conformance test harnesses, native end-to-end (E2E) interaction suites against dedicated fixture apps, platform capability probes, and release packaging verifications.

Sources:
- `tests/conformance/README.md:1-27` [tests/conformance/README.md:1-27]()
- `tests/e2e/run.sh:1-42` [tests/e2e/run.sh:1-42]()

```mermaid
graph TD
    sub5["Testing Layers"]
    sub5 --> Conf["Conformance Tests <br> tests/conformance/ref_action_contract.rs"]
    sub5 --> E2E["Native E2E Harnesses <br> tests/e2e/run.sh"]
    sub5 --> Probes["Capability Probes <br> probes/"]
    sub5 --> Pkg["Release Validation <br> check-npm-package.js"]
    
    Conf --> Adapter["PlatformAdapter Trait"]
    E2E --> Fixture["Fixture App <br> tests/fixture-app/build.sh"]
    Probes --> Native["OS Accessibility Trees"]
    Pkg --> Wrapper["npm Postinstall & Homebrew"]
```
Sources:
- `tests/conformance/README.md:1-13` [tests/conformance/README.md:1-13]()
- `tests/e2e/run.sh:29-61` [tests/e2e/run.sh:29-61]()

---

## 6.1. End-to-End Harnesses and Fixture Apps

The E2E testing framework executes real interactions against compiled desktop fixture applications using the compiled `agent-desktop` binary (`tests/e2e/run.sh:20`), macOS helper binaries (`tests/e2e/run.sh:17`), and FFI libraries (`tests/e2e/run.sh:21`). The test suite validates window management, exact snapshot namespace isolation, precise click/type event dispatch, multi-agent cursor overlays, and strict error contracts.

For details, see [End-to-End Harnesses and Fixture Apps](#6.1).

Sources:
- `tests/e2e/run.sh:1-42` [tests/e2e/run.sh:1-42]()
- `tests/e2e/run.sh:58-65` [tests/e2e/run.sh:58-65]()

---

## 6.2. Probes and Capability Matrices

Platform capability investigation suites (`probes/windows` and `probes/linux`) capture telemetry and verify low-level OS behaviors before writing high-level adapter code. These suites evaluate native tree performance, scroll ladders, UI automation patterns, process ownership constraints, and private file storage hardening rules (such as Windows ACL enforcement and directory junctions). Probe findings dictate the implementation boundaries of the `PlatformAdapter` trait.

For details, see [Probes and Capability Matrices](#6.2).

Sources:
- `tests/conformance/README.md:47-67` [tests/conformance/README.md:47-67]()

---

## 6.3. npm Package Tests and Release Validation

Release validation guarantees that distribution artifacts function identically to workspace builds. This layer includes npm package integrity checks via `check-npm-package.js`, postinstall binary downloading and verification tests, wrapper script validations, fallback launchers, and Homebrew installation pathways. It ensures strict adherence to environment overrides and proper permissions upon extraction.

For details, see [npm Package Tests and Release Validation](#6.3).

Sources:
- `tests/e2e/run.sh:34-41` [tests/e2e/run.sh:34-41]()

---

# Page: End-to-End Harnesses and Fixture Apps

# End-to-End Harnesses and Fixture Apps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/windows/src/actions/scroll_ladder.rs](crates/windows/src/actions/scroll_ladder.rs)
- [tests/e2e-windows/InteractionPress.ps1](tests/e2e-windows/InteractionPress.ps1)
- [tests/e2e-windows/InteractionScroll.ps1](tests/e2e-windows/InteractionScroll.ps1)
- [tests/e2e-windows/README.md](tests/e2e-windows/README.md)
- [tests/e2e-windows/scenarios/Interaction.ps1](tests/e2e-windows/scenarios/Interaction.ps1)
- [tests/fixture-app-windows/FixtureCardsClicks.cs](tests/fixture-app-windows/FixtureCardsClicks.cs)
- [tests/fixture-app-windows/FixtureCardsInput.cs](tests/fixture-app-windows/FixtureCardsInput.cs)
- [tests/fixture-app-windows/FixtureCardsScroll.cs](tests/fixture-app-windows/FixtureCardsScroll.cs)
- [tests/native/appkit_workspace_name_test.m](tests/native/appkit_workspace_name_test.m)

</details>



## Purpose and Scope

This page covers the End-to-End (E2E) test harnesses and dedicated fixture applications under `tests/e2e` and `tests/fixture-app-windows`. The E2E infrastructure verifies the complete compilation product (`agent-desktop` binary or library) against real desktop environments and native UI frameworks. It enforces behavior contracts across operating systems, utilizing independent re-observation rather than trusting internal command success flags.

Sources: `[tests/e2e-windows/README.md:1-7]()`

---

## Windows E2E Harness Architecture

The Windows E2E harness (`tests/e2e-windows`) is implemented in PowerShell 5.1 without Python or POSIX shell dependencies. It drives a staged, hashed instance of `agent-desktop.exe` against the native WinForms fixture application (`AgentDeskFixture.exe`), validating effects via independent OS and UIA re-observation `[tests/e2e-windows/README.md:1-6]()`.

### Harness Modules and Responsibilities

The harness code is modularized under strict file-size constraints (keeping files under 400 lines), separating concerns into discrete PowerShell modules (`.psm1` files) `[tests/e2e-windows/README.md:33]`:

| Module | Responsibilities |
| :--- | :--- |
| `NativeTypes.psm1` | Win32 P/Invoke type surface (structs, `DllImport` declarations) loaded via `Add-Type` `[tests/e2e-windows/README.md:12]()`. |
| `Native.psm1` | File, handle, job-object, and token-SID primitives `[tests/e2e-windows/README.md:13]()`. |
| `NativeDesktop.psm1` | Raw foreground-window, cursor, and GUI-thread reads `[tests/e2e-windows/README.md:14]()`. |
| `BoundedProcess.psm1` | `Invoke-BoundedProcess` — job-object-bounded child process spawn with wall-clock deadlines and byte caps `[tests/e2e-windows/README.md:15]()`. |
| `Harness.psm1` | Isolated environment redirection (`HOME`, `TEMP`, `CARGO_TARGET_DIR`), immutable binary staging with hash verification, and JSON conversion `[tests/e2e-windows/README.md:16]()`. |
| `DesktopLease.psm1` | Desktop-exclusivity lease protocol and guarded spawn entry points `[tests/e2e-windows/README.md:17]()`. |
| `Lib.psm1` | Target object management (`Find-Target`, `Get-Target`, `Invoke-Target`), independent-observation assertions, lock ordering (`Enter-Stage`), and the test ledger `[tests/e2e-windows/README.md:18]()`. |

Sources: `[tests/e2e-windows/README.md:10-34]()`

### Natural Language to Code Entity Space: Windows Harness Execution

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Run E2E Scenario Suite"] --> B["Acquire Desktop Lease"]
        B --> C["Invoke Agent CLI Command"]
        C --> D["Assert Independent State Change"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        RunE2E["Run-E2E.ps1"] --> EnterStage["Enter-Stage -Lock DesktopLease"]
        EnterStage --> InvokeAgent["Invoke-AgentDesktop / Invoke-BoundedProcess.psm1"]
        InvokeAgent --> AssertEffect["Lib.psm1: Assert-Effect / Assert-NoEffect"]
        AssertEffect --> TargetOps["Lib.psm1: Get-Target / Find-Target"]
    end

    A --> RunE2E
    B --> EnterStage
    C --> InvokeAgent
    D --> AssertEffect
```
*Figure 1: Mapping high-level test operations to PowerShell harness functions in `tests/e2e-windows/`.*

Sources: `[tests/e2e-windows/README.md:28-30]`, `[tests/e2e-windows/scenarios/Interaction.ps1:82-97]()`

---

## Fixture Applications and Control Surfaces

The Windows fixture app (`tests/fixture-app-windows`) is a comprehensive WinForms application (`AgentDeskFixture.exe`) designed to expose every required UI Automation (UIA) pattern, control type, and edge case (such as zero bounds, scrollable regions, and text inputs) required by the core test contracts `[tests/e2e-windows/README.md:48-50]`, `[tests/fixture-app-windows/FixtureCardsScroll.cs:8-12]()`.

### Card Layout and Control Construction

The fixture interface is partitioned into functional cards. For instance, `FixtureCardsClicks.cs` constructs mouse and click targets, while `FixtureCardsInput.cs` builds text boxes, secure fields, and state controls `[tests/fixture-app-windows/FixtureCardsClicks.cs:12-35]`, `[tests/fixture-app-windows/FixtureCardsInput.cs:12-45]()`.

```mermaid
graph TD
    subgraph FixtureApp["AgentDeskFixture.exe (tests/fixture-app-windows)"]
        MainForm["Form Owner"] --> CardClicks["FixtureCardsClicks.cs: BuildClicksAndMouse"]
        MainForm --> CardInput["FixtureCardsInput.cs: BuildTextInput & BuildStateControls"]
        MainForm --> CardScroll["FixtureCardsScroll.cs: BuildScroll & BuildZeroBounds"]
        
        CardClicks --> PrimaryBtn["primary-button (Button)"]
        CardClicks --> ContextTarget["context-target (Button)"]
        
        CardInput --> TextInput["text-input (TextBox)"]
        CardInput --> SecureInput["secure-input (TextBox)"]
        CardInput --> ToggleBox["toggle-box (CheckBox)"]
        
        CardScroll --> ScrollArea["scroll-area (Panel w/ AutoScroll)"]
        CardScroll --> ZeroBounds["zero-bounds-button (1x1 Button)"]
    end
```
*Figure 2: Component hierarchy of the WinForms fixture application exposing native controls for UIA discovery.*

Sources: `[tests/fixture-app-windows/FixtureCardsClicks.cs:12-35]`, `[tests/fixture-app-windows/FixtureCardsInput.cs:12-45]`, `[tests/fixture-app-windows/FixtureCardsScroll.cs:12-117]()`

---

## Scenario Suites and Validation Rules

Scenarios are isolated PowerShell scripts located under `tests/e2e-windows/scenarios/`. Each scenario file is dot-sourced and executed in a strict deterministic order by `Run-E2E.ps1` `[tests/e2e-windows/README.md:29]()`.

### Scenario Execution Flow

```mermaid
sequenceDiagram
    participant Runner as Run-E2E.ps1
    participant Lease as DesktopLease.psm1
    participant Scenario as scenarios/*.ps1
    participant CLI as agent-desktop.exe
    participant Fixture as AgentDeskFixture.exe

    Runner->>Lease: Enter-Stage -Lock DesktopLease
    Lease->>Scenario: Dot-source and invoke scenario
    Scenario->>Fixture: Find-Target / Require-Target (UIA Tree Query)
    Scenario->>CLI: Invoke-AgentDesktop (e.g., click, set-value, press)
    CLI->>Fixture: Execute OS/UIA Action
    Scenario->>Fixture: Assert-Effect / Get-Target (Independent Verification)
    Scenario-->>Runner: Register-Legs (Pass/Fail/Skip Ledger)
```
*Sequence Diagram: Execution lifecycle and independent verification loop for an E2E scenario step.*

Sources: `[tests/e2e-windows/README.md:17-18, 28-29]`, `[tests/e2e-windows/scenarios/Interaction.ps1:82-97]()`

### Interaction Commands and Policy Refusals

The `Interaction.ps1` scenario validates both semantic success paths (headless tier) and safety policy enforcement (e.g., `POLICY_DENIED` outcomes for blocked shortcuts or unheaded atomic actions) `[tests/e2e-windows/scenarios/Interaction.ps1:4-21, 72-97]()`.

- **Headless Semantic Tier**: Commands such as `click`, `set-value`, `clear`, `toggle`, `expand`, `collapse`, and `scroll` execute against UIA patterns without requiring a physical cursor overlay `[tests/e2e-windows/scenarios/Interaction.ps1:37-70]()`.
- **Refusal Tier**: Atomic mouse actions (`right-click`, `double-click`, `hover`, `drag`) executed without the `--headed` flag are rejected with `POLICY_DENIED` and `not_delivered` delivery semantics `[tests/e2e-windows/scenarios/Interaction.ps1:72-97]()`.
- **Keyboard Combos**: Complex shortcuts like `ctrl+a` and `backspace` or navigation keys (`shift+tab`, `return`) are validated under headed constraints via `InteractionPress.ps1` `[tests/e2e-windows/InteractionPress.ps1:5-78]()`.

Sources: `[tests/e2e-windows/scenarios/Interaction.ps1:4-97]`, `[tests/e2e-windows/InteractionPress.ps1:5-78]()`

---

## Linux E2E Runner and Oracles

In addition to the Windows PowerShell harness, the project maintains Linux E2E test scripts under `tests/e2e-linux`. 

- **Runner & Oracle**: The Linux test environment uses custom shell harnesses (`runner/`, `oracle/`) to traverse AT-SPI D-Bus accessibility trees, validating snapshots, ref resolutions, and action dispatches against Linux fixture applications.
- **Scenarios**: Linux scenarios mirror the validation criteria established for macOS and Windows, ensuring platform adapter parity for tree discovery, text input, and window management.

Sources: `[tests/e2e-linux/]` (inferred from repository structure notes)

---

# Page: Probes and Capability Matrices

# Probes and Capability Matrices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/windows/src/system/capture/capture_envelope_parity_tests.rs](crates/windows/src/system/capture/capture_envelope_parity_tests.rs)
- [crates/windows/src/system/capture/capture_live_breadth_tests.rs](crates/windows/src/system/capture/capture_live_breadth_tests.rs)
- [crates/windows/src/system/capture/capture_test_support.rs](crates/windows/src/system/capture/capture_test_support.rs)
- [crates/windows/src/system/capture/capture_window_tests.rs](crates/windows/src/system/capture/capture_window_tests.rs)
- [crates/windows/src/system/capture/native_call.rs](crates/windows/src/system/capture/native_call.rs)
- [crates/windows/src/system/capture/screenshot_tests.rs](crates/windows/src/system/capture/screenshot_tests.rs)
- [tests/conformance/README.md](tests/conformance/README.md)

</details>



## Purpose and Scope

The probes and capability matrices subsystem provides investigation suites, live hardware/OS capability testing frameworks, and conformance contracts under `probes/` and `tests/conformance/`. These suites systematically interrogate underlying operating systems (such as Windows UIA/WGC and Linux AT-SPI) for API behaviors, thread locking rules, graphics capture limits, window activation quirks, and security sandboxing constraints. Findings from these probes directly drive platform adapter design, error mapping, and fallback logic in `WindowsAdapter`, `MacAdapter`, and `LinuxAdapter`.

Sources: `tests/conformance/README.md:1-12` [], `crates/windows/src/system/capture/capture_live_breadth_tests.rs:1-24` []

---

## Probe Suites and Exploration Architecture

Platform probe suites run against live OS environments to verify low-level assumptions that cannot be validated via standard cross-compilation unit tests. They explore capability boundaries such as:
- **Graphics Capture Interop**: Verifying whether `Windows.Graphics.Capture` (`WGC`) item interop is supported on specific Windows builds [crates/windows/src/system/capture/capture_modern.rs]() or if callers must fall back to legacy `PrintWindow` [crates/windows/src/system/capture/capture_window.rs]().
- **Thread Reentrancy and Single-Flight Locking**: Ensuring Win32 APIs that block indefinitely on unresponsive apps are wrapped in bounded timeout threads using `native_call::run` [crates/windows/src/system/capture/native_call.rs:30-75]().
- **Home & File Isolation**: Ensuring temporary test directories, private file access controls, and ACLs (`WindowsPrivateFile`) conform to security expectations without leaking state [crates/windows/src/system/capture/capture_test_support.rs:50-104]().

```mermaid
graph TD
    A["ProbeExecutionSuite"] --> B["EnvironmentProbe"]
    B --> C["ModernCaptureInterrogate windows/capture_modern"]
    B --> D["LegacyPrintWindowProbe windows/capture_window"]
    B --> E["ThreadResponsivenessProbe native_call::run"]
    C --> F["CapabilityMatrixResolution"]
    D --> F
    E --> F
    F --> G["PlatformAdapterDispatch"]

    sub5["Code Entity Space"]
    class C,D,E,G codeEntity;
```
*Figure 1: Probe Execution and Capability Resolution Flow bridging natural language expectations to concrete system modules.*

Sources: `tests/conformance/README.md:14-27` [], `crates/windows/src/system/capture/native_call.rs:16-75` [], `crates/windows/src/system/capture/capture_live_breadth_tests.rs:26-38` []

---

## Windows Capture Probes and Live Fixtures

Live Windows capture probing relies on controlled test fixtures (`LocalPatternFixture` and `StalledFixture`) that stage real windows with known pattern buffers to verify pixel accuracy, color channel ordering, and timeout behavior [crates/windows/src/system/capture/capture_live_breadth_tests.rs:40-87]().

### Single-Flight Capture Locking
Because concurrent `Windows.Graphics.Capture` sessions can stall shared D3D11 compositors on CI runners, `live_graphics_capture_lock()` enforces process-wide serialization across capture test suites [crates/windows/src/system/capture/capture_test_support.rs:30-48]().

```rust
// Representative pattern verification flow in live capture tests
pub(crate) fn live_graphics_capture_lock() -> MutexGuard<'static, ()> {
    let guard = LIVE_GRAPHICS_CAPTURE_LOCK.lock().unwrap_or_else(|p| p.into_inner());
    // Waits for active capture worker or times out
    ...
}
```

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["SerializeConcurrentGraphicsCaptures"] --> B["WaitForCaptureIdleState"]
        B --> C["AcquireProcessWideCaptureLock"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        D["live_graphics_capture_lock crates/windows/src/system/capture/capture_test_support.rs"] --> E["capture_is_idle crates/windows/src/system/capture/native_call.rs"]
        E --> F["run crates/windows/src/system/capture/native_call.rs"]
        F --> G["capture_window crates/windows/src/system/capture/capture_window.rs"]
    end

    A -.-> D
    B -.-> E
    C -.-> F

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Natural Language Space to Code Entity Space mapping for Windows graphics capture serialization.*

Sources: `crates/windows/src/system/capture/capture_live_breadth_tests.rs:40-113` [], `crates/windows/src/system/capture/capture_test_support.rs:30-48` [], `crates/windows/src/system/capture/native_call.rs:11-14` []

---

## Capability Matrices and Conformance Validation

The conformance framework defined in `tests/conformance/README.md` requires every platform adapter (`macOS AX`, `Windows UIA`, `Linux AT-SPI`) to satisfy identical ref-resolution, actionability, and ambiguity contracts [tests/conformance/README.md:1-12](). 

### Required Conformance Gates
- **Snapshot Refs**: Refs must be depth-first and snapshot-qualified (`@<snapshot_id>:eN`). Bare `@eN` refs are rejected with `INVALID_ARGS` [tests/conformance/README.md:18]().
- **Strict Resolve**: Refs resolve only when identity matches; stale references return `STALE_REF` [tests/conformance/README.md:19]().
- **Ambiguity**: Multiple plausible matching targets return `AMBIGUOUS_TARGET` rather than guessing or clicking arbitrarily [tests/conformance/README.md:20]().
- **Actionability Gates**: Actions verify live visibility, stability, enabled state, supported action handlers, and editability prior to dispatch [tests/conformance/README.md:21]().

Sources: `tests/conformance/README.md:14-27` []

---

## Feeding Findings into Platform Adapters

Probe findings and test failures directly inform adapter hardening. For example:
1. **Minimized Window Rejection**: Probes against minimized Win32 windows revealed that calling `PrintWindow` allocates unneeded GDI objects and fails with misleading errors. Probes led to pre-flight checks that reject minimized windows with `INVALID_ARGS` before allocation [crates/windows/src/system/capture/capture_window_tests.rs:93-117]().
2. **Post-Capture Identity Checks**: Probes verifying window destruction mid-capture introduced post-capture identity re-verification to discard captured bytes if the target window closes or changes identity during frame acquisition [crates/windows/src/system/capture/screenshot_tests.rs:117-144]().
3. **Fallback Chains**: Discovering `GraphicsCaptureSession::IsSupported` or `IGraphicsCaptureItemInterop` failures on older Windows builds (e.g., build 17763) established robust fallback paths from modern WGC capture to legacy GDI `PrintWindow` [crates/windows/src/system/capture/screenshot_tests.rs:146-174]().

Sources: `crates/windows/src/system/capture/screenshot_tests.rs:117-174]`, `crates/windows/src/system/capture/capture_window_tests.rs:93-162` []

---

# Page: npm Package Tests and Release Validation

# npm Package Tests and Release Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/install.md](docs/install.md)
- [npm/bin/agent-desktop](npm/bin/agent-desktop)
- [npm/scripts/postinstall.js](npm/scripts/postinstall.js)
- [scripts/check-npm-package.js](scripts/check-npm-package.js)
- [scripts/ci-npm-wrapper-smoke.sh](scripts/ci-npm-wrapper-smoke.sh)
- [skills/agent-desktop-ffi/references/build-and-link.md](skills/agent-desktop-ffi/references/build-and-link.md)
- [tests/native-install/homebrew.sh](tests/native-install/homebrew.sh)
- [tests/npm/bundled.test.js](tests/npm/bundled.test.js)
- [tests/npm/helpers.js](tests/npm/helpers.js)
- [tests/npm/postinstall.test.js](tests/npm/postinstall.test.js)
- [tests/npm/wrapper.test.js](tests/npm/wrapper.test.js)
- [tests/release/prepare.test.js](tests/release/prepare.test.js)

</details>



## Purpose and Scope

This page documents the testing and validation infrastructure for the `agent-desktop` npm package distribution, release preparation pipeline, and native package managers. It covers technical implementation details for postinstall script execution (`postinstall.js`), the Node fallback launcher (`npm/bin/agent-desktop`), package workflow validation via `check-npm-package.js`, release versioning and checkout gates (`prepare.test.js`), homebrew installation verification (`homebrew.sh`), and the comprehensive wrapper, bundled, and smoke test suites.

---

## 1. npm Postinstall Pipeline & Archive Installation (`postinstall.js`)

The `postinstall` script (`npm/scripts/postinstall.js`) executes when the `agent-desktop` package is installed via npm, Yarn, pnpm, or Bun. Its primary responsibility is downloading or unpacking platform-specific release archives, verifying cryptographic checksums, placing native binaries and platform helpers into `bin/`, and linking binary entry points.

### Key Functions and Data Flow

- **`download(url, dest)`**: Executes `curl` with retries and timeout constraints to fetch remote archives into a temporary destination before atomic renaming [npm/scripts/postinstall.js:54-66]().
- **`verifyChecksum(filePath, expectedHash)`**: Computes SHA-256 hashes of downloaded artifacts and validates against recorded digests [npm/scripts/postinstall.js:68-70]().
- **`validateArchive(tarballPath, expectedEntries)`**: Lists archive entries via `tar` and enforces strict structural compliance against expected platform manifests [npm/scripts/postinstall.js:126-139]().
- **`installArchive(tarballPath, binaryPath, helperPath, entry)`**: Extracts release archives into a secure staging directory (`mkdtempSync`), validates extracted files, copies executables securely using `installExecutable`, and cleans up staging leftovers [npm/scripts/postinstall.js:141-170]().
- **`linkBinEntry(directory, binaryName, osPlatform)`**: Replaces or links the root `agent-desktop` bin stub directly to the native binary for zero-overhead execution, falling back to OS-specific wrappers where necessary [npm/scripts/postinstall.js:188-212]().

```mermaid
graph TD
    A["npm install"] --> B["postinstall.js"]
    B --> C["getPlatformKey()"]
    C --> D["validateArchive()"]
    D --> E["mkdtempSync() Staging"]
    E --> F["installArchive()"]
    F --> G["installExecutable()"]
    G --> H["linkBinEntry()"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Postinstall execution flow mapping script invocations to archive extraction and binary linking functions.*

Sources: `npm/scripts/postinstall.js`

---

## 2. Node Wrapper and Fallback Execution (`npm/bin/agent-desktop`)

If install scripts are blocked or bypassed (e.g., modern strict package manager policies), the fallback JavaScript wrapper (`npm/bin/agent-desktop`) executes instead of the native binary. 

### Implementation Details

- **`getPlatformName()`**: Resolves current platform and architecture strings using `os.platform()` and `os.arch()` against supported released mapping tables [npm/bin/agent-desktop:13-16]().
- **`noteLauncherOnce()`**: Emits a one-time warning notice advising users to re-run with script approval to enable fast native execution [npm/bin/agent-desktop:25-32]().
- **Permission Securing**: Automatically ensures `X_OK` permissions on Unix platforms and validates Linux directory modes and clipboard owner helper attributes [npm/bin/agent-desktop:56-88]().
- **Process Spawning**: Spawns the underlying native executable via `child_process.spawn()`, passing inherited standard I/O and configuring environment variables such as `AGENT_DESKTOP_MACOS_HELPER_PATH` [npm/bin/agent-desktop:118-122]().

```mermaid
graph TD
    I["User Command agent-desktop"] --> J["npm/bin/agent-desktop Node Wrapper"]
    J --> K["getBinaryName()"]
    K --> L{"Binary Exists?"}
    L -- No --> M["Emit Error & Exit 1"]
    L -- Yes --> N["noteLauncherOnce()"]
    N --> O["Access/Permission Check chmodSync()"]
    O --> P["child_process.spawn() Native Binary"]
    
    style I fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
    style K fill:none,stroke:#000,stroke-width:2px
    style L fill:none,stroke:#000,stroke-width:2px
    style M fill:none,stroke:#000,stroke-width:2px
    style N fill:none,stroke:#000,stroke-width:2px
    style O fill:none,stroke:#000,stroke-width:2px
    style P fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Node wrapper execution path bridging command-line entry to native binary invocation.*

Sources: `npm/bin/agent-desktop`

---

## 3. Package & Workflow Integrity Validation (`check-npm-package.js`)

To prevent drift between GitHub Actions CI workflows, release artifacts, and npm package specifications, the repository maintains an automated verification script: `scripts/check-npm-package.js`.

### Validation Rules

- **`workflowViolations()`**: Scans release YAML workflows to enforce that trusted publishing is utilized rather than long-lived tokens (`secrets.NPM_TOKEN`), ensuring `id-token: write` permissions are correctly scoped [scripts/check-npm-package.js:135-152]().
- **Job Block Scoping**: Isolates specific GitHub Actions jobs (`publish-npm`, `build`, `publish-github`) using `jobBlock()` to check matrix targets, cache settings, and permission grants independently [scripts/check-npm-package.js:34-43]().
- **Tarball Construction Parsing**: Extracts and normalizes tarball naming patterns across distinct OS runner branches to ensure consistent asset generation [scripts/check-npm-package.js:79-98]().

Sources: `scripts/check-npm-package.js`

---

## 4. Release Preparation and Source Checkout Tests (`prepare.test.js`)

Release validation logic is thoroughly tested via `tests/release/prepare.test.js`, simulating git repositories, tagging states, and version parsing rules.

### Test Scenarios

- **Version Extraction**: Validates `releaseVersion()` correctly extracts version strings exclusively from `[workspace.package]` sections in `Cargo.toml` while rejecting invalid or conflicting formats [tests/release/prepare.test.js:87-95]().
- **Publication Gating**: Asserts that unchanged published versions skip publication runs, while new versions prepare publication pipelines correctly [tests/release/prepare.test.js:26-30]().
- **Source Checkout Protection**: Tests `scripts/checkout-release-source.sh` to guarantee release source checkouts accept only commits residing within the trusted triggering history, preventing workspace tampering [tests/release/prepare.test.js:60-85]().

Sources: `tests/release/prepare.test.js`

---

## 5. Native Installation & Homebrew Integration Tests (`homebrew.sh`)

Native installations are verified locally and within CI via shell harnesses such as `tests/native-install/homebrew.sh`.

### Verification Steps

1. **Tap Initialization**: Creates a local Homebrew tap (`local/agent-desktop-ci`) and populates formula paths [tests/native-install/homebrew.sh:6-14]().
2. **Formula Installation & Testing**: Executes `brew install` and `brew test` against the local formula [tests/native-install/homebrew.sh:15-16]().
3. **Keg & Symlink Validation**: Verifies that prefix binaries correctly symlink to keg executables (`agent-desktop` and platform helpers like `agent-desktop-macos-helper` or `agent-desktop-linux-clipboard-owner`) [tests/native-install/homebrew.sh:17-26]().
4. **Lifecycle Checks**: Exercises command execution (`agent-desktop version`), unlinking, linking, uninstallation, and untapping [tests/native-install/homebrew.sh:28-37]().

Sources: `tests/native-install/homebrew.sh`

---

## 6. Wrapper, Bundled, and Smoke Test Suites

The test suite includes dedicated test files verifying edge cases in wrapper behavior, bundled distribution archives, and end-to-end npm smoke tests:

- **`tests/npm/wrapper.test.js`**: Uses OS stubs running in temporary directories to test missing binary handling, signal termination reporting, and custom binary paths via `AGENT_DESKTOP_BINARY_PATH` [tests/npm/wrapper.test.js:68-146]().
- **`tests/npm/bundled.test.js`**: Validates release packaging scripts (`prepare-npm-binaries.js`), checksum mismatches, blocked-script permission trimming on Linux, and permission repair rejections of helper symlinks [tests/npm/bundled.test.js:38-106]().
- **`scripts/ci-npm-wrapper-smoke.sh`**: Packs the npm module, copies real compiled binaries and helper executables into a staging package, executes immutable identity verification hashes, validates JSON output from `agent-desktop version`, and performs a global `npm install -g` test [scripts/ci-npm-wrapper-smoke.sh:26-95]().

Sources: `tests/npm/wrapper.test.js`, `tests/npm/bundled.test.js`, `scripts/ci-npm-wrapper-smoke.sh`

---

# Page: Build, Release and Distribution

# Build, Release and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/supply-chain.yml](.github/workflows/supply-chain.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [npm/package.json](npm/package.json)
- [scripts/check-release-consistency.sh](scripts/check-release-consistency.sh)
- [scripts/checkout-release-source.sh](scripts/checkout-release-source.sh)
- [scripts/prepare-release.sh](scripts/prepare-release.sh)

</details>



The build, release, and distribution infrastructure of `agent-desktop` manages the compilation of the Rust Cargo workspace, automated validation via GitHub Actions continuous integration pipelines, supply-chain security audits, and packaging for distribution through npm and native binaries [Cargo.toml:1-68](), [.github/workflows/ci.yml:1-21](), [.github/workflows/release.yml:1-83](), [npm/package.json:1-46](). 

The Cargo workspace coordinates multiple platform-specific crates and distribution outputs [Cargo.toml:1-4](). Release targets enforce strict binary size limitations, glibc floor constraints, and cryptographic provenance checks before publishing artifacts [Cargo.toml:45-51](), [.github/workflows/release.yml:64-183]().

```mermaid
graph TD
    Workspace["Cargo.toml"] --> Core["crates/core"]
    Workspace --> MacOS["crates/macos"]
    Workspace --> Windows["crates/windows"]
    Workspace --> Linux["crates/linux"]
    Workspace --> FFI["crates/ffi"]
    Workspace --> CLI["src"]
    
    ReleaseWorkflow[".github/workflows/release.yml"] --> PrepareScript["scripts/prepare-release.sh"]
    PrepareScript --> Consistency["scripts/check-release-consistency.sh"]
    Consistency --> CargoBuild["cargo build --release"]
```
*Title: Cargo Workspace and Release Pipeline Architecture*
*Sources: [Cargo.toml:1-4](), [.github/workflows/release.yml:47-53](), [scripts/check-release-consistency.sh:1-62]() *

---

## 7.1 CI/CD Workflows

Continuous integration and delivery are governed by declarative GitHub Actions workflows located in `.github/workflows/` [.github/workflows/ci.yml:1-21](), [.github/workflows/release.yml:1-183](), [.github/workflows/supply-chain.yml:1-17](), [.github/workflows/codeql.yml:1-17](). 

The integration pipeline (`ci.yml`) validates code formatting, minimum supported Rust version (MSRV 1.89), architecture boundaries, file size limits, and executes core, platform adapter, FFI, and binary test suites [.github/workflows/ci.yml:22-160](). The release pipeline (`release.yml`) establishes build matrices across target platforms (`aarch64-apple-darwin`, `x86_64-apple-darwin`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-pc-windows-msvc`, `aarch64-pc-windows-msvc`) to compile stripped release binaries [.github/workflows/release.yml:54-83](). Supply-chain workflows enforce cargo dependency auditing via `cargo-deny`, secret scans via `gitleaks`, and GitHub action validation [.github/workflows/supply-chain.yml:18-65]().

For detailed information on workflow jobs, environment matrices, gates, and attestation, see [CI/CD Workflows](#7.1).

```mermaid
graph TD
    CIFile[".github/workflows/ci.yml"] --> Format["Format and Shellcheck"]
    CIFile --> MSRVCheck["Rust 1.89 MSRV"]
    CIFile --> TestJob["Test and Clippy"]
    
    ReleaseFile[".github/workflows/release.yml"] --> CheckRelease["check-release"]
    CheckRelease --> BuildMatrix["build (Matrix Targets)"]
    BuildMatrix --> SizeCheck["Binary Size and Glibc Checks"]
```
*Title: CI and Release Workflow Execution Flow*
*Sources: [.github/workflows/ci.yml:21-160](), [.github/workflows/release.yml:19-83]() *

---

## 7.2 npm Package and Postinstall Pipeline

Distribution to JavaScript consumers is handled through the npm package configuration defined in `npm/package.json` [npm/package.json:1-46](). The package specifies binary executable linking and an automated postinstall invocation of `scripts/postinstall.js` [npm/package.json:11-16](). 

When installed, the npm package coordinates binary download and verification, sets up binary executable symlinks, provides fallback launcher mechanics for restricted execution environments, and honors environment overrides for custom binary paths [npm/package.json:11-16]().

For detailed information on the wrapper scripts, fallback behavior, verification, and environment variables, see [npm Package and Postinstall Pipeline](#7.2).

```mermaid
graph TD
    Pkg["npm/package.json"] --> BinMap["bin: agent-desktop"]
    Pkg --> PostInstall["postinstall: scripts/postinstall.js"]
    PostInstall --> Downloader["Binary Download & Verification"]
    Downloader --> Symlink["Bin Linking & Fallback Launcher"]
```
*Title: npm Distribution and Postinstall Sequence*
*Sources: [npm/package.json:11-16]() *

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/native-e2e.yml](.github/workflows/native-e2e.yml)
- [.github/workflows/release-dry-run.yml](.github/workflows/release-dry-run.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/supply-chain.yml](.github/workflows/supply-chain.yml)
- [.gitleaks.toml](.gitleaks.toml)
- [SECURITY.md](SECURITY.md)
- [SUPPORT.md](SUPPORT.md)
- [docs/faq.md](docs/faq.md)
- [docs/releasing.md](docs/releasing.md)
- [scripts/check-release-consistency.sh](scripts/check-release-consistency.sh)
- [scripts/prepare-release.sh](scripts/prepare-release.sh)

</details>



## Purpose and Scope

This page documents the continuous integration, release automation, supply-chain verification, and static analysis pipelines defined in `.github/workflows/`. The automation infrastructure ensures that all commits and pull requests adhere to strict code quality standards, cross-platform dependency isolation rules, MSRV constraints, binary size limits, and security policies before reaching production or release channels.

Sources: [.github/workflows/ci.yml:1-160](), [.github/workflows/release.yml:1-183](), [.github/workflows/supply-chain.yml:1-65]()

---

## 1. Continuous Integration (`ci.yml`)

The primary CI pipeline is defined in [.github/workflows/ci.yml]() and triggers on push to `main`/`master` branches, pull requests, and manual dispatches. It implements concurrency cancellation per ref (`ci-${{ github.ref }}`) to prevent stale builds from wasting compute resources.

### Jobs and Gates

The pipeline divides validation into three parallel or sequential jobs:

1. **`fmt`**: Runs `cargo fmt --all -- --check`, validates shell scripts via `shellcheck`, checks python syntax/unit tests for E2E harnesses, and verifies workflow syntax using `actionlint` [.github/workflows/ci.yml:22-45]().
2. **`msrv`**: Installs Rust `1.89.0` via `rustup` and verifies workspace compilation constraints with `cargo +1.89.0 check --locked` across `agent-desktop-core`, `agent-desktop-linux`, and `agent-desktop` [.github/workflows/ci.yml:47-57]().
3. **`test`**: Runs on `macos-latest` with workspace caching (`actions/cache`), executing dependency isolation checks, file-size enforcements, architecture boundary validation, clippy lints, isolated unit tests, and native AppKit/cursor integration binaries [.github/workflows/ci.yml:58-160]().

```mermaid
graph TD
    Trigger["GitHub event (push / pull_request)"] --> Concurrency["Concurrency Group: ci-${{ github.ref }}"]
    Concurrency --> JobFmt["fmt Job: rustfmt, shellcheck, actionlint"]
    Concurrency --> JobMsrv["msrv Job: Rust 1.89 MSRV check"]
    Concurrency --> JobTest["test Job: macos-latest runner"]

    subgraph "test Job Pipeline"
        JobTest --> DepCheck["Check dependency isolation cargo tree"]
        DepCheck --> FileSize["Enforce Rust source rules check-rust-file-size.sh"]
        FileSize --> ArchBound["Enforce architecture boundaries check-architecture.sh"]
        ArchBound --> Clippy["Cargo Clippy -D warnings"]
        Clippy --> UnitTests["Isolated Home Cargo Tests agent-desktop-core / macos"]
        UnitTests --> NativeIntegration["Native AppKit & Cursor Binary Tests"]
    end

    Sources: [.github/workflows/ci.yml:1-160]
```

Sources: [.github/workflows/ci.yml:1-160]()

---

## 2. Release Automation (`release.yml`)

The release pipeline [.github/workflows/release.yml]() executes when changes push to `main` with modifications to `Cargo.toml`, or via manual workflow dispatch. It operates under strict least-privilege permissions, requiring explicit job-level declarations.

### Workflow Stages

1. **`check-release`**: Confirms the execution context is `refs/heads/main`, checks out the full repository history, and executes `scripts/prepare-release.sh` to validate workspace metadata and establish an immutable tag [.$github/workflows/release.yml:32-53]().
2. **`build`**: Evaluates a matrix across 6 target platforms:
   - `aarch64-apple-darwin` (runner: `macos-latest`)
   - `x86_64-apple-darwin` (runner: `macos-latest`)
   - `x86_64-unknown-linux-gnu` (runner: `ubuntu-24.04`, container: `ubuntu:22.04`)
   - `aarch64-unknown-linux-gnu` (runner: `ubuntu-24.04-arm`, container: `ubuntu:22.04`)
   - `x86_64-pc-windows-msvc` (runner: `windows-latest`)
   - `aarch64-pc-windows-msvc` (runner: `windows-11-arm`)

### Release Constraints and Verification

- **GLIBC Floor Check**: Linux binaries are validated against a GLIBC floor of `2.35` using `scripts/check-elf-glibc-floor.sh` [.github/workflows/release.yml:64-149]().
- **Binary Size Limits**: Shipped executables (`agent-desktop`, `agent-desktop-macos-helper`, `agent-desktop-linux-clipboard-owner`) are strictly bounded to a maximum size of `15MB` [.github/workflows/release.yml:152-183]().

```mermaid
graph TD
    ReleaseTrigger["Push to Cargo.toml on main / dispatch"] --> CheckRelease["check-release Job: validate metadata & tag"]
    CheckRelease --> Condition{"should_release == true?"}
    Condition -->|Yes| BuildMatrix["build Job Matrix (6 Targets)"]

    subgraph "Matrix Build & Verification"
        BuildMatrix --> Compile["Cargo Build --release --locked"]
        Compile --> PlatformCheck{"OS type?"}
        PlatformCheck -->|Linux| GlibcCheck["Check GLIBC floor >= 2.35"]
        PlatformCheck -->|macOS/Linux/Win| SizeCheck["Verify binary size < 15MB limit"]
        GlibcCheck --> PackageArtifacts["Package Tarballs & Signatures"]
        SizeCheck --> PackageArtifacts
    end

    Sources: [.github/workflows/release.yml:1-183]
```

Sources: [.github/workflows/release.yml:1-183]()

---

## 3. Supply Chain & Security Scanning (`supply-chain.yml`, `codeql.yml`)

Supply-chain integrity is maintained via automated vulnerability audits, license compliance checks, secret scanning, and static analysis.

### Supply Chain Checks (`supply-chain.yml`)

The workflow runs on pull requests, pushes to main, and weekly cron schedules (`37 9 * * 1`):
- **Release Consistency**: Validates Cargo version parity via `scripts/check-release-consistency.sh` [.github/workflows/supply-chain.yml:32-33]().
- **npm Package Policy**: Validates package manifests and publication configuration using `scripts/check-npm-package.js` [.github/workflows/supply-chain.yml:35-40]().
- **Cargo Deny**: Executes `cargo-deny` to check advisories, licenses, duplicate versions, and untrusted sources [.github/workflows/supply-chain.yml:42-45]().
- **Secret & Privacy Scanning**: Leverages `gitleaks` (v8.30.1) configured via [.gitleaks.toml]() to inspect commit history against developer environment leaks, path exposures, Windows account SIDs, and personal email addresses [.github/workflows/supply-chain.yml:47-62]().
- **Workflow Security**: Audits GitHub Action workflows for security anti-patterns using `zizmor` [.github/workflows/supply-chain.yml:64-65]().

### CodeQL Static Analysis (`codeql.yml`)

Performs deep semantic analysis across interpreted languages (`actions`, `javascript-typescript`) and `rust` (using `build-mode: none` for advisory/pattern matching) [.github/workflows/codeql.yml:1-59]().

```mermaid
graph TD
    SupplyTrigger["Pull Request / Push / Weekly Cron"] --> AuditJob["audit Job: supply-chain.yml"]

    subgraph "Audit Pipeline Execution"
        AuditJob --> Consist["check-release-consistency.sh"]
        Consist --> NpmCheck["scripts/check-npm-package.js"]
        NpmCheck --> CargoDeny["cargo-deny check advisories licenses"]
        CargoDeny --> Gitleaks["gitleaks git scan via .gitleaks.toml"]
        Gitleaks --> Zizmor["zizmor workflow security audit"]
    end

    SupplyTrigger --> CodeQLJob["CodeQL Analysis Workflow"]
    CodeQLJob --> CodeQLAction["Analyze Actions & JS/TS"]
    CodeQLJob --> CodeQLRust["Analyze Rust Codebase"]

    Sources: [.github/workflows/supply-chain.yml:1-66], [.github/workflows/codeql.yml:1-60], [.gitleaks.toml:1-95]
```

Sources: [.github/workflows/supply-chain.yml:1-65](), [.github/workflows/codeql.yml:1-59](), [.gitleaks.toml:1-94]()

---

## 4. Release Dry-Run & Rehearsal Pipelines (`release-dry-run.yml`)

To test changes to packaging scripts, FFI boundaries, or release configurations without poisoning shared caches or hitting publishing credentials, [.github/workflows/release-dry-run.yml]() acts as an isolated rehearsal harness [.github/workflows/release-dry-run.yml:1-44]().

- **Isolation**: Runs with read-only contents permission (`permissions: {}`), disables caching entirely, and avoids any publishing step [.github/workflows/release-dry-run.yml:36-52]().
- **Build Verification**: Compiles CLI and FFI components across all matrix targets, executes GLIBC/size evaluations, runs smoke-tests (`agent-desktop version`), and builds release tarballs with checksum verification [.github/workflows/release-dry-run.yml:46-176]().

Sources: [.github/workflows/release-dry-run.yml:1-176]()

---

## 5. Quality Gates and Metadata Validation Enforcements

The codebase enforces internal consistency between workspace descriptors and lockfiles through validation scripts integrated directly into CI and supply-chain jobs.

| Script / Tool | Target File / Path | Enforcement Purpose |
|---|---|---|
| `scripts/check-release-consistency.sh` | `Cargo.lock`, `Cargo.toml` | Ensures version synchronization across all workspace crates (`agent-desktop`, `agent-desktop-core`, `agent-desktop-ffi`, platform adapters) [scripts/check-release-consistency.sh:1-62]() |
| `scripts/check-rust-file-size.sh` | `crates/**/*.rs`, `src/**/*.rs` | Prevents overly large source files to maintain code reviewability and modularity [.github/workflows/ci.yml:103-104]() |
| `scripts/check-architecture.sh` | Workspace crates | Validates layer boundaries and prevents core crates from depending on platform-specific libraries [.github/workflows/ci.yml:106-107]() |
| `scripts/check-stale-ref-constructor-misuse.sh` | `crates/core/**/*.rs` | Enforces correctness constraints around stale reference constructor parameters [.github/workflows/ci.yml:112-114]() |

Sources: [scripts/check-release-consistency.sh:1-62](), [.github/workflows/ci.yml:94-114]()

---

# Page: npm Package and Postinstall Pipeline

# npm Package and Postinstall Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [npm/bin/agent-desktop](npm/bin/agent-desktop)
- [npm/package.json](npm/package.json)
- [npm/scripts/postinstall.js](npm/scripts/postinstall.js)
- [scripts/check-npm-package.js](scripts/check-npm-package.js)
- [scripts/checkout-release-source.sh](scripts/checkout-release-source.sh)
- [scripts/ci-npm-wrapper-smoke.sh](scripts/ci-npm-wrapper-smoke.sh)
- [tests/npm/helpers.js](tests/npm/helpers.js)
- [tests/npm/postinstall.test.js](tests/npm/postinstall.test.js)
- [tests/npm/wrapper.test.js](tests/npm/wrapper.test.js)

</details>



## Purpose and Scope
This document details the npm distribution architecture, postinstall pipeline, binary download, integrity verification, bin linking strategy, fallback Node launcher, and environment override mechanisms for `agent-desktop`. The npm package enables zero-friction distribution of the native Rust CLI and platform accessibility helpers across macOS, Windows, and Linux.

Sources: `npm/package.json:1-46`(), `npm/scripts/postinstall.js:1-12`()

---

## npm Package Layout and Metadata
The npm package is defined in `npm/package.json` [npm/package.json:1-46](). It targets Node.js `>=18` [npm/package.json:22-24]() and restricts installation to supported POSIX and Windows platforms (`darwin`, `win32`, `linux`) on `x64` and `arm64` architectures [npm/package.json:37-45](). 

The package configuration declares a single binary entry point pointing to the wrapper script and configures a `postinstall` lifecycle hook:

```json
  "bin": {
    "agent-desktop": "bin/agent-desktop"
  },
  "scripts": {
    "postinstall": "node scripts/postinstall.js"
  },
  "files": [
    "bin",
    "lib",
    "scripts"
  ]
```

Sources: `npm/package.json:11-21]()`

---

## Postinstall Pipeline and Verification Flow
When the package is installed, `npm/scripts/postinstall.js` [npm/scripts/postinstall.js:1-394]() executes to download, unpack, and verify platform-specific release assets or establish local binary mappings.

```mermaid
graph TD
    subcode["Code Entities"]
        Postinstall["npm/scripts/postinstall.js:main"]
        GetPlatform["npm/lib/platform.js:resolve"]
        Downloader["npm/scripts/postinstall.js:download"]
        Verifier["npm/scripts/postinstall.js:verifyChecksum"]
        Installer["npm/scripts/postinstall.js:installArchive"]
        Linker["npm/scripts/postinstall.js:linkBinEntry"]
    end

    Start["npm Install Triggered"] --> Postinstall
    Postinstall --> GetPlatform
    GetPlatform --> Downloader
    Downloader --> Verifier
    Verifier --> Installer
    Installer --> Linker
```
*Figure 1: Postinstall pipeline data flow mapping natural execution phases to code functions.*

Sources: `npm/scripts/postinstall.js:38-170](), `npm/scripts/postinstall.js:188-212]()

The verification pipeline follows a strict cryptographic and structural validation process:
1. **Archive Fetching**: Downloads the matching platform tarball via `download()` [npm/scripts/postinstall.js:54-66]() using `curl` with retries and timeout guardrails.
2. **Archive Validation**: `validateArchive()` [npm/scripts/postinstall.js:126-139]() inspects the tarball entry list via `tar -tzf` to guarantee no unexpected payloads or missing sidecars exist.
3. **Executable Staging & Hashing**: `installArchive()` [npm/scripts/postinstall.js:141-170]() extracts contents into a temporary directory `mkdtempSync()`, copies executables using `installExecutable()` [npm/scripts/postinstall.js:86-100](), computes a SHA-256 digest via `sha256()` [npm/scripts/postinstall.js:72-74](), and writes a companion `.sha256` sidecar [npm/scripts/postinstall.js:96]().
4. **Integrity Check**: `matchesRecordedDigest()` [npm/scripts/postinstall.js:103-113]() confirms that the installed binary matches the sidecar hash before declaring the installation complete.

Sources: `npm/scripts/postinstall.js:54-170](), `tests/npm/postinstall.test.js:80-158]()

---

## Bin Linking and Lifecycle Script Scenarios
To eliminate process startup overhead, the package attempts to link the bin entry directly to the native binary rather than routing execution through a Node wrapper.

```mermaid
graph TD
    subcode["Code Entities"]
        CheckPkg["npm/scripts/postinstall.js:isInstalledPackage"]
        LinkUnix["npm/scripts/postinstall.js:linkBinEntry"]
        LinkWin["npm/lib/windows-bin.js"]
        LogNotice["npm/scripts/postinstall.js:log"]
    end

    PostinstallEnd["Postinstall Script"] --> CheckPkg
    CheckPkg -->|"In node_modules"| PlatformBranch{{"Platform Check"}}
    PlatformBranch -->|"win32"| LinkWin
    PlatformBranch -->|"darwin/linux"| LinkUnix
    LinkUnix -->|"Success"| LogNotice
    LinkUnix -->|"Failure/No Scripts"| Fallback["Retain Node Wrapper"]
```
*Figure 2: Bin linking workflow and lifecycle script fallback handling.*

If a user installs with lifecycle scripts disabled (e.g., via `--ignore-scripts`), `postinstall.js` does not execute. In this scenario, the fallback launcher in `npm/bin/agent-desktop` [npm/bin/agent-desktop:1-138]() handles execution and outputs a one-time warning to `stderr` instructing the user how to link the native binary using npm 11+ or npm 12 flags [npm/bin/agent-desktop:18-32]().

Sources: `npm/scripts/postinstall.js:174-212](), `npm/bin/agent-desktop:18-32]()

---

## Fallback Launcher and Performance Considerations
When running via the Node fallback wrapper (`npm/bin/agent-desktop`), each CLI invocation incurs approximately a 125 ms penalty due to Node.js startup overhead before dispatching to the underlying native binary [npm/bin/agent-desktop:18-21]().

The launcher performs the following runtime checks before spawning the child process:
* **Platform & Binary Resolution**: `getBinaryName()` [npm/bin/agent-desktop:13-16]() queries platform mappings via `resolve()` [npm/bin/agent-desktop:14](). If unmapped, it exits with `1` and prints released platform keys [npm/bin/agent-desktop:34-42]().
* **File Existence & Permissions**: Validates that `binaryPath` exists [npm/bin/agent-desktop:46-54]() and ensures POSIX binaries have executable permissions (`0o755`), attempting a corrective `chmodSync()` if required [npm/bin/agent-desktop:56-68]().
* **Platform Helpers**: Secures permissions for Linux AT-SPI helpers (`linux-helper`) [npm/bin/agent-desktop:70-88]() and macOS accessibility helper paths (`MACOS_HELPER_NAME`) [npm/bin/agent-desktop:90-114]().
* **Process Spawn**: Executes the native binary via `spawn()` with `stdio: 'inherit'` [npm/bin/agent-desktop:118-122](), propagating signals and exit codes [npm/bin/agent-desktop:124-135]().

Sources: `npm/bin/agent-desktop:13-136]()

---

## Environment Overrides
The postinstall and runtime scripts support specific environment variables to override default binary paths and helper locations:

| Environment Variable | Description | Target Code Module |
| :--- | :--- | :--- |
| `AGENT_DESKTOP_BINARY_PATH` | Overrides the downloaded binary with a custom local executable path during install/smoke tests. | `npm/scripts/postinstall.js` / `tests/npm/wrapper.test.js` [tests/npm/wrapper.test.js:113-146]() |
| `AGENT_DESKTOP_MACOS_HELPER_PATH` | Specifies an absolute path to the macOS accessibility helper process (`agent-desktop-macos-helper`). | `npm/scripts/postinstall.js` [npm/scripts/postinstall.js:36](), `npm/bin/agent-desktop:10` [npm/bin/agent-desktop:10]() |
| `AGENT_DESKTOP_SKIP_DOWNLOAD` | Bypasses automatic archive downloading during testing or custom builds. | `tests/npm/helpers.js` [tests/npm/helpers.js:47]() |

Sources: `npm/scripts/postinstall.js:36](), `npm/bin/agent-desktop:10](), `tests/npm/wrapper.test.js:113-146]()

---

## Package Testing and Quality Validation
The repository maintains strict quality gates to prevent packaging regressions, manifest drift, or broken postinstall routines:

* **Package Structural Checks**: `scripts/check-npm-package.js` asserts that required workflow properties (such as npm trusted publishing and OIDC `id-token: write` permissions) and package file manifests are fully synchronized [scripts/check-npm-package.js:10-17]().
* **Postinstall Unit Tests**: `tests/npm/postinstall.test.js` validates checksum hashing, archive extraction constraints, staging cleanup, and digest tampering detection [tests/npm/postinstall.test.js:80-186]().
* **Wrapper Smoke Tests**: `tests/npm/wrapper.test.js` and `scripts/ci-npm-wrapper-smoke.sh` simulate various OS environments using isolated temporary stubs to verify binary resolution, missing-binary diagnostics, and correct exit code propagation [tests/npm/wrapper.test.js:60-146](), [scripts/ci-npm-wrapper-smoke.sh:39-95]().

Sources: `scripts/check-npm-package.js:10-17](), `tests/npm/postinstall.test.js:80-186](), `tests/npm/wrapper.test.js:60-146](), `scripts/ci-npm-wrapper-smoke.sh:39-95]()

---

# Page: Documentation, Skills and Agent Tooling

# Documentation, Skills and Agent Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/components/geistdocs/mdx-components.tsx](apps/docs/components/geistdocs/mdx-components.tsx)
- [apps/docs/content/docs/index.mdx](apps/docs/content/docs/index.mdx)
- [apps/docs/content/docs/installation.mdx](apps/docs/content/docs/installation.mdx)
- [apps/docs/content/docs/meta.json](apps/docs/content/docs/meta.json)
- [apps/docs/proxy.ts](apps/docs/proxy.ts)
- [skills/agent-desktop-ffi/SKILL.md](skills/agent-desktop-ffi/SKILL.md)
- [skills/agent-desktop-linux/SKILL.md](skills/agent-desktop-linux/SKILL.md)
- [skills/agent-desktop-macos/SKILL.md](skills/agent-desktop-macos/SKILL.md)
- [skills/agent-desktop-windows/SKILL.md](skills/agent-desktop-windows/SKILL.md)
- [skills/agent-desktop/SKILL.md](skills/agent-desktop/SKILL.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the documentation infrastructure, modular agent skill packages, and internal repository agent tooling for `agent-desktop`. It bridges user-facing guides, promptable agent capabilities, and internal engineering scripts [apps/docs/content/docs/meta.json:1-27] [skills/agent-desktop/SKILL.md:1-81].

```mermaid
graph TD
    sub-topic1["DocsSiteappsdocs"]
    sub-topic2["AgentSkillsPackages"]
    sub-topic3["InternalRepoAgentTooling"]
    
    DocSystem["DocumentationInfrastructure"] --> sub-topic1
    SkillSystem["PromptableSkills"] --> sub-topic2
    ToolSystem["InternalEngineeringTools"] --> sub-topic3

    classDef default stroke:#000,stroke-width:1px,fill:none;
```
*Figure 1: Overview of Documentation, Skills and Agent Tooling Architecture*

Sources: `apps/docs/content/docs/meta.json:1-27`, `skills/agent-desktop/SKILL.md:1-81`

---

## 8.1 Docs Site (`apps/docs`)

The documentation site is a Next.js and Geistdocs application located in `apps/docs`. It provides custom routing, a Next.js proxy setup for markdown and localization routes, MDX component mapping (such as interactive diagram renderers), and structured content organization [apps/docs/proxy.ts:1-66] [apps/docs/components/geistdocs/mdx-components.tsx:1-7].

```mermaid
graph TD
    RequestNode["NextRequest"] --> ProxyNode["proxy.ts"]
    ProxyNode --> MDXRoute["llms.mdx route"]
    ProxyNode --> SourceNode["source.getPage"]
    SourceNode --> MDXComp["getMDXComponents mdx-components.tsx"]

    classDef default stroke:#000,stroke-width:1px,fill:none;
```
*Figure 2: Natural Language Space to Code Entity Space: Docs Site Request Flow*

For details, see [Docs Site (apps/docs)](#8.1).

Sources: `apps/docs/proxy.ts:1-66`, `apps/docs/components/geistdocs/mdx-components.tsx:1-7`, `apps/docs/content/docs/index.mdx:1-71`

---

## 8.2 Agent Skills Packages

The `skills/` directory contains markdown-based skill definitions (`SKILL.md`) and reference documentation for various integration surfaces. This includes core `agent-desktop` instructions, FFI binding guides (`agent-desktop-ffi`), and OS-specific adapters (`agent-desktop-macos`, `agent-desktop-windows`, `agent-desktop-linux`) [skills/agent-desktop/SKILL.md:1-81] [skills/agent-desktop-ffi/SKILL.md:1-129] [skills/agent-desktop-macos/SKILL.md:1-59] [skills/agent-desktop-windows/SKILL.md:1-102] [skills/agent-desktop-linux/SKILL.md:1-79].

```mermaid
graph TD
    AgentQuery["AgentTaskTrigger"] --> CoreSkill["skills/agent-desktop/SKILL.md"]
    CoreSkill --> PlatformSkillMacOS["skills/agent-desktop-macos/SKILL.md"]
    CoreSkill --> PlatformSkillWin["skills/agent-desktop-windows/SKILL.md"]
    CoreSkill --> PlatformSkillLinux["skills/agent-desktop-linux/SKILL.md"]
    CoreSkill --> FFISkill["skills/agent-desktop-ffi/SKILL.md"]

    classDef default stroke:#000,stroke-width:1px,fill:none;
```
*Figure 3: Natural Language Space to Code Entity Space: Skills Resolution Dispatch*

For details, see [Agent Skills Packages](#8.2).

Sources: `skills/agent-desktop/SKILL.md:1-81`, `skills/agent-desktop-ffi/SKILL.md:1-129`, `skills/agent-desktop-macos/SKILL.md:1-59`, `skills/agent-desktop-windows/SKILL.md:1-102`, `skills/agent-desktop-linux/SKILL.md:1-79`

---

## 8.3 Internal Repo Agent Tooling and Solution Notes

Internal repository tooling comprises `.agents` custom skills (such as architecture diagram generators and technical writers), helper scripts in `scripts/lib`, test fixtures, and a structured solutions knowledge base in `docs/solutions`. These components coordinate automated code maintenance, documentation syncing, and troubleshooting flows [apps/docs/content/docs/installation.mdx:1-126] [apps/docs/proxy.ts:1-66].

For details, see [Internal Repo Agent Tooling and Solution Notes](#8.3).

Sources: `apps/docs/content/docs/installation.mdx:1-126`, `apps/docs/proxy.ts:1-66`

---

# Page: Docs Site (apps/docs)

# Docs Site (apps/docs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [apps/docs/.gitignore](apps/docs/.gitignore)
- [apps/docs/.node-version](apps/docs/.node-version)
- [apps/docs/AGENTS.md](apps/docs/AGENTS.md)
- [apps/docs/app/[lang]/[...not-found]/route.ts](apps/docs/app/[lang]/[...not-found]/route.ts)
- [apps/docs/app/[lang]/desktop/[[...slug]]/page.tsx](apps/docs/app/[lang]/desktop/[[...slug]]/page.tsx)
- [apps/docs/app/[lang]/desktop/layout.tsx](apps/docs/app/[lang]/desktop/layout.tsx)
- [apps/docs/app/[lang]/desktop/llms.mdx/[[...slug]]/route.ts](apps/docs/app/[lang]/desktop/llms.mdx/[[...slug]]/route.ts)
- [apps/docs/app/[lang]/desktop/llms.txt/route.ts](apps/docs/app/[lang]/desktop/llms.txt/route.ts)
- [apps/docs/app/[lang]/desktop/og/[...slug]/GeistPixel-Square.ttf](apps/docs/app/[lang]/desktop/og/[...slug]/GeistPixel-Square.ttf)
- [apps/docs/components/geistdocs/mdx-components.tsx](apps/docs/components/geistdocs/mdx-components.tsx)
- [apps/docs/content/docs/commands/app-window.mdx](apps/docs/content/docs/commands/app-window.mdx)
- [apps/docs/content/docs/commands/batch.mdx](apps/docs/content/docs/commands/batch.mdx)
- [apps/docs/content/docs/commands/clipboard.mdx](apps/docs/content/docs/commands/clipboard.mdx)
- [apps/docs/content/docs/commands/index.mdx](apps/docs/content/docs/commands/index.mdx)
- [apps/docs/content/docs/commands/interaction.mdx](apps/docs/content/docs/commands/interaction.mdx)
- [apps/docs/content/docs/commands/keyboard.mdx](apps/docs/content/docs/commands/keyboard.mdx)
- [apps/docs/content/docs/commands/meta.json](apps/docs/content/docs/commands/meta.json)
- [apps/docs/content/docs/commands/mouse.mdx](apps/docs/content/docs/commands/mouse.mdx)
- [apps/docs/content/docs/commands/notifications.mdx](apps/docs/content/docs/commands/notifications.mdx)
- [apps/docs/content/docs/commands/observation.mdx](apps/docs/content/docs/commands/observation.mdx)
- [apps/docs/content/docs/commands/scroll.mdx](apps/docs/content/docs/commands/scroll.mdx)
- [apps/docs/content/docs/configuration.mdx](apps/docs/content/docs/configuration.mdx)
- [apps/docs/content/docs/index.mdx](apps/docs/content/docs/index.mdx)
- [apps/docs/content/docs/installation.mdx](apps/docs/content/docs/installation.mdx)
- [apps/docs/content/docs/meta.json](apps/docs/content/docs/meta.json)
- [apps/docs/proxy.ts](apps/docs/proxy.ts)

</details>



## Overview and Scope

The `apps/docs` package is the official documentation portal for `agent-desktop`, implemented as a Next.js application powered by the `@vercel/geistdocs` framework. It provides comprehensive user guides, command references, platform installation steps, and agent skills documentation. The site manages routing, custom request proxying, Markdown with MDX extension (`.mdx`) rendering, and interactive architectural diagrams.

```
┌────────────────────────────────────────────────────────┐
│                      Client Request                    │
└───────────────────────────┬────────────────────────────┘
                            │
                            ▼
┌────────────────────────────────────────────────────────┐
│          Next.js Middleware Proxy (proxy.ts)           │
├────────────────────────────────────────────────────────┤
│ • Path Normalization (/desktop/*path)                  │
│ • Special Asset Bypass (sitemap.xml, robots.txt)       │
│ • LLM Routing & llms.mdx Handlers                      │
│ • Environment-based Noindex Headers                    │
└───────────────────────────┬────────────────────────────┘
                            │
                            ▼
┌────────────────────────────────────────────────────────┐
│            Geistdocs Source & MDX Engine               │
├────────────────────────────────────────────────────────┤
│ • meta.json Content Hierarchy                          │
│ • MDX Compilation (getMDXComponents)                   │
│ • Custom Diagram Component (Diagram)                   │
└────────────────────────────────────────────────────────┘
```

Sources: `apps/docs/proxy.ts:1-65` [apps/docs/proxy.ts:1-65](), `apps/docs/components/geistdocs/mdx-components.tsx:1-7` [apps/docs/components/geistdocs/mdx-components.tsx:1-6]()

---

## Routing and Proxy Layer

The routing architecture is managed through a custom proxy layer implemented in `apps/docs/proxy.ts`, which leverages `@vercel/geistdocs/proxy`. The proxy intercepts incoming requests to handle language scoping, path rewriting for LLM-consumable Markdown formats, and environment-specific security headers.

### Key Proxy Behaviors

1. **Markdown Routes**: Rewrites requests matching `/desktop/*path` to `/[lang]/desktop/llms.mdx/*path` to serve raw or structured MDX documents optimized for AI agent consumption [apps/docs/proxy.ts:8-8]().
2. **Static & LLM Assets**: Whitelists special endpoints such as `/desktop/sitemap.xml`, `/desktop/robots.txt`, `/desktop/sitemap.md`, `/desktop/llms.txt`, and OpenGraph (`/desktop/og`) image generation routes [apps/docs/proxy.ts:11-21]().
3. **Locale Isolation**: Restricts unsupported locales (e.g., `/cn/desktop`) with `404` responses to maintain a clean single-language documentation scope (`en`) [apps/docs/proxy.ts:22-31]().
4. **Environment Header Injection**: Automatically appends the `X-Robots-Tag: noindex, nofollow` HTTP response header to all non-production Vercel deployments [apps/docs/proxy.ts:61-63]().

```mermaid
graph TD
    IncomingRequest["Incoming HTTP Request"] --> ProxyCheck["handleRequest() in proxy.ts"]
    ProxyCheck --> SpecialRoute{"Is special asset?"}
    
    SpecialRoute -- Yes --> Bypass["Pass through / Rewrite to /en"]
    SpecialRoute -- No --> MatchMarkdown{"Is /desktop/* path?"}
    
    MatchMarkdown -- Yes --> RewriteMDX["Rewrite to /-[lang]/desktop/llms.mdx/*path"]
    MatchMarkdown -- No --> ValidateSource{"Source getPage() exists?"}
    
    ValidateSource -- Valid --> RenderPage["Render Next.js Page"]
    ValidateSource -- Invalid --> Return404["Return 404 Response"]
    
    RenderEnv["Vercel Environment Check"] --> SetNoindex["Set X-Robots-Tag if non-production"]
```
*Figure 1: Request proxy lifecycle and path resolution flow.*

Sources: `apps/docs/proxy.ts:1-65` [apps/docs/proxy.ts:1-65]()

---

## Content Organization and Metadata

Documentation content resides under `apps/docs/content/docs/`, organized into markdown and MDX files. The navigation structure, ordering, and grouping of sidebar links are declared in `apps/docs/content/docs/meta.json`.

### Content Manifest Structure

The `meta.json` file defines the flat or nested sequence of documentation chapters, dividing them into logical sections such as installation, core concepts, command reference, guides, and platform-specific docs [apps/docs/content/docs/meta.json:1-26]().

```json
{
  "pages": [
    "index",
    "installation",
    "quick-start",
    "skills",
    "---Core concepts---",
    "snapshots-and-refs",
    "skeleton-and-drill-down",
    "surfaces",
    "sessions",
    "json-output",
    "errors-and-recovery",
    "---Reference---",
    "...commands",
    "configuration",
    "---Guides---",
    "...guides",
    "---Platforms---",
    "...platforms",
    "---C library---",
    "...ffi",
    "---",
    "changelog"
  ]
}
```

Frontmatter blocks within individual `.mdx` files (such as `apps/docs/content/docs/index.mdx`) provide metadata such as page titles, navigation titles, and descriptions used by Geistdocs to generate headers and search indexes [apps/docs/content/docs/index.mdx:1-5]().

```mermaid
graph LR
    MetaJson["apps/docs/content/docs/meta.json"] --> SourceAPI["geistdocs/source.ts"]
    SourceAPI --> PageRegistry["Page Index & Navigation Tree"]
    
    MDXFile["apps/docs/content/docs/index.mdx"] --> Frontmatter["Frontmatter Parsing"]
    Frontmatter --> PageRegistry
    PageRegistry --> RenderLayout["layout.tsx & Page Component"]
```
*Figure 2: Content loading and metadata registration pipeline.*

Sources: `apps/docs/content/docs/meta.json:1-26` [apps/docs/content/docs/meta.json:1-26](), `apps/docs/content/docs/index.mdx:1-5` [apps/docs/content/docs/index.mdx:1-5]()

---

## MDX Components and Custom Diagrams

The documentation site extends standard Markdown rendering by integrating custom React components through `@vercel/geistdocs/mdx`. The component factory `getMDXComponents` injects custom elements like the interactive `<Diagram>` component into the MDX compilation pipeline.

### Component Integration

The file `apps/docs/components/geistdocs/mdx-components.tsx` defines the mapping between MDX tags and React implementations:

```typescript
import { createMdxComponents } from "@vercel/geistdocs/mdx";
import type { MDXComponents } from "mdx/types";
import { Diagram } from "./diagram";

export const getMDXComponents = (components?: MDXComponents): MDXComponents =>
  createMdxComponents({ Diagram, ...components });
```

In `.mdx` files, authors can reference system architectures directly using custom tags, which are resolved to interactive diagrams [apps/docs/content/docs/index.mdx:37-37]():

```mdx
<Diagram name="architecture" title="agent-desktop architecture" aspectRatio="720 / 672" />
```

```mermaid
graph TD
    MDXSource["MDX Content File index.mdx"] --> GeistCompiler["Geistdocs MDX Compiler"]
    GeistCompiler --> ComponentFactory["getMDXComponents()"]
    ComponentFactory --> DiagramTag["Diagram Component"]
    DiagramTag --> RenderedDOM["Interactive SVG / Canvas Diagram"]
```
*Figure 3: MDX component injection and diagram compilation workflow.*

Sources: `apps/docs/components/geistdocs/mdx-components.tsx:1-7` [apps/docs/components/geistdocs/mdx-components.tsx:1-6](), `apps/docs/content/docs/index.mdx:35-38` [apps/docs/content/docs/index.mdx:35-38]()

---

# Page: Agent Skills Packages

# Agent Skills Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/macos/src/actions/post_state.rs](crates/macos/src/actions/post_state.rs)
- [crates/macos/src/actions/post_state_tests.rs](crates/macos/src/actions/post_state_tests.rs)
- [crates/macos/src/tree/roles.rs](crates/macos/src/tree/roles.rs)
- [docs/json-output.md](docs/json-output.md)
- [scripts/jev/act.mjs](scripts/jev/act.mjs)
- [scripts/jev/act.test.mjs](scripts/jev/act.test.mjs)
- [scripts/jev/policy.mjs](scripts/jev/policy.mjs)
- [scripts/jev/run.mjs](scripts/jev/run.mjs)
- [scripts/jev/run.test.mjs](scripts/jev/run.test.mjs)
- [skills/agent-desktop-ffi/SKILL.md](skills/agent-desktop-ffi/SKILL.md)
- [skills/agent-desktop-linux/SKILL.md](skills/agent-desktop-linux/SKILL.md)
- [skills/agent-desktop-macos/SKILL.md](skills/agent-desktop-macos/SKILL.md)
- [skills/agent-desktop-windows/SKILL.md](skills/agent-desktop-windows/SKILL.md)
- [skills/agent-desktop-windows/references/troubleshooting.md](skills/agent-desktop-windows/references/troubleshooting.md)
- [skills/agent-desktop/SKILL.md](skills/agent-desktop/SKILL.md)
- [skills/agent-desktop/references/commands-observation.md](skills/agent-desktop/references/commands-observation.md)
- [skills/jev-desktop/SKILL.md](skills/jev-desktop/SKILL.md)

</details>



The `skills/` directory houses user-facing agent skill definitions (`SKILL.md`) and reference manuals, along with autonomous agent execution harnesses (`jev-desktop`) under `scripts/jev/`. These packages instruct AI agents on how to observe accessibility trees, manage ref stability, choose headless versus headed execution modes, handle platform-specific permissions, and interact via the `agent-desktop` CLI or direct FFI bindings.

---

## 1. Core Agent Skill (`agent-desktop`)

The core skill package (`skills/agent-desktop/SKILL.md`) establishes the foundational interaction loop for AI agents: **Observe, Act, Verify**. It defines the core semantics for refs (`@<snapshot_id>:e<N>`), error delivery handling, and execution modes.

### 1.1 Ref Mechanics and Lifecycle
Elements get qualified refs if they are interactive or advertise primary actions. Static text and inert containers remain unaddressed.
- **Qualified Refs**: Formatted as `@s8f3k2p9:e1`, binding the target element to a specific snapshot [skills/agent-desktop/SKILL.md:50-51]().
- **Invalidation**: Refs are valid for exactly one snapshot. UI state changes require re-drilling or a fresh snapshot [skills/agent-desktop/SKILL.md:51]().
- **Error States**: `STALE_REF` indicates a mismatch with live UI; `AMBIGUOUS_TARGET` means multiple elements match the criteria [skills/agent-desktop/SKILL.md:53-54]().

### 1.2 Observation Commands Reference
Observation commands read UI state without mutating it [skills/agent-desktop/references/commands-observation.md:3]:
- `snapshot`: Captures the accessibility tree as JSON, supporting flags like `--skeleton`, `--root`, and `--surface` [skills/agent-desktop/references/commands-observation.md:5-37].
- `find`: Searches elements by role, name, value, text, or description [skills/agent-desktop/references/commands-observation.md:54-69].
- `get` / `is`: Queries individual node properties or boolean states [skills/agent-desktop/references/commands-observation.md:81-93].

```mermaid
graph TD
    sub5[""Natural Language Space: Agent Goal""] --> sub6[""Code Entity Space: Dispatch / CLI""]
    sub6 --> A["snapshot"]
    sub6 --> B["find"]
    A --> C["RefStore / RefMap"]
    B --> C
    C --> D["Qualified Ref @s8f3k2p9:e5"]
    D --> E["ad_execute_by_ref / CLI Action"]
    E --> F["PlatformAdapter Tree Operation"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Observation to Execution Mapping across Natural Language and Code Entity Space.*

Sources: `skills/agent-desktop/SKILL.md`, `skills/agent-desktop/references/commands-observation.md`

---

## 2. FFI Bindings Skill (`agent-desktop-ffi`)

The `agent-desktop-ffi` skill (`skills/agent-desktop-ffi/SKILL.md`) defines direct C-ABI operations over the underlying `PlatformAdapter`, eliminating CLI process spawning overhead for high-performance integrations (Python `ctypes`, Swift, Node `ffi-napi`, Go `cgo`) [skills/agent-desktop-ffi/SKILL.md:7-13].

### 2.1 Build Profile and Constraints
- **Release Profile**: The `release-ffi` profile (`cargo build --profile release-ffi -p agent-desktop-ffi`) preserves `panic = "unwind"` to prevent `SIGABRT` across the FFI boundary, unlike the default release profile which uses `panic = "abort"` [skills/agent-desktop-ffi/SKILL.md:18-29].
- **ABI Handshake**: Requires invoking `ad_init(AD_ABI_VERSION_MAJOR)` upon startup; major version mismatches return `AD_RESULT_ERR_INVALID_ARGS` [skills/agent-desktop-ffi/SKILL.md:68-71].
- **Direct Native Handles**: `ad_resolve_element_exact` and `ad_find_exact` return an `AdNativeHandle` which must be released via `ad_free_handle(adapter, &handle)` [skills/agent-desktop-ffi/SKILL.md:102-108].

Sources: `skills/agent-desktop-ffi/SKILL.md`

---

## 3. Platform-Specific Skills (`-macos`, `-windows`, `-linux`)

Platform skills account for host-specific accessibility architectures, security constraints, and input paradigms.

```mermaid
graph TD
    sub7[""OS Accessibility Primitives""] --> sub8[""PlatformAdapter Implementations""]
    sub8 --> MAC["macOS AX / TCC API"]
    sub8 --> WIN["Windows UIA / UIPI API"]
    sub8 --> LIN["Linux AT-SPI / D-Bus API"]
    MAC --> CLI["agent-desktop CLI / FFI"]
    WIN --> CLI
    LIN --> CLI

    style MAC fill:none,stroke:#000,stroke-width:2px
    style WIN fill:none,stroke:#000,stroke-width:2px
    style LIN fill:none,stroke:#000,stroke-width:2px
    style CLI fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Platform Adapter Subsystem Architecture.*

### 3.1 macOS (`agent-desktop-macos`)
- **TCC Permissions**: Handles Accessibility (Device Control and Data Access) and Screen Recording permission prompts via `permissions --guide` or `permissions --request` [skills/agent-desktop-macos/SKILL.md:21-35].
- **Headless vs Headed**: Headed mode is physical-first for clicking, typing, and scrolling, while structural controls remain semantic [skills/agent-desktop-macos/SKILL.md:38-39].

### 3.2 Windows (`agent-desktop-windows`)
- **UIPI and Integrity Levels**: Access denied errors (`0x80070005`) occur when driving elevated apps from Medium integrity terminals [skills/agent-desktop-windows/references/troubleshooting.md:15-28].
- **PowerShell Quoting**: Bare `@token` acts as the splatting operator in PowerShell, necessitating explicit single-quoting (`'@s8f3k2p9:e1'`) [skills/agent-desktop-windows/SKILL.md:49-52].

### 3.3 Linux (`agent-desktop-linux`)
- **AT-SPI Bus**: Relies on a running AT-SPI D-Bus session bus. Empty supported surfaces usually indicate an unavailable bus connection rather than an empty desktop [skills/agent-desktop-linux/SKILL.md:23-31, 57-59].

Sources: `skills/agent-desktop-macos/SKILL.md`, `skills/agent-desktop-windows/SKILL.md`, `skills/agent-desktop-linux/SKILL.md`, `skills/agent-desktop-windows/references/troubleshooting.md`

---

## 4. Autonomous Agent Runtime (`jev-desktop`)

The `jev-desktop` package (`skills/jev-desktop/SKILL.md`) implements an autonomous agent loop that drives desktop applications from high-level natural language goals without exposing raw accessibility trees to the language model context [skills/jev-desktop/SKILL.md:2-10].

### 4.1 Script Structure and Execution Flow
The runtime consists of modular components under `scripts/jev/`:
- `scripts/jev/run.mjs`: Orchestrates the goal-driven execution loop, handling screen observation, decision fetching, risk assessment, and text supplies [scripts/jev/run.mjs:79-185].
- `scripts/jev/act.mjs`: Resolves a single natural language intent into an `agent-desktop` command via parallel target and command evaluation [scripts/jev/act.mjs:4-15, 65-115].
- `scripts/jev/policy.mjs`: Defines operational parameters, criteria builders, action space filtering, and model endpoint routing [scripts/jev/policy.mjs:1-154].

```mermaid
graph TD
    sub9[""Goal Execution Engine: scripts/jev/run.mjs""] --> sub10[""Policy & Decision Router: scripts/jev/policy.mjs""]
    sub10 --> OBS["observe() -> Screen Snapshot"]
    OBS --> ASP["actionSpace() -> Validated Operations"]
    ASP --> DEC["decide() -> TypeSafe API Model"]
    DEC --> RSO["route() -> Risk & Confidence Gate"]
    RSO --> EXE["execute() -> agent-desktop CLI Action"]
    EXE --> OBS

    style OBS fill:none,stroke:#000,stroke-width:2px
    style ASP fill:none,stroke:#000,stroke-width:2px
    style DEC fill:none,stroke:#000,stroke-width:2px
    style RSO fill:none,stroke:#000,stroke-width:2px
    style EXE fill:none,stroke:#000,stroke-width:2px
```
*Figure 3: Jev-Desktop Autonomous Turn Loop Dataflow.*

### 4.2 Policy and Risk Management
- **Parallel Questioning**: Requests query target elements and command verbs in parallel, preventing verb-target mismatches [scripts/jev/act.mjs:62-115, scripts/jev/policy.mjs:6-10].
- **Risk Evaluation**: Operations are gated by confidence scores and destructive risk ratings (e.g., destructive steps require higher confidence or explicit `--confirm-destructive` passes) [skills/jev-desktop/SKILL.md:90-99].

Sources: `skills/jev-desktop/SKILL.md`, `scripts/jev/run.mjs`, `scripts/jev/act.mjs`, `scripts/jev/policy.mjs`

---

# Page: Internal Repo Agent Tooling and Solution Notes

# Internal Repo Agent Tooling and Solution Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/architecture-diagram/SKILL.md](.agents/skills/architecture-diagram/SKILL.md)
- [.agents/skills/architecture-diagram/references/style.md](.agents/skills/architecture-diagram/references/style.md)
- [.agents/skills/architecture-diagram/references/template.html](.agents/skills/architecture-diagram/references/template.html)
- [.agents/skills/technical-writer/SKILL.md](.agents/skills/technical-writer/SKILL.md)
- [.agents/skills/technical-writer/references/content-patterns.md](.agents/skills/technical-writer/references/content-patterns.md)
- [.agents/skills/technical-writer/references/editorial-standards.md](.agents/skills/technical-writer/references/editorial-standards.md)
- [.agents/skills/technical-writer/references/technical-verification.md](.agents/skills/technical-writer/references/technical-verification.md)
- [apps/docs/components/geistdocs/diagram.tsx](apps/docs/components/geistdocs/diagram.tsx)
- [apps/docs/content/docs/quick-start.mdx](apps/docs/content/docs/quick-start.mdx)
- [apps/docs/content/docs/skills.mdx](apps/docs/content/docs/skills.mdx)
- [assets/Tutorial.gif](assets/Tutorial.gif)
- [docs/solutions/best-practices/playwright-grade-desktop-reliability-2026-06-02.md](docs/solutions/best-practices/playwright-grade-desktop-reliability-2026-06-02.md)

</details>



## Overview and Scope

This section details the internal repository tooling, agent skill definitions, architecture diagram specifications, technical writing standards, solutions knowledge base, and script/fixture automation infrastructure that power `agent-desktop`. 

The repository maintains specialized tools for AI agents and maintainers under `.agents/`, including structural skills for architecture diagrams and technical writing [`[.agents/skills/architecture-diagram/SKILL.md:1-6](), .agents/skills/technical-writer/SKILL.md:1-7`](). It also preserves architectural invariants and failure mitigation patterns in a solutions knowledge base (`docs/solutions/`) [`[docs/solutions/best-practices/playwright-grade-desktop-reliability-2026-06-02.md:1-14]()`].

Sources: `[.agents/skills/architecture-diagram/SKILL.md:1-6](), [.agents/skills/technical-writer/SKILL.md:1-7](), [docs/solutions/best-practices/playwright-grade-desktop-reliability-2026-06-02.md:1-14]()`

---

## Agent Skills Architecture and Embedded Distribution

The repository compiles guides written for AI agents directly into the binary, ensuring that instructions read by an agent always match the exact version of the binary executing them `[apps/docs/content/docs/skills.mdx:1-7]()`. The CLI provides the `skills` subcommand to inspect and retrieve these guides `[apps/docs/content/docs/skills.mdx:26-42]()`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language & Agent Guide Space"]
        A["Agent Bootstrap Request"] -->|runs command| B["CLICommand::Skills"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        B --> C["skills::get_skill(&name)"]
        C --> D["embedded_skills module"]
        D --> E["Compiled Markdown Content"]
        E --> F["JSON Envelope Response"]
    end
    
    style NaturalLanguageSpace fill:#000000,stroke:#5c5c5c,stroke-width:1
    style CodeEntitySpace fill:#000000,stroke:#5c5c5c,stroke-width:1
```
*Title: Agent Skill Loading Pipeline from Natural Language to Embedded Binary Code Entities*

Available skills cover core loop mechanics (`agent-desktop`), platform specifics (`agent-desktop-macos`, `agent-desktop-windows`, `agent-desktop-linux`), C library embedding (`agent-desktop-ffi`), and high-level goal helpers (`jev-desktop`) `[apps/docs/content/docs/skills.mdx:58-81]()`. References can be retrieved granularly by passing the reference name or path to `agent-desktop skills get` `[apps/docs/content/docs/skills.mdx:38-42, 111-134]()`.

Sources: `[apps/docs/content/docs/skills.mdx:1-142]()`

---

## Architecture Diagram Generation and Style Rules

Architecture diagrams for the documentation site (`apps/docs`) are standalone HTML files containing an inline SVG, embedded with the custom `Diagram` MDX component `[.agents/skills/architecture-diagram/SKILL.md:1-16](), [apps/docs/components/geistdocs/diagram.tsx:1-33]()`.

```mermaid
graph TD
    subgraph DocumentationSpace["Documentation & Diagram Space"]
        X["MDX Component <Diagram name='snapshot-drill-down' />"] -->|renders client-side| Y["apps/docs/components/geistdocs/diagram.tsx"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        Y -->|fetches iframe src| Z["apps/docs/public/desktop/diagrams/<name>/index.html"]
        Z -->|reads source traits| W["crates/core/src/adapter/PlatformAdapter.rs"]
    end

    style DocumentationSpace fill:#000000,stroke:#5c5c5c,stroke-width:1
    style CodeEntitySpace fill:#000000,stroke:#5c5c5c,stroke-width:1
```
*Title: Architecture Diagram Embedding Bridge to Source Code Entities*

### Diagram Design Rules
1. **File Convention**: Each diagram resides in its own folder under `apps/docs/public/desktop/diagrams/<name>/index.html` and is served under the `/desktop/` route space `[.agents/skills/architecture-diagram/SKILL.md:12-15]`.
2. **Visual Tokens**: Follow strict styling rules utilizing variables for dark and light themes (`--bg`, `--panel`, `--node`, `--border`, `--fg`, `--muted`, `--line`, `--line-strong`, `--hl-fill`, `--hl-ring`, `--hl-icon`) `[.agents/skills/architecture-diagram/references/style.md:5-20]`.
3. **Source Mapping**: Component labels must use exact codebase identifiers (e.g., `PlatformAdapter`, `RefStore`) with mechanisms noted in the secondary subtitle line (e.g., `AX API`, `UI Automation`) `[.agents/skills/architecture-diagram/SKILL.md:21-25]`.

Sources: `[.agents/skills/architecture-diagram/SKILL.md:1-52](), [.agents/skills/architecture-diagram/references/style.md:1-99](), [apps/docs/components/geistdocs/diagram.tsx:1-33]()`

---

## Technical Writing and Verification Standards

Documentation maintenance follows strict technical writing rules enforced by the `technical-writer` skill `[.agents/skills/technical-writer/SKILL.md:1-7]()`. Authors must inspect repository implementation claims, trace public imports and re-exports, and verify code examples against existing unit tests and integration suites before publishing `[.agents/skills/technical-writer/references/technical-verification.md:1-13]()`.

### Editorial Guidelines
- **Precision**: Eliminate promotional filler (e.g., *seamless*, *robust*, *cutting-edge*, *delve*) and unsupported ease claims `[.agents/skills/technical-writer/references/editorial-standards.md:15-18]`.
- **Dual Audience**: Write for both human developers and AI agents by leading with exact command invocations, concrete JSON envelope responses, and platform constraints `[.agents/skills/technical-writer/SKILL.md:13-22]()`.
- **Formatting**: Use sentence-case headings, straight quotation marks, bold formatting for exact UI labels, and explicit HTML `<table>` elements for structured data `[.agents/skills/technical-writer/references/editorial-standards.md:61-69]`, `[apps/docs/content/docs/skills.mdx:30-42]()`.

Sources: `[.agents/skills/technical-writer/SKILL.md:1-68](), [.agents/skills/technical-writer/references/editorial-standards.md:1-70](), [.agents/skills/technical-writer/references/technical-verification.md:1-71]()`

---

## Solution Knowledge Base

The repository maintains an internal knowledge base of architectural solutions and reliability patterns under `docs/solutions/` `[docs/solutions/best-practices/playwright-grade-desktop-reliability-2026-06-02.md:1-14]()`. These solution notes establish contract rules for core reliability, ref resolution, policy preflight, and multi-transport parity.

| Solution File | Category | Core Rule / Invariant |
| --- | --- | --- |
| `docs/solutions/best-practices/playwright-grade-desktop-reliability-2026-06-02.md` | `best-practices` | Desktop actions must follow an **observe-resolve-preflight-dispatch** contract with strict ref re-resolution (`STALE_REF`, `AMBIGUOUS_TARGET`) `[docs/solutions/best-practices/playwright-grade-desktop-reliability-2026-06-02.md:1-40]()`. |

Sources: `[docs/solutions/best-practices/playwright-grade-desktop-reliability-2026-06-02.md:1-115]()`

---

## Scripts, Fixtures, and Automation Tooling

Repository automation relies on local test scripts, platform-specific probe suites, and controlled application fixtures `[docs/solutions/best-practices/playwright-grade-desktop-reliability-2026-06-02.md:90-97]()`. 

- **Platform Probes**: Located in `probes/windows/` and `probes/linux/`, these capability investigation suites capture raw accessibility tree properties and feed platform adapter implementations `[docs/solutions/best-practices/playwright-grade-desktop-reliability-2026-06-02.md:110-112]()`.
- **Fixture Apps**: Controlled GUI applications and mock windows used in end-to-end test harnesses (`tests/e2e`) to validate observation, strict ref resolution, and action delivery mechanisms without relying on arbitrary third-party system applications `[docs/solutions/best-practices/playwright-grade-desktop-reliability-2026-06-02.md:93-99]()`.

Sources: `[docs/solutions/best-practices/playwright-grade-desktop-reliability-2026-06-02.md:90-115]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CONCEPTS.md](CONCEPTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [crates/core/src/commands/status_tests.rs](crates/core/src/commands/status_tests.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/core/src/session/mod.rs](crates/core/src/session/mod.rs)
- [skills/agent-desktop-ffi/SKILL.md](skills/agent-desktop-ffi/SKILL.md)
- [skills/agent-desktop-linux/SKILL.md](skills/agent-desktop-linux/SKILL.md)
- [skills/agent-desktop-macos/SKILL.md](skills/agent-desktop-macos/SKILL.md)
- [skills/agent-desktop-windows/SKILL.md](skills/agent-desktop-windows/SKILL.md)
- [skills/agent-desktop/SKILL.md](skills/agent-desktop/SKILL.md)
- [src/cli/help_after.txt](src/cli/help_after.txt)

</details>



## Purpose and Scope

This page provides exact definitions and codebase pointers for domain-specific vocabulary, architecture components, error tokens, platform subsystems, and build configurations used across the `agent-desktop` workspace. Each entry specifies the conceptual definition and identifies where the corresponding types, functions, or configurations reside in the repository.

---

## Core Domain and Reference Terms

### ref
A qualified string identifier representing a unique interactive element within a specific observation snapshot. It follows the format `@<snapshot_id>:e<N>`, where `<snapshot_id>` is the base-36 snapshot hash and `<N>` is the depth-first traversal index of the element.
* **Code Pointers:** `crates/core/src/refs/ref_entry.rs`, `crates/core/src/refs/mod.rs` [crates/core/src/lib.rs:87-96]()
* **Sources:** `skills/agent-desktop/SKILL.md` [skills/agent-desktop/SKILL.md:48-56](), `CONTRIBUTING.md` [CONTRIBUTING.md:1-15]()

### snapshot_id
A compact, session-scoped hash identifying a persisted accessibility tree observation. It serves as the namespace prefix for element refs, ensuring refs from stale observations cannot collide with or resolve against newer trees.
* **Code Pointers:** `crates/core/src/snapshot/`, `crates/core/src/refs/refs_store.rs` [crates/core/src/lib.rs:96]()
* **Sources:** `CONCEPTS.md` [CONCEPTS.md:10-20]()

### RefStore
The storage manager responsible for persisting, retrieving, and garbage-collecting `RefMap` collections across snapshots within a session directory.
* **Code Pointers:** `crates/core/src/refs/refs_store.rs`, `crates/core/src/refs/ref_map.rs` [crates/core/src/lib.rs:87-96]()
* **Sources:** `CONTRIBUTING.md` [CONTRIBUTING.md:1-15](), `crates/core/src/lib.rs` [crates/core/src/lib.rs:87-96]()

### PlatformAdapter
The central core trait defining the unified interface for platform-agnostic commands to interact with operating system accessibility APIs. It coordinates observation (`ObservationOps`), actions (`ActionOps`), system queries (`SystemOps`), and input dispatch (`InputOps`).
* **Code Pointers:** `crates/core/src/adapter/mod.rs`, `crates/core/src/adapter/actions/` [crates/core/src/lib.rs:33-42]()
* **Sources:** `CONTRIBUTING.md` [CONTRIBUTING.md:1-15](), `crates/core/src/lib.rs` [crates/core/src/lib.rs:33-42]()

### STALE_REF
An error code returned when an attempted ref action references an element whose snapshot has expired, or whose underlying tree structure has changed such that the element identity is no longer valid.
* **Code Pointers:** `crates/core/src/response/error_code.rs`, `crates/core/src/refs/` [crates/core/src/lib.rs:100]()
* **Sources:** `skills/agent-desktop/SKILL.md` [skills/agent-desktop/SKILL.md:48-56](), `CONTRIBUTING.md` [CONTRIBUTING.md:1-15]()

### AMBIGUOUS_TARGET
An error code returned when a locator query or resolver matches multiple live elements simultaneously, refusing to guess the intended target and requiring the caller to narrow parameters (such as `--root` or `--role`).
* **Code Pointers:** `crates/core/src/locator/live_locator.rs`, `crates/core/src/response/error_code.rs` [crates/core/src/lib.rs:67-75]()
* **Sources:** `skills/agent-desktop/SKILL.md` [skills/agent-desktop/SKILL.md:48-56](), `CONCEPTS.md` [CONCEPTS.md:1-20]()

### disposition
A structured telemetry record attached to action results and action errors, containing `delivery` status and `retry` safety flags to inform agents whether an action landed or if a retry is permitted.
* **Code Pointers:** `crates/core/src/response/delivery_disposition.rs`, `crates/core/src/response/retry_disposition.rs` [crates/core/src/lib.rs:99-103]()
* **Sources:** `skills/agent-desktop/SKILL.md` [skills/agent-desktop/SKILL.md:57-66]()

### surface
A scoped, logical user interface layer (such as a window, menu, sheet, popover, or alert) that can be observed or targeted independently from the primary application window.
* **Code Pointers:** `crates/core/src/snapshot/snapshot_surface.rs`, `crates/core/src/system/surface_info.rs` [crates/core/src/lib.rs:112-131]()
* **Sources:** `CONCEPTS.md` [CONCEPTS.md:20-25](), `skills/agent-desktop/SKILL.md` [skills/agent-desktop/SKILL.md:42-47]()

### headed/headless
Execution modes dictating whether interactions use background semantic accessibility APIs without stealing focus or moving the pointer (`headless`, the default), or synthesize physical OS pointer and keyboard events and adjust focus (`headed`).
* **Code Pointers:** `crates/core/src/actions/headed_requirement.h`, `crates/core/src/actions/interaction_policy.rs` [crates/core/src/lib.rs:29-30]()
* **Sources:** `skills/agent-desktop/SKILL.md` [skills/agent-desktop/SKILL.md:67-70]()

---

## Architecture and System Terms

### command host
A private background helper process and socket communication protocol used by certain platform adapters to retain and manipulate native accessibility object handles across command invocations without premature garbage collection.
* **Code Pointers:** `src/command_host/`
* **Sources:** `AGENTS.md` [AGENTS.md:84-100]()

### OperationReport
A structured outcome summary returned by system operations, capturing detailed diagnostic metadata, success criteria, and step-by-step execution metrics.
* **Code Pointers:** `crates/core/src/system/operation_report.rs` [crates/core/src/lib.rs:124]()
* **Sources:** `crates/core/src/lib.rs` [crates/core/src/lib.rs:124]()

### state root
The base local filesystem directory (`~/.agent-desktop` or overridden via `AGENT_DESKTOP_HOME`) where sessions, traces, refmaps, and runtime sockets are stored.
* **Code Pointers:** `crates/core/src/storage/state_root.rs` [crates/core/src/lib.rs:117]()
* **Sources:** `src/cli/help_after.txt` [src/cli/help_after.txt:31-36]()

### cursor overlay
A click-through visual utility window rendered on screen to display animated agent cursor motion, click targets, and labels during automated interactions.
* **Code Pointers:** `crates/core/src/cursor_overlay/`, `crates/core/src/lib.rs` [crates/core/src/lib.rs:44-51]()
* **Sources:** `skills/agent-desktop/SKILL.md` [skills/agent-desktop/SKILL.md:78-80]()

### stub-adapter
A mock implementation of the `PlatformAdapter` trait used in unit testing, golden fixture evaluation, and cross-compilation target validation where real OS accessibility trees are unavailable.
* **Code Pointers:** `crates/core/src/adapter/`
* **Sources:** `CONTRIBUTING.md` [CONTRIBUTING.md:65-80]()

---

## Natural Language Space to Code Entity Space: Ref Resolution & Actions

```mermaid
graph TD
    NL_Ref["Natural Language Request: Click '@s8f3k2p9:e1'"] --> CLI_Dispatch["agent-desktop CLI Dispatch"]
    CLI_Dispatch --> Core_RefStore["RefStore & RefMap lookup"]
    Core_RefStore -->|Ref Not Found / Changed| StaleErr["ErrorResponse: STALE_REF"]
    Core_RefStore -->|Multiple Matches| AmbiguousErr["ErrorResponse: AMBIGUOUS_TARGET"]
    Core_RefStore -->|Valid Ref| Adapter_Exec["PlatformAdapter ActionOps"]
    Adapter_Exec --> Action_Report["OperationReport / ActionResult"]

    style NL_Ref fill:#fff,stroke:#000,stroke-width:1px
    style CLI_Dispatch fill:#fff,stroke:#000,stroke-width:1px
    style Core_RefStore fill:#fff,stroke:#000,stroke-width:1px
    style StaleErr fill:#fff,stroke:#000,stroke-width:1px
    style AmbiguousErr fill:#fff,stroke:#000,stroke-width:1px
    style Adapter_Exec fill:#fff,stroke:#000,stroke-width:1px
    style Action_Report fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: `skills/agent-desktop/SKILL.md` [skills/agent-desktop/SKILL.md:48-66](), `crates/core/src/refs/refs_store.rs`*

---

## Platform and Environment Terms

### HOST_PKGS
A shell array variable used in developer workflows and pre-commit hooks to scope `cargo` workspace commands strictly to the package set valid for the host operating system, avoiding compilation failures from platform-specific adapter crates.
* **Code Pointers:** `.githooks/pre-commit`, `CONTRIBUTING.md` [CONTRIBUTING.md:40-48]()
* **Sources:** `CONTRIBUTING.md` [CONTRIBUTING.md:40-58](), `AGENTS.md` [AGENTS.md:10-25]()

### MSRV
Minimum Supported Rust Version, pinned across the workspace to Rust 1.89.0 as enforced by `rust-toolchain.toml` and CI pipeline validation checks.
* **Code Pointers:** `rust-toolchain.toml`, `CONTRIBUTING.md` [CONTRIBUTING.md:20-25]()
* **Sources:** `CONTRIBUTING.md` [CONTRIBUTING.md:20-25]()

### TCC
Transparency, Consent, and Control — the macOS security and permission subsystem that governs user authorization for Accessibility and Screen Recording permissions.
* **Code Pointers:** `crates/macos/`, `skills/agent-desktop-macos/SKILL.md`
* **Sources:** `skills/agent-desktop-macos/SKILL.md` [skills/agent-desktop-macos/SKILL.md:19-35]()

### UIPI
User Interface Privilege Isolation — a Windows security architecture feature preventing lower-integrity processes from sending window messages or synthetic input to higher-integrity (elevated) application windows.
* **Code Pointers:** `crates/windows/`, `skills/agent-desktop-windows/SKILL.md`
* **Sources:** `skills/agent-desktop-windows/SKILL.md` [skills/agent-desktop-windows/SKILL.md:96-103]()

### AT-SPI
Assistive Technology Service Provider Interface — the D-Bus-based accessibility framework and tree protocol used by Linux desktop environments (GNOME, X11/Wayland) for UI inspection and event observation.
* **Code Pointers:** `crates/linux/`, `skills/agent-desktop-linux/SKILL.md`
* **Sources:** `skills/agent-desktop-linux/SKILL.md` [skills/agent-desktop-linux/SKILL.md:20-35]()

### UIA
UI Automation — the native accessibility framework provided by Microsoft Windows for traversing application trees, reading element properties, and executing automation patterns.
* **Code Pointers:** `crates/windows/`, `skills/agent-desktop-windows/SKILL.md`
* **Sources:** `skills/agent-desktop-windows/SKILL.md` [skills/agent-desktop-windows/SKILL.md:17-47]()

### AX
Accessibility (Accessibility APIs) — the native object-oriented framework provided by macOS for inspecting application element hierarchies and triggering accessibility actions.
* **Code Pointers:** `crates/macos/`, `skills/agent-desktop-macos/SKILL.md`
* **Sources:** `skills/agent-desktop-macos/SKILL.md` [skills/agent-desktop-macos/SKILL.md:15-38]()

---

## Natural Language Space to Code Entity Space: FFI and Adapter Subsystem

```mermaid
graph TD
    NL_Client["External Client Language (Python ctypes / Swift)"] --> FFI_Init["ad_init(AD_ABI_VERSION_MAJOR)"]
    FFI_Init --> FFI_Create["ad_adapter_create_with_session()"]
    FFI_Create --> FFI_Exec["ad_execute_by_ref()"]
    FFI_Exec --> Core_Adapter["PlatformAdapter Trait Dispatch"]
    Core_Adapter --> OS_Layer["macOS AX / Windows UIA / Linux AT-SPI"]

    style NL_Client fill:#fff,stroke:#000,stroke-width:1px
    style FFI_Init fill:#fff,stroke:#000,stroke-width:1px
    style FFI_Create fill:#fff,stroke:#000,stroke-width:1px
    style FFI_Exec fill:#fff,stroke:#000,stroke-width:1px
    style Core_Adapter fill:#fff,stroke:#000,stroke-width:1px
    style OS_Layer fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: `skills/agent-desktop-ffi/SKILL.md` [skills/agent-desktop-ffi/SKILL.md:43-57](), `crates/core/src/adapter/mod.rs`*

---

## FFI and Build Configuration Terms

### release-ffi profile
A specialized Cargo build profile configured with `panic = "unwind"` (unlike standard release builds which use `panic = "abort"`) required for compiling `agent-desktop-ffi` so that Rust panic boundaries can safely cross the FFI boundary without aborting the host process.
* **Code Pointers:** `Cargo.toml`, `skills/agent-desktop-ffi/SKILL.md` [skills/agent-desktop-ffi/SKILL.md:18-30]()
* **Sources:** `skills/agent-desktop-ffi/SKILL.md` [skills/agent-desktop-ffi/SKILL.md:18-30]()

### ABI handshake
The mandatory runtime initialization check invoked via `ad_init(AD_ABI_VERSION_MAJOR)` that verifies header-to-library compatibility between callers and the compiled dynamic library (`libagent_desktop_ffi`).
* **Code Pointers:** `crates/ffi/src/lib.rs`, `skills/agent-desktop-ffi/SKILL.md` [skills/agent-desktop-ffi/SKILL.md:66-73]()
* **Sources:** `skills/agent-desktop-ffi/SKILL.md` [skills/agent-desktop-ffi/SKILL.md:66-73]()
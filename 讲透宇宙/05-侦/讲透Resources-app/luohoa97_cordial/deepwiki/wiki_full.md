# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [crates/cordial-plugins/src/health.rs](crates/cordial-plugins/src/health.rs)
- [crates/cordial-plugins/src/reconcile.rs](crates/cordial-plugins/src/reconcile.rs)
- [docs/adr/ADR-002-core-shell-and-ui-handoff.md](docs/adr/ADR-002-core-shell-and-ui-handoff.md)
- [docs/adr/ADR-005-flag-service.md](docs/adr/ADR-005-flag-service.md)
- [docs/adr/ADR-007-host-resources-are-brokered.md](docs/adr/ADR-007-host-resources-are-brokered.md)
- [docs/adr/ADR-008-plugins-are-typescript-on-deno.md](docs/adr/ADR-008-plugins-are-typescript-on-deno.md)
- [docs/adr/ADR-028-x11-input-comes-from-xinput2.md](docs/adr/ADR-028-x11-input-comes-from-xinput2.md)
- [docs/adr/ADR-041-vkbasalt-post-processing.md](docs/adr/ADR-041-vkbasalt-post-processing.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/install.md](docs/install.md)
- [docs/releases/v0.14.0.md](docs/releases/v0.14.0.md)
- [docs/releases/v0.31.0.md](docs/releases/v0.31.0.md)
- [docs/releases/v0.32.0.md](docs/releases/v0.32.0.md)
- [docs/releases/v0.33.0.md](docs/releases/v0.33.0.md)
- [docs/releases/v0.34.0.md](docs/releases/v0.34.0.md)
- [packaging/aur/cordial/.SRCINFO](packaging/aur/cordial/.SRCINFO)
- [packaging/aur/cordial/PKGBUILD](packaging/aur/cordial/PKGBUILD)
- [packaging/io.github.luohoa97.Cordial.metainfo.xml](packaging/io.github.luohoa97.Cordial.metainfo.xml)

</details>



## Purpose and Scope

Cordial runs Roblox's official Android build natively on Linux architectures (x86-64 and aarch64) without requiring an emulator, container, or virtual machine `[README.md:5-8, packaging/io.github.luohoa97.Cordial.metainfo.xml:23-26]`. This page serves as the parent overview of the Cordial codebase architecture, repository layout, and references to child pages covering installation, workspace configuration, and subsystem internals.

Sources: `README.md:5-8`, `packaging/io.github.luohoa97.Cordial.metainfo.xml:23-26`

---

## High-Level Architecture

Cordial's architecture bridges the native Linux host environment with Roblox's Android binaries (`libroblox.so`) by combining a custom Bionic linker, an Android API emulation framework, a translation guest, a GTK4/libadwaita shell, and an isolated plugin host `[README.md:88-99, packaging/io.github.luohoa97.Cordial.metainfo.xml:23-33]`.

### System Architecture and Crate Topology

```mermaid
graph TD
    User["User Interface"] --> Shell["cordial_shell (crates/cordial-shell)"]
    Shell --> Runtime["cordial_runtime (crates/cordial-runtime)"]
    Runtime --> Linker["cordial_linker_sys (crates/cordial-linker-sys)"]
    Runtime --> Guest["cordial_guest (crates/cordial-guest)"]
    Shell --> Plugins["cordial_plugins (crates/cordial-plugins)"]
    Plugins --> Reconcile["cordial_plugins::reconcile (crates/cordial-plugins/src/reconcile.rs)"]
```
Sources: `Cargo.toml:1-11`, `crates/cordial-plugins/src/reconcile.rs:1-13`

### Execution and Linker Data Flow

```mermaid
graph LR
    APK["Roblox APK / Store"] -->|mmap & relocate| LinkerSys["cordial_linker_sys::bootstrap"]
    LinkerSys -->|libroblox.so| RuntimeCore["cordial_runtime::android"]
    RuntimeCore -->|JNI Calls| JNI[libjnivm]
    RuntimeCore -->|Graphics WSI| HostWindow["cordial_runtime::android::window"]
```
Sources: `README.md:88-97`, `Cargo.toml:3-6`

Sources: `README.md:88-99`, `Cargo.toml:1-11`, `packaging/io.github.luohoa97.Cordial.metainfo.xml:23-33`, `crates/cordial-plugins/src/reconcile.rs:1-13`

---

## Repository and Workspace Layout

The project is organized as a Cargo workspace containing core library crates, runtime systems, and peripheral tooling `[Cargo.toml:1-11]`. The workspace enforces strict safety boundaries and lint policies across its members `[Cargo.toml:19-45]`.

For detailed workspace organization, contributor guidelines, lint policies, and `justfile` tasks, see [Workspace Layout and Contributor Guide](#1.2).

Sources: `Cargo.toml:1-45`

---

## Child Pages

For detailed information on specific subsystems and getting started, refer to the following child pages:

- [Installation and Getting Started](#1.1) — Install channels (Flatpak, AppImage, deb/rpm/AUR, Nix), first-run build import, CLI flags, and profiles directory layout (`[docs/install.md:1-67]`).
- [Workspace Layout and Contributor Guide](#1.2) — Cargo workspace members, lint/unsafe policies, `justfile` tasks, and contribution conventions (`[Cargo.toml:1-45]`).

Sources: `docs/install.md:1-67`, `Cargo.toml:1-45`

---

# Page: Installation and Getting Started

# Installation and Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/adr/ADR-032-appimage-build-base-moves-to-ubuntu-24-04.md](docs/adr/ADR-032-appimage-build-base-moves-to-ubuntu-24-04.md)
- [docs/install.md](docs/install.md)
- [packaging/appimage/AppRun](packaging/appimage/AppRun)
- [packaging/apt/build-repo.sh](packaging/apt/build-repo.sh)
- [packaging/aur/cordial-git/cordial-git.install](packaging/aur/cordial-git/cordial-git.install)
- [packaging/aur/cordial/cordial.install](packaging/aur/cordial/cordial.install)
- [packaging/deb/control.in](packaging/deb/control.in)
- [packaging/deb/postinst](packaging/deb/postinst)
- [packaging/nix/README.txt](packaging/nix/README.txt)
- [packaging/nix/package.nix](packaging/nix/package.nix)

</details>



## Purpose and Scope

This document details the installation channels, packaging variants, first-run build acquisition, signature verification pipeline, command-line interface flags, and profiles directory layout for Cordial. Cordial runs Roblox's official Android build natively on Linux without emulation, containers, or virtual machines [README.md:5-8]. 

Sources: [README.md:5-8](), [docs/install.md:1-12]()

---

## Installation Channels and Packaging Architecture

Cordial supports multiple distribution channels. Because of library version requirements and sandbox constraints, **Flatpak** is the recommended installation method as it bundles and targets a fixed GNOME runtime [README.md:119-139], [docs/install.md:6-9].

### Flatpak
The Flatpak package runs within the GNOME 50 runtime sandbox, encapsulating GTK4, libadwaita, WebKitGTK, Vulkan loaders, and audio libraries [README.md:119-122], [docs/install.md:6-9]. 
- **Stable channel:** `flatpak install cordial io.github.luohoa97.Cordial` [README.md:126]
- **Master channel:** `flatpak install cordial io.github.luohoa97.Cordial//master` [README.md:138]

### AppImage
The AppImage package bundles its dependencies and unpacks via FUSE or `--appimage-extract-and-run` [docs/install.md:115-129]. Per [ADR-032](docs/adr/ADR-032-appimage-build-base-moves-to-ubuntu-24-04.md), the AppImage build base uses Ubuntu 24.04 to match glibc floors, and `packaging/appimage/AppRun` handles environment overrides and namespace bindings for WebKitGTK helper processes [packaging/appimage/AppRun:1-115], [docs/adr/ADR-032-appimage-build-base-moves-to-ubuntu-24-04.md:1-85].

### Debian / Ubuntu (`.deb`)
The `.deb` package installs system-wide via `dpkg`/`apt` [docs/install.md:143-148]. Package dependencies (such as GTK4, libadwaita, libwebkitgtk-6.0-4, Vulkan, Wayland, PipeWire) are declared in `packaging/deb/control.in` [packaging/deb/control.in:39-43], and post-installation instructions are handled by `packaging/deb/postinst` [packaging/deb/postinst:1-32].

### Arch Linux (`AUR`)
Packages are available on the Arch User Repository (`cordial`, `cordial-git`, `cordial-bin`), accompanied by post-install notes (`packaging/aur/cordial/cordial.install` and `packaging/aur/cordial-git/cordial-git.install`) warning users that Cordial ships no Roblox binaries [packaging/aur/cordial/cordial.install:1-29], [packaging/aur/cordial-git/cordial-git.install:1-28].

### Nix / Nixpkgs
A draft Nix expression is provided at `packaging/nix/package.nix` [packaging/nix/package.nix:1-162], utilizing `clangStdenv` because AOSP bionic requires Clang [packaging/nix/package.nix:32-34], [packaging/nix/README.txt:25-28].

Title: Packaging and Installation Channel Flow
```mermaid
graph TD
    FlatpakRemote["FlatpakRemote"] -->|io.github.luohoa97.Cordial| FlatpakRuntime["FlatpakRuntime"]
    AppImageLauncher["AppImageLauncher"] -->|AppRun| MountNamespace["MountNamespace"]
    DebPackage["DebPackage"] -->|postinst| AptRepo["AptRepo"]
    NixPackage["NixPackage"] -->|package.nix| NixStore["NixStore"]
```
Sources: [README.md:119-153](), [docs/install.md:74-149](), [packaging/appimage/AppRun:1-25](), [packaging/deb/control.in:10-43](), [packaging/nix/package.nix:34-112]()

---

## Roblox Build Acquisition, Verification, and Store Layout

Cordial ships **no** Roblox code, APKs, or assets [docs/install.md:21-22]. 

### First-Run and Import Workflows
1. **First-Run Download:** Pressing **Download Roblox** fetches the newest build from a third-party mirror, verifies that it is signed by Roblox's official signing certificate, and saves it into the local store [docs/install.md:26-29].
2. **Sober Import:** If Sober is installed, the first-run screen and **Settings → Roblox** offer an **Import from Sober** option, which copies Sober's unpacked build into Cordial's store after signature validation [docs/install.md:34-39].
3. **Manual APK Import:** Users can import a local APK or split APKs (`base.apk`, `split_config.x86_64.apk`) via **Settings → Roblox → Import from a file** [docs/install.md:40-45].

### Store Directory Layout
Builds are managed inside a content-hashed keyed store located at `~/.local/share/cordial/builds/` (or `~/.var/app/io.github.luohoa97.Cordial/data/cordial/builds/` inside the Flatpak sandbox) [docs/install.md:28-29]. Each profile can execute either the newest build (**Latest**) or a specifically pinned version [docs/install.md:54-55].

Title: Roblox Build Import and Store Data Flow
```mermaid
graph TD
    FirstRunScreen["FirstRunScreen"] -->|DownloadRoblox| APKPureMirror["APKPureMirror"]
    SettingsRoblox["SettingsRoblox"] -->|ImportFromSober| SoberStore["SoberStore"]
    SettingsRoblox -->|ImportFromFile| LocalAPK["LocalAPK"]
    LocalAPK -->|SignatureVerification| RobloxBuildStore["RobloxBuildStore"]
    APKPureMirror -->|SignatureVerification| RobloxBuildStore
    SoberStore -->|SignatureVerification| RobloxBuildStore
    RobloxBuildStore -->|LatestOrPinned| ProfileInstance["ProfileInstance"]
```
Sources: [README.md:112-117](), [docs/install.md:24-63]()

---

## Runtime Configuration, CLI Flags, and Profiles Directory Layout

### Environment and CLI Flags
- `CORDIAL_APK=/path/to/base.apk`: Runs a single specified APK directly for a single launch without filing it into the persistent store [docs/install.md:46-47].
- `CORDIAL_APPIMAGE_NO_WRAP=1`: Disables AppImage mount namespace wrapping for diagnostics [packaging/appimage/AppRun:108-111].

### Profiles Directory Layout
User instances, configuration files, and profile-specific network egress settings reside under the profile directory root (`~/.local/share/cordial/` on standard installations). 

Sources: [docs/install.md:28-29](), [packaging/appimage/AppRun:100-112]()

---

# Page: Workspace Layout and Contributor Guide

# Workspace Layout and Contributor Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [docs/HANDOVER.md](docs/HANDOVER.md)
- [docs/README.md](docs/README.md)
- [docs/adr/ADR-011-wayland-and-libadwaita.md](docs/adr/ADR-011-wayland-and-libadwaita.md)
- [docs/adr/ADR-024-x11-is-supported-again.md](docs/adr/ADR-024-x11-is-supported-again.md)
- [docs/adr/ADR-050-other-runtimes-are-launched-not-built.md](docs/adr/ADR-050-other-runtimes-are-launched-not-built.md)
- [docs/adr/ADR-062-the-x11-editor-is-an-override-redirect-window.md](docs/adr/ADR-062-the-x11-editor-is-an-override-redirect-window.md)
- [docs/releases/v0.14.0.md](docs/releases/v0.14.0.md)
- [docs/releases/v0.31.0.md](docs/releases/v0.31.0.md)
- [docs/releases/v0.32.0.md](docs/releases/v0.32.0.md)
- [docs/releases/v0.33.0.md](docs/releases/v0.33.0.md)
- [docs/releases/v0.34.0.md](docs/releases/v0.34.0.md)
- [flake.nix](flake.nix)
- [justfile](justfile)
- [packaging/aur/cordial/.SRCINFO](packaging/aur/cordial/.SRCINFO)
- [packaging/aur/cordial/PKGBUILD](packaging/aur/cordial/PKGBUILD)
- [packaging/deb/copyright](packaging/deb/copyright)
- [packaging/flatpak-stable.sh](packaging/flatpak-stable.sh)
- [packaging/io.github.luohoa97.Cordial.metainfo.xml](packaging/io.github.luohoa97.Cordial.metainfo.xml)

</details>



## Purpose and Scope
This page documents the structural layout of the Cordial codebase at https://github.com/luohoa97/cordial, covering Cargo workspace members, the workspace lint and unsafe policy, `justfile` build and maintenance automation, contributor conventions in `CONTRIBUTING.md` and `AGENTS.md`, and the organization of `docs/` alongside the Architecture Decision Record (ADR) process.

---

## 1. Cargo Workspace Members and Crate Architecture

Cordial is organized as a Cargo workspace with 7 member crates defined in `Cargo.toml` [Cargo.toml:1-11](). Each crate has a specialized domain separating ABI loading, runtime emulation, guest execution, GUI shell logic, plugins, updates, and inter-process protocols.

```mermaid
graph TD
    Title["Workspace Crate Architecture"]
    Workspace["Cargo.toml Workspace Root"] --> Shell["crates/cordial-shell"]
    Workspace --> Runtime["crates/cordial-runtime"]
    Workspace --> Linker["crates/cordial-linker-sys"]
    Workspace --> Guest["crates/cordial-guest"]
    Workspace --> Plugins["crates/cordial-plugins"]
    Workspace --> Update["crates/cordial-update"]
    Workspace --> Protocol["crates/cordial-protocol"]
    Shell --> Protocol
    Runtime --> Linker
    Runtime --> Guest
    Plugins --> Protocol
    Update --> Protocol
```
*Sources: [Cargo.toml:1-11]()*

The workspace members and their primary responsibilities include:
*   `crates/cordial-linker-sys`: Low-level AOSP bionic linker integration and symbol resolution bindings [Cargo.toml:4]().
*   `crates/cordial-guest`: Dynarmic JIT guest architecture translation and VR/ARM64 bridge [Cargo.toml:5]().
*   `crates/cordial-runtime`: Core emulation environment, hosting `libroblox.so`, JNI VM integration (`libjnivm`), and Android framework APIs [Cargo.toml:6]().
*   `crates/cordial-plugins`: Deno/TypeScript plugin host, sandbox manager, and event broker [Cargo.toml:7]().
*   `crates/cordial-shell`: GTK4/libadwaita launcher application, settings management, and instance orchestration [Cargo.toml:8]().
*   `crates/cordial-update`: Build fetching, verification against pinned Roblox certificates, and self-update logic [Cargo.toml:9]().
*   `crates/cordial-protocol`: IPC messages, codec definitions, and manifest formats shared between components under an `MIT OR Apache-2.0` license [Cargo.toml:10](), [CONTRIBUTING.md:124-129]().

Sources: [Cargo.toml:1-11](), [CONTRIBUTING.md:124-129]()

---

## 2. Lint, Unsafe Policy, and Auditing

To maintain memory safety boundaries across the bionic/glibc and FFI boundaries, Cordial enforces strict workspace-level lints and unsafe block auditing via `Cargo.toml` [Cargo.toml:19-46]().

Workspace lints enforce the following configuration:
*   `unsafe_code = "deny"`: Prohibits `unsafe` code blocks across workspace members by default, except where explicitly overridden at the crate root with documented justification (such as in `cordial-runtime` and `cordial-linker-sys`) [Cargo.toml:19-25]().
*   `unsafe_op_in_unsafe_fn = "deny"`: Requires explicit `unsafe {}` blocks inside `unsafe fn` bodies [Cargo.toml:33]().
*   `undocumented_unsafe_blocks = "warn"`: Enforces that every `unsafe` block must be accompanied by a `SAFETY:` comment [Cargo.toml:35-45]().
*   Profile configurations for release builds enable debug symbols (`debug = true`) because the runtime requires symbol inspection for diagnostics and debugging [Cargo.toml:47-48]().

Sources: [Cargo.toml:19-48]()

---

## 3. Task Automation via `justfile`

Common development, cleaning, and build workflows are automated through `justfile` [justfile:1-126](). 

Key build targets and housekeeping tasks include:
*   `just clean [what]`: Reclaims disk space by pruning target directories (`target-distrobox`, `target-toolbox`, `target-nix`, `target-jnitrace`, `.flatpak-builder`) while carefully preserving user profiles (`~/.local/share/cordial/profiles/*`) and known-good engine caches (`~/.cache/cordial-known-good/*`) [justfile:11-44]().
*   `just build [host|toolbox|distrobox|nix]`: Compiles the workspace using Clang (required for AOSP bionic C11 atomic headers) with target-isolated directories (`CARGO_TARGET_DIR`) to prevent cache collisions and header mismatches [justfile:45-126]().

```mermaid
graph TD
    Title["justfile Development Task Flow"]
    JustStart["justfile"] --> CleanTarget["just clean: prunes target-* directories"]
    JustStart --> BuildHost["just build host: cargo build --release"]
    JustStart --> BuildToolbox["just build toolbox: distrobox container build"]
    CleanTarget --> KeepProfiles["Preserves ~/.local/share/cordial/profiles"]
    CleanTarget --> KeepCache["Preserves ~/.cache/cordial-known-good"]
```
*Sources: [justfile:11-126]()*

Sources: [justfile:1-126]()

---

## 4. Contributor Conventions and AI Agent Rules

Contributing to Cordial requires adherence to strict empirical verification standards defined in `CONTRIBUTING.md` [CONTRIBUTING.md:1-142]() and `AGENTS.md` [AGENTS.md:1-132](). 

Core conventions include:
*   **Verify by Running**: Never state an unobserved result. Claims must be tested against live execution or explicitly labeled as `INFERRED` [CONTRIBUTING.md:24-30]().
*   **Trace Lookup First**: Grep `docs/traces/` (logcat captures from real Android APK runs) before attempting to disassemble or reverse-engineer binary behavior [AGENTS.md:78-83]().
*   **MCP Integration**: Use `tools/cordial-mcp.py` (`just mcp`) to drive, inspect, and debug the client via endpoints like `cordial_screenshot`, `cordial_info`, `cordial_loopers`, and `cordial_textbox` rather than writing ad-hoc verification scripts [AGENTS.md:12-76]().
*   **Sober Issue Corpus Check**: Search `tools/sober-corpus/data/raw.jsonl` for historical issue context before investigating user-facing bugs [AGENTS.md:89-96]().

Sources: [CONTRIBUTING.md:1-142](), [AGENTS.md:1-132]()

---

## 5. Documentation Organisation and ADR Process

Project documentation and design decisions are centralized in the `docs/` directory [docs/README.md:1-73]().

*   `docs/README.md`: Serves as the index for user guides, technical specifications, and working notes [docs/README.md:1-6]().
*   `docs/adr/`: Contains Architecture Decision Records (e.g., [ADR-011](docs/adr/ADR-011-wayland-and-libadwaita.md)) documenting major architectural commitments, rejections, and supersessions [docs/README.md:32-36]().
*   Working records such as `docs/NEXT.md` and `docs/HANDOVER.md` capture ongoing investigation blockers, disproved theories, and handovers for incoming maintainers [docs/HANDOVER.md:1-50]().

Sources: [docs/README.md:1-73](), [docs/adr/ADR-011-wayland-and-libadwaita.md:1-10](), [docs/HANDOVER.md:1-50]()

---

# Page: Runtime Core (cordial-runtime)

# Runtime Core (cordial-runtime)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-linker-sys/src/lib.rs](crates/cordial-linker-sys/src/lib.rs)
- [crates/cordial-runtime/Cargo.toml](crates/cordial-runtime/Cargo.toml)
- [crates/cordial-runtime/src/android/capture.rs](crates/cordial-runtime/src/android/capture.rs)
- [crates/cordial-runtime/src/bin/load.rs](crates/cordial-runtime/src/bin/load.rs)
- [crates/cordial-runtime/src/client_settings.rs](crates/cordial-runtime/src/client_settings.rs)
- [crates/cordial-runtime/src/lib.rs](crates/cordial-runtime/src/lib.rs)
- [crates/cordial-shell/Cargo.toml](crates/cordial-shell/Cargo.toml)
- [crates/cordial-shell/examples/frame_scope_probe.rs](crates/cordial-shell/examples/frame_scope_probe.rs)
- [native/android_classes.cpp](native/android_classes.cpp)
- [native/game_activity.cpp](native/game_activity.cpp)
- [native/init_params.cpp](native/init_params.cpp)

</details>



The `cordial-runtime` crate and its associated native modules form the core execution environment for hosting Roblox's official Android build (`libroblox.so`) natively on Linux [crates/cordial-runtime/src/lib.rs:1-10](). This layer handles loading the 116 MB ELF binary through a vendored AOSP bionic linker [crates/cordial-linker-sys/src/lib.rs:1-7](), instantiating a JNI virtual machine via `libjnivm` [native/android_classes.cpp:1-13](), and emulating required Android NDK and framework surfaces [native/game_activity.cpp:1-18]().

### Diagram: Runtime Architecture (Natural Language to Code Entity Space)

```mermaid
graph TD
    subgraph "Host Binaries & Loaders"
        CL[cordial-load] -->|boots| LR[cordial-runtime]
        LR -->|invokes FFI| LS[cordial-linker-sys]
    end

    subgraph "Linker and Bionic Core"
        LS -->|wraps| SH[native/shim.cpp]
        SH -->|loads| SO[libroblox.so]
    end

    subgraph "Emulation & Framework"
        LR -->|integrates| JV[libjnivm]
        JV -->|mirrors classes| AC[native/android_classes.cpp]
        JV -->|drives init| IP[native/init_params.cpp]
        JV -->|drives AGDK| GA[native/game_activity.cpp]
    end

    subgraph "Guest Translation (Optional)"
        LR -->|VR feature| CG[cordial-guest / dynarmic]
    end
```
Sources: `crates/cordial-runtime/src/bin/load.rs:1-20()`, `crates/cordial-linker-sys/src/lib.rs:1-25()`, `native/init_params.cpp:1-15()`, `native/game_activity.cpp:1-18()`

---

## 2.1 Loader and Bionic Linker

The bootstrap path begins with the `cordial-load` binary (`src/bin/load.rs`), which validates environment options, parses configuration, and initiates the dynamic loading process [crates/cordial-runtime/src/bin/load.rs:1-50](). Symbol resolution relies on `cordial-linker-sys`, an FFI wrapper communicating directly with the AOSP bionic linker through `native/shim.cpp` [crates/cordial-linker-sys/src/lib.rs:1-15](). 

Rather than relying on host system libraries, the bionic linker resolves dependencies (`libc.so`, `libandroid.so`, `libEGL.so`, etc.) against virtual symbol tables registered at runtime [crates/cordial-linker-sys/src/lib.rs:139-144](). This subsystem manages TLS layouts, ELF relocations, and execution of static constructors within `libroblox.so`.

For details, see [Loader and Bionic Linker](#2.1).

Sources: `crates/cordial-runtime/src/bin/load.rs:1-50()`, `crates/cordial-linker-sys/src/lib.rs:1-144()`

---

## 2.2 JNI VM and Android Framework Emulation

Roblox's native engine expects a fully functional Java environment to query platform properties, manage activity lifecycles, and handle user inputs [native/android_classes.cpp:1-12](). Cordial embeds `libjnivm` to fulfill these requests by registering Java class mirrors and native method bindings [native/android_classes.cpp:1-15]().

Key components include `DeviceStaticParams`, `NativeGLJavaInterface`, `ClassLoader`, and `GameActivity` state management [native/init_params.cpp:1-25](), [native/game_activity.cpp:98-154](). These classes intercept JNI calls from `libroblox.so`, feeding mock or host-derived parameters to satisfy engine startup requirements.

For details, see [JNI VM and Android Framework Emulation](#2.2).

Sources: `native/init_params.cpp:1-25()`, `native/android_classes.cpp:1-15()`, `native/game_activity.cpp:98-154()`

---

## 2.3 Android NDK Compatibility Layer

To bridge platform-specific APIs invoked by `libroblox.so`, `cordial-runtime` provides implementations of core Android NDK surfaces [crates/cordial-runtime/Cargo.toml:37-104](). This includes event loop processing via `ALooper` and `epoll`, asset loading extracted directly from the APK container (`zip`), and display configuration tracking [native/game_activity.cpp:128-150]().

Additionally, memory allocation is optimized via `mimalloc` integration, satisfying engine expectations for custom allocators (`[DFLog::Mimalloc] Mimalloc integration detected`) [crates/cordial-runtime/Cargo.toml:96-103]().

For details, see [Android NDK Compatibility Layer](#2.3).

Sources: `crates/cordial-runtime/Cargo.toml:37-104()`, `native/game_activity.cpp:128-150()`

---

## 2.4 Guest Architecture Translation (ARM64 / VR)

When targeting ARM64-only builds (such as the Meta Quest VR build) on x86-64 hosts, standard execution is impossible without instruction translation [crates/cordial-runtime/Cargo.toml:22-36](). The `vr` feature gates the inclusion of `cordial-guest`, which leverages the `dynarmic` JIT compiler to run guest ARM64 binaries [crates/cordial-runtime/src/lib.rs:47-69]().

This sub-system provides specialized bridges (`guest_libc`, `guest_sys`, `guest_jni`, `guest_vk`, `guest_xr`) to translate guest system calls and graphics API requests into host-compatible actions [crates/cordial-runtime/src/lib.rs:52-68]().

For details, see [Guest Architecture Translation (ARM64 / VR)](#2.4).

Sources: `crates/cordial-runtime/src/lib.rs:47-69()`, `crates/cordial-runtime/Cargo.toml:22-36()`

### Diagram: Runtime Initialization and Execution Flow

```mermaid
sequenceDiagram
    participant CL as cordial-load
    participant LS as cordial-linker-sys
    participant B as Bionic Linker
    participant JV as libjnivm
    participant E as libroblox.so

    CL->>LS: cordial_linker_init()
    LS->>B: Initialize solist & libdl
    CL->>LS: Register virtual libraries (libc, libandroid)
    CL->>LS: cordial_linker_load_library("libroblox.so")
    B->>E: Map ELF segments & resolve relocations
    CL->>JV: Initialize JavaVM & Register Class Mirrors
    CL->>E: JNI_OnLoad() / initializeNativeCode()
    E->>JV: Query DeviceStaticParams & AssetManager
    JV-->>E: Return emulated Android context
    E->>E: Run game loop / rendering
```
Sources: `crates/cordial-linker-sys/src/lib.rs:135-144()`, `native/game_activity.cpp:1-15()`

---

# Page: Loader and Bionic Linker

# Loader and Bionic Linker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-linker-sys/src/lib.rs](crates/cordial-linker-sys/src/lib.rs)
- [crates/cordial-runtime/src/android/asset.rs](crates/cordial-runtime/src/android/asset.rs)
- [crates/cordial-runtime/src/bin/load.rs](crates/cordial-runtime/src/bin/load.rs)
- [crates/cordial-runtime/src/bionic/mod.rs](crates/cordial-runtime/src/bionic/mod.rs)
- [crates/cordial-runtime/src/bionic/pthread.rs](crates/cordial-runtime/src/bionic/pthread.rs)
- [crates/cordial-runtime/src/bionic/signal.rs](crates/cordial-runtime/src/bionic/signal.rs)
- [crates/cordial-runtime/src/bionic/trace.rs](crates/cordial-runtime/src/bionic/trace.rs)
- [crates/cordial-runtime/src/ffi_util.rs](crates/cordial-runtime/src/ffi_util.rs)
- [crates/cordial-runtime/src/mimalloc_lib.rs](crates/cordial-runtime/src/mimalloc_lib.rs)
- [crates/cordial-runtime/src/secrets.rs](crates/cordial-runtime/src/secrets.rs)
- [crates/cordial-runtime/src/stubs.rs](crates/cordial-runtime/src/stubs.rs)
- [crates/cordial-runtime/src/symtab.rs](crates/cordial-runtime/src/symtab.rs)
- [crates/cordial-runtime/src/unimplemented.rs](crates/cordial-runtime/src/unimplemented.rs)
- [crates/cordial-runtime/tests/apk_read_cost.rs](crates/cordial-runtime/tests/apk_read_cost.rs)
- [docs/adr/ADR-040-the-engine-already-runs-mimalloc.md](docs/adr/ADR-040-the-engine-already-runs-mimalloc.md)
- [native/android_classes.cpp](native/android_classes.cpp)
- [native/foreign_alloc.cpp](native/foreign_alloc.cpp)
- [native/foreign_alloc_test.cpp](native/foreign_alloc_test.cpp)
- [native/game_activity.cpp](native/game_activity.cpp)
- [native/init_params.cpp](native/init_params.cpp)
- [native/jnivm_logger/log.cpp](native/jnivm_logger/log.cpp)
- [native/jnivm_logger/log.h](native/jnivm_logger/log.h)
- [native/shim.cpp](native/shim.cpp)
- [native/system_paths.cpp](native/system_paths.cpp)
- [native/thread_trace.cpp](native/thread_trace.cpp)
- [patches/0001-map-engine-text-read-only.patch](patches/0001-map-engine-text-read-only.patch)
- [patches/0002-trace-guest-dlopen-dlsym.patch](patches/0002-trace-guest-dlopen-dlsym.patch)
- [patches/0005-parse-relr-dynamic-tags.patch](patches/0005-parse-relr-dynamic-tags.patch)
- [patches/0006-link-guest-arch-objects.patch](patches/0006-link-guest-arch-objects.patch)
- [patches/README.md](patches/README.md)
- [patches/apply.rs](patches/apply.rs)

</details>



## Purpose and Scope

This page covers the core runtime bootstrap and symbol resolution architecture of Cordial. Specifically, it details how `cordial-load` initialises the environment, how `cordial-linker-sys` and `native/shim.cpp` wrap the vendored AOSP bionic linker (`mcpelauncher-linker`), how ELF symbols are resolved and categorized across host, bionic, and stub implementations, and how structural size/ABI mismatches between bionic and glibc are bridged via bionic shims (`pthread`, `signal`, `trace`).

Sources: 
- `crates/cordial-runtime/src/bin/load.rs:1-125`
- `crates/cordial-linker-sys/src/lib.rs:1-137`
- `crates/cordial-runtime/src/bionic/mod.rs:1-25`

---

## 1. Bootstrap and `cordial-load` Execution Flow

The `cordial-load` binary serves as the standalone test runner and bootstrap engine for `libroblox.so`. It proves that the loader, symbol relocations, and thread-local storage (TLS) layouts operate correctly against the native Android shared object without running the full user interface shell.

### Command-Line Options and Environment Variables

`cordial-load` parses CLI options via an options struct [crates/cordial-runtime/src/bin/load.rs:26-50]() to configure directories, assets, profile locks, tracing flags, and execution modes:
- `--lib-dir <dir>`: Specifies the directory containing APK library objects (`lib/<abi>/`) [crates/cordial-runtime/src/bin/load.rs:55-55]().
- `--library <name>`: Selects the target object to load, defaulting to `libroblox.so` [crates/cordial-runtime/src/bin/load.rs:56-56]().
- `--apk <path>`: Serves assets from the provided APK path; without it, asset manager initialisation fails [crates/cordial-runtime/src/bin/load.rs:57-57]().
- `--jni-onload`: Stands up a mock JavaVM instance and invokes `JNI_OnLoad` [crates/cordial-runtime/src/bin/load.rs:81-81]().
- `--guest-arm64`: Links an ARM64 build (such as the Quest build) for execution via the `dynarmic` translator rather than native x86-64 [crates/cordial-runtime/src/bin/load.rs:101-105]().

Environment variables control runtime behavior, including tracing verbosity and stub abortion flags:
- `CORDIAL_STUB_ABORT=1`: Aborts execution immediately upon hitting any unimplemented stub [crates/cordial-runtime/src/bin/load.rs:112-112]().
- `CORDIAL_STUB_QUIET=1`: Suppresses terminal logging of stub invocations [crates/cordial-runtime/src/bin/load.rs:113-113]().
- `CORDIAL_TRACE=1`: Enables tracing for libc calls (warning: modifies variadic handling) [crates/cordial-runtime/src/bin/load.rs:114-116]().
- `CORDIAL_ANDROID_TRACE=1`: Enables safe tracing for Android framework API calls [crates/cordial-runtime/src/bin/load.rs:117-117]().

Sources:
- `crates/cordial-runtime/src/bin/load.rs:26-125`

---

## 2. FFI Boundary and the Vendored Linker

Cordial interfaces with the bionic linker through `cordial-linker-sys` in Rust, which calls into an `extern "C"` translation layer (`native/shim.cpp`) over the C++ `mcpelauncher-linker` library [crates/cordial-linker-sys/src/lib.rs:1-12](), [native/shim.cpp:1-7]().

### Linker Initialisation and Library Loading

The initialisation sequence begins with `cordial_linker_init()`, which sets up the linker's shared object list (`solist`) and registers its built-in `libdl.so` [crates/cordial-linker-sys/src/lib.rs:133-137](), [native/shim.cpp:18-20](). Virtual libraries (such as `libc.so`, `libandroid.so`, and `libEGL.so`) are registered using `cordial_linker_load_library`, mapping sonames to parallel arrays of symbol names and function pointers [crates/cordial-linker-sys/src/lib.rs:35-41](), [native/shim.cpp:23-31]().

```mermaid
title "Linker Bootstrap and Symbol Resolution Flow"
graph TD
    subgraph "Rust Code Space"
        CL["load::main"] -->|Calls| CIS["cordial_linker_sys::init"]
        CIS -->|Calls FFI| FFI_INIT["ffi::cordial_linker_init"]
        CL -->|Registers Virtual Libs| REG["cordial_linker_sys::register"]
        REG -->|Calls FFI| FFI_LOAD["ffi::cordial_linker_load_library"]
    end

    subgraph "C++ Shim Space"
        FFI_INIT -->|Invokes| C_INIT["linker::init"]
        FFI_LOAD -->|Builds unordered_map| C_MAP["symbols.emplace"]
        C_MAP -->|Invokes| C_LOAD["linker::load_library"]
    end

    subgraph "Bionic Linker & Guest ELF"
        C_LOAD -->|Maps & Relocates| ELF["libroblox.so"]
        ELF -->|DT_NEEDED Lookup| VIRT["Registered Virtual Libs"]
    end
```

Sources:
- `crates/cordial-linker-sys/src/lib.rs:31-70`
- `crates/cordial-linker-sys/src/lib.rs:133-149`
- `native/shim.cpp:16-31`

### Linker Patches

Cordial maintains local patches applied during build configuration to support advanced features:
- **Constructor Deferral (`patches/0003`, `patches/0004`)**: Exposes weak symbols `mcpelauncher_defer_next_ctors`, `mcpelauncher_run_deferred_ctors`, and `mcpelauncher_set_realpath` to manage `libroblox.so` static initialisers [native/shim.cpp:80-113]().
- **Guest Architecture Support (`patches/0006`)**: Exposes `mcpelauncher_set_guest_machine`, `mcpelauncher_mark_guest`, and `mcpelauncher_guest_ctors` to hook ARM64 binaries into the `dynarmic` JIT translator [crates/cordial-linker-sys/src/lib.rs:52-60](), [native/shim.cpp:115-149]().

Sources:
- `crates/cordial-linker-sys/src/lib.rs:44-69`
- `native/shim.cpp:60-149`

---

## 3. Symbol Resolution and Classification

`cordial-runtime` inspects the ELF symbol tables to classify every import required by `libroblox.so` into three distinct sources (`Source::Cordial`, `Source::Host`, or `Source::Stub`) [crates/cordial-runtime/src/symtab.rs:100-117]().

### Symbol Sources

1. **Cordial (`Source::Cordial`)**: Symbols implemented directly within Cordial's bionic shims (e.g., custom threading, signal handling, and specific libc wrappers) [crates/cordial-runtime/src/symtab.rs:101-103]().
2. **Host (`Source::Host`)**: Compatible host libraries used directly (such as standard `libm`, `libz`, and Khronos-specified GLES2/EGL APIs via Mesa) [crates/cordial-runtime/src/symtab.rs:104-105]().
3. **Stub (`Source::Stub`)**: Unimplemented symbols that fall back to generated stubs which record hits and return zero [crates/cordial-runtime/src/symtab.rs:106-107](), [crates/cordial-runtime/src/stubs.rs:1-12]().

```mermaid
title "Symbol Classification and Resolution Routing"
graph TD
    ELF["libroblox.so Imports"] --> PARSE["symtab::SymbolTable::build"]
    PARSE --> CHECK{"Prefix or Name Match?"}
    
    CHECK -->|Android API / Bionic Shim| CORDIAL["Source::Cordial\n(bionic/mod.rs)"]
    CHECK -->|Host Compatible\n(libm, libz, Mesa EGL/GLES)| HOST["Source::Host\n(Host System Library)"]
    CHECK -->|Unmapped Symbol| STUB["Source::Stub\n(stubs.rs / generated_stubs.rs)"]

    CORDIAL --> REG["Register with Linker"]
    HOST --> REG
    STUB --> REG
    REG --> RUN["Link-time Resolution"]
```

Sources:
- `crates/cordial-runtime/src/symtab.rs:1-120`
- `crates/cordial-runtime/src/stubs.rs:1-12`

### Stub Hit Tracking and Safety

Generated stubs register their invocation through `stubs::hit(index)`, tracking call counts in first-hit order via a thread-safe structure [crates/cordial-runtime/src/stubs.rs:31-45](). If `CORDIAL_STUB_ABORT=1` is set, the runtime immediately aborts upon the first stub invocation to aid in isolation [crates/cordial-runtime/src/stubs.rs:23-25](), [crates/cordial-runtime/src/stubs.rs:61-66]().

Sources:
- `crates/cordial-runtime/src/stubs.rs:14-71`

---

## 4. Bionic Shims and ABI Translation

Because bionic and glibc disagree fundamentally on structure layouts, field orders, and sizing (e.g., `struct stat`, `pthread_mutex_t`, `DIR`, `FILE`, and `sigset_t`), cordial-runtime intercepts specific libc calls rather than passing them directly to the host [crates/cordial-runtime/src/symtab.rs:10-13]().

### Pthread Size-Mismatch Management

A prime example of ABI translation occurs in `crates/cordial-runtime/src/bionic/pthread.rs`. Bionic defines `pthread_mutex_t` and `pthread_attr_t` as 40 and 56 bytes respectively across architectures, whereas glibc on aarch64 allocates 48 and 64 bytes [crates/cordial-runtime/src/bionic/pthread.rs:24-28](). Passing these structures directly would result in heap corruption and out-of-bounds writes [crates/cordial-runtime/src/bionic/pthread.rs:49-57]().

```mermaid
title "Pthread Mutex Translation Bridge (AArch64)"
graph TD
    subgraph "Guest Engine Space (Bionic)"
        ENGINE["libroblox.so\n40-byte pthread_mutex_t"] -->|Passes Raw Pointer| CALL["pthread_mutex_lock"]
    end

    subgraph "Cordial Bionic Shim Space"
        CALL --> WRAP["bionic::pthread::BionicMutex"]
        WRAP -->|Overlay Borrow| OVR["ffi_util::overlay_ref"]
        OVR -->|Maps to Heap Object| HEAP["Heap-allocated glibc pthread_mutex_t\n(48 bytes)"]
    end

    subgraph "Host glibc Space"
        HEAP --> HOST_LOCK["Real host pthread_mutex_lock"]
    end
```

Sources:
- `crates/cordial-runtime/src/bionic/pthread.rs:1-78`
- `crates/cordial-runtime/src/ffi_util.rs:126-133`

### Safe FFI Marshalling Utilities

To maintain memory safety across the C/Rust boundary, `crates/cordial-runtime/src/ffi_util.rs` provides centralised marshalling helpers:
- `borrow_request`: Safely wraps raw request pointers into optional `&CStr` references [crates/cordial-runtime/src/ffi_util.rs:41-48]().
- `write_response`: Copies bytes into caller-provided response buffers with strict bounds checking [crates/cordial-runtime/src/ffi_util.rs:57-66]().
- `into_handle` / `handle_ref` / `drop_handle`: Manages opaque pointers (such as `AAsset*` handles) mapped to heap-allocated Rust structures [crates/cordial-runtime/src/ffi_util.rs:78-113]().
- `overlay_ref`: Borrows caller-allocated bionic primitive storage (e.g., `BionicCond`, `BionicSem`) safely without taking ownership [crates/cordial-runtime/src/ffi_util.rs:126-133]().

Sources:
- `crates/cordial-runtime/src/ffi_util.rs:1-138`

---

# Page: JNI VM and Android Framework Emulation

# JNI VM and Android Framework Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [crates/cordial-linker-sys/build.rs](crates/cordial-linker-sys/build.rs)
- [crates/cordial-runtime/examples/accessibility_probe.rs](crates/cordial-runtime/examples/accessibility_probe.rs)
- [crates/cordial-runtime/src/android/accessibility.rs](crates/cordial-runtime/src/android/accessibility.rs)
- [crates/cordial-runtime/src/deeplink.rs](crates/cordial-runtime/src/deeplink.rs)
- [crates/cordial-shell/src/network.rs](crates/cordial-shell/src/network.rs)
- [docs/adr/ADR-016-per-profile-network-egress.md](docs/adr/ADR-016-per-profile-network-egress.md)
- [docs/analysis/app-bridge.md](docs/analysis/app-bridge.md)
- [docs/analysis/deep-links.md](docs/analysis/deep-links.md)
- [docs/analysis/flag-init.md](docs/analysis/flag-init.md)
- [native/CMakeLists.txt](native/CMakeLists.txt)
- [native/accessibility.cpp](native/accessibility.cpp)
- [native/deeplink.cpp](native/deeplink.cpp)
- [native/jni_shim.cpp](native/jni_shim.cpp)
- [native/local_storage.cpp](native/local_storage.cpp)
- [native/platform_classes.cpp](native/platform_classes.cpp)
- [native/unanswered_classes.cpp](native/unanswered_classes.cpp)
- [tools/engine-text-diff.py](tools/engine-text-diff.py)
- [tools/sober-text-check.sh](tools/sober-text-check.sh)

</details>



## Purpose and Scope
This document details the architecture and implementation of Cordial's Java Native Interface (JNI) Virtual Machine integration and Android framework emulation layer (`cordial-runtime` and native shims). Because Cordial executes Roblox's official Android build natively on Linux without an Android OS, the framework layer bridges raw ELF execution of `libroblox.so` to host platform facilities by implementing a complete in-process JNI environment using `libjnivm`.

---

## 1. libjnivm Integration and VM Bootstrap

The native runtime initializes a local JNI environment using `libjnivm`. Instead of launching a full Dalvik or ART runtime, `native/jni_shim.cpp` instantiates `jnivm::VM` inside the host process when the engine calls `JNI_OnLoad` or initialization routines `[native/jni_shim.cpp:32-158]()`.

The VM bootstrap sequence:
1. `cordial_jni_create_vm()` allocates a unique `jnivm::VM` instance `[native/jni_shim.cpp:126-158]()`.
2. A custom termination handler `report_terminate()` is registered via `std::set_terminate()` to catch uncaught C++ exceptions escaping background worker threads spawned by `libroblox.so` `[native/jni_shim.cpp:56-77]()`.
3. Framework and application class mirrors (`android_classes`, Game Activity, and Init Params) are registered into the VM environment `[native/jni_shim.cpp:133-135]()`.
4. The invocation table (`JNIInvokeInterface`) is wrapped with `g_traced_iface` to optionally trace invocation methods (`AttachCurrentThread`, `GetEnv`, etc.) when `CORDIAL_JNI_TRACE` is active `[native/jni_shim.cpp:86-118, 140-148]()`.

```mermaid
graph TD
    subgraph "Natural Language Space: JNI Initialization"
        A["Engine Load"] --> B["Create VM"]
        B --> C["Register Classes"]
        C --> D["Intercept Invocation"]
    end
    subgraph "Code Entity Space"
        E["load.rs"] --> F["cordial_jni_create_vm()"]
        F --> G["std::make_unique<jnivm::VM>()"]
        G --> H["cordial_register_android_classes()"]
        H --> I["g_traced_iface setup"]
    end
    A -.-> E
    B -.-> F
    C -.-> H
    D -.-> I
```
*Sources: [native/jni_shim.cpp:32-158](), [crates/cordial-linker-sys/build.rs:36-57]()*

---

## 2. Registered Java Class Mirrors

Cordial implements mirror classes for essential Android framework components that `libroblox.so` queries over JNI during startup and runtime.

### Device Static Parameters and Flag Initialization
Roblox queries device information and initializes native flags through JNI class hooks. `nativeInitializeNativeFlags` processes configuration strings `[docs/analysis/flag-init.md:32-71]()`. The C++ side implements `NativeFlagsInitResult` and flag registration helpers to return valid initialization states to the engine.

### Local Storage and Secret Credential Management
Per-user key-value storage and secure storage interfaces are implemented in `native/local_storage.cpp`.
* The engine exposes `ILocalStorageHandlerCore` and `IPlatformLocalStorageHandler` `[native/local_storage.cpp:1-38]`.
* Methods like `getSecureValue` and `setSecureValue` interface with local encrypted key storage, guaranteeing that sensitive credentials or user identifiers are never printed to logs or traces `[native/local_storage.cpp:59-86]()`.

### Accessibility Layer
Android accessibility classes are mirrored to satisfy engine UI queries. The host accessibility bridge (`crates/cordial-runtime/src/android/accessibility.rs`) translates screen reader and touch exploration requests into host GTK/Wayland accessibility tree nodes or discards unsupported queries safely.

### Deep Link Integration
When a browser launches a protocol URL (such as `roblox://` or desktop equivalents), the shell invokes `cordial-run --join-url <url>` `[crates/cordial-runtime/src/deeplink.rs:1-6]()`.
* The engine does not query Java for `Intent` objects directly during a cold start; instead, deep links are delivered via the engine's message bus `[docs/analysis/deep-links.md:18-24]()`.
* `crates/cordial-runtime/src/deeplink.rs` formats and publishes the URL string onto `Linking.detectURL` `[crates/cordial-runtime/src/deeplink.rs:120-136]`, which triggers `Game.launch` inside the engine `[docs/analysis/deep-links.md:111-118]()`.

```mermaid
graph TD
    subgraph "Natural Language Space: Deeplink Dispatch"
        A["Browser Click"] --> B["Cordial CLI Join URL"]
        B --> C["Publish Message Bus"]
        C --> D["Engine Receives Launch Target"]
    end
    subgraph "Code Entity Space"
        E["shell/launch.rs"] --> F["cordial_run --join-url"]
        F --> G["deeplink::translate()"]
        G --> H["MessageBus::publishRaw()"]
        H --> I["Linking.detectURL"]
    end
    A -.-> E
    B -.-> F
    C -.-> H
    D -.-> I
```
*Sources: [crates/cordial-runtime/src/deeplink.rs:1-123](), [native/local_storage.cpp:1-87](), [docs/analysis/deep-links.md:18-118]()*, `crates/cordial-runtime/src/android/accessibility.rs`

---

## 3. Unresolved-Java Analysis and Stub Discipline

To prevent silent failures and invalid state propagation, Cordial adheres to strict rules regarding unobserved or unimplemented Java methods:
* **Never Make a Stub Lie**: If a method is not implemented or cannot return a verified real value, it returns `null` or reports failure rather than returning a fabricated success code that causes downstream segmentation faults `[native/unanswered_classes.cpp:19-37]()`.
* **Observed vs. Invented Surfaces**: Classes such as `android.app.ActivityThread` and `android.app.Application` are hooked because real traces demonstrate the engine's native code invoking `currentActivityThread().getApplication()` directly over JNI `[native/platform_classes.cpp:1-25]()`.
* **Network Utilities**: `NetworkUtils::getPublicIPv4Addresseses` queries local non-loopback network interfaces via `getifaddrs` to supply valid IP information matching Android API expectations `[native/unanswered_classes.cpp:84-145]()`.

| Class Path | Role / Method | Implementation Status |
| :--- | :--- | :--- |
| `com/roblox/client/flags/FlagJniInterface` | `nativeInitializeNativeFlags` | Fully implemented; parses initial flag arrays safely. |
| `com/roblox/engine/jni/util/NetworkUtils` | `getPublicIPv4Addresseses` | Implemented via host `getifaddrs` inspection. |
| `android/app/ActivityThread` | `currentActivityThread`, `getApplication` | Implemented to return application context handles. |
| `com/roblox/protocols/localstorageplatforminterface` | Key-value and secure storage methods | Implemented with encrypted local fallback backend. |

*Sources: [native/unanswered_classes.cpp:1-155](), [native/platform_classes.cpp:1-124](), [docs/analysis/flag-init.md:28-90]()*, `native/local_storage.cpp`

---

# Page: Android NDK Compatibility Layer

# Android NDK Compatibility Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-runtime/src/android/config.rs](crates/cordial-runtime/src/android/config.rs)
- [crates/cordial-runtime/src/android/gl.rs](crates/cordial-runtime/src/android/gl.rs)
- [crates/cordial-runtime/src/android/looper.rs](crates/cordial-runtime/src/android/looper.rs)
- [crates/cordial-runtime/src/android/mod.rs](crates/cordial-runtime/src/android/mod.rs)
- [crates/cordial-runtime/src/android/vulkan.rs](crates/cordial-runtime/src/android/vulkan.rs)
- [crates/cordial-runtime/src/flog-number-silences.txt](crates/cordial-runtime/src/flog-number-silences.txt)
- [crates/cordial-runtime/src/flog_shape.rs](crates/cordial-runtime/src/flog_shape.rs)
- [docs/analysis/flog-channel-shapes.tsv](docs/analysis/flog-channel-shapes.tsv)
- [docs/analysis/observed-java-surface.md](docs/analysis/observed-java-surface.md)
- [docs/design/instances-and-launch.md](docs/design/instances-and-launch.md)
- [docs/design/path-to-a-frame.md](docs/design/path-to-a-frame.md)
- [docs/findings.md](docs/findings.md)
- [docs/framework-api-inventory.md](docs/framework-api-inventory.md)
- [native/liblog.cpp](native/liblog.cpp)
- [tools/dex_method.py](tools/dex_method.py)
- [tools/flog_channel_survey.py](tools/flog_channel_survey.py)
- [tools/test_flog_channel_survey.py](tools/test_flog_channel_survey.py)

</details>



## Purpose and Scope

This page documents the Android NDK compatibility layer implemented within `cordial-runtime` (`crates/cordial-runtime/src/android/`) and `native/` (`native/liblog.cpp`). Cordial loads Roblox's native Android x86-64 binary (`libroblox.so`) directly on Linux without translation. To satisfy the engine's runtime requirements, Cordial provides native implementations of Android NDK and system libraries (`libandroid.so`, `liblog.so`), including `ALooper` event loops, `AConfiguration` device profiles, Vulkan and EGL interposition, JNI bindings, and logging mechanisms.

Sources: [`crates/cordial-runtime/src/android/mod.rs:1-39`]()

---

## 1. Event Loop and Thread Polling (`ALooper` & `epoll`)

Roblox's native game activity framework relies on per-thread event loops managed via `ALooper_pollOnce` and related NDK functions (`crates/cordial-runtime/src/android/looper.rs`). Android implements this via `epoll` combined with an `eventfd` for inter-thread wakeups. Cordial mirrors this design precisely to prevent busy-spinning or deadlocks on worker and main threads.

To combat lost wakeups and diagnose thread starvation, the looper implementation bounds infinite waits using `BLOCK_CEILING_MS` (`50` ms) and records detailed thread telemetry via the internal `census` module and its per-thread `census::Slot` metrics tables.

```mermaid
graph TD
    EngineThread["Engine Thread"] -->|"ALooper_pollOnce()"| PollFunc[guard::poll_once]
    PollFunc -->|"epoll_wait with timeout"| EpollWait["epoll_wait()"]
    EpollWait -->|Timeout / Expiry| BlockExpired["BLOCK_EXPIRED atomic counter"]
    EpollWait -->|Event Ready| CensusUpdate["census::Slot telemetry update"]
    CensusUpdate -->|"Dispatch Events"| Dispatch["Input / Lifecycle / File Descriptors"]
```
*Figure 1: `ALooper` Event Loop and Telemetry Flow.*

Sources: [`crates/cordial-runtime/src/android/looper.rs:1-132`]()

---

## 2. Logging Subsystem (`liblog`)

Android's `liblog` interface is implemented directly in C++ (`native/liblog.cpp`) to route Roblox's native engine diagnostics (`__android_log_print`, `__android_log_vprint`, `__android_log_write`, and `__android_log_buf_write`) directly to the host's `stderr`.

Key characteristics of the logging layer:
* **Minimum Priority Filtering**: Controlled via the `CORDIAL_LOG_LEVEL` environment variable (`minimum_priority()`), defaulting to `ANDROID_LOG_DEBUG` to capture vital flag initialization traces (`nativeInitializeNativeFlags`).
* **Millisecond Wall-Clock Stamping**: Every emitted line is prefixed with a local time timestamp calculated via `localtime_r` and millisecond precision (`stamp()`), matching the engine's internal `FLog` format without performing heap allocations.

```mermaid
graph TD
    EngineLog["libroblox.so Log Call"] -->|"__android_log_print"| VPrint["__android_log_vprint()"]
    VPrint --> CheckPrio{prio < minimum_priority?}
    CheckPrio -->|Yes| Drop["Discard Line"]
    CheckPrio -->|No| Stamp["stamp() local time & ms"]
    Stamp --> Format["Format string: ts + priority + tag + text"]
    Format --> Stderr["fprintf(stderr, ...)"]
```
*Finding 2: Logging Flow and Filtering Architecture.*

Sources: [`native/liblog.cpp:1-169`]()

---

## 3. Device Configuration and Metrics (`AConfiguration`)

Roblox queries device metrics, orientation, density, and locale at startup via the Android `AConfiguration` NDK API (`crates/cordial-runtime/src/android/config.rs`). Cordial maintains global configuration state (`Config`) synchronized with the host window metrics.

* **Density-Independent Pixels**: `Config` defaults to `1280x720` in density-independent units with `SCREENSIZE_XLARGE` (`0x04`), informing the engine that it runs on a large-screen tablet/desktop layout rather than a mobile phone.
* **Locale Synchronization**: `set_locale` parses locale tags (such as `en_US` or `en-AU`) into two-character language and country codes to satisfy `config_get_language` and `config_get_country`.

Sources: [`crates/cordial-runtime/src/android/config.rs:1-187`]()

---

## 4. Graphics, Surface, and Vulkan Interposition

`cordial-runtime` handles graphics via two primary paths: an EGL/GLES2 symbol resolution verification layer (`crates/cordial-runtime/src/android/gl.rs`) and global Vulkan interposition (`crates/cordial-runtime/src/android/vulkan.rs`).

Because `libroblox.so` attempts to `dlopen("libvulkan.so")` via the bionic linker, Cordial registers virtual library stubs and interposes `vkGetInstanceProcAddr`. Functions such as `vkCreateAndroidSurfaceKHR` are translated dynamically to host X11 or Wayland surface creation calls (`VkXlibSurfaceCreateInfoKHR` or `VkWaylandSurfaceCreateInfoKHR`), while presentation modes are adapted to support vsync or mailbox rendering preferences.

```mermaid
graph TD
    RobloxEngine["libroblox.so"] -->|"dlopen('libvulkan.so')"| BionicLinker["Virtual Library Registry"]
    BionicLinker -->|"vkGetInstanceProcAddr"| Interposer["vulkan.rs Interposer"]
    Interposer -->|"vkCreateAndroidSurfaceKHR"| SurfaceTranslator["Wayland/X11 Surface Builder"]
    SurfaceTranslator -->|"vkCreateWaylandSurfaceKHR / vkCreateXlibSurfaceKHR"| HostVulkan["Host Vulkan Driver / Mesa"]
    HostVulkan -->|"vkCreateSwapchainKHR / vkAcquireNextImageKHR"| GPU["GPU Framebuffer"]
```
*Figure 3: Vulkan Interposition and Host WSI Pipeline.*

Sources: [`crates/cordial-runtime/src/android/vulkan.rs:1-70`](), [`crates/cordial-runtime/src/android/gl.rs:1-130`]()

---

## 5. Asset Manager, Memory (`mimalloc`) and Miscellaneous NDK Surfaces

The remaining Android NDK surface areas complete the requirements for bootstrapping the application execution graph:

* **Asset Manager (`AAssetManager`)**: Roblox reads shaders, UI textures, and localization files directly from the APK (treated as a ZIP archive) via `libziparchive` integration and `libandroid.so` asset stubs ([`docs/design/path-to-a-frame.md`]() §3).
* **JNI Class Mirrors**: JNI integration via `libjnivm` registers essential framework mirror classes (`DeviceStaticParams`, `NativeGLJavaInterface`, `NativeLocaleJavaInterface`) to supply hardware parameters and window hooks to the engine ([`docs/analysis/observed-java-surface.md`]()).
* **Memory Allocation**: High-performance memory allocation for guest allocations is managed via `mimalloc` integrated into the bionic runtime shim layer.

Sources: [`crates/cordial-runtime/src/android/mod.rs:1-14`](), [`docs/design/path-to-a-frame.md:1-75`](), [`docs/analysis/observed-java-surface.md:1-55`]()

---

# Page: Guest Architecture Translation (ARM64 / VR)

# Guest Architecture Translation (ARM64 / VR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-guest/Cargo.toml](crates/cordial-guest/Cargo.toml)
- [crates/cordial-guest/build.rs](crates/cordial-guest/build.rs)
- [crates/cordial-guest/src/jit.rs](crates/cordial-guest/src/jit.rs)
- [crates/cordial-guest/src/lib.rs](crates/cordial-guest/src/lib.rs)
- [crates/cordial-guest/tests/code.rs](crates/cordial-guest/tests/code.rs)
- [crates/cordial-guest/tests/m0.rs](crates/cordial-guest/tests/m0.rs)
- [crates/cordial-guest/tests/m1.rs](crates/cordial-guest/tests/m1.rs)
- [crates/cordial-guest/tests/m3.rs](crates/cordial-guest/tests/m3.rs)
- [crates/cordial-guest/tests/m7.rs](crates/cordial-guest/tests/m7.rs)
- [crates/cordial-guest/tests/stub_page.rs](crates/cordial-guest/tests/stub_page.rs)
- [crates/cordial-runtime/src/elf.rs](crates/cordial-runtime/src/elf.rs)
- [crates/cordial-runtime/src/guest_audio.rs](crates/cordial-runtime/src/guest_audio.rs)
- [crates/cordial-runtime/src/guest_dex.rs](crates/cordial-runtime/src/guest_dex.rs)
- [crates/cordial-runtime/src/guest_jni.rs](crates/cordial-runtime/src/guest_jni.rs)
- [crates/cordial-runtime/src/guest_jni_table.rs](crates/cordial-runtime/src/guest_jni_table.rs)
- [crates/cordial-runtime/src/guest_libc.rs](crates/cordial-runtime/src/guest_libc.rs)
- [crates/cordial-runtime/src/guest_link.rs](crates/cordial-runtime/src/guest_link.rs)
- [crates/cordial-runtime/src/guest_sys.rs](crates/cordial-runtime/src/guest_sys.rs)
- [crates/cordial-runtime/src/guest_vk.rs](crates/cordial-runtime/src/guest_vk.rs)
- [crates/cordial-runtime/src/guest_xr.rs](crates/cordial-runtime/src/guest_xr.rs)
- [crates/cordial-shell/src/vr_settings.rs](crates/cordial-shell/src/vr_settings.rs)
- [docs/adr/ADR-001-in-process-hooking.md](docs/adr/ADR-001-in-process-hooking.md)
- [docs/adr/ADR-043-the-roblox-build-is-the-binarys-architecture.md](docs/adr/ADR-043-the-roblox-build-is-the-binarys-architecture.md)
- [docs/adr/ADR-053-vr-is-a-mode-of-the-android-runtime.md](docs/adr/ADR-053-vr-is-a-mode-of-the-android-runtime.md)
- [docs/analysis/roblox-build-architecture.md](docs/analysis/roblox-build-architecture.md)
- [docs/vr.md](docs/vr.md)
- [docs/vr/dynarmic-design.md](docs/vr/dynarmic-design.md)
- [docs/vr/env.md](docs/vr/env.md)
- [docs/vr/play-button.md](docs/vr/play-button.md)

</details>



## Purpose and Scope

This section details how Cordial executes the arm64 Meta Quest build of Roblox on x86-64 host hardware without full-system virtualization [docs/vr.md:1-12](). By running the arm64 `libroblox.so` in-process under the `dynarmic` JIT translator (`cordial-guest`), Cordial bridges guest architectural differences, system calls, bionic libc/sys libraries, JNI bindings, and Vulkan/OpenXR graphics layers directly to native host implementations [docs/adr/ADR-053-vr-is-a-mode-of-the-android-runtime.md:1-25]().

---

## 1. Dynarmic JIT Integration (`cordial-guest`)

The execution core relies on a customized `dynarmic` A64 frontend embedded within the x86-64 `cordial-run` process [docs/vr/dynarmic-design.md:1-36](). Because `dynarmic` lacks complete implementations for certain modern ARMv8 features (such as LSE atomics, SVE, and PAC), guest code survival depends on runtime feature advertisement and carefully constrained fallback paths [docs/vr/dynarmic-design.md:8-16]().

### Feature Gating and `HWCAP`

The emulated CPU features reported via `getauxval(AT_HWCAP)` are strictly restricted to instruction families supported by the translator's decoder [crates/cordial-runtime/src/guest_libc.rs:48-84](). 

* **Advertised Capabilities (`guest_hwcap`)**: `FP`, `ASIMD`, `AES`, `PMULL`, `SHA1`, `SHA2`, `CRC32`, `FCMA`, and `ASIMDDP` [crates/cordial-runtime/src/guest_libc.rs:76-84]().
* **Omitted Capabilities**: `ATOMICS` (LSE), `FPHP`, `RDM`, `JSCVT`, `LRCPC`, `SVE*`, `RNG` [crates/cordial-runtime/src/guest_libc.rs:60-75](). Omitting these forces the engine to utilize non-atomic fallback paths or compiler-rt helpers that `dynarmic` can successfully compile [docs/vr/dynarmic-design.md:75-98]().

### Stub Page and Syscall Dispatch Security

To satisfy the architectural security requirements of [ADR-053](), `cordial-guest` enforces strict isolation of system call (`svc`) instructions [crates/cordial-guest/tests/stub_page.rs:1-40]().

* **Stub Routing**: All imported functions resolve to dedicated addresses within a designated stub page managed by `Runtime::install` [docs/adr/ADR-053-vr-is-a-mode-of-the-android-runtime.md:41-53]().
* **Isolation Rule**: An `svc` instruction encountered outside of the registered stub page is treated as the guest's own raw Linux system call (e.g., `openat`, `mmap`), whereas an `svc` inside a stub triggers the associated host-side handler [crates/cordial-guest/tests/stub_page.rs:41-78]().

```mermaid
graph TD
    A["GuestCodeExecuting"] --> B{"Instruction Type"}
    B -->|RegularInstructions| C["Dynarmic JIT Cache"]
    B -->|SVCInsideStubPage| D["Cordial Stub Handler"]
    B -->|SVCOutsideStubPage| E["Guest Syscall Handler"]
    D --> F["System/Libc Bridge"]
    E --> G["Virtual Linux Kernel Interface"]

    subgraph cordial-guest
        C
        D
        E
    end
    
    subgraph cordial-runtime
        F
        G
    end
```
*Sources: [docs/adr/ADR-053-vr-is-a-mode-of-the-android-runtime.md:41-53](), [crates/cordial-guest/tests/stub_page.rs:1-78]()*

---

## 2. Guest Bridges (`guest_libc`, `guest_sys`, `guest_jni`)

Because bionic libc and Android system libraries lay out structures differently on arm64 compared to x86-64 glibc, specialized translation layers intercept and marshal parameters [crates/cordial-runtime/src/guest_libc.rs:1-12]().

### `guest_libc` and `guest_sys`

* **Auxiliary Vectors (`getauxval`)**: Intercepts queries for hardware capabilities, page size (`4096`), clock ticks, and platform identifiers (`aarch64`), returning correct parameters to the guest startup sequence [crates/cordial-runtime/src/guest_libc.rs:105-139]().
* **Thread Creation (`pthread_create`)**: Maps guest thread attributes (`pthread_attr_t`) to host thread configurations, provisioning separate guest stack allocations via `StackSpec` while keeping host execution tied to the translator thread loop [crates/cordial-runtime/src/guest_sys.rs:48-157]().
* **Uname Modification**: Overrides `uname` output so the `machine` field reports `aarch64` to the guest runtime [crates/cordial-runtime/src/guest_libc.rs:141-164]().

### Symbol Resolution Table (`guest_link`)

The table built by `guest_link.rs` maps every imported symbol in `libroblox.so` to one of several specific resolution strategies [crates/cordial-runtime/src/guest_link.rs:1-47]():

```mermaid
flowchart LR
    A["ELFImport"] --> B{"Resolution Type"}
    B -->|Scalar/Safe| C["Cordial / Host Function Table"]
    B -->|Complex/VaList| D["Hand-Written Thunk"]
    B -->|VulkanSymbol| E["guest_vk Wrapper"]
    B -->|OpenXR| F["guest_xr Bridge"]
    B -->|Unknown| G["Guest Fault / Stop"]
```
*Sources: [crates/cordial-runtime/src/guest_link.rs:1-87]*

---

## 3. Graphics and XR Subsystems (`guest_vk`, `guest_xr`)

Because the Quest build relies exclusively on Vulkan rendering and OpenXR for headset presentation, guest graphics imports are intercepted and forwarded to host drivers [crates/cordial-runtime/src/guest_vk.rs:1-37]().

### Vulkan Interposition (`guest_vk`)

The guest engine loads `libvulkan.so` and resolves `vkGetInstanceProcAddr` [crates/cordial-runtime/src/guest_vk.rs:1-17](). 

* **Layout Compatibility**: Structural validation (`layout_gate`) verifies that Vulkan core, Android, and Wayland structures match identically in size, alignment, and member offsets across aarch64 and x86-64 environments [crates/cordial-runtime/src/guest_vk.rs:19-24]().
* **Function Pointer Wrapping**: Every function pointer returned by `vkGetInstanceProcAddr` or `vkGetDeviceProcAddr` is wrapped in a dynamic JIT stub that converts parameter conventions between the guest execution context and host Vulkan driver [crates/cordial-runtime/src/guest_vk.rs:63-130]().
* **Callback Management**: Pointers inside complex structures (such as `VkAllocationCallbacks` or `pNext` debug callback chains) are translated and safely bridged without altering original guest memory blocks [crates/cordial-runtime/src/guest_vk.rs:25-36]().

### OpenXR Bridge (`guest_xr`)

The virtual OpenXR loader (`guest_xr.rs`) intercepts guest OpenXR API calls, mapping calls to the host system's selected OpenXR runtime (such as WiVRn, SteamVR, or Monado) via `XR_RUNTIME_JSON` configuration [docs/vr.md:70-84](), [docs/adr/ADR-053-vr-is-a-mode-of-the-android-runtime.md:79-89]().

---

## 4. Architecture Data Flow

The following diagram associates natural language runtime layers with their corresponding implementation code entities across `cordial-guest` and `cordial-runtime`.

```mermaid
graph TB
    subgraph GuestSpace ["Arm64 Guest Process"]
        A["libroblox.so"] -->|Imports| B["guest_link::GuestTable"]
    end

    subgraph TranslationLayer ["Translation & JIT Layer"]
        B --> C["cordial_guest::Runtime"]
        C --> D["dynarmic::A64::Jit"]
        C --> E["guest_libc::getauxval"]
        C --> F["guest_sys::pthread_create_guest"]
    end

    subgraph HostBridges ["Host System & Graphics Bridges"]
        B --> G["guest_vk::get_instance_proc_addr"]
        B --> H["guest_xr::openxr_dispatch"]
        G --> I["HostVulkanICD"]
        H --> J["HostOpenXRRuntime"]
    end

    style GuestSpace fill:none,stroke:#000,stroke-width:2px
    style TranslationLayer fill:none,stroke:#000,stroke-width:2px
    style HostBridges fill:none,stroke:#000,stroke-width:2px
```
*Sources: [crates/cordial-runtime/src/guest_link.rs:1-118](), [crates/cordial-runtime/src/guest_libc.rs:105-139](), [crates/cordial-runtime/src/guest_sys.rs:150-157](), [crates/cordial-runtime/src/guest_vk.rs:63-66]()*

---

# Page: Graphics, Windowing and Input

# Graphics, Windowing and Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-runtime/src/android/editor_font.rs](crates/cordial-runtime/src/android/editor_font.rs)
- [crates/cordial-runtime/src/android/input.rs](crates/cordial-runtime/src/android/input.rs)
- [crates/cordial-runtime/src/android/looper.rs](crates/cordial-runtime/src/android/looper.rs)
- [crates/cordial-runtime/src/android/mod.rs](crates/cordial-runtime/src/android/mod.rs)
- [crates/cordial-runtime/src/android/vulkan.rs](crates/cordial-runtime/src/android/vulkan.rs)
- [crates/cordial-runtime/src/android/wayland.rs](crates/cordial-runtime/src/android/wayland.rs)
- [crates/cordial-runtime/src/android/window.rs](crates/cordial-runtime/src/android/window.rs)
- [crates/cordial-runtime/src/devctl.rs](crates/cordial-runtime/src/devctl.rs)
- [crates/cordial-shell/src/host_window.rs](crates/cordial-shell/src/host_window.rs)
- [docs/NEXT.md](docs/NEXT.md)

</details>



The graphics, windowing, and input subsystem bridges Roblox's Android build (hosted via `cordial-runtime`) to native Linux display protocols, graphics stacks, and input peripherals. Because the engine expects Android NDK primitives (`ANativeWindow`, Vulkan via `libvulkan.so`, `ALooper`, and `android.view.MotionEvent`), Cordial interposes these layers to target native Wayland compositors (with an X11 diagnostic fallback) while maintaining integration with host desktop environments through `cordial-shell`.

For details on the child topics, see the respective subsections below:
- [Window Hosting: Wayland and X11](#3.1)
- [Vulkan Interposition and Rendering](#3.2)
- [Input: Pointer, Keyboard, Touch, Gamepad](#3.3)
- [Text Input, Editors and Clipboard](#3.4)
- [Audio Backends](#3.5)

---

## 3.1. Window Hosting: Wayland and X11

Cordial manages host windows through a unified GTK4 / libadwaita shell integration [`crates/cordial-shell/src/host_window.rs:1-17`] where the main application window hosts the engine's rendering surface. On Wayland, the engine's surface is embedded as a `wl_subsurface` positioned over the window's content area [`crates/cordial-runtime/src/android/wayland.rs:52-64`], avoiding bare toplevel conflicts and enabling native integration with client-side decorations and dialogs. An X11 fallback path (`window.rs`) is maintained for diagnostic environments and rootless Xwayland sessions where Wayland subsurfaces are unavailable [`crates/cordial-runtime/src/android/mod.rs:64-83`].

For detailed information on `HostWindow`, `wl_subsurface` embedding, X11 fallback mechanisms, dmabuf gating, and the one-pixel rule, see [Window Hosting: Wayland and X11](#3.1).

Sources: `crates/cordial-shell/src/host_window.rs:1-17`, `crates/cordial-runtime/src/android/wayland.rs:52-64`, `crates/cordial-runtime/src/android/mod.rs:64-83`

---

## 3.2. Vulkan Interposition and Rendering

Roblox does not link against Vulkan statically; instead, it uses `dlopen` to load `libvulkan.so` and resolves entry points dynamically via `vkGetInstanceProcAddr` [`crates/cordial-runtime/src/android/vulkan.rs:1-25`]. Cordial interposes global Vulkan symbols to redirect Android surface creation requests (`vkCreateAndroidSurfaceKHR`) to native Wayland or Xlib WSI surfaces [`crates/cordial-runtime/src/android/vulkan.rs:26-51`]. Additional handling manages swapchain presentation modes, ETC2 emulation, shader injection, and recording capabilities.

For deeper technical specifics on `vkGetInstanceProcAddr` interposition, swapchain modes, and rendering hooks, see [Vulkan Interposition and Rendering](#3.2).

### Diagram: Vulkan Interposition Pipeline

```mermaid
graph TD
  Engine["Roblox Engine (libroblox.so)"] -->|dlopen| VirtualLib["Virtual libvulkan.so (symtab::build)"]
  VirtualLib -->|vkGetInstanceProcAddr| Interpose["vulkan.rs Interposition Layer"]
  Interpose -->|vkCreateAndroidSurfaceKHR| SurfaceConv["Wayland / Xlib WSI Surface Conversion"]
  SurfaceConv -->|vkCreateSwapchainKHR| HostVulkan["Host Vulkan Loader & Driver"]

  subsources["Sources"]
  style subsources fill:#fff,stroke:#000
```
Sources: `crates/cordial-runtime/src/android/vulkan.rs:1-51`

Sources: `crates/cordial-runtime/src/android/vulkan.rs:1-70`

---

## 3.3. Input: Pointer, Keyboard, Touch, Gamepad

Input translation unifies host display server inputs into Android's `MotionEvent` and `KeyEvent` vocabulary [`crates/cordial-runtime/src/android/input.rs:1-23`]. X11 supplies direct keysyms, while Wayland delivers evdev keycodes interpreted via `xkbcommon`. Both paths converge to deliver mouse clicks, scroll vectors, touch contacts, and gamepad axes into the engine's event loop. Additionally, a local IPC socket (`devctl`) allows automated test harnesses to drive inputs without touching host focus [`crates/cordial-runtime/src/devctl.rs:1-37`].

For comprehensive documentation on pointer locking, touch maps, gamepad stick handling, and the `devctl` automation socket, see [Input: Pointer, Keyboard, Touch, Gamepad](#3.3).

### Diagram: Host-to-Android Input Translation Pipeline

```mermaid
graph TD
  HostInput["Host Input Events (Wayland/X11)"] --> InputConvergence["input.rs Convergence Point"]
  InputConvergence -->|keysym_to_android| KeyEvents["android.view.KeyEvent"]
  InputConvergence -->|roblox_mouse_button| MotionEvents["android.view.MotionEvent"]
  KeyEvents --> EngineLoop["ALooper Event Loop (looper.rs)"]
  MotionEvents --> EngineLoop
  DevCtl["devctl.sock (devctl.rs)"] -->|Cmd Queue| EngineLoop

  subsources["Sources"]
  style subsources fill:#fff,stroke:#000
```
Sources: `crates/cordial-runtime/src/android/input.rs:1-18`, `crates/cordial-runtime/src/android/looper.rs:1-11`, `crates/cordial-runtime/src/devctl.rs:1-50`

Sources: `crates/cordial-runtime/src/android/input.rs:1-30`, `crates/cordial-runtime/src/android/looper.rs:1-15`, `crates/cordial-runtime/src/devctl.rs:1-50`

---

## 3.4. Text Input, Editors and Clipboard

When Roblox text boxes focus within an experience, Cordial overlays GTK text editors directly on top of the engine's canvas to provide native text editing capabilities [`crates/cordial-runtime/src/android/editor_font.rs:1-18`]. This subsystem handles font family mapping from the extracted APK assets, coordinate geometry synchronization, fontconfig queries, and clipboard bridging between host and guest environments.

For information on override-redirect editors, font mapping heuristics, and clipboard integration, see [Text Input, Editors and Clipboard](#3.4).

Sources: `crates/cordial-runtime/src/android/editor_font.rs:1-25`

---

## 3.5. Audio Backends

Audio routing translates AAudio and OpenSLES API calls from the Android guest into host-compatible audio streams targeting PipeWire or PulseAudio/OSS backends [`docs/NEXT.md:1-16`]. The runtime registers audio classes and interfaces with device selection hooks managed inside the shell.

For implementation details regarding audio backends, capture callbacks, and device selection, see [Audio Backends](#3.5).

Sources: `docs/NEXT.md:1-16`

---

# Page: Window Hosting: Wayland and X11

# Window Hosting: Wayland and X11

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-protocol/src/frame.rs](crates/cordial-protocol/src/frame.rs)
- [crates/cordial-runtime/src/android/editor_font.rs](crates/cordial-runtime/src/android/editor_font.rs)
- [crates/cordial-runtime/src/android/input.rs](crates/cordial-runtime/src/android/input.rs)
- [crates/cordial-runtime/src/android/wayland.rs](crates/cordial-runtime/src/android/wayland.rs)
- [crates/cordial-runtime/src/android/window.rs](crates/cordial-runtime/src/android/window.rs)
- [crates/cordial-runtime/src/android/wl_dmabuf.rs](crates/cordial-runtime/src/android/wl_dmabuf.rs)
- [crates/cordial-runtime/src/devctl.rs](crates/cordial-runtime/src/devctl.rs)
- [crates/cordial-shell/src/frame_rate_limit.rs](crates/cordial-shell/src/frame_rate_limit.rs)
- [crates/cordial-shell/src/host_window.rs](crates/cordial-shell/src/host_window.rs)
- [crates/cordial-shell/src/title_bar.rs](crates/cordial-shell/src/title_bar.rs)
- [crates/cordial-shell/tests/title_bar_window.rs](crates/cordial-shell/tests/title_bar_window.rs)
- [docs/NEXT.md](docs/NEXT.md)
- [docs/adr/ADR-056-the-host-window-keeps-one-pixel-the-engine-does-not-cover.md](docs/adr/ADR-056-the-host-window-keeps-one-pixel-the-engine-does-not-cover.md)
- [docs/adr/ADR-061-vulkan-is-withheld-where-the-compositor-has-no-dmabuf.md](docs/adr/ADR-061-vulkan-is-withheld-where-the-compositor-has-no-dmabuf.md)
- [docs/title-bar.md](docs/title-bar.md)

</details>



## Purpose and Scope

This page documents the window hosting architecture in Cordial (`cordial-shell` and `cordial-runtime`), detailing how native Linux windows are constructed via GTK4 and libadwaita, how the Roblox engine's display surface is embedded using Wayland subsurfaces (`wl_subsurface`) or hosted via an X11 fallback, how dma-buf capability gating (`zwp_linux_dmabuf_v1`) prevents Vulkan initialization crashes, and how title bar configurations interact with the one-pixel rule (ADR-056) to maintain compositor frame callbacks and text editor visibility.

---

## 1. HostWindow Architecture and libadwaita Integration

Cordial unifies the launcher shell and the running game into a single window architecture (`HostWindow`), avoiding the overhead of separate display surfaces and ensuring consistent theming [crates/cordial-shell/src/host_window.rs:1-17](). 

The host window is backed by an `AdwWindow` containing an `AdwToolbarView`, a header bar, and a dedicated content slot [crates/cordial-shell/src/host_window.rs:1-6]. In `cordial-shell`, this content slot hosts the game launcher and profile chooser; in `cordial-runtime`, it hosts the engine's rendering surface [crates/cordial-shell/src/host_window.rs:6-13].

```mermaid
graph TD
    subgraph "Code Entity Space"
    HW[HostWindow] --> ATW[AdwToolbarView]
    ATW --> HB[HeaderBar]
    ATW --> CS[ContentSlot]
    CS -->|Shell Mode| PC[ProfileChooser]
    CS -->|Runtime Mode| WS[WaylandSubsurface]
    end
```
*Diagram 1: HostWindow composition bridging shell and runtime content.*  
Sources: `crates/cordial-shell/src/host_window.rs:1-13`

The window registers the application ID `Cordial` to match the desktop entry `StartupWMClass`, enabling proper window identification by GNOME Shell and screen-cast portals [crates/cordial-shell/src/host_window.rs:26-33]. For WebKit WebView integration, a auxiliary `GApplication` instance is created with `io.github.luohoa97.Cordial` to satisfy WebKit's platform requirements without conflicting with the main shell bus name [crates/cordial-shell/src/host_window.rs:35-55].

Sources: `crates/cordial-shell/src/host_window.rs:1-55`

---

## 2. Native Wayland Backend and Subsurface Embedding

On Wayland, Cordial utilizes a single `wl_display` connection shared between GTK and Mesa [crates/cordial-runtime/src/android/wayland.rs:66-72]. Rather than spawning a separate toplevel window for the engine, the engine's `wl_surface` is embedded as a `wl_subsurface` positioned directly over the window's content area [crates/cordial-runtime/src/android/wayland.rs:52-64].

Key mechanisms of the Wayland backend include:
* **Desynchronized Commits**: `wl_subsurface.set_desync` is explicitly invoked to prevent the subsurface from waiting on parent window commits, ensuring the engine can present frames independently [crates/cordial-runtime/src/android/wayland.rs:74-78].
* **Position Latching**: Subsurface positions are latched to parent commits, requiring GTK to queue a commit via `HostWindow::queue_commit` upon relocation [crates/cordial-runtime/src/android/wayland.rs:79-82].
* **Pointer Filtering**: Because Cordial's `wl_pointer` shares the same seat as GDK's pointer, surface enter/leave events are filtered so that header bar interactions do not leak into the engine [crates/cordial-runtime/src/android/wayland.rs:83-88].
* **WebView Dialog Layering**: To prevent in-experience WebView dialogs from being obscured by the engine's subsurface (which defaults to immediate z-stacking above the parent), `WaylandWindow::webview_dialog_opened` dynamically adjusts subsurface stacking order [crates/cordial-runtime/src/android/wayland.rs:100-118].

```mermaid
graph TD
    subgraph "Code Entity Space"
    GTK[AdwWindow] --> Top[TopLevelSurface]
    Top --> Sub[wl_subsurface EngineCanvas]
    Top --> WV[AdwDialog WebView]
    Sub -->|Z-Order Adjustment| WDO[WaylandWindow::webview_dialog_opened]
    end
```
*Diagram 2: Wayland surface hierarchy and dialog layering.*  
Sources: `crates/cordial-runtime/src/android/wayland.rs:52-118`

Sources: `crates/cordial-runtime/src/android/wayland.rs:1-118`

---

## 3. X11 Fallback Hosting

When Wayland is unavailable or when operating in diagnostic fallback mode, Cordial uses an X11 backend [crates/cordial-runtime/src/android/window.rs:1-17]. To allow loader and asset validation tests to execute successfully in display-less CI environments and containers, `libX11` is loaded dynamically via `dlopen` rather than linked at build time [crates/cordial-runtime/src/android/window.rs:7-13].

The X11 fallback configures input and window event masks (`INPUT_EVENT_MASK`) including `ExposureMask` (to generate `Expose` events for window damage/redraw) and `StructureNotifyMask` (to handle `ConfigureNotify` resize events and prevent black flashing during window resizing) [crates/cordial-runtime/src/android/window.rs:25-42].

Sources: `crates/cordial-runtime/src/android/window.rs:1-140`

---

## 4. Dmabuf Gating and Vulkan Safety

Per ADR-061, Mesa's Wayland WSI requires the `zwp_linux_dmabuf_v1` protocol global (version 3 or higher) to present hardware-accelerated Vulkan swapchains [crates/cordial-runtime/src/android/wl_dmabuf.rs:1-35, docs/adr/ADR-061-vulkan-is-withheld-where-the-compositor-has-no-dmabuf.md:1-25]. On compositors lacking dmabuf support (e.g., Sway running its pixman renderer, Weston headless, or Cage), Vulkan capability queries fail with `VK_ERROR_SURFACE_LOST_KHR`, triggering unhandled engine recorder faults [docs/adr/ADR-061-vulkan-is-withheld-where-the-compositor-has-no-dmabuf.md:8-12].

To mitigate this, Cordial queries the Wayland registry prior to Vulkan initialization (`crates/cordial-runtime/src/android/wl_dmabuf.rs:89-144`). If `zwp_linux_dmabuf_v1` is absent and the user has not explicitly forced Vulkan (`CORDIAL_FORCE_VULKAN_WITHOUT_DMABUF=1`), Cordial withholds Vulkan initialization, forcing the engine to fall back to its OpenGL ES / software rasterization path [docs/adr/ADR-061-vulkan-is-withheld-where-the-compositor-has-no-dmabuf.md:20-25].

Sources: `crates/cordial-runtime/src/android/wl_dmabuf.rs:1-144`, `docs/adr/ADR-061-vulkan-is-withheld-where-the-compositor-has-no-dmabuf.md:1-38`

---

## 5. Title Bar States and the One-Pixel Rule

Cordial supports three title bar presentation modes: **Default**, **Compact**, and **Hidden** (`TitleBar` enum) [docs/title-bar.md:1-12]. Changing title bar states resizes the window content area at runtime, triggering standard engine window resize events [docs/title-bar.md:22].

### The One-Pixel Rule (ADR-056)
When the title bar is hidden or the window enters fullscreen mode, compositors that cull fully obscured surfaces may stop delivering frame callbacks (`wl_surface.frame`), causing text editors and overlay UI elements to freeze [crates/cordial-shell/tests/title_bar_window.rs:97-120, docs/adr/ADR-056-the-host-window-keeps-one-pixel-the-engine-does-not-cover.md](). 

To prevent this, Cordial implements ADR-056: when no title bar is displayed, the host window retains a 1-pixel strip along the bottom edge that the engine canvas does not cover [crates/cordial-shell/tests/title_bar_window.rs:97-120]. This un-obscured row ensures continuous compositor frame callback generation.

Sources: `crates/cordial-shell/tests/title_bar_window.rs:97-130`, `docs/title-bar.md:1-23`

---

# Page: Vulkan Interposition and Rendering

# Vulkan Interposition and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TASKS.md](TASKS.md)
- [crates/cordial-runtime/src/android/etc_decode.rs](crates/cordial-runtime/src/android/etc_decode.rs)
- [crates/cordial-runtime/src/android/looper.rs](crates/cordial-runtime/src/android/looper.rs)
- [crates/cordial-runtime/src/android/mod.rs](crates/cordial-runtime/src/android/mod.rs)
- [crates/cordial-runtime/src/android/vulkan.rs](crates/cordial-runtime/src/android/vulkan.rs)
- [crates/cordial-runtime/src/android/vulkan_etc.rs](crates/cordial-runtime/src/android/vulkan_etc.rs)
- [crates/cordial-runtime/src/recording.rs](crates/cordial-runtime/src/recording.rs)
- [crates/cordial-shell/src/nvidia.rs](crates/cordial-shell/src/nvidia.rs)
- [docs/adr/ADR-039-a-runtime-backend-seam-and-why-macos-waits.md](docs/adr/ADR-039-a-runtime-backend-seam-and-why-macos-waits.md)
- [docs/adr/ADR-042-texture-format-query-observability.md](docs/adr/ADR-042-texture-format-query-observability.md)
- [docs/adr/ADR-046-nvidia-is-gated-on-the-vendor-id.md](docs/adr/ADR-046-nvidia-is-gated-on-the-vendor-id.md)
- [docs/adr/ADR-049-etc2-is-emulated-where-the-driver-lacks-it.md](docs/adr/ADR-049-etc2-is-emulated-where-the-driver-lacks-it.md)
- [docs/adr/ADR-059-recording-is-the-swapchain-read-on-a-timer-handed-to-ffmpeg.md](docs/adr/ADR-059-recording-is-the-swapchain-read-on-a-timer-handed-to-ffmpeg.md)
- [docs/analysis/nvidia-support.md](docs/analysis/nvidia-support.md)
- [docs/analysis/nvidia-texture-manager2.md](docs/analysis/nvidia-texture-manager2.md)
- [docs/analysis/vr-reachability.md](docs/analysis/vr-reachability.md)
- [docs/mangohud.md](docs/mangohud.md)
- [docs/nvidia.md](docs/nvidia.md)
- [docs/recording.md](docs/recording.md)
- [docs/shaders.md](docs/shaders.md)
- [tools/cordial-mcp.py](tools/cordial-mcp.py)

</details>



## Purpose and Scope
This page details Cordial's Vulkan interposition layer, bridging the gap between Roblox's official Android build (`libroblox.so`) and host desktop graphics drivers. Because `libroblox.so` targets Android NDK Vulkan APIs (such as `vkCreateAndroidSurfaceKHR` and ETC2 texture formats), Cordial intercepts global Vulkan entry points via `vkGetInstanceProcAddr`, translates Android window surfaces to host Wayland/Xlib WSI handles, emulates unsupported texture formats, and manages driver gating, post-processing layers, and frame recording.

Sources: `[crates/cordial-runtime/src/android/vulkan.rs:1-70]()`

---

## 1. `vkGetInstanceProcAddr` Interposition & Virtual Library Setup

Roblox does not link against Vulkan statically; instead, `libroblox.so` issues a dynamic load for `"libvulkan.so"` or `"libvulkan.so.1"` via the Bionic linker. Because Bionic only knows Cordial's virtual library set, this call is intercepted by registering `get_instance_proc_addr_symbol` as a virtual library in the symbol table loader.

The interposition mechanism hinges on `vk_get_instance_proc_addr`, which handles global-level Vulkan requests. Any function name not explicitly intercepted is forwarded directly to the host loader's real Vulkan implementation.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      RobloxEngine["Roblox Engine dlopen libvulkan.so"] --> VulkanBootstrap["Vulkan Bootstrap Phase"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
      RobloxEngine --> BionicLoader["bionic::find_library"]
      BionicLoader --> VirtualLib["symtab::build"]
      VirtualLib --> ProcAddr["vulkan::vk_get_instance_proc_addr"]
      ProcAddr --> SpecialCases["vkCreateAndroidSurfaceKHR / vkCreateSwapchainKHR"]
      ProcAddr --> HostForward["Host Loader dlsym fallback"]
    end
    classDef default fill:#none,stroke:#333,stroke-width:2px;
```
*Figure 1: Natural Language to Code Entity Space mapping for Vulkan symbol resolution.*

Sources: `[crates/cordial-runtime/src/android/vulkan.rs:1-52]()`

---

## 2. Android Surface to Host WSI Translation

Android surface creation is intercepted to construct native host WSI surfaces. When the engine invokes `vkCreateAndroidSurfaceKHR`, Cordial translates the Android window handle into either a Wayland or Xlib surface depending on the active display backend (`android::backend()`).

| Android Function / Property | Host Equivalent | Implementation Target |
|---|---|---|
| `vkCreateAndroidSurfaceKHR` | `vkCreateWaylandSurfaceKHR` / `vkCreateXlibSurfaceKHR` | `vulkan::vk_create_android_surface_khr` |
| `VK_KHR_android_surface` | `VK_KHR_wayland_surface` / `VK_KHR_xlib_surface` | `vulkan::vk_enumerate_instance_extension_properties` |
| `VkAndroidSurfaceCreateInfoKHR` | `VkWaylandSurfaceCreateInfoKHR` / `VkXlibSurfaceCreateInfoKHR` | `vulkan::VkWaylandSurfaceCreateInfoKHR` |

Extension property enumeration injects `VK_KHR_android_surface` into the reported list when the host supports the active backend's extension, while `vkCreateInstance` strips it before passing create info down to the host loader.

Sources: `[crates/cordial-runtime/src/android/vulkan.rs:32-52]`, `[crates/cordial-runtime/src/android/vulkan.rs:129-158]`, `[crates/cordial-runtime/src/android/mod.rs:78-152]()`

---

## 3. Swapchain & Presentation Modes

The engine primarily requests `VK_PRESENT_MODE_FIFO_KHR`, enforcing a strict vertical synchronization lock. Cordial's interposition layer intercepts `vkCreateSwapchainKHR` to optionally offer `VK_PRESENT_MODE_MAILBOX_KHR` when enabled via settings configurations.

Additionally, `vkAcquireNextImageKHR` intercepts return values such as `VK_SUBOPTIMAL_KHR` during window resizing events (e.g., fullscreen transitions on Wayland) and normalizes them to `VK_SUCCESS` to prevent null-handle present barriers in the host compositor pipeline.

Sources: `[crates/cordial-runtime/src/android/vulkan.rs:52-64]()`

---

## 4. ETC2 Texture Compression Emulation

Desktop GPUs lack native support for ETC1/ETC2 block compression formats commonly packed into Android application assets. `vulkan_etc.rs` provides an emulation layer that intercepts format queries and image creation functions.

```mermaid
graph TD
    subgraph EngineQuery ["Engine Query Space"]
        FormatQuery["vkGetPhysicalDeviceFormatProperties"] --> CheckETC["vulkan_etc::etc_format"]
    end
    subgraph EmulationSpace ["Emulation Processing"]
        CheckETC -->|Emulated| EmulatedFeatures["EMULATED_FORMAT_FEATURES"]
        CheckETC -->|Native| DriverPass["Host Driver Properties"]
        EmulatedFeatures --> StagingBuffer["Staging Buffer Allocation"]
        StagingBuffer --> DecodePass["etc_decode::decode_to_rgba8"]
    end
    classDef default fill:#none,stroke:#333,stroke-width:2px;
```
*Figure 2: ETC2 texture format emulation and transcoding data flow.*

The module checks whether device physical features lack native ETC2 support, intercepts image allocation and staging copy buffers, and transcodes texture blocks on-the-fly using the software decoder in `etc_decode.rs`.

Sources: `[crates/cordial-runtime/src/android/vulkan_etc.rs:49-94]`, `[crates/cordial-runtime/src/android/android/etc_decode.rs:1-1]`

---

## 5. NVIDIA Gating & Driver Advisories

NVIDIA proprietary drivers exhibit specific runtime failures on Roblox builds (such as crashes during main target resizing on driver series 535 and 550). Cordial inspects the physical device properties reported by `vkGetPhysicalDeviceProperties` to extract the `vendorID` (`0x10DE`).

```rust
// nvidia.rs vendor gating snippet reference
pub const VENDOR_ID: u32 = 0x10DE;
pub fn is_nvidia(vendor_id: u32) -> bool {
    vendor_id == VENDOR_ID
}
```

When an NVIDIA GPU is detected, Cordial prints version details, surfaces diagnostics comparing sandbox Flatpak GL extensions against host drivers, and applies workarounds (such as present-mode retry logic when `vkGetPhysicalDeviceSurfacePresentModesKHR` fails on dual-GPU laptops).

Sources: `[crates/cordial-shell/src/nvidia.rs:35-141]`, `[docs/nvidia.md:20-54]()`

---

## 6. Post-Processing Shaders (`vkBasalt`) & MangoHUD

Cordial allows users to inject third-party Vulkan post-processing layers like `vkBasalt` (for CAS sharpening and SMAA anti-aliasing) and performance overlays like `MangoHUD`. 

- **Config Generation**: When activated via settings, Cordial automatically seeds `<profile>/vkBasalt.conf` with default sharpening parameters.
- **Toggle Keys**: To prevent conflicts with Roblox's internal chat controls (where `Home` jumps to text line starts), toggle bindings are remapped to `Scroll_Lock`. On pure Wayland sessions where `vkBasalt` cannot poll an X11 keyboard state, `enableOnLaunch = True` is forced.

Sources: `[docs/shaders.md:1-68]`, `[docs/mangohud.md:1-1]()`

---

## 7. Gameplay Recording Pipeline

Implemented via ADR-059, the recording pipeline captures frames directly from the Vulkan swapchain without spawning compositor-level screen capture portals.

```mermaid
graph TD
    subgraph SwapchainRead ["Swapchain Read Phase"]
        Present["vkQueuePresentKHR"] --> ReadbackCheck{"Recording Active?"}
        ReadbackCheck -->|Yes| CopyFrame["capture::Readback copy"]
        ReadbackCheck -->|No| Skip["Continue Presentation"]
    end
    subgraph EncodingPipe ["FFmpeg Subprocess Pipeline"]
        CopyFrame --> ChannelOffer["Bounded Channel (4 frames)"]
        ChannelOffer --> WriterThread["Writer Thread"]
        WriterThread --> FfmpegStdin["ffmpeg -f rawvideo stdin"]
        AudioTap["native/record_tap.h Ring Buffer"] --> AudioPump["Audio Pump Thread"]
        AudioPump --> FfmpegAudio["ffmpeg pipe:3 f32le"]
    end
    classDef default fill:#none,stroke:#333,stroke-width:2px;
```
*Figure 3: Architecture of the zero-copy swapchain capture and FFmpeg encoding pipeline.*

- **Zero Blocking**: Frames are copied into a persistent host buffer and pushed to a bounded channel (depth of 4). If the encoder falls behind, frames are dropped and counted to prevent game stutter.
- **Audio Tap**: Audio streams from AAudio and OpenSL ES are duplicated via `native/record_tap.h` into a lock-free ring buffer, then pumped into `ffmpeg` via file descriptor `pipe:3` as 48 kHz stereo float audio.

Sources: `[crates/cordial-runtime/src/recording.rs:1-42]`, `[docs/adr/ADR-059-recording-is-the-swapchain-read-on-a-timer-handed-to-ffmpeg.md:10-39]()`

---

# Page: Input: Pointer, Keyboard, Touch, Gamepad

# Input: Pointer, Keyboard, Touch, Gamepad

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-runtime/src/android/editor_font.rs](crates/cordial-runtime/src/android/editor_font.rs)
- [crates/cordial-runtime/src/android/gamepad.rs](crates/cordial-runtime/src/android/gamepad.rs)
- [crates/cordial-runtime/src/android/input.rs](crates/cordial-runtime/src/android/input.rs)
- [crates/cordial-runtime/src/android/surface_params.rs](crates/cordial-runtime/src/android/surface_params.rs)
- [crates/cordial-runtime/src/android/wayland.rs](crates/cordial-runtime/src/android/wayland.rs)
- [crates/cordial-runtime/src/android/window.rs](crates/cordial-runtime/src/android/window.rs)
- [crates/cordial-runtime/src/devctl.rs](crates/cordial-runtime/src/devctl.rs)
- [crates/cordial-runtime/src/post_gate.rs](crates/cordial-runtime/src/post_gate.rs)
- [crates/cordial-shell/src/host_window.rs](crates/cordial-shell/src/host_window.rs)
- [docs/NEXT.md](docs/NEXT.md)
- [docs/adr/ADR-060-hyprland-takes-the-camera-button-when-the-lock-activates.md](docs/adr/ADR-060-hyprland-takes-the-camera-button-when-the-lock-activates.md)
- [docs/adr/ADR-064-a-gamepad-axis-call-is-a-stick-not-an-axis.md](docs/adr/ADR-064-a-gamepad-axis-call-is-a-stick-not-an-axis.md)
- [docs/adr/ADR-065-the-late-post-waits-for-the-first-render-step.md](docs/adr/ADR-065-the-late-post-waits-for-the-first-render-step.md)
- [docs/analysis/movement-keys.md](docs/analysis/movement-keys.md)
- [docs/controllers.md](docs/controllers.md)
- [docs/docs.json](docs/docs.json)
- [tools/hyprland-drag-e2e.py](tools/hyprland-drag-e2e.py)
- [tools/pointer-lock-e2e.py](tools/pointer-lock-e2e.py)
- [tools/touch-compositor/README.md](tools/touch-compositor/README.md)
- [tools/touch-compositor/touch-e2e.py](tools/touch-compositor/touch-e2e.py)
- [tools/touch-compositor/wl-touch-proxy.py](tools/touch-compositor/wl-touch-proxy.py)
- [tools/wl-pointer-holder.c](tools/wl-pointer-holder.c)

</details>



### Purpose and Scope
This page details Cordial's input translation pipeline, which captures host-level input from Wayland and X11 display servers and translates them into Android native input primitives (`android.view.MotionEvent` and `android.view.KeyEvent`). These events are dispatched into `libroblox.so` via JNI and native input hooks. This subsystem also manages pointer lock mechanisms, touch contacts, gamepad stick/axis mapping, movement-key analysis, and the development control automation socket (`devctl`) used for headless testing and automation.

Sources: `crates/cordial-runtime/src/android/input.rs()`, `crates/cordial-runtime/src/android/window.rs()`, `crates/cordial-runtime/src/devctl.rs()`

---

### Input Translation Pipeline

Both Wayland and X11 display backends converge on a shared display-server-independent input module (`input.rs`). Host keysyms, button numbers, and wheel detents are parsed into Android-compatible vocabulary constants before being dispatched to the engine's input handlers.

* **Mouse Buttons:** Mouse actions are categorized using bitmasks (`BUTTON_PRIMARY`, `BUTTON_SECONDARY`, `BUTTON_TERTIARY`, `BUTTON_BACK`, `BUTTON_FORWARD`) and mapped to ordinal indices via `roblox_mouse_button()` [crates/cordial-runtime/src/android/input.rs:28-61]().
* **Motion Actions:** Touch and pointer states are translated into Android `MotionEvent` actions such as `ACTION_DOWN`, `ACTION_UP`, `ACTION_MOVE`, `ACTION_HOVER_MOVE`, `ACTION_BUTTON_PRESS`, `ACTION_BUTTON_RELEASE`, and `ACTION_SCROLL` [crates/cordial-runtime/src/android/input.rs:62-71]().
* **Key Syms:** `keysym_to_android()` maps shared X11/xkbcommon keysyms to `android.view.KeyEvent.KEYCODE_*` numeric identifiers [crates/cordial-runtime/src/android/input.rs:88-134]().

```mermaid
graph TD
  subgraph "Host Display Servers"
    A1["Wayland (xkbcommon / evdev)"]
    A2["X11 (Xlib / XInput2)"]
  end
  subgraph "Convergence Layer"
    B["cordial_runtime::android::input"]
    C1["keysym_to_android"]
    C2["roblox_mouse_button"]
  end
  subgraph "Android Emulation"
    D1["android.view.KeyEvent"]
    D2["android.view.MotionEvent"]
  end
  A1 --> B
  A2 --> B
  B --> C1
  B --> C2
  C1 --> D1
  C2 --> D2

  style A1 fill:none,stroke:#000,stroke-width:1px
  style A2 fill:none,stroke:#000,stroke-width:1px
  style B fill:none,stroke:#000,stroke-width:1px
  style C1 fill:none,stroke:#000,stroke-width:1px
  style C2 fill:none,stroke:#000,stroke-width:1px
  style D1 fill:none,stroke:#000,stroke-width:1px
  style D2 fill:none,stroke:#000,stroke-width:1px
```
*Figure: Input Translation Pipeline from Host Servers to Android Events.*

Sources: `crates/cordial-runtime/src/android/input.rs()`, `crates/cordial-runtime/src/android/window.rs()`, `crates/cordial-runtime/src/android/wayland.rs()`

---

### Pointer Lock, Relative Motion, and Camera Drag

Pointer locking is essential for first-person 3D navigation and camera rotation within Roblox experiences.

* **Wayland Implementation:** Relies on the protocol extensions `pointer-constraints-unstable-v1` and `relative-pointer-unstable-v1` to lock the cursor position and deliver unconstrained relative motion deltas [crates/cordial-runtime/src/android/wayland.rs:32-41]().
* **X11 Implementation:** Utilizes `XGrabPointer` and `XUngrabPointer` coupled with `XCheckMaskEvent` to discard stale queued motion events upon engagement [crates/cordial-runtime/src/android/window.rs:83-102]().
* **Virtual Pointer Testing:** Automated testing tools like `tools/wl-pointer-holder.c` inject virtual pointer motions (`zwlr_virtual_pointer_v1_motion`, `motion_absolute`) to verify camera drag behavior and pointer capture state transitions [tools/wl-pointer-holder.c:80-88]().

Sources: `crates/cordial-runtime/src/android/window.rs()`, `crates/cordial-runtime/src/android/wayland.rs()`, `tools/wl-pointer-holder.c()`

---

### Keyboard Input and Movement-Key Analysis

Keyboard events are translated with modifier state tracking (`META_SHIFT_ON`, `META_ALT_ON`, `META_CTRL_ON`, `META_CAPS_LOCK_ON`) [crates/cordial-runtime/src/android/input.rs:73-78]().

* **Auto-Repeat Handling:** X11 auto-repeat sequences are differentiated from intentional rapid manual key taps by inspecting event queues using `XPeekEvent` alongside detectable auto-repeat configurations [crates/cordial-runtime/src/android/window.rs:76-87]().
* **Function Row & Punctuation:** The key translation map covers standard alphanumeric keys, function rows (`0xffbe..=0xffc9` mapping to `AKEYCODE_F1..F12`), control keys, and common punctuation marks [crates/cordial-runtime/src/android/input.rs:91-133]().

```mermaid
graph TD
  subgraph "Key Event Handling"
    K1["Host Key Press / Release"] --> K2["keysym_to_android"]
    K2 --> K3["Check Modifiers (META_*)"]
    K3 --> K4["XPeekEvent Auto-Repeat Check"]
    K4 --> K5["Deliver KeyEvent to Engine"]
  end

  style K1 fill:none,stroke:#000,stroke-width:1px
  style K2 fill:none,stroke:#000,stroke-width:1px
  style K3 fill:none,stroke:#000,stroke-width:1px
  style K4 fill:none,stroke:#000,stroke-width:1px
  style K5 fill:none,stroke:#000,stroke-width:1px
```
*Figure: Keyboard event analysis and dispatch flow.*

Sources: `crates/cordial-runtime/src/android/input.rs()`, `crates/cordial-runtime/src/android/window.rs()`

---

### Touch Contacts and Gamepad Sticks

* **Touch Contacts:** Touch coordinates are translated into multi-pointer Android `MotionEvent` streams, supporting touch contact tracking across Wayland subsurface viewports.
* **Gamepad Integration:** Gamepads are read from Linux legacy joystick nodes (`/dev/input/js*`) using standard filesystem operations, or via custom mappings configured through `CORDIAL_GAMEPAD_AXES` [crates/cordial-runtime/src/android/gamepad.rs:81-83]() and `CORDIAL_GAMEPAD_TYPE`.
* **Axis & Stick Handling:** Per [ADR-064](adr/ADR-064-a-gamepad-axis-call-is-a-stick-not-an-axis.md), gamepad axis calls are treated as combined stick events rather than independent scalar axes [crates/docs/docs.json:168](). Rumble support is intentionally omitted to avoid silent no-op stubs [crates/cordial-runtime/src/android/gamepad.rs:76-79]().

Sources: `crates/cordial-runtime/src/android/gamepad.rs()`, `docs/controllers.md()`

---

### Development Control Automation Socket (`devctl`)

The development control surface provides a Unix domain socket inside the profile directory (`devctl.sock`) [crates/cordial-runtime/src/devctl.rs:131-136](). It allows automated scripts and CI agents to drive input and query framebuffer states without interacting with host display server protocols or relying on compositor-level hacking tools [crates/cordial-runtime/src/devctl.rs:1-37]().

* **Activation:** Enabled by setting `CORDIAL_DEV_CONTROL=1` [crates/cordial-runtime/src/devctl.rs:139-141]().
* **Command Queue:** Received text instructions are parsed into `Cmd` enum variants and queued safely for execution on the main pump thread [crates/cordial-runtime/src/devctl.rs:44-116]().

```mermaid
graph TD
  subgraph "Automation Client"
    U["External Test Script / CI Agent"]
  end
  subgraph "cordial_runtime::devctl"
    S["UnixListener (devctl.sock)"]
    Q["QUEUE (Mutex<Vec<Cmd>>)"]
    P["Main Pump Thread (drain)"]
  end
  subgraph "Engine Input Natives"
    E["input::pass_* / deliver_*"]
  end
  U -->|Send Instructions| S
  S -->|Push Cmd| Q
  Q -->|Drain per Tick| P
  P --> E

  style U fill:none,stroke:#000,stroke-width:1px
  style S fill:none,stroke:#000,stroke-width:1px
  style Q fill:none,stroke:#000,stroke-width:1px
  style P fill:none,stroke:#000,stroke-width:1px
  style E fill:none,stroke:#000,stroke-width:1px
```
*Figure: Devctl automation command pipeline.*

Supported `Cmd` variants include:
* `Move { x, y }` — Absolute pointer positioning [crates/cordial-runtime/src/devctl.rs:52]()
* `PadConnect { id, gamepad_type }` — Synthesizes a standard layout gamepad [crates/cordial-runtime/src/devctl.rs:54]()
* `PadAxis { id, axis, x, y, z }` — Injects raw gamepad axis events [crates/cordial-runtime/src/devctl.rs:56]()
* `PadButton { id, key, down }` — Injects raw gamepad button events [crates/cordial-runtime/src/devctl.rs:63]()
* `Button { x, y, down, button }` — Mouse button press/release actions [crates/cordial-runtime/src/devctl.rs:64]()
* `Key { down, evdev, modifiers }` — Keyboard key events [crates/cordial-runtime/src/devctl.rs:65]()
* `Text(String)` — Text insertion strings [crates/cordial-runtime/src/devctl.rs:66]()
* `Scroll { x, y, detents }` — Scroll wheel detents [crates/cordial-runtime/src/devctl.rs:67]()
* `Fullscreen(bool)` — Window state control [crates/cordial-runtime/src/devctl.rs:75]()
* `PasteText(String)` / `SetText(String)` — Clipboard text bridging [crates/cordial-runtime/src/devctl.rs:78-81]()
* `Redraw` — Triggers `onSurfaceRedrawNeededNative` live [crates/cordial-runtime/src/devctl.rs:93]()
* `UpdateSurface { app, game }` — Re-delivers surface and platform parameters [crates/cordial-runtime/src/devctl.rs:97]()

Sources: `crates/cordial-runtime/src/devctl.rs()`

---

# Page: Text Input, Editors and Clipboard

# Text Input, Editors and Clipboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-runtime/src/android/clipboard.rs](crates/cordial-runtime/src/android/clipboard.rs)
- [crates/cordial-runtime/src/android/text_geometry.rs](crates/cordial-runtime/src/android/text_geometry.rs)
- [crates/cordial-runtime/src/android/x11_text.rs](crates/cordial-runtime/src/android/x11_text.rs)
- [crates/cordial-runtime/src/linking.rs](crates/cordial-runtime/src/linking.rs)
- [crates/cordial-runtime/src/permissions.rs](crates/cordial-runtime/src/permissions.rs)
- [crates/cordial-shell/src/editor.rs](crates/cordial-shell/src/editor.rs)
- [crates/cordial-shell/src/x11_editor.rs](crates/cordial-shell/src/x11_editor.rs)
- [docs/analysis/voice-dual-response.md](docs/analysis/voice-dual-response.md)
- [docs/releases/v0.15.0.md](docs/releases/v0.15.0.md)
- [native/aaudio_input_callback.cpp](native/aaudio_input_callback.cpp)
- [native/aaudio_input_callback.h](native/aaudio_input_callback.h)
- [native/aaudio_input_callback_test.cpp](native/aaudio_input_callback_test.cpp)
- [native/clipboard.cpp](native/clipboard.cpp)
- [tools/text-entry-check.sh](tools/text-entry-check.sh)
- [tools/text-input-e2e.py](tools/text-input-e2e.py)

</details>



## Purpose and Scope
This wiki page documents Cordial's text input pipeline, graphical text editors, geometry resolution, and clipboard bridging mechanisms. Because Cordial executes Roblox's official Android build natively without running the guest's Java application layer, native Android UI components (such as `android.widget.EditText` or `android.content.ClipboardManager`) are absent. Cordial implements native host-side GTK4/libadwaita editors that overlay focused Roblox `TextBox` elements, along with an X11 override-redirect fallback window strategy, robust text geometry calculation, and message-bus clipboard bridging.

Sources: `crates/cordial-runtime/src/android/clipboard.rs` [crates/cordial-runtime/src/android/clipboard.rs:1-42](), `native/clipboard.cpp` [native/clipboard.cpp:1-50](), `crates/cordial-shell/src/editor.rs` [crates/cordial-shell/src/editor.rs:1-22](), `crates/cordial-shell/src/x11_editor.rs` [crates/cordial-shell/src/x11_editor.rs:1-43]()

---

## 1. GTK Text Editors and `EditorCore` Architecture

Roblox experiences do not render focused `TextBox` contents directly via the game engine swapchain; instead, they expect an external text input source to overlay the canvas and feed text back via `gametextinput` or GameActivity hooks. Cordial satisfies this through `EditorCore`, which manages real `gtk::Text` (single-line) and `gtk::TextView` (multi-line) widgets stripped of their native chrome via custom CSS rules.

```mermaid
title "Text Overlay and Natural Language to Code Entity Pipeline"
graph TD
    UserAction[""User Clicks Roblox TextBox""] --> EngineEvent[""GameEngine showKeyboard""]
    EngineEvent --> NativeInfo[""RawTextBoxInfo Struct""]
    NativeInfo --> ResolverEntity[""Resolver::resolve (text_geometry.rs)""]
    ResolverEntity --> CoreWidget[""EditorCore::new (editor.rs)""]
    CoreWidget --> GtkText[""gtk::Text / gtk::TextView""]
    GtkText --> SyncChange[""connect_changed / adopt_editor_text""]
    SyncChange --> GameInput[""game_activity::text_input""]
```
*Sources: `crates/cordial-shell/src/editor.rs` [crates/cordial-shell/src/editor.rs:49-115](), `crates/cordial-runtime/src/android/text_geometry.rs` [crates/cordial-runtime/src/android/text_geometry.rs:131-154]()*

The editor core applies a transparent stylesheet class (`.cordial-editor`) that removes borders, backgrounds, shadows, and padding, ensuring that the widget seamlessly merges with the emulated Android display area:

| CSS Class / Selector | Target Component | Purpose |
|----------------------|------------------|---------|
| `.cordial-editor` | `gtk::Text` | Strips padding, borders, shadows, and background for single-line inputs. |
| `.cordial-editor-multiline` | `gtk::TextView` & inner text nodes | Removes chrome from multi-line text edit areas. |
| `.cordial-text-fallback` | Fallback container bar | Styled dark pill (`rgba(28, 28, 30, 0.94)`) used when engine geometry is unavailable. |

Sources: `crates/cordial-shell/src/editor.rs` [crates/cordial-shell/src/editor.rs:35-46]()

---

## 2. X11 Override-Redirect Editor Implementation (`X11Editor`)

On Wayland, text editors are embedded as child widgets inside a `GtkFixed` overlaying the engine's `wl_subsurface`. On X11, the engine window is a bare Xlib window created independently of GTK. To prevent window managers from decorating, moving, or mismanaging focus on the editor, Cordial implements an **override-redirect** window strategy ([ADR-062](https://github.com/luohoa97/cordial/blob/main/docs/adr/ADR-062-the-x11-editor-is-an-override-redirect-window.md)).

```mermaid
title "X11 Override-Redirect Flow and Code Mapping"
graph TD
    X11Init[""X11Editor::init (x11_text.rs)""] --> CreateWidget[""X11Editor::new (x11_editor.rs)""]
    CreateWidget --> RealizeWindow[""GTK Window Realisation""]
    RealizeWindow --> SetOverride[""XChangeWindowAttributes (override_redirect=True)""]
    SetOverride --> MoveResize[""XMoveResizeWindow (Position over Box)""]
    MoveResize --> SetFocus[""XSetInputFocus (Capture X Keyboard Focus)""]
    SetFocus --> ForwardKeys[""KeyForward Callback (Escape, F11, Recording)""]
```
*Sources: `crates/cordial-runtime/src/android/x11_text.rs` [crates/cordial-runtime/src/android/x11_text.rs:57-112](), `crates/cordial-shell/src/x11_editor.rs` [crates/cordial-shell/src/x11_editor.rs:1-39]()*

Because core libraries are built on hosts lacking direct X11 link headers, `X11Editor` dynamically resolves all necessary Xlib symbols at runtime using `libc::dlsym` against `RTLD_DEFAULT`:

```rust
// Example symbol loading pattern in crates/cordial-shell/src/x11_editor.rs
fn sym(name: &CStr) -> Result<*mut c_void, String> {
    let p = unsafe { libc::dlsym(libc::RTLD_DEFAULT, name.as_ptr()) };
    if p.is_null() {
        Err(format!("{} is not in this process", name.to_string_lossy()))
    } else {
        Ok(p)
    }
}
```
Sources: `crates/cordial-shell/src/x11_editor.rs` [crates/cordial-shell/src/x11_editor.rs:142-154]()

---

## 3. Text Geometry, Polling and Resolution (`Resolver`)

Determining where to position the text editor requires querying the engine for the active `RawTextBoxInfo`. The engine's geometry responses can be delayed, zeroed during opening animations (such as the search modal), or stale after resizing. Cordial handles this via `Resolver` inside `crates/cordial-runtime/src/android/text_geometry.rs`.

```rust
pub(crate) enum Placed {
    Engine,   // The engine explicitly provided box coordinates.
    Carried,  // Held at the previous box's position during brief layout transitions.
    Fallback, // Positioned in a default lower-third fallback bar.
}
```

The resolver verifies rectangle validity using `info_fits_canvas`, rejecting dimensions that fall outside the active canvas bounds or mismatch canvas scales:

```rust
pub(crate) fn info_fits_canvas(info: &RawTextBoxInfo, (cw, ch): (i32, i32)) -> bool {
    if cw <= 0 || ch <= 0 { return true; }
    const MARGIN: f32 = 8.0;
    info.x >= -MARGIN
        && info.y >= -MARGIN
        && info.x + info.width <= cw as f32 + MARGIN
        && info.y + info.height <= ch as f32 + MARGIN
}
```

Sources: `crates/cordial-runtime/src/android/text_geometry.rs` [crates/cordial-runtime/src/android/text_geometry.rs:20-102]()

---

## 4. Clipboard Bridging and Asymmetric Payloads

Clipboard synchronization between host and guest is asymmetric because the engine does not invoke standard Android `ClipboardManager` classes. Instead, bridging is partitioned into two distinct paths:

1. **Out of Roblox (Engine to Host):** The engine publishes `ExternalContentSharing.setClipboardText` messages across its internal message bus. Cordial's native subscriber (`native/clipboard.cpp`) intercepts this message, extracts the payload JSON, and passes text safely to host clipboard handlers.
2. **Into Roblox (Host to Engine):** Because Android places an `android.widget.EditText` overlay over the GL surface, clipboard paste operations (such as `Ctrl+V`) are processed directly by Cordial's editor widget (`crates/cordial-runtime/src/android/clipboard.rs`), feeding characters into the active field via normal text-input mechanics (`gametextinput`).

```rust
// Payload extraction candidate keys in crates/cordial-runtime/src/android/clipboard.rs
const CANDIDATES: &[&str] = &["content", "text", "value", "clipboardText", "data"];
const MAX_BYTES: usize = 64 * 1024;
```

### Security and Privacy Rule
To protect user privacy (e.g., password managers, private server links), **no clipboard values are ever logged** at any verbosity or behind any flag. Only byte counts, JSON member names, and transfer directions are recorded.

Sources: `crates/cordial-runtime/src/android/clipboard.rs` [crates/cordial-runtime/src/android/clipboard.rs:1-42](), `native/clipboard.cpp` [native/clipboard.cpp:1-50]()

---

# Page: Audio Backends

# Audio Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-shell/src/audio_devices.rs](crates/cordial-shell/src/audio_devices.rs)
- [docs/adr/ADR-023-host-audio-backends.md](docs/adr/ADR-023-host-audio-backends.md)
- [docs/analysis/aaudio-contract.md](docs/analysis/aaudio-contract.md)
- [native/aaudio.cpp](native/aaudio.cpp)
- [native/aaudio.h](native/aaudio.h)
- [native/aaudio_input_test.cpp](native/aaudio_input_test.cpp)
- [native/audio_classes.cpp](native/audio_classes.cpp)
- [native/audio_probe.cpp](native/audio_probe.cpp)
- [native/opensles.cpp](native/opensles.cpp)
- [native/oss_backend.cpp](native/oss_backend.cpp)
- [native/pipewire_backend.cpp](native/pipewire_backend.cpp)
- [native/pipewire_backend.h](native/pipewire_backend.h)
- [native/pipewire_backend_test.cpp](native/pipewire_backend_test.cpp)
- [native/record_tap.h](native/record_tap.h)
- [native/record_tap_test.cpp](native/record_tap_test.cpp)

</details>



This page details Cordial’s audio subsystem (`3.5`), which hosts Roblox’s Android audio stack (`libroblox.so` and FMOD) natively on Linux without emulation. It covers the dynamic PipeWire host backend integration, AAudio and OpenSL ES C++ native emulation layers, Java API class mirrors (`audio_classes.cpp`), input/capture streams, the zero-wait recording tap architecture (ADR-059), and shell-level device configuration.

---

## 1. Host Audio Layer & PipeWire Integration

Cordial routes all guest audio streams through a dynamic, header-optional host abstraction layer. By default and design, **PipeWire** is the primary host backend, while PulseAudio, ALSA, and OSS operate behind a selection seam (`CORDIAL_AUDIO_HOST`) as defined in ADR-023 [docs/adr/ADR-023-host-audio-backends.md:1-11]().

### Dynamic Loading and Fallback Strategy
To ensure that a Cordial binary compiled on a host with full development headers can still execute (silently or with degraded capabilities) on minimal systems lacking PipeWire daemon libraries, `libpipewire-0.3.so.0` is never linked at compile time. Instead, the translation unit resolves every entry point at runtime via `dlopen` and `dlsym` [native/pipewire_backend.cpp:17-23](). 

The `Library` struct caches function pointers upon initialization, converting missing symbols or absent client libraries into clean fallback paths rather than fatal startup aborts [native/pipewire_backend.cpp:69-115](). Inline methods such as `pw_core_add_listener` and `pw_core_sync` compile directly via static headers when `CORDIAL_HAVE_PIPEWIRE` is defined, while object constructors use explicit symbol lookups [native/pipewire_backend.cpp:25-32]().

### Device Enumeration & Sinks
The host backend inspects the active PipeWire session registry to populate device lists without opening active streams [native/pipewire_backend.h:74-80](). The core data structure, `DeviceInfo`, captures nodes directly from global properties without translation layers [native/pipewire_backend.h:43-71]():
* `id`: PipeWire global ID mapped to `AudioDeviceInfo.getId()` [native/pipewire_backend.h:49]().
* `node_name`: Stable routing target (`alsa_output.pci-...`) mapped to `PW_KEY_TARGET_OBJECT` [native/pipewire_backend.h:51]().
* `description`: Human-readable product name used by device pickers [native/pipewire_backend.h:53]().
* `object_path`: SPA plugin prefix identifying the backing driver API [native/pipewire_backend.h:59]().

Output sink re-aiming is handled dynamically mid-game without destroying active `pw_stream` instances or disrupting FMOD mixer buffers [native/pipewire_backend.h:124-134](). By updating `PW_KEY_TARGET_OBJECT` in the session's `default` metadata, streams follow route switches cleanly [native/pipewire_backend.h:124-134]().

### Underrun Protection and Silence Padding
Audio buffers processed in `CallbackStream::process()` are guarded against stale memory playback during scheduling stalls. Unit tests in `pipewire_backend_test.cpp` verify that queue underruns pad destination memory with explicit zero-filled silence (`0x00`) rather than retaining historical buffer contents [native/pipewire_backend_test.cpp:48-66]().

```mermaid
graph TD
    subgraph "Natural Space: Host Audio Engine"
        FMOD["FMOD Audio Mixer"] -->|Push Buffers| PipeWireStream["CallbackStream::process"]
        PipeWireStream -->|Buffer Fill & Underrun Check| FillPcm["fill_pcm() Buffer Padding"]
        FillPcm -->|Clean PCM / Silence| PWServer["PipeWire Server Socket"]
    end

    subgraph "Code Entity Space"
        FMOD -.-> FmodClass["opensles.cpp / aaudio.cpp"]
        PipeWireStream -.-> PwCpp["native/pipewire_backend.cpp"]
        FillPcm -.-> TestCpp["native/pipewire_backend_test.cpp"]
    end
```

Sources: `native/pipewire_backend.cpp`, `native/pipewire_backend.h`, `native/pipewire_backend_test.cpp`, `docs/adr/ADR-023-host-audio-backends.md`.

---

## 2. Android Audio Emulation: AAudio & OpenSL ES

Roblox's native engine (`libroblox.so`) interacts with two distinct Android audio APIs: **AAudio** (preferred by modern versions of FMOD) and **OpenSL ES** (used for lower-level game and UI effects). Cordial implements native C++ shims for both surfaces, routing them directly into PipeWire thread-loops to eliminate JNI overhead and avoid thread-deadlock vulnerabilities [native/aaudio.cpp:1-21](), [native/opensles.cpp:1-29]().

### The AAudio 25-Symbol Contract
Analysis of `libroblox.so` reveals an explicit set of 25 AAudio entry points [docs/analysis/aaudio-contract.md:21-37](). Key architectural discoveries shaping the AAudio shim include:
* **Absence of `AAudioStream_write`**: Playback is entirely callback-driven. The engine registers a data callback (`AAudioStreamBuilder_setDataCallback`), expecting the backend to request frames synchronously [docs/analysis/aaudio-contract.md:40-44]().
* **Format Agnosticism**: The engine does not push format requirements via `setSampleRate` or `setChannelCount`; instead, it queries the stream post-open (`getSampleRate`, `getChannelCount`, `getFormat`) and adapts natively [docs/analysis/aaudio-contract.md:45-49]().
* **The `supportsAAudio()` Gate**: FMOD evaluates `org.fmod.FMOD.supportsAAudio()Z` at startup [docs/analysis/aaudio-contract.md:85-88](). If answered false, FMOD skips AAudio entirely, making support contingent on both native symbol presence and runtime availability checks (`pipewire_available()`) [native/aaudio.cpp:32-34]().

### OpenSL ES Object Model
`libOpenSLES.so` provides the primary interface for game and UI audio through `slCreateEngine`, output mixes, and Android simple buffer queues (`SL_DATALOCATOR_ANDROIDSIMPLEBUFFERQUEUE`) [native/opensles.cpp:6-11](). UUID data symbols (such as `SL_IID_ENGINE`, `SL_IID_PLAY`, `SL_IID_RECORD`) are exported as valid, non-null pointer structures to satisfy dynamic ELF loading requirements without triggering `DT_NEEDED` resolution failures [native/opensles.cpp:12-18]().

```mermaid
graph TD
    subgraph "Natural Space: Guest Audio Routing"
        GuestEngine["libroblox.so (Roblox Guest)"] -->|AAudio Callbacks| AAudioModule["native/aaudio.cpp"]
        GuestEngine -->|OpenSL ES Calls| OpenSLModule["native/opensles.cpp"]
        AAudioModule -->|Direct PCM Stream| PipeWireCore["native/pipewire_backend.cpp"]
        OpenSLModule -->|Direct PCM Stream| PipeWireCore
    end

    subgraph "Code Entity Space"
        AAudioModule -.-> AaudioContract["docs/analysis/aaudio-contract.md"]
        OpenSLModule -.-> Probe["native/audio_probe.cpp"]
        PipeWireCore -.-> Tap["native/record_tap.h"]
    end
```

Sources: `native/aaudio.cpp`, `native/opensles.cpp`, `native/audio_probe.cpp`, `docs/analysis/aaudio-contract.md`.

---

## 3. Audio Class Registrations & Java Bridge

Device enumeration and microphone input surfaces are exposed to the guest VM through managed Java class mirrors implemented in `native/audio_classes.cpp` [native/audio_classes.cpp:1-13](). 

### Device Enumeration via `AudioManager`
Roblox queries `AudioManager.getDevices(int)` to retrieve an array of `AudioDeviceInfo` objects [native/audio_classes.cpp:8-10](). Cordial answers these queries by walking the host's PipeWire registry via `enumerate_devices()`, converting node descriptors into Android-compatible class instances without invoking audio capture [native/audio_classes.cpp:74-81]().

### The Strict Microphone Privacy Rule
To prevent privacy violations (such as persistent microphone indicators lighting up desktop panels when no voice chat is active), Cordial enforces a strict zero-retention invariant:

> **No PipeWire capture stream may exist while Roblox is not actively recording.**

`CaptureStream::close()` completely destroys the underlying `pw_stream` instance rather than merely pausing or muting it [native/audio_classes.cpp:35-45](). Capture streams are instantiated exclusively upon explicit start triggers:
1. `AudioRecord.startRecording()` [native/audio_classes.cpp:49]()
2. `WebRtcAudioRecord.startRecording()` [native/audio_classes.cpp:49]()
3. `SLRecordItf::SetRecordState(SL_RECORDSTATE_RECORDING)` [native/audio_classes.cpp:50]()

On pause, stop, or destruction, the stream is dismantled immediately [native/audio_classes.cpp:50-58]().

Sources: `native/audio_classes.cpp`, `native/pipewire_backend.h`.

---

## 4. Capture, Input Callbacks & Recording Tap

Input streams support both blocking reads and asynchronous callback consumers, bridging microphone signals safely away from realtime audio threads [native/aaudio.cpp:70-92]().

### The ADR-059 Recording Tap Architecture
To record in-game audio without external sound server mixers capturing system-wide notification sounds, Cordial implements a zero-wait recording tap (`native/record_tap.h`) [native/record_tap.h:1-8](). 

```mermaid
graph TD
    subgraph "Natural Space: Audio Interception Pipeline"
        AAudioOut["AAudio / OpenSL Output Streams"] -->|Stream Push| TapPush["tap::push()"]
        TapPush -->|Lock-Free Ring Buffer| RingMem["tap::Source::data (Interleaved Stereo)"]
        RingMem -->|Rate Conversion & Timeline Sync| TapRead["tap::read_mix()"]
        TapRead -->|WAV / Recorder Output| DiskSink["File Recorder / Encoder"]
    end

    subgraph "Code Entity Space"
        TapPush -.-> RecordTapH["native/record_tap.h"]
        TapRead -.-> RecordTest["native/record_tap_test.cpp"]
    end
```

* **Lock-Free Operation**: The audio thread never waits for the recorder. `tap::push()` executes atomic operations and a memcpy into a preallocated ring buffer (`kRingFrames = 32768`). Overflowing chunks are dropped and counted without locking or making system calls [native/record_tap.h:10-18]().
* **Timeline Anchoring**: Pushes are mapped against a steady-clock epoch to maintain synchronization, filling network or scheduling jitter gaps with clean silence [native/record_tap.h:28-40]().
* **Summing Multiple Sources**: FMOD frequently opens multiple concurrent streams. The recording tap sums active sources into a unified stereo float stream (`48000 Hz`, `kOutRate`), handling clipping automatically [native/record_tap.h:20-26](), [native/record_tap_test.cpp:91-106]().

Sources: `native/record_tap.h`, `native/record_tap_test.cpp`, `native/aaudio.cpp`.

---

## 5. Device Selection in the Shell & Runtime

The GTK4/libadwaita launcher (`cordial-shell`) provides users with audio device selection controls [crates/cordial-shell/src/audio_devices.rs:1-15]().

* **Environment Seeding**: The selected output sink is exported to the runtime environment via `CORDIAL_AUDIO_SINK`, populated from the shell's configuration settings [native/pipewire_backend.h:89-92]().
* **Persistence Identifiers**: PipeWire global IDs and localised descriptions are rejected for storage because they renumber on hot-plug or adapt to localized renamings. Instead, stable `node.name` identifiers (e.g., `alsa_output.pci-...`) are persisted as routing targets (`PW_KEY_TARGET_OBJECT`) [native/pipewire_backend.h:100-106]().

Sources: `crates/cordial-shell/src/audio_devices.rs`, `native/pipewire_backend.h`.

---

# Page: Shell and User Interface (cordial-shell)

# Shell and User Interface (cordial-shell)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-shell/src/launch.rs](crates/cordial-shell/src/launch.rs)
- [crates/cordial-shell/src/lib.rs](crates/cordial-shell/src/lib.rs)
- [crates/cordial-shell/src/main.rs](crates/cordial-shell/src/main.rs)
- [crates/cordial-shell/src/settings.rs](crates/cordial-shell/src/settings.rs)
- [crates/cordial-shell/src/shell_config.rs](crates/cordial-shell/src/shell_config.rs)
- [crates/cordial-shell/src/window.rs](crates/cordial-shell/src/window.rs)

</details>



This page provides an overview of `cordial-shell`, the GTK4 and `libadwaita`-based launcher responsible for application entry routing, window management, preferences, and client launch orchestration. 

According to architectural principles (such as [ADR-002](../../../docs/adr/ADR-002-core-shell-and-ui-handoff.md)), the core shell acts as a lightweight bridge—managing the window, the initial launcher canvas (chooser), and a minimal settings fallback—while handing over extended UI responsibilities to user-space plugins at T3 [crates/cordial-shell/src/window.rs:1-8]().

---

## Architecture Overview

The shell binary (`cordial-shell`) is structured around a single-instance `GApplication` model (`io.github.luohoa97.Cordial`) [crates/cordial-shell/src/main.rs:98-103](). It handles CLI flags early (such as diagnostics and doctor checks) before initializing the graphical window hosting system.

```mermaid
graph TD
    subgraph "Natural Language Space: Shell Entry"
        CLI["CommandLineInvocation"]
        App["GApplicationSingleInstance"]
    end

    subgraph "Code Entity Space: cordial-shell"
        Main["crates/cordial-shell/src/main.rs"]
        Win["crates/cordial-shell/src/window.rs"]
        Launch["crates/cordial-shell/src/launch.rs"]
        Cfg["crates/cordial-shell/src/shell_config.rs"]
        Set["crates/cordial-shell/src/settings.rs"]
    end

    CLI -->|"--diagnostics / --doctor"| Main
    CLI -->|"Deep Link URL"| App
    App --> Main
    Main -->|"window::build"| Win
    Win -->|"launch::loader_path"| Launch
    Launch -->|"Spawns"| Run["cordial-run (Runtime)"]
    Cfg --> Set
```
Sources: `crates/cordial-shell/src/main.rs:105-145`, `crates/cordial-shell/src/window.rs:1-15`, `crates/cordial-shell/src/launch.rs:76-96`

---

## 4.1 Application Entry, Window and Launch

The entry point (`main.rs`) parses command-line flags prior to GTK initialization [crates/cordial-shell/src/main.rs:115-145] and sets up single-instance D-Bus forwarding for deep links [crates/cordial-shell/src/main.rs:98-103](). 

The window builder establishes the primary host window (`HostWindow`), embedding the chooser UI, profile switcher, and recovery notices [crates/cordial-shell/src/window.rs:1-42](). When a user initiates a game session, `launch.rs` locates the `cordial-run` loader sibling binary and spawns it as an isolated child process for crash isolation and profile locking compliance under [ADR-012] [crates/cordial-shell/src/launch.rs:36-96]().

For deep technical details, implementation specifics, and session directory management, see [Application Entry, Window and Launch](#4.1).

Sources: `crates/cordial-shell/src/main.rs:98-145`, `crates/cordial-shell/src/window.rs:1-52`, `crates/cordial-shell/src/launch.rs:36-96`

---

## 4.2 Settings, Profiles and Live Configuration

The shell maintains its own preferences via `ShellConfig` stored at `$XDG_CONFIG_HOME/cordial/shell.json` [crates/cordial-shell/src/shell_config.rs:1-18](). Appearance schemes (`Light`, `Dark`, `System`) are dynamically bridged to `libadwaita::StyleManager` and desktop portals [crates/cordial-shell/src/shell_config.rs:31-70]().

The settings fallback UI (`settings.rs`) provides a robust `AdwPreferencesDialog` allowing users to inspect plugin grants, adjust audio outputs, manage Roblox build targets, and recover from broken plugin updates [crates/cordial-shell/src/settings.rs:1-21]().

For deep technical details on instance claims, network egress rules, and live configuration updates, see [Settings, Profiles and Live Configuration](#4.2).

Sources: `crates/cordial-shell/src/settings.rs:1-21`, `crates/cordial-shell/src/shell_config.rs:1-70`

---

## 4.3 FastFlags and Client Settings

FastFlags govern engine behavior and experimental features. The shell manages the import and configuration of flag files (such as `flags.json`), allowing users to migrate settings from alternative launchers like Bloxstrap, Fishstrap, or Sober. 

These configurations are piped into the runtime engine to adjust graphics parameters, gamemodes, and logging channels.

For deep technical details and flag service plumbing, see [FastFlags and Client Settings](#4.3).

Sources: `crates/cordial-shell/src/main.rs:36`

---

## 4.4 WebView and Sign-in

When authentication challenges or in-experience web browsers are invoked, Cordial leverages `WebKitGTK` integration through feature-gated modules [crates/cordial-shell/src/main.rs:59-60](). The native bridge handles sign-in flows, cookie storage via system keyrings, and webview security policies.

For deep technical details on secure credential handling and mocktail-webview helpers, see [WebView and Sign-in](#4.4).

Sources: `crates/cordial-shell/src/main.rs:59-62`, `crates/cordial-shell/src/lib.rs:83-106`

---

## 4.5 Diagnostics, Doctor and Crash Reporting

Troubleshooting utilities are built directly into the core binary. Invoking `cordial-shell --diagnostics` or `cordial-shell --doctor` performs automated environmental checks—including Vulkan device probing, OpenXR/VR validation, X11 session notices, and freeze recovery surveys [crates/cordial-shell/src/main.rs:117-143]().

For deep technical details on crash log capture, crash screens, and Vulkan probing, see [Diagnostics, Doctor and Crash Reporting](#4.5).

Sources: `crates/cordial-shell/src/main.rs:117-143`

---

# Page: Application Entry, Window and Launch

# Application Entry, Window and Launch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-shell/src/browser_account.rs](crates/cordial-shell/src/browser_account.rs)
- [crates/cordial-shell/src/browser_account/profile.rs](crates/cordial-shell/src/browser_account/profile.rs)
- [crates/cordial-shell/src/browser_account/tests.rs](crates/cordial-shell/src/browser_account/tests.rs)
- [crates/cordial-shell/src/cli.rs](crates/cordial-shell/src/cli.rs)
- [crates/cordial-shell/src/deep_link.rs](crates/cordial-shell/src/deep_link.rs)
- [crates/cordial-shell/src/launch.rs](crates/cordial-shell/src/launch.rs)
- [crates/cordial-shell/src/lib.rs](crates/cordial-shell/src/lib.rs)
- [crates/cordial-shell/src/main.rs](crates/cordial-shell/src/main.rs)
- [crates/cordial-shell/src/settings.rs](crates/cordial-shell/src/settings.rs)
- [crates/cordial-shell/src/shell_config.rs](crates/cordial-shell/src/shell_config.rs)
- [crates/cordial-shell/src/window.rs](crates/cordial-shell/src/window.rs)
- [crates/cordial-shell/src/window/browser_join.rs](crates/cordial-shell/src/window/browser_join.rs)
- [docs/adr/ADR-058-partydeck-and-gamescope.md](docs/adr/ADR-058-partydeck-and-gamescope.md)
- [docs/partydeck.md](docs/partydeck.md)
- [docs/releases/v0.9.0.md](docs/releases/v0.9.0.md)
- [packaging/partydeck/Cordial-Flatpak/handler.json](packaging/partydeck/Cordial-Flatpak/handler.json)
- [packaging/partydeck/Cordial/handler.json](packaging/partydeck/Cordial/handler.json)

</details>



## Purpose and Scope

This page details the initialization, window management, and process launch sequence of `cordial-shell`. It covers the entry point in `main.rs`, command-line flag handling, `GApplication` routing and single-instance D-Bus enforcement, shell window construction via `window.rs`, process orchestration of `cordial-run` through `launch.rs`, instance storage layouts under ADR-012/ADR-055, integration with Gamescope and PartyDeck, and deep-link verification pipelines.

Sources:
- `crates/cordial-shell/src/main.rs`
- `crates/cordial-shell/src/window.rs`
- `crates/cordial-shell/src/launch.rs`

---

## CLI Flags and `GApplication` Routing (`main.rs`)

The shell binary (`cordial-shell`) implements a single-instance architecture using GTK's `GApplication` framework tied to the application identifier `io.github.luohoa97.Cordial` [crates/cordial-shell/src/main.rs:103](). 

Before initializing the `GApplication` or displaying any GUI, `main.rs` intercepts command-line arguments to handle diagnostic, probing, and standalone administrative flags [crates/cordial-shell/src/main.rs:117-143](). This design ensures that flags executed over SSH or from shell scripts do not hang waiting for a graphical display server or forward their output to an already running desktop instance.

```mermaid
graph TD
    Start["main()"] --> ReadArgs["std::env::args()"]
    ReadArgs --> CheckDiag{"--diagnostics"}
    CheckDiag -- "Yes" --> RunDiag["diagnostics::report()"]
    CheckDiag -- "No" --> CheckDoc{"--doctor"}
    CheckDoc -- "Yes" --> RunDoc["doctor_run::run()"]
    CheckDoc -- "No" --> CheckImport{"--import-flags"}
    CheckImport -- "Yes" --> RunImport["flag_import::run()"]
    CheckImport -- "No" --> CheckAppID["GApplication Initialization (io.github.luohoa97.Cordial)"]
    CheckAppID --> SingleInstance{"Already Running?"}
    SingleInstance -- "Yes" --> Forward["Forward D-Bus Activation & Exit"]
    SingleInstance -- "No" --> RunUI["Activate Window / Process Deep Link"]
```
*Figure 1: Application entry and argument routing flow in `main.rs`.*

Sources:
- `crates/cordial-shell/src/main.rs`

---

## Shell Window Construction (`window.rs` and `HostWindow`)

Once the `GApplication` activates, `window.rs` constructs the primary interface. The architecture separates core launcher window mechanics from the game canvas hosting layer, leveraging `HostWindow` [crates/cordial-shell/src/window.rs:40]() to unify the shell layout with the rendering target.

Queued deep links and browser authentication handoffs are managed via the `PendingJoin` struct inside `browser_join.rs`, providing an `AdwBanner` widget notification when a launch payload is waiting [crates/cordial-shell/src/window/browser_join.rs:19-50]().

```mermaid
classDiagram
    class Shell {
        +adw::Window window
        +PendingJoin join
        +Rc~RefCell~ShellConfig~~ config
        +queue_join(String url)
        +queue_with_lookup(...)
    }
    class PendingJoin {
        -Rc~RefCell~Option~Rc~String~~~~ url
        -Rc~RefCell~Option~ProfileMatch~~ profile_match
        -adw::Banner banner
        +queue(String url)
        +peek() Option~String~
        +clear()
    }
    class HostWindow {
        +build()
    }
    Shell --> PendingJoin : "manages"
    Shell --> HostWindow : "embeds content"
```
*Code Entity Space: Shell window and pending join data structures.*

Sources:
- `crates/cordial-shell/src/window.rs`
- `crates/cordial-shell/src/window/browser_join.rs`

---

## Launch Orchestration and `cordial-run` (`launch.rs`)

When the user initiates a session from the chooser or via CLI flags, `launch.rs` spawns the underlying engine binary, `cordial-run` [crates/cordial-shell/src/launch.rs:36](). 

To guarantee crash isolation—ensuring that engine faults do not bring down the launcher UI—each client instance runs in a separate child process rather than a background thread [crates/cordial-shell/src/launch.rs:8-15]().

### Loader Resolution
`loader_path()` attempts to locate `cordial-run` as a direct sibling of the current executable (supporting Flatpak and standard cargo layout directories like `/app/bin/` or `target/release/`) before falling back to scanning system `PATH` [crates/cordial-shell/src/launch.rs:76-96]().

### Output Redaction and Instance Tracking
The `Instance` struct tracks the spawned `Child` handle alongside a thread-safe log tail buffer (`Tail`) [crates/cordial-shell/src/launch.rs:111-143](). To prevent sensitive user credentials from leaking into bug reports or crash dumps, log capturing applies `redact()` filters on matching tokens such as `[cookies]` and `[identity]` [crates/cordial-shell/src/launch.rs:128-135]().

Sources:
- `crates/cordial-shell/src/launch.rs`

---

## Session Directories, Profiles, and Instance Isolation (ADR-012 / ADR-055)

Instance storage adheres to ADR-012 (per-profile directory layout) and ADR-055 (`ctl.sock` runtime session endpoints). Prior to spawning `cordial-run`, the launcher allocates runtime directories under the designated profile path. 

Each running client acquires an exclusive file lock (`flock`/`fcntl`) on its profile directory. If a profile is already locked by an active instance, the launcher refuses concurrent access, presenting an instance collision warning.

Sources:
- `crates/cordial-shell/src/launch.rs`
- `crates/cordial-shell/src/window.rs`

---

## Gamescope and PartyDeck Support

Cordial supports headless and multi-instance orchestration compatible with [PartyDeck](https://github.com/partydeck/partydeck) and custom Gamescope sessions [docs/partydeck.md:1-6](). By passing specific CLI flags, the shell bypasses the interactive launcher window and directly boots the specified profile and experience [docs/partydeck.md:49-60]().

| CLI Flag | Argument Type | Description |
| :--- | :--- | :--- |
| `--profile` | `NAME` | Runs the specified profile in isolated mode without registering as the default shell instance [docs/partydeck.md:55](). |
| `--play` | None | Starts Roblox immediately without displaying the launcher UI [docs/partydeck.md:56](). |
| `--place-id` | `N` | Directs the client to join experience `N` directly instead of loading the home interface [docs/partydeck.md:57](). |
| `--fullscreen` | None | Forces the client window to fill the active display output [docs/partydeck.md:58](). |
| `--set` | `KEY=VALUE` | Applies temporary runtime overrides to settings (e.g., `--set present_mode=fifo`) [docs/partydeck.md:59](). |

PartyDeck integration handlers located in `packaging/partydeck/` configure the execution arguments for both native package installs and Flatpak bundles [packaging/partydeck/Cordial/handler.json:1-23](), [packaging/partydeck/Cordial-Flatpak/handler.json:1-23]().

Sources:
- `docs/partydeck.md`
- `packaging/partydeck/Cordial/handler.json`
- `packaging/partydeck/Cordial-Flatpak/handler.json`

---

## Deep Link Handling and Browser Integration (`deep_link.rs`)

Incoming deep links (`roblox-player://` and `roblox://`) registered in the desktop entry file are treated as untrusted input [crates/cordial-shell/src/deep_link.rs:1-12](). The `deep_link::accept()` function validates incoming URIs against strict formatting criteria:

1. **Length Enforcement**: Must not exceed `MAX_LENGTH` (2048 bytes) to prevent resource exhaustion [crates/cordial-shell/src/deep_link.rs:40-45, 91-93]().
2. **ASCII Validation**: Must consist strictly of printable ASCII characters (`0x21..=0x7e`) without unescaped spaces or control characters [crates/cordial-shell/src/deep_link.rs:97-100]().
3. **Scheme Verification**: Must match approved prefixes defined in `SCHEMES` (`roblox-player`, `roblox`) [crates/cordial-shell/src/deep_link.rs:34, 108-110]().

```mermaid
graph TD
    IncomingLink["Raw URI String"] --> LengthCheck{"Length <= 2048?"}
    LengthCheck -- "No" --> Reject["Reject: TooLong"]
    LengthCheck -- "Yes" --> AsciiCheck{"Printable ASCII?"}
    AsciiCheck -- "No" --> Reject2["Reject: NotPrintableAscii"]
    AsciiCheck -- "Yes" --> SchemeCheck{"Scheme in SCHEMES?"}
    SchemeCheck -- "No" --> Reject3["Reject: Scheme"]
    SchemeCheck -- "Yes" --> Accept["Accept & Queue in PendingJoin"]
```
*Figure 2: Deep link validation pipeline executed by `deep_link::accept`.*

Sources:
- `crates/cordial-shell/src/deep_link.rs`

---

# Page: Settings, Profiles and Live Configuration

# Settings, Profiles and Live Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-protocol/Cargo.toml](crates/cordial-protocol/Cargo.toml)
- [crates/cordial-protocol/README.md](crates/cordial-protocol/README.md)
- [crates/cordial-protocol/examples/check_runtime.rs](crates/cordial-protocol/examples/check_runtime.rs)
- [crates/cordial-protocol/src/lib.rs](crates/cordial-protocol/src/lib.rs)
- [crates/cordial-protocol/src/lines.rs](crates/cordial-protocol/src/lines.rs)
- [crates/cordial-protocol/src/msg.rs](crates/cordial-protocol/src/msg.rs)
- [crates/cordial-protocol/src/queue.rs](crates/cordial-protocol/src/queue.rs)
- [crates/cordial-protocol/src/settings.rs](crates/cordial-protocol/src/settings.rs)
- [crates/cordial-protocol/src/socket.rs](crates/cordial-protocol/src/socket.rs)
- [crates/cordial-runtime/src/control.rs](crates/cordial-runtime/src/control.rs)
- [crates/cordial-runtime/src/control/tests.rs](crates/cordial-runtime/src/control/tests.rs)
- [crates/cordial-runtime/src/cookies.rs](crates/cordial-runtime/src/cookies.rs)
- [crates/cordial-runtime/src/identity.rs](crates/cordial-runtime/src/identity.rs)
- [crates/cordial-runtime/src/profile.rs](crates/cordial-runtime/src/profile.rs)
- [crates/cordial-runtime/src/refresh.rs](crates/cordial-runtime/src/refresh.rs)
- [crates/cordial-shell/src/crash.rs](crates/cordial-shell/src/crash.rs)
- [crates/cordial-shell/src/network.rs](crates/cordial-shell/src/network.rs)
- [crates/cordial-shell/src/profile.rs](crates/cordial-shell/src/profile.rs)
- [crates/cordial-shell/src/profile_switcher.rs](crates/cordial-shell/src/profile_switcher.rs)
- [crates/cordial-shell/src/runtime_session.rs](crates/cordial-shell/src/runtime_session.rs)
- [crates/cordial-shell/src/window/browser_join_tests.rs](crates/cordial-shell/src/window/browser_join_tests.rs)
- [docs/adr/ADR-012-profiles-and-instances.md](docs/adr/ADR-012-profiles-and-instances.md)
- [docs/adr/ADR-016-per-profile-network-egress.md](docs/adr/ADR-016-per-profile-network-egress.md)
- [docs/analysis/flag-init.md](docs/analysis/flag-init.md)
- [docs/design/sign-in.md](docs/design/sign-in.md)
- [native/local_storage.cpp](native/local_storage.cpp)

</details>



## Purpose and Scope

This document details the configuration, isolation, network policy, and live runtime control mechanisms in Cordial. It covers the persistent launcher parameters stored in `shell.json`, the architectural separation of *instances* and *profiles* governed by [ADR-012](../../docs/adr/ADR-012-profiles-and-instances.md), per-profile network egress restrictions, and the `cordial.runtime/1` Unix socket protocol that pushes live settings into an active game process without restarts.

Sources: `docs/adr/ADR-012-profiles-and-instances.md:1-125` [docs/adr/ADR-012-profiles-and-instances.md:1-125](), `crates/cordial-shell/src/profile.rs:1-35` [crates/cordial-shell/src/profile.rs:1-35](), `crates/cordial-shell/src/runtime_session.rs:1-31` [crates/cordial-shell/src/runtime_session.rs:1-31]()

---

## 1. Shell Configuration (`shell.json` and `ShellConfig`)

The GTK4/libadwaita launcher (`cordial-shell`) maintains user-level UI preferences and default launch parameters in a persistent configuration structure serialized to disk as `shell.json`. 

Key configuration state managed by `ShellConfig` includes:
- Default build selection (e.g., standard vs. ARM64 guest builds).
- Default active profile name.
- Window geometry and presentation preferences.
- Integration flags for auxiliary tools (such as Wayland/X11 surface embedding and debug overlays).

Sources: `crates/cordial-shell/src/profile_switcher.rs:50-55` [crates/cordial-shell/src/profile_switcher.rs:50-55]()

---

## 2. Profiles and Instances: Architectural Isolation (ADR-012)

Cordial enforces a strict vocabulary and structural boundary defined in [ADR-012](../../docs/adr/ADR-012-profiles-and-instances.md):
- **Instance**: A running Cordial process / window representing an active execution context.
- **Profile**: A dedicated directory holding a single account's Roblox storage (`appData`), plugin sets, flag overrides (`flags.json`), and credential references.

Profiles reside under the XDG data home directory:
```text
$XDG_DATA_HOME/cordial/profiles/<name>/
```
[docs/adr/ADR-012-profiles-and-instances.md:16-18]()

### Advisory Locking and Claiming

To prevent concurrent corruption of login tokens, cookie jars, and local databases, a profile may be held by at most one instance at a time. This is enforced via an advisory non-blocking lock (`LOCK_EX | LOCK_NB`) on an open file descriptor within the profile directory [crates/cordial-shell/src/profile.rs:59-60](), [docs/adr/ADR-012-profiles-and-instances.md:55-58]().

When the launcher spawns a client, it creates a `Claim` structure, holds the advisory lock file, and passes the raw file descriptor to the child process via the environment variable `CORDIAL_PROFILE_LOCK_FD` (`HANDED_LOCK`) [crates/cordial-shell/src/profile.rs:73-81]().

```mermaid
graph TD
    A["ShellLauncher"] -->|"Calls acquire()"| B["ProfileAcquire"]
    B -->|"Obtains flock LOCK_EX|LOCK_NB"| C["ClaimDescriptor"]
    C -->|"Passes fd via CORDIAL_PROFILE_LOCK_FD"| D["CordialClientProcess"]
    D -->|"Adopts fd and restores FD_CLOEXEC"| E["ActiveInstance"]

    subgraph "Code Entity Space"
    B --> F["cordial_shell::profile::acquire"]
    C --> G["cordial_shell::profile::Claim::hand_to"]
    D --> H["cordial_runtime::profile::set_active"]
    E --> I["cordial_shell::profile::claim_for_instance"]
    end
```
*Diagram 1: Profile Initialization and Locking Data Flow bridging natural language concepts to code entities.*

Sources: `crates/cordial-shell/src/profile.rs:36-152` [crates/cordial-shell/src/profile.rs:36-152](), `crates/cordial-runtime/src/profile.rs:1-122` [crates/cordial-runtime/src/profile.rs:1-122](), `docs/adr/ADR-012-profiles-and-instances.md:1-125` [docs/adr/ADR-012-profiles-and-instances.md:1-125]()

---

## 3. Per-Profile Network Egress

To support multi-account isolation and safeguard test accounts from automated waves or IP correlation, Cordial provides per-profile network egress controls [crates/cordial-shell/src/network.rs:1-13]().

Because environment variables like `http_proxy` do not intercept arbitrary UDP traffic (such as Roblox's real-time game transport layer `RtcIoRna`), and network namespaces (`CLONE_NEWNET`) require administrative capabilities (`CAP_NET_ADMIN`) unavailable inside standard unprivileged Flatpak sandboxes, Cordial implements a policy check mechanism:
- A profile can be designated with `Mode::VpnRequired` [crates/cordial-shell/src/network.rs:103-114]().
- Before spawning an instance, the launcher executes a check command defined in the profile's `network.json`.
- If the command exits non-zero (indicating the required VPN or tunnel interface is down), launch is aborted immediately, preventing any accidental leaks over the host's primary route [crates/cordial-shell/src/network.rs:103-114]().

Sources: `crates/cordial-shell/src/network.rs:1-114` [crates/cordial-shell/src/network.rs:1-114](), `docs/adr/ADR-016-per-profile-network-egress.md` [docs/adr/ADR-016-per-profile-network-egress.md]()

---

## 4. Live Settings and the Runtime Session Protocol (`cordial.runtime/1`)

Active instances expose a Unix domain socket control channel inside their session directory:
```text
<profile>/runtime/<session>/ctl.sock
```
[crates/cordial-shell/src/runtime_session.rs:69-76]()

The launcher connects to this socket to establish a persistent session link governed by the `cordial.runtime/1` protocol specification.

### Protocol Mechanics and Safety
- **Trusted vs. Untrusted**: The launcher acts as the trusted client; the runtime is treated as a foreign process. All incoming lines are read through a bounded reader (`LineReader`), validated against schema limits, and malformed frames drop the connection [crates/cordial-shell/src/runtime_session.rs:10-27]().
- **Live Updates (`settings.set`)**: User preference changes made in the launcher (such as frame rate limits, title bar rendering modes, or throttle behaviors) are serialized into [`Update`](../../crates/cordial-protocol/src/settings.rs) objects and pushed across the active link as `settings.set` requests [crates/cordial-protocol/src/settings.rs:1-13]().

```mermaid
graph TD
    A["AdwPreferencesWindow"] -->|"Modifies setting"| B["LauncherSessionLink"]
    B -->|"Encodes request json"| C["UnixSocketCtlSock"]
    C -->|"Delivers line payload"| D["RuntimeControlHandler"]
    D -->|"Applies update in-place"| E["EngineRunningGame"]

    subgraph "Code Entity Space"
    B --> F["cordial_shell::runtime_session::Established"]
    C --> G["cordial_protocol::socket"]
    D --> H["cordial_runtime::control"]
    E --> I["cordial_protocol::settings::Update"]
    end
```
*Diagram 2: Live Configuration Delivery Flow from UI controls to the running game engine.*

Sources: `crates/cordial-shell/src/runtime_session.rs:1-153` [crates/cordial-shell/src/runtime_session.rs:1-153](), `crates/cordial-protocol/src/settings.rs:1-187` [crates/cordial-protocol/src/settings.rs:1-187](), `crates/cordial-runtime/src/control.rs` [crates/cordial-runtime/src/control.rs]()

---

# Page: FastFlags and Client Settings

# FastFlags and Client Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-runtime/Cargo.toml](crates/cordial-runtime/Cargo.toml)
- [crates/cordial-runtime/src/android/capture.rs](crates/cordial-runtime/src/android/capture.rs)
- [crates/cordial-runtime/src/client_settings.rs](crates/cordial-runtime/src/client_settings.rs)
- [crates/cordial-runtime/src/flags.rs](crates/cordial-runtime/src/flags.rs)
- [crates/cordial-runtime/src/gamemode.rs](crates/cordial-runtime/src/gamemode.rs)
- [crates/cordial-runtime/src/lib.rs](crates/cordial-runtime/src/lib.rs)
- [crates/cordial-runtime/src/live_settings.rs](crates/cordial-runtime/src/live_settings.rs)
- [crates/cordial-shell/Cargo.toml](crates/cordial-shell/Cargo.toml)
- [crates/cordial-shell/examples/frame_scope_probe.rs](crates/cordial-shell/examples/frame_scope_probe.rs)
- [crates/cordial-shell/src/live.rs](crates/cordial-shell/src/live.rs)
- [docs/adr/ADR-044-settings-reach-a-running-game.md](docs/adr/ADR-044-settings-reach-a-running-game.md)
- [docs/fastflags.md](docs/fastflags.md)

</details>



## Purpose and Scope
This document details the technical implementation of Cordial's FastFlag configuration framework, remote client-settings document ingestion, compatibility imports from alternative launchers (Bloxstrap, Fishstrap, Sober), engine plumbing mechanics, and GameMode integration. It covers how flat JSON overrides are layered with strict provenance guarantees, how Roblox's compressed configuration streams are fetched and cached, and how dynamic flags are re-applied across engine refreshes.

Sources:
- `crates/cordial-runtime/src/lib.rs:30-45`
- `crates/cordial-runtime/src/flags.rs:1-67`
- `crates/cordial-runtime/src/client_settings.rs:1-65`

---

## 1. Layered FastFlag Architecture and Provenance

Cordial implements a multi-layered FastFlag resolution pipeline that prevents plugins or external tooling from silently overriding explicit user choices. Each distinct configuration source owns its storage layer, and resolution happens in a deterministic precedence order where the user's per-profile file always wins.

```text
<profile>/flags.json                                user      (wins)
~/.local/share/cordial/plugins/<id>/flags.json      plugin
Performance mode worker-pool tables                 performance
Frame rate limit settings                           frame-rate-limit
Cordial's built-in defaults                         builtin
Roblox client-settings document                     base
```

The provenance of each flag value is tracked using the `Source` enum (`[crates/cordial-runtime/src/flags.rs:70-100]()`), which distinguishes between `User`, `Plugin(String)`, `Builtin`, `Performance`, and `FrameRateLimit`. 

When flags are resolved, `crates/cordial-runtime/src/flags.rs` constructs a `Resolved` struct (`[crates/cordial-runtime/src/flags.rs:115-121]()`) recording the winning value, its source, and a vector of overridden alternative sources (`overridden: Vec<(Source, String)>`). This provides full diagnostics when conflicting plugins attempt to set identical flags.

```mermaid
title "FastFlag Resolution Data Flow"
graph TD
    A["RobloxBaseDocument"] --> B["LayerBuiltin"]
    B --> C["LayerPerformance"]
    C --> D["LayerFrameRateLimit"]
    D --> E["LayerPlugins"]
    E --> F["LayerUser"]
    F --> G["ResolvedFlagsRegistry"]
    G --> H["EngineNativeInitialization"]

    subgraph "Provenance Tracking"
        E -->|Track ID| I["Source::Plugin"]
        F -->|Explicit Override| J["Source::User"]
    end
```

Sources:
- `crates/cordial-runtime/src/flags.rs:1-128`
- `docs/fastflags.md:85-108`

---

## 2. Roblox Client Settings Document Ingestion

The base layer of the FastFlag system originates from Roblox's configuration CDN. Rather than relying on hardcoded defaults, Cordial fetches the compressed application configuration stream directly.

The engine itself executes a `DynamicFastVariableReloader` that queries `GoogleAndroidApp.zst` (`[crates/cordial-runtime/src/client_settings.rs:106-107]()`). Cordial mirrors this behavior by downloading and caching the zstd-compressed JSON document from `https://clientsettingscdn.roblox.com/v2/settings-compressed/application/GoogleAndroidApp.zst` (`[crates/cordial-runtime/src/client_settings.rs:106-107]()`).

```mermaid
title "Client Settings Ingestion Pipeline"
graph TD
    A["ClientSettingsWorker"] -->|HTTP GET| B["GoogleAndroidApp.zst"]
    B --> C["ZstdDecoder"]
    C --> D["ParsedApplicationSettingsJSON"]
    D --> E["CacheFileStorage"]
    E --> F["NativeGLInterface::nativeInitClientSettings"]
```

The cached document is persisted in the user's cache directory (`[crates/cordial-runtime/src/client_settings.rs:116-122]()`) subject to a maximum age threshold (`MAX_AGE`, `[crates/cordial-runtime/src/client_settings.rs:114]`). 

During engine startup, the raw JSON string is passed to `nativeInitClientSettings` (`[crates/cordial-runtime/src/client_settings.rs:34-36]()`). Experiments establish that a return value of `0` indicates successful parsing of the `applicationSettings` root object, while non-zero values signal configuration rejection.

Sources:
- `crates/cordial-runtime/src/client_settings.rs:1-124`
- `docs/analysis/flag-init.md`

---

## 3. Flag Service Plumbing into the Engine & Reapplication

FastFlags are split into two distinct lifecycle families with different implications for persistence and dynamic updates:
1. **Static Flags (`FFlag`, `FInt`, `FString`)**: Read once during engine startup. Altering these requires a full process restart (`[crates/cordial-runtime/src/flags.rs:45-49]()`).
2. **Dynamic Flags (`DFFlag`, `DFInt`, `DFString`)**: Evaluated at startup and re-read periodically by the engine's internal reloader (`[crates/cordial-runtime/src/flags.rs:49-59]()`).

Because Roblox's background reloader periodically fetches fresh settings from the CDN (approximately every two minutes) and overwrites dynamic overrides, Cordial employs a flag re-application daemon (`crates/cordial-runtime/src/flag_reapply.rs`). Once the engine log indicates that a refresh cycle has completed, `flag_reapply` injects the layered overrides back into the engine state (`[crates/cordial-runtime/src/flags.rs:60-66]()`, `[docs/fastflags.md:76-83]()`).

Sources:
- `crates/cordial-runtime/src/flags.rs:44-67`
- `docs/adr/ADR-051-overrides-are-reapplied-after-the-engines-refresh.md`

---

## 4. Import from Bloxstrap, Fishstrap, and Sober

Cordial maintains compatibility with external flag configuration schemas used by ecosystem tools like Bloxstrap and Fishstrap:
- **Format Equivalence**: Flags are stored as a flat JSON dictionary mapping string keys to scalar values (`bool`, integer, or string) (`[crates/cordial-runtime/src/flags.rs:129-135]()`).
- **Type Coercion**: Because Roblox internally stores all configurations as strings, Cordial's parser automatically converts numeric and boolean types without requiring strict quoting in user-edited files (`[crates/cordial-runtime/src/flags.rs:132-134]()`).
- **Migration of Legacy Overrides**: To prevent regressions when upgrading profiles, legacy global flag configurations located at `~/.config/cordial/flags.json` are automatically migrated to per-profile directories (`~/.local/share/cordial/profiles/<profile>/flags.json`) pursuant to `ADR-013` (`[crates/cordial-runtime/src/flags.rs:25-33]()`, `[docs/fastflags.md:107]`).

Sources:
- `crates/cordial-runtime/src/flags.rs:25-43`
- `docs/fastflags.md:14-52`

---

## 5. GameMode Integration (`gamemode.rs`)

Performance optimization in Cordial includes direct integration with Feral Interactive's `gamemoded` daemon over the D-Bus session bus (`[crates/cordial-runtime/src/gamemode.rs:1-15]`).

```mermaid
title "GameMode D-Bus Data Flow"
graph TD
    A["CordialRuntimeStartup"] -->|Check CORDIAL_GAMEMODE| B["GameModeController"]
    B -->|Session Bus Connect| C["com.feralinteractive.GameMode"]
    C -->|RegisterGame pid| D["DaemonPerformanceGovernor"]
    E["LiveSettingsUpdate"] -->|Toggle On/Off| B
    B -->|UnregisterGame pid| D
```

### Key Behavioral Characteristics:
- **Non-blocking Absence**: Because many host distributions lack `gamemoded`, initialization failures are intercepted, logged as a single diagnostic warning, and gracefully bypassed to ensure game launches never fail due to missing optional system daemons (`[crates/cordial-runtime/src/gamemode.rs:11-16]`).
- **Dynamic Re-registration**: As specified in `ADR-044`, GameMode registration is tied to the process PID and can be toggled dynamically at runtime via the session control protocol (`[crates/cordial-runtime/src/gamemode.rs:21-25]()`, `[crates/cordial-runtime/src/live_settings.rs:71-74]()`).
- **Environment Override**: Setting `CORDIAL_GAMEMODE=0` or `off` disables the integration entirely for comparative performance benchmarking (`[crates/cordial-runtime/src/gamemode.rs:17-20]`).

Sources:
- `crates/cordial-runtime/src/gamemode.rs:1-100`
- `crates/cordial-runtime/src/live_settings.rs:71-74`

---

# Page: WebView and Sign-in

# WebView and Sign-in

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-runtime/src/webview.rs](crates/cordial-runtime/src/webview.rs)
- [crates/cordial-shell/examples/webauthn_probe.rs](crates/cordial-shell/examples/webauthn_probe.rs)
- [crates/cordial-shell/src/secrets/keyring.rs](crates/cordial-shell/src/secrets/keyring.rs)
- [crates/cordial-shell/src/secrets/tests.rs](crates/cordial-shell/src/secrets/tests.rs)
- [crates/cordial-shell/src/webview.rs](crates/cordial-shell/src/webview.rs)
- [crates/cordial-shell/src/webview_policy.rs](crates/cordial-shell/src/webview_policy.rs)
- [docs/adr/ADR-063-sign-in-challenge-windows-get-the-native-bridge.md](docs/adr/ADR-063-sign-in-challenge-windows-get-the-native-bridge.md)
- [docs/analysis/webview-surface.md](docs/analysis/webview-surface.md)
- [docs/status.md](docs/status.md)
- [third_party/mocktail-webview/LICENSE](third_party/mocktail-webview/LICENSE)
- [third_party/mocktail-webview/README.md](third_party/mocktail-webview/README.md)
- [third_party/mocktail-webview/mocktail_webview_helper.cc](third_party/mocktail-webview/mocktail_webview_helper.cc)
- [third_party/mocktail-webview/roblox_web_view_bridge.cc](third_party/mocktail-webview/roblox_web_view_bridge.cc)
- [third_party/mocktail-webview/webview_helper_launcher.cc](third_party/mocktail-webview/webview_helper_launcher.cc)
- [third_party/mocktail-webview/webview_helper_policy.cc](third_party/mocktail-webview/webview_helper_policy.cc)
- [third_party/mocktail-webview/webview_helper_policy.h](third_party/mocktail-webview/webview_helper_policy.h)
- [third_party/mocktail-webview/webview_roblox_cookie.cc](third_party/mocktail-webview/webview_roblox_cookie.cc)

</details>



This page details the implementation of Cordial's in-experience browser subsystem, webview navigation policies, native bridge communication for sign-in and two-step verification challenges, provenance integration with `mocktail-webview`, and cookie/keyring persistence.

---

## 1. Architecture of the In-Experience Web Window

Roblox embeds web views directly inside the client to manage account settings, Robux purchases, the sign-in flow, and security verification challenges. Without an active handler for these requests, related buttons fail silently with no logs or visible windows [crates/cordial-shell/src/webview.rs:1-6]().

Cordial implements this browser using WebKitGTK and libadwaita within the primary application process. Rather than spawning a separate top-level window—which causes stacking conflicts with the engine's Vulkan canvas—the web view is presented as an `AdwDialog` attached directly to the main client window [crates/cordial-shell/src/webview.rs:14-25]().

To prevent the engine's Wayland subsurface from compositing over and obscuring the dialog, runtime subsurface management temporarily lowers the engine canvas whenever an `AdwDialog` is active [crates/cordial-shell/src/webview.rs:26-42](). Unlike upstream mocktail—which relies on a separate `posix_spawn`ed helper process because its C++/SDL3 engine lacks GTK—Cordial runs in-process because GTK4 and libadwaita are already integrated for window hosting per ADR-011 [crates/cordial-shell/src/webview.rs:44-68](). Content isolation is delegated to WebKitGTK's native multi-process architecture (`WebKitWebProcess` and `WebKitNetworkProcess`) [crates/cordial-shell/src/webview.rs:70-87]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["InExperienceBrowserWindow"]
        B["WebKitSandboxProcesses"]
        C["DialogHostContainer"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        D["cordial_shell::webview::open"]
        E["webkit6::WebKitWebView"]
        F["libadwaita::AdwDialog"]
    end
    A --> D
    B --> E
    C --> F
    D --> F
    E --> F
```

Sources: `crates/cordial-shell/src/webview.rs:1-118`, `third_party/mocktail-webview/README.md:1-80`

---

## 2. WebView Policy and Security Rules

Because sign-in and payment take place within the web window, security validation is strictly enforced before any URL is loaded or any bridge command is executed [crates/cordial-shell/src/webview.rs:88-99](). 

The security policy module evaluates every navigation attempt against strict criteria [crates/cordial-shell/src/webview_policy.rs:1-43]():
1. **Navigation Authorization (`evaluate`)**: Ensures the URI uses the `https` scheme, contains a non-empty host, lacks userinfo components (preventing host confusion attacks like `https://www.roblox.com@evil.example/`), and uses either default or standard ports (`443`) [crates/cordial-shell/src/webview_policy.rs:97-130](). `about:blank` is explicitly permitted for initial loading states [crates/cordial-shell/src/webview_policy.rs:98-105]().
2. **Privileged Bridge Access (`is_roblox_host`)**: Grants access to the engine's native bridge only if the hostname is strictly `roblox.com` or a valid subdomain (preventing suffix spoofing on domains like `notroblox.com`) [crates/cordial-shell/src/webview_policy.rs:75-90,125]().
3. **Payload Boundaries (`bridge_message_acceptable`)**: Caps incoming bridge commands at `64 KiB` (`MAX_BRIDGE_COMMAND_BYTES`) to protect against memory exhaustion attacks from compromised or malicious pages [crates/cordial-shell/src/webview_policy.rs:132-152]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["NavigationRequest"]
        B["UriSchemeAndHostValidator"]
        C["PrivilegedBridgeBroker"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        D["cordial_shell::webview_policy::evaluate"]
        E["cordial_shell::webview_policy::is_roblox_host"]
        F["cordial_shell::webview_policy::bridge_message_acceptable"]
    end
    A --> D
    B --> E
    C --> F
    D --> E
```

Sources: `crates/cordial-shell/src/webview_policy.rs:1-163`

---

## 3. Native Bridge and Sign-in Challenges (ADR-063)

Sign-in flows utilizing two-step verification previously stalled or failed with "Something went wrong" because web views defaulted to desktop User-Agent strings (`ROBLOX Windows App ... Desktop Hybrid()`), causing the page's JavaScript bridge (`Roblox.Hybrid.Bridge.isNative`) to evaluate as `false` [docs/adr/ADR-063-sign-in-challenge-windows-get-the-native-bridge.md:1-16]().

Under ADR-063, challenge windows and security checks (such as `OPEN_CAPTCHA_VIEW` or `ChallengeHybridWebView`) are injected with an Android hybrid User-Agent (`ROBLOX Android App ... Tablet Hybrid()`) [docs/adr/ADR-063-sign-in-challenge-windows-get-the-native-bridge.md:16-22](). This forces `is_native` to `true`, enabling the page to route commands through `window.__globalRobloxAndroidBridge__.executeRoblox` which Cordial forwards to the engine [docs/adr/ADR-063-sign-in-challenge-windows-get-the-native-bridge.md:16]().

Each window logs bridge commands (`Module.function`), path types, and native bridge status to assist in diagnosing verification stalls [docs/adr/ADR-063-sign-in-challenge-windows-get-the-native-bridge.md:24]().

Sources: `docs/adr/ADR-063-sign-in-challenge-windows-get-the-native-bridge.md:1-33`

---

## 4. Provenance and Reference: The `mocktail-webview` Integration

Cordial vendors selected reference files from upstream `mocktail` under `third_party/mocktail-webview/` in compliance with Apache-2.0 [third_party/mocktail-webview/README.md:1-10](). 

These files are not compiled into Cordial binaries; instead, they serve as a structural reference for handling Roblox-specific web protocols, cookie persistence models (`SecureWebViewRobloxCookie`), and JavaScript bridge semantics [third_party/mocktail-webview/README.md:11-23](). Architectural divergences—such as Cordial's in-process `AdwDialog` versus mocktail's separate process helper—are documented to maintain clear attribution and provenance [third_party/mocktail-webview/README.md:24-48]().

Sources: `third_party/mocktail-webview/README.md:1-80`, `third_party/mocktail-webview/webview_roblox_cookie.cc:1-74`

---

## 5. Secrets, Keyring, and Cookie Management

Session cookies (such as `.ROBLOSECURITY`) and identity tokens are stored securely to maintain login state across application restarts [status.md:25]().

Keyring interactions are mediated through `zbus` on a dedicated background thread (`cordial-secrets`) to prevent blocking the main GTK event loop or engine threads if the desktop keyring daemon hangs [crates/cordial-shell/src/secrets/keyring.rs:104-121](). 

Key implementation details include:
- **Timeout Protection**: If a keyring call exceeds `CALL_TIMEOUT`, a `WEDGED` atomic flag is set to prevent repeated blocking retries, gracefully falling back to encrypted file storage [crates/cordial-shell/src/secrets/keyring.rs:15-28,136-146]().
- **File Fallback and Permissions**: When keyring storage is unavailable or configured off (`Store::File`), session data is written atomically using temporary files with strict file permissions (`0600`) to prevent unauthorized access [crates/cordial-shell/src/secrets/tests.rs:105-140]().
- **Secure Erase**: Deleting session data overwrites file contents prior to unlinking (`erase`), ensuring sensitive authentication tokens do not persist on disk blocks [crates/cordial-shell/src/secrets/tests.rs:155-166]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["DesktopKeyringService"]
        B["AtomicFileStorageBackend"]
        C["CredentialSanitization"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        D["cordial_shell::secrets::keyring::worker"]
        E["cordial_shell::secrets::save"]
        F["cordial_shell::secrets::erase"]
    end
    A --> D
    B --> E
    C --> F
    D --> E
```

Sources: `crates/cordial-shell/src/secrets/keyring.rs:1-315`, `crates/cordial-shell/src/secrets/tests.rs:1-316`

---

# Page: Diagnostics, Doctor and Crash Reporting

# Diagnostics, Doctor and Crash Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/broken_feature.yml](.github/ISSUE_TEMPLATE/broken_feature.yml)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature.yml](.github/ISSUE_TEMPLATE/feature.yml)
- [.github/ISSUE_TEMPLATE/finding.yml](.github/ISSUE_TEMPLATE/finding.yml)
- [.github/ISSUE_TEMPLATE/roblox_update.yml](.github/ISSUE_TEMPLATE/roblox_update.yml)
- [.github/SUPPORT.md](.github/SUPPORT.md)
- [crates/cordial-shell/build.rs](crates/cordial-shell/build.rs)
- [crates/cordial-shell/src/build_remote.rs](crates/cordial-shell/src/build_remote.rs)
- [crates/cordial-shell/src/diagnostics.rs](crates/cordial-shell/src/diagnostics.rs)
- [crates/cordial-shell/src/doctor.rs](crates/cordial-shell/src/doctor.rs)
- [crates/cordial-shell/src/doctor_run.rs](crates/cordial-shell/src/doctor_run.rs)
- [crates/cordial-shell/src/freeze_recovery.rs](crates/cordial-shell/src/freeze_recovery.rs)
- [crates/cordial-shell/src/freeze_recovery/fixtures/frozen.log](crates/cordial-shell/src/freeze_recovery/fixtures/frozen.log)
- [crates/cordial-shell/src/freeze_recovery/fixtures/healthy.log](crates/cordial-shell/src/freeze_recovery/fixtures/healthy.log)
- [crates/cordial-shell/src/freeze_recovery/tests.rs](crates/cordial-shell/src/freeze_recovery/tests.rs)
- [crates/cordial-shell/src/gamescope.rs](crates/cordial-shell/src/gamescope.rs)
- [crates/cordial-shell/src/report.rs](crates/cordial-shell/src/report.rs)
- [crates/cordial-shell/src/version.rs](crates/cordial-shell/src/version.rs)
- [crates/cordial-shell/src/vr.rs](crates/cordial-shell/src/vr.rs)
- [crates/cordial-shell/src/vulkan_probe.rs](crates/cordial-shell/src/vulkan_probe.rs)
- [crates/cordial-shell/src/window/browser_lifecycle_tests.rs](crates/cordial-shell/src/window/browser_lifecycle_tests.rs)
- [crates/cordial-shell/src/x11_notice.rs](crates/cordial-shell/src/x11_notice.rs)
- [docs/adr/ADR-045-one-report-screen-outside-settings.md](docs/adr/ADR-045-one-report-screen-outside-settings.md)
- [docs/analysis/crash-trace.md](docs/analysis/crash-trace.md)
- [docs/doctor.md](docs/doctor.md)
- [packaging/version.sh](packaging/version.sh)

</details>



## Purpose and Scope

This page documents Cordial's diagnostic infrastructure, system health evaluation tools ("The Doctor"), hardware and runtime probes (Vulkan and VR OpenXR), backend notices, freeze recovery mechanisms, and crash reporting screens. Cordial isolates diagnostic data collection to ensure reports are both actionable for maintainers and completely stripped of sensitive personal information (such as user paths, account tokens, and hostnames). 

Sources: [crates/cordial-shell/src/diagnostics.rs:1-53](), [crates/cordial-shell/src/doctor.rs:1-31]()

---

## 1. Diagnostics Text Generation

The diagnostics block is a single multi-line string generated by `crates/cordial-shell/src/diagnostics.rs` designed to be pasted directly into GitHub issues. It records critical version data, packaging formats, and operating system identifiers without exposing local security tokens or personal directory names.

### Key Implementation Details
* **Install Method Detection (`install_method`)**: Automatically detects how Cordial was deployed by inspecting environment markers and executable paths [crates/cordial-shell/src/diagnostics.rs:62-132]. It checks for Flatpak (`/.flatpak-info`), AppImage (`APP_ID` or environment), local Cargo checkouts (`/target/`), Nix stores (`/nix/store/`), and queries package managers (`dpkg -S`, `rpm -qf`, `pacman -Qo`) [crates/cordial-shell/src/diagnostics.rs:65-116].
* **Privacy Controls**: Excludes home directory absolute paths (which often contain real names), user session tokens, and account usernames [crates/cordial-shell/src/diagnostics.rs:17-22]. Machine hostnames via `uname -a` are included as a calculated trade-off for kernel/architecture triage, leaving it transparent for the user to edit [crates/cordial-shell/src/diagnostics.rs:24-28].
* **Deliberate Omissions**: Omits a separate engine version line to avoid expensive scans over the 118 MB `libroblox.so` binary, and omits audio backend guesses since sound sinks do not reflect the client's internal audio initialization (`PipeWire`, `PulseAudio`, `ALSA`, `OSS`) [crates/cordial-shell/src/diagnostics.rs:30-45].

Sources: [crates/cordial-shell/src/diagnostics.rs:1-132]()

---

## 2. The Doctor Framework and CLI

The doctor subsystem evaluates host conditions that could prevent Roblox or Cordial from launching properly. It uses a structured array of checks comprising levels (`Ok`, `Info`, `Warn`, `Fail`), a description (`what`), and a remediation guide (`fix`) [crates/cordial-shell/src/doctor.rs:47-77].

### Architecture and Execution Flow
The doctor runner splits duties between pure machine checks (`cordial_shell::doctor::machine`) and launcher-state checks (`cordial_shell::doctor_run::checks`), allowing `cordial --doctor` to execute from the command line before any `GApplication` context is initialized [crates/cordial-shell/src/doctor.rs:24-26, crates/cordial-shell/src/doctor_run.rs:22-32].

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["CLI Doctor Command"] --> B["Evaluate Machine Environment"]
        A --> C["Inspect Roblox Store Entries"]
        B --> D["Check Vulkan & GPU"]
        B --> E["Check VR OpenXR Runtimes"]
    end
    subgraph "Code Entity Space"
        A --> F["cordial_shell::doctor_run::run"]
        F --> G["cordial_shell::doctor_run::checks"]
        G --> H["cordial_shell::doctor::machine"]
        G --> I["cordial_shell::vr::Readiness::gather"]
        H --> J["cordial_shell::vulkan_probe::probe"]
    end
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [crates/cordial-shell/src/doctor.rs:1-170](), [crates/cordial-shell/src/doctor_run.rs:22-45](), [docs/doctor.md:1-54]()

---

## 3. Vulkan Probe and VR Verification

### Vulkan Interprocess Probe (`vulkan_probe.rs`)
Directly calling Vulkan initialization functions in the main launcher process risks crashing or hanging the entire UI if a host GPU driver is corrupted. Cordial mitigates this by spawning a child process running `--vulkan-probe` with a strict timeout (`VULKAN_PROBE_LIMIT`) [crates/cordial-shell/src/doctor.rs:44-45, crates/cordial-shell/src/vulkan_probe.rs:12-18].
* **FFI Surface**: Manually resolves `vkCreateInstance`, `vkEnumeratePhysicalDevices`, `vkGetPhysicalDeviceProperties2`, and `vkDestroyInstance` via `dlopen` on `libvulkan.so.1` [crates/cordial-shell/src/vulkan_probe.rs:19-27].
* **Device Classification**: Identifies integrated, discrete, virtual, and software renderers (`Kind::Cpu` for `llvmpipe`, `SwiftShader`, `lavapipe`), issuing a warning if only a CPU fallback is available [crates/cordial-shell/src/vulkan_probe.rs:33-53, docs/doctor.md:33].

### VR OpenXR Readiness (`vr.rs`)
For XR play modes, Cordial reads OpenXR runtime manifests across XDG configuration paths and Flatpak containers (such as WiVRn) without altering the active host system configuration [crates/cordial-shell/src/vr.rs:1-17, 98-115].
* **Read-Only Inspection**: Evaluates `Places::of_this_machine()` to locate active OpenXR runtime JSON files (`openxr/1/active_runtime.json`) without writing or forcing daemon states [crates/cordial-shell/src/vr.rs:76-105, 146-150].

Sources: [crates/cordial-shell/src/vulkan_probe.rs:1-156](), [crates/cordial-shell/src/vr.rs:1-105](), [docs/doctor.md:26-42]()

---

## 4. X11 Notice and Backend Warnings

Cordial prioritizes Wayland as its primary display backend, treating X11 as a fallback mode with known robustness limitations (ADR-024) [crates/cordial-shell/src/x11_notice.rs:1-16].

* **Backend Resolution (`uses_x11`)**: The launcher and doctor share a pure function that determines whether the guest game runs on X11 [crates/cordial-shell/src/doctor.rs:148-150, crates/cordial-shell/src/x11_notice.rs:35-38]:
  $$\text{UsesX11} = \texttt{CORDIAL\_X11} \lor \neg \texttt{WAYLAND\_DISPLAY}$$
* **UI Banner**: When X11 mode is active, an `AdwBanner` is revealed at the top of the launcher window, offering a direct action button (`win.report`) targeting the diagnostic report screen [crates/cordial-shell/src/x11_notice.rs:20-28, 58-66].

Sources: [crates/cordial-shell/src/x11_notice.rs:1-66]()

---

## 5. Freeze Recovery and Crash Analysis

### Game-Thread Crash Analysis (`docs/analysis/crash-trace.md`)
Deep reverse-engineering of Roblox engine crashes reveals that game-thread faults frequently originate from uninitialized or zeroed JNI environments inside core app-bridge structures [docs/analysis/crash-trace.md:1-50].
* **Faulting Object**: Identified via RTTI vtable inspection as `SingleSurfaceAppImpl`, which expects a valid `JNIEnv*` pointer at offset `+0x400` [docs/analysis/crash-trace.md:5-18].
* **Root Cause Investigation**: Hardware watchpoint tracing shows that `nativeAppBridgeV2InitWithParams` allocates and zero-initializes memory blocks containing the bridge object, but lacks a corresponding non-zero store to populate the `JNIEnv` pointer before game-thread invocation [docs/analysis/crash-trace.md:61-82].

### Freeze Recovery
Cordial includes boot/runtime freeze detection logic (`freeze_recovery.rs`) to survey hanging engine instances (such as deadlocks in `vkAcquireNextImageKHR`) and guide users back to stable launcher states.

Sources: [docs/analysis/crash-trace.md:1-124](), [crates/cordial-shell/src/freeze_recovery.rs:1]()

---

## 6. Report Screen and Log Export

The report screen (`report.rs`) consolidates diagnostics, doctor checks, log archival, and issue tracker redirection into a dedicated libadwaita dialog window [crates/cordial-shell/src/report.rs:1-15].

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Clicks 'Report a Problem'"] --> B["Open adw::Dialog Window"]
        B --> C["Render Diagnostics Text & Checks"]
        C --> D["User Clicks 'Save Logs .zip'"]
    end
    subgraph "Code Entity Space"
        B --> E["cordial_shell::report::build"]
        C --> F["cordial_shell::diagnostics::report"]
        C --> G["cordial_shell::doctor_run::checks"]
        D --> H["cordial_shell::report::save_logs"]
        H --> I["gtk::gio::spawn_blocking"]
        I --> J["cordial_shell::log_export::export"]
    end
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

### Log Archival Pipeline (`log_export.rs`)
* **Background Worker**: Log collection runs asynchronously via `gtk::gio::spawn_blocking` to prevent UI thread lockups when reading multi-megabyte engine logs and querying `coredumpctl` [crates/cordial-shell/src/report.rs:78-93].
* **Sanitization**: Automatically strips cookies, authorization tokens, link query strings, user IDs, names, and typed text from collected logs before packaging them into `cordial-logs.zip` [crates/cordial-shell/src/report.rs:66-70].
* **Fork-Aware Issue Redirection (`issues_target`)**: Inspects repository provenance via `version::Origin`. If built from an unofficial fork, it redirects the issue creation link to the fork's specific repository URL [crates/cordial-shell/src/report.rs:39-54].

Sources: [crates/cordial-shell/src/report.rs:1-151]()

---

# Page: Roblox Build Acquisition and Updates

# Roblox Build Acquisition and Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-shell/src/download_progress.rs](crates/cordial-shell/src/download_progress.rs)
- [crates/cordial-shell/src/install.rs](crates/cordial-shell/src/install.rs)
- [crates/cordial-shell/src/instructions.rs](crates/cordial-shell/src/instructions.rs)
- [crates/cordial-shell/src/plugin_preferences.rs](crates/cordial-shell/src/plugin_preferences.rs)
- [crates/cordial-shell/src/updater.rs](crates/cordial-shell/src/updater.rs)
- [crates/cordial-update/Cargo.toml](crates/cordial-update/Cargo.toml)
- [crates/cordial-update/examples/fetch_probe.rs](crates/cordial-update/examples/fetch_probe.rs)
- [crates/cordial-update/examples/verify-apk.rs](crates/cordial-update/examples/verify-apk.rs)
- [crates/cordial-update/src/apk_signature.rs](crates/cordial-update/src/apk_signature.rs)
- [crates/cordial-update/src/changelog.rs](crates/cordial-update/src/changelog.rs)
- [crates/cordial-update/src/deno.rs](crates/cordial-update/src/deno.rs)
- [crates/cordial-update/src/engine.rs](crates/cordial-update/src/engine.rs)
- [crates/cordial-update/src/http.rs](crates/cordial-update/src/http.rs)
- [crates/cordial-update/src/install.rs](crates/cordial-update/src/install.rs)
- [crates/cordial-update/src/lib.rs](crates/cordial-update/src/lib.rs)
- [crates/cordial-update/src/provider/mirror.rs](crates/cordial-update/src/provider/mirror.rs)
- [crates/cordial-update/src/provider/mod.rs](crates/cordial-update/src/provider/mod.rs)
- [crates/cordial-update/src/url_policy.rs](crates/cordial-update/src/url_policy.rs)
- [crates/cordial-update/src/version.rs](crates/cordial-update/src/version.rs)
- [docs/analysis/apk-mirrors.md](docs/analysis/apk-mirrors.md)
- [docs/design/fetching-the-roblox-build.md](docs/design/fetching-the-roblox-build.md)
- [packaging/trust/roblox-signing-certificates.json](packaging/trust/roblox-signing-certificates.json)
- [tools/.gitignore](tools/.gitignore)

</details>



## Purpose and Scope

Cordial does not ship, vendor, or commit Roblox binaries, adhering to ADR-015 [crates/cordial-update/src/lib.rs:3-9](). Instead, it dynamically acquires the official Android build, cryptographically verifies its signature against pinned Roblox certificates [crates/cordial-update/src/provider/mirror.rs:5-10](), files it into a content-hashed local store [crates/cordial-update/src/install.rs:26-34](), and manages profile-level version selections. 

This parent page provides a high-level architectural overview of how builds are fetched, verified, stored, and updated. For comprehensive technical details, refer to the child pages:
- [Mirrors, Download and Verification](#5.1)
- [The Build Store](#5.2)

Sources: `crates/cordial-update/src/lib.rs:1-10`, `crates/cordial-update/src/provider/mirror.rs:1-12`, `crates/cordial-update/src/install.rs:1-34`

---

## Architectural Overview

The build acquisition pipeline spans several core crates (`cordial-shell`, `cordial-update`), separating UI orchestration (`cordial_shell::updater`, `cordial_shell::instructions`) from network fetching, cryptographic validation, and persistent storage (`cordial_update`).

```mermaid
graph TD
    UI["cordial_shell::updater / instructions"] -->|"Triggers fetch or check"| PROV["cordial_update::provider"]
    PROV -->|"Mirror API protocol"| MIRROR["cordial_update::provider::mirror"]
    PROV -->|"Sober local import"| IMPORT["cordial_update::provider::import"]
    MIRROR -->|"Raw APK bytes"| SIG["cordial_update::apk_signature"]
    IMPORT -->|"Local APK bytes"| SIG
    SIG -->|"Pinned Roblox certs"| STORE["cordial_update::install::file_into_store"]
    STORE -->|"Content-hashed versions"| BUILDSTORE["cordial_update::store"]
    BUILDSTORE -->|"Resolved Build"| RUNTIME["cordial_shell::install"]
```
*Figure 1: Natural Language to Code Entity Mapping for Build Acquisition Pipeline.*

Sources: `crates/cordial-shell/src/updater.rs:1-64`, `crates/cordial-update/src/provider/mod.rs:1-74`, `crates/cordial-update/src/install.rs:1-34`, `crates/cordial-shell/src/install.rs:1-24`

---

## 5.1 Mirrors, Download and Verification

Because Roblox publishes no direct Android download link on its web endpoints (`client-version/AndroidApp` returns HTTP 500) [crates/cordial-shell/src/updater.rs:6-10](), Cordial fetches updates via third-party mirrors using a customized protocol handler (`cordial_update::provider::mirror`) [crates/cordial-update/src/provider/mirror.rs:1-22](). 

Key aspects covered in detail in the child page include:
- **Provider Abstraction:** The `Provider` trait and APKPure-compatible binary protocol parser [crates/cordial-update/src/provider/mod.rs:30-44](), [crates/cordial-update/src/provider/mirror.rs:21-29]().
- **URL Policy and Redirect Walking:** Guarding network boundaries via `cordial_update::url_policy` to prevent untrusted redirects [crates/cordial-update/src/provider/mirror.rs:115-127]().
- **Cryptographic Verification:** Validating APK signatures using `ring` against pinned Roblox distribution certificates (`packaging/trust/roblox-signing-certificates.json`) [crates/cordial-update/Cargo.toml:33](), [crates/cordial-update/src/provider/mirror.rs:5-10]().
- **Metered Networks:** Querying NetworkManager over D-Bus via `zbus` to respect metered connections before initiating large downloads [crates/cordial-update/Cargo.toml:38-41](), [crates/cordial-shell/src/updater.rs:78-78]().

For details, see [Mirrors, Download and Verification](#5.1).

Sources: `crates/cordial-shell/src/updater.rs:6-10`, `crates/cordial-update/src/provider/mod.rs:25-44`, `crates/cordial-update/src/provider/mirror.rs:21-127`, `crates/cordial-update/Cargo.toml:33-41`

---

## 5.2 The Build Store

Once an APK is downloaded and verified, it is filed into a persistent, content-hashed local build store [crates/cordial-update/src/install.rs:26-34](). Cordial owns its Roblox builds independently, separating them from other applications like Sober [crates/cordial-shell/src/install.rs:1-19]().

```mermaid
graph TD
    INCOMING["Verified APK Archives"] -->|`cordial_update::install::file_into_store`| STAGING["Hidden Staging Directory"]
    STAGING -->|`zip / apk validation`| EXTRACT["Extract Engine & Assets"]
    EXTRACT -->|`Atomic Rename`| STORE["XDG_DATA_HOME/cordial/builds/<version>"]
    STORE -->|`Latest Resolution`| PROFILE["Profile Pin / Latest Select"]
```
*Figure 2: Store Ingestion and Resolution Pipeline.*

Key aspects covered in the child page include:
- **Content-Hashed Storage:** Organizing builds by version codes with exclusive file locking (`rustix::fs::flock`) [crates/cordial-update/src/provider/mod.rs:68-74]().
- **Split APKs & Multiarch:** Managing monolithic vs split APK distributions (`base.apk` for assets, `split_config.x86_64.apk` or `split_config.arm64_v8a.apk` for `libroblox.so`) [crates/cordial-update/src/install.rs:14-25](), [crates/cordial-update/src/install.rs:42-55]().
- **Version Pinning & Latest Resolution:** Resolving profile pins or falling back to the highest recorded complete store entry [crates/cordial-shell/src/install.rs:1-19]().
- **Migration:** Automatically importing legacy layouts (such as Sober's package directory or old cache paths) into the managed store structure [crates/cordial-shell/src/install.rs:11-18]().

For details, see [The Build Store](#5.2).

Sources: `crates/cordial-update/src/install.rs:1-76`, `crates/cordial-shell/src/install.rs:1-19`, `crates/cordial-update/src/provider/mod.rs:68-74`

---

# Page: Mirrors, Download and Verification

# Mirrors, Download and Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-shell/src/download_progress.rs](crates/cordial-shell/src/download_progress.rs)
- [crates/cordial-shell/src/install.rs](crates/cordial-shell/src/install.rs)
- [crates/cordial-shell/src/instructions.rs](crates/cordial-shell/src/instructions.rs)
- [crates/cordial-shell/src/plugin_preferences.rs](crates/cordial-shell/src/plugin_preferences.rs)
- [crates/cordial-shell/src/updater.rs](crates/cordial-shell/src/updater.rs)
- [crates/cordial-update/Cargo.toml](crates/cordial-update/Cargo.toml)
- [crates/cordial-update/examples/fetch_probe.rs](crates/cordial-update/examples/fetch_probe.rs)
- [crates/cordial-update/examples/update_probe.rs](crates/cordial-update/examples/update_probe.rs)
- [crates/cordial-update/examples/verify-apk.rs](crates/cordial-update/examples/verify-apk.rs)
- [crates/cordial-update/src/apk_signature.rs](crates/cordial-update/src/apk_signature.rs)
- [crates/cordial-update/src/changelog.rs](crates/cordial-update/src/changelog.rs)
- [crates/cordial-update/src/deno.rs](crates/cordial-update/src/deno.rs)
- [crates/cordial-update/src/download.rs](crates/cordial-update/src/download.rs)
- [crates/cordial-update/src/engine.rs](crates/cordial-update/src/engine.rs)
- [crates/cordial-update/src/http.rs](crates/cordial-update/src/http.rs)
- [crates/cordial-update/src/install.rs](crates/cordial-update/src/install.rs)
- [crates/cordial-update/src/lib.rs](crates/cordial-update/src/lib.rs)
- [crates/cordial-update/src/metered.rs](crates/cordial-update/src/metered.rs)
- [crates/cordial-update/src/provider/mirror.rs](crates/cordial-update/src/provider/mirror.rs)
- [crates/cordial-update/src/provider/mod.rs](crates/cordial-update/src/provider/mod.rs)
- [crates/cordial-update/src/settings.rs](crates/cordial-update/src/settings.rs)
- [crates/cordial-update/src/url_policy.rs](crates/cordial-update/src/url_policy.rs)
- [crates/cordial-update/src/version.rs](crates/cordial-update/src/version.rs)
- [docs/adr/ADR-015-fetching-the-roblox-build.md](docs/adr/ADR-015-fetching-the-roblox-build.md)
- [docs/analysis/apk-mirrors.md](docs/analysis/apk-mirrors.md)
- [docs/design/fetching-the-roblox-build.md](docs/design/fetching-the-roblox-build.md)
- [docs/design/updating-roblox.md](docs/design/updating-roblox.md)
- [packaging/trust/roblox-signing-certificates.json](packaging/trust/roblox-signing-certificates.json)
- [tools/.gitignore](tools/.gitignore)

</details>



## Purpose and Scope

This page documents how Cordial acquires, downloads, verifies, and stores the official Roblox Android build. Because Roblox publishes no direct public download URL for Android outside of app stores [crates/cordial-update/src/download.rs:1-121](), Cordial implements an interchangeable provider model [crates/cordial-update/src/provider/mod.rs:1-74]()—primarily targeting APKPure-compatible binary endpoints [crates/cordial-update/src/provider/mirror.rs:1-1028]()—while enforcing strict HTTP redirect policies [crates/cordial-update/src/url_policy.rs](), network constraints via NetworkManager [crates/cordial-update/src/metered.rs](), and cryptographic APK signature verification against pinned Roblox certificates [crates/cordial-update/src/apk_signature.rs]().

---

## 1. The APKPure Provider and Undefined Protocol Reader

Because APKPure and compatible endpoints do not expose a public `.proto` schema or documented JSON REST API, Cordial implements a specialized byte reader that parses length-delimited binary responses [crates/cordial-update/src/provider/mirror.rs:21-91](). 

The `Mirror` struct handles metadata requests and download host configurations [crates/cordial-update/src/provider/mirror.rs:128-133](), allowing users to override the default metadata endpoint [crates/cordial-update/src/provider/mirror.rs:136-137]() via `CORDIAL_MIRROR_URL`.

```mermaid
graph TD
    A["Mirror::obtain"] --> B["mirror::fetch_metadata"]
    B --> C["http::client GET metadata_url"]
    C --> D["Parse length-delimited binary blob"]
    D --> E["Extract version code & Available structs"]
    E --> F["Select Want::Newest version"]
    F --> G["Fetch download URL and stream APK bytes"]

    sub5["Sources: crates/cordial-update/src/provider/mirror.rs:1-138"]
    style sub5 fill:none,stroke:none
```

Sources: `crates/cordial-update/src/provider/mod.rs:1-146()`, `crates/cordial-update/src/provider/mirror.rs:1-138()`

---

## 2. URL Policy and Redirect Walking

To prevent a compromised or malicious mirror from redirecting Cordial to arbitrary external hosts during a download stream, `url_policy` enforces strict allow-lists and validates every transition [crates/cordial-update/src/provider/mirror.rs:115-127]().

The redirect walking logic ensures that:
- The scheme must strictly be `https` [crates/cordial-update/src/download.rs:107-113]() to prevent cleartext tampering.
- Host names are parsed using the robust `http` crate rather than fragile string splitting, preventing parser confusion attacks like `https://api.pureapk.com@evil.example/` [crates/cordial-update/Cargo.toml:17-21]().
- Intermediate and final redirect targets are checked against configured download host allow-lists [crates/cordial-update/src/provider/mirror.rs:128-133]().

```mermaid
graph TD
    A["url_policy::check_redirect"] --> B["Parse target URL with http::Uri"]
    B --> C{"Scheme is https?"}
    C -->|No| D["Refuse URL"]
    C -->|Yes| E{"Host in download_hosts?"}
    E -->|No| D
    E -->|Yes| F["Allow Redirect"]

    sub2["Sources: crates/cordial-update/src/url_policy.rs"]
    style sub2 fill:none,stroke:none
```

Sources: `crates/cordial-update/src/url_policy.rs()`, `crates/cordial-update/src/provider/mirror.rs:115-127()`

---

## 3. HTTP Layer and Error Modeling

Cordial encapsulates HTTP operations using `ureq` [crates/cordial-update/Cargo.toml:16-16]() via the `http` module [crates/cordial-update/src/lib.rs:98-99]() to maintain a consistent User-Agent, timeout profile, and error classification [crates/cordial-update/src/lib.rs:111-139]().

Failures across network boundaries are mapped to the `Unreachable` enum, separating transport drops, status code faults, and malformed protocol responses [crates/cordial-update/src/lib.rs:111-139]():

```rust
pub enum Unreachable {
    Transport { url: String, why: String },
    Status { url: String, status: u16, body: String },
    Malformed { url: String, why: String },
    Refused { what: String, why: String },
    Cancelled,
    NoSource { why: String },
}
```[crates/cordial-update/src/lib.rs:112-138]()

Sources: `crates/cordial-update/src/lib.rs:98-140()`, `crates/cordial-update/src/http.rs()`

---

## 4. APK Signature Verification Against Pinned Certificates

[ADR-025] states that third-party mirrors are only acceptable because downloaded archives undergo cryptographic verification [crates/cordial-update/src/provider/mod.rs:13-21](). The `apk_signature` module checks the APK file against pinned Roblox root certificates stored in `packaging/trust/roblox-signing-certificates.json` using the `ring` cryptographic library [crates/cordial-update/Cargo.toml:33-33]().

```mermaid
graph TD
    A["Download APK archive to .partial file"] --> B["apk_signature::verify"]
    B --> C["Extract APK signature block via zip crate"]
    C --> D["Load pinned Roblox certificates from packaging/trust/roblox-signing-certificates.json"]
    D --> E["Validate RSA/ECDSA signature over archive bytes using ring"]
    E --> F{"Signature matches pinned certs?"}
    F -->|No| G["Return Failed::Archive(Refusal)"]
    F -->|Yes| H["Promote .partial to store entry"]

    sub3["Sources: crates/cordial-update/src/apk_signature.rs, packaging/trust/roblox-signing-certificates.json"]
    style sub3 fill:none,stroke:none
```

Sources: `crates/cordial-update/src/apk_signature.rs()`, `packaging/trust/roblox-signing-certificates.json()`, `crates/cordial-update/Cargo.toml:33-37()`

---

## 5. Metered Networks and System Bus Integration

To prevent unprompted heavy background data usage (such as downloading 115+ MB APKs over cellular hotspots or metered tethering), Cordial queries NetworkManager's system D-Bus API via `zbus` [crates/cordial-update/Cargo.toml:38-41]() in the `metered` module [crates/cordial-update/src/metered.rs]().

```mermaid
graph TD
    A["Check automatic update / fetch trigger"] --> B["metered::check_network"]
    B --> C["Query org.freedesktop.NetworkManager on system bus via zbus"]
    C --> D["Read Metered property"]
    D --> E{"Connection is metered?"}
    E -->|Yes| F["Halt auto-download & require user confirmation"]
    E -->|No| G["Proceed with download pipeline"]

    sub4["Sources: crates/cordial-update/src/metered.rs, crates/cordial-update/Cargo.toml:38-41"]
    style sub4 fill:none,stroke:none
```

Sources: `crates/cordial-update/src/metered.rs()`, `crates/cordial-update/Cargo.toml:38-41()`

---

# Page: The Build Store

# The Build Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-plugins/src/unpack.rs](crates/cordial-plugins/src/unpack.rs)
- [crates/cordial-runtime/src/guest_ovr.rs](crates/cordial-runtime/src/guest_ovr.rs)
- [crates/cordial-shell/src/migration.rs](crates/cordial-shell/src/migration.rs)
- [crates/cordial-shell/src/roblox_versions.rs](crates/cordial-shell/src/roblox_versions.rs)
- [crates/cordial-update/src/apk.rs](crates/cordial-update/src/apk.rs)
- [crates/cordial-update/src/cache.rs](crates/cordial-update/src/cache.rs)
- [crates/cordial-update/src/quest.rs](crates/cordial-update/src/quest.rs)
- [crates/cordial-update/src/store.rs](crates/cordial-update/src/store.rs)
- [docs/adr/ADR-025-fetching-from-a-third-party-mirror.md](docs/adr/ADR-025-fetching-from-a-third-party-mirror.md)
- [docs/adr/ADR-033-roblox-versions-are-a-keyed-store.md](docs/adr/ADR-033-roblox-versions-are-a-keyed-store.md)
- [docs/adr/ADR-037-one-lock-and-a-content-hash-for-the-build-store.md](docs/adr/ADR-037-one-lock-and-a-content-hash-for-the-build-store.md)
- [docs/adr/ADR-054-cordial-owns-its-roblox-builds.md](docs/adr/ADR-054-cordial-owns-its-roblox-builds.md)
- [docs/analysis/platform-identity.md](docs/analysis/platform-identity.md)
- [docs/analysis/unresolved-java.md](docs/analysis/unresolved-java.md)
- [docs/multiarch.md](docs/multiarch.md)
- [docs/releases/v0.25.0.md](docs/releases/v0.25.0.md)
- [tools/flog_channel_shapes.py](tools/flog_channel_shapes.py)
- [tools/test_flog_channel_shapes.py](tools/test_flog_channel_shapes.py)

</details>



This page documents the design, implementation, and lifecycle of Cordial's content-hashed, keyed Roblox build store. The build store transitions Cordial from a single-slot extraction cache (`~/.cache/cordial/lib/<abi>`) to a managed data repository (`~/.local/share/cordial/builds/<version>/`) capable of version pinning, rollback, signature preservation, and concurrent safe mutation.

Sources: `crates/cordial-update/src/store.rs:1-34` (), `docs/adr/ADR-033-roblox-versions-are-a-keyed-store.md:1-21` (), `docs/releases/v0.25.0.md:1-36` ()

---

## 1. Directory Structure and Metadata Layout

Under the data root directory (defined by `store::data_root()` and `store::root()`), builds are isolated in directories named precisely after the Roblox engine version string parsed from the binary (`store::BUILDS`) [crates/cordial-update/src/store.rs:40-126](). 

Each entry directory contains the extracted engine library (`libroblox.so`), hard-linked archives (`base.apk`), and a set of dot-prefixed metadata files tracking verification, provenance, and runtime state:

```
~/.local/share/cordial/builds/
└── 2.738.0.1397/
    ├── libroblox.so
    ├── base.apk
    ├── .content-sha256
    ├── .signer
    ├── .source
    ├── .version-code
    ├── .loaded-by
    └── .in-use
```

### Metadata Files Table

| File Name Constant | Description | Role in Store |
|-------------------|-------------|---------------|
| `store::CONTENT_SHA256` (`.content-sha256`) | SHA-256 hash of `libroblox.so` | Ensures two containers with differing sizes but identical internal engines map correctly; guards against byte mismatches [crates/cordial-update/src/store.rs:54-64]() |
| `store::SIGNER` (`.signer`) | Certificate fingerprint & APK stamp | Caches APK verification results to prevent digesting archives on every launch [crates/cordial-update/src/store.rs:69-77](), `crates/cordial-update/src/cache.rs:54-70` () |
| `store::SOURCE` (`.source`) | Provenance string (`mirror`, `sober`, `file`, `legacy`) | Records origin of the build for UI presentation and auditing [crates/cordial-update/src/store.rs:79-82]() |
| `store::VERSION_CODE` (`.version-code`) | Numeric `versionCode` from APK manifest | Display-only version tracker [crates/cordial-update/src/store.rs:84-86]() |
| `store::LOADED_BY` (`.loaded-by`) | Cordial version string | Compatibility tracking; records which Cordial runtime last successfully loaded `libroblox.so` through `dlopen` [crates/cordial-update/src/store.rs:43-52]() |
| `store::IN_USE` (`.in-use`) | Shared process lock file | Excluded from garbage collection while an active client runs against the build entry [crates/cordial-update/src/store.rs:88-91]() |
| `cache::STAMP` (`.from`) | Size, mtime, and path of source APK | Determines if re-extraction is required [crates/cordial-update/src/cache.rs:44-82]() |

Sources: `crates/cordial-update/src/store.rs:40-97` (), `crates/cordial-update/src/cache.rs:44-70` ()

---

## 2. Launch Resolution and Pinning Pipeline

Launches resolve exclusively to store entries or explicit developer overrides. The resolution order is governed by engine acquisition rules defined in `ADR-054` [docs/adr/ADR-054-cordial-owns-its-roblox-builds.md:56-64]():

```mermaid
graph TD
    Start["Launch Requested"] --> CheckOverride{"CORDIAL_APK set?"}
    CheckOverride -- Yes --> RunOverride["Run isolated developer override APK"]
    CheckOverride -- No --> CheckPin{"Profile pinned? (profiles/<name>/roblox-version)"}
    CheckPin -- Yes --> CheckEntry{"Store entry complete & verified?"}
    CheckEntry -- Yes --> RunPinned["Run pinned store entry"]
    CheckEntry -- No --> Refuse["Refuse launch with configuration error"]
    CheckPin -- No --> RunLatest["Resolve to newest complete entry (Latest)"]
```

Sources: `docs/adr/ADR-054-cordial-owns-its-roblox-builds.md:56-112` (), `crates/cordial-shell/src/roblox_versions.rs:53-79` ()

---

## 3. Store Concurrency Control and Locking

To prevent race conditions between automatic background updates (`provider::obtain_and_install`), explicit Version page downloads (`provider::obtain_into_store`), and first-run imports (`cordial-shell::install::key_into_store`), mutations to the store converge on a shared advisory lock (`.store.lock`) managed inside store primitives [docs/adr/ADR-037-one-lock-and-a-content-hash-for-the-build-store.md:27-67]().

```mermaid
graph TD
    subgraph "Mutating Callers"
        A["provider::obtain_and_install"]
        B["provider::obtain_into_store"]
        C["cordial-shell::install::key_into_store"]
    end

    subgraph "Primitives Layer"
        A --> L["store::adopt_current / store::prune_in / store::ensure_content_hash"]
        B --> L
        C --> L
    end

    subgraph "Filesystem Lock"
        L --> Lock["~/.local/share/cordial/builds/.store.lock"]
    end
```

Functions such as `store::adopt_current`, `store::prune_in`, and `store::remove_in` acquire `store::root().join(".store.lock")` synchronously for the duration of directory renames and removals, blocking concurrent writers safely without failing user launches [docs/adr/ADR-037-one-lock-and-a-content-hash-for-the-build-store.md:55-79]().

Sources: `docs/adr/ADR-037-one-lock-and-a-content-hash-for-the-build-store.md:27-116` ()

---

## 4. Content Hashing and Verification

Container APKs provided by third-party mirrors (such as APKPure) or Google Play split bundles differ substantially in packaging shape and file size (e.g., 150 MB vs 229 MB) while carrying identical signed execution engines [docs/adr/ADR-037-one-lock-and-a-content-hash-for-the-build-store.md:95-107](). 

To prevent duplicate entries and container mismatch anomalies:
1. `store::ensure_content_hash` calculates a streamed SHA-256 hash specifically over the extracted `libroblox.so` binary rather than the outer archive [crates/cordial-update/src/store.rs:54-64](), [docs/adr/ADR-037-one-lock-and-a-content-hash-for-the-build-store.md:100-110]().
2. The resulting hash is persisted in `CONTENT_SHA256` (`.content-sha256`) [crates/cordial-update/src/store.rs:54-64]().
3. Filing an existing version with a conflicting engine hash is rejected to prevent version spoofing [docs/adr/ADR-054-cordial-owns-its-roblox-builds.md:82-88]().

Sources: `crates/cordial-update/src/store.rs:54-64` (), `docs/adr/ADR-037-one-lock-and-a-content-hash-for-the-build-store.md:86-116` ()

---

## 5. Multiarch and Split APK Support

Cordial executes Roblox's native Android binaries directly without emulation (except for Meta Quest VR) [docs/multiarch.md:1-15]() [crates/cordial-update/src/apk.rs:44-84](). 

### Architecture Specifications Table

| Host Architecture | Target APK Path | Supported Status |
|---|---|---|
| `x86_64` | `lib/x86_64/libroblox.so` | Fully supported (x86-64-v2 / SSE4.1 floor) [docs/multiarch.md:11-13]() |
| `aarch64` | `lib/arm64-v8a/libroblox.so` | Published packages; native hardware validation pending [docs/multiarch.md:14]() |

Split APKs and monolithic archives are handled through strict archive validation rules (`cordial_update::apk`) mirroring plugin security boundaries: absolute paths, parent directory traversals (`..`), symbolic links, and device nodes are refused by name rather than skipped [crates/cordial-update/src/apk.rs:1-37]().

Sources: `docs/multiarch.md:1-70` (), `crates/cordial-update/src/apk.rs:44-83` ()

---

## 6. Migration and Garbage Collection

### Migration Flow
Upgrades from pre-ADR-054 builds invoke a one-off migration routine (`store::relocate`) that relocates the build store from `~/.cache/cordial/builds` to the persistent data directory `~/.local/share/cordial/builds` (or flatpak equivalent `~/.var/app/io.github.luohoa97.Cordial/data/cordial/builds`), validates signatures, and preserves backwards-compatible symlinks for legacy tooling [crates/cordial-update/src/store.rs:127-133](), [docs/releases/v0.25.0.md:21-28]().

### Garbage Collection and Retention
The store maintains a bounded storage size by prune count rather than expiration age:
* **Desktop builds**: Retains the newest build, the immediate spare (`store::SPARE = 1`), any explicitly pinned profile versions, and any running instances holding an `.in-use` lock [crates/cordial-update/src/store.rs:88-97](), [docs/releases/v0.25.0.md:33-36]().
* **Quest builds**: Retains the newest build and two spare builds (`store::QUEST_SPARE = 2`) [crates/cordial-update/src/store.rs:99-103]().

Sources: `docs/releases/v0.25.0.md:21-36` (), `crates/cordial-update/src/store.rs:93-125` ()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-plugins/Cargo.toml](crates/cordial-plugins/Cargo.toml)
- [crates/cordial-plugins/src/capability.rs](crates/cordial-plugins/src/capability.rs)
- [crates/cordial-plugins/src/enablement.rs](crates/cordial-plugins/src/enablement.rs)
- [crates/cordial-plugins/src/host.rs](crates/cordial-plugins/src/host.rs)
- [crates/cordial-plugins/src/lib.rs](crates/cordial-plugins/src/lib.rs)
- [crates/cordial-plugins/src/manifest.rs](crates/cordial-plugins/src/manifest.rs)
- [crates/cordial-plugins/src/plugin_data.rs](crates/cordial-plugins/src/plugin_data.rs)
- [crates/cordial-plugins/src/preferences.rs](crates/cordial-plugins/src/preferences.rs)
- [crates/cordial-plugins/src/protocol.rs](crates/cordial-plugins/src/protocol.rs)
- [crates/cordial-plugins/src/resolve.rs](crates/cordial-plugins/src/resolve.rs)
- [crates/cordial-plugins/src/sandbox.rs](crates/cordial-plugins/src/sandbox.rs)
- [crates/cordial-plugins/src/settings.rs](crates/cordial-plugins/src/settings.rs)
- [crates/cordial-plugins/tests/discord_presence_plugin.rs](crates/cordial-plugins/tests/discord_presence_plugin.rs)
- [crates/cordial-plugins/tests/registry_example.rs](crates/cordial-plugins/tests/registry_example.rs)
- [crates/cordial-runtime/src/plugin_host.rs](crates/cordial-runtime/src/plugin_host.rs)
- [crates/cordial-shell/src/plugin_listing.rs](crates/cordial-shell/src/plugin_listing.rs)
- [docs/adr/ADR-018-plugin-sub-sandboxing.md](docs/adr/ADR-018-plugin-sub-sandboxing.md)
- [docs/plugin-api.md](docs/plugin-api.md)
- [docs/plugins.md](docs/plugins.md)
- [plugins/README.md](plugins/README.md)
- [plugins/discord-presence/plugin.json](plugins/discord-presence/plugin.json)
- [plugins/flag-inspector/plugin.json](plugins/flag-inspector/plugin.json)
- [plugins/index.example.json](plugins/index.example.json)

</details>



## Purpose and Scope

The Cordial plugin system enables extending the client via third-party or bundled TypeScript modules running under [Deno](https://deno.com) (`docs/plugins.md:1-10`). To maintain security and stability, plugins execute as separate host processes with **no native file, network, environment, or subprocess permissions** (`crates/cordial-plugins/src/host.rs:1-12`). All interactions with Cordial are mediated by a closed capability broker and communicated via newline-delimited JSON over standard input/output (`crates/cordial-plugins/src/protocol.rs:1-12`).

This page provides a high-level architectural overview of the plugin infrastructure. For deeper implementation details, refer to the following child pages:
- [Plugin Host, Sandbox and Capabilities](#6.1) — covers `plugin_host/host.rs` lifecycle, bubblewrap sandboxing, manifests, capability broker, and IPC framing.
- [Plugin API and Events](#6.2) — covers the event bus, observe/decide/act model, flag/overlay APIs, and preferences UI.
- [Bundled Plugins](#6.3) — covers `discord-presence`, `fps-flex`, `flag-inspector`, and `hide-gui`.

---

## Architectural Overview

The plugin system bridges the native Rust runtime (`cordial-runtime`) and untrusted guest scripts (`cordial-plugins`) through a strict broker architecture. Each plugin runs as an isolated child process managed by a dedicated worker thread (`crates/cordial-runtime/src/plugin_host.rs:1-12`).

### System Component Architecture

```mermaid
graph TD
    subgraph CordialClient ["cordial-runtime"]
        PH["cordial_runtime::plugin_host"]
        SH["Shared State Registry"]
    end

    subgraph CordialPlugins ["cordial-plugins"]
        HOST["cordial_plugins::host::Plugin"]
        BROKER["cordial_plugins::broker::Broker"]
        SANDBOX["cordial_plugins::sandbox::Sandbox"]
        RECON["cordial_plugins::reconcile"]
    end

    subgraph GuestProcess ["Deno Guest Process"]
        DENO["deno main.ts"]
    end

    PH --> HOST
    HOST --> DENO
    DENO -- "stdio JSON Request" --> BROKER
    BROKER -- "Checked Capability" --> HOST
    SANDBOX --> HOST
    RECON --> PH
```
*Sources: `crates/cordial-runtime/src/plugin_host.rs:1-35`, `crates/cordial-plugins/src/host.rs:1-15`, `crates/cordial-plugins/src/sandbox.rs:75-95`*

### Isolation and Capability Model

Plugins cannot directly access host resources. Instead, permissions are statically requested via `plugin.json` manifests (`crates/cordial-plugins/src/manifest.rs:40-90`) and dynamically authorized per-profile via `plugin-grants.json` (`plugins/README.md:15-25`). 

The capability list is closed and enumerated by the `Capability` type, preventing ambient authority escalation (`crates/cordial-plugins/src/capability.rs:1-13`:

```mermaid
graph LR
    Manifest["plugin.json Manifest"] -->|Requests| ClosedCaps["Capability Enum (capability.rs)"]
    Profile["Per-Profile Grants"] -->|Authorizes| Broker["Broker Check (protocol.rs)"]
    ClosedCaps --> Broker
    Broker -->|Allows/Denies| Action["Host Effect (Presence, Flags, Overlay)"]
```
*Sources: `crates/cordial-plugins/src/manifest.rs:40-65`, `crates/cordial-plugins/src/capability.rs:17-30`, `crates/cordial-plugins/src/protocol.rs:60-96`*

---

## Sub-Topics and Child Pages

### 6.1. Plugin Host, Sandbox and Capabilities
The plugin lifecycle is managed through process spawning, optional kernel-level confinement (`bubblewrap`), and an asynchronous pump design (`crate::host::Pump`) that prevents stuck plugins from blocking engine threads (`crates/cordial-plugins/src/host.rs:80-120`). Hot-swap reconciliation (ADR-038) dynamically monitors profile grants and filesystem changes without requiring client restarts (`plugins/README.md:35-48`).
- For details, see [Plugin Host, Sandbox and Capabilities](#6.1).

### 6.2. Plugin API and Events
Plugins interact with Cordial through requests (`Request`), responses (`Response`), and asynchronous pushes (`Push`) (`crates/cordial-plugins/src/protocol.rs:16-60`). The core event bus (`cordial_plugins::core_events`) implements an observe/decide/act pipeline allowing plugins to react to client state changes, read and write FastFlags, register asset overrides (`assets.override`), and render declarative preferences panels (`crates/cordial-plugins/src/manifest.rs:80-90`).
- For details, see [Plugin API and Events](#6.2).

### 6.3. Bundled Plugins
Cordial ships with core extensions that implement essential quality-of-life integrations. These include `discord-presence` (bridging game state to Discord IPC), `fps-flex`, `flag-inspector`, and `hide-gui` (`crates/cordial-plugins/tests/discord_presence_plugin.rs:1-15`). These plugins serve as reference implementations for manifest definitions, event subscriptions, and preference declarations.
- For details, see [Bundled Plugins](#6.3).

---
*Sources: `crates/cordial-plugins/src/lib.rs:1-51`, `crates/cordial-runtime/src/plugin_host.rs:1-50`, `plugins/README.md:1-50`*

---

# Page: Plugin Host, Sandbox and Capabilities

# Plugin Host, Sandbox and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [crates/cordial-plugins/Cargo.toml](crates/cordial-plugins/Cargo.toml)
- [crates/cordial-plugins/src/capability.rs](crates/cordial-plugins/src/capability.rs)
- [crates/cordial-plugins/src/enablement.rs](crates/cordial-plugins/src/enablement.rs)
- [crates/cordial-plugins/src/events.rs](crates/cordial-plugins/src/events.rs)
- [crates/cordial-plugins/src/health.rs](crates/cordial-plugins/src/health.rs)
- [crates/cordial-plugins/src/host.rs](crates/cordial-plugins/src/host.rs)
- [crates/cordial-plugins/src/lib.rs](crates/cordial-plugins/src/lib.rs)
- [crates/cordial-plugins/src/manifest.rs](crates/cordial-plugins/src/manifest.rs)
- [crates/cordial-plugins/src/notify.rs](crates/cordial-plugins/src/notify.rs)
- [crates/cordial-plugins/src/plugin_data.rs](crates/cordial-plugins/src/plugin_data.rs)
- [crates/cordial-plugins/src/preferences.rs](crates/cordial-plugins/src/preferences.rs)
- [crates/cordial-plugins/src/protocol.rs](crates/cordial-plugins/src/protocol.rs)
- [crates/cordial-plugins/src/reconcile.rs](crates/cordial-plugins/src/reconcile.rs)
- [crates/cordial-plugins/src/sandbox.rs](crates/cordial-plugins/src/sandbox.rs)
- [crates/cordial-plugins/src/settings.rs](crates/cordial-plugins/src/settings.rs)
- [crates/cordial-plugins/src/urlopen.rs](crates/cordial-plugins/src/urlopen.rs)
- [crates/cordial-runtime/src/plugin_host.rs](crates/cordial-runtime/src/plugin_host.rs)
- [docs/adr/ADR-002-core-shell-and-ui-handoff.md](docs/adr/ADR-002-core-shell-and-ui-handoff.md)
- [docs/adr/ADR-005-flag-service.md](docs/adr/ADR-005-flag-service.md)
- [docs/adr/ADR-007-host-resources-are-brokered.md](docs/adr/ADR-007-host-resources-are-brokered.md)
- [docs/adr/ADR-008-plugins-are-typescript-on-deno.md](docs/adr/ADR-008-plugins-are-typescript-on-deno.md)
- [docs/adr/ADR-018-plugin-sub-sandboxing.md](docs/adr/ADR-018-plugin-sub-sandboxing.md)
- [docs/adr/ADR-028-x11-input-comes-from-xinput2.md](docs/adr/ADR-028-x11-input-comes-from-xinput2.md)
- [docs/adr/ADR-041-vkbasalt-post-processing.md](docs/adr/ADR-041-vkbasalt-post-processing.md)
- [docs/architecture.md](docs/architecture.md)
- [plugins/README.md](plugins/README.md)

</details>



## Purpose and Scope

This page covers the technical architecture of Cordial's plugin system. It details how third-party plugins (written in TypeScript/JavaScript on Deno) are spawned, sandboxed via kernel namespaces, governed by a capability broker, and managed live without restarting the Roblox runtime.

---

## 1. Plugin Host Architecture and Lifecycle

Plugins run as separate OS processes communicating via newline-delimited JSON over standard input and output (`stdin`/`stdout`) [crates/cordial-plugins/src/host.rs:1-8](). Cordial's runtime hosts these processes, dedicating one thread per plugin to block on its output stream [crates/cordial-runtime/src/plugin_host.rs:7-9](). 

Cross-thread communication uses shared state structures wrapped in thread-safe primitives (`Arc`, `Mutex`, and channels) inside `crates/cordial-runtime/src/plugin_host.rs`:
*   `Shared`: Manages global registries, message writers, event listeners, and the hot-swap bookkeeping (`running` map) [crates/cordial-runtime/src/plugin_host.rs:88-108]().
*   `Writer`: A thread-safe wrapper around `ChildStdin` allowing any client thread (such as an event publisher) to write to a subscriber's pipe without blocking the core rendering loop [crates/cordial-plugins/src/host.rs:39-63]().
*   `Pump`: A bounded synchronization channel (`QUEUE_DEPTH: 256`) that buffers `Push` notifications to prevent a wedged plugin from stalling the client engine [crates/cordial-plugins/src/host.rs:80-119]().

### Diagram: Plugin Host Thread & IPC Flow

```mermaid
graph TD
    subgraph "Client Engine Threads"
        A["PublishCore / load.rs"] -->|Queues Push| B["Pump (SyncSender)"]
    end
    subgraph "Plugin Host runtime"
        B -->|Background Thread| C["Writer (ChildStdin)"]
        C -->|Newline JSON| D["Deno Plugin Process"]
        D -->|stdout| E["Serving Thread (cordial-runtime/host.rs)"]
        E -->|Broker Check| F["Capability Validation"]
    end
    style A fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
```
*Sources: `crates/cordial-runtime/src/plugin_host.rs:1-30()`, `crates/cordial-plugins/src/host.rs:25-135()*

---

## 2. Bubblewrap Sub-Sandboxing and Isolation

Underneath Deno's permission layer, Cordial attempts to apply an OS-level sandbox using `bwrap` (Bubblewrap) [crates/cordial-plugins/src/sandbox.rs:1-25](). This sub-sandbox subtracts system access, enforcing kernel-level confinement so that any runtime escape lands in an empty namespace.

The sandbox selection logic evaluates host capabilities at spawn time:
*   `Sandbox::Bubblewrap`: Activated on standard Linux installations where user namespaces and `bwrap` are available [crates/cordial-plugins/src/sandbox.rs:76-78]().
*   `Sandbox::None`: Fallback used inside Flatpak environments or on hosts lacking `bwrap` [crates/cordial-plugins/src/sandbox.rs:79-82](). Flatpak inhibits nested user namespaces; attempting to bypass this via `--talk-name=org.freedesktop.Flatpak` is deliberately rejected as it creates an unbrokered D-Bus escape [crates/cordial-plugins/src/sandbox.rs:48-64]().

`crates/cordial-plugins/src/sandbox.rs` inspects the host interpreter path (`which_deno`) and binds necessary runtime libraries (such as Homebrew/Linuxbrew prefixes) read-only into the sandbox container [crates/cordial-plugins/src/sandbox.rs:126-138]().

### Diagram: Multi-Layer Isolation Architecture

```mermaid
graph TD
    subgraph "OS Kernel Boundary"
        A["Bubblewrap bwrap Namespace"] -->|Restricts Filesystem/Network| B["Deno Interpreter (Zero Permissions)"]
        B -->|stdio IPC| C["Cordials Capability Broker"]
        C -->|Explicit Check| D["Roblox Engine State"]
    end
    style A fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
```
*Sources: `crates/cordial-plugins/src/sandbox.rs:1-96()*`

---

## 3. Manifests, Dependencies, and Capabilities

Plugins declare metadata, entry points, requested permissions, and dependencies in a `plugin.json` manifest file [plugins/README.md:3-15](), parsed by `crates/cordial-plugins/src/manifest.rs` [crates/cordial-plugins/src/manifest.rs:40-89]().

### Manifest Schema & Semantics
*   `id`: Unique alphanumeric string identifying the plugin [plugins/README.md:8]().
*   `entry`: Path to the entry module (`main.ts`). Absence of this field denotes a **data-only plugin** (e.g., texture packs or flag presets) with no execution thread [crates/cordial-plugins/src/manifest.rs:46-54]().
*   `capabilities`: List of string identifiers requested by the plugin. These are *requests*, not grants; final privileges depend on per-profile approvals stored in `plugin-grants.json` [plugins/README.md:17-23]().
*   `dependencies`: Maps plugin IDs to strict semantic version requirements. Only `=` (exact) and `^` (compatible) operators are parsed via `semver::VersionReq` to prevent ecosystem ambiguity [crates/cordial-plugins/src/manifest.rs:77-135]().

### Closed Capability Model
Capabilities are strictly named and checked at the point of use [crates/cordial-plugins/src/capability.rs:1-128](). There are no wildcard capabilities. Key variants include:
*   `FlagsRead` / `FlagsWrite` / `FlagsWriteDynamic`: Governs FastFlag access [crates/cordial-plugins/src/capability.rs:20-29]().
*   `PresenceSet`: Manages Discord Rich Presence via Cordial's internal IPC broker without exposing host sockets [crates/cordial-plugins/src/capability.rs:48-60]().
*   `AssetsOverride`: Registers a localized read-only filesystem root to shadow Roblox assets non-destructively [crates/cordial-plugins/src/capability.rs:74-85]().
*   `SettingsRead` / `SettingsWrite`: Manages isolated persistent key-value documents per plugin [crates/cordial-plugins/src/capability.rs:87-106]().

### Sources: `crates/cordial-plugins/src/manifest.rs:40-140()`, `crates/cordial-plugins/src/capability.rs:17-128()`, `plugins/README.md:1-75()`

---

## 4. IPC Protocol, Request Brokerage, and Denials

Communication between Cordial and plugin processes relies on newline-delimited JSON messages mapped in `crates/cordial-plugins/src/protocol.rs` [crates/cordial-plugins/src/protocol.rs:1-12](). 

### Message Types
1.  `Request`: Sent by the plugin, containing an incremental `id`, a namespaced `method` string, and JSON `params` [crates/cordial-plugins/src/protocol.rs:16-23]().
2.  `Response`: Sent by Cordial. Encoded as an enum with variants `Ok`, `Denied`, and `Error` [crates/cordial-plugins/src/protocol.rs:25-34](). `Denied` is explicitly separated from `Error` so plugin authors can distinguish permission failures from internal faults [crates/cordial-plugins/src/protocol.rs:29-32]().
3.  `Push`: Unsolicited asynchronous messages dispatched by the host (e.g., lifecycle events or cross-plugin broadcasts) [crates/cordial-plugins/src/protocol.rs:46-58]().

### Method Routing and Enforcement
Every incoming method string maps to a required `Capability` via `required_capability()` [crates/cordial-plugins/src/protocol.rs:65-96](). If the plugin lacks the mapped capability in its runtime grant set, the broker immediately halts execution and returns a `Response::Denied` packet without invoking backend logic.

### Sources: `crates/cordial-plugins/src/protocol.rs:1-96()`

---

## 5. Hot-Swap Reconciliation and Health

Cordial supports dynamic plugin hot-swapping via ADR-038 [plugins/README.md:37-47](). The reconciler loop (`crates/cordial-plugins/src/reconcile.rs`) runs periodically to calculate configuration diffs without restarting the client runtime [crates/cordial-plugins/src/reconcile.rs:1-13]().

### Reconciliation Lifecycle
*   **Desired State Computation**: `desired_state()` scans enabled plugins in the active profile directory, evaluating `plugin-enabled.json` and file fingerprints (`Fingerprint` derived from `plugin.json` and entry code via `Sha256`) [crates/cordial-plugins/src/reconcile.rs:67-118]().
*   **Master Enablement Switch**: Profiles feature a master switch (`*`) stored in `plugin-enabled.json` managed by `crates/cordial-plugins/src/enablement.rs` [crates/cordial-plugins/src/enablement.rs:70-92](). Built-in utilities like `fps-flex` default to disabled (`SHIPS_DISABLED`) to prevent unexpected performance un-capping on battery-powered hosts [crates/cordial-plugins/src/enablement.rs:110-130]().
*   **Diff and Action**: The pure `diff()` function computes additions, removals, and modifications (`Change::Regrant`) [crates/cordial-plugins/src/reconcile.rs:1-60](). The runtime host (`crates/cordial-runtime/src/plugin_host.rs`) consumes this diff to spawn new processes, invoke graceful shutdown handlers, or kill unresponsive process groups safely using `rustix::process::kill_process_group` [crates/cordial-plugins/src/host.rs:14-21]().

### Sources: `crates/cordial-plugins/src/reconcile.rs:1-120()`, `crates/cordial-plugins/src/enablement.rs:50-140()`, `crates/cordial-runtime/src/plugin_host.rs:68-110()`

---

# Page: Plugin API and Events

# Plugin API and Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-plugins/src/broker.rs](crates/cordial-plugins/src/broker.rs)
- [crates/cordial-plugins/src/consent.rs](crates/cordial-plugins/src/consent.rs)
- [crates/cordial-plugins/src/denials.rs](crates/cordial-plugins/src/denials.rs)
- [docs/adr/ADR-003-plugin-isolation.md](docs/adr/ADR-003-plugin-isolation.md)
- [docs/adr/ADR-006-plugin-events-and-first-party.md](docs/adr/ADR-006-plugin-events-and-first-party.md)
- [docs/adr/ADR-010-plugin-asset-overlays.md](docs/adr/ADR-010-plugin-asset-overlays.md)
- [docs/adr/ADR-013-per-profile-configuration.md](docs/adr/ADR-013-per-profile-configuration.md)
- [docs/adr/ADR-021-everything-is-a-plugin.md](docs/adr/ADR-021-everything-is-a-plugin.md)
- [docs/adr/ADR-022-plugins-observe-decide-act.md](docs/adr/ADR-022-plugins-observe-decide-act.md)
- [docs/adr/ADR-026-the-core-event-bus.md](docs/adr/ADR-026-the-core-event-bus.md)
- [docs/adr/ADR-027-plugin-overlays.md](docs/adr/ADR-027-plugin-overlays.md)
- [docs/adr/ADR-029-overlays-are-three-decisions.md](docs/adr/ADR-029-overlays-are-three-decisions.md)
- [docs/adr/ADR-051-overrides-are-reapplied-after-the-engines-refresh.md](docs/adr/ADR-051-overrides-are-reapplied-after-the-engines-refresh.md)
- [docs/asset-overrides.md](docs/asset-overrides.md)
- [docs/index.md](docs/index.md)
- [docs/plugin-api/capabilities.md](docs/plugin-api/capabilities.md)
- [docs/plugin-api/events.md](docs/plugin-api/events.md)
- [docs/plugin-api/flags.md](docs/plugin-api/flags.md)
- [docs/plugin-api/surface.md](docs/plugin-api/surface.md)
- [docs/plugin-development.md](docs/plugin-development.md)
- [docs/plugins-overview.md](docs/plugins-overview.md)
- [docs/rich-presence.md](docs/rich-presence.md)
- [tools/docs-site/build.py](tools/docs-site/build.py)

</details>



## Purpose and Scope

This page covers the technical implementation of Cordial's plugin API, event bus, capability mediation, overlay systems, and asset override mechanisms. Cordial embeds Deno to host TypeScript plugins inside isolated sub-sandboxes [docs/adr/ADR-022-plugins-observe-decide-act.md:8-10](). Rather than acting as a static configuration file parser, plugins follow an **observe, decide, and act** execution model [docs/adr/ADR-022-plugins-observe-decide-act.md:27-29]() powered by a brokered IPC layer, a core event bus, live settings redelivery, non-destructive asset stacking, and multi-decision compositor overlays.

Sources: `docs/adr/ADR-022-plugins-observe-decide-act.md:1-48`, `docs/plugins-overview.md:1-25`

---

## 1. The Observe / Decide / Act Model

Cordial rejects the model where plugins are merely static configuration writers [docs/adr/ADR-022-plugins-observe-decide-act.md:14-23](). Under ADR-022, a plugin is defined as a runtime program that:
1. **Observes** the running client via the core event bus (`cordial-plugins/src/events.rs`) [docs/adr/ADR-022-plugins-observe-decide-act.md:33]().
2. **Decides** an outcome based on dynamic runtime data [docs/adr/ADR-022-plugins-observe-decide-act.md:43-46]().
3. **Acts** on the client via live effects or immediate API calls rather than deferred next-launch files [docs/adr/ADR-022-plugins-observe-decide-act.md:34-37]().

Any prospective capability is filtered by the admission rule: *Could a static configuration file do this?* If yes, it belongs in the manifest configuration; if it requires temporal observation and action while the client runs, it justifies an embedded JavaScript runtime [docs/adr/ADR-022-plugins-observe-decide-act.md:39-47]().

Sources: `docs/adr/ADR-022-plugins-observe-decide-act.md:1-52`

---

## 2. Core Event Bus and Architecture

The core event bus streams platform facts observed at the boundary without allowing plugins to veto client actions or block the engine thread [docs/adr/ADR-026-the-core-event-bus.md:8-21]().

### Event Bus Mechanics and Constraints

Core events are published under the reserved `cordial/` namespace [docs/adr/ADR-026-the-core-event-bus.md:8-10]() and follow strict delivery rules:
- **Non-Cancellable:** Events are facts, not requests. A plugin cannot swallow a keystroke, abort a server join, or alter execution paths [docs/adr/ADR-022-plugins-observe-decide-act.md:74-76](), [docs/adr/ADR-026-the-core-event-bus.md:13-16]().
- **Lossy and Non-Blocking:** Delivery uses bounded queues and individual plugin writer threads. If a plugin's input buffer fills up (64 KiB pipe limit on Linux), events are dropped and counted rather than stalling the engine's render pump [docs/adr/ADR-026-the-core-event-bus.md:83-92]().
- **Secret Redaction:** Payloads exclude sensitive information such as authentication headers, session tokens (`.ROBLOSECURITY`), or raw text input [docs/adr/ADR-022-plugins-observe-decide-act.md:77-80]().

```mermaid
title "Core Event Bus Flow and Code Entities"

graph TD
    subgraph "Engine Boundary"
        A["android/asset.rs"] --> B["core_event_bus"]
        C["input.rs"] --> B
    end

    subgraph "Event Dispatch"
        B --> D["EventRegistry"]
        D --> E["Capability Check"]
        E -->|Granted| F["BoundedQueue"]
        E -->|Denied| G["DropEvent"]
    end

    subgraph "Plugin Host"
        F --> H["StdinWriterThread"]
        H --> I["PluginProcess"]
    end
```
Sources: `docs/adr/ADR-026-the-core-event-bus.md:1-120`, `docs/adr/ADR-006-plugin-events-and-first-party.md:1-45`

---

## 3. Flags, Live Effects, and Redelivery

FastFlags in Cordial are split into **durable** (`FFlag`, `FInt`, `FString`) and **dynamic/live** (`DFFlag`, `DFInt`, `DFString`) variants [docs/adr/ADR-022-plugins-observe-decide-act.md:93-97](). 

Because Roblox executes a `DynamicFastVariableReloader` approximately every two minutes that refetches remote settings and overwrites local variables, Cordial implements a dynamic redelivery system (`cordial_runtime::flag_reapply`) [docs/adr/ADR-051-overrides-are-reapplied-after-the-engines-refresh.md:9-23]().

### Flag Reapplication Pipeline

```mermaid
title "Dynamic FastFlag Reapplication Pipeline"

graph TD
    A["GameLogPoll"] -->|Detects: DynamicFastVariableReloader finished flag fetch| B["WorkerThreadSleep"]
    B -->|Wait 250ms Burst Limit| C["RebuildFlagDocument"]
    C -->|Resolve Layers & User Overrides| D["nativeInitClientSettings"]
    D -->|Reapply Overrides to Running Engine| E["LogCostAndResult"]
```

1. **Trigger Detection:** `game_log::poll` tails the engine log and watches for the reloader completion signature [docs/adr/ADR-051-overrides-are-reapplied-after-the-engines-refresh.md:24-28]().
2. **Debounce & Rebuild:** A worker thread waits 250 ms to collapse bursts, re-resolves flag layers (including user files, settings, and plugins), and rebuilds the JSON configuration payload [docs/adr/ADR-051-overrides-are-reapplied-after-the-engines-refresh.md:28-42]().
3. **Engine Injection:** Calls `nativeInitClientSettings` to push the merged overrides back into the running `libroblox.so` instance [docs/adr/ADR-051-overrides-are-reapplied-after-the-engines-refresh.md:19-23]().

Sources: `docs/adr/ADR-051-overrides-are-reapplied-after-the-engines-refresh.md:1-105`

---

## 4. Overlays and UI Control

Plugins and native UI elements (such as text editors on focused `TextBoxes` and web-view dialogs) render over the game canvas through the compositor using a multi-decision architecture [docs/adr/ADR-029-overlays-are-three-decisions.md:1-19]().

### The Three-Decision Overlay Model

Every overlay state is governed by three independent compositor configurations managed by `HostWindow` [docs/adr/ADR-029-overlays-are-three-decisions.md:10-19](). Neglecting any of them results in visual corruption or input dead zones [docs/adr/ADR-029-overlays-are-three-decisions.md:20-23]().

| Decision Component | Function / Method | Role |
|---|---|---|
| **Stacking** | `WaylandWindow::set_engine_stacking` [docs/adr/ADR-029-overlays-are-three-decisions.md:12]| Places the engine's `wl_subsurface` below or above the GTK toplevel parent. |
| **Paint** | `HostWindow::set_canvas_see_through` [docs/adr/ADR-029-overlays-are-three-decisions.md:14] | Controls whether GTK paints over the canvas rectangle and punches out the opaque region. |
| **Input** | `HostWindow::refresh_input_region` [docs/adr/ADR-029-overlays-are-three-decisions.md:16] | Determines whether parent input regions cover or punch holes around the widget overlay area. |

```mermaid
title "Overlay Compositor Stacking and Input Flow"

graph TD
    A["GTK4 TopLevelWindow"] --> B["TransparentParentSurface"]
    B --> C["WidgetOverlayRegion"]
    A --> D["WaylandSubsurfaceEngineCanvas"]
    
    subgraph "Compositor Layers"
        C -->|Composites Above| E["ScreenOutput"]
        D -->|Permanently Below| E
    end
```

Sources: `docs/adr/ADR-029-overlays-are-three-decisions.md:1-50`, `docs/adr/ADR-027-plugin-overlays.md:1-45`

---

## 5. Asset Overrides

Plugins and users can non-destructively override Roblox assets under the APK's `assets/` directory without altering the container files [docs/adr/ADR-010-plugin-asset-overlays.md:7-15]().

### Asset Resolution Stack

```mermaid
title "Asset Interception Resolution Order"

graph TD
    A["EngineRequestsAsset"] --> B["CheckUserOverlayRoot"]
    B -->|Hit Found| C["ServeUserFile"]
    B -->|Miss| D["IteratePluginOverlayStack"]
    D -->|Most Recent Plugin Hit| E["ServePluginFile"]
    D -->|Stack Exhausted| F["FallbackToAPKAssetManager"]
```

- **Stack Hierarchy:** Resolution order prioritizes the user's root (`$XDG_CONFIG_HOME/cordial/overlay`), followed by plugin overlay roots ordered by registration recency (most recent wins) [docs/adr/ADR-010-plugin-asset-overlays.md:76-87]().
- **Path Sanitization:** All paths are strictly validated against directory traversal attacks (`..`, absolute paths, and escaping symlinks) using validation analogous to zip-slip defenses [docs/adr/ADR-010-plugin-asset-overlays.md:90-95]().
- **AAssetManager Integration:** Interceptions occur entirely in `android/asset.rs` prior to file descriptor exposure or engine consumption [docs/adr/ADR-010-plugin-asset-overlays.md:10-15]().

Sources: `docs/adr/ADR-010-plugin-asset-overlays.md:1-110`

---

## 6. Declarative Preferences UI and Manifests

Plugins declare configuration fields and UI panels declaratively via their manifests (`plugin.json`), avoiding ad-hoc UI construction [docs/adr/ADR-021-everything-is-a-plugin.md:1-21]().

### Consent Broker and Capabilities

- **Manifest Property Checking:** Whether a plugin executes code is determined by the presence of an `entry` key in its manifest [docs/adr/ADR-021-everything-is-a-plugin.md:14-20](). Data-only packs (such as texture or asset packs) install silently without requesting execution privileges [crates/cordial-plugins/src/consent.rs:10-15]().
- **Granular Prompts:** The consent prompt maps requested capabilities (`Capability`) to plain-text consequences (`Capability::consequence`) to ensure users evaluate effects rather than abstract permission tokens [crates/cordial-plugins/src/consent.rs:22-28]().
- **Disabled-by-Default State:** Newly installed plugins containing code start disabled by default (`starts_disabled`), requiring explicit user enablement in settings [crates/cordial-plugins/src/consent.rs:18-21], [crates/cordial-plugins/src/consent.rs:137-139]().

Sources: `crates/cordial-plugins/src/consent.rs:1-150`, `docs/adr/ADR-021-everything-is-a-plugin.md:1-30`

---

# Page: Bundled Plugins

# Bundled Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-plugins/src/core_events.rs](crates/cordial-plugins/src/core_events.rs)
- [crates/cordial-plugins/src/grants.rs](crates/cordial-plugins/src/grants.rs)
- [crates/cordial-plugins/src/presence.rs](crates/cordial-plugins/src/presence.rs)
- [crates/cordial-plugins/src/resolve.rs](crates/cordial-plugins/src/resolve.rs)
- [crates/cordial-plugins/tests/discord_presence_plugin.rs](crates/cordial-plugins/tests/discord_presence_plugin.rs)
- [crates/cordial-plugins/tests/fixtures/deaf_plugin.ts](crates/cordial-plugins/tests/fixtures/deaf_plugin.ts)
- [crates/cordial-plugins/tests/flag_inspector.rs](crates/cordial-plugins/tests/flag_inspector.rs)
- [crates/cordial-plugins/tests/plugin_call_shapes.rs](crates/cordial-plugins/tests/plugin_call_shapes.rs)
- [crates/cordial-plugins/tests/registry_example.rs](crates/cordial-plugins/tests/registry_example.rs)
- [crates/cordial-runtime/src/bloxstrap_rpc.rs](crates/cordial-runtime/src/bloxstrap_rpc.rs)
- [crates/cordial-runtime/src/game_log.rs](crates/cordial-runtime/src/game_log.rs)
- [crates/cordial-runtime/src/roblox_api.rs](crates/cordial-runtime/src/roblox_api.rs)
- [crates/cordial-shell/src/plugin_listing.rs](crates/cordial-shell/src/plugin_listing.rs)
- [docs/plugin-api.md](docs/plugin-api.md)
- [docs/plugins.md](docs/plugins.md)
- [plugins/discord-presence/main.ts](plugins/discord-presence/main.ts)
- [plugins/discord-presence/plugin.json](plugins/discord-presence/plugin.json)
- [plugins/flag-inspector/main.ts](plugins/flag-inspector/main.ts)
- [plugins/flag-inspector/plugin.json](plugins/flag-inspector/plugin.json)
- [plugins/fps-flex/main.ts](plugins/fps-flex/main.ts)
- [plugins/fps-flex/plugin.json](plugins/fps-flex/plugin.json)
- [plugins/hide-gui/main.ts](plugins/hide-gui/main.ts)
- [plugins/hide-gui/plugin.json](plugins/hide-gui/plugin.json)
- [plugins/index.example.json](plugins/index.example.json)

</details>



This page covers the bundled plugins shipped with Cordial (`discord-presence`, `fps-flex`, `flag-inspector`, and `hide-gui`), their manifests, entry modules (`main.ts`), and the underlying engine log, BloxstrapRPC, and Rich Presence plumbing they rely on. All bundled plugins operate as independent Deno subprocesses with no direct host permissions, communicating exclusively via newline-delimited JSON over standard input/output through Cordial's capability broker [docs/plugins.md:1-48](), [docs/plugin-api.md:1-17]().

---

## 1. Game Log and BloxstrapRPC Plumbing

Cordial observes game state, join events, and rich presence updates without in-process hooks or code injection, complying strictly with ADR-001 and ADR-003 [crates/cordial-runtime/src/game_log.rs:1-13](), [crates/cordial-runtime/src/bloxstrap_rpc.rs:1-14](). The Roblox engine writes logs to a directory created by Cordial, which the runtime tails.

### Log Parsing and Events

The module `cordial_runtime::game_log` reads engine output logs to extract session milestones such as server joins, place IDs, universe IDs, user IDs, and leave events [crates/cordial-runtime/src/game_log.rs:52-103](). It also detects `[BloxstrapRPC]` markers within log lines, forwarding them verbatim to `cordial_runtime::bloxstrap_rpc` [crates/cordial-runtime/src/game_log.rs:84-89](), [crates/cordial-runtime/src/bloxstrap_rpc.rs:27-33]().

```rust
pub fn parse_line(line: &str) -> Option<Event> {
    if line.contains(crate::bloxstrap_rpc::MARKER) {
        return Some(Event::Rpc(line.to_owned()));
    }
    if line.contains("[FLog::SingleSurfaceApp] leaveUGCGameInternal") {
        return Some(Event::Left);
    }
    if line.contains("[FLog::DynamicFastVariableReloader]")
        && (line.contains("finished flag fetch") || line.contains("Skipping flag cache write"))
    {
        return Some(Event::SettingsRefreshed);
    }
    if line.contains("[FLog::GameJoinLoadTime]") && line.contains("game_join_loadtime") {
        // Extracts place_id, universe_id, and user_id
        ...
    }
    ...
}
```
*Citation: [crates/cordial-runtime/src/game_log.rs:111-130]()*

### BloxstrapRPC Protocol

Inside an experience, Roblox games can print structured JSON payloads prefixed with `[BloxstrapRPC]` to drive custom Rich Presence [crates/cordial-runtime/src/bloxstrap_rpc.rs:1-14](). The protocol parses these into distinct `Update` states (`Keep`, `Clear`, `Reset`, `Set`) to prevent merging game clears with launcher defaults [crates/cordial-runtime/src/bloxstrap_rpc.rs:44-60]().

```mermaid
graph TD
    Engine["Roblox Engine Log File"] -->|"Tails [FLog::...] & [BloxstrapRPC]"| GameLog["cordial_runtime::game_log::parse_line"]
    GameLog -->|"Event::Rpc"| BloxstrapRPC["cordial_runtime::bloxstrap_rpc"]
    BloxstrapRPC -->|"Parsed RichPresence Command"| CoreBus["cordial_plugins::core_events"]
    CoreBus -->|"cordial/game.presence"| PluginHost["plugin_host/host.rs"]
    PluginHost -->|"Stdin JSON Push"| DenoPlugin["plugins/discord-presence/main.ts"]

    subgraph "Natural Language Space to Code Entity Space"
        Engine
        GameLog
        BloxstrapRPC
        CoreBus
        PluginHost
        DenoPlugin
    end
```
*Sources: [crates/cordial-runtime/src/game_log.rs:1-130](), [crates/cordial-runtime/src/bloxstrap_rpc.rs:1-176](), [crates/cordial-plugins/src/core_events.rs:1-132]()*

---

## 2. Rich Presence Broker and Discord IPC

The `discord-presence` plugin and its supporting Rust backend (`crates/cordial-plugins/src/presence.rs`) implement ADR-007's brokered resource model [plugins/discord-presence/main.ts:1-7](), [crates/cordial-plugins/src/presence.rs:1-16](). Cordial maintains the connection to Discord's local Unix domain socket, while plugins only submit validated `PresencePayload` structures [crates/cordial-plugins/src/presence.rs:31-90]().

### Payload Validation

To prevent prompt injection, smuggling, or out-of-bounds errors, `PresencePayload::parse` validates all fields before formatting them into Discord IPC frames [crates/cordial-plugins/src/presence.rs:97-136](). Client IDs must be Discord snowflakes (17–20 numeric digits), text fields are bounded to 128 characters, job IDs must form valid UUID strings, and image keys must match keys issued by Cordial [crates/cordial-plugins/src/presence.rs:101-134]().

```rust
impl PresencePayload {
    pub fn parse(value: &Value) -> Result<Self, String> {
        let payload: PresencePayload =
            serde_json::from_value(value.clone()).map_err(|e| format!("bad presence payload: {e}"))?;
        if payload.client_id.is_empty() || !payload.client_id.bytes().all(|b| b.is_ascii_digit()) {
            return Err("client_id must be a Discord application snowflake (digits only)".into());
        }
        for (name, text) in [("details", &payload.details), ("state", &payload.state)] {
            if let Some(t) = text {
                if t.chars().count() > TEXT_FIELD_LIMIT {
                    return Err(format!("{name} must be at most {TEXT_FIELD_LIMIT} characters, Discord's own limit"));
                }
            }
        }
        ...
        Ok(payload)
    }
}
```
*Citation: [crates/cordial-plugins/src/presence.rs:97-136]()*

```mermaid
graph TD
    Plugin["plugins/discord-presence/main.ts"] -->|"presence.set JSON"| Broker["crates/cordial-plugins/src/presence.rs"]
    Broker -->|"PresencePayload::parse"| Validation["Validation & Snowflake Check"]
    Validation -->|"Opcode 1 / SET_ACTIVITY"| UnixSock["Discord Unix Domain Socket discord-ipc-0"]
    UnixSock -->|"IPC Binary Frame"| DiscordClient["Discord Desktop Client"]

    subgraph "Code Entity Space"
        Plugin
        Broker
        Validation
        UnixSock
    end
```
*Sources: [plugins/discord-presence/main.ts:1-151](), [crates/cordial-plugins/src/presence.rs:31-140](), [crates/cordial-plugins/tests/discord_presence_plugin.rs:1-147]()*

---

## 3. Bundled Plugins Reference

### `discord-presence`
- **Manifest Capabilities**: `lifecycle.read`, `presence.set` [crates/cordial-plugins/tests/discord_presence_plugin.rs:74-75]()
- **Implementation**: Listens for client lifecycle events (`cordial/client.launch`, `cordial/client.shutdown`) and game presence updates (`cordial/game.presence`), synchronizing Discord Rich Presence state via `call("presence.set", ...)` and `call("presence.clear")` [plugins/discord-presence/main.ts:34-151]()
- **Preferences**: Declares a configurable `client_id` preference allowing users to substitute custom Discord Application IDs [plugins/discord-presence/main.ts:15-89]()

### `fps-flex`
- **Manifest Capabilities**: `flags.write`, `settings.read`, `log` [plugins/fps-flex/plugin.json:6-10]()
- **Implementation**: Injects FastFlag overrides into `CordialPresentMode` and frame-rate caps to bypass Roblox's default FIFO Vulkan presentation locking [plugins/fps-flex/main.ts:1-37](), [plugins/fps-flex/plugin.json:11-43]()
- **Preferences**: Offers options for presentation modes (`uncapped`, `mailbox`, `immediate`, `fifo`, `fifo-relaxed`) and frame rate limits up to 240 FPS [plugins/fps-flex/plugin.json:11-43]()

### `flag-inspector`
- **Manifest Capabilities**: `flags.read`, `log` [plugins/flag-inspector/main.ts:1-13]()
- **Implementation**: Queries all active FastFlags via `flags.list` and logs their values and sources [plugins/flag-inspector/main.ts:52-61]()
- **Demonstration**: Deliberately executes an ungranted `flags.set` call to illustrate capability enforcement and permission denial handling [plugins/flag-inspector/main.ts:63-75]()

### `hide-gui`
- **Manifest Capabilities**: `flags.write`, `settings.read`, `log` [plugins/hide-gui/plugin.json:1-10]()
- **Implementation**: Injects overlay and core GUI visibility toggles via FastFlag mutations.

---
*Sources: [docs/plugins.md:1-48](), [plugins/fps-flex/plugin.json:1-43](), [plugins/fps-flex/main.ts:1-165](), [plugins/flag-inspector/main.ts:1-75](), [crates/cordial-plugins/tests/plugin_call_shapes.rs:1-151]()*

---

# Page: Startup, Performance and Engine Analysis

# Startup, Performance and Engine Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-runtime/src/android/editor_font.rs](crates/cordial-runtime/src/android/editor_font.rs)
- [crates/cordial-runtime/src/android/input.rs](crates/cordial-runtime/src/android/input.rs)
- [crates/cordial-runtime/src/android/wayland.rs](crates/cordial-runtime/src/android/wayland.rs)
- [crates/cordial-runtime/src/android/window.rs](crates/cordial-runtime/src/android/window.rs)
- [crates/cordial-runtime/src/devctl.rs](crates/cordial-runtime/src/devctl.rs)
- [crates/cordial-shell/src/host_window.rs](crates/cordial-shell/src/host_window.rs)
- [docs/NEXT.md](docs/NEXT.md)
- [docs/analysis/startup-and-idle-cost.md](docs/analysis/startup-and-idle-cost.md)

</details>



## Purpose and Scope

This page provides a high-level overview of Cordial's startup sequencing mechanics, performance characteristics, resource utilization, and the engineering research corpus documenting Roblox engine behavior under Linux translation layers. 

Startup orchestration requires synchronizing the host environment, Bionic linker, JNI framework, and the engine's internal FastFlag initialization cycles. Failures in this sequence manifest as startup freezes, idle CPU consumption anomalies, or WSI synchronization stalls. Detailed technical deep dives are maintained in the child pages:

- **[Startup Freeze and the Post Gate](#7.1)** — First and second regime flag cache behaviors, the classic render thread freeze in `vkAcquireNextImageKHR`, `CORDIAL_POST_GATE` ([ADR-065]()), startup watch routines, and capture tooling.
- **[Engine Reverse-Engineering Notes](#7.2)** — The `docs/analysis/` research corpus covering flag initialization, undefined symbol resolution, FastLog channel shapes, observed Java surface methods, execution traces, and protocol diffing against Sober.

---

## 7.1 Startup Freeze and the Post Gate

Startup sequencing in Cordial is bifurcated into two distinct regimes determined entirely by the presence or absence of a valid FastFlag cache (`flag_cache.dat`) within the profile cache directory [docs/NEXT.md:25-48](). 

Under a cache miss (first regime), the engine processes `onFlagsFailed` bootstrap callbacks, queries the CDN for flag definitions (`getFlags: flag cache miss`), and subsequently executes `startLuaApp_` [docs/NEXT.md:33-39](). Conversely, when a valid flag cache exists (second regime), the engine acknowledges `onFlagsLoaded` immediately, bypassing CDN fetching and entering the Lua application state within milliseconds [docs/NEXT.md:37-40]().

A critical failure mode identified in the analysis corpus is the classic startup freeze, wherein the engine's render thread blocks indefinitely inside `vkAcquireNextImageKHR` -> `wsi_wl_swapchain_acquire_next_image_explicit` -> `drmSyncobjTimelineWait` because compositor synchronization tokens are never released [docs/NEXT.md:50-65](). To mitigate this, Cordial implements late-posting mechanisms and post-gate synchronization flags (governed by [ADR-065]()) to ensure that bootstrap handoffs occur outside the vulnerable render-init window [docs/NEXT.md:70-85]().

For comprehensive details on flag cache regimes, render-thread lockups, and capture harnesses, see [Startup Freeze and the Post Gate](#7.1).

```mermaid
graph TD
    Start["Process Launch"] --> CheckCache{"flag_cache.dat exists?"}
    
    CheckCache -->|No: First Regime| MissPath["onFlagsFailed -> CDN getFlags"]
    CheckCache -->|Yes: Second Regime| HitPath["onFlagsLoaded -> Immediate startLuaApp_"]
    
    MissPath --> WindowCheck{"Render Step in Window?"}
    HitPath --> NormalPost["Default Post Timing"]
    
    WindowCheck -->|Yes| Freeze["Classic Freeze: vkAcquireNextImageKHR"]
    WindowCheck -->|No| Healthy["Healthy Launch"]
    
    subgraph "Mitigation Layer"
        PostGate["CORDIAL_POST_GATE / ADR-065"]
        AsyncPost["cordial_post_async"]
    end
    
    Freeze -.->|Mitigated by| PostGate
```

**Sources:** [docs/NEXT.md:25-107]()

---

## 7.2 Engine Reverse-Engineering Notes

Cordial's engineering approach relies on systematic observation and documentation of Roblox's Android build rather than in-process introspection or binary modification [docs/analysis/startup-and-idle-cost.md:1-25](). The research corpus located in `docs/analysis/` compiles empirical findings regarding FastFlag initializations, FastLog (`flog`) channel structures, native symbol bindings, and Java framework interactions [docs/NEXT.md:1-107]().

Performance profiling indicates that while Cordial achieves parity or superiority regarding startup wall-clock times compared to controls like Sober and mocktail, it exhibits bimodal idle behavior [docs/analysis/startup-and-idle-cost.md:15-38](). Specifically, a subset of launches fails to enter the engine's idle throttle state, resulting in a single CPU core pinned at 100% utilization indefinitely [docs/analysis/startup-and-idle-cost.md:100-110](). The analysis corpus documents trace sessions, app-bridge messaging sequences, and text diffing against alternative runtimes to isolate these scheduling anomalies.

For in-depth documentation of FastLog channel topologies, symbol analysis, and comparative benchmarking, see [Engine Reverse-Engineering Notes](#7.2).

```mermaid
graph TD
    AnalysisCorpus["docs/analysis/ Research Corpus"] --> FlagInit["Flag-Init & FastFlag Cache Analysis"]
    AnalysisCorpus --> FlogChannels["FastLog Channel Shapes & Traces"]
    AnalysisCorpus --> JavaSurface["Observed Java Surface Methods"]
    AnalysisCorpus --> PerfMetrics["Startup & Idle Cost Benchmarks"]
    
    PerfMetrics --> BimodalState{"Idle Throttle Active?"}
    BimodalState -->|Yes| Throttled["Idle CPU ~6-8%"]
    BimodalState -->|No| Pinned["Pinned CPU ~104% (Core Lock)"]
    
    subgraph "Code Entities"
        Loader["cordial_load (cordial-load)"]
        Runtime["cordial_runtime"]
        DevCtl["cordial_runtime::devctl"]
    end
    
    FlagInit -.-> Loader
    JavaSurface -.-> Runtime
    PerfMetrics -.-> DevCtl
```

**Sources:** [docs/NEXT.md:1-107](), [docs/analysis/startup-and-idle-cost.md:1-118]()

---

# Page: Startup Freeze and the Post Gate

# Startup Freeze and the Post Gate

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-runtime/src/android/gamepad.rs](crates/cordial-runtime/src/android/gamepad.rs)
- [crates/cordial-runtime/src/android/glcount.rs](crates/cordial-runtime/src/android/glcount.rs)
- [crates/cordial-runtime/src/post_gate.rs](crates/cordial-runtime/src/post_gate.rs)
- [crates/cordial-shell/src/startup_watch.rs](crates/cordial-shell/src/startup_watch.rs)
- [docs/adr/ADR-064-a-gamepad-axis-call-is-a-stick-not-an-axis.md](docs/adr/ADR-064-a-gamepad-axis-call-is-a-stick-not-an-axis.md)
- [docs/adr/ADR-065-the-late-post-waits-for-the-first-render-step.md](docs/adr/ADR-065-the-late-post-waits-for-the-first-render-step.md)
- [docs/analysis/startup-freeze-capture.md](docs/analysis/startup-freeze-capture.md)
- [docs/controllers.md](docs/controllers.md)
- [docs/design/runtime-performance-techniques.md](docs/design/runtime-performance-techniques.md)
- [docs/docs.json](docs/docs.json)
- [docs/releases/v0.18.0.md](docs/releases/v0.18.0.md)
- [tools/freeze-capture.py](tools/freeze-capture.py)
- [tools/startup-freeze-survey.sh](tools/startup-freeze-survey.sh)

</details>



## Purpose and Scope

This page documents the startup sequencing mechanics, the signed-in startup freeze phenomenon, flag cache behavior across regimes, and the mitigation strategies implemented in Cordial. Specifically, it covers the `CORDIAL_POST_GATE` mechanism defined in [docs/adr/ADR-065-the-late-post-waits-for-the-first-render-step.md](), the log-based gating implementation in `crates/cordial-runtime/src/post_gate.rs`, the launcher watchdog in `crates/cordial-shell/src/startup_watch.rs`, and diagnostic capture pipelines (`tools/startup-freeze-survey.sh`, `tools/freeze-capture.py`).

---

## First and Second Regime Flag Cache Behaviour

The Roblox Android client bootstraps via a two-regime initialization process governed by FastFlag availability. When a valid `flag_cache.dat` file is present, the engine enters the *first regime* (cache hit), loading parameters locally without blocking on remote sync endpoints. 

When the cache is missing or stale (the *second regime* or cache-miss path), the engine answers Cordial's bootstrap callback with `onFlagsFailed`, waits for the native initialization hook `nativePostClientSettingsLoadedInitialization3`, fetches fresh configuration parameters, and only then starts the Lua application runtime [docs/adr/ADR-065-the-late-post-waits-for-the-first-render-step.md:10-14](). 

The signed-in startup freeze occurs specifically on the cache-miss path when the initialization post lands *before* the render job executes its first step (`stepDataModelJob: No DM yet`), causing a collision where the teardown of the initial bootstrap app overlaps with the incoming configuration post [docs/adr/ADR-065-the-late-post-waits-for-the-first-render-step.md:10-15]().

Sources:
- `docs/adr/ADR-065-the-late-post-waits-for-the-first-render-step.md`

---

## The Classic Startup Freeze and Symptoms

Empirical measurements compiled in `tools/startup-freeze-survey.sh` and `docs/analysis/startup-freeze-capture.md` demonstrate that the startup freeze is heavily correlated with session state:

```text
signed in  (ready=RootSwitchNavigator)   16 / 20 frozen   80%
signed out (ready=Landing)                0 / 40 frozen    0%
```[docs/analysis/startup-freeze-capture.md:13-17]()

A frozen client exhibits distinct performance and looper signatures:
- **Presents Counter:** VkQueuePresentKHR counts lock at `1`, `2`, or `4` presents and remain static indefinitely [docs/analysis/startup-freeze-capture.md:24-25]().
- **Looper Starvation / Spinning:** Engine worker threads call `ALooper_pollOnce` with a zero timeout (`timeout_millis=0`) in a tight loop, registering hundreds of millions of polls against single file descriptors with zero incoming events [docs/analysis/startup-freeze-capture.md:54-90]().
- **Backtraces:** Thread stacks indicate engine background loops blocked in `epoll_wait` or spinning inside `libroblox.so` waiting on internal app-glue pipes (`APP_CMD`) that never receive write completions [docs/analysis/startup-freeze-capture.md:65-125]().

Sources:
- `docs/analysis/startup-freeze-capture.md`
- `tools/startup-freeze-survey.sh`

---

## CORDIAL_POST_GATE Implementation (`post_gate.rs`)

To prevent the post-settings call from racing ahead of the engine's render loop, Cordial implements `CORDIAL_POST_GATE` (ADR-065). Instead of relying on an arbitrary clock delay (such as a fixed 250 ms sleep), a background thread monitors the engine's log output for concrete rendering milestones [crates/cordial-runtime/src/post_gate.rs:1-26]().

### Key Symbols and Data Flow

- `post_gate::note_start()`: Records the process start timestamp (`STARTED`) to isolate logs belonging to the current execution [crates/cordial-runtime/src/post_gate.rs:62-69]().
- `post_gate::MarkerScan`: Feeds byte chunks from the engine log file and checks for render markers [crates/cordial-runtime/src/post_gate.rs:72-91]().
- `MARKERS`: Evaluates two target strings written by the engine: `"stepDataModelJob: No DM yet"` and `"Bind workspace now"` [crates/cordial-runtime/src/post_gate.rs:33-36]().
- `post_gate::wait()`: Polls the engine log probe using a configurable timeout (`DEFAULT_TIMEOUT = 3s`) and settle margin (`SETTLE = 10ms`) [crates/cordial-runtime/src/post_gate.rs:37-57, 127-148]().

```mermaid
title "Post Gate Synchronization Flow"
graph TD
    A["cordial_run::main"] --> B["post_gate::note_start"]
    B --> C["post_gate::wait"]
    C --> D["LogProbe::probe"]
    D --> E["MarkerScan::feed"]
    E -->|Found Marker| F["Outcome::Seen / AlreadyPast"]
    E -->|Timeout Exceeded| G["Outcome::TimedOut"]
    F --> H["nativePostClientSettingsLoadedInitialization3"]
    G --> H
```

Sources:
- `crates/cordial-runtime/src/post_gate.rs`
- `docs/adr/ADR-065-the-late-post-waits-for-the-first-render-step.md`

---

## Startup Watch (`cordial-shell`)

To diagnose situations where the launcher shell fails to map its window on compositors like KWin, COSMIC, or wlroots, `crates/cordial-shell/src/startup_watch.rs` provides a watchdog thread [crates/cordial-shell/src/startup_watch.rs:1-17]().

### Implementation Mechanics

- `startup_watch::limit()`: Defines the maximum allowed startup window mapping duration (`LIMIT = 20s`), adjustable via `CORDIAL_STARTUP_WATCH_SECS` [crates/cordial-shell/src/startup_watch.rs:22-34]().
- `startup_watch::stage()`: Records state milestones reached during shell initialization [crates/cordial-shell/src/startup_watch.rs:40-44]().
- `startup_watch::stalled_report()`: Generates diagnostic paragraphs containing CPU busyness, environment variables (`GSK_RENDERER`, etc.), and thread stacks [crates/cordial-shell/src/startup_watch.rs:70-103]().
- `on_capture_signal()`: Intercepts inspection signals, capturing stack traces via `libc::backtrace` and symbol descriptions via `libc::dladdr` [crates/cordial-shell/src/startup_watch.rs:115-146]().

```mermaid
title "Startup Watch and Diagnostic Pipeline"
graph TD
    A["cordial_shell::main"] --> B["startup_watch (Background Thread)"]
    B -->|Sleeps for LIMIT| C{Mapped Flag Set?}
    C -->|Yes| D["Exit Watchdog Cleanly"]
    C -->|No| E["startup_watch::stalled_report"]
    E --> F["Read /proc/self/stat CPU Ticks"]
    E --> G["Capture Stack via libc::backtrace"]
    G --> H["Resolve Symbols via libc::dladdr"]
    F --> I["Print Diagnostic Stalls to stderr"]
    G --> I
```

Sources:
- `crates/cordial-shell/src/startup_watch.rs`

---

## Capture and Survey Tooling

Researching and reproducing startup freezes relies on dedicated shell and Python scripts located in the repository root:

- `tools/startup-freeze-survey.sh`: Automates multi-launch survey harnesses, tracking presentation counts (`presents10`, `presents25`), stage progress, and verdict states (`FROZEN` vs healthy) [tools/startup-freeze-survey.sh:1-112]().
- `tools/freeze-capture.py`: Non-destructively photographs a wedged `cordial-run` instance by inspecting `/proc/PID` memory, syscalls (`threads.txt`), file descriptor poll targets (`pollfds.txt`), futex words (`futex.txt`), socket states (`sockets.txt`), and symbol-mapped GDB backtraces (`gdb.txt`) without terminating the target process [tools/freeze-capture.py:1-41]().

Sources:
- `tools/startup-freeze-survey.sh`
- `tools/freeze-capture.py`
- `docs/analysis/startup-freeze-capture.md`

---

# Page: Engine Reverse-Engineering Notes

# Engine Reverse-Engineering Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/analysis/startup-and-idle-cost.md](docs/analysis/startup-and-idle-cost.md)
- [docs/analysis/undefined-symbols.tsv](docs/analysis/undefined-symbols.tsv)
- [docs/traces/README.md](docs/traces/README.md)
- [docs/traces/flog-channels.txt](docs/traces/flog-channels.txt)
- [docs/traces/native-flag-names.txt](docs/traces/native-flag-names.txt)
- [docs/traces/waydroid-roblox-startup.log.gz](docs/traces/waydroid-roblox-startup.log.gz)
- [native/platform_classes.cpp](native/platform_classes.cpp)
- [native/unanswered_classes.cpp](native/unanswered_classes.cpp)
- [tools/engine-text-diff.py](tools/engine-text-diff.py)
- [tools/sober-text-check.sh](tools/sober-text-check.sh)

</details>



## Purpose and Scope
This page documents the research corpus, empirical traces, and reverse-engineering findings regarding the official Roblox Android binary (`libroblox.so`) hosted inside Cordial. It covers ground-truth log analyses from Waydroid runs, memory text segment validation against control clients (Sober and mocktail), the observed JNI/Java surface implemented via `libjnivm`, startup cost bimodality, and symbol resolution requirements.

---

## 1. Ground-Truth Observation via Waydroid Traces
To avoid speculative disassembly of the stripped 116 MB ELF binary, Cordial maintains a set of ground-truth capture corpora (`docs/traces/`) gathered by running the identical Roblox Android APK under Waydroid `adb logcat` [docs/traces/README.md:1-12](). 

The capture exposes the engine's real flag registration sequence, logging channels, and ContentProvider queries. Specifically, the real client registers **139 native flags** via `nativeInitializeNativeFlags`, passing a flag provider ID generated by the host Java environment [docs/traces/README.md:60-80](). Furthermore, thirty distinct `FLog` and `DFLog` channels are routed to the Android log system, providing observation vectors for graphics, storage, and transport subsystems [docs/traces/README.md:81-91]().

```mermaid
title "Natural-Language-To-Code-Entity-Bridge: Traces And Log Channels"
graph TD
    A["NaturalLanguage: Waydroid Logcat Capture"] --> B["docs/traces/README.md"]
    B --> C["docs/traces/native-flag-names.txt"]
    B --> D["docs/traces/flog-channels.txt"]
    C --> E["CodeEntity: nativeInitializeNativeFlags"]
    D --> F["CodeEntity: FLog::AndroidGLView"]
    D --> G["CodeEntity: DFLog::FlagCache"]
    D --> H["CodeEntity: FLog::JNIAppBridge"]
```
*Sources: [docs/traces/README.md:1-100](), [docs/traces/native-flag-names.txt:1-139](), [docs/traces/flog-channels.txt:1-30]()*

---

## 2. Engine Text Diffing and Code Integrity
Cordial adheres to an architecture (ADR-001) that prohibits binary patching of the engine's executable segments (`.text`). To verify whether competing native runtimes (such as Sober) modify the engine code in memory, the repository provides analysis scripts [tools/engine-text-diff.py:1-62](), [tools/sober-text-check.sh:1-39]().

Because PIE (Position Independent Executable) code segments carry no relocations on x86-64, a faithful loader leaves `.text` byte-identical to the source file on disk [tools/engine-text-diff.py:2-8](). The script scans `/proc/[pid]/maps` for executable segments, reads memory via `/proc/[pid]/mem`, and compares it against the reference ELF file [tools/engine-text-diff.py:100-150](). For sandboxed runtimes like Sober, root-level namespace joining via `nsenter` is required to access the target process maps [tools/engine-text-diff.py:36-47](), [tools/sober-text-check.sh:27-67]().

```mermaid
title "Engine Text Verification Pipeline"
graph TD
    A["Host /proc/[pid]/maps"] --> B["tools/engine-text-diff.py"]
    C["Reference libroblox.so"] --> B
    B --> D["Extract Executable PT_LOAD Segment"]
    D --> E["Byte-by-Byte Comparison"]
    E -->|0 Differences| F["Honest Loader Execution: Cordial & Sober"]
    E -->|Non-Zero Differences| G["Binary Code Patching Detected"]
```
*Sources: [tools/engine-text-diff.py:1-150](), [tools/sober-text-check.sh:1-68]*

---

## 3. Observed Java Surface and libjnivm Integration
Because Cordial does not host a full Android JVM, it embeds `libjnivm` to mirror required Java classes and handle JNI method lookups [native/unanswered_classes.cpp:1-38](), [native/platform_classes.cpp:1-26](). 

Unobserved stubbing is strictly avoided. When the engine requests unmapped classes, `libjnivm` fabricates default placeholder classes. However, fabricated constructors returning null (such as default `java.lang.ref.WeakReference` handlers) can trigger fatal assertions in engine subsystems like Djinni [native/unanswered_classes.cpp:9-18](). Explicit mirrors are therefore registered only for classes observed in real JNI execution traces, such as `com.roblox.engine.jni.util.NetworkUtils` [native/unanswered_classes.cpp:84-111]() and `android.app.ActivityThread` [native/platform_classes.cpp:1-25]().

```mermaid
title "Java-Surface-To-C++-JNI-Registry-Bridge"
graph TD
    A["Engine JNI FindClass Request"] --> B["libjnivm Runtime Engine"]
    B -->|Miss| C["Fabricated Placeholder Class"]
    B -->|Hit| D["cordial::NetworkUtils"]
    B -->|Hit| E["cordial::ActivityThread"]
    D --> F["native/unanswered_classes.cpp"]
    E --> G["native/platform_classes.cpp"]
    C -->|Risk| H["Null Constructor Assertion / RBXCRASH"]
```
*Sources: [native/unanswered_classes.cpp:1-155](), [native/platform_classes.cpp:1-124]*

---

## 4. Startup Cost, Bimodality, and Idle Throttle
Comparative measurements against Sober and mocktail demonstrate that Cordial achieves landing-page startup times competitively (approx. 3.2–3.6 s corrected via external proxy calibration) [docs/analysis/startup-and-idle-cost.md:32-72](). However, CPU telemetry reveals a distinct bimodality in idle behavior [docs/analysis/startup-and-idle-cost.md:37-118]().

```mermaid
title "Startup CPU Bimodality and Idle Throttle"
graph TD
    A["Process Launch"] --> B["Peak Startup CPU (~342% Core)"]
    B --> C["Landing Page Reached (~3.5s)"]
    C --> D{"Idle Throttle Race"}
    D -->|6 of 9 Runs| E["Successful Idle (4-7% Core)"]
    D -->|3 of 9 Runs| F["Throttle Failure (103% Core Pinning)"]
```
*Sources: [docs/analysis/startup-and-idle-cost.md:1-118]*

While six out of nine runs successfully drop to 4–7% of a single CPU core at rest (outperforming control clients which settle around 8–9%), three out of nine runs fail to enter the engine's idle throttle state, pinning an entire CPU core indefinitely [docs/analysis/startup-and-idle-cost.md:37-110](). This accounts for reports of intermittent thermal drain and high background consumption.

---

## 5. Undefined Symbols and Linker Surface
Hosting `libroblox.so` and bundled libraries like `libbacktrace-native.so` requires resolving a broad set of standard C library, pthread, and logging primitives against bionic shims [docs/analysis/undefined-symbols.tsv:1-197](). 

The undefined symbol analysis corpus catalogues over 1,100 external references exported by the engine binary, mapping them across host system libraries or custom wrapper implementations in `cordial-load` and `cordial-linker-sys` [docs/analysis/undefined-symbols.tsv:1-197](). Key categories include:
* Standard IO and memory management (`malloc`, `free`, `mmap`, `open`) [docs/analysis/undefined-symbols.tsv:128-151]()
* Thread synchronization and primitives (`pthread_mutex_lock`, `pthread_cond_wait`, `pthread_key_create`) [docs/analysis/undefined-symbols.tsv:164-190]()
* Android logging primitives (`__android_log_print`, `__android_log_write`, `android_set_abort_message`) [docs/analysis/undefined-symbols.tsv:5-9]()

Sources: [docs/analysis/undefined-symbols.tsv:1-197]()

---

# Page: Build, Packaging and Release Engineering

# Build, Packaging and Release Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [docs/releases/v0.14.0.md](docs/releases/v0.14.0.md)
- [docs/releases/v0.31.0.md](docs/releases/v0.31.0.md)
- [docs/releases/v0.32.0.md](docs/releases/v0.32.0.md)
- [docs/releases/v0.33.0.md](docs/releases/v0.33.0.md)
- [docs/releases/v0.34.0.md](docs/releases/v0.34.0.md)
- [packaging/appimage/build-appimage.sh](packaging/appimage/build-appimage.sh)
- [packaging/aur/cordial-git/.SRCINFO](packaging/aur/cordial-git/.SRCINFO)
- [packaging/aur/cordial-git/PKGBUILD](packaging/aur/cordial-git/PKGBUILD)
- [packaging/aur/cordial/.SRCINFO](packaging/aur/cordial/.SRCINFO)
- [packaging/aur/cordial/PKGBUILD](packaging/aur/cordial/PKGBUILD)
- [packaging/deb/build-deb.sh](packaging/deb/build-deb.sh)
- [packaging/io.github.luohoa97.Cordial.metainfo.xml](packaging/io.github.luohoa97.Cordial.metainfo.xml)
- [packaging/io.github.luohoa97.Cordial.yml](packaging/io.github.luohoa97.Cordial.yml)
- [packaging/rpm/cordial.spec](packaging/rpm/cordial.spec)
- [packaging/rpm/make-srpm.sh](packaging/rpm/make-srpm.sh)

</details>



## Purpose and Scope

This page provides a high-level overview of how Cordial—comprising a multi-crate Rust workspace [Cargo.toml:1-11]() and a native C++ build system—is compiled, packaged across diverse Linux distribution formats, and published through automated release engineering pipelines. Cordial requires precise coordination between native compilation flags, Clang requirements for Android Bionic headers [packaging/io.github.luohoa97.Cordial.yml:61-64](), third-party git submodules [packaging/aur/cordial/.SRCINFO:47-57](), and host graphics/audio dependencies [packaging/aur/cordial/PKGBUILD:41-90]().

As a parent page, this document outlines the macro structure of Cordial's build and release architecture. For granular implementation details, refer to the following child pages:
- **Native Build System and Patches** (#8.1) — covers `native/CMakeLists.txt`, `crates/cordial-linker-sys/build.rs`, third_party submodules (`libjnivm`, `libbadcpu`, `openxr`), and patches applied to vendored code.
- **Package Formats** (#8.2) — covers the Flatpak manifest, AppImage build script, `.deb`, `.rpm`, AUR (`cordial`, `cordial-git`, `cordial-bin`), Nix, PartyDeck handlers, icons, and AppStream metainfo.
- **CI/CD Workflows and Repositories** (#8.3) — covers GitHub Actions (flatpak, release, cosign signing), test execution, apt/yum/pacman repository publishing, and release notes / changelog processes.

Sources: [Cargo.toml:1-11](), [packaging/aur/cordial/.SRCINFO:47-57](), [packaging/aur/cordial/PKGBUILD:41-90](), [packaging/io.github.luohoa97.Cordial.yml:61-64]()

---

## 8.1 Native Build System and Patches Overview

The native compilation pipeline bridges Rust and C++ through the Cargo workspace [Cargo.toml:1-11]() and native build scripts. Because the runtime hosts Roblox's official Android build via the AOSP Bionic linker, the build system must compile specialized native shims and link against vendor subtrees. 

Key architectural components include `native/CMakeLists.txt` for handling native C++ bindings, `crates/cordial-linker-sys/build.rs` for configuring FFI bindings, and vendored submodules such as `libjnivm`, `mcpelauncher-linker`, and `dynarmic` [packaging/aur/cordial/.SRCINFO:47-57](). Clang is strictly required as the compiler because GCC rejects C11 `_Atomic` constructs embedded inside Android Bionic headers [packaging/aur/cordial/PKGBUILD:95-99]().

```mermaid
graph TD
    subgraph CargoWorkspace["Cargo Workspace Cargo.toml"]
        LinkerSys["crates/cordial-linker-sys"]
        Runtime["crates/cordial-runtime"]
        Shell["crates/cordial-shell"]
    end

    subgraph NativeSystem["Native Build Engine"]
        CMakeList["native/CMakeLists.txt"]
        BuildRs["crates/cordial-linker-sys/build.rs"]
    end

    subgraph Submodules["Third Party Submodules"]
        Bionic["android_bionic"]
        Linker["mcpelauncher-linker"]
        JniVm["libjnivm"]
    end

    BuildRs --> CMakeList
    CMakeList --> Bionic
    CMakeList --> Linker
    CMakeList --> JniVm
    LinkerSys --> BuildRs
    Runtime --> LinkerSys
```
*Figure 1: Native build dependency graph linking Cargo workspace crates to CMake and AOSP submodules.*

For detailed information on CMake configurations, build script hooks, and vendored patches, see [Native Build System and Patches](#8.1).

Sources: [Cargo.toml:1-11](), [packaging/aur/cordial/.SRCINFO:47-57](), [packaging/aur/cordial/PKGBUILD:95-99](), [packaging/io.github.luohoa97.Cordial.yml:61-64]()

---

## 8.2 Package Formats Overview

Cordial targets a wide array of Linux packaging ecosystems to ensure broad availability while respecting security and sandboxing boundaries [packaging/io.github.luohoa97.Cordial.yml:10-24](). Packaging formats include a primary Flatpak manifest (`packaging/io.github.luohoa97.Cordial.yml`), an AppImage generator (`packaging/appimage/build-appimage.sh`), native Debian (`packaging/deb/build-deb.sh`) and RPM (`packaging/rpm/cordial.spec`) scripts, and Arch Linux AUR PKGBUILDs (`packaging/aur/cordial/PKGBUILD`) [packaging/aur/cordial-git/PKGBUILD]().

Each packaging format handles dynamic loading (`dlopen`) of system components like Vulkan loaders, PipeWire, Wayland, and X11 libraries differently, requiring explicit runtime dependencies or soname requirements [packaging/aur/cordial/PKGBUILD:65-78](), [packaging/rpm/cordial.spec:120-136](). Metadata files such as `packaging/io.github.luohoa97.Cordial.metainfo.xml` provide AppStream integration for software centers [packaging/io.github.luohoa97.Cordial.metainfo.xml:1-14]().

```mermaid
graph TD
    subgraph DistributionPackages["Package Formats"]
        FlatpakManifest["packaging/io.github.luohoa97.Cordial.yml"]
        RPMOverride["packaging/rpm/cordial.spec"]
        DebScript["packaging/deb/build-deb.sh"]
        AURPackage["packaging/aur/cordial/PKGBUILD"]
        AppImageScript["packaging/appimage/build-appimage.sh"]
    end

    subgraph MetadataAssets["Metadata & Icons"]
        AppStream["packaging/io.github.luohoa97.Cordial.metainfo.xml"]
        Desktop["packaging/io.github.luohoa97.Cordial.desktop"]
        Icons["packaging/icons/hicolor/"]
    end

    AppStream --> FlatpakManifest
    Desktop --> DebScript
    Icons --> DebScript
    AURPackage --> AURSrcInfo["packaging/aur/cordial/.SRCINFO"]
```
*Figure 2: Distribution packaging targets and associated metadata deployment pipelines.*

For comprehensive instructions and specifications on building Flatpaks, AppImages, deb/rpm packages, and AUR submissions, see [Package Formats](#8.2).

Sources: [packaging/aur/cordial-git/PKGBUILD](), [packaging/aur/cordial/PKGBUILD:41-90](), [packaging/deb/build-deb.sh:1-134](), [packaging/io.github.luohoa97.Cordial.metainfo.xml:1-14](), [packaging/io.github.luohoa97.Cordial.yml:10-24](), [packaging/rpm/cordial.spec:120-136]()

---

## 8.3 CI/CD Workflows and Repositories Overview

Release engineering for Cordial is heavily automated via GitHub Actions workflows. These pipelines execute rigorous test suites, compile containerized Flatpak bundles, construct AppImages, generate source RPMs, and publish packages to target distribution repositories. 

Critical steps in the release process include cryptographic artifact signing via `cosign`, tagging and changelog synchronization (`CHANGELOG.md`), and maintaining parity between git release tags and package metadata structures like `.SRCINFO` [packaging/aur/cordial/.SRCINFO:1-58]() and `PKGBUILD` [packaging/aur/cordial/PKGBUILD:34-40]().

```mermaid
graph TD
    subgraph GitHubWorkflows["CI/CD Pipelines"]
        ReleaseWorkflow[".github/workflows/release.yml"]
        FlatpakWorkflow[".github/workflows/flatpak.yml"]
        TestWorkflow[".github/workflows/test.yml"]
    end

    subgraph ArtifactPublishing["Publishing & Signing"]
        CosignSign["Cosign Signature"]
        RepoPublish["APT / YUM / Pacman Repositories"]
        ReleaseNotes["CHANGELOG.md & Release Notes"]
    end

    TestWorkflow --> ReleaseWorkflow
    FlatpakWorkflow --> ReleaseWorkflow
    ReleaseWorkflow --> CosignSign
    ReleaseWorkflow --> RepoPublish
    ReleaseWorkflow --> ReleaseNotes
```
*Figure 3: CI/CD automation flow from continuous testing to artifact signing and repository publication.*

For details on GitHub Actions jobs, repository publication protocols, and changelog maintenance, see [CI/CD Workflows and Repositories](#8.3).

Sources: [packaging/aur/cordial/.SRCINFO:1-58](), [packaging/aur/cordial/PKGBUILD:34-40]()

---

# Page: Native Build System and Patches

# Native Build System and Patches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [crates/cordial-linker-sys/build.rs](crates/cordial-linker-sys/build.rs)
- [crates/cordial-runtime/build.rs](crates/cordial-runtime/build.rs)
- [docs/adr/ADR-034-symbol-resolution-asks-the-library.md](docs/adr/ADR-034-symbol-resolution-asks-the-library.md)
- [docs/outreach/call-for-participation.md](docs/outreach/call-for-participation.md)
- [native/CMakeLists.txt](native/CMakeLists.txt)
- [native/jni_shim.cpp](native/jni_shim.cpp)
- [native/shim.cpp](native/shim.cpp)
- [patches/0005-parse-relr-dynamic-tags.patch](patches/0005-parse-relr-dynamic-tags.patch)
- [patches/0006-link-guest-arch-objects.patch](patches/0006-link-guest-arch-objects.patch)
- [patches/README.md](patches/README.md)
- [patches/apply.rs](patches/apply.rs)

</details>



## Purpose and Scope
This page documents the native compilation pipeline of Cordial, which bridges Rust code to AOSP bionic binaries (`libroblox.so`), Android JNI environments, and architecture translation layers. It covers `native/CMakeLists.txt`, `crates/cordial-linker-sys/build.rs`, third-party submodules (`mcpelauncher-linker`, `libjnivm`, `dynarmic`), and the patch-application machinery in `patches/apply.rs` that modifies vendored C++ code without polluting submodule working trees.

---

## Native Compilation Pipeline and CMake Configuration

The native C++ component of Cordial is driven by CMake (`native/CMakeLists.txt`) and invoked via Cargo build scripts. A strict compiler prerequisite is enforced: AOSP bionic uses C11 `_Atomic` qualifiers inside C++ headers (`bionic_elf_tls.h`, `bionic_fdsan.h`), which are Clang extensions rejected by GCC [native/CMakeLists.txt:8-15]().

```mermaid
graph TD
    subcode["crates/cordial-linker-sys/build.rs"] -->|Invokes| cmake["cmake::Config::new(&native)"]
    cmake -->|Validates Compiler| clangCheck["native/CMakeLists.txt: Compiler ID Match (Clang)"]
    clangCheck -->|Passes| addSub["add_subdirectory(mcpelauncher-linker)"]
    addSub -->|Adjusts Properties| pathMax["native/CMakeLists.txt: Set PATH_MAX=4096"]
    pathMax -->|Finds Optional Packages| audioDetect["native/CMakeLists.txt: PipeWire & PulseAudio Headers"]
    audioDetect -->|Outputs Static Libs| linkOutput["Static Libraries: cordial_linker_shim, cordial_jni_shim, jnivm"]

    style subcode fill:none,stroke:none,stroke-width:0px
    style cmake fill:none,stroke:none,stroke-width:0px
    style clangCheck fill:none,stroke:none,stroke-width:0px
    style addSub fill:none,stroke:none,stroke-width:0px
    style pathMax fill:none,stroke:none,stroke-width:0px
    style audioDetect fill:none,stroke:none,stroke-width:0px
    style linkOutput fill:none,stroke:none,stroke-width:0px
```

Key configuration details in `native/CMakeLists.txt`:
* **Compiler Enforcement:** Aborts execution with a fatal error if `CMAKE_CXX_COMPILER_ID` is not Clang [native/CMakeLists.txt:11-15]().
* **Linker Submodule Integration:** Embeds `mcpelauncher-linker` from `${CORDIAL_LINKER_DIR}` [native/CMakeLists.txt:21-25]().
* **`PATH_MAX` Hardening:** Overrides upstream's undersized `PATH_MAX=256` compile definition to `4096` on the `linker` target to prevent stack overflows and glibc fortification failures (`*** buffer overflow detected ***` via `__realpath_chk`) inside Flatpak environments [native/CMakeLists.txt:27-75]().
* **Audio Backend Header Detection:** Bypasses unreliable `pkg-config` paths (such as mismatched Homebrew search paths) by using direct header searches (`find_path`) for PipeWire (`libpipewire-0.3`, `libspa-0.2`) and PulseAudio headers, ensuring OpenSL ES and AAudio backends compile correctly when headers exist [native/CMakeLists.txt:82-132]().

Sources:
- `native/CMakeLists.txt:1-132`

---

## Cargo Build Script and Patched Overlay Integration

The Cargo build script for `cordial-linker-sys` (`crates/cordial-linker-sys/build.rs`) orchestrates patch application and native build invocation. To avoid modifying submodule working trees (which would flag the workspace as `-dirty` under version control), patches are applied to a staging overlay inside `OUT_DIR` [crates/cordial-linker-sys/build.rs:26-33]().

```mermaid
graph TD
    subbuild["crates/cordial-linker-sys/build.rs"] -->|Reads Patches| applyRs["patches/apply.rs: patched_overlay()"]
    applyRs -->|Stages Files| stageDir["OUT_DIR/mcpelauncher-linker.stage"]
    stageDir -->|Applies git apply / patch| patchedStage["Staged & Patched Files"]
    patchedStage -->|Mirrors Tree| overlayDir["OUT_DIR/mcpelauncher-linker"]
    overlayDir -->|Configured By| cmakeConf["native/CMakeLists.txt"]
    cmakeConf -->|Links Libraries| rustcLink["rustc-link-lib=static=*"]

    style subbuild fill:none,stroke:none,stroke-width:0px
    style applyRs fill:none,stroke:none,stroke-width:0px
    style stageDir fill:none,stroke:none,stroke-width:0px
    style patchedStage fill:none,stroke:none,stroke-width:0px
    style overlayDir fill:none,stroke:none,stroke-width:0px
    style cmakeConf fill:none,stroke:none,stroke-width:0px
    style rustcLink fill:none,stroke:none,stroke-width:0px
```

The helper function `patched_overlay` in `patches/apply.rs` executes the following validation and staging logic:
1. **Extraction of Touched Files:** Inspects patch headers (`+++ b/`) to identify files requiring modifications [patches/apply.rs:60-73]().
2. **Staging & Verification:** Copies pristine submodule files into a staging directory under `OUT_DIR` and attempts patch application using `git apply` or GNU `patch` (with `GIT_CEILING_DIRECTORIES` set to prevent path resolution escaping into the parent repository) [patches/apply.rs:76-118]().
3. **Idempotency:** Automatically detects if a patch is already applied (`--check --reverse`), warning developers rather than failing, while halting on malformed or mismatched states [patches/apply.rs:120-134]().
4. **Mirroring:** Reconstructs a complete directory tree combining unlinked symlinks for pristine files and real files for patched targets [patches/apply.rs:136-151]().

`crates/cordial-linker-sys/build.rs` links the resulting static libraries in strict dependency order:
* `cordial_linker_shim` [crates/cordial-linker-sys/build.rs:60]()
* `cordial_jni_shim` [crates/cordial-linker-sys/build.rs:61]()
* `cordial_liblog` [crates/cordial-linker-sys/build.rs:62]()
* `jnivm` [crates/cordial-linker-sys/build.rs:63]()
* `logger` (must follow `jnivm` to satisfy references to `Log::debug`) [crates/cordial-linker-sys/build.rs:64-66]()
* `linker` [crates/cordial-linker-sys/build.rs:67]()

Sources:
- `crates/cordial-linker-sys/build.rs:1-105`
- `patches/apply.rs:1-151`

---

## Third-Party Submodules and Architecture

Cordial integrates external dependencies via Git submodules defined in `.gitmodules`:

| Submodule Path | Upstream Repository | Purpose in Cordial |
| -------------- | ------------------- | ------------------ |
| `third_party/mcpelauncher-linker` | `github.com/minecraft-linux/mcpelauncher-linker` | AOSP bionic loader and `libdl` host implementation [native/CMakeLists.txt:17-23](). |
| `third_party/libjnivm` | `github.com/ChristopherHX/libjnivm` | JNI Virtual Machine implementation providing Java/Kotlin runtime emulation for C++ native callbacks [native/jni_shim.cpp:5-132](). |
| `third_party/dynarmic` | `github.com/azahar-emu/dynarmic` | ARM64-to-x86-64 JIT translator supporting guest architecture execution on VR/Quest builds [.gitmodules:7-9](). |

Sources:
- `.gitmodules:1-10`
- `native/CMakeLists.txt:17-25`
- `native/jni_shim.cpp:5-132`

---

## Patch Inventory and Mechanics

Patches located in `patches/` modify the vendored loader (`mcpelauncher-linker`) to support advanced runtime requirements, instrumentation, and security hardening.

### 0001 — Map Engine Text Read-Only
By default, `ElfReader::LoadSegments` mapped every `PT_LOAD` segment with `PROT_EXEC | PROT_WRITE`, leaving `libroblox.so`'s 106 MB text segment `rwxp` for the entire process lifetime [patches/README.md:33-40](). Patch `0001` restores segment protection according toELF header flags, sealing code segments as read-only (`r-xp`) to prevent exploitation vectors and unauthorized in-process hooking primitives [patches/README.md:41-47]().

### 0005 — Parse RELR Dynamic Tags
Restores the parsing of `DT_RELR` and `DT_ANDROID_RELR` dynamic relocation tags in `soinfo::prelink_image()` [patches/0005-parse-relr-dynamic-tags.patch:5-27](). Without this patch, packed libraries (such as the Quest build's `libovrplatformloader.so`) fail to apply relative relocations, triggering a `SIGSEGV` at initialization [patches/0005-parse-relr-dynamic-tags.patch:10-16]().

### 0006 — Link Guest Architecture Objects
Enables loading and running ARM64 guest objects within an x86-64 host process when `--guest-arm64` is active [crates/cordial-linker-sys/build.rs:19-23]().
* **ELF Machine Validation:** Bypasses strict `e_machine` checks for guest targets (`EM_AARCH64`) [patches/0006-link-guest-arch-objects.patch:16-22]().
* **Guest Text Mapping:** Forces guest text segments to be mapped without `PROT_EXEC`, ensuring that any stray host jump faults immediately [patches/0006-link-guest-arch-objects.patch:26-32]().
* **Relocation Translation (`guest_reloc_types`):** Translates ARM64 relocation types (`R_AARCH64_ABS64`, `R_AARCH64_GLOB_DAT`, `R_AARCH64_JUMP_SLOT`, `R_AARCH64_RELATIVE`) into generic equivalents applicable by the host loader [patches/0006-link-guest-arch-objects.patch:80-123]().

Sources:
- `patches/README.md:1-124`
- `patches/0005-parse-relr-dynamic-tags.patch:1-28`
- `patches/0006-link-guest-arch-objects.patch:1-177`

---

# Page: Package Formats

# Package Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adr/ADR-032-appimage-build-base-moves-to-ubuntu-24-04.md](docs/adr/ADR-032-appimage-build-base-moves-to-ubuntu-24-04.md)
- [packaging/appimage/AppRun](packaging/appimage/AppRun)
- [packaging/appimage/build-appimage.sh](packaging/appimage/build-appimage.sh)
- [packaging/apt/build-repo.sh](packaging/apt/build-repo.sh)
- [packaging/aur/.gitignore](packaging/aur/.gitignore)
- [packaging/aur/cordial-bin/.SRCINFO](packaging/aur/cordial-bin/.SRCINFO)
- [packaging/aur/cordial-bin/PKGBUILD](packaging/aur/cordial-bin/PKGBUILD)
- [packaging/aur/cordial-bin/cordial-bin.install](packaging/aur/cordial-bin/cordial-bin.install)
- [packaging/aur/cordial-git/.SRCINFO](packaging/aur/cordial-git/.SRCINFO)
- [packaging/aur/cordial-git/PKGBUILD](packaging/aur/cordial-git/PKGBUILD)
- [packaging/aur/cordial-git/cordial-git.install](packaging/aur/cordial-git/cordial-git.install)
- [packaging/aur/cordial/cordial.install](packaging/aur/cordial/cordial.install)
- [packaging/deb/build-deb.sh](packaging/deb/build-deb.sh)
- [packaging/deb/control.in](packaging/deb/control.in)
- [packaging/deb/postinst](packaging/deb/postinst)
- [packaging/io.github.luohoa97.Cordial.yml](packaging/io.github.luohoa97.Cordial.yml)
- [packaging/nix/README.txt](packaging/nix/README.txt)
- [packaging/nix/package.nix](packaging/nix/package.nix)
- [packaging/rpm/cordial.spec](packaging/rpm/cordial.spec)
- [packaging/rpm/make-srpm.sh](packaging/rpm/make-srpm.sh)

</details>



## Purpose and Scope

This page details the packaging and release engineering infrastructure for Cordial across diverse Linux distributions and deployment mediums. Because Cordial is structured as a virtual Cargo workspace containing multiple binaries (`cordial-shell` and `cordial-run`) [packaging/deb/build-deb.sh:4-8]() that link complex system dependencies, vendor native components (like `mcpelauncher-linker` and `libjnivm`), and target strict sandbox profiles, standard distro tooling (such as simple cargo-deb or default spec macros) cannot be used unmodified. 

This document covers the Flatpak manifest, AppImage creation scripts and mount-namespace runtimes, Debian (`.deb`) packaging, RPM spec files for Fedora Copr, Arch Linux AUR packages (`cordial`, `cordial-git`, `cordial-bin`), Nix derivations, desktop metadata, and protocol handlers.

---

## 1. Flatpak Manifest and Sandbox Integration

Flatpak is the primary distribution target for Cordial, isolating the runtime environment while granting strictly controlled hardware access [packaging/io.github.luohoa97.Cordial.yml:1-7](). 

The Flatpak manifest is defined in `packaging/io.github.luohoa97.Cordial.yml`. It targets the GNOME runtime (`org.gnome.Platform`) version `50` [packaging/io.github.luohoa97.Cordial.yml:38-40]() because the UI layer is built on GTK4 and libadwaita [packaging/io.github.luohoa97.Cordial.yml:27-28](). 

### Sandbox Design Principles
The permission set specified under `finish-args` [packaging/io.github.luohoa97.Cordial.yml:67] enforces strict isolation:
* **No Host Escalation**: There is no `--filesystem=host` and no `--talk-name=org.freedesktop.Flatpak`, preventing arbitrary command execution or capability broker bypasses [packaging/io.github.luohoa97.Cordial.yml:10-15]().
* **Device Access**: Direct graphics and input access are granted via `--device=dri` and `--device=input` (required for gamepad and event nodes under `/dev/input`) [packaging/io.github.luohoa97.Cordial.yml:81-106]().
* **IPC Integration**: Named paths under `--filesystem=xdg-run/...` are scoped explicitly to allow Discord IPC socket detection for rich presence plugins without exposing the entire host user directory [packaging/io.github.luohoa97.Cordial.yml:20-24]().

```mermaid
graph TD
    subgraph "Flatpak Sandbox [io.github.luohoa97.Cordial.yml]"
        A["cordial-shell"] -->|Spawns| B["cordial-run"]
        B -->|Loads| C["libroblox.so"]
        D["Plugin Host / Deno"] -->|Mediated IPC| E["Capability Broker"]
    end
    
    subgraph "Host System"
        F["--device=dri"] -.->|GPU Acceleration| C
        G["--device=input"] -.->|Gamepad / Events| B
        H["XDG Runtime / Discord IPC"] -.->|Socket Bridge| D
    end

    classDef default stroke:#333,fill:#fff;
```
*Sources: [packaging/io.github.luohoa97.Cordial.yml:1-128]()*

---

## 2. Debian and RPM Native Packaging

Because Cordial is a Cargo workspace with multiple crates, standard packaging helpers like `cargo-deb` or `%cargo_install` are insufficient. Both Debian and RPM packaging scripts compile the binaries directly and assemble the package directory tree manually.

### RPM Spec and Source RPMs (`cordial.spec`)
The RPM specification file `packaging/rpm/cordial.spec` utilizes `clang` as the required compiler toolchain (`%global toolchain clang`) [packaging/rpm/cordial.spec:24] because AOSP bionic headers rely on C11 `_Atomic` extensions within C++ blocks, which standard GCC rejects with multiple compilation errors [packaging/rpm/cordial.spec:18-23](). 

The source RPM build script (`packaging/rpm/make-srpm.sh`) bundles two tarballs to support offline Copr builds:
1. The working tree including submodules (`mcpelauncher-linker`, `libjnivm`, `dynarmic`, etc.) [packaging/rpm/make-srpm.sh:8-10]() captured via `git archive` [packaging/rpm/make-srpm.sh:100-105]().
2. A vendored Cargo crate cache generated via `cargo vendor` [packaging/rpm/make-srpm.sh:108]().

### Debian Manual Staging (`build-deb.sh`)
The Debian build script `packaging/deb/build-deb.sh` sets `CC=clang` and `CXX=clang++` [packaging/deb/build-deb.sh:51], passes the git commit hash (`CORDIAL_GIT_SHA`) [packaging/deb/build-deb.sh:59], and explicitly compiles the workspace with required features:

```bash
cargo build --release --locked \
    --features cordial-shell/webview,cordial-runtime/webview,cordial-runtime/vr
```
*(Source: [packaging/deb/build-deb.sh:69-70]())*

After compilation, `readelf` inspects `cordial-run` to ensure WebKitGTK linkages are present [packaging/deb/build-deb.sh:72-75](), binaries are stripped of debug symbols [packaging/deb/build-deb.sh:110](), and files are arranged alongside desktop entries and icons [packaging/deb/build-deb.sh:116-134]().

```mermaid
graph TD
    subgraph "Build Orchestrator"
        A["make-srpm.sh / build-deb.sh"] -->|Export Env| B["Clang Toolchain"]
        B -->|cargo build --release| C["cordial-shell & cordial-run binaries"]
    end
    
    subgraph "Staging Root"
        C -->|install -Dm755| D["/usr/bin/cordial-shell"]
        C -->|ln -sf| E["/usr/bin/cordial"]
        F["packaging/deb/control.in"] -->|Parsed by dpkg-deb| G["DEBIAN/control"]
    end

    classDef default stroke:#333,fill:#fff;
```
*Sources: [packaging/rpm/cordial.spec:1-134](), [packaging/deb/build-deb.sh:1-134](), [packaging/deb/control.in:1-44]()*

---

## 3. AppImage Construction and Namespace Runtime

AppImages package Cordial with distro-agnostic portability. However, complex dependencies like WebKitGTK rely on helper processes (`WebKitWebProcess`, `WebKitNetworkProcess`, `WebKitGPUProcess`), injected bundles, and external sandboxing tools (`bwrap`, `xdg-dbus-proxy`) located at absolute paths baked into `libwebkitgtk-6.0.so` [packaging/appimage/build-appimage.sh:9-14]().

### The AppRun Mount Namespace
Because different host distributions place WebKit helper paths in disparate locations (e.g., `/usr/libexec/webkitgtk-6.0` on Fedora vs. `/usr/lib/x86_64-linux-gnu/webkitgtk-6.0` on Ubuntu/Debian) [packaging/appimage/build-appimage.sh:28-32](), `packaging/appimage/AppRun` constructs a private mount namespace using bubblewrap (`bwrap`) at startup [packaging/appimage/AppRun:86-91](). This mounts an overlay over `/usr/libexec` backed by a private tmpfs, binding the bundled helper processes into the exact path expected by the bundled library without modifying the host system [packaging/appimage/AppRun:86-91]().

### ADR-032: Base Image Migration
As documented in `docs/adr/ADR-032-appimage-build-base-moves-to-ubuntu-24-04.md`, the AppImage build container base was migrated to `ubuntu:24.04` to match the declared `glibc 2.39` floor and prevent symbol version mismatches (`GLIBC_2.43` references) introduced by newer host distributions [docs/adr/ADR-032-appimage-build-base-moves-to-ubuntu-24-04.md:16-47]().

```mermaid
graph TD
    subgraph "AppImage Execution [AppRun]"
        A["AppImage Launch"] -->|Exports| B["LD_LIBRARY_PATH & GSETTINGS_SCHEMA_DIR"]
        A -->|Invokes bwrap| C["Private Mount Namespace"]
        C -->|Overlay /usr/libexec| D["Bind Bundled WebKit Helpers"]
        D -->|Executes| E["cordial-shell"]
    end

    classDef default stroke:#333,fill:#fff;
```
*Sources: [packaging/appimage/build-appimage.sh:1-14](), [packaging/appimage/AppRun:1-115](), [docs/adr/ADR-032-appimage-build-base-moves-to-ubuntu-24-04.md:1-119]()*

---

## 4. Arch Linux AUR Distribution

Cordial maintains three AUR packages to service different installation preferences: `cordial` (source build via makepkg), `cordial-git` (live VCS build), and `cordial-bin` (prebuilt binary repacked from GitHub release artifacts).

### PKGBUILD Variants and Submodules
The `cordial-git` package (`packaging/aur/cordial-git/PKGBUILD`) explicitly declares all required submodules (`mcpelauncher-linker`, `android_bionic`, `android_core`, `libjnivm`, `dynarmic` and its externals) as git sources to ensure offline build reproducibility [packaging/aur/cordial-git/PKGBUILD:115-135](). 

The `prepare()` function redirects submodule fetches to local repository clones provided by `makepkg` using `git submodule set-url`, overriding upstream URLs without requiring network access during the build phase [packaging/aur/cordial-git/PKGBUILD:139-160]().

### Prebuilt Binary (`cordial-bin`)
The `cordial-bin` package (`packaging/aur/cordial-bin/PKGBUILD`) downloads the precompiled `.pkg.tar.zst` artifact attached to GitHub releases by CI, verifying it against a pinned `sha256sum` trust anchor [packaging/aur/cordial-bin/PKGBUILD:3-32](). It uses `bsdtar` to unpack the artifact directly into `$pkgdir` while omitting internal pacman metadata files [packaging/aur/cordial-bin/PKGBUILD:63-67]().

```mermaid
graph TD
    subgraph "AUR Packaging Targets"
        A["cordial / cordial-git"] -->|PKGBUILD build()| B["Cargo Workspace Compile"]
        C["cordial-bin"] -->|PKGBUILD package()| D["Download GitHub release .pkg.tar.zst"]
        D -->|Verify sha256sums| E["Repackage untouched binaries"]
    end

    classDef default stroke:#333,fill:#fff;
```
*Sources: [packaging/aur/cordial-bin/PKGBUILD:1-67](), [packaging/aur/cordial-git/PKGBUILD:10-160]()*

---

## 5. Desktop Integration, Icons, and PartyDeck Handlers

Every native package integrates with desktop environments through shared desktop entries, mimetype handlers, and scalable icons.

* **Icon Assets**: Vector icons are installed under scalable hicolor directories (`packaging/icons/hicolor/scalable/apps/io.github.luohoa97.Cordial.svg` and its variants) [packaging/deb/build-deb.sh:116-119]().
* **Protocol Handlers**: Desktop entries register `x-scheme-handler/roblox-player` via `Exec=cordial-shell %u`, enabling browser-initiated deep links from web-based Roblox launch buttons to start the native client [packaging/deb/build-deb.sh:121-123]().
* **Plugin Assets**: First-party plugin manifests (`plugin.json`) and entry points (`main.ts`) are staged into `/usr/share/cordial/plugins/` as read-only system plugins [packaging/deb/build-deb.sh:124-132]().

```mermaid
graph TD
    subgraph "Desktop Session Integration"
        A["Web Browser URL Click"] -->|Triggers x-scheme-handler/roblox-player| B["io.github.luohoa97.Cordial.desktop"]
        B -->|Executes| C["cordial-shell %u"]
        C -->|Loads System Plugins| D["/usr/share/cordial/plugins/"]
        C -->|Renders UI Icons| E["/usr/share/icons/hicolor/scalable/apps/"]
    end

    classDef default stroke:#333,fill:#fff;
```
*Sources: [packaging/deb/build-deb.sh:116-134]()*

---

# Page: CI/CD Workflows and Repositories

# CI/CD Workflows and Repositories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/discord_release.py](.github/scripts/discord_release.py)
- [.github/scripts/test_discord_release.py](.github/scripts/test_discord_release.py)
- [.github/workflows/apt.yml](.github/workflows/apt.yml)
- [.github/workflows/attach-to-release.yml](.github/workflows/attach-to-release.yml)
- [.github/workflows/discord-release.yml](.github/workflows/discord-release.yml)
- [.github/workflows/flatpak.yml](.github/workflows/flatpak.yml)
- [.github/workflows/pacman.yml](.github/workflows/pacman.yml)
- [.github/workflows/publish-arch-packaging.yml](.github/workflows/publish-arch-packaging.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.github/workflows/yum.yml](.github/workflows/yum.yml)
- [docs/analysis/desktop-integration-audit.md](docs/analysis/desktop-integration-audit.md)
- [docs/design/apt-repository.md](docs/design/apt-repository.md)
- [docs/design/flatpak-remote-signing.md](docs/design/flatpak-remote-signing.md)
- [docs/design/pacman-repository.md](docs/design/pacman-repository.md)
- [docs/design/rpm-repository.md](docs/design/rpm-repository.md)
- [docs/releases/README.md](docs/releases/README.md)
- [docs/releases/v0.11.0.md](docs/releases/v0.11.0.md)
- [docs/releases/v0.12.0.md](docs/releases/v0.12.0.md)
- [docs/releases/v0.12.1.md](docs/releases/v0.12.1.md)
- [packaging/aur/PUBLISHING.md](packaging/aur/PUBLISHING.md)
- [packaging/build-flatpak.sh](packaging/build-flatpak.sh)
- [packaging/cordial.flatpakrepo](packaging/cordial.flatpakrepo)
- [packaging/cordial.repo](packaging/cordial.repo)
- [packaging/pacman/build-repo.sh](packaging/pacman/build-repo.sh)
- [packaging/rpm/build-repo.sh](packaging/rpm/build-repo.sh)

</details>



## Purpose and Scope
This page details the CI/CD pipeline, GitHub Actions workflows, containerised build environments, software packaging formats, repository publishing mechanisms (APT, Pacman, Yum, Flatpak), and the release engineering process for Cordial. The pipeline ensures multi-architecture test coverage (`x86_64` and `aarch64`), cryptographic signing of packages and repositories, and automated community release announcements.

---

## 1. Core Workflow Architecture and Testing Pipeline

The testing and validation framework runs on every push and pull request via `.github/workflows/test.yml` [__file://.github/workflows/test.yml:1-35]() and `.github/workflows/release.yml` [__file://.github/workflows/release.yml:66-108](). The execution topology coordinates container environments across Fedora, Ubuntu, and Arch Linux to verify compilation, dependencies, and native tests.

```mermaid
graph TD
    subgraph "CI Triggers"
        Push["Push to main / tag"] --> TestJob["test.yml (Fedora 44)"]
        Push --> RelJob["release.yml (Native packages)"]
        Push --> FlatJob["flatpak.yml (Flatpak SDK)"]
    end

    subgraph "Testing & Verification"
        TestJob --> CargoTest["cargo --workspace tests"]
        TestJob --> DenoCheck["issue-forms (Deno task check)"]
        TestJob --> PyTest["unittest discover (.github/scripts)"]
    end

    subgraph "Packaging & Distribution"
        RelJob --> DebBuild["Ubuntu 25.10 (.deb)"]
        RelJob --> RpmBuild["Fedora 44 (.rpm / AppImage)"]
        RelJob --> ArchBuild["Archlinux:base-devel (.pkg.tar.zst)"]
        
        DebBuild --> AptRepo["apt.yml (APT Repository)"]
        RpmBuild --> YumRepo["yum.yml (Yum/RPM Repository)"]
        ArchBuild --> PacmanRepo["pacman.yml (Pacman Repository)"]
        
        FlatJob --> PagesDeploy["GitHub Pages (OSTree remote)"]
    end

    Sources: .github/workflows/test.yml:1-131, .github/workflows/release.yml:66-108, .github/workflows/flatpak.yml:91-103
```

The `test` job executes inside a Fedora 44 container (`registry.fedoraproject.org/fedora:44`) matrixed over `x86_64` (`ubuntu-latest`) and `aarch64` (`ubuntu-24.04-arm`) runners [__file://.github/workflows/test.yml:37-47](). It installs required system development headers (including `gtk4-devel`, `libadwaita-devel`, `webkitgtk6.0-devel`, `pipewire-devel`, and `boost-devel` for `dynarmic`) before executing workspace test suites [__file://.github/workflows/test.yml:49-84](). Additionally, the workflow validates Discord issue forms using Deno and executes Python unit tests for workflow scripts [__file://.github/workflows/test.yml:85-131]().

Sources: [.github/workflows/test.yml:1-130](), [.github/workflows/release.yml:66-108]()

---

## 2. Flatpak Packaging and GitHub Pages Publication

Flatpak serves as a primary distribution target, built and published via `.github/workflows/flatpak.yml` [__file://.github/workflows/flatpak.yml:91-131]() and `packaging/build-flatpak.sh` [__file://packaging/build-flatpak.sh:1-93](). 

```mermaid
graph TD
    subgraph "Flatpak Build Pipeline"
        Manifest["io.github.luohoa97.Cordial.yml"] --> Builder["flatpak-builder"]
        Builder --> Sdk["org.gnome.Sdk//50"]
        Builder --> Runtime["org.gnome.Platform//50"]
        Builder --> Repo["target/flatpak-repo (OSTree)"]
        Repo --> UpdateRepo["flatpak build-update-repo"]
        UpdateRepo --> Bundle["target/cordial.flatpak"]
    end

    subgraph "GitHub Pages Integration"
        UpdateRepo --> PagesUpload["actions/deploy-pages"]
        PagesUpload --> RootPage["site/ (Web page)"]
        PagesUpload --> RepoPath["/repo/ (OSTree remote)"]
        PagesUpload --> FlatpakRepoFile["/cordial.flatpakrepo"]
    end

    Sources: .github/workflows/flatpak.yml:1-131, packaging/build-flatpak.sh:1-93
```

The workflow builds an OSTree repository inside the runner and publishes it to GitHub Pages alongside the project's static site [__file://.github/workflows/flatpak.yml:28-36](). The deployment uses a concurrency group `flatpak-pages` to serialize deployments, preventing race conditions on the Pages branch [__file://.github/workflows/flatpak.yml:130-131](). 
- **Branch Strategy:** The OSTree repository maintains two branches: `master` (updated on every push to `main`, representing the edge channel) and `stable` (updated only on tagged `v*` releases) [__file://.github/workflows/flatpak.yml:43-47]().
- **Remote Configuration:** Users consume this via `packaging/cordial.flatpakrepo`, which points to `https://luohoa97.github.io/cordial/repo/` [__file://packaging/cordial.flatpakrepo:1-47]().

Sources: [.github/workflows/flatpak.yml:1-131](), [packaging/build-flatpak.sh:1-92](), [packaging/cordial.flatpakrepo:1-46]()

---

## 3. Native Package Formats and Multi-Architecture Containers

Native packages (`AppImage`, `.deb`, `.rpm`, and Arch `.pkg.tar.zst`) are compiled via `.github/workflows/release.yml` [__file://.github/workflows/release.yml:66-134](). Each package format is constructed within its native target container family:

```mermaid
graph LR
    subgraph "Native Build Matrix"
        Code[("Repository Source")] --> FedoraJob["Fedora 44 Container"]
        Code --> UbuntuJob["Ubuntu 25.10 Container"]
        Code --> ArchJob["Archlinux Container"]

        FedoraJob --> RPM["cordial-<version>-1.amd64/arm64.rpm"]
        FedoraJob --> AppImg["cordial-<version>-x86_64.AppImage"]
        UbuntuJob --> DEB["cordial_<version>_amd64/arm64.deb"]
        ArchJob --> ArchPkg["cordial-<version>-1-x86_64.pkg.tar.zst"]
    end

    subgraph "Release Asset Attachment"
        RPM --> ReleaseUpload["gh release upload"]
        AppImg --> ReleaseUpload
        DEB --> ReleaseUpload
        ArchPkg --> ReleaseUpload
    end

    Sources: .github/workflows/release.yml:66-134
```

- **AppImage and RPM:** Built inside `registry.fedoraproject.org/fedora:44` containers, matrixed across `x86_64` and `aarch64` architectures [__file://.github/workflows/release.yml:25-50](). Dependencies are resolved using `dnf builddep` against generated SRPMs.
- **DEB:** Built inside `ubuntu:25.10` containers across `x86_64` and `aarch64`, utilizing control files defined in `packaging/deb/control.in` [__file://.github/workflows/release.yml:25-50]().
- **Arch Package:** Built via `makepkg` inside `archlinux:base-devel` for `x86_64` [__file://.github/workflows/release.yml:49-64]().

Sources: [.github/workflows/release.yml:66-134]()

---

## 4. Repository Publishing Pipelines (APT, Yum, Pacman)

Package repositories for Debian-based (`apt.yml`), Red Hat-based (`yum.yml`), and Arch-based (`pacman.yml`) distributions ingest artifacts produced by `release.yml` and publish cryptographically signed package repositories [__file://.github/workflows/apt.yml:1-94](), [__file://.github/workflows/pacman.yml:1-68]().

```mermaid
graph TD
    subgraph "Repository Automation"
        ReleaseRun["release.yml Completed"] --> WorkflowRun["workflow_run / workflow_dispatch"]
        WorkflowRun --> DownloadArt["actions/download-artifact"]
        
        DownloadArt --> SignCheck{"Signing Key Present?"}
        SignCheck -->|Yes| ImportGPG["Import OpenPGP Key (GNUPGHOME)"]
        SignCheck -->|No| SkipPublish["Refuse Unsigned Repo & Exit"]

        ImportGPG --> GenRepo["Generate Metadata (dpkg-scanpackages / repo-add / createrepo)"]
        GenRepo --> SignMeta["Sign Release / repomd.xml"]
        SignMeta --> UploadArtifact["Upload Repository Artifact"]
        UploadArtifact --> PagesAssemble["Flatpak/Pages Assembly Pipeline"]
    end

    Sources: .github/workflows/apt.yml:1-123, .github/workflows/pacman.yml:1-118
```

- **APT Repository (`apt.yml`):** Downloads built `.deb` files, organizes them into a `dists/stable/` and `pool/main/` tree using `dpkg-scanpackages`, and signs the `Release` file (`InRelease` / `Release.gpg`) using `APT_GPG_PRIVATE_KEY` [__file://.github/workflows/apt.yml:1-123](). Unsigned repositories are blocked because `apt` requires valid cryptographic validation [__file://docs/design/apt-repository.md:37-55]().
- **Pacman Repository (`pacman.yml`):** Ingests `cordial-arch` artifacts, invokes `repo-add` inside an `archlinux:base-devel` container, and signs the database with `ARCH_GPG_PRIVATE_KEY` [__file://.github/workflows/pacman.yml:1-159]().
- **Pages Integration:** Because GitHub Pages utilizes a single deployment target managed by `flatpak.yml`, repository workflows upload their generated trees as artifacts. `flatpak.yml` pulls these artifacts into the final Pages staging tree during assembly [__file://.github/workflows/apt.yml:17-30](), [__file://.github/workflows/pacman.yml:25-30]().

Sources: [.github/workflows/apt.yml:1-123](), [.github/workflows/pacman.yml:1-159](), [docs/design/apt-repository.md:37-55]()

---

## 5. Release Engineering, Sign-in, and Announcements

Releases are orchestrated through tagging and automated workflows that handle asset attachment, cryptographic verification, and Discord broadcasts.

```mermaid
graph TD
    subgraph "Release Orchestration"
        TagPush["Git Tag Push (v*)"] --> RelWorkflow["release.yml / flatpak.yml"]
        RelWorkflow --> CreateRel["attach-to-release.yml (gh release create)"]
        CreateRel --> UploadAssets["Upload Native Binaries & Flatpak Bundles"]
        UploadAssets --> DispatchDiscord["Dispatch discord-release.yml"]
    end

    subgraph "Discord Announcement"
        DispatchDiscord --> PollAssets["Poll Release Assets (settle check)"]
        PollAssets --> FetchNotes["Read docs/releases/vX.Y.Z.md"]
        FetchNotes --> FormatEmbed["Trim notes to Discord 4096-char limit"]
        FormatEmbed --> SendWebhook["POST Webhook to Discord Channel"]
    end

    Sources: .github/workflows/discord-release.yml:28-138
```

- **Cosign and Asset Attachment (`attach-to-release.yml`):** Handles the creation of GitHub releases and signs generated artifacts.
- **Discord Release Announcer (`discord-release.yml`):** Automatically announces published releases in the Cordial Discord server [__file://.github/workflows/discord-release.yml:1-46](). It polls the GitHub API until release assets settle (ensuring no announcement is sent for an empty release page), parses the corresponding release notes from `docs/releases/vX.Y.Z.md`, truncates them to fit Discord embed limits (4,096 characters), and submits the payload via webhook [__file://.github/workflows/discord-release.yml:109-138]().

Sources: [.github/workflows/discord-release.yml:1-138]()

---

## 6. Versioning, Changelog, and Release Notes Process

Cutting a release requires synchronizing version identifiers across six files [__file://docs/releases/README.md:12-28](). Failure to update any of these files causes CI checks or packaging scripts to fail (e.g., mismatching `PKGBUILD` source tags) [__file://docs/releases/README.md:14-18]().

| File Path | Role in Versioning & Release |
| :--- | :--- |
| `Cargo.toml` (`[workspace.package] version`) | The source of truth for versioning. Read by `crates/cordial-shell/src/version.rs` and sent in User-Agent headers [__file://docs/releases/README.md:22](). |
| `Cargo.lock` | Locks crate dependencies across all five workspace members via `cargo update --workspace` [__file://docs/releases/README.md:23](). |
| `docs/releases/vX.Y.Z.md` | Authoritative release notes detailing features, changes, and known breakage [__file://docs/releases/README.md:24](). |
| `packaging/aur/cordial/PKGBUILD` | Pins the source tag (`#tag=v$pkgver`) for Arch Linux packaging [__file://docs/releases/README.md:25](). |
| `packaging/aur/cordial/.SRCINFO` | Hand-maintained Arch metadata mirroring `PKGBUILD` [__file://docs/releases/README.md:26](). |
| `packaging/io.github.luohoa97.Cordial.metainfo.xml` | AppStream metadata displaying `<release>` entries in software centers [__file://docs/releases/README.md:27](). |

`CHANGELOG.md` is deprecated for individual releases and terminates at version `0.6.0`; all subsequent releases are documented via dedicated markdown files under `docs/releases/`, which are automatically indexed by `tools/docs-site/build.py` [__file://docs/releases/README.md:29-30](), [__file://docs/releases/README.md:77-82]().

Sources: [docs/releases/README.md:1-82]()

---

# Page: Developer Tooling and Project Infrastructure

# Developer Tooling and Project Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-runtime/src/recording.rs](crates/cordial-runtime/src/recording.rs)
- [crates/cordial-shell/src/branding.rs](crates/cordial-shell/src/branding.rs)
- [docs/adr/ADR-059-recording-is-the-swapchain-read-on-a-timer-handed-to-ffmpeg.md](docs/adr/ADR-059-recording-is-the-swapchain-read-on-a-timer-handed-to-ffmpeg.md)
- [docs/recording.md](docs/recording.md)
- [packaging/icons/hicolor/scalable/apps/io.github.luohoa97.Cordial.Frostbite.svg](packaging/icons/hicolor/scalable/apps/io.github.luohoa97.Cordial.Frostbite.svg)
- [site/compare.html](site/compare.html)
- [site/index.html](site/index.html)
- [site/robots.txt](site/robots.txt)
- [site/sitemap.xml](site/sitemap.xml)
- [tools/cordial-mcp.py](tools/cordial-mcp.py)

</details>



This page provides an overview of the developer tooling, harness scripts, issue automation, website, and documentation infrastructure maintained under `tools/` and `site/`. Cordial relies on a suite of testing harnesses, AI agent control surfaces, automated issue bridging, and static site tooling to support development and user onboarding.

For comprehensive details on specific sub-systems, refer to the child pages:
- [E2E Harnesses and Probes](#9.1)
- [Discord Issue Bridge](#9.2)
- [Website and Documentation Site](#9.3)

---

## 9.1. E2E Harnesses and Probes

The `tools/` directory contains various automation scripts, test harnesses, and probes used for end-to-end testing, gesture verification, and engine telemetry analysis. These tools include pointer and keyboard simulation holders, Hyprland drag handlers, touch compositor proxies, text input E2E test scripts, startup freeze surveys, flog channel surveys, Dex method analyzers, and the Sober corpus comparison utilities.

Additionally, developer tooling includes the MCP server implementation in `tools/cordial-mcp.py`, which allows AI agents and external scripts to drive and inspect a running Cordial instance via its control socket (`tools/cordial-mcp.py:61-110`).

```mermaid
graph TD
    subgraph "Natural Language / Agent Space"
        A["AI Agent or Tester"] -->|"Invokes MCP"| B["tools/cordial-mcp.py"]
    end
    subgraph "Code Entity Space"
        B -->|"Connects to Unix Socket"| C["Cordial: Cordial.send()"]
        C -->|"Reads pid()"| D["Process Runtime"]
        D -->|"Exposes Swapchain & Input"| E["native/accessibility.cpp"]
    end
```

Sources: [tools/cordial-mcp.py:1-110]()

---

## 9.2. Discord Issue Bridge

The Discord issue bridge (`tools/discord-bridge`) is a Deno and Cloudflare Worker application that transforms Discord user interactions, commands, and reports directly into GitHub issues. It automates issue forms, tag application, label routing, edit flows, and deployment pipelines. 

This bridge serves as the primary gateway for community bug reports, bridging Discord slash commands and message components into structured GitHub issues complete with logs and environment diagnostics.

For details, see [Discord Issue Bridge](#9.2).

---

## 9.3. Website and Documentation Site

The project web presence and documentation infrastructure are housed under `site/` and built via `tools/docs-site`. The public website comprises static pages (`site/index.html`, `site/compare.html`), structured sitemaps (`site/sitemap.xml`), robots directives (`site/robots.txt`), and branding assets.

The visual identity and branding rules (such as seasonal branding like Frostbite) are governed by `crates/cordial-shell/src/branding.rs` and matching icon vectors like `packaging/icons/hicolor/scalable/apps/io.github.luohoa97.Cordial.Frostbite.svg`.

```mermaid
graph TD
    subgraph "Natural Language / Web Space"
        A["Landing Page"] -->|Refers to| B["site/index.html"]
        C["Comparison Page"] -->|Refers to| D["site/compare.html"]
    end
    subgraph "Code Entity Space"
        E["Branding Engine"] -->|Defines Brand::Frostbite| F["crates/cordial-shell/src/branding.rs"]
        F -->|Selects Icon| G["packaging/icons/hicolor/scalable/apps/io.github.luohoa97.Cordial.Frostbite.svg"]
        H["Sitemap Generator"] -->|Builds| I["site/sitemap.xml"]
    end
```

Sources: [site/index.html:1-31](), [site/sitemap.xml:1-13](), [crates/cordial-shell/src/branding.rs:35-76](), [packaging/icons/hicolor/scalable/apps/io.github.luohoa97.Cordial.Frostbite.svg:1-27]()

---

# Page: E2E Harnesses and Probes

# E2E Harnesses and Probes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-runtime/src/flog-number-silences.txt](crates/cordial-runtime/src/flog-number-silences.txt)
- [crates/cordial-runtime/src/flog_shape.rs](crates/cordial-runtime/src/flog_shape.rs)
- [docs/adr/ADR-060-hyprland-takes-the-camera-button-when-the-lock-activates.md](docs/adr/ADR-060-hyprland-takes-the-camera-button-when-the-lock-activates.md)
- [docs/analysis/flog-channel-shapes.tsv](docs/analysis/flog-channel-shapes.tsv)
- [tools/flog_channel_survey.py](tools/flog_channel_survey.py)
- [tools/hyprland-drag-e2e.py](tools/hyprland-drag-e2e.py)
- [tools/pointer-lock-e2e.py](tools/pointer-lock-e2e.py)
- [tools/test_flog_channel_survey.py](tools/test_flog_channel_survey.py)
- [tools/text-input-e2e.py](tools/text-input-e2e.py)
- [tools/touch-compositor/README.md](tools/touch-compositor/README.md)
- [tools/touch-compositor/touch-e2e.py](tools/touch-compositor/touch-e2e.py)
- [tools/touch-compositor/wl-touch-proxy.py](tools/touch-compositor/wl-touch-proxy.py)
- [tools/verify-slash-fix.py](tools/verify-slash-fix.py)
- [tools/wl-keyboard-holder.c](tools/wl-keyboard-holder.c)
- [tools/wl-pointer-holder.c](tools/wl-pointer-holder.c)

</details>



This page details the implementation, architecture, and usage of the end-to-end (E2E) harnesses, mock compositors, virtual input proxies, and diagnostic probes located in the `tools/` directory of the Cordial codebase. These tools provide rigorous validation of Wayland/X11 protocol interactions, complex input edge cases (such as pointer locks and camera drags under Hyprland), touch compositor behaviors, text input rendering, and runtime configuration safety checks (such as FLog channel shape validations).

---

## 1. Purpose and Scope of Testing Infrastructure

Cordial runs Roblox's native Android build on Linux via a bionic linker and translation layer without emulation. Because low-level graphical operations, window management, and input routing depend tightly on host display servers (Wayland compositors or X11 WMs), standard unit tests are insufficient to catch protocol races, seat capability drops, or swapchain bugs. 

The `tools/` harness suite solves this by:
- Running tests inside isolated, nested Wayland compositors (such as `sway`, `cage`, or `kwin_wayland` hosting nested `Hyprland`) rather than the user's active session [tools/text-input-e2e.py:34-35](), [tools/hyprland-drag-e2e.py:12-14]().
- Employing persistent virtual input device daemons (`wl-pointer-holder` and `wl-keyboard-holder`) that outlive device creation races [tools/wl-pointer-holder.c:1-14](), [tools/wl-keyboard-holder.c:1-12]().
- Providing bidirectional development control sockets (`devctl`) for live state inspection (e.g., querying real-time textbox contents or pointer lock states) [tools/text-input-e2e.py:79-122](), [tools/hyprland-drag-e2e.py:82-102]().

---

## 2. Persistent Virtual Input Holders

### Implementation and Rationale
Standard testing tools like `wlrctl` create virtual input devices and exit immediately. Under Wayland, if a headless seat initializes with `capabilities: 0`, a transient device is often destroyed before the compositor processes it, or Cordial fails to bind `wl_keyboard`/`wl_pointer` because capabilities are read once at `open()` [tools/wl-keyboard-holder.c:16-21](). 

The codebase provides two persistent C-based virtual input daemons:
* **`tools/wl-pointer-holder.c`**: Connects via `zwlr_virtual_pointer_manager_v1`, stays alive, and parses line-oriented commands (`move`, `rel`, `down`, `up`, `click`, `scroll`) on `stdin`, printing `ok` upon completion [tools/wl-pointer-holder.c:1-37](). Crucially, it supports non-left buttons (`BTN_RIGHT`, `BTN_MIDDLE`) necessary for testing camera drags [tools/wl-pointer-holder.c:95-98]().
* **`tools/wl-keyboard-holder.c`**: Connects via `zwp_virtual_keyboard_manager_v1`, maps keysyms dynamically via `xkbcommon` layout scanning, and holds a keyboard device active for the entire client lifecycle [tools/wl-keyboard-holder.c:1-33]().

```mermaid
graph TD
    subgraph "Host Environment"
        Harness["Python Harness script<tools/text-input-e2e.py>"]
    end

    subgraph "Nested Compositor Workspace"
        Display["WAYLAND_DISPLAY socket"]
        PointerHolder["wl-pointer-holder daemon<tools/wl-pointer-holder.c>"]
        KeyboardHolder["wl-keyboard-holder daemon<tools/wl-keyboard-holder.c>"]
        Client["Cordial Client Process<cordial-run>"]
    end

    Harness -- "stdin: move / type / key" --> PointerHolder
    Harness -- "stdin: type / key / down" --> KeyboardHolder
    PointerHolder -- "zwlr_virtual_pointer_v1" --> Display
    KeyboardHolder -- "zwp_virtual_keyboard_manager_v1" --> Display
    Display --> Client

    style Harness fill:#f9f,stroke:#333,stroke-width:2px
    style Client fill:#bbf,stroke:#333,stroke-width:2px
```
*Sources:* `[tools/wl-pointer-holder.c:1-37]`, `[tools/wl-keyboard-holder.c:1-33]`, `[tools/text-input-e2e.py:62-146]()`

---

## 3. Hyprland Camera Drag and Pointer Lock E2E Harnesses

### Hyprland Drag Isolation and ADR-060 Validation
Issues #56 and #105 revealed a critical protocol flaw in Hyprland: when a pointer lock activates on a toplevel surface, Hyprland forces a pointer focus change that releases all currently pressed buttons and issues a `wl_pointer.button` release stamped with the *press* timestamp [docs/adr/ADR-060-hyprland-takes-the-camera-button-when-the-lock-activates.md:9-40](). 

To test and verify this fix (`ADR-060`), `tools/hyprland-drag-e2e.py` provisions a nested stack requiring Protocol Version 6 (`xdg_wm_base`), which standard sway/weston (version 5) cannot provide [tools/hyprland-drag-e2e.py:8-13](), [docs/adr/ADR-060-hyprland-takes-the-camera-button-when-the-lock-activates.md:46-53]().

```mermaid
graph TD
    subgraph "Isolation Runtime <RT>"
        KWin["kwin_wayland --virtual<socket: kw>"]
        Hyprland["Nested Hyprland<wayland backend>"]
        CordialApp["Cordial Runtime Engine"]
    end

    HarnessScript["tools/hyprland-drag-e2e.py"] -->|"spawns with private env"| KWin
    KWin -->|"offers xdg_wm_base v6"| Hyprland
    Hyprland -->|"runs client & zwlr_virtual_pointer_v1"| CordialApp
    CordialApp -->|"devctl socket"| DevctlInterface["Devctl pointerlock state"]
    DevctlInterface --> HarnessScript

    style KWin fill:#eee,stroke:#333,stroke-width:1px
    style Hyprland fill:#eee,stroke:#333,stroke-width:1px
    style CordialApp fill:#eee,stroke:#333,stroke-width:1px
```
*Sources:* `[tools/hyprland-drag-e2e.py:38-171]`, `[docs/adr/ADR-060-hyprland-takes-the-camera-button-when-the-lock-activates.md:1-125]`

---

## 4. Touch Compositor Protocol Proxy

To reproduce and resolve issue #36 (a `SIGSEGV` in `libgtk-4` on the first touch event over the engine canvas), Cordial implements a Wayland protocol proxy (`tools/touch-compositor/wl-touch-proxy.py`) rather than a full custom compositor [tools/touch-compositor/README.md:1-12]().

* **Proxy Mechanics**: It sits between the client and a headless `sway` compositor, forwarding all registry events while dynamically injecting touch capability bits into `wl_seat.capabilities` [tools/touch-compositor/README.md:7-9]().
* **Intercepted Interfaces**: It intercepts `wl_seat.get_touch`, instantiating proxy touch objects that translate explicit control commands into `wl_touch.down`, `motion`, `up`, `frame`, and `cancel` signals [tools/touch-compositor/README.md:8-10]().
* **Automation E2E**: `tools/touch-compositor/touch-e2e.py` automates launching sway, the proxy, and a signed-out `cordial-run` instance to verify that GTK canvas touch taps execute safely without faulting [tools/touch-compositor/README.md:16-17]().

---

## 5. Text Input E2E Harness

`tools/text-input-e2e.py` verifies the reliability of Cordial's Roblox text editor integration across multiple window visibilities (windowed, fullscreen, tiled, floating) and backends (Wayland sway vs. private X11 Xvfb) [tools/text-input-e2e.py:2-55]().

* **Visibility Checks**: Uses `grim` to capture compositor frame buffers, contrasting editor rectangles with and without active text strings [tools/text-input-e2e.py:52-54]().
* **Readback via Devctl**: Queries the `textbox` devctl verb to parse live internal fields (such as character counts, carets, and decoded string contents) directly from the running engine rather than relying solely on surface logs or passive screenshots [tools/text-input-e2e.py:28-32](), [tools/text-input-e2e.py:102-121]().

---

## 6. FLog Surveys and Configuration Health Probes

To address issue #13 (where passing an incorrect shape—such as a bare number instead of a severity name—silences `FLog` and `DFLog` channels), Cordial provides automated survey tools and runtime validation probes [crates/cordial-runtime/src/flog_shape.rs:1-14](), [tools/flog_channel_survey.py:1-40]().

### Survey Architecture & Probing Flow
1. **Binary Inventory Scan**: `tools/flog_channel_survey.py inventory` scans `libroblox.so` via memory-mapped regex parsing (`[FLog::Name]` / `[DFLog::Name]`) to extract all log channels defined in engine format strings [tools/flog_channel_survey.py:50-60]().
2. **Shape Generation**: Automatically generates test `flags.json` overrides specifying either numbers or severity names (`Verbose`, `Warning`, etc.) [tools/flog_channel_survey.py:124-126]().
3. **Scoring & Verification**: Compares baseline logs against number-injected and severity-injected runs to classify channels into verdicts (`either`, `severity-only`, `number-only`, `silenced-by-both`) [tools/flog_channel_survey.py:98-107]().
4. **Runtime Warning Integration**: `crates/cordial-runtime/src/flog_shape.rs` embeds findings (`flog-number-silences.txt`) and warns users at launch if an active flag override assigns a bare integer to a channel requiring a severity name [crates/cordial-runtime/src/flog_shape.rs:20-89]().

```mermaid
graph TD
    subgraph "Diagnostic Tools & Corpus"
        Binary["libroblox.so Binary"] -->|"regex TAG scan"| Inventory["flog_channel_survey.py inventory"]
        SurveyScript["flog_channel_survey.py score"] -->|"analyzes logs"| TSVCorpus["docs/analysis/flog-channel-shapes.tsv"]
        TSVCorpus --> SilenceList["crates/cordial-runtime/src/flog-number-silences.txt"]
    end

    subgraph "Runtime Enforcement"
        SilenceList --> FLogShapeModule["flog_shape.rs"]
        UserConfig["shell.json / flags.json overrides"] --> FLogShapeModule
        FLogShapeModule -->|"emits stderr warnings if bare number silences channel"| RuntimeLaunch["cordial-runtime bootstrap"]
    end

    style Binary fill:#eee,stroke:#333,stroke-width:1px
    style FLogShapeModule fill:#bbf,stroke:#333,stroke-width:2px
```
*Sources:* `[tools/flog_channel_survey.py:50-145]`, `[crates/cordial-runtime/src/flog_shape.rs:20-89]`, `[docs/analysis/flog-channel-shapes.tsv:1-135]`

---

# Page: Discord Issue Bridge

# Discord Issue Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-issue-bridge.yml](.github/workflows/deploy-issue-bridge.yml)
- [docs/adr/ADR-030-reports-arrive-from-discord.md](docs/adr/ADR-030-reports-arrive-from-discord.md)
- [docs/adr/ADR-048-labels-and-edits-from-discord.md](docs/adr/ADR-048-labels-and-edits-from-discord.md)
- [tools/discord-bridge/README.md](tools/discord-bridge/README.md)
- [tools/discord-bridge/avatar.png](tools/discord-bridge/avatar.png)
- [tools/discord-bridge/check.ts](tools/discord-bridge/check.ts)
- [tools/discord-bridge/components.ts](tools/discord-bridge/components.ts)
- [tools/discord-bridge/components_test.ts](tools/discord-bridge/components_test.ts)
- [tools/discord-bridge/deno.lock](tools/discord-bridge/deno.lock)
- [tools/discord-bridge/deps_test.ts](tools/discord-bridge/deps_test.ts)
- [tools/discord-bridge/discord.ts](tools/discord-bridge/discord.ts)
- [tools/discord-bridge/edit.ts](tools/discord-bridge/edit.ts)
- [tools/discord-bridge/edit_flow.ts](tools/discord-bridge/edit_flow.ts)
- [tools/discord-bridge/edit_test.ts](tools/discord-bridge/edit_test.ts)
- [tools/discord-bridge/github.ts](tools/discord-bridge/github.ts)
- [tools/discord-bridge/github_test.ts](tools/discord-bridge/github_test.ts)
- [tools/discord-bridge/interactions.ts](tools/discord-bridge/interactions.ts)
- [tools/discord-bridge/interactions_test.ts](tools/discord-bridge/interactions_test.ts)
- [tools/discord-bridge/issue_body.ts](tools/discord-bridge/issue_body.ts)
- [tools/discord-bridge/issue_body_test.ts](tools/discord-bridge/issue_body_test.ts)
- [tools/discord-bridge/issue_forms.ts](tools/discord-bridge/issue_forms.ts)
- [tools/discord-bridge/issue_forms_test.ts](tools/discord-bridge/issue_forms_test.ts)
- [tools/discord-bridge/labels.ts](tools/discord-bridge/labels.ts)
- [tools/discord-bridge/labels_test.ts](tools/discord-bridge/labels_test.ts)
- [tools/discord-bridge/main.ts](tools/discord-bridge/main.ts)
- [tools/discord-bridge/package-lock.json](tools/discord-bridge/package-lock.json)
- [tools/discord-bridge/package.json](tools/discord-bridge/package.json)
- [tools/discord-bridge/picker.ts](tools/discord-bridge/picker.ts)
- [tools/discord-bridge/picker_test.ts](tools/discord-bridge/picker_test.ts)
- [tools/discord-bridge/serve_deno.ts](tools/discord-bridge/serve_deno.ts)
- [tools/discord-bridge/setup.ts](tools/discord-bridge/setup.ts)
- [tools/discord-bridge/setup_test.ts](tools/discord-bridge/setup_test.ts)
- [tools/discord-bridge/waituntil_test.ts](tools/discord-bridge/waituntil_test.ts)
- [tools/discord-bridge/webhook.ts](tools/discord-bridge/webhook.ts)
- [tools/discord-bridge/webhook_test.ts](tools/discord-bridge/webhook_test.ts)
- [tools/discord-bridge/worker.ts](tools/discord-bridge/worker.ts)
- [tools/discord-bridge/wrangler.jsonc](tools/discord-bridge/wrangler.jsonc)

</details>



The `tools/discord-bridge` directory implements a stateless Deno and Cloudflare Worker service that bridges Discord user interactions (such as button clicks, modal submissions, and thread comments) directly to GitHub issues, issue templates, labels, and bi-directional comments. 

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Discord User Pressing Report Button"] --> B["Discord Modal Input"]
        B --> C["Discord Thread Discussion"]
    end

    subgraph "Code Entity Space"
        A -->|POST /interactions| D["main.ts: serve()"]
        D -->|verifyRequest| E["interactions.ts: handle()"]
        E -->|parseForm| F["issue_forms.ts: parseForm()"]
        E -->|createIssue| G["github.ts: GitHub.createIssue()"]
        E -->|openThread| H["discord.ts: Discord.openThread()"]
    end

    Sources: [tools/discord-bridge/main.ts:120-160](), [tools/discord-bridge/interactions.ts:177-185](), [tools/discord-bridge/issue_forms.ts:10-15](), [tools/discord-bridge/github.ts:161-176](), [tools/discord-bridge/discord.ts:95-121]()
```

## Stateless Architecture and State-Free Pairing

The bridge operates without a persistent database. Instead of tracking issue-to-thread mappings in an external datastore, it leverages the artifacts themselves: the Discord thread ID is stored inside a hidden HTML comment marker within the GitHub issue body, and the GitHub issue number is embedded in the Discord thread's opening name and message structure [docs/adr/ADR-030-reports-arrive-from-discord.md:70-77](), [tools/discord-bridge/issue_body.ts:7-16]().

Incoming HTTP traffic is routed through `tools/discord-bridge/main.ts`, which exposes three primary endpoints:
- `GET /health` [tools/discord-bridge/main.ts:133-137]() reports the template status and label synchronization state.
- `POST /interactions` [tools/discord-bridge/main.ts:143-160]() processes signed Discord interaction payloads after verifying the Ed25519 signature [tools/discord-bridge/verify.ts:1-30]().
- `POST /github` [tools/discord-bridge/main.ts:162-170]() handles GitHub webhook payloads, relaying tracker comments back to Discord threads [tools/discord-bridge/webhook.ts:1-40]().

```mermaid
graph TD
    subgraph "Request Routing Space"
        Req["HTTP Request"] --> Router["main.ts: serve()"]
        Router -->|GET /health| Health["Health Check"]
        Router -->|POST /interactions| Verify["verifyRequest()"]
        Verify -->|Valid Ed25519| Handle["interactions.ts: handle()"]
        Router -->|POST /github| Webhook["webhook.ts: verifyGitHubSignature()"]
    end

    Sources: [tools/discord-bridge/main.ts:120-170](), [tools/discord-bridge/verify.ts:1-20]()
```

## Issue Form Derivation and Modal Constraints

To prevent drift between GitHub issue templates and Discord reporting workflows, `.github/ISSUE_TEMPLATE/` YAML files serve as the single source of truth [tools/discord-bridge/issue_forms.ts:1-10](). 

The `parseForm` function reads these templates and adapts them to Discord's rigid modal limitations, enforcing a strict maximum of 5 top-level components per modal [tools/discord-bridge/issue_forms.ts:45-47](), [tools/discord-bridge/issue_forms_test.ts:32-50](). Fields that exceed this limit or fall into `WEB_ONLY_FIELDS` (such as `.zip` log archives) are gracefully separated into follow-up interaction flows [tools/discord-bridge/issue_forms.ts:87-97]().

```mermaid
graph TD
    subgraph "Form Derivation Pipeline"
        Template[".github/ISSUE_TEMPLATE/*.yml"] --> Parser["issue_forms.ts: parseForm()"]
        Parser --> Check["Modal Component Check <= 5"]
        Check -->|Fits| Placed["IssueForm.placed"]
        Check -->|Overflows| Dropped["IssueForm.dropped"]
        Placed --> Modal["discord.ts: modalFor()"]
    end

    Sources: [tools/discord-bridge/issue_forms.ts:10-48](), [tools/discord-bridge/issue_forms_test.ts:32-35]()
```

## Interaction Lifecycle and Resilient Asynchronous Execution

Discord mandates an interaction acknowledgment within a strict 3-second window. Because filing an issue and creating a thread involves multiple sequential GitHub and Discord API calls, modal submissions immediately acknowledge with an ephemeral deferred response (`ResponseType.DEFERRED_MESSAGE`) [tools/discord-bridge/interactions.ts:4-19](), [tools/discord-bridge/interactions.ts:117-120]().

The actual work is handed off asynchronously using Cloudflare's `ctx.waitUntil` via `background()` in `main.ts`, preventing isolate termination while ensuring robust error trapping through `reporting()` [tools/discord-bridge/main.ts:119-129](), [tools/discord-bridge/interactions.ts:136-163]().

```mermaid
graph TD
    subgraph "Interaction Execution Flow"
        DiscordReq["Discord POST /interactions"] --> Handler["interactions.ts: handle()"]
        Handler -->|Modal Submit| Defer["Return DEFERRED_MESSAGE"]
        Handler -->|Background Promise| Worker["main.ts: background()"]
        Worker -->|Create Issue| GitCreate["github.ts: createIssue()"]
        Worker -->|Open Thread| DiscOpen["discord.ts: openThread()"]
        Worker -->|Edit Original| DiscEdit["discord.ts: editOriginal()"]
    end

    Sources: [tools/discord-bridge/main.ts:120-160](), [tools/discord-bridge/interactions.ts:69-105]()
```

## GitHub and Discord Client Integration

The bridge authenticates with GitHub using a short-lived GitHub App installation token, minted via a PKCS#8 wrapped private key and application JWT [tools/discord-bridge/github.ts:1-115](). 

- `GitHub.createIssue` [tools/discord-bridge/github.ts:161-176]() creates issues using non-idempotent POST requests to avoid silent duplicate filings upon network timeouts.
- `GitHub.setIssueBody` [tools/discord-bridge/github.ts:186-190]() updates the issue body with the thread marker comment containing the paired Discord thread ID [tools/discord-bridge/issue_body.ts:47-54]().
- `Discord.openThread` [tools/discord-bridge/discord.ts:95-121]() handles forum and text-channel thread creation dynamically, falling back gracefully across channel types [tools/discord-bridge/discord.ts:85-94]().

```sources
Sources: [tools/discord-bridge/github.ts:81-115](), [tools/discord-bridge/discord.ts:95-121]()
```

## Deployment and CI/CD Pipeline

The bridge is automatically deployed to Cloudflare Workers on every push to `main` via GitHub Actions [.github/workflows/deploy-issue-bridge.yml:1-23](). 

The CI workflow enforces code quality and structural integrity before deployment:
1. Installs npm dependencies required for YAML parsing [.github/workflows/deploy-issue-bridge.yml:55-58]().
2. Executes `deno task check` to verify that all issue templates still conform to Discord modal constraints [.github/workflows/deploy-issue-bridge.yml:59-62]().
3. Runs the test suite via `deno task test` [.github/workflows/deploy-issue-bridge.yml:63-66]().
4. Deploys via Wrangler and pings the `/health` endpoint to verify live operation [.github/workflows/deploy-issue-bridge.yml:71-95]().

```mermaid
graph TD
    subgraph "Deployment Pipeline"
        Push["GitHub Push to main"] --> Checkout["actions/checkout@v4"]
        Checkout --> DenoSetup["deno-version: v2.x"]
        DenoSetup --> CheckForms["deno task check"]
        CheckForms --> RunTests["deno task test"]
        RunTests --> WranglerDeploy["wrangler deploy"]
        WranglerDeploy --> HealthCheck["curl /health"]
    end

    Sources: [.github/workflows/deploy-issue-bridge.yml:15-95]()
```

---

# Page: Website and Documentation Site

# Website and Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-plugins/src/broker.rs](crates/cordial-plugins/src/broker.rs)
- [crates/cordial-plugins/src/consent.rs](crates/cordial-plugins/src/consent.rs)
- [crates/cordial-plugins/src/denials.rs](crates/cordial-plugins/src/denials.rs)
- [crates/cordial-shell/src/branding.rs](crates/cordial-shell/src/branding.rs)
- [docs/HANDOVER.md](docs/HANDOVER.md)
- [docs/README.md](docs/README.md)
- [docs/adr/ADR-021-everything-is-a-plugin.md](docs/adr/ADR-021-everything-is-a-plugin.md)
- [docs/adr/ADR-050-other-runtimes-are-launched-not-built.md](docs/adr/ADR-050-other-runtimes-are-launched-not-built.md)
- [docs/asset-overrides.md](docs/asset-overrides.md)
- [docs/index.md](docs/index.md)
- [docs/plugin-development.md](docs/plugin-development.md)
- [docs/plugins-overview.md](docs/plugins-overview.md)
- [docs/rich-presence.md](docs/rich-presence.md)
- [packaging/flatpak-stable.sh](packaging/flatpak-stable.sh)
- [packaging/icons/hicolor/scalable/apps/io.github.luohoa97.Cordial.Frostbite.svg](packaging/icons/hicolor/scalable/apps/io.github.luohoa97.Cordial.Frostbite.svg)
- [site/compare.html](site/compare.html)
- [site/index.html](site/index.html)
- [site/robots.txt](site/robots.txt)
- [site/sitemap.xml](site/sitemap.xml)
- [tools/docs-site/build.py](tools/docs-site/build.py)

</details>



## Purpose and Scope

This page documents the infrastructure supporting Cordial's public web presence, static documentation pipelines, branding assets, and documentation organisation. This encompasses the static HTML landing pages (`site/`), the Python-based documentation build tool (`tools/docs-site/build.py`), the runtime application branding and dual-identity system (`crates/cordial-shell/src/branding.rs`), and the repository documentation tree (`docs/`).

---

## 1. Static Web Presentation (`site/`)

The public web presence consists of lightweight static HTML and XML files located in `site/`. The landing page is self-contained with embedded CSS rules supporting both light and dark modes via CSS custom properties (`:root` and `@media (prefers-color-scheme: dark)`), structured metadata for SEO, and Schema.org application definitions [site/index.html:1-53]().

The primary entry points are:
- `site/index.html`: The main landing page detailing Cordial's native architecture, comparison with alternative solutions (Sober, Waydroid), feature cards, and installation instructions [site/index.html:1-125]().
- `site/sitemap.xml`: XML sitemap containing location URLs, change frequencies, and relative priorities for search engine indexers [site/sitemap.xml:1-13]().
- `site/compare.html`: Detailed comparison metrics matrix.

```mermaid
graph TD
    subgraph "Natural Language Space"
      Visitor["Site Visitor"] --> Landing["Landing Page site/index.html"]
      SearchBot["Search Engine Crawler"] --> Sitemap["Sitemap site/sitemap.xml"]
    end
    subgraph "Code Entity Space"
      Landing --> HtmlHosting["GitHub Pages Static Hosting"]
      Sitemap --> HtmlHosting
      Compare["site/compare.html"] --> HtmlHosting
    end
```
*Sources: [site/index.html:1-53](), [site/sitemap.xml:1-13]()*

Sources: [site/index.html:1-53](), [site/sitemap.xml:1-13]()

---

## 2. Documentation Build Pipeline (`tools/docs-site/build.py`)

Cordial hosts its developer and user manuals within the `docs/` directory using standard Markdown files optimized for GitHub native rendering. To publish these files to the hosted documentation platform (`cordial.mintlify.app`), the project uses a transformation script located at `tools/docs-site/build.py` [docs/README.md:1-4](), [tools/docs-site/build.py:1-28]().

### Pipeline Implementation and Link Translation

The script reads navigation configurations from `docs/docs.json`, dynamically discovers release notes in `docs/releases/`, and rewrites relative links into root-relative Mintlify paths or absolute GitHub blob URLs [tools/docs-site/build.py:42-105]().

```mermaid
graph TD
    subgraph "Markdown Space"
      MarkdownFiles["docs/*.md files"] --> ConfigLoader["tools/docs-site/build.py load_config"]
      DocJson["docs/docs.json"] --> ConfigLoader
    end
    subgraph "Transformation Pipeline"
      ConfigLoader --> Rewriter["tools/docs-site/build.py rewrite"]
      Rewriter --> ComponentParser["tools/docs-site/build.py components"]
      ComponentParser --> RegionBuilder["tools/docs-site/build.py region"]
    end
    subgraph "MDX Output Space"
      RegionBuilder --> MintlifyOutput["Mintlify Compatible .mdx files"]
    end
```
*Sources: [tools/docs-site/build.py:42-145]()*

Key parsing functions within `tools/docs-site/build.py`:
- `load_config()`: Parses `docs.json` and dynamically constructs the Releases navigation group from version markdown files [tools/docs-site/build.py:42-61]().
- `published_pages()`: Recursively walks navigation definitions to compile a set of active page slugs [tools/docs-site/build.py:64-79]().
- `rewrite(target, src_rel, pages, assets)`: Resolves local relative paths, converting published documents to root-relative routes (`/path`) and referencing unmanaged files as GitHub URLs [tools/docs-site/build.py:89-104]().
- `components(lines, is_md)` and `region(kind, body)`: Translate standard GitHub callouts (`[!NOTE]`, `[!WARNING]`), HTML `<details>` tags, and step/tab HTML comments into equivalent Mintlify MDX component tags (`<Note>`, `<Accordion>`, `<Steps>`, `<Tabs>`, `<Card>`) [tools/docs-site/build.py:106-146]().

Sources: [tools/docs-site/build.py:1-247]()

---

## 3. Branding Assets, Theme, and Dynamic Dual-Identity (`crates/cordial-shell/src/branding.rs`)

To support a dynamic runtime identity, Cordial includes a branding subsystem in `crates/cordial-shell/src/branding.rs`. This subsystem switches the application's appearance and window title between **Cordial** and its alternate persona **Frostbite** on specific calendar dates (the northern hemisphere's winter solstice and April Fools' Day) or when forced via environment variables [crates/cordial-shell/src/branding.rs:1-35]().

### Brand Resolution Logic

The module defines the `Brand` enum, date checkers, and environment variable overrides [crates/cordial-shell/src/branding.rs:35-134]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      CalendarDate["Local Calendar Date"] --> DateCheck["frostbite_on month, day"]
      EnvironmentVar["Environment CORDIAL_BRAND"] --> BrandResolve["resolve override_value, month, day"]
    end
    subgraph "Code Entity Space"
      DateCheck --> BrandResolve
      BrandResolve --> OnceLockCheck["current OnceLock Brand"]
      OnceLockCheck --> NameSelection["Brand name and Brand icon"]
    end
```
*Sources: [crates/cordial-shell/src/branding.rs:35-134]()*

- `Brand` enum: Differentiates between `Brand::Cordial` and `Brand::Frostbite` [crates/cordial-shell/src/branding.rs:38-42]().
- `frostbite_on(month, day)`: Pure function returning true for December 21st `(12, 21)` and April 1st `(4, 1)` [crates/cordial-shell/src/branding.rs:78-87]().
- `resolve(override_value, month, day)`: Evaluates `CORDIAL_BRAND` overrides (`frostbite`, `cordial`) or falls back to calendar-based resolution [crates/cordial-shell/src/branding.rs:109-124]().
- `current()`: Caches resolved brand identity process-wide using `OnceLock<Brand>` [crates/cordial-shell/src/branding.rs:126-134]().

Associated SVG branding graphics reside in packaging asset paths, such as `packaging/icons/hicolor/scalable/apps/io.github.luohoa97.Cordial.Frostbite.svg` [packaging/icons/hicolor/scalable/apps/io.github.luohoa97.Cordial.Frostbite.svg:1-27]().

Sources: [crates/cordial-shell/src/branding.rs:1-311](), [packaging/icons/hicolor/scalable/apps/io.github.luohoa97.Cordial.Frostbite.svg:1-27]()

---

## 4. Documentation Organisation and Navigation (`docs/`)

The repository's internal documentation is organized under the `docs/` folder, structured around reference manuals, architecture notes, and Architecture Decision Records (ADRs) [docs/README.md:1-73]().

### Index Layout and Structure

The documentation root index (`docs/README.md`) provides structured entry points for contributors and users:
- **Core Working Notes**: `NEXT.md`, `status.md`, `HANDOVER.md` [docs/README.md:10-26]().
- **User & Operator Guides**: `install.md`, `fastflags.md`, `controllers.md`, `recording.md`, `rich-presence.md`, `shaders.md`, `mangohud.md`, `vr.md`, `nvidia.md`, `plugins.md` [docs/README.md:14-22]().
- **Architecture & Specifications**: `architecture.md`, `runtime-spec.md`, `findings.md`, `framework-api-inventory.md` [docs/README.md:23-30]().
- **ADR Index**: Numbered decision records ranging from `ADR-001` through to later architectural specifications [docs/README.md:32-73]().

Sources: [docs/README.md:1-111]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/cordial-linker-sys/src/lib.rs](crates/cordial-linker-sys/src/lib.rs)
- [crates/cordial-plugins/Cargo.toml](crates/cordial-plugins/Cargo.toml)
- [crates/cordial-plugins/src/capability.rs](crates/cordial-plugins/src/capability.rs)
- [crates/cordial-plugins/src/enablement.rs](crates/cordial-plugins/src/enablement.rs)
- [crates/cordial-plugins/src/host.rs](crates/cordial-plugins/src/host.rs)
- [crates/cordial-plugins/src/lib.rs](crates/cordial-plugins/src/lib.rs)
- [crates/cordial-plugins/src/manifest.rs](crates/cordial-plugins/src/manifest.rs)
- [crates/cordial-plugins/src/plugin_data.rs](crates/cordial-plugins/src/plugin_data.rs)
- [crates/cordial-plugins/src/preferences.rs](crates/cordial-plugins/src/preferences.rs)
- [crates/cordial-plugins/src/protocol.rs](crates/cordial-plugins/src/protocol.rs)
- [crates/cordial-plugins/src/sandbox.rs](crates/cordial-plugins/src/sandbox.rs)
- [crates/cordial-plugins/src/settings.rs](crates/cordial-plugins/src/settings.rs)
- [crates/cordial-runtime/src/android/editor_font.rs](crates/cordial-runtime/src/android/editor_font.rs)
- [crates/cordial-runtime/src/android/input.rs](crates/cordial-runtime/src/android/input.rs)
- [crates/cordial-runtime/src/android/wayland.rs](crates/cordial-runtime/src/android/wayland.rs)
- [crates/cordial-runtime/src/android/window.rs](crates/cordial-runtime/src/android/window.rs)
- [crates/cordial-runtime/src/bin/load.rs](crates/cordial-runtime/src/bin/load.rs)
- [crates/cordial-runtime/src/devctl.rs](crates/cordial-runtime/src/devctl.rs)
- [crates/cordial-runtime/src/plugin_host.rs](crates/cordial-runtime/src/plugin_host.rs)
- [crates/cordial-shell/src/host_window.rs](crates/cordial-shell/src/host_window.rs)
- [crates/cordial-shell/src/launch.rs](crates/cordial-shell/src/launch.rs)
- [crates/cordial-shell/src/lib.rs](crates/cordial-shell/src/lib.rs)
- [crates/cordial-shell/src/main.rs](crates/cordial-shell/src/main.rs)
- [crates/cordial-shell/src/settings.rs](crates/cordial-shell/src/settings.rs)
- [crates/cordial-shell/src/shell_config.rs](crates/cordial-shell/src/shell_config.rs)
- [crates/cordial-shell/src/window.rs](crates/cordial-shell/src/window.rs)
- [docs/NEXT.md](docs/NEXT.md)
- [docs/adr/ADR-018-plugin-sub-sandboxing.md](docs/adr/ADR-018-plugin-sub-sandboxing.md)
- [docs/install.md](docs/install.md)
- [native/android_classes.cpp](native/android_classes.cpp)
- [native/game_activity.cpp](native/game_activity.cpp)
- [native/init_params.cpp](native/init_params.cpp)
- [plugins/README.md](plugins/README.md)

</details>



## Purpose and Scope
This page provides precise technical definitions for Cordial-specific terms, architecture jargon, and system concepts. Each entry includes implementation details, data flow mechanics, and exact code pointers across the codebase.

---

## 1. Runtime, Linker & Core Architecture

### Bionic Linker
* **Definition**: A ported version of the Android Open Source Project (AOSP) bionic dynamic linker, retargeted to host Linux via `mcpelauncher-linker` and wrapped in `native/shim.cpp` [crates/cordial-linker-sys/src/lib.rs:1-7](). It `mmaps` and relocates Roblox’s unmodified `libroblox.so` binary rather than relying on the host glibc linker [README.md:88-90]().
* **Implementation & Data Flow**: 
  1. `cordial-load` or `cordial-run` calls `cordial_linker_init()` [crates/cordial-linker-sys/src/lib.rs:135-137]().
  2. Libraries (`libc.so`, `libandroid.so`, `libEGL.so`) are registered as virtual libraries with `cordial_linker_register` [crates/cordial-linker-sys/src/lib.rs:139-144]().
  3. ELF relocations are resolved at load time using `RTLD_NOW` [crates/cordial-linker-sys/src/lib.rs:74-75](). Unresolved imports fall back to host glibc or explicit stubs.
* **Sources**: `crates/cordial-linker-sys/src/lib.rs:1-149`, `README.md:86-100`

### libjnivm
* **Definition**: An in-process Java Native Interface (JNI) virtual machine implementation (`jnivm`) integrated into `native/android_classes.cpp` and `native/init_params.cpp` that emulates Android's ART (Android Runtime) environment for Roblox [native/android_classes.cpp:1-13]().
* **Implementation & Data Flow**: 
  - Exposes Java class mirrors (e.g., `DeviceStaticParams`, `NativeGLJavaInterface`, `NativeUserJavaInterface`) so that Roblox's native code can query platform configurations, device identifiers, and lifecycle callbacks [native/android_classes.cpp:1-13]().
  - Converts C++ objects to JNI `jobject` references via helper templates (`cordial::to_jni`) while maintaining reference tracking in local frames [native/init_params.cpp:53-73]().
* **Sources**: `native/android_classes.cpp:1-34`, `native/init_params.cpp:1-78`

### Dynarmic
* **Definition**: An ARM64-to-x86_64 user-space instruction translator used to run Roblox's Meta Quest (ARM64) APK build on x86-64 Linux host systems, or for guest architecture translation [crates/cordial-runtime/src/bin/load.rs:101-107]().
* **Implementation & Data Flow**:
  - Configured through linker hooks (`cordial_linker_set_guest_machine`) [crates/cordial-linker-sys/src/lib.rs:52-54]() to translate guest ELF code caches, handle exclusive monitors (`CORDIAL_GUEST_MONITOR`), and route guest-to-host system calls via `guest_libc`/`guest_sys`/`guest_jni` bridges [crates/cordial-runtime/src/bin/load.rs:101-125]().
* **Sources**: `crates/cordial-linker-sys/src/lib.rs:52-60`, `crates/cordial-runtime/src/bin/load.rs:101-125`

### Stub Symbol
* **Definition**: A placeholder function in the symbol resolution table (`cordial-runtime/src/symtab.rs`) that explicitly fails or aborts when an unimplemented Android API or framework call is invoked by `libroblox.so` [README.md:89-92]().
* **Implementation & Data Flow**: Unlike faking success (which conceals missing behavior and leads to obscure downstream crashes), stub symbols abort or log diagnostic traces (controlled by `CORDIAL_STUB_ABORT=1` and `CORDIAL_STUB_QUIET=1`) to surface API implementation gaps immediately [crates/cordial-runtime/src/bin/load.rs:112-113]().
* **Sources**: `README.md:88-95`, `crates/cordial-runtime/src/bin/load.rs:112-113`

### Idle Spin
* **Definition**: A condition where a thread (frequently the AGDK event loop or Vulkan swapchain acquisition thread) polls millions of times without progress, usually caused by compositor synchronization stalls or unreleased Wayland explicit sync points [docs/NEXT.md:66-70]().
* **Sources**: `docs/NEXT.md:25-70`

---

## 2. Component Mapping Diagram

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Linker["Bionic Linker"]
        NL_JNI["JNI Virtual Machine"]
        NL_Loader["Loader Binary"]
        NL_Window["Host Window"]
    end

    subgraph "CodeEntitySpace"
        CE_Linker["cordial_linker_sys::Library"]:::code
        CE_JNI["jnivm::ENV / android_classes.cpp"]:::code
        CE_Loader["cordial_load (load.rs)"]:::code
        CE_Window["cordial_shell::HostWindow"]:::code
    end

    NL_Linker --> CE_Linker
    NL_JNI --> CE_JNI
    NL_Loader --> CE_Loader
    NL_Window --> CE_Window

    classDef code font-family:monospace,background:#f4f4f4;
```
*Sources:* `crates/cordial-linker-sys/src/lib.rs:77-113`, `native/android_classes.cpp:1-20`, `crates/cordial-runtime/src/bin/load.rs:1-20`, `crates/cordial-shell/src/host_window.rs:1-15`

---

## 3. Android Framework & Startup Mechanics

### AGDK (Android Game Development Kit) & GameActivity
* **Definition**: The native Android libraries (`libgameactivity.so`) and event loops used by Roblox to handle lifecycle management, window creation, and touch/motion inputs without heavy Java UI wrappers [native/game_activity.cpp:1-15]().
* **Implementation & Data Flow**: Cordial provides shim implementations for `initializeNativeCode` and input queue processing, feeding ANativeWindow buffers directly to host Vulkan surfaces [native/game_activity.cpp:1-50]().
* **Sources**: `native/game_activity.cpp:1-50`, `crates/cordial-runtime/src/bin/load.rs:81-86`

### FastFlags
* **Definition**: Roblox's dynamic feature flag system (`flags.json`), controlling client-side configuration, experimental rendering paths, and engine behaviors [crates/cordial-runtime/src/flags.rs]().
* **Implementation & Data Flow**: Flags are pre-cached, imported from tools like Bloxstrap, Fishstrap, or Sober, and injected into the engine runtime during bootstrap initialization [README.md:115-116]().
* **Sources**: `crates/cordial-runtime/src/bin/load.rs:37-38`, `README.md:112-118`

### First / Second Regime
* **Definition**: The two distinct startup execution paths taken by the Roblox engine depending on the presence of a valid local flag cache (`flag_cache.dat`) [docs/NEXT.md:25-48]().
* **Implementation & Data Flow**:
  - **First Regime (Cache Miss)**: The engine answers bootstrap calls with `onFlagsFailed`, waits in state 11, fetches flags from the CDN (`getFlags: flag cache miss`), and runs `startLuaApp_` [docs/NEXT.md:32-37](). This regime is susceptible to startup freezes if render steps overlap incorrectly [docs/NEXT.md:66-83]().
  - **Second Regime (Cache Hit)**: The engine answers with `onFlagsLoaded` immediately, skips CDN flag fetches, initializes Lua apps at `onStart` (state 7), and ignores delayed post hooks [docs/NEXT.md:37-41]().
* **Sources**: `docs/NEXT.md:25-48`

### Post Gate
* **Definition**: The synchronization barrier and delay mechanism (controlled by `CORDIAL_POST_GATE`, `CORDIAL_LATE_POST_MS`, and `CORDIAL_POST_ASYNC`) that determines exactly when Cordial notifies the engine that startup parameters and surface handles are fully posted [docs/NEXT.md:55-85]().
* **Implementation & Data Flow**: Improper timing on the post thread can stall the GTK/Wayland main loop or trap the Vulkan render thread inside `vkAcquireNextImageKHR` [docs/NEXT.md:55-65]().
* **Sources**: `docs/NEXT.md:25-90`, `crates/cordial-runtime/src/bin/load.rs:112-120`

---

## 4. Startup Regime and Post Gate Flow

```mermaid
graph TD
    Start[Launch Cordial] --> CheckCache{flag_cache.dat present?}
    
    CheckCache -- "No (First Regime)" --> Miss[Engine logs: getFlags flag cache miss]
    Miss --> State11[Engine stays in State 11]
    State11 --> PostGate[Post Gate / CORDIAL_LATE_POST_MS]
    PostGate --> RenderInit[First Render Step: Bind Workspace]
    RenderInit --> FreezeCheck{Landed in freeze window?}
    FreezeCheck -- Yes --> ClassicFreeze[Classic Startup Freeze #92]
    FreezeCheck -- No --> Healthy[Healthy Startup]

    CheckCache -- "Yes (Second Regime)" --> Hit[Engine logs: onFlagsLoaded]
    Hit --> State7[Engine starts Lua App at State 7]
    State7 --> IgnorePost[Post call ignored / second regime]
    IgnorePost --> Healthy

    classDef default font-family:sans-serif;
```
*Sources:* `docs/NEXT.md:25-95`, `crates/cordial-runtime/src/bin/load.rs:1-125`

---

## 5. Graphics, Windowing & Host Integration

### Subsurface & HostWindow
* **Definition**: The architectural pattern where GTK4/libadwaita owns the primary host window (`HostWindow`), while the Roblox engine renders into a Wayland `wl_subsurface` (`wayland.rs`) positioned precisely over the window's content area [crates/cordial-runtime/src/android/wayland.rs:52-65](), [crates/cordial-shell/src/host_window.rs:1-15]().
* **Implementation & Data Flow**: 
  - `HostWindow` manages window decorations, header bars, and app IDs (`APP_ID = "Cordial"`) [crates/cordial-shell/src/host_window.rs:26-34]().
  - The Wayland backend utilizes `wl_subsurface.set_desync` and position latching to ensure engine frames synchronize correctly with GTK repaints [crates/cordial-runtime/src/android/wayland.rs:73-82]().
* **Sources**: `crates/cordial-runtime/src/android/wayland.rs:52-115`, `crates/cordial-shell/src/host_window.rs:1-75`

### WSI (Window System Integration)
* **Definition**: The Vulkan/EGL interposition layer that translates Android surface creation requests into Wayland (`wl_surface`/`wl_egl_window`) or X11 window surfaces [README.md:88-100]().
* **Implementation & Data Flow**: Interposes `vkGetInstanceProcAddr` and manages swapchain presentation modes, device gating, and ETC2 texture emulation [README.md:100-105]().
* **Sources**: `README.md:85-110`, `crates/cordial-runtime/src/android/window.rs:1-20`

### Devctl
* **Definition**: Cordial's internal automation and control socket (`CORDIAL_DEV_CONTROL`), enabling external test harnesses and agent scripts to inspect, drive, and automate running Roblox instances [crates/cordial-runtime/src/bin/load.rs:74-79]().
* **Sources**: `crates/cordial-runtime/src/bin/load.rs:74-79`, `crates/cordial-runtime/src/devctl.rs`

### Gamescope & PartyDeck
* **Definition**: Specialized host windowing environments and micro-compositors used to isolate or nest game output, manage multi-instance routing, or support specialized display setups [README.md:70-76](), [crates/cordial-shell/src/window.rs:1-40]().
* **Sources**: `README.md:70-78`, `crates/cordial-shell/src/window.rs:1-45`

---

## 6. Shell, Sessions & Build Management

### Store, Latest & CORDIAL_APK
* **Definition**: The content-hashed local build repository (`~/.local/share/cordial/store/`) that manages downloaded Roblox APK versions [README.md:112-118]().
* **Implementation & Data Flow**: 
  - `Latest` resolves the most recent cached or fetched build version [README.md:112-118]().
  - `CORDIAL_APK` overrides the build store path directly via environment configuration.
* **Sources**: `README.md:112-118`, `crates/cordial-shell/src/install.rs`

### Split APK
* **Definition**: APK bundles distributed in multiple architecture- or density-specific segments (e.g., base APK + split config APKs) that Cordial unpacks, verifies, and merges during build acquisition [README.md:112-118]().
* **Sources**: `README.md:112-118`, `crates/cordial-shell/src/install.rs`

### Sober Import
* **Definition**: A compatibility feature allowing Cordial to import an existing official Roblox APK installation from the rival [Sober](https://sober.vinegarhq.org/) runtime directory rather than re-downloading from APKPure [README.md:113-118]().
* **Sources**: `README.md:113-118`, `crates/cordial-shell/src/install.rs`

### PendingJoin, Instance & SessionDir
* **Definition**: Core tracking structures for managing game launch orchestration [crates/cordial-shell/src/window.rs:40-55]().
* **Implementation & Data Flow**:
  - `PendingJoin`: Encapsulates deep-link URLs (`roblox://` or `roblox-player://`) clicked in browsers, carrying ticket metadata to active game instances [crates/cordial-runtime/src/bin/load.rs:88-93](), [crates/cordial-shell/src/window.rs:51-52]().
  - `Instance`: Represents a running client process bound to an isolated profile.
  - `SessionDir`: The per-instance storage directory locked under [ADR-012] to prevent concurrent writes to user data [crates/cordial-runtime/src/bin/load.rs:69-74]().
* **Sources**: `crates/cordial-runtime/src/bin/load.rs:69-93`, `crates/cordial-shell/src/window.rs:40-60`

### Census, Doctor & Mode::VpnRequired
* **Definition**: Diagnostic routines and state evaluators within the shell and updater modules [crates/cordial-shell/src/updater.rs]().
* **Implementation & Data Flow**: 
  - **Census**: Inventories installed profiles, plugins, and build versions.
  - **Doctor (`--doctor`)**: Probes Vulkan capabilities, VR runtimes, and X11 server notices [README.md:150-155]().
  - `Mode::VpnRequired`: Network state flag enforcing connectivity constraints or proxy tunnels.
* **Sources**: `crates/cordial-shell/src/updater.rs`, `README.md:150-155`

---

## 7. Plugins, Security & Architecture Decision Records

### Capability Broker & Bwrap (Bubblewrap)
* **Definition**: The security sandbox architecture governing Deno/TypeScript plugins [README.md:115-120]().
* **Implementation & Data Flow**:
  - **Bwrap (`bwrap`)**: Executes plugins inside unprivileged bubblewrap sub-sandboxes to isolate filesystem and network access [README.md:115-120]().
  - **Capability Broker**: Manages the user consent UI, permission manifests, grants, and denials for capabilities such as `assets.override` and `presence.set` [crates/cordial-shell/src/settings.rs:34-123]().
* **Sources**: `crates/cordial-shell/src/settings.rs:34-123`, `README.md:115-122`

### ADR (Architecture Decision Record)
* **Definition**: Formal documentation documents stored in `docs/adr/` that record significant architectural, design, and policy decisions made throughout Cordial's development (e.g., [ADR-002] core/shell handoff, [ADR-011] Wayland integration, [ADR-036] unsafe boundaries) [README.md:95-100](), [crates/cordial-shell/src/host_window.rs:4-15]().
* **Sources**: `README.md:95-100`, `crates/cordial-shell/src/host_shell.rs:1-15`, `docs/adr/`
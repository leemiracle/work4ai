<!-- source: DeepWiki mcp.deepwiki.com · repo luohoa97/cordial · page 1 Overview · fetched 2026-11-16 -->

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


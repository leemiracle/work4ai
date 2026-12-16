<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/craft-launcher · page 6 Packaging, Release & CI · fetched 2026-11-16 -->

# Packaging, Release & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/freebsd.yml](.github/workflows/freebsd.yml)
- [.github/workflows/packaging-lint.yml](.github/workflows/packaging-lint.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/windows-arm64.yml](.github/workflows/windows-arm64.yml)
- [Cargo.toml](Cargo.toml)
- [crates/core/src/platform.rs](crates/core/src/platform.rs)
- [packaging/linux/package.sh](packaging/linux/package.sh)

</details>



## Purpose and Scope
This page provides an overview of the distribution pipelines, packaging scripts, continuous integration (CI) and release workflows, and brand assets for the `craft-launcher` codebase. The project manages cross-platform packaging for Linux, macOS, Windows, and FreeBSD, alongside web builds and asset generation.

Because this is a PARENT page, deep technical dives into individual build scripts or workflow definitions are delegated to its child pages:
- **Platform Packaging Scripts** ([#6.1]()): Details Linux packaging (`tar`, `deb`, `rpm`, `AppImage`, `flatpak` via `nfpm` and `appimagetool`), macOS DMG signing, notarization, and verification, Windows WiX MSI installers, FreeBSD builds, web bundles, and icon generation.
- **CI & Release Workflows** ([#6.2]()): Details GitHub Actions workflows (`ci.yml`, `release.yml`, `windows-arm64`, `freebsd`, `packaging-lint`), and custom `xtask` commands (`ci`, `version`, `ico`).
- **Assets, Branding & Attribution** ([#6.3]()): Details `assets/` app icons, social marks, fonts, licenses, documentation branding, screenshots, and attribution (`NOTICE`/`ATTRIBUTION`).

---

## Workspace Packaging Layout
The root `Cargo.toml` file configures the workspace members, which include the `xtask` workspace member for automation tasks [Cargo.toml:1-3](). Packaging scripts and metadata files are organized primarily under the `packaging/` directory.

```mermaid
graph TD
    Root["root Cargo.toml"] --> Xtask["xtask crate"]
    Root --> Core["crates/core"]
    Root --> Native["crates/native"]
    Root --> Ui["crates/ui-egui"]
    Root --> Apps["apps/"]
    Xtask --> Packaging["packaging/"]
    Packaging --> Linux["linux/ (nfpm.yaml, AppRun, package.sh)"]
    Packaging --> Windows["windows/ (WiX MSI)"]
    Packaging --> FreeBsd["freebsd/"]
    Packaging --> Macos["macos/"]

    subgraph "Code Entity Space"
        Core
        Native
        Ui
        Xtask
    end
    subgraph "Distribution Space"
        Packaging
        Linux
        Windows
        FreeBsd
        Macos
    end
```
*Diagram 1: Workspace architecture bridging Rust crates in `crates/` to distribution pipelines in `packaging/`.*

Sources: [Cargo.toml:1-3]()

---

## Distribution Pipelines & Automation Architecture
The release process is triggered via GitHub Actions (`release.yml`) or workflow dispatch [.github/workflows/release.yml:1-12](). It delegates heavy lifting to shared workflows from `storytold/craft-common-actions` [.github/workflows/release.yml:23-23]() while utilizing local scripts located in `packaging/`.

```mermaid
sequenceDiagram
    participant GH as "GitHub Actions (release.yml)"
    participant X as "cargo xtask"
    participant Script as "packaging/<os>/package.sh"
    participant Artifacts as "Dist Directory"

    GH->>X: "Trigger release / build tasks"
    X->>Script: "Invoke OS-specific packagers"
    Script->>Script: "Build release binaries via cargo"
    Script->>Script: "Generate installers (AppImage, MSI, DMG, etc.)"
    Script->>Artifacts: "Publish compiled bundles (.tar.gz, .deb, .rpm, .msi)"
```
*Diagram 2: Control flow from GitHub Actions dispatch down to platform packaging scripts.*

Sources: [.github/workflows/release.yml:1-42](), [packaging/linux/package.sh:1-64]()

---

## Platform Packaging & Supported Formats
The core platform package types and asset name parsing are defined in `crates/core/src/platform.rs`. The launcher supports multiple operating systems and architectures via `Os`, `Arch`, and `PackageKind` enums [crates/core/src/platform.rs:13-66]().

- **Linux**: Supports `AppImage`, `Debian (.deb)`, `RPM (.rpm)`, and `Tarball (.tar.gz)` formats via `packaging/linux/package.sh` [packaging/linux/package.sh:1-10](). Integrates with `nfpm` and `appimagetool` [packaging/linux/package.sh:11-12]().
- **Windows**: Supports MSI installers and portable ZIP bundles.
- **macOS**: Supports DMG packages with code signing and notarization.
- **FreeBSD**: Supports tarball (`.tar.gz`) FHS-style distributions.

For details on individual package generation routines, see [Platform Packaging Scripts](#6.1).

Sources: [crates/core/src/platform.rs:13-175](), [packaging/linux/package.sh:1-165]()

---

## CI & Release Workflows
Continuous integration is split across several GitHub Actions files:
- `ci.yml`: Standard workspace checks, tests, and formatting.
- `release.yml`: Automated cross-platform building and publishing [.github/workflows/release.yml:1-42]().
- `packaging-lint.yml`: Quick static validation for shell scripts, GitHub Actions syntax, and Linux desktop/AppStream metadata [.github/workflows/packaging-lint.yml:1-11]().
- `windows-arm64.yml` & `freebsd.yml`: Periodic validation jobs ensuring platform support does not regress [.github/workflows/windows-arm64.yml:1-17](), [.github/workflows/freebsd.yml:1-18]().

For details on CI pipeline configurations and `xtask` commands, see [CI & Release Workflows](#6.2).

Sources: [.github/workflows/release.yml:1-42](), [.github/workflows/packaging-lint.yml:1-23](), [.github/workflows/windows-arm64.yml:1-34](), [.github/workflows/freebsd.yml:1-29]()

---

## Assets, Branding & Attribution
Branding guidelines, screenshots, and visual identities reside under `assets/` and `docs/brand`. This includes app icons (`assets/app-icon/`), font licenses, and attribution texts (`NOTICE`/`ATTRIBUTION`).

For details on design tokens, icons, and legal notices, see [Assets, Branding & Attribution](#6.3).

Sources: [.github/workflows/packaging-lint.yml:8-10]()

---


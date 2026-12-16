<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/figcraft · page 8 Platform, Packaging & CI · fetched 2026-11-16 -->

# Platform, Packaging & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [apps/figcraft-web/index.html](apps/figcraft-web/index.html)
- [crates/format/Cargo.toml](crates/format/Cargo.toml)
- [docs/releasing.md](docs/releasing.md)
- [packaging/server/Caddyfile](packaging/server/Caddyfile)
- [packaging/server/figcraft-backup.service](packaging/server/figcraft-backup.service)
- [packaging/server/nginx.conf](packaging/server/nginx.conf)
- [packaging/server/package.sh](packaging/server/package.sh)

</details>



## Purpose and Scope
This page provides a high-level overview of FigCraft's platform targets, release packaging pipelines, version management via `xtask`, and continuous integration workflows. FigCraft compiles across desktop operating systems (macOS, Windows, Linux, FreeBSD) as well as the browser via WebAssembly, alongside a standalone backend collaboration server (`figcraft-server`). 

For deep technical dives into specific sub-topics, refer to the child pages:
- Desktop & Web App Targets: See [Desktop & Web App Targets](#8.1).
- Packaging & Release Automation: See [Packaging & Release Automation](#8.2).
- Testing Strategy: See [Testing Strategy](#8.3).

Sources: `[docs/releasing.md:1-12]()`, `[Cargo.toml:1-6]()`

---

## 8.1 Desktop & Web App Targets
FigCraft maintains native desktop binaries alongside a browser-targeted WebAssembly client (`apps/figcraft-web`). The native desktop application shell handles local window management, GPU-accelerated rendering, system recovery, and native menu bars. The web application leverages a Trunk-based bootstrap (`apps/figcraft-web/index.html`) using the specialized `web-release` cargo profile configured for size optimization and `panic = "abort"`.

For detailed information on app services, WebAssembly bootstrap integration, and hardware/platform parity considerations, see [Desktop & Web App Targets](#8.1).

```mermaid
graph TD
    sub5["Browser Target"]
    sub6["Native Desktop Target"]
    
    sub5 -->|"apps/figcraft-web/index.html"| A[figcraft_web]
    sub6 -->|"apps/figcraft"| B[figcraft]
    
    A -->|"Trunk & wasm32-unknown-unknown"| C[WasmRuntime]
    B -->|"eframe & winit"| D[NativeShell]
    
    C --> E[CanvasRenderer]
    D --> E
```
*Figure 1: Application Targets and Rendering Bootstrap.*

Sources: `[apps/figcraft-web/index.html:1-23]`, `[Cargo.toml:111-118]()`

---

## 8.2 Packaging & Release Automation
Release automation is driven by GitHub Actions workflows (`.github/workflows/release.yml`) triggered upon pushing to the `release` branch or via manual dispatch. Versioning is centrally managed via `Cargo.toml` and queried or updated programmatically using `cargo run -p xtask -- version`. Packaging scripts under `packaging/` assemble OS-specific artifacts—such as DMG installers for macOS, MSI/portable zips for Windows, AppImages/deb/rpm/flatpak for Linux, and tarballs for FreeBSD. 

The standalone collaboration server (`figcraft-server`) is packaged separately via headless scripts (`packaging/server/package.sh`), including deployment assets like systemd units, Caddyfile, and nginx configurations.

For a comprehensive walkthrough of packaging scripts, macOS signing and notarization steps, server installation, and release workflows, see [Packaging & Release Automation](#8.2).

```mermaid
graph TD
    CI[GitHubWorkflowRelease] -->|"version job"| V[version_resolver]
    CI -->|"macos job"| M[package_macos_script]
    CI -->|"windows job"| W[package_windows_script]
    CI -->|"server job"| S[package_server_script]
    
    M -->|"packaging/macos/package.sh"| DMG[FigCraft.app.dmg]
    W -->|"packaging/windows/package.ps1"| MSI[figcraft.msi]
    S -->|"packaging/server/package.sh"| TAR[figcraft-server.tar.gz]
```
*Figure 2: Release Automation Pipeline and Artifact Generation.*

Sources: `[docs/releasing.md:28-82]`, `[.github/workflows/release.yml:43-142]`, `[packaging/server/package.sh:1-49]()`

---

## 8.3 Testing Strategy
To maintain functional parity with Figma and ensure rigorous reliability, FigCraft relies on multi-layered test suites spanning its workspace crates. These include behavior-driven unit tests, parity sweeps comparing engine output against expected vectors, fuzz-style command sequences, and interop tests verifying correct import and export of `.fig`, `.figcraft`, and REST JSON formats.

For detailed documentation on behavior test suites, parity verification pipelines, snapshot comparisons, and fuzz testing rules, see [Testing Strategy](#8.3).

```mermaid
graph TD
    TestRunner[TestRunner] -->|"Unit Tests"| C1[crates/engine]
    TestRunner -->|"Parity Sweeps"| C2[crates/doc]
    TestRunner -->|"Format Interop"| C3[crates/format]
    TestRunner -->|"Fuzz Command Sweeps"| C4[crates/pathops]
```
*Figure 3: Multi-Crate Testing Strategy Architecture.*

Sources: `[Cargo.toml:1-35]`, `[crates/format/Cargo.toml:1-20]()`

---


<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/vectorcraft · page 8 Build, Testing and Release · fetched 2026-11-16 -->

# Build, Testing and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/development.md](docs/development.md)
- [docs/releasing.md](docs/releasing.md)
- [xtask/src/brands.rs](xtask/src/brands.rs)

</details>



This section provides an overview of the quality gates, continuous integration (CI) pipelines, automation tasks, and cross-platform packaging for VectorCraft. VectorCraft relies on rigorous automated verification, strict no-panic safety checks [AGENTS.md:29-36](), a dedicated task runner [xtask/src/brands.rs:1-65](), and automated packaging for desktop and web targets [docs/releasing.md:3-52]().

As a parent page, this document outlines the high-level architecture of the build and release subsystems. For deep technical details, refer to the following child pages:
- [Testing Strategy](#8.1) — Covers inline `tests_*.rs` modules, integration tests, property tests, testkit fixtures, raster comparison, fuzz testing, and command sweeps.
- [xtask Automation](#8.2) — Covers workspace task automation subcommands (`layers`, `brands`, `assets`, `bundle`, `version`, `ci`).
- [CI Workflows and Packaging](#8.3) — Covers GitHub Actions workflows (`release.yml`, freebsd, windows-arm64, packaging-lint) and packaging scripts under `packaging/` for macOS, Windows MSI, Linux, FreeBSD, and WebAssembly.

---

## 8.1. Testing Strategy

VectorCraft enforces robust test coverage and automated validation across all crates, ensuring correctness for geometry, document mutations, rendering pipelines, and data serialization. The test architecture spans unit tests, integration suites, property-based testing, fuzz harnesses, and deterministic raster comparisons.

For comprehensive details on inline modules, test oracles, and fuzzing harnesses, see [Testing Strategy](#8.1).

Sources:
- `AGENTS.md:29-36`

---

## 8.2. xtask Automation

Workspace automation is driven through `cargo xtask`, a custom task runner implemented in `xtask/` that manages layering rules, brand compliance checks, asset attribution, version management, and full CI validation [AGENTS.md:24-42](). 

### Architecture to Code Mapping: xtask Subcommands

```mermaid
graph TD
  User["Developer / CI"] -->|Run Command| CargoXtask["cargo xtask entrypoint"]
  CargoXtask -->|Layers Check| LayersMod["xtask::layers"]
  CargoXtask -->|Brand Lint| BrandsMod["xtask::brands"]
  CargoXtask -->|Asset Validation| AssetsMod["xtask::assets"]
  CargoXtask -->|Version Management| VersionMod["xtask::version"]
  CargoXtask -->|CI Pipeline Orchestration| CIMod["xtask::ci"]

  classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
  class CargoXtask,LayersMod,BrandsMod,AssetsMod,VersionMod,CIMod default;
```

For detailed specifications on individual xtask subcommands and enforcement logic, see [xtask Automation](#8.2).

Sources:
- `AGENTS.md:24-42`
- `xtask/src/brands.rs:1-65`

---

## 8.3. CI Workflows and Packaging

Releases and automated checks are driven by GitHub Actions workflows alongside platform-specific packaging scripts in `packaging/` [docs/releasing.md:3-52](). Every push to the `release` branch compiles native binaries across macOS, Windows, Linux, and FreeBSD, along with a WebAssembly build for browser deployment [docs/releasing.md:3-52]().

### Release and Packaging Pipeline Architecture

```mermaid
graph TD
  GitHubRelease["Release Branch Push"] --> ReleaseWorkflow[".github/workflows/release.yml"]
  
  ReleaseWorkflow --> MacOSBuild["packaging/macos/package.sh"]
  ReleaseWorkflow --> WinBuild["packaging/windows/package.ps1"]
  ReleaseWorkflow --> LinuxBuild["packaging/linux/package.sh"]
  ReleaseWorkflow --> WebBuild["apps/vectorcraft-web (Trunk)"]

  MacOSBuild --> DMG["vectorcraft-<v>-macos-universal.dmg"]
  WinBuild --> MSI["vectorcraft-<v>-windows-x64.msi"]
  LinuxBuild --> AppImage["vectorcraft-<v>-linux-x86_64.AppImage"]
  WebBuild --> WebZip["vectorcraft-web-<v>.zip"]

  classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
  class GitHubRelease,ReleaseWorkflow,MacOSBuild,WinBuild,LinuxBuild,WebBuild,DMG,MSI,AppImage,WebZip default;
```

For full details on workflow triggers, signing procedures, notarization, and platform installers, see [CI Workflows and Packaging](#8.3).

Sources:
- `docs/releasing.md:3-52`
- `docs/development.md:1-26`

---


<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/wordcraft · page 8 Build Tooling, Packaging and Release · fetched 2026-11-16 -->

# Build Tooling, Packaging and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/freebsd.yml](.github/workflows/freebsd.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [SECURITY.md](SECURITY.md)
- [apps/wordcraft-cli/src/main.rs](apps/wordcraft-cli/src/main.rs)
- [crates/engine/src/cmd/packs.rs](crates/engine/src/cmd/packs.rs)
- [crates/engine/src/packs.rs](crates/engine/src/packs.rs)
- [crates/engine/src/packs/store.rs](crates/engine/src/packs/store.rs)
- [crates/fonts/build.rs](crates/fonts/build.rs)
- [crates/ui-egui/examples/ui_shot.rs](crates/ui-egui/examples/ui_shot.rs)
- [crates/ui-egui/src/language_packs.rs](crates/ui-egui/src/language_packs.rs)
- [crates/ui-egui/src/options.rs](crates/ui-egui/src/options.rs)
- [docs/localization-parity.md](docs/localization-parity.md)
- [docs/mcp.md](docs/mcp.md)
- [docs/spelling-dictionaries.md](docs/spelling-dictionaries.md)
- [xtask/src/main.rs](xtask/src/main.rs)

</details>



This page provides an overview of the build machinery, developer task automation (`cargo xtask`), Continuous Integration (CI) workflows, platform-specific packaging pipelines, and runtime diagnostic configurations for WordCraft.

WordCraft manages its multi-crate workspace through custom pure-Rust xtask subcommands [xtask/src/main.rs:1-58](), automated GitHub Actions release orchestration [.github/workflows/release.yml:1-37](), and comprehensive cross-platform bundling scripts.

---

## 8.1 xtask Developer Tasks

The workspace utilizes a pure-Rust task runner via `cargo xtask` to enforce code quality, manage dependencies, verify layer constraints, and handle version bumping [xtask/src/main.rs:1-30](). The `xtask` crate depends only on `std` and `serde_json`, invoking external commands like `cargo` and `git` when required [xtask/src/main.rs:1-4]().

Key subcommands include:
- `cargo xtask ci`: Runs formatting checks (`cargo fmt`), strict clippy lints (`cargo clippy -DWarnings`), the full test suite, and asset/layer validations [xtask/src/main.rs:30-32]().
- `cargo xtask layers`: Verifies crate dependency layering rules against workspace metadata [xtask/src/main.rs:22,101-132]().
- `cargo xtask parity`: Recomputes feature-parity documentation in `docs/parity-checklist.md` [xtask/src/main.rs:36,57]().
- `cargo xtask ico`: Packs square PNG icons into Windows `.ico` files [xtask/src/main.rs:40,58]().
- `cargo xtask i18n-report`: Performs an interface audit, reporting missing translations per language [xtask/src/main.rs:26-27,53]().
- `cargo xtask language`: Manages embedded language data based on `CRAFT_PROOF_EMBED` [xtask/src/main.rs:28-29,54]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI["xtask CLI Dispatch"]
        CI["CI Validation Pipeline"]
        Layers["Layer Boundary Enforcement"]
        Ico["Icon Packer"]
        I18nReport["I18n Report"]
        LanguageData["Language Data Embedding"]
    end

    subgraph "CodeEntitySpace"
        Main["xtask/src/main.rs:main()"]
        CmdCi["xtask/src/main.rs:cmd_ci()"]
        CmdLayers["xtask/src/main.rs:cmd_layers()"]
        IcoRun["xtask/src/ico.rs:run()"]
        CmdI18nReport["xtask/src/main.rs:cmd_i18n_report()"]
        CmdLanguage["xtask/src/main.rs:cmd_language()"]
    end

    CLI --> Main
    CI --> CmdCi
    Layers --> CmdLayers
    Ico --> IcoRun
    I18nReport --> CmdI18nReport
    LanguageData --> CmdLanguage
```
*Figure 8.1: Mapping xtask user-facing tasks to code execution paths.*

For details on all subcommands, see [xtask Developer Tasks](#8.1).

Sources: `xtask/src/main.rs`, `xtask/src/parity.rs`, `xtask/src/ico.rs`

---

## 8.2 CI Workflows

Continuous integration and automated delivery are driven by GitHub Actions. The primary release workflow triggers on pushes to the `release` branch or via manual `workflow_dispatch` inputs [.github/workflows/release.yml:4-11](). It delegates building, signing, and notarization to specialized runners using secrets configured in the repository [.github/workflows/release.yml:34-48]().

The release pipeline uses a reusable workflow from `storytold/craft-common-actions/.github/workflows/release.yml@main` [.github/workflows/release.yml:26-27](). This workflow handles platform-specific builds for macOS, Windows, Linux, and WebAssembly targets. Other CI workflows include `ci.yml` for general checks, `freebsd.yml` for FreeBSD builds and tests [.github/workflows/freebsd.yml:1-31](), and `windows-arm64.yml` for Windows ARM64 specific builds.

```mermaid
graph TD
    subgraph "GitHub Actions"
        ReleaseWorkflow[".github/workflows/release.yml"]
        CIWorkflow[".github/workflows/ci.yml"]
        FreeBSDWorkflow[".github/workflows/freebsd.yml"]
        WinARM64Workflow["windows-arm64.yml"]
    end

    subgraph "Reusable Workflows"
        CommonRelease["storytold/craft-common-actions/.github/workflows/release.yml"]
        CommonFreeBSD["storytold/craft-common-actions/.github/workflows/freebsd.yml"]
    end

    ReleaseWorkflow --> CommonRelease
    FreeBSDWorkflow --> CommonFreeBSD
    CIWorkflow
    WinARM64Workflow
```
*Figure 8.2: Overview of GitHub Actions CI workflows.*

For details, see [CI Workflows](#8.2).

Sources: `.github/workflows/release.yml`, `.github/workflows/ci.yml`, `.github/workflows/freebsd.yml`

---

## 8.3 Platform Packaging

WordCraft packages native desktop installers, bundles, and static web distributions. The release workflow orchestrates these packaging steps.

- **macOS:** Produces a universal `WordCraft.app` bundle wrapped in a `.dmg` image, signed with Developer ID certificates, and notarized through Apple services [.github/workflows/release.yml:34-39]().
- **Windows:** Compiles MSI installers via WiX and signs executables using Azure Trusted Signing [.github/workflows/release.yml:40-48]().
- **Linux:** Generates `.AppImage`, `.flatpak` bundles, `.deb`, `.rpm`, and tarballs.
- **Web:** Compiles a static distribution containing HTML, WebAssembly modules, and glue assets.

For details, see [Platform Packaging](#8.3).

Sources: `.github/workflows/release.yml`

---

## 8.4 Assets, Licensing and Attribution

The `assets/` directory holds core application icons, default embedded fonts, and localization assets required at compile-time and runtime. Compliance with open-source licenses is strictly maintained via `ATTRIBUTION.md`, which records attributions for every external font, image, or dataset included in the binary distributions. The `cargo xtask assets` subcommand parses these files to guarantee that all embedded resources are properly accounted for [xtask/src/main.rs:20,48]().

Language packs, which include spelling dictionaries and hyphenation patterns, are managed by the `wordcraft-engine::packs` module [crates/engine/src/packs.rs:1-14](). These packs are downloaded and verified by the font store (`craft-font-store`) and stored in `language-packs/` [crates/engine/src/packs.rs:3-4](). The `proof.packs`, `proof.installPack`, and `proof.removePack` commands allow agents and scripts to manage these packs [crates/engine/src/cmd/packs.rs:11-24](). The `PACK_INDEX` constant in `crates/engine/src/packs/store.rs` defines the trusted index for language packs [crates/engine/src/packs/store.rs:16-19]().

For details, see [Assets, Licensing and Attribution](#8.4).

Sources: `xtask/src/main.rs`, `crates/engine/src/packs.rs`, `crates/engine/src/cmd/packs.rs`, `crates/engine/src/packs/store.rs`, `docs/spelling-dictionaries.md`, `docs/localization-parity.md`

---

## 8.5 Diagnostics: Logging and Graphics Backends

Runtime diagnostics are managed through robust logging infrastructure (`AppLogger`), rotating log handlers, and a redacting panic hook designed to strip sensitive document content from crash reports. Additionally, graphics acceleration supports dynamic backend selection targeting `wgpu`, allowing developers and end-users to override rendering primitives via the `WGPU_BACKEND` environment variable.

For details, see [Diagnostics: Logging and Graphics Backends](#8.5).

Sources: *None*

---


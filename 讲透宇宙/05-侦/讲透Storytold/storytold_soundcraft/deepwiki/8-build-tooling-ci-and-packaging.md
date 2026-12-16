<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/soundcraft · page 8 Build Tooling, CI and Packaging · fetched 2026-11-16 -->

# Build Tooling, CI and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [xtask/src/main.rs](xtask/src/main.rs)

</details>



The `soundcraft` repository relies on a robust build automation and release infrastructure centered around a custom workspace task runner (`cargo xtask`), automated continuous integration pipelines, and cross-platform packaging scripts. This page provides a high-level overview of how code quality gates, dependency layering rules, asset attributions, and distribution binaries are managed.

For detailed information, refer to the child pages:
- [cargo xtask Gates](#8.1)
- [CI Workflows and Releases](#8.2)
- [Packaging and Assets](#8.3)

---

## 8.1 cargo xtask Gates

All repository-level checks are orchestrated via `cargo xtask` [xtask/src/main.rs:1-180] which acts as a unified runner for formatting, linting, dependency boundary validation, asset tracking, WebAssembly compilation checks, and version management. The primary entry point `ci()` executes a strict sequence of validation steps to ensure repository health before any changes merge [xtask/src/main.rs:147-169].

```mermaid
graph TD
    sub5["Xtask Runner Entry"] --> sub6["fn main() xtask/src/main.rs:171-180"]
    sub6 --> sub7["fn ci() xtask/src/main.rs:147-169"]
    
    sub7 --> sub8["fn cargo fmt -- --check"]
    sub7 --> sub9["fn cargo clippy --workspace"]
    sub7 --> sub10["fn cargo test --workspace"]
    sub7 --> sub11["fn assets() xtask/src/main.rs:86-113"]
    sub7 --> sub12["fn layers() xtask/src/main.rs:41-81"]
    sub7 --> sub13["fn wasm() xtask/src/main.rs:134-145"]
```
*Figure 1: Xtask validation pipeline executing the `ci` subcommand.*

Sources: [xtask/src/main.rs:1-180], [ROADMAP.md:105-112]

---

## 8.2 CI Workflows and Releases

Continuous integration workflows validate the codebase across multiple operating systems and architectures. The CI pipelines invoke `cargo xtask ci` to enforce strict formatting, linting, tests, asset verification, layer boundaries, and WebAssembly compatibility [xtask/src/main.rs:147-169]. Release orchestration handles packaging binaries, generating checksums, and building deployment artifacts for desktop and web targets.

For details, see [CI Workflows and Releases](#8.2).

Sources: [ROADMAP.md:105-112], [xtask/src/main.rs:147-169]

---

## 8.3 Packaging and Assets

Packaging rules ensure that all binary distributions include the required icons, fonts, media files, and mandatory attribution disclosures. The `assets()` check scans git-tracked files against `ATTRIBUTION.md` to prevent uncredited binary assets from entering the distribution bundles [xtask/src/main.rs:86-113]. 

```mermaid
graph TD
    sub14["Git Tracked Files"] --> sub15["fn assets() xtask/src/main.rs:86-113"]
    sub15 --> sub16["Check Asset Extension ASSET_EXT xtask/src/main.rs:83-84"]
    sub16 --> sub17["Verify ATTRIBUTION.md Rows xtask/src/main.rs:101-102"]
    sub17 --> sub18{{"Asset Covered?"}}
    sub18 -- Yes --> sub19["Pass Validation"]
    sub18 -- No --> sub20["Error: Missing Attribution Row xtask/src/main.rs:111-112"]

    sub21["Crate Layering Registry LAYERS xtask/src/main.rs:20-35"] --> sub22["fn layers() xtask/src/main.rs:41-81"]
    sub22 --> sub23{{"Upward Dependency?"}}
    sub23 -- Yes --> sub24["Error: Layer Violation xtask/src/main.rs:70-70"]
    sub23 -- No --> sub25["Layering OK xtask/src/main.rs:75-76"]
```
*Figure 2: Asset attribution verification and crate layering checks.*

For details, see [Packaging and Assets](#8.3).

Sources: [xtask/src/main.rs:20-84], [xtask/src/main.rs:86-113]

---


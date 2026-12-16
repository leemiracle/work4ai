<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/pdfcraft · page 7 Build, Test, Packaging & Release · fetched 2026-11-16 -->

# Build, Test, Packaging & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [crates/automation/Cargo.toml](crates/automation/Cargo.toml)
- [deny.toml](deny.toml)

</details>



This section provides a high-level overview of the developer tooling, continuous integration pipelines, multi-platform packaging, and testing strategies that govern the PdfCraft codebase. PdfCraft relies heavily on `cargo xtask` orchestration, strict dependency linting via `cargo-deny`, GitHub Actions workflows, and multi-layered testing regimes.

---

## 7.1 xtask Developer Tooling

The developer workflow in PdfCraft is unified under a custom `xtask` binary crate. Instead of relying on sprawling shell scripts, all meta-tasks—such as running CI gates, fuzzing targets, validating workspace layering, managing feature parity manifests, and generating demo assets—are executed via `cargo xtask` subcommands [/.github/workflows/ci.yml:73-77]().

For details on individual task implementations, argument schemas, and asset generation pipelines, see [xtask Developer Tooling](#7.1).

**Sources:**
- `/.github/workflows/ci.yml`: 73-77

---

## 7.2 CI Pipelines & Lint Gates

Continuous integration is driven by GitHub Actions workflows located in `[/.github/workflows/ci.yml]().` The CI pipeline enforces rigorous code quality gates across Linux, macOS, and Windows. This includes formatting checks (`cargo fmt`), strict linting (`cargo clippy`), architectural layering validation (`cargo xtask layers`), asset consistency checks (`cargo xtask assets`), and dependency license audits via `[deny.toml]()`.

```mermaid
workflow "CIPipeline" {
    title "CI Pipeline and Lint Gates Architecture"
    direction TD
    githubActions [.github/workflows/ci.yml] -->|Triggers| matrixJob [test (ubuntu/macos/windows)]
    matrixJob -->|Runs| cargoFmt [cargo_fmt]
    matrixJob -->|Runs| cargoClippy [cargo_clippy]
    matrixJob -->|Runs| cargoTest [cargo_test]
    matrixJob -->|Runs| xtaskLayers [cargo_xtask_layers]
    githubActions -->|Audits Dependencies| cargoDeny [deny.toml]
}
```

For details on workflow triggers, `clippy.toml` / `deny.toml` policies, and packaging lint rules, see [CI Pipelines & Lint Gates](#7.2).

**Sources:**
- `/.github/workflows/ci.yml`: 1-127
- `[deny.toml]`: 1-51

---

## 7.3 Packaging & Releases

PdfCraft builds native desktop packages, web targets, and headless binaries across diverse platforms. Distribution channels include Windows MSI/WiX installers and ARM64 packages, macOS application bundles, Linux `nfpm` and Flatpak packages, FreeBSD targets, and a WebAssembly (`wasm32-unknown-unknown`) web package [/.github/workflows/ci.yml:83-96](). 

The release workflow automates version stamping, cryptographic signing integration, and binary artifact publishing alongside comprehensive documentation builds.

For details on distribution formats, build scripts, and release choreography, see [Packaging & Releases](#7.3).

**Sources:**
- `/.github/workflows/ci.yml`: 83-96

---

## 7.4 Testing Strategy

Testing in PdfCraft spans multiple execution contexts to ensure high resilience and correctness:
- **Unit Tests:** Embedded within individual core and feature crates.
- **UI Tests:** Driven by `ui-egui` `kittest` suites for component and rendering verification.
- **Automation Integration Tests:** Headless control channel checks via `pdfcraft-automation` [crates/automation/Cargo.toml:1-26]().
- **Fuzzing & Corpus Tests:** Scheduled fuzz targets fed by the `pdf.js` corpus [/.github/workflows/ci.yml:106-126]().
- **Performance & Sign Tests:** Specialized test data suites for digital signature verification and rendering benchmarks.

```mermaid
flowchart TD
    sub1["TestingStrategies"] -->|UnitLevel| sub2["InCrateUnitTests"]
    sub1 -->|GUILevel| sub3["EguiKittestSuites"]
    sub1 -->|HeadlessLevel| sub4["AutomationIntegrationTests"]
    sub1 -->|StressLevel| sub5["FuzzCorporaAndMutation"]
    sub4 -->|VerifiesEngine| pdfcraftEngine["pdfcraft-engine"]
    sub5 -->|RunsViaCI| ciWorkflow[".github/workflows/ci.yml"]
```

For details on test harnesses, fuzz corpora configurations, and performance suites, see [Testing Strategy](#7.4).

**Sources:**
- `/.github/workflows/ci.yml`: 20-71, 106-126
- `/crates/automation/Cargo.toml`: 1-27

---


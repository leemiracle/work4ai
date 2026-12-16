<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/effectcraft · page 10 Quality, Packaging and Assets · fetched 2026-11-16 -->

# Quality, Packaging and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/effects/tests/sim_golden.rs](crates/effects/tests/sim_golden.rs)
- [docs/testing.md](docs/testing.md)
- [xtask/src/bench.rs](xtask/src/bench.rs)
- [xtask/tests/bench.rs](xtask/tests/bench.rs)

</details>



This page provides a high-level overview of EffectCraft's approach to ensuring software quality, packaging releases for various platforms, and managing bundled assets. It introduces the project's comprehensive testing strategy, continuous integration (CI) and release packaging processes, and asset management policies, including branding and licensing considerations.

EffectCraft aims to deliver a stable and reliable motion graphics/VFX compositor with consistent cross-platform behavior. This is achieved through rigorous testing and quality gates, streamlined CI workflows, and careful asset verification, all coordinated by the `xtask` tooling and guided by repository conventions.

---

## Testing Strategy

EffectCraft’s testing covers engine commands, rendering fidelity, UI correctness, and GPU parity:

- **Engine Commands**: Comprehensive unit and command tests ensure each command family works properly, covering undo/redo and menu registration. These live in `crates/engine/src/tests*.rs`.
- **Rendering Fidelity**: Pixel-perfect tests validate rendering features like blend modes, masks, mattes, and 3D effects in the `crates/render` crate. Fast paths are verified against reference implementations.
- **Effects Simulations**: For simulation effects (`crates/effects`), deterministic tests and golden-image tests pin exact pixel hashes across settings, resolutions, and bit depths to catch visual regressions. This includes the `sim_golden.rs` test locking CPU simulation outputs.
- **Export and Automation**: Tests ensure media export encodes/decodes correctly and that command-line and automation protocols behave as expected.
- **UI Testing**: The UI layer (`crates/ui-egui`) uses headless `egui_kittest` tests that exercise panel and dialog behaviors without a window.
- **GPU Parity**: GPU accelerated (`effectcraft-gpu`) kernels are tested for output equivalence with the CPU paths.
- **Never Crash Policy**: Every encountered crash triggers a corresponding regression test to prevent reoccurrence.

Benchmarks are supported via `cargo xtask bench`, which generates deterministic projects, renders frames, measures CPU and memory, and tracks performance over time to catch regressions early.

For full details, see [Testing Strategy](#10.1).

```mermaid
graph TD
    QA[EffectCraft Quality Assurance] --> Testing[Testing Strategy]
    Testing --> CmdTests[Engine Command Tests]
    Testing --> RenderTests[Rendering Fidelity Tests]
    Testing --> SimGolden[Simulation Golden-Image Tests]
    Testing --> UITests[UI Harness Tests (egui_kittest)]
    Testing --> GPUTests[GPU Parity Tests]
    Testing --> Automation[Automation & Export Tests]
    Testing --> Benchmarks[Performance Benchmarks (cargo xtask bench)]
    CrashPolicy[Never Crash Policy] --> CmdTests
    CrashPolicy --> RenderTests
    CrashPolicy --> UITests
    CrashPolicy --> GPUTests
    CrashPolicy --> Automation
```

Sources: [docs/testing.md:8-29](), [crates/effects/tests/sim_golden.rs:1-23](), [xtask/src/bench.rs:1-141]()

---

## CI and Release Packaging

EffectCraft’s Continuous Integration (CI) process acts as a gate to maintain code quality and project consistency before merging changes:

- The `cargo xtask ci` command runs the full gamut: formatting checks, strict linting (`clippy -D warnings`), all tests, layering correctness, asset verification, and WebAssembly target builds.
- This ensures all parts of the layered crate stack stay within dependency rules and quality standards.
- Release packaging is handled via the `xtask` utility, which facilitates version stamping and platform-specific bundle creation.
- Supported platforms include:
  - **Windows**: MSI installers and PowerShell scripts.
  - **Linux**: Packages via `nfpm`, Flatpak manifests, and AppImage management.
  - **macOS**: Standard bundle packaging.
  - **Web**: Packaging the WASM target with service workers and persistence.
- The automation of these steps within CI workflows ensures repeatable, consistent releases.

For comprehensive coverage, see [CI and Release Packaging](#10.2).

```mermaid
graph TD
    CI[EffectCraft CI/CD Pipeline] --> QualityGate["cargo xtask ci"]
    QualityGate --> Fmt["Formatting Checks"]
    Fmt --> Clippy["clippy -D warnings"]
    Clippy --> Tests["Run All Tests"]
    Tests --> LayerCheck["Layering Validation"]
    LayerCheck --> AssetCheck["Asset Attribution Checks"]
    AssetCheck --> WasmBuild["WebAssembly Target Build"]
    CI --> Packaging[Release Packaging]
    Packaging --> Versioning["xtask Version Stamping"]
    Packaging --> Win["Windows MSI & ps1"]
    Packaging --> Linux["Linux nfpm & Flatpak"]
    Packaging --> Mac["macOS Bundle"]
    Packaging --> Web["Web WASM Packaging"]
    Packaging --> AppImage["Linux AppImage Handling"]
```

Sources: [docs/testing.md:4-6](), [xtask/src/bench.rs:1-141]() (indicating xtask integration), [AGENTS.md:23-23]() (inferred from task descriptions)

---

## Assets, Branding and Licensing

Assets in EffectCraft are carefully managed to ensure legal compliance, attribution transparency, and brand consistency:

- All assets, including bundled fonts and application icons, reside within the `assets/` directory.
- A strict policy mandates all assets must be open-licensed or contributor-supplied with clear attribution.
- Every asset must have a corresponding `.attribution` sidecar file describing:
  - Asset file name
  - Title
  - Author or copyright holder
  - Source URL
  - License SPDX identifier and license file path
  - Date added and usage notes
- These are enumerated in `ATTRIBUTION.md` and verified by the `cargo xtask assets` checker, which fails CI if any asset attribution is missing.
- Adobe proprietary artwork or iconography is explicitly prohibited, enforcing a clean-room visual identity.
- Branding materials such as the ArtCraft trademarks, logos, and brand license are maintained separately under `docs/brand/`.
- Licensing is clearly delineated: the code is licensed under MIT/Apache-2.0, whereas branding assets have their own license (`LICENSE-brand.txt`), with a `NOTICE` file clarifying third-party component notices.

This system guarantees secure, transparent distribution of visual and textual assets across the codebase.

For a full explanation, see [Assets, Branding and Licensing](#10.3).

```mermaid
graph TD
    Assets[Asset Management and Licensing] --> SourceTypes[Asset Sourcing]
    SourceTypes --> OSS["Open-source / Public Domain / CC licenses"]
    SourceTypes --> Contributor["Contributor-created Assets"]
    SourceTypes --> NoAdobe["No Adobe artwork or icons"]
    Assets --> Attribution[Attribution System]
    Attribution --> SidecarFiles["X.attribution sidecar files"]
    SidecarFiles --> Fields["Fields: asset, title, author, source, license, license-file, added, notes"]
    Attribution --> AttrDoc["ATTRIBUTION.md"]
    Attribution --> CIIntegration["Verified by cargo xtask assets in CI"]
    Assets --> Branding[Branding and Legal]
    Branding --> BrandDir["docs/brand/ (ArtCraft trademarks, logos)"]
    Branding --> BrandLicense["LICENSE-brand.txt"]
    Branding --> LicenseFiles["License files (MIT/Apache-2.0)"]
    Branding --> Notice["NOTICE file"]
```

Sources: [AGENTS.md:39-84](), [docs/testing.md:8-29]() (for asset verification context)

---

This page serves as the parent to more specialized topics:

- For deep details on testing suites, fidelity, UI harness tests, and benchmarks: see [Testing Strategy](#10.1).
- For exact CI workflows, xtask usage, and platform packaging instructions: see [CI and Release Packaging](#10.2).
- For comprehensive notes on assets, attribution metadata, branding policies, and licensing terms: see [Assets, Branding and Licensing](#10.3).

---


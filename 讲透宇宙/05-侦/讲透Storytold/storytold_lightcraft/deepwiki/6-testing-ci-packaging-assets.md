<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/lightcraft · page 6 Testing, CI, Packaging & Assets · fetched 2026-11-16 -->

# Testing, CI, Packaging & Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/windows-arm64.yml](.github/workflows/windows-arm64.yml)
- [crates/raw/Cargo.toml](crates/raw/Cargo.toml)
- [crates/raw/src/color.rs](crates/raw/src/color.rs)
- [crates/raw/src/tiffraw.rs](crates/raw/src/tiffraw.rs)
- [packaging/web/package.sh](packaging/web/package.sh)
- [packaging/windows/package.ps1](packaging/windows/package.ps1)
- [xtask/src/bench.rs](xtask/src/bench.rs)
- [xtask/src/main.rs](xtask/src/main.rs)
- [xtask/src/parity.rs](xtask/src/parity.rs)

</details>



This page provides a high-level overview of the quality assurance, continuous integration, and distribution mechanisms within the LightCraft project. It covers the various testing methodologies, the automated CI/CD pipelines, and the packaging strategies for different platforms, as well as the management of project assets and licensing. Detailed information for each of these areas can be found in their respective child pages.

## Test Suites & Benchmarks

LightCraft employs a comprehensive testing strategy to ensure the reliability and performance of its codebase. This includes unit and integration tests for the engine, catalog, and UI components, as well as property-based testing (`proptest`) for robust data handling. Corpus tests are used to validate raw image decoding against a diverse set of real-world files, and snapshot scripts help maintain consistency in UI and output. Performance is monitored through dedicated benchmarks, which measure rendering times, grid operations, JPEG encoding, persistence, and blur effects.

For details, see [Test Suites & Benchmarks](#6.1).

Sources:
- [crates/raw/Cargo.toml:26]()
- [xtask/src/bench.rs:1-8]()
- [xtask/src/main.rs:23-26]()

## CI Workflows & Packaging

The project leverages GitHub Actions for continuous integration and delivery, automating builds, tests, and packaging across various platforms. Dedicated workflows handle releases, Windows ARM64 builds, and FreeBSD compatibility. Packaging scripts are in place for generating installers for Windows (using MSI/WiX), macOS, and Linux (including Flatpak). A packaging lint workflow ensures consistency and correctness of packaging configurations.

For details, see [CI Workflows & Packaging](#6.2).

### Release Workflow
The `release.yml` GitHub Actions workflow is triggered on pushes to the `release` branch or manually via `workflow_dispatch`. It orchestrates the building, signing, and packaging of LightCraft for macOS, Windows, and Linux.

```mermaid
graph TD
    A[Push to 'release' or workflow_dispatch] --> B{Resolve Version};
    B --> C[macOS Universal Build];
    B --> D[Windows x64 Build];
    B --> E[Windows x86 Build];
    B --> F[Windows ARM64 Build];
    B --> G[Linux x86_64 Build];
    B --> H[Linux aarch64 Build];

    C --> C1[Checkout Code];
    C1 --> C2[Install Rust Toolchain];
    C2 --> C3[Apply Version Override];
    C3 --> C4[Import Apple Certificate];
    C4 --> C5[Build, Sign, Notarize macOS];
    C5 --> C6[Upload macOS Artifact];
    C6 --> C7[Remove Keychain];

    D --> D1[Checkout Code];
    D1 --> D2[Install Rust Toolchain];
    D2 --> D3[Apply Version Override];
    D3 --> D4[Install WiX];
    D4 --> D5[Build, Sign, Package Windows x64];
    D5 --> D6[Upload Windows x64 Artifact];

    E --> E1[Checkout Code];
    E1 --> E2[Install Rust Toolchain];
    E2 --> E3[Apply Version Override];
    E3 --> E4[Install WiX];
    E4 --> E5[Build, Sign, Package Windows x86];
    E5 --> E6[Upload Windows x86 Artifact];

    F --> F1[Checkout Code];
    F1 --> F2[Install Rust Toolchain];
    F2 --> F3[Apply Version Override];
    F3 --> F4[Install WiX];
    F4 --> F5[Build, Sign, Package Windows ARM64];
    F5 --> F6[Upload Windows ARM64 Artifact];

    G --> G1[Checkout Code];
    G1 --> G2[Install Build Tools];
    G2 --> G3[Apply Version Override];
    G3 --> G4[Build Linux x86_64];
    G4 --> G5[Package Linux x86_64];
    G5 --> G6[Upload Linux x86_64 Artifact];

    H --> H1[Checkout Code];
    H1 --> H2[Install Build Tools];
    H2 --> H3[Apply Version Override];
    H3 --> H4[Build Linux aarch64];
    H4 --> H5[Package Linux aarch64];
    H5 --> H6[Upload Linux aarch64 Artifact];
```
Sources:
- [.github/workflows/release.yml:1-290]()

### Windows ARM64 CI
The `windows-arm64.yml` workflow specifically targets Windows on ARM64. It cross-compiles the ARM64 release on an x64 runner, packages it, and then installs and runs it on a native Windows 11 ARM64 runner to verify functionality. This ensures that the `lightcraft.exe` and `lightcraft-cli.exe` binaries are correctly built for the ARM64 architecture and function as expected.

```mermaid
graph TD
    A[Push to 'main' or PR to relevant files] --> B[Package (cross-compiled on x64)];
    B --> C[Install and Run on ARM64];

    B1[Checkout Code] --> B2[Install Rust Toolchain (aarch64-pc-windows-msvc)];
    B2 --> B3[Install WiX];
    B3 --> B4[Build and Package (unsigned) lightcraft.exe, lightcraft-cli.exe];
    B4 --> B5[Upload lightcraft-windows-arm64 Artifact];
    B = B1 & B2 & B3 & B4 & B5;

    C1[Download lightcraft-windows-arm64 Artifact] --> C2[Install MSI];
    C2 --> C3[Verify PE Headers (Machine: 0xAA64, Subsystem: 2/3)];
    C3 --> C4[Run lightcraft-cli.exe --version];
    C4 --> C5[Uninstall MSI];
    C = C1 & C2 & C3 & C4 & C5;
```
Sources:
- [.github/workflows/windows-arm64.yml:1-95]()
- [packaging/windows/package.ps1:70-85]()

### `xtask` Commands for CI and Packaging
The `cargo xtask` utility provides several commands relevant to CI and packaging, such as `ci` for running a full CI check, `wasm` for checking WebAssembly compatibility, and `ico` for creating Windows icon files. The `web` command builds the browser application, which is then packaged by `packaging/web/package.sh`.

Sources:
- [xtask/src/main.rs:46-56]()
- [xtask/src/main.rs:135-166]()
- [packaging/web/package.sh:1-16]()

## Assets, Branding & Licensing

This section covers the management of various project assets, branding elements, and the licensing framework. It includes details on fonts and their Open Font License (OFL), application icons, and brand marks. The project maintains an `ATTRIBUTION/NOTICE` file to acknowledge all third-party components and is distributed under a dual MIT/Apache license. Documentation images and showcase examples are also considered part of the project's assets.

For details, see [Assets, Branding & Licensing](#6.3).

Sources:
- [xtask/src/main.rs:22-22]()
- [xtask/src/main.rs:49-49]()

---


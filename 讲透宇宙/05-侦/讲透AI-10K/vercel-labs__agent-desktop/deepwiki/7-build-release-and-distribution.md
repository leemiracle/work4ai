<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-desktop · page 7 Build, Release and Distribution · fetched 2026-11-19 -->

# Build, Release and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/supply-chain.yml](.github/workflows/supply-chain.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [npm/package.json](npm/package.json)
- [scripts/check-release-consistency.sh](scripts/check-release-consistency.sh)
- [scripts/checkout-release-source.sh](scripts/checkout-release-source.sh)
- [scripts/prepare-release.sh](scripts/prepare-release.sh)

</details>



The build, release, and distribution infrastructure of `agent-desktop` manages the compilation of the Rust Cargo workspace, automated validation via GitHub Actions continuous integration pipelines, supply-chain security audits, and packaging for distribution through npm and native binaries [Cargo.toml:1-68](), [.github/workflows/ci.yml:1-21](), [.github/workflows/release.yml:1-83](), [npm/package.json:1-46](). 

The Cargo workspace coordinates multiple platform-specific crates and distribution outputs [Cargo.toml:1-4](). Release targets enforce strict binary size limitations, glibc floor constraints, and cryptographic provenance checks before publishing artifacts [Cargo.toml:45-51](), [.github/workflows/release.yml:64-183]().

```mermaid
graph TD
    Workspace["Cargo.toml"] --> Core["crates/core"]
    Workspace --> MacOS["crates/macos"]
    Workspace --> Windows["crates/windows"]
    Workspace --> Linux["crates/linux"]
    Workspace --> FFI["crates/ffi"]
    Workspace --> CLI["src"]
    
    ReleaseWorkflow[".github/workflows/release.yml"] --> PrepareScript["scripts/prepare-release.sh"]
    PrepareScript --> Consistency["scripts/check-release-consistency.sh"]
    Consistency --> CargoBuild["cargo build --release"]
```
*Title: Cargo Workspace and Release Pipeline Architecture*
*Sources: [Cargo.toml:1-4](), [.github/workflows/release.yml:47-53](), [scripts/check-release-consistency.sh:1-62]() *

---

## 7.1 CI/CD Workflows

Continuous integration and delivery are governed by declarative GitHub Actions workflows located in `.github/workflows/` [.github/workflows/ci.yml:1-21](), [.github/workflows/release.yml:1-183](), [.github/workflows/supply-chain.yml:1-17](), [.github/workflows/codeql.yml:1-17](). 

The integration pipeline (`ci.yml`) validates code formatting, minimum supported Rust version (MSRV 1.89), architecture boundaries, file size limits, and executes core, platform adapter, FFI, and binary test suites [.github/workflows/ci.yml:22-160](). The release pipeline (`release.yml`) establishes build matrices across target platforms (`aarch64-apple-darwin`, `x86_64-apple-darwin`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-pc-windows-msvc`, `aarch64-pc-windows-msvc`) to compile stripped release binaries [.github/workflows/release.yml:54-83](). Supply-chain workflows enforce cargo dependency auditing via `cargo-deny`, secret scans via `gitleaks`, and GitHub action validation [.github/workflows/supply-chain.yml:18-65]().

For detailed information on workflow jobs, environment matrices, gates, and attestation, see [CI/CD Workflows](#7.1).

```mermaid
graph TD
    CIFile[".github/workflows/ci.yml"] --> Format["Format and Shellcheck"]
    CIFile --> MSRVCheck["Rust 1.89 MSRV"]
    CIFile --> TestJob["Test and Clippy"]
    
    ReleaseFile[".github/workflows/release.yml"] --> CheckRelease["check-release"]
    CheckRelease --> BuildMatrix["build (Matrix Targets)"]
    BuildMatrix --> SizeCheck["Binary Size and Glibc Checks"]
```
*Title: CI and Release Workflow Execution Flow*
*Sources: [.github/workflows/ci.yml:21-160](), [.github/workflows/release.yml:19-83]() *

---

## 7.2 npm Package and Postinstall Pipeline

Distribution to JavaScript consumers is handled through the npm package configuration defined in `npm/package.json` [npm/package.json:1-46](). The package specifies binary executable linking and an automated postinstall invocation of `scripts/postinstall.js` [npm/package.json:11-16](). 

When installed, the npm package coordinates binary download and verification, sets up binary executable symlinks, provides fallback launcher mechanics for restricted execution environments, and honors environment overrides for custom binary paths [npm/package.json:11-16]().

For detailed information on the wrapper scripts, fallback behavior, verification, and environment variables, see [npm Package and Postinstall Pipeline](#7.2).

```mermaid
graph TD
    Pkg["npm/package.json"] --> BinMap["bin: agent-desktop"]
    Pkg --> PostInstall["postinstall: scripts/postinstall.js"]
    PostInstall --> Downloader["Binary Download & Verification"]
    Downloader --> Symlink["Bin Linking & Fallback Launcher"]
```
*Title: npm Distribution and Postinstall Sequence*
*Sources: [npm/package.json:11-16]() *

---


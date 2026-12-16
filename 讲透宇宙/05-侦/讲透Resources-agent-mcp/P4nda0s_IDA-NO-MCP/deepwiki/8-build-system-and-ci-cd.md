<!-- source: DeepWiki mcp.deepwiki.com · repo P4nda0s/IDA-NO-MCP · page 8 Build System and CI/CD · fetched 2026-11-16 -->

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [Cargo.toml](Cargo.toml)
- [build.rs](build.rs)

</details>



This page provides a high-level overview of the Rust build system for the `inp` binary, its dependency on the `idalib` ecosystem, and the automated multi-platform CI/CD pipelines used for validation and releases.

The `inp` project uses a standard Rust toolchain managed by Cargo, but requires specific environment configurations to link against the proprietary IDA Pro SDK and libraries.

## Cargo Configuration and idalib Linkage

The build system is centered around `Cargo.toml` and a specialized `build.rs` script that handles the complexities of linking against IDA Pro's shared libraries.

*   **Dependencies**: The project relies on `idalib` for IDA Pro bindings, `clap` for CLI argument parsing, `rayon` for parallel processing, and `anyhow` for error handling [.Cargo.toml:11-15]().
*   **Linkage**: The `build.rs` script calls `idalib_build::configure_linkage()` [.build.rs:3-6](). This requires the `IDADIR` environment variable to be set, pointing to the IDA Pro installation directory containing the `libida` and `libidalib` binaries [.build.rs:1-2]().
*   **Optimization**: The release profile is tuned for performance with `opt-level = 3` and `lto = "thin"` to ensure efficient processing of large binaries [.Cargo.toml:20-24]().
*   **Local Development**: For developers working on the `idalib` bindings themselves, the project supports a path-dependency override pattern via `Cargo.toml.dev.example` [.Cargo.toml:8-10]().

For detailed configuration steps and linkage requirements, see [Cargo Configuration and idalib Linkage](#8.1).

### Build System Architecture

The following diagram illustrates the relationship between the Rust build process, environment variables, and external IDA dependencies.

**Figure 1: Rust Build and Linkage Flow**
```mermaid
graph TD
    subgraph "Local Environment"
        ENV["IDADIR Env Var"]
        SDK["IDA SDK / Libs"]
    end

    subgraph "Rust Build System"
        BRS["build.rs"]
        IB["idalib-build"]
        CARGO["Cargo.toml"]
    end

    subgraph "Output"
        BIN["inp binary"]
    end

    ENV --> BRS
    SDK --> IB
    IB --> BRS
    CARGO --> BIN
    BRS --> BIN
    
    style BIN stroke-width:4px
```
Sources: [.build.rs:1-6](), [.Cargo.toml:1-24]()

## Multi-Platform Release Workflow

The project utilizes GitHub Actions to automate the build process across macOS, Linux, and Windows. This ensures cross-platform compatibility and catches regression issues early.

*   **Matrix Builds**: The CI pipeline builds for `aarch64-apple-darwin` (M1/M2), `x86_64-apple-darwin` (Intel Mac), `x86_64-unknown-linux-gnu`, and `x86_64-pc-windows-msvc` [.github/workflows/release.yml:38-100]().
*   **Platform Dependencies**: Linux builds require `libclang-dev` [.github/workflows/release.yml:71](), while Windows builds utilize the `install-llvm-action` to provide the necessary `bindgen` environment [.github/workflows/release.yml:86-92]().
*   **SDK Stubs**: Because the CI runners do not have a licensed IDA Pro installation, the build links against SDK stubs. This allows the binary to be compiled and validated for CI, though the resulting artifacts require a local IDA installation to run [.github/workflows/release.yml:3-18]().
*   **Artifacts**: Successful builds are uploaded as GitHub Action artifacts, following a standard naming convention like `inp-x86_64-apple-darwin` [.github/workflows/release.yml:56-61]().

For details on the CI configuration and artifact management, see [Multi-Platform Release Workflow](#8.2).

### CI/CD Pipeline Logic

This diagram maps the GitHub Actions workflow to the specific build requirements of each operating system.

**Figure 2: CI Pipeline Entity Mapping**
```mermaid
graph LR
    subgraph "GitHub Actions: release.yml"
        direction TB
        MAC["job: build-macos"]
        LINUX["job: build-linux"]
        WIN["job: build-windows"]
    end

    subgraph "Build Requirements"
        CLANG["libclang-dev"]
        LLVM["LLVM/Clang (bindgen)"]
        SDK_STUB["idalib SDK Stubs"]
    end

    LINUX --> CLANG
    WIN --> LLVM
    MAC --> SDK_STUB
    LINUX --> SDK_STUB
    WIN --> SDK_STUB

    subgraph "Artifacts"
        BIN_MAC["inp-aarch64-apple-darwin"]
        BIN_LINUX["inp-x86_64-unknown-linux-gnu"]
        BIN_WIN["inp-x86_64-pc-windows-msvc.exe"]
    end

    MAC --> BIN_MAC
    LINUX --> BIN_LINUX
    WIN --> BIN_WIN
```
Sources: [.github/workflows/release.yml:38-100]()

## Related Pages
- [Cargo Configuration and idalib Linkage](#8.1)
- [Multi-Platform Release Workflow](#8.2)
- [Local idalib Development Setup](#10.2)

---


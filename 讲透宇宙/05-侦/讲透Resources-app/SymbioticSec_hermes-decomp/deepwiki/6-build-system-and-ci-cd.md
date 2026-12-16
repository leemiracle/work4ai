<!-- source: DeepWiki mcp.deepwiki.com · repo SymbioticSec/hermes-decomp · page 6 Build System and CI/CD · fetched 2026-11-16 -->

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [crates/hbc-decomp/build.rs](crates/hbc-decomp/build.rs)
- [crates/hbc-decomp/src/secrets.rs](crates/hbc-decomp/src/secrets.rs)

</details>



This page provides a high-level overview of the `hermes-decomp` build process and the continuous integration pipeline. The project utilizes a sophisticated build-time code generation system to handle various Hermes bytecode versions and a multi-platform GitHub Actions workflow to ensure compatibility across Linux, macOS, and Windows.

## Build-Time Code Generation

The `hbc-decomp` core library relies on `build.rs` to prepare the environment for cross-version bytecode support. Instead of hardcoding opcode tables for every Hermes version, the build system dynamically scans JSON resource files and generates Rust code that is embedded directly into the final binary.

Key responsibilities of the build script include:
*   **Opcode Table Embedding**: Scanning `resources/bytecode/*.json` to generate `bytecode_formats.rs`, which maps bytecode versions to their respective instruction sets [[crates/hbc-decomp/build.rs:7-65]]().
*   **Builtin Table Generation**: Processing `resources/builtins/*.json` to create version-specific `CallBuiltin` index tables, ensuring the decompiler correctly identifies Hermes internal functions [[crates/hbc-decomp/build.rs:69-111]]().
*   **Build Fingerprinting**: Computing a unique FNV-1a 64-bit hash of the entire source tree and resource files [[crates/hbc-decomp/build.rs:121-140]](). This fingerprint is embedded as the `DECOMP_BUILD_FINGERPRINT` environment variable and is used by the analysis engine to invalidate `.hdcache` files if the decompiler logic has changed.

For details, see [Build-Time Code Generation](#6.1).

### Build System Entity Mapping

The following diagram illustrates how the `build.rs` script transforms raw resource definitions into compiled Rust code.

```mermaid
graph TD
    subgraph "Natural Language Space"
        R1["Bytecode Definitions"]
        R2["Builtin Definitions"]
        F1["Build Identity"]
    end

    subgraph "Code Entity Space (build.rs)"
        B["build.rs main()"]
        V["parse_version()"]
        H["fnv_update()"]
        G["emit_build_fingerprint()"]
        
        B -- "scans" --> R1
        B -- "scans" --> R2
        B -- "calls" --> G
        G -- "calls" --> H
        
        OUT1["bytecode_formats.rs"]
        ENV1["DECOMP_BUILD_FINGERPRINT"]
        
        B -- "generates" --> OUT1
        G -- "exports" --> ENV1
    end

    R1 --> V
    R2 --> B
    F1 --> G
```
**Sources:** [[crates/hbc-decomp/build.rs:6-140]]()

## CI/CD and Release Pipeline

The project uses GitHub Actions to automate the build, testing, and distribution process. The workflow is designed to produce optimized release binaries for all major architectures and operating systems.

### GitHub Actions Workflow
The `Build` workflow is triggered on every push and pull request [[.github/workflows/build.yml:1-6]](). It utilizes a build matrix to target:
*   **Linux**: `x86_64-unknown-linux-gnu` [[.github/workflows/build.yml:16-17]]()
*   **macOS**: `aarch64-apple-darwin` [[.github/workflows/build.yml:18-19]]()
*   **Windows**: `x86_64-pc-windows-msvc` [[.github/workflows/build.yml:20-21]]()

### Release Artifacts
The pipeline produces two primary binaries for every platform:
1.  `hermes-decomp`: The main CLI and TUI tool [[.github/workflows/build.yml:41]]().
2.  `hermes-mcp`: The Model Context Protocol server for AI integration [[.github/workflows/build.yml:42]]().

For details, see [CI/CD and Release Pipeline](#6.2).

### CI/CD Pipeline Flow

This diagram bridges the CI configuration to the physical artifact generation process.

```mermaid
graph LR
    subgraph "Natural Language Space"
        P1["Cross-Platform Matrix"]
        P2["Artifact Collection"]
        P3["Security Verification"]
    end

    subgraph "Code Entity Space (GitHub Actions)"
        W["build.yml"]
        M["matrix.target"]
        CB["cargo build --release"]
        UA["upload-artifact@v4"]
        
        W -- "defines" --> M
        M -- "triggers" --> CB
        CB -- "outputs to" --> DIST["dist/"]
        DIST -- "consumed by" --> UA
    end

    P1 --> M
    P2 --> UA
    P3 --> CB
```
**Sources:** [[.github/workflows/build.yml:9-58]]()

## Summary Table

| Feature | Implementation | File Reference |
| :--- | :--- | :--- |
| **Opcode Mapping** | JSON resources to `include_str!` | [[crates/hbc-decomp/build.rs:56-60]]() |
| **Cache Invalidation** | FNV-1a Build Fingerprint | [[crates/hbc-decomp/build.rs:126-140]]() |
| **Target Platforms** | Linux, macOS, Windows | [[.github/workflows/build.yml:14-21]]() |
| **Workspace Build** | `cargo build --release --workspace` | [[.github/workflows/build.yml:34]]() |
| **Artifacts** | CLI (`hermes-decomp`) and MCP (`hermes-mcp`) | [[.github/workflows/build.yml:40-51]]() |

**Sources:** [[crates/hbc-decomp/build.rs:1-169]](), [[.github/workflows/build.yml:1-58]]()

---


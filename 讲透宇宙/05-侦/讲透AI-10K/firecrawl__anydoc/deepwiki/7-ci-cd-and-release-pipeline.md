<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/anydoc · page 7 CI/CD and Release Pipeline · fetched 2026-11-19 -->

# CI/CD and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pip-bootstrap.txt](.github/pip-bootstrap.txt)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [scripts/check-versions.sh](scripts/check-versions.sh)
- [wasm/LICENSE](wasm/LICENSE)

</details>



The `anydoc` project utilizes GitHub Actions to automate the validation of code changes and the distribution of multi-platform binaries for Rust, Node.js, Python, and WebAssembly. The pipeline ensures that versioning remains synchronized across all language bindings and that performance and safety contracts are maintained before code reaches public registries.

As a parent page, this document provides a high-level overview of the CI/CD architecture. For comprehensive technical details, consult the child pages:
- Continuous Integration: [Continuous Integration](#7.1)
- Multi-Platform Release: [Multi-Platform Release](#7.2)

## Pipeline Overview

The automation infrastructure is split into three primary workflows managed under `.github/workflows/`:
1. **Continuous Integration (`ci.yml`)**: Triggered on every push to `main` and all pull requests [.github/workflows/ci.yml:3-7](), focusing on code formatting, linting via `clippy`, unit testing, and binding integrity.
2. **Release (`release.yml`)**: Triggered by version tags (e.g., `v1.2.3`) [.github/workflows/release.yml:5-7](), executing multi-platform build matrices to produce optimized binaries for npm, PyPI, and crates.io.
3. **Pages (`pages.yml`)**: Triggered on pushes to `main` to build and deploy the WebAssembly-powered demo site [.github/workflows/pages.yml:3-5]().

### Pipeline Logic Flow

The following diagram maps high-level workflow validation stages to the concrete configuration files and script entities governing them.

```mermaid
graph TD
    subgraph "ValidationSpace [ci.yml]"
        A["git push / PR"] --> B["ci.yml"]
        B --> B1["cargo clippy"]
        B --> B2["cargo test --locked"]
        B --> B3["npm test"]
        B --> B4["python unittest"]
        B --> B5["wasm-pack build"]
    end

    subgraph "ReleaseSpace [release.yml]"
        R["git tag v*"] --> S["release.yml"]
        S --> S1["job:gate"]
        S1 -- "sh scripts/check-versions.sh" --> S2["matrix:build-node"]
        S2 --> S3["actions/upload-artifact"]
        S3 --> S4["job:publish-npm"]
    end

    B3 -.->|requires| N1["node/index.js"]
    S1 -.->|validates| C1["Cargo.toml"]
    S1 -.->|validates| C2["python/Cargo.toml"]
    S1 -.->|validates| C3["wasm/Cargo.toml"]
    S1 -.->|validates| C4["node/package.json"]
```
**Sources:** [.github/workflows/ci.yml:1-98](), [.github/workflows/release.yml:1-192](), [scripts/check-versions.sh:1-82]()

---

## Continuous Integration

The continuous integration suite ensures cross-platform and multi-language correctness on every code change. A key invariant enforced by the CI pipeline is that generated FFI bindings in the `node/` directory remain fully up to date with the Rust core API. If a Rust signature change alters the exported types, `cargo clippy`, test execution, or the strict git diff check will fail [.github/workflows/ci.yml:51-58]().

* **Rust Verification**: Runs `cargo fmt` and `cargo clippy` with `-D warnings`, alongside root package `cargo test --locked` [.github/workflows/ci.yml:26-31]().
* **Node.js Bindings**: Installs dependencies via `npm ci`, builds the addon, runs tests, and verifies that `node/index.js` and `node/index.d.ts` have no uncommitted diffs [.github/workflows/ci.yml:45-58]().
* **WebAssembly**: Compiles the `anydoc-wasm` package targeting `wasm32-unknown-unknown` and executes test scripts via `node --test` [.github/workflows/ci.yml:61-81]().
* **Python Bindings**: Sets up a pinned Python environment using `.github/pip-bootstrap.txt`, builds native wheels via `maturin`, and runs `unittest` discovery [.github/workflows/ci.yml:83-99](), [.github/pip-bootstrap.txt:1-3]().

For deep technical details on job configurations, caching strategies, and environment setup, see [Continuous Integration](#7.1).

**Sources:** [.github/workflows/ci.yml:1-99](), [.github/pip-bootstrap.txt:1-3]()

---

## Multi-Platform Release

The release pipeline executes when a version tag matching `v*` is pushed or when dispatched manually [.github/workflows/release.yml:5-10](). It relies heavily on a centralized version verification gate script (`scripts/check-versions.sh`) which guarantees absolute synchronization across multiple packaging manifests before any building or publishing occurs [.github/workflows/release.yml:20-37](), [scripts/check-versions.sh:2-8]().

### Build and Distribution Matrix

Binaries are compiled across a comprehensive OS and architecture matrix:
* **Operating Systems & Targets**: Covers Linux (GNU and musl flavors via Zig and `napi-cross`), macOS (Intel and Apple Silicon), and Windows MSVC [.github/workflows/release.yml:53-79]().
* **Provenance and Publishing**: Uses OIDC token exchange for secure npm provenance attestations and PyPI trusted publishing [.github/workflows/release.yml:161-170]().

```mermaid
graph LR
    subgraph "ReleaseWorkflow [release.yml]"
        M1["job:build-node"]
        M2["job:test-rust"]
        G["job:gate [check-versions.sh]"]
    end

    subgraph "PublishingTargets"
        A1["npm registry [@firecrawl/anydoc]"]
        A2["PyPI registry [firecrawl-anydoc]"]
        A3["crates.io [anydoc]"]
    end

    G --> M1
    G --> M2
    M1 -->|napi artifacts| A1
    G -->|cargo publish| A3
```
**Sources:** [.github/workflows/release.yml:20-192](), [scripts/check-versions.sh:1-82]()

For detailed documentation on artifact assembly, cross-compilation toolchains, idempotency probes, and release notes generation, see [Multi-Platform Release](#7.2).

**Sources:** [.github/workflows/release.yml:1-192](), [scripts/check-versions.sh:1-82]()

---


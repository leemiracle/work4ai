<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/jiter · page 4 Development · fetched 2026-11-25 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/zizmor.yml](.github/zizmor.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)

</details>



This document provides an overview of the development workflow, quality assurance processes, and build infrastructure for the `jiter` repository. It covers the CI/CD pipeline, testing strategies, and developer tools that ensure code quality and reliability across multiple platforms and Python versions.

For specific details about the build system and CI/CD configuration, see [Build System](#4.1). For comprehensive testing approaches including fuzz testing, see [Testing Strategy](#4.2). For performance measurement infrastructure, see [Benchmarking](#4.3). For local development setup and tooling, see [Development Tools](#4.4).

## Development Workflow Overview

The `jiter` project follows a comprehensive development workflow that integrates quality assurance at multiple levels, from local pre-commit hooks to extensive CI/CD pipelines. The workflow supports both Rust crate development and Python package distribution.

```mermaid
graph TD
    subgraph "LocalDevelopment"
        ["Developer"] --> ["Code Changes"]
        ["Code Changes"] --> ["Pre-commit Hooks"]
        ["Pre-commit Hooks"] --> ["cargo fmt"]
        ["Pre-commit Hooks"] --> ["cargo clippy"]
        ["Pre-commit Hooks"] --> ["cargo test"]
        ["Pre-commit Hooks"] --> ["Git Commit"]
    end
    
    subgraph "RemoteCITriggers"
        ["Git Commit"] --> ["Push to main"]
        ["Git Commit"] --> ["Pull Request"]
        ["Version Tag"] --> ["Release Pipeline"]
    end
    
    subgraph "CIPipeline"
        ["Push to main"] --> ["resolve job"]
        ["Pull Request"] --> ["resolve job"]
        ["resolve job"] --> ["test job"]
        ["resolve job"] --> ["test-python job"]
        ["resolve job"] --> ["bench job"]
        ["resolve job"] --> ["fuzz job"]
        ["resolve job"] --> ["lint job"]
    end
    
    subgraph "BuildPipeline"
        ["Release Pipeline"] --> ["build job"]
        ["Release Pipeline"] --> ["build-pgo job"]
        ["Release Pipeline"] --> ["build-wasm-emscripten job"]
        ["build job"] --> ["test-builds-arch job"]
        ["build-pgo job"] --> ["test-builds-os job"]
    end
    
    subgraph "Release"
        ["test-builds-arch job"] --> ["check job"]
        ["test-builds-os job"] --> ["check job"]
        ["test job"] --> ["check job"]
        ["test-python job"] --> ["check job"]
        ["bench job"] --> ["check job"]
        ["fuzz job"] --> ["check job"]
        ["lint job"] --> ["check job"]
        ["check job"] --> ["release job"]
        ["check job"] --> ["release-python job"]
    end
    
    ["release job"] --> ["crates.io"]
    ["release-python job"] --> ["PyPI"]
    ["release-python job"] --> ["GitHub Release"]
```

**Development Workflow Jobs and Dependencies**

Sources: [.github/workflows/ci.yml:1-662](), [.pre-commit-config.yaml:1-56]()

## Quality Assurance Pipeline

The project implements a multi-layered quality assurance strategy that validates code across different dimensions: correctness, performance, security, and compatibility.

```mermaid
graph TB
    subgraph "Pre-commitValidation"
        ["format-check"] -- "cargo fmt" --> ["Clippy"]
        ["Clippy"] -- "cargo clippy" --> ["check-without-num-bigint"]
        ["check-without-num-bigint"] -- "cargo check" --> ["test"]
        ["test"] -- "cargo test" --> ["CI"]
    end
    
    subgraph "CITestMatrix"
        ["test job"] -- "rust-version matrix" --> ["test-python job"]
        ["test-python job"] -- "uv run pytest" --> ["bench job"]
        ["bench job"] -- "cargo codspeed" --> ["fuzz job"]
        ["fuzz job"] -- "cargo fuzz" --> ["lint job"]
    end
    
    subgraph "BuildValidation"
        ["build job"] -- "Multi-platform" --> ["build-pgo job"]
        ["build-pgo job"] -- "PGO Optimization" --> ["test-builds-arch"]
        ["test-builds-arch"] -- "aarch64/s390x" --> ["test-builds-os"]
    end
    
    subgraph "CoverageAndSecurity"
        ["cargo llvm-cov"] -- "Code coverage" --> ["codecov.io"]
        ["cargo careful"] -- "Nightly safety" --> ["CodSpeed"]
    end
    
    ["test job"] --> ["cargo llvm-cov"]
    ["test-python job"] --> ["cargo llvm-cov"]
    ["test job"] --> ["cargo careful"]
```

**Quality Assurance Pipeline Components**

The pipeline validates multiple aspects:
- **Code Quality**: `cargo fmt` [.pre-commit-config.yaml:26-31](), `cargo clippy` with warnings as errors [.pre-commit-config.yaml:32-37]().
- **Correctness**: Comprehensive test suites with coverage tracking via `cargo llvm-cov` [.github/workflows/ci.yml:88-91]().
- **Security**: Fuzz testing with `cargo fuzz` [.Makefile:53-60]() and safety checks with `cargo careful` on nightly [.github/workflows/ci.yml:79-87]().
- **Performance**: Benchmarking with `cargo codspeed` [.github/workflows/ci.yml:179-185]() and regression detection.
- **Compatibility**: Multi-platform builds and cross-architecture testing [.github/workflows/ci.yml:27-44]().

Sources: [.github/workflows/ci.yml:28-88](), [.github/workflows/ci.yml:135-158](), [.github/workflows/ci.yml:179-186](), [.pre-commit-config.yaml:1-56](), [Makefile:15-62]()

## Multi-Platform Build Matrix

The project supports extensive platform and architecture coverage through a sophisticated build matrix that produces optimized binaries for different targets.

| Build Type | Platform / Architecture | Tooling |
|------------|-------------------------|---------|
| **Standard Wheels** | Linux (x86_64, aarch64, armv7, etc.), macOS, Windows | `maturin-action` |
| **PGO Wheels** | Linux, macOS, Windows | `.github/actions/build-pgo-wheel` |
| **WASM** | `wasm32-unknown-emscripten` | `emscripten` |
| **Source** | `sdist` | `maturin` |

Key build parameters:
- **Rust versions**: Stable, MSRV (minimum supported version) [.github/workflows/ci.yml:23-26](), and nightly.
- **Python versions**: 3.9 through 3.14, including free-threaded variants (e.g., `3.14t`) [.github/workflows/ci.yml:35-41]().
- **Architecture targets**: x86_64, aarch64, i686, armv7, ppc64le, s390x [.github/workflows/ci.yml:252-345]().

Sources: [.github/workflows/ci.yml:23-44](), [.github/workflows/ci.yml:252-345](), [.github/workflows/ci.yml:406-464]()

## Release Process

The release process is automated and triggered by version tags, ensuring consistent distribution across multiple package registries.

```mermaid
graph TD
    subgraph "ReleasePrerequisites"
        ["Version Tag Push"] --> ["check job success"]
        ["check job success"] --> ["All build jobs success"]
    end
    
    subgraph "RustRelease"
        ["check job success"] --> ["release job"]
        ["release job"] --> ["cargo publish -p jiter"]
        ["cargo publish -p jiter"] --> ["crates.io"]
    end
    
    subgraph "PythonRelease"
        ["All build jobs success"] --> ["release-python job"]
        ["release-python job"] --> ["twine check"]
        ["twine check"] --> ["PyPI publish"]
        ["twine check"] --> ["GitHub Release (WASM)"]
    end
```

**Release Automation and Environments**

The release process includes:
1. **Rust crate release**: `cargo publish -p jiter` to crates.io [.github/workflows/ci.yml:606-608]().
2. **Python package release**: PyPI upload via `pypa/gh-action-pypi-publish` [.github/workflows/ci.yml:649-652]().
3. **WASM artifact release**: GitHub release with WebAssembly wheels [.github/workflows/ci.yml:654-662]().
4. **Quality gates**: The `check` job must pass, which depends on all testing and building jobs [.github/workflows/ci.yml:582-591]().

Sources: [.github/workflows/ci.yml:582-609](), [.github/workflows/ci.yml:610-662]()

## Development Dependencies

The development workflow relies on several key tools and dependencies that must be available in the development environment:

**Required Tools**:
- **Rust toolchain**: Stable, with `rustfmt` and `clippy` components [.pre-commit-config.yaml:26-37]().
- **Python & uv**: Managed via `uv` for dependency isolation and testing [.Makefile:5-8](), [.Makefile:30-31]().
- **Cargo extensions**: `cargo-llvm-cov` [.github/workflows/ci.yml:75-78](), `cargo-careful` [.github/workflows/ci.yml:79-84](), `cargo-codspeed` [.github/workflows/ci.yml:175]().
- **Pre-commit**: For automated quality checks [.pre-commit-config.yaml:1-56]().

**Key Configuration Files**:
- `Cargo.toml`: Workspace and MSRV specification [.github/workflows/ci.yml:25]().
- `.pre-commit-config.yaml`: Local hook definitions [.pre-commit-config.yaml:1-56]().
- `.github/workflows/ci.yml`: Complete CI/CD pipeline [.github/workflows/ci.yml:1-662]().
- `Makefile`: Shortcut commands for local development tasks [.Makefile:1-63]().

Sources: [.github/workflows/ci.yml:25-84](), [.pre-commit-config.yaml:1-56](), [Makefile:1-63]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo nautechsystems/nautilus_trader · page 9 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/rfc.md](.github/ISSUE_TEMPLATE/rfc.md)
- [.github/OVERVIEW.md](.github/OVERVIEW.md)
- [.github/actions/common-setup/action.yml](.github/actions/common-setup/action.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/build-docs.yml](.github/workflows/build-docs.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/cli-binaries.yml](.github/workflows/cli-binaries.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/nightly-merge.yml](.github/workflows/nightly-merge.yml)
- [.github/workflows/nightly-tests.yml](.github/workflows/nightly-tests.yml)
- [.github/workflows/performance.yml](.github/workflows/performance.yml)
- [.github/workflows/security-audit.yml](.github/workflows/security-audit.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [AGENTS.md](AGENTS.md)
- [AI_POLICY.md](AI_POLICY.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [crates/adapters/binance/tests/integration/futures/http.rs](crates/adapters/binance/tests/integration/futures/http.rs)
- [crates/adapters/binance/tests/integration/futures/websocket_streams.rs](crates/adapters/binance/tests/integration/futures/websocket_streams.rs)
- [crates/adapters/binance/tests/integration/futures/websocket_trading.rs](crates/adapters/binance/tests/integration/futures/websocket_trading.rs)
- [crates/adapters/binance/tests/integration/spot/websocket_streams.rs](crates/adapters/binance/tests/integration/spot/websocket_streams.rs)
- [scripts/ci/check_commit_message.py](scripts/ci/check_commit_message.py)
- [scripts/ci/test_check_commit_message.py](scripts/ci/test_check_commit_message.py)
- [scripts/strip-adapter-env.bash](scripts/strip-adapter-env.bash)

</details>



This guide provides a high-level overview of the development workflows, build system, testing infrastructure, and contribution guidelines within NautilusTrader. It is intended as the main reference point for new and existing engineers to understand the structure and processes involved in developing NautilusTrader. More detailed information on each topic is available in the linked child pages.

---

## Build System Architecture

NautilusTrader employs a hybrid build system that integrates Rust and Python components cohesively:

- **Rust Compilation**: The core engine and various crates, including adapters and shared libraries, are managed via Cargo (`Cargo.toml`, `Cargo.lock`). This includes strict feature flag management and builds optimized for different profiles.  
- **Python Bindings**: The PyO3 crate is used to expose Rust functionality into Python, producing binary extension modules packaged as Python wheels via `maturin` (`python/pyproject.toml`).  
- **Cython Extensions**: Legacy and some performance extensions use Cython, especially during the transition from v1 (Cython) to v2 (pure Rust + PyO3).  
- **Packaging**: Python packaging leverages `maturin` invoked through Makefile targets (`Makefile`) for building wheels. The CLI tool `nautilus` (`crates/cli/`) assists with database management during development.  
- **Stub Generation**: A vendored patch within `patches/` handles dual-path stub generation for Python type hints supporting both v1 and v2 codebases (`python/generate_stubs.py`).  

Developers primarily interact with the build system via unified Makefile targets (`Makefile`) for building debug or release artifacts, running Rust tests with `cargo nextest`, and managing Python environment builds.

For full technical details, configuration options, and developer workflows, see [Build System Architecture](#9.1).

```mermaid
graph TD
    subgraph HostEnvironment ["Host Environment"]
        rustup["rustup"]
        uv["uv"]
        apt["apt/brew"]
    end
    rustup --> RustToolchain ["rust-toolchain.toml"]
    uv --> PythonRuntime ["python/pyproject.toml"]
    apt --> Capnp ["Cap'n Proto Compiler"]

    subgraph ProjectOrchestration ["Project Orchestration"]
        MakefileTarget ["Makefile targets"]
        Maturin ["maturin build"]
        Cargo ["cargo build"]
    end
    RustToolchain --> Cargo
    PythonRuntime --> Maturin
    Cargo --> Maturin
    MakefileTarget --> Cargo
    MakefileTarget --> Maturin
```
Title: Build System Toolchain and Compilation Flow

**Sources:** [Makefile:22-185](), [python/pyproject.toml:1-40](), [rust-toolchain.toml:1-2]()

---

## Development Environment Setup

To contribute effectively, a consistent and reliable development environment is essential:

- **Rust Toolchain**: Managed via `rustup` with pinned versions specified in `rust-toolchain.toml`.  
- **Python Environment**: NautilusTrader uses Python 3.12–3.14 with dependencies and virtual environments managed through the `uv` package manager (`python/uv.lock`).  
- **System Dependencies**: Compilers and tools such as Clang/LLD, Cap'n Proto for schema compilation, and utilities installed via package managers (`apt`, `brew`) as defined in `[.github/actions/common-setup/action.yml]()`.  
- **Docker Services**: Integrated Docker Compose services provide Redis (`redis:7.4.5-alpine3.21`) and PostgreSQL (`postgres:16.4-alpine`) instances for state persistence and test isolation (`.github/workflows/performance.yml()`).  
- **Pre-commit Hooks**: The `prek` toolchain installs Git hooks that run formatting, linting, and compliance checks to enforce code quality automatically.

The environment setup process coordinates these components through `make` targets and scripts (`scripts/ci/install-rust.sh`, `scripts/install-capnp.sh`) to ensure all dependencies and tools are correctly installed.

For complete setup steps including platform-specific instructions and tool pinning details, see [Development Environment Setup](#9.2).

```mermaid
graph TD
    subgraph Host_Environment ["Host Environment Layer"]
        rustup["rustup"]
        uv["uv"]
        apt_brew["apt/brew"]
    end
    rustup --> Rust ["scripts/ci/install-rust.sh"]
    uv --> Python ["python/pyproject.toml"]
    apt_brew --> Capnp ["scripts/install-capnp.sh"]

    subgraph Project_Orchestration ["Orchestration Layer"]
        Sync["uv sync"]
        Tools["make install-tools"]
        PreCommit["prek install"]
    end
    Rust --> Sync
    Python --> Sync
    Sync --> Tools
    Tools --> PreCommit
    Capnp --> Tools

    subgraph Infrastructure_Services ["Infrastructure Services Layer"]
        Docker["Docker Compose"]
        Redis["redis:7.4.5-alpine3.21"]
        Postgres["postgres:16.4-alpine"]
        Docker --> Redis
        Docker --> Postgres
    end
```
Title: Environment Setup and Service Orchestration Architecture

**Sources:** [.github/actions/common-setup/action.yml:63-132](), [Makefile:22-55](), [.github/workflows/performance.yml:22-42]()

---

## CI/CD Pipeline

NautilusTrader uses GitHub Actions as its primary continuous integration and delivery system (`.github/workflows/build.yml()`):

- **Multi-platform Builds**: Builds and tests run on Ubuntu (x86_64 & ARM64), macOS ARM64, and Windows x86_64 runners in parallel using build matrices (`.github/workflows/build.yml()`).  
- **Security Audits and Supply Chain Checks**: Automated runs of `cargo-vet`, `cargo-deny`, `cargo-audit`, and `pip-audit` scan for vulnerabilities and license compliance, with enforced gating policies on protected branches (`.github/workflows/security-audit.yml()`).  
- **Artifact Publishing**: Successfully built Python wheels and Rust crates are published to PyPI and package indices, while Docker images are published to GHCR with integrity checks via `cosign` signatures and SPDX SBOM attestations (`.github/workflows/docker.yml()`).  
- **Nightly Merges**: Scheduled workflows automatically fast-forward the `nightly` branch based on validated `develop` merges daily (`.github/workflows/nightly-merge.yml()`).

The pipeline is optimized with caching for dependencies (`Swatinem/rust-cache`), parallel job orchestration, and automated pre-commit validations. Hardened egress policies (`step-security/harden-runner`) block unauthorized network access during job execution.

For in-depth workflow and job composition, see [CI/CD Pipeline](#9.3).

**Sources:** [.github/workflows/build.yml:10-190](), [.github/workflows/docker.yml:1-180](), [.github/workflows/security-audit.yml:14-88]()

---

## Testing Infrastructure

Testing in NautilusTrader is structured as a "mechanism ladder" that progressively validates correctness, integration, and performance:

| Layer | Tools/Product | Remarks |
|---|---|---|
| **Rust Unit Tests** | `cargo nextest` | Core logic, adapter crates tests, run with controlled concurrency and fail-fast flags |
| **Python Tests** | `pytest` | Integration, system, and strategy tests covering Python interfaces |
| **Integration and Acceptance** | Combined Rust and Python | Multi-component tests including live and backtest nodes, using fixtures and test data |
| **Performance Benchmarks** | `codspeed` and Rust benches | Continuous monitoring of performance regressions (`.github/workflows/performance.yml()`) |
| **Deterministic Simulation Testing (DST)** | `madsim` and `turmoil` | Simulated concurrency and network partitions to ensure deterministic outcomes |

The `testkit` crate provides test data helpers, mocks, and simulation drivers. Python test fixtures coordinate external services like Redis and PostgreSQL under Docker.

See [Testing Infrastructure](#9.4) for guidance on creating new tests, managing test data, and running tests locally or in CI.

**Sources:** [Makefile:16-43](), [.github/workflows/performance.yml:1-170](), [.github/workflows/nightly-tests.yml:1-103]()

---

## Code Quality and Standards

Maintaining code quality is enforced by an extensive set of automated checks and conventions:

- **Pre-commit Hooks**: Using `prek` and custom Nautilus checks in `.pre-commit-hooks/` to enforce header copyrights, formatting, and naming conventions (`CONTRIBUTING.md()`).  
- **Linting**: Rust code is linted with `clippy` under a dedicated profile optimized for CI (`.github/workflows/nightly-tests.yml()`). Python code is checked with `ruff`.  
- **Formatting**: `rustfmt` and Python formatting enforce consistent styles with automatic fixes available via Makefile targets.  
- **Type Checking**: Python uses static type hints checked via stub generation (`python/generate_stubs.py`) and tools like `mypy` indirectly via `ruff` integration.  
- **FFI Integrity**: The C and Python FFI boundary requires strict coordination of header and API versions, managed through `cbindgen` (`.github/workflows/nightly-tests.yml()`).  

This infrastructure minimizes build breakage, ensures robust API compatibility, and keeps code maintainable across the evolving Rust-Python boundary.

For detailed standards and coding patterns, refer to [Code Quality and Standards](#9.5) and the Rust guide [Core Architecture](#2).

**Sources:** [CONTRIBUTING.md:75-131](), [.github/workflows/nightly-tests.yml:17-42](), [Makefile:22-155]()

---

## Security and Supply Chain

Security considerations are deeply integrated into development and CI:

- **Egress Policies**: Jobs run under `step-security/harden-runner` with explicit endpoint allowlists to prevent unintended network access (`.github/OVERVIEW.md()`).  
- **Pinned Toolchain**: All build and analysis tools have pinned versions used in CI to avoid supply-chain risks.  
- **Supply Chain Audits**: Automated scans via `cargo-deny`, `cargo-vet`, `cargo-audit`, `pip-audit`, and custom OSV scanners report on vulnerable dependencies or policy violations (`.github/workflows/security-audit.yml()`).  
- **Code Scanning**: GitHub CodeQL analyses run continuously for Rust and Python code (`.github/workflows/codeql-analysis.yml()`).  
- **Build Attestations**: All published artifacts carry attestations including provenance and SPDX SBOMs, signed via Sigstore to ensure release integrity.  

The security architecture also tightly controls permissions and secrets within workflows, minimizing exposure during pull request builds and enforcing branch protections.

See [Security and Supply Chain](#9.6) for details on tools, process, and best practices.

**Sources:** [.github/OVERVIEW.md:54-120](), [.github/workflows/security-audit.yml:1-110](), [.github/workflows/codeql-analysis.yml:1-40]()

---

## Release Process

NautilusTrader employs a methodical release workflow to produce stable and development artifacts:

- **Versioning**: Version strings are maintained in `version.json` following PEP-440 and PEP-503 conventions for Python wheels and Rust crates.  
- **Artifact Builds**: Wheels are built for supported Python versions and multiple platforms (Linux x86/ARM, macOS, Windows) via the CI pipeline (`.github/workflows/build.yml()`).  
- **Final v1 Release and v2 Transition**: The release `v1.231.0` is the final Cython-based v1 release. v2 builds based on the Rust + PyO3 architecture are provided as release candidates and supersede v1.  
- **Changelog and Tagging**: `RELEASES.md` details changes per release; tags follow semantic versioning.  
- **Publishing**: Artifacts publish to PyPI, Nautech Systems package index, GHCR (Docker), and Cloudflare R2 (`.github/actions/publish-wheels/action.yml()`). Docker images are signed with Cosign and carry SPDX SBOM attestations.  
- **Migration Support**: The `MIGRATION_V2.md` guide helps users transition their strategies and environments from v1 to v2.  

This structured release pipeline ensures reproducible builds, traceability, and secure distribution.

See [Release Process](#9.7) for the full release checklist and workflow.

**Sources:** [.github/workflows/build.yml:1-100](), [.github/OVERVIEW.md:89-105]()

---

## Contributing and Extending

NautilusTrader welcomes contributions ranging from bug fixes to new venue adapters and indicators (`CONTRIBUTING.md()`).

- **Adapter Development**: New adapters implement Rust `DataClient` and `ExecutionClient` traits, build the networking layer, and expose Python bindings using PyO3 (`crates/adapters/`).  
- **Layered Architecture**: Adapters separate protocol parsing and client logic from the Python integration, allowing reuse and modular maintenance.  
- **Reference Implementations**: Adapters such as Binance, Bybit, and OKX demonstrate idiomatic patterns and best practices.  
- **Documentation and Testing**: Contributions must include relevant documentation and aligned tests for quality and maintainability (`CONTRIBUTING.md()`).  

The developer guide and example adapter structure facilitate onboarding new developers.

For pulling requests, coding conventions, and extension points, see [Contributing and Extending](#9.8).

```mermaid
graph LR
    subgraph RustCoreCrate ["Rust Adapter Crate (crates/adapters/your_adapter)"]
        HttpClient ["http/client.rs"]
        HttpParse ["http/parse.rs"]
        WsClient ["websocket/client.rs"]
        WsParse ["websocket/parse.rs"]

        HttpClient --> HttpParse
        WsClient --> WsParse
        HttpParse --> PythonMod ["python/mod.rs"]
        WsParse --> PythonMod
    end

    subgraph PythonPackage ["Python Package (python/nautilus_trader/adapters/your_adapter)"]
        PythonMod --> InitPy ["__init__.py"]
        PythonMod --> InitPyi ["__init__.pyi"]
    end
```
Title: Adapter Code Entity Architecture and PyO3 Binding Bridge

**Sources:** [CONTRIBUTING.md:1-132]()

---

This parent page serves as the gateway to the detailed development documentation. Each aspect of the development lifecycle is fully documented in the linked child pages for deeper exploration.

## Child Pages

- [Build System Architecture](#9.1)
- [Development Environment Setup](#9.2)
- [CI/CD Pipeline](#9.3)
- [Testing Infrastructure](#9.4)
- [Code Quality and Standards](#9.5)
- [Security and Supply Chain](#9.6)
- [Release Process](#9.7)
- [Contributing and Extending](#9.8)

---


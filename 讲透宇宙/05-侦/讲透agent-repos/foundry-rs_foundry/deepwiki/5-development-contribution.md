<!-- source: DeepWiki mcp.deepwiki.com · repo foundry-rs/foundry · page 5 Development & Contribution · fetched 2026-11-19 -->

# Development & Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/ISSUE_TEMPLATE/BUG-FORM.yml](.github/ISSUE_TEMPLATE/BUG-FORM.yml)
- [.github/ISSUE_TEMPLATE/FEATURE-FORM.yml](.github/ISSUE_TEMPLATE/FEATURE-FORM.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/changelog.json](.github/changelog.json)
- [.github/scripts/create-tag.js](.github/scripts/create-tag.js)
- [.github/scripts/shellcheck.sh](.github/scripts/shellcheck.sh)
- [.github/workflows/benchmarks.yml](.github/workflows/benchmarks.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/crate-checks.yml](.github/workflows/crate-checks.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/stale-prs.yml](.github/workflows/stale-prs.yml)
- [.github/workflows/test-flaky.yml](.github/workflows/test-flaky.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [deny.toml](deny.toml)
- [foundryup/README.md](foundryup/README.md)
- [foundryup/foundryup](foundryup/foundryup)
- [foundryup/install](foundryup/install)
- [foundryup/test.sh](foundryup/test.sh)

</details>



This page provides an overview of Foundry's workspace structure and development workflows for contributors. Foundry is a Rust-based project built as a Cargo workspace containing multiple crates that compile into four main binaries: `forge`, `cast`, `anvil`, and `chisel`.

For detailed information about the CI/CD pipeline, multi-platform builds, and release processes, see [Building & Release Process](#5.1). For contract verification capabilities, see [Contract Verification](#5.2). For details on the Solidity linting subsystem, see [Forge Lint](#5.3).

## Workspace Structure

Foundry is organized as a Cargo workspace with the following crate hierarchy:

```mermaid
graph TB
    subgraph "User-Facing Binaries"
        ForgeBin["forge (crates/forge)"]
        CastBin["cast (crates/cast)"]
        AnvilBin["anvil (crates/anvil)"]
        ChiselBin["chisel (crates/chisel)"]
    end
    
    subgraph "Core Infrastructure"
        FoundryCli["foundry-cli"]
        FoundryCommon["foundry-common"]
        FoundryConfig["foundry-config"]
        FoundryEvm["foundry-evm"]
    end
    
    subgraph "EVM Components"
        EvmCore["foundry-evm-core"]
        EvmCoverage["foundry-evm-coverage"]
        EvmFuzz["foundry-evm-fuzz"]
        EvmTraces["foundry-evm-traces"]
    end
    
    subgraph "Testing & Scripting"
        Cheatcodes["foundry-cheatcodes"]
        CheatcodesSpec["foundry-cheatcodes-spec"]
        ForgeScript["forge-script"]
        ScriptSequence["forge-script-sequence"]
    end
    
    subgraph "Utilities"
        ForgeDoc["forge-doc"]
        ForgeFmt["forge-fmt"]
        ForgeLint["forge-lint"]
        ForgeVerify["forge-verify"]
        Debugger["foundry-debugger"]
    end
    
    subgraph "Anvil Components"
        AnvilCore["anvil-core"]
        AnvilRpc["anvil-rpc"]
        AnvilServer["anvil-server"]
    end
    
    ForgeBin --> FoundryCommon
    ForgeBin --> FoundryConfig
    ForgeBin --> FoundryEvm
    ForgeBin --> ForgeScript
    ForgeBin --> ForgeDoc
    ForgeBin --> ForgeFmt
    
    CastBin --> FoundryCommon
    CastBin --> FoundryConfig
    CastBin --> FoundryEvm
    
    AnvilBin --> AnvilCore
    AnvilBin --> AnvilRpc
    AnvilBin --> AnvilServer
    AnvilBin --> FoundryEvm
    
    ChiselBin --> FoundryCommon
    ChiselBin --> FoundryConfig
    ChiselBin --> FoundryEvm
    
    FoundryEvm --> EvmCore
    FoundryEvm --> EvmCoverage
    FoundryEvm --> EvmFuzz
    FoundryEvm --> EvmTraces
    FoundryEvm --> Cheatcodes
```

**Workspace Structure Diagram**: Foundry's crate organization showing how the four binaries depend on shared infrastructure.

The workspace members and shared metadata (version, edition, rust-version) are defined in the root `Cargo.toml`. Version information is injected into binaries during build via `crates/common/build.rs` [crates/common/build.rs:14-77]().

| Category | Crates | Purpose |
|----------|--------|---------|
| Binaries | `forge`, `cast`, `anvil`, `chisel` | User-facing CLI tools |
| Core | `foundry-cli`, `foundry-common`, `foundry-config`, `foundry-evm` | Shared infrastructure |
| EVM | `foundry-evm-core`, `foundry-evm-coverage`, `foundry-evm-fuzz`, `foundry-evm-traces` | EVM execution and analysis |
| Testing | `foundry-cheatcodes`, `foundry-cheatcodes-spec` | Test cheatcodes implementation |
| Scripting | `forge-script`, `forge-script-sequence` | Deployment scripting |
| Utilities | `forge-doc`, `forge-fmt`, `forge-lint`, `forge-verify`, `foundry-debugger` | Development tools |
| Anvil | `anvil-core`, `anvil-rpc`, `anvil-server` | Local node implementation |

Sources: [crates/common/build.rs:1-79]()

## Development Environment

### Prerequisites

Foundry requires:
- Rust toolchain (stable and nightly for specific tasks like `cargo doc` or `rustfmt`) [.github/workflows/ci.yml:107-110]()
- System dependencies for building (pkg-config, build tools, `mold` linker in CI) [.github/workflows/ci.yml:50-51]()
- Python 3.14+ for matrix generation and scripts [.github/workflows/test.yml:43-45]()
- Node.js and Bun for external integration tests [.github/workflows/test.yml:81-90]()
- Vyper 0.4.3 for specific test suites [.github/workflows/test.yml:95-97]()

### Building from Source

The build process uses `vergen` to embed git and build metadata [crates/common/build.rs:9-12](). A `Makefile` is provided for common development tasks [Makefile:1-166]().

```bash
# Build the project locally with all features
make build

# Run unit tests
make test-unit

# Run all formatters and linters
make lint
```

The repository includes a specialized benchmarking suite `foundry-bench` used to track performance across versions for key repositories like `solady` and `Uniswap/v4-core` [.github/workflows/benchmarks.yml:84-104]().

Sources: [crates/common/build.rs:9-50](), [Makefile:31-34](), [.github/workflows/benchmarks.yml:1-160]()

## Development Workflows

### Local Testing

```mermaid
graph LR
    subgraph "Test Categories"
        UnitTests["Unit tests"]
        DocTests["Doc tests"]
        IntegrationTests["Integration tests"]
        ExternalTests["External integration tests"]
    end
    
    subgraph "Test Runners"
        Nextest["cargo nextest"]
        CargoTest["cargo test --doc"]
    end
    
    subgraph "Configuration"
        MatricesPy[".github/scripts/matrices.py"]
        CiYml[".github/workflows/ci.yml"]
    end
    
    UnitTests --> Nextest
    IntegrationTests --> Nextest
    ExternalTests --> Nextest
    DocTests --> CargoTest
    
    MatricesPy --> Nextest
    CiYml --> CargoTest
```

**Test Execution Workflow**: Foundry uses `cargo nextest` for high-performance parallel test execution [.github/workflows/test.yml:124]().

Specialized test runs include:
- **Flaky Tests**: Daily runs for tests excluded from regular CI via the `flaky` profile [.github/workflows/test-flaky.yml:47-53]().
- **Documentation Tests**: Verified via `cargo test --workspace --doc` [.github/workflows/ci.yml:53]().
- **Matrix Generation**: The `matrices.py` script dynamically generates test targets for different OS/architecture combinations [.github/workflows/test.yml:53-55]().

Sources: [.github/workflows/test.yml:57-124](), [.github/workflows/test-flaky.yml:1-76](), [.github/workflows/ci.yml:38-54]()

### Code Quality Checks

The CI pipeline enforces strict quality gates in `ci.yml`:
- **Clippy**: Runs on nightly with all features enabled [.github/workflows/ci.yml:98-117]().
- **Rustfmt**: Enforces formatting using nightly `rustfmt` [.github/workflows/ci.yml:118-132]().
- **Forge Fmt**: Validates Solidity formatting using Foundry's own formatter script [.github/workflows/ci.yml:133-151]().
- **Typos**: Automated spell checking [.github/workflows/ci.yml:71-81]().
- **Shellcheck**: Validates repository scripts [.github/workflows/ci.yml:82-97]().
- **Cargo Deny**: Checks for advisory vulnerabilities and license compliance [.github/workflows/ci.yml:152-156](), [deny.toml:1-120]().

Sources: [.github/workflows/ci.yml:71-156](), [Makefile:67-107](), [deny.toml:1-120]()

## Contribution Conventions

Foundry follows specific repository conventions for issue reporting and pull requests.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'I want to report a bug or add a feature'"]
    end

    subgraph "Code Entity Space"
        BugForm[".github/ISSUE_TEMPLATE/BUG-FORM.yml"]
        FeatForm[".github/ISSUE_TEMPLATE/FEATURE-FORM.yml"]
        PRTemplate[".github/PULL_REQUEST_TEMPLATE.md"]
        CodeOwners[".github/CODEOWNERS"]
    end

    UserIntent --> BugForm
    UserIntent --> FeatForm
    UserIntent --> PRTemplate
    PRTemplate --> CodeOwners
```

**Contribution Flow**: Mapping user intentions to repository management entities.

- **Issue Templates**: Contributors should use the structured Bug or Feature forms to ensure all necessary technical context is provided [.github/ISSUE_TEMPLATE/BUG-FORM.yml:1-100]().
- **Pull Requests**: The PR template requires descriptions of changes and links to related issues [.github/PULL_REQUEST_TEMPLATE.md:1-25]().
- **foundryup**: Contribution to the installation manager should be tested via `foundryup/test.sh` [.github/workflows/ci.yml:94-96]().

Sources: [.github/ISSUE_TEMPLATE/BUG-FORM.yml:1-10](), [.github/PULL_REQUEST_TEMPLATE.md:1-10](), [.github/workflows/ci.yml:94-96]()

## Continuous Integration Overview

The CI system uses a reusable `test.yml` workflow [.github/workflows/test.yml:1-124]() called by the main `ci.yml` [.github/workflows/ci.yml:20-30]().

### Security & Compliance
- **CodeQL**: Automated security analysis for the codebase [.github/workflows/ci.yml:157-184]().
- **Docker**: Images are built with multi-platform support (`linux/amd64`, `linux/arm64`) and signed via `cosign` [.github/workflows/docker-publish.yml:109-131]().
- **Provenance**: Build provenance attestations are pushed to the registry [.github/workflows/docker-publish.yml:133-139]().

### Failure Management
If daily flaky tests fail, the system automatically opens or updates GitHub issues using templates like `.github/FLAKY_TEST_FAILURE_TEMPLATE.md` to signal regressions to maintainers [.github/workflows/test-flaky.yml:56-76]().

Sources: [.github/workflows/ci.yml:1-206](), [.github/workflows/docker-publish.yml:1-139](), [.github/workflows/test-flaky.yml:56-76]()

---


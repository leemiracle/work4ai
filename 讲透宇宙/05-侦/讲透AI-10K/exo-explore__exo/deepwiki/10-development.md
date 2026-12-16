<!-- source: DeepWiki mcp.deepwiki.com · repo exo-explore/exo · page 10 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envrc](.envrc)
- [.github/workflows/pipeline.yml](.github/workflows/pipeline.yml)
- [.gitignore](.gitignore)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [justfile](justfile)
- [nix/darwin-build-fixes.patch](nix/darwin-build-fixes.patch)
- [pyproject.toml](pyproject.toml)
- [python/parts.nix](python/parts.nix)
- [rust/parts.nix](rust/parts.nix)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page provides a high-level overview of development workflows, the polyglot build system, continuous integration pipelines, testing infrastructure, and contribution guidelines for the `exo` codebase. `exo` spans Python, Rust, Svelte, and Swift, coordinating multiple build tools, dependency managers, and test suites across platforms.

For detailed information, refer to the child pages:
- [Development Environment Setup](#10.1) — Nix flake configuration (`flake.nix`), `devShell`, `uv2nix`, `crane`/`maturin` for `exo_rs`, `treefmt`, and multi-platform support.
- [Build System and Release Process](#10.2) — GitHub Actions CI pipelines (`pipeline.yml`, `build-app.yml`), PyInstaller bundling, macOS Xcode builds, signing/notarization, and DMG packaging.
- [Testing Infrastructure](#10.3) — Unit tests across `src/exo/*/tests/`, integration frameworks, dashboard Vitest suites, and Swift tests.
- [Cluster Testkit and Network Simulation](#10.3.1) — Multi-node cluster orchestration in `src/exo/testkit/` (`cluster.py`, `netsim.py`, `node.py`) and nightly cluster CI.
- [Contributing Guidelines](#10.4) — AI-assistant developer guidelines (`AGENTS.md`, `CLAUDE.md`, `RULES.md`), code style (Ruff, Basedpyright, `swift-format`), and issue/PR templates.

Sources: [flake.nix:1-66](), [.github/workflows/pipeline.yml:1-27](), [pyproject.toml:36-46]()

## Multi-Language Codebase and Build Architecture

`exo` is implemented across four distinct languages, managed via a unified Nix flake development environment and local `justfile` orchestrations.

| Language | Core Components / Paths | Purpose |
|----------|------------------------|---------|
| Python | `src/exo/`, `pyproject.toml` | Core inference engines, Master/Worker orchestration, and FastAPI server. |
| Rust | `rust/exo_rs/`, `rust/networking/` | Performance-critical libp2p swarm networking, discovery, and PyO3 bindings. |
| TypeScript / Svelte | `dashboard/` | Web-based cluster visualization, node management, and chat interface. |
| Swift | `app/EXO/` | Native macOS menu bar application and system integration controllers. |

The following diagram maps high-level development concepts to their concrete code entities in the repository:

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        [NixEnvironment] --> [PythonToolchain]
        [NixEnvironment] --> [RustToolchain]
        [BuildOrchestration] --> [TaskRunner]
    end

    subgraph "CodeEntitySpace"
        [flake.nix] --> [devShells.default]
        [python/parts.nix] --> [exo-rs]
        [rust/parts.nix] --> [exo-rust]
        [justfile] --> [justfmt]
        [pyproject.toml] --> [basedpyright]
    end

    [PythonToolchain] -.-> [flake.nix]
    [RustToolchain] -.-> [rust/parts.nix]
    [TaskRunner] -.-> [justfile]
```

Sources: [flake.nix:144-183](), [rust/parts.nix:83-114](), [python/parts.nix:46-64](), [justfile:1-42]()

### Common Development Commands

The `justfile` provides standard entry points for day-to-day development tasks [justfile:1-49](). For comprehensive setup details, see [Development Environment Setup](#10.1).

- **Formatting**: `just fmt` runs `treefmt` or `nix fmt` across all source files [justfile:6-7]().
- **Linting & Type Checking**: `just lint` (`ruff`) and `just check` (`basedpyright`) validate Python code quality [justfile:9-10](), [justfile:15-16]().
- **Testing**: `just test` executes unit and integration tests via `pytest src` [justfile:12-13]().
- **Rust Rebuild**: `just rust-rebuild` regenerates Python stubs and reinstalls the `exo_rs` package [justfile:24-27]().
- **macOS App**: `just build-app` compiles the dashboard, packages Python assets, and invokes `xcodebuild` [justfile:39-41]().

Sources: [justfile:1-49](), [pyproject.toml:127-143]()

## Build System and Release Process

Continuous integration and delivery are driven by GitHub Actions workflows located in `.github/workflows/` [ .github/workflows/pipeline.yml:1-174](). The pipeline handles matrix builds across `aarch64-darwin`, `x86_64-linux`, and `aarch64-linux` [ .github/workflows/pipeline.yml:15-26](). 

For release artifacts, `pyinstaller` bundling (`packaging/pyinstaller/exo.spec`) packages the Python runtime and static dashboard assets into standalone binaries, while Xcode builds the native macOS application [justfile:35-41]().

The relationship between CI workflows and their execution targets is mapped below:

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        [PipelineTriggers] --> [CrossPlatformBuilds]
        [ClusterScenarios] --> [NightlyValidation]
    end

    subgraph "CodeEntitySpace"
        [.github/workflows/pipeline.yml] --> [ci-pipeline]
        [.github/workflows/pipeline.yml] --> [nix]
        [.github/workflows/pipeline.yml] --> [cluster]
        [packaging/pyinstaller/exo.spec] --> [PyInstallerBundle]
    end

    [CrossPlatformBuilds] -.-> [ci-pipeline]
    [NightlyValidation] -.-> [cluster]
```

Sources: [.github/workflows/pipeline.yml:1-173](), [justfile:35-37]()

For detailed documentation on release signing, notarization, Sparkle auto-updates, and custom MLX builds, see [Build System and Release Process](#10.2).

## Testing Infrastructure and Simulation

Testing spans unit tests across component directories (`src/exo/*/tests/`), API behavioral tests, and an integrated multi-node simulation framework [src/exo/testkit/]() [ .github/workflows/pipeline.yml:167-174]().

- **Unit and Integration Tests**: Executed via `pytest src`, covering individual engine loaders, state application loops, and planner logic [justfile:12-13]().
- **Cluster Testkit**: `src/exo/testkit/` provides utilities (`cluster.py`, `node.py`, `netsim.py`) for spinning up virtual multi-node clusters on a single machine to test consensus, replication, and failover scenarios under simulated network conditions [.github/workflows/pipeline.yml:124-173]().
- **Frontend & Native Tests**: Svelte dashboard components are verified using Vitest, while the macOS application uses XCTest suites.

For deep dives into test harness tooling and network simulation configurations, see [Testing Infrastructure](#10.3) and [Cluster Testkit and Network Simulation](#10.3.1).

Sources: [.github/workflows/pipeline.yml:124-173](), [justfile:12-13]()

## Contributing Guidelines

Contributions to `exo` are guided by repository documents and strict automated quality gates. Developers must adhere to:
- **AI-Assistant Instructions**: `AGENTS.md`, `CLAUDE.md`, and `RULES.md` define conventions for automated tooling and AI agents assisting with the codebase.
- **Code Style & Linting**: Python code must pass Ruff linting and strict `basedpyright` type checks (`pyproject.toml`) [pyproject.toml:127-143](). Swift code formatting is enforced via `swift-format` [flake.nix:128-131]().
- **Git Hooks & Validation**: Local pre-commit formatting is maintained via `treefmt-nix` integration [flake.nix:107-135]().

For complete guidelines on opening issues, pull request workflow, and licensing, see [Contributing Guidelines](#10.4).

Sources: [flake.nix:107-135](), [pyproject.toml:127-143]()

---


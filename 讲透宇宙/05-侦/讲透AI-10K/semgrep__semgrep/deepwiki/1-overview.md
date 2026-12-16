<!-- source: DeepWiki mcp.deepwiki.com · repo semgrep/semgrep · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [changelog.d/uv.changed](changelog.d/uv.changed)
- [cli/Makefile](cli/Makefile)
- [cli/pyproject.toml](cli/pyproject.toml)
- [cli/setup.py](cli/setup.py)
- [cli/src/semgrep/__init__.py](cli/src/semgrep/__init__.py)
- [cli/tests/check-markers](cli/tests/check-markers)
- [cli/uv.lock](cli/uv.lock)
- [dune-project](dune-project)
- [mypy.ini](mypy.ini)
- [perf/bench/dogfood/prep](perf/bench/dogfood/prep)
- [perf/bench/dogfood/semgrep_r_all.yml.gz](perf/bench/dogfood/semgrep_r_all.yml.gz)
- [release_changes.md](release_changes.md)
- [semgrep.opam](semgrep.opam)
- [semgrep.opam.template](semgrep.opam.template)
- [setup.py](setup.py)
- [src/core/Version.ml](src/core/Version.ml)

</details>



Semgrep is a fast, open-source static analysis tool for code scanning that finds bugs, enforces secure guardrails, and detects vulnerabilities. The system employs a **hybrid Python-OCaml architecture**: a Python command-line interface (`pysemgrep`) orchestrates scanning workflows while an OCaml analysis engine (`semgrep-core`) performs computationally intensive pattern matching and dataflow analysis. This architecture enables Semgrep to support 30+ programming languages with high performance while maintaining flexible workflow integration.

This page provides a high-level architectural overview of the Semgrep codebase. For detailed information about specific subsystems:
- Core analysis engine internals: see [Core Architecture](#2)
- Python-OCaml communication: see [Python-OCaml Interop](#3)
- CLI commands and workflow: see [CLI and Commands](#4)
- Build system and packaging: see [Build and Release](#6)

## Product Architecture

Semgrep offers two main product variants that share the same core codebase but provide different feature sets and deployment models.

### Semgrep Community Edition

The open-source version provides local, single-function pattern matching and basic dataflow analysis. This variant is suitable for ad-hoc analysis, security audits, and individual developer use. The Community Edition runs entirely locally and does not require authentication.

### Semgrep AppSec Platform

The platform extends Community Edition with:
1. **Pro Engine**: Cross-file and cross-function analysis with improved dataflow reachability, reducing false positives by ~25% and increasing true positives by ~250%
2. **Centralized Policy Management**: Organization-wide rule deployment and finding triaging through `semgrep.dev`
3. **Supply Chain Scanning**: Dependency vulnerability detection with reachability analysis
4. **Secrets Detection**: Credential scanning with semantic analysis and validation
5. **Assistant (AI)**: Automated finding triage and remediation guidance

The platform integrates with CI/CD systems and provides a web interface at `semgrep.dev` for managing scan results and policies.

```mermaid
graph TB
    subgraph "Community Edition"
        CoreOSS["semgrep-core<br/>(OSS Engine)"]
        CLIOSSS["pysemgrep<br/>(Python CLI)"]
        CLIOSSS -->|spawns subprocess| CoreOSS
    end
    
    subgraph "AppSec Platform"
        CLIPlatform["pysemgrep<br/>(Python CLI)"]
        CorePro["semgrep-core-pro<br/>(Pro Engine)"]
        Platform["Semgrep App<br/>(semgrep.dev)"]
        
        CLIPlatform -->|HTTP API| Platform
        CLIPlatform -->|spawns subprocess| CorePro
        Platform -->|provides rules/policies| CLIPlatform
        Platform -->|stores findings| CLIPlatform
    end
    
    User["Developer"] -->|semgrep scan| CLIOSSS
    User -->|semgrep ci| CLIPlatform
```

**Sources:** [README.md:49-56](), [README.md:129-140]()

### Execution Modes

The system operates in two primary execution modes:

| Mode | Command | Purpose | Platform Integration |
|------|---------|---------|---------------------|
| **Local Scan** | `semgrep scan` | Ad-hoc code analysis during development | Optional (can fetch rules) |
| **CI Scan** | `semgrep ci` | Automated scanning in CI/CD pipelines | Required (uploads findings, applies policies) |

The `semgrep scan` command [cli/src/semgrep/commands/scan.py]() performs standalone analysis with results displayed in the terminal. The `semgrep ci` command [cli/src/semgrep/commands/ci.py]() integrates with version control and the Semgrep App platform, uploading findings and respecting deployment policies.

**Sources:** [README.md:99-124](), [cli/src/semgrep/commands/scan.py](), [cli/src/semgrep/commands/ci.py]()

## Repository Structure

The repository is organized into distinct layers corresponding to the hybrid architecture:

```mermaid
graph LR
    subgraph "Python Layer (cli/)"
        PythonSrc["src/semgrep/<br/>CLI implementation"]
        PythonTests["tests/<br/>E2E and unit tests"]
        PythonBin["src/semgrep/bin/<br/>semgrep-core binaries"]
    end
    
    subgraph "OCaml Layer (src/)"
        CoreScan["core_scan/<br/>Scan orchestration"]
        Matching["matching/<br/>Pattern matching"]
        Tainting["tainting/<br/>Dataflow analysis"]
        Parsing["parsing/<br/>Rule parsing"]
    end
    
    subgraph "Language Support (languages/)"
        Parsers["*/tree-sitter/<br/>Language parsers"]
        Generic["*/generic/<br/>AST conversion"]
    end
    
    subgraph "Supporting Libraries (libs/)"
        TreeSitter["ocaml-tree-sitter-core/<br/>Parser runtime"]
        Interfaces["semgrep-interfaces/<br/>ATD type definitions"]
    end
    
    PythonSrc -->|invokes| PythonBin
    PythonBin -.bundled from.-> CoreScan
    CoreScan --> Matching
    CoreScan --> Tainting
    CoreScan --> Parsing
    Matching --> Parsers
    Parsers --> TreeSitter
    PythonSrc --> Interfaces
    CoreScan --> Interfaces
```

### Key Directories

| Path | Purpose | Primary Language |
|------|---------|------------------|
| `cli/` | Python CLI implementation, entry points, workflow orchestration | Python |
| `src/` | OCaml analysis engine, pattern matching, dataflow analysis | OCaml |
| `languages/` | Tree-sitter parsers and AST converters for 30+ languages | OCaml |
| `libs/` | Vendored dependencies (tree-sitter runtime, type definitions) | OCaml/C |
| `interfaces/` | Shared type definitions (ATD schemas) for Python-OCaml communication | ATD |
| `tests/` | Core engine tests, pattern matching test suites | OCaml |
| `cli/tests/` | CLI integration tests, E2E test suites, QA tests | Python |
| `scripts/` | Build automation, release management, benchmarking | Bash/Python |

**Sources:** [Makefile:48-60](), [dune-project:1-603]()

## Version Management

Version synchronization across the hybrid codebase is critical for releases. The version number is maintained in multiple locations:

```mermaid
graph TD
    Version["Current Version<br/>1.149.0"]
    
    Version --> PythonInit["cli/src/semgrep/__init__.py<br/>__VERSION__ = '1.149.0'"]
    Version --> OCamlVersion["src/core/Version.ml<br/>let version = '1.149.0'"]
    Version --> PyProject["cli/pyproject.toml<br/>[project] version = '1.149.0'"]
    Version --> SetupPy["setup.py<br/>install_requires=['semgrep==1.149.0']"]
    Version --> Changelog["CHANGELOG.md<br/>## [1.149.0] - 2026-01-21"]
    
    BumpScript["scripts/release/bump"] -.updates.-> PythonInit
    BumpScript -.updates.-> OCamlVersion
    BumpScript -.updates.-> PyProject
    BumpScript -.updates.-> SetupPy
    BumpScript -.updates.-> Changelog
```

The version string appears in:
- **Python package**: [cli/src/semgrep/__init__.py:13]() defines `__VERSION__`
- **OCaml core**: [src/core/Version.ml:18]() defines `version`
- **PyPI metadata**: [cli/pyproject.toml:18]() specifies package version
- **Pre-commit stub**: [setup.py:20-21]() pins pre-commit to specific version
- **Changelog**: [CHANGELOG.md:9]() documents release notes

The [scripts/release/bump]() script synchronizes these versions during release preparation. This script is invoked by the [.github/workflows/start-release.yml]() GitHub Action.

**Sources:** [cli/src/semgrep/__init__.py:13](), [src/core/Version.ml:18](), [cli/pyproject.toml:18](), [setup.py:20-21](), [Makefile:327-328]()

## Core Technologies and Dependencies

### OCaml Stack

The analysis engine is built with:
- **OCaml 5.3.0**: Custom compiler fork with ThreadSanitizer support [semgrep.opam:122]()
- **Dune 3.20**: Build system [dune-project:1]()
- **Tree-sitter**: Parser generator runtime [semgrep.opam:22-23]()
- **OPAM**: Package manager with platform-specific lockfiles [opam-lockfiles/*.locked]()

Key OCaml libraries:
- `menhir` (20230608): Parser generator [semgrep.opam:21]()
- `pcre`/`pcre2`: Regular expression engines [semgrep.opam:58-59]()
- `cmdliner`: Command-line argument parsing [semgrep.opam:47]()
- `yojson`/`atdgen`: JSON serialization with ATD schemas [semgrep.opam:42-43]()
- `lwt`/`eio`: Concurrent I/O libraries [semgrep.opam:85-90]()

**Sources:** [semgrep.opam:17-92](), [dune-project:1-20]()

### Python Stack

The CLI layer uses:
- **Python 3.10+**: Minimum supported version [cli/pyproject.toml:21]()
- **Click 8.1**: Command-line interface framework [cli/pyproject.toml:57]()
- **Requests 2.22**: HTTP client for platform API [cli/pyproject.toml:70]()
- **Rich 13.5**: Terminal formatting and progress bars [cli/pyproject.toml:71]()
- **OpenTelemetry**: Distributed tracing [cli/pyproject.toml:63-67]()

Package management has migrated from Pipenv to `uv` [changelog.d/uv.changed:1-2]() for faster dependency resolution and lock file management [cli/uv.lock]().

**Sources:** [cli/pyproject.toml:21-79](), [cli/uv.lock:1-10]()

## Build System Overview

The build process coordinates OCaml and Python compilation across multiple platforms:

```mermaid
graph TB
    subgraph "Build Orchestration"
        Makefile["Makefile<br/>Top-level targets"]
        DuneProject["dune-project<br/>OCaml package definitions"]
        SetupPy["cli/setup.py<br/>Python wheel builder"]
    end
    
    subgraph "OCaml Build"
        Dune["dune build<br/>Compiles semgrep-core"]
        OpamInstall["make install-opam-deps<br/>Installs dependencies"]
        TreeSitterCfg["libs/ocaml-tree-sitter-core/<br/>configure"]
        
        OpamInstall --> Dune
        TreeSitterCfg --> Dune
    end
    
    subgraph "Python Build"
        UVSync["uv sync<br/>Installs Python deps"]
        CopyCore["make copy-core-for-cli<br/>Bundles semgrep-core"]
        WheelBuild["python setup.py bdist_wheel<br/>Creates .whl"]
        
        CopyCore --> WheelBuild
        UVSync --> WheelBuild
    end
    
    subgraph "Docker Build"
        DockerOCaml["FROM alpine:3.23<br/>Build semgrep-core"]
        DockerPython["FROM alpine:3.23<br/>Install pysemgrep"]
        
        DockerOCaml -->|COPY binary| DockerPython
    end
    
    Makefile --> Dune
    Makefile --> CopyCore
    Makefile --> DockerOCaml
```

### Build Targets

Primary Makefile targets [Makefile:81-144]():

| Target | Purpose | Output |
|--------|---------|--------|
| `make core` | Compile OCaml analysis engine | `bin/semgrep-core`, `bin/osemgrep` |
| `make copy-core-for-cli` | Copy binaries to Python package | `cli/src/semgrep/bin/semgrep-core` |
| `make all` | Full build (OCaml + Python) | Ready-to-run system |
| `make install` | Install to system Python | Installs via pip |
| `make build-docker` | Build Docker image | `semgrep:latest` |

The Docker build uses a multi-stage process [Dockerfile:1-438]():
1. **Stage 1**: Build static `semgrep-core` binary on Alpine Linux with OPAM
2. **Stage 2**: Copy binary to fresh Alpine image, install Python CLI
3. **Stage 3** (optional): Pre-install semgrep-pro for faster CI scans

**Sources:** [Makefile:81-144](), [Dockerfile:1-438](), [cli/setup.py:1-74]()

## Entry Points

The system provides multiple entry points for different use cases:

### Command-Line Interface

```mermaid
graph LR
    subgraph "Console Scripts"
        SemgrepEntry["semgrep<br/>cli/src/semgrep/console_scripts/entrypoint.py"]
        PysemgrepEntry["pysemgrep<br/>cli/src/semgrep/console_scripts/pysemgrep.py"]
    end
    
    subgraph "CLI Dispatcher"
        CLIMain["cli/src/semgrep/cli.py<br/>cli() function"]
        Commands["cli/src/semgrep/commands/<br/>scan.py, ci.py, login.py, etc."]
    end
    
    subgraph "Core Binaries"
        SemgrepCore["bin/semgrep-core<br/>(OCaml Main.exe)"]
        Osemgrep["bin/osemgrep<br/>(symlink to semgrep-core)"]
    end
    
    SemgrepEntry --> CLIMain
    PysemgrepEntry --> CLIMain
    CLIMain --> Commands
    Commands -->|subprocess.run| SemgrepCore
    Commands -->|RPC protocol| Osemgrep
```

Installed via `pip install semgrep`, the package defines two console scripts [cli/pyproject.toml:122-124]():
- `semgrep`: Primary user-facing command
- `pysemgrep`: Explicit Python CLI (useful when troubleshooting)

Both invoke the same entry point [cli/src/semgrep/console_scripts/entrypoint.py]() which dispatches to command handlers in [cli/src/semgrep/commands/]().

### Docker Execution

The Docker image [Dockerfile:270-308]() sets `CMD ["semgrep", "--help"]` as the default command, allowing:
- `docker run semgrep/semgrep` - Show help
- `docker run semgrep/semgrep semgrep scan` - Run scan
- `docker run -it semgrep/semgrep /bin/bash` - Interactive shell

The `SEMGREP_IN_DOCKER=1` environment variable [Dockerfile:264-265]() enables Docker-specific behavior in the CLI.

**Sources:** [cli/pyproject.toml:122-124](), [Dockerfile:270-308](), [cli/src/semgrep/console_scripts/entrypoint.py]()

## Testing Infrastructure

The testing system spans multiple layers:

```mermaid
graph TB
    subgraph "OCaml Tests"
        UnitEngine["src/engine/tests/Unit_engine.ml<br/>Pattern matching unit tests"]
        CoreE2E["interfaces/semgrep_interfaces/test<br/>Core-to-CLI interface tests"]
        TestExe["test.exe<br/>Test runner (Testo framework)"]
        
        UnitEngine --> TestExe
        CoreE2E --> TestExe
    end
    
    subgraph "Python Tests"
        E2EDefault["cli/tests/default/e2e/<br/>End-to-end CLI tests"]
        E2EOther["cli/tests/default/e2e-other/<br/>Additional E2E tests"]
        QATests["cli/tests/qa/<br/>Public repo scans"]
        PytestRunner["pytest<br/>Test runner"]
        
        E2EDefault --> PytestRunner
        E2EOther --> PytestRunner
        QATests --> PytestRunner
    end
    
    subgraph "CI Workflows"
        TestsYml[".github/workflows/tests.yml<br/>Main test orchestration"]
        TestsJsonnet[".github/workflows/libs/tests.libsonnet<br/>Test matrix generation"]
        CircleCI[".circleci/config.yml<br/>Dogfooding & benchmarks"]
        
        TestsJsonnet --> TestsYml
    end
    
    TestsYml --> TestExe
    TestsYml --> PytestRunner
    CircleCI --> PytestRunner
```

### Test Categories

Python tests use pytest markers [cli/pyproject.toml:153-162]() to categorize by duration:
- `@pytest.mark.quick`: < 100ms tests, run first during development
- `@pytest.mark.kinda_slow`: < 2s tests, run second
- `@pytest.mark.slow`: > 2s tests, run last
- `@pytest.mark.osemfail`: Known failures with `osemgrep` (OCaml CLI)
- `@pytest.mark.pysemfail`: Known failures with `pysemgrep` (Python CLI)

The [cli/tests/check-markers]() script enforces that all tests are categorized.

### Test Execution Targets

Key make targets for testing [cli/Makefile:45-176]():

| Target | Scope | Typical Duration |
|--------|-------|------------------|
| `make test` | Full Python test suite | ~11 minutes |
| `make test-dev` | Categorized tests (quick → slow) | Fails faster |
| `make e2e` | End-to-end tests only | ~2 minutes |
| `make osempass` | Tests passing with osemgrep | Validates OCaml CLI |
| `make core-test` | OCaml engine tests | ~5 minutes |

**Sources:** [cli/Makefile:45-176](), [cli/pyproject.toml:153-162](), [Makefile:151-195](), [cli/tests/check-markers]()

## Development Workflow

### Initial Setup

```mermaid
graph LR
    Developer["Developer"] -->|1| Setup["make setup<br/>Install dependencies"]
    Setup -->|2| Build["make all<br/>Build OCaml + Python"]
    Build -->|3| Test["make test<br/>Run test suite"]
    Test -->|4| PreCommit["pre-commit install<br/>Setup hooks"]
    
    Setup --> OpamSwitch["opam switch create 5.3.0<br/>Setup OCaml environment"]
    Setup --> TreeSitterLib["libs/ocaml-tree-sitter-core/configure<br/>Build parser runtime"]
    Setup --> UVInstall["cd cli && uv sync<br/>Install Python deps"]
```

The [Makefile:379-390]() provides setup targets:
- `make setup`: Install all build dependencies
- `make dev-setup`: Additionally install optional development tools

The [.pre-commit-config.yaml]() configures pre-commit hooks for:
- Code formatting: `black`, `ocamlformat`
- Type checking: `mypy`
- Linting: `flake8`, `shellcheck`, `hadolint`
- Dogfooding: Running Semgrep on itself

**Sources:** [Makefile:379-390](), [.pre-commit-config.yaml:1-311]()

### Rapid Development Loop

For core engine development:
```bash
make core                    # Rebuild semgrep-core
make copy-core-for-cli       # Update CLI bundle
./bin/semgrep-core -version  # Test binary directly
```

For CLI development:
```bash
cd cli
uv sync                      # Update dependencies
uv run pytest tests/...      # Run specific tests
PYTEST_USE_OSEMGREP=true ... # Test with OCaml CLI
```

The [Makefile:428-432]() defines `make dev` as a convenient shortcut combining `make core` and `make copy-core-for-cli`.

**Sources:** [Makefile:95-110](), [Makefile:428-432](), [cli/Makefile:52-54]()

## Metrics and Telemetry

Semgrep collects pseudonymous usage metrics when enabled:

```mermaid
graph TB
    subgraph "Python Metrics"
        MetricsPy["cli/src/semgrep/metrics.py<br/>Metrics collection"]
        State["cli/src/semgrep/state.py<br/>MetricsState enum"]
    end
    
    subgraph "OCaml Metrics"
        MetricsML["src/osemgrep/core/Metrics_.ml<br/>Core metrics"]
    end
    
    subgraph "Collection Decision"
        MetricsOff["--metrics=off<br/>Disabled by flag"]
        MetricsAuto["--metrics=auto<br/>Enabled when logged in"]
        MetricsOn["--metrics=on<br/>Always enabled"]
        
        MetricsAuto -.default.-> MetricsAuto
    end
    
    subgraph "Backend"
        MetricsEndpoint["metrics.semgrep.dev<br/>Telemetry ingestion"]
    end
    
    MetricsPy --> MetricsEndpoint
    MetricsML --> MetricsEndpoint
    
    State --> MetricsOff
    State --> MetricsAuto
    State --> MetricsOn
```

Metrics behavior [README.md:186-194]():
- **Registry rules** (`--config=p/ci`): Sends pseudonymous metrics by default
- **Local rules** (`--config=xyz.yml`): Sends metrics only when logged in
- **Opt-out**: Use `--metrics=off` flag

The collected data excludes:
- Source code content
- Rule patterns
- Finding details
- File paths (only file counts and language distribution)

**Sources:** [README.md:186-194](), [cli/src/semgrep/metrics.py](), [src/osemgrep/core/Metrics_.ml]()

---


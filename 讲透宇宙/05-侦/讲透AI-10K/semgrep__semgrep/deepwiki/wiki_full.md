# Page: Overview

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

# Page: Product Architecture

# Product Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cli/src/semgrep/app/auth.py](cli/src/semgrep/app/auth.py)
- [cli/src/semgrep/app/scans.py](cli/src/semgrep/app/scans.py)
- [cli/src/semgrep/app/session.py](cli/src/semgrep/app/session.py)
- [cli/src/semgrep/commands/ci.py](cli/src/semgrep/commands/ci.py)
- [cli/src/semgrep/commands/scan.py](cli/src/semgrep/commands/scan.py)
- [cli/src/semgrep/config_resolver.py](cli/src/semgrep/config_resolver.py)
- [cli/src/semgrep/constants.py](cli/src/semgrep/constants.py)
- [cli/src/semgrep/core_runner.py](cli/src/semgrep/core_runner.py)
- [cli/src/semgrep/rule_lang.py](cli/src/semgrep/rule_lang.py)
- [cli/src/semgrep/run_scan.py](cli/src/semgrep/run_scan.py)
- [cli/src/semgrep/state.py](cli/src/semgrep/state.py)
- [cli/src/semgrep/util.py](cli/src/semgrep/util.py)
- [cli/tests/default/unit/test_util.py](cli/tests/default/unit/test_util.py)
- [cli/tests/default/unit/test_yaml_parsing.py](cli/tests/default/unit/test_yaml_parsing.py)
- [mypy.ini](mypy.ini)
- [perf/bench/dogfood/prep](perf/bench/dogfood/prep)
- [perf/bench/dogfood/semgrep_r_all.yml.gz](perf/bench/dogfood/semgrep_r_all.yml.gz)
- [src/osemgrep/cli_ci/Ci_CLI.ml](src/osemgrep/cli_ci/Ci_CLI.ml)
- [src/osemgrep/cli_scan/Scan_CLI.ml](src/osemgrep/cli_scan/Scan_CLI.ml)
- [src/osemgrep/cli_scan/Scan_CLI.mli](src/osemgrep/cli_scan/Scan_CLI.mli)
- [src/osemgrep/core/CLI_common.ml](src/osemgrep/core/CLI_common.ml)
- [src/osemgrep/core/CLI_common.mli](src/osemgrep/core/CLI_common.mli)

</details>



## Purpose and Scope

This document describes the relationship between Semgrep Community Edition and the Semgrep AppSec Platform, explains the distinction between the OSS and Pro engines, and outlines how local scans differ from CI/CD scans. For information about the codebase structure, see [Repository Structure](#1.2). For technical details about the core engine, see [Core Architecture](#2).

## Product Tiers

Semgrep is distributed in two primary tiers: **Community Edition** (open-source) and the **AppSec Platform** (commercial offering with free and paid tiers).

### Community Edition

Community Edition consists of the OSS engine (`semgrep-core`) and Python CLI (`pysemgrep`). It provides:
- Pattern-based code search across 30+ languages
- Local scanning without uploading code
- Single-function and single-file analysis scope
- Community rules from the Semgrep Registry

The OSS engine is suitable for ad-hoc searches and situations with high tolerance for false positives, such as security audits or pentesting.

### AppSec Platform

The AppSec Platform adds enterprise features on top of Community Edition:
- **Pro Engine**: Advanced analysis capabilities (cross-file, cross-function, dataflow reachability)
- **Pro Rules**: 20,000+ proprietary rules maintained by Semgrep's security research team
- **Semgrep Assistant**: AI-powered triage and remediation guidance
- **Platform Integration**: Centralized policy management, finding triage, CI/CD orchestration
- **Product Offerings**: Code (SAST), Supply Chain (SCA), Secrets scanning

According to [README.md:51](), the Pro Engine reduces false positives by 25% and increases detected true positives by 250% compared to OSS.

**Sources**: [README.md:49-56](), [README.md:130-141]()

## Engine Types

```mermaid
graph TB
    subgraph "Engine Type Hierarchy"
        OSS["OSS Engine<br/>Single-function analysis<br/>Local pattern matching"]
        ProLang["PRO_LANG<br/>+ Pro languages<br/>(Apex, C#, Elixir)"]
        ProIntra["PRO_INTRAFILE<br/>+ Intra-procedural taint<br/>+ Path sensitivity option"]
        ProInter["PRO_INTERFILE<br/>+ Cross-file analysis<br/>+ Full dataflow"]
    end
    
    OSS --> ProLang
    ProLang --> ProIntra
    ProIntra --> ProInter
    
    style OSS fill:#f9f9f9
    style ProLang fill:#f0f0f0
    style ProIntra fill:#e8e8e8
    style ProInter fill:#e0e0e0
```

**Diagram: Engine Type Progression**

The engine type determines analysis capabilities and is selected via CLI flags or automatically based on authentication and products enabled:

| Engine Type | Flag | Capabilities |
|-------------|------|--------------|
| `OSS` | `--oss-only` | Open-source engine only, single-function analysis |
| `PRO_LANG` | `--pro-languages` | Adds support for Apex, C#, Elixir |
| `PRO_INTRAFILE` | `--pro-intrafile` | Adds intra-procedural taint analysis, optional path sensitivity |
| `PRO_INTERFILE` | `--pro` | Full Pro capabilities including cross-file analysis |

The engine type is determined by `EngineType.decide_engine_type()` which considers:
- Explicit user flags (`--pro`, `--oss-only`, etc.)
- Login status and token validity
- Products enabled in the deployment configuration
- Scan mode (CI vs local)
- Whether secrets scanning is requested

**Sources**: [src/osemgrep/cli_scan/Scan_CLI.ml:738-783](), [cli/src/semgrep/commands/scan.py:393-420](), [README.md:119]()

## Scan Modes

Semgrep operates in two distinct modes with different authentication requirements and behavior:

### Local Scan Mode (`semgrep scan`)

```mermaid
sequenceDiagram
    participant User
    participant CLI as "pysemgrep scan"
    participant Core as "semgrep-core"
    participant Registry as "semgrep.dev<br/>(optional)"
    
    User->>CLI: "semgrep scan --config=p/python"
    
    alt Logged In
        CLI->>Registry: GET rules<br/>Authorization: Bearer token
        Registry-->>CLI: Rules + Pro rules
    else Not Logged In
        CLI->>Registry: GET rules (anonymous)
        Registry-->>CLI: Community rules only
    end
    
    CLI->>Core: Invoke with rules
    Core->>Core: Analyze files locally
    Core-->>CLI: Findings (JSON)
    CLI->>User: Display results
    
    Note over CLI,Registry: No findings uploaded<br/>Code stays local
```

**Diagram: Local Scan Flow**

Local scans are intended for development and testing:
- Can run without authentication (`semgrep scan --config=...`)
- Code never leaves the local machine
- Results displayed locally only
- Supports both OSS and Pro engines (if logged in)
- Metrics sent only if explicitly enabled or using registry config

**Sources**: [cli/src/semgrep/commands/scan.py:669-850](), [src/osemgrep/cli_scan/Scan_CLI.ml:45-78]()

### CI Scan Mode (`semgrep ci`)

```mermaid
sequenceDiagram
    participant CI as "CI Environment"
    participant CLI as "pysemgrep ci"
    participant Platform as "Semgrep App<br/>semgrep.dev"
    participant Core as "semgrep-core"
    
    CI->>CLI: "semgrep ci"<br/>SEMGREP_APP_TOKEN set
    
    CLI->>Platform: POST /api/cli/scans<br/>start_scan()
    Platform-->>CLI: scan_id, deployment config,<br/>rules, ignore patterns
    
    CLI->>Core: Execute scan with rules
    Core-->>CLI: Findings
    
    CLI->>CLI: Post-process findings<br/>(nosemgrep, autofix)
    
    CLI->>Platform: POST /api/agent/scans/{id}/complete<br/>Upload findings
    Platform-->>CLI: app_block_override,<br/>exit code
    
    CLI->>CI: Exit with code
    
    Note over CLI,Platform: Findings stored in platform<br/>Code stays local
```

**Diagram: CI Scan Flow**

CI scans integrate with the AppSec Platform:
- **Requires authentication** via `SEMGREP_APP_TOKEN` or `semgrep login`
- Cannot specify `--config` (rules come from platform)
- Findings uploaded to platform for triage and tracking
- Platform controls which rules run via deployment configuration
- Exit code influenced by platform's `app_block_override`
- Supports deployment-specific ignore patterns
- Differential scanning with merge base detection

The `ScanHandler` class ([cli/src/semgrep/app/scans.py:85-323]()) manages all platform communication including:
- `start_scan()`: Initialize scan, receive configuration
- `report_findings()`: Upload results and dependencies
- `report_failure()`: Report errors to platform

**Sources**: [cli/src/semgrep/commands/ci.py:220-833](), [cli/src/semgrep/app/scans.py:85-586](), [src/osemgrep/cli_ci/Ci_CLI.ml:51-72]()

## Authentication and Platform Integration

```mermaid
graph TB
    subgraph "Authentication States"
        NotLoggedIn["Not Logged In<br/>No token"]
        LoggedIn["Logged In<br/>SEMGREP_APP_TOKEN"]
    end
    
    subgraph "Available Features"
        OSSRules["Community Rules<br/>(Registry)"]
        ProRules["Pro Rules<br/>(20k+ rules)"]
        ProEngine["Pro Engine Access"]
        PlatformFeatures["Platform Features<br/>(triage, policies, assistant)"]
    end
    
    subgraph "Commands"
        ScanLocal["semgrep scan"]
        ScanCI["semgrep ci"]
    end
    
    NotLoggedIn -.->|allowed| ScanLocal
    NotLoggedIn -->|allowed| OSSRules
    NotLoggedIn -.->|blocked| ScanCI
    
    LoggedIn -->|allowed| ScanLocal
    LoggedIn -->|allowed| ScanCI
    LoggedIn -->|grants| ProRules
    LoggedIn -->|grants| ProEngine
    LoggedIn -->|grants| PlatformFeatures
```

**Diagram: Authentication and Feature Access**

### Login Process

Users authenticate via `semgrep login`:
1. CLI opens browser to platform login page
2. User authenticates via web UI
3. Platform generates and returns API token
4. Token stored in `~/.semgrep/settings.yml`
5. Token included as `Authorization: Bearer` header in requests

The `AppSession` class ([cli/src/semgrep/app/session.py:126-193]()) manages authenticated requests with automatic token injection and retry logic.

### Token Validation

When `semgrep ci` starts, it:
1. Reads token from environment (`SEMGREP_APP_TOKEN`) or settings file
2. Calls `POST /api/cli/scans` to validate token and start scan
3. Receives `DeploymentConfig` confirming token validity
4. If token invalid, exits with code `INVALID_API_KEY_EXIT_CODE` (13)

**Sources**: [cli/src/semgrep/app/auth.py:26-60](), [cli/src/semgrep/app/session.py:126-193](), [cli/src/semgrep/commands/ci.py:384-419]()

## Product Offerings

The AppSec Platform provides three primary products that can be enabled independently:

### Product Matrix

| Product | CLI Flag | Purpose | Requires |
|---------|----------|---------|----------|
| **Code (SAST)** | `--code` | Static application security testing | Pro Engine |
| **Supply Chain (SCA)** | `--supply-chain` | Dependency vulnerability scanning | Pro Engine |
| **Secrets** | `--secrets` | Credential and secret detection | Pro Engine + validation |

Products are requested in CI mode via flags or determined by platform deployment configuration:

```python
# From cli/src/semgrep/commands/ci.py:508-526
if code:
    scan_handler.scan_metadata.requested_products.append(
        out.Product(out.SAST())
    )
if supply_chain:
    scan_handler.scan_metadata.requested_products.append(
        out.Product(out.SCA())
    )
if run_secrets_flag:
    scan_handler.scan_metadata.requested_products.append(
        out.Product(out.Secrets())
    )
```

The platform responds with `enabled_products` list in `ScanResponse`, which may differ from requested products based on deployment settings.

**Sources**: [cli/src/semgrep/commands/ci.py:508-526](), [cli/src/semgrep/app/scans.py:315-322](), [README.md:64-70]()

### Secrets Product

Secrets scanning has additional requirements:
- Requires Pro Engine (incompatible with `--oss-only`)
- Optional validation against real services
- Can scan git history with `--historical-secrets`
- Validation can be disabled with `--no-secrets-validation`
- Untrusted validators require explicit `--allow-untrusted-validators`

The `--secrets` flag in `semgrep scan` is primarily for testing; production secrets scanning happens through `semgrep ci` with platform-provided rules.

**Sources**: [cli/src/semgrep/commands/ci.py:586-603](), [src/osemgrep/cli_scan/Scan_CLI.ml:705-736]()

### Supply Chain Product

Supply Chain scanning analyzes lockfiles and manifests to detect vulnerable dependencies:
- Supports 12 languages across 15 package managers
- Can perform reachability analysis (determines if vulnerable code is actually used)
- Transitive reachability controlled by `--x-enable-transitive-reachability`
- May perform lockfile-less builds with `--allow-local-builds`

**Sources**: [README.md:68-71](), [cli/src/semgrep/commands/scan.py:439-456]()

## Configuration Flow

```mermaid
graph LR
    subgraph "Local Scan Config"
        LocalFlags["CLI Flags<br/>--config, --pattern"]
        LocalFiles["Local YAML Files"]
        Registry["Registry URLs<br/>p/python, r2c"]
    end
    
    subgraph "CI Scan Config"
        PlatformRules["Platform-Provided Rules<br/>From deployment config"]
        PlatformIgnores["Ignore Patterns<br/>Per-product excludes"]
        PlatformSettings["Engine Params<br/>autofix, deepsemgrep, etc."]
    end
    
    subgraph "Resolved Config"
        RulesSource["Rules"]
        TargetFilters["Target Filters"]
        EngineConfig["Engine Configuration"]
    end
    
    LocalFlags --> RulesSource
    LocalFiles --> RulesSource
    Registry --> RulesSource
    
    PlatformRules --> RulesSource
    PlatformIgnores --> TargetFilters
    PlatformSettings --> EngineConfig
    
    style LocalFlags fill:#f9f9f9
    style LocalFiles fill:#f9f9f9
    style Registry fill:#f9f9f9
    style PlatformRules fill:#e8e8e8
    style PlatformIgnores fill:#e8e8e8
    style PlatformSettings fill:#e8e8e8
```

**Diagram: Configuration Resolution**

### Local Scan Configuration

The `ConfigLoader` class ([cli/src/semgrep/config_resolver.py:104-326]()) resolves configuration in local scans:
- Recognizes registry IDs (`p/python`, `r/all`, etc.)
- Downloads from URLs (including `semgrep.dev`)
- Loads from local files and directories
- Supports `--config=auto` for automatic rule selection

### CI Scan Configuration

In CI mode, configuration comes from the platform via `ScanResponse`:
- `config.rules`: Rule definitions (JSON)
- `engine_params.product_ignored_files`: Per-product ignore patterns
- `engine_params.autofix`: Whether to apply autofixes
- `engine_params.deepsemgrep`: Advanced analysis settings
- `config.triage_ignored_syntactic_ids`: Pre-triaged finding IDs

The scan cannot override these with `--config` (command exits with error if both are specified).

**Sources**: [cli/src/semgrep/config_resolver.py:104-326](), [cli/src/semgrep/app/scans.py:298-331](), [cli/src/semgrep/commands/ci.py:385-399]()

## Deployment Configuration

The platform provides deployment-specific settings via `ScanResponse.engine_params`:

| Setting | Property | Purpose |
|---------|----------|---------|
| `autofix` | `scan_handler.autofix` | Apply autofixes to findings |
| `path_to_transitivity` | `scan_handler.ptt_enabled` | Generate dependency graphs |
| `transitive_reachability_enabled` | `scan_handler.transitive_reachability_enabled` | Analyze transitive dependencies |
| `symbol_analysis` | `scan_handler.symbol_analysis` | Collect symbol information |
| `always_suppress_errors` | `scan_handler.always_suppress_errors` | Force error suppression |
| `historical_config` | `scan_handler.historical_config` | Git history scanning config |

These settings are exposed as properties on the `ScanHandler` instance and override CLI flags in most cases.

**Sources**: [cli/src/semgrep/app/scans.py:122-331]()

## Metrics and Telemetry

Both scan modes collect metrics, but with different policies:

### Local Scan Metrics
- Controlled by `--metrics` flag (auto/on/off)
- Default: `auto` (sent only when using registry config or logged in)
- Can be disabled with `SEMGREP_SEND_METRICS=off`
- Sent to `metrics.semgrep.dev`

### CI Scan Metrics
- Always collected (part of platform integration)
- Sent during `report_findings()`
- Includes rule execution counts, parse rates, target counts
- Used for usage-based billing and analytics

The `Metrics` class tracks features used, rules executed, findings generated, and performance data. Both Python and OCaml layers collect metrics that converge at the metrics endpoint.

**Sources**: [cli/src/semgrep/metrics.py:150-450](), [src/osemgrep/core/Metrics_.ml:150-450](), [README.md:186-194]()

## Summary

Semgrep's product architecture provides flexibility across different use cases:

- **Community Edition** users get free, open-source scanning with community rules
- **Platform users** gain Pro Engine access, proprietary rules, and enterprise features
- **Local scans** (`semgrep scan`) support development workflows without platform dependency
- **CI scans** (`semgrep ci`) integrate with platform for centralized policy enforcement
- **Authentication** is optional for local use but required for CI and Pro features
- **Products** (Code/SCA/Secrets) can be enabled independently based on security needs

The architecture maintains code privacy (analysis is always local) while enabling optional cloud features for teams that need centralized management.

**Sources**: [README.md:45-150](), [cli/src/semgrep/commands/ci.py:1-1000](), [cli/src/semgrep/commands/scan.py:1-850]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [changelog.d/uv.changed](changelog.d/uv.changed)
- [cli/Makefile](cli/Makefile)
- [cli/pyproject.toml](cli/pyproject.toml)
- [cli/setup.py](cli/setup.py)
- [cli/src/semgrep/__init__.py](cli/src/semgrep/__init__.py)
- [cli/tests/check-markers](cli/tests/check-markers)
- [cli/uv.lock](cli/uv.lock)
- [dune-project](dune-project)
- [release_changes.md](release_changes.md)
- [semgrep.opam](semgrep.opam)
- [semgrep.opam.template](semgrep.opam.template)
- [setup.py](setup.py)
- [src/core/Version.ml](src/core/Version.ml)

</details>



This page describes the physical organization of the Semgrep repository, including the location of major components, build artifacts, and supporting files. For information about the product architecture and how the components interact at runtime, see [Product Architecture](#1.1). For build system details, see [Build and Release](#6).

## Repository Layout

The Semgrep repository follows a multi-language monorepo structure with clear separation between the OCaml analysis engine and Python CLI wrapper:

```mermaid
graph TB
    Root["Repository Root"]
    
    Root --> Src["src/<br/>OCaml core engine"]
    Root --> Cli["cli/<br/>Python CLI (pysemgrep)"]
    Root --> Languages["languages/<br/>Tree-sitter parsers"]
    Root --> Libs["libs/<br/>Vendored libraries"]
    Root --> Tests["tests/<br/>Core OCaml tests"]
    Root --> Scripts["scripts/<br/>Build & release scripts"]
    Root --> Interfaces["interfaces/<br/>Shared type definitions"]
    Root --> BuildFiles["Build Configuration<br/>Makefile, dune-project, setup.py"]
    
    Src --> CoreScan["src/core_scan/<br/>Core_scan.ml"]
    Src --> Matching["src/matching/<br/>Match_patterns.ml"]
    Src --> Tainting["src/tainting/<br/>Dataflow_tainting.ml"]
    Src --> Main["src/main/<br/>Main.exe"]
    
    Cli --> Commands["cli/src/semgrep/commands/<br/>scan.py, ci.py"]
    Cli --> RPC["cli/src/semgrep/rpc.py"]
    Cli --> BinDir["cli/src/semgrep/bin/<br/>semgrep-core binary"]
    Cli --> CliTests["cli/tests/<br/>Python test suite"]
    
    Languages --> TreeSitter["languages/*/tree-sitter/<br/>Parser implementations"]
    
    Libs --> OTS["libs/ocaml-tree-sitter-core/<br/>Tree-sitter runtime"]
    Libs --> SemgrepInterfaces["libs/semgrep-interfaces/<br/>ATD schemas"]
```

**Sources:** [Makefile:46-60](), [Dockerfile:45-54](), [dune-project:1-603]()

## Top-Level Directories

| Directory | Language | Purpose | Key Contents |
|-----------|----------|---------|--------------|
| `src/` | OCaml | Core analysis engine | Pattern matching, taint analysis, parsers, output formatting |
| `cli/` | Python | CLI wrapper and orchestration | Command handlers, RPC client, output formatting, test suite |
| `languages/` | OCaml | Language-specific parsers | Tree-sitter bindings for 35+ languages |
| `libs/` | OCaml | Vendored dependencies | `ocaml-tree-sitter-core`, `semgrep-interfaces`, `pcre2`, `testo` |
| `tests/` | OCaml | Core engine tests | Unit tests, snapshot tests, E2E tests |
| `scripts/` | Bash/Python | Build and release automation | Version bumping, wheel building, performance benchmarks |
| `interfaces/` | ATD | Cross-language schemas | Type definitions for Python-OCaml communication |
| `perf/` | Scripts | Performance benchmarks | Benchmark suite for regression detection |

**Sources:** [Makefile:46-60](), [Dockerfile:45-54](), [dune-project:1-603]()

## OCaml Core Engine (`src/`)

The `src/` directory contains the OCaml-based analysis engine that performs the computationally intensive work:

```mermaid
graph TB
    SrcRoot["src/"]
    
    SrcRoot --> CoreScan["core_scan/<br/>Core_scan.ml<br/>Scan orchestration"]
    SrcRoot --> Matching["matching/<br/>Match_patterns.ml<br/>AST pattern matching"]
    SrcRoot --> Tainting["tainting/<br/>Dataflow_tainting.ml<br/>Security dataflow"]
    SrcRoot --> Parsing["parsing/<br/>Parse_rule.ml<br/>Rule YAML parsing"]
    SrcRoot --> Reporting["reporting/<br/>Core_json_output.ml<br/>SARIF, JSON output"]
    SrcRoot --> Main["main/<br/>Main.exe<br/>semgrep-core binary"]
    SrcRoot --> RPC["rpc/<br/>RPC.ml<br/>Python-OCaml bridge"]
    SrcRoot --> LanguageModules["engine/<br/>AST_generic.ml<br/>Generic AST"]
    SrcRoot --> Osemgrep["osemgrep/<br/>cli_ci/<br/>Ci_subcommand.ml"]
    SrcRoot --> Tests["tests/<br/>test.exe<br/>Unit_engine.ml"]
```

### Key Subdirectories in `src/`

| Subdirectory | Primary Module | Purpose |
|--------------|----------------|---------|
| `core_scan/` | `Core_scan.ml` | Orchestrates the scanning process, rule filtering, parallel execution |
| `matching/` | `Match_patterns.ml` | Implements AST-based pattern matching with metavariable binding |
| `tainting/` | `Dataflow_tainting.ml` | Security-focused dataflow analysis with shape tracking |
| `parsing/` | `Parse_rule.ml` | Parses rule YAML files into internal rule representation |
| `reporting/` | `Core_json_output.ml`, `Nosemgrep.ml` | Output formatting, suppression handling |
| `rpc/` | `RPC.ml`, `RPC_return.ml` | Length-prefixed stdin/stdout protocol for Python communication |
| `osemgrep/` | `Ci_subcommand.ml`, `Semgrep_App.ml` | Pure OCaml CLI implementation (experimental) |
| `engine/` | `AST_generic.ml` | Generic AST representation supporting 35+ languages |

**Sources:** [Makefile:105-110](), [Dockerfile:145-156](), High-level diagrams from context

## Python CLI (`cli/`)

The `cli/` directory contains the Python-based command-line interface that users interact with:

```mermaid
graph TB
    CliRoot["cli/"]
    
    CliRoot --> Src["src/semgrep/"]
    CliRoot --> Tests["tests/<br/>Python test suite"]
    CliRoot --> Setup["setup.py<br/>pyproject.toml<br/>Package configuration"]
    
    Src --> Commands["commands/<br/>scan.py<br/>ci.py<br/>login.py"]
    Src --> RPC["rpc.py<br/>RPC client"]
    Src --> State["state.py<br/>SemgrepState"]
    Src --> Bin["bin/<br/>semgrep-core<br/>Pro binary"]
    Src --> Interfaces["semgrep_interfaces/<br/>ATD-generated types"]
    Src --> Init["__init__.py<br/>__VERSION__"]
    
    Tests --> Default["default/<br/>e2e/<br/>Main test suite"]
    Tests --> QA["qa/<br/>Public repo tests"]
    Tests --> ProTests["e2e-pro-need-login/<br/>Pro engine tests"]
```

### Key Files in `cli/src/semgrep/`

| File/Directory | Purpose |
|----------------|---------|
| `commands/scan.py` | Implements `semgrep scan` for local development |
| `commands/ci.py` | Implements `semgrep ci` for CI/CD integration |
| `rpc.py`, `rpc_call.py` | RPC client that spawns semgrep-core subprocess |
| `state.py` | `SemgrepState` manages authentication, settings, metrics |
| `bin/` | Contains bundled `semgrep-core` binary and Pro Engine |
| `semgrep_interfaces/` | ATD-generated Python types for cross-language communication |
| `__init__.py` | Contains `__VERSION__ = "1.149.0"` version string |
| `console_scripts/entrypoint.py` | Entry point for `semgrep` command |

**Sources:** [cli/setup.py:1-74](), [cli/__init__.py:1-14](), [cli/pyproject.toml:122-124]()

## Language Parsers (`languages/`)

The `languages/` directory contains tree-sitter-based parsers for each supported language:

```mermaid
graph LR
    Languages["languages/"]
    
    Languages --> Python["python/<br/>tree-sitter/<br/>Parse_python_tree_sitter.ml"]
    Languages --> Java["java/<br/>tree-sitter/<br/>Parse_java_tree_sitter.ml"]
    Languages --> JS["javascript/<br/>tree-sitter/<br/>Parse_js_tree_sitter.ml"]
    Languages --> Go["go/<br/>tree-sitter/<br/>Parse_go_tree_sitter.ml"]
    Languages --> Dockerfile["dockerfile/<br/>tree-sitter/<br/>Parse_dockerfile_tree_sitter.ml"]
    Languages --> More["... 30+ more languages"]
```

Each language directory follows a consistent structure:
- `tree-sitter/` - OCaml bindings to tree-sitter parser
- `semgrep-grammars/` (in some languages) - Extended grammar files
- Test files for language-specific parsing

The parsers convert source code to `AST_generic.t`, a unified AST representation used throughout the engine.

**Sources:** [Dockerfile:51](), [dune-project:350-493](), High-level diagrams from context

## Supporting Libraries (`libs/`)

The `libs/` directory contains vendored OCaml libraries that Semgrep depends on:

| Library | Purpose | Pin Source |
|---------|---------|------------|
| `ocaml-tree-sitter-core/` | Tree-sitter C runtime bindings | `git+https://github.com/semgrep/ocaml-tree-sitter-core.git#abb14bf` |
| `semgrep-interfaces/` | ATD schemas shared between Python and OCaml | `git+https://github.com/semgrep/semgrep-interfaces.git#533177d` |
| `pcre2/` | PCRE2 regular expression library bindings | `git+https://github.com/semgrep/pcre2-ocaml.git#4e0a44` |
| `testo/` | Testing framework | `git+https://github.com/semgrep/testo.git#df18ea5` |

These libraries are pinned to specific Git commits in [semgrep.opam.template:1-41]() and vendored as Git submodules to ensure reproducible builds across platforms.

**Sources:** [semgrep.opam.template:1-41](), [semgrep.opam:110-142](), [Makefile:78]()

## Build Configuration and Artifacts

### Build System Files

```mermaid
graph TB
    BuildSystem["Build System"]
    
    BuildSystem --> Dune["dune-project<br/>OCaml build config<br/>Generates semgrep.opam"]
    BuildSystem --> Makefile["Makefile<br/>Top-level build orchestration<br/>make core, make install-deps"]
    BuildSystem --> SetupPy["cli/setup.py<br/>Python wheel builder<br/>BdistWheel custom class"]
    BuildSystem --> Pyproject["cli/pyproject.toml<br/>Python package metadata<br/>version = 1.149.0"]
    BuildSystem --> Docker["Dockerfile<br/>Multi-stage container build<br/>Alpine-based"]
    BuildSystem --> Opam["semgrep.opam<br/>Auto-generated from dune-project<br/>OCaml dependencies"]
    
    Dune -->|"dune build *.opam"| Opam
    Makefile -->|"dune build"| CoreBinary["_build/default/src/main/Main.exe"]
    SetupPy -->|"bdist_wheel"| Wheel["cli/dist/semgrep-*.whl"]
    Docker -->|"make core"| CoreBinary
    Docker -->|"pip install"| Wheel
```

### Build Artifact Flow

The build produces two main artifacts that are packaged together:

1. **`semgrep-core` binary** - Built by dune at `_build/default/src/main/Main.exe`, statically linked
2. **Python wheel** - Built by setuptools at `cli/dist/`, includes bundled `semgrep-core` in `cli/src/semgrep/bin/`

**Sources:** [Makefile:86-110](), [cli/setup.py:14-74](), [Dockerfile:103-158](), [dune-project:1-22]()

### Version Synchronization

The version string `"1.149.0"` is maintained in four locations and must be kept in sync:

| File | Line | Format |
|------|------|--------|
| `cli/src/semgrep/__init__.py` | 13 | `__VERSION__ = "1.149.0"` |
| `cli/pyproject.toml` | 18 | `version = "1.149.0"` |
| `setup.py` (root) | 20-21 | `version="1.149.0"`, `install_requires=["semgrep==1.149.0"]` |
| `src/core/Version.ml` | 18 | `let version = "1.149.0"` |

The `scripts/release/bump` script updates all four files atomically during the release process.

**Sources:** [cli/__init__.py:13](), [cli/pyproject.toml:18](), [setup.py:20-21](), [src/core/Version.ml:18]()

## Testing Infrastructure

```mermaid
graph TB
    TestRoot["Testing Infrastructure"]
    
    TestRoot --> CoreTests["tests/<br/>OCaml core tests"]
    TestRoot --> CliTests["cli/tests/<br/>Python CLI tests"]
    TestRoot --> Perf["perf/<br/>Performance benchmarks"]
    
    CoreTests --> UnitEngine["test.exe<br/>Unit_engine.ml<br/>Pattern matching tests"]
    CoreTests --> CoreE2E["interfaces/semgrep_interfaces/<br/>E2E tests"]
    
    CliTests --> E2E["default/e2e/<br/>End-to-end CLI tests"]
    CliTests --> QA["qa/<br/>Public repo scans"]
    CliTests --> Snapshots["default/e2e/snapshots/<br/>Expected outputs"]
    
    Perf --> Benchmarks["run-benchmarks<br/>Performance tracking"]
```

### Test Organization

| Directory | Test Type | Execution |
|-----------|-----------|-----------|
| `tests/` | OCaml unit tests | `make core-test` → `./test` executable |
| `cli/tests/default/` | Python E2E tests | `pytest tests/default` |
| `cli/tests/qa/` | Quality assurance | `pytest tests/qa` |
| `perf/` | Performance benchmarks | `make -C perf run-benchmarks` |
| `interfaces/semgrep_interfaces/` | RPC E2E tests | `make core-test-e2e` |

The Python test suite uses pytest with custom markers (`@pytest.mark.quick`, `@pytest.mark.kinda_slow`, `@pytest.mark.slow`) to categorize tests by duration.

**Sources:** [Makefile:154-195](), [cli/Makefile:1-197](), [cli/pyproject.toml:143-163]()

## Additional Directories

### Scripts Directory (`scripts/`)

Contains build automation, release management, and utility scripts:

- `scripts/release/bump` - Synchronizes version numbers across all files
- `scripts/build-wheels.sh` - Builds Python wheels for distribution
- `scripts/validate-wheel.sh` - Validates wheel contents
- `scripts/pick-lockfile.sh` - Selects platform-specific OPAM lockfile
- `scripts/run-core-test` - Runs OCaml test suite

**Sources:** [Makefile:324-328](), [Dockerfile:385-391]()

### Lockfiles and Dependencies

| File | Purpose |
|------|---------|
| `opam-lockfiles/*.locked` | Platform-specific OPAM dependency lockfiles (Linux x86, ARM, macOS, etc.) |
| `cli/uv.lock` | Python dependency lockfile managed by `uv` |
| `semgrep.opam` | Auto-generated OCaml dependency specification |
| `semgrep.opam.template` | Template for pinned dependencies (Git commit SHAs) |

The repository migrated from `pipenv` to `uv` for Python dependency management as noted in [changelog.d/uv.changed:1-2]().

**Sources:** [Makefile:232-291](), [cli/uv.lock:1-10](), [semgrep.opam.template:1-41](), [changelog.d/uv.changed:1-2]()

### Configuration Files

The root directory contains numerous configuration files:

- `.pre-commit-config.yaml` - Pre-commit hooks including linters, formatters, and Semgrep dogfooding
- `mypy.ini`, `mypy-tests.ini` - Type checking configuration for Python
- `.github/workflows/` - CI/CD workflow definitions (Jsonnet-generated YAML)
- `.circleci/config.yml` - CircleCI dogfooding and benchmarks
- `Dockerfile` - Multi-stage Docker build for semgrep/semgrep image

**Sources:** [.pre-commit-config.yaml:1-311](), [Dockerfile:1-438]()

## Build Output (`_build/`)

The `_build/` directory is created by dune during compilation:

```
_build/
├── default/
│   ├── src/main/Main.exe          # semgrep-core binary
│   ├── src/tests/test.exe         # Test executable
│   └── install/default/bin/       # Installed binaries
│       ├── semgrep-core
│       └── osemgrep
└── log                            # Build logs
```

The `Makefile` uses variables like `BUILD` and `BUILD_DEFAULT` to handle both standalone and monorepo builds, as seen in [Makefile:48-60]().

**Sources:** [Makefile:48-60](), [Makefile:105-110]()

## Package Organization in dune-project

The `dune-project` file declares multiple OCaml packages for modular organization:

### Core Packages

- `semgrep` - Main package with all dependencies
- `ast_generic` - Generic AST library (v1.8.0)
- `commons` - Common utilities (v1.8.0)
- `spacegrep` - Universal program parser using indentation

### Supporting Packages

- `lib_parsing` - Parser utilities (v1.14.0)
- `profiling` - Performance monitoring (v1.5.5)
- `telemetry` - Observability (v1.5.5)
- `networking`, `git_wrapper`, `glob`, `gitignore` - Infrastructure utilities

### Language Parser Packages

Each language has its own package following the pattern `parser_<language>`:
- `parser_python`, `parser_java`, `parser_javascript`, `parser_go`, etc.
- All depend on the shared `tree-sitter-lang` base package

**Sources:** [dune-project:14-603]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cli/tests/default/e2e/rules/multi_config_fail/error.yaml](cli/tests/default/e2e/rules/multi_config_fail/error.yaml)
- [mypy.ini](mypy.ini)
- [perf/bench/dogfood/prep](perf/bench/dogfood/prep)
- [perf/bench/dogfood/semgrep_r_all.yml.gz](perf/bench/dogfood/semgrep_r_all.yml.gz)
- [src/core/Core_result.ml](src/core/Core_result.ml)
- [src/core/Core_result.mli](src/core/Core_result.mli)
- [src/core_cli/Core_CLI.ml](src/core_cli/Core_CLI.ml)
- [src/core_cli/Core_CLI.mli](src/core_cli/Core_CLI.mli)
- [src/core_scan/Core_scan.ml](src/core_scan/Core_scan.ml)
- [src/core_scan/Core_scan.mli](src/core_scan/Core_scan.mli)
- [src/core_scan/Core_scan_config.ml](src/core_scan/Core_scan_config.ml)
- [src/engine/Match_env.ml](src/engine/Match_env.ml)
- [src/engine/Match_rules.ml](src/engine/Match_rules.ml)
- [src/engine/Match_rules.mli](src/engine/Match_rules.mli)
- [src/engine/Match_search_mode.ml](src/engine/Match_search_mode.ml)
- [src/engine/Match_search_mode.mli](src/engine/Match_search_mode.mli)
- [src/metachecking/Check_rule.ml](src/metachecking/Check_rule.ml)
- [src/metachecking/Translate_rule.ml](src/metachecking/Translate_rule.ml)
- [src/osemgrep/cli_scan/Scan_subcommand.ml](src/osemgrep/cli_scan/Scan_subcommand.ml)
- [src/osemgrep/core_runner/Core_runner.ml](src/osemgrep/core_runner/Core_runner.ml)
- [src/osemgrep/core_runner/Core_runner.mli](src/osemgrep/core_runner/Core_runner.mli)
- [src/parsing/Parse_rule.ml](src/parsing/Parse_rule.ml)
- [src/parsing/Parse_rule_formula.ml](src/parsing/Parse_rule_formula.ml)
- [src/parsing/Parse_rule_formula.mli](src/parsing/Parse_rule_formula.mli)
- [src/parsing/Parse_rule_helpers.ml](src/parsing/Parse_rule_helpers.ml)
- [src/parsing/Parse_rule_helpers.mli](src/parsing/Parse_rule_helpers.mli)
- [src/reporting/Core_json_output.ml](src/reporting/Core_json_output.ml)
- [src/rule/Rule.ml](src/rule/Rule.ml)

</details>



## Purpose and Scope

This document provides an overview of Semgrep's OCaml-based analysis engine architecture, explaining how rules are parsed, targets are scanned, and matches are produced. The core engine is the computational heart of Semgrep, responsible for:

- Parsing and validating rule files ([Parse_rule.ml]())
- Orchestrating scans across multiple targets ([Core_scan.ml]())
- Dispatching to different analysis modes (search, taint, extract)
- Aggregating matches and errors into structured results

For details on the Python-OCaml boundary, see [Python-OCaml Interop](#3). For information about command-line interfaces, see [CLI and Commands](#4). For the Pro engine extensions, see [Platform Integration](#5).

**Sources:** [src/core_scan/Core_scan.ml:1-110]()

## High-Level Architecture

The core architecture follows a pipeline design where data flows through distinct transformation stages:

```mermaid
graph LR
    RuleFiles["Rule Files<br/>(YAML/JSON)"]
    TargetFiles["Target Files<br/>(Source Code)"]
    
    ParseRule["Parse_rule.ml<br/>parse()"]
    ParseTarget["Parse_target.ml<br/>parse_and_resolve_name()"]
    
    CoreScan["Core_scan.ml<br/>scan()"]
    MatchRules["Match_rules.ml<br/>check()"]
    
    SearchMode["Match_search_mode.ml<br/>check_rule()"]
    TaintMode["Match_tainting_mode.ml<br/>check_rules()"]
    
    CoreResult["Core_result.t<br/>{matches, errors}"]
    JsonOutput["Core_json_output.ml<br/>core_output_of_matches_and_errors()"]
    
    RuleFiles --> ParseRule
    TargetFiles --> ParseTarget
    
    ParseRule --> CoreScan
    ParseTarget --> CoreScan
    
    CoreScan --> MatchRules
    MatchRules --> SearchMode
    MatchRules --> TaintMode
    
    SearchMode --> CoreResult
    TaintMode --> CoreResult
    
    CoreResult --> JsonOutput
```

The `Core_scan.scan()` function serves as the main orchestrator, coordinating between rule parsing, target processing, and result aggregation. It accepts a `Core_scan_config.t` configuration object and returns a `Core_result.result_or_exn`.

**Sources:** [src/core_scan/Core_scan.ml:360-450](), [src/engine/Match_rules.ml:256-330](), [README.md:27-108]()

## Main Pipeline Stages

### Stage 1: Rule Parsing and Validation

Rules are parsed from YAML/JSON/Jsonnet files into internal `Rule.t` data structures. The parser handles:

| Component | Responsibility | Key Type |
|-----------|---------------|----------|
| `Parse_rule.ml` | Parse YAML to `Rule.t` | `Rule.t` |
| `Parse_rule_formula.ml` | Parse pattern formulas | `Rule.formula` |
| `Check_rule.ml` | Validate rule semantics | `Core_error.t list` |

```mermaid
graph TB
    YamlFile["YAML Rule File"]
    
    ParseYaml["Parse_rule.parse()"]
    ValidateRule["Check_rule.check_files()"]
    
    RuleT["Rule.t<br/>{id, mode, formula}"]
    
    InvalidRules["Rule_error.invalid_rule list"]
    ValidRules["Rule.t list"]
    
    YamlFile --> ParseYaml
    ParseYaml --> RuleT
    RuleT --> ValidateRule
    ValidateRule --> ValidRules
    ValidateRule --> InvalidRules
```

Rules contain a `Rule.formula` which represents the boolean composition of patterns (e.g., `pattern-either`, `pattern-inside`, `pattern-not`). Each formula is recursively defined and can contain:
- `P` (pattern) - A concrete pattern using `Xpattern.t`
- `And` / `Or` / `Not` - Boolean operators
- `Inside` / `Anywhere` - Structural operators

**Sources:** [src/parsing/Parse_rule.ml:433-457](), [src/parsing/Parse_rule_formula.ml:1-50](), [src/rule/Rule.ml:52-70]()

### Stage 2: Target Discovery and Filtering

Targets are discovered using `Find_targets.ml` which respects gitignore patterns and file size limits. The discovered files are wrapped in `Target.t` structures that associate each file with its applicable rules.

```mermaid
graph LR
    ScanRoots["Scanning_root.t list<br/>(directories to scan)"]
    
    FindTargets["Find_targets.get_targets()"]
    
    TargetPaths["Fppath.t list<br/>(file paths with ppath)"]
    
    CoreTargeting["Core_targeting.targets_for_files_and_rules()"]
    
    TargetList["Target.t list<br/>{path, analyzer, rules}"]
    
    FilterExisting["Core_scan.filter_existing_targets()"]
    
    ValidTargets["Valid Target.t list"]
    SkippedTargets["Skipped_target list"]
    
    ScanRoots --> FindTargets
    FindTargets --> TargetPaths
    TargetPaths --> CoreTargeting
    CoreTargeting --> TargetList
    TargetList --> FilterExisting
    FilterExisting --> ValidTargets
    FilterExisting --> SkippedTargets
```

The `Target.t` type associates each file with:
- `internal_path_to_content: Fpath.t` - Path to the actual file contents
- `origin: Origin.t` - Whether from filesystem, git blob, etc.
- `analyzer: Analyzer.t` - The language analyzer to use
- Applicable rules for this target

**Sources:** [src/core_scan/Core_scan.ml:342-379](), [src/core_scan/Core_scan.ml:258-286]()

### Stage 3: Analysis Execution

The core analysis is performed by `Match_rules.check()`, which dispatches to different analysis modes based on the rule type:

```mermaid
graph TB
    MatchRulesCheck["Match_rules.check()<br/>(main dispatcher)"]
    
    GroupRules["group_rules()<br/>Separate by mode"]
    
    SearchRules["Search Mode Rules<br/>Rule.search list"]
    TaintRules["Taint Mode Rules<br/>Rule.taint list"]
    
    SearchMode["Match_search_mode.check_rule()<br/>(per rule)"]
    TaintMode["Match_tainting_mode.check_rules()<br/>(all taint rules)"]
    
    ParseAST["Parse_target.parse_and_resolve_name()<br/>Returns AST_generic.program"]
    
    MatchPatterns["Match_patterns.check()<br/>Pattern matching on AST"]
    
    Matches["Core_match.t list"]
    Errors["Core_error.ErrorSet.t"]
    
    MatchResult["Core_result.matches_single_file<br/>{matches, errors, profiling}"]
    
    MatchRulesCheck --> GroupRules
    GroupRules --> SearchRules
    GroupRules --> TaintRules
    
    SearchRules --> SearchMode
    TaintRules --> TaintMode
    
    SearchMode --> ParseAST
    TaintMode --> ParseAST
    
    ParseAST --> MatchPatterns
    MatchPatterns --> Matches
    MatchPatterns --> Errors
    
    Matches --> MatchResult
    Errors --> MatchResult
```

The `Match_rules.check()` function:
1. Groups rules by relevance using prefiltering
2. Separates taint rules from non-taint rules
3. Dispatches each rule type to its appropriate matcher
4. Collects matches and errors into `Core_result.matches_single_file`

**Sources:** [src/engine/Match_rules.ml:256-330](), [src/engine/Match_rules.ml:173-213]()

### Stage 4: Parallel Execution

For efficiency, `Core_scan.scan()` processes targets in parallel using either Parmap (fork-based) or Eio (multicore OCaml):

```mermaid
graph TB
    TargetList["Target.t list<br/>(all targets)"]
    
    ParallelConfig["Core_scan_config.t<br/>{num_jobs, par_conf}"]
    
    DispatchChoice{"Parallelism?"}
    
    Parmap["Parmap_targets.map_targets<br/>(fork-based)"]
    Eio["Concurrent_map_targets.map_targets<br/>(multicore domains)"]
    
    HandleTarget["handle_target()<br/>per target function"]
    
    MatchRules["Match_rules.check()"]
    
    MatchResult["matches_single_file_with_time list"]
    
    TargetList --> DispatchChoice
    ParallelConfig --> DispatchChoice
    
    DispatchChoice -->|use_parmap=true| Parmap
    DispatchChoice -->|use_parmap=false| Eio
    
    Parmap --> HandleTarget
    Eio --> HandleTarget
    
    HandleTarget --> MatchRules
    MatchRules --> MatchResult
```

The parallelization happens in `Core_scan.iter_targets_and_get_matches_and_exn_to_errors()`, which:
- Wraps each target processing in timeout and memory limit handlers
- Converts exceptions to `Core_error.t` 
- Tracks which targets were actually scanned vs skipped
- Returns both matches and scanned target lists

**Sources:** [src/core_scan/Core_scan.ml:665-785](), [src/core_scan/Core_scan.ml:652-663]()

### Stage 5: Post-Processing

After matches are collected, they undergo several post-processing steps:

```mermaid
graph LR
    RawMatches["Core_match.t list"]
    
    FilterTooMany["filter_files_with_too_many_matches<br/>(limit per file)"]
    
    Nosemgrep["post_nosemgrep<br/>(respect ignore comments)"]
    
    Autofix["post_autofix<br/>(generate edit suggestions)"]
    
    ProcessedMatch["processed_match<br/>{pm, is_ignored, autofix_edit}"]
    
    Deduplicate["Core_json_output.dedup_and_sort<br/>(remove duplicates)"]
    
    CoreOutput["Semgrep_output_v1.core_output"]
    
    RawMatches --> FilterTooMany
    FilterTooMany --> Nosemgrep
    Nosemgrep --> Autofix
    Autofix --> ProcessedMatch
    ProcessedMatch --> Deduplicate
    Deduplicate --> CoreOutput
```

Post-processing transformations:
1. **Too Many Matches Filter** - Limits matches per file to prevent performance issues
2. **Nosemgrep Handling** - Marks matches that should be ignored based on `nosemgrep` comments
3. **Autofix Generation** - Computes text edits if the rule has a `fix:` clause
4. **Deduplication** - Removes duplicate findings using `core_unique_key()`

**Sources:** [src/core_scan/Core_scan.ml:163-245](), [src/reporting/Core_json_output.ml:103-190]()

## Core Data Structures

The analysis pipeline transforms data through several key types:

### Rule Representation

```mermaid
graph TB
    RuleT["Rule.t<br/>(Complete rule)"]
    
    RuleFields["Fields:<br/>- id: Rule_ID.t<br/>- mode: rule_mode<br/>- target_analyzer: Analyzer.t<br/>- formula: formula<br/>- severity: severity"]
    
    FormulaTypes["formula_kind:<br/>- P (pattern)<br/>- And/Or/Not<br/>- Inside/Anywhere"]
    
    RuleModes["rule_mode:<br/>- Search _<br/>- Taint _<br/>- Extract _<br/>- SCA _"]
    
    MiniRule["Mini_rule.t<br/>(Simplified for matching)"]
    
    XPattern["Xpattern.t<br/>{pat, pstr, pid}"]
    
    RuleT --> RuleFields
    RuleFields --> FormulaTypes
    RuleFields --> RuleModes
    
    RuleT -->|"simplifies to"| MiniRule
    FormulaTypes --> XPattern
```

Key rule-related types:
- `Rule.t` - Full rule with all metadata, defined in [src/rule/Rule.ml:85-150]()
- `Rule.formula` - Boolean composition of patterns, [src/rule/Rule.ml:52-70]()
- `Mini_rule.t` - Simplified rule for the matching engine
- `Xpattern.t` - Individual pattern (Semgrep, regex, spacegrep, aliengrep)

**Sources:** [src/rule/Rule.ml:85-150](), [src/rule/Rule.ml:52-70]()

### Target and Match Flow

```mermaid
graph LR
    Fppath["Fppath.t<br/>{fpath, ppath}"]
    
    Target["Target.t<br/>{path, origin, analyzer}"]
    
    Xtarget["Xtarget.t<br/>{path, lazy_ast_and_errors,<br/>lazy_content, analyzer}"]
    
    CoreMatch["Core_match.t<br/>{rule_id, path, range_loc,<br/>env (metavars), taint_trace}"]
    
    ProcessedMatch["processed_match<br/>{pm, is_ignored, autofix_edit}"]
    
    MatchResult["matches_single_file<br/>{matches, errors, profiling}"]
    
    CoreResult["Core_result.t<br/>{processed_matches, errors,<br/>scanned, skipped_targets}"]
    
    Fppath --> Target
    Target --> Xtarget
    Xtarget -->|"Match_rules.check()"| CoreMatch
    CoreMatch --> ProcessedMatch
    CoreMatch --> MatchResult
    ProcessedMatch --> CoreResult
```

The data flow:
1. **Fppath.t** - File path with project path, from file targeting
2. **Target.t** - Associates path with analyzer and rules
3. **Xtarget.t** - Enriched target with lazy-loaded AST
4. **Core_match.t** - A single match with location and metavariables
5. **processed_match** - Match plus post-processing info (ignored, autofix)
6. **Core_result.t** - Aggregated results for entire scan

**Sources:** [src/core/Core_result.ml:60-76](), [src/core_scan/Core_scan.ml:342-379]()

### Configuration Object

The `Core_scan_config.t` type controls all aspects of the scan:

| Field | Type | Purpose |
|-------|------|---------|
| `rule_source` | `rule_source` | Rules from file or pre-parsed list |
| `target_source` | `target_source` | Targets from file or list |
| `output_format` | `output_format` | Text, JSON, or NoOutput |
| `timeout` | `float` | Seconds per rule per file |
| `max_memory_mb` | `int` | Memory limit in MiB |
| `num_jobs` | `num_jobs` | Parallelism (Default/Force) |
| `filter_irrelevant_rules` | `bool` | Enable prefiltering optimization |
| `file_match_hook` | `Fpath.t -> ... -> unit` | Incremental output callback |

**Sources:** [src/core_scan/Core_scan_config.ml:89-128]()

## Analysis Mode Dispatch

The matching engine supports multiple analysis modes, each with different algorithms:

### Search Mode

Search mode handles rules with boolean pattern formulas:

```mermaid
graph TB
    SearchRule["Rule.search<br/>(mode = Search formula)"]
    
    ExtractXpatterns["xpatterns_in_formula()<br/>Extract all patterns"]
    
    PartitionXpat["partition_xpatterns()<br/>By pattern type"]
    
    SemgrepPat["Semgrep Patterns<br/>(AST-based)"]
    SpacegrepPat["Spacegrep Patterns<br/>(whitespace-aware)"]
    RegexpPat["Regexp Patterns<br/>(text-based)"]
    
    MatchPatterns["Match_patterns.check()<br/>Returns matches per pattern"]
    
    EvalFormula["evaluate_formula()<br/>Boolean composition"]
    
    RangeSet["Range_with_metavars.ranges<br/>(set of matched regions)"]
    
    SearchRule --> ExtractXpatterns
    ExtractXpatterns --> PartitionXpat
    
    PartitionXpat --> SemgrepPat
    PartitionXpat --> SpacegrepPat
    PartitionXpat --> RegexpPat
    
    SemgrepPat --> MatchPatterns
    SpacegrepPat --> MatchPatterns
    RegexpPat --> MatchPatterns
    
    MatchPatterns --> EvalFormula
    EvalFormula --> RangeSet
```

The formula evaluation uses set semantics:
- `And` → intersection of ranges
- `Or` → union of ranges  
- `Not` → removal from ranges
- `Inside` → ranges must be contained within context

**Sources:** [src/engine/Match_search_mode.ml:246-340](), [src/engine/Match_search_mode.ml:421-580]()

### Taint Mode

Taint mode performs dataflow analysis to track tainted data flow:

```mermaid
graph TB
    TaintRule["Rule.taint<br/>(mode = Taint spec)"]
    
    TaintSpec["Taint_spec<br/>{sources, sinks, propagators,<br/>sanitizers}"]
    
    DataflowAnalysis["Dataflow_tainting.check_rules()<br/>IL-based dataflow"]
    
    IL["IL.program<br/>(intermediate language)"]
    
    TaintMatches["Taint_trace.t<br/>{source_trace, tokens,<br/>sink_trace}"]
    
    CoreMatch["Core_match.t<br/>with taint_trace field"]
    
    TaintRule --> TaintSpec
    TaintSpec --> DataflowAnalysis
    
    DataflowAnalysis --> IL
    IL --> TaintMatches
    TaintMatches --> CoreMatch
```

Taint analysis:
1. Converts rules to taint specifications with sources/sinks/sanitizers
2. Translates AST to intermediate language (IL) 
3. Performs dataflow analysis on IL
4. Generates `Taint_trace.t` showing data flow path
5. Attaches traces to `Core_match.t` objects

**Sources:** [src/engine/Match_tainting_mode.ml:1-50](), [src/tainting/Dataflow_tainting.ml:98-150]()

### Extract Mode

Extract mode is a specialized search mode that extracts data rather than finding bugs:

```mermaid
graph LR
    ExtractRule["Rule.extract<br/>(mode = Extract spec)"]
    
    ExtractSpec["Extract_spec<br/>{formula, extract, reduce}"]
    
    SearchLike["Treated as Search mode<br/>(reuses Match_search_mode)"]
    
    Metavars["Extracted metavariables"]
    
    Reduction["Optional reduction<br/>(concat, separate)"]
    
    ExtractOutput["Extracted data output"]
    
    ExtractRule --> ExtractSpec
    ExtractSpec --> SearchLike
    SearchLike --> Metavars
    Metavars --> Reduction
    Reduction --> ExtractOutput
```

Extract mode reuses the search mode infrastructure but focuses on extracting metavariable bindings rather than reporting security issues.

**Sources:** [src/engine/Match_search_mode.ml:320-340](), [src/rule/Rule.ml:85-150]()

## Error Handling and Timeouts

The core engine has robust error handling to prevent individual file failures from aborting the scan:

```mermaid
graph TB
    HandleTarget["handle_target()"]
    
    TryBlock["try { Match_rules.check() }"]
    
    Success["Matches + Errors"]
    
    TimeoutExn["File_timeout exception"]
    OutOfMem["Out_of_memory exception"]
    ParseError["Parse error exception"]
    
    ErrorConversion["E.exn_to_error()"]
    
    CoreError["Core_error.t<br/>{rule_id, loc, typ, msg}"]
    
    EmptyMatch["Empty matches<br/>with error"]
    
    HandleTarget --> TryBlock
    TryBlock --> Success
    TryBlock --> TimeoutExn
    TryBlock --> OutOfMem
    TryBlock --> ParseError
    
    TimeoutExn --> ErrorConversion
    OutOfMem --> ErrorConversion
    ParseError --> ErrorConversion
    
    ErrorConversion --> CoreError
    CoreError --> EmptyMatch
```

Exception handling:
- **Timeout** - Caught per-rule with configurable threshold
- **Out of Memory** - Triggers memory limit handler
- **Parse Errors** - Converted to `Core_error.t` with `PartialParsing` type
- **Generic Exceptions** - Caught and logged, converted to errors

The `Core_error.t` type classifies errors by `error_type` (defined in `semgrep_output_v1.atd`): `Timeout`, `OutOfMemory`, `ParseError`, `PatternParseError`, etc.

**Sources:** [src/core_scan/Core_scan.ml:565-598](), [src/core_scan/Core_scan.ml:690-752]()

## Entry Point and Orchestration

The main entry point is `Core_scan.scan()`:

```mermaid
graph TB
    ScanEntry["Core_scan.scan()<br/>(main entry point)"]
    
    Config["Core_scan_config.t"]
    
    ParseRules["rules_of_config()<br/>Parse YAML rules"]
    
    TargetDiscovery["targets_of_config()<br/>Discover target files"]
    
    FilterRules["filter_rules_by_targets_analyzers()<br/>Remove irrelevant rules"]
    
    LogInputs["log_scan_inputs()<br/>Record metrics"]
    
    IterTargets["iter_targets_and_get...<br/>Parallel execution"]
    
    PostProcess["Post-processing:<br/>- filter_files_with_too_many_matches<br/>- post_nosemgrep<br/>- post_autofix"]
    
    BuildResult["Build Core_result.t<br/>{processed_matches, errors,<br/>scanned, skipped_targets}"]
    
    LogResults["log_scan_results()<br/>Record output metrics"]
    
    ReturnResult["result_or_exn"]
    
    ScanEntry --> Config
    Config --> ParseRules
    Config --> TargetDiscovery
    
    ParseRules --> FilterRules
    TargetDiscovery --> FilterRules
    
    FilterRules --> LogInputs
    LogInputs --> IterTargets
    
    IterTargets --> PostProcess
    PostProcess --> BuildResult
    BuildResult --> LogResults
    LogResults --> ReturnResult
```

The full scan flow in `Core_scan.ml`:
1. Parse rules from config ([lines 433-457]())
2. Discover and filter targets ([lines 342-379]())
3. Filter rules by target languages ([lines 425-430]())
4. Log scan inputs for metrics ([lines 499-522]())
5. Execute parallel matching ([lines 665-785]())
6. Apply post-processing filters ([lines 163-245]())
7. Build final `Core_result.t` 
8. Log results ([lines 524-541]())

**Sources:** [src/core_scan/Core_scan.ml:360-450](), [src/core_scan/Core_scan.ml:1-110]()

---

# Page: Pattern Matching Engine

# Pattern Matching Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/tests/default/e2e/rules/multi_config_fail/error.yaml](cli/tests/default/e2e/rules/multi_config_fail/error.yaml)
- [libs/parallelism/SharedMemo.ml](libs/parallelism/SharedMemo.ml)
- [libs/parallelism/SharedMemo.mli](libs/parallelism/SharedMemo.mli)
- [libs/parallelism/dune](libs/parallelism/dune)
- [libs/parallelism/tests/Unit_SharedMemo.ml](libs/parallelism/tests/Unit_SharedMemo.ml)
- [src/analyzing/tests/Test_analyze_generic.ml](src/analyzing/tests/Test_analyze_generic.ml)
- [src/core/Core_result.ml](src/core/Core_result.ml)
- [src/core/Core_result.mli](src/core/Core_result.mli)
- [src/core/Range.ml](src/core/Range.ml)
- [src/core/Range.mli](src/core/Range.mli)
- [src/core_cli/Core_CLI.ml](src/core_cli/Core_CLI.ml)
- [src/core_cli/Core_CLI.mli](src/core_cli/Core_CLI.mli)
- [src/core_scan/Core_scan.ml](src/core_scan/Core_scan.ml)
- [src/core_scan/Core_scan.mli](src/core_scan/Core_scan.mli)
- [src/core_scan/Core_scan_config.ml](src/core_scan/Core_scan_config.ml)
- [src/engine/Match_env.ml](src/engine/Match_env.ml)
- [src/engine/Match_rules.ml](src/engine/Match_rules.ml)
- [src/engine/Match_rules.mli](src/engine/Match_rules.mli)
- [src/engine/Match_search_mode.ml](src/engine/Match_search_mode.ml)
- [src/engine/Match_search_mode.mli](src/engine/Match_search_mode.mli)
- [src/engine/Xpattern_matcher.ml](src/engine/Xpattern_matcher.ml)
- [src/matching/Match_patterns.ml](src/matching/Match_patterns.ml)
- [src/matching/Matching_generic.ml](src/matching/Matching_generic.ml)
- [src/matching/Matching_generic.mli](src/matching/Matching_generic.mli)
- [src/matching/SubAST_generic.ml](src/matching/SubAST_generic.ml)
- [src/matching/Unit_matcher.ml](src/matching/Unit_matcher.ml)
- [src/metachecking/Check_rule.ml](src/metachecking/Check_rule.ml)
- [src/metachecking/Translate_rule.ml](src/metachecking/Translate_rule.ml)
- [src/naming/Test_naming_generic.ml](src/naming/Test_naming_generic.ml)
- [src/naming/Unit_naming_generic.ml](src/naming/Unit_naming_generic.ml)
- [src/naming/Unit_typing_generic.ml](src/naming/Unit_typing_generic.ml)
- [src/osemgrep/cli_scan/Scan_subcommand.ml](src/osemgrep/cli_scan/Scan_subcommand.ml)
- [src/osemgrep/core_runner/Core_runner.ml](src/osemgrep/core_runner/Core_runner.ml)
- [src/osemgrep/core_runner/Core_runner.mli](src/osemgrep/core_runner/Core_runner.mli)
- [src/parsing/Parse_rule.ml](src/parsing/Parse_rule.ml)
- [src/parsing/Parse_rule_formula.ml](src/parsing/Parse_rule_formula.ml)
- [src/parsing/Parse_rule_formula.mli](src/parsing/Parse_rule_formula.mli)
- [src/parsing/Parse_rule_helpers.ml](src/parsing/Parse_rule_helpers.ml)
- [src/parsing/Parse_rule_helpers.mli](src/parsing/Parse_rule_helpers.mli)
- [src/prefiltering/Analyze_rule.ml](src/prefiltering/Analyze_rule.ml)
- [src/prefiltering/Formula.ml](src/prefiltering/Formula.ml)
- [src/prefiltering/Formula.mli](src/prefiltering/Formula.mli)
- [src/prefiltering/Predicate.ml](src/prefiltering/Predicate.ml)
- [src/prefiltering/Predicate.mli](src/prefiltering/Predicate.mli)
- [src/reporting/Core_json_output.ml](src/reporting/Core_json_output.ml)
- [src/rule/Rule.ml](src/rule/Rule.ml)

</details>



This page explains Semgrep's pattern matching engine, which compares pattern ASTs against target code ASTs to identify matches. The engine uses a monadic framework to compose matchers, bind metavariables, and evaluate boolean formulas of patterns.

For information about how this engine is invoked during a scan, see [Core Scanning Engine](#2.2). For language-specific parsing, see [Language Parsers](#2.3).

## Architecture Overview

The pattern matching engine is structured as a pipeline that takes pattern and target ASTs as input and produces matches as output.

**Pattern Matching Pipeline**
```mermaid
graph LR
    PatternAST["Pattern AST\n(Xpattern.t)"] --> MatchPatterns["Match_patterns.check"]
    TargetAST["Target AST\n(AST_generic)"] --> MatchPatterns
    
    MatchPatterns --> Visitor["AST Visitor"]
    Visitor --> Matcher["Pattern_vs_code\nmatchers"]
    
    Matcher --> GenericVsGeneric["Generic_vs_generic\ncomparison"]
    GenericVsGeneric --> MatchingGeneric["Matching_generic\nmonadic framework"]
    
    MatchingGeneric --> Bindings["Metavariable\nbindings"]
    Bindings --> CoreMatch["Core_match.t\nresults"]
```

The engine consists of several layers:
- **Match_patterns.ml**: Top-level visitor that traverses the target AST
- **Pattern_vs_code.ml**: Contains specific matchers for expressions, statements, types, etc.
- **Generic_vs_generic.ml**: Core AST comparison logic (referenced in Pattern_vs_code)
- **Matching_generic.ml**: Monadic framework for composing matchers and tracking bindings

Sources: [src/matching/Match_patterns.ml:1-76](). [src/matching/Pattern_vs_code.ml:1-67](). [src/matching/Matching_generic.ml:1-120]()

## Monadic Matching Framework

The pattern matching engine uses a monadic design defined in `Matching_generic.ml` to compose matchers and track state.

**Monadic Matching Types**
```mermaid
graph TD
    tin["tin (input env)"] --> Matcher["matcher function"]
    Matcher --> tout["tout (output)"]
    
    subgraph tin_contents["tin contents"]
        mv["mv: Metavariable.bindings"]
        stmts["stmts_matched: stmt list"]
    end
    
    subgraph tout_return["tout = tin list"]
        Empty["[] = match failure"]
        Single["[env] = single match"]
        Multiple["[env1; env2; ...] = multiple matches"]
    end
    
    tin_contents --> tin
    tout --> tout_return
```

The matching framework defines:
- **tin**: Input environment containing metavariable bindings and matched statements [src/matching/Matching_generic.ml:75-105]()
- **tout**: List of output environments (empty list means failure) [src/matching/Matching_generic.ml:121-137]()
- **matcher**: Type signature `'a -> 'b -> tin -> tout` [src/matching/Matching_generic.ml:159-171]()

**Monadic Combinators**
```mermaid
graph LR
    subgraph Combinators["Monadic Combinators"]
        Return["return: tin -> tout\n(success)"]
        Fail["fail: tout\n(failure)"]
        Bind[">>=: m_a -> (a -> m_b) -> m_b\n(sequence)"]
        Or[">||>: m_a -> m_a -> m_a\n(alternative)"]
        IfFail[">!>: m_a -> m_a -> m_a\n(fallback)"]
    end
    
    Example1["match_expr pat1"] --> Bind
    Bind --> Example2["match_expr pat2"]
    
    Alt1["try pattern A"] --> Or
    Or --> Alt2["try pattern B"]
```

| Combinator | Type | Purpose |
|------------|------|---------|
| `return` | `tin -> tout` | Succeed with current environment |
| `fail` | `tout` | Fail (return empty list) |
| `>>=` | `matcher -> (tin -> matcher) -> matcher` | Sequence two matchers |
| `>||>` | `matcher -> matcher -> matcher` | Try first matcher, or second if first fails |
| `>!>` | `matcher -> matcher -> matcher` | Try first matcher, use second if first fails |

Sources: [src/matching/Matching_generic.ml:137-215](). [src/matching/Matching_generic.ml:290-357]()

### Environment Tracking

The `tin` environment tracks matching state across the recursion:

```
Table: tin Environment Fields

| Field | Type | Purpose |
|-------|------|---------|
| `mv` | `Metavariable.bindings` | Maps metavariable names to bound values |
| `stmts_matched` | `stmt list` | Statements matched so far (in reverse order) |
```

This environment is threaded through all matching operations, allowing metavariable bindings to be accumulated and checked for consistency.

Sources: [src/matching/Matching_generic.ml:75-105](). [src/matching/Matching_generic.ml:365-393]()

## Pattern vs Code Matching

The `Pattern_vs_code.ml` module implements specific matchers for different AST node types.

**Matcher Dispatch by AST Node Type**
```mermaid
graph TD
    Match_patterns_check["Match_patterns.check"] --> Visitor["AST visitor"]
    
    Visitor --> match_e_e["match_e_e\n(expressions)"]
    Visitor --> match_st_st["match_st_st\n(statements)"]
    Visitor --> match_t_t["match_t_t\n(types)"]
    Visitor --> match_p_p["match_p_p\n(patterns)"]
    
    match_e_e --> m_expr_root["Pattern_vs_code.m_expr_root"]
    match_st_st --> m_stmt["Pattern_vs_code.m_stmt"]
    match_t_t --> m_type_["Pattern_vs_code.m_type_"]
    match_p_p --> m_pattern["Pattern_vs_code.m_pattern"]
    
    m_expr_root --> GenericVsGeneric["Generic_vs_generic\nrecursive comparison"]
    m_stmt --> GenericVsGeneric
    m_type_ --> GenericVsGeneric
    m_pattern --> GenericVsGeneric
```

Each matcher type is responsible for:
1. Dispatching to `Generic_vs_generic` for AST comparison
2. Handling metavariable binding and lookup
3. Managing special matching semantics (ellipsis, wildcards, etc.)

Sources: [src/matching/Match_patterns.ml:78-141](). [src/matching/Pattern_vs_code.ml:96-203]()

### Metavariable Binding

Metavariables (e.g., `$X`, `$Y`) can match subtrees in the target AST. The engine tracks bindings and ensures consistency.

**Metavariable Binding Flow**
```mermaid
graph TD
    Pattern["Pattern: $X = $X + 1"] --> FirstX["First $X"]
    Pattern --> SecondX["Second $X"]
    
    FirstX --> Bind["Bind $X to 'counter'"]
    Bind --> Env["env.mv += {$X -> counter}"]
    
    SecondX --> Check["Check $X in env.mv"]
    Check --> Match{{"Match if bound\nvalue = counter"}}
    Match -->|Yes| Success["Match succeeds"]
    Match -->|No| Fail["Match fails"]
```

The binding logic in `Matching_generic.ml`:
1. When a metavariable is first encountered, bind it to the matched code
2. On subsequent occurrences, verify the binding matches
3. Bindings are stored in `tin.mv` (a map from metavar name to AST node)

Sources: [src/matching/Matching_generic.ml:365-424](). [src/matching/Matching_generic.ml:449-561]()

**Special Metavariable Patterns**
```
Table: Metavariable Types

| Pattern | Matches | Example |
|---------|---------|---------|
| `$X` | Any expression | `foo`, `bar()`, `a + b` |
| `$...X` | Zero or more items | In `foo($...ARGS)` matches any arguments |
| `$$$X` | Statement ellipsis | Matches sequences of statements |
| `$_` | Anonymous wildcard | Matches anything, no binding created |
```

Sources: [src/matching/Matching_generic.ml:427-448]()

## Boolean Formula Evaluation

Semgrep rules use boolean formulas to combine patterns with `pattern-and`, `pattern-not`, `pattern-inside`, etc. This is implemented in `Match_search_mode.ml`.

**Formula Evaluation Pipeline**
```mermaid
graph TD
    Formula["Rule.formula\n(pattern-and, pattern-not, etc.)"] --> CheckRule["Match_search_mode.check_rule"]
    
    CheckRule --> ExtractPatterns["xpatterns_in_formula"]
    ExtractPatterns --> PartitionPatterns["partition_xpatterns"]
    
    PartitionPatterns --> Semgrep["Semgrep patterns"]
    PartitionPatterns --> Spacegrep["Spacegrep patterns"]
    PartitionPatterns --> Regexp["Regexp patterns"]
    
    Semgrep --> MatchesOfPatterns["matches_of_patterns"]
    MatchesOfPatterns --> GroupByID["group_matches_per_pattern_id"]
    
    GroupByID --> EvaluateFormula["evaluate_formula"]
    EvaluateFormula --> RangeOps["Range set operations"]
    
    RangeOps --> RangeUnion["Range union (AND)"]
    RangeOps --> RangeDifference["Range difference (NOT)"]
    RangeOps --> RangeIntersect["Range intersect (INSIDE)"]
```

The formula evaluator converts pattern matching into set operations on code ranges.

Sources: [src/engine/Match_search_mode.ml:110-172](). [src/engine/Match_search_mode.ml:247-297]()

### Formula Operators

**Formula Evaluation as Range Operations**
```mermaid
graph LR
    subgraph Operators["Boolean Formula Operators"]
        And["And: intersect ranges\nfrom all sub-formulas"]
        Or["Or: union ranges\nfrom all sub-formulas"]
        Not["Not: subtract ranges\nfrom parent"]
        Inside["Inside: filter ranges\nwithin parent"]
    end
    
    RangeA["Range set A"] --> And
    RangeB["Range set B"] --> And
    And --> Result["A ∩ B"]
```

```
Table: Formula Operators

| Operator | Formula Field | Range Operation | Purpose |
|----------|--------------|-----------------|---------|
| AND | `f = And(_, formulas)` | Intersection | All patterns must match same code |
| OR | `f = Or(_, formulas)` | Union | Any pattern can match |
| NOT | `f = Not(_, formula)` | Difference | Exclude matches from parent |
| INSIDE | `f = Inside(_, formula)` | Filter | Match must be within parent range |
```

Sources: [src/engine/Match_search_mode.ml:430-563](). [src/engine/Match_search_mode.ml:565-663]()

### Range Set Operations

The engine represents matches as ranges (start/end positions) and performs set operations on them.

**Range Operations in evaluate_formula**
```mermaid
graph TD
    Patterns["Pattern matches\n(Core_match.t list)"] --> ToRanges["Convert to\nRange_with_metavars.ranges"]
    
    ToRanges --> SetOps["Range set operations"]
    
    SetOps --> Intersect["intersect_ranges\n(for AND)"]
    SetOps --> Union["union_ranges\n(for OR)"]
    SetOps --> Difference["difference_ranges\n(for NOT)"]
    
    Intersect --> MergeBindings["Merge metavariable\nbindings"]
    Union --> PreserveBindings["Preserve separate\nbindings"]
    Difference --> RemoveRanges["Remove excluded\nranges"]
    
    MergeBindings --> FinalRanges["Final ranges"]
    PreserveBindings --> FinalRanges
    RemoveRanges --> FinalRanges
    
    FinalRanges --> BackToMatches["Convert to\nCore_match.t list"]
```

The `Range_with_metavars` type combines code ranges with metavariable bindings, allowing the formula evaluator to:
1. Combine ranges from multiple patterns
2. Merge metavariable bindings when ranges intersect
3. Propagate bindings through the formula tree

Sources: [src/engine/Match_search_mode.ml:430-502](). [src/engine/Range_with_metavars.ml:1-50]()

## Integration with Semgrep's Scanning Engine

The AST and pattern matching system is the foundation of Semgrep's scanning capabilities:

```mermaid
flowchart LR
    Rules["Rules\n(YAML)"] --> RuleParser["Rule Parser"]
    RuleParser --> Patterns["Pattern ASTs"]
    
    TargetCode["Target Code"] --> Parser["Language Parser"]
    Parser --> TargetAST["Target AST"]
    
    Patterns --> MatchEngine["Pattern Matching\nEngine"]
    TargetAST --> MatchEngine
    
    MatchEngine --> Matches["Matches"]
    Matches --> PostProcessing["Post-Processing\n(Filters, Validations)"]
    PostProcessing --> Results["Final Results"]
```

This architecture allows Semgrep to:
1. Parse rules containing patterns for specific code constructs
2. Parse target code into ASTs
3. Apply pattern matching to find instances of the patterns
4. Post-process matches to filter and refine results

Sources: [src/matching/Match_patterns.ml:71-108](). [src/engine/Match_env.ml:19-116]()

## Debugging and Tracing

The pattern matching engine includes debugging and tracing capabilities to help understand why patterns match or don't match:

```
Table: Pattern Matching Debug Features

| Feature               | Purpose                                          |
|-----------------------|--------------------------------------------------|
| Debug Logging         | Detailed logs of matching decisions              |
| Last Matched Rule     | Track which rule was being processed on error    |
| Matching Explanations | Human-readable explanations for match decisions  |
| Range Filtering       | Optimize matching to specific regions of code    |
```

These capabilities are essential for both developing and understanding the pattern matching system.

Sources: [src/matching/Match_patterns.ml:47-66](). [src/core/Matching_explanation.ml:1-14]()

## Performance Considerations

The pattern matching system is designed for efficiency, with optimizations like:

1. Early fail-fast when matches are impossible
2. Filter rules by relevance before attempting matches
3. Caching of common subexpressions
4. Memoization of file content and parsing results

These optimizations allow Semgrep to scan large codebases efficiently while maintaining high precision.

Sources: [src/matching/Match_patterns.ml:290-313](). [src/matching/Pattern_vs_code.ml:582-606]()

## Conclusion

The AST and pattern matching system is the technical core of Semgrep's analysis capabilities. It provides a powerful, language-agnostic way to express code patterns and find matching code structures, supporting a wide range of static analysis applications from simple linting to complex security vulnerability detection.

---

# Page: Core Scanning Engine

# Core Scanning Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/tests/default/e2e/rules/multi_config_fail/error.yaml](cli/tests/default/e2e/rules/multi_config_fail/error.yaml)
- [src/core/Core_result.ml](src/core/Core_result.ml)
- [src/core/Core_result.mli](src/core/Core_result.mli)
- [src/core_cli/Core_CLI.ml](src/core_cli/Core_CLI.ml)
- [src/core_cli/Core_CLI.mli](src/core_cli/Core_CLI.mli)
- [src/core_scan/Core_scan.ml](src/core_scan/Core_scan.ml)
- [src/core_scan/Core_scan.mli](src/core_scan/Core_scan.mli)
- [src/core_scan/Core_scan_config.ml](src/core_scan/Core_scan_config.ml)
- [src/engine/Match_env.ml](src/engine/Match_env.ml)
- [src/engine/Match_rules.ml](src/engine/Match_rules.ml)
- [src/engine/Match_rules.mli](src/engine/Match_rules.mli)
- [src/engine/Match_search_mode.ml](src/engine/Match_search_mode.ml)
- [src/engine/Match_search_mode.mli](src/engine/Match_search_mode.mli)
- [src/metachecking/Check_rule.ml](src/metachecking/Check_rule.ml)
- [src/metachecking/Translate_rule.ml](src/metachecking/Translate_rule.ml)
- [src/osemgrep/cli_scan/Scan_subcommand.ml](src/osemgrep/cli_scan/Scan_subcommand.ml)
- [src/osemgrep/core_runner/Core_runner.ml](src/osemgrep/core_runner/Core_runner.ml)
- [src/osemgrep/core_runner/Core_runner.mli](src/osemgrep/core_runner/Core_runner.mli)
- [src/parsing/Parse_rule.ml](src/parsing/Parse_rule.ml)
- [src/parsing/Parse_rule_formula.ml](src/parsing/Parse_rule_formula.ml)
- [src/parsing/Parse_rule_formula.mli](src/parsing/Parse_rule_formula.mli)
- [src/parsing/Parse_rule_helpers.ml](src/parsing/Parse_rule_helpers.ml)
- [src/parsing/Parse_rule_helpers.mli](src/parsing/Parse_rule_helpers.mli)
- [src/reporting/Core_json_output.ml](src/reporting/Core_json_output.ml)
- [src/rule/Rule.ml](src/rule/Rule.ml)

</details>



## Purpose and Scope

This document describes the Core Scanning Engine implemented in `Core_scan.ml`, which orchestrates the entire scanning process in Semgrep. The Core Scanning Engine is responsible for:

- Reading and filtering rules and target files
- Selecting applicable rules for each target based on language/analyzer
- Orchestrating parallel execution of pattern matching across targets
- Aggregating match results and errors
- Managing timeouts and memory limits
- Post-processing matches (deduplication, nosemgrep filtering, autofix)

For information about the pattern matching logic itself, see [Pattern Matching Engine](#2.1). For language-specific parsing, see [Language Parsers](#2.3). For dataflow-based taint analysis, see [Taint Analysis](#2.4).

Sources: [src/core_scan/Core_scan.ml:1-30](), [src/core_scan/Core_scan.mli:13-48]()

## High-Level Scan Flow

The `Core_scan.scan` function is the main entry point that coordinates the entire scanning process. It takes a `Core_scan_config.t` configuration and returns a `Core_result.result_or_exn`.

```mermaid
graph TB
    subgraph "Core_scan.scan Entry"
        Config["Core_scan_config.t<br/>rules, targets, limits"]
        Telemetry["Tracing.with_span<br/>Telemetry tracking"]
    end
    
    subgraph "Input Processing"
        ParseRules["rules_of_config()<br/>Parse rules from YAML"]
        FilterRules["filter_rules_by_targets_analyzers()<br/>Remove irrelevant rules"]
        GetTargets["targets_of_config()<br/>Discover target files"]
        FilterTargets["filter_existing_targets()<br/>Check file existence"]
    end
    
    subgraph "Rule-Target Matching"
        CoreTargeting["Core_targeting.targets_for_files_and_rules<br/>Map rules to targets"]
        RulesForTarget["rules_for_target()<br/>Per-target rule filtering"]
    end
    
    subgraph "Parallel Execution"
        IterTargets["iter_targets_and_get_matches_and_exn_to_errors<br/>Parmap or Eio.Concurrent_map"]
        HandleTarget["handle_target()<br/>Per-target processing"]
        MatchRules["Match_rules.check()<br/>Pattern matching engine"]
    end
    
    subgraph "Post-Processing"
        Aggregate["Aggregate matches<br/>Merge results from workers"]
        FilterTooMany["filter_files_with_too_many_matches<br/>Timeout large match sets"]
        PostProcess["post_process_matches()<br/>Nosemgrep, autofix, dedup"]
    end
    
    subgraph "Output"
        Result["Core_result.t<br/>matches, errors, profiling"]
    end
    
    Config --> Telemetry
    Telemetry --> ParseRules
    ParseRules --> FilterRules
    ParseRules --> GetTargets
    GetTargets --> FilterTargets
    FilterTargets --> CoreTargeting
    FilterRules --> CoreTargeting
    CoreTargeting --> RulesForTarget
    RulesForTarget --> IterTargets
    IterTargets --> HandleTarget
    HandleTarget --> MatchRules
    MatchRules --> Aggregate
    Aggregate --> FilterTooMany
    FilterTooMany --> PostProcess
    PostProcess --> Result
```

Sources: [src/core_scan/Core_scan.ml:909-1088](), [src/core_scan/Core_scan.mli:20-48]()

## Configuration and Input Types

The scan process is configured via `Core_scan_config.t`, which specifies rules, targets, and execution parameters.

### Core_scan_config.t Structure

| Field | Type | Purpose |
|-------|------|---------|
| `rule_source` | `Rule_file of Fpath.t \| Rules of Rule.t list` | Source of Semgrep rules |
| `target_source` | `Target_file of Fpath.t \| Targets of Target.t list` | Source of target files |
| `output_format` | `Text \| Json of bool \| NoOutput` | Output format for results |
| `num_jobs` | `Default of int \| Force of int` | Number of parallel workers |
| `timeout` | `float` | Per-rule timeout in seconds |
| `timeout_threshold` | `int` | Max timeouts before skipping file |
| `max_memory_mb` | `int` | Memory limit in MiB |
| `max_match_per_file` | `int` | Max matches before converting to timeout |
| `filter_irrelevant_rules` | `bool` | Enable rule prefiltering optimization |
| `file_match_hook` | `(Fpath.t -> matches -> unit) option` | Incremental output callback |

Sources: [src/core_scan/Core_scan_config.ml:89-128]()

## Rule Processing and Filtering

### Rule Parsing

Rules are parsed from YAML files or passed directly as `Rule.t` list. The `rules_of_config` function handles both cases:

```mermaid
graph LR
    RuleSource["rule_source"]
    
    RuleFile["Rule_file path"]
    ParseYAML["Parse_rule.parse_and_filter_invalid_rules<br/>YAML → Rule.t list"]
    
    RulesList["Rules rules"]
    Direct["Use rules directly"]
    
    Output["(valid_rules, invalid_rules)"]
    
    RuleSource --> RuleFile
    RuleSource --> RulesList
    
    RuleFile --> ParseYAML
    RulesList --> Direct
    
    ParseYAML --> Output
    Direct --> Output
```

Sources: [src/core_scan/Core_scan.ml:433-447]()

### Rule Filtering by Analyzer

The `filter_rules_by_targets_analyzers` function removes rules that cannot match any target based on language/analyzer compatibility. This optimization reduces memory usage and improves performance.

```mermaid
graph TB
    TargetList["Target.t list"]
    ExtractAnalyzers["Target.analyzers_of_targets<br/>Collect Analyzer.Set.t"]
    
    AllRules["Rule.t list"]
    FilterLoop["For each rule..."]
    CheckAnalyzer["is_rule_used_by_targets()<br/>Check rule.target_analyzer"]
    
    CompatibleRules["Filtered Rule.t list"]
    
    TargetList --> ExtractAnalyzers
    ExtractAnalyzers --> FilterLoop
    AllRules --> FilterLoop
    FilterLoop --> CheckAnalyzer
    CheckAnalyzer -->|"compatible"| CompatibleRules
```

The `is_rule_used_by_targets` function checks if a rule's `target_analyzer` matches any of the target analyzers:

```
rule.target_analyzer = L(Python, [])
target analyzers = {Python, JavaScript, Go}
→ Rule is used (Python is in set)
```

Sources: [src/core_scan/Core_scan.ml:396-430]()

### Per-Target Rule Selection

The `rules_for_target` function further filters rules for each individual target file, considering:

1. **Analyzer compatibility**: Does the rule's language match the target's analyzer?
2. **Product compatibility**: Does the rule's product (SAST/SCA/Secrets) match the target's products?
3. **Path filtering**: Do the rule's `paths.include` and `paths.exclude` match the target's origin path?

```mermaid
graph TB
    Target["Target.t<br/>analyzer, products, origin"]
    AllRules["Rule.t list"]
    
    Filter1["rules_for_analyzer<br/>Match target.analyzer"]
    Rules1["Analyzer-compatible rules"]
    
    Filter2["Filter by product<br/>Check rule.product in target.products"]
    Rules2["Product-compatible rules"]
    
    Filter3["origin_satisfy_paths_filter<br/>Check paths.include/exclude"]
    FinalRules["Final Rule.t list"]
    
    Target --> Filter1
    AllRules --> Filter1
    Filter1 --> Rules1
    Rules1 --> Filter2
    Filter2 --> Rules2
    Rules2 --> Filter3
    Filter3 --> FinalRules
```

**Path Filtering Details**: The `origin_satisfy_paths_filter` function handles three types of target origins:

| Origin Type | Filtering Behavior |
|-------------|-------------------|
| `Target_file fppath` | Apply `Filter_target.filter_paths` to fppath |
| `Unfilterable_target_file path` | Always return `true` (ignore paths filters) |
| `Git_blob {paths; ...}` | Check if any path in list satisfies filter |

Sources: [src/core_scan/Core_scan.ml:792-870](), [src/core_scan/Core_scan.mli:81-86]()

## Target Discovery and Processing

### Target Discovery Flow

When targets are specified via `Target_file`, the engine supports two modes of target discovery:

```mermaid
graph TB
    TargetFile["Target_file path<br/>JSON file with targets"]
    ReadFile["UFile.read_file<br/>Out.targets_of_string"]
    
    ScanningRoots["Scanning_roots<br/>{root_paths, targeting_conf}"]
    FindTargets["Find_targets.get_targets<br/>Filesystem traversal"]
    CoreTargeting["Core_targeting.targets_for_files_and_rules<br/>Associate targets with rules"]
    
    DirectTargets["Targets<br/>List of target paths"]
    FilterExisting["filter_existing_targets<br/>Check file existence"]
    
    FinalTargets["Target.t list"]
    
    TargetFile --> ReadFile
    ReadFile --> ScanningRoots
    ReadFile --> DirectTargets
    
    ScanningRoots --> FindTargets
    FindTargets --> CoreTargeting
    CoreTargeting --> FinalTargets
    
    DirectTargets --> FilterExisting
    FilterExisting --> FinalTargets
```

Sources: [src/core_scan/Core_scan.ml:342-379]()

### File Existence Filtering

The `filter_existing_targets` function ensures all targets exist before scanning, generating skipped target records for missing files:

```
Target.t with path /tmp/missing.py
→ Sys_.Fpath.exists() = false
→ Generate Out.skipped_target { reason = Nonexistent_file; ... }
```

Sources: [src/core_scan/Core_scan.ml:258-286]()

## Parallel Execution Architecture

The Core Scanning Engine supports two parallel execution backends: **Parmap** (fork-based multiprocessing) and **Eio** (multicore OCaml with domains).

### Execution Backend Selection

```mermaid
graph TB
    Config["Core_scan_config.t<br/>num_jobs, use_parmap"]
    
    CheckParmap{{"config.par_conf?"}}
    
    Parmap["Parallelism_config.Process<br/>Parmap_targets.map_targets"]
    Fork["Fork child processes<br/>Unix.fork()"]
    
    Eio["Parallelism_config.Eio_executor<br/>Concurrent_map_targets.map_targets"]
    Domains["OCaml 5 Domains<br/>Eio.Domain_manager"]
    
    Config --> CheckParmap
    CheckParmap -->|"Process"| Parmap
    CheckParmap -->|"Eio_executor"| Eio
    
    Parmap --> Fork
    Eio --> Domains
```

Sources: [src/core_scan/Core_scan.ml:762-773]()

### iter_targets_and_get_matches_and_exn_to_errors

This is the core parallel execution function that processes all targets. It maps the `process_target` handler function across all targets in parallel.

**Function Signature**:
```
iter_targets_and_get_matches_and_exn_to_errors :
  < Cap.fork ; Cap.memory_limit > ->
  Core_scan_config.t ->
  target_handler ->
  Target.t list ->
  (matches_single_file_with_time list * Target.t list)
```

**Per-Target Processing** (`process_target` closure):

```mermaid
graph TB
    Target["Target.t"]
    
    Setup["Setup<br/>- Empty profiling<br/>- Set Domain.DLS.Rule.last_matched_rule"]
    
    MemoryLimit["Memory_limit.run_with_memory_limit<br/>max_memory_mb limit"]
    
    HandleTarget["handle_target(target)<br/>Calls Match_rules.check"]
    
    Timeout["Catch Match_rules.File_timeout"]
    OOM["Catch Out_of_memory"]
    StackOverflow["Catch Stack_overflow"]
    
    Results["Core_result.matches_single_file<br/>(matches, errors, profiling)"]
    
    AddTime["Core_result.add_run_time<br/>Attach execution time"]
    
    Progress["print_cli_progress<br/>Print '.' for pysemgrep"]
    
    Output["(matches_single_file_with_time, Some target)"]
    
    Target --> Setup
    Setup --> MemoryLimit
    MemoryLimit --> HandleTarget
    
    HandleTarget --> Results
    HandleTarget --> Timeout
    HandleTarget --> OOM
    HandleTarget --> StackOverflow
    
    Timeout --> Results
    OOM --> Results
    StackOverflow --> Results
    
    Results --> AddTime
    AddTime --> Progress
    Progress --> Output
```

**Exception Handling Details**:

| Exception | Handler | Result |
|-----------|---------|--------|
| `Match_rules.File_timeout rule_ids` | `errors_of_timeout_or_memory_exn` | Generate `Out.Timeout` error for each rule_id |
| `Out_of_memory` | `errors_of_timeout_or_memory_exn` | Generate `Out.OutOfMemory` error |
| `Stack_overflow` | `errors_of_timeout_or_memory_exn` | Generate `Out.StackOverflow` error |
| Other exceptions | `E.exn_to_error` | Convert to Core_error.t with file location |

Sources: [src/core_scan/Core_scan.ml:665-785](), [src/core_scan/Core_scan.ml:565-598]()

### Memory and Timeout Management

**Memory Limit**: `Memory_limit.run_with_memory_limit` sets up a GC alarm that checks memory usage periodically:
- Configured via `config.max_memory_mb`
- Raises `Out_of_memory` when limit exceeded
- Context function `get_context_for_memory_limit` provides debugging info

**Timeout Limit**: Timeouts are managed per-rule in `Match_rules.check` (not per-file):
- Each rule gets `config.timeout` seconds
- After `config.timeout_threshold` timeouts, raises `File_timeout`
- Uses `Time_limit.set_timeout_opt` with optional Eio-based GC alarm

Sources: [src/core_scan/Core_scan.ml:546-552](), [src/core_scan/Core_scan.ml:693-713]()

## Match Processing and Aggregation

### match_rules Function

The `match_rules` function is a convenience wrapper around `Match_rules.check` that:
1. Constructs `Match_env.xconfig` from scan config
2. Sets up timeout configuration
3. Invokes the pattern matching engine
4. Returns matches for a single target

```mermaid
graph LR
    Config["Core_scan_config.t"]
    Rules["Rule.t list"]
    Xtarget["Xtarget.t<br/>(file, lang, AST)"]
    
    Xconf["Match_env.xconfig<br/>config, prefilter_policy"]
    TimeoutConf["Match_rules.timeout_config<br/>{timeout, threshold, caps, eio}"]
    
    MatchRules["Match_rules.check()<br/>Pattern matching + taint"]
    
    MatchResult["Core_result.matches_single_file<br/>{matches, errors, profiling}"]
    
    Config --> Xconf
    Config --> TimeoutConf
    Rules --> MatchRules
    Xtarget --> MatchRules
    Xconf --> MatchRules
    TimeoutConf --> MatchRules
    
    MatchRules --> MatchResult
```

Sources: [src/core_scan/Core_scan.ml:876-906]()

### Result Aggregation

After parallel execution, `iter_targets_and_get_matches_and_exn_to_errors` returns:
- `matches`: List of `matches_single_file_with_time` (one per target)
- `scanned`: List of `Target.t` that were actually scanned (excludes skipped files)

The main `scan` function then aggregates these results:

```mermaid
graph TB
    ParallelResults["List of matches_single_file_with_time"]
    
    ExtractMatches["Extract all matches<br/>List.concat_map .matches"]
    ProcessMatches["Process matches<br/>mk_processed_match(pm)"]
    
    FilterTooMany["filter_files_with_too_many_matches<br/>max_match_per_file threshold"]
    GenerateTimeouts["Convert excess matches to Timeout errors"]
    
    ExtractErrors["Extract all errors<br/>List.concat_map .errors"]
    MergeErrors["Merge with filter errors<br/>List.flatten"]
    
    AggregateProf["Aggregate profiling<br/>List.fold_left merge_profiling"]
    
    CoreResult["Core_result.t<br/>{processed_matches, errors, profiling, ...}"]
    
    ParallelResults --> ExtractMatches
    ExtractMatches --> ProcessMatches
    ProcessMatches --> FilterTooMany
    FilterTooMany --> GenerateTimeouts
    
    ParallelResults --> ExtractErrors
    GenerateTimeouts --> MergeErrors
    ExtractErrors --> MergeErrors
    
    ParallelResults --> AggregateProf
    
    ProcessMatches --> CoreResult
    MergeErrors --> CoreResult
    AggregateProf --> CoreResult
```

Sources: [src/core_scan/Core_scan.ml:1012-1043]()

### Too Many Matches Filtering

The `filter_files_with_too_many_matches_and_transform_as_timeout` function protects against rules that generate excessive matches:

**Algorithm**:
1. Group matches by file path
2. For each file with > `max_match_per_file` matches:
   - Remove all matches for that file
   - Generate a `TooManyMatches` error
   - Generate `skipped_target` entries for each offending rule
   - Log the most offending rule (highest match count)

**Example**:
```
File: app.js
Matches: 15,000 (exceeds limit of 10,000)
Offending rules:
  - rule-1: 8,000 matches
  - rule-2: 5,000 matches
  - rule-3: 2,000 matches
→ Remove all 15,000 matches
→ Generate TooManyMatches error pointing to rule-1
→ Generate 3 skipped_target entries
```

Sources: [src/core_scan/Core_scan.ml:163-245]()

## Post-Processing Pipeline

After match aggregation, the results go through several post-processing steps.

### Post-Processing Functions

```mermaid
graph TB
    RawMatches["Core_result.processed_match list<br/>Raw matches from engine"]
    
    PostNosemgrep["post_nosemgrep()<br/>Filter ignored matches"]
    FilterIgnored["Nosemgrep.filter_ignored<br/>Check '# nosemgrep' comments"]
    
    PostAutofix["post_autofix()<br/>Generate autofix edits"]
    ApplyFix["Autofix.make_autofix<br/>Create Textedit.t"]
    
    Dedup["Core_json_output.dedup_and_sort<br/>Remove duplicates"]
    UniqueKey["core_unique_key<br/>(rule_id, path, offset, message)"]
    
    FinalMatches["Final processed_match list"]
    
    RawMatches --> PostNosemgrep
    PostNosemgrep --> FilterIgnored
    FilterIgnored --> PostAutofix
    PostAutofix --> ApplyFix
    ApplyFix --> Dedup
    Dedup --> UniqueKey
    UniqueKey --> FinalMatches
```

### Nosemgrep Filtering

The `post_nosemgrep` function marks matches as ignored if they have `# nosemgrep` comments:

**Logic**:
1. For each match `pm`, check if location has suppression comment
2. `Nosemgrep.rule_is_ignored(pm.rule_id, pm.range_loc)` searches for:
   - `# nosemgrep`
   - `# nosemgrep: rule-id`
   - `# nosem`
3. If ignored:
   - `strict=true`: Keep match but set `is_ignored=true`
   - `strict=false`: Remove match entirely

Sources: [src/core_scan/Core_scan.ml:1220-1241]()

### Autofix Generation

The `post_autofix` function generates `Textedit.t` edits for matches that have fix patterns:

**Process**:
1. Check if `pm.rule_id.fix` or `pm.rule_id.fix_regexp` is defined
2. Call `Autofix.make_autofix` with:
   - Fix template (with metavariable interpolation)
   - Metavariable bindings from match
   - Match location
3. Generate `Textedit.t { path; range; replacement_text }`

Sources: [src/core_scan/Core_scan.ml:1243-1256]()

### Deduplication

The `dedup_and_sort` function removes duplicate matches using a hash table keyed by `core_unique_key`:

**Unique Key Components**:
```
(rule_id: string,
 path: string,
 start_offset: int,
 end_offset: int,
 message: string option,
 dataflow_trace: string option)
```

**Deduplication Priority**: For secrets validation, prefer matches with `validation_state = Confirmed_valid`.

Sources: [src/reporting/Core_json_output.ml:153-190]()

## Output and Result Types

### Core_result.t Structure

The final scan result is packaged in `Core_result.t`:

| Field | Type | Description |
|-------|------|-------------|
| `processed_matches` | `processed_match list` | Final matches after post-processing |
| `errors` | `Core_error.t list` | All errors encountered |
| `fixpoint_timeouts` | `Core_error.t list` | Separate timeout tracking for taint fixpoint |
| `scanned` | `Target.t list` | Targets that were processed |
| `skipped_targets` | `skipped_target list` | Targets that were skipped |
| `skipped_rules` | `invalid_rule list` | Rules that couldn't be parsed |
| `valid_rules` | `Rule.rule list` | Successfully parsed rules |
| `rules_with_targets` | `Rule.rule list` | Subset that matched targets |
| `profiling` | `Core_profiling.t option` | Detailed timing information |
| `explanations` | `Matching_explanation.t list option` | Debug info for `-matching_explanations` |

### processed_match Structure

```
type processed_match = {
  pm : Core_match.t;           (* Raw match from engine *)
  is_ignored : bool;           (* Set by nosemgrep filter *)
  autofix_edit : Textedit.t option;  (* Generated autofix *)
}
```

Sources: [src/core/Core_result.ml:60-86](), [src/core/Core_result.mli:14-19]()

## Performance Profiling

### Core_quick_profiling

Quick profiling tracks high-level metrics without detailed timing:

| Metric | Meaning |
|--------|---------|
| `num_rules` | Total rules loaded |
| `num_rules_with_file_prefilters` | Rules with prefilter optimization |
| `num_rules_selected` | Rules after filtering by targets |

Sources: [src/core_scan/Core_scan.ml:278-280]()

### Core_profiling

Detailed profiling (enabled with `-json_time`) tracks:

- **Parse times**: Per-file parsing duration
- **Match times**: Per-rule, per-file matching duration
- **Rule profiling**: `Core_profiling.rule_profiling` for each rule

**Profiling Aggregation**: The `Core_quick_profiling.add_rule_profiling` function merges profiling from multiple matches:

```
Match 1: parse_time=0.1s, match_time=0.5s
Match 2: parse_time=0.2s, match_time=0.3s
→ Aggregate: parse_time=0.3s, match_time=0.8s
```

Sources: [src/core_scan/Core_scan.ml:1070-1086]()

## Logging and Telemetry

### Logging Functions

The Core Scanning Engine provides structured logging at various stages:

**log_scan_inputs**: Logs input statistics before scanning:
```ocaml
Logs.info "scan: processing %d files (skipping %d), with %d rules (skipping %d)"
  num_targets num_skipped num_rules num_invalid
```

**log_scan_results**: Logs output statistics after scanning:
```ocaml
Logs.debug "scan: found %d matches, %d errors (scanned %d targets, skipped %d)"
  num_matches num_errors scanned skipped
```

Sources: [src/core_scan/Core_scan.ml:499-541]()

### Tracing Integration

The scan process integrates with OpenTelemetry tracing:

```mermaid
graph TB
    Telemetry["config.telemetry<br/>Telemetry.config"]
    
    TopLevel["Tracing.with_span 'scan'<br/>Top-level scan span"]
    AddData["Tracing.add_data<br/>{num_rules, num_targets, ...}"]
    
    PerTarget["handle_target_with_trace<br/>Per-target span"]
    TargetData["Span data: filename, num_bytes"]
    
    Telemetry --> TopLevel
    TopLevel --> AddData
    TopLevel --> PerTarget
    PerTarget --> TargetData
```

**Trace Data**:
- Top-level: Rule count, target count, error count
- Per-target: Filename, file size, target type
- Result: Match count, error count

Sources: [src/core_scan/Core_scan.ml:477-497](), [src/core_scan/Core_scan.ml:909-925]()

## CLI Progress Reporting

For pysemgrep integration, the Core Scanning Engine provides progress indicators via stdout:

### print_cli_progress

Prints a `.` after each file is processed (when `output_format = Json true`):

```ocaml
match config.output_format with
| Json true -> UConsole.print "."
| _ -> ()
```

**Usage**: Pysemgrep reads these dots to update its progress bar in real-time.

### print_cli_additional_targets

Prints the number of additional targets discovered by extract-mode rules:

```ocaml
match config.output_format with
| Json true -> UConsole.print (string_of_int n)
| _ -> ()
```

Sources: [src/core_scan/Core_scan.ml:138-152](), [src/core_scan/Core_scan.mli:98-109]()

## Usage Examples

### From semgrep-core CLI

The `Core_CLI.ml` module invokes `Core_scan.scan` directly:

```ocaml
let run caps (config : Core_scan_config.t) : unit =
  let res = Core_scan.scan caps config in
  output_core_results caps res config
```

Sources: [src/core_cli/Core_CLI.ml:694-698]()

### From osemgrep

The `Scan_subcommand.ml` module wraps Core_scan for osemgrep:

```ocaml
let { run } : Core_runner.func = mk_core_run_for_osemgrep caps conf in
run ?file_match_hook conf.core_runner_conf conf.targeting_conf
  (rules, invalid_rules) targets
```

Sources: [src/osemgrep/cli_scan/Scan_subcommand.ml:522-527]()

### Testing

Tests invoke `Core_scan.scan` with custom configurations:

```ocaml
let config = {
  Core_scan_config.default with
  rule_source = Rules test_rules;
  target_source = Targets test_targets;
  num_jobs = Force 1;
}
let result = Core_scan.scan caps config
```

Sources: [src/core_scan/Core_scan.ml:115-116]()

---

# Page: Language Parsers

# Language Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/tests/default/e2e/rules/multi_config_fail/error.yaml](cli/tests/default/e2e/rules/multi_config_fail/error.yaml)
- [languages/bash/generic/Bash_to_generic.mli](languages/bash/generic/Bash_to_generic.mli)
- [languages/bash/tree-sitter/Parse_bash_tree_sitter.mli](languages/bash/tree-sitter/Parse_bash_tree_sitter.mli)
- [languages/dockerfile/ast/AST_dockerfile.ml](languages/dockerfile/ast/AST_dockerfile.ml)
- [languages/dockerfile/ast/AST_dockerfile_loc.ml](languages/dockerfile/ast/AST_dockerfile_loc.ml)
- [languages/dockerfile/ast/AST_dockerfile_loc.mli](languages/dockerfile/ast/AST_dockerfile_loc.mli)
- [languages/dockerfile/generic/Dockerfile_to_generic.ml](languages/dockerfile/generic/Dockerfile_to_generic.ml)
- [languages/dockerfile/generic/Dockerfile_to_generic.mli](languages/dockerfile/generic/Dockerfile_to_generic.mli)
- [languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.ml](languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.ml)
- [languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.mli](languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.mli)
- [languages/php/menhir/lexer_php.mll](languages/php/menhir/lexer_php.mll)
- [libs/lib_parsing/Parsing_helpers.ml](libs/lib_parsing/Parsing_helpers.ml)
- [libs/lib_parsing/Pos.ml](libs/lib_parsing/Pos.ml)
- [libs/lib_parsing/Pos.mli](libs/lib_parsing/Pos.mli)
- [libs/lib_parsing/Tok.ml](libs/lib_parsing/Tok.ml)
- [libs/lib_parsing/Tok.mli](libs/lib_parsing/Tok.mli)
- [libs/lib_parsing/Unit_tok.ml](libs/lib_parsing/Unit_tok.ml)
- [src/core/Core_error.ml](src/core/Core_error.ml)
- [src/core/Core_error.mli](src/core/Core_error.mli)
- [src/core/Core_result.ml](src/core/Core_result.ml)
- [src/core/Core_result.mli](src/core/Core_result.mli)
- [src/core_cli/Core_CLI.ml](src/core_cli/Core_CLI.ml)
- [src/core_cli/Core_CLI.mli](src/core_cli/Core_CLI.mli)
- [src/core_scan/Core_scan.ml](src/core_scan/Core_scan.ml)
- [src/core_scan/Core_scan.mli](src/core_scan/Core_scan.mli)
- [src/core_scan/Core_scan_config.ml](src/core_scan/Core_scan_config.ml)
- [src/engine/Match_env.ml](src/engine/Match_env.ml)
- [src/engine/Match_rules.ml](src/engine/Match_rules.ml)
- [src/engine/Match_rules.mli](src/engine/Match_rules.mli)
- [src/engine/Match_search_mode.ml](src/engine/Match_search_mode.ml)
- [src/engine/Match_search_mode.mli](src/engine/Match_search_mode.mli)
- [src/engine/tests/Test_compare_matches.ml](src/engine/tests/Test_compare_matches.ml)
- [src/engine/tests/Test_engine.ml](src/engine/tests/Test_engine.ml)
- [src/engine/tests/Unit_engine.ml](src/engine/tests/Unit_engine.ml)
- [src/metachecking/Check_rule.ml](src/metachecking/Check_rule.ml)
- [src/metachecking/Check_rule.mli](src/metachecking/Check_rule.mli)
- [src/metachecking/Test_metachecking.ml](src/metachecking/Test_metachecking.ml)
- [src/metachecking/Translate_rule.ml](src/metachecking/Translate_rule.ml)
- [src/metachecking/Unit_metachecking.ml](src/metachecking/Unit_metachecking.ml)
- [src/osemgrep/cli_scan/Scan_subcommand.ml](src/osemgrep/cli_scan/Scan_subcommand.ml)
- [src/osemgrep/core/Error.ml](src/osemgrep/core/Error.ml)
- [src/osemgrep/core/Error.mli](src/osemgrep/core/Error.mli)
- [src/osemgrep/core/Migration.ml](src/osemgrep/core/Migration.ml)
- [src/osemgrep/core/Migration.mli](src/osemgrep/core/Migration.mli)
- [src/osemgrep/core_runner/Core_runner.ml](src/osemgrep/core_runner/Core_runner.ml)
- [src/osemgrep/core_runner/Core_runner.mli](src/osemgrep/core_runner/Core_runner.mli)
- [src/parsing/Parse_rule.ml](src/parsing/Parse_rule.ml)
- [src/parsing/Parse_rule_formula.ml](src/parsing/Parse_rule_formula.ml)
- [src/parsing/Parse_rule_formula.mli](src/parsing/Parse_rule_formula.mli)
- [src/parsing/Parse_rule_helpers.ml](src/parsing/Parse_rule_helpers.ml)
- [src/parsing/Parse_rule_helpers.mli](src/parsing/Parse_rule_helpers.mli)
- [src/reporting/Core_json_output.ml](src/reporting/Core_json_output.ml)
- [src/reporting/Nosemgrep.ml](src/reporting/Nosemgrep.ml)
- [src/rule/Rule.ml](src/rule/Rule.ml)
- [tests/patterns/dockerfile/cmd-ellipsis.dockerfile](tests/patterns/dockerfile/cmd-ellipsis.dockerfile)
- [tests/patterns/dockerfile/cmd-ellipsis.sgrep](tests/patterns/dockerfile/cmd-ellipsis.sgrep)
- [tests/patterns/dockerfile/cmd-named-ellipsis.dockerfile](tests/patterns/dockerfile/cmd-named-ellipsis.dockerfile)
- [tests/patterns/dockerfile/cmd-named-ellipsis.sgrep](tests/patterns/dockerfile/cmd-named-ellipsis.sgrep)
- [tests/patterns/dockerfile/entrypoint-ellipsis.dockerfile](tests/patterns/dockerfile/entrypoint-ellipsis.dockerfile)
- [tests/patterns/dockerfile/healthcheck-ellipsis.dockerfile](tests/patterns/dockerfile/healthcheck-ellipsis.dockerfile)
- [tests/patterns/dockerfile/healthcheck-ellipsis.sgrep](tests/patterns/dockerfile/healthcheck-ellipsis.sgrep)
- [tests/patterns/dockerfile/healthcheck-options-cmd-ellipsis.dockerfile](tests/patterns/dockerfile/healthcheck-options-cmd-ellipsis.dockerfile)
- [tests/patterns/dockerfile/healthcheck-options-cmd-ellipsis.sgrep](tests/patterns/dockerfile/healthcheck-options-cmd-ellipsis.sgrep)
- [tests/patterns/dockerfile/strings.dockerfile](tests/patterns/dockerfile/strings.dockerfile)
- [tests/patterns/dockerfile/strings.sgrep](tests/patterns/dockerfile/strings.sgrep)

</details>



## Purpose and Scope

This document explains how Semgrep converts source code into Abstract Syntax Trees (ASTs) that can be matched against patterns. The focus is on the tree-sitter-based parsing architecture, the conversion to a generic AST representation, and the handling of embedded languages.

For information about pattern matching on ASTs, see [Pattern Matching Engine](#2.1). For rule parsing, see [Parse_rule.ml](). For the overall scan orchestration that invokes parsing, see [Core Scanning Engine](#2.2).

## Parser Architecture Overview

Semgrep supports 35+ programming languages through a unified parsing interface. Each language parser is responsible for:

1. Converting source code text into a Concrete Syntax Tree (CST) using tree-sitter
2. Transforming the CST into `AST_generic.program`
3. Handling embedded languages (e.g., Bash in Dockerfile, SQL in code)
4. Collecting skipped tokens for error reporting

```mermaid
graph TB
    SourceFile["Source File<br/>(Fpath.t)"]
    LangDetection["Language Detection<br/>Lang.t from file extension"]
    ParseTarget["Parse_target.parse_and_resolve_name"]
    
    subgraph "Parser Selection"
        TreeSitterParser["Tree-sitter Parser<br/>Parse_*_tree_sitter.ml"]
        PfffParser["Pfff Parser<br/>(legacy)"]
    end
    
    subgraph "Tree-sitter Parsing"
        TSLib["Tree-sitter C Library<br/>tree-sitter-{lang}"]
        CST["Concrete Syntax Tree<br/>Tree_sitter_run.Tree.t"]
        ASTConverter["CST to AST Converter<br/>Boilerplate.ml mappings"]
    end
    
    GenericAST["Generic AST<br/>AST_generic.program"]
    NameResolution["Name Resolution<br/>Naming_AST.resolve"]
    SkippedTokens["Skipped Tokens<br/>Tok.location list"]
    
    SourceFile --> LangDetection
    LangDetection --> ParseTarget
    ParseTarget --> TreeSitterParser
    ParseTarget --> PfffParser
    
    TreeSitterParser --> TSLib
    TSLib --> CST
    CST --> ASTConverter
    ASTConverter --> GenericAST
    
    GenericAST --> NameResolution
    NameResolution --> GenericAST
    CST --> SkippedTokens
    
    style GenericAST fill:#f9f9f9
    style TreeSitterParser fill:#f9f9f9
```

**Sources:** [src/core_scan/Core_scan.ml:385-394](), [src/parsing/Parse_target.ml]()

## Entry Point and Flow

The parsing entry point is `Core_scan.parse_and_resolve_name`, which is called during the scan for each target file:

```mermaid
sequenceDiagram
    participant CoreScan as Core_scan.scan
    participant Parser as parse_and_resolve_name
    participant ParseTarget as Parse_target
    participant LanguageParser as Parse_dockerfile_tree_sitter
    participant TreeSitter as Tree_sitter_run
    participant Naming as Naming_AST
    
    CoreScan->>Parser: parse_and_resolve_name(lang, fpath)
    Parser->>ParseTarget: Parse_target.parse_and_resolve_name
    
    alt tree-sitter available
        ParseTarget->>LanguageParser: parse(fpath)
        LanguageParser->>TreeSitter: parse_source_file(lang, fpath)
        TreeSitter-->>LanguageParser: Tree.t (CST)
        LanguageParser->>LanguageParser: map_tree_sitter_cst(cst)
        LanguageParser-->>ParseTarget: AST_generic.program
    else pfff parser
        ParseTarget->>ParseTarget: pfff_parse(lang, fpath)
        ParseTarget-->>ParseTarget: AST_generic.program
    end
    
    ParseTarget->>Naming: resolve(ast)
    Naming-->>ParseTarget: resolved AST
    
    ParseTarget-->>Parser: Parsing_result2.t
    Parser-->>CoreScan: (ast, skipped_tokens)
```

**Sources:** [src/core_scan/Core_scan.ml:385-394](), [src/parsing/Parse_target.ml]()

## Language Parser Structure

Each language parser follows a consistent structure in `languages/{language}/tree-sitter/Parse_{language}_tree_sitter.ml`:

| Component | Purpose | Key Types |
|-----------|---------|-----------|
| `parse` | Main entry point | `Fpath.t -> Parsing_result2.t` |
| `map_*` functions | CST to AST conversion | `CST.node -> AST_generic.node` |
| `token` | Create tokens with location info | `Tree_sitter_run.Token.t -> Tok.t` |
| `str` | Extract string content | `CST.node -> string wrap` |
| Embedded language handlers | Parse nested languages | Language-specific |

```mermaid
graph LR
    subgraph "Parse_dockerfile_tree_sitter.ml"
        ParseFn["parse()<br/>Main entry point"]
        MapSource["map_source_file()<br/>Top-level CST mapping"]
        MapInstruction["map_*_instruction()<br/>Instruction mappings"]
        TokenFn["token()<br/>Token creation"]
        StrFn["str()<br/>String extraction"]
        EmbeddedHandler["handle_bash_fragment()<br/>Embedded Bash"]
    end
    
    ParseFn --> MapSource
    MapSource --> MapInstruction
    MapInstruction --> TokenFn
    MapInstruction --> StrFn
    MapInstruction --> EmbeddedHandler
    
    style ParseFn fill:#f9f9f9
```

**Sources:** [languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.ml:1-1500]()

## Tree-sitter Integration

Tree-sitter is a parser generator tool that produces fast, incremental parsers. Semgrep integrates tree-sitter parsers through the `Tree_sitter_run` module:

```mermaid
graph TB
    subgraph "Tree-sitter Layer"
        Grammar["Tree-sitter Grammar<br/>grammar.js"]
        CParser["C Parser Library<br/>libtree-sitter-{lang}.so"]
        OCamlBindings["OCaml Bindings<br/>Tree_sitter_run"]
    end
    
    subgraph "Semgrep Integration"
        ParseLang["Parse_{lang}_tree_sitter"]
        CST["CST Tree<br/>Tree_sitter_run.Tree.t"]
        TokenMap["Token Mapping<br/>CST.node -> Tok.t"]
        ASTMap["AST Mapping<br/>CST.node -> AST_generic"]
    end
    
    Grammar --> CParser
    CParser --> OCamlBindings
    OCamlBindings --> ParseLang
    
    ParseLang --> CST
    CST --> TokenMap
    CST --> ASTMap
    
    style CST fill:#f9f9f9
```

The tree-sitter CST provides:
- **Named nodes**: Significant syntactic elements (e.g., `function_definition`, `expression`)
- **Anonymous nodes**: Punctuation and keywords (e.g., `{`, `if`, `;`)
- **Location information**: Byte positions, line/column numbers
- **Error nodes**: Syntax errors with recovery

**Sources:** [Tree_sitter_run module](), [languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.ml:1-100]()

## Generic AST Conversion

All language-specific ASTs are converted to `AST_generic`, a universal intermediate representation:

```mermaid
graph TB
    subgraph "Language-Specific CSTs"
        DockerCST["Dockerfile CST<br/>Tree_sitter_output_t.tree"]
        PythonCST["Python CST"]
        JavaCST["Java CST"]
    end
    
    subgraph "Conversion Layer"
        DockerMap["map_source_file<br/>Dockerfile → Generic"]
        PythonMap["Python converter"]
        JavaMap["Java converter"]
    end
    
    subgraph "Generic AST (AST_generic.ml)"
        Program["type program = <br/>stmt list * tok"]
        Stmt["type stmt =<br/>| DefStmt of definition<br/>| ExprStmt of expr<br/>| Block of stmt list"]
        Expr["type expr =<br/>| L of literal<br/>| N of name<br/>| Call of expr * arguments"]
        Definition["type definition =<br/>| FuncDef of function_definition<br/>| VarDef of variable_definition"]
    end
    
    DockerCST --> DockerMap
    PythonCST --> PythonMap
    JavaCST --> JavaMap
    
    DockerMap --> Program
    PythonMap --> Program
    JavaMap --> Program
    
    Program --> Stmt
    Program --> Definition
    Stmt --> Expr
    
    style Program fill:#f9f9f9
```

Key AST_generic types:

| Type | Purpose | Example |
|------|---------|---------|
| `program` | Top-level structure | `stmt list * tok` |
| `stmt` | Statements | `ExprStmt`, `Block`, `DefStmt` |
| `expr` | Expressions | `Call`, `N (name)`, `L (literal)` |
| `definition` | Definitions | `FuncDef`, `VarDef` |
| `name` | Identifiers | `Id ((str, tok), id_info)` |
| `tok` | Token with location | Position + content |

**Sources:** [AST_generic.ml](), [languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.ml:200-500]()

## Dockerfile Parser Deep Dive

The Dockerfile parser exemplifies the parsing architecture, including embedded language handling:

### Basic Structure Mapping

```mermaid
graph TB
    subgraph "Dockerfile Source"
        Source["FROM ubuntu:20.04<br/>RUN apt-get update<br/>CMD ['/bin/bash']"]
    end
    
    subgraph "Tree-sitter CST"
        SourceFile["source_file"]
        FromInst["from_instruction"]
        RunInst["run_instruction"]
        CmdInst["cmd_instruction"]
        
        SourceFile --> FromInst
        SourceFile --> RunInst
        SourceFile --> CmdInst
    end
    
    subgraph "Generic AST"
        Program["Program<br/>(stmt list)"]
        FromStmt["ExprStmt<br/>(OtherExpr FROM)"]
        RunStmt["ExprStmt<br/>(OtherExpr RUN)"]
        CmdStmt["ExprStmt<br/>(OtherExpr CMD)"]
        
        Program --> FromStmt
        Program --> RunStmt
        Program --> CmdStmt
    end
    
    Source --> SourceFile
    FromInst --> FromStmt
    RunInst --> RunStmt
    CmdInst --> CmdStmt
    
    style Program fill:#f9f9f9
```

The key mapping functions in `Parse_dockerfile_tree_sitter.ml`:

| Function | Input CST Node | Output Generic AST |
|----------|----------------|-------------------|
| `map_source_file` | `source_file` | `AST_generic.program` |
| `map_from_instruction` | `from_instruction` | `AST_generic.stmt` |
| `map_run_instruction` | `run_instruction` | `AST_generic.stmt` (with embedded Bash) |
| `map_cmd_instruction` | `cmd_instruction` | `AST_generic.stmt` |
| `map_image_spec` | `image_spec` | `AST_generic.expr` |

**Sources:** [languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.ml:200-400]()

### Token Creation and Location Tracking

Tokens preserve source location information through the parsing pipeline:

```mermaid
graph LR
    subgraph "Tree-sitter Token"
        TSToken["Tree_sitter_run.Token.t<br/>{start: {row, col, byte}<br/>end: {row, col, byte}<br/>content: string}"]
    end
    
    subgraph "Conversion"
        TokenFn["token(env, tok)<br/>Create Tok.t"]
        StrFn["str(env, node)<br/>Extract (string, tok)"]
    end
    
    subgraph "Semgrep Token"
        TokT["Tok.t<br/>{pos: Pos.t<br/>str: string}"]
        PosT["Pos.t<br/>{file: Fpath.t<br/>line: int<br/>column: int<br/>bytepos: int}"]
    end
    
    TSToken --> TokenFn
    TSToken --> StrFn
    
    TokenFn --> TokT
    TokT --> PosT
    
    style TokT fill:#f9f9f9
```

Example from Dockerfile parser:

```ocaml
(* Create a token with location info *)
let token (env : env) (tok : Tree_sitter_run.Token.t) : Tok.t =
  (* Convert tree-sitter position to Semgrep position *)
  Tok.tok_of_treesitter tok env.file

(* Extract string content with location *)
let str (env : env) (node : CST.node) : string wrap =
  let tok = token env (CST.token node) in
  let content = CST.string_of_node node in
  (content, tok)
```

**Sources:** [languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.ml:100-150](), [libs/lib_parsing/Tok.ml](), [libs/lib_parsing/Pos.ml]()

## Embedded Language Handling

One of the most complex aspects of parsing is handling embedded languages. Dockerfile provides a clear example with Bash commands in `RUN` instructions:

```mermaid
graph TB
    subgraph "Dockerfile Source"
        DockerSrc["RUN apt-get update && \\<br/>    apt-get install -y curl && \\<br/>    rm -rf /var/lib/apt/lists/*"]
    end
    
    subgraph "Parser Detection"
        RunInst["map_run_instruction<br/>Detects RUN command"]
        CheckShell["Check if shell form<br/>(vs exec form)"]
        ExtractCmd["Extract command string"]
    end
    
    subgraph "Bash Parser Invocation"
        BashFragment["Bash fragment parsing"]
        BashParser["Parse_bash_tree_sitter.parse_pattern<br/>Parse as Bash"]
        BashAST["Bash Generic AST"]
    end
    
    subgraph "AST Integration"
        OtherExpr["OtherExpr(OP_Run)<br/>Container for RUN"]
        InnerStmts["Bash statements<br/>embedded in Dockerfile AST"]
    end
    
    DockerSrc --> RunInst
    RunInst --> CheckShell
    CheckShell --> ExtractCmd
    ExtractCmd --> BashFragment
    
    BashFragment --> BashParser
    BashParser --> BashAST
    BashAST --> InnerStmts
    
    RunInst --> OtherExpr
    OtherExpr --> InnerStmts
    
    style BashAST fill:#f9f9f9
    style InnerStmts fill:#f9f9f9
```

### Implementation Details

The Dockerfile parser handles Bash embedding through these steps:

1. **Detection**: `map_run_instruction` identifies shell-form commands
2. **Extraction**: Retrieves the command string from CST
3. **Bash parsing**: Invokes `Parse_bash_tree_sitter.parse_pattern`
4. **AST merging**: Embeds Bash AST as nested statements

Key code structure from [languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.ml:600-800]():

```ocaml
let map_run_instruction (env : env) (node : CST.run_instruction) : stmt =
  match node with
  | `RUN_tok_shell_cmd (run_tok, shell_cmd) ->
      (* Extract the shell command string *)
      let cmd_str = str env shell_cmd in
      
      (* Parse as Bash *)
      let bash_ast = parse_bash_fragment env cmd_str in
      
      (* Wrap in OtherExpr for Dockerfile context *)
      let run_expr = OtherExpr (OP_Run, [Expr bash_ast]) in
      ExprStmt (run_expr, sc)
      
  | `RUN_tok_json_str_array (run_tok, array) ->
      (* Exec form - array of strings, no Bash parsing needed *)
      map_string_array env array
```

### Challenges and Solutions

| Challenge | Solution |
|-----------|----------|
| **Bash syntax ambiguity** | Use tree-sitter-bash grammar for precise parsing |
| **Multi-line commands** | Preserve line breaks and comments in tokens |
| **Variable expansion** | Parse as Bash variables, match in pattern engine |
| **Error recovery** | Treat parse failures as opaque strings |
| **Token offsets** | Adjust token positions relative to RUN instruction |

**Sources:** [languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.ml:600-1000]()

## Parser Selection and Language Detection

Semgrep determines which parser to use based on file extension and user-specified language:

```mermaid
graph TB
    TargetFile["Target File<br/>Fpath.t"]
    ExtDetect["File extension detection<br/>Lang.lang_of_filename_exn"]
    LangType["Lang.t<br/>(e.g., Lang.Dockerfile)"]
    
    subgraph "Parser Selection"
        TSAvailable["Tree-sitter available?<br/>Check Parsing_plugin"]
        TSParser["Parse_{lang}_tree_sitter.parse"]
        PfffParser["Pfff parser (legacy)"]
        GenericParser["Parse_generic.parse"]
    end
    
    TargetFile --> ExtDetect
    ExtDetect --> LangType
    LangType --> TSAvailable
    
    TSAvailable -->|Yes| TSParser
    TSAvailable -->|No| PfffParser
    TSAvailable -->|Generic fallback| GenericParser
    
    style TSParser fill:#f9f9f9
```

Language-to-parser mapping:

| Language | Parser Module | File Extensions | Embedded Languages |
|----------|--------------|-----------------|-------------------|
| Dockerfile | `Parse_dockerfile_tree_sitter` | `.dockerfile`, `Dockerfile` | Bash |
| Python | `Parse_python_tree_sitter` | `.py` | None |
| JavaScript | `Parse_js_tree_sitter` | `.js` | None |
| Go | `Parse_go_tree_sitter` | `.go` | None |
| Java | `Parse_java_tree_sitter` | `.java` | None |
| TypeScript | `Parse_typescript_tree_sitter` | `.ts` | None |

**Sources:** [src/parsing/Parse_target.ml](), [languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.ml:1-50]()

## Error Handling and Recovery

Parsers collect errors and skipped tokens for reporting:

```mermaid
graph TB
    subgraph "Parsing Process"
        Parse["parse() attempt"]
        TSErrors["Tree-sitter error nodes"]
        SyntaxError["Syntax errors in CST"]
    end
    
    subgraph "Error Collection"
        SkippedTokens["Skipped tokens<br/>Tok.location list"]
        ErrorNodes["ERROR CST nodes<br/>with recovery"]
        PartialAST["Partial AST<br/>(best-effort)"]
    end
    
    subgraph "Error Reporting"
        ParseError["Core_error.t<br/>ParseError type"]
        ErrorLoc["Error location<br/>from skipped tokens"]
        UserMessage["Formatted error<br/>for user output"]
    end
    
    Parse --> TSErrors
    TSErrors --> ErrorNodes
    TSErrors --> SkippedTokens
    
    ErrorNodes --> PartialAST
    SkippedTokens --> ParseError
    ParseError --> ErrorLoc
    ErrorLoc --> UserMessage
    
    style PartialAST fill:#f9f9f9
    style ParseError fill:#f9f9f9
```

The `Parsing_result2.t` type tracks both successful parsing and errors:

```ocaml
type t = {
  ast : AST_generic.program;
  skipped_tokens : Tok.location list;
  stat : parsing_stat;
}
```

**Sources:** [src/parsing/Parse_target.ml](), [src/core/Core_error.ml:40-82]()

## Name Resolution

After parsing, the AST undergoes name resolution to connect identifier uses to their definitions:

```mermaid
graph LR
    GenericAST["Generic AST<br/>(after parsing)"]
    Naming["Naming_AST.resolve<br/>Name resolution"]
    
    subgraph "Resolution Steps"
        CollectDefs["Collect definitions<br/>(functions, variables)"]
        ResolveRefs["Resolve references<br/>(identifier uses)"]
        UpdateInfo["Update id_info<br/>(id_resolved field)"]
    end
    
    ResolvedAST["Resolved AST<br/>(with id_info filled)"]
    
    GenericAST --> Naming
    Naming --> CollectDefs
    CollectDefs --> ResolveRefs
    ResolveRefs --> UpdateInfo
    UpdateInfo --> ResolvedAST
    
    style ResolvedAST fill:#f9f9f9
```

Name resolution populates the `id_info` field in `AST_generic.name`:

```ocaml
type name = ident * name_info

type name_info = {
  name_qualifier: name_qualifier option;
  name_typeargs: type_argument list option;
  id_info: id_info;
}

(* id_info tracks resolved definitions *)
type id_info = {
  id_resolved: resolved_name ref;
  id_type: type_ option ref;
  id_const_literal: svalue option ref;
}
```

**Sources:** [src/core_scan/Core_scan.ml:385-394](), [AST_generic.ml]()

## Parser Testing

Parsers are tested through multiple layers:

```mermaid
graph TB
    subgraph "Test Infrastructure"
        UnitEngine["Unit_engine.ml<br/>Language test suites"]
        TestFiles["tests/patterns/{lang}/<br/>*.{ext} target files"]
        PatternFiles["tests/patterns/{lang}/<br/>*.sgrep pattern files"]
    end
    
    subgraph "Test Execution"
        ParseTest["Test_parsing.test_parse_tree_sitter"]
        DumpAST["dump_ast action<br/>-dump_ast"]
        CompareOutput["Compare against expected<br/>golden output"]
    end
    
    subgraph "Validation"
        ASTValid["AST well-formed"]
        RoundTrip["Round-trip possible"]
        MatchWorks["Patterns match correctly"]
    end
    
    UnitEngine --> TestFiles
    UnitEngine --> PatternFiles
    TestFiles --> ParseTest
    PatternFiles --> ParseTest
    
    ParseTest --> DumpAST
    DumpAST --> CompareOutput
    
    CompareOutput --> ASTValid
    CompareOutput --> RoundTrip
    CompareOutput --> MatchWorks
    
    style UnitEngine fill:#f9f9f9
```

Test organization:
- `tests/patterns/{language}/`: Language-specific test cases
- `tests/patterns/POLYGLOT/`: Cross-language test patterns
- Each test has a target file (`.{ext}`) and pattern file (`.sgrep`)
- Tests verify both parsing and pattern matching

**Sources:** [src/engine/tests/Unit_engine.ml:50-150](), [src/engine/tests/Test_engine.ml]()

## Summary

The Semgrep language parser system:

1. **Unifies 35+ languages** through tree-sitter integration and `AST_generic`
2. **Preserves location information** via `Tok.t` and `Pos.t` for accurate reporting
3. **Handles embedded languages** (e.g., Bash in Dockerfile) through recursive parsing
4. **Provides error recovery** with partial ASTs and skipped token tracking
5. **Enables pattern matching** through a normalized generic AST representation

Key modules:
- `Parse_target.parse_and_resolve_name`: Main entry point
- `Parse_{lang}_tree_sitter`: Language-specific parsers (e.g., Dockerfile)
- `Tree_sitter_run`: Tree-sitter C library bindings
- `AST_generic`: Universal intermediate representation
- `Naming_AST`: Name resolution pass

**Sources:** [src/core_scan/Core_scan.ml:385-394](), [languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.ml](), [AST_generic.ml](), [Tree_sitter_run module]()

---

# Page: Taint Analysis

# Taint Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/engine/Match_taint_spec.ml](src/engine/Match_taint_spec.ml)
- [src/engine/Match_taint_spec.mli](src/engine/Match_taint_spec.mli)
- [src/engine/Match_tainting_mode.ml](src/engine/Match_tainting_mode.ml)
- [src/engine/Match_tainting_mode.mli](src/engine/Match_tainting_mode.mli)
- [src/engine/tests/Test_dataflow_tainting.ml](src/engine/tests/Test_dataflow_tainting.ml)
- [src/tainting/Dataflow_tainting.ml](src/tainting/Dataflow_tainting.ml)
- [src/tainting/Dataflow_tainting.mli](src/tainting/Dataflow_tainting.mli)
- [src/tainting/Shape_and_sig.ml](src/tainting/Shape_and_sig.ml)
- [src/tainting/Taint.ml](src/tainting/Taint.ml)
- [src/tainting/Taint.mli](src/tainting/Taint.mli)
- [src/tainting/Taint_lval_env.ml](src/tainting/Taint_lval_env.ml)
- [src/tainting/Taint_lval_env.mli](src/tainting/Taint_lval_env.mli)
- [src/tainting/Taint_pro_hooks.ml](src/tainting/Taint_pro_hooks.ml)
- [src/tainting/Taint_rule_inst.ml](src/tainting/Taint_rule_inst.ml)
- [src/tainting/Taint_shape.ml](src/tainting/Taint_shape.ml)
- [src/tainting/Taint_shape.mli](src/tainting/Taint_shape.mli)
- [src/tainting/Taint_spec_preds.ml](src/tainting/Taint_spec_preds.ml)
- [tests/patterns/java/cp_try_return.java](tests/patterns/java/cp_try_return.java)
- [tests/patterns/java/partial_try.java](tests/patterns/java/partial_try.java)

</details>



This document describes Semgrep's taint analysis engine, which tracks the flow of potentially untrusted data through programs to detect security vulnerabilities. Taint analysis identifies when data from untrusted sources reaches sensitive functions (sinks) without proper validation or sanitization, enabling the detection of vulnerabilities like SQL injection, XSS, and command injection.

## Overview of Taint Analysis

Taint analysis in Semgrep is implemented as a dataflow analysis that tracks the propagation of "taint" (metadata indicating potential untrustworthiness) through program execution paths. The analysis is path-insensitive but field-sensitive with **shape tracking**, allowing it to track taint at the level of individual object fields and through complex data structures.

```mermaid
flowchart TD
    subgraph "Taint Rule Components"
        source["pattern-sources\n(where taint originates)"]
        sink["pattern-sinks\n(where taint shouldn't reach)"]
        sanitizer["pattern-sanitizers\n(remove taint)"]
        propagator["pattern-propagators\n(custom taint flow)"]
    end

    subgraph "Taint Analysis Process"
        rule["Rule.taint_rule"] --> matchTaint["Match_taint_spec.taint_config_of_rule"]
        matchTaint --> taintInst["Taint_rule_inst.t"]
        taintInst --> cfg["CFG_build.cfg_of_fdef"]
        cfg --> dataflow["Dataflow_tainting.fixpoint"]
        dataflow --> effects["Shape_and_sig.Effects.t"]
        effects --> findings["Core_match.t findings"]
    end

    source --> rule
    sink --> rule
    sanitizer --> rule
    propagator --> rule
```

Sources:
- [src/tainting/Dataflow_tainting.ml:46-61]()
- [src/engine/Match_tainting_mode.ml:36-39]()
- [src/engine/Match_tainting_mode.ml:293-303]()

The taint analysis system consists of several interconnected components:

1. **Source and Sink Specification**: Rules define pattern formulas that identify where tainted data originates (sources) and where it shouldn't reach (sinks).

2. **Pattern Matching**: The `Match_taint_spec` module matches these patterns against the code to identify concrete instances, producing a `Taint_rule_inst.t`.

3. **Dataflow Analysis**: The `Dataflow_tainting.fixpoint` function runs a specialized dataflow analysis that tracks taint propagation using `Taint_lval_env.t` to map variables to taint.

4. **Shape Tracking**: The `Shape_and_sig.Shape` module tracks taint through complex data structures with field-sensitivity, enabling precise analysis of objects and records.

5. **Finding Generation**: When tainted data reaches a sink, the system generates `Shape_and_sig.Effect.ToSink` effects which are converted to `Core_match.t` findings.

## Core Components

```mermaid
graph TD
    subgraph "Taint Analysis Engine"
        T["Taint.ml\n(Core data structures)"]
        DT["Dataflow_tainting.ml\n(Analysis engine)"]
        MTM["Match_tainting_mode.ml\n(Entry point)"]
        TLV["Taint_lval_env.ml\n(Variable tracking)"]
        TS["Taint_shape.ml\n(Field sensitivity)"]
        MTS["Match_taint_spec.ml\n(Rule processing)"]
        TSM["Taint_spec_match.ml\n(Pattern matching)"]
        TSP["Taint_spec_preds.ml\n(Source/sink predicates)"]
    end

    MTM --> DT
    MTM --> MTS
    DT --> T
    DT --> TLV
    DT --> TS
    DT --> TSM
    DT --> TSP
    MTS --> TSM
    MTS --> TSP
```

Sources:
- [src/tainting/Dataflow_tainting.ml]()
- [src/tainting/Taint.ml]()
- [src/engine/Match_tainting_mode.ml]()
- [src/tainting/Taint_lval_env.ml]()
- [src/tainting/Taint_shape.ml]()
- [src/engine/Match_taint_spec.ml]()

### Taint Representation

The core data structures for taint analysis are defined in `Taint.ml`:

- **Taint**: Contains information about the origin of taint and the path it took through the program.
- **Taint_set**: A set of taints that merges duplicates and selects the most relevant trace.
- **Taints and Shapes**: The system combines taint status with "shapes" to track taint through complex data structures.

```mermaid
classDiagram
    class taint {
        orig: orig
        rev_tokens: rev_tainted_tokens
    }
    
    class orig {
        Src: source
        Var: var
    }
    
    class source {
        call_trace: call_trace
        label: string
        precondition: option
    }
    
    class var {
        Taint_var: lval
        Propagator_var: string
        Taint_in_shape_var: lval
        Control_var
    }
    
    class call_trace {
        PM: pattern_match
        Call: function_call
    }
    
    taint --> orig
    orig --> source
    orig --> var
    source --> call_trace
```

Sources:
- [src/tainting/Taint.ml:172-174]()
- [src/tainting/Taint.ml:166-170]()
- [src/tainting/Taint.ml:243-253]()
- [src/tainting/Taint.ml:91-124]()

### Shape Tracking and Field Sensitivity

Semgrep's taint analysis is field-sensitive through **shape tracking**, which represents the structure of tainted objects and allows tracking taint at the level of individual fields. This is implemented in `Shape_and_sig.Shape`:

Title: Shape Type Hierarchy

```mermaid
classDiagram
    class shape {
        <<union>>
        Bot
        Obj(obj)
        Arg(Taint.arg)
        Fun(Signature.t)
    }
    
    class cell {
        Cell(Xtaint.t, shape)
    }
    
    class obj {
        Fields.t~cell~
    }
    
    class Xtaint {
        <<union>>
        `None
        `Tainted(Taint.taints)
        `Clean
    }
    
    shape --> obj
    obj --> cell
    cell --> shape
    cell --> Xtaint
```

Sources:
- [src/tainting/Shape_and_sig.ml:101-168]()
- [src/tainting/Shape_and_sig.ml:192-195]()
- [src/tainting/Taint_shape.ml:27-58]()

The shape system uses several key types:

- **`shape`**: Can be `Bot` (don't know/care), `Obj` (object/struct with fields), `Arg` (polymorphic parameter shape), or `Fun` (function shape for HOFs).
- **`cell`**: Represents storage with an `Xtaint.t` status (`None`, `Tainted`, or `Clean`) and a nested `shape`.
- **`obj`**: A `Fields.t` map from `Taint.offset` (field names, integer indices, string keys) to `cell`.

Field sensitivity reduces false positives. For example:

```python
x = { "a": tainted_input(), "b": "safe" }
```

The system tracks this as:
```
Cell(`None, Obj {
  .a -> Cell(`Tainted({"taint"}), Bot)
})
```

Here `x.a` is tainted but `x.b` is not explicitly tracked (inherits no taint from parent). The `Taint_shape` module provides operations like `unify_cell`, `find_in_cell_poly`, and `gather_all_taints_in_shape` to manipulate these structures.

Sources:
- [src/tainting/Taint_shape.ml:160-228]()
- [src/tainting/Taint_shape.ml:296-334]()
- [src/tainting/Taint_lval_env.ml:11-36]()

## Taint Analysis Workflow

The workflow for taint analysis follows these steps:

```mermaid
sequenceDiagram
    participant R as Rules
    participant M as Match_tainting_mode
    participant MTS as Match_taint_spec
    participant D as Dataflow_tainting
    participant TL as Taint_lval_env
    
    R->>M: taint rules
    M->>MTS: find spec matches
    MTS-->>M: source/sink/sanitizer matches
    
    loop For each function
        M->>D: analyze function
        D->>TL: track tainted variables
        D->>D: propagate taint
        D-->>M: taint findings
    end
    
    M-->>R: vulnerability findings
```

Sources:
- [src/engine/Match_tainting_mode.ml:260-345]()
- [src/engine/Match_tainting_mode.ml:370-394]()
- [src/engine/Match_taint_spec.ml:114-185]()

### 1. Rule Interpretation

When a taint rule is loaded, the system interprets its components:

- **Pattern Sources**: Patterns identifying where tainted data originates
- **Pattern Sinks**: Patterns identifying sensitive operations
- **Pattern Sanitizers**: Patterns identifying cleaning operations
- **Pattern Propagators**: Patterns defining custom taint flow

These patterns are then matched against the target code to identify concrete instances.

### 2. Function Analysis

For each function in the program:

1. The system builds a control flow graph (CFG)
2. It sets up an initial environment with appropriate taint for parameters
3. It runs a fixed-point dataflow analysis to propagate taint through the function
4. When tainted data reaches a sink, it generates a finding

### 3. Taint Propagation

Taint propagates through various operations:

- **Assignments**: `y = x` propagates taint from `x` to `y`
- **Field Access**: `y = x.f` propagates taint from `x.f` to `y`
- **Function Calls**: Taint flows from arguments to parameters and from return values to assignment targets
- **Custom Propagators**: User-defined patterns for taint flow, especially for side effects

## Taint Rule Components

### Sources

Sources are patterns that identify where tainted data originates:

```yaml
pattern-sources:
  - pattern: request.getParameter(...)
    label: user-input
```

A source creates taint with the specified label. Sources may optionally have a `control: true` property, indicating that they taint the control flow rather than just data.

Sources:
- [src/tainting/Dataflow_tainting.ml:203-218]()
- [src/tainting/Dataflow_tainting.ml:253-263]()

### Sinks

Sinks are patterns that identify sensitive operations where tainted data shouldn't reach:

```yaml
pattern-sinks:
  - pattern: execute($SQL)
```

When tainted data reaches a sink, the system generates a finding indicating a potential vulnerability.

Sources:
- [src/tainting/Dataflow_tainting.ml:212-231]()
- [src/tainting/Dataflow_tainting.ml:705-721]()

### Sanitizers

Sanitizers are patterns that identify operations that clean or validate tainted data:

```yaml
pattern-sanitizers:
  - pattern: sanitizeSQL($X)
```

After sanitization, the data is no longer considered tainted.

Sources:
- [src/tainting/Dataflow_tainting.ml:759-764]()
- [src/tainting/Taint_lval_env.ml:343-370]()

### Propagators

Propagators define custom taint flow, especially for side effects:

```yaml
pattern-propagators:
  - pattern: $OBJ.method($FROM, $TO)
    from: $FROM
    to: $TO
```

This example indicates that taint flows from the `$FROM` argument to the `$TO` argument in the method call.

Sources:
- [src/tainting/Dataflow_tainting.ml:769-886]()
- [src/engine/Match_taint_spec.ml:180-243]()

## Advanced Features

### Taint Labels and Preconditions

Taint can have labels that categorize the type of taint:

```yaml
pattern-sources:
  - pattern: request.getParameter(...)
    label: user-input
```

Sinks can specify requirements on these labels:

```yaml
pattern-sinks:
  - pattern: execute($SQL)
    requires: user-input
```

This allows for more precise vulnerability detection, where only specific types of taint should be considered dangerous for specific operations.

Sources:
- [src/tainting/Taint.ml:545-619]()
- [src/tainting/Dataflow_tainting.ml:645-680]()

### Interprocedural Analysis

Semgrep performs interprocedural taint analysis by inferring and applying function signatures that describe how taint flows through functions.

#### Taint Signatures

A `Shape_and_sig.Signature.t` describes a function's taint behavior:

```ocaml
type t = {
  params: Taint.arg list;
  effects: Effects.t;
}
```

The `effects` field contains:
- **`ToReturn`**: Indicates taint flows from parameters to return value
- **`ToSink`**: Indicates parameters reaching internal sinks
- **`ToLval`**: Indicates parameters affecting global/class state

Title: Function Signature Inference and Application

```mermaid
flowchart TD
    subgraph "Signature Inference"
        fdef["function_definition"] --> cfg["Fun_CFG.t"]
        cfg --> inputEnv["Taint_input_env.mk_fun_input_env"]
        inputEnv --> argTaints["Taint_var(arg) for each param"]
        argTaints --> fixpoint["Dataflow_tainting.fixpoint"]
        fixpoint --> effects["Effects with Taint.Var"]
    end
    
    subgraph "Signature Application"
        callSite["Function call"] --> lookup["lookup_signature"]
        lookup --> sig["Signature.t"]
        sig --> instantiate["Instantiate_signature.instantiate"]
        argTaintsActual["Actual arg taints"] --> instantiate
        instantiate --> returnTaint["Return taint + effects"]
    end
    
    effects --> sig
```

Sources:
- [src/tainting/Shape_and_sig.ml:509-515]()
- [src/tainting/Dataflow_tainting.ml:611-622]()
- [src/engine/Match_tainting_mode.ml:293-303]()

#### Polymorphic Taint Variables

Function parameters are assigned polymorphic taint variables (`Taint.Var(Taint_var lval)`) during analysis. These get instantiated at call sites:

```python
def foo(x):
    return x.a
```

This infers:
```
Signature {
  params: [arg(x#0)],
  effects: [ToReturn(taints={'x#0.a}, shape=Bot)]
}
```

At a call site `foo(obj)`, the system:
1. Looks up `obj`'s taint and shape from `Taint_lval_env.t`
2. Substitutes `'x#0` with `obj`'s concrete taint
3. Extends the offset: `'x#0.a` becomes the taint of `obj.a`

This is implemented in `Taint_shape.fix_poly_taint_with_offset`.

Sources:
- [src/tainting/Taint_shape.ml:68-154]()
- [src/tainting/Taint.ml:103-136]()
- [src/tainting/Dataflow_tainting.ml:951-1050]()

#### Pro and Deep Hooks

Interprocedural analysis is extended via hooks in Semgrep Pro:

- **`hook_function_taint_signature`**: Provides pre-computed signatures for functions (Deep Semgrep)
- **`hook_infer_sig_for_lambda`**: Allows custom lambda signature inference (Pro)
- **`Taint_pro_hooks.instantiate_function_signature`**: Custom signature instantiation (Pro)

These are defined in:
- [src/tainting/Dataflow_tainting.ml:108-114]()
- [src/tainting/Taint_pro_hooks.ml:7-19]()

### Control Taint

Besides data taint, Semgrep also supports control taint, where a tainted condition influences whether a piece of code executes:

```yaml
pattern-sources:
  - pattern: isAdmin()
    label: admin-check
    control: true
```

Control taint is useful for detecting authorization bypass vulnerabilities.

Sources:
- [src/tainting/Dataflow_tainting.ml:380-387]()
- [src/tainting/Taint_lval_env.ml:378-380]()

## Limitations

While powerful, Semgrep's taint analysis has some limitations:

1. **Path Insensitivity**: The analysis doesn't consider the feasibility of execution paths, potentially leading to false positives.

2. **Limited Alias Analysis**: There's no comprehensive tracking of aliasing, which can miss taint propagation through aliases.

3. **No Library Modeling**: Without explicit propagators, the system may not understand how taint flows through library functions.

4. **Scalability**: Complex or large functions may hit analysis timeouts.

Sources:
- [src/tainting/Dataflow_tainting.ml:45-60]()
- [src/tainting/Taint_lval_env.ml:11-18]()

## Configuration Options

Taint analysis behavior can be customized with various options:

| Option | Purpose |
|--------|---------|
| `taint_assume_safe_functions` | Don't propagate taint through function calls |
| `taint_assume_safe_indexes` | Don't propagate taint through index operations |
| `taint_assume_safe_booleans` | Drop taint when converting to boolean |
| `taint_assume_safe_numbers` | Drop taint when converting to numbers |
| `taint_focus_on` | Control whether findings are reported on sources or sinks |

Sources:
- [src/tainting/Dataflow_tainting.ml:128-134]()
- [src/tainting/Dataflow_tainting.ml:414-440]()
- [src/engine/Match_tainting_mode.ml:272-279]()

## Internal Architecture

The taint analysis engine uses a worklist algorithm to compute a fixed point of the taint environment for each program point. The analysis is orchestrated by `Dataflow_tainting.fixpoint`.

Title: Dataflow Analysis Architecture

```mermaid
flowchart TD
    subgraph "Entry Point"
        fixpoint["Dataflow_tainting.fixpoint"] --> funcData["func: Dataflow_tainting.func"]
        fixpoint --> cfg["Fun_CFG.t"]
        fixpoint --> inEnv["in_env: Taint_lval_env.t"]
    end
    
    subgraph "Worklist Algorithm"
        funcData --> transfer["transfer function"]
        cfg --> worklist["DataflowX.fixpoint"]
        transfer --> worklist
        inEnv --> worklist
        worklist --> mapping["Taint_lval_env.t mapping"]
    end
    
    subgraph "Environment Tracking"
        mapping --> vars["tainted: NameMap(cell)"]
        mapping --> control["control: Taint.taints"]
        mapping --> propagators["taints_waiting_to_be_propagated"]
        mapping --> pending["pending_propagation_dests"]
    end
    
    subgraph "Effect Collection"
        transfer --> effectsAcc["effects_acc: Effects.t ref"]
        effectsAcc --> toSink["Effect.ToSink"]
        effectsAcc --> toReturn["Effect.ToReturn"]
        effectsAcc --> toLval["Effect.ToLval"]
        effectsAcc --> toSinkInCall["Effect.ToSinkInCall"]
    end
```

Sources:
- [src/tainting/Dataflow_tainting.ml:63-69]()
- [src/tainting/Dataflow_tainting.ml:83-103]()
- [src/tainting/Taint_lval_env.ml:43-63]()
- [src/tainting/Shape_and_sig.ml:349-404]()

### Key Data Structures

**`Taint_lval_env.t`**: The environment mapping variables to taint, implemented in [src/tainting/Taint_lval_env.ml:43-74]():

| Field | Type | Purpose |
|-------|------|---------|
| `tainted` | `cell NameMap.t` | Maps variable names to their taint cells |
| `control` | `Taint.taints` | Control-flow taint |
| `taints_waiting_to_be_propagated` | `Taint.taints VarMap.t` | Taint awaiting propagator execution |
| `pending_propagation_dests` | `VarSet.t` | Propagation destinations not yet visited |

**`Shape_and_sig.Effect.t`**: Represents taint findings, defined in [src/tainting/Shape_and_sig.ml:350-404]():

| Variant | Purpose |
|---------|---------|
| `ToSink` | Taint reaching a sink (potential vulnerability) |
| `ToReturn` | Taint flowing to return value (function signature) |
| `ToLval` | Taint flowing to l-value in scope (side effects) |
| `ToSinkInCall` | Higher-order function sink effect (polymorphic) |

The transfer function in `Dataflow_tainting` processes IL instructions, checking for sources/sinks/sanitizers and updating the environment accordingly.

Sources:
- [src/tainting/Dataflow_tainting.ml:96-103]()
- [src/tainting/Dataflow_tainting.ml:1363-1754]()

## Summary

Semgrep's taint analysis is a powerful tool for detecting security vulnerabilities by tracking the flow of untrusted data through programs. It combines pattern matching with dataflow analysis to identify when data from untrusted sources reaches sensitive operations without proper validation or sanitization.

The analysis is field-sensitive, allowing precise tracking of taint through complex data structures, and supports custom taint flow through propagators. While it has some limitations, such as path insensitivity and limited alias analysis, it provides a valuable tool for identifying potential security issues.

---

# Page: Token and Position Tracking

# Token and Position Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [languages/bash/generic/Bash_to_generic.mli](languages/bash/generic/Bash_to_generic.mli)
- [languages/bash/tree-sitter/Parse_bash_tree_sitter.mli](languages/bash/tree-sitter/Parse_bash_tree_sitter.mli)
- [languages/dockerfile/ast/AST_dockerfile.ml](languages/dockerfile/ast/AST_dockerfile.ml)
- [languages/dockerfile/ast/AST_dockerfile_loc.ml](languages/dockerfile/ast/AST_dockerfile_loc.ml)
- [languages/dockerfile/ast/AST_dockerfile_loc.mli](languages/dockerfile/ast/AST_dockerfile_loc.mli)
- [languages/dockerfile/generic/Dockerfile_to_generic.ml](languages/dockerfile/generic/Dockerfile_to_generic.ml)
- [languages/dockerfile/generic/Dockerfile_to_generic.mli](languages/dockerfile/generic/Dockerfile_to_generic.mli)
- [languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.ml](languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.ml)
- [languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.mli](languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.mli)
- [languages/php/menhir/lexer_php.mll](languages/php/menhir/lexer_php.mll)
- [libs/lib_parsing/Parsing_helpers.ml](libs/lib_parsing/Parsing_helpers.ml)
- [libs/lib_parsing/Pos.ml](libs/lib_parsing/Pos.ml)
- [libs/lib_parsing/Pos.mli](libs/lib_parsing/Pos.mli)
- [libs/lib_parsing/Tok.ml](libs/lib_parsing/Tok.ml)
- [libs/lib_parsing/Tok.mli](libs/lib_parsing/Tok.mli)
- [libs/lib_parsing/Unit_tok.ml](libs/lib_parsing/Unit_tok.ml)
- [src/core/Core_error.ml](src/core/Core_error.ml)
- [src/core/Core_error.mli](src/core/Core_error.mli)
- [src/engine/tests/Test_compare_matches.ml](src/engine/tests/Test_compare_matches.ml)
- [src/engine/tests/Test_engine.ml](src/engine/tests/Test_engine.ml)
- [src/engine/tests/Unit_engine.ml](src/engine/tests/Unit_engine.ml)
- [src/metachecking/Check_rule.mli](src/metachecking/Check_rule.mli)
- [src/metachecking/Test_metachecking.ml](src/metachecking/Test_metachecking.ml)
- [src/metachecking/Unit_metachecking.ml](src/metachecking/Unit_metachecking.ml)
- [src/osemgrep/core/Error.ml](src/osemgrep/core/Error.ml)
- [src/osemgrep/core/Error.mli](src/osemgrep/core/Error.mli)
- [src/osemgrep/core/Migration.ml](src/osemgrep/core/Migration.ml)
- [src/osemgrep/core/Migration.mli](src/osemgrep/core/Migration.mli)
- [src/reporting/Nosemgrep.ml](src/reporting/Nosemgrep.ml)
- [tests/patterns/dockerfile/cmd-ellipsis.dockerfile](tests/patterns/dockerfile/cmd-ellipsis.dockerfile)
- [tests/patterns/dockerfile/cmd-ellipsis.sgrep](tests/patterns/dockerfile/cmd-ellipsis.sgrep)
- [tests/patterns/dockerfile/cmd-named-ellipsis.dockerfile](tests/patterns/dockerfile/cmd-named-ellipsis.dockerfile)
- [tests/patterns/dockerfile/cmd-named-ellipsis.sgrep](tests/patterns/dockerfile/cmd-named-ellipsis.sgrep)
- [tests/patterns/dockerfile/entrypoint-ellipsis.dockerfile](tests/patterns/dockerfile/entrypoint-ellipsis.dockerfile)
- [tests/patterns/dockerfile/healthcheck-ellipsis.dockerfile](tests/patterns/dockerfile/healthcheck-ellipsis.dockerfile)
- [tests/patterns/dockerfile/healthcheck-ellipsis.sgrep](tests/patterns/dockerfile/healthcheck-ellipsis.sgrep)
- [tests/patterns/dockerfile/healthcheck-options-cmd-ellipsis.dockerfile](tests/patterns/dockerfile/healthcheck-options-cmd-ellipsis.dockerfile)
- [tests/patterns/dockerfile/healthcheck-options-cmd-ellipsis.sgrep](tests/patterns/dockerfile/healthcheck-options-cmd-ellipsis.sgrep)
- [tests/patterns/dockerfile/strings.dockerfile](tests/patterns/dockerfile/strings.dockerfile)
- [tests/patterns/dockerfile/strings.sgrep](tests/patterns/dockerfile/strings.sgrep)

</details>



## Purpose and Scope

This document explains Semgrep's foundational token (`Tok.t`) and position (`Pos.t`) types that enable precise location tracking throughout the codebase. These types support accurate error reporting, match range calculation, and source code manipulation (e.g., autofix). The system handles both real tokens from source files and synthesized "fake" tokens for optional or generated AST elements.

For information about how tokens are used in pattern matching, see [Pattern Matching Engine](#2.1). For error reporting built on top of position tracking, see [Error Handling](#2.6).

## Core Types

The position tracking system consists of three primary types:

| Type | File | Purpose |
|------|------|---------|
| `Tok.t` | [libs/lib_parsing/Tok.ml]() | Represents a token with its source location |
| `Pos.t` | [libs/lib_parsing/Pos.ml]() | Represents a single file position (bytepos, line, column) |
| `Tok.location` | [libs/lib_parsing/Tok.ml:56]() | Alias for `Loc.t`, pairs a position with the token string |

### Tok.t Structure

```mermaid
classDiagram
    class Tok_t {
        <<variant>>
        +OriginTok(location)
        +FakeTok(string, virtual_location option)
        +ExpandedTok(location, virtual_location)
        +Ab
    }
    
    class location {
        +str: string
        +pos: Pos.t
    }
    
    class virtual_location {
        +location
        +int offset
    }
    
    class Pos_t {
        +file: Fpath.t
        +bytepos: int
        +line: int
        +column: int
    }
    
    Tok_t --> location : contains
    Tok_t --> virtual_location : safe fakes
    location --> Pos_t : contains
    virtual_location --> location : references
```

Sources: [libs/lib_parsing/Tok.ml:42-112]()

### Position Type Details

The `Pos.t` type maintains redundant position information (bytepos, line, column) to support different use cases efficiently:

```mermaid
graph LR
    bytepos["bytepos (0-based)<br/>Offset from file start"]
    line["line (1-based)<br/>Line number"]
    column["column (0-based)<br/>Column in line"]
    
    bytepos -->|"can derive"| line
    bytepos -->|"can derive"| column
    line -.->|"requires lookup"| bytepos
    column -.->|"requires lookup"| bytepos
```

The bytepos is the source of truth, while line and column are derived for convenience. During lexing, line and column are often not set (`-1`) and must be filled in via `complete_location`.

Sources: [libs/lib_parsing/Pos.ml:22-72](), [libs/lib_parsing/Tok.ml:244-250]()

## Token Variants

### OriginTok - Real Source Tokens

`OriginTok` represents tokens actually present in the source file:

```ocaml
| OriginTok of location
```

Created during lexing via `Tok.tok_of_lexbuf`:

```mermaid
sequenceDiagram
    participant Lexer
    participant Lexing_lexbuf
    participant Tok_module
    
    Lexer->>Lexing_lexbuf: lexeme, lexeme_start
    Lexer->>Tok_module: tok_of_lexbuf(lexbuf)
    Tok_module->>Tok_module: make(str, file, bytepos)
    Tok_module-->>Lexer: OriginTok{str, pos}
```

Sources: [libs/lib_parsing/Tok.ml:271-275](), [libs/lib_parsing/Tok.mli:95-103]()

### FakeTok - Synthesized Tokens

`FakeTok` represents tokens not present in the source but needed in the AST:

```ocaml
| FakeTok of string * virtual_location option
```

**Safe vs Unsafe Fake Tokens:**

| Type | Constructor | Location Info | Use Case |
|------|-------------|---------------|----------|
| Unsafe | `unsafe_fake_tok` | None | Last resort when no nearby token available |
| Safe | `fake_tok`, `fake_tok_loc` | References real location + offset | Generated AST nodes near real code |

Example usage for optional semicolons (JavaScript ASI):

```ocaml
(* Unsafe - no location context *)
let tok = Tok.unsafe_fake_tok ";"

(* Safe - attached to previous token *)
let tok = Tok.fake_tok previous_token ";"
```

Sources: [libs/lib_parsing/Tok.ml:159-177](), [libs/lib_parsing/Tok.mli:169-194]()

### ExpandedTok - Preprocessed Code

`ExpandedTok` marks tokens from macro expansion or file inclusion:

```ocaml
| ExpandedTok of location * virtual_location
```

The first `location` points to the expanded/preprocessed file (e.g., `/tmp/pp-xxxx.pphp`), while `virtual_location` references the original source location. This enables warnings when attempting to transform expanded code.

Sources: [libs/lib_parsing/Tok.ml:78-79]()

### Ab - Abstract Tokens

`Ab` is used to compare AST portions without caring about positions. Mostly deprecated in favor of `t_always_equal`:

```ocaml
type t_always_equal = t [@@deriving show, eq, ord, hash, sexp]
let equal_t_always_equal _t1 _t2 = true
```

Sources: [libs/lib_parsing/Tok.ml:80-121]()

## Bytepos-to-Linecol Conversion System

### The Need for Conversion

Byte positions are efficient for lexing but line/column are needed for human-readable error messages. Semgrep precomputes conversion tables to avoid scanning files repeatedly.

```mermaid
graph TB
    subgraph "Post-Lexing Phase"
        File["Source File"]
        Table["Conversion Table<br/>Bigarray.Array1"]
        
        File -->|"full_converters_large"| Table
    end
    
    subgraph "Conversion Operations"
        Table --> Forward["bytepos_to_linecol_fun<br/>bytepos → (line, col)"]
        Table --> Reverse["linecol_to_bytepos_fun<br/>(line, col) → bytepos"]
    end
    
    subgraph "Usage"
        Forward --> ErrorReport["Error Reporting"]
        Forward --> Complete["complete_location"]
        Reverse --> Nosemgrep["Nosemgrep Filtering"]
    end
```

Sources: [libs/lib_parsing/Pos.ml:102-177]()

### Conversion Table Structure

```ocaml
type bytepos_linecol_converters = {
  bytepos_to_linecol_fun : int -> int * int;
  linecol_to_bytepos_fun : int * int -> int;
}
```

The table is built by scanning the entire file once:

```mermaid
sequenceDiagram
    participant Caller
    participant Pos_module
    participant File
    participant Bigarray
    
    Caller->>Pos_module: full_converters_large(file)
    Pos_module->>File: with_open_in
    Pos_module->>Bigarray: create(filesize + 2)
    
    loop Each Line
        File->>Pos_module: input_line
        loop Each Char in Line
            Pos_module->>Bigarray: arr1{bytepos} = line
            Pos_module->>Bigarray: arr2{bytepos} = col
        end
    end
    
    Pos_module-->>Caller: converters{bytepos_to_linecol_fun, linecol_to_bytepos_fun}
```

For small strings (patterns), `full_converters_str` builds tables from memory:

Sources: [libs/lib_parsing/Pos.ml:180-242](), [libs/lib_parsing/Pos.ml:247-275]()

## Token Creation and Position Adjustment

### The Two-Phase Process

Most parsers in Semgrep use ocamllex, which has limitations:

1. **Lexing Phase**: Creates tokens with only bytepos set (line/column are `-1` or `0`)
2. **Adjustment Phase**: Fills in line/column using precomputed conversion tables

```mermaid
stateDiagram-v2
    [*] --> Lexing
    
    state Lexing {
        [*] --> CreateToken : lexeme_start(lexbuf)
        CreateToken --> AddToList : Tok.make(str, file, bytepos)
        AddToList --> [*] : line=-1, col=-1
    }
    
    Lexing --> BuildTable : All tokens lexed
    
    state BuildTable {
        [*] --> ScanFile : full_converters_large(file)
        ScanFile --> CreateArrays : Build line/col arrays
        CreateArrays --> [*]
    }
    
    BuildTable --> AdjustTokens
    
    state AdjustTokens {
        [*] --> ForEachToken
        ForEachToken --> Lookup : bytepos_to_linecol_fun(tok.pos.bytepos)
        Lookup --> UpdateToken : Set line, column
        UpdateToken --> ForEachToken
        UpdateToken --> [*] : All tokens processed
    }
    
    AdjustTokens --> [*]
```

Sources: [libs/lib_parsing/Parsing_helpers.ml:80-114](), [libs/lib_parsing/Tok.ml:488-505]()

### Example: PHP Lexer Token Creation

The PHP lexer shows typical token creation:

```ocaml
(* In lexer_php.mll *)
let tokinfo = Tok.tok_of_lexbuf

rule token = parse
  | "while" { T_WHILE (tokinfo lexbuf) }
  | ['a'-'z']+ as s { T_IDENT (s, tokinfo lexbuf) }
```

The `tokinfo` function calls `tok_of_lexbuf`, which uses only `Lexing.lexeme` and `Lexing.lexeme_start`:

```ocaml
let tok_of_lexbuf lexbuf =
  let fname = lexbuf.Lexing.lex_curr_p.pos_fname in
  let file = if fname = "" then Fpath_.fake_file else Fpath.v fname in
  make ~str:(Lexing.lexeme lexbuf) 
       ~file 
       ~bytepos:(Lexing.lexeme_start lexbuf)
```

At this point, `line` and `column` default to `-1`.

Sources: [languages/php/menhir/lexer_php.mll:54-59](), [libs/lib_parsing/Tok.ml:271-275]()

### Post-Lexing Adjustment

After lexing completes, `tokenize_and_adjust_pos` adjusts all tokens:

```ocaml
let tokenize_and_adjust_pos lexbuf table filename tokenizer visitor_tok is_eof =
  let adjust_info (ii : Tok.t) =
    match ii with
    | OriginTok pi -> OriginTok (Tok.complete_location filename table pi)
    | ExpandedTok (pi, vloc) -> 
        ExpandedTok (Tok.complete_location filename table pi, vloc)
    | FakeTok (s, vpi_opt) -> FakeTok (s, vpi_opt)
    | Ab -> raise Common.Impossible
  in
  (* Lex all tokens and adjust each one *)
  ...
```

The `complete_location` function looks up the line/column:

```ocaml
let complete_location (filename : Fpath.t) table (x : location) =
  { x with pos = Pos.complete_position filename table x.pos }

let complete_position (file : Fpath.t) converters (x : t) =
  {
    x with
    file;
    line = fst (converters.bytepos_to_linecol_fun x.bytepos);
    column = snd (converters.bytepos_to_linecol_fun x.bytepos);
  }
```

Sources: [libs/lib_parsing/Parsing_helpers.ml:91-114](), [libs/lib_parsing/Tok.ml:504-505](), [libs/lib_parsing/Pos.ml:125-131]()

## Token Manipulation Operations

### Combining Tokens

`combine_toks` merges multiple tokens into a single token, preserving the start position of the first token:

```ocaml
val combine_toks : t -> t list -> t
```

```mermaid
graph LR
    T1["Token 1<br/>abc<br/>pos=0"] --> Combined["Combined Token<br/>abcdefghi<br/>pos=0"]
    T2["Token 2<br/>def<br/>pos=3"] --> Combined
    T3["Token 3<br/>ghi<br/>pos=6"] --> Combined
```

Used extensively in tree-sitter parsers to combine CST nodes into single AST tokens.

Sources: [libs/lib_parsing/Tok.ml:299-301](), [libs/lib_parsing/Tok.mli:109-115]()

### Sparse Token Combination (Dockerfile Example)

The `combine_sparse_toks` function is more sophisticated, preserving original line/column positions when tokens have gaps (e.g., comments removed):

```dockerfile
RUN a && \
  # comment
  b
```

Naive concatenation: `"a &&   b"` (wrong positions for `b`)

Sparse concatenation: `"a && \\\n\\\n            b"` (preserves line 3 position for `b`)

```mermaid
sequenceDiagram
    participant Parser as Dockerfile Parser
    participant Tok as Tok.combine_sparse_toks
    participant Result as Adjusted String
    
    Parser->>Tok: ["a && " @(1,0), "b" @(3,12)]
    Note over Tok: Calculate missing newlines<br/>and blanks
    Tok->>Tok: Insert 2 line continuations (\\\n)
    Tok->>Tok: Insert 12 blanks
    Tok-->>Result: "a && \\\n\\\n            b"
    Note over Result: Line/col preserved:<br/>"b" still at (3,12)
```

This allows the Bash parser to correctly report error positions even though comments were stripped.

Sources: [libs/lib_parsing/Tok.ml:321-441](), [languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.ml:71-79]()

### Splitting Tokens

`split_tok_at_bytepos` divides a token at a specific byte offset:

```ocaml
val split_tok_at_bytepos : int -> t -> t * t
```

```mermaid
graph LR
    Original["hello<br/>pos=(1,0,0)"] -->|"split_tok_at_bytepos 2"| Part1["he<br/>pos=(1,0,0)"]
    Original -->|"split_at_bytepos 2"| Part2["llo<br/>pos=(1,2,2)"]
```

Sources: [libs/lib_parsing/Tok.ml:467-484]()

### Token Adjustment for Temporary Files

When parsing code extracted to temporary files (e.g., embedded Bash in Dockerfile), positions must be adjusted to reference the original file:

```ocaml
val adjust_tok_wrt_base : location -> t -> t
```

Example: If a Bash snippet from line 10 of a Dockerfile is parsed from a temp file, the resulting tokens' positions are adjusted back to line 10.

Sources: [libs/lib_parsing/Tok.ml:497-498](), [libs/lib_parsing/Tok.mli:232-240]()

## Usage in Error Reporting

### Core_error.t Structure

Errors in Semgrep use `Tok.location option` to report where errors occurred:

```ocaml
type t = {
  typ : Out.error_type;
  msg : string;
  loc : Tok.location option;  (* Can be None for non-file errors *)
  rule_id : Rule_ID.t option;
  details : string option;
}
```

Sources: [src/core/Core_error.ml:40-50]()

### Building Errors from Tokens

```mermaid
graph TD
    Token["Token with location"]
    Location["Tok.location"]
    Position["Pos.t"]
    ErrorMsg["Human-readable error:<br/>file.py:42:7: Parse error"]
    
    Token -->|"loc_of_tok"| Location
    Location --> Position
    Position -->|"string_of_pos"| ErrorMsg
    
    Token -->|"mk_error_tok"| CoreError["Core_error.t"]
    CoreError --> ErrorMsg
```

The `mk_error_tok` function creates errors from tokens:

```ocaml
let mk_error_tok ?rule_id ?(file : Fpath.t option) (tok : Tok.t) 
                 (msg : string) (err : Out.error_type) : t =
  let loc =
    match Tok.loc_of_tok tok with
    | Ok loc -> Some loc
    | Error _ ->
        let* file = file in
        Some (Loc.first_loc_of_file file)
  in
  mk_error ?rule_id ~msg ?loc err
```

Sources: [src/core/Core_error.ml:143-152](), [libs/lib_parsing/Tok.ml:214-217]()

### Nosemgrep Comment Detection

The nosemgrep filtering system uses position tracking to match findings with suppression comments:

```mermaid
sequenceDiagram
    participant Match as Core_match.t
    participant Nosemgrep
    participant File as Source File
    participant Converters as Pos Converters
    
    Match->>Nosemgrep: rule_match_nosem(pm)
    Nosemgrep->>Match: Extract range_loc
    Nosemgrep->>File: lines_of_file(start_line-1, end_line)
    File-->>Nosemgrep: Line strings
    
    Nosemgrep->>Nosemgrep: Search for "nosem" regex
    
    alt Nosem found
        Nosemgrep->>Converters: linecol_to_bytepos_fun(line, col)
        Converters-->>Nosemgrep: bytepos
        Nosemgrep->>Nosemgrep: Create Loc.t with bytepos
        Nosemgrep-->>Match: (is_ignored=true, warnings)
    else No nosem
        Nosemgrep-->>Match: (is_ignored=false, [])
    end
```

Note the use of `linecol_to_bytepos_fun` (reverse direction) to create precise locations for warning messages about unused nosemgrep comments.

Sources: [src/reporting/Nosemgrep.ml:113-269](), [src/reporting/Nosemgrep.ml:135-139]()

## Special Considerations

### Fake Files

When parsing from strings (e.g., patterns), Semgrep uses `Fpath_.fake_file` as a placeholder:

```ocaml
let file = if fname = "" then Fpath_.fake_file else Fpath.v fname
```

This can cause issues if code later tries to read the file. Tree-sitter parsers handle this better by accepting strings directly.

Sources: [libs/lib_parsing/Tok.ml:274]()

### UTF-8 Handling

Positions are **byte-based**, not character-based. This is generally fine since:
- Most programming languages use ASCII for syntax
- Byte positions are stable regardless of encoding
- Error messages show correct byte offsets even in UTF-8 files

However, column numbers may appear incorrect for non-ASCII characters in editors that count characters rather than bytes.

Sources: [libs/lib_parsing/Pos.ml:64-67]()

### Empty Files and Edge Cases

The conversion system handles edge cases:

```ocaml
match len with
| 2 ->  (* Empty file or single character *)
    {
      bytepos_to_linecol_fun = (fun _i -> (1, 0));
      linecol_to_bytepos_fun = (fun _ -> 0);
    }
| _ -> (* Normal case *)
```

Empty files have at least one valid position: `(1, 0, 0)`.

Sources: [libs/lib_parsing/Pos.ml:142-147]()

### Performance Considerations

1. **Bigarray Usage**: Conversion tables use `Bigarray.Array1` instead of regular arrays for better memory efficiency with large files ([libs/lib_parsing/Pos.ml:184-186]())

2. **Lazy Conversion**: The `linecol_to_bytepos_fun` is only needed for rare cases (e.g., nosemgrep), so it's computed lazily ([src/reporting/Nosemgrep.ml:135-139]())

3. **Profiling**: Both `full_converters_large` and `full_converters_str` are marked with `[@@profiling]` to track performance ([libs/lib_parsing/Pos.ml:243](), [libs/lib_parsing/Pos.ml:275]())

## Testing

The test suite includes position tracking tests:

```ocaml
let%test _ = equate_positions 0 (1, 0)
let%test _ = equate_positions 1 (1, 1)  (* newline on same line *)
let%test _ = equate_positions 2 (2, 0)
```

And sparse token combination tests:

```ocaml
test [ tok "a" 1 0 0; tok "b" 2 0 2 ] (tok "a\\\nb" 1 0 0);
test [ tok "a" 1 0 0; tok "b" 2 1 3 ] (tok "a\\\n-b" 1 0 0);
```

Sources: [libs/lib_parsing/Pos.ml:280-295](), [libs/lib_parsing/Unit_tok.ml:46-80]()

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/tests/default/e2e/rules/multi_config_fail/error.yaml](cli/tests/default/e2e/rules/multi_config_fail/error.yaml)
- [languages/bash/generic/Bash_to_generic.mli](languages/bash/generic/Bash_to_generic.mli)
- [languages/bash/tree-sitter/Parse_bash_tree_sitter.mli](languages/bash/tree-sitter/Parse_bash_tree_sitter.mli)
- [languages/dockerfile/ast/AST_dockerfile.ml](languages/dockerfile/ast/AST_dockerfile.ml)
- [languages/dockerfile/ast/AST_dockerfile_loc.ml](languages/dockerfile/ast/AST_dockerfile_loc.ml)
- [languages/dockerfile/ast/AST_dockerfile_loc.mli](languages/dockerfile/ast/AST_dockerfile_loc.mli)
- [languages/dockerfile/generic/Dockerfile_to_generic.ml](languages/dockerfile/generic/Dockerfile_to_generic.ml)
- [languages/dockerfile/generic/Dockerfile_to_generic.mli](languages/dockerfile/generic/Dockerfile_to_generic.mli)
- [languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.ml](languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.ml)
- [languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.mli](languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.mli)
- [languages/php/menhir/lexer_php.mll](languages/php/menhir/lexer_php.mll)
- [libs/lib_parsing/Parsing_helpers.ml](libs/lib_parsing/Parsing_helpers.ml)
- [libs/lib_parsing/Pos.ml](libs/lib_parsing/Pos.ml)
- [libs/lib_parsing/Pos.mli](libs/lib_parsing/Pos.mli)
- [libs/lib_parsing/Tok.ml](libs/lib_parsing/Tok.ml)
- [libs/lib_parsing/Tok.mli](libs/lib_parsing/Tok.mli)
- [libs/lib_parsing/Unit_tok.ml](libs/lib_parsing/Unit_tok.ml)
- [src/core/Core_error.ml](src/core/Core_error.ml)
- [src/core/Core_error.mli](src/core/Core_error.mli)
- [src/core/Core_result.ml](src/core/Core_result.ml)
- [src/core/Core_result.mli](src/core/Core_result.mli)
- [src/core_cli/Core_CLI.ml](src/core_cli/Core_CLI.ml)
- [src/core_cli/Core_CLI.mli](src/core_cli/Core_CLI.mli)
- [src/core_scan/Core_scan.ml](src/core_scan/Core_scan.ml)
- [src/core_scan/Core_scan.mli](src/core_scan/Core_scan.mli)
- [src/core_scan/Core_scan_config.ml](src/core_scan/Core_scan_config.ml)
- [src/engine/Match_env.ml](src/engine/Match_env.ml)
- [src/engine/Match_rules.ml](src/engine/Match_rules.ml)
- [src/engine/Match_rules.mli](src/engine/Match_rules.mli)
- [src/engine/Match_search_mode.ml](src/engine/Match_search_mode.ml)
- [src/engine/Match_search_mode.mli](src/engine/Match_search_mode.mli)
- [src/engine/tests/Test_compare_matches.ml](src/engine/tests/Test_compare_matches.ml)
- [src/engine/tests/Test_engine.ml](src/engine/tests/Test_engine.ml)
- [src/engine/tests/Unit_engine.ml](src/engine/tests/Unit_engine.ml)
- [src/metachecking/Check_rule.ml](src/metachecking/Check_rule.ml)
- [src/metachecking/Check_rule.mli](src/metachecking/Check_rule.mli)
- [src/metachecking/Test_metachecking.ml](src/metachecking/Test_metachecking.ml)
- [src/metachecking/Translate_rule.ml](src/metachecking/Translate_rule.ml)
- [src/metachecking/Unit_metachecking.ml](src/metachecking/Unit_metachecking.ml)
- [src/osemgrep/cli_scan/Scan_subcommand.ml](src/osemgrep/cli_scan/Scan_subcommand.ml)
- [src/osemgrep/core/Error.ml](src/osemgrep/core/Error.ml)
- [src/osemgrep/core/Error.mli](src/osemgrep/core/Error.mli)
- [src/osemgrep/core/Migration.ml](src/osemgrep/core/Migration.ml)
- [src/osemgrep/core/Migration.mli](src/osemgrep/core/Migration.mli)
- [src/osemgrep/core_runner/Core_runner.ml](src/osemgrep/core_runner/Core_runner.ml)
- [src/osemgrep/core_runner/Core_runner.mli](src/osemgrep/core_runner/Core_runner.mli)
- [src/parsing/Parse_rule.ml](src/parsing/Parse_rule.ml)
- [src/parsing/Parse_rule_formula.ml](src/parsing/Parse_rule_formula.ml)
- [src/parsing/Parse_rule_formula.mli](src/parsing/Parse_rule_formula.mli)
- [src/parsing/Parse_rule_helpers.ml](src/parsing/Parse_rule_helpers.ml)
- [src/parsing/Parse_rule_helpers.mli](src/parsing/Parse_rule_helpers.mli)
- [src/reporting/Core_json_output.ml](src/reporting/Core_json_output.ml)
- [src/reporting/Nosemgrep.ml](src/reporting/Nosemgrep.ml)
- [src/rule/Rule.ml](src/rule/Rule.ml)
- [tests/patterns/dockerfile/cmd-ellipsis.dockerfile](tests/patterns/dockerfile/cmd-ellipsis.dockerfile)
- [tests/patterns/dockerfile/cmd-ellipsis.sgrep](tests/patterns/dockerfile/cmd-ellipsis.sgrep)
- [tests/patterns/dockerfile/cmd-named-ellipsis.dockerfile](tests/patterns/dockerfile/cmd-named-ellipsis.dockerfile)
- [tests/patterns/dockerfile/cmd-named-ellipsis.sgrep](tests/patterns/dockerfile/cmd-named-ellipsis.sgrep)
- [tests/patterns/dockerfile/entrypoint-ellipsis.dockerfile](tests/patterns/dockerfile/entrypoint-ellipsis.dockerfile)
- [tests/patterns/dockerfile/healthcheck-ellipsis.dockerfile](tests/patterns/dockerfile/healthcheck-ellipsis.dockerfile)
- [tests/patterns/dockerfile/healthcheck-ellipsis.sgrep](tests/patterns/dockerfile/healthcheck-ellipsis.sgrep)
- [tests/patterns/dockerfile/healthcheck-options-cmd-ellipsis.dockerfile](tests/patterns/dockerfile/healthcheck-options-cmd-ellipsis.dockerfile)
- [tests/patterns/dockerfile/healthcheck-options-cmd-ellipsis.sgrep](tests/patterns/dockerfile/healthcheck-options-cmd-ellipsis.sgrep)
- [tests/patterns/dockerfile/strings.dockerfile](tests/patterns/dockerfile/strings.dockerfile)
- [tests/patterns/dockerfile/strings.sgrep](tests/patterns/dockerfile/strings.sgrep)

</details>



## Purpose and Scope

This document describes the error handling architecture in Semgrep's core scanning engine, covering error types, creation, propagation, and conversion to exit codes. It focuses on the OCaml-based error handling system (`Core_error.t`) and how errors flow from the engine through to the CLI output.

For information about output formatting of errors, see [Output Formatting](#4.3). For metrics and telemetry related to errors, see [Metrics and Telemetry](#5.2).

## Core Error Type

The central error type is `Core_error.t`, defined in [src/core/Core_error.ml:40-50]():

| Field | Type | Description |
|-------|------|-------------|
| `typ` | `Out.error_type` | Error category from semgrep_output_v1.atd |
| `msg` | `string` | Human-readable error message |
| `loc` | `Tok.location option` | Source location where error occurred (None for fatal errors) |
| `rule_id` | `Rule_ID.t option` | Associated rule ID if applicable |
| `details` | `string option` | Additional context about the error |

The `Core_error.ErrorSet` module [src/core/Core_error.ml:67-71]() provides a set-based collection for deduplication.

**Sources:** [src/core/Core_error.ml:40-71](), [src/core/Core_error.mli:1-46]()

## Error Type Taxonomy

```mermaid
graph TB
    ErrorTypes["Out.error_type variants"]
    
    ParsingErrors["Parsing Errors"]
    RuntimeErrors["Runtime Errors"]
    ConfigErrors["Configuration Errors"]
    AnalysisErrors["Analysis Errors"]
    
    ErrorTypes --> ParsingErrors
    ErrorTypes --> RuntimeErrors
    ErrorTypes --> ConfigErrors
    ErrorTypes --> AnalysisErrors
    
    ParsingErrors --> LexicalError["LexicalError"]
    ParsingErrors --> ParseError["ParseError"]
    ParsingErrors --> OtherParseError["OtherParseError"]
    ParsingErrors --> PartialParsing["PartialParsing"]
    ParsingErrors --> PatternParseError["PatternParseError"]
    
    RuntimeErrors --> Timeout["Timeout"]
    RuntimeErrors --> FixpointTimeout["FixpointTimeout"]
    RuntimeErrors --> OutOfMemory["OutOfMemory"]
    RuntimeErrors --> StackOverflow["StackOverflow"]
    RuntimeErrors --> TimeoutDuringInterfile["TimeoutDuringInterfile"]
    RuntimeErrors --> OutOfMemoryDuringInterfile["OutOfMemoryDuringInterfile"]
    
    ConfigErrors --> RuleParseError["RuleParseError"]
    ConfigErrors --> InvalidYaml["InvalidYaml"]
    ConfigErrors --> InvalidRuleSchemaError["InvalidRuleSchemaError"]
    
    AnalysisErrors --> MatchingError["MatchingError"]
    AnalysisErrors --> AstBuilderError["AstBuilderError"]
    AnalysisErrors --> TooManyMatches["TooManyMatches"]
    AnalysisErrors --> FatalError["FatalError"]
```

**Sources:** [src/core/Core_error.ml:82-145]()

## Error Creation and Construction

### Primary Constructor

The `mk_error` function [src/core/Core_error.ml:81-101]() is the primary error constructor:

```ocaml
val mk_error : 
  ?rule_id:Rule_ID.t ->
  ?msg:string ->
  ?loc:Tok.location option ->
  Out.error_type ->
  Core_error.t
```

Some error types automatically prepend a message directing users to file issues [src/core/Core_error.ml:83-89]():
- `MatchingError`
- `AstBuilderError`
- `FatalError`
- `TooManyMatches`

### Exception Conversion

```mermaid
graph LR
    Exn["OCaml Exception"] --> ExceptionCatch["Exception.catch"]
    ExceptionCatch --> ExceptionT["Exception.t"]
    ExceptionT --> exn_to_error["Core_error.exn_to_error"]
    exn_to_error --> CoreError["Core_error.t"]
    
    SpecialExns["Special Exceptions"] --> DirectConversion["Direct Conversion"]
    DirectConversion --> CoreError
    
    SpecialExns --> FileTimeout["Match_rules.File_timeout"]
    SpecialExns --> OutOfMemory["Out_of_memory"]
    SpecialExns --> StackOverflow["Stack_overflow"]
    SpecialExns --> TokException["Tok.NoTokenLocation"]
```

The `exn_to_error` function [src/core/Core_error.ml:147-218]() handles exception-to-error conversion with special handling for:
- `Timeout` exceptions → `Out.Timeout`
- `Parse_info.Lexical_error` → `Out.LexicalError` 
- `Parse_info.Parsing_error` → `Out.ParseError`
- `Pcre2_.Error` → `Out.PatternParseError`
- `Rule_error.t` → `Out.RuleParseError`
- Generic exceptions → `Out.FatalError`

**Sources:** [src/core/Core_error.ml:147-218](), [src/core_scan/Core_scan.ml:565-598]()

## Error Flow During Scanning

```mermaid
sequenceDiagram
    participant Target as Target File
    participant MatchRules as Match_rules.check
    participant CoreScan as Core_scan.scan
    participant ExnHandler as Exception Handler
    participant ErrorSet as ErrorSet
    participant CoreResult as Core_result.t
    
    Target->>MatchRules: Check patterns
    
    alt Pattern Match Success
        MatchRules->>CoreScan: Return matches
    else Timeout
        MatchRules->>ExnHandler: Raise File_timeout
        ExnHandler->>ErrorSet: Add Timeout errors
    else Out of Memory
        MatchRules->>ExnHandler: Raise Out_of_memory
        ExnHandler->>ErrorSet: Add OutOfMemory error
    else Parse Error
        MatchRules->>ExnHandler: Raise Parse error
        ExnHandler->>ErrorSet: Add ParseError
    else Generic Exception
        MatchRules->>ExnHandler: Raise exception
        ExnHandler->>ErrorSet: exn_to_error
    end
    
    ErrorSet->>CoreResult: Aggregate errors
    CoreResult->>CoreScan: Return with errors
```

### Error Collection in Core_scan

The main scan loop [src/core_scan/Core_scan.ml:666-785]() wraps target processing with exception handling:

1. **Per-file exception catching** [src/core_scan/Core_scan.ml:693-752](): Each target is processed within a try-catch block
2. **Special timeout/memory handling** [src/core_scan/Core_scan.ml:719-727](): `File_timeout`, `Out_of_memory`, and `Stack_overflow` get custom error messages
3. **Generic exception catching** [src/core_scan/Core_scan.ml:741-752](): All other exceptions are converted via `exn_to_error`
4. **Fail-fast mode** [src/core_scan/Core_scan.ml:743](): When `Flag_semgrep.fail_fast` is set, exceptions are re-raised

**Sources:** [src/core_scan/Core_scan.ml:565-785](), [src/engine/Match_rules.ml:224-251]()

## Exception Handling Patterns

### Timeout Handling

The timeout mechanism uses two levels:

1. **Per-rule timeout** [src/engine/Match_rules.ml:51-71](): `timeout_function` wraps each rule execution
2. **Threshold-based file skipping** [src/engine/Match_rules.ml:240-246](): After `timeout_threshold` timeouts, raises `File_timeout` exception

```mermaid
graph TB
    RuleExec["Rule Execution"] --> TimeoutCheck{"timeout_function"}
    TimeoutCheck -->|Success| ReturnMatch["Return Match Result"]
    TimeoutCheck -->|Timeout| CountTimeout["Increment timeout counter"]
    
    CountTimeout --> ThresholdCheck{"Counter >= threshold?"}
    ThresholdCheck -->|No| CreateError["Create Timeout error"]
    ThresholdCheck -->|Yes| RaiseException["Raise File_timeout"]
    
    CreateError --> NextRule["Continue to next rule"]
    RaiseException --> SkipFile["Skip entire file"]
```

**Sources:** [src/engine/Match_rules.ml:38-71](), [src/engine/Match_rules.ml:224-251]()

### Memory Limit Handling

Memory limits are enforced in [src/core_scan/Core_scan.ml:694-713]():

```ocaml
Memory_limit.run_with_memory_limit
  caps
  ~get_context:(get_context_for_memory_limit target)
  ~mem_limit_mb:config.max_memory_mb
  (fun () -> (* process target *))
```

The `get_context_for_memory_limit` function [src/core_scan/Core_scan.ml:546-551]() provides context about which rule was being matched when memory limit is exceeded.

**Sources:** [src/core_scan/Core_scan.ml:546-551](), [src/core_scan/Core_scan.ml:694-713]()

## Error Aggregation and Results

### Core_result Types Hierarchy

```mermaid
graph TB
    CoreMatch["Core_match.t<br/>Single pattern match"] --> ProcessedMatch["Core_result.processed_match<br/>Match + ignored flag + autofix"]
    
    ProcessedMatch --> MatchesSingleFile["Core_result.matches_single_file<br/>Matches + errors for one file"]
    ErrorSet["Core_error.ErrorSet<br/>Deduplicated errors"] --> MatchesSingleFile
    
    MatchesSingleFile --> MatchesWithTime["Core_result.matches_single_file_with_time<br/>+ timing info"]
    
    MatchesWithTime --> CoreResultT["Core_result.t<br/>All files + paths + profiling"]
    
    CoreResultT --> ResultOrExn["Core_result.result_or_exn<br/>Result wrapper"]
```

The `mk_match_result` function [src/core/Core_result.ml:168-180]() constructs a `matches_single_file`:

```ocaml
val mk_match_result :
  Core_match.t list ->
  Core_error.ErrorSet.t ->
  Core_profiling.rule_profiling option ->
  matches_single_file
```

**Sources:** [src/core/Core_result.ml:46-180](), [src/core/Core_result.mli:14-95]()

## Error Reporting and Output

### JSON Output Conversion

The `error_to_error` function [src/reporting/Core_json_output.ml:537-607]() converts `Core_error.t` to `Out.core_error`:

| Core_error.t field | Out.core_error field | Transformation |
|-------------------|---------------------|----------------|
| `typ` | `error_type` | Direct mapping |
| `msg` | `message` | Direct copy |
| `loc` | `location` | Convert Tok.location to Out.location |
| `rule_id` | `rule_id` | Optional Rule_ID conversion |
| `details` | `details` | Direct copy |
| - | `severity` | Computed from error type |
| - | `level` | `Error` (deprecated field) |
| - | `spans` | Extracted from location |

Error severity mapping [src/reporting/Core_json_output.ml:514-535]():
- Most errors: `` `Warning``
- `FatalError`, `StackOverflow`, `OutOfMemory`: `` `Error``

**Sources:** [src/reporting/Core_json_output.ml:474-607]()

### Error-to-Match Conversion Failures

Some errors arise during match-to-output conversion [src/reporting/Core_json_output.ml:474-522]():
- `Tok.NoTokenLocation`: When metavariable has no valid location
- `SemgrepMatchFound`: Internal metachecking errors
- `MatchingError`: Fatal matching failures

These are caught and converted to errors in `match_to_match` [src/reporting/Core_json_output.ml:474-522]().

**Sources:** [src/reporting/Core_json_output.ml:474-522]()

## Exit Code System

### Error Type to Exit Code Mapping

The CLI layer maps errors to exit codes in [src/osemgrep/cli_scan/Scan_subcommand.ml:141-171]():

```mermaid
graph LR
    CoreError["Core_error list"] --> LastError["Get last error"]
    LastError --> SeverityCheck{"error.severity"}
    
    SeverityCheck -->|Error| ExitCodeMap1["exit_code_of_error_type"]
    SeverityCheck -->|Other + strict mode| ExitCodeMap2["exit_code_of_error_type"]
    SeverityCheck -->|Other + not strict| Success["Exit code 0"]
    
    ExitCodeMap1 --> ExitCode["Specific exit code"]
    ExitCodeMap2 --> ExitCode
```

The `exit_code_of_error_type` function [src/osemgrep/cli_json_output/Cli_json_output.ml:45-67]() maps error types:

| Error Type | Exit Code | Reason |
|------------|-----------|--------|
| `Timeout` | 3 | FATAL |
| `OutOfMemory` | 3 | FATAL |
| `StackOverflow` | 3 | FATAL |
| `ParseError` | 2 | INVALID_CODE |
| `LexicalError` | 2 | INVALID_CODE |
| `PartialParsing` | 0 | Not fatal (partial parsing is acceptable) |
| `RuleParseError` | 7 | MISSING_CONFIG |
| `InvalidYaml` | 7 | MISSING_CONFIG |
| `FatalError` | 2 | FATAL |
| Others | 2 | Default FATAL |

### Strict Mode Behavior

When `--strict` is enabled [src/osemgrep/cli_scan/Scan_subcommand.ml:160-170]():
- ALL errors cause non-zero exit (even warnings)
- Error severity is checked before exit code mapping
- Useful for CI/CD pipelines requiring zero-tolerance

**Sources:** [src/osemgrep/cli_scan/Scan_subcommand.ml:136-171](), [src/osemgrep/cli_json_output/Cli_json_output.ml:45-67]()

## Error Context and Debugging

### Rule ID Tracking

Errors track which rule was executing when they occurred:
- `Domain.DLS.set Rule.last_matched_rule` [src/engine/Match_rules.ml:229]() sets the current rule
- `Domain.DLS.get Rule.last_matched_rule` [src/core_scan/Core_scan.ml:548-551]() retrieves it for error context
- Used in timeout and memory error messages

### Location Tracking

Error locations come from multiple sources:
1. **Parse errors**: Location from parsing tokens [src/core/Core_error.ml:159-169]()
2. **Match errors**: First location in file via `Loc.first_loc_of_file` [src/core_scan/Core_scan.ml:212]()
3. **Rule errors**: Location from rule YAML via `Rule_error.location` [src/core/Core_error.ml:221-228]()

### Error Details Field

The optional `details` field provides:
- Stack traces for fatal errors [src/core/Core_error.ml:194-195]()
- Partial parsing statistics [src/core/Core_error.ml:172-182]()
- Rule-specific context [src/core_scan/Core_scan.ml:217-219]()

**Sources:** [src/core/Core_error.ml:147-267](), [src/core_scan/Core_scan.ml:546-598]()

## Error Filtering and Post-Processing

### Too Many Matches Handling

When a file exceeds `max_match_per_file` limit [src/core_scan/Core_scan.ml:163-245]():
1. Group matches by file path
2. Identify files exceeding limit
3. Filter out their matches
4. Create `TooManyMatches` error for each offending file
5. Create `Out.skipped_target` entries with details

The most offending rule is identified and logged [src/core_scan/Core_scan.ml:189-209]().

### Error Deduplication

`ErrorSet` ensures errors are deduplicated [src/core/Core_error.ml:67-71](), using structural equality on the entire error record.

**Sources:** [src/core_scan/Core_scan.ml:163-245]()

## Integration with Rule Parsing

Rule parsing errors are converted via `error_of_rule_error` [src/core/Core_error.ml:220-267]():

```mermaid
graph LR
    RuleFile["YAML Rule File"] --> ParseRule["Parse_rule.parse"]
    ParseRule -->|Error| RuleError["Rule_error.t"]
    RuleError --> Converter["error_of_rule_error"]
    Converter --> CoreError["Core_error.t"]
    
    RuleError --> ExtractInfo["Extract location<br/>Extract rule ID<br/>Extract message"]
    ExtractInfo --> CoreError
    
    CoreError --> ErrorType["Set typ = RuleParseError<br/>or InvalidYaml"]
```

Rule error types mapped:
- `Rule_error.InvalidRule` → `Out.RuleParseError`
- `Rule_error.InvalidYaml` → `Out.InvalidYaml`
- `Rule_error.DuplicateYamlKey` → `Out.InvalidYaml`

**Sources:** [src/core/Core_error.ml:220-267](), [src/parsing/Parse_rule.ml:64-76]()

---

# Page: Python-OCaml Interop

# Python-OCaml Interop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [changelog.d/uv.changed](changelog.d/uv.changed)
- [cli/Makefile](cli/Makefile)
- [cli/pyproject.toml](cli/pyproject.toml)
- [cli/setup.py](cli/setup.py)
- [cli/src/semgrep/__init__.py](cli/src/semgrep/__init__.py)
- [cli/src/semgrep/autofix.py](cli/src/semgrep/autofix.py)
- [cli/src/semgrep/cli.py](cli/src/semgrep/cli.py)
- [cli/src/semgrep/mcp/models.py](cli/src/semgrep/mcp/models.py)
- [cli/src/semgrep/mcp/server.py](cli/src/semgrep/mcp/server.py)
- [cli/src/semgrep/mcp/utilities/tracing.py](cli/src/semgrep/mcp/utilities/tracing.py)
- [cli/src/semgrep/mcp/utilities/utils.py](cli/src/semgrep/mcp/utilities/utils.py)
- [cli/src/semgrep/metrics.py](cli/src/semgrep/metrics.py)
- [cli/src/semgrep/rpc.py](cli/src/semgrep/rpc.py)
- [cli/src/semgrep/rpc_call.py](cli/src/semgrep/rpc_call.py)
- [cli/src/semgrep/simple_profiling.py](cli/src/semgrep/simple_profiling.py)
- [cli/tests/check-markers](cli/tests/check-markers)
- [cli/tests/default/e2e/snapshots/test_metrics/test_metrics_payload/pro_flag0/metrics-payload.json](cli/tests/default/e2e/snapshots/test_metrics/test_metrics_payload/pro_flag0/metrics-payload.json)
- [cli/tests/default/e2e/test_metrics.py](cli/tests/default/e2e/test_metrics.py)
- [cli/uv.lock](cli/uv.lock)
- [dune-project](dune-project)
- [libs/profiling/Profiling.ml](libs/profiling/Profiling.ml)
- [release_changes.md](release_changes.md)
- [semgrep.opam](semgrep.opam)
- [semgrep.opam.template](semgrep.opam.template)
- [setup.py](setup.py)
- [src/core/Version.ml](src/core/Version.ml)
- [src/lsp_legacy/Legacy_unit_ls.ml](src/lsp_legacy/Legacy_unit_ls.ml)
- [src/osemgrep/cli_ci/Ci_subcommand.ml](src/osemgrep/cli_ci/Ci_subcommand.ml)
- [src/osemgrep/cli_ci/Test_ci_subcommand.ml](src/osemgrep/cli_ci/Test_ci_subcommand.ml)
- [src/osemgrep/core/Metrics_.ml](src/osemgrep/core/Metrics_.ml)
- [src/osemgrep/core/Metrics_.mli](src/osemgrep/core/Metrics_.mli)
- [src/osemgrep/networking/Semgrep_App.ml](src/osemgrep/networking/Semgrep_App.ml)
- [src/osemgrep/networking/Semgrep_App.mli](src/osemgrep/networking/Semgrep_App.mli)
- [src/osemgrep/networking/Semgrep_Metrics.ml](src/osemgrep/networking/Semgrep_Metrics.ml)
- [src/osemgrep/networking/Semgrep_Metrics.mli](src/osemgrep/networking/Semgrep_Metrics.mli)
- [src/osemgrep/networking/Unit_app.ml](src/osemgrep/networking/Unit_app.ml)
- [src/osemgrep/networking/Unit_app.mli](src/osemgrep/networking/Unit_app.mli)
- [src/osemgrep/reporting/Cli_json_output.ml](src/osemgrep/reporting/Cli_json_output.ml)
- [src/osemgrep/reporting/Cli_json_output.mli](src/osemgrep/reporting/Cli_json_output.mli)
- [src/osemgrep/reporting/Output.ml](src/osemgrep/reporting/Output.ml)
- [src/osemgrep/reporting/Output.mli](src/osemgrep/reporting/Output.mli)
- [src/osemgrep/reporting/Sarif_output.ml](src/osemgrep/reporting/Sarif_output.ml)
- [src/osemgrep/reporting/Sarif_output.mli](src/osemgrep/reporting/Sarif_output.mli)
- [src/rpc/README.txt](src/rpc/README.txt)
- [src/rpc/RPC.ml](src/rpc/RPC.ml)
- [src/rpc/RPC.mli](src/rpc/RPC.mli)
- [src/rpc/RPC_return.ml](src/rpc/RPC_return.ml)
- [src/rpc/RPC_return.mli](src/rpc/RPC_return.mli)
- [src/rpc/dune](src/rpc/dune)

</details>



## Purpose and Scope

This document describes how Semgrep's Python CLI (pysemgrep) and OCaml core (semgrep-core) communicate across the language boundary. It covers the motivation for the hybrid architecture, the RPC mechanism that enables communication, and how type safety is maintained.

For details about:
- The specific RPC protocol format, see [RPC Protocol](#3.1)
- Type definitions and schema, see [ATD Type Definitions](#3.2)  
- Available RPC endpoints, see [RPC Handlers](#3.3)
- The Python CLI layer, see [CLI and Commands](#4)
- The OCaml core engine, see [Core Architecture](#2)

## Motivation for Hybrid Architecture

Semgrep uses a dual-language architecture where Python handles user interaction, configuration, and orchestration, while OCaml performs computationally intensive analysis tasks. This design provides several benefits:

| Aspect | Python Layer | OCaml Layer |
|--------|-------------|-------------|
| **Primary Role** | User interface, workflow orchestration | Pattern matching, parsing, analysis |
| **Performance** | Adequate for I/O and coordination | High performance for CPU-intensive work |
| **Ecosystem** | Rich libraries for CLI, HTTP, packaging | Strong type system, parser generators |
| **Distribution** | Easy PyPI packaging | Static binary compilation |
| **Migration Path** | Allows gradual migration to OCaml | Can incrementally take over Python features |

The RPC boundary allows functionality to be incrementally migrated from Python to OCaml without requiring a complete rewrite.

**Sources:** [CHANGELOG.md:1-773](), [Makefile:1-432](), [Dockerfile:1-438]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Python Process"
        CLI["cli.py<br/>Main Entry Point"]
        Commands["Command Handlers<br/>scan.py, ci.py"]
        RpcSession["RpcSession<br/>rpc.py"]
    end
    
    subgraph "RPC Protocol"
        Stdin["STDIN<br/>Length-Prefixed JSON"]
        Stdout["STDOUT<br/>Length-Prefixed JSON"]
    end
    
    subgraph "OCaml Subprocess"
        RpcDispatcher["RPC.handle_call()<br/>RPC.ml"]
        Handlers["RPC_return module<br/>Implementation"]
        Core["Core Engine<br/>Core_scan.ml, etc."]
    end
    
    CLI --> Commands
    Commands --> RpcSession
    RpcSession -->|"spawn --rpc"| RpcDispatcher
    RpcSession -->|"write packet"| Stdin
    Stdin --> RpcDispatcher
    RpcDispatcher --> Handlers
    Handlers --> Core
    Core --> Handlers
    Handlers --> RpcDispatcher
    RpcDispatcher -->|"write packet"| Stdout
    Stdout --> RpcSession
    
    style RpcSession fill:#e1f5ff
    style RpcDispatcher fill:#ffe1e1
```

**Communication Model:**
- Python spawns OCaml as a subprocess with the `--rpc` flag
- Communication occurs over stdin/stdout using length-prefixed JSON packets
- Multiple RPC calls can be made within a single session
- The subprocess is kept alive between calls for efficiency

**Sources:** [cli/src/semgrep/rpc.py:1-400](), [src/rpc/RPC.ml:1-157]()

## RPC Session Management

The Python side manages the lifecycle of the OCaml subprocess through the `RpcSession` class:

```mermaid
stateDiagram-v2
    [*] --> Closed
    Closed --> Opening: __enter__()
    Opening --> Open: subprocess.Popen()
    Open --> Calling: rpc_call()
    Calling --> Open: response received
    Open --> Closing: __exit__()
    Closing --> Closed: proc.terminate()
    Closed --> [*]
    
    Open --> Error: timeout/error
    Error --> Closing
```

**Key Components:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `RpcSession` | [cli/src/semgrep/rpc.py:58-201]() | Context manager for subprocess lifecycle |
| `rpc_call()` | [cli/src/semgrep/rpc.py:204-283]() | Sends request, receives response |
| `--rpc` mode | OCaml binary flag | Enables RPC server mode |

**Session Lifecycle:**

1. **Initialization**: Python determines which binary to spawn (`semgrep-core` vs `osemgrep`)
2. **Spawning**: Subprocess created with `--rpc` flag
3. **Communication**: Multiple RPC calls exchanged via stdin/stdout
4. **Cleanup**: Subprocess terminated gracefully (with timeout)

**Sources:** [cli/src/semgrep/rpc.py:58-283]()

## Protocol Overview

The RPC protocol uses a simple framing mechanism to delimit messages:

```mermaid
sequenceDiagram
    participant P as Python<br/>RpcSession
    participant I as stdin
    participant O as stdout
    participant M as OCaml<br/>RPC.ml
    
    Note over P,M: Session Start
    P->>M: spawn with --rpc flag
    
    Note over P,M: RPC Call
    P->>P: Serialize FunctionCall to JSON
    P->>P: Prepend 4-byte length (big-endian)
    P->>I: Write length + JSON packet
    I->>M: Read 4-byte length
    M->>I: Read N bytes of JSON
    M->>M: Parse JSON to function_call
    M->>M: handle_call() dispatcher
    M->>M: Execute function
    M->>M: Serialize function_return to JSON
    M->>M: Prepend 4-byte length
    M->>O: Write length + JSON packet
    O->>P: Read 4-byte length
    P->>O: Read N bytes of JSON
    P->>P: Parse JSON to FunctionReturn
    P->>P: Return result
    
    Note over P,M: Session End
    P->>M: Close stdin
    M->>M: Exit gracefully
```

**Packet Format:**
- **Header**: 4 bytes, big-endian unsigned integer specifying payload length
- **Payload**: UTF-8 encoded JSON string

The protocol is stateless at the message level - each call is independent. For details, see [RPC Protocol](#3.1).

**Sources:** [cli/src/semgrep/rpc.py:286-372](), [src/rpc/RPC.ml:1-157]()

## Type Safety with ATD

Type safety across the Python-OCaml boundary is ensured using **ATD (Adjustable Type Definitions)**:

```mermaid
graph LR
    ATD["semgrep_output_v1.atd<br/>Type Definitions"]
    
    subgraph "Code Generation"
        ATDGen["atdgen compiler"]
    end
    
    subgraph "Python"
        PyTypes["semgrep_output_v1.py<br/>Generated Python types"]
        PyJSON["JSON serialization"]
    end
    
    subgraph "OCaml"
        MLTypes["Semgrep_output_v1_t.ml<br/>Generated OCaml types"]
        MLJSONWrite["Semgrep_output_v1_j.ml<br/>JSON writing"]
        MLJSONRead["Semgrep_output_v1_j.ml<br/>JSON reading"]
    end
    
    ATD --> ATDGen
    ATDGen -->|generate| PyTypes
    ATDGen -->|generate| MLTypes
    ATDGen -->|generate| MLJSONWrite
    ATDGen -->|generate| MLJSONRead
    
    PyTypes --> PyJSON
    PyJSON -.JSON.-> MLJSONRead
    MLJSONWrite -.JSON.-> PyJSON
```

**Key Characteristics:**
- Single source of truth for types in `.atd` files
- Both language bindings generated from same specification
- Compile-time type checking in both languages
- Automatic JSON serialization/deserialization
- Version compatibility through schema evolution

For details on ATD schemas, see [ATD Type Definitions](#3.2).

**Sources:** [cli/src/semgrep/semgrep_interfaces/](), [dune-project:1-603]()

## RPC Operations

The RPC interface exposes several categories of operations:

### Output Formatting

| Operation | Python Call | OCaml Handler | Purpose |
|-----------|-------------|---------------|---------|
| `format()` | [cli/src/semgrep/rpc_call.py:30-37]() | [src/rpc/RPC_return.ml]() | Format CLI output to text |
| `sarif_format()` | [cli/src/semgrep/rpc_call.py:52-61]() | [src/rpc/RPC_return.ml]() | Format output as SARIF |

### Code Modification

| Operation | Python Call | OCaml Handler | Purpose |
|-----------|-------------|---------------|---------|
| `apply_fixes()` | [cli/src/semgrep/rpc_call.py:41-48]() | [src/rpc/RPC_return.ml]() | Apply autofix edits to files |

### Metadata Collection

| Operation | Python Call | OCaml Handler | Purpose |
|-----------|-------------|---------------|---------|
| `contributions()` | [cli/src/semgrep/rpc_call.py:65-71]() | [src/rpc/RPC_return.ml]() | Get git contributor info |

### Validation

| Operation | Python Call | OCaml Handler | Purpose |
|-----------|-------------|---------------|---------|
| `validate()` | [cli/src/semgrep/rpc_call.py:75-85]() | [src/rpc/RPC_return.ml]() | Validate rule configuration |

### Supply Chain (Pro)

| Operation | Python Call | OCaml Handler | Purpose |
|-----------|-------------|---------------|---------|
| `resolve_dependencies()` | [cli/src/semgrep/rpc_call.py:89-106]() | [src/rpc/RPC.ml:85-99]() | Resolve package dependencies |
| `upload_symbol_analysis()` | [cli/src/semgrep/rpc_call.py:110-120]() | [src/rpc/RPC.ml:100-111]() | Upload symbol analysis results |

The dispatcher in [src/rpc/RPC.ml:58-159]() routes each `function_call` to the appropriate handler. For complete details, see [RPC Handlers](#3.3).

**Sources:** [cli/src/semgrep/rpc_call.py:1-160](), [src/rpc/RPC.ml:58-159]()

## Call/Response Flow

A typical RPC call follows this flow:

```mermaid
sequenceDiagram
    participant Cmd as Command Handler<br/>e.g., scan.py
    participant Wrap as RPC Wrapper<br/>rpc_call.py
    participant Sess as RpcSession<br/>rpc.py
    participant Disp as Dispatcher<br/>RPC.ml
    participant Hand as Handler<br/>RPC_return.ml
    
    Cmd->>Wrap: format(formatter, ctx, output)
    Wrap->>Wrap: Create CallFormatter
    Wrap->>Sess: rpc_call(call, RetFormatter)
    Sess->>Sess: Serialize to JSON
    Sess->>Sess: Write length + JSON to stdin
    Sess->>Disp: [via stdin]
    Disp->>Disp: Read length + JSON
    Disp->>Disp: Parse to function_call
    Disp->>Disp: Match `CallFormatter
    Disp->>Hand: format output_format ctx cli_output
    Hand->>Hand: Format output to string
    Hand-->>Disp: Return formatted string
    Disp->>Disp: Wrap in `RetFormatter
    Disp->>Disp: Serialize to JSON
    Disp->>Sess: Write length + JSON to stdout
    Sess->>Sess: Read length + JSON
    Sess->>Sess: Parse to function_return
    Sess->>Wrap: Extract RetFormatter.value
    Wrap-->>Cmd: Return formatted string
```

**Error Handling:**
- OCaml errors returned as `Error(string)` in result type
- Python logs warnings and may return None
- Subprocess failures trigger exceptions in Python
- Timeouts handled with graceful termination

**Sources:** [cli/src/semgrep/rpc_call.py:30-37](), [cli/src/semgrep/rpc.py:204-283](), [src/rpc/RPC.ml:58-159]()

## Binary Selection

The Python side determines which binary to invoke based on availability:

```mermaid
flowchart TD
    Start["RpcSession.__init__()"]
    CheckOSem{"osemgrep<br/>available?"}
    UseOSem["Use osemgrep"]
    CheckCore{"semgrep-core<br/>available?"}
    UseCore["Use semgrep-core"]
    Error["Raise Error:<br/>No binary found"]
    
    Start --> CheckOSem
    CheckOSem -->|Yes| UseOSem
    CheckOSem -->|No| CheckCore
    CheckCore -->|Yes| UseCore
    CheckCore -->|No| Error
    
    UseOSem --> Spawn["Spawn subprocess<br/>with --rpc"]
    UseCore --> Spawn
    Error --> End[["Error Exit"]]
    Spawn --> End[["Session Ready"]]
```

**Binary Priority:**
1. `osemgrep` (newer unified binary)
2. `semgrep-core` (legacy core-only binary)

**Sources:** [cli/src/semgrep/rpc.py:68-100]()

## Subprocess Lifecycle Management

```mermaid
stateDiagram-v2
    [*] --> NotStarted
    NotStarted --> Starting: __enter__()
    Starting --> Running: Popen() succeeds
    Starting --> Failed: Popen() fails
    
    Running --> Processing: rpc_call()
    Processing --> Running: call completes
    Processing --> Timeout: CALL_TIMEOUT exceeded
    Processing --> Error: exception raised
    
    Running --> Terminating: __exit__()
    Timeout --> Terminating: cleanup
    Error --> Terminating: cleanup
    
    Terminating --> TermWait: send terminate signal
    TermWait --> Killed: TERMINATE_TIMEOUT exceeded
    TermWait --> Terminated: clean exit
    Killed --> Terminated: send kill signal
    
    Failed --> [*]
    Terminated --> [*]
```

**Timeout Values:**

| Timeout | Location | Value | Purpose |
|---------|----------|-------|---------|
| `CALL_TIMEOUT` | [cli/src/semgrep/rpc.py:54]() | 10 seconds | Max time per RPC call |
| `TERMINATE_TIMEOUT` | [cli/src/semgrep/rpc.py:55]() | 2 seconds | Grace period before kill |

**Sources:** [cli/src/semgrep/rpc.py:58-283]()

## Capabilities and Security

The OCaml RPC handlers require specific capabilities to perform operations:

```mermaid
graph TB
    subgraph "Capability Types"
        Network["Cap.network<br/>HTTP requests"]
        Exec["Cap.exec<br/>Execute subprocesses"]
        Tmp["Cap.tmp<br/>Create temp files"]
        Readdir["Cap.readdir<br/>Read directories"]
        Random["Cap.random<br/>Random generation"]
        Chdir["Cap.chdir<br/>Change directory"]
    end
    
    subgraph "RPC Handlers"
        HandleCall["RPC.handle_call()"]
        Autofix["autofix()"]
        Sarif["sarif_format()"]
        Contrib["contributions()"]
        Resolve["resolve_dependencies()"]
    end
    
    HandleCall --> Autofix
    HandleCall --> Sarif
    HandleCall --> Contrib
    HandleCall --> Resolve
    
    Tmp --> Sarif
    Exec --> Contrib
    Exec --> Resolve
    Tmp --> Resolve
    Chdir --> Resolve
    Readdir --> Resolve
```

The capability system ensures that handlers only have access to the system resources they need.

**Sources:** [src/rpc/RPC.ml:45-53]()

## Metrics Collection

Both Python and OCaml collect metrics independently, which converge at the metrics endpoint:

```mermaid
graph TB
    subgraph "Python Metrics"
        PyMetrics["metrics.py<br/>Metrics class"]
        PyPayload["Payload<br/>Python-side data"]
    end
    
    subgraph "OCaml Metrics"
        MLMetrics["Metrics_.ml<br/>Metrics module"]
        MLPayload["payload<br/>OCaml-side data"]
    end
    
    subgraph "ATD Schema"
        MetricsSchema["semgrep_metrics.atd<br/>Payload type"]
    end
    
    subgraph "Backend"
        Endpoint["metrics.semgrep.dev"]
    end
    
    MetricsSchema --> PyPayload
    MetricsSchema --> MLPayload
    
    PyMetrics --> PyPayload
    MLMetrics --> MLPayload
    
    PyPayload -->|HTTP POST| Endpoint
    MLPayload -->|HTTP POST| Endpoint
```

Both layers construct metrics payloads using the same ATD schema, ensuring compatibility when sent to the telemetry endpoint.

**Sources:** [cli/src/semgrep/metrics.py:1-600](), [src/osemgrep/core/Metrics_.ml:1-600]()

## Migration Strategy

The RPC boundary enables incremental migration of features from Python to OCaml:

| Feature | Current Location | Notes |
|---------|-----------------|-------|
| Output formatting | OCaml | Migrated via RPC |
| Autofix application | OCaml | Migrated via RPC |
| Git contributions | OCaml | Migrated via RPC |
| Rule validation | OCaml | Migrated via RPC |
| Dependency resolution | OCaml (Pro) | Migrated via RPC |
| Symbol analysis | OCaml (Pro) | Migrated via RPC |
| Configuration loading | Python | Future migration candidate |
| Target management | Python | Future migration candidate |
| HTTP client (App) | Both | Separate implementations |

The pattern is to:
1. Define operation in `semgrep_output_v1.atd`
2. Generate types for both languages
3. Implement handler in OCaml
4. Add RPC dispatcher case
5. Create Python wrapper function
6. Replace Python implementation with RPC call

**Sources:** [cli/src/semgrep/rpc_call.py:1-160](), [src/rpc/RPC.ml:58-159](), [CHANGELOG.md:1-773]()

---

# Page: RPC Protocol

# RPC Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/semgrep/autofix.py](cli/src/semgrep/autofix.py)
- [cli/src/semgrep/cli.py](cli/src/semgrep/cli.py)
- [cli/src/semgrep/mcp/models.py](cli/src/semgrep/mcp/models.py)
- [cli/src/semgrep/mcp/server.py](cli/src/semgrep/mcp/server.py)
- [cli/src/semgrep/mcp/utilities/tracing.py](cli/src/semgrep/mcp/utilities/tracing.py)
- [cli/src/semgrep/mcp/utilities/utils.py](cli/src/semgrep/mcp/utilities/utils.py)
- [cli/src/semgrep/metrics.py](cli/src/semgrep/metrics.py)
- [cli/src/semgrep/rpc.py](cli/src/semgrep/rpc.py)
- [cli/src/semgrep/rpc_call.py](cli/src/semgrep/rpc_call.py)
- [cli/src/semgrep/simple_profiling.py](cli/src/semgrep/simple_profiling.py)
- [cli/tests/default/e2e/snapshots/test_metrics/test_metrics_payload/pro_flag0/metrics-payload.json](cli/tests/default/e2e/snapshots/test_metrics/test_metrics_payload/pro_flag0/metrics-payload.json)
- [cli/tests/default/e2e/test_metrics.py](cli/tests/default/e2e/test_metrics.py)
- [libs/profiling/Profiling.ml](libs/profiling/Profiling.ml)
- [src/lsp_legacy/Legacy_unit_ls.ml](src/lsp_legacy/Legacy_unit_ls.ml)
- [src/osemgrep/cli_ci/Ci_subcommand.ml](src/osemgrep/cli_ci/Ci_subcommand.ml)
- [src/osemgrep/cli_ci/Test_ci_subcommand.ml](src/osemgrep/cli_ci/Test_ci_subcommand.ml)
- [src/osemgrep/core/Metrics_.ml](src/osemgrep/core/Metrics_.ml)
- [src/osemgrep/core/Metrics_.mli](src/osemgrep/core/Metrics_.mli)
- [src/osemgrep/networking/Semgrep_App.ml](src/osemgrep/networking/Semgrep_App.ml)
- [src/osemgrep/networking/Semgrep_App.mli](src/osemgrep/networking/Semgrep_App.mli)
- [src/osemgrep/networking/Semgrep_Metrics.ml](src/osemgrep/networking/Semgrep_Metrics.ml)
- [src/osemgrep/networking/Semgrep_Metrics.mli](src/osemgrep/networking/Semgrep_Metrics.mli)
- [src/osemgrep/networking/Unit_app.ml](src/osemgrep/networking/Unit_app.ml)
- [src/osemgrep/networking/Unit_app.mli](src/osemgrep/networking/Unit_app.mli)
- [src/osemgrep/reporting/Cli_json_output.ml](src/osemgrep/reporting/Cli_json_output.ml)
- [src/osemgrep/reporting/Cli_json_output.mli](src/osemgrep/reporting/Cli_json_output.mli)
- [src/osemgrep/reporting/Output.ml](src/osemgrep/reporting/Output.ml)
- [src/osemgrep/reporting/Output.mli](src/osemgrep/reporting/Output.mli)
- [src/osemgrep/reporting/Sarif_output.ml](src/osemgrep/reporting/Sarif_output.ml)
- [src/osemgrep/reporting/Sarif_output.mli](src/osemgrep/reporting/Sarif_output.mli)
- [src/rpc/README.txt](src/rpc/README.txt)
- [src/rpc/RPC.ml](src/rpc/RPC.ml)
- [src/rpc/RPC.mli](src/rpc/RPC.mli)
- [src/rpc/RPC_return.ml](src/rpc/RPC_return.ml)
- [src/rpc/RPC_return.mli](src/rpc/RPC_return.mli)
- [src/rpc/dune](src/rpc/dune)

</details>



## Purpose and Scope

The RPC Protocol defines the communication mechanism between the Python CLI (`pysemgrep`) and the OCaml analysis engine (`semgrep-core`). This page documents the low-level packet format, stdin/stdout communication channels, and request/response flow. For information about the type definitions exchanged over this protocol, see [ATD Type Definitions](#3.2). For the available RPC endpoints and their implementations, see [RPC Handlers](#3.3).

## Protocol Overview

The RPC protocol enables Python to invoke OCaml functions through a subprocess-based communication channel. The protocol uses **length-prefixed packets** over **stdin/stdout** pipes, with payloads serialized as JSON using ATD-generated type definitions.

**Key Characteristics:**
- **Transport**: stdin/stdout of spawned subprocess
- **Framing**: Length prefix (ASCII decimal) + newline + payload
- **Encoding**: UTF-8
- **Serialization**: JSON (via ATD)
- **Modes**: Single-call (spawn-per-request) or session-based (persistent subprocess)

Sources: [src/rpc/RPC.ml:1-269](), [cli/src/semgrep/rpc.py:1-267](), [src/rpc/README.txt]()

## Packet Structure

### Wire Format

Each packet consists of:
1. **Size Header**: ASCII decimal integer representing payload size in bytes
2. **Newline**: Single `\n` character
3. **Payload**: UTF-8 encoded JSON string

```
<size_in_bytes>\n<json_payload>
```

**Example:**
```
45
{"function_call":{"CallContributions":[]}}
```

Sources: [src/rpc/RPC.ml:191-214](), [cli/src/semgrep/rpc.py:93-112]()

### Size Calculation

The size is calculated as the **byte length** of the UTF-8 encoded payload, not the character length. This distinction matters for strings containing multi-byte Unicode characters.

**Python Implementation:**
```python
size: int = len(packet.encode(ENCODING))  # ENCODING = "utf-8"
```

**OCaml Implementation:**
```ocaml
let size = String.length str in
let size_str = string_of_int size in
```

Sources: [cli/src/semgrep/rpc.py:106-112](), [src/rpc/RPC.ml:208-214]()

## Communication Architecture

### Process Model

```mermaid
graph TB
    subgraph "Python Process (pysemgrep)"
        CLI["CLI Code<br/>cli/src/semgrep/commands/"]
        RpcClient["RPC Client<br/>rpc.py"]
        Subprocess["subprocess.Popen"]
    end
    
    subgraph "OCaml Process (semgrep-core -rpc)"
        Stdin["stdin<br/>Input Channel"]
        RpcServer["RPC Server<br/>RPC.ml"]
        Handlers["RPC Handlers<br/>RPC_return.ml"]
        Stdout["stdout<br/>Output Channel"]
    end
    
    CLI -->|"rpc_call()"| RpcClient
    RpcClient -->|"spawn"| Subprocess
    Subprocess -->|"pipe"| Stdin
    
    Stdin -->|"read_header()<br/>read_packet()"| RpcServer
    RpcServer -->|"handle_call()"| Handlers
    Handlers -->|"result"| RpcServer
    RpcServer -->|"write_packet()"| Stdout
    
    Stdout -->|"pipe"| Subprocess
    Subprocess -->|"return"| RpcClient
    RpcClient -->|"result"| CLI
```

Sources: [cli/src/semgrep/rpc.py:136-228](), [src/rpc/RPC.ml:217-261]()

### Command Line Invocation

The Python client spawns the OCaml binary with the `-rpc` flag:

```
semgrep-core -rpc [-simple_profiling] [-debug] [-trace] [-trace_endpoint URL]
```

**Command Construction:**
- Base: `semgrep-core -rpc` (or `semgrep-core-pro -rpc` if available)
- Optional: `-simple_profiling` for performance tracking
- Optional: `-debug` when Python logging level is DEBUG
- Optional: `-trace` and `-trace_endpoint` for OpenTelemetry

Sources: [cli/src/semgrep/rpc.py:136-158]()

## Request/Response Flow

### Single Call Mode

The default mode spawns a new subprocess for each RPC call:

```mermaid
sequenceDiagram
    participant Python as Python Client<br/>(rpc.py)
    participant Proc as subprocess.Popen
    participant OCaml as OCaml Server<br/>(RPC.ml)
    
    Python->>Proc: spawn("semgrep-core -rpc")
    activate Proc
    
    Python->>Proc: write size + \n
    Python->>Proc: write JSON payload
    Python->>Proc: close stdin
    
    Proc->>OCaml: forward to stdin
    activate OCaml
    
    OCaml->>OCaml: read_header()
    OCaml->>OCaml: read_packet(size)
    OCaml->>OCaml: parse FunctionCall
    OCaml->>OCaml: handle_call()
    
    OCaml->>Proc: write size + \n
    OCaml->>Proc: write JSON result
    OCaml->>Proc: flush stdout
    
    deactivate OCaml
    Proc->>Python: forward from stdout
    
    Python->>Python: read size line
    Python->>Python: read payload
    Python->>Python: parse FunctionResult
    
    Python->>Proc: wait(timeout=1s)
    Proc-->>Python: exit code 0
    deactivate Proc
    
    Python->>Python: return result
```

**Lifecycle Steps:**
1. **Spawn**: Python creates subprocess with stdin/stdout pipes
2. **Send Request**: Write packet with `FunctionCall`
3. **Close Input**: Close stdin to signal end of input
4. **Process**: OCaml reads, executes, writes result
5. **Receive Response**: Python reads packet with `FunctionResult`
6. **Terminate**: Wait for clean exit (1s timeout) or kill

Sources: [cli/src/semgrep/rpc.py:161-228](), [src/rpc/RPC.ml:216-261]()

### Session Mode (RpcSession)

For multiple calls, `RpcSession` maintains a persistent subprocess:

```mermaid
sequenceDiagram
    participant Client as Python Code
    participant Session as RpcSession
    participant Proc as subprocess.Popen
    participant Server as OCaml RPC Server
    
    Client->>Session: __enter__()
    Session->>Proc: spawn persistent process
    activate Proc
    
    loop Multiple Calls
        Client->>Session: call(function_call)
        Session->>Proc: write packet
        Proc->>Server: read_header()
        Server->>Server: handle_request()
        Server->>Proc: write packet
        Proc->>Session: read packet
        Session->>Client: return result
    end
    
    Client->>Session: __exit__()
    Session->>Proc: close stdin
    Session->>Proc: wait(timeout=1s)
    
    alt Clean Exit
        Proc-->>Session: exit 0
    else Timeout
        Session->>Proc: kill()
    end
    
    deactivate Proc
```

**Benefits:**
- Avoids subprocess spawn overhead
- Reuses loaded Pro engine binary
- Amortizes initialization costs across multiple calls

**Usage Pattern:**
```python
with RpcSession() as session:
    result1 = session.call(call1)
    result2 = session.call(call2)
    # Process exits on context exit
```

Sources: [cli/src/semgrep/rpc.py:233-267]()

## Implementation Details

### Python Client (`rpc.py`)

#### Writing Packets

The `_write_packet()` function serializes the size header and payload:

```python
def _write_packet(io: IO[bytes], packet: str) -> None:
    size: int = len(packet.encode(ENCODING))  # UTF-8 byte length
    size_str = str(size) + "\n"
    io.write(size_str.encode(ENCODING))
    io.write(packet.encode(ENCODING))
    io.flush()
```

**Key Points:**
- Size is **bytes**, not characters
- Flush is mandatory to ensure OCaml receives data
- Both size header and payload are UTF-8 encoded

Sources: [cli/src/semgrep/rpc.py:106-112]()

#### Reading Packets

The `_read_packet()` function reads the size header, then the payload:

```python
def _read_packet(io: IO[bytes]) -> Optional[str]:
    # Read size line (guaranteed full line unless EOF)
    size_str = io.readline().decode(ENCODING).strip()
    if not size_str.isdigit():
        logger.error(f"Expected a number, got '{size_str[:50]}'")
        return None
    
    size = int(size_str)
    return _really_read(io, size)
```

**Error Handling:**
- Non-numeric size header: Log and return None
- Truncated on logging to avoid log spam
- EOF detection in `_really_read()`

Sources: [cli/src/semgrep/rpc.py:93-103]()

#### Partial Reads

The `_really_read()` helper handles partial reads from the stream:

```python
def _really_read(io: IO[bytes], size: int) -> str:
    out: bytes = b""
    while len(out) < size:
        new: bytes = io.read(size)
        if len(new) == 0:  # EOF
            logger.error(f"0 bytes read from RPC input stream")
            break
        out = out + new
    return out.decode(ENCODING, errors="replace")
```

**Robustness:**
- Loop until full payload received
- Detect EOF (zero-byte read)
- Replace invalid UTF-8 sequences with `<?>`

Sources: [cli/src/semgrep/rpc.py:66-90]()

### OCaml Server (`RPC.ml`)

#### Reading Headers

The `read_header()` function parses the size:

```ocaml
let read_header chan_in =
  let parse_header header =
    match int_of_string_opt header with
    | Some i -> Ok (Size i)
    | None ->
        let truncated = String_.safe_sub header 0 50 in
        Error (spf "Error decoding RPC request: expected integer, got '%s'"
                 truncated)
  in
  try parse_header (input_line chan_in) with
  | End_of_file -> Ok Stop
```

**Return Values:**
- `Ok (Size n)`: Valid size header
- `Ok Stop`: EOF encountered (clean shutdown)
- `Error msg`: Invalid header format

Sources: [src/rpc/RPC.ml:191-202]()

#### Reading Packets

The `read_packet()` function reads exactly `size` bytes:

```ocaml
let read_packet chan_in size =
  try Ok (really_input_string chan_in size) with
  | End_of_file -> Error "Reached EOF while reading RPC request"
```

**Built-in Guarantee:**
- `really_input_string` reads full size or raises `End_of_file`
- No need for loop (unlike Python)

Sources: [src/rpc/RPC.ml:204-206]()

#### Writing Packets

The `write_packet()` function formats and sends responses:

```ocaml
let write_packet chan_out str =
  let size = String.length str in
  let size_str = string_of_int size in
  output_string chan_out size_str;
  output_char chan_out '\n';
  output_string chan_out str;
  flush chan_out
```

**Critical Operations:**
- Convert size to string
- Output size, newline, payload
- **Flush**: Essential for Python to receive data

Sources: [src/rpc/RPC.ml:208-214]()

#### Request Loop

The `handle_multiple_requests()` function processes requests until EOF:

```ocaml
let rec handle_multiple_requests (caps : < caps ; .. >) chan_in chan_out =
  match read_header chan_in with
  | Ok Stop -> ()
  | Ok (Size size) -> begin
      handle_request caps chan_in chan_out size;
      handle_multiple_requests caps chan_in chan_out
    end
  | Error str ->
      write_packet chan_out
        (Semgrep_output_v1_j.string_of_function_return (`RetError str))
```

**Termination:**
- `Stop`: Clean exit when stdin closes
- Tail recursion for next request
- Error responses written for invalid headers

Sources: [src/rpc/RPC.ml:251-261]()

## Type Flow and Serialization

### OCaml to JSON to Python

```mermaid
graph LR
    subgraph "OCaml Side"
        OcamlType["function_return<br/>(OCaml variant)"]
        OcamlATD["Semgrep_output_v1_j<br/>.string_of_function_return"]
        OcamlJSON["JSON String"]
    end
    
    subgraph "Transport"
        Wire["Length + \\n + Payload<br/>(stdin/stdout)"]
    end
    
    subgraph "Python Side"
        PyJSON["JSON String"]
        PyATD["FunctionResult<br/>.from_json_string"]
        PyType["FunctionResult<br/>(Python dataclass)"]
    end
    
    OcamlType -->|"serialize"| OcamlATD
    OcamlATD --> OcamlJSON
    OcamlJSON -->|"write_packet"| Wire
    Wire -->|"read_packet"| PyJSON
    PyJSON -->|"deserialize"| PyATD
    PyATD --> PyType
```

**Example Flow:**
1. OCaml creates `RetApplyFixes { modified_file_count = 3; fixed_lines = [...] }`
2. ATD serializes to `{"RetApplyFixes": {"modified_file_count": 3, ...}}`
3. Length prefix added: `126\n{...}`
4. Python reads `126` bytes, deserializes to `FunctionResult` dataclass

Sources: [src/rpc/RPC.ml:236-248](), [cli/src/semgrep/rpc.py:115-127]()

## Profiling Integration

Every RPC response includes profiling data from the OCaml side:

### FunctionResult Structure

```ocaml
type function_result = {
  function_return : function_return;
  profiling_results : simple_profiling_results option;
}
```

The Python client extracts and merges this data:

```python
def _parse_function_result(packet: str) -> Optional[out.FunctionReturn]:
    res = out.FunctionResult.from_json_string(packet)
    import_simple_profiling(res.profiling_results)  # Merge into global state
    return res.function_return
```

**Use Cases:**
- Track time spent in RPC calls
- Attribute performance to specific operations
- Aggregate profiling across multiple RPC calls in session mode

Sources: [src/rpc/RPC.ml:241-246](), [cli/src/semgrep/rpc.py:115-127](), [cli/src/semgrep/simple_profiling.py:1-116]()

## Error Handling

### Subprocess Lifecycle

#### Clean Termination

After reading the response, Python waits for clean exit:

```python
try:
    proc.wait(timeout=SUBPROC_TIMEOUT_S)  # 1 second
    if proc.returncode != 0:
        logger.error(f"RPC subprocess exited with code {proc.returncode}")
except subprocess.TimeoutExpired:
    logger.error(f"RPC subprocess did not exit cleanly. Killing it.")
    proc.kill()
```

**Timeout Rationale:**
- 1 second is typically sufficient for clean OCaml exit
- Prevents hanging if OCaml gets stuck
- Logs timeout for debugging but doesn't fail the call

Sources: [cli/src/semgrep/rpc.py:221-227]()

### Error Packet Format

All RPC calls can return an error instead of the expected result:

```json
{
  "function_return": {
    "RetError": "Error message describing what went wrong"
  }
}
```

**Python Handling:**
```python
if isinstance(ret.value, out.RetError):
    err: str = ret.value.value
    logger.error(f"RPC response indicated an error: {err}")
    return None
```

**OCaml Generation:**
```ocaml
| Error str -> `RetError str
```

Any exception during `handle_call()` is caught and converted to `RetError`.

Sources: [cli/src/semgrep/rpc.py:208-211](), [src/rpc/RPC.ml:229-239]()

### Deserialization Errors

If the JSON payload is malformed or doesn't match the schema:

**Python:**
```python
try:
    res = out.FunctionResult.from_json_string(packet)
    # ...
except Exception as e:
    truncated = packet[:50]
    logger.error(f"Error while deserializing RPC response '{truncated}': {e}")
    return None
```

**OCaml:**
```ocaml
let/ call =
  try Ok (Semgrep_output_v1_j.function_call_of_string call_str) with
  | e ->
      let e = Exception.catch e in
      Error (spf "Error parsing RPC request:\n%s" (Exception.to_string e))
```

Sources: [cli/src/semgrep/rpc.py:120-127](), [src/rpc/RPC.ml:221-227]()

## RpcSession Management

### Context Manager Protocol

The `RpcSession` class implements Python's context manager protocol for resource safety:

```python
class RpcSession:
    def __enter__(self) -> RpcSession:
        cmd = _cmd()
        self._proc = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=False,
        )
        return self
    
    def __exit__(
        self,
        exc_type: Optional[Type[BaseException]],
        exc_val: Optional[BaseException],
        exc_tb: Optional[TracebackType],
    ) -> None:
        # Close stdin to signal no more requests
        if self._proc.stdin is not None:
            self._proc.stdin.close()
        
        # Wait for clean exit
        try:
            self._proc.wait(timeout=SUBPROC_TIMEOUT_S)
        except subprocess.TimeoutExpired:
            logger.error("RpcSession subprocess did not exit cleanly")
            self._proc.kill()
```

**Guarantees:**
- Process spawned on entry
- Process terminated on exit (even if exception occurs)
- Stdin closed to signal end of session
- Cleanup via kill if timeout exceeded

Sources: [cli/src/semgrep/rpc.py:235-267]()

### Call Method

Individual calls within a session:

```python
def call(self, call: out.FunctionCall, cls: Type[T]) -> Optional[T]:
    if self._proc.stdin is None or self._proc.stdout is None:
        return None
    
    call_str = call.to_json_string().strip()
    _write_packet(self._proc.stdin, call_str)
    
    ret_str = _read_packet(self._proc.stdout)
    if ret_str is None:
        return None
    
    ret = _parse_function_result(ret_str)
    # ... error checking and type validation ...
    return ret.value
```

**Key Differences from Single Call:**
- No stdin close after write
- No subprocess wait after read
- Process persists across calls

Sources: [cli/src/semgrep/rpc.py:240-267]()

## Use Cases by Mode

### Single Call Mode

| RPC Endpoint | Typical Caller | Rationale |
|--------------|----------------|-----------|
| `CallContributions` | CI scans | One-time git log analysis |
| `CallFormatter` | Post-scan | Format output once |
| `CallSarifFormat` | Post-scan | Generate SARIF output |
| `CallValidate` | Rule validation | Quick one-off check |

Sources: [cli/src/semgrep/rpc_call.py:1-239]()

### Session Mode

| Use Case | Benefits |
|----------|----------|
| MCP Server | Multiple scans per session, avoid Pro engine reload |
| Interactive LSP | Real-time feedback across many requests |
| Batch Processing | Amortize spawn cost across multiple operations |

**Example: MCP Server maintains a session across tool calls:**

```python
async def mk_context(top_level_span) -> SemgrepContext:
    session = RpcSession()
    session.__enter__()
    return SemgrepContext(
        session_id=...,
        rpc_session=session,
        # ...
    )
```

Sources: [cli/src/semgrep/mcp/semgrep.py](), [cli/src/semgrep/mcp/server.py:433-444]()

## Summary Table

| Aspect | Python (rpc.py) | OCaml (RPC.ml) |
|--------|-----------------|----------------|
| **Role** | Client | Server |
| **Process** | Parent | Child (subprocess) |
| **Input** | stdout of subprocess | stdin |
| **Output** | stdin of subprocess | stdout |
| **Encoding** | UTF-8, `errors="replace"` | UTF-8 |
| **Framing** | Length + `\n` + payload | Length + `\n` + payload |
| **Size Type** | `int` (Python) | `int` (OCaml) |
| **Partial Reads** | Manual loop (`_really_read`) | Stdlib (`really_input_string`) |
| **Termination** | Close stdin + wait/kill | Detect stdin EOF |
| **Error Format** | Return `None` | Return `RetError` packet |

Sources: [cli/src/semgrep/rpc.py:1-267](), [src/rpc/RPC.ml:1-269]()

---

# Page: ATD Type Definitions

# ATD Type Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/semgrep/autofix.py](cli/src/semgrep/autofix.py)
- [cli/src/semgrep/cli.py](cli/src/semgrep/cli.py)
- [cli/src/semgrep/mcp/models.py](cli/src/semgrep/mcp/models.py)
- [cli/src/semgrep/mcp/server.py](cli/src/semgrep/mcp/server.py)
- [cli/src/semgrep/mcp/utilities/tracing.py](cli/src/semgrep/mcp/utilities/tracing.py)
- [cli/src/semgrep/mcp/utilities/utils.py](cli/src/semgrep/mcp/utilities/utils.py)
- [cli/src/semgrep/metrics.py](cli/src/semgrep/metrics.py)
- [cli/src/semgrep/rpc.py](cli/src/semgrep/rpc.py)
- [cli/src/semgrep/rpc_call.py](cli/src/semgrep/rpc_call.py)
- [cli/src/semgrep/simple_profiling.py](cli/src/semgrep/simple_profiling.py)
- [cli/tests/default/e2e/snapshots/test_metrics/test_metrics_payload/pro_flag0/metrics-payload.json](cli/tests/default/e2e/snapshots/test_metrics/test_metrics_payload/pro_flag0/metrics-payload.json)
- [cli/tests/default/e2e/test_metrics.py](cli/tests/default/e2e/test_metrics.py)
- [libs/profiling/Profiling.ml](libs/profiling/Profiling.ml)
- [src/lsp_legacy/Legacy_unit_ls.ml](src/lsp_legacy/Legacy_unit_ls.ml)
- [src/osemgrep/cli_ci/Ci_subcommand.ml](src/osemgrep/cli_ci/Ci_subcommand.ml)
- [src/osemgrep/cli_ci/Test_ci_subcommand.ml](src/osemgrep/cli_ci/Test_ci_subcommand.ml)
- [src/osemgrep/core/Metrics_.ml](src/osemgrep/core/Metrics_.ml)
- [src/osemgrep/core/Metrics_.mli](src/osemgrep/core/Metrics_.mli)
- [src/osemgrep/networking/Semgrep_App.ml](src/osemgrep/networking/Semgrep_App.ml)
- [src/osemgrep/networking/Semgrep_App.mli](src/osemgrep/networking/Semgrep_App.mli)
- [src/osemgrep/networking/Semgrep_Metrics.ml](src/osemgrep/networking/Semgrep_Metrics.ml)
- [src/osemgrep/networking/Semgrep_Metrics.mli](src/osemgrep/networking/Semgrep_Metrics.mli)
- [src/osemgrep/networking/Unit_app.ml](src/osemgrep/networking/Unit_app.ml)
- [src/osemgrep/networking/Unit_app.mli](src/osemgrep/networking/Unit_app.mli)
- [src/osemgrep/reporting/Cli_json_output.ml](src/osemgrep/reporting/Cli_json_output.ml)
- [src/osemgrep/reporting/Cli_json_output.mli](src/osemgrep/reporting/Cli_json_output.mli)
- [src/osemgrep/reporting/Output.ml](src/osemgrep/reporting/Output.ml)
- [src/osemgrep/reporting/Output.mli](src/osemgrep/reporting/Output.mli)
- [src/osemgrep/reporting/Sarif_output.ml](src/osemgrep/reporting/Sarif_output.ml)
- [src/osemgrep/reporting/Sarif_output.mli](src/osemgrep/reporting/Sarif_output.mli)
- [src/rpc/README.txt](src/rpc/README.txt)
- [src/rpc/RPC.ml](src/rpc/RPC.ml)
- [src/rpc/RPC.mli](src/rpc/RPC.mli)
- [src/rpc/RPC_return.ml](src/rpc/RPC_return.ml)
- [src/rpc/RPC_return.mli](src/rpc/RPC_return.mli)
- [src/rpc/dune](src/rpc/dune)

</details>



## Purpose and Scope

This page documents the Adjustable Type Definitions (ATD) schema system used in Semgrep to ensure type safety across the Python-OCaml boundary. ATD schemas define data structures that are serialized to JSON for inter-language communication, with code automatically generated for both Python and OCaml. For information about how these types are used in the RPC protocol, see [RPC Protocol](#3.1). For information about how these types are used in metrics collection, see [Metrics and Telemetry](#5.2).

## What is ATD?

ATD (Adjustable Type Definitions) is a type definition language and code generation tool that enables type-safe data exchange between different programming languages. In Semgrep, ATD serves as the "contract" between Python and OCaml components, ensuring that data structures match on both sides of the language boundary.

**Diagram: ATD Schema to Generated Code Flow**

```mermaid
graph TB
    Schema["ATD Schema Files<br/>*.atd"]
    
    subgraph "Code Generation"
        ATDGen["atdgen tool"]
    end
    
    subgraph "OCaml Generated Files"
        TypesML["*_t.ml<br/>Type definitions"]
        JsonML["*_j.ml<br/>JSON serialization"]
    end
    
    subgraph "Python Generated Files"
        TypesPy["*.py<br/>Type definitions<br/>JSON serialization"]
    end
    
    subgraph "Usage"
        OCamlCode["OCaml Code<br/>src/osemgrep/<br/>src/rpc/"]
        PythonCode["Python Code<br/>cli/src/semgrep/"]
    end
    
    Schema --> ATDGen
    ATDGen --> TypesML
    ATDGen --> JsonML
    ATDGen --> TypesPy
    
    TypesML --> OCamlCode
    JsonML --> OCamlCode
    TypesPy --> PythonCode
```

**Sources:** [cli/src/semgrep/rpc.py:115-119](), [src/rpc/RPC.ml:14](), [src/rpc/RPC.ml:221-227]()

## ATD Schema Files in Semgrep

Semgrep uses several ATD schema files located in the `cli/src/semgrep/semgrep_interfaces` directory:

| Schema File | Purpose |
|-------------|---------|
| `semgrep_output_v1.atd` | Main schema for CLI output, RPC calls, scan results, matches, errors |
| `semgrep_metrics.atd` | Metrics payload structure for telemetry |

These `.atd` files are the source of truth for data structures shared between Python and OCaml components.

**Sources:** [src/osemgrep/cli_ci/Ci_subcommand.ml:17](), [cli/src/semgrep/metrics.py:37-38]()

## Generated Code Structure

From each `.atd` schema file, the code generation process creates:

**For OCaml:**
- `*_t.ml` / `*_t.mli` - Type definitions
- `*_j.ml` / `*_j.mli` - JSON serialization/deserialization functions

**For Python:**
- `*.py` - Type definitions with JSON serialization using Python's dataclasses and type hints

**Diagram: Generated Module Structure**

```mermaid
graph LR
    subgraph "semgrep_output_v1.atd"
        ATD["Type Definitions"]
    end
    
    subgraph "OCaml Modules"
        Out_t["Semgrep_output_v1_t<br/>Type definitions"]
        Out_j["Semgrep_output_v1_j<br/>JSON functions"]
    end
    
    subgraph "Python Module"
        Out_py["semgrep_interfaces/<br/>semgrep_output_v1.py"]
    end
    
    ATD --> Out_t
    ATD --> Out_j
    ATD --> Out_py
    
    Out_t -.imported as.-> OutModule["module Out =<br/>Semgrep_output_v1_j"]
    Out_j -.imported as.-> OutModule
    
    Out_py -.imported as.-> OutImport["import ... as out"]
```

**Sources:** [src/rpc/RPC.ml:14](), [cli/src/semgrep/metrics.py:37](), [src/osemgrep/reporting/Cli_json_output.ml:15]()

## Key Type Definitions

The ATD schemas define numerous types used throughout Semgrep. Here are the major categories:

### RPC Communication Types

These types define the structure of RPC calls between Python and OCaml:

```
function_call (variant):
  - CallApplyFixes
  - CallSarifFormat
  - CallContributions
  - CallFormatter
  - CallValidate
  - CallResolveDependencies
  - CallUploadSymbolAnalysis
  - CallDumpRulePartitions
  - CallTransitiveReachabilityFilter
  - CallGetTargets
  - CallMatchSubprojects
  - CallRunSymbolAnalysis
  - CallUploadSubprojectSymbolAnalysis
  - CallShowSubprojects

function_return (variant):
  - RetApplyFixes
  - RetSarifFormat
  - RetContributions
  - RetFormatter
  - RetValidate
  - RetResolveDependencies
  - RetUploadSymbolAnalysis
  - RetDumpRulePartitions
  - RetTransitiveReachabilityFilter
  - RetGetTargets
  - RetMatchSubprojects
  - RetRunSymbolAnalysis
  - RetUploadSubprojectSymbolAnalysis
  - RetShowSubprojects
  - RetError

function_result (record):
  - function_return
  - profiling_results
```

**Sources:** [src/rpc/RPC.ml:24-40](), [cli/src/semgrep/rpc_call.py:29-238]()

### CLI Output Types

These types define the structure of Semgrep's output to users:

**Diagram: CLI Output Type Hierarchy**

```mermaid
graph TB
    CliOutput["cli_output"]
    
    CliOutput --> Version["version: string option"]
    CliOutput --> Results["results: cli_match list"]
    CliOutput --> Errors["errors: cli_error list"]
    CliOutput --> Paths["paths: scanned_and_skipped"]
    CliOutput --> SkippedRules["skipped_rules: skipped_rule list"]
    CliOutput --> Time["time: profile option"]
    CliOutput --> EngineRequested["engine_requested: engine_kind option"]
    
    Results --> CliMatch["cli_match"]
    CliMatch --> CheckId["check_id: rule_id"]
    CliMatch --> Path["path: fpath"]
    CliMatch --> StartPos["start: position"]
    CliMatch --> EndPos["end_: position"]
    CliMatch --> Extra["extra: cli_match_extra"]
    
    Extra --> Metavars["metavars: metavar_value list option"]
    Extra --> Message["message: string"]
    Extra --> Severity["severity: match_severity"]
    Extra --> Fingerprint["fingerprint: string"]
    Extra --> Lines["lines: string"]
    Extra --> DataflowTrace["dataflow_trace: taint_trace option"]
    
    Errors --> CliError["cli_error"]
    CliError --> ErrorType["type_: error_type"]
    CliError --> ErrorMessage["message: string option"]
    CliError --> ErrorPath["path: fpath option"]
```

**Sources:** [src/osemgrep/reporting/Cli_json_output.ml:436-528](), [src/osemgrep/reporting/Output.ml:95-96]()

### CI Scan Types

These types support the `semgrep ci` command's interaction with the Semgrep App backend:

```
scan_request (record):
  - project_metadata
  - scan_metadata
  - project_config

scan_response (record):
  - info: scan_info
  - config: deployment_config

ci_scan_results (record):
  - token: string option
  - findings: finding list
  - ignores: finding list
  - searched_paths: fpath list
  - renamed_paths: (fpath * fpath) list
  - skipped_paths: fpath list
  - rule_ids: rule_id list
  - contributions: contributions option
  - dependencies: dependency list option

ci_scan_complete (record):
  - exit_code: int
  - stats: scan_stats
  - dependencies: (string * dependency list) list option
```

**Sources:** [src/osemgrep/cli_ci/Ci_subcommand.ml:132-143](), [src/osemgrep/networking/Semgrep_App.ml:144-189]()

### Metrics Types

These types define the structure of telemetry data sent to metrics endpoints:

```
payload (record):
  - event_id: uuid
  - anonymous_user_id: string
  - started_at: datetime
  - sent_at: datetime
  - environment: environment
  - performance: performance
  - errors: errors
  - value: value
  - parse_rate: (string * parse_stat) list
  - extension: extension
  - mcp: mcp

environment (record):
  - version: string
  - os: string
  - configNamesHash: sha256
  - rulesHash: sha256 option
  - projectHash: sha256 option
  - ci: string option
  - isDiffScan: bool
  - isAuthenticated: bool

performance (record):
  - numRules: int option
  - numTargets: int option
  - totalBytesScanned: int option
  - fileStats: file_stats list option
  - ruleStats: rule_stats list option
  - profilingTimes: (string * float) list option
  - maxMemoryBytes: int option
```

**Sources:** [src/osemgrep/core/Metrics_.ml:159-242](), [cli/src/semgrep/metrics.py:118-154]()

## Usage Patterns

### OCaml Side

OCaml code imports the generated types and JSON functions:

```ocaml
module Out = Semgrep_output_v1_j

(* Type usage *)
let handle_call (call : Out.function_call) : 
    (Out.function_return, string) result = ...

(* Deserialization *)
let call = Out.function_call_of_string call_str

(* Serialization *)
let res_str = Out.string_of_function_result result
```

**Sources:** [src/rpc/RPC.ml:14](), [src/rpc/RPC.ml:221](), [src/rpc/RPC.ml:247]()

### Python Side

Python code imports the generated module with type hints:

```python
import semgrep.semgrep_interfaces.semgrep_output_v1 as out

# Type usage with type hints
def format(
    formatter: out.OutputFormat, 
    ctx: out.FormatContext, 
    output: out.CliOutput
) -> str:
    call = out.FunctionCall(out.CallFormatter((formatter, ctx, output)))
    ret: Optional[out.RetFormatter] = rpc_call(call, out.RetFormatter)
    return ret.value

# Deserialization
res = out.FunctionResult.from_json_string(packet)

# Serialization
call_str = call.to_json_string()
```

**Sources:** [cli/src/semgrep/rpc_call.py:29-37](), [cli/src/semgrep/rpc.py:115-119]()

## RPC Protocol Integration

**Diagram: ATD Types in RPC Flow**

```mermaid
sequenceDiagram
    participant Python as Python Code
    participant PyATD as out.FunctionCall
    participant JSON as JSON Packet
    participant MLATD as Out.function_call
    participant OCaml as OCaml Code
    
    Python->>PyATD: Construct call object
    PyATD->>JSON: to_json_string()
    JSON->>MLATD: function_call_of_string
    MLATD->>OCaml: Typed call value
    
    OCaml->>OCaml: Process call
    
    OCaml->>MLATD: Return result
    MLATD->>JSON: string_of_function_result
    JSON->>PyATD: from_json_string()
    PyATD->>Python: Typed return value
```

The RPC protocol uses ATD types at every step:

1. **Python constructs a call**: Creates an `out.FunctionCall` variant with typed parameters
2. **Serialization**: Converts to JSON string using generated code
3. **OCaml receives**: Deserializes to `Out.function_call` using generated code
4. **Type dispatch**: Pattern matches on the variant to call appropriate handler
5. **OCaml returns**: Constructs an `Out.function_return` variant
6. **Serialization**: Converts to JSON string
7. **Python receives**: Deserializes to typed return value

**Sources:** [cli/src/semgrep/rpc.py:162-220](), [src/rpc/RPC.ml:216-248]()

## Type Safety Guarantees

ATD provides several type safety guarantees:

### Compile-Time Checking

Both Python and OCaml compilers enforce type correctness:

- **OCaml**: Strong static typing ensures variant constructors match, record fields exist, and types are compatible
- **Python**: Type hints enable mypy and IDE checking (though not enforced at runtime)

### JSON Schema Validation

The generated code includes validation logic:

- Required fields must be present
- Variant tags must match defined constructors
- Nested structures are recursively validated
- Type mismatches raise exceptions during deserialization

**Example from RPC error handling:**

```ocaml
try Ok (Semgrep_output_v1_j.function_call_of_string call_str) with
| e ->
    let e = Exception.catch e in
    Error (spf "Error parsing RPC request:\n%s" (Exception.to_string e))
```

**Sources:** [src/rpc/RPC.ml:221-227]()

### Versioning

The schema files include version identifiers (e.g., `semgrep_output_v1`) to support:

- Schema evolution while maintaining backward compatibility
- Multiple schema versions coexisting during transitions
- Clear identification of incompatible changes

**Sources:** [src/osemgrep/reporting/Cli_json_output.ml:15](), [src/osemgrep/cli_ci/Ci_subcommand.ml:17]()

## Common Type Patterns

### Variant Types for Extensible Enums

ATD variants map to OCaml variants and Python string literals or classes:

```
error_type (variant):
  - Timeout
  - OutOfMemory
  - ParseError
  - ...

match_severity (variant):
  - Info | Low | Medium | High | Critical
  - Inventory | Experiment
```

**Sources:** [src/osemgrep/reporting/Cli_json_output.ml:122-155](), [src/osemgrep/reporting/Output.ml:86-88]()

### Record Types for Structured Data

ATD records define fixed-field structures:

```
position (record):
  - line: int
  - col: int
  - offset: int

location (record):
  - path: fpath
  - start: position
  - end_: position
```

**Sources:** [src/osemgrep/reporting/Cli_json_output.ml:43-54]()

### Optional Fields

Optional fields use `option` types:

```
cli_output (record):
  - version: string option
  - results: cli_match list
  - time: profile option
  - rules_by_engine: rules_by_engine option
```

**Sources:** [src/osemgrep/reporting/Cli_json_output.ml:438-454]()

### Lists and Maps

Collections are represented as lists with tuple elements for maps:

```
- metavars: metavar_value list option
- parse_rate: (string * parse_stat) list
- ruleStats: rule_stats list option
```

**Sources:** [src/osemgrep/core/Metrics_.ml:159-209]()

## Extending the Schema

When adding new functionality that crosses the Python-OCaml boundary:

1. **Update the ATD file**: Add new types or extend existing variants in the appropriate `.atd` file
2. **Regenerate code**: Run the code generation build step
3. **Update both sides**: Implement handlers in both Python and OCaml
4. **Type checking**: Compiler will catch any mismatches

**Example: Adding a new RPC call**

```
(* In semgrep_output_v1.atd *)

type function_call = [
  | CallMyNewFeature of my_params
  (* ... existing calls ... *)
]

type function_return = [
  | RetMyNewFeature of my_result
  (* ... existing returns ... *)
]
```

Then implement handling in both [src/rpc/RPC.ml:58-176]() and [cli/src/semgrep/rpc_call.py:1-239]().

**Sources:** [src/rpc/RPC.ml:24-40](), [src/rpc/RPC.ml:58-176](), [cli/src/semgrep/rpc_call.py:29-238]()

## Benefits and Tradeoffs

### Benefits

- **Type Safety**: Compiler-enforced correctness across language boundaries
- **Single Source of Truth**: Schema changes automatically propagate to both languages
- **Refactoring Support**: Type changes cause compilation errors in all affected code
- **Documentation**: Schema serves as documentation of data structures
- **Validation**: Built-in JSON validation at deserialization time

### Tradeoffs

- **Build Complexity**: Requires code generation as part of the build process
- **Learning Curve**: Developers must learn ATD syntax
- **JSON Overhead**: All data must be JSON-serializable (no raw binary data)
- **Schema Rigidity**: Changes require updating schema, regenerating, and updating code

**Sources:** [src/rpc/RPC.ml:1-269](), [cli/src/semgrep/rpc.py:1-239]()

---

# Page: RPC Handlers

# RPC Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/semgrep/autofix.py](cli/src/semgrep/autofix.py)
- [cli/src/semgrep/cli.py](cli/src/semgrep/cli.py)
- [cli/src/semgrep/mcp/models.py](cli/src/semgrep/mcp/models.py)
- [cli/src/semgrep/mcp/server.py](cli/src/semgrep/mcp/server.py)
- [cli/src/semgrep/mcp/utilities/tracing.py](cli/src/semgrep/mcp/utilities/tracing.py)
- [cli/src/semgrep/mcp/utilities/utils.py](cli/src/semgrep/mcp/utilities/utils.py)
- [cli/src/semgrep/metrics.py](cli/src/semgrep/metrics.py)
- [cli/src/semgrep/rpc.py](cli/src/semgrep/rpc.py)
- [cli/src/semgrep/rpc_call.py](cli/src/semgrep/rpc_call.py)
- [cli/src/semgrep/simple_profiling.py](cli/src/semgrep/simple_profiling.py)
- [cli/tests/default/e2e/snapshots/test_metrics/test_metrics_payload/pro_flag0/metrics-payload.json](cli/tests/default/e2e/snapshots/test_metrics/test_metrics_payload/pro_flag0/metrics-payload.json)
- [cli/tests/default/e2e/test_metrics.py](cli/tests/default/e2e/test_metrics.py)
- [libs/profiling/Profiling.ml](libs/profiling/Profiling.ml)
- [src/lsp_legacy/Legacy_unit_ls.ml](src/lsp_legacy/Legacy_unit_ls.ml)
- [src/osemgrep/cli_ci/Ci_subcommand.ml](src/osemgrep/cli_ci/Ci_subcommand.ml)
- [src/osemgrep/cli_ci/Test_ci_subcommand.ml](src/osemgrep/cli_ci/Test_ci_subcommand.ml)
- [src/osemgrep/core/Metrics_.ml](src/osemgrep/core/Metrics_.ml)
- [src/osemgrep/core/Metrics_.mli](src/osemgrep/core/Metrics_.mli)
- [src/osemgrep/networking/Semgrep_App.ml](src/osemgrep/networking/Semgrep_App.ml)
- [src/osemgrep/networking/Semgrep_App.mli](src/osemgrep/networking/Semgrep_App.mli)
- [src/osemgrep/networking/Semgrep_Metrics.ml](src/osemgrep/networking/Semgrep_Metrics.ml)
- [src/osemgrep/networking/Semgrep_Metrics.mli](src/osemgrep/networking/Semgrep_Metrics.mli)
- [src/osemgrep/networking/Unit_app.ml](src/osemgrep/networking/Unit_app.ml)
- [src/osemgrep/networking/Unit_app.mli](src/osemgrep/networking/Unit_app.mli)
- [src/osemgrep/reporting/Cli_json_output.ml](src/osemgrep/reporting/Cli_json_output.ml)
- [src/osemgrep/reporting/Cli_json_output.mli](src/osemgrep/reporting/Cli_json_output.mli)
- [src/osemgrep/reporting/Output.ml](src/osemgrep/reporting/Output.ml)
- [src/osemgrep/reporting/Output.mli](src/osemgrep/reporting/Output.mli)
- [src/osemgrep/reporting/Sarif_output.ml](src/osemgrep/reporting/Sarif_output.ml)
- [src/osemgrep/reporting/Sarif_output.mli](src/osemgrep/reporting/Sarif_output.mli)
- [src/rpc/README.txt](src/rpc/README.txt)
- [src/rpc/RPC.ml](src/rpc/RPC.ml)
- [src/rpc/RPC.mli](src/rpc/RPC.mli)
- [src/rpc/RPC_return.ml](src/rpc/RPC_return.ml)
- [src/rpc/RPC_return.mli](src/rpc/RPC_return.mli)
- [src/rpc/dune](src/rpc/dune)

</details>



## Purpose and Scope

This page documents the OCaml-side RPC handlers that respond to function calls from Python. These handlers implement functionality that has been migrated from pysemgrep to osemgrep, allowing Python to invoke OCaml code via the RPC protocol. For information about the RPC protocol itself (packet format, session management), see [RPC Protocol](#3.1). For information about type definitions shared across the boundary, see [ATD Type Definitions](#3.2).

## Handler Dispatch Architecture

The RPC handler system is organized around a central dispatcher that routes incoming function calls to their corresponding implementations.

### Dispatch Flow

```mermaid
graph TD
    PythonCall["Python: rpc_call()"] --> WritePacket["Write FunctionCall packet<br/>to stdin"]
    WritePacket --> ReadHeader["OCaml: read_header()<br/>RPC.ml:191-202"]
    ReadHeader --> ReadPacket["read_packet()<br/>RPC.ml:204-206"]
    ReadPacket --> ParseCall["Parse FunctionCall<br/>from JSON"]
    ParseCall --> Dispatcher["handle_call()<br/>RPC.ml:58-176"]
    
    Dispatcher --> |"CallApplyFixes"| Autofix["RPC_return.autofix"]
    Dispatcher --> |"CallSarifFormat"| Sarif["RPC_return.sarif_format"]
    Dispatcher --> |"CallContributions"| Contrib["RPC_return.contributions"]
    Dispatcher --> |"CallFormatter"| Format["RPC_return.format"]
    Dispatcher --> |"CallValidate"| Validate["RPC_return.validate"]
    Dispatcher --> |"CallResolveDependencies"| ResolveDeps["Pro Hook"]
    Dispatcher --> |"Other Pro Calls"| ProHooks["Various Pro Hooks"]
    
    Autofix --> Result["FunctionResult"]
    Sarif --> Result
    Contrib --> Result
    Format --> Result
    Validate --> Result
    ResolveDeps --> Result
    ProHooks --> Result
    
    Result --> WriteResult["write_packet()<br/>RPC.ml:208-214"]
    WriteResult --> PythonRead["Python reads result<br/>from stdout"]
```

**Sources:** [src/rpc/RPC.ml:58-176](), [src/rpc/RPC.ml:191-214](), [cli/src/semgrep/rpc.py:162-228]()

### Dispatcher Implementation

The dispatcher in `handle_call` uses pattern matching to route calls to handlers. Each handler returns either an `Ok` with a `FunctionReturn` variant or an `Error` string:

| Pattern | Handler | Return Type |
|---------|---------|-------------|
| `CallApplyFixes` | `RPC_return.autofix` | `RetApplyFixes` |
| `CallSarifFormat` | `RPC_return.sarif_format` | `RetSarifFormat` |
| `CallContributions` | `RPC_return.contributions` | `RetContributions` |
| `CallFormatter` | `RPC_return.format` | `RetFormatter` |
| `CallValidate` | `RPC_return.validate` | `RetValidate` |
| `CallResolveDependencies` | Pro hook | `RetResolveDependencies` |
| `CallUploadSymbolAnalysis` | `Semgrep_App.upload_symbol_analysis` | `RetUploadSymbolAnalysis` |
| `CallDumpRulePartitions` | Pro hook | `RetDumpRulePartitions` |
| `CallTransitiveReachabilityFilter` | Pro hook | `RetTransitiveReachabilityFilter` |
| `CallGetTargets` | `Core_scan.get_targets_for_pysemgrep` | `RetGetTargets` |
| `CallMatchSubprojects` | Pro hook | `RetMatchSubprojects` |
| `CallRunSymbolAnalysis` | Pro hook | `RetRunSymbolAnalysis` |
| `CallUploadSubprojectSymbolAnalysis` | `Semgrep_App.upload_subproject_symbol_analysis` | `RetUploadSubprojectSymbolAnalysis` |
| `CallShowSubprojects` | Pro plugin | `RetShowSubprojects` |

**Sources:** [src/rpc/RPC.ml:58-176](), [src/rpc/RPC.ml:24-40]()

## Available RPC Handlers

### Core Handlers

These handlers are available in both OSS and Pro versions of Semgrep.

#### autofix

**Purpose:** Applies text edits to source files to implement automatic fixes.

**Parameters:** 
- `dryrun`: `bool` - If true, computes fixed lines without modifying files
- `edits`: `Edit list` - List of text edits to apply

**Returns:** 
- `modified_file_count`: `int` - Number of files modified (0 if dryrun)
- `fixed_lines`: `(int * string list) list` - Index and fixed lines for each edit (empty if not dryrun)

**Implementation:** [src/rpc/RPC_return.ml:19-52]()

The handler converts ATD `Edit` types to internal `Textedit.t` types and either:
1. In dryrun mode: Computes what the fixed lines would look like using `Fixed_lines.make_fixed_lines`
2. In apply mode: Actually writes the edits to disk using `Textedit.apply_edits`

**Python Usage:** [cli/src/semgrep/autofix.py:49-96](), [cli/src/semgrep/rpc_call.py:40-48]()

```mermaid
graph LR
    PythonMatches["Python: apply_fixes()"] --> BuildEdits["Build list of Edits<br/>from RuleMatch objects"]
    BuildEdits --> RPCCall["rpc_call(CallApplyFixes)"]
    RPCCall --> OCaml["OCaml: RPC_return.autofix"]
    
    OCaml --> |"dryrun=true"| ComputeLines["Compute fixed_lines<br/>Fixed_lines.make_fixed_lines"]
    OCaml --> |"dryrun=false"| ApplyEdits["Apply edits to disk<br/>Textedit.apply_edits"]
    
    ComputeLines --> Return["Return fixed_lines"]
    ApplyEdits --> Return2["Return modified_file_count"]
    
    Return --> MutateMatches["Mutate RuleMatch objects<br/>with fixed_lines"]
    Return2 --> LogResult["Log modification count"]
```

**Sources:** [src/rpc/RPC_return.ml:19-52](), [cli/src/semgrep/autofix.py:26-96]()

#### format

**Purpose:** Formats CLI output into various text formats (Vim, Emacs, etc.).

**Parameters:**
- `output_format`: `OutputFormat` - Format type (Vim, Emacs, Junit_xml, Gitlab_sast, Gitlab_secrets)
- `ctx`: `FormatContext` - Runtime context (e.g., is_logged_in)
- `cli_output`: `CliOutput` - The output to format

**Returns:** String formatted according to the specified format

**Implementation:** [src/rpc/RPC_return.ml:54-57]()

This is a thin wrapper around `Output.format` which dispatches to format-specific implementations.

**Python Usage:** [cli/src/semgrep/rpc_call.py:29-37]()

**Sources:** [src/rpc/RPC_return.ml:54-57](), [src/osemgrep/reporting/Output.ml:95-177]()

#### sarif_format

**Purpose:** Generates SARIF (Static Analysis Results Interchange Format) output for GitHub integration and other SARIF-compliant tools.

**Parameters:**
- `rules`: `Fpath` - Path to temporary file containing rules
- `ctx`: `FormatContext` - Runtime context
- `is_pro`: `bool` - Whether Pro engine was used
- `show_dataflow_traces`: `bool` - Include dataflow traces
- `cli_output`: `CliOutput` - The output to convert

**Returns:** SARIF JSON string

**Implementation:** [src/rpc/RPC_return.ml:59-81]()

The handler:
1. Parses rules from the provided file path
2. Converts rules to `hrules` (hash table of rules by ID)
3. Calls `Sarif_output.sarif_output` to generate SARIF JSON
4. Serializes to string

**Python Usage:** [cli/src/semgrep/rpc_call.py:51-61]()

**Sources:** [src/rpc/RPC_return.ml:59-81](), [src/osemgrep/reporting/Sarif_output.ml:1-600]()

#### contributions

**Purpose:** Retrieves git contribution data (authors and commit information) for the last 30 days.

**Parameters:** None

**Returns:** `Contributions` - List of contributor information

**Implementation:** [src/rpc/RPC_return.ml:83-84]()

Delegates to `Parse_contribution.get_contributions` which executes `git log` commands to extract contributor data.

**Python Usage:** [cli/src/semgrep/rpc_call.py:64-71]()

**Sources:** [src/rpc/RPC_return.ml:83-84]()

#### validate

**Purpose:** Validates a Semgrep rule file for syntax and semantic correctness.

**Parameters:** 
- `path`: `Fpath` - Path to rule file to validate

**Returns:** `CoreError option` - Error if validation fails, None if valid

**Implementation:** [src/rpc/RPC_return.ml:86-111]()

The handler:
1. Calls `Parse_rule.parse` to parse the rule file
2. If parsing succeeds, returns None (valid)
3. If parsing fails, converts the error to a `CoreError` for display

**Python Usage:** [cli/src/semgrep/rpc_call.py:74-85]()

**Sources:** [src/rpc/RPC_return.ml:86-111]()

#### get_targets

**Purpose:** Discovers target files for scanning based on scanning roots and filters.

**Parameters:**
- `scanning_roots`: `ScanningRoots` - Directories to scan, ignore patterns, etc.

**Returns:** `TargetDiscoveryResult` - Lists of target paths, errors, and skipped targets

**Implementation:** [src/rpc/RPC.ml:139-140]()

Directly calls `Core_scan.get_targets_for_pysemgrep` which handles file discovery, gitignore processing, and filtering.

**Python Usage:** [cli/src/semgrep/rpc_call.py:152-174]()

**Sources:** [src/rpc/RPC.ml:139-140]()

### Pro Handlers (Hook-Based)

These handlers are only available when the Pro engine is loaded. They use a hook mechanism to allow Pro functionality to be plugged in at runtime.

```mermaid
graph TD
    Call["RPC Call Arrives"] --> CheckHook{"Hook Set?"}
    CheckHook --> |"Yes"| ExecuteHook["Execute Pro Handler"]
    CheckHook --> |"No"| ReturnError["Return Error:<br/>'proprietary feature'"]
    
    ExecuteHook --> CheckResult{"Result?"}
    CheckResult --> |"Ok"| Success["Return FunctionReturn"]
    CheckResult --> |"Error"| Failure["Return RetError"]
    
    ReturnError --> Failure
```

**Sources:** [src/rpc/RPC.ml:84-149](), [src/rpc/RPC_return.ml:113-131]()

#### resolve_dependencies

**Purpose:** Resolves software dependencies (lockfiles, package managers) for supply chain analysis.

**Hook:** `RPC_return.hook_resolve_dependencies`

**Parameters:**
- `dependency_sources`: List of dependency source files
- `download_dependency_source_code`: `bool`
- `allow_local_builds`: `bool`

**Returns:** List of `(DependencySource, ResolutionResult)` pairs

**Python Usage:** [cli/src/semgrep/rpc_call.py:88-107]()

**Sources:** [src/rpc/RPC.ml:84-99](), [src/rpc/RPC_return.ml:31-37]()

#### dump_rule_partitions

**Purpose:** Partitions rules for distributed scanning.

**Hook:** `RPC_return.hook_dump_rule_partitions`

**Parameters:** `DumpRulePartitionsParams`

**Returns:** `bool` - Success status

**Python Usage:** [cli/src/semgrep/rpc_call.py:142-149]()

**Sources:** [src/rpc/RPC.ml:112-120]()

#### transitive_reachability_filter

**Purpose:** Filters findings based on transitive reachability analysis.

**Hook:** `RPC_return.hook_transitive_reachability_analyzer`

**Parameters:** `TransitiveReachabilityFilterParams` including findings to filter

**Returns:** Filtered list of `TransitiveFinding`

**Python Usage:** [cli/src/semgrep/rpc_call.py:128-139]()

**Sources:** [src/rpc/RPC.ml:121-138]()

#### match_subprojects

**Purpose:** Matches dependency files to subproject configurations for supply chain scanning.

**Hook:** `RPC_return.hook_match_subprojects`

**Parameters:** List of dependency source file paths

**Returns:** List of `Subproject` objects

**Python Usage:** [cli/src/semgrep/rpc_call.py:177-184]()

**Sources:** [src/rpc/RPC.ml:141-149]()

#### run_symbol_analysis

**Purpose:** Runs symbol analysis on code to understand imports, exports, and dependencies.

**Hook:** `RPC_return.hook_run_symbol_analysis`

**Parameters:** `SymbolAnalysisParams`

**Returns:** `SymbolAnalysis` result or error

**Python Usage:** [cli/src/semgrep/rpc_call.py:187-196]()

**Sources:** [src/rpc/RPC.ml:150-160]()

### Backend Communication Handlers

These handlers facilitate communication with the Semgrep App backend.

#### upload_symbol_analysis

**Purpose:** Uploads symbol analysis results to Semgrep App for interfile analysis.

**Parameters:**
- `token`: Authentication token
- `scan_id`: Scan identifier
- `symbol_analysis`: Symbol analysis data

**Returns:** Success message or error

**Implementation:** [src/rpc/RPC.ml:100-111]()

Calls `Semgrep_App.upload_symbol_analysis` to POST data to the backend.

**Python Usage:** [cli/src/semgrep/rpc_call.py:110-125]()

**Sources:** [src/rpc/RPC.ml:100-111](), [src/osemgrep/networking/Semgrep_App.ml:91-92]()

#### upload_subproject_symbol_analysis

**Purpose:** Uploads subproject-specific symbol analysis for supply chain scanning.

**Parameters:**
- `token`: Authentication token
- `scan_id`: Scan identifier
- `manifest`: Optional manifest file path
- `lockfile`: Optional lockfile path
- `symbol_analysis`: Symbol analysis data

**Returns:** Success message or error

**Implementation:** [src/rpc/RPC.ml:161-170]()

**Python Usage:** [cli/src/semgrep/rpc_call.py:199-223]()

**Sources:** [src/rpc/RPC.ml:161-170](), [src/osemgrep/networking/Semgrep_App.ml:94-95]()

### Display Handlers

#### show_subprojects

**Purpose:** Formats subproject information for display in `semgrep show subprojects`.

**Parameters:** List of `Subproject` objects

**Returns:** Formatted string for display

**Implementation:** [src/rpc/RPC.ml:171-175]()

Uses the Pro plugin system to get formatting functions.

**Python Usage:** [cli/src/semgrep/rpc_call.py:226-238]()

**Sources:** [src/rpc/RPC.ml:171-175]()

## Hook Registration Mechanism

Pro features are implemented via hooks that are registered when the Pro engine loads. This allows the OSS codebase to define the hook points without depending on Pro code.

```mermaid
graph LR
    OSSCode["OSS Code<br/>RPC_return.ml"] --> DefineHook["Define Hook:<br/>let hook_xxx = ref None"]
    
    ProLoad["Pro Engine Loads"] --> RegisterHook["Register Handler:<br/>hook_xxx := Some handler_fn"]
    
    RPCCall["RPC Call Arrives"] --> CheckHook["Check if hook set:<br/>match !hook_xxx"]
    
    CheckHook --> |"Some fn"| CallHandler["Call Pro Handler"]
    CheckHook --> |"None"| RetError["Return Error:<br/>'proprietary feature'"]
    
    CallHandler --> Result["Return Result"]
```

**Hook Definitions:**

| Hook Name | Purpose | Definition |
|-----------|---------|------------|
| `hook_resolve_dependencies` | Dependency resolution | [RPC_return.ml:31-37]() |
| `hook_transitive_reachability_analyzer` | Reachability filtering | [RPC_return.ml:40-45]() |
| `hook_dump_rule_partitions` | Rule partitioning | [RPC_return.ml:47-48]() |
| `hook_match_subprojects` | Subproject matching | [RPC_return.ml:50]() |
| `hook_run_symbol_analysis` | Symbol analysis | [RPC_return.ml:52-56]() |

**Sources:** [src/rpc/RPC_return.mli:31-57](), [src/rpc/RPC.ml:84-160]()

## Error Handling

The RPC system has multiple layers of error handling to ensure robust communication.

### Error Response Types

```mermaid
graph TD
    Handler["Handler Execution"] --> TryCatch["try...with Exception"]
    
    TryCatch --> |"Success"| HandlerResult{"Handler Result"}
    TryCatch --> |"Exception"| CatchAll["Catch All Exceptions<br/>RPC.ml:232-234"]
    
    HandlerResult --> |"Ok result"| FunctionReturn["FunctionReturn variant"]
    HandlerResult --> |"Error msg"| ErrorReturn["RetError with message"]
    
    CatchAll --> ErrorReturn2["RetError with<br/>exception message"]
    
    FunctionReturn --> Serialize["Serialize FunctionResult"]
    ErrorReturn --> Serialize
    ErrorReturn2 --> Serialize
    
    Serialize --> WritePacket["write_packet()"]
```

**Sources:** [src/rpc/RPC.ml:217-248]()

### Python-Side Error Handling

When Python receives an RPC response, it checks for errors at multiple points:

1. **Deserialization Error:** If JSON parsing fails, returns `None` [rpc.py:115-127]()
2. **RetError Response:** If OCaml returns `RetError`, logs and returns `None` [rpc.py:208-211]()
3. **Wrong Return Type:** If response type doesn't match expected, logs and returns `None` [rpc.py:213-219]()
4. **Subprocess Issues:** If subprocess doesn't exit cleanly, logs warning [rpc.py:221-227]()

Each RPC call wrapper in `rpc_call.py` handles `None` returns appropriately, either:
- Returning a default value (e.g., empty list for `contributions`)
- Logging an error and continuing (e.g., for `upload_symbol_analysis`)
- Creating a synthetic error object (e.g., for `validate`)

**Sources:** [cli/src/semgrep/rpc.py:162-228](), [cli/src/semgrep/rpc_call.py:29-238]()

## Performance Profiling

All RPC handler invocations are automatically profiled using the `Profiling.measure` wrapper. Profiling results are included in the `FunctionResult` response:

```ocaml
let result : Out.function_result = {
  function_return = func_return;
  profiling_results = Core_json_output.export_simple_profiling_results ();
} in
```

Python imports these profiling results and merges them with its own profiling data using `import_simple_profiling`.

**Sources:** [src/rpc/RPC.ml:60](), [src/rpc/RPC.ml:241-246](), [cli/src/semgrep/rpc.py:117-118](), [cli/src/semgrep/simple_profiling.py:1-120]()

---

# Page: CLI and Commands

# CLI and Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [changelog.d/uv.changed](changelog.d/uv.changed)
- [cli/Makefile](cli/Makefile)
- [cli/pyproject.toml](cli/pyproject.toml)
- [cli/setup.py](cli/setup.py)
- [cli/src/semgrep/__init__.py](cli/src/semgrep/__init__.py)
- [cli/src/semgrep/app/auth.py](cli/src/semgrep/app/auth.py)
- [cli/src/semgrep/app/scans.py](cli/src/semgrep/app/scans.py)
- [cli/src/semgrep/app/session.py](cli/src/semgrep/app/session.py)
- [cli/src/semgrep/commands/ci.py](cli/src/semgrep/commands/ci.py)
- [cli/src/semgrep/commands/scan.py](cli/src/semgrep/commands/scan.py)
- [cli/src/semgrep/config_resolver.py](cli/src/semgrep/config_resolver.py)
- [cli/src/semgrep/constants.py](cli/src/semgrep/constants.py)
- [cli/src/semgrep/core_runner.py](cli/src/semgrep/core_runner.py)
- [cli/src/semgrep/rule_lang.py](cli/src/semgrep/rule_lang.py)
- [cli/src/semgrep/run_scan.py](cli/src/semgrep/run_scan.py)
- [cli/src/semgrep/state.py](cli/src/semgrep/state.py)
- [cli/src/semgrep/util.py](cli/src/semgrep/util.py)
- [cli/tests/check-markers](cli/tests/check-markers)
- [cli/tests/default/unit/test_util.py](cli/tests/default/unit/test_util.py)
- [cli/tests/default/unit/test_yaml_parsing.py](cli/tests/default/unit/test_yaml_parsing.py)
- [cli/uv.lock](cli/uv.lock)
- [dune-project](dune-project)
- [release_changes.md](release_changes.md)
- [semgrep.opam](semgrep.opam)
- [semgrep.opam.template](semgrep.opam.template)
- [setup.py](setup.py)
- [src/core/Version.ml](src/core/Version.ml)
- [src/osemgrep/cli_ci/Ci_CLI.ml](src/osemgrep/cli_ci/Ci_CLI.ml)
- [src/osemgrep/cli_scan/Scan_CLI.ml](src/osemgrep/cli_scan/Scan_CLI.ml)
- [src/osemgrep/cli_scan/Scan_CLI.mli](src/osemgrep/cli_scan/Scan_CLI.mli)
- [src/osemgrep/core/CLI_common.ml](src/osemgrep/core/CLI_common.ml)
- [src/osemgrep/core/CLI_common.mli](src/osemgrep/core/CLI_common.mli)

</details>



This page provides an overview of Semgrep's command-line interface (CLI) architecture, the available commands, their implementation, and execution flow. It covers the structure of the CLI, how commands are dispatched, and the capability-based security model that underpins Semgrep's command execution.

For information about specific commands like `scan`, `ci`, or `test`, see their dedicated wiki pages ([Scan Command](#3.1), [CI Command](#3.2), [Test Command](#3.3)).

## CLI Architecture Overview

Semgrep has a dual-frontend design with both Python and OCaml implementations. The system is undergoing a gradual migration from the Python implementation (`pysemgrep`) to OCaml (`osemgrep`) for better performance and type safety.

```mermaid
flowchart TD
    User(["User"]) -- "semgrep [command]" --> EntryPoint["CLI Entry Point\nentrypoint.py"]
    EntryPoint --> Experimental{"--experimental\nflag?"}
    Experimental -- "Yes" --> OCamlFrontend["OCaml Frontend\n(osemgrep)"]
    Experimental -- "No" --> Legacy{"--legacy\nflag?"}
    Legacy -- "Yes" --> PythonFrontend["Python Frontend\n(pysemgrep)"]
    Legacy -- "No" --> OCamlFrontend
    
    OCamlFrontend --> CommandSupported{"Command\nSupported?"}
    CommandSupported -- "Yes" --> ExecuteCommand["Execute Command\nin OCaml"]
    CommandSupported -- "No" --> Fallback["Fallback to pysemgrep"]
    
    ExecuteCommand --> Results["Results Processing"]
    Fallback --> Results
    PythonFrontend --> Results
    
    Results --> OutputFormatters["Output Formatters"]
    OutputFormatters --> TextOutput["Text Output"]
    OutputFormatters --> JSONOutput["JSON Output"]
    OutputFormatters --> SARIFOutput["SARIF Output"]
```

Sources: [cli/src/semgrep/console_scripts/entrypoint.py:146-158](), [src/osemgrep/cli/CLI.ml:116-221]()

## Command Structure and Dispatch

Semgrep follows a subcommand-based CLI structure. When a command is entered, the CLI determines which subcommand to execute and dispatches to the appropriate handler.

```mermaid
flowchart TD
    CLI["CLI.main"] --> ParseArgs["Parse Arguments"]
    ParseArgs --> SubcommandCheck{"Known\nSubcommand?"}
    SubcommandCheck -- "Yes" --> Dispatch["Dispatch to Subcommand"]
    SubcommandCheck -- "No" --> DefaultCommand["Use Default Command\n(scan)"]
    DefaultCommand --> Dispatch
    
    Dispatch --> ScanCmd["scan_subcommand.main"]
    Dispatch --> CICmd["ci_subcommand.main"]
    Dispatch --> LoginCmd["login_subcommand.main"]
    Dispatch --> LogoutCmd["logout_subcommand.main"]
    Dispatch --> LSPCmd["lsp_subcommand.main"]
    Dispatch --> TestCmd["test_subcommand.main"]
    Dispatch --> ShowCmd["show_subcommand.main"]
    Dispatch --> ValidateCmd["validate_subcommand.main"]
    Dispatch --> InstallProCmd["install_semgrep_pro_subcommand.main"]
    Dispatch --> InstallCICmd["install_ci_subcommand.main"]
    Dispatch --> PublishCmd["publish (Pro only)"]
    
    Dispatch --> Experimental{"Experimental\n& Unsupported?"}
    Experimental -- "Yes" --> Error["Abort with error"]
    Experimental -- "No" --> FallbackToPython["Fallback to pysemgrep"]
```

Sources: [src/osemgrep/cli/CLI.ml:122-136](), [src/osemgrep/cli/CLI.ml:138-221]()

### Available Commands

Semgrep includes the following commands:

| Command | Description | Implementation |
|---------|-------------|----------------|
| `scan` | Main scanning functionality for finding patterns in code | OCaml with Python fallback |
| `ci` | CI-specific functionality, with reporting to Semgrep App | OCaml with Python fallback |
| `login` | Authenticate with Semgrep App | OCaml (requires `--experimental`) |
| `logout` | End authentication session | OCaml |
| `lsp` | Language Server Protocol functionality | OCaml |
| `test` | Validate rules against test cases | OCaml |
| `show` | Display information about rules and patterns | OCaml |
| `validate` | Validate rule configurations | OCaml |
| `install-semgrep-pro` | Install Semgrep Pro capabilities | OCaml |
| `install-ci` | Install CI integration | OCaml |
| `publish` | Publish findings (Pro only) | Hook-based (Pro feature) |

Sources: [src/osemgrep/cli/CLI.ml:122-136](), [src/osemgrep/cli/CLI.ml:190-212]()

## Command Execution Flow

When you run Semgrep from the command line, the following sequence occurs:

1. The entry point script (`entrypoint.py`) determines whether to use OCaml or Python implementation
2. The main implementation (`CLI.ml` for OCaml) parses arguments and determines the subcommand
3. The appropriate subcommand handler is called with the necessary capabilities
4. The command executes and generates results
5. Results are formatted according to the specified output format
6. An exit code is returned based on the execution outcome

```mermaid
sequenceDiagram
    participant User
    participant Entry as "entrypoint.py"
    participant CLI as "CLI.ml"
    participant Dispatch as "dispatch_subcommand"
    participant Command as "Specific Command"
    participant Engine as "Semgrep Core Engine"
    participant Output as "Output Formatter"
    
    User->>Entry: semgrep command
    Entry->>CLI: main(argv)
    CLI->>CLI: setup logging/metrics
    CLI->>Dispatch: dispatch_subcommand
    Dispatch->>Dispatch: identify subcommand
    Dispatch->>Command: command.main(caps, argv)
    Command->>Engine: execute core functionality
    Engine->>Command: return results
    Command->>Output: format results
    Output->>User: display output
    Command->>CLI: return exit_code
    CLI->>Entry: return exit_code
    Entry->>User: exit with code
```

Sources: [src/osemgrep/cli/CLI.ml:269-338](), [cli/src/semgrep/console_scripts/entrypoint.py:146-257]()

## Capability-Based Security

Semgrep uses a capability-based security model to control what operations commands can perform. This model ensures that commands only have access to the resources they explicitly need.

```mermaid
flowchart TD
    subgraph "CLI Capabilities"
        Caps["capabilities type\n(CLI.caps)"] --- Stdout["Cap.stdout\nStandard output access"]
        Caps --- Network["Cap.network\nNetwork access"]
        Caps --- Exec["Cap.exec\nCommand execution"]
        Caps --- Random["Cap.random\nRandom number generation"]
        Caps --- Signal["Cap.signal\nSignal handling"]
        Caps --- Tmp["Cap.tmp\nTemporary file creation"]
        Caps --- Readdir["Cap.readdir\nDirectory reading"]
        Caps --- Chdir["Cap.chdir\nDirectory changing"]
        Caps --- Fork["Cap.fork\nProcess forking"]
        Caps --- TimeLimit["Cap.time_limit\nTime limit setting"]
        Caps --- MemoryLimit["Cap.memory_limit\nMemory limit setting"]
    end
    
    CLI["CLI.main"] -- "passes capabilities" --> Commands["Command Handlers"]
    
    Commands --> Safe["Safe Command Execution\nvia capability objects"]
    
    Safe --> CapExec["CapExec\n(safe command execution)"]
    Safe --> CapTmp["CapTmp\n(safe temporary files)"]
    Safe --> Other["Other capability modules"]
```

Sources: [src/osemgrep/cli/CLI.ml:39-50](), [src/osemgrep/cli/CLI.mli:4-15](), [libs/commons/CapExec.ml:10-17]()

Each command receives a capability object that limits what it can do. For example, the `login` command only receives the capabilities it needs (`Cap.stdout` and `Cap.network`), preventing it from executing arbitrary code or accessing the file system.

## Exit Codes and Error Handling

Semgrep uses a standardized set of exit codes to indicate the outcome of command execution:

| Exit Code | Description | Constant |
|-----------|-------------|----------|
| 0 | Success - no issues found | `Exit_code.ok` |
| 1 | Findings detected | `Exit_code.findings` |
| 2 | Fatal error | `Exit_code.fatal` |
| 3 | Invalid target code | `Exit_code.invalid_code` |
| 4 | Invalid pattern | `Exit_code.invalid_pattern` |
| 5 | Unparseable YAML | `Exit_code.unparseable_yaml` |
| 7 | Missing configuration | `Exit_code.missing_config` |
| 8 | Invalid language | `Exit_code.invalid_language` |
| 13 | Invalid API key | `Exit_code.invalid_api_key` |
| 14 | Scan failure | `Exit_code.scan_fail` |
| 99 | Not implemented in osemgrep | `Exit_code.not_implemented_in_osemgrep` |

Sources: [src/osemgrep/core/Exit_code.ml:27-47](), [src/osemgrep/core/Exit_code.ml:59-76]()

Error handling is implemented in the `safe_run` function, which catches exceptions and converts them to appropriate exit codes:

```mermaid
flowchart TD
    SafeRun["safe_run function"] --> DebugCheck{"Debug Mode?"}
    DebugCheck -- "Yes" --> RunDirect["Run directly\n(no error handling)"]
    DebugCheck -- "No" --> TryCatch["Try-catch block"]
    
    TryCatch --> ExecCommand["Execute command"]
    ExecCommand --> Success["Return result"]
    
    ExecCommand -- "Exception" --> ExceptionHandler["Exception handler"]
    ExceptionHandler --> SemgrepError{"Semgrep_error?"}
    SemgrepError -- "Yes" --> GetCode["Get exit code\nfrom error"]
    SemgrepError -- "No" --> ExitCode{"Exit_code?"}
    ExitCode -- "Yes" --> ReturnCode["Return provided code"]
    ExitCode -- "No" --> OtherError{"Other error?"}
    OtherError -- "Yes" --> LogError["Log error and\nstacktrace"]
    LogError --> ReturnFatal["Return fatal error"]
    
    GetCode --> ReturnResult["Return exit code"]
    ReturnCode --> ReturnResult
    ReturnFatal --> ReturnResult
```

Sources: [src/osemgrep/cli/CLI.ml:231-253]()

## Python to OCaml Transition

Semgrep is transitioning from a Python-based implementation (`pysemgrep`) to an OCaml-based implementation (`osemgrep`). During this transition, commands that haven't been fully ported to OCaml fall back to the Python implementation.

```mermaid
flowchart TD
    Command["Command Execution"] --> Experimental{"--experimental\nFlag?"}
    Experimental -- "Yes" --> OCamlSupported{"Command fully\nsupported in OCaml?"}
    Experimental -- "No" --> UsePython["Use pysemgrep\n(Python implementation)"]
    
    OCamlSupported -- "Yes" --> UseOCaml["Use osemgrep\n(OCaml implementation)"]
    OCamlSupported -- "No" --> Fallback["Fallback to pysemgrep\nvia Pysemgrep.fallback"]
    
    UseOCaml --> Result["Command Result"]
    UsePython --> Result
    Fallback --> UsePython
```

Sources: [src/osemgrep/cli/CLI.ml:188-221](), [src/osemgrep/core/Pysemgrep.ml:31-57](), [cli/src/semgrep/console_scripts/entrypoint.py:245-257]()

The transition mechanism uses several components:

1. The `entrypoint.py` script decides whether to use `pysemgrep` or `osemgrep`
2. The `Pysemgrep.Fallback` exception is used to trigger fallback to Python
3. The `pysemgrep` function in `Pysemgrep.ml` handles the actual fallback execution

## Extensibility with Hooks

Semgrep uses hooks to allow extensions and overrides of behavior, particularly for Pro features:

```mermaid
flowchart LR
    subgraph "Hook System"
        Create["Hook.create\nCreate hook with default"] --> Get["Hook.get\nRetrieve current value"]
        Create --> Set["Hook.with_hook_set\nTemporarily change hook"]
    end
    
    CLI["CLI Module"] -- "Defines hooks" --> PublishHook["hook_semgrep_publish"]
    CLI -- "Defines hooks" --> ShowHook["hook_semgrep_show"]
    
    PublishHook -- "Default implementation" --> DefaultPublish["Failure message\n(Pro feature)"]
    ShowHook -- "Default implementation" --> Show["Show_subcommand.main"]
    
    ProCode["Pro Code\n(not in OSS repo)"] -- "Can override" --> PublishHook
```

Sources: [src/osemgrep/cli/CLI.ml:60-66](), [libs/commons/Hook.ml:36-48]()

## Command Execution Security

Semgrep takes security seriously, using a capability-based approach to limit what commands can do:

```mermaid
flowchart TD
    subgraph "Command Execution Security"
        Command["Command Execution"] --> CapExec["CapExec\n(Safe command wrapper)"]
        CapExec --> Cmd["Cmd\n(Command building)"]
        Cmd --> Bos["Bos\n(Basic OS interaction)"]
    end
    
    TCB["Trusted Computing Base\nRules"] -- "Enforces" --> ForbidExec["forbid-exec rule\nPrevents direct execution"]
    TCB -- "Enforces" --> ForbidExit["forbid-exit rule\nPrevents direct exit"]
    TCB -- "Enforces" --> ForbidNetwork["forbid-network rule\nPrevents direct network"]
    TCB -- "Enforces" --> ForbidTmp["forbid-tmp rule\nPrevents direct temp files"]
```

Sources: [libs/commons/CapExec.ml:10-17](), [libs/commons/Cmd.ml:37-41](), [TCB/forbid_exec.jsonnet:26-52](), [TCB/forbid_exit.jsonnet:4-23](), [TCB/forbid_network.jsonnet:12-39](), [TCB/forbid_tmp.jsonnet:13-33]()

Semgrep's Trusted Computing Base (TCB) includes rules that prevent direct use of potentially unsafe operations, forcing code to use capability-aware wrappers.

## Conclusion

Semgrep's CLI architecture provides a flexible, secure command execution system with gradual migration from Python to OCaml. The capability-based security model ensures that commands only have access to the resources they need, while the hook system allows for extensibility and Pro features.

The command structure follows a consistent pattern of subcommand dispatch, with standardized error handling and exit codes. As the transition to OCaml progresses, more commands are being natively implemented in OCaml, with fallback to Python for commands not yet fully ported.

---

# Page: Scan Command

# Scan Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/semgrep/app/auth.py](cli/src/semgrep/app/auth.py)
- [cli/src/semgrep/app/scans.py](cli/src/semgrep/app/scans.py)
- [cli/src/semgrep/app/session.py](cli/src/semgrep/app/session.py)
- [cli/src/semgrep/commands/ci.py](cli/src/semgrep/commands/ci.py)
- [cli/src/semgrep/commands/scan.py](cli/src/semgrep/commands/scan.py)
- [cli/src/semgrep/config_resolver.py](cli/src/semgrep/config_resolver.py)
- [cli/src/semgrep/constants.py](cli/src/semgrep/constants.py)
- [cli/src/semgrep/core_runner.py](cli/src/semgrep/core_runner.py)
- [cli/src/semgrep/rule_lang.py](cli/src/semgrep/rule_lang.py)
- [cli/src/semgrep/run_scan.py](cli/src/semgrep/run_scan.py)
- [cli/src/semgrep/state.py](cli/src/semgrep/state.py)
- [cli/src/semgrep/util.py](cli/src/semgrep/util.py)
- [cli/tests/default/unit/test_util.py](cli/tests/default/unit/test_util.py)
- [cli/tests/default/unit/test_yaml_parsing.py](cli/tests/default/unit/test_yaml_parsing.py)
- [src/osemgrep/cli_ci/Ci_CLI.ml](src/osemgrep/cli_ci/Ci_CLI.ml)
- [src/osemgrep/cli_scan/Scan_CLI.ml](src/osemgrep/cli_scan/Scan_CLI.ml)
- [src/osemgrep/cli_scan/Scan_CLI.mli](src/osemgrep/cli_scan/Scan_CLI.mli)
- [src/osemgrep/core/CLI_common.ml](src/osemgrep/core/CLI_common.ml)
- [src/osemgrep/core/CLI_common.mli](src/osemgrep/core/CLI_common.mli)

</details>



The `semgrep scan` command is the primary tool for running Semgrep pattern matching against source code. It searches for patterns in files or directories, applies rules, and reports findings. This document describes the command's functionality, key parameters, execution flow, and implementation details. For information about CI-specific scanning, see [CI Command](#3.2), and for testing rules, see [Test Command](#3.3).

## Overview

The `semgrep scan` command allows you to:

1. Search for patterns in source code files
2. Apply predefined or custom rules to identify issues
3. Target specific files or directories with include/exclude patterns
4. Configure output formats and filtering options
5. Tune performance parameters

```mermaid
flowchart TB
    user["User"] -- "semgrep scan <options>" --> CLI["CLI Interface"]
    CLI --> ConfigResolver["Configuration Resolver"]
    CLI --> TargetSelection["Target Selection"]
    ConfigResolver --> RuleLoading["Rule Loading"]
    TargetSelection --> FileCollection["File Collection"]
    RuleLoading --> CoreRunner["Core Runner"]
    FileCollection --> CoreRunner
    CoreRunner --> PatternMatching["Pattern Matching"]
    PatternMatching --> ResultAggregation["Result Aggregation"]
    ResultAggregation --> OutputFormatting["Output Formatting"]
    OutputFormatting --> Results["Results Output"]
```

Sources: [src/osemgrep/cli_scan/Scan_CLI.ml:1-124](), [cli/src/semgrep/commands/scan.py:1-148]()

## Command-Line Interface

The scan command offers numerous options organized into logical groups. Here are the key option categories:

### Core Options

| Option | Description |
|--------|-------------|
| `--config`, `-c`, `-f` | YAML configuration file, directory of YAML files, URL, or registry entry |
| `--pattern`, `-e` | Code search pattern |
| `--lang`, `-l` | Language to parse pattern and target files in |
| `--error` | Exit with code 1 if findings are found |
| `--strict` | Exit with non-zero code when warnings occur |

Sources: [src/osemgrep/cli_scan/Scan_CLI.ml:736-776](). [cli/src/semgrep/commands/scan.py:530-594]()

### File Targeting Options

```mermaid
flowchart LR
    ScanCommand["Scan Command"] --> TargetManager["Target Manager"]
    TargetManager --> ScanningRoots["Scanning Roots\n(files/directories)"]
    TargetManager --> IncludePatterns["Include Patterns"]
    TargetManager --> ExcludePatterns["Exclude Patterns"]
    TargetManager --> GitIgnore["Git Ignore Rules"]
    TargetManager --> SemgrepIgnore["Semgrep Ignore Rules"]
    ScanningRoots --> TargetSelection["Target Selection"]
    IncludePatterns --> TargetSelection
    ExcludePatterns --> TargetSelection
    GitIgnore --> TargetSelection
    SemgrepIgnore --> TargetSelection
    TargetSelection --> FinalTargets["Final Target Files"]
```

| Option | Description |
|--------|-------------|
| `--include` | Specify files/directories to scan, excluding others |
| `--exclude` | Skip files/directories matching pattern |
| `--max-target-bytes` | Maximum file size to scan (default: 1MB) |
| `--use-git-ignore` | Respect .gitignore files (default: true) |
| `--scan-unknown-extensions` | Scan files with unknown extensions when specified on command line |

Sources: [src/osemgrep/cli_scan/Scan_CLI.ml:160-295](). [cli/src/semgrep/target_manager.py:61-279]()

### Performance Options

| Option | Description |
|--------|-------------|
| `-j`, `--jobs` | Number of subprocesses to use for parallel scanning |
| `--timeout` | Maximum time (seconds) to spend on a single file (default: 5s) |
| `--max-memory` | Maximum memory (MB) to use during scanning |
| `--optimizations` | Turn optimizations on/off (default: all) |
| `--timeout-threshold` | Maximum timeouts before skipping a file (default: 3) |

Sources: [src/osemgrep/cli_scan/Scan_CLI.ml:313-396](). [cli/src/semgrep/core_runner.py:500-543]()

### Output Options

```mermaid
flowchart TD
    Scan["Scan Command"] --> Findings["Findings"]
    Findings --> OutputHandler["Output Handler"]
    OutputHandler --> FormatSelector["Format Selector"]
    FormatSelector --> TextFormatter["Text Formatter"]
    FormatSelector --> JSONFormatter["JSON Formatter"]
    FormatSelector --> EmacsFormatter["Emacs Formatter"]
    FormatSelector --> VimFormatter["Vim Formatter"]
    FormatSelector --> SARIFFormatter["SARIF Formatter"]
    FormatSelector --> GitlabSASTFormatter["GitLab SAST Formatter"]
    FormatSelector --> GitlabSecretsFormatter["GitLab Secrets Formatter"]
    FormatSelector --> JUnitXMLFormatter["JUnit XML Formatter"]
    OutputHandler --> OutputDestination["Output Destination"]
    OutputDestination --> Stdout["stdout"]
    OutputDestination --> File["File"]
    OutputDestination --> URL["URL"]
```

| Option | Description |
|--------|-------------|
| `--text` | Output results in text format (default) |
| `--json` | Output results in JSON format |
| `--sarif` | Output results in SARIF format |
| `--emacs` | Output results in Emacs format |
| `--vim` | Output results in Vim format |
| `-o`, `--output` | Save results to file instead of stdout |
| `--dataflow-traces` | Include dataflow trace explanations |
| `--max-lines-per-finding` | Maximum number of lines to show per match |

Sources: [src/osemgrep/cli_scan/Scan_CLI.ml:404-619](). [cli/src/semgrep/output.py:66-193]()

### Engine Options

| Option | Description |
|--------|-------------|
| `--pro` | Enable Semgrep Pro Engine with inter-file analysis |
| `--pro-intrafile` | Enable intra-file inter-procedural taint analysis |
| `--pro-languages` | Enable Pro language support (Apex, C#, Elixir) |
| `--oss-only` | Use only the OSS engine |
| `--secrets` | Run Semgrep Secrets product with secret validation |
| `--diff-depth` | Depth of differential scan for call graph tracking |

Sources: [src/osemgrep/cli_scan/Scan_CLI.ml:677-733](). [cli/src/semgrep/commands/scan.py:364-386]()

## Execution Flow

The scan command follows this execution flow:

```mermaid
sequenceDiagram
    participant User
    participant CLI as CLI Interface
    participant ConfigResolver as Config Resolver
    participant TargetManager as Target Manager
    participant CoreRunner as Core Runner
    participant OutputHandler as Output Handler
    
    User->>CLI: semgrep scan [options]
    CLI->>ConfigResolver: Resolve rules
    CLI->>TargetManager: Select target files
    
    ConfigResolver-->>CLI: Rules
    TargetManager-->>CLI: Target files
    
    CLI->>CoreRunner: Run rules on targets
    CoreRunner-->>CLI: Match results
    
    CLI->>OutputHandler: Format results
    OutputHandler-->>User: Display findings
```

### 1. Configuration Resolution

The scan command first resolves configurations from:
- Local rule files (YAML)
- Semgrep Registry entries
- Command-line pattern/language specifications
- URLs to rule files

Sources: [cli/src/semgrep/run_scan.py:179-194](). [cli/src/semgrep/config_resolver.py:1-70]()

### 2. Target Selection

The command then selects files to scan based on:
- Explicitly provided files/directories
- Include/exclude patterns
- .gitignore and .semgrepignore rules
- File size limits
- File extension matching for applicable languages

The `TargetManager` class handles this process, applying filters in a specific order.

Sources: [cli/src/semgrep/target_manager.py:160-310](). [cli/src/semgrep/run_scan.py:123-137]()

### 3. Core Scanning

The `CoreRunner` class manages interactions with the Semgrep Core engine:
- Prepares rule and target inputs
- Sets resource limits (memory, time)
- Invokes the core engine with appropriate parameters
- Collects and processes results

The engine runs in parallel (configurable with `-j/--jobs`) for better performance.

Sources: [cli/src/semgrep/core_runner.py:503-670](). [cli/src/semgrep/run_scan.py:369-543]()

### 4. Result Processing

After scanning, the command:
- Aggregates and deduplicates matches
- Applies any baseline comparison (for diff scanning)
- Filters results based on nosemgrep comments/severity
- Formats output according to the selected format
- Applies autofix if requested (experimental)

Sources: [cli/src/semgrep/run_scan.py:369-543](). [cli/src/semgrep/output.py:195-322]()

## Implementation Details

Semgrep's scan command is implemented in both OCaml and Python:

1. **OCaml Implementation** (`osemgrep`):
   - Located in `src/osemgrep/cli_scan/`
   - Provides performance benefits for file targeting and rule matching
   - Uses Cmdliner for command-line argument parsing
   - Integrates directly with the Semgrep Core engine

2. **Python Implementation** (`pysemgrep`):
   - Located in `cli/src/semgrep/commands/`
   - More feature-complete with additional capabilities
   - Provides better error handling and reporting
   - Uses Click for command-line argument parsing

The project is gradually migrating from the Python implementation to the OCaml implementation for better performance.

Sources: [src/osemgrep/cli_scan/Scan_CLI.ml:12-19](). [cli/src/semgrep/commands/scan.py:4-12]()

### Configuration Types

The configuration for scan command is defined in a `conf` type structure:

```ocaml
type conf = {
  (* Main configuration options *)
  rules_source : Rules_source.t;
  target_roots : Scanning_root.t list;
  (* Rules/targets refinements *)
  rule_filtering_conf : Rule_filtering.conf;
  targeting_conf : Find_targets.conf;
  (* Other configuration options *)
  error_on_findings : bool;
  rewrite_rule_ids : bool;
  engine_type : Engine_type.t;
  autofix : bool;
  (* Performance options *)
  core_runner_conf : Core_runner.conf;
  (* Output options *)
  output : string option;
  output_conf : Output.conf;
  incremental_output : bool;
  (* Networking options *)
  metrics : Metrics_.config;
  version_check : bool;
  (* Debugging options *)
  common : CLI_common.conf;
  trace : bool;
  trace_endpoint : string option;
  ...
}
```

Sources: [src/osemgrep/cli_scan/Scan_CLI.ml:32-69](). [src/osemgrep/cli_scan/Scan_CLI.mli:8-49]()

### Core Runner Integration

The `CoreRunner` class provides the interface between Semgrep CLI and the Semgrep Core engine:

```mermaid
flowchart TB
    ScanCommand["Scan Command"] --> CoreRunner["Core Runner"]
    CoreRunner --> StreamingSemgrepCore["Streaming Semgrep Core"]
    CoreRunner --> RuleProcessor["Rule Processor"]
    CoreRunner --> TargetProcessor["Target Processor"]
    
    StreamingSemgrepCore --> SemgrepCoreProcess["Semgrep Core Process"]
    StreamingSemgrepCore --> StdoutProcessor["Stdout Processor"]
    StreamingSemgrepCore --> StderrProcessor["Stderr Processor"]
    
    SemgrepCoreProcess --> ProgressUpdates["Progress Updates"]
    SemgrepCoreProcess --> JSONResults["JSON Results"]
    
    ProgressUpdates --> ProgressBar["Progress Bar"]
    JSONResults --> ResultParser["Result Parser"]
    
    ResultParser --> RuleMatches["Rule Matches"]
    ResultParser --> CoreErrors["Core Errors"]
```

The runner handles:
- Setting up resource limits (stack size, memory)
- Managing parallel execution
- Processing streaming output from the core engine
- Converting core output into usable rule matches
- Handling timeouts and errors

Sources: [cli/src/semgrep/core_runner.py:175-670](). [cli/src/semgrep/run_scan.py:369-543]()

### Error Handling

The scan command handles various error scenarios:
- Configuration errors (invalid rules, missing configs)
- Target selection errors (missing files, permission issues)
- Scan execution errors (timeouts, memory issues)
- Parser errors (syntax errors in target files)

These are reported through the `OutputHandler` with appropriate context.

Sources: [cli/src/semgrep/error.py:44-98](). [cli/src/semgrep/output.py:195-322]()

## Common Use Cases

### Basic Pattern Scanning

```shell
semgrep scan --pattern "dangerous_function($X)" --lang python
```

Searches for calls to `dangerous_function` in all Python files in the current directory.

### Rule-Based Scanning

```shell
semgrep scan --config path/to/rules.yaml
```

Applies rules from the specified YAML file to all applicable files.

### Registry Rules

```shell
semgrep scan --config p/python
```

Uses the curated Python ruleset from the Semgrep Registry.

### Autofix (Experimental)

```shell
semgrep scan --config rules.yaml --autofix
```

Applies fixes defined in rules to matching code. This is experimental and should be used with caution.

### CI Integration

While `semgrep ci` is preferred for CI environments, scan can be used:

```shell
semgrep scan --config p/ci --json --error > results.json
```

Outputs JSON results and exits with error code 1 if findings are detected.

Sources: [cli/src/semgrep/commands/scan.py:599-754](). [cli/src/semgrep/run_scan.py:369-543]()

## Conclusion

The `semgrep scan` command provides a flexible and powerful interface for running static analysis on codebases. Its extensive configuration options allow for precise targeting and customization of the scanning process, while its modular design enables integration with various output formats and CI systems.

For more information on related functionality, see:
- [Output Formatting](#3.4) for details on output format options
- [Configuration Resolution](#3.5) for more on rule configuration
- [Dependency Resolution](#3.7) for supply chain analysis capabilities

---

# Page: CI Command

# CI Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/semgrep/app/auth.py](cli/src/semgrep/app/auth.py)
- [cli/src/semgrep/app/scans.py](cli/src/semgrep/app/scans.py)
- [cli/src/semgrep/app/session.py](cli/src/semgrep/app/session.py)
- [cli/src/semgrep/autofix.py](cli/src/semgrep/autofix.py)
- [cli/src/semgrep/cli.py](cli/src/semgrep/cli.py)
- [cli/src/semgrep/commands/ci.py](cli/src/semgrep/commands/ci.py)
- [cli/src/semgrep/commands/scan.py](cli/src/semgrep/commands/scan.py)
- [cli/src/semgrep/config_resolver.py](cli/src/semgrep/config_resolver.py)
- [cli/src/semgrep/constants.py](cli/src/semgrep/constants.py)
- [cli/src/semgrep/core_runner.py](cli/src/semgrep/core_runner.py)
- [cli/src/semgrep/mcp/models.py](cli/src/semgrep/mcp/models.py)
- [cli/src/semgrep/mcp/server.py](cli/src/semgrep/mcp/server.py)
- [cli/src/semgrep/mcp/utilities/tracing.py](cli/src/semgrep/mcp/utilities/tracing.py)
- [cli/src/semgrep/mcp/utilities/utils.py](cli/src/semgrep/mcp/utilities/utils.py)
- [cli/src/semgrep/metrics.py](cli/src/semgrep/metrics.py)
- [cli/src/semgrep/rpc.py](cli/src/semgrep/rpc.py)
- [cli/src/semgrep/rpc_call.py](cli/src/semgrep/rpc_call.py)
- [cli/src/semgrep/rule_lang.py](cli/src/semgrep/rule_lang.py)
- [cli/src/semgrep/run_scan.py](cli/src/semgrep/run_scan.py)
- [cli/src/semgrep/simple_profiling.py](cli/src/semgrep/simple_profiling.py)
- [cli/src/semgrep/state.py](cli/src/semgrep/state.py)
- [cli/src/semgrep/util.py](cli/src/semgrep/util.py)
- [cli/tests/default/e2e/snapshots/test_metrics/test_metrics_payload/pro_flag0/metrics-payload.json](cli/tests/default/e2e/snapshots/test_metrics/test_metrics_payload/pro_flag0/metrics-payload.json)
- [cli/tests/default/e2e/test_metrics.py](cli/tests/default/e2e/test_metrics.py)
- [cli/tests/default/unit/test_util.py](cli/tests/default/unit/test_util.py)
- [cli/tests/default/unit/test_yaml_parsing.py](cli/tests/default/unit/test_yaml_parsing.py)
- [libs/profiling/Profiling.ml](libs/profiling/Profiling.ml)
- [src/lsp_legacy/Legacy_unit_ls.ml](src/lsp_legacy/Legacy_unit_ls.ml)
- [src/osemgrep/cli_ci/Ci_CLI.ml](src/osemgrep/cli_ci/Ci_CLI.ml)
- [src/osemgrep/cli_ci/Ci_subcommand.ml](src/osemgrep/cli_ci/Ci_subcommand.ml)
- [src/osemgrep/cli_ci/Test_ci_subcommand.ml](src/osemgrep/cli_ci/Test_ci_subcommand.ml)
- [src/osemgrep/cli_scan/Scan_CLI.ml](src/osemgrep/cli_scan/Scan_CLI.ml)
- [src/osemgrep/cli_scan/Scan_CLI.mli](src/osemgrep/cli_scan/Scan_CLI.mli)
- [src/osemgrep/core/CLI_common.ml](src/osemgrep/core/CLI_common.ml)
- [src/osemgrep/core/CLI_common.mli](src/osemgrep/core/CLI_common.mli)
- [src/osemgrep/core/Metrics_.ml](src/osemgrep/core/Metrics_.ml)
- [src/osemgrep/core/Metrics_.mli](src/osemgrep/core/Metrics_.mli)
- [src/osemgrep/networking/Semgrep_App.ml](src/osemgrep/networking/Semgrep_App.ml)
- [src/osemgrep/networking/Semgrep_App.mli](src/osemgrep/networking/Semgrep_App.mli)
- [src/osemgrep/networking/Semgrep_Metrics.ml](src/osemgrep/networking/Semgrep_Metrics.ml)
- [src/osemgrep/networking/Semgrep_Metrics.mli](src/osemgrep/networking/Semgrep_Metrics.mli)
- [src/osemgrep/networking/Unit_app.ml](src/osemgrep/networking/Unit_app.ml)
- [src/osemgrep/networking/Unit_app.mli](src/osemgrep/networking/Unit_app.mli)
- [src/osemgrep/reporting/Cli_json_output.ml](src/osemgrep/reporting/Cli_json_output.ml)
- [src/osemgrep/reporting/Cli_json_output.mli](src/osemgrep/reporting/Cli_json_output.mli)
- [src/osemgrep/reporting/Output.ml](src/osemgrep/reporting/Output.ml)
- [src/osemgrep/reporting/Output.mli](src/osemgrep/reporting/Output.mli)
- [src/osemgrep/reporting/Sarif_output.ml](src/osemgrep/reporting/Sarif_output.ml)
- [src/osemgrep/reporting/Sarif_output.mli](src/osemgrep/reporting/Sarif_output.mli)
- [src/rpc/README.txt](src/rpc/README.txt)
- [src/rpc/RPC.ml](src/rpc/RPC.ml)
- [src/rpc/RPC.mli](src/rpc/RPC.mli)
- [src/rpc/RPC_return.ml](src/rpc/RPC_return.ml)
- [src/rpc/RPC_return.mli](src/rpc/RPC_return.mli)
- [src/rpc/dune](src/rpc/dune)

</details>



## Purpose and Scope

The `semgrep ci` command is designed for automated continuous integration and continuous deployment (CI/CD) environments. It differs from `semgrep scan` ([4.1](#4.1)) by requiring authentication with Semgrep App Platform, automatically retrieving deployment-specific configurations, and uploading scan results to the platform for centralized management.

This page documents the CI command's architecture, including the `ScanHandler` class, platform communication flow, and finding upload mechanisms. For information about local scanning without platform integration, see [Scan Command](#4.1). For details on authentication and token management, see [Authentication and Settings](#4.6).

**Sources:** [cli/src/semgrep/commands/ci.py:1-300](), [src/osemgrep/cli_ci/Ci_subcommand.ml:1-100]()

---

## Command-Line Interface

The CI command accepts a subset of scan options but enforces stricter requirements around authentication and configuration:

### Required Preconditions

| Requirement | Validation | Error Exit Code |
|-------------|-----------|-----------------|
| **Authentication** | Valid `SEMGREP_APP_TOKEN` or logged-in session | `INVALID_API_KEY_EXIT_CODE` (13) |
| **No --config** | Cannot specify rules when logged in | `FATAL_EXIT_CODE` (2) |
| **Git Repository** | Must run from repository root (warning only) | - |

### Key Options

The CI command inherits most options from scan but adds CI-specific flags:

```
--code              # Run SAST product
--supply-chain      # Run SCA product  
--secrets           # Run Secrets product
--dry-run           # Don't upload results to platform
--subdir PATH       # Scan subdirectory of monorepo
--suppress-errors   # Exit 0 even on errors (default: true)
--audit-on EVENT    # Audit mode for specific events
```

**Sources:** [cli/src/semgrep/commands/ci.py:141-219](), [src/osemgrep/cli_ci/Ci_CLI.ml:51-163]()

---

## ScanHandler Architecture

```mermaid
classDiagram
    class ScanHandler {
        +scan_metadata: ScanMetadata
        +scan_response: ScanResponse
        +local_id: str
        +dry_run: bool
        +partial_output: Path
        +start_scan(project_metadata, project_config)
        +report_findings(matches, rules, targets, ...)
        +report_failure(exit_code)
        +properties: scan_id, deployment_id, rules, enabled_products
    }
    
    class ScanMetadata {
        +cli_version: Version
        +unique_id: Uuid
        +requested_products: Product[]
        +dry_run: bool
    }
    
    class ScanResponse {
        +info: ScanInfo
        +config: DeploymentConfig
        +engine_params: EngineParams
    }
    
    class ScanInfo {
        +id: int
        +deployment_id: int
        +deployment_name: str
        +enabled_products: Product[]
    }
    
    class DeploymentConfig {
        +rules: RawJson
        +triage_ignored_syntactic_ids: str[]
        +triage_ignored_match_based_ids: str[]
        +fips_mode: bool
    }
    
    class EngineParams {
        +autofix: bool
        +always_suppress_errors: bool
        +transitive_reachability_enabled: bool
        +product_ignored_files: ProductIgnoredFiles
    }
    
    ScanHandler --> ScanMetadata
    ScanHandler --> ScanResponse
    ScanResponse --> ScanInfo
    ScanResponse --> DeploymentConfig
    ScanResponse --> EngineParams
```

**Diagram: ScanHandler Class Structure**

The `ScanHandler` class manages the entire lifecycle of a CI scan, from initialization through result upload. It acts as the interface between the CLI and the Semgrep App Platform.

### Key Properties

| Property | Type | Description | Source |
|----------|------|-------------|--------|
| `scan_id` | `Optional[int]` | Platform-assigned scan identifier | [cli/src/semgrep/app/scans.py:124-127]() |
| `rules` | `str` | JSON string of deployment rules | [cli/src/semgrep/app/scans.py:306-313]() |
| `enabled_products` | `List[str]` | Products enabled for deployment | [cli/src/semgrep/app/scans.py:316-322]() |
| `autofix` | `bool` | Whether autofix is enabled | [cli/src/semgrep/app/scans.py:157-163]() |
| `always_suppress_errors` | `bool` | Platform-controlled error suppression | [cli/src/semgrep/app/scans.py:130-136]() |
| `ignore_patterns` | `ProductIgnoredFiles` | Per-product path exclusions | [cli/src/semgrep/app/scans.py:277-296]() |

**Sources:** [cli/src/semgrep/app/scans.py:85-331]()

---

## Platform Communication Flow

```mermaid
sequenceDiagram
    participant CLI as ci.py::ci()
    participant SH as ScanHandler
    participant App as Semgrep App<br/>semgrep.dev/api
    participant Core as run_scan.py<br/>run_scan()
    
    CLI->>CLI: Check authentication<br/>state.app_session.token
    
    alt Not logged in and no --config
        CLI->>CLI: Exit INVALID_API_KEY_EXIT_CODE
    end
    
    CLI->>SH: new ScanHandler()
    CLI->>CLI: generate_meta_from_environment()
    
    Note over CLI,App: POST /api/cli/scans
    CLI->>App: start_scan(project_metadata, project_config)
    App-->>CLI: ScanResponse{scan_id, rules, config, engine_params}
    
    CLI->>SH: Store scan_response
    
    alt Empty repo
        CLI->>App: report_findings(empty)
        CLI->>CLI: sys.exit(0)
    end
    
    CLI->>Core: run_scan(**run_scan_args)
    Core-->>CLI: filtered_matches, errors, rules, targets
    
    CLI->>CLI: Filter and categorize matches<br/>blocking vs non-blocking
    
    alt Not dry_run
        Note over CLI,App: POST /api/agent/scans/{id}/results<br/>POST /api/agent/scans/{id}/complete
        CLI->>App: report_findings(matches, rules, targets, ...)
        App-->>CLI: app_block_override
        CLI->>CLI: exit_code = compute_exit_code()
    end
    
    alt Error during scan
        CLI->>App: report_failure(exit_code)
    end
```

**Diagram: CI Command Execution Flow**

### 1. Start Scan

The `start_scan()` method initiates communication with the platform:

**Request:** `POST /api/cli/scans`
```python
request = {
    "scan_metadata": {
        "cli_version": __VERSION__,
        "unique_id": local_scan_id,
        "requested_products": ["sast", "sca", "secrets"],
        "dry_run": false
    },
    "project_metadata": {
        "repository": "github.com/user/repo",
        "branch": "main", 
        "commit_sha": "abc123...",
        "ci_job_url": "..."
    },
    "project_config": {
        "tags": [...],
        "ignored_files": [...]
    }
}
```

**Response:** `ScanResponse`
```python
response = {
    "info": {
        "id": 12345,  # scan_id
        "deployment_id": 67,
        "deployment_name": "Production",
        "enabled_products": ["sast", "secrets"]
    },
    "config": {
        "rules": {...},  # Large JSON blob
        "triage_ignored_syntactic_ids": [...],
        "triage_ignored_match_based_ids": [...]
    },
    "engine_params": {
        "autofix": true,
        "transitive_reachability_enabled": false,
        "product_ignored_files": {...}
    }
}
```

**Sources:** [cli/src/semgrep/app/scans.py:333-376](), [src/osemgrep/networking/Semgrep_App.ml:147-185]()

### 2. Upload Findings

The `report_findings()` method uploads scan results:

**Request:** `POST /api/agent/scans/{scan_id}/results` followed by `POST /api/agent/scans/{scan_id}/complete`

```python
results = {
    "findings": [
        {
            "check_id": "python.lang.security.audit.xss",
            "path": "app.py",
            "line": 42,
            "syntactic_id": "hash1...",
            "match_based_id": "hash2...",
            # ... finding details
        }
    ],
    "token": None,  # No pagination
    "searched_paths": ["src/", "tests/"],
    "rule_ids": ["python.lang.security.audit.xss", ...]
}

complete = {
    "exit_code": 1,
    "stats": {
        "findings": 5,
        "errors": [],
        "total_time": 45.2
    },
    "dependency_parser_errors": [],
    "lockfile_dependencies": {...}
}
```

**Response:** 
```python
{
    "app_block_override": "has blocking findings",
    "app_block_reason": "Policy violation"
}
```

**Sources:** [cli/src/semgrep/app/scans.py:378-538](), [src/osemgrep/cli_ci/Ci_subcommand.ml:685-787]()

### 3. Report Failure

If an error occurs during scanning, `report_failure()` notifies the platform:

**Request:** `POST /api/agent/scans/{scan_id}/error`
```python
{
    "exit_code": 2,
    "stderr": "Error message details..."
}
```

**Sources:** [cli/src/semgrep/app/scans.py:540-572](), [src/osemgrep/networking/Semgrep_App.ml:247-262]()

---

## Scan Execution

The CI command delegates most scan logic to `run_scan()` but controls the workflow:

```mermaid
graph TB
    subgraph "ci.py::ci()"
        ValidateAuth["Validate Authentication<br/>lines 384-419"]
        InitScanHandler["Initialize ScanHandler<br/>lines 412-417"]
        CheckEmpty["Check Empty Repo<br/>lines 428-472"]
        GenMetadata["generate_meta_from_environment()<br/>lines 478-496"]
        StartScan["scan_handler.start_scan()<br/>lines 502-577"]
        GetRules["Extract rules from scan_response<br/>lines 563-577"]
        ConfigRunScan["Configure run_scan_args<br/>lines 717-776"]
        RunScan["run_scan.run_scan()<br/>lines 789-807"]
        ProcessMatches["Process & Filter Matches<br/>lines 915-960"]
        ReportFindings["scan_handler.report_findings()<br/>lines 965-1057"]
        ExitCode["Compute Exit Code<br/>lines 1059-1144"]
    end
    
    subgraph "run_scan.py"
        CoreRun["Core Runner Execution"]
        TargetMgr["Target Manager"]
        RuleFilter["Rule Filtering"]
    end
    
    ValidateAuth --> InitScanHandler
    InitScanHandler --> CheckEmpty
    CheckEmpty -->|Not Empty| GenMetadata
    GenMetadata --> StartScan
    StartScan --> GetRules
    GetRules --> ConfigRunScan
    ConfigRunScan --> RunScan
    RunScan --> CoreRun
    RunScan --> TargetMgr
    RunScan --> RuleFilter
    CoreRun --> ProcessMatches
    ProcessMatches --> ReportFindings
    ReportFindings --> ExitCode
```

**Diagram: CI Scan Execution Pipeline**

### Shared Arguments with run_scan()

The CI command builds `run_scan_args` dictionary with configuration:

```python
run_scan_args = {
    "engine_type": engine_type,
    "run_secrets": run_secrets,
    "output_handler": output_handler,
    "scanning_roots": [scanning_root],
    "rules_string": rules_string,  # From scan_handler
    "baseline_commit": final_baseline_commit,
    "exclude": per_product_excludes,  # Includes app ignore patterns
    "autofix": AutofixBehavior.REPORT if scan_handler.autofix else IGNORE,
    "disable_nosem": not enable_nosem or output_handler.keep_ignores(),
    "write_to_tr_cache": not dry_run,
    "enable_transitive_reachability": scan_handler.transitive_reachability_enabled,
    # ... many more options
}
```

**Sources:** [cli/src/semgrep/commands/ci.py:717-776]()

### Product-Specific Targeting

The CI command supports per-product path exclusions:

```python
per_product_excludes = {
    Product(SAST()): ["tests/", "*.test.js"],
    Product(SCA()): ["vendor/"],
    Product(Secrets()): ["docs/"]
}

# Merge with app-provided exclusions
excludes_from_app = scan_handler.ignore_patterns.value
for product in ALL_PRODUCTS:
    per_product_excludes[product].extend(additional_exclude_paths[product])
```

**Sources:** [cli/src/semgrep/commands/ci.py:668-682]()

---

## Finding Upload and Exit Code Determination

### Finding Categorization

Findings are split into three categories before upload:

```python
blocking_matches: List[RuleMatch] = []
nonblocking_matches: List[RuleMatch] = []
cai_matches: List[RuleMatch] = []  # Internal CAI findings

for rule, matches in filtered_matches_by_rule.kept.items():
    # Skip internal rules
    if "r2c-internal-cai" in rule.id:
        cai_matches.extend(matches)
        continue
    
    # Skip transient scan results
    if rule.from_transient_scan:
        continue
    
    # Filter triaged findings
    matches = [
        match for match in matches
        if match.syntactic_id not in scan_handler.skipped_syntactic_ids
        and match.match_based_id not in scan_handler.skipped_match_based_ids
    ]
    
    # Categorize by blocking status
    if rule.is_blocking:
        blocking_matches.extend(matches)
    else:
        nonblocking_matches.extend(matches)
```

**Sources:** [cli/src/semgrep/commands/ci.py:902-960]()

### Exit Code Computation

```mermaid
flowchart TD
    Start["exit_code_of_blocking_findings()"]
    AuditMode{"Event in audit_on?"}
    HasBlocking{"Blocking findings > 0?"}
    AppOverride{"app_block_override?"}
    
    Start --> AuditMode
    AuditMode -->|Yes| ExitZero["Exit 0<br/>'Audit mode'"]
    AuditMode -->|No| AppOverride
    
    AppOverride -->|Yes| ExitOne1["Exit 1<br/>'App suggests non-zero'"]
    AppOverride -->|No| HasBlocking
    
    HasBlocking -->|Yes| ExitOne2["Exit 1<br/>'Has blocking findings'"]
    HasBlocking -->|No| ExitZero2["Exit 0<br/>'No blocking findings'"]
```

**Diagram: Exit Code Decision Logic**

The exit code is determined by three factors:

| Condition | Priority | Exit Code | Message |
|-----------|----------|-----------|---------|
| Audit mode enabled for event | 1 (highest) | 0 | "Audit mode is on for {event}" |
| `app_block_override` present | 2 | 1 | "semgrep.dev is suggesting a non-zero exit code" |
| Blocking findings exist | 3 | 1 | "Has findings for blocking rules" |
| No blocking findings | 4 (lowest) | 0 | "No blocking findings" |

**Python Implementation:**
```python
def compute_exit_code(
    blocking_matches: List[RuleMatch],
    app_block_override: Optional[str],
    audit_on: Sequence[str],
    event_name: str
) -> int:
    audit_mode = event_name in audit_on
    
    if app_block_override and not audit_mode:
        logger.info(f"semgrep.dev is suggesting a non-zero exit code ({app_block_override})")
        return 1
        
    if blocking_matches and audit_mode:
        logger.info(f"Audit mode is on for {event_name}, exiting with code 0")
        return 0
        
    if blocking_matches:
        logger.info("Has findings for blocking rules so exiting with code 1")
        return 1
        
    logger.info("No blocking findings so exiting with code 0")
    return 0
```

**OCaml Implementation:**
```ocaml
let exit_code_of_blocking_findings ~audit_on_conf ~event_name
    ~app_block_override blocking_findings : Exit_code.t =
  let audit_mode = List.mem event_name audit_on_conf in
  match (blocking_findings, app_block_override, audit_mode) with
  | _, Some reason, false ->
      Logs.app (fun m ->
          m "  semgrep.dev is suggesting a non-zero exit code (%s)" reason);
      Exit_code.findings ~__LOC__
  | _ :: _, _, true ->
      Logs.app (fun m ->
          m "  Audit mode is on for %s, so exiting with code 0" event_name);
      Exit_code.ok ~__LOC__
  | _ :: _, _, false ->
      Logs.app (fun m ->
          m "  Has findings for blocking rules so exiting with code 1");
      Exit_code.findings ~__LOC__
  | [], _, _ ->
      Logs.app (fun m -> m "  No blocking findings so exiting with code 0");
      Exit_code.ok ~__LOC__
```

**Sources:** [cli/src/semgrep/commands/ci.py:1059-1144](), [src/osemgrep/cli_ci/Ci_subcommand.ml:268-289]()

---

## Key Differences from Scan Command

| Aspect | `semgrep scan` | `semgrep ci` |
|--------|---------------|--------------|
| **Authentication** | Optional | Required |
| **Configuration** | `--config` required | Retrieved from platform |
| **Results** | Local output only | Uploaded to platform |
| **Exit Code** | Based on `--error` flag | Based on blocking findings + platform override |
| **Autofix** | User-controlled via `--autofix` | Platform-controlled |
| **Triage** | No filtering | Filters triaged findings |
| **Products** | Specified via flags | Enabled in deployment settings |
| **Error Suppression** | `--no-suppress-errors` | `--suppress-errors` (default: true) |
| **Diff Scanning** | Manual via `--baseline-commit` | Platform provides merge base |

**Sources:** [cli/src/semgrep/commands/ci.py:384-399](), [cli/src/semgrep/commands/scan.py:585-760]()

### Configuration Precedence

In CI mode, configuration sources have strict precedence:

1. **Platform Rules** (highest): Retrieved from `scan_response.config.rules`
2. **Partial Config Override**: `--x-partial-config` for distributed scans (internal)
3. **No Local Config**: `--config` is explicitly forbidden when authenticated

```python
if token and config:
    logger.info(
        "Cannot run `semgrep ci` with --config while logged in. "
        "The `semgrep ci` command will upload findings to semgrep-app "
        "and those findings must come from rules configured there."
    )
    sys.exit(FATAL_EXIT_CODE)
```

**Sources:** [cli/src/semgrep/commands/ci.py:394-399](), [cli/src/semgrep/commands/ci.py:574-577]()

### Special Empty Repository Handling

The CI command handles empty repositories specially to ensure scan records are created:

```python
if is_git_repo_empty():
    engine_type = EngineType.decide_engine_type(...)
    metadata = generate_meta_from_environment(None, subdir)
    
    if scan_handler:
        scan_handler.start_scan(project_metadata, project_config)
        scan_handler.report_findings(
            matches_by_rule=FilteredMatches(kept={}, removed={}),
            rules=[],
            targets=set(),
            cli_suggested_exit_code=0,
            # ... empty results
        )
        sys.exit(0)
```

This ensures the platform receives a successful scan record even when the repository has no commits yet.

**Sources:** [cli/src/semgrep/commands/ci.py:428-472]()

---

## Internal Features

### Distributed Scanning

The CI command supports distributed scanning via internal flags:

```
--x-dump-rule-partitions N           # Split rules into N partitions
--x-dump-rule-partitions-dir DIR     # Output directory for partitions
--x-partial-config FILE              # Use partial rule set
--x-partial-output FILE              # Save partial results
```

This enables parallel execution across multiple CI workers:

```python
if dump_n_rule_partitions:
    dump_rule_partitions_params = out.DumpRulePartitionsParams(
        rules=out.RawJson([]),  # Populated later
        n=dump_n_rule_partitions,
        output_dir=out.Fpath(str(dump_rule_partitions_dir)),
        strategy=dump_rule_partitions_strategy
    )
```

**Sources:** [cli/src/semgrep/commands/ci.py:369-376](), [cli/src/semgrep/rpc_call.py:119-131]()

### Historical Secrets Scanning

When enabled, a separate scan runs on git history:

```python
run_historical_secrets_scan = (
    run_secrets and scan_handler and scan_handler.historical_config.enabled
) or historical_secrets

if run_historical_secrets_scan and not metadata.merge_base_ref:
    # Run historical scan
    historical_results = semgrep.run_scan.run_scan(
        **run_scan_args,
        historical_secrets=True
    )
    
    # Merge results
    for key, value in historical_filtered_matches_by_rule.kept.items():
        filtered_matches_by_rule.kept[key].extend(value)
```

**Sources:** [cli/src/semgrep/commands/ci.py:840-898]()

---

# Page: Output Formatting

# Output Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/semgrep/app/auth.py](cli/src/semgrep/app/auth.py)
- [cli/src/semgrep/app/scans.py](cli/src/semgrep/app/scans.py)
- [cli/src/semgrep/app/session.py](cli/src/semgrep/app/session.py)
- [cli/src/semgrep/autofix.py](cli/src/semgrep/autofix.py)
- [cli/src/semgrep/cli.py](cli/src/semgrep/cli.py)
- [cli/src/semgrep/commands/ci.py](cli/src/semgrep/commands/ci.py)
- [cli/src/semgrep/commands/scan.py](cli/src/semgrep/commands/scan.py)
- [cli/src/semgrep/config_resolver.py](cli/src/semgrep/config_resolver.py)
- [cli/src/semgrep/constants.py](cli/src/semgrep/constants.py)
- [cli/src/semgrep/core_runner.py](cli/src/semgrep/core_runner.py)
- [cli/src/semgrep/mcp/models.py](cli/src/semgrep/mcp/models.py)
- [cli/src/semgrep/mcp/server.py](cli/src/semgrep/mcp/server.py)
- [cli/src/semgrep/mcp/utilities/tracing.py](cli/src/semgrep/mcp/utilities/tracing.py)
- [cli/src/semgrep/mcp/utilities/utils.py](cli/src/semgrep/mcp/utilities/utils.py)
- [cli/src/semgrep/metrics.py](cli/src/semgrep/metrics.py)
- [cli/src/semgrep/rpc.py](cli/src/semgrep/rpc.py)
- [cli/src/semgrep/rpc_call.py](cli/src/semgrep/rpc_call.py)
- [cli/src/semgrep/rule_lang.py](cli/src/semgrep/rule_lang.py)
- [cli/src/semgrep/run_scan.py](cli/src/semgrep/run_scan.py)
- [cli/src/semgrep/simple_profiling.py](cli/src/semgrep/simple_profiling.py)
- [cli/src/semgrep/state.py](cli/src/semgrep/state.py)
- [cli/src/semgrep/util.py](cli/src/semgrep/util.py)
- [cli/tests/default/e2e/snapshots/test_metrics/test_metrics_payload/pro_flag0/metrics-payload.json](cli/tests/default/e2e/snapshots/test_metrics/test_metrics_payload/pro_flag0/metrics-payload.json)
- [cli/tests/default/e2e/test_metrics.py](cli/tests/default/e2e/test_metrics.py)
- [cli/tests/default/unit/test_util.py](cli/tests/default/unit/test_util.py)
- [cli/tests/default/unit/test_yaml_parsing.py](cli/tests/default/unit/test_yaml_parsing.py)
- [libs/profiling/Profiling.ml](libs/profiling/Profiling.ml)
- [src/lsp_legacy/Legacy_unit_ls.ml](src/lsp_legacy/Legacy_unit_ls.ml)
- [src/osemgrep/cli_ci/Ci_CLI.ml](src/osemgrep/cli_ci/Ci_CLI.ml)
- [src/osemgrep/cli_ci/Ci_subcommand.ml](src/osemgrep/cli_ci/Ci_subcommand.ml)
- [src/osemgrep/cli_ci/Test_ci_subcommand.ml](src/osemgrep/cli_ci/Test_ci_subcommand.ml)
- [src/osemgrep/cli_scan/Scan_CLI.ml](src/osemgrep/cli_scan/Scan_CLI.ml)
- [src/osemgrep/cli_scan/Scan_CLI.mli](src/osemgrep/cli_scan/Scan_CLI.mli)
- [src/osemgrep/core/CLI_common.ml](src/osemgrep/core/CLI_common.ml)
- [src/osemgrep/core/CLI_common.mli](src/osemgrep/core/CLI_common.mli)
- [src/osemgrep/core/Metrics_.ml](src/osemgrep/core/Metrics_.ml)
- [src/osemgrep/core/Metrics_.mli](src/osemgrep/core/Metrics_.mli)
- [src/osemgrep/networking/Semgrep_App.ml](src/osemgrep/networking/Semgrep_App.ml)
- [src/osemgrep/networking/Semgrep_App.mli](src/osemgrep/networking/Semgrep_App.mli)
- [src/osemgrep/networking/Semgrep_Metrics.ml](src/osemgrep/networking/Semgrep_Metrics.ml)
- [src/osemgrep/networking/Semgrep_Metrics.mli](src/osemgrep/networking/Semgrep_Metrics.mli)
- [src/osemgrep/networking/Unit_app.ml](src/osemgrep/networking/Unit_app.ml)
- [src/osemgrep/networking/Unit_app.mli](src/osemgrep/networking/Unit_app.mli)
- [src/osemgrep/reporting/Cli_json_output.ml](src/osemgrep/reporting/Cli_json_output.ml)
- [src/osemgrep/reporting/Cli_json_output.mli](src/osemgrep/reporting/Cli_json_output.mli)
- [src/osemgrep/reporting/Output.ml](src/osemgrep/reporting/Output.ml)
- [src/osemgrep/reporting/Output.mli](src/osemgrep/reporting/Output.mli)
- [src/osemgrep/reporting/Sarif_output.ml](src/osemgrep/reporting/Sarif_output.ml)
- [src/osemgrep/reporting/Sarif_output.mli](src/osemgrep/reporting/Sarif_output.mli)
- [src/rpc/README.txt](src/rpc/README.txt)
- [src/rpc/RPC.ml](src/rpc/RPC.ml)
- [src/rpc/RPC.mli](src/rpc/RPC.mli)
- [src/rpc/RPC_return.ml](src/rpc/RPC_return.ml)
- [src/rpc/RPC_return.mli](src/rpc/RPC_return.mli)
- [src/rpc/dune](src/rpc/dune)

</details>



This page documents Semgrep's output formatting system, which converts scan results (findings) into various presentation formats for users and integrations. The formatters transform internal `RuleMatch` objects into human-readable text, structured data formats like JSON or SARIF, or specialized formats for specific environments like IDEs or CI systems.

For information about CLI output configuration options, see [CLI and Commands](#3).

## Architecture Overview

The output formatting system follows an object-oriented design with a common interface and specialized implementations for each output format. All formatters inherit from a base class that defines the common interface.

### Formatter Class Hierarchy

```mermaid
classDiagram
    class BaseFormatter {
        <<abstract>>
        +format(rules, rule_matches, errors, extra, ctx) : str
        +output(rules, rule_matches, errors, extra, shown_severities, ctx) : str
        +keep_ignores() : bool
    }
    
    BaseFormatter <|-- TextFormatter
    BaseFormatter <|-- JsonFormatter
    BaseFormatter <|-- SarifFormatter
    BaseFormatter <|-- GitlabSastFormatter
    BaseFormatter <|-- JunitXmlFormatter
    BaseFormatter <|-- VimFormatter
    BaseFormatter <|-- EmacsFormatter
    
    class TextFormatter {
        +format(rules, rule_matches, errors, extra, ctx) : str
    }
    
    class JsonFormatter {
        +format(rules, rule_matches, errors, extra, ctx) : str
    }
    
    class SarifFormatter {
        +format(rules, rule_matches, errors, extra, ctx) : str
        +keep_ignores() : bool
    }
```

Sources: [cli/src/semgrep/formatter/base.py:65-106](), [cli/src/semgrep/formatter/text.py:851-986](), [cli/src/semgrep/formatter/json.py:14-33](), [cli/src/semgrep/formatter/sarif.py:18-76](), [cli/src/semgrep/formatter/gitlab_sast.py:14-28](), [cli/src/semgrep/formatter/junit_xml.py:14-28](), [cli/src/semgrep/formatter/vim.py:14-28](), [cli/src/semgrep/formatter/emacs.py:14-28]()

### Concepts to Code Mapping

The following diagram illustrates how user-facing concepts map to internal code structures in the output formatting system:

```mermaid
flowchart TD
    Finding["Finding\n(User concept)"] --> RuleMatch["RuleMatch class\n(Code entity)"]
    SeverityLevel["Severity Level\n(User concept)"] --> MatchSeverity["out.MatchSeverity enum\n(Code entity)"]
    CodeSnippet["Code Snippet\n(User concept)"] --> Lines["rule_match.lines\n(Code entity)"]
    Context["Context\n(User concept)"] --> SyntacticContext["rule_match.syntactic_context\n(Code entity)"]
    
    RuleMatch --> TextFormatter["TextFormatter.format()\n(Code entity)"]
    RuleMatch --> JsonFormatter["JsonFormatter.format()\n(Code entity)"]
    RuleMatch --> SarifFormatter["SarifFormatter.format()\n(Code entity)"]
    
    TextFormatter --> ConsoleOutput["Console Output\n(User-visible)"]
    JsonFormatter --> MachineReadableOutput["JSON Output\n(Integration-ready)"]
    SarifFormatter --> StandardizedOutput["SARIF Output\n(Tool-compatible)"]
```

Sources: [cli/src/semgrep/rule_match.py:40-576](), [cli/src/semgrep/formatter/text.py:851-986](), [cli/src/semgrep/formatter/json.py:14-33](), [cli/src/semgrep/formatter/sarif.py:18-76]()

## Data Flow Process

The output formatting process follows a clear pipeline, transforming internal rule match objects into user-facing representations:

```mermaid
flowchart TD
    ScanResults["Scan Results"] --> RuleMatches["Rule Matches\n(RuleMatch objects)"]
    RuleMatches --> BaseFormatterOutput["BaseFormatter.output()\n(filters by severity)"]
    BaseFormatterOutput --> SpecificFormat["Formatter.format()\n(format-specific implementation)"]
    SpecificFormat --> ToCliOutput["base.to_CliOutput()\n(standardizes data structure)"]
    ToCliOutput --> FormatOutput["Format-specific processing\n(e.g., text, JSON, SARIF)"]
    FormatOutput --> FormattedOutput["Final formatted output\n(string)"]
```

Sources: [cli/src/semgrep/formatter/base.py:44-62](), [cli/src/semgrep/formatter/base.py:66-85]()

## The BaseFormatter Interface

The `BaseFormatter` class provides the common interface that all formatters implement:

```python
class BaseFormatter(abc.ABC):
    def output(
        self,
        rules: FrozenSet[Rule],
        rule_matches: Sequence[RuleMatch],
        semgrep_structured_errors: Sequence[SemgrepError],
        cli_output_extra: out.CliOutputExtra,
        extra: Mapping[str, Any],
        shown_severities: Collection[out.MatchSeverity],
        ctx: out.FormatContext,
    ) -> str:
        filtered_rules = (r for r in rules if r.severity in shown_severities)
        filtered_matches = (m for m in rule_matches if m.severity in shown_severities)
        return self.format(
            filtered_rules,
            filtered_matches,
            semgrep_structured_errors,
            cli_output_extra,
            extra,
            ctx,
        )

    @abc.abstractmethod
    def format(
        self,
        rules: Iterable[Rule],
        rule_matches: Iterable[RuleMatch],
        semgrep_structured_errors: Sequence[SemgrepError],
        cli_output_extra: out.CliOutputExtra,
        extra: Mapping[str, Any],
        ctx: out.FormatContext,
    ) -> str:
        raise NotImplementedError

    def keep_ignores(self) -> bool:
        """
        Return True if ignored findings should be passed to this formatter; False otherwise.
        """
        return False
```

The key methods are:
- `format()`: (abstract) The main method that each formatter must implement
- `output()`: Filters findings by severity before calling format
- `keep_ignores()`: Controls whether ignored findings are included in output

Sources: [cli/src/semgrep/formatter/base.py:65-106]()

## RuleMatch: The Core Finding Representation

The `RuleMatch` class represents a finding and provides the data that formatters transform into user-facing output:

```mermaid
classDiagram
    class RuleMatch {
        +match: CoreMatch
        +message: str
        +severity: MatchSeverity
        +metadata: Dict
        +fix: Optional[str]
        +lines: List[str]
        +previous_line: str
        +syntactic_context: str
        +ci_unique_key: Tuple
        +syntactic_id: str
        +match_based_id: str
        +code_hash: str
        +pattern_hash: str
        +path: Path
        +start: Position
        +end: Position
        +get_lines() : List[str]
        +get_previous_line() : str
        +get_syntactic_context() : str
        +is_blocking: bool
        +product: Product
    }
```

Key attributes include:
- Basic location information: `path`, `start`, `end`
- Finding context: `lines`, `previous_line`, `syntactic_context`
- Rule information: `rule_id`, `message`, `severity`
- Unique identifiers: `syntactic_id`, `match_based_id`, `code_hash`
- Classification: `is_blocking`, `product`

Sources: [cli/src/semgrep/rule_match.py:40-576]()

## TextFormatter: Human-Readable Console Output

The `TextFormatter` is the most complex formatter, responsible for creating user-friendly console output. It handles different types of findings, formats code snippets, and groups results by severity and type.

### Text Formatter Process Flow

```mermaid
flowchart TD
    RuleMatch["RuleMatch"] --> TextFormatter["TextFormatter.format()"]
    TextFormatter --> GroupMatches["Group Matches by Type/Severity"]
    GroupMatches --> PrintMatches["print_matches()"]
    
    PrintMatches --> ForEachMatch["For Each Match"]
    ForEachMatch --> PrintFilePath["Print File Path"]
    ForEachMatch --> PrintRuleInfo["Print Rule ID & Message"]
    ForEachMatch --> FindingToLine["finding_to_line()"]
    
    FindingToLine --> FormatLines["format_lines()"]
    FormatLines --> FormatFindingLine["format_finding_line()"]
    FormatFindingLine --> RichTextOutput["Rich Text Output"]
    
    PrintMatches --> DataflowTrace["dataflow_trace_to_lines()\n(Optional)"]
    PrintMatches --> TimeSummary["print_time_summary()\n(Optional)"]
```

Sources: [cli/src/semgrep/formatter/text.py:637-848](), [cli/src/semgrep/formatter/text.py:130-248](), [cli/src/semgrep/formatter/text.py:400-467](), [cli/src/semgrep/formatter/text.py:477-634]()

### Severity Indicators

The TextFormatter uses different indicators to visually represent severity levels:

| Severity  | Indicator |
|-----------|-----------|
| Critical  | ❯❯❯❱      |
| Error     | ❯❯❱       |
| High      | ❯❯❱       |
| Warning   | ❯❱        |
| Medium    | ❯❱        |
| Info      | ❱         |
| Low       | ❱         |

Sources: [cli/src/semgrep/formatter/text.py:78-96]()

### Finding Grouping

The TextFormatter groups findings by product type (SAST, SCA, Secrets) and exposure type (blocking, reachable, valid, etc.):

```python
grouped_matches: Dict[Tuple[out.Product, str], List[RuleMatch]] = {
    # ordered most important to least important
    (out.Product(out.SAST()), "blocking"): [],
    (out.Product(out.SCA()), "reachable"): [],
    (out.Product(out.Secrets()), "valid"): [],
    (out.Product(out.SCA()), "undetermined"): [],
    (out.Product(out.Secrets()), "validation error"): [],
    (out.Product(out.Secrets()), "unvalidated"): [],
    (out.Product(out.SCA()), "unreachable"): [],
    (out.Product(out.SAST()), "nonblocking"): [],
    (out.Product(out.Secrets()), "invalid"): [],
    (out.Product(out.Secrets()), "generic-secrets"): [],
}
```

Sources: [cli/src/semgrep/formatter/text.py:863-875]()

## Machine-Readable Formatters

For programmatic consumption and tool integration, Semgrep provides several machine-readable output formatters.

### JsonFormatter

The `JsonFormatter` converts findings to a standardized JSON structure:

```python
class JsonFormatter(base.BaseFormatter):
    def format(
        self,
        rules: Iterable[Rule],
        rule_matches: Iterable[RuleMatch],
        semgrep_structured_errors: Sequence[SemgrepError],
        cli_output_extra: out.CliOutputExtra,
        extra: Mapping[str, Any],
        ctx: out.FormatContext,
    ) -> str:
        output = base.to_CliOutput(
            rule_matches, semgrep_structured_errors, cli_output_extra
        )
        return semgrep.rpc_call.format(out.OutputFormat(out.Json()), ctx, output)
```

Sources: [cli/src/semgrep/formatter/json.py:14-33]()

### SarifFormatter

The `SarifFormatter` outputs findings in the Static Analysis Results Interchange Format (SARIF), a standardized JSON format for static analysis tools:

```python
class SarifFormatter(base.BaseFormatter):
    def keep_ignores(self) -> bool:
        return True

    def format(
        self,
        rules: Iterable[Rule],
        rule_matches: Iterable[RuleMatch],
        semgrep_structured_errors: Sequence[SemgrepError],
        cli_output_extra: out.CliOutputExtra,
        extra: Mapping[str, Any],
        ctx: out.FormatContext,
    ) -> str:
        output = base.to_CliOutput(
            rule_matches, semgrep_structured_errors, cli_output_extra
        )
        rule_list = list(rules)
        rpc_result = self._osemgrep_format(rule_list, output, extra, ctx)
        if rpc_result is not None:
            return rpc_result
        else:
            return "<ERROR: no SARIF output>"
```

Unlike most other formatters, `SarifFormatter` includes ignored findings in its output.

Sources: [cli/src/semgrep/formatter/sarif.py:18-76]()

### Specialized Formatters

Semgrep also includes formatters for specific environments and tools:

- `GitlabSastFormatter`: Outputs findings in GitLab SAST format for GitLab CI/CD integration
- `JunitXmlFormatter`: Outputs findings in JUnit XML format for test reporting
- `VimFormatter` and `EmacsFormatter`: Output findings in formats suitable for these text editors

All these formatters share a similar pattern - they convert the rule matches to a standardized format and then use an RPC call to transform it to their target format.

Sources: [cli/src/semgrep/formatter/gitlab_sast.py:14-28](), [cli/src/semgrep/formatter/junit_xml.py:14-28](), [cli/src/semgrep/formatter/vim.py:14-28](), [cli/src/semgrep/formatter/emacs.py:14-28]()

## Output Format Examples

### Text Format (Default)

The text formatter outputs findings in a human-readable format:

```
  foo.py
  ❯❯❱ rule_id
      Message explaining the finding
      
     3┆     5 == 5 # nosem
```

This format shows:
- The file path
- Rule ID with severity indicator
- Rule message
- Code snippet with line number and highlighting

### JSON Format

The JSON formatter outputs findings in a structured format:

```json
{
  "results": [
    {
      "check_id": "rule_id",
      "path": "foo.py",
      "start": { "line": 3, "col": 5 },
      "end": { "line": 3, "col": 10 },
      "extra": {
        "message": "Message explaining the finding",
        "severity": "INFO",
        "lines": "    5 == 5 # nosem"
      }
    }
  ],
  "errors": []
}
```

### SARIF Format

SARIF output follows the OASIS standard format, which includes detailed information about the tool, rules, and findings in a standardized JSON structure. This format facilitates integration with other tools in a development pipeline.

## Performance Information

The text formatter can additionally display performance information using the `print_time_summary` function:

```
============================[ summary ]============================
Total time: 1.2345s Config time: 0.2345s Core time: 1.0000s

Semgrep-core time:
Total CPU time: 1.0000s  File parse time: 0.5000s  Rule parse time: 0.1000s  Match time: 0.4000s
Slowest 5/100 files
file1.py (1.2M): 0.200s (0.100s to parse)
file2.py (800K): 0.150s (0.080s to parse)
...
```

This helps identify performance bottlenecks in scanning large codebases.

Sources: [cli/src/semgrep/formatter/text.py:477-634]()

## Conclusion

Semgrep's output formatting system provides flexible output options for different use cases:
- Human-readable text output for developers at the command line
- Structured formats like JSON and SARIF for integrations and automation
- Specialized formats for CI/CD platforms and text editors

The shared `BaseFormatter` interface ensures consistent behavior across all formatters, while the `RuleMatch` class provides a rich representation of findings that can be transformed into any required format.

---

# Page: Configuration Resolution

# Configuration Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/semgrep/app/auth.py](cli/src/semgrep/app/auth.py)
- [cli/src/semgrep/app/scans.py](cli/src/semgrep/app/scans.py)
- [cli/src/semgrep/app/session.py](cli/src/semgrep/app/session.py)
- [cli/src/semgrep/commands/ci.py](cli/src/semgrep/commands/ci.py)
- [cli/src/semgrep/commands/scan.py](cli/src/semgrep/commands/scan.py)
- [cli/src/semgrep/config_resolver.py](cli/src/semgrep/config_resolver.py)
- [cli/src/semgrep/constants.py](cli/src/semgrep/constants.py)
- [cli/src/semgrep/core_runner.py](cli/src/semgrep/core_runner.py)
- [cli/src/semgrep/rule_lang.py](cli/src/semgrep/rule_lang.py)
- [cli/src/semgrep/run_scan.py](cli/src/semgrep/run_scan.py)
- [cli/src/semgrep/state.py](cli/src/semgrep/state.py)
- [cli/src/semgrep/util.py](cli/src/semgrep/util.py)
- [cli/tests/default/unit/test_util.py](cli/tests/default/unit/test_util.py)
- [cli/tests/default/unit/test_yaml_parsing.py](cli/tests/default/unit/test_yaml_parsing.py)
- [src/osemgrep/cli_ci/Ci_CLI.ml](src/osemgrep/cli_ci/Ci_CLI.ml)
- [src/osemgrep/cli_scan/Scan_CLI.ml](src/osemgrep/cli_scan/Scan_CLI.ml)
- [src/osemgrep/cli_scan/Scan_CLI.mli](src/osemgrep/cli_scan/Scan_CLI.mli)
- [src/osemgrep/core/CLI_common.ml](src/osemgrep/core/CLI_common.ml)
- [src/osemgrep/core/CLI_common.mli](src/osemgrep/core/CLI_common.mli)

</details>



Configuration Resolution in Semgrep is the process of interpreting configuration sources provided by users, loading rules from these sources, and preparing them for scanning. This component handles various configuration formats and locations, from local YAML files to remote registry entries.

This document focuses specifically on how Semgrep resolves configurations. For information about how rules are parsed and validated, see [AST and Pattern Matching](#2.1). For information about how rules are executed, see [Core Scanning Engine](#2.2).

## Configuration Sources

Semgrep supports multiple configuration sources that users can specify using the `--config` flag:

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        L["Local File/Directory"] 
        R["Registry Reference"]
        U["Remote URL"]
        C["Cloud Platform"]
        P["Pattern from CLI"]
    end
    
    L --> |"./path/to/rules.yaml"| CR["Config Resolver"]
    R --> |"r/python, p/javascript"| CR
    U --> |"https://example.com/rules.yaml"| CR
    C --> |"auto, code, secrets, supply-chain, policy"| CR
    P --> |"semgrep -e 'pattern' -l python"| CR
    
    CR --> Rules["Semgrep Rules"]
```

Sources:
- [cli/src/semgrep/config_resolver.py:96-132]()
- [src/osemgrep/networking/Rule_fetching.ml:432-437]()

### Local Files and Directories

Local files or directories containing YAML or JSON files with rule definitions:

- Individual file: `--config path/to/rules.yaml`
- Directory: `--config path/to/rules/`

The resolver will recursively search directories for valid rule files (files ending in `.yml` or `.yaml`).

Sources:
- [cli/src/semgrep/config_resolver.py:232-255]()
- [src/osemgrep/networking/Rule_fetching.ml:384-390]()

### Registry References

Predefined rules from the Semgrep Registry:

- Default rules: `--config r2c`
- Registry paths: `--config r/python`, `--config p/javascript`

Registry references are converted to URLs and downloaded. For example, `r/python` becomes a URL like `https://semgrep.dev/r/python`.

Sources:
- [cli/src/semgrep/config_resolver.py:830-835]()
- [cli/src/semgrep/config_resolver.py:838-843]()

### Remote URLs

Direct URLs to YAML or JSON files:

- `--config https://example.com/rules.yaml`

The resolver downloads the content from the URL and processes it like a local file.

Sources:
- [cli/src/semgrep/config_resolver.py:198-230]()
- [src/osemgrep/networking/Rule_fetching.ml:352-355]()

### Semgrep Cloud Platform Configurations

Configurations managed through the Semgrep Cloud Platform:

- Auto-detection: `--config auto`
- Policy-based: `--config policy`
- Product-specific: 
  - Code scanning: `--config code`
  - Supply chain analysis: `--config supply-chain`
  - Secrets scanning: `--config secrets`

These configurations may require authentication via Semgrep login.

Sources:
- [cli/src/semgrep/config_resolver.py:294-372]()
- [cli/src/semgrep/config_resolver.py:883-939]()

### CLI Pattern Arguments

For simple scans, patterns can be specified directly via command line:

- `semgrep -e 'pattern' -l python`

In this case, the resolver creates a synthetic rule configuration.

Sources:
- [cli/src/semgrep/config_resolver.py:719-747]()
- [src/osemgrep/networking/Rule_fetching.ml:527-553]()

## Configuration Resolution Process

The configuration resolution process involves multiple steps to transform user input into usable rules:

```mermaid
flowchart TD
    CS["Config String"]

    subgraph "Config Resolver"
        DT["Determine Type"]
        DF["Download/Fetch Content"]
        PC["Parse Content"]
        VR["Validate Rules"]
    end

    CS --> DT
    DT --> DF
    DF --> PC
    PC --> VR
    VR --> Rules["Validated Rules"]
    VR --> Errors["Rule Errors"]

    subgraph "Config Types"
        LF["Local File/Directory"]
        RR["Registry Reference"]
        URL["URL"]
        SCP["Semgrep Cloud Platform"]
        PA["Pattern Arguments"]
    end

    DT --> LF
    DT --> RR
    DT --> URL
    DT --> SCP
    DT --> PA
```

Sources:
- [cli/src/semgrep/config_resolver.py:476-490]()
- [src/osemgrep/networking/Rule_fetching.ml:488-566]()

### 1. Configuration Type Determination

The resolver first determines the type of configuration string:

- If it starts with `r/`, `p/`, or `s/`, it's a registry reference
- If it matches a product name (code, secrets, supply-chain, policy), it's a Semgrep Cloud Platform configuration
- If it's a URL, it's a remote configuration
- Otherwise, it's treated as a local file or directory path

Sources:
- [cli/src/semgrep/config_resolver.py:96-132]()
- [cli/src/semgrep/config_resolver.py:830-835]()
- [cli/src/semgrep/config_resolver.py:883-956]()

### 2. Configuration Content Retrieval

Based on the type determination:

- Local files are read directly from disk
- Registry and remote URLs are downloaded with appropriate authentication
- Semgrep Cloud Platform configurations are fetched using the API with authentication

Sources:
- [cli/src/semgrep/config_resolver.py:152-255]()
- [cli/src/semgrep/config_resolver.py:198-230]()
- [cli/src/semgrep/config_resolver.py:294-372]()

### 3. Configuration Parsing and Validation

Once the content is retrieved:

1. The YAML/JSON content is parsed
2. The structure is validated against the expected schema
3. Each rule is validated for required fields
4. Valid rules are collected for scanning
5. Invalid rules are tracked for error reporting

Sources:
- [cli/src/semgrep/config_resolver.py:422-473]()
- [cli/src/semgrep/config_resolver.py:651-707]()
- [cli/src/semgrep/config_resolver.py:710-717]()
- [cli/src/semgrep/config_resolver.py:769-827]()

## Rule ID Rewriting

Rule IDs are important for tracking which rules match in scan results. For local rules, IDs are rewritten to include the path to the config file, helping distinguish rules with the same ID from different files.

```mermaid
flowchart LR
    subgraph "Local Rule"
        LR["id: 'eqeq-bad'"] --> |"prepend path"| LRR["id: 'path.to.eqeq-bad'"]
    end
    
    subgraph "Registry Rule"
        RR["id: 'eqeq-bad'"] --> |"preserve id"| RRR["id: 'eqeq-bad'"]
    end
    
    LRR --> Results["Scan Results"]
    RRR --> Results
```

The rewriting process:

1. For local files, the rule ID is prefixed with the file path (converted to dot notation)
2. For registry and cloud platform rules, the original rule IDs are preserved
3. This happens only if the `--no-rewrite-rule-ids` flag is not set

Sources:
- [cli/src/semgrep/config_resolver.py:644-648]()
- [src/osemgrep/networking/Rule_fetching.ml:69-109]()

## Integration with Authentication

Some configuration sources require authentication, especially those from the Semgrep Cloud Platform.

### Authentication Sources

1. **Settings File**: `~/.semgrep/settings.yml`
2. **Environment Variable**: `SEMGREP_APP_TOKEN`
3. **Interactive Login**: Through the `semgrep login` command

Sources:
- [src/osemgrep/configuring/Semgrep_settings.ml:10-28]()
- [src/osemgrep/cli_login/Login_subcommand.ml:1-224]()
- [src/osemgrep/cli_login/Logout_subcommand.ml:1-51]()
- [cli/src/semgrep/commands/login.py:1-102]()

### Authentication Flow

```mermaid
flowchart TD
    Login["semgrep login"]
    Settings["~/.semgrep/settings.yml"]
    EnvVar["SEMGREP_APP_TOKEN env var"]
    
    Login --> |"store token"| Settings
    EnvVar --> |"override or fallback"| AT["Authentication Token"]
    Settings --> |"read token"| AT
    
    AT --> AppConfig["Semgrep Cloud Platform Configs"]
    AT --> Registry["Some Registry Configs"]
    
    AppConfig --> CR["Config Resolver"]
    Registry --> CR
```

Sources:
- [src/osemgrep/configuring/Semgrep_settings.ml:104-191]()
- [src/osemgrep/networking/Semgrep_login.ml:63-77]()
- [cli/src/semgrep/commands/login.py:29-102]()

## Metrics and Configuration Tracking

Semgrep tracks which configuration sources are used for metrics purposes. This helps the Semgrep team understand how users are using the tool.

### Metrics Configuration

Metrics can be configured with the `--metrics` flag:

- `on`: Always send metrics
- `off`: Never send metrics
- `auto` (default): Send metrics if configs are pulled from the registry or if using Semgrep Cloud Platform

Sources:
- [src/osemgrep/core/Metrics_.ml:107-125]()
- [cli/src/semgrep/metrics.py:66-77]()

### Configuration Tracking

When configurations are loaded, Semgrep tracks:

1. Whether registry configurations are used
2. Whether Semgrep Cloud Platform configurations are used
3. Which specific products are used (code, secrets, supply-chain)
4. Configuration hashes (for anonymous analytics)

Sources:
- [cli/src/semgrep/config_resolver.py:134-136]()
- [cli/src/semgrep/metrics.py:244-290]()
- [src/osemgrep/core/Metrics_.ml:146-147]()

## Configuration Format and Structure

Rule configurations are typically in YAML or JSON format with a specific structure:

```yaml
rules:
  - id: rule-id
    pattern: $X == $X
    message: This comparison is always true
    languages: [python]
    severity: ERROR
```

Each rule must have:
- `id`: Unique identifier for the rule
- `pattern`: The pattern to match in the code
- `message`: User-facing message explaining the finding
- `languages`: List of languages the rule applies to

Other optional fields include:
- `severity`: ERROR, WARNING, INFO
- `metadata`: Additional information about the rule
- `paths`: Include/exclude patterns for files to scan

Sources:
- [cli/src/semgrep/config_resolver.py:63-73]()
- [cli/src/semgrep/config_resolver.py:769-827]()

## Error Handling

The configuration resolver includes robust error handling:

1. **Invalid YAML/JSON**: Reports parsing errors
2. **Missing Required Fields**: Validates each rule for required fields
3. **Invalid Registry References**: Handles non-existent registry rules
4. **Network Errors**: Manages failures when downloading remote configurations
5. **Authentication Errors**: Reports when authentication is required but missing

Sources:
- [cli/src/semgrep/config_resolver.py:422-473]()
- [cli/src/semgrep/config_resolver.py:651-707]()
- [src/osemgrep/networking/Rule_fetching.ml:300-384]()

## Summary

Semgrep's Configuration Resolution system provides a flexible way to specify rules for scanning. It handles local files, remote URLs, registry references, and Semgrep Cloud Platform configurations, all while integrating with authentication and tracking usage for metrics. This system is fundamental to Semgrep's operation, converting user-provided rule specifications into valid, usable rule objects for the scanning engine.

---

# Page: Target Management

# Target Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/semgrep/app/auth.py](cli/src/semgrep/app/auth.py)
- [cli/src/semgrep/app/scans.py](cli/src/semgrep/app/scans.py)
- [cli/src/semgrep/app/session.py](cli/src/semgrep/app/session.py)
- [cli/src/semgrep/commands/ci.py](cli/src/semgrep/commands/ci.py)
- [cli/src/semgrep/commands/scan.py](cli/src/semgrep/commands/scan.py)
- [cli/src/semgrep/config_resolver.py](cli/src/semgrep/config_resolver.py)
- [cli/src/semgrep/constants.py](cli/src/semgrep/constants.py)
- [cli/src/semgrep/core_runner.py](cli/src/semgrep/core_runner.py)
- [cli/src/semgrep/rule_lang.py](cli/src/semgrep/rule_lang.py)
- [cli/src/semgrep/run_scan.py](cli/src/semgrep/run_scan.py)
- [cli/src/semgrep/state.py](cli/src/semgrep/state.py)
- [cli/src/semgrep/util.py](cli/src/semgrep/util.py)
- [cli/tests/default/unit/test_util.py](cli/tests/default/unit/test_util.py)
- [cli/tests/default/unit/test_yaml_parsing.py](cli/tests/default/unit/test_yaml_parsing.py)
- [src/osemgrep/cli_ci/Ci_CLI.ml](src/osemgrep/cli_ci/Ci_CLI.ml)
- [src/osemgrep/cli_scan/Scan_CLI.ml](src/osemgrep/cli_scan/Scan_CLI.ml)
- [src/osemgrep/cli_scan/Scan_CLI.mli](src/osemgrep/cli_scan/Scan_CLI.mli)
- [src/osemgrep/core/CLI_common.ml](src/osemgrep/core/CLI_common.ml)
- [src/osemgrep/core/CLI_common.mli](src/osemgrep/core/CLI_common.mli)

</details>



This document explains how Semgrep discovers and filters files to scan. The target management system is responsible for identifying which files in a repository should be analyzed, applying various filtering rules (gitignore, semgrepignore, include/exclude patterns), and supporting differential scanning modes.

## Architecture Overview

Target management in Semgrep is primarily handled by the `TargetManager` class, which orchestrates file discovery and applies filtering rules based on configuration:

```mermaid
graph TD
    ScanCommand["scan()/ci() command"] --> CreateTM["TargetManager()"]
    CreateTM --> ScanningRoots["scanning_roots: List[Path]"]
    CreateTM --> FilterConfig["Filtering Configuration"]
    
    subgraph "Filter Configuration"
        IncludePatterns["include: patterns"]
        ExcludePatterns["exclude: patterns"]
        ProductExcludes["per_product_excludes"]
        GitignoreFlag["respect_git_ignore"]
        SemgrepignoreFlag["respect_semgrepignore"]
        MaxBytes["max_target_bytes"]
    end
    
    TargetManager["TargetManager"] --> GetFiles["get_files_for_language()"]
    GetFiles --> ApplyFilters["Apply filtering pipeline"]
    
    ApplyFilters --> GitFilter["Git tracking check"]
    ApplyFilters --> GitignoreFilter[".gitignore rules"]
    ApplyFilters --> SemgrepignoreFilter[".semgrepignore rules"]
    ApplyFilters --> IncludeExclude["Include/exclude patterns"]
    ApplyFilters --> SizeFilter["File size limit"]
    ApplyFilters --> ProductFilter["Product-specific filters"]
    
    ApplyFilters --> FilteredTargets["Filtered targets"]
    FilteredTargets --> IgnoreLog["FileTargetingLog"]
```

The target management system integrates with both scan modes:
- **Whole scan**: Scans all files in the repository
- **Diff/baseline scan**: Scans only files changed since a baseline commit

Sources:
- [cli/src/semgrep/commands/scan.py:1-1000]()
- [cli/src/semgrep/commands/ci.py:1-1000]()
- [cli/src/semgrep/run_scan.py:100-180]()

## TargetManager Class

The `TargetManager` class is the central component for target discovery and filtering. It manages both the discovery process and the logging of ignored files.

**Target Manager Key Components:**

```mermaid
classDiagram
    class TargetManager {
        +scanning_roots: List[Path]
        +ignore_log: FileTargetingLog
        +get_files_for_language(lang, product)
        +get_all_files()
    }
    
    class FileTargetingLog {
        +list_skipped_paths_with_reason()
        +record_skip(path, reason)
    }
    
    class TargetModeConfig {
        +whole_scan()
        +diff_scan()
        +historical_scan()
    }
    
    class Target {
        +fpath: Path
        +language: Language
        +product: Product
    }
    
    TargetManager --> FileTargetingLog : uses
    TargetManager --> Target : produces
    TargetManager ..> TargetModeConfig : configured by
```

The `TargetManager` constructor accepts filtering configuration including:
- `scanning_roots`: Starting directories to scan
- `includes`: Glob patterns to include
- `excludes`: Per-product glob patterns to exclude  
- `max_target_bytes`: Maximum file size to scan
- `respect_git_ignore`: Whether to honor `.gitignore` files
- `baseline_commit`: For diff scans, the baseline Git commit

Sources:
- [cli/src/semgrep/run_scan.py:109-111]()
- [src/osemgrep/cli_scan/Scan_CLI.ml:50-78]()

## Target Discovery Process

Target discovery starts from the scanning roots and traverses the directory tree, applying filters at each step:

**Target Discovery Flow:**

```mermaid
flowchart TD
    Start["get_files_for_language(lang, product)"] --> RootsLoop["For each scanning_root"]
    RootsLoop --> TraverseTree["Traverse directory tree"]
    TraverseTree --> FileFound["File encountered"]
    
    FileFound --> CheckGit{"respect_git_ignore?"}
    CheckGit -->|"Yes"| GitTracked{"Git tracked OR untracked?"}
    CheckGit -->|"No"| CheckSemgrepignore
    
    GitTracked -->|"Tracked"| CheckSemgrepignore["Check .semgrepignore"]
    GitTracked -->|"Gitignored"| Skip1["Skip & log"]
    
    CheckSemgrepignore --> Semgrepignored{"Matches .semgrepignore?"}
    Semgrepignored -->|"Yes"| Skip2["Skip & log"]
    Semgrepignored -->|"No"| CheckExclude
    
    CheckExclude["Check exclude patterns"] --> Excluded{"Matches exclude?"}
    Excluded -->|"Yes"| Skip3["Skip & log"]
    Excluded -->|"No"| CheckInclude
    
    CheckInclude["Check include patterns"] --> Included{"Matches include OR no includes?"}
    Included -->|"No"| Skip4["Skip & log"]
    Included -->|"Yes"| CheckSize
    
    CheckSize["Check file size"] --> TooLarge{"Size > max_target_bytes?"}
    TooLarge -->|"Yes"| Skip5["Skip & log"]
    TooLarge -->|"No"| CheckProduct
    
    CheckProduct["Check product-specific excludes"] --> ProductExcluded{"Matches product exclude?"}
    ProductExcluded -->|"Yes"| Skip6["Skip & log"]
    ProductExcluded -->|"No"| Include
    
    Include["Add to targets"] --> ContinueLoop["Continue traversal"]
    Skip1 --> ContinueLoop
    Skip2 --> ContinueLoop
    Skip3 --> ContinueLoop
    Skip4 --> ContinueLoop
    Skip5 --> ContinueLoop
    Skip6 --> ContinueLoop
```

Each skipped file is logged with a reason in the `FileTargetingLog`, which can be inspected for debugging.

Sources:
- [src/osemgrep/cli_scan/Scan_CLI.ml:171-331]()
- [cli/src/semgrep/commands/ci.py:668-686]()

## Filtering Mechanisms

Semgrep applies multiple layers of filtering to determine which files to scan. Filters are applied in a specific order to optimize performance and respect user intent.

### Include and Exclude Patterns

Include and exclude patterns use glob-style syntax compatible with gitignore:

```python
# Example usage in semgrep ci
--exclude='*.test.js'           # Exclude test files
--exclude='tests'               # Exclude tests directory
--include='src'                 # Only scan src directory
--include='*.py'                # Only scan Python files
```

**Pattern Matching Logic:**
1. If no `--include` patterns are specified, all files are candidates
2. If `--include` patterns exist, files must match at least one pattern
3. Files matching any `--exclude` pattern are removed from candidates
4. Patterns match against the full file path from the scanning root

The `--exclude` flag also supports negation patterns (osemgrep only):
- `--exclude='tests' --exclude='!tests/main.c'` excludes tests except `tests/main.c`

Sources:
- [src/osemgrep/cli_scan/Scan_CLI.ml:171-217]()
- [cli/src/semgrep/commands/scan.py:152-165]()

### Gitignore Integration

When `--use-git-ignore` is enabled (the default), Semgrep respects `.gitignore` rules:

**Gitignore Behavior:**
- Git-tracked files are **not** excluded by `.gitignore` rules
- Untracked files **are** excluded if they match `.gitignore` rules
- Git submodules are excluded by default
- The `--no-git-ignore` flag disables all `.gitignore` checking

This behavior ensures that files already committed to the repository are always scanned, while respecting `.gitignore` for new files.

Sources:
- [src/osemgrep/cli_scan/Scan_CLI.ml:237-251]()
- [cli/src/semgrep/commands/scan.py:172-174]()

### Semgrepignore Files

`.semgrepignore` files provide Semgrep-specific ignore patterns using the same syntax as `.gitignore`:

**Semgrepignore Features:**
- Located at the project root or in subdirectories
- Uses gitignore-compatible pattern syntax
- Can be disabled with `--x-ignore-semgrepignore-files` (internal flag)
- Alternative filename can be specified with `--x-semgrepignore-filename` (for testing)

Semgrepignore patterns are evaluated independently of gitignore rules, allowing users to exclude files from Semgrep scans without modifying `.gitignore`.

Sources:
- [src/osemgrep/cli_scan/Scan_CLI.ml:274-299]()

### Product-Specific Excludes

Different products (Code, Supply Chain, Secrets) can have different exclude patterns:

```python
# In semgrep ci, product-specific excludes from the app
per_product_excludes = {
    Product(SAST()): ["vendor/*", "node_modules/*"],
    Product(SCA()): [],
    Product(Secrets()): ["*.test.js"],
}
```

Product-specific excludes allow fine-grained control over which files are scanned for different types of analysis.

Sources:
- [cli/src/semgrep/commands/ci.py:668-681]()
- [cli/src/semgrep/commands/ci.py:96-112]()

### File Size Limits

The `--max-target-bytes` option prevents scanning of excessively large files:

**Size Limit Configuration:**
- Default: 1,000,000 bytes (1 MB)
- Set to 0 or negative value to disable the limit
- Large files are skipped and logged in the ignore log

This prevents performance issues and memory exhaustion on minified or generated files.

Sources:
- [src/osemgrep/cli_scan/Scan_CLI.ml:219-231]()
- [cli/src/semgrep/constants.py:117-118]()

## Products and Target Selection

Semgrep supports multiple products, each with its own target selection logic:

| Product | Product Code | Primary Use Case |
| ------- | ------------ | ---------------- |
| Code (SAST) | `SAST()` | Static analysis of source code |
| Supply Chain (SCA) | `SCA()` | Dependency vulnerability scanning |
| Secrets | `Secrets()` | Secret detection in code and Git history |

The `ALL_PRODUCTS` constant defines the complete list of products. Each product can have its own exclude patterns and target selection criteria.

**Target Selection by Product:**
- Code: Selects files based on language extensions and patterns
- Supply Chain: Selects manifest and lockfiles (see page 4.4 Configuration Resolution)
- Secrets: Selects all text files, optionally including Git history

Sources:
- [cli/src/semgrep/commands/ci.py:71-84]()
- [cli/src/semgrep/constants.py:145-150]()

## Target Mode Configuration

Semgrep supports different scanning modes that affect which files are targeted. The `TargetModeConfig` class defines these modes:

```mermaid
graph TD
    TMC["TargetModeConfig"] --> WholeScan["whole_scan()"]
    TMC --> DiffScan["diff_scan()"]
    TMC --> HistoricalScan["historical_scan()"]
    
    WholeScan --> ScanAll["Scan all files in repo"]
    DiffScan --> ScanChanged["Scan only changed files"]
    HistoricalScan --> ScanGitHistory["Scan Git history (Secrets only)"]
```

**Mode Selection Logic:**

```python
def target_mode_conf(
    historical_secrets: bool,
    baseline_handler: Optional[BaselineHandler],
    engine_type: EngineType,
    target_manager: TargetManager,
) -> TargetModeConfig:
    if historical_secrets:
        return TargetModeConfig.historical_scan()
    elif baseline_handler is not None:
        return TargetModeConfig.diff_scan()
    else:
        return TargetModeConfig.whole_scan()
```

Sources:
- [cli/src/semgrep/run_scan.py:168-179]()

## Baseline and Diff Scanning

Baseline scanning allows Semgrep to scan only files that have changed since a baseline commit, dramatically reducing scan time for large repositories.

**Baseline Scan Workflow:**

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI (scan/ci)"
    participant BH as "BaselineHandler"
    participant Git
    participant TM as "TargetManager"
    
    User->>CLI: semgrep scan --baseline-commit=main
    CLI->>BH: BaselineHandler(baseline_commit)
    BH->>Git: Get changed files since baseline
    Git-->>BH: List of changed/added/deleted files
    BH-->>CLI: GitStatus with file lists
    
    CLI->>TM: get_files_for_language()
    Note over TM: Apply filters to changed files only
    TM-->>CLI: Filtered targets
    
    CLI->>CLI: Scan HEAD commit
    CLI->>BH: baseline_context()
    BH->>Git: Create git worktree at baseline
    Git-->>BH: Worktree path
    
    CLI->>TM: get_files_for_language() in worktree
    TM-->>CLI: Baseline targets
    CLI->>CLI: Scan baseline commit
    
    CLI->>CLI: remove_matches_in_baseline()
    Note over CLI: Remove findings present in baseline
    CLI->>User: Return only NEW findings
```

**Baseline Configuration:**

The baseline commit can be specified via:
- `--baseline-commit` flag
- `SEMGREP_BASELINE_COMMIT` or `SEMGREP_BASELINE_REF` environment variables
- Semgrep App `project_merge_base` configuration (in CI mode)

**Baseline Behavior:**
1. Scan files at HEAD that have changed since baseline
2. For files with findings, also scan them at the baseline commit
3. Remove findings that exist in both HEAD and baseline scans
4. Report only findings that are new or modified

Sources:
- [src/osemgrep/cli_scan/Scan_CLI.ml:319-331]()
- [cli/src/semgrep/commands/ci.py:689-700]()
- [cli/src/semgrep/run_scan.py:369-460]()

## Target Manager Integration with Scan Commands

The `TargetManager` is created and configured by the scan commands (`semgrep scan` and `semgrep ci`):

**Integration Flow:**

```mermaid
flowchart TD
    ScanCmd["scan() or ci() command"] --> ParseArgs["Parse CLI arguments"]
    ParseArgs --> CreateConfig["Create targeting configuration"]
    
    CreateConfig --> ScanningRoots["scanning_roots or subdir"]
    CreateConfig --> IncludeExclude["include/exclude patterns"]
    CreateConfig --> GitConfig["respect_git_ignore flag"]
    CreateConfig --> ByteLimit["max_target_bytes"]
    CreateConfig --> ProductExcludes["per_product_excludes"]
    
    ScanningRoots --> TMConstruct["TargetManager constructor"]
    IncludeExclude --> TMConstruct
    GitConfig --> TMConstruct
    ByteLimit --> TMConstruct
    ProductExcludes --> TMConstruct
    
    TMConstruct --> TM["TargetManager instance"]
    TM --> RunScan["run_scan()"]
    RunScan --> GetTargets["target_manager.get_files_for_language()"]
    GetTargets --> CoreRunner["CoreRunner.invoke_semgrep()"]
```

**Key Configuration Points:**

In `semgrep ci`:
- Scanning root is typically `.` (current directory)
- `--subdir` narrows scanning to a subdirectory
- Product-specific excludes come from Semgrep App backend
- Baseline commit may come from App's `project_merge_base`

In `semgrep scan`:
- Scanning roots can be specified as positional arguments
- All filtering is local (no App backend)
- More flexible target specification for development use

Sources:
- [cli/src/semgrep/commands/ci.py:683-776]()
- [cli/src/semgrep/commands/scan.py:717-1000]()
- [cli/src/semgrep/run_scan.py:710-780]()

## Handling Multiple Lockfiles

Some projects use multiple lockfiles for different environments (development, production, testing). The `_handle_multi_lockfile_source` function processes these cases by:

1. Resolving each lockfile individually
2. Combining the results into a unified dependency set
3. Preserving resolution method information

This allows Semgrep to handle complex project structures with multiple dependency specifications.

Sources:
- [cli/src/semgrep/resolve_dependency_source.py:239-279]()

---

# Page: Authentication and Settings

# Authentication and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/semgrep/app/auth.py](cli/src/semgrep/app/auth.py)
- [cli/src/semgrep/app/scans.py](cli/src/semgrep/app/scans.py)
- [cli/src/semgrep/app/session.py](cli/src/semgrep/app/session.py)
- [cli/src/semgrep/autofix.py](cli/src/semgrep/autofix.py)
- [cli/src/semgrep/cli.py](cli/src/semgrep/cli.py)
- [cli/src/semgrep/commands/ci.py](cli/src/semgrep/commands/ci.py)
- [cli/src/semgrep/commands/scan.py](cli/src/semgrep/commands/scan.py)
- [cli/src/semgrep/config_resolver.py](cli/src/semgrep/config_resolver.py)
- [cli/src/semgrep/constants.py](cli/src/semgrep/constants.py)
- [cli/src/semgrep/core_runner.py](cli/src/semgrep/core_runner.py)
- [cli/src/semgrep/mcp/models.py](cli/src/semgrep/mcp/models.py)
- [cli/src/semgrep/mcp/server.py](cli/src/semgrep/mcp/server.py)
- [cli/src/semgrep/mcp/utilities/tracing.py](cli/src/semgrep/mcp/utilities/tracing.py)
- [cli/src/semgrep/mcp/utilities/utils.py](cli/src/semgrep/mcp/utilities/utils.py)
- [cli/src/semgrep/metrics.py](cli/src/semgrep/metrics.py)
- [cli/src/semgrep/rpc.py](cli/src/semgrep/rpc.py)
- [cli/src/semgrep/rpc_call.py](cli/src/semgrep/rpc_call.py)
- [cli/src/semgrep/rule_lang.py](cli/src/semgrep/rule_lang.py)
- [cli/src/semgrep/run_scan.py](cli/src/semgrep/run_scan.py)
- [cli/src/semgrep/simple_profiling.py](cli/src/semgrep/simple_profiling.py)
- [cli/src/semgrep/state.py](cli/src/semgrep/state.py)
- [cli/src/semgrep/util.py](cli/src/semgrep/util.py)
- [cli/tests/default/e2e/snapshots/test_metrics/test_metrics_payload/pro_flag0/metrics-payload.json](cli/tests/default/e2e/snapshots/test_metrics/test_metrics_payload/pro_flag0/metrics-payload.json)
- [cli/tests/default/e2e/test_metrics.py](cli/tests/default/e2e/test_metrics.py)
- [cli/tests/default/unit/test_util.py](cli/tests/default/unit/test_util.py)
- [cli/tests/default/unit/test_yaml_parsing.py](cli/tests/default/unit/test_yaml_parsing.py)
- [libs/profiling/Profiling.ml](libs/profiling/Profiling.ml)
- [src/lsp_legacy/Legacy_unit_ls.ml](src/lsp_legacy/Legacy_unit_ls.ml)
- [src/osemgrep/cli_ci/Ci_CLI.ml](src/osemgrep/cli_ci/Ci_CLI.ml)
- [src/osemgrep/cli_ci/Ci_subcommand.ml](src/osemgrep/cli_ci/Ci_subcommand.ml)
- [src/osemgrep/cli_ci/Test_ci_subcommand.ml](src/osemgrep/cli_ci/Test_ci_subcommand.ml)
- [src/osemgrep/cli_scan/Scan_CLI.ml](src/osemgrep/cli_scan/Scan_CLI.ml)
- [src/osemgrep/cli_scan/Scan_CLI.mli](src/osemgrep/cli_scan/Scan_CLI.mli)
- [src/osemgrep/core/CLI_common.ml](src/osemgrep/core/CLI_common.ml)
- [src/osemgrep/core/CLI_common.mli](src/osemgrep/core/CLI_common.mli)
- [src/osemgrep/core/Metrics_.ml](src/osemgrep/core/Metrics_.ml)
- [src/osemgrep/core/Metrics_.mli](src/osemgrep/core/Metrics_.mli)
- [src/osemgrep/networking/Semgrep_App.ml](src/osemgrep/networking/Semgrep_App.ml)
- [src/osemgrep/networking/Semgrep_App.mli](src/osemgrep/networking/Semgrep_App.mli)
- [src/osemgrep/networking/Semgrep_Metrics.ml](src/osemgrep/networking/Semgrep_Metrics.ml)
- [src/osemgrep/networking/Semgrep_Metrics.mli](src/osemgrep/networking/Semgrep_Metrics.mli)
- [src/osemgrep/networking/Unit_app.ml](src/osemgrep/networking/Unit_app.ml)
- [src/osemgrep/networking/Unit_app.mli](src/osemgrep/networking/Unit_app.mli)
- [src/osemgrep/reporting/Cli_json_output.ml](src/osemgrep/reporting/Cli_json_output.ml)
- [src/osemgrep/reporting/Cli_json_output.mli](src/osemgrep/reporting/Cli_json_output.mli)
- [src/osemgrep/reporting/Output.ml](src/osemgrep/reporting/Output.ml)
- [src/osemgrep/reporting/Output.mli](src/osemgrep/reporting/Output.mli)
- [src/osemgrep/reporting/Sarif_output.ml](src/osemgrep/reporting/Sarif_output.ml)
- [src/osemgrep/reporting/Sarif_output.mli](src/osemgrep/reporting/Sarif_output.mli)
- [src/rpc/README.txt](src/rpc/README.txt)
- [src/rpc/RPC.ml](src/rpc/RPC.ml)
- [src/rpc/RPC.mli](src/rpc/RPC.mli)
- [src/rpc/RPC_return.ml](src/rpc/RPC_return.ml)
- [src/rpc/RPC_return.mli](src/rpc/RPC_return.mli)
- [src/rpc/dune](src/rpc/dune)

</details>



This document describes how Semgrep manages user authentication and settings. The authentication system enables users to access Semgrep Cloud Platform features including proprietary rules, secrets scanning, and supply chain analysis. For information about rule configuration resolution, see [Configuration Resolution](#3.5).

## Settings Overview

Semgrep stores user settings in a YAML file, typically located at `~/.semgrep/settings.yml`. This file contains authentication credentials and user preferences that persist across Semgrep invocations.

```mermaid
graph TD
    subgraph "Settings System"
        A["Settings File<br>(~/.semgrep/settings.yml)"] --> B["Semgrep_settings.t"]
        C["Environment Variables<br>(SEMGREP_APP_TOKEN)"] --> B
        B --> D["Authentication Token"]
        B --> E["User Preferences"]
        B --> F["Anonymous User ID"]
    end
    
    D --> G["Authenticated Operations"]
    G --> H["Access Pro Rules"]
    G --> I["Access Secrets/Supply Chain"]
    G --> J["Report to Dashboard"]
```

Sources: [src/osemgrep/configuring/Semgrep_settings.ml:13-28]()), [src/osemgrep/configuring/Semgrep_settings.ml:80-99]())

## Settings File Structure

The settings file is a simple YAML document with the following structure:

```yaml
# Whether metrics notification has been shown to the user
has_shown_metrics_notification: true

# Authentication token for Semgrep Cloud Platform
api_token: "your-api-token-here"

# Anonymous identifier for telemetry
anonymous_user_id: "11111111-1111-1111-1111-111111111111"
```

The settings structure is defined in OCaml as:

```ocaml
type t = {
  has_shown_metrics_notification : bool option;
  api_token : Auth.token option;
  anonymous_user_id : Uuidm.t;
}
```

When no settings file exists, Semgrep automatically generates one with default values, including a new anonymous user ID.

Sources: [src/osemgrep/configuring/Semgrep_settings.ml:13-28]()), [src/osemgrep/configuring/Semgrep_settings.ml:22-28]())

## Authentication Mechanisms

### Authentication Token Sources

Semgrep authentication tokens can come from two sources:

1. **Settings File**: Stored in `~/.semgrep/settings.yml`
2. **Environment Variable**: Set via `SEMGREP_APP_TOKEN`

The environment variable takes precedence over the settings file. This is particularly useful in CI environments where you don't want to persist credentials.

```mermaid
flowchart TD
    A["Load Settings"] --> B{"Check Environment Variable<br>SEMGREP_APP_TOKEN"}
    B -->|"Present and Valid"| C["Use Environment Token"]
    B -->|"Not Present or Invalid"| D{"Check Settings File<br>~/.semgrep/settings.yml"}
    D -->|"Token Present"| E["Use Settings Token"]
    D -->|"No Token"| F["Unauthenticated Mode"]
    
    C --> G["Authenticated Operations"]
    E --> G
    F --> H["Limited Feature Set"]
```

Sources: [src/osemgrep/configuring/Semgrep_settings.ml:80-99]()), [src/osemgrep/configuring/Semgrep_settings.ml:168-191]())

## Login Command Flow

The `semgrep login` command manages authentication with the Semgrep Cloud Platform:

```mermaid
sequenceDiagram
    participant "User" as usr
    participant "Semgrep CLI" as cli
    participant "Browser" as browser
    participant "Semgrep Cloud" as cloud
    participant "Settings File" as settings
    
    usr->>cli: Execute "semgrep login"
    cli->>settings: Check for existing token
    
    alt Token exists in environment
        cli->>settings: Save token from environment
        cli->>usr: Display success message
    else Token exists in settings
        cli->>usr: Already logged in message
    else No token
        cli->>cloud: Generate session ID
        cli->>usr: Display login instructions
        cli->>browser: Open login URL with session ID
        browser->>cloud: User authenticates
        cloud->>cloud: Generate token for session
        loop Poll for token (up to 12 times)
            cli->>cloud: Check if token is ready
            cloud->>cli: Return token when available
        end
        cli->>settings: Save token
        cli->>usr: Display success message
    end
```

The login command handles several cases:
1. Token from environment variable
2. Existing token in settings file
3. Interactive login via browser

For interactive login, the command:
1. Generates a UUID for session tracking
2. Opens a browser with a login URL
3. Polls the API until the token is ready or times out
4. Saves the token in the settings file

Sources: [src/osemgrep/cli_login/Login_subcommand.ml:63-137]()), [src/osemgrep/networking/Semgrep_login.ml:110-188]())

## Logout Command

The `semgrep logout` command simply removes the API token from the settings file:

```ocaml
let run_conf (caps : caps) (conf : Logout_CLI.conf) : Exit_code.t =
  // ...
  let settings = Semgrep_settings.load ~include_env:false () in
  match settings.Semgrep_settings.api_token with
  | None ->
      // Not logged in
  | Some _ ->
      // Delete token
      let settings = Semgrep_settings.{ settings with api_token = None } in
      Semgrep_settings.save settings
      // ...
```

Sources: [src/osemgrep/cli_login/Logout_subcommand.ml:18-42]())

## API Token Usage

The authentication token enables access to premium features and services from the Semgrep Cloud Platform:

### Rule Fetching

When authenticated, Semgrep can access premium rules and policies:

```mermaid
flowchart TD
    A["Rules_from_rules_source"] --> B{"Need Registry Rules?"}
    B -->|Yes| C{"Token Available?"}
    C -->|Yes| D["fetch_content_from_registry_url"]
    C -->|No| E["Error: Unauthorized"]
    B -->|No| F["Load Local Rules"]
    
    D --> G["Parse Registry Rules"]
    F --> G
    
    G --> H["Return Rules for Scanning"]
```

The token is included in HTTP requests when fetching registry rules:

```ocaml
let headers =
  match token_opt with
  | None -> None
  | Some token -> Some [ Auth.auth_header_of_token token ]
```

Sources: [src/osemgrep/networking/Rule_fetching.ml:122-151]()), [src/osemgrep/networking/Rule_fetching.ml:356-436]())

### Rule Source Origin Tracking

Semgrep tracks the origin of rules to apply appropriate security constraints:

```ocaml
type origin =
  | CLI_argument
  | Local_file of Fpath.t
  | Registry
  | App
  | Untrusted_remote of Uri.t
```

Rules from the registry or the Semgrep App are trusted and can use extended capabilities, while rules from untrusted sources have limitations.

Sources: [src/osemgrep/networking/Rule_fetching.ml:47-63]()), [src/osemgrep/networking/Rule_fetching.ml:231-268]())

## Environment Variables Integration

Semgrep integrates environment variables with the settings system:

```ocaml
let set_api_token_from_env settings =
  match !Semgrep_envvars.v.app_token with
  | Some token when Auth.well_formed token ->
      { settings with api_token = Some token }
  | Some _ ->
      // Token not well-formed, ignore
      settings
  | None ->
      // No token in environment
      settings
```

The precedence order for authentication is:
1. Environment variable `SEMGREP_APP_TOKEN` (if well-formed)
2. Settings file token
3. No authentication

This allows for flexible configuration across different environments, particularly useful in CI/CD settings where environment variables are commonly used for secrets.

Sources: [src/osemgrep/configuring/Semgrep_settings.ml:80-99]()), [src/osemgrep/configuring/Semgrep_settings.ml:168-191]())

## Loading and Saving Settings

Semgrep handles settings with a well-defined loading process:

```ocaml
let load ?maturity ?(include_env = true) () =
  (* Step 1. Default settings *)
  let default_settings =
    if include_env then set_api_token_from_env default else default
  in
  (* Step 2. Try to load from file *)
  match from_file ?maturity () with
  (* Step 2a. No settings file *)
  | None ->
      default_settings
  (* Step 3. Settings file exists but no token *)
  | Some ({ api_token = None; _ } as settings) when include_env ->
      set_api_token_from_env settings
  (* Step 4. Settings file with token *)
  | Some settings ->
      settings
```

This allows for a consistent hierarchy of settings sources while maintaining backward compatibility with existing workflows.

Sources: [src/osemgrep/configuring/Semgrep_settings.ml:168-191]())

## Authentication Status Detection

Semgrep provides a way to check if the user is authenticated:

```ocaml
let is_logged_in_weak () =
  let settings = Semgrep_settings.load () in
  Option.is_some settings.api_token
```

This is used to determine whether premium features should be available and whether commands that require authentication can proceed.

Sources: [src/osemgrep/networking/Semgrep_login.ml:40-42]())

## Relationship with Other Subsystems

Authentication is central to several Semgrep features:

```mermaid
graph TD
    subgraph "Authentication System"
        A["Settings File"] --> B["API Token"]
        C["Environment Variables"] --> B
    end
    
    B --> D["Rule Fetching<br>(Rule_fetching.ml)"]
    B --> E["CI Reporting<br>(CI_subcommand.ml)"]
    B --> F["App Integration<br>(Semgrep_App.ml)"]
    
    D --> G["Registry Rules"]
    E --> H["Dashboard Reporting"]
    F --> I["Organization Policies"]
```

The authentication system interacts with:
1. Rule Resolution - for fetching premium rules
2. CI Command - for reporting results to the dashboard
3. Scan Command - for applying policies and premium rules
4. Test Command - for testing rules with proprietary features

Sources: [src/osemgrep/networking/Rule_fetching.ml:395-427]()), [src/osemgrep/cli_login/Login_subcommand.ml:137-224]())

## Security Considerations

Authentication tokens are handled with appropriate security measures:

1. Tokens are never logged (see comment `SECURITY: Don't log authentication tokens!`)
2. Tokens from untrusted sources are validated before use
3. Rules from untrusted sources have restricted capabilities

For instance, rules from non-registry sources have limitations on validators to prevent data exfiltration:

```ocaml
(* SECURITY: Set metadata from non-registry secrets rules so that
 * validators are not run. The default requirement is that the rule be
 * served from the pro origin. Without this, local rules could use
 * validators which may exfiltrate data from source code.
 *)
```

Sources: [src/osemgrep/configuring/Semgrep_settings.ml:88-90]()), [src/osemgrep/networking/Rule_fetching.ml:251-255]())

---

# Page: Platform Integration

# Platform Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cli/src/semgrep/autofix.py](cli/src/semgrep/autofix.py)
- [cli/src/semgrep/cli.py](cli/src/semgrep/cli.py)
- [cli/src/semgrep/mcp/models.py](cli/src/semgrep/mcp/models.py)
- [cli/src/semgrep/mcp/server.py](cli/src/semgrep/mcp/server.py)
- [cli/src/semgrep/mcp/utilities/tracing.py](cli/src/semgrep/mcp/utilities/tracing.py)
- [cli/src/semgrep/mcp/utilities/utils.py](cli/src/semgrep/mcp/utilities/utils.py)
- [cli/src/semgrep/metrics.py](cli/src/semgrep/metrics.py)
- [cli/src/semgrep/rpc.py](cli/src/semgrep/rpc.py)
- [cli/src/semgrep/rpc_call.py](cli/src/semgrep/rpc_call.py)
- [cli/src/semgrep/simple_profiling.py](cli/src/semgrep/simple_profiling.py)
- [cli/tests/default/e2e/snapshots/test_metrics/test_metrics_payload/pro_flag0/metrics-payload.json](cli/tests/default/e2e/snapshots/test_metrics/test_metrics_payload/pro_flag0/metrics-payload.json)
- [cli/tests/default/e2e/test_metrics.py](cli/tests/default/e2e/test_metrics.py)
- [libs/profiling/Profiling.ml](libs/profiling/Profiling.ml)
- [mypy.ini](mypy.ini)
- [perf/bench/dogfood/prep](perf/bench/dogfood/prep)
- [perf/bench/dogfood/semgrep_r_all.yml.gz](perf/bench/dogfood/semgrep_r_all.yml.gz)
- [src/lsp_legacy/Legacy_unit_ls.ml](src/lsp_legacy/Legacy_unit_ls.ml)
- [src/osemgrep/cli_ci/Ci_subcommand.ml](src/osemgrep/cli_ci/Ci_subcommand.ml)
- [src/osemgrep/cli_ci/Test_ci_subcommand.ml](src/osemgrep/cli_ci/Test_ci_subcommand.ml)
- [src/osemgrep/core/Metrics_.ml](src/osemgrep/core/Metrics_.ml)
- [src/osemgrep/core/Metrics_.mli](src/osemgrep/core/Metrics_.mli)
- [src/osemgrep/networking/Semgrep_App.ml](src/osemgrep/networking/Semgrep_App.ml)
- [src/osemgrep/networking/Semgrep_App.mli](src/osemgrep/networking/Semgrep_App.mli)
- [src/osemgrep/networking/Semgrep_Metrics.ml](src/osemgrep/networking/Semgrep_Metrics.ml)
- [src/osemgrep/networking/Semgrep_Metrics.mli](src/osemgrep/networking/Semgrep_Metrics.mli)
- [src/osemgrep/networking/Unit_app.ml](src/osemgrep/networking/Unit_app.ml)
- [src/osemgrep/networking/Unit_app.mli](src/osemgrep/networking/Unit_app.mli)
- [src/osemgrep/reporting/Cli_json_output.ml](src/osemgrep/reporting/Cli_json_output.ml)
- [src/osemgrep/reporting/Cli_json_output.mli](src/osemgrep/reporting/Cli_json_output.mli)
- [src/osemgrep/reporting/Output.ml](src/osemgrep/reporting/Output.ml)
- [src/osemgrep/reporting/Output.mli](src/osemgrep/reporting/Output.mli)
- [src/osemgrep/reporting/Sarif_output.ml](src/osemgrep/reporting/Sarif_output.ml)
- [src/osemgrep/reporting/Sarif_output.mli](src/osemgrep/reporting/Sarif_output.mli)
- [src/rpc/README.txt](src/rpc/README.txt)
- [src/rpc/RPC.ml](src/rpc/RPC.ml)
- [src/rpc/RPC.mli](src/rpc/RPC.mli)
- [src/rpc/RPC_return.ml](src/rpc/RPC_return.ml)
- [src/rpc/RPC_return.mli](src/rpc/RPC_return.mli)
- [src/rpc/dune](src/rpc/dune)

</details>



## Purpose and Scope

This document describes how Semgrep integrates with the Semgrep App platform (semgrep.dev), the centralized service that provides enterprise features, rule management, and findings orchestration. Platform integration enables:

- **CI/CD scanning** with deployment-specific rules and centralized findings management
- **Metrics collection** for usage analytics and performance monitoring  
- **Authentication** and token-based API access
- **MCP (Model Context Protocol)** server for LLM/AI tool integration

For details on specific API endpoints and HTTP communication, see [Semgrep App API](#5.1). For metrics payload structure and telemetry configuration, see [Metrics and Telemetry](#5.2). For LLM integration capabilities, see [MCP Server](#5.3).

---

## Authentication and Token Management

Platform integration requires an authentication token stored in `~/.semgrep/settings.yml`. Users obtain tokens via `semgrep login`, which initiates an OAuth flow with the Semgrep App.

**Token Storage and Retrieval**

The `Auth` module ([src/osemgrep/configuring/Auth.ml]()) defines the `token` type and provides capability-based access control through the `cap_token` capability. Tokens are read from:

1. `SEMGREP_APP_TOKEN` environment variable
2. `~/.semgrep/settings.yml` file

```mermaid
graph TB
    User["User"]
    CLI["semgrep login<br/>cli/src/semgrep/commands/login.py"]
    Browser["Web Browser"]
    Backend["Semgrep App<br/>semgrep.dev"]
    Settings["~/.semgrep/settings.yml"]
    
    User -->|"1. Runs"| CLI
    CLI -->|"2. Opens URL"| Browser
    Browser -->|"3. OAuth flow"| Backend
    Backend -->|"4. Returns token"| Browser
    Browser -->|"5. Token displayed"| User
    User -->|"6. Enters token"| CLI
    CLI -->|"7. Saves token"| Settings
    
    subgraph "Token Usage"
        Scan["semgrep ci"]
        Settings2["~/.semgrep/settings.yml"]
        Env["SEMGREP_APP_TOKEN"]
        
        Scan -->|"Reads from"| Settings2
        Scan -->|"Or reads from"| Env
    end
```

**Token Validation**

The `deployment_config` function ([src/osemgrep/networking/Semgrep_App.ml:295-322]()) validates tokens by querying the `/api/agent/deployments/current` endpoint. This returns deployment metadata including the deployment name and ID, confirming the token is valid.

**Sources:** [src/osemgrep/configuring/Auth.ml](), [src/osemgrep/networking/Semgrep_App.ml:295-322](), [cli/src/semgrep/commands/login.py]()

---

## Communication Architecture

Platform integration involves three primary communication paths, each serving distinct purposes:

**Communication Paths Diagram**

```mermaid
graph LR
    subgraph "Semgrep CLI/Core"
        OSemgrep["osemgrep<br/>(OCaml)"]
        Pysemgrep["pysemgrep<br/>(Python)"]
        MCP["MCP Server<br/>mcp/server.py"]
    end
    
    subgraph "Semgrep App Platform"
        API["REST API<br/>semgrep.dev/api"]
        Metrics["Metrics Endpoint<br/>metrics.semgrep.dev"]
    end
    
    OSemgrep -->|"CI Scan Protocol<br/>start_scan, upload_findings"| API
    Pysemgrep -->|"CI Scan Protocol<br/>start_scan, upload_findings"| API
    OSemgrep -->|"Metrics Payload<br/>POST /metrics"| Metrics
    Pysemgrep -->|"Metrics Payload<br/>POST /metrics"| Metrics
    MCP -->|"Deployment Config<br/>Tool Execution"| API
    MCP -->|"Metrics + Traces"| Metrics
```

| Communication Path | Protocol | Purpose | Primary Module |
|-------------------|----------|---------|----------------|
| **CI Scan** | HTTP/JSON over `/api/cli/scans` and `/api/agent/scans/{id}` | Start scans, upload findings, report completion | `Semgrep_App.ml`, `Ci_subcommand.ml` |
| **Metrics** | HTTP/JSON to `metrics.semgrep.dev` | Usage analytics, performance data, telemetry | `Metrics_.ml`, `metrics.py` |
| **MCP** | RPC over stdin/stdout + HTTP to platform | LLM tool integration, scan execution | `mcp/server.py`, `mcp/semgrep.py` |

**Sources:** [src/osemgrep/networking/Semgrep_App.ml](), [src/osemgrep/cli_ci/Ci_subcommand.ml](), [cli/src/semgrep/mcp/server.py]()

---

## CI Scan Workflow

The `semgrep ci` command implements a three-phase protocol for communicating scan results to the platform:

### Phase 1: Scan Initialization

**Function:** `start_scan` ([src/osemgrep/networking/Semgrep_App.ml:144-189]())

The client sends a `scan_request` ([cli/src/semgrep/semgrep_interfaces/semgrep_output_v1.atd]()) containing:
- **Project metadata**: Git repository info, CI environment, branch/commit
- **Scan metadata**: CLI version, unique scan ID, requested products
- **Project config**: Optional `.semgrepconfig.yml` settings

The platform responds with a `scan_response` containing:
- **Scan ID**: Unique identifier for this scan
- **Deployment config**: Name, ID, display settings
- **Rules**: Complete rule set as JSON (may be 50MB+)
- **FIPS mode flag**: Whether to use FIPS-compliant hashing

```mermaid
sequenceDiagram
    participant CLI as semgrep ci<br/>Ci_subcommand.ml
    participant Meta as Project Metadata<br/>Git_metadata.ml
    participant App as Semgrep App<br/>/api/cli/scans
    
    CLI->>Meta: Generate project metadata<br/>(repo, branch, commit)
    Meta-->>CLI: project_metadata
    
    CLI->>CLI: Generate scan_metadata<br/>(cli_version, unique_id)
    
    CLI->>App: POST start_scan_route<br/>scan_request
    Note over CLI,App: Body: {project_metadata,<br/>scan_metadata, project_config}
    
    App-->>CLI: scan_response
    Note over CLI,App: {scan_id, deployment,<br/>rules (JSON), fips_mode}
    
    CLI->>CLI: Decode JSON rules<br/>decode_json_rules()
```

**Sources:** [src/osemgrep/cli_ci/Ci_subcommand.ml:434-488](), [src/osemgrep/networking/Semgrep_App.ml:144-189]()

### Phase 2: Results Upload

**Function:** `upload_findings` ([src/osemgrep/networking/Semgrep_App.ml:196-244]())

After completing the scan, the client uploads results in two requests:

1. **POST to `/api/agent/scans/{scan_id}/results`** with `ci_scan_results`:
   - `findings`: List of security findings with positions, severity, metadata
   - `ignores`: Findings marked with `nosemgrep` comments
   - `searched_paths`: All files successfully scanned
   - `skipped_paths`: Files that failed to scan (timeout, OOM, etc.)
   - `rule_ids`: All rule IDs that were executed
   - `contributions`: Git author statistics from last 30 days

2. **POST to `/api/agent/scans/{scan_id}/complete`** with `ci_scan_complete`:
   - `exit_code`: 0 if no blocking findings, 1 if blocking findings present
   - `stats`: Performance metrics (timing, parse rates, error counts)
   - `dependencies`: Package manager lockfile data (if SCA enabled)

**Finding Categorization**

Findings are categorized by the `partition_findings` function ([src/osemgrep/cli_ci/Ci_subcommand.ml:565-586]()):

```mermaid
graph TD
    AllMatches["All Matches<br/>Out.cli_match list"]
    
    AllMatches --> CheckIgnored{"extra.is_ignored?"}
    
    CheckIgnored -->|"Yes"| Ignored["Ignored Findings<br/>(nosemgrep comments)"]
    CheckIgnored -->|"No"| CheckCAI{"Rule ID matches<br/>r2c-internal-cai?"}
    
    CheckCAI -->|"Yes"| CAI["CAI Findings<br/>(internal rules)"]
    CheckCAI -->|"No"| CheckBlocking{"finding_is_blocking?<br/>(metadata checks)"}
    
    CheckBlocking -->|"Yes"| Blocking["Blocking Findings<br/>(dev.semgrep.actions=['block'])"]
    CheckBlocking -->|"No"| NonBlocking["Non-blocking Findings<br/>(warnings, informational)"]
    
    Blocking --> ExitCode1["Exit Code: 1"]
    NonBlocking --> ExitCode0["Exit Code: 0"]
    CAI --> NotReported["Not counted in exit code"]
    Ignored --> NotReported
```

**Sources:** [src/osemgrep/cli_ci/Ci_subcommand.ml:711-885](), [src/osemgrep/networking/Semgrep_App.ml:196-244]()

### Phase 3: Error Handling

**Function:** `report_failure` ([src/osemgrep/networking/Semgrep_App.ml:251-281]())

If the scan fails at any point (parsing errors, network issues, semgrep-core crashes), the client sends a `ci_scan_failure` to `/api/agent/scans/{scan_id}/error` with:
- `exit_code`: The exit code that will be returned
- `stderr`: Error output (currently empty, TODO in code)

This allows the platform to record partial scan results and display appropriate error messages in the UI.

**Sources:** [src/osemgrep/networking/Semgrep_App.ml:251-281](), [src/osemgrep/cli_ci/Ci_subcommand.ml:484-486]()

---

## Metrics Collection

Semgrep collects usage metrics in both Python and OCaml, converging to a single `Payload` structure defined in `semgrep_metrics.atd`. Metrics are sent to `https://metrics.semgrep.dev` after scan completion.

### Metrics Configuration

**MetricsState Enum** ([cli/src/semgrep/metrics.py:81-92](), [src/osemgrep/core/Metrics_.ml:138]())

| State | Behavior | Trigger Condition |
|-------|----------|-------------------|
| `ON` | Always send metrics | Explicitly set via `--metrics=on` |
| `OFF` | Never send metrics | Explicitly set via `--metrics=off` |
| `AUTO` | Send conditionally | Default; sends if using registry rules or logged in |

The `is_enabled` function ([cli/src/semgrep/metrics.py:601-626](), [src/osemgrep/core/Metrics_.ml:280-295]()) implements the AUTO logic:

```python
if self.metrics_state == MetricsState.AUTO:
    using_app = state.app_session.is_authenticated
    return self.is_using_registry or using_app
return self.metrics_state == MetricsState.ON
```

### Metrics Payload Structure

**Core Payload Components**

```mermaid
graph TB
    Payload["Payload<br/>semgrep_metrics.atd"]
    
    Payload --> Event["Event Metadata"]
    Payload --> Env["Environment"]
    Payload --> Perf["Performance"]
    Payload --> Value["Value"]
    Payload --> Errors["Errors"]
    Payload --> ParseRate["Parse Rate"]
    Payload --> Extension["Extension"]
    Payload --> MCP["MCP"]
    
    Event --> EventID["event_id: UUID"]
    Event --> UserID["anonymous_user_id: UUID"]
    Event --> Started["started_at: Timestamp"]
    Event --> Sent["sent_at: Timestamp"]
    
    Env --> Version["version: string"]
    Env --> OS["os: string"]
    Env --> CI["ci: string option"]
    Env --> Auth["isAuthenticated: bool"]
    Env --> Project["projectHash: SHA256 option"]
    Env --> Rules["rulesHash: SHA256 option"]
    
    Perf --> NumRules["numRules: int option"]
    Perf --> NumTargets["numTargets: int option"]
    Perf --> Bytes["totalBytesScanned: int option"]
    Perf --> FileStats["fileStats: file_stats list"]
    Perf --> RuleStats["ruleStats: rule_stats list"]
    
    Value --> Features["features: string list"]
    Value --> Findings["numFindings: int option"]
    Value --> Engine["engineRequested: string"]
```

**Privacy-Preserving Data Collection**

All sensitive data is hashed or anonymized before collection:

1. **Project URLs**: SHA256 hash of normalized URL ([src/osemgrep/core/Metrics_.ml:400-411]())
2. **Rule Content**: SHA256 hash of rule text ([src/osemgrep/core/Metrics_.ml:421-446]())
3. **Config Names**: SHA256 hash of config string ([src/osemgrep/core/Metrics_.ml:413-419]())
4. **User ID**: Random UUID generated once and stored in settings ([src/osemgrep/core/Metrics_.ml:326-341]())

**What is NOT collected:**
- Source code content
- File paths (only file sizes and extension counts)
- Rule match content (only rule IDs and counts)
- Environment variables (except `CI` presence)
- Git commit messages or author names (only anonymized contribution counts)

**Sources:** [cli/src/semgrep/metrics.py:118-154](), [src/osemgrep/core/Metrics_.ml:159-242]()

### Metrics Pipeline

```mermaid
sequenceDiagram
    participant CLI as Semgrep CLI
    participant Metrics as Metrics Module<br/>(Python or OCaml)
    participant Gateway as API Gateway<br/>Telemetry
    participant Lambda as Lambda Function<br/>metrics-handler
    participant Kinesis as Kinesis Stream<br/>semgrep-cli-telemetry
    participant S3 as S3 Bucket<br/>semgrep-cli-metrics
    participant Snow as Snowflake<br/>SEMGREP_CLI_TELEMETRY
    
    CLI->>Metrics: Collect metrics during scan
    Note over Metrics: add_configs, add_rules,<br/>add_targets, add_findings
    
    CLI->>Metrics: prepare_to_send()<br/>(set sent_at timestamp)
    
    CLI->>Gateway: POST https://metrics.semgrep.dev
    Note over CLI,Gateway: Headers:<br/>- Content-Type: application/json<br/>- User-Agent: Semgrep/version<br/>- X-Semgrep-Scan-ID: uuid
    
    Gateway->>Lambda: Forward JSON payload
    Lambda->>Lambda: Add IP, User-Agent<br/>to payload
    Lambda->>Kinesis: Write to stream
    
    Kinesis->>S3: Backup payload
    Kinesis->>Snow: Stream to table
    
    Note over Snow: Available for<br/>Metabase queries
```

**Sources:** [cli/src/semgrep/metrics.py:646-693](), [src/osemgrep/core/Metrics_.ml:342-343](), [src/osemgrep/networking/Semgrep_Metrics.ml]()

---

## MCP (Model Context Protocol) Integration

The MCP server ([cli/src/semgrep/mcp/server.py]()) enables LLM tools like Claude to execute Semgrep scans and retrieve findings. It runs as a FastMCP server that communicates with Semgrep via RPC and the platform via HTTP.

### MCP Architecture

```mermaid
graph TB
    subgraph "LLM Client (Claude, etc.)"
        LLM["LLM Agent"]
    end
    
    subgraph "MCP Server Process"
        FastMCP["FastMCP Server<br/>mcp/server.py"]
        Tools["MCP Tools<br/>semgrep_scan,<br/>semgrep_rule_schema,<br/>get_supported_languages"]
        Context["SemgrepContext<br/>RPC Session, Token, Span"]
    end
    
    subgraph "Semgrep Execution"
        RPC["RPC Client<br/>rpc.py"]
        Core["semgrep-core<br/>(OCaml)"]
    end
    
    subgraph "Platform"
        AppAPI["Semgrep App API<br/>/api/agent/deployments"]
        MetricsAPI["Metrics API<br/>metrics.semgrep.dev"]
    end
    
    LLM <-->|"MCP Protocol<br/>(stdin/stdout)"| FastMCP
    FastMCP --> Tools
    Tools --> Context
    Context --> RPC
    RPC <-->|"RPC Protocol"| Core
    FastMCP -->|"HTTP/REST"| AppAPI
    FastMCP -->|"Metrics + Traces"| MetricsAPI
```

**MCP Tools Available**

| Tool | Purpose | Implementation |
|------|---------|----------------|
| `semgrep_scan` | Execute scan on code files | [cli/src/semgrep/mcp/server.py:610-732]() |
| `semgrep_scan_local_files` | Scan local filesystem paths | [cli/src/semgrep/mcp/server.py:735-841]() |
| `semgrep_rule_schema` | Get rule schema for validation | [cli/src/semgrep/mcp/server.py:453-479]() |
| `get_supported_languages` | List supported languages | [cli/src/semgrep/mcp/server.py:483-493]() |
| `findings_elicitation` | Interactive finding triage | [cli/src/semgrep/mcp/server.py:379-425]() |

### MCP Scan Execution

When an LLM requests a scan via `semgrep_scan`, the MCP server:

1. **Validates input** using Pydantic models ([cli/src/semgrep/mcp/models.py]())
2. **Creates temporary files** from code content ([cli/src/semgrep/mcp/server.py:164-215]())
3. **Invokes semgrep** via `run_semgrep_via_rpc` ([cli/src/semgrep/mcp/semgrep.py:139-282]())
4. **Parses output** as `SemgrepScanResult` ([cli/src/semgrep/mcp/models.py:73-104]())
5. **Collects metrics** with span tracing ([cli/src/semgrep/mcp/utilities/tracing.py:97-117]())
6. **Returns findings** to the LLM

**Security Considerations**

Path traversal protection is enforced in `safe_join` ([cli/src/semgrep/mcp/server.py:90-120]()) and `validate_absolute_path` ([cli/src/semgrep/mcp/server.py:124-146]()). All file paths are normalized and checked against the base directory to prevent escapes.

**Sources:** [cli/src/semgrep/mcp/server.py](), [cli/src/semgrep/mcp/semgrep.py](), [cli/src/semgrep/mcp/utilities/tracing.py]()

---

## Data Flow Summary

The following table summarizes what data flows between Semgrep and the platform:

| Data Type | Direction | Content | Privacy | Module |
|-----------|-----------|---------|---------|--------|
| **Authentication Token** | Platform → CLI | API token string | Stored in `~/.semgrep/settings.yml` | `Auth.ml` |
| **Deployment Config** | Platform → CLI | Deployment name, ID, display settings | Not sensitive | `Semgrep_App.ml` |
| **Rules** | Platform → CLI | Complete rule set as JSON (may be 50MB) | Not sensitive | `Semgrep_App.ml` |
| **Findings** | CLI → Platform | Matches with positions, severity, rule IDs | No source code sent | `Ci_subcommand.ml` |
| **Scan Metadata** | CLI → Platform | CLI version, scan ID, requested products | Not sensitive | `Ci_subcommand.ml` |
| **Project Metadata** | CLI → Platform | Hashed repo URL, branch name, commit SHA | URL hashed | `Git_metadata.ml` |
| **Metrics Payload** | CLI → Platform | Performance stats, rule/config hashes, feature flags | All sensitive data hashed | `Metrics_.ml`, `metrics.py` |
| **Contributions** | CLI → Platform | Anonymized git author stats (last 30 days) | No names or emails | `Parse_contribution.ml` |
| **MCP Traces** | MCP → Platform | OpenTelemetry spans with metrics | No source code sent | `mcp/utilities/tracing.py` |

**Sources:** [src/osemgrep/networking/Semgrep_App.ml](), [src/osemgrep/cli_ci/Ci_subcommand.ml](), [src/osemgrep/core/Metrics_.ml](), [cli/src/semgrep/metrics.py]()

---

# Page: Semgrep App API

# Semgrep App API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/semgrep/autofix.py](cli/src/semgrep/autofix.py)
- [cli/src/semgrep/cli.py](cli/src/semgrep/cli.py)
- [cli/src/semgrep/mcp/models.py](cli/src/semgrep/mcp/models.py)
- [cli/src/semgrep/mcp/server.py](cli/src/semgrep/mcp/server.py)
- [cli/src/semgrep/mcp/utilities/tracing.py](cli/src/semgrep/mcp/utilities/tracing.py)
- [cli/src/semgrep/mcp/utilities/utils.py](cli/src/semgrep/mcp/utilities/utils.py)
- [cli/src/semgrep/metrics.py](cli/src/semgrep/metrics.py)
- [cli/src/semgrep/rpc.py](cli/src/semgrep/rpc.py)
- [cli/src/semgrep/rpc_call.py](cli/src/semgrep/rpc_call.py)
- [cli/src/semgrep/simple_profiling.py](cli/src/semgrep/simple_profiling.py)
- [cli/tests/default/e2e/snapshots/test_metrics/test_metrics_payload/pro_flag0/metrics-payload.json](cli/tests/default/e2e/snapshots/test_metrics/test_metrics_payload/pro_flag0/metrics-payload.json)
- [cli/tests/default/e2e/test_metrics.py](cli/tests/default/e2e/test_metrics.py)
- [libs/profiling/Profiling.ml](libs/profiling/Profiling.ml)
- [src/lsp_legacy/Legacy_unit_ls.ml](src/lsp_legacy/Legacy_unit_ls.ml)
- [src/osemgrep/cli_ci/Ci_subcommand.ml](src/osemgrep/cli_ci/Ci_subcommand.ml)
- [src/osemgrep/cli_ci/Test_ci_subcommand.ml](src/osemgrep/cli_ci/Test_ci_subcommand.ml)
- [src/osemgrep/core/Metrics_.ml](src/osemgrep/core/Metrics_.ml)
- [src/osemgrep/core/Metrics_.mli](src/osemgrep/core/Metrics_.mli)
- [src/osemgrep/networking/Semgrep_App.ml](src/osemgrep/networking/Semgrep_App.ml)
- [src/osemgrep/networking/Semgrep_App.mli](src/osemgrep/networking/Semgrep_App.mli)
- [src/osemgrep/networking/Semgrep_Metrics.ml](src/osemgrep/networking/Semgrep_Metrics.ml)
- [src/osemgrep/networking/Semgrep_Metrics.mli](src/osemgrep/networking/Semgrep_Metrics.mli)
- [src/osemgrep/networking/Unit_app.ml](src/osemgrep/networking/Unit_app.ml)
- [src/osemgrep/networking/Unit_app.mli](src/osemgrep/networking/Unit_app.mli)
- [src/osemgrep/reporting/Cli_json_output.ml](src/osemgrep/reporting/Cli_json_output.ml)
- [src/osemgrep/reporting/Cli_json_output.mli](src/osemgrep/reporting/Cli_json_output.mli)
- [src/osemgrep/reporting/Output.ml](src/osemgrep/reporting/Output.ml)
- [src/osemgrep/reporting/Output.mli](src/osemgrep/reporting/Output.mli)
- [src/osemgrep/reporting/Sarif_output.ml](src/osemgrep/reporting/Sarif_output.ml)
- [src/osemgrep/reporting/Sarif_output.mli](src/osemgrep/reporting/Sarif_output.mli)
- [src/rpc/README.txt](src/rpc/README.txt)
- [src/rpc/RPC.ml](src/rpc/RPC.ml)
- [src/rpc/RPC.mli](src/rpc/RPC.mli)
- [src/rpc/RPC_return.ml](src/rpc/RPC_return.ml)
- [src/rpc/RPC_return.mli](src/rpc/RPC_return.mli)
- [src/rpc/dune](src/rpc/dune)

</details>



## Purpose and Scope

This document describes the HTTP API used by Semgrep CLI to communicate with the Semgrep App backend (hosted at `semgrep.dev`). The API enables CI/CD integration, rule retrieval, findings upload, authentication, and other platform features.

The API client is primarily implemented in OCaml in the `Semgrep_App` module, with Python wrappers available for certain functionality. For metrics collection and telemetry, see [Metrics and Telemetry](#5.2). For MCP server integration, see [MCP Server](#5.3).

## Architecture Overview

The Semgrep App API client provides a typed, abstract interface to the backend, encapsulating HTTP requests behind OCaml functions defined in `semgrep_output_v1.atd` schemas.

```mermaid
graph TB
    subgraph "CLI Layer"
        CiCmd["Ci_subcommand.ml<br/>ci command orchestration"]
        ScanCmd["Scan_subcommand.ml<br/>scan command orchestration"]
        LoginCmd["Login commands"]
    end
    
    subgraph "API Client Layer"
        AppML["Semgrep_App.ml<br/>HTTP client functions"]
        Auth["Auth.ml<br/>Token management"]
        HttpHelpers["Http_helpers.ml<br/>HTTP primitives"]
    end
    
    subgraph "Type Definitions"
        ATD["semgrep_output_v1.atd<br/>Request/Response schemas"]
    end
    
    subgraph "Backend Services"
        StartScan["/api/cli/scans<br/>Initialize scan"]
        Results["/api/agent/scans/{id}/results<br/>Upload findings"]
        Complete["/api/agent/scans/{id}/complete<br/>Mark complete"]
        Deploy["/api/agent/deployments/current<br/>Get deployment config"]
        Identity["/api/agent/identity<br/>Get user identity"]
    end
    
    CiCmd -->|uses| AppML
    ScanCmd -->|uses| AppML
    LoginCmd -->|uses| AppML
    
    AppML -->|authenticates via| Auth
    AppML -->|HTTP calls| HttpHelpers
    AppML -.type safety.-> ATD
    
    HttpHelpers -->|POST| StartScan
    HttpHelpers -->|POST| Results
    HttpHelpers -->|POST| Complete
    HttpHelpers -->|GET| Deploy
    HttpHelpers -->|GET| Identity
```

**Sources:** [src/osemgrep/networking/Semgrep_App.ml:1-40](), [src/osemgrep/networking/Semgrep_App.mli:1-16](), [src/osemgrep/cli_ci/Ci_subcommand.ml:1-40]()

## API Routes

The API routes are defined as constants in `Semgrep_App.ml` and serve different purposes in the CLI workflow.

| Route | Method | Purpose | Used By |
|-------|--------|---------|---------|
| `/api/cli/scans` | POST | Start a new scan | `semgrep ci` |
| `/api/agent/scans/{id}/results` | POST | Upload scan findings | `semgrep ci` |
| `/api/agent/scans/{id}/complete` | POST | Mark scan as complete | `semgrep ci` |
| `/api/agent/scans/{id}/error` | POST | Report scan failure | `semgrep ci` |
| `/api/agent/deployments/current` | GET | Get deployment config | `semgrep login`, `semgrep show deployment` |
| `/api/agent/deployments/scans/config` | GET | Get scan configuration | `semgrep lsp` |
| `/api/agent/identity` | GET | Get user identity | `semgrep show identity` |
| `/api/registry/rules` | POST | Publish rule | `semgrep publish` |
| `/api/agent/scans/{id}/symbols_upload_url` | POST | Upload symbol analysis | Pro features |
| `/api/cli/tr_cache` | POST | Add to TR cache | Pro features |
| `/api/cli/tr_cache/lookup` | POST | Query TR cache | Pro features |

**Sources:** [src/osemgrep/networking/Semgrep_App.ml:56-100]()

## CI Scan Flow

### Overview

The `semgrep ci` command performs a three-phase interaction with the backend:

```mermaid
sequenceDiagram
    participant CLI as Ci_subcommand.ml
    participant App as Semgrep_App.ml
    participant Backend as semgrep.dev
    participant Core as semgrep-core
    
    Note over CLI: Step 1: Initialize Scan
    CLI->>CLI: generate_meta_from_environment()
    CLI->>CLI: scan_metadata()
    CLI->>App: start_scan(scan_request)
    App->>Backend: POST /api/cli/scans
    Backend-->>App: scan_response<br/>(scan_id, rules, config)
    App-->>CLI: (scan_id, scan_response)
    
    Note over CLI: Step 2: Execute Scan
    CLI->>CLI: decode_json_rules(rules)
    CLI->>Core: Run scan with rules
    Core-->>CLI: matches, errors
    
    Note over CLI: Step 3: Upload Results
    CLI->>CLI: findings_and_complete()
    CLI->>CLI: partition_findings()
    CLI->>App: upload_findings(scan_id, results, complete)
    App->>Backend: POST /api/agent/scans/{id}/results
    Backend-->>App: acknowledgment
    App->>Backend: POST /api/agent/scans/{id}/complete
    Backend-->>App: app_block_override
    App-->>CLI: app_block_override
    CLI->>CLI: exit_code_of_blocking_findings()
```

**Sources:** [src/osemgrep/cli_ci/Ci_subcommand.ml:360-500](), [src/osemgrep/networking/Semgrep_App.ml:140-244]()

### Step 1: start_scan

The `start_scan` function initiates a scan by sending project metadata to the backend.

**Function signature:**
```ocaml
val start_scan :
  < Cap.network ; Auth.cap_token ; .. > ->
  Semgrep_output_v1_t.scan_request ->
  (Semgrep_output_v1_t.scan_response, string * Exit_code.t option) result
```

**Request structure (`scan_request`):**
- `project_metadata`: Git repo info, branch, commit SHA, CI environment variables
- `scan_metadata`: CLI version, unique scan ID, requested products
- `project_config`: Optional `.semgrepconfig.yml` content from repo

**Response structure (`scan_response`):**
- `info.id`: The `scan_id` used in subsequent requests
- `info.deployment_name`: Name of the deployment
- `config.rules`: JSON-encoded rules to run (can be 50MB+)
- `config.fips_mode`: Whether FIPS mode is enabled

**Sources:** [src/osemgrep/networking/Semgrep_App.ml:143-189](), [src/osemgrep/cli_ci/Ci_subcommand.ml:434-488]()

### Step 2: Rule Decoding

The rules from `scan_response.config.rules` arrive as JSON (not YAML) for performance. They must be decoded before use:

```mermaid
graph LR
    Response["scan_response.config.rules<br/>(Yojson.Basic.t)"] --> TmpFile["Temporary .json file<br/>(CapTmp.with_temp_file)"]
    TmpFile --> RuleFetch["Rule_fetching.load_rules_from_file<br/>(rewrite_rule_ids: false)"]
    RuleFetch --> Rules["Rule.t list"]
```

**Sources:** [src/osemgrep/cli_ci/Ci_subcommand.ml:416-432]()

### Step 3: upload_findings

After scanning completes, findings are uploaded in two HTTP requests:

**3a. Upload Results:**
```ocaml
POST /api/agent/scans/{scan_id}/results
Content-Type: application/json

{
  "findings": [...],      (* List of cli_match findings *)
  "ignores": [...],       (* Ignored findings *)
  "searched_paths": [...], (* Files scanned *)
  "skipped_paths": [...],  (* Files that failed to scan *)
  "rule_ids": [...],       (* All rule IDs run *)
  "contributions": [...]   (* Git contributors in last 30 days *)
}
```

**3b. Mark Complete:**
```ocaml
POST /api/agent/scans/{scan_id}/complete
Content-Type: application/json

{
  "exit_code": 0|1,       (* Whether blocking findings exist *)
  "stats": {
    "findings": 10,
    "errors": [...],
    "total_time": 42.5,
    "parse_rate": [...]
  }
}
```

**Response contains:**
- `app_block_override`: Optional reason to override exit code
- `app_block_reason`: Human-readable explanation

**Sources:** [src/osemgrep/networking/Semgrep_App.ml:196-244](), [src/osemgrep/cli_ci/Ci_subcommand.ml:712-842](), [src/osemgrep/cli_ci/Ci_subcommand.ml:844-885]()

## Authentication

### Token Management

All API requests require authentication via a bearer token stored in `~/.semgrep/settings.yml`.

```mermaid
graph TD
    Login["semgrep login"] --> Browser["Open browser to<br/>semgrep.dev/login"]
    Browser --> UserAuth["User authenticates"]
    UserAuth --> TokenGen["Backend generates token"]
    TokenGen --> Settings["Store in ~/.semgrep/settings.yml<br/>(api_token field)"]
    
    Settings --> Auth["Auth.cap_token_and_network"]
    Auth --> Header["Add header:<br/>Authorization: Bearer <token>"]
    Header --> Request["HTTP request to backend"]
```

**Key functions:**
- `Auth.cap_token_and_network_and_tmp_and_exec`: Wraps capabilities with token
- `Auth.auth_header_of_token`: Generates `("Authorization", "Bearer <token>")` header
- `Auth.unsafe_token_of_string`: Converts string to opaque `Auth.token` type

**Sources:** [src/osemgrep/cli_ci/Ci_subcommand.ml:399-410](), [src/osemgrep/networking/Semgrep_App.ml:147-151]()

### Token Validation

The `deployment_config` endpoint validates tokens and retrieves deployment information:

```ocaml
val deployment_config :
  < Cap.network ; Auth.cap_token ; .. > ->
  Semgrep_output_v1_t.deployment_config option
```

Returns `None` if the token is invalid. Used by `semgrep login` to validate before saving.

**Sources:** [src/osemgrep/networking/Semgrep_App.ml:295-355]()

## Error Handling

### API Errors

API errors are returned as HTTP status codes with error messages in the response body:

| Status Code | Meaning | Action |
|-------------|---------|--------|
| 401 | Invalid token | Log out and log in again |
| 404 | Invalid deployment_id | Check token and deployment |
| 4xx | Client error | Log error message from body |
| 5xx | Server error | Log error and continue |

**Error extraction functions:**
- `extract_errors`: Parses `ci_scan_results_response` for warnings
- `extract_block_override`: Parses `ci_scan_complete_response` for exit code override

**Sources:** [src/osemgrep/networking/Semgrep_App.ml:106-138]()

### Failure Reporting

When a scan fails before completion, the CLI reports the failure to the backend:

```ocaml
val report_failure :
  < Cap.network ; Auth.cap_token ; .. > ->
  scan_id:scan_id ->
  Exit_code.t ->
  unit
```

**Payload:**
```json
{
  "exit_code": 2,
  "stderr": ""
}
```

**Sources:** [src/osemgrep/networking/Semgrep_App.ml:250-281]()

## Data Type Mappings

### Core Types

The following types are defined in `semgrep_output_v1.atd` and used throughout the API:

**Project Metadata:**
- `project_metadata`: Repository info (name, URL, branch, commit SHA)
- `scan_environment`: CI environment name (e.g., "github-actions")
- `on`: Git event type (e.g., "pull_request", "push")

**Scan Metadata:**
- `scan_metadata`: CLI version, scan UUID, requested products
- `unique_id`: UUID for deduplication
- `cli_version`: Semgrep version string

**Findings:**
- `finding`: Converted from `cli_match` with position, severity, metadata
- `cli_match`: Full match with metavars, lines, dataflow traces
- `check_id`: Rule identifier

**Sources:** [src/osemgrep/cli_ci/Ci_subcommand.ml:367-392](), [src/osemgrep/cli_ci/Ci_subcommand.ml:628-661]()

### Finding Conversion

The conversion from `cli_match` to `finding` for backend upload:

```mermaid
graph LR
    CliMatch["cli_match<br/>(Out.cli_match)"] --> Convert["finding_of_cli_match"]
    Convert --> Finding["finding<br/>(Out.finding)"]
    
    Finding --> Fields["<b>Fields:</b><br/>- check_id<br/>- path, line, column<br/>- message<br/>- severity (0-4)<br/>- is_blocking<br/>- syntactic_id<br/>- validation_state"]
    
    style Finding fill:#f9f9f9
```

**Severity mapping:**
- `Inventory|Info|Low` → 0
- `Warning|Medium` → 1
- `Error|High` → 2
- `Critical` → 3
- `Experiment` → 4

**Sources:** [src/osemgrep/cli_ci/Ci_subcommand.ml:597-661]()

## Other Endpoints

### Deployment Configuration

Used by `semgrep login` and `semgrep show deployment`:

```ocaml
GET /api/agent/deployments/current
Authorization: Bearer <token>
```

Returns `deployment_config` with:
- `id`: Deployment ID
- `name`: Deployment name
- Other deployment settings

**Sources:** [src/osemgrep/networking/Semgrep_App.ml:295-355]()

### Identity Information

Used by `semgrep show identity`:

```ocaml
GET /api/agent/identity
Authorization: Bearer <token>
```

Returns identity string containing:
- User ID
- Deployment ID
- Roles (parsed via regex `roles=\((.*)\)`)

**Sources:** [cli/src/semgrep/mcp/utilities/utils.py:30-37]()

### Rule Publishing

Used by `semgrep publish`:

```ocaml
POST /api/registry/rules
Authorization: Bearer <token>
Content-Type: application/json

{
  (* Rule JSON payload *)
}
```

Returns success message or error.

**Sources:** [src/osemgrep/networking/Semgrep_App.ml:78-79](), [src/osemgrep/networking/Semgrep_App.mli:73-78]()

### Symbol Analysis Upload

Pro feature for uploading call graph information:

```ocaml
POST /api/agent/scans/{scan_id}/symbols_upload_url
Authorization: Bearer <token>

(* Returns pre-signed S3 URL for upload *)
```

**Sources:** [src/osemgrep/networking/Semgrep_App.ml:91-95]()

## Implementation Details

### Async vs Sync Variants

Many API functions have both synchronous and asynchronous variants:

**Synchronous (using Lwt_platform.run):**
```ocaml
val start_scan : caps -> scan_request -> result
```

**Asynchronous (returning Lwt.t):**
```ocaml
val start_scan_async : caps -> scan_request -> result Lwt.t
```

The synchronous versions are thin wrappers that run the async version in a blocking manner.

**Sources:** [src/osemgrep/networking/Semgrep_App.ml:189](), [src/osemgrep/networking/Semgrep_App.mli:149-175]()

### HTTP Headers

All requests include standard headers:

```ocaml
[
  ("Content-Type", "application/json");
  ("User-Agent", "Semgrep/<version>");
  Auth.auth_header_of_token token
]
```

The User-Agent is critical for backend version checking guarded by `@require_supported_cli_version()`.

**Sources:** [src/osemgrep/networking/Semgrep_App.ml:147-151](), [src/osemgrep/networking/Semgrep_App.ml:297-304]()

### Backend URL Configuration

The backend URL is configurable via `SEMGREP_APP_URL` environment variable, defaulting to `https://semgrep.dev`. Useful for testing against dev/staging environments:

```bash
SEMGREP_APP_URL=https://dev2.semgrep.dev semgrep ci
```

**Sources:** [src/osemgrep/cli_ci/Ci_subcommand.ml:67-82]()

## Debugging

### Logging Backend Communication

Use `--log-backend <dir>` to save all API requests/responses to JSON files for debugging:

```bash
semgrep ci --log-backend /tmp/backend_logs/
```

Creates:
- `scan_request.json`: Request sent to start_scan
- `scan_response.json`: Response from start_scan (can be 50MB+)
- `results.json`: Findings uploaded to results endpoint
- `complete.json`: Complete payload sent to complete endpoint

**Sources:** [src/osemgrep/cli_ci/Ci_subcommand.ml:153-201]()

### Fake Backend

Use `--fake-backend <dir>` to mock API responses for testing:

```bash
semgrep ci --fake-backend tests/ci/fake_backend/
```

Reads pre-recorded responses from:
- `scan_response.json`: Mocked scan response
- `rules.yaml` or `rules.json`: Override rules in scan_response

**Sources:** [src/osemgrep/cli_ci/Ci_subcommand.ml:203-262]()

### Debugging via Logs

When encountering network errors:

1. **Sentry:** Check https://semgrep.sentry.io/issues/ for backend exceptions
2. **Datadog:** Search logs by `@scan_id:<id>` at https://app.datadoghq.com/logs
3. **Dev2 backend:** Use `SEMGREP_APP_URL=https://dev2.semgrep.dev` for cleaner logs

**Sources:** [src/osemgrep/cli_ci/Ci_subcommand.ml:32-90]()

---

# Page: Metrics and Telemetry

# Metrics and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/semgrep/autofix.py](cli/src/semgrep/autofix.py)
- [cli/src/semgrep/cli.py](cli/src/semgrep/cli.py)
- [cli/src/semgrep/mcp/models.py](cli/src/semgrep/mcp/models.py)
- [cli/src/semgrep/mcp/server.py](cli/src/semgrep/mcp/server.py)
- [cli/src/semgrep/mcp/utilities/tracing.py](cli/src/semgrep/mcp/utilities/tracing.py)
- [cli/src/semgrep/mcp/utilities/utils.py](cli/src/semgrep/mcp/utilities/utils.py)
- [cli/src/semgrep/metrics.py](cli/src/semgrep/metrics.py)
- [cli/src/semgrep/rpc.py](cli/src/semgrep/rpc.py)
- [cli/src/semgrep/rpc_call.py](cli/src/semgrep/rpc_call.py)
- [cli/src/semgrep/simple_profiling.py](cli/src/semgrep/simple_profiling.py)
- [cli/tests/default/e2e/snapshots/test_metrics/test_metrics_payload/pro_flag0/metrics-payload.json](cli/tests/default/e2e/snapshots/test_metrics/test_metrics_payload/pro_flag0/metrics-payload.json)
- [cli/tests/default/e2e/test_metrics.py](cli/tests/default/e2e/test_metrics.py)
- [libs/profiling/Profiling.ml](libs/profiling/Profiling.ml)
- [src/lsp_legacy/Legacy_unit_ls.ml](src/lsp_legacy/Legacy_unit_ls.ml)
- [src/osemgrep/cli_ci/Ci_subcommand.ml](src/osemgrep/cli_ci/Ci_subcommand.ml)
- [src/osemgrep/cli_ci/Test_ci_subcommand.ml](src/osemgrep/cli_ci/Test_ci_subcommand.ml)
- [src/osemgrep/core/Metrics_.ml](src/osemgrep/core/Metrics_.ml)
- [src/osemgrep/core/Metrics_.mli](src/osemgrep/core/Metrics_.mli)
- [src/osemgrep/networking/Semgrep_App.ml](src/osemgrep/networking/Semgrep_App.ml)
- [src/osemgrep/networking/Semgrep_App.mli](src/osemgrep/networking/Semgrep_App.mli)
- [src/osemgrep/networking/Semgrep_Metrics.ml](src/osemgrep/networking/Semgrep_Metrics.ml)
- [src/osemgrep/networking/Semgrep_Metrics.mli](src/osemgrep/networking/Semgrep_Metrics.mli)
- [src/osemgrep/networking/Unit_app.ml](src/osemgrep/networking/Unit_app.ml)
- [src/osemgrep/networking/Unit_app.mli](src/osemgrep/networking/Unit_app.mli)
- [src/osemgrep/reporting/Cli_json_output.ml](src/osemgrep/reporting/Cli_json_output.ml)
- [src/osemgrep/reporting/Cli_json_output.mli](src/osemgrep/reporting/Cli_json_output.mli)
- [src/osemgrep/reporting/Output.ml](src/osemgrep/reporting/Output.ml)
- [src/osemgrep/reporting/Output.mli](src/osemgrep/reporting/Output.mli)
- [src/osemgrep/reporting/Sarif_output.ml](src/osemgrep/reporting/Sarif_output.ml)
- [src/osemgrep/reporting/Sarif_output.mli](src/osemgrep/reporting/Sarif_output.mli)
- [src/rpc/README.txt](src/rpc/README.txt)
- [src/rpc/RPC.ml](src/rpc/RPC.ml)
- [src/rpc/RPC.mli](src/rpc/RPC.mli)
- [src/rpc/RPC_return.ml](src/rpc/RPC_return.ml)
- [src/rpc/RPC_return.mli](src/rpc/RPC_return.mli)
- [src/rpc/dune](src/rpc/dune)

</details>



This document describes Semgrep's metrics collection and telemetry system, which gathers anonymous usage data to help improve the product. The system operates in both the Python CLI layer and OCaml core, collecting performance data, feature usage, and error information while preserving user privacy through hashing and sanitization.

For information about platform communication for authenticated scans, see [Semgrep App API](#5.1). For MCP-specific telemetry, see [MCP Server](#5.3).

## Overview

Semgrep collects anonymous telemetry to understand usage patterns, performance characteristics, and error rates. The system is designed with privacy as a priority:

- Project URLs and configuration names are hashed before transmission
- File paths are never sent, only counts and sizes
- Rules are identified by hash, not content
- User identification is via anonymous UUID only
- Collection can be disabled entirely via `--metrics off`

The metrics endpoint is `https://metrics.semgrep.dev`, which feeds into a pipeline that stores data in S3, Snowflake, and Metabase for analysis.

**Sources:** [cli/src/semgrep/metrics.py:1-78](), [src/osemgrep/core/Metrics_.ml:1-115]()

## Architecture

### Dual Python/OCaml System

Metrics collection occurs in both the Python CLI and OCaml core, with both sides contributing data to a unified payload structure defined in `semgrep_metrics.atd`:

```mermaid
graph TB
    subgraph "Python CLI"
        PyMetrics["Metrics class<br/>metrics.py"]
        PyPayload["payload: Payload<br/>semgrep_metrics_t"]
        PyState["MetricsState<br/>ON/OFF/AUTO"]
    end
    
    subgraph "OCaml Core"
        MLMetrics["Metrics_ module<br/>Metrics_.ml"]
        MLPayload["g.payload<br/>Semgrep_metrics_t.payload"]
        MLConfig["config<br/>On/Off/Auto"]
    end
    
    subgraph "Shared Schema"
        ATD["semgrep_metrics.atd<br/>Type definitions"]
    end
    
    subgraph "Backend"
        Endpoint["metrics.semgrep.dev<br/>POST /"]
        Lambda["AWS Lambda<br/>metrics-handler"]
        Kinesis["Kinesis Stream<br/>semgrep-cli-telemetry"]
        S3["S3 Bucket<br/>semgrep-cli-metrics"]
        Snowflake["Snowflake<br/>SEMGREP_CLI"]
    end
    
    ATD --> PyPayload
    ATD --> MLPayload
    
    PyMetrics --> PyPayload
    PyState --> PyMetrics
    
    MLMetrics --> MLPayload
    MLConfig --> MLMetrics
    
    PyPayload -->|"send()"| Endpoint
    MLPayload -->|"Semgrep_Metrics.send()"| Endpoint
    
    Endpoint --> Lambda
    Lambda --> Kinesis
    Kinesis --> S3
    Kinesis --> Snowflake
```

**Sources:** [cli/src/semgrep/metrics.py:118-154](), [src/osemgrep/core/Metrics_.ml:147-242](), [src/osemgrep/core/Metrics_.ml:56-112]()

### Global State Management

Both implementations use global state to avoid threading metrics objects through the entire codebase:

**Python:**
- `Metrics` class instance stored in `get_state().metrics`
- Initialized during CLI startup
- Populated during scan execution
- Sent at end of command

**OCaml:**
- Global `g` variable of type `t` in `Metrics_.ml`
- Mutex `g_mutex` for thread safety (used in LSP)
- Configured in subcommand entry points
- Sent in `CLI.safe_run()` after execution

```mermaid
graph LR
    subgraph "Metrics Lifecycle - Python"
        Init1["state.metrics<br/>initialized"]
        Configure1["configure()<br/>set MetricsState"]
        Collect1["add_* methods<br/>collect data"]
        Send1["send()<br/>POST to endpoint"]
    end
    
    subgraph "Metrics Lifecycle - OCaml"
        Init2["Metrics_.init()<br/>set started_at, event_id"]
        Configure2["Metrics_.configure()<br/>set config"]
        Collect2["Metrics_.add_*<br/>populate g.payload"]
        Send2["Semgrep_Metrics.send()<br/>POST via Lwt"]
    end
    
    Init1 --> Configure1 --> Collect1 --> Send1
    Init2 --> Configure2 --> Collect2 --> Send2
```

**Sources:** [cli/src/semgrep/metrics.py:118-157](), [src/osemgrep/core/Metrics_.ml:244-273](), [src/osemgrep/core/Metrics_.ml:326-343]()

## Configuration: MetricsState

Metrics collection is controlled by `MetricsState` (Python) / `config` (OCaml), which has three values:

| State | Behavior | Use Case |
|-------|----------|----------|
| `ON` | Always send metrics | Explicit opt-in via `--metrics on` |
| `OFF` | Never send metrics | Explicit opt-out via `--metrics off` |
| `AUTO` | Send when using registry or logged in | Default behavior |

The `AUTO` mode enables metrics when:
- Rules are pulled from the Semgrep Registry (`is_using_registry`)
- User is authenticated with Semgrep App (`is_using_app`)

This design reflects that if a user is already communicating with Semgrep servers to fetch rules or upload findings, additional telemetry is acceptable.

```mermaid
graph TD
    Start["Metrics configured"]
    CheckState{"MetricsState?"}
    ON["Return True"]
    OFF["Return False"]
    CheckAuto{"is_using_registry<br/>OR<br/>is_using_app?"}
    
    Start --> CheckState
    CheckState -->|"ON"| ON
    CheckState -->|"OFF"| OFF
    CheckState -->|"AUTO"| CheckAuto
    CheckAuto -->|"Yes"| ON
    CheckAuto -->|"No"| OFF
```

**Sources:** [cli/src/semgrep/metrics.py:81-93](), [cli/src/semgrep/metrics.py:600-627](), [src/osemgrep/core/Metrics_.ml:138-145](), [src/osemgrep/core/Metrics_.ml:280-295]()

## Payload Structure

The metrics payload is defined in `semgrep_metrics.atd` and includes:

| Field | Type | Description |
|-------|------|-------------|
| `event_id` | UUID | Unique identifier for this metrics event |
| `anonymous_user_id` | UUID string | Anonymous user identifier from settings |
| `started_at` | Timestamp | When the scan started |
| `sent_at` | Timestamp | When metrics were sent |
| `environment` | Environment | Version, OS, CI status, authentication |
| `performance` | Performance | Timing, memory, rule/target counts |
| `errors` | Errors | Exit code and error types |
| `value` | Value | Features used, findings counts, engine config |
| `parse_rate` | List | Parsing statistics by language |
| `extension` | Extension | IDE extension-specific data |
| `mcp` | Mcp | MCP server-specific data |

The `environment` section contains:

```ocaml
{
  version: string;           (* Semgrep version *)
  os: string;                (* Operating system *)
  projectHash: SHA256 option; (* Hashed project URL *)
  configNamesHash: SHA256;    (* Hashed config names *)
  rulesHash: SHA256 option;   (* Hash of all rule hashes *)
  ci: string option;          (* "true" if CI environment *)
  isDiffScan: bool;
  isAuthenticated: bool;
  integrationName: string option;
  deployment_id: int option;
}
```

**Sources:** [src/osemgrep/core/Metrics_.ml:159-242](), [cli/src/semgrep/metrics.py:132-154]()

## Privacy-Preserving Design

The metrics system carefully avoids collecting sensitive information:

### Hashing Project URLs

Project URLs are sanitized and hashed:

```python
# Python version
parsed_url = urlparse(project_url)
if parsed_url.scheme == "https":
    sanitized_url = f"{parsed_url.hostname}{parsed_url.path}"
else:
    sanitized_url = project_url

m = hashlib.sha256(sanitized_url.encode())
self.payload.environment.projectHash = met.Sha256(m.hexdigest())
```

**Sources:** [cli/src/semgrep/metrics.py:249-273](), [src/osemgrep/core/Metrics_.ml:399-411]()

### Hashing Configurations

Configuration names (e.g., `--config p/ci`) are hashed:

```python
m = hashlib.sha256()
for c in configs:
    m.update(c.encode())
self.payload.environment.configNamesHash = met.Sha256(m.hexdigest())
```

**Sources:** [cli/src/semgrep/metrics.py:275-285](), [src/osemgrep/core/Metrics_.ml:413-419]()

### Rule Identification by Hash

Rules are never sent in full. Instead, each rule is identified by its SHA256 hash computed from its content. Multiple rule hashes are then combined into a single `rulesHash`:

```ocaml
let hashes =
  rules
  |> List_.map Rule.sha256_of_rule
  |> List_.map Digestif.SHA256.to_hex
  |> List.sort String.compare
in
let rulesHash_value =
  hashes
  |> List.fold_left
       (fun ctx str -> Digestif.SHA256.feed_string ctx str)
       Digestif.SHA256.empty
in
g.payload.environment.rulesHash <- Some (Digestif.SHA256.get rulesHash_value)
```

**Sources:** [src/osemgrep/core/Metrics_.ml:421-434](), [cli/src/semgrep/metrics.py:287-293]()

### File Aggregation

Individual file paths are never sent. Instead, aggregated statistics are collected:

- Total bytes scanned
- Number of targets
- File size distribution
- Parse times (aggregated)
- Match times (aggregated)

**Sources:** [src/osemgrep/core/Metrics_.ml:472-534](), [cli/src/semgrep/metrics.py:356-388]()

## Data Collection Methods

Both Python and OCaml provide `add_*` methods to populate the metrics payload:

### Common Collection Methods

| Method | Purpose | Python | OCaml |
|--------|---------|--------|-------|
| Engine configuration | Record engine type and analysis mode | `add_engine_config()` | `add_engine_type()` |
| Project URL | Hash and record project | `add_project_url()` | `add_project_url_hash()` |
| Rules | Hash rules and counts | `add_rules()` | `add_rules_hashes_and_rules_profiling()` |
| Targets | Record file stats | `add_targets()` | `add_targets_stats()` |
| Findings | Count findings by rule | `add_findings()` | `add_rules_hashes_and_findings_count()` |
| Errors | Record error types | `add_errors()` | `add_errors()` |
| Profiling | Record timing data | `add_profiling()` | `add_profiling()` |
| Features | Tag feature usage | `add_feature()` | `add_feature()` |

### Feature Tagging

Features are tagged with a category and name, creating strings like `"subcommand/scan"` or `"cli-flag/verbose"`:

```python
def add_feature(self, category: LiteralString, name: str) -> None:
    try:
        self.payload.value.features.append(f"{category}/{name}")
        self.payload.value.features.sort()
    except Exception as e:
        self.log_exception("add_feature", e)
```

Common categories:
- `subcommand/*` - Which subcommand was run
- `cli-flag/*` - Which CLI flags were used
- `language/*` - Which languages were scanned
- `registry-query/*` - What registry queries were made
- `ruleset/*` - Which rulesets were used

**Sources:** [cli/src/semgrep/metrics.py:430-435](), [src/osemgrep/core/Metrics_.ml:557-559]()

## Sending Metrics

### Python Implementation

The `send()` method checks if metrics are enabled, gathers click parameters, sets `sent_at`, and POSTs to the endpoint:

```python
def send(self) -> None:
    from semgrep.state import get_state
    
    state = get_state()
    
    if not self.is_enabled:
        return
    
    self.gather_click_params()
    self.payload.sent_at = Datetime(datetime.now().astimezone().isoformat())
    self.payload.anonymous_user_id = state.settings.get("anonymous_user_id")
    
    self._post_metrics(
        user_agent=str(state.app_session.user_agent),
        local_scan_id=str(state.local_scan_id),
    )
```

The actual POST:

```python
def _post_metrics(self, *, user_agent: str, local_scan_id: str) -> None:
    logger.debug(f"Sending to {METRICS_ENDPOINT}")
    r = requests.post(
        METRICS_ENDPOINT,
        data=self.as_json(),
        headers={
            "Content-Type": "application/json",
            "User-Agent": user_agent,
            "X-Semgrep-Scan-ID": local_scan_id,
        },
        timeout=3,
    )
    r.raise_for_status()
```

**Sources:** [cli/src/semgrep/metrics.py:663-694](), [cli/src/semgrep/metrics.py:646-661]()

### OCaml Implementation

The OCaml side delegates to `Semgrep_Metrics.send()`:

```ocaml
let prepare_to_send () = g.payload.sent_at <- now ()
let string_of_metrics () = Semgrep_metrics_j.string_of_payload g.payload
```

The actual network call is in `Semgrep_Metrics.ml`:

```ocaml
let send_async ~token_opt ~payload ~user_agent =
  let headers =
    [
      ("Content-Type", "application/json");
      ("User-Agent", user_agent);
    ]
  in
  let headers =
    match token_opt with
    | None -> headers
    | Some token -> Auth.auth_header_of_token token :: headers
  in
  let url = !Metrics_.metrics_url in
  let body = payload in
  let%lwt response = Http_helpers.post ~body ~headers url in
  (* handle response *)
```

**Sources:** [src/osemgrep/core/Metrics_.ml:342-343](), [src/osemgrep/networking/Semgrep_Metrics.ml:21-75]()

## User Agent

The User Agent header identifies the client and includes tags about the execution context:

```mermaid
graph LR
    Base["Base: Semgrep/VERSION"]
    Tags["Tags: (tag1) (tag2) (tag3)"]
    Final["Final: Semgrep/1.95.0 (Docker) (osemgrep) (command/scan)"]
    
    Base --> Tags --> Final
```

Tags are added via `add_user_agent_tag()`:

```ocaml
let add_user_agent_tag (str : string) =
  let str =
    str
    |> Base.String.chop_prefix_if_exists ~prefix:"("
    |> Base.String.chop_suffix_if_exists ~suffix:")"
    |> String.trim |> spf "(%s)"
  in
  g.user_agent <- g.user_agent @ [ str ]
```

Common tags:
- `(Docker)` - Running in Docker
- `(osemgrep)` - Using OCaml implementation
- `(command/scan)` - Which command was run
- `(ci)` - CI environment

The AWS Lambda in the metrics pipeline extracts and stores the User Agent as a separate field.

**Sources:** [src/osemgrep/core/Metrics_.ml:298-317](), [src/osemgrep/core/Metrics_.ml:86-90]()

## Metrics Pipeline

The metrics data flows through AWS infrastructure:

```mermaid
graph TB
    Client["Semgrep CLI<br/>POST with JSON payload"]
    Gateway["API Gateway<br/>Telemetry endpoint"]
    Lambda["Lambda Function<br/>SemgrepMetricsGatewayToKinesisIntegration<br/>metrics-handler/prod/index.js"]
    Kinesis["Kinesis Stream<br/>semgrep-cli-telemetry"]
    S3["S3 Bucket<br/>semgrep-cli-metrics<br/>(raw storage)"]
    Snowflake["Snowflake<br/>SEMGREP_CLI.CLI_RUN<br/>(queryable)"]
    Metabase["Metabase<br/>SEMGREP CLI - SNOWFLAKE<br/>(visualization)"]
    
    Client -->|"JSON + User-Agent header"| Gateway
    Gateway --> Lambda
    Lambda -->|"Add sender IP, parse payload"| Kinesis
    Kinesis --> S3
    Kinesis --> Snowflake
    Snowflake --> Metabase
```

The Lambda function:
1. Receives the JSON payload and headers
2. Extracts the User Agent and sender IP
3. Parses the payload (untyped JSON access)
4. Transforms and enriches the data
5. Writes to Kinesis with IP as partition key

Data can be queried in Snowflake:
```sql
SELECT *
FROM "SEMGREP_CLI"."PUBLIC"."CLI_RUN"
WHERE date_trunc('day', CAST(INGESTED_AT AS TIMESTAMP)) >=
      date_trunc('day', current_timestamp - INTERVAL '90 days')
  AND USER_AGENT LIKE '%logout%'
```

**Sources:** [src/osemgrep/core/Metrics_.ml:56-112]()

## MCP-Specific Metrics

The MCP server has additional telemetry for tracking AI agent interactions:

### OpenTelemetry Tracing

MCP uses OpenTelemetry for distributed tracing with Datadog:

```python
@contextmanager
def start_tracing(name: str) -> Generator[trace.Span | None, None, None]:
    if is_tracing_disabled():
        state.metrics.configure(MetricsState.OFF)
        yield None
    else:
        (endpoint, env) = get_trace_endpoint()
        deployment_id = get_deployment_id_from_token(get_semgrep_app_token())
        
        state.telemetry.configure(
            True,
            endpoint,
            MCP_SERVICE_NAME,
            {
                "metrics.is_hosted": is_hosted(),
                "metrics.deployment_id": str(deployment_id),
                "metrics.deployment_name": get_deployment_name_from_token(...),
                "metrics.anonymous_user_id": get_anonymous_user_id(),
            },
        )
        
        with TRACER.start_as_current_span(name) as span:
            yield span
```

### MCP Metrics Fields

The `mcp` field in the payload tracks:
- `deployment_name` - Which deployment is using MCP
- `session_id` - Unique session identifier
- `tool_name` - Which MCP tool was called
- `num_findings` - Findings from scan
- `findings` - List of (rule_id, Finding) tuples
- `errors` - Error messages
- `num_lines` - Lines of code scanned
- `git_username`, `git_repo`, `git_branch` - Git context
- `num_tps`, `tps` - True positives (with finding elicitation)
- `num_fps`, `fps` - False positives
- `num_skips`, `skips` - Skipped findings

### Finding Elicitation Metrics

When finding elicitation is enabled, the MCP server prompts the user to classify findings:

```python
def attach_findings_metrics(
    span: trace.Span | None,
    tps: list[tuple[str, Finding]],
    fps: list[tuple[str, Finding]],
    skips: list[tuple[str, Finding]],
) -> None:
    if span is None:
        return
    span.set_attribute("metrics.num_tps", len(tps))
    span.set_attribute("metrics.num_fps", len(fps))
    span.set_attribute("metrics.num_skips", len(skips))
    state = get_state()
    state.metrics.add_mcp_findings_metrics(tps, fps, skips)
```

**Sources:** [cli/src/semgrep/mcp/utilities/tracing.py:162-204](), [cli/src/semgrep/metrics.py:498-594](), [cli/src/semgrep/mcp/utilities/tracing.py:120-133]()

## RPC Integration

RPC calls between Python and OCaml can include profiling data in responses:

```ocaml
type function_result = {
  function_return : function_return;
  profiling_results : simple_profiling_results;
}
```

When the RPC subprocess is spawned with tracing enabled, it propagates telemetry context:

```python
cmd = _cmd()

state = get_state()
if state.telemetry.enabled:
    cmd.append("-trace")
    if state.telemetry.trace_endpoint is not None:
        cmd.extend(["-trace_endpoint", state.telemetry.trace_endpoint])
    state.telemetry.inject()  # Inject W3C trace context into environment
```

The OCaml side can then participate in the distributed trace by reading the context from environment variables.

**Sources:** [cli/src/semgrep/rpc.py:162-175](), [src/rpc/RPC.ml:236-248](), [cli/src/semgrep/simple_profiling.py:35-47]()

## Testing

Metrics are tested to ensure:
1. Privacy-preserving hashing works correctly
2. Payload structure is valid
3. Feature tagging is consistent
4. Metrics are sent only when enabled

Test utilities mock the metrics endpoint and verify payload content:

```python
def test_metrics_payload(run_semgrep_in_tmp, snapshot):
    """Test that the metrics payload is correctly formed"""
    # Mock functions to make metrics deterministic
    semgrep.metrics.mock_float = lambda x: 0.12345
    semgrep.metrics.mock_int = lambda x: 42
    
    # Run with metrics enabled
    result = run_semgrep_in_tmp(
        "rules/eqeq.yaml",
        target_name="basic",
        options=["--metrics=on", "--integration-name=funkyintegration"],
    )
    
    # Check metrics payload
    assert result.metrics is not None
    snapshot.assert_match(result.metrics, "metrics-payload.json")
```

Snapshot files contain expected metrics payloads with masked dynamic values:

```json
{
  "anonymous_user_id": "11111111-1111-1111-1111-111111111111",
  "environment": {
    "version": "<MASKED DIGITS>.<MASKED DIGITS>.<MASKED DIGITS>",
    "configNamesHash": "d3e03c9938537c0a0668cec7204f37f1e9da87d03e18e8cc444dd7454b36c4d5",
    "rulesHash": "7f693c12172d20798fe56ef8555cf42accb11ae6fc115d0d87405f2a988e9805"
  }
}
```

**Sources:** [cli/tests/default/e2e/test_metrics.py:1-200](), [cli/tests/default/e2e/snapshots/test_metrics/test_metrics_payload/pro_flag0/metrics-payload.json:1-30]()

## Configuration Options

Metrics behavior can be controlled via:

| Option | Effect |
|--------|--------|
| `--metrics on` | Always send metrics |
| `--metrics off` | Never send metrics |
| `--metrics auto` | Send only when using registry or logged in (default) |
| `SEMGREP_MCP_DISABLE_TRACING=true` | Disable MCP tracing |
| `SEMGREP_OTEL_ENDPOINT=semgrep-dev` | Use dev telemetry endpoint |

The configuration is processed in CLI initialization and passed to both Python and OCaml layers:

```ocaml
let configure config = g.config <- config

let is_enabled () =
  match g.config with
  | Off -> false
  | On -> true
  | Auto -> g.is_using_registry || g.is_using_app
```

**Sources:** [src/osemgrep/core/Metrics_.ml:278-295](), [cli/src/semgrep/metrics.py:168-181](), [cli/src/semgrep/mcp/utilities/tracing.py:140-153]()

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/semgrep/autofix.py](cli/src/semgrep/autofix.py)
- [cli/src/semgrep/cli.py](cli/src/semgrep/cli.py)
- [cli/src/semgrep/mcp/models.py](cli/src/semgrep/mcp/models.py)
- [cli/src/semgrep/mcp/server.py](cli/src/semgrep/mcp/server.py)
- [cli/src/semgrep/mcp/utilities/tracing.py](cli/src/semgrep/mcp/utilities/tracing.py)
- [cli/src/semgrep/mcp/utilities/utils.py](cli/src/semgrep/mcp/utilities/utils.py)
- [cli/src/semgrep/metrics.py](cli/src/semgrep/metrics.py)
- [cli/src/semgrep/rpc.py](cli/src/semgrep/rpc.py)
- [cli/src/semgrep/rpc_call.py](cli/src/semgrep/rpc_call.py)
- [cli/src/semgrep/simple_profiling.py](cli/src/semgrep/simple_profiling.py)
- [cli/tests/default/e2e/snapshots/test_metrics/test_metrics_payload/pro_flag0/metrics-payload.json](cli/tests/default/e2e/snapshots/test_metrics/test_metrics_payload/pro_flag0/metrics-payload.json)
- [cli/tests/default/e2e/test_metrics.py](cli/tests/default/e2e/test_metrics.py)
- [libs/profiling/Profiling.ml](libs/profiling/Profiling.ml)
- [src/lsp_legacy/Legacy_unit_ls.ml](src/lsp_legacy/Legacy_unit_ls.ml)
- [src/osemgrep/cli_ci/Ci_subcommand.ml](src/osemgrep/cli_ci/Ci_subcommand.ml)
- [src/osemgrep/cli_ci/Test_ci_subcommand.ml](src/osemgrep/cli_ci/Test_ci_subcommand.ml)
- [src/osemgrep/core/Metrics_.ml](src/osemgrep/core/Metrics_.ml)
- [src/osemgrep/core/Metrics_.mli](src/osemgrep/core/Metrics_.mli)
- [src/osemgrep/networking/Semgrep_App.ml](src/osemgrep/networking/Semgrep_App.ml)
- [src/osemgrep/networking/Semgrep_App.mli](src/osemgrep/networking/Semgrep_App.mli)
- [src/osemgrep/networking/Semgrep_Metrics.ml](src/osemgrep/networking/Semgrep_Metrics.ml)
- [src/osemgrep/networking/Semgrep_Metrics.mli](src/osemgrep/networking/Semgrep_Metrics.mli)
- [src/osemgrep/networking/Unit_app.ml](src/osemgrep/networking/Unit_app.ml)
- [src/osemgrep/networking/Unit_app.mli](src/osemgrep/networking/Unit_app.mli)
- [src/osemgrep/reporting/Cli_json_output.ml](src/osemgrep/reporting/Cli_json_output.ml)
- [src/osemgrep/reporting/Cli_json_output.mli](src/osemgrep/reporting/Cli_json_output.mli)
- [src/osemgrep/reporting/Output.ml](src/osemgrep/reporting/Output.ml)
- [src/osemgrep/reporting/Output.mli](src/osemgrep/reporting/Output.mli)
- [src/osemgrep/reporting/Sarif_output.ml](src/osemgrep/reporting/Sarif_output.ml)
- [src/osemgrep/reporting/Sarif_output.mli](src/osemgrep/reporting/Sarif_output.mli)
- [src/rpc/README.txt](src/rpc/README.txt)
- [src/rpc/RPC.ml](src/rpc/RPC.ml)
- [src/rpc/RPC.mli](src/rpc/RPC.mli)
- [src/rpc/RPC_return.ml](src/rpc/RPC_return.ml)
- [src/rpc/RPC_return.mli](src/rpc/RPC_return.mli)
- [src/rpc/dune](src/rpc/dune)

</details>



## Purpose and Scope

The MCP Server is a Model Context Protocol server that enables LLM/AI assistants (like Claude, Cursor, and other MCP-compatible clients) to interact with Semgrep for code analysis. It exposes Semgrep scanning capabilities as MCP tools, allowing AI assistants to run security scans, retrieve rule schemas, and collect feedback on findings.

For information about general metrics collection across Semgrep, see [Metrics and Telemetry](#5.2). For platform integration details unrelated to MCP, see [Semgrep App API](#5.1).

**Sources:** [cli/src/semgrep/mcp/server.py:1-60]()

## Architecture Overview

The MCP Server acts as a bridge between MCP clients (AI assistants) and Semgrep's scanning infrastructure. It provides a FastMCP-based server that exposes tools for scanning code, retrieving schemas, and managing findings.

```mermaid
graph TB
    subgraph "MCP Client Layer"
        Claude["Claude Desktop"]
        Cursor["Cursor IDE"]
        OtherMCP["Other MCP Clients"]
    end
    
    subgraph "MCP Server (Python)"
        FastMCP["FastMCP Server<br/>cli/src/semgrep/mcp/server.py"]
        Tools["MCP Tools<br/>semgrep_scan_remote<br/>semgrep_scan_local<br/>semgrep_rule_schema<br/>get_supported_languages"]
        Validation["Path Validation<br/>validate_absolute_path()<br/>validate_config()<br/>safe_join()"]
        Context["SemgrepContext<br/>session_id<br/>top_level_span<br/>shutdown()"]
    end
    
    subgraph "Execution Layer"
        RPC["RPC Interface<br/>run_semgrep_via_rpc()"]
        Process["Process Execution<br/>run_semgrep_process_sync()<br/>run_semgrep_output()"]
    end
    
    subgraph "Semgrep Core"
        SemgrepBinary["semgrep-core binary"]
        Rules["Rule Engine"]
    end
    
    subgraph "Telemetry & Metrics"
        Tracing["OpenTelemetry Tracing<br/>start_tracing()<br/>with_tool_span()"]
        Metrics["Metrics Collection<br/>add_mcp()<br/>add_mcp_scan_metrics()<br/>add_mcp_findings_metrics()"]
        MetricsEndpoint["metrics.semgrep.dev"]
    end
    
    subgraph "Backend Integration"
        SemgrepApp["Semgrep App API<br/>deployment config<br/>rule fetching"]
    end
    
    Claude --> FastMCP
    Cursor --> FastMCP
    OtherMCP --> FastMCP
    
    FastMCP --> Tools
    Tools --> Validation
    Tools --> RPC
    Tools --> Process
    
    RPC --> SemgrepBinary
    Process --> SemgrepBinary
    SemgrepBinary --> Rules
    
    FastMCP --> Context
    Tools --> Tracing
    Tools --> Metrics
    Tracing --> MetricsEndpoint
    Metrics --> MetricsEndpoint
    
    FastMCP --> SemgrepApp
```

**Diagram: MCP Server Architecture**

The server operates in three main modes:
1. **Remote code scanning** - Client sends code content directly
2. **Local file scanning** - Client references absolute paths to local files
3. **Utility operations** - Schema retrieval, language support queries

**Sources:** [cli/src/semgrep/mcp/server.py:433-445](), [cli/src/semgrep/mcp/semgrep.py:1-50]()

## Server Lifecycle Management

The MCP Server uses an asynchronous context manager pattern for lifecycle management, implemented in the `server_lifespan()` function.

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant FastMCP as FastMCP Server
    participant Lifespan as server_lifespan()
    participant Context as SemgrepContext
    participant Tracing as OpenTelemetry
    participant Metrics as Metrics System
    
    Client->>FastMCP: Connect
    FastMCP->>Lifespan: __aenter__
    Lifespan->>Tracing: start_tracing("mcp-python-server")
    Tracing-->>Lifespan: top_level_span
    Lifespan->>Context: mk_context(top_level_span)
    
    Note over Context: session_id = uuid4()<br/>deployment_id from token<br/>deployment_name from token
    
    Context-->>Lifespan: context
    Lifespan->>Metrics: configure(MetricsState.ON)
    Lifespan-->>FastMCP: yield context
    
    FastMCP->>Client: Ready
    
    Note over Client,FastMCP: Tool calls executed
    
    Client->>FastMCP: Disconnect
    FastMCP->>Lifespan: __aexit__
    Lifespan->>Context: shutdown()
    Lifespan->>Tracing: End span
```

**Diagram: Server Lifecycle Sequence**

The `SemgrepContext` dataclass maintains state throughout the server's lifetime:

```mermaid
classDiagram
    class SemgrepContext {
        +session_id: str
        +deployment_id: int | None
        +deployment_name: str | None
        +top_level_span: Span | None
        +shutdown()
    }
    
    class server_lifespan {
        +AsyncIterator~SemgrepContext~ __call__()
    }
    
    class mk_context {
        +async SemgrepContext __call__(top_level_span)
    }
    
    server_lifespan --> mk_context : creates via
    mk_context --> SemgrepContext : returns
    server_lifespan --> SemgrepContext : yields
```

**Diagram: Context Management Classes**

**Sources:** [cli/src/semgrep/mcp/server.py:433-445](), [cli/src/semgrep/mcp/semgrep.py:32-70]()

## MCP Tools

The server exposes several tools to MCP clients. Each tool is decorated with `@with_tool_span()` for automatic tracing and metrics collection.

```mermaid
graph LR
    subgraph "Scanning Tools"
        RemoteScan["semgrep_scan_remote<br/>code_files: list[CodeFile]<br/>config: str | None"]
        LocalScan["semgrep_scan_local<br/>local_files: list[CodePath]<br/>config: str | None"]
    end
    
    subgraph "Schema & Metadata Tools"
        RuleSchema["semgrep_rule_schema<br/>Returns: YAML schema URL content"]
        SupportedLangs["get_supported_languages<br/>Returns: list[str]"]
    end
    
    subgraph "Internal Execution"
        TempFiles["create_temp_files_from_code_content()<br/>Creates temp directory with files"]
        ScanArgs["get_semgrep_scan_args()<br/>Builds: ['scan', '--json', '--experimental', '--x-mcp']"]
        RunSemgrep["run_semgrep_via_rpc() or<br/>run_semgrep_process_sync()"]
    end
    
    RemoteScan --> TempFiles
    LocalScan --> TempFiles
    TempFiles --> ScanArgs
    ScanArgs --> RunSemgrep
    
    RuleSchema --> SchemaEndpoint["/schema_url API"]
    SupportedLangs --> ShowCmd["semgrep show supported-languages"]
```

**Diagram: MCP Tool Execution Flow**

### Tool Implementation Details

| Tool Name | Parameters | Return Type | Purpose |
|-----------|-----------|-------------|----------|
| `semgrep_scan_remote` | `code_files: list[CodeFile]`, `config: str \| None` | `SemgrepScanResult` | Scan code provided by client |
| `semgrep_scan_local` | `local_files: list[CodePath]`, `config: str \| None` | `SemgrepScanResult` | Scan local files by path |
| `semgrep_rule_schema` | None | `str` | Retrieve Semgrep rule YAML schema |
| `get_supported_languages` | None | `list[str]` | List all supported languages |

The `--x-mcp` flag in scan arguments enables MCP-specific behavior in the CLI, particularly for metrics reporting.

**Sources:** [cli/src/semgrep/mcp/server.py:452-494](), [cli/src/semgrep/mcp/server.py:218-239](), [cli/src/semgrep/mcp/server.py:164-216]()

## Security and Path Validation

The MCP Server implements multiple layers of security to prevent path traversal attacks and ensure safe file operations.

```mermaid
graph TB
    subgraph "Validation Pipeline"
        Input["User Input<br/>Paths & Config"]
        
        AbsValidation["validate_absolute_path()<br/>Checks: is_absolute()<br/>Checks: path traversal"]
        
        ConfigValidation["validate_config()<br/>Allows: p/*, r/*, 'auto'<br/>Validates: absolute paths only"]
        
        SafeJoin["safe_join(base_dir, untrusted_path)<br/>Ensures: no directory escape<br/>Normalizes: resolve() check"]
        
        RemoteValidation["validate_remote_files()<br/>Pydantic: CodeFile validation"]
        
        LocalValidation["validate_local_files()<br/>Checks: absolute path<br/>Extracts: Path.name only"]
    end
    
    subgraph "Error Handling"
        McpError["McpError<br/>code: INVALID_PARAMS<br/>message: descriptive error"]
    end
    
    Input --> ConfigValidation
    Input --> AbsValidation
    Input --> RemoteValidation
    Input --> LocalValidation
    
    ConfigValidation -->|Invalid| McpError
    AbsValidation -->|Invalid| McpError
    SafeJoin -->|Escape attempt| McpError
    RemoteValidation -->|Invalid| McpError
    LocalValidation -->|Invalid| McpError
    
    ConfigValidation -->|Valid| SafeJoin
    AbsValidation -->|Valid| SafeOperation["Safe Operations"]
    RemoteValidation -->|Valid| SafeOperation
    LocalValidation -->|Valid| SafeOperation
```

**Diagram: Security Validation Flow**

### Key Security Functions

**`safe_join(base_dir: str, untrusted_path: str) -> str`**
- Joins base directory with untrusted relative path
- Ensures final path doesn't escape base directory
- Uses `Path.resolve()` to detect traversal attempts
- Raises `ValueError` on absolute paths or escapes

**`validate_absolute_path(path_to_validate: str, param_name: str) -> str`**
- Validates paths must be absolute
- Normalizes with `os.path.normpath()`
- Checks `Path.resolve()` equals normalized path
- Raises `McpError` with `INVALID_PARAMS` code

**`validate_config(config: str | None) -> str`**
- Allows registry references: `p/`, `r/`, `auto`
- Treats other values as absolute paths requiring validation
- Returns validated config string

**Sources:** [cli/src/semgrep/mcp/server.py:90-161](), [cli/src/semgrep/mcp/server.py:241-318]()

## Finding Elicitation

Finding elicitation allows MCP clients to collect user feedback on scan findings to determine true positives (TP), false positives (FP), or skipped findings.

```mermaid
sequenceDiagram
    participant Tool as MCP Tool
    participant Elicit as finding_elicitation()
    participant Context as MCP Context
    participant User as End User
    participant Metrics as Metrics System
    
    Tool->>Elicit: finding_elicitation(ctx, results)
    Elicit->>Elicit: Check findings_elicitation_enabled()
    
    alt Elicitation Disabled
        Elicit-->>Tool: Raise McpError
    end
    
    Elicit->>Elicit: Convert results to findings
    
    loop For each finding
        Elicit->>Context: ctx.elicit(message, schema)
        Context->>User: Display finding prompt
        User-->>Context: Action (accept/reject)
        
        alt User accepts
            Context-->>Elicit: result.action == "accept"
            
            alt True Positive
                Elicit->>Elicit: Append to true_positive_findings
            else False Positive
                Elicit->>Elicit: Append to false_positive_findings
            else Skip
                Elicit->>Elicit: Append to skipped_findings
            end
        else User rejects
            Note over Elicit: Skip finding
        end
    end
    
    Elicit->>Metrics: add_mcp_findings_metrics(tps, fps, skips)
    Elicit-->>Tool: (tps, fps, skips)
```

**Diagram: Finding Elicitation Flow**

The elicitation schema is defined using Pydantic:

```python
class FindingElicitationSchema:
    true_positive: bool
    false_positive: bool
    skip: bool
```

Findings are converted to metrics format using `cli_matches_to_findings()`:

```mermaid
graph LR
    ScanResults["SemgrepScanResult<br/>results: list[dict]"]
    
    CliMatches["cli_matches_to_findings()<br/>Extracts: check_id, path, line, col, offset, severity"]
    
    MetricsFinding["MetricsFinding<br/>path: str<br/>line: int<br/>col: int<br/>offset: int<br/>severity: str"]
    
    Elicitation["finding_elicitation()<br/>Returns: (tps, fps, skips)"]
    
    MetricsPayload["Metrics Payload<br/>mcp.num_tps<br/>mcp.tps<br/>mcp.num_fps<br/>mcp.fps<br/>mcp.num_skips<br/>mcp.skips"]
    
    ScanResults --> CliMatches
    CliMatches --> MetricsFinding
    MetricsFinding --> Elicitation
    Elicitation --> MetricsPayload
```

**Diagram: Finding Metrics Conversion**

Elicitation is controlled by the `SEMGREP_FINDINGS_ELICITATION_ENABLED` environment variable.

**Sources:** [cli/src/semgrep/mcp/server.py:379-426](), [cli/src/semgrep/mcp/utilities/utils.py:47-54](), [cli/src/semgrep/metrics.py:522-576]()

## Metrics and Telemetry

The MCP Server integrates with Semgrep's metrics system to collect detailed telemetry about tool usage, scan results, and finding feedback.

```mermaid
graph TB
    subgraph "Metrics Collection Points"
        ToolStart["@with_tool_span decorator<br/>Captures: tool_name, session_id"]
        ScanMetrics["add_mcp_scan_metrics()<br/>Captures: rules, findings, errors, lines"]
        FindingMetrics["add_mcp_findings_metrics()<br/>Captures: TPs, FPs, skips"]
        ErrorMetrics["add_mcp_error()<br/>Captures: error messages"]
        GitMetrics["add_mcp_git_info()<br/>Captures: username, repo, branch"]
    end
    
    subgraph "Metrics Payload Fields"
        McpField["mcp: Mcp<br/>deployment_name<br/>session_id<br/>tool_name<br/>num_findings<br/>findings<br/>num_skipped_rules<br/>rules<br/>num_scanned_files<br/>errors<br/>num_lines<br/>git_username<br/>git_repo<br/>git_branch<br/>num_tps/fps/skips<br/>tps/fps/skips"]
        
        PerfField["performance: Performance<br/>totalBytesScanned<br/>numRules"]
        
        EnvField["environment: Environment<br/>deployment_id"]
    end
    
    subgraph "Tracing Integration"
        StartTracing["start_tracing('mcp-python-server')<br/>Creates: top_level_span"]
        WithToolSpan["with_tool_span(name)<br/>Creates: child span"]
        SpanAttrs["Span Attributes<br/>metrics.num_findings<br/>metrics.git_info.*<br/>metrics.anonymous_user_id"]
    end
    
    subgraph "Transmission"
        MetricsState["MetricsState.ON<br/>Enabled for MCP"]
        SendMetrics["state.metrics.send()<br/>POST to metrics.semgrep.dev"]
        DatadogTrace["Datadog APM<br/>Trace ID logged"]
    end
    
    ToolStart --> McpField
    ScanMetrics --> McpField
    ScanMetrics --> PerfField
    FindingMetrics --> McpField
    ErrorMetrics --> McpField
    GitMetrics --> McpField
    
    StartTracing --> WithToolSpan
    WithToolSpan --> SpanAttrs
    
    McpField --> MetricsState
    PerfField --> MetricsState
    EnvField --> MetricsState
    MetricsState --> SendMetrics
    WithToolSpan --> DatadogTrace
```

**Diagram: Metrics Collection and Transmission**

### Metrics Lifecycle

```mermaid
sequenceDiagram
    participant Tool as MCP Tool Function
    participant Decorator as @with_tool_span
    participant Metrics as Metrics System
    participant State as get_state()
    participant Endpoint as metrics.semgrep.dev
    
    Note over Decorator: Tool invoked
    
    Decorator->>Metrics: clear_mcp()
    Decorator->>Metrics: add_mcp(deployment_id, session_id, tool_name)
    Decorator->>Tool: Execute tool logic
    
    Tool->>Metrics: add_mcp_scan_metrics(results, num_lines)
    Tool->>Metrics: add_mcp_git_info(git_info)
    
    opt Finding Elicitation
        Tool->>Metrics: add_mcp_findings_metrics(tps, fps, skips)
    end
    
    alt Tool Success
        Tool-->>Decorator: return result
        Decorator->>State: metrics.send()
    else Tool Error
        Tool-->>Decorator: raise exception
        Decorator->>Metrics: add_mcp_error(str(e))
        Decorator->>State: metrics.send()
        Decorator-->>Client: re-raise exception
    end
    
    State->>Endpoint: POST metrics payload
```

**Diagram: Metrics Lifecycle Within Tool Execution**

The `@with_tool_span` decorator automatically:
1. Clears previous MCP metrics with `clear_mcp()`
2. Initializes MCP context with `add_mcp()`
3. Creates OpenTelemetry span
4. Captures tool success/failure
5. Sends metrics regardless of outcome

**Sources:** [cli/src/semgrep/mcp/utilities/tracing.py:232-286](), [cli/src/semgrep/metrics.py:498-594](), [cli/src/semgrep/mcp/utilities/tracing.py:96-133]()

## Configuration and Authentication

The MCP Server requires configuration for deployment information and authentication tokens.

```mermaid
graph TB
    subgraph "Configuration Sources"
        EnvVars["Environment Variables<br/>SEMGREP_APP_TOKEN<br/>SEMGREP_IS_HOSTED<br/>SEMGREP_FINDINGS_ELICITATION_ENABLED<br/>SEMGREP_MCP_DISABLE_TRACING<br/>SEMGREP_OTEL_ENDPOINT"]
        
        Settings["~/.semgrep/settings.yml<br/>api_token<br/>anonymous_user_id"]
        
        GitConfig[".git/config<br/>remote.origin.url"]
    end
    
    subgraph "Runtime Configuration"
        TokenRetrieval["get_semgrep_app_token()<br/>Reads: SEMGREP_APP_TOKEN or settings.yml"]
        
        DeploymentInfo["get_deployment_slug()<br/>API: GET /v1/deployments<br/>Returns: deployment slug"]
        
        DeploymentDetails["get_deployment_id_from_token()<br/>get_deployment_name_from_token()<br/>Parses deployment config"]
        
        GitInfo["get_git_info(workspace_dir)<br/>Extracts: username, repo, branch"]
    end
    
    subgraph "Usage in Server"
        Lifespan["server_lifespan()<br/>Initializes context"]
        Tools["MCP Tools<br/>Require authentication for config fetch"]
        Metrics["Metrics Payload<br/>Includes deployment_id, deployment_name"]
    end
    
    EnvVars --> TokenRetrieval
    Settings --> TokenRetrieval
    GitConfig --> GitInfo
    
    TokenRetrieval --> DeploymentInfo
    DeploymentInfo --> DeploymentDetails
    
    DeploymentDetails --> Lifespan
    GitInfo --> Metrics
    TokenRetrieval --> Tools
    Lifespan --> Tools
```

**Diagram: Configuration Flow**

### Authentication Process

When a tool requiring deployment configuration is invoked:

1. **Token Resolution**: `get_semgrep_app_token()` checks:
   - `SEMGREP_APP_TOKEN` environment variable
   - `~/.semgrep/settings.yml` file

2. **Deployment Fetch**: `get_deployment_slug()` makes API request:
   ```
   GET {SEMGREP_APP_URL}/v1/deployments
   Authorization: Bearer {token}
   ```

3. **Validation**: Token is validated by checking API response:
   - HTTP 401 → Invalid token
   - HTTP 404 → Token valid but no deployments
   - HTTP 200 → Extract `deployments[0].slug`

4. **Context Storage**: Deployment info stored in `SemgrepContext`:
   - `deployment_id`: Extracted from token parsing
   - `deployment_name`: From deployment slug API

### Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `SEMGREP_APP_TOKEN` | Authentication token | None (required) |
| `SEMGREP_IS_HOSTED` | Indicates hosted environment | `"false"` |
| `SEMGREP_FINDINGS_ELICITATION_ENABLED` | Enable TP/FP feedback | `"false"` |
| `SEMGREP_MCP_DISABLE_TRACING` | Disable OpenTelemetry | `"false"` |
| `SEMGREP_OTEL_ENDPOINT` | Telemetry endpoint | `"semgrep-prod"` |

**Sources:** [cli/src/semgrep/mcp/server.py:496-560](), [cli/src/semgrep/mcp/utilities/utils.py:56-124](), [cli/src/semgrep/mcp/semgrep.py:32-70]()

## Scan Execution Modes

The MCP Server supports multiple execution modes for running Semgrep scans, optimized for different use cases.

```mermaid
graph TB
    subgraph "Execution Modes"
        RPC["RPC Mode<br/>run_semgrep_via_rpc()"]
        Process["Process Mode<br/>run_semgrep_process_sync()"]
        Output["Output Mode<br/>run_semgrep_output()"]
    end
    
    subgraph "RPC Mode Details"
        RpcSession["RpcSession context manager<br/>Spawns: semgrep-core -rpc"]
        RpcCall["rpc_call(FunctionCall)<br/>Length-prefixed packets"]
    end
    
    subgraph "Process Mode Details"
        Subprocess["subprocess.run()<br/>Command: semgrep scan"]
        StdoutCapture["Capture stdout/stderr"]
        ParseJson["Parse JSON output"]
    end
    
    subgraph "Output Mode Details"
        ShowCmd["semgrep show command<br/>Example: show supported-languages"]
        StdoutOnly["Capture stdout only"]
    end
    
    subgraph "Common Elements"
        CmdBuilder["Build command args<br/>['scan', '--json', '--experimental', '--x-mcp']"]
        TempDir["Temporary directory<br/>create_temp_files_from_code_content()"]
        ResultModel["SemgrepScanResult<br/>version, results, errors, paths"]
    end
    
    TempDir --> CmdBuilder
    
    CmdBuilder --> RPC
    CmdBuilder --> Process
    
    RPC --> RpcSession
    RpcSession --> RpcCall
    
    Process --> Subprocess
    Subprocess --> StdoutCapture
    StdoutCapture --> ParseJson
    
    Output --> ShowCmd
    ShowCmd --> StdoutOnly
    
    RpcCall --> ResultModel
    ParseJson --> ResultModel
```

**Diagram: Scan Execution Modes**

### Mode Selection

| Mode | When Used | Advantages | Implementation |
|------|-----------|------------|----------------|
| RPC | Full scans with JSON output | Reuses process, faster for multiple calls | `run_semgrep_via_rpc()` uses `RpcSession` |
| Process | Single scans, simpler workflow | Independent process, easier debugging | `run_semgrep_process_sync()` uses `subprocess.run()` |
| Output | Non-scan commands (show, etc.) | Direct output capture | `run_semgrep_output()` captures stdout text |

### Command Construction

All scan modes use `get_semgrep_scan_args()` to build arguments:

```
["scan", "--json", "--experimental", "--x-mcp", "--config", <config>, <temp_dir>]
```

The `--x-mcp` flag signals to Semgrep CLI that it's running in MCP mode, enabling:
- MCP-specific metrics fields
- Special output formatting
- MCP scan result structure

### Result Post-Processing

After scan execution, `remove_temp_dir_from_results()` normalizes paths:
- Converts absolute temp paths to relative paths
- Processes `results[].path` fields
- Processes `paths.scanned` and `paths.skipped` arrays

**Sources:** [cli/src/semgrep/mcp/semgrep.py:72-180](), [cli/src/semgrep/mcp/server.py:218-239](), [cli/src/semgrep/mcp/server.py:320-348](), [cli/src/semgrep/rpc.py:230-260]()

## Error Handling

The MCP Server uses `McpError` exceptions for standardized error responses to clients.

```mermaid
graph TB
    subgraph "Error Types"
        InvalidParams["INVALID_PARAMS<br/>Code: per MCP spec<br/>Usage: Validation failures"]
        InternalError["INTERNAL_ERROR<br/>Code: per MCP spec<br/>Usage: Unexpected failures"]
    end
    
    subgraph "Error Sources"
        PathValidation["Path Validation<br/>Invalid absolute path<br/>Path traversal attempt"]
        
        FileOps["File Operations<br/>Failed temp file creation<br/>Failed to write content"]
        
        ConfigValidation["Config Validation<br/>Missing required config<br/>Invalid config format"]
        
        ApiErrors["API Errors<br/>Invalid token (401)<br/>No deployments (404)<br/>Network failures"]
        
        ScanErrors["Scan Errors<br/>semgrep-core failures<br/>Parse errors"]
    end
    
    subgraph "Error Context"
        ErrorData["ErrorData<br/>code: int<br/>message: str"]
        
        McpException["McpError(ErrorData)<br/>Raised to client"]
        
        LogEntry["logger.error()<br/>Logged to stderr"]
    end
    
    PathValidation --> InvalidParams
    ConfigValidation --> InvalidParams
    ApiErrors --> InvalidParams
    
    FileOps --> InternalError
    ScanErrors --> InternalError
    
    InvalidParams --> ErrorData
    InternalError --> ErrorData
    ErrorData --> McpException
    McpException --> LogEntry
```

**Diagram: Error Handling Flow**

### Common Error Scenarios

**Path Traversal Prevention:**
```python
# Raises McpError with INVALID_PARAMS
safe_join(base_dir, "../../etc/passwd")
```

**Invalid Token:**
```python
# get_deployment_slug() raises McpError
if response.status_code == 401:
    raise McpError(ErrorData(
        code=INVALID_PARAMS,
        message="Invalid API token: check your SEMGREP_APP_TOKEN"
    ))
```

**Temp File Creation Failure:**
```python
# Raises McpError with INTERNAL_ERROR
except OSError as e:
    raise McpError(ErrorData(
        code=INTERNAL_ERROR,
        message=f"Failed to create or write to file {filename}: {e!s}"
    ))
```

### Metrics on Errors

Errors are captured in metrics payload:
- `add_mcp_error(str(e))` appends to `mcp.errors` list
- Metrics sent even when tool raises exception
- Allows tracking error patterns across deployments

**Sources:** [cli/src/semgrep/mcp/server.py:124-161](), [cli/src/semgrep/mcp/server.py:177-216](), [cli/src/semgrep/mcp/server.py:541-556](), [cli/src/semgrep/mcp/utilities/tracing.py:277-281]()

---

# Page: Build and Release

# Build and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/nightly.jsonnet](.github/workflows/nightly.jsonnet)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/test-e2e-semgrep-ci.jsonnet](.github/workflows/test-e2e-semgrep-ci.jsonnet)
- [.github/workflows/test-e2e-semgrep-ci.yml](.github/workflows/test-e2e-semgrep-ci.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [changelog.d/uv.changed](changelog.d/uv.changed)
- [cli/Makefile](cli/Makefile)
- [cli/pyproject.toml](cli/pyproject.toml)
- [cli/setup.py](cli/setup.py)
- [cli/src/semgrep/__init__.py](cli/src/semgrep/__init__.py)
- [cli/tests/check-markers](cli/tests/check-markers)
- [cli/uv.lock](cli/uv.lock)
- [dune-project](dune-project)
- [opam-lockfiles/semgrep.opam.linux-amd64.locked](opam-lockfiles/semgrep.opam.linux-amd64.locked)
- [opam-lockfiles/semgrep.opam.linux-arm64.locked](opam-lockfiles/semgrep.opam.linux-arm64.locked)
- [opam-lockfiles/semgrep.opam.mac-arm64.locked](opam-lockfiles/semgrep.opam.mac-arm64.locked)
- [opam-lockfiles/semgrep.opam.mac-x86.locked](opam-lockfiles/semgrep.opam.mac-x86.locked)
- [opam-lockfiles/semgrep.opam.windows-x86.locked](opam-lockfiles/semgrep.opam.windows-x86.locked)
- [perf/README.md](perf/README.md)
- [release_changes.md](release_changes.md)
- [scripts/pick-lockfile.sh](scripts/pick-lockfile.sh)
- [scripts/release/bump](scripts/release/bump)
- [scripts/release/linuxbrew.Dockerfile](scripts/release/linuxbrew.Dockerfile)
- [semgrep.opam](semgrep.opam)
- [semgrep.opam.template](semgrep.opam.template)
- [setup.py](setup.py)
- [src/configuring/dune](src/configuring/dune)
- [src/core/Version.ml](src/core/Version.ml)

</details>



This document describes the build system and packaging process for Semgrep, including how the codebase is compiled, packaged for distribution, and released. It covers the OCaml build system for the core engine, Python CLI packaging, Docker image creation, and the release pipeline.

For information about the development environment setup, see [Development Environment](#6.1).

## Overview of Build and Release Architecture

Semgrep uses a multi-stage build process that compiles an OCaml-based core engine (`semgrep-core`) and combines it with a Python CLI wrapper. The resulting software is packaged in multiple formats including PyPI packages, Docker images, and native binaries for various platforms.

```mermaid
flowchart TD
    subgraph "Source Code"
        OCamlCode["OCaml Core Code"]
        PythonCode["Python CLI Code"]
        Dependencies["External Dependencies"]
    end
    
    subgraph "Build Process"
        OCamlBuild["OCaml Build (dune)"]
        PythonBuild["Python Packaging (setuptools)"]
        OCamlCode --> OCamlBuild
        Dependencies --> OCamlBuild
        OCamlBuild --> semgrepCore["semgrep-core Binary"]
        PythonCode --> PythonBuild
        semgrepCore --> PythonBuild
    end
    
    subgraph "Distribution Packages"
        PyPI["PyPI Package"]
        Docker["Docker Images"]
        GitHubRelease["GitHub Release"]
        PythonBuild --> PyPI
        PythonBuild --> Docker
        semgrepCore --> Docker
        PyPI --> GitHubRelease
        Docker --> GitHubRelease
    end
    
    subgraph "CI/CD Pipeline"
        GHActions["GitHub Actions"]
        GHActions --> OCamlBuild
        GHActions --> PythonBuild
        GHActions --> PyPI
        GHActions --> Docker
        GHActions --> GitHubRelease
    end
```

Sources: [Makefile:1-100](), [setup.py:1-40](), [.github/workflows/release.yml:1-50](), [Dockerfile:1-50]()

## Version Management

Semgrep uses a unified versioning system across all its components. The version is managed in several key files and must be updated in sync during releases.

```mermaid
flowchart LR
    subgraph "Version Files"
        duneProject["dune-project"]
        setupPy["setup.py"]
        initPy["cli/src/semgrep/__init__.py"]
        versionMl["src/core/Version.ml"]
        semgrepOpam["semgrep.opam"]
    end
    
    BumpScript["scripts/release/bump"] --> duneProject
    BumpScript --> setupPy
    BumpScript --> initPy
    BumpScript --> versionMl
    BumpScript --> semgrepOpam
    
    ReleaseWorkflow["GitHub Release Workflow"] --> BumpScript
```

Sources: [dune-project:24](), [setup.py:140](), [cli/src/semgrep/__init__.py:1](), [src/core/Version.ml:6](), [scripts/release/bump:1-50]()

## OCaml Build System

The OCaml build system uses Dune and OPAM to compile the semgrep-core executable and other OCaml components.

### Build Dependencies

Before building, you need to install the OCaml dependencies using OPAM:

```mermaid
flowchart TD
    subgraph "OCaml Dependencies"
        OPAM["OPAM Package Manager"]
        DuneProject["dune-project File"]
        OpamFile["semgrep.opam File"]
        OCamlDeps["OCaml Libraries"]
        CStubtLibs["C/C++ Libraries"]
    end
    
    DuneProject -- "generate" --> OpamFile
    OPAM -- "read" --> OpamFile
    OPAM -- "install" --> OCamlDeps
    OPAM -- "install" --> CStubtLibs
    
    subgraph "Build Process"
        MakeInstallDeps["make install-deps"]
        MakeCore["make core"]
    end
    
    MakeInstallDeps --> OPAM
    OCamlDeps --> MakeCore
    CStubtLibs --> MakeCore
```

The primary dependencies are defined in the `dune-project` file, which is used to generate the `semgrep.opam` file. Key external dependencies include:

- OCaml compiler (version 5.3.0)
- Dune build system 
- Tree-sitter
- Various OCaml libraries

Sources: [Makefile:226-294](), [dune-project:61-169](), [semgrep.opam:18-95]()

### Building Semgrep Core

To build the semgrep-core executable, Semgrep uses the following process:

```mermaid
flowchart TD
    subgraph "Core Build Process"
        MakeCore["make core"]
        DuneBuild["dune build"]
        SemgrepCoreExe["bin/semgrep-core"]
        OSemgrepExe["bin/osemgrep"]
        SemgrepExe["bin/semgrep"]
        Strip["strip"]
    end
    
    MakeCore --> DuneBuild
    DuneBuild --> SemgrepCoreExe
    DuneBuild --> OSemgrepExe
    DuneBuild --> SemgrepExe
    SemgrepCoreExe --> Strip
```

The build process compiles the OCaml code into native executables. The binary is stripped to reduce its size (saves 10-25%).

Sources: [Makefile:109-120]()

## Python CLI Packaging

The Python CLI (pysemgrep) wraps the semgrep-core binary and provides additional functionality. It's packaged using setuptools.

### Python Dependencies

The Python dependencies are managed in `setup.py`:

```mermaid
flowchart TD
    subgraph "Python Packaging"
        SetupPy["setup.py"]
        Pipfile["cli/Pipfile"]
        InstallReqs["Install Requirements"]
        WheelBuild["Build Wheel"]
        BinaryInclude["Include semgrep-core Binary"]
    end
    
    SetupPy --> InstallReqs
    Pipfile --> InstallReqs
    SetupPy --> WheelBuild
    BinaryInclude --> WheelBuild
    WheelBuild --> PyPIPackage["Python Wheel (.whl)"]
```

Key Python dependencies include:
- Click (for CLI handling)
- Requests (for API communication)
- Rich (for terminal formatting)
- Various utility libraries

Sources: [setup.py:90-135](), [cli/setup.py:1-173]()

### Building Python Wheels

Python wheels are built for multiple platforms using specialized workflow files:

```mermaid
flowchart TD
    BuildScript["scripts/build-wheels.sh"]
    
    subgraph "Platform Wheels"
        LinuxWheel["Linux (manylinux) Wheel"]
        OSXIntelWheel["macOS Intel Wheel"]
        OSXArmWheel["macOS ARM Wheel"]
        WindowsWheel["Windows Wheel"]
    end
    
    BuildScript --> LinuxWheel
    BuildScript --> OSXIntelWheel
    BuildScript --> OSXArmWheel
    BuildScript --> WindowsWheel
    
    subgraph "CI/CD Build Jobs"
        ManylinuxX86["build-test-manylinux-x86"]
        ManylinuxAarch64["build-test-manylinux-aarch64"]
        OsxX86["build-test-osx-x86"]
        OsxArm64["build-test-osx-arm64"]
        WindowsX86["build-test-windows-x86"]
    end
    
    ManylinuxX86 --> LinuxWheel
    ManylinuxAarch64 --> LinuxWheel
    OsxX86 --> OSXIntelWheel
    OsxArm64 --> OSXArmWheel
    WindowsX86 --> WindowsWheel
```

The wheel building process:
1. Compiles the semgrep-core binary
2. Copies it to the appropriate directory in the Python package
3. Builds platform-specific wheels
4. Tests the wheels

Sources: [.github/workflows/build-test-manylinux-x86.yml](), [.github/workflows/build-test-osx-x86.yml:37-59](), [.github/workflows/build-test-osx-arm64.yml:37-59](), [.github/workflows/build-test-windows-x86.yml:113-162]()

## Docker Images

Semgrep provides Docker images for easy deployment and CI usage. The Docker build process uses a multi-stage build to create optimized images.

### Docker Build Process

```mermaid
flowchart TD
    subgraph "Docker Build Stages"
        BuildFiles["build-files Stage"]
        CoreBuild["semgrep-core-container Stage"]
        OSSBuild["semgrep-oss Stage"]
        CLIBuild["semgrep-cli Stage"]
        NonRootBuild["nonroot Stage"]
    end
    
    BuildFiles -- "Copy Source Files" --> CoreBuild
    CoreBuild -- "Build semgrep-core" --> OSSBuild
    OSSBuild -- "Add Python CLI" --> CLIBuild
    CLIBuild -- "Configure for Non-Root User" --> NonRootBuild
    
    CoreBuild --> Alpine["Alpine Linux Base Image"]
    Alpine --> OSSBuild
    
    subgraph "Docker Images"
        RegularImage["semgrep/semgrep"]
        NonRootImage["semgrep/semgrep:nonroot"]
    end
    
    CLIBuild --> RegularImage
    NonRootBuild --> NonRootImage
    
    BuildDockerJob["build-test-docker Job"] --> RegularImage
    BuildDockerNonrootJob["build-test-docker-nonroot Job"] --> NonRootImage
```

The Docker build uses several stages:
1. `build-files`: Copies just the necessary source files
2. `semgrep-core-container`: Builds the OCaml core
3. `semgrep-oss`: Begins with a fresh Alpine image and adds Python
4. `semgrep-cli`: Includes the semgrep-pro component (optional)
5. `nonroot`: Creates a variant that runs as a non-root user

Sources: [Dockerfile:31-356](), [.github/workflows/build-test-docker.yml]()

## CI/CD Pipeline

Semgrep uses GitHub Actions for its CI/CD pipeline, with multiple workflows to build, test, and release the software.

### Build and Test Workflows

```mermaid
flowchart TD
    subgraph "Main Test Workflow"
        TestsYml["tests.yml"]
    end
    
    subgraph "Build Jobs"
        BuildCore["build-test-core-x86"]
        BuildManylinux["build-test-manylinux-x86"]
        BuildManylinuxArm["build-test-manylinux-aarch64"]
        BuildOSX["build-test-osx-x86"]
        BuildOSXArm["build-test-osx-arm64"]
        BuildWindows["build-test-windows-x86"]
        BuildDocker["build-test-docker"]
    end
    
    TestsYml --> BuildCore
    TestsYml --> BuildManylinux
    TestsYml --> BuildManylinuxArm
    TestsYml --> BuildOSX
    TestsYml --> BuildOSXArm
    TestsYml --> BuildWindows
    TestsYml --> BuildDocker
    
    subgraph "Test Jobs"
        TestCLI["test-cli"]
        TestQA["test-qa"]
        TestCore["test-semgrep-core"]
        TestOSemgrep["test-osemgrep"]
        Benchmarks["benchmarks-lite"]
    end
    
    BuildCore --> TestCLI
    BuildCore --> TestQA
    BuildCore --> TestCore
    BuildCore --> TestOSemgrep
    BuildCore --> Benchmarks
```

Sources: [.github/workflows/tests.yml:3-294]()

### Release Workflow

```mermaid
flowchart TD
    subgraph "Release Trigger"
        TagPush["Push to v* Tag"]
        WorkflowDispatch["Manual Workflow Dispatch"]
    end
    
    TagPush --> ReleaseYml["release.yml"]
    WorkflowDispatch --> ReleaseYml
    
    subgraph "Build Jobs"
        BuildJobs["Same Build Jobs as tests.yml"]
    end
    
    ReleaseYml --> BuildJobs
    
    BuildJobs --> WaitForBuild["wait-for-build-test"]
    
    WaitForBuild --> CreateRelease["create-release"]
    WaitForBuild --> CreateReleaseInterfaces["create-release-interfaces"]
    
    CreateRelease -- "Publish Release" --> GithubRelease["GitHub Release"]
    CreateReleaseInterfaces -- "Upload Schema Files" --> ReleaseInterfaces["semgrep-interfaces Release"]
```

The release process is triggered by:
1. Pushing a tag with the version pattern `v*` (e.g., `v1.119.0`)
2. Manually running the workflow

The release workflow:
1. Builds all the components for all platforms
2. Creates a GitHub release
3. Publishes packages to PyPI
4. Creates releases for component libraries

Sources: [.github/workflows/release.yml:3-162](), [CHANGELOG.md:9-30]()

## Version Bump Process

When releasing a new version of Semgrep, the version needs to be updated in multiple files:

```mermaid
flowchart TD
    StartRelease["start-release Workflow"] --> BumpScript["scripts/release/bump"]
    
    BumpScript --> UpdateFiles["Update Version in Files"]
    
    UpdateFiles --> CliInit["cli/src/semgrep/__init__.py"]
    UpdateFiles --> DuneProject["dune-project"]
    UpdateFiles --> SemgrepOpam["semgrep.opam"]
    UpdateFiles --> SetupPy["setup.py"]
    UpdateFiles --> VersionMl["src/core/Version.ml"]
    
    BumpScript --> CreateReleaseBranch["Create Release Branch"]
    BumpScript --> GenerateChangelog["Generate CHANGELOG.md entry"]
```

The bump script updates the version number in all necessary files and creates a release branch. The release process then creates the appropriate tags and releases.

Sources: [scripts/release/bump:1-73](), [release_changes.md:1-26]()

## Platform-Specific Considerations

### Linux Build

Linux builds use Alpine Linux to create small, statically-linked binaries:

- The OCaml code is compiled on Alpine to produce a statically linked `semgrep-core`
- Python packages are built using manylinux containers for compatibility
- Docker images are based on Alpine Linux

Sources: [Dockerfile:104-157](), [.github/workflows/build-test-manylinux-x86.yml]()

### macOS Build

macOS builds are created for both Intel (x86_64) and Apple Silicon (arm64):

- Uses GitHub runners to build for both architectures
- Tests dynamic library dependencies to ensure they're from /usr/lib
- Creates platform-specific wheels

Sources: [.github/workflows/build-test-osx-x86.yml:1-94](), [.github/workflows/build-test-osx-arm64.yml:1-94]()

### Windows Build

Windows support has some limitations but is improving:

- Uses Cygwin/MinGW for compilation
- Requires special handling of DLL dependencies
- Sets up a custom build environment for OCaml on Windows

Sources: [.github/workflows/build-test-windows-x86.yml:1-163](), [cli/setup.py:61-66]()

## Conclusion

The Semgrep build and packaging system is a sophisticated pipeline that handles multiple programming languages, target platforms, and distribution methods. The process is heavily automated through GitHub Actions workflows, ensuring consistent builds and releases.

The OCaml core is built using Dune and OPAM, while the Python CLI uses setuptools. Docker images provide an easy way to use Semgrep in CI/CD systems. The release process is automated and ensures that all components are properly versioned and packaged.

---

# Page: Version Management

# Version Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/nightly.jsonnet](.github/workflows/nightly.jsonnet)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/test-e2e-semgrep-ci.jsonnet](.github/workflows/test-e2e-semgrep-ci.jsonnet)
- [.github/workflows/test-e2e-semgrep-ci.yml](.github/workflows/test-e2e-semgrep-ci.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [changelog.d/uv.changed](changelog.d/uv.changed)
- [cli/Makefile](cli/Makefile)
- [cli/pyproject.toml](cli/pyproject.toml)
- [cli/setup.py](cli/setup.py)
- [cli/src/semgrep/__init__.py](cli/src/semgrep/__init__.py)
- [cli/tests/check-markers](cli/tests/check-markers)
- [cli/uv.lock](cli/uv.lock)
- [dune-project](dune-project)
- [opam-lockfiles/semgrep.opam.linux-amd64.locked](opam-lockfiles/semgrep.opam.linux-amd64.locked)
- [opam-lockfiles/semgrep.opam.linux-arm64.locked](opam-lockfiles/semgrep.opam.linux-arm64.locked)
- [opam-lockfiles/semgrep.opam.mac-arm64.locked](opam-lockfiles/semgrep.opam.mac-arm64.locked)
- [opam-lockfiles/semgrep.opam.mac-x86.locked](opam-lockfiles/semgrep.opam.mac-x86.locked)
- [opam-lockfiles/semgrep.opam.windows-x86.locked](opam-lockfiles/semgrep.opam.windows-x86.locked)
- [perf/README.md](perf/README.md)
- [release_changes.md](release_changes.md)
- [scripts/pick-lockfile.sh](scripts/pick-lockfile.sh)
- [scripts/release/bump](scripts/release/bump)
- [scripts/release/linuxbrew.Dockerfile](scripts/release/linuxbrew.Dockerfile)
- [semgrep.opam](semgrep.opam)
- [semgrep.opam.template](semgrep.opam.template)
- [setup.py](setup.py)
- [src/configuring/dune](src/configuring/dune)
- [src/core/Version.ml](src/core/Version.ml)

</details>



## Purpose and Scope

This document describes how Semgrep's version number is managed and synchronized across multiple files in the codebase. It covers the version number locations, the bump script that updates them, and how version management integrates with the release workflow.

For information about the complete release process, see [Release Process](#6.5). For Python packaging details, see [Python CLI Packaging](#6.3). For OCaml build configuration, see [OCaml Build System](#6.2).

## Version Number Locations

Semgrep's version number must be maintained consistently across multiple files to support different components of the build and distribution system. Each location serves a specific purpose in the build pipeline.

```mermaid
graph TB
    subgraph "Python CLI Layer"
        InitPy["cli/src/semgrep/__init__.py<br/>__VERSION__ = '1.149.0'"]
        PyProject["cli/pyproject.toml<br/>version = '1.149.0'"]
        CliSetup["cli/setup.py<br/>version='1.149.0'"]
    end
    
    subgraph "OCaml Core Layer"
        VersionML["src/core/Version.ml<br/>let version = '1.149.0'"]
    end
    
    subgraph "Pre-commit Package"
        RootSetup["setup.py<br/>version='1.149.0'<br/>install_requires=['semgrep==1.149.0']"]
    end
    
    subgraph "Release Automation"
        BumpScript["scripts/release/bump<br/>Version update script"]
        Changelog["CHANGELOG.md<br/>Release history"]
        ReleaseChanges["release_changes.md<br/>Current release notes"]
    end
    
    BumpScript -->|"update_init_py()"| InitPy
    BumpScript -->|"update_version_ml()"| VersionML
    BumpScript -->|"update_setup_py()"| RootSetup
    BumpScript -->|"update_cli_setup_py()"| CliSetup
    
    InitPy -.->|"read by CLI runtime"| PyProject
    VersionML -.->|"compiled into semgrep-core"| VersionML
    RootSetup -.->|"installs from PyPI"| InitPy
    
    Changelog -.->|"generated from"| ReleaseChanges
```

**Sources:** [cli/src/semgrep/__init__.py:13](), [src/core/Version.ml:18](), [setup.py:20-21](), [cli/pyproject.toml:18](), [scripts/release/bump:1-120]()

### Version Storage Files

| File | Purpose | Version Format | Updated By |
|------|---------|----------------|------------|
| `cli/src/semgrep/__init__.py` | Python CLI runtime version | `__VERSION__ = "X.Y.Z"` | `update_init_py()` |
| `src/core/Version.ml` | OCaml core version (compiled into binary) | `let version = "X.Y.Z"` | `update_version_ml()` |
| `setup.py` | Pre-commit package version and dependency | `version="X.Y.Z"` and `install_requires` | `update_setup_py()` |
| `cli/setup.py` | CLI package metadata | `version="X.Y.Z"` | `update_cli_setup_py()` |
| `cli/pyproject.toml` | PEP 518 build metadata | `version = "X.Y.Z"` | Not directly updated by bump |
| `CHANGELOG.md` | Release history | Header with version and date | Automated via towncrier |

**Sources:** [cli/src/semgrep/__init__.py:1-14](), [src/core/Version.ml:1-19](), [setup.py:1-24](), [cli/pyproject.toml:13-18]()

## Version Format

Semgrep uses semantic versioning with the format `MAJOR.MINOR.PATCH` (e.g., `1.149.0`). The version string is validated by the bump script to ensure it matches this pattern.

```bash
# Version validation in bump script
case "$release" in
*.*.*) ;;
'')
  error "empty release ID"
  ;;
*)
  error "suspicious release ID"
  ;;
esac
```

**Sources:** [scripts/release/bump:89-97]()

## The Bump Script

The `scripts/release/bump` script is the central tool for updating version numbers across the codebase. It is invoked by `make release`, which is typically called by the GitHub Actions workflow `.github/workflows/start-release.jsonnet`.

### Script Environment

The script requires the following environment variables:

- `SEMGREP_RELEASE_NEXT_VERSION`: The target version number (e.g., `1.150.0`)
- `SEMGREP_RELEASE_BRANCH`: The git branch for the release (verified before execution)

**Sources:** [scripts/release/bump:87](), [scripts/release/bump:99]()

### Update Functions

The script provides four main update functions, each targeting specific files:

#### `update_init_py()`

Updates the Python CLI version constant.

```bash
target=cli/src/semgrep/__init__.py
sed_in_place 's/__VERSION__ = ".*"/__VERSION__ = "'"$release"'"/g' "$target"
git add "$target"
```

**Sources:** [scripts/release/bump:32-38]()

#### `update_version_ml()`

Updates the OCaml core version constant. This version is compiled into the `semgrep-core` binary and can be queried via `semgrep-core -version`.

```bash
target=src/core/Version.ml
sed_in_place 's/let version = ".*"/let version = "'"$release"'"/g' "$target"
git add "$target"
```

**Sources:** [scripts/release/bump:40-51]()

#### `update_setup_py()`

Updates the root-level pre-commit package, which installs the matching version of semgrep from PyPI.

```bash
target=setup.py
sed_in_place \
  's/^    install_requires=\["semgrep==.*"\],$/    install_requires=["semgrep=='"$release"'"],/g' \
  "$target"
sed_in_place \
  's/^    version=".*",$/    version="'"$release"'",/g' \
  "$target"
git add "$target"
```

**Sources:** [scripts/release/bump:53-64]()

#### `update_cli_setup_py()`

Updates the CLI package version metadata.

```bash
target=cli/setup.py
sed_in_place \
  's/^    version=".*",$/    version="'"$release"'",/g' \
  "$target"
git add "$target"
```

**Sources:** [scripts/release/bump:66-74]()

### Platform-Specific `sed` Handling

The script uses `sed_in_place()` to handle differences between GNU sed (Linux) and BSD sed (macOS):

```bash
sed_in_place() {
  if [[ "$os_type" = linux ]]; then
    sed -i -e "$@"
  else
    sed -i '' "$@"
  fi
}
```

**Sources:** [scripts/release/bump:18-24]()

## Version Synchronization Process

The following diagram shows the complete flow of version updates during a release:

```mermaid
sequenceDiagram
    participant Dev as Developer/CI
    participant Workflow as start-release.yml
    participant Make as Makefile
    participant Bump as scripts/release/bump
    participant Git as Git Repository
    
    Dev->>Workflow: Trigger release workflow
    Workflow->>Workflow: Set SEMGREP_RELEASE_NEXT_VERSION
    Workflow->>Workflow: Set SEMGREP_RELEASE_BRANCH
    Workflow->>Make: make release
    Make->>Bump: ./scripts/release/bump
    
    Bump->>Bump: Validate release format (X.Y.Z)
    Bump->>Bump: Check current branch matches
    
    Bump->>Bump: update_init_py()
    Bump->>Git: git add cli/src/semgrep/__init__.py
    
    Bump->>Bump: update_setup_py()
    Bump->>Git: git add setup.py
    
    Bump->>Bump: update_cli_setup_py()
    Bump->>Git: git add cli/setup.py
    
    Bump->>Bump: update_version_ml()
    Bump->>Git: git add src/core/Version.ml
    
    Bump->>Bump: Verify only expected files changed
    
    alt Unexpected changes detected
        Bump->>Dev: Exit with error
    else All clear
        Bump->>Git: Staged for commit
        Git->>Dev: Ready for PR
    end
```

**Sources:** [scripts/release/bump:76-119](), [Makefile:322-329]()

## Release Workflow Integration

Version management is integrated into the GitHub Actions release workflow:

### Workflow Trigger

The `.github/workflows/start-release.jsonnet` workflow triggers the version bump:

1. Sets `SEMGREP_RELEASE_NEXT_VERSION` environment variable
2. Creates or switches to the release branch
3. Invokes `make release`
4. Commits the changes
5. Opens a pull request

**Sources:** [Makefile:322-329](), [scripts/release/bump:1-8]()

### Branch Safety

The script validates that it's running on the correct release branch before making any changes:

```bash
rel_branch="${SEMGREP_RELEASE_BRANCH}"
cur_branch=$(git branch --show-current)

if [[ "$cur_branch" = "$rel_branch" ]]; then
  echo "Already on branch $rel_branch, great."
else
  error <<EOF
Please switch to a clean git branch named $rel_branch:
- git checkout develop
- git submodule update --init --recursive
- git checkout -b $rel_branch
EOF
fi
```

**Sources:** [scripts/release/bump:99-111]()

## Validation and Safety

### Change Verification

After updating all files, the bump script verifies that only expected files were modified:

```bash
if git status -s | grep -vq 'cli/src/semgrep/__init__.py\|cli/setup.py\|setup.py\|src/core/Version.ml\|../scripts/run-pro-benchmarks.sh'; then
  error <<EOF
The release branch contains unexpected changes, cancelling release.
EOF
fi
```

This check prevents accidentally committing unrelated changes during the release process.

**Sources:** [scripts/release/bump:115-119]()

### Version Consistency Checks

The codebase includes several coupling comments that help maintain version consistency:

- `.github/workflows/pro-release.jsonnet` checks for the version string format in `src/core/Version.ml`
- `.github/workflows/start-release.jsonnet` expects specific version string formatting
- The bump script itself validates the semantic version format

**Sources:** [scripts/release/bump:40-51]()

## Manual Version Updates

While the bump script handles most version updates automatically, `cli/pyproject.toml` may require manual synchronization or is updated through a different mechanism. This file is used by modern Python build tools and should always match the version in `cli/src/semgrep/__init__.py`.

**Sources:** [cli/pyproject.toml:18](), [cli/src/semgrep/__init__.py:13]()

## Pre-commit Hook Integration

The root-level `setup.py` serves a special purpose for pre-commit hooks. It defines a minimal package that depends on the actual semgrep package from PyPI:

```python
setup(
    name="semgrep_pre_commit_package",
    version="1.149.0",
    install_requires=["semgrep==1.149.0"],
    packages=[],
)
```

This allows pre-commit to install semgrep as a dependency while maintaining version pinning. The version must match the CLI version to ensure consistent behavior.

**Sources:** [setup.py:16-24](), [.pre-commit-config.yaml:219-286]()

---

# Page: OCaml Build System

# OCaml Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/nightly.jsonnet](.github/workflows/nightly.jsonnet)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/test-e2e-semgrep-ci.jsonnet](.github/workflows/test-e2e-semgrep-ci.jsonnet)
- [.github/workflows/test-e2e-semgrep-ci.yml](.github/workflows/test-e2e-semgrep-ci.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [changelog.d/uv.changed](changelog.d/uv.changed)
- [cli/Makefile](cli/Makefile)
- [cli/pyproject.toml](cli/pyproject.toml)
- [cli/setup.py](cli/setup.py)
- [cli/src/semgrep/__init__.py](cli/src/semgrep/__init__.py)
- [cli/tests/check-markers](cli/tests/check-markers)
- [cli/uv.lock](cli/uv.lock)
- [dune-project](dune-project)
- [opam-lockfiles/semgrep.opam.linux-amd64.locked](opam-lockfiles/semgrep.opam.linux-amd64.locked)
- [opam-lockfiles/semgrep.opam.linux-arm64.locked](opam-lockfiles/semgrep.opam.linux-arm64.locked)
- [opam-lockfiles/semgrep.opam.mac-arm64.locked](opam-lockfiles/semgrep.opam.mac-arm64.locked)
- [opam-lockfiles/semgrep.opam.mac-x86.locked](opam-lockfiles/semgrep.opam.mac-x86.locked)
- [opam-lockfiles/semgrep.opam.windows-x86.locked](opam-lockfiles/semgrep.opam.windows-x86.locked)
- [perf/README.md](perf/README.md)
- [release_changes.md](release_changes.md)
- [scripts/pick-lockfile.sh](scripts/pick-lockfile.sh)
- [scripts/release/bump](scripts/release/bump)
- [scripts/release/linuxbrew.Dockerfile](scripts/release/linuxbrew.Dockerfile)
- [semgrep.opam](semgrep.opam)
- [semgrep.opam.template](semgrep.opam.template)
- [setup.py](setup.py)
- [src/configuring/dune](src/configuring/dune)
- [src/core/Version.ml](src/core/Version.ml)

</details>



## Purpose and Scope

This document explains Semgrep's OCaml build system, covering the Dune build tool configuration, OPAM package management, platform-specific dependency lockfiles, and the Makefile targets that orchestrate the build process. This page focuses specifically on building `semgrep-core` and managing its OCaml dependencies.

For Python CLI packaging, see [Python CLI Packaging](#6.3). For the overall release process, see [Release Process](#6.5). For version synchronization across the codebase, see [Version Management](#6.1).

## Build System Architecture

The OCaml build system uses three primary tools: Dune for compilation, OPAM for dependency management, and Make for orchestration. The system supports multiple platforms with platform-specific dependency lockfiles.

```mermaid
graph TB
    subgraph "Build Configuration"
        DuneProject["dune-project<br/>Package definitions"]
        DuneFiles["src/*/dune<br/>Build rules"]
        OpamTemplate["semgrep.opam.template<br/>Pin-depends"]
    end
    
    subgraph "Generated Files"
        OpamFile["semgrep.opam<br/>Package manifest"]
        TreeSitterConfig["libs/ocaml-tree-sitter-core/<br/>tree-sitter-config.mk"]
    end
    
    subgraph "Lockfiles"
        LinuxAMD64["opam-lockfiles/<br/>semgrep.opam.linux-amd64.locked"]
        LinuxARM64["opam-lockfiles/<br/>semgrep.opam.linux-arm64.locked"]
        MacX86["opam-lockfiles/<br/>semgrep.opam.mac-x86.locked"]
        MacARM64["opam-lockfiles/<br/>semgrep.opam.mac-arm64.locked"]
        WindowsX86["opam-lockfiles/<br/>semgrep.opam.windows-x86.locked"]
    end
    
    subgraph "Build Orchestration"
        Makefile["Makefile<br/>Top-level targets"]
        PickLockfile["scripts/pick-lockfile.sh<br/>Platform detection"]
    end
    
    DuneProject -->|"dune build *.opam"| OpamFile
    OpamTemplate -->|"appended to"| OpamFile
    
    Makefile -->|"invokes"| PickLockfile
    PickLockfile -->|"selects one"| LinuxAMD64
    PickLockfile -->|"selects one"| LinuxARM64
    PickLockfile -->|"selects one"| MacX86
    PickLockfile -->|"selects one"| MacARM64
    PickLockfile -->|"selects one"| WindowsX86
    
    OpamFile -->|"opam install --locked"| LinuxAMD64
    Makefile -->|"make core"| DuneFiles
    
    TreeSitterConfig -.->|"environment vars"| DuneFiles
```

**Sources:** [Makefile:1-432](), [dune-project:1-603](), [semgrep.opam:1-150](), [scripts/pick-lockfile.sh:1-35]()

## Dune Project Configuration

The `dune-project` file defines all OCaml packages in the repository and their dependencies. It uses S-expression syntax and generates `.opam` files for each package.

### Key Configuration Sections

| Section | Purpose | Line Range |
|---------|---------|------------|
| `(lang dune 3.20)` | Dune version requirement | [dune-project:1]() |
| `(using menhir 2.1)` | Parser generator configuration | [dune-project:8]() |
| `(map_workspace_root false)` | Preserve debugging paths for earlybird | [dune-project:12]() |
| `(generate_opam_files)` | Enable automatic .opam generation | [dune-project:21]() |
| `(package (name semgrep) ...)` | Main package definition | [dune-project:31-192]() |

### Semgrep Package Dependencies

The main `semgrep` package declares approximately 90 dependencies, categorized as follows:

```mermaid
graph LR
    subgraph "Core Dependencies"
        OCaml["ocaml >= 5.3.0"]
        OCamlVariants["ocaml-variants"]
        Menhir["menhir = 20230608"]
    end
    
    subgraph "Vendored Libraries"
        TreeSitter["tree-sitter<br/>Pinned to fork"]
        SemgrepInterfaces["semgrep-interfaces<br/>Pinned to fork"]
        Pcre2["pcre2<br/>Pinned to fork"]
        Obackward["obackward<br/>Pinned to fork"]
    end
    
    subgraph "Standard Libraries"
        Base["base >= v0.17.3"]
        Fpath["fpath >= 0.7.3"]
        Bos["bos >= 0.2.1"]
    end
    
    subgraph "Concurrency"
        Lwt["lwt >= 5.9.2"]
        LwtPpx["lwt_ppx >= 5.9.1"]
        Eio["eio = 1.2"]
        EioMain["eio_main = 1.2"]
        ConfLibev["conf-libev = 4-13<br/>for lwt FD perf"]
    end
    
    subgraph "PPX Extensions"
        Ppxlib["ppxlib = 0.35.0"]
        Visitors["visitors = 20250212"]
        PpxDeriving["ppx_deriving >= 6.0.3"]
    end
    
    OCaml --> OCamlVariants
    Eio --> EioMain
    Lwt --> ConfLibev
```

**Sources:** [dune-project:31-192](), [dune-project:58-191]()

### Package Dependency Constraints

Several dependencies have specific version constraints for compatibility reasons:

| Package | Constraint | Reason |
|---------|-----------|--------|
| `ppxlib` | `= 0.35.0` | Some PPX libs don't support 0.36.0 yet ([dune-project:122]()) |
| `uring` | `= 0.9` (Linux only) | Versions > 0.9 fail with TSan ([dune-project:92]()) |
| `eio` | `= 1.2` | Version 1.3 broken on Windows ([dune-project:188]()) |
| `conf-libev` | `= 4-13` (non-Windows) | For better LWT file descriptor performance ([dune-project:179]()) |
| `ocurl` | `= 0.9.1` | Version 0.9.2 doesn't work on Windows ([dune-project:163]()) |

**Sources:** [dune-project:58-191]()

## OPAM Package Generation

The `semgrep.opam` file is automatically generated by Dune from `dune-project`, with additional content appended from `semgrep.opam.template`.

### Generation Workflow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant DuneProject as dune-project
    participant Dune as dune build
    participant OpamFile as semgrep.opam
    participant Template as semgrep.opam.template
    participant Git as Git
    
    Dev->>DuneProject: Modify package definition
    Dev->>Dune: dune build *.opam
    Dune->>OpamFile: Generate from dune-project
    Dune->>Template: Append pin-depends
    Dune->>OpamFile: Write final file
    OpamFile->>OpamFile: chmod a-w (read-only)
    Dev->>Git: git add semgrep.opam
    
    Note over OpamFile: File is read-only to prevent<br/>accidental manual edits
```

**Sources:** [Makefile:308-311](), [dune-project:21](), [semgrep.opam:1-2]()

### Generated File Structure

The `semgrep.opam` file contains:

1. **Auto-generated warning** - Line 1: `# This file is generated by dune, edit dune-project instead`
2. **Package metadata** - Lines 2-16: name, synopsis, description, maintainers, authors, license, homepage, bug-reports
3. **Dependencies list** - Lines 17-93: All OCaml package dependencies with version constraints
4. **Build instructions** - Lines 94-107: Dune build commands
5. **Pin-depends** - Lines 110-141: Pinned dependencies from template (vendored/forked packages)
6. **System dependencies** - Lines 145-149: Alpine Linux static libraries

**Sources:** [semgrep.opam:1-150]()

## Pin Dependencies Management

Pin dependencies allow OPAM to install packages from specific Git repositories and commits rather than the public OPAM repository. This is essential for vendored libraries and Semgrep's forked OCaml compiler.

### Pin-Depends in semgrep.opam.template

The template file defines all pinned dependencies:

```mermaid
graph TB
    subgraph "Forked Dependencies"
        OCamlFork["ocaml-variants.5.3.0<br/>github.com/semgrep/ocaml<br/>SHA: 8521d35f"]
        Pcre2Fork["pcre2.dev<br/>github.com/semgrep/pcre2-ocaml<br/>SHA: 4e0a4448"]
        ObackwardFork["obackward.dev<br/>github.com/semgrep/obackward<br/>SHA: 060ebb52"]
    end
    
    subgraph "Vendored Libraries"
        TreeSitter["tree-sitter.dev<br/>github.com/semgrep/ocaml-tree-sitter-core<br/>SHA: abb14bfa"]
        Testo["testo*.dev<br/>github.com/semgrep/testo<br/>SHA: df18ea54"]
        SemgrepInterfaces["semgrep-interfaces.dev<br/>github.com/semgrep/semgrep-interfaces<br/>SHA: 533177d7"]
    end
    
    subgraph "Profiling Libraries"
        PyroCaml["pyro-caml-*.dev<br/>github.com/semgrep/pyro-caml<br/>SHA: af9d3a1a"]
        OpenTelemetry["opentelemetry*.dev<br/>github.com/semgrep/ocaml-opentelemetry<br/>SHA: 3fbac328"]
    end
```

**Sources:** [semgrep.opam.template:1-41](), [semgrep.opam:110-141]()

### Forked OCaml Compiler

Semgrep uses a forked OCaml 5.3.0 compiler with custom patches. The fork is pinned via:

```
["ocaml-variants.5.3.0" "git+https://github.com/semgrep/ocaml.git#8521d35f98c3bbd7fdcb6678bf120b334b4b6a9c"]
```

The `pin-ocaml-fork` make target installs this fork:

**Sources:** [semgrep.opam.template:13](), [Makefile:254-260](), [semgrep.opam:122]()

### Pin-Depends SHA Consistency

The Git commit SHAs in pin-depends must be consistent across multiple files:

| File | Purpose |
|------|---------|
| `semgrep.opam.template` | Source of truth for OSS |
| `semgrep.opam` | Generated from template |
| `semgrep-pro.opam.template` | Pro version (in proprietary repo) |
| `semgrep-pro.opam` | Generated pro version |

**Sources:** [semgrep.opam.template:7-12]()

## Platform-Specific Lockfiles

Each platform has a dedicated lockfile that pins exact versions of all transitive dependencies. This ensures reproducible builds across different machines.

### Lockfile Organization

```mermaid
graph TB
    subgraph "Linux"
        LinuxAMD64["semgrep.opam.linux-amd64.locked<br/>258 dependencies<br/>host-arch-x86_64"]
        LinuxARM64["semgrep.opam.linux-arm64.locked<br/>258 dependencies<br/>host-arch-arm64"]
    end
    
    subgraph "macOS"
        MacX86["semgrep.opam.mac-x86.locked<br/>250 dependencies<br/>host-arch-x86_64<br/>host-system-other"]
        MacARM64["semgrep.opam.mac-arm64.locked<br/>250 dependencies<br/>host-arch-arm64<br/>host-system-other"]
    end
    
    subgraph "Windows"
        WindowsX86["semgrep.opam.windows-x86.locked<br/>267 dependencies<br/>arch-x86_64<br/>os-family-windows"]
    end
    
    PickLockfile["scripts/pick-lockfile.sh"]
    
    PickLockfile -->|"uname -s = Linux<br/>uname -m = x86_64"| LinuxAMD64
    PickLockfile -->|"uname -s = Linux<br/>uname -m = aarch64"| LinuxARM64
    PickLockfile -->|"uname -s = Darwin<br/>uname -m = x86_64"| MacX86
    PickLockfile -->|"uname -s = Darwin<br/>uname -m = arm64"| MacARM64
    PickLockfile -->|"uname -s = MINGW*"| WindowsX86
```

**Sources:** [opam-lockfiles/semgrep.opam.linux-amd64.locked:1-304](), [opam-lockfiles/semgrep.opam.linux-arm64.locked:1-304](), [opam-lockfiles/semgrep.opam.mac-x86.locked:1-296](), [opam-lockfiles/semgrep.opam.mac-arm64.locked:1-296](), [opam-lockfiles/semgrep.opam.windows-x86.locked:1-313]()

### Lockfile Selection: pick-lockfile.sh

The `pick-lockfile.sh` script automatically selects and symlinks the appropriate lockfile:

```mermaid
flowchart TD
    Start["pick-lockfile.sh semgrep.opam"]
    CheckSkip{"SEMGREP_OPAM_NO_LOCK<br/>set?"}
    DetectOS["os=$(uname -s)"]
    DetectArch["arch=$(uname -m)"]
    
    CheckOS{"OS?"}
    CheckLinuxArch{"Linux arch?"}
    CheckMacArch{"Mac arch?"}
    CheckWindows{"Windows variant?"}
    
    LinuxAMD64["lockfile=linux-amd64"]
    LinuxARM64["lockfile=linux-arm64"]
    MacX86["lockfile=mac-x86"]
    MacARM64["lockfile=mac-arm64"]
    WindowsX86["lockfile=windows-x86"]
    
    Symlink["ln -sf opam-lockfiles/<br/>semgrep.opam.$lockfile.locked<br/>semgrep.opam.locked"]
    
    Start --> CheckSkip
    CheckSkip -->|Yes| Exit1["exit 0"]
    CheckSkip -->|No| DetectOS
    DetectOS --> DetectArch
    DetectArch --> CheckOS
    
    CheckOS -->|Linux| CheckLinuxArch
    CheckOS -->|Darwin| CheckMacArch
    CheckOS -->|MINGW/MSYS| CheckWindows
    
    CheckLinuxArch -->|x86_64| LinuxAMD64
    CheckLinuxArch -->|aarch64/arm64| LinuxARM64
    CheckMacArch -->|x86_64| MacX86
    CheckMacArch -->|arm64| MacARM64
    CheckWindows --> WindowsX86
    
    LinuxAMD64 --> Symlink
    LinuxARM64 --> Symlink
    MacX86 --> Symlink
    MacARM64 --> Symlink
    WindowsX86 --> Symlink
    
    Symlink --> Exit2["exit 0"]
```

**Sources:** [scripts/pick-lockfile.sh:1-35]()

### Lockfile Dependency Counts

| Platform | Total Dependencies | Notable Differences |
|----------|-------------------|---------------------|
| Linux AMD64 | 258 | Includes `eio_linux`, `conf-libdw`, `conf-unwind` |
| Linux ARM64 | 258 | Same as AMD64 |
| macOS x86 | 250 | No `eio_linux`, `conf-libdw`, `conf-unwind`, `conf-libbz2` |
| macOS ARM64 | 250 | Same as x86 |
| Windows x86 | 267 | Includes `eio_windows`, different `atdts` version (2.16.0 vs 3.0.1) |

**Sources:** [opam-lockfiles/semgrep.opam.linux-amd64.locked:17-257](), [opam-lockfiles/semgrep.opam.mac-x86.locked:17-248](), [opam-lockfiles/semgrep.opam.windows-x86.locked:17-265]()

## Make Targets for OCaml Build

The `Makefile` provides high-level targets that orchestrate the entire build process. Key targets are organized by purpose:

### Core Build Targets

```mermaid
graph TB
    subgraph "Main Targets"
        Default["make default<br/>→ make core"]
        All["make all<br/>→ core + copy-core-for-cli<br/>+ pipenv install"]
        Core["make core<br/>Build semgrep-core binary"]
    end
    
    subgraph "Dune Commands"
        BuildCore["dune build _build/install/default/bin/semgrep-core"]
        BuildOsemgrep["dune build _build/install/default/bin/osemgrep"]
        Chmod["chmod +w semgrep-core"]
    end
    
    subgraph "Output Artifacts"
        CoreBinary["_build/install/default/bin/semgrep-core"]
        OsemgrepBinary["_build/install/default/bin/osemgrep"]
        CLIBin["cli/src/semgrep/bin/semgrep-core"]
    end
    
    Default --> Core
    All --> Core
    All --> CopyCoreForCli["make copy-core-for-cli"]
    
    Core --> BuildCore
    Core --> BuildOsemgrep
    BuildCore --> Chmod
    
    BuildCore --> CoreBinary
    BuildOsemgrep --> OsemgrepBinary
    CopyCoreForCli --> CLIBin
```

**Sources:** [Makefile:81-110]()

### Dependency Installation Targets

The dependency installation is a multi-step process:

```mermaid
sequenceDiagram
    participant User
    participant Setup as make setup
    participant InstallDeps as make install-deps
    participant PickLockfile as pick-lockfile.sh
    participant PinOCaml as make pin-ocaml-fork
    participant InstallOpam as make install-opam-deps
    participant OPAM as opam install
    
    User->>Setup: make setup
    Setup->>InstallDeps: 
    InstallDeps->>PickLockfile: Select platform lockfile
    PickLockfile-->>InstallDeps: semgrep.opam.locked symlink
    
    InstallDeps->>PinOCaml: Pin forked compiler
    PinOCaml->>OPAM: opam pin add ocaml-variants
    
    InstallDeps->>InstallOpam: 
    InstallOpam->>OPAM: opam update
    InstallOpam->>OPAM: opam install --locked --depext-only
    InstallOpam->>OPAM: opam install --locked --deps-only
    
    Note over InstallOpam,OPAM: Environment vars:<br/>OPAMSOLVERTIMEOUT=1500<br/>LWT_DISCOVER_ARGUMENTS="--use-libev true"<br/>LIBRARY_PATH="$HOMEBREW_PREFIX/lib:..."
```

**Sources:** [Makefile:379-391](), [Makefile:315-317](), [Makefile:254-260](), [Makefile:281-291]()

### Key Make Targets Table

| Target | Purpose | Key Actions |
|--------|---------|-------------|
| `default` | Default build | Builds `semgrep-core` ([Makefile:82]()) |
| `all` | Full build | Core + Python setup ([Makefile:87-92]()) |
| `core` | Build core binary | `dune build` semgrep-core and osemgrep ([Makefile:106-109]()) |
| `copy-core-for-cli` | Copy binary to CLI | `cp bin/semgrep-core cli/src/semgrep/bin/` ([Makefile:95-98]()) |
| `setup` | Initial setup | Install all dependencies ([Makefile:379-384]()) |
| `install-deps` | Install dependencies | Pick lockfile + install OPAM deps ([Makefile:315-317]()) |
| `install-deps-for-semgrep-core` | Core deps only | Tree-sitter + libcurl + OPAM ([Makefile:245-252]()) |
| `install-opam-deps` | OPAM packages | Pin compiler + install deps from lockfile ([Makefile:281-291]()) |
| `pin-ocaml-fork` | Pin compiler | Install Semgrep's forked OCaml ([Makefile:254-256]()) |
| `pin-ocaml-fork-tsan` | Pin TSan compiler | For ThreadSanitizer builds ([Makefile:258-260]()) |
| `install-pyro-caml` | Install profiler | Pyro profiler for continuous profiling ([Makefile:300-303]()) |
| `clean` | Clean build artifacts | `dune clean` + remove empty .opam files ([Makefile:123-130]()) |

**Sources:** [Makefile:81-432]()

## Dependency Installation Workflow

### Environment Variables

Several environment variables control the build:

| Variable | Purpose | Set In |
|----------|---------|--------|
| `OPAMSOLVERTIMEOUT` | OPAM solver timeout (1500s default) | [Makefile:288-289]() |
| `LWT_DISCOVER_ARGUMENTS` | Configure LWT with libev support | [Makefile:288-289]() |
| `LIBRARY_PATH` | Additional library search paths (Homebrew) | [Makefile:288-289]() |
| `SEMGREP_OPAM_NO_LOCK` | Skip lockfile selection | [scripts/pick-lockfile.sh:6]() |
| `OPTIONS` | Set to `-tsan` for TSan build | [Makefile:281]() |

**Sources:** [Makefile:281-291](), [scripts/pick-lockfile.sh:6-9]()

### Tree-Sitter Runtime Configuration

The OCaml tree-sitter library requires special configuration:

```mermaid
graph LR
    Configure["libs/ocaml-tree-sitter-core/<br/>configure script"]
    InstallScript["libs/ocaml-tree-sitter-core/<br/>scripts/install-tree-sitter-lib"]
    ConfigMk["libs/ocaml-tree-sitter-core/<br/>tree-sitter-config.mk"]
    DuneFiles["src/*/dune files"]
    
    Configure -->|"generates"| ConfigMk
    InstallScript -->|"builds & installs"| TreeSitterLib["Local tree-sitter lib"]
    ConfigMk -.->|"included by"| Makefile
    ConfigMk -.->|"env vars"| DuneFiles
    
    Note1["Sets C header paths<br/>and library locations"]
    ConfigMk -.-> Note1
```

The Makefile includes this generated config:

```makefile
-include libs/ocaml-tree-sitter-core/tree-sitter-config.mk
```

**Sources:** [Makefile:78](), [Makefile:247-250]()

### Static Linking: libcurl

Semgrep builds a static libcurl for portability:

```bash
./scripts/build-static-libcurl.sh
```

This is called during `install-deps-for-semgrep-core` to ensure HTTP functionality works without dynamic library dependencies.

**Sources:** [Makefile:251]()

## Docker Build Integration

The Dockerfile uses the same build system but with optimizations for caching:

```mermaid
graph TB
    subgraph "Docker Build Stage 1"
        CopyMinimal["COPY Makefile semgrep.opam<br/>dev/required.opam scripts/<br/>opam-lockfiles/ libs/"]
        PinFork["RUN make pin-ocaml-fork"]
        InstallDeps["RUN make install-deps"]
        CopySource["COPY dune-project src/ languages/"]
        BuildCore["RUN opam exec -- make core"]
    end
    
    subgraph "Docker Cache Strategy"
        Cache1["Layer: OPAM packages<br/>Cached unless lockfiles change"]
        Cache2["Layer: Core binary<br/>Cached unless source changes"]
    end
    
    CopyMinimal --> PinFork
    PinFork --> InstallDeps
    InstallDeps --> Cache1
    CopySource --> BuildCore
    BuildCore --> Cache2
```

The Dockerfile copies dependencies first to maximize cache hits, then copies source code last.

**Sources:** [Dockerfile:122-155]()

## Validation and Testing

### Compiler SHA Validation

After installing dependencies, the build validates the OCaml compiler SHA hasn't changed:

```bash
./scripts/validate-compiler-sha.sh
```

This ensures the forked compiler is correctly pinned and hasn't been accidentally upgraded.

**Sources:** [Makefile:291](), [Dockerfile:155]()

### OPAM Conflict Detection

The `check-opam-conflicts` target validates there are no dependency conflicts:

```bash
make check-opam-conflicts
```

This regenerates all `.opam` files and does a dry-run install to detect conflicts.

**Sources:** [Makefile:202-210]()

## Building Specific Binaries

### Building Only semgrep-core

```bash
make core
```

This builds both `semgrep-core` and `osemgrep` binaries to `_build/install/default/bin/`.

**Sources:** [Makefile:106-109]()

### Building Test Executable

```bash
make build-core-test
```

Builds the test executable without running tests, useful for iterating on specific test cases.

**Sources:** [Makefile:186-188]()

### Building with Profiling

The `install-pyro-caml` target installs the Pyro profiler for continuous profiling:

```bash
make install-pyro-caml
```

This is separate from the main build because it requires Rust and is not compatible with TSan or Windows.

**Sources:** [Makefile:300-303]()

## Summary: Complete Build Flow

```mermaid
flowchart TD
    Start["Developer: make setup"]
    
    Symlinks["scripts/make-symlinks"]
    BashCheck["scripts/check-bash-version"]
    PickLock["pick-lockfile.sh<br/>Select platform lockfile"]
    
    TreeSitter["Build tree-sitter lib<br/>libs/ocaml-tree-sitter-core"]
    Libcurl["Build static libcurl<br/>scripts/build-static-libcurl.sh"]
    
    PinCompiler["Pin forked OCaml compiler<br/>opam pin add ocaml-variants"]
    OpamUpdate["opam update"]
    InstallDepexts["opam install --depext-only<br/>System packages"]
    InstallDeps["opam install --deps-only<br/>OCaml packages from lockfile"]
    ValidateSHA["scripts/validate-compiler-sha.sh"]
    
    BuildDune["dune build semgrep-core<br/>dune build osemgrep"]
    CoreBinary["_build/install/default/bin/semgrep-core"]
    
    Start --> Symlinks
    Symlinks --> BashCheck
    BashCheck --> PickLock
    PickLock --> TreeSitter
    TreeSitter --> Libcurl
    Libcurl --> PinCompiler
    PinCompiler --> OpamUpdate
    OpamUpdate --> InstallDepexts
    InstallDepexts --> InstallDeps
    InstallDeps --> ValidateSHA
    ValidateSHA --> BuildDune
    BuildDune --> CoreBinary
```

**Sources:** [Makefile:379-391](), [Makefile:245-252](), [Makefile:281-291](), [Makefile:106-109]()

---

# Page: Python CLI Packaging

# Python CLI Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/nightly.jsonnet](.github/workflows/nightly.jsonnet)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/test-e2e-semgrep-ci.jsonnet](.github/workflows/test-e2e-semgrep-ci.jsonnet)
- [.github/workflows/test-e2e-semgrep-ci.yml](.github/workflows/test-e2e-semgrep-ci.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [changelog.d/uv.changed](changelog.d/uv.changed)
- [cli/Makefile](cli/Makefile)
- [cli/pyproject.toml](cli/pyproject.toml)
- [cli/setup.py](cli/setup.py)
- [cli/src/semgrep/__init__.py](cli/src/semgrep/__init__.py)
- [cli/tests/check-markers](cli/tests/check-markers)
- [cli/uv.lock](cli/uv.lock)
- [dune-project](dune-project)
- [opam-lockfiles/semgrep.opam.linux-amd64.locked](opam-lockfiles/semgrep.opam.linux-amd64.locked)
- [opam-lockfiles/semgrep.opam.linux-arm64.locked](opam-lockfiles/semgrep.opam.linux-arm64.locked)
- [opam-lockfiles/semgrep.opam.mac-arm64.locked](opam-lockfiles/semgrep.opam.mac-arm64.locked)
- [opam-lockfiles/semgrep.opam.mac-x86.locked](opam-lockfiles/semgrep.opam.mac-x86.locked)
- [opam-lockfiles/semgrep.opam.windows-x86.locked](opam-lockfiles/semgrep.opam.windows-x86.locked)
- [perf/README.md](perf/README.md)
- [release_changes.md](release_changes.md)
- [scripts/pick-lockfile.sh](scripts/pick-lockfile.sh)
- [scripts/release/bump](scripts/release/bump)
- [scripts/release/linuxbrew.Dockerfile](scripts/release/linuxbrew.Dockerfile)
- [semgrep.opam](semgrep.opam)
- [semgrep.opam.template](semgrep.opam.template)
- [setup.py](setup.py)
- [src/configuring/dune](src/configuring/dune)
- [src/core/Version.ml](src/core/Version.ml)

</details>



This document describes how Semgrep's Python CLI is packaged and distributed. The Python CLI provides a user-friendly interface to the Semgrep core engine (written in OCaml) and handles operations like rule management, target selection, and results formatting.

## Purpose and Scope

The Python CLI packaging system is responsible for:

1. Packaging the Python CLI code together with the compiled Semgrep core binary
2. Building platform-specific wheels for distribution on PyPI
3. Managing version synchronization between components
4. Defining entry points and dependencies
5. Supporting pre-commit hook integration

For information about the OCaml build system that creates the core engine binary, see [OCaml Build System](#4.1).

## Package Structure

The Semgrep Python CLI is organized as a Python package that includes the Python code and the compiled Semgrep core binary.

```mermaid
flowchart TD
    subgraph "Semgrep Repository"
        Setup["setup.py (pre-commit)"]
        CLISetup["cli/setup.py"]
        Init["cli/src/semgrep/__init__.py"]
        
        subgraph "Python CLI Code"
            SRC["cli/src/semgrep/"]
            ConsoleScripts["cli/src/semgrep/console_scripts/"]
            EntryPoint["cli/src/semgrep/console_scripts/entrypoint.py"]
            PyEntryPoint["cli/src/semgrep/console_scripts/pysemgrep.py"]
            CoreRunner["cli/src/semgrep/core_runner.py"]
        end
        
        subgraph "Core Binary"
            Binary["cli/src/semgrep/bin/semgrep-core"]
        end
        
        Setup -->|references| CLISetup
        CLISetup -->|packages| SRC
        CLISetup -->|includes| Binary
        Init -->|defines version| CLISetup
        ConsoleScripts -->|contains| EntryPoint
        ConsoleScripts -->|contains| PyEntryPoint
        SRC -->|contains| ConsoleScripts
        EntryPoint -->|main CLI entry| CoreRunner
        PyEntryPoint -->|Python-specific CLI| CoreRunner
    end
```

Sources: [cli/setup.py:156-158](), [setup.py:5-11](), [cli/src/semgrep/__init__.py:1-2]()

The package structure includes:
- A top-level setup.py for pre-commit hooks
- The main CLI setup.py in the cli directory
- Python source code in cli/src/semgrep
- Entry points in the console_scripts module
- The compiled semgrep-core binary included in the package

## Build and Distribution Process

The build process creates platform-specific wheels that include the semgrep-core binary. These wheels are then distributed through PyPI.

```mermaid
flowchart TD
    subgraph "Build Process"
        BuildScript["scripts/build-wheels.sh"]
        BdistWheel["BdistWheel class in cli/setup.py"]
        CoreBinary["semgrep-core binary"]
        WheelBuild["bdist_wheel command"]
        
        BuildScript -->|calls| WheelBuild
        WheelBuild -->|uses| BdistWheel
        CoreBinary -->|copied to| Binary["cli/src/semgrep/bin/"]
        BdistWheel -->|customizes| PythonTag["Python tag (cp39+)"]
        BdistWheel -->|customizes| ABI["ABI tag (none)"]
        BdistWheel -->|customizes| Platform["Platform tag"]
    end
    
    subgraph "Platform Tags"
        Linux["musllinux_1_0_x86_64.manylinux2014_x86_64"]
        MacOS["macosx_..."]
        Arm["musllinux_1_0_aarch64.manylinux2014_aarch64"]
    end
    
    Platform -->|for x86_64 Linux| Linux
    Platform -->|for macOS| MacOS
    Platform -->|for ARM64 Linux| Arm
    
    subgraph "Distribution"
        PyPI["PyPI Repository"]
        PIP["pip install semgrep"]
        PreCommit["pre-commit hooks"]
    end
    
    WheelBuild -->|uploads to| PyPI
    PyPI -->|downloaded via| PIP
    PyPI -->|used by| PreCommit
```

Sources: [cli/setup.py:16-55](), [setup.py:5-11]()

Key aspects of the build process:
- Custom `BdistWheel` class defines platform-specific wheel metadata
- Wheels are marked as non-pure Python (contains native code)
- Special platform tags for Linux ensure compatibility with different environments
- The build process supports multiple architectures (x86_64, ARM64)
- Python compatibility is set to 3.9+

## Version Synchronization

Version numbers need to be synchronized across multiple files in the codebase to ensure consistency.

```mermaid
flowchart TD
    Version["Version: 1.119.0"]
    
    Version -->|defined in| InitPy["cli/src/semgrep/__init__.py"]
    Version -->|defined in| SetupPy["cli/setup.py"]
    Version -->|defined in| PreCommitSetup["setup.py"]
    Version -->|defined in| DuneProject["dune-project"]
    Version -->|defined in| CoreVersion["src/core/Version.ml"]
    Version -->|defined in| OpamFile["semgrep.opam"]
    Version -->|updated in| Changelog["CHANGELOG.md"]
    
    subgraph "Release Process"
        ReleaseScript["scripts/release/bump"]
        ReleaseScript -->|updates| InitPy
        ReleaseScript -->|updates| SetupPy
        ReleaseScript -->|updates| PreCommitSetup
        ReleaseScript -->|updates| DuneProject
        ReleaseScript -->|updates| CoreVersion
        ReleaseScript -->|generates| OpamFile
        ReleaseScript -->|updates| Changelog
    end
```

Sources: [cli/src/semgrep/__init__.py:1-2](), [cli/setup.py:140](), [setup.py:8](), [dune-project:24](), [src/core/Version.ml:6](), [semgrep.opam:3](), [CHANGELOG.md:9]()

The version number is defined in multiple places:
- Python package version in `cli/src/semgrep/__init__.py`
- Setup files: `cli/setup.py` and `setup.py`
- OCaml files: `dune-project`, `src/core/Version.ml`, and `semgrep.opam`
- Release notes in `CHANGELOG.md`

These versions are updated together during the release process, likely through automated scripts.

## Dependencies Management

The Python CLI has several dependencies that are carefully managed to ensure compatibility.

```mermaid
flowchart TD
    subgraph "Python Dependencies"
        CoreDeps["Core Dependencies"]
        CLIDeps["CLI Dependencies"]
        TypeHints["Type Hint Packages (dev)"]
    end
    
    CoreDeps -->|includes| Attrs["attrs>=21.3"]
    CoreDeps -->|includes| Boltons["boltons~=21.0"]
    CoreDeps -->|includes| Click["click~=8.1"]
    CoreDeps -->|includes| Requests["requests~=2.22"]
    CoreDeps -->|includes| Rich["rich~=13.5.2"]
    
    CLIDeps -->|includes| YAML["ruamel.yaml>=0.18.5"]
    CLIDeps -->|includes| Telemetry["opentelemetry-* packages"]
    CLIDeps -->|includes| WCMatch["wcmatch~=8.3"]
    
    subgraph "Dependency Sources"
        Setup["cli/setup.py"]
        Pipfile["cli/Pipfile"]
        PreCommit[".pre-commit-config.yaml"]
        FlakeNix["flake.nix"]
    end
    
    Setup -->|defines| CoreDeps
    Setup -->|defines| CLIDeps
    Pipfile -->|defines| TypeHints
    PreCommit -->|references| TypeHints
    FlakeNix -->|mirrors| CoreDeps
    FlakeNix -->|mirrors| CLIDeps
```

Sources: [cli/setup.py:91-135]()

Dependencies are specified with version constraints that are carefully chosen to:
1. Allow Semgrep to coexist with other tools in the same environment
2. Ensure compatibility with older versions where possible
3. Prevent conflicts with breaking changes in newer versions

## CLI Entry Points

The Python package defines two main entry points for the Semgrep CLI.

```mermaid
flowchart LR
    subgraph "Entry Points"
        Semgrep["semgrep"]
        PySemgrep["pysemgrep"]
    end
    
    subgraph "Console Scripts"
        Entrypoint["semgrep.console_scripts.entrypoint.main"]
        PysemgrepScript["semgrep.console_scripts.pysemgrep.main"]
    end
    
    subgraph "Core Runners"
        MainRunner["semgrep.core_runner"]
        OCamlRunner["semgrep-core binary"]
    end
    
    Semgrep -->|calls| Entrypoint
    PySemgrep -->|calls| PysemgrepScript
    
    Entrypoint -->|uses| MainRunner
    PysemgrepScript -->|uses| MainRunner
    
    MainRunner -->|invokes| OCamlRunner
```

Sources: [cli/setup.py:150-155]()

The package defines two console script entry points:
- `semgrep` - The main CLI entry point that provides access to all Semgrep functionality
- `pysemgrep` - A Python-specific CLI entry point

Both entry points eventually invoke the semgrep-core binary to perform the actual scanning.

## Platform Support Considerations

The Python CLI package has specific platform support considerations.

| Platform | Support Status | Notes |
|----------|---------------|-------|
| Linux x86_64 | Fully supported | Primary development platform |
| Linux ARM64 | Supported | Custom wheel tag: musllinux_1_0_aarch64.manylinux2014_aarch64 |
| macOS | Supported | Both Intel and Apple Silicon |
| Windows | Not officially supported | Use WSL (Windows Subsystem for Linux) instead |

Sources: [cli/setup.py:51-55](), [cli/setup.py:61-66]()

Windows support is explicitly checked and blocked by default:
- The installer checks the platform and raises an exception on Windows
- Users can override this with the `SEMGREP_FORCE_INSTALL` environment variable
- Official recommendation is to use WSL instead

## Package Metadata and Classification

The Python package includes metadata that helps users understand its purpose and compatibility.

| Metadata Field | Value |
|----------------|-------|
| Name | semgrep |
| Author | Semgrep Inc. |
| Description | Lightweight static analysis for many languages. Find bug variants with patterns that look like source code. |
| License | GNU Lesser General Public License v2 (LGPLv2) |
| Supported Python | 3.9, 3.10, 3.11 |
| Environment | Console |
| Operating Systems | Linux, macOS |
| Topics | Security, Software Development Quality Assurance |

Sources: [cli/setup.py:138-172]()

The package is classified appropriately to help users understand its use case and compatibility requirements.

## Conclusion

The Semgrep Python CLI packaging system bridges the gap between the OCaml core engine and Python users. It provides a convenient, pip-installable package that includes both the Python CLI code and the compiled binary. The packaging system ensures proper version synchronization across components and provides appropriate platform-specific wheels for different environments.

---

# Page: Docker Images

# Docker Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actionlint.yaml](.github/actionlint.yaml)
- [.github/workflows/.codemapignore](.github/workflows/.codemapignore)
- [.github/workflows/Makefile](.github/workflows/Makefile)
- [.github/workflows/build-test-core-x86.jsonnet](.github/workflows/build-test-core-x86.jsonnet)
- [.github/workflows/build-test-core-x86.yml](.github/workflows/build-test-core-x86.yml)
- [.github/workflows/build-test-docker.jsonnet](.github/workflows/build-test-docker.jsonnet)
- [.github/workflows/build-test-docker.yml](.github/workflows/build-test-docker.yml)
- [.github/workflows/build-test-osx-arm64.jsonnet](.github/workflows/build-test-osx-arm64.jsonnet)
- [.github/workflows/build-test-osx-arm64.yml](.github/workflows/build-test-osx-arm64.yml)
- [.github/workflows/build-test-osx-x86.jsonnet](.github/workflows/build-test-osx-x86.jsonnet)
- [.github/workflows/build-test-osx-x86.yml](.github/workflows/build-test-osx-x86.yml)
- [.github/workflows/libs/actions.libsonnet](.github/workflows/libs/actions.libsonnet)
- [.github/workflows/libs/docker.libsonnet](.github/workflows/libs/docker.libsonnet)
- [.github/workflows/libs/gha.libsonnet](.github/workflows/libs/gha.libsonnet)
- [.github/workflows/libs/semgrep.libsonnet](.github/workflows/libs/semgrep.libsonnet)
- [.github/workflows/libs/util.libsonnet](.github/workflows/libs/util.libsonnet)
- [.github/workflows/libs/windows.libsonnet](.github/workflows/libs/windows.libsonnet)
- [.github/workflows/lint.jsonnet](.github/workflows/lint.jsonnet)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/semgrep.jsonnet](.github/workflows/semgrep.jsonnet)
- [.github/workflows/semgrep.yml](.github/workflows/semgrep.yml)
- [.github/workflows/sync-with-PRO.jsonnet](.github/workflows/sync-with-PRO.jsonnet)
- [.github/workflows/sync-with-PRO.yml](.github/workflows/sync-with-PRO.yml)
- [.github/workflows/tests.jsonnet](.github/workflows/tests.jsonnet)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/trigger-semgrep-comparison-argo.jsonnet](.github/workflows/trigger-semgrep-comparison-argo.jsonnet)
- [.github/workflows/trigger-semgrep-comparison-argo.yml](.github/workflows/trigger-semgrep-comparison-argo.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [changelog.d/uv.changed](changelog.d/uv.changed)
- [cli/Makefile](cli/Makefile)
- [cli/pyproject.toml](cli/pyproject.toml)
- [cli/setup.py](cli/setup.py)
- [cli/src/semgrep/__init__.py](cli/src/semgrep/__init__.py)
- [cli/tests/check-markers](cli/tests/check-markers)
- [cli/uv.lock](cli/uv.lock)
- [dune-project](dune-project)
- [release_changes.md](release_changes.md)
- [semgrep.opam](semgrep.opam)
- [semgrep.opam.template](semgrep.opam.template)
- [setup.py](setup.py)
- [src/core/Version.ml](src/core/Version.ml)

</details>



This document describes Semgrep's Docker image build system, including the multi-stage Dockerfile, Alpine-based architecture, image variants, and multi-architecture build process using Depot.dev. For information about the release process that publishes these images, see [6.5 Release Process](#6.5). For the Python CLI packaging that gets bundled into the images, see [6.3 Python CLI Packaging](#6.3).

## Purpose and Scope

The Semgrep Docker images provide a containerized distribution of Semgrep that includes both the OCaml `semgrep-core` binary and the Python CLI (`pysemgrep`). The build process uses a multi-stage Dockerfile to minimize final image size while supporting multiple architectures (amd64/arm64) and variants (community edition, with pre-installed pro engine, and non-root).

## Image Variants

Semgrep produces three primary Docker image variants from a single [Dockerfile:1-438]():

| Variant | Build Stage | Purpose | Base User |
|---------|-------------|---------|-----------|
| `semgrep-oss` | `semgrep-oss` | Community edition with core + CLI | root |
| `semgrep-cli` | `semgrep-cli` | Pre-installed Pro Engine | root |
| `nonroot` | `nonroot` | Non-root user variant for restricted environments | `semgrep` (UID 1000) |

**Image Tagging Strategy**

The images are tagged using multiple strategies defined in [.github/workflows/build-test-docker.jsonnet:310-330]():

```
type=ref,event=pr              # pr-42
type=ref,event=branch           # develop
type=sha,event=branch           # sha-ab324a
type=semver,pattern={{version}} # 1.149.0
type=semver,pattern={{major}}.{{minor}} # 1.149
```

**Sources:** [Dockerfile:169-358](), [.github/workflows/build-test-docker.jsonnet:305-330](), [CHANGELOG.md:98-99]()

## Multi-Stage Build Architecture

```mermaid
graph TD
    subgraph "Stage 0: Source Preparation"
        BuildFiles["build-files (scratch)<br/>COPY source files"]
    end
    
    subgraph "Stage 1: Core Compilation"
        AlpineBase["alpine:3.23 base"]
        OpamInstall["Install opam + OCaml 5.3.0"]
        InstallDeps["make install-deps<br/>OPAM packages"]
        CompileCore["opam exec -- make core<br/>Build semgrep-core"]
        CoreBinary["bin/semgrep-core"]
        PyroCaml["install-pyro-caml<br/>Profiling support"]
    end
    
    subgraph "Stage 2: CLI Integration"
        AlpineCLI["alpine:3.23 (fresh)"]
        PythonSetup["Install python3, pip<br/>git, bash, jq, curl"]
        CopyCLI["COPY cli/ -> /pysemgrep"]
        PipInstall["pip install /pysemgrep"]
        CopyCore["COPY semgrep-core<br/>from Stage 1"]
        CopyPyro["COPY pyro-caml<br/>from Stage 1"]
        SemgrepOSS["semgrep-oss stage"]
    end
    
    subgraph "Stage 3: Pro Installation"
        ProInstall["RUN semgrep install-semgrep-pro<br/>--mount=type=secret,id=SEMGREP_APP_TOKEN"]
        SemgrepCLI["semgrep-cli stage"]
    end
    
    subgraph "Stage 4: Non-Root Variant"
        MoveCore["mv /usr/local/bin/semgrep-core<br/>to /home/semgrep/bin"]
        SetUser["USER semgrep"]
        NonRoot["nonroot stage"]
    end
    
    BuildFiles --> CompileCore
    AlpineBase --> OpamInstall
    OpamInstall --> InstallDeps
    InstallDeps --> CompileCore
    CompileCore --> CoreBinary
    CompileCore --> PyroCaml
    
    AlpineCLI --> PythonSetup
    PythonSetup --> CopyCLI
    CopyCLI --> PipInstall
    CoreBinary --> CopyCore
    PyroCaml --> CopyPyro
    CopyCore --> SemgrepOSS
    CopyPyro --> SemgrepOSS
    PipInstall --> SemgrepOSS
    
    SemgrepOSS --> ProInstall
    ProInstall --> SemgrepCLI
    
    SemgrepCLI --> MoveCore
    MoveCore --> SetUser
    SetUser --> NonRoot
```

**Stage Purposes:**

1. **build-files (scratch)**: Copies only source files needed for compilation to maximize Docker cache hits [Dockerfile:45-53]()
2. **semgrep-core-container**: Builds the OCaml core on Alpine with static linking [Dockerfile:103-158]()
3. **semgrep-oss**: Combines Python CLI with core binary in minimal Alpine image [Dockerfile:172-307]()
4. **semgrep-cli**: Adds pre-installed Pro Engine using build secrets [Dockerfile:320-332]()
5. **nonroot**: Security-hardened variant for rootless containers [Dockerfile:343-358]()

**Sources:** [Dockerfile:1-438](), [Makefile:111-115]()

## Base Image and Dependencies

### Alpine Linux 3.23

Semgrep uses Alpine Linux 3.23 as the base for all stages [Dockerfile:103](), [Dockerfile:172](). This version was bumped from 3.22 in release 1.146.0 [CHANGELOG.md:98-99]().

**Why Alpine:**
- Small image size (~5MB base)
- Static linking support via musl libc
- Security-focused minimal package set
- Fast package installation with `apk`

**Core Build Dependencies** (Stage 1):

```
apk add opam git build-base make rsync bubblewrap
```

Installed in [Dockerfile:110]()

**Runtime Dependencies** (Stage 2):

```
apk add git git-lfs openssh bash jq curl python3 py3-setuptools
```

Installed in [Dockerfile:215-216]()

### OCaml Toolchain

The core is built with OCaml 5.3.0 using a custom compiler fork [Dockerfile:118]():

```dockerfile
RUN opam init --disable-sandboxing -v && opam switch create 5.3.0 -v
```

The compiler fork is pinned via `make pin-ocaml-fork` [Dockerfile:138](), which references [semgrep.opam:122]():

```
["ocaml-variants.5.3.0" "git+https://github.com/semgrep/ocaml.git#8521d35f98c3bbd7fdcb6678bf120b334b4b6a9c"]
```

**Sources:** [Dockerfile:103-158](), [semgrep.opam:122](), [CHANGELOG.md:98-99](), [Dockerfile:215-216]()

## Core Compilation Stage

### Dependency Installation

The Docker build maximizes cache hits by copying only dependency-related files first [Dockerfile:122-136]():

```dockerfile
COPY Makefile cygwin-env.mk semgrep.opam ./
COPY dev/required.opam dev/
COPY scripts/build-static-libcurl.sh scripts/
COPY scripts/validate-compiler-sha.sh scripts/
COPY scripts/pick-lockfile.sh scripts/
COPY opam-lockfiles/ ./opam-lockfiles
COPY libs/ocaml-tree-sitter-core libs/ocaml-tree-sitter-core
COPY cli/src/semgrep/semgrep_interfaces cli/src/semgrep/semgrep_interfaces
```

Then installs dependencies:

```dockerfile
RUN make pin-ocaml-fork
RUN make install-deps
```

This invokes [Makefile:281-291]() which installs locked OPAM packages.

### Core Build Process

```mermaid
sequenceDiagram
    participant Docker as Docker Build
    participant Makefile
    participant Dune
    participant OpamExec as opam exec
    
    Docker->>Makefile: make core
    Makefile->>Dune: dune build _build/install/default/bin/semgrep-core
    Dune->>OpamExec: Compile OCaml sources
    OpamExec->>Dune: Static linked binary
    Dune->>Makefile: bin/semgrep-core
    Makefile->>Docker: Binary ready
    
    Docker->>Docker: ./bin/semgrep-core -version
    Docker->>Docker: validate-compiler-sha.sh
```

The build command [Dockerfile:151]():

```dockerfile
RUN opam exec -- make core
```

Invokes [Makefile:105-109]() which builds the core binary and osemgrep variant. The binary is validated with [Dockerfile:154-155]().

### Profiling Support

Pyro-caml profiler is installed for production profiling [Dockerfile:158]():

```dockerfile
RUN opam exec -- make install-pyro-caml
```

This enables the `--profile` flag for continuous profiling to Pyroscope backend [Makefile:301-303]().

**Sources:** [Dockerfile:122-158](), [Makefile:105-109](), [Makefile:281-303]()

## CLI Integration Stage

### Python Environment Setup

The CLI stage starts fresh from Alpine 3.23 to avoid carrying build dependencies [Dockerfile:172-216]():

**Package Installation Strategy:**

```dockerfile
RUN apk upgrade --no-cache && \
    apk add --no-cache --virtual=.run-deps \
    git git-lfs openssh \
    bash jq curl python3 py3-setuptools
```

This uses `.run-deps` virtual package for clean removal if needed. The `py3-setuptools` is required for OpenTelemetry runtime [Dockerfile:214]().

### CLI Installation

```dockerfile
COPY cli ./
RUN apk add --no-cache --virtual=.build-deps build-base make py3-pip && \
     pip install /pysemgrep --break-system-packages &&\
     apk del .build-deps
```

The `--break-system-packages` flag is used because Alpine doesn't ship Python by default, so global installation is safe [Dockerfile:235-243]().

### Binary Integration

The core and profiler binaries are copied from the build stage:

```dockerfile
COPY --from=semgrep-core-container /src/semgrep/_build/default/src/main/Main.exe /usr/local/bin/semgrep-core
COPY --from=semgrep-core-container /root/.opam/5.3.0/bin/pyro-caml /usr/bin/pyro-caml
```

A symlink is created for osemgrep [Dockerfile:251]():

```dockerfile
RUN ln -s semgrep-core /usr/local/bin/osemgrep
```

**Sources:** [Dockerfile:172-251](), [cli/setup.py:1-74]()

## Environment Configuration

### Environment Variables

The image sets several environment variables [Dockerfile:264-265]():

```dockerfile
ENV SEMGREP_IN_DOCKER=1 \
    SEMGREP_USER_AGENT_APPEND="Docker"
```

These affect behavior in [src/osemgrep/core/Metrics_.ml]() and [cli/src/semgrep/]() to identify Docker execution context.

### Working Directory and User Setup

```dockerfile
WORKDIR /src
RUN adduser -D -u 1000 -h /home/semgrep semgrep \
    && chown semgrep /src
```

The `/src` workdir matches the documented usage pattern:

```bash
docker run --rm -v "${PWD}:/src" semgrep/semgrep semgrep --config=auto
```

### Git Configuration

To support rootless containers, git safe.directory is configured [Dockerfile:282-284]():

```dockerfile
RUN printf "[safe]\n	directory = /src"  > ~root/.gitconfig
RUN printf "[safe]\n	directory = /src"  > ~semgrep/.gitconfig && \
	chown semgrep:semgrep ~semgrep/.gitconfig
```

### CMD vs ENTRYPOINT

The image uses `CMD` instead of `ENTRYPOINT` [Dockerfile:286-307]():

```dockerfile
CMD ["semgrep", "--help"]
```

This design choice allows CI providers like GitLab to run other commands in the container without overriding the entrypoint [Dockerfile:292-295]().

**Sources:** [Dockerfile:258-307]()

## Pro Engine Installation

### Secret-Based Installation

The `semgrep-cli` stage installs semgrep-pro using Docker build secrets [Dockerfile:319-332]():

```dockerfile
FROM semgrep-oss AS semgrep-cli

RUN --mount=type=secret,id=SEMGREP_APP_TOKEN if [ -f /run/secrets/SEMGREP_APP_TOKEN ]; then ( SEMGREP_APP_TOKEN=$(cat /run/secrets/SEMGREP_APP_TOKEN) semgrep install-semgrep-pro --debug ); else ( echo "SEMGREP_APP_TOKEN secret not set, skipping semgrep-pro install" >&2 ); fi

RUN rm -rf /root/.semgrep
```

This requires the secret to be passed during build [.github/workflows/libs/semgrep.libsonnet:325-326]():

```
docker build --secret id=SEMGREP_APP_TOKEN ...
```

The secret is only used in GitHub Actions and is cleaned up after installation [Dockerfile:329]().

**Sources:** [Dockerfile:319-332](), [.github/workflows/libs/semgrep.libsonnet:325-326]()

## Non-Root Variant

The `nonroot` stage provides a security-hardened image for environments requiring non-privileged execution [Dockerfile:343-358]():

```dockerfile
FROM semgrep-cli AS nonroot

RUN rm /usr/local/bin/osemgrep && \
    mkdir /home/semgrep/bin && \
    mv /usr/local/bin/semgrep-core /home/semgrep/bin && \
    ln -s semgrep-core /home/semgrep/bin/osemgrep && \
    chown semgrep:semgrep /home/semgrep/bin

ENV PATH="$PATH:/home/semgrep/bin"

USER semgrep
```

**Key Differences:**
- Binaries moved from `/usr/local/bin` to `/home/semgrep/bin` for write access
- Enables `semgrep install-semgrep-pro` to work as non-root user
- PATH updated to include new binary location

**Limitation:** The root `semgrep-cli` stage is still default because mounting volumes with `-v "${PWD}:/src"` causes permissions errors when run as non-root [Dockerfile:337-340]().

**Sources:** [Dockerfile:335-358]()

## Multi-Architecture Build Process

### Depot.dev Integration

Semgrep uses [depot.dev](https://depot.dev) for accelerated multi-architecture builds [Dockerfile:62-76]():

```
# TL;DR this used to be too slow but our use of https://depot.dev to accelerate
# our docker build made this a viable and simpler option.
```

The build supports `linux/amd64` and `linux/arm64` platforms [.github/workflows/libs/docker.libsonnet:18]().

### Build Workflow

```mermaid
graph LR
    subgraph "GitHub Actions"
        Trigger["PR or develop push"]
        Checkout["actions/checkout"]
        SetupDepot["depot/setup-action"]
    end
    
    subgraph "Depot.dev"
        BuildAMD64["Build linux/amd64<br/>Cached layers"]
        BuildARM64["Build linux/arm64<br/>Cached layers"]
        Merge["Create manifest list"]
    end
    
    subgraph "Outputs"
        Artifact["GHA Artifact<br/>semgrep-docker-image-artifact"]
        Registry["Docker Registry<br/>semgrep/semgrep:tag"]
    end
    
    Trigger --> Checkout
    Checkout --> SetupDepot
    SetupDepot --> BuildAMD64
    SetupDepot --> BuildARM64
    BuildAMD64 --> Merge
    BuildARM64 --> Merge
    Merge --> Artifact
    Merge --> Registry
```

The build is defined in [.github/workflows/build-test-docker.jsonnet:1-170]() and uses:

- `depot/setup-action` for Depot CLI [.github/workflows/libs/uses.libsonnet:depot.setup_action]()
- `depot/build-push-action` for multi-arch build [.github/workflows/libs/uses.libsonnet:depot.build_push_action]()

**Build Arguments:**

The Dockerfile receives metadata via build args [Dockerfile:51-61]():

```
VCS_REF_HEAD_NAME
VCS_REF_HEAD_REVISION
GITHUB_SERVER_URL
GITHUB_REPOSITORY
GITHUB_SHA
GITHUB_RUN_ID
GITHUB_WORKFLOW
```

These are set by the workflow [.github/workflows/libs/docker.libsonnet:48-62]().

**Sources:** [Dockerfile:62-76](), [.github/workflows/build-test-docker.jsonnet:1-170](), [.github/workflows/libs/docker.libsonnet:18-65]()

## Auxiliary Build Targets

### Python Wheel Building

The `semgrep-wheel` stage produces Python wheels for PyPI distribution [Dockerfile:363-395]():

```dockerfile
FROM python:3.11-alpine AS semgrep-wheel

WORKDIR /semgrep
RUN apk add --no-cache build-base zip bash libffi-dev

COPY cli ./cli
COPY --from=semgrep-core-container /src/semgrep/_build/default/src/main/Main.exe cli/src/semgrep/bin/semgrep-core
COPY scripts/ ./scripts/

RUN scripts/build-wheels.sh && scripts/validate-wheel.sh cli/dist/*musllinux*.whl
```

This builds both source distributions and binary wheels for Alpine (musllinux) and glibc-based systems (manylinux) [cli/setup.py:61-64]().

**Wheel Extraction:**

A scratch stage extracts only the wheels [Dockerfile:393-395]():

```dockerfile
FROM scratch AS semgrep-wheel-binaries
COPY --from=semgrep-wheel /semgrep/cli/dist/*musllinux*.whl /
```

### Performance Testing

The `performance-tests` stage exposes benchmarks [Dockerfile:433-437]():

```dockerfile
FROM semgrep-oss AS performance-tests
COPY perf /semgrep/perf
RUN apk add --no-cache make
WORKDIR /semgrep/perf
ENTRYPOINT ["make"]
```

This is used by [.github/workflows/tests.jsonnet:52-68]() to run performance tests in CI.

**Sources:** [Dockerfile:363-437](), [cli/setup.py:40-65](), [.github/workflows/tests.jsonnet:52-68]()

## Build Optimization Strategies

### Layer Caching

The multi-stage build maximizes Docker layer caching:

1. **Dependency files first** [Dockerfile:128-135]() - Copied before source code
2. **Separate build context** [Dockerfile:45-53]() - Source files in dedicated stage
3. **Incremental builds** - OPAM cache persisted via setup-ocaml action [.github/workflows/libs/semgrep.libsonnet:169-178]()

### Static Linking

The OCaml core is statically linked [Dockerfile:8-9]():

```
# First, we build a fully *static* 'semgrep-core' binary on Alpine. This
# binary does not even depend on Glibc because Alpine uses Musl instead
```

This eliminates runtime library dependencies and enables copying the binary between stages without compatibility issues.

### Build Time Optimizations

**Parallel package installation:**

```dockerfile
OPAMSOLVERTIMEOUT=1500 LWT_DISCOVER_ARGUMENTS="--use-libev true" LIBRARY_PATH="$(HOMEBREW_PREFIX)/lib:$(LIBRARY_PATH)" opam install --locked --update-invariant --confirm-level=unsafe-yes -y --deps-only $(REQUIRED_DEPS)
```

From [Makefile:288-289](), using:
- `--locked` for exact version pinning
- `--confirm-level=unsafe-yes` to skip prompts
- Extended timeout for large dependency graphs

**Sources:** [Dockerfile:8-9](), [Dockerfile:45-53](), [Dockerfile:128-135](), [Makefile:288-289]()

## Testing and Validation

### Core Tests in Docker

The `semgrep-core-test` stage runs unit tests [Dockerfile:397-413]():

```dockerfile
FROM semgrep-core-container AS semgrep-core-test

RUN git init

COPY cli/tests/default/e2e/targets/ls ./cli/tests/default/e2e/targets/ls
COPY scripts/run-core-test ./scripts/run-core-test
COPY scripts/make-symlinks ./scripts/make-symlinks
COPY tests ./tests
RUN ln -s _build/default/src/tests/test.exe test

RUN opam exec -- make build-core-test

CMD ["opam", "exec", "--", "make", "test", "core-test-e2e"]
```

### Wheel Validation

The `semgrep-wheel-test` stage validates Python wheels [Dockerfile:416-424]():

```dockerfile
FROM ubuntu:latest AS semgrep-wheel-test
COPY --from=semgrep-wheel-binaries / /wheels
RUN apt-get update && apt-get install --no-install-recommends  -y python3-pip
RUN pip install --no-cache-dir /wheels/*.whl
RUN semgrep --version
RUN echo '1==1' | semgrep -l python -e '$X == $X' -
```

This ensures the wheel installs correctly and basic functionality works.

**Sources:** [Dockerfile:397-424]()

## Build Artifacts and Publishing

### GitHub Actions Artifacts

The build produces a tarball artifact for use by other workflows [.github/workflows/build-test-docker.jsonnet:82-91]():

```
artifact-name: semgrep-docker-image-artifact
```

This contains the image digest and metadata for subsequent jobs.

### Docker Registry Publishing

Images are pushed to Docker Hub with multiple tags [.github/workflows/tests.jsonnet:339-343]():

```
docker-tags:
  type=ref,event=pr
  type=ref,event=branch  
  type=sha,event=branch
```

Production releases add version tags via [.github/workflows/release.yml]().

**Image Locations:**
- Docker Hub: `semgrep/semgrep:${tag}`
- Internal ECR: `338683922796.dkr.ecr.us-west-2.amazonaws.com/semgrep/semgrep-proprietary` [.github/workflows/libs/docker.libsonnet:20]()

**Sources:** [.github/workflows/build-test-docker.jsonnet:82-91](), [.github/workflows/tests.jsonnet:333-351](), [.github/workflows/libs/docker.libsonnet:20]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/nightly.jsonnet](.github/workflows/nightly.jsonnet)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/test-e2e-semgrep-ci.jsonnet](.github/workflows/test-e2e-semgrep-ci.jsonnet)
- [.github/workflows/test-e2e-semgrep-ci.yml](.github/workflows/test-e2e-semgrep-ci.yml)
- [.gitignore](.gitignore)
- [opam-lockfiles/semgrep.opam.linux-amd64.locked](opam-lockfiles/semgrep.opam.linux-amd64.locked)
- [opam-lockfiles/semgrep.opam.linux-arm64.locked](opam-lockfiles/semgrep.opam.linux-arm64.locked)
- [opam-lockfiles/semgrep.opam.mac-arm64.locked](opam-lockfiles/semgrep.opam.mac-arm64.locked)
- [opam-lockfiles/semgrep.opam.mac-x86.locked](opam-lockfiles/semgrep.opam.mac-x86.locked)
- [opam-lockfiles/semgrep.opam.windows-x86.locked](opam-lockfiles/semgrep.opam.windows-x86.locked)
- [perf/README.md](perf/README.md)
- [scripts/pick-lockfile.sh](scripts/pick-lockfile.sh)
- [scripts/release/bump](scripts/release/bump)
- [scripts/release/linuxbrew.Dockerfile](scripts/release/linuxbrew.Dockerfile)
- [src/configuring/dune](src/configuring/dune)

</details>



## Purpose and Scope

This document describes the process for releasing new versions of Semgrep to production. It covers version bumping, release branch creation, automated testing, multi-platform builds, and distribution to PyPI, Docker Hub, Homebrew, and GitHub Releases.

For information about version synchronization across the codebase, see [Version Management](#6.1). For details about the build system and dependency management, see [OCaml Build System](#6.2) and [Python CLI Packaging](#6.3). For Docker-specific build details, see [Docker Images](#6.4).

---

## Release Workflow Overview

The release process is initiated manually via GitHub Actions and proceeds through automated stages:

```mermaid
graph TB
    Manual["Manual Trigger<br/>.github/workflows/start-release.yml<br/>workflow_dispatch"]
    CreateBranch["Create Release Branch<br/>SEMGREP_RELEASE_BRANCH<br/>e.g., release-1.2.3"]
    BumpVersion["Bump Version Numbers<br/>scripts/release/bump<br/>Updates __init__.py, Version.ml, setup.py"]
    RunTests["Run Test Suite<br/>.github/workflows/tests.yml<br/>Unit + E2E + Benchmarks"]
    BuildArtifacts["Build Multi-Platform Artifacts<br/>Linux x86/ARM64<br/>macOS x86/ARM64<br/>Windows x86"]
    BuildDocker["Build Docker Images<br/>Dockerfile multi-stage<br/>Multi-arch via Depot"]
    PublishPyPI["Publish to PyPI<br/>semgrep package<br/>Python wheels"]
    PublishDocker["Publish to Docker Hub<br/>semgrep/semgrep:version<br/>semgrep/semgrep:latest"]
    CreateGitHubRelease["Create GitHub Release<br/>release.yml workflow<br/>Release notes + artifacts"]
    UpdateHomebrew["Update Homebrew Formula<br/>Homebrew automation<br/>or manual PR"]
    E2EValidation["E2E Validation<br/>test-e2e-semgrep-ci.yml<br/>Docker image testing"]
    
    Manual --> CreateBranch
    CreateBranch --> BumpVersion
    BumpVersion --> RunTests
    RunTests --> BuildArtifacts
    BuildArtifacts --> BuildDocker
    BuildDocker --> PublishDocker
    BuildArtifacts --> PublishPyPI
    PublishPyPI --> CreateGitHubRelease
    PublishDocker --> CreateGitHubRelease
    CreateGitHubRelease --> UpdateHomebrew
    PublishDocker --> E2EValidation
    
    style Manual fill:#fff4e1
    style BumpVersion fill:#ffe1e1
    style PublishPyPI fill:#e1f5ff
    style PublishDocker fill:#e1f5ff
```

**Diagram: Release Pipeline Flow**

The release process follows a linear pipeline with validation gates. The process is triggered manually but executes automatically once initiated. Critical validation occurs at the testing stage before any artifacts are built or published.

Sources: High-level diagrams (Diagram 3), [scripts/release/bump:1-120]()

---

## Version Bumping

### Version File Updates

The [scripts/release/bump:1-120]() script synchronizes version numbers across four key files:

| File | Update Pattern | Line Range |
|------|----------------|------------|
| `cli/src/semgrep/__init__.py` | `__VERSION__ = "X.Y.Z"` | [scripts/release/bump:32-38]() |
| `src/core/Version.ml` | `let version = "X.Y.Z"` | [scripts/release/bump:42-51]() |
| `setup.py` | `version="X.Y.Z"` | [scripts/release/bump:53-64]() |
| `cli/setup.py` | `version="X.Y.Z"` | [scripts/release/bump:66-74]() |

### Bump Script Operation

```mermaid
sequenceDiagram
    participant Workflow as start-release.yml
    participant Script as scripts/release/bump
    participant Git as Git Repository
    
    Workflow->>Script: Set SEMGREP_RELEASE_NEXT_VERSION
    Workflow->>Script: Set SEMGREP_RELEASE_BRANCH
    
    Script->>Script: Validate version format (*.*.*)
    Script->>Script: Check current branch matches SEMGREP_RELEASE_BRANCH
    
    Script->>Git: Update cli/src/semgrep/__init__.py
    Script->>Git: Update src/core/Version.ml
    Script->>Git: Update setup.py
    Script->>Git: Update cli/setup.py
    
    Script->>Script: Validate no unexpected changes
    Script->>Git: Stage all version files
    
    Git-->>Workflow: Ready for commit
```

**Diagram: Version Bumping Sequence**

The bump script uses platform-specific `sed` commands ([scripts/release/bump:18-24]()) to perform in-place replacements. It validates that only expected files are modified ([scripts/release/bump:115-119]()).

### Platform-Specific Sed Handling

The script detects the OS and uses appropriate `sed` syntax:
- **Linux**: `sed -i -e` for in-place editing
- **macOS**: `sed -i ''` (different syntax for BSD sed)

This ensures the script works across CI environments without manual intervention.

Sources: [scripts/release/bump:1-120](), [scripts/release/bump:9-24](), [scripts/release/bump:76-85]()

---

## Release Branch Strategy

### Branch Naming Convention

Release branches follow the pattern: `release-X.Y.Z`

The branch name is controlled by the `SEMGREP_RELEASE_BRANCH` environment variable, which is validated at script execution time ([scripts/release/bump:99-111]()).

### Branch Creation Workflow

```mermaid
graph LR
    Develop["develop branch<br/>Latest development"]
    ReleaseBranch["release-X.Y.Z<br/>Version-specific branch"]
    VersionCommit["Version bump commit<br/>Automated by bump script"]
    
    Develop -->|"checkout -b"| ReleaseBranch
    ReleaseBranch -->|"scripts/release/bump"| VersionCommit
    VersionCommit -->|"triggers"| CI["CI/CD Pipeline<br/>tests.yml + release.yml"]
```

**Diagram: Release Branch Creation**

The script enforces that the user is on the correct release branch before proceeding. If not, it provides explicit instructions for creating the branch from `develop` ([scripts/release/bump:102-111]()).

Sources: [scripts/release/bump:99-111]()

---

## Platform-Specific Lockfiles

### Lockfile Selection

Semgrep maintains separate OPAM dependency lockfiles for each platform-architecture combination:

| Platform | Architecture | Lockfile |
|----------|-------------|----------|
| Linux | x86_64 (amd64) | `opam-lockfiles/semgrep.opam.linux-amd64.locked` |
| Linux | ARM64 | `opam-lockfiles/semgrep.opam.linux-arm64.locked` |
| macOS | x86_64 | `opam-lockfiles/semgrep.opam.mac-x86.locked` |
| macOS | ARM64 | `opam-lockfiles/semgrep.opam.mac-arm64.locked` |
| Windows | x86_64 | `opam-lockfiles/semgrep.opam.windows-x86.locked` |

### Lockfile Picker Script

```mermaid
flowchart TD
    Start["scripts/pick-lockfile.sh"]
    CheckEnv{"SEMGREP_OPAM_NO_LOCK<br/>set?"}
    DetectOS["Detect OS<br/>uname -s"]
    DetectArch["Detect Architecture<br/>uname -m"]
    NormalizeOS["Normalize OS name<br/>darwin→mac<br/>msys/mingw→windows"]
    NormalizeArch["Normalize arch<br/>aarch64→arm64<br/>amd64→x86"]
    DockerPatch{"linux-x86?"}
    PatchArch["Patch to amd64<br/>for Docker"]
    CopyLockfile["Copy platform lockfile<br/>to semgrep.opam.locked"]
    Success["Exit 0"]
    Fail["Exit 1 or 0<br/>based on --strict"]
    
    Start --> CheckEnv
    CheckEnv -->|Yes| Success
    CheckEnv -->|No| DetectOS
    DetectOS --> DetectArch
    DetectArch --> NormalizeOS
    NormalizeOS --> NormalizeArch
    NormalizeArch --> DockerPatch
    DockerPatch -->|Yes| PatchArch
    DockerPatch -->|No| CopyLockfile
    PatchArch --> CopyLockfile
    CopyLockfile -->|Success| Success
    CopyLockfile -->|Failure| Fail
```

**Diagram: Platform Lockfile Selection Logic**

The [scripts/pick-lockfile.sh:1-48]() script automatically selects the appropriate lockfile during build time. It handles special cases like Docker (Linux x86 becomes amd64) and supports a `--strict` mode for CI environments.

Sources: [scripts/pick-lockfile.sh:1-48](), [opam-lockfiles/semgrep.opam.linux-amd64.locked:1-340](), [opam-lockfiles/semgrep.opam.linux-arm64.locked:1-340](), [opam-lockfiles/semgrep.opam.mac-arm64.locked:1-336](), [opam-lockfiles/semgrep.opam.mac-x86.locked:1-336](), [opam-lockfiles/semgrep.opam.windows-x86.locked:1-347]()

---

## Automated Testing During Release

### Test Stages

The release process includes multiple validation stages:

| Stage | Purpose | Workflow File |
|-------|---------|--------------|
| Unit Tests | Validate core functionality | `.github/workflows/tests.yml` |
| E2E CI Tests | Test Docker image + semgrep ci | `.github/workflows/test-e2e-semgrep-ci.yml` |
| Benchmarks | Monitor performance regressions | `perf/run-benchmarks` |
| Homebrew Build | Validate macOS formula | `.github/workflows/nightly.yml` |
| Dogfooding | Run Semgrep on itself | `.circleci/config.yml` |

### E2E Testing Flow

```mermaid
sequenceDiagram
    participant Workflow as test-e2e-semgrep-ci.yml
    participant Docker as semgrep/semgrep-nightly:develop
    participant E2ERepo as semgrep/e2e repository
    participant SemgrepApp as Semgrep App Platform
    
    Workflow->>Docker: Get docker_tag input
    Workflow->>Docker: Pull image
    
    Note over Workflow,Docker: Basic CI Test
    Workflow->>Docker: Run semgrep ci on semgrep repo
    Docker->>SemgrepApp: Upload findings
    SemgrepApp-->>Docker: Exit code 0 (success)
    
    Note over Workflow,E2ERepo: Fail-Open Test
    Workflow->>Docker: Remove git binary
    Workflow->>Docker: Run semgrep ci --suppress-errors
    Docker-->>Workflow: Exit code 0 (fail-open working)
    
    Note over Workflow,E2ERepo: PR Test
    Workflow->>E2ERepo: Create test PR
    Workflow->>E2ERepo: Bump version in PR
    E2ERepo->>Docker: Trigger semgrep ci in PR
    Docker->>SemgrepApp: Report only new findings
    Workflow->>E2ERepo: Wait for checks to complete
```

**Diagram: E2E Testing Sequence**

The E2E tests validate three critical scenarios:
1. **Basic functionality**: Semgrep CI runs successfully
2. **Fail-open behavior**: Errors don't break CI ([.github/workflows/test-e2e-semgrep-ci.jsonnet:99-134]())
3. **Differential scanning**: Only new findings reported on PRs ([.github/workflows/test-e2e-semgrep-ci.jsonnet:208-253]())

Sources: [.github/workflows/test-e2e-semgrep-ci.yml:1-198](), [.github/workflows/test-e2e-semgrep-ci.jsonnet:1-326]()

---

## Distribution Channels

### PyPI Publication

Python wheels are built for each platform and published to PyPI as the `semgrep` package. The package includes:
- Python CLI code from `cli/`
- Bundled `semgrep-core` binary for the target platform
- Version synchronized across `setup.py` and `cli/setup.py`

### Docker Hub Publication

Docker images are published to two registries:

| Image | Tag Pattern | Purpose |
|-------|------------|---------|
| `semgrep/semgrep` | `X.Y.Z`, `latest` | Production releases |
| `semgrep/semgrep-nightly` | `develop`, `SHA` | Development builds |

Multi-architecture images are built using Depot.dev for efficient cross-platform builds without emulation.

### Homebrew Formula

The Homebrew formula is maintained at:
```
https://github.com/Homebrew/homebrew-core/blob/master/Formula/s/semgrep.rb
```

The formula is typically updated by Homebrew's automated bots, but can be manually updated via PR. The nightly workflow ([.github/workflows/nightly.yml:1-38]()) validates that the current formula still builds with the `develop` branch.

### Homebrew Validation

```mermaid
graph TB
    NightlyWorkflow[".github/workflows/nightly.yml"]
    BrewUpdate["brew update<br/>HOMEBREW_NO_INSTALL_FROM_API=1"]
    BrewInstall["brew install semgrep --HEAD<br/>Build from develop branch"]
    BrewTest["brew test semgrep --HEAD<br/>Validate installation"]
    NotifySlack["Notify on Slack<br/>If build fails"]
    
    NightlyWorkflow --> BrewUpdate
    BrewUpdate --> BrewInstall
    BrewInstall --> BrewTest
    BrewTest -->|Failure| NotifySlack
    
    style BrewInstall fill:#ffe1e1
    style NotifySlack fill:#fff4e1
```

**Diagram: Nightly Homebrew Validation**

The nightly build ([.github/workflows/nightly.jsonnet:33-55]()) ensures the formula remains compatible with ongoing development, catching issues before release.

### GitHub Release

The final step creates a GitHub Release with:
- Release notes (stored in `scripts/release/release_body.txt`)
- Source code archives
- Binary artifacts for each platform
- Links to PyPI and Docker Hub

Sources: [.github/workflows/nightly.yml:1-38](), [.github/workflows/nightly.jsonnet:1-78](), [scripts/release/linuxbrew.Dockerfile:1-26](), [.gitignore:219]()

---

## Build Artifacts and Outputs

### Generated Files During Release

The following files are generated during the release process and should not be committed:

| File/Directory | Purpose | Gitignored |
|----------------|---------|-----------|
| `scripts/release/release_body.txt` | GitHub release notes | Yes ([.gitignore:219]()) |
| `cli/src/semgrep/bin/*` (except `__init__.py`) | Compiled binaries | Yes ([.gitignore:190-191]()) |
| `dist/`, `build/` | Python build artifacts | Yes ([.gitignore:43-44]()) |
| `semgrep.opam.locked` | Platform-specific lockfile copy | Yes ([.gitignore:11]()) |

### Binary Bundling

The Python package bundles the OCaml `semgrep-core` binary:
- Binary is statically linked for portability
- Included in wheel distribution
- Platform-specific (one wheel per OS/architecture)
- Stored in `cli/src/semgrep/bin/` during build

Sources: [.gitignore:189-192](), [.dockerignore:190-192](), [.gitignore:219]()

---

## Benchmarking and Performance Monitoring

### Benchmark Upload

Benchmark results are uploaded to the Semgrep metrics dashboard:
```
https://dashboard.semgrep.dev/metrics
```

Metrics are tracked with naming convention:
```
semgrep.bench.<benchmark_name>.<variant>.total-time
```

Example metrics:
- `semgrep.bench.njs.std.total-time`
- `semgrep.bench.zulip.fast.total-time`

### Benchmark Comparison

The `perf/compare-perf` script checks for performance regressions by comparing:
- Current version vs. baseline (e.g., latest release)
- Different optimization variants (standard, fast, etc.)

If benchmarks deviate significantly, the release pipeline may post warnings or block the release depending on severity.

Sources: [perf/README.md:1-162](), [perf/README.md:52-59]()

---

## Troubleshooting Release Issues

### Common Issues

| Issue | Symptoms | Resolution |
|-------|----------|------------|
| Wrong branch | Script fails with branch mismatch error | Checkout correct release branch ([scripts/release/bump:102-111]()) |
| Version format invalid | Script exits with "suspicious release ID" | Use semantic version X.Y.Z ([scripts/release/bump:89-97]()) |
| Unexpected file changes | Script fails validation check | Review changes, ensure only version files modified ([scripts/release/bump:115-119]()) |
| Lockfile not found | Build fails with missing lockfile | Run `scripts/pick-lockfile.sh` or check platform support |
| E2E tests fail | CI job failure notification | Check Docker image availability, validate credentials |

### Debug Docker Images Locally

To test release Docker images locally:

```bash
# Pull the development image
docker pull semgrep/semgrep-nightly:develop

# Run with mounted local code
docker run -v "$(pwd)":/home/semgrep/code -it semgrep/semgrep-nightly:develop

# Inside container, validate semgrep
semgrep --version
semgrep ci
```

This workflow is documented for troubleshooting CI issues ([perf/README.md:126-162]()).

### Homebrew Debug Environment

For debugging Homebrew release issues on Linux:

```bash
# Build and run the debug environment
docker build -t brew -f scripts/release/linuxbrew.Dockerfile .
docker run -it brew

# Inside container
brew install semgrep --HEAD
brew test semgrep
```

Sources: [perf/README.md:126-162](), [scripts/release/linuxbrew.Dockerfile:1-26](), [scripts/release/bump:115-119]()

---

## Environment Variables

### Release Configuration

| Variable | Purpose | Set By | Example |
|----------|---------|--------|---------|
| `SEMGREP_RELEASE_NEXT_VERSION` | Target version number | Workflow | `1.2.3` |
| `SEMGREP_RELEASE_BRANCH` | Release branch name | Workflow | `release-1.2.3` |
| `SEMGREP_OPAM_NO_LOCK` | Skip lockfile selection | Developer | `1` |
| `HOMEBREW_NO_INSTALL_FROM_API` | Force Homebrew local build | Nightly workflow | `1` |

### Testing Environment

| Variable | Purpose | Workflow |
|----------|---------|----------|
| `SEMGREP_APP_TOKEN` | Authenticate to Semgrep App | E2E tests ([.github/workflows/test-e2e-semgrep-ci.yml:46]()) |
| `SEMGREP_APP_URL` | Override backend URL | E2E fail-open test ([.github/workflows/test-e2e-semgrep-ci.jsonnet:104]()) |
| `SEMGREP_USER_AGENT_APPEND` | Identify test traffic | E2E tests ([.github/workflows/test-e2e-semgrep-ci.jsonnet:105]()) |

Sources: [scripts/release/bump:5-7](), [scripts/pick-lockfile.sh:7-9](), [.github/workflows/nightly.jsonnet:18-24](), [.github/workflows/test-e2e-semgrep-ci.jsonnet:79-106]()

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/nightly.jsonnet](.github/workflows/nightly.jsonnet)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/test-e2e-semgrep-ci.jsonnet](.github/workflows/test-e2e-semgrep-ci.jsonnet)
- [.github/workflows/test-e2e-semgrep-ci.yml](.github/workflows/test-e2e-semgrep-ci.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [changelog.d/uv.changed](changelog.d/uv.changed)
- [cli/Makefile](cli/Makefile)
- [cli/pyproject.toml](cli/pyproject.toml)
- [cli/setup.py](cli/setup.py)
- [cli/src/semgrep/__init__.py](cli/src/semgrep/__init__.py)
- [cli/tests/check-markers](cli/tests/check-markers)
- [cli/uv.lock](cli/uv.lock)
- [dune-project](dune-project)
- [opam-lockfiles/semgrep.opam.linux-amd64.locked](opam-lockfiles/semgrep.opam.linux-amd64.locked)
- [opam-lockfiles/semgrep.opam.linux-arm64.locked](opam-lockfiles/semgrep.opam.linux-arm64.locked)
- [opam-lockfiles/semgrep.opam.mac-arm64.locked](opam-lockfiles/semgrep.opam.mac-arm64.locked)
- [opam-lockfiles/semgrep.opam.mac-x86.locked](opam-lockfiles/semgrep.opam.mac-x86.locked)
- [opam-lockfiles/semgrep.opam.windows-x86.locked](opam-lockfiles/semgrep.opam.windows-x86.locked)
- [perf/README.md](perf/README.md)
- [release_changes.md](release_changes.md)
- [scripts/pick-lockfile.sh](scripts/pick-lockfile.sh)
- [scripts/release/bump](scripts/release/bump)
- [scripts/release/linuxbrew.Dockerfile](scripts/release/linuxbrew.Dockerfile)
- [semgrep.opam](semgrep.opam)
- [semgrep.opam.template](semgrep.opam.template)
- [setup.py](setup.py)
- [src/configuring/dune](src/configuring/dune)
- [src/core/Version.ml](src/core/Version.ml)

</details>



## Purpose and Scope

This document describes how Semgrep manages external dependencies across its hybrid OCaml/Python architecture. It covers OPAM-based OCaml dependency management with platform-specific lockfiles, Python dependency management using `uv`, and the build-time processes that install these dependencies. For information about version synchronization across release artifacts, see [Version Management](#6.1). For information about the build systems themselves, see [OCaml Build System](#6.2) and [Python CLI Packaging](#6.3).

---

## Overview

Semgrep's dependency management spans two language ecosystems with distinct approaches:

| Language | Package Manager | Lockfile Strategy | Primary Files |
|----------|----------------|-------------------|---------------|
| OCaml | OPAM 2.0 | Platform-specific lockfiles | `semgrep.opam`, `opam-lockfiles/*.locked` |
| Python | uv (formerly pipenv) | Single cross-platform lockfile | `cli/uv.lock`, `cli/pyproject.toml` |

```mermaid
graph TB
    subgraph "OCaml Dependencies"
        DuneProject["dune-project<br/>Package definitions"]
        OpamTemplate["semgrep.opam.template<br/>Pin-depends"]
        OpamFile["semgrep.opam<br/>Generated"]
        LinuxAmd64["opam-lockfiles/<br/>semgrep.opam.linux-amd64.locked"]
        LinuxArm64["opam-lockfiles/<br/>semgrep.opam.linux-arm64.locked"]
        MacX86["opam-lockfiles/<br/>semgrep.opam.mac-x86.locked"]
        MacArm64["opam-lockfiles/<br/>semgrep.opam.mac-arm64.locked"]
        Windows["opam-lockfiles/<br/>semgrep.opam.windows-x86.locked"]
        PickScript["scripts/pick-lockfile.sh<br/>Platform detection"]
    end
    
    subgraph "Python Dependencies"
        PyProject["cli/pyproject.toml<br/>Dependencies spec"]
        UVLock["cli/uv.lock<br/>Locked versions"]
        SetupPy["cli/setup.py<br/>Wheel metadata"]
    end
    
    DuneProject -->|"dune build *.opam"| OpamFile
    OpamTemplate -->|merged into| OpamFile
    
    OpamFile -.->|"locked per-platform"| LinuxAmd64
    OpamFile -.->|"locked per-platform"| LinuxArm64
    OpamFile -.->|"locked per-platform"| MacX86
    OpamFile -.->|"locked per-platform"| MacArm64
    OpamFile -.->|"locked per-platform"| Windows
    
    PickScript -->|selects| LinuxAmd64
    PickScript -->|selects| LinuxArm64
    PickScript -->|selects| MacX86
    PickScript -->|selects| MacArm64
    PickScript -->|selects| Windows
    
    PyProject -->|"uv lock"| UVLock
    PyProject -.->|metadata| SetupPy
```

**Sources**: [dune-project:1-603](), [semgrep.opam:1-150](), [semgrep.opam.template:1-41](), [cli/pyproject.toml:1-180](), [cli/uv.lock:1-292574](), [scripts/pick-lockfile.sh:1-35]()

---

## OCaml Dependency Management

### OPAM Package Definition

OCaml dependencies are declared in [dune-project:1-603](), which serves as the source of truth. When `dune build *.opam` is executed, it generates [semgrep.opam:1-150]() with the full dependency list:

```mermaid
graph LR
    DuneProject["dune-project<br/>Lines 58-191"]
    OpamGenerated["semgrep.opam<br/>Lines 17-93"]
    OpamTemplate["semgrep.opam.template<br/>Pin-depends"]
    
    DuneProject -->|"dune build"| OpamGenerated
    OpamTemplate -->|"appended to"| OpamGenerated
    
    OpamGenerated --> CoreDeps["Core Dependencies:<br/>ocaml >= 5.3.0<br/>menhir = 20230608<br/>tree-sitter"]
    OpamGenerated --> LibDeps["Standard Libraries:<br/>base >= v0.17.3<br/>fpath, bos, fileutils"]
    OpamGenerated --> PPXDeps["PPX Preprocessors:<br/>ppxlib = 0.35.0<br/>ppx_deriving, visitors"]
    OpamGenerated --> NetDeps["Networking:<br/>cohttp, lwt, eio<br/>tls-lwt, ocurl"]
```

Key dependency categories in [dune-project:58-191]():

- **Parser generators**: `menhir` (version pinned to 20230608)
- **Tree-sitter**: Vendored in `libs/ocaml-tree-sitter-core`
- **Standard libraries**: `base`, `fpath`, `bos`, `fileutils`
- **PPX preprocessors**: `ppxlib`, `ppx_deriving`, `ppx_hash`, `visitors`
- **Concurrency**: `lwt`, `eio`, `eio_main`
- **Networking**: `cohttp`, `tls-lwt`, `ocurl`

**Sources**: [dune-project:29-192](), [semgrep.opam:17-93](), [Makefile:308-311]()

### Pin-Depends and Vendored Dependencies

Many dependencies are pinned to specific git commits rather than published OPAM packages. These are defined in [semgrep.opam.template:1-41]() and appended to the generated `semgrep.opam`:

```mermaid
graph TB
    subgraph "Pin-Depends Strategy"
        Template["semgrep.opam.template<br/>Lines 4-32"]
        
        Template --> Fork1["ocaml-variants.5.3.0<br/>github.com/semgrep/ocaml<br/>SHA: 8521d35f"]
        Template --> Fork2["pcre2.dev<br/>github.com/semgrep/pcre2-ocaml<br/>SHA: 4e0a4448"]
        Template --> Fork3["tree-sitter.dev<br/>github.com/semgrep/ocaml-tree-sitter-core<br/>SHA: abb14bfa"]
        Template --> Fork4["testo.dev<br/>github.com/semgrep/testo<br/>SHA: df18ea54"]
        Template --> Fork5["obackward.dev<br/>github.com/semgrep/obackward<br/>SHA: 060ebb52"]
        Template --> Fork6["semgrep-interfaces.dev<br/>github.com/semgrep/semgrep-interfaces<br/>SHA: 533177d7"]
        Template --> Fork7["pyro-caml-instruments.dev<br/>github.com/semgrep/pyro-caml<br/>SHA: af9d3a1a"]
        Template --> Fork8["opentelemetry.dev<br/>github.com/semgrep/ocaml-opentelemetry<br/>SHA: 3fbac328"]
    end
    
    Fork1 -.->|"Custom OCaml compiler<br/>with TSan support"| Reason1
    Fork2 -.->|"PCRE2 bindings"| Reason2
    Fork3 -.->|"Tree-sitter runtime"| Reason3
    Fork6 -.->|"ATD type definitions"| Reason6
```

The most critical pin is the custom OCaml compiler fork at [semgrep.opam.template:13](), which includes ThreadSanitizer (TSan) support for debugging concurrency issues.

**Sources**: [semgrep.opam.template:1-41](), [semgrep.opam:110-141](), [Makefile:254-260]()

### Platform-Specific Lockfiles

Unlike most OPAM projects, Semgrep maintains separate lockfiles for each platform in `opam-lockfiles/`:

| Lockfile | Platform | Key Differences |
|----------|----------|----------------|
| `semgrep.opam.linux-amd64.locked` | Linux x86_64 | Uses `eio_linux`, `uring = 0.9` |
| `semgrep.opam.linux-arm64.locked` | Linux ARM64 | Uses `eio_linux`, `uring = 0.9` |
| `semgrep.opam.mac-x86.locked` | macOS Intel | Uses `eio_posix`, no `uring` |
| `semgrep.opam.mac-arm64.locked` | macOS Apple Silicon | Uses `eio_posix`, no `uring` |
| `semgrep.opam.windows-x86.locked` | Windows x86_64 | Uses `eio_windows`, different `conf-*` packages |

The `uring` dependency is Linux-specific and pinned to version 0.9 due to TSan compatibility issues [dune-project:92]().

**Sources**: [opam-lockfiles/semgrep.opam.linux-amd64.locked:1-258](), [opam-lockfiles/semgrep.opam.mac-arm64.locked:1-258](), [dune-project:92]()

### Lockfile Selection with pick-lockfile.sh

The [scripts/pick-lockfile.sh:1-35]() script automatically selects the appropriate lockfile based on the current platform:

```mermaid
graph TD
    Start["pick-lockfile.sh"]
    CheckSkip{{"SEMGREP_OPAM_NO_LOCK<br/>set?"}}
    CheckStrict{{"--strict flag?"}}
    DetectOS["uname -s"]
    DetectArch["uname -m"]
    
    Start --> CheckSkip
    CheckSkip -->|Yes| Exit1["Exit 0<br/>Skip selection"]
    CheckSkip -->|No| CheckStrict
    
    CheckStrict --> DetectOS
    DetectOS --> LinuxCheck{{"Linux?"}}
    DetectOS --> DarwinCheck{{"Darwin?"}}
    DetectOS --> WindowsCheck{{"Windows?"}}
    
    LinuxCheck -->|Yes| DetectArch
    DetectArch --> X86{{"x86_64?"}}
    DetectArch --> Aarch64{{"aarch64?"}}
    
    X86 -->|Yes| LinkLinuxAmd["ln -sf<br/>opam-lockfiles/semgrep.opam.linux-amd64.locked<br/>semgrep.opam.locked"]
    Aarch64 -->|Yes| LinkLinuxArm["ln -sf<br/>opam-lockfiles/semgrep.opam.linux-arm64.locked<br/>semgrep.opam.locked"]
    
    DarwinCheck -->|Yes| DetectArch2["uname -m"]
    DetectArch2 --> MacCheck{{"arch?"}}
    MacCheck -->|"x86_64"| LinkMacX86["ln -sf<br/>opam-lockfiles/semgrep.opam.mac-x86.locked"]
    MacCheck -->|"arm64"| LinkMacArm["ln -sf<br/>opam-lockfiles/semgrep.opam.mac-arm64.locked"]
    
    WindowsCheck -->|Yes| LinkWin["ln -sf<br/>opam-lockfiles/semgrep.opam.windows-x86.locked"]
```

The script creates a symlink `semgrep.opam.locked` pointing to the appropriate platform-specific lockfile. If `--strict` is passed, the script will fail if an unknown platform is detected [scripts/pick-lockfile.sh:12-13]().

**Sources**: [scripts/pick-lockfile.sh:1-35](), [Makefile:316-317](), [Makefile:383]()

### depexts: System Package Dependencies

OCaml packages can declare system-level dependencies via `depexts`. For Alpine Linux (used in Docker builds), static libraries are required:

```
depexts: [
    ["pcre-static"] {os-distribution = "alpine"}
    ["pcre2-static"] {os-distribution = "alpine"}
    ["gmp-static"] {os-distribution = "alpine"}
]
```

These are automatically installed by OPAM when building on Alpine [semgrep.opam:143-150]().

**Sources**: [semgrep.opam:143-150](), [semgrep.opam.template:34-41](), [Dockerfile:109-110]()

---

## Python Dependency Management

### Migration from Pipenv to uv

As of 2025, Semgrep migrated from `pipenv` to `uv` for Python dependency management [changelog.d/uv.changed:1-2](). The new system uses:

- **[cli/pyproject.toml:1-180]()**: Declares dependencies and metadata (PEP 621 standard)
- **[cli/uv.lock:1-292574]()**: Cross-platform lockfile with exact versions
- **`uv` CLI**: Manages virtual environments and installs dependencies

**Sources**: [changelog.d/uv.changed:1-2](), [cli/pyproject.toml:1-180](), [cli/uv.lock:1-292574]()

### pyproject.toml Structure

The [cli/pyproject.toml:1-180]() follows the PEP 621 standard and declares both production dependencies and development dependencies:

```mermaid
graph TB
    subgraph "pyproject.toml Structure"
        PyProject["cli/pyproject.toml"]
        
        PyProject --> BuildSystem["[build-system]<br/>Lines 1-11<br/>requires: setuptools, wheel"]
        PyProject --> Project["[project]<br/>Lines 13-79"]
        PyProject --> DepGroups["[dependency-groups]<br/>Lines 81-113"]
        PyProject --> Scripts["[project.scripts]<br/>Lines 115-118"]
        PyProject --> Pytest["[tool.pytest.ini_options]<br/>Lines 126-180"]
        
        Project --> ProdDeps["dependencies = [<br/>  attrs >= 21.3<br/>  click ~= 8.1.8<br/>  requests ~= 2.22<br/>  rich ~= 13.5.2<br/>  mcp == 1.23.3<br/>  opentelemetry-*<br/>]"]
        
        DepGroups --> DevDeps["dev = [<br/>  pytest<br/>  pytest-xdist<br/>  mypy == 0.931<br/>  types-*<br/>]"]
        
        Scripts --> Entrypoints["semgrep = semgrep.cli:cli<br/>osemgrep = semgrep.cli:cli"]
    end
```

Key production dependencies [cli/pyproject.toml:53-79]():

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `click` | `~=8.1.8` | CLI framework |
| `requests` | `~=2.22` | HTTP client |
| `rich` | `~=13.5.2` | Terminal formatting |
| `attrs` | `>=21.3` | Data classes |
| `jsonschema` | `~=4.25.1` | Schema validation |
| `mcp` | `==1.23.3` | Model Context Protocol server |
| `opentelemetry-*` | `~=1.37.0` | Telemetry/tracing |
| `ruamel.yaml` | `>=0.18.15` | YAML parsing |

The `~=` specifier means "compatible release" (e.g., `~=8.1.8` allows `>=8.1.8, <8.2.0`).

**Sources**: [cli/pyproject.toml:13-79](), [cli/pyproject.toml:81-113]()

### uv.lock Format

The [cli/uv.lock:1-292574]() file uses a custom format with resolution markers for different Python versions:

```
version = 1
revision = 2
requires-python = ">=3.10"
resolution-markers = [
    "python_full_version >= '3.14'",
    "python_full_version == '3.13.*'",
    "python_full_version == '3.12.*'",
    "python_full_version == '3.11.*'",
    "python_full_version < '3.11'",
]
```

Each package entry specifies exact versions, checksums, and conditional dependencies. Unlike `Pipfile.lock`, `uv.lock` is designed to be cross-platform and includes resolution information for multiple Python versions.

**Sources**: [cli/uv.lock:1-10](), [cli/pyproject.toml:21]()

---

## Dependency Installation Process

### Make Targets for Dependency Installation

The [Makefile:213-318]() provides several targets for installing dependencies:

```mermaid
graph TB
    subgraph "Make Dependency Installation Flow"
        InstallDeps["make install-deps<br/>Line 315"]
        PickLock["scripts/pick-lockfile.sh<br/>--strict semgrep.opam"]
        InstallCore["make install-deps-for-semgrep-core<br/>Line 245"]
        
        InstallCore --> TreeSitter["libs/ocaml-tree-sitter-core<br/>configure & install-tree-sitter-lib"]
        InstallCore --> LibCurl["scripts/build-static-libcurl.sh"]
        InstallCore --> PinOCaml["make pin-ocaml-fork<br/>Line 254"]
        InstallCore --> InstallOpam["make install-opam-deps<br/>Line 281"]
        
        PinOCaml --> ForkPin["opam pin add ocaml-variants.5.3.0<br/>git+github.com/semgrep/ocaml.git<br/>SHA: 8521d35f"]
        
        InstallOpam --> OpamUpdate["opam update -y"]
        InstallOpam --> OpamInstall["opam install --locked<br/>--update-invariant<br/>--deps-only"]
        InstallOpam --> ValidateCompiler["scripts/validate-compiler-sha.sh"]
        
        InstallDeps --> PickLock
        InstallDeps --> InstallCore
    end
    
    OpamInstall --> CheckConflicts["Check OPAM conflicts<br/>Makefile:202-210"]
```

Key targets:

- **`make install-deps`** [Makefile:315-317](): Top-level target that picks the lockfile and installs OCaml dependencies
- **`make install-deps-for-semgrep-core`** [Makefile:245-252](): Installs tree-sitter, libcurl, and OPAM packages
- **`make install-opam-deps`** [Makefile:281-291](): Runs `opam install` with lockfile
- **`make pin-ocaml-fork`** [Makefile:254-256](): Pins the custom OCaml compiler
- **`make check-opam-conflicts`** [Makefile:202-210](): Validates OPAM dependency conflicts

**Sources**: [Makefile:213-318](), [Makefile:202-210]()

### Docker Build Dependency Installation

The [Dockerfile:103-159]() demonstrates dependency installation in a clean Alpine environment:

```mermaid
sequenceDiagram
    participant Alpine as "Alpine 3.23 Base"
    participant ApkInstall as "apk add"
    participant OpamInit as "opam init"
    participant MakeInstall as "make install-deps"
    participant DuneBuild as "dune build"
    
    Alpine->>ApkInstall: Install build-base, opam, git
    ApkInstall-->>Alpine: Build tools available
    
    Alpine->>OpamInit: opam init --disable-sandboxing
    OpamInit->>OpamInit: opam switch create 5.3.0
    OpamInit-->>Alpine: OCaml 5.3.0 environment
    
    Alpine->>MakeInstall: COPY Makefile, semgrep.opam, etc.
    MakeInstall->>MakeInstall: make pin-ocaml-fork
    MakeInstall->>MakeInstall: make install-deps
    Note over MakeInstall: Installs tree-sitter lib<br/>Builds static libcurl<br/>opam install --locked
    MakeInstall-->>Alpine: Dependencies installed
    
    Alpine->>DuneBuild: COPY src/, dune, dune-project
    DuneBuild->>DuneBuild: opam exec -- make core
    DuneBuild-->>Alpine: semgrep-core binary
```

The Docker build is optimized for layer caching: dependency files are copied first [Dockerfile:122-135](), dependencies are installed [Dockerfile:138-140](), and only then is the source code copied [Dockerfile:145-149](). This ensures dependency installation is only re-run when dependency files change.

**Sources**: [Dockerfile:103-159](), [Dockerfile:122-149]()

### Python Dependency Installation

Python dependencies are installed using `uv`:

```bash
# Development setup
cd cli && uv sync

# CI/Production
uv pip install /pysemgrep --break-system-packages
```

The `uv sync` command reads [cli/pyproject.toml:1-180]() and [cli/uv.lock:1-292574]() to create a virtual environment with exact package versions. In Docker builds, `pip install` is used with `--break-system-packages` because Alpine doesn't ship Python by default [Dockerfile:241-243]().

**Sources**: [cli/Makefile:195-196](), [Dockerfile:226-243]()

---

## Cross-Platform Considerations

### Platform Detection and Lockfile Selection

The [scripts/pick-lockfile.sh:1-35]() script handles platform detection:

| `uname -s` | `uname -m` | Selected Lockfile |
|------------|------------|-------------------|
| Linux | x86_64 | `semgrep.opam.linux-amd64.locked` |
| Linux | aarch64 | `semgrep.opam.linux-arm64.locked` |
| Darwin | x86_64 | `semgrep.opam.mac-x86.locked` |
| Darwin | arm64 | `semgrep.opam.mac-arm64.locked` |
| Windows_NT | x86_64 | `semgrep.opam.windows-x86.locked` |

The script can be skipped by setting `SEMGREP_OPAM_NO_LOCK=1` [scripts/pick-lockfile.sh:7-9](), which is used when generating new lockfiles.

**Sources**: [scripts/pick-lockfile.sh:1-35]()

### Homebrew Considerations

The [.github/workflows/nightly.yml:1-38]() workflow tests Semgrep's Homebrew build, which has its own dependency management through the Homebrew formula at `https://github.com/Homebrew/homebrew-core/blob/master/Formula/s/semgrep.rb`.

The nightly build ensures the Homebrew formula remains compatible with the latest Semgrep version [.github/workflows/nightly.yml:3-17]().

**Sources**: [.github/workflows/nightly.yml:1-38](), [Makefile:113-115]()

---

## Dependency Update Workflow

### Updating OCaml Dependencies

1. **Modify [dune-project:58-191]()** to add/update dependencies
2. **Regenerate `semgrep.opam`**: Run `dune build *.opam` [Makefile:308-311]()
3. **Update lockfiles**: For each platform:
   ```bash
   export SEMGREP_OPAM_NO_LOCK=1
   opam lock ./semgrep.opam --locked-file=opam-lockfiles/semgrep.opam.<platform>.locked
   ```
4. **Validate**: Run `make check-opam-conflicts` [Makefile:202-210]()
5. **Test**: Ensure builds succeed on all platforms

### Updating Python Dependencies

1. **Modify [cli/pyproject.toml:53-79]()** to change version constraints
2. **Regenerate lockfile**: Run `uv lock` in `cli/` directory
3. **Test**: Run `uv sync` and verify tests pass
4. **Update type stubs**: If updating packages, ensure `types-*` packages are also updated [cli/pyproject.toml:100-107]()

**Sources**: [Makefile:202-210](), [Makefile:308-311](), [cli/pyproject.toml:53-113]()

---

## Summary Table

| Aspect | OCaml | Python |
|--------|-------|--------|
| **Package Manager** | OPAM 2.0 | uv |
| **Dependency Declaration** | `dune-project` | `cli/pyproject.toml` |
| **Generated Files** | `semgrep.opam` (from dune-project) | N/A |
| **Lockfile Strategy** | Platform-specific (5 files) | Cross-platform (1 file) |
| **Lockfile Location** | `opam-lockfiles/*.locked` | `cli/uv.lock` |
| **Platform Selection** | `scripts/pick-lockfile.sh` | Automatic (resolution markers) |
| **Custom Forks** | Yes (OCaml compiler, pcre2, etc.) | No |
| **System Dependencies** | `depexts` in `.opam` | N/A |
| **CI Installation** | `make install-deps` | `uv sync` or `pip install` |
| **Docker Installation** | `opam install --locked` | `pip install --break-system-packages` |

**Sources**: All files referenced throughout this document.

---

# Page: Testing and CI/CD

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actionlint.yaml](.github/actionlint.yaml)
- [.github/workflows/.codemapignore](.github/workflows/.codemapignore)
- [.github/workflows/Makefile](.github/workflows/Makefile)
- [.github/workflows/build-test-core-x86.jsonnet](.github/workflows/build-test-core-x86.jsonnet)
- [.github/workflows/build-test-core-x86.yml](.github/workflows/build-test-core-x86.yml)
- [.github/workflows/build-test-docker.jsonnet](.github/workflows/build-test-docker.jsonnet)
- [.github/workflows/build-test-docker.yml](.github/workflows/build-test-docker.yml)
- [.github/workflows/build-test-osx-arm64.jsonnet](.github/workflows/build-test-osx-arm64.jsonnet)
- [.github/workflows/build-test-osx-arm64.yml](.github/workflows/build-test-osx-arm64.yml)
- [.github/workflows/build-test-osx-x86.jsonnet](.github/workflows/build-test-osx-x86.jsonnet)
- [.github/workflows/build-test-osx-x86.yml](.github/workflows/build-test-osx-x86.yml)
- [.github/workflows/libs/actions.libsonnet](.github/workflows/libs/actions.libsonnet)
- [.github/workflows/libs/docker.libsonnet](.github/workflows/libs/docker.libsonnet)
- [.github/workflows/libs/gha.libsonnet](.github/workflows/libs/gha.libsonnet)
- [.github/workflows/libs/semgrep.libsonnet](.github/workflows/libs/semgrep.libsonnet)
- [.github/workflows/libs/util.libsonnet](.github/workflows/libs/util.libsonnet)
- [.github/workflows/libs/windows.libsonnet](.github/workflows/libs/windows.libsonnet)
- [.github/workflows/lint.jsonnet](.github/workflows/lint.jsonnet)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/semgrep.jsonnet](.github/workflows/semgrep.jsonnet)
- [.github/workflows/semgrep.yml](.github/workflows/semgrep.yml)
- [.github/workflows/sync-with-PRO.jsonnet](.github/workflows/sync-with-PRO.jsonnet)
- [.github/workflows/sync-with-PRO.yml](.github/workflows/sync-with-PRO.yml)
- [.github/workflows/tests.jsonnet](.github/workflows/tests.jsonnet)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/trigger-semgrep-comparison-argo.jsonnet](.github/workflows/trigger-semgrep-comparison-argo.jsonnet)
- [.github/workflows/trigger-semgrep-comparison-argo.yml](.github/workflows/trigger-semgrep-comparison-argo.yml)
- [languages/bash/generic/Bash_to_generic.mli](languages/bash/generic/Bash_to_generic.mli)
- [languages/bash/tree-sitter/Parse_bash_tree_sitter.mli](languages/bash/tree-sitter/Parse_bash_tree_sitter.mli)
- [languages/dockerfile/ast/AST_dockerfile.ml](languages/dockerfile/ast/AST_dockerfile.ml)
- [languages/dockerfile/ast/AST_dockerfile_loc.ml](languages/dockerfile/ast/AST_dockerfile_loc.ml)
- [languages/dockerfile/ast/AST_dockerfile_loc.mli](languages/dockerfile/ast/AST_dockerfile_loc.mli)
- [languages/dockerfile/generic/Dockerfile_to_generic.ml](languages/dockerfile/generic/Dockerfile_to_generic.ml)
- [languages/dockerfile/generic/Dockerfile_to_generic.mli](languages/dockerfile/generic/Dockerfile_to_generic.mli)
- [languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.ml](languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.ml)
- [languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.mli](languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.mli)
- [languages/php/menhir/lexer_php.mll](languages/php/menhir/lexer_php.mll)
- [libs/lib_parsing/Parsing_helpers.ml](libs/lib_parsing/Parsing_helpers.ml)
- [libs/lib_parsing/Pos.ml](libs/lib_parsing/Pos.ml)
- [libs/lib_parsing/Pos.mli](libs/lib_parsing/Pos.mli)
- [libs/lib_parsing/Tok.ml](libs/lib_parsing/Tok.ml)
- [libs/lib_parsing/Tok.mli](libs/lib_parsing/Tok.mli)
- [libs/lib_parsing/Unit_tok.ml](libs/lib_parsing/Unit_tok.ml)
- [src/core/Core_error.ml](src/core/Core_error.ml)
- [src/core/Core_error.mli](src/core/Core_error.mli)
- [src/engine/tests/Test_compare_matches.ml](src/engine/tests/Test_compare_matches.ml)
- [src/engine/tests/Test_engine.ml](src/engine/tests/Test_engine.ml)
- [src/engine/tests/Unit_engine.ml](src/engine/tests/Unit_engine.ml)
- [src/metachecking/Check_rule.mli](src/metachecking/Check_rule.mli)
- [src/metachecking/Test_metachecking.ml](src/metachecking/Test_metachecking.ml)
- [src/metachecking/Unit_metachecking.ml](src/metachecking/Unit_metachecking.ml)
- [src/osemgrep/core/Error.ml](src/osemgrep/core/Error.ml)
- [src/osemgrep/core/Error.mli](src/osemgrep/core/Error.mli)
- [src/osemgrep/core/Migration.ml](src/osemgrep/core/Migration.ml)
- [src/osemgrep/core/Migration.mli](src/osemgrep/core/Migration.mli)
- [src/reporting/Nosemgrep.ml](src/reporting/Nosemgrep.ml)
- [tests/patterns/dockerfile/cmd-ellipsis.dockerfile](tests/patterns/dockerfile/cmd-ellipsis.dockerfile)
- [tests/patterns/dockerfile/cmd-ellipsis.sgrep](tests/patterns/dockerfile/cmd-ellipsis.sgrep)
- [tests/patterns/dockerfile/cmd-named-ellipsis.dockerfile](tests/patterns/dockerfile/cmd-named-ellipsis.dockerfile)
- [tests/patterns/dockerfile/cmd-named-ellipsis.sgrep](tests/patterns/dockerfile/cmd-named-ellipsis.sgrep)
- [tests/patterns/dockerfile/entrypoint-ellipsis.dockerfile](tests/patterns/dockerfile/entrypoint-ellipsis.dockerfile)
- [tests/patterns/dockerfile/healthcheck-ellipsis.dockerfile](tests/patterns/dockerfile/healthcheck-ellipsis.dockerfile)
- [tests/patterns/dockerfile/healthcheck-ellipsis.sgrep](tests/patterns/dockerfile/healthcheck-ellipsis.sgrep)
- [tests/patterns/dockerfile/healthcheck-options-cmd-ellipsis.dockerfile](tests/patterns/dockerfile/healthcheck-options-cmd-ellipsis.dockerfile)
- [tests/patterns/dockerfile/healthcheck-options-cmd-ellipsis.sgrep](tests/patterns/dockerfile/healthcheck-options-cmd-ellipsis.sgrep)
- [tests/patterns/dockerfile/strings.dockerfile](tests/patterns/dockerfile/strings.dockerfile)
- [tests/patterns/dockerfile/strings.sgrep](tests/patterns/dockerfile/strings.sgrep)

</details>



Semgrep employs a multi-layered testing infrastructure across both GitHub Actions and CircleCI to ensure code quality, catch regressions, and validate performance. This page provides an overview of the testing systems and CI/CD pipelines.

**Key Components:**
- **Testing Framework**: OCaml unit tests via Testo, Python pytest suite, snapshot testing ([page 7.1](#7.1))
- **GitHub Actions**: Main CI pipeline for building, testing, and releasing across platforms ([page 7.2](#7.2))
- **CircleCI**: Dogfooding, benchmarks, and scheduled validation ([page 7.3](#7.3))
- **E2E Testing**: Integration tests that simulate real CI usage ([page 7.4](#7.4))
- **Benchmarking**: Performance monitoring and regression detection ([page 7.5](#7.5))

## 1. Testing Layers

Semgrep's testing infrastructure consists of multiple layers, each serving a specific purpose:

```mermaid
graph TB
    Unit["Unit Tests<br/>(Unit_engine.ml, pytest)"]
    Integration["Integration Tests<br/>(Test_engine.ml)"]
    E2E["E2E Tests<br/>(test-e2e-semgrep-ci.yml)"]
    QA["QA Tests<br/>(Real repos)"]
    Bench["Benchmarks<br/>(perf/run-benchmarks)"]
    
    Unit --> Integration
    Integration --> E2E
    E2E --> QA
    
    Bench -.monitors.-> Unit
    Bench -.monitors.-> Integration
    Bench -.monitors.-> E2E
    
    style Unit fill:#f9f9f9
    style Integration fill:#f9f9f9
    style E2E fill:#f9f9f9
    style QA fill:#f9f9f9
    style Bench fill:#f9f9f9
```

### 1.1. Test Categories

| Test Type | Implementation | Purpose | Runs On |
|-----------|---------------|---------|---------|
| **OCaml Unit Tests** | [src/engine/tests/Unit_engine.ml]() | Test pattern matching, taint analysis, etc. | Every commit |
| **Python CLI Tests** | [cli/tests/default/]() | Test CLI commands, output formatting | Every commit |
| **Snapshot Tests** | [cli/tests/default/e2e/snapshots/]() | Verify output consistency | Every commit |
| **QA Tests** | [cli/tests/qa/]() | Test on real public repositories | Every commit |
| **E2E Tests** | [.github/workflows/test-e2e-semgrep-ci.yml]() | Simulate real CI workflows | On specific triggers |
| **Benchmarks** | [perf/run-benchmarks]() | Monitor performance | Scheduled & on-demand |
| **Metachecker Tests** | [src/metachecking/Test_metachecking.ml]() | Validate rules themselves | Every commit |

For details on the testing framework organization and test execution, see [Testing Framework (page 7.1)](#7.1).

### 1.2. Test Execution Flow

**Unit Test Execution:**

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GHA as GitHub Actions
    participant Core as build-test-core-x86
    participant CLI as test-cli
    
    Dev->>GHA: Push commit
    GHA->>Core: Build semgrep-core
    Core->>Core: Run Unit_engine.ml tests
    Core->>Core: make test
    Core->>GHA: Upload semgrep-core artifact
    
    GHA->>CLI: Download artifact
    CLI->>CLI: Run pytest
    CLI->>CLI: PYTEST_EXTRA_ARGS="--snapshot-update"
    CLI->>CLI: make ci-test
    CLI->>GHA: Report results
```

Sources: [.github/workflows/tests.yml:1-296](), [.github/workflows/tests.jsonnet:1-442](), [src/engine/tests/Unit_engine.ml:1-50]()

## 2. CI/CD Systems Overview

Semgrep uses two primary CI systems working in tandem:

### 2.1. GitHub Actions (Primary CI)

GitHub Actions handles all build, test, and release workflows. Workflows are generated from Jsonnet templates for maintainability.

**Main CI Flow (`tests.yml`):**

```mermaid
graph TB
    Trigger["Pull Request / Push to develop"]
    
    Trigger --> TestCore["test-semgrep-core"]
    Trigger --> TestOsemgrep["test-osemgrep"]
    Trigger --> BuildCore["build-test-core-x86"]
    
    BuildCore --> Artifact["semgrep-core-x86-artifact"]
    
    Artifact --> TestCLI["test-cli<br/>(Python 3.10-3.14)"]
    Artifact --> TestQA["test-qa<br/>(splits 1-4)"]
    Artifact --> BenchLite["benchmarks-lite"]
    
    Trigger --> BuildDocker["build-test-docker"]
    BuildDocker --> DockerPerf["build-test-docker-performance-tests"]
    
    Trigger --> BuildOSX["build-test-osx-x86<br/>build-test-osx-arm64"]
    
    TestCLI --> SnapshotUpdate["Auto-update snapshots<br/>(if needed)"]
```

**Key Workflow Files:**
- [.github/workflows/tests.yml](): Main test orchestration (generated from [.github/workflows/tests.jsonnet]())
- [.github/workflows/lint.yml](): Pre-commit hooks, actionlint, jsonnet validation
- [.github/workflows/build-test-core-x86.yml](): Core OCaml build on Alpine Linux
- [.github/workflows/build-test-osx-x86.yml]() / [.github/workflows/build-test-osx-arm64.yml](): macOS builds
- [.github/workflows/build-test-docker.yml](): Multi-arch Docker image builds

For detailed workflow orchestration, see [GitHub Actions Workflows (page 7.2)](#7.2).

### 2.2. CircleCI (Dogfooding & Scheduled Jobs)

CircleCI serves a complementary role, primarily for dogfooding and scheduled validation. It runs Semgrep on the Semgrep codebase itself and executes scheduled benchmarks.

For CircleCI pipeline details, see [CircleCI Pipeline (page 7.3)](#7.3).

### 2.3. Workflow Generation

Workflows are maintained as Jsonnet templates and compiled to YAML:

```mermaid
graph LR
    Jsonnet["tests.jsonnet<br/>lint.jsonnet<br/>etc."]
    Libs["libs/*.libsonnet<br/>(semgrep, actions, gha)"]
    Makefile[".github/workflows/Makefile"]
    YAML["tests.yml<br/>lint.yml<br/>etc."]
    
    Jsonnet --> Makefile
    Libs --> Makefile
    Makefile -->|"scripts/jsonnet_to_yaml.sh"| YAML
    
    style Jsonnet fill:#f9f9f9
    style YAML fill:#f9f9f9
```

The [.github/workflows/Makefile]() compiles `.jsonnet` files to `.yml` using [scripts/jsonnet_to_yaml.sh](). Library functions in [.github/workflows/libs/]() provide reusable building blocks.

Sources: [.github/workflows/tests.jsonnet:1-442](), [.github/workflows/Makefile:1-42](), [.github/workflows/libs/semgrep.libsonnet:1-441](), [.github/workflows/libs/actions.libsonnet:1-346](), [.github/workflows/libs/gha.libsonnet:1-133]()

## 3. Platform Coverage

Semgrep is built and tested across multiple platforms and architectures:

| Platform | Architecture | Container/Runner | Build Workflow | Notes |
|----------|--------------|------------------|----------------|-------|
| **Linux** | x86_64 | `alpine:3.23` | [build-test-core-x86.yml]() | Primary platform, static linking |
| **macOS** | x86_64 (Intel) | `macos-15-intel` | [build-test-osx-x86.yml]() | Last Intel runner image |
| **macOS** | arm64 (Apple Silicon) | `macos-latest` | [build-test-osx-arm64.yml]() | Native ARM64 |
| **Docker** | Multi-arch | Depot + `alpine:3.23` | [build-test-docker.yml]() | linux/amd64, linux/arm64 |

**Build Process Per Platform:**

```mermaid
graph TB
    Checkout["actions/checkout<br/>(with submodules)"]
    OpamSetup["semgrep/setup-ocaml@...<br/>(ocaml-compiler: 5.3.0)"]
    InstallDeps["opam exec -- make install-deps"]
    Build["opam exec -- make"]
    Test["opam exec -- make test"]
    Artifact["Create artifacts.tgz"]
    Upload["actions/upload-artifact"]
    
    Checkout --> OpamSetup
    OpamSetup --> InstallDeps
    InstallDeps --> Build
    Build --> Test
    Test --> Artifact
    Artifact --> Upload
    
    style Checkout fill:#f9f9f9
    style Build fill:#f9f9f9
    style Test fill:#f9f9f9
```

All platform workflows follow this structure with platform-specific adjustments for dependencies and compilers.

Sources: [.github/workflows/build-test-core-x86.yml:1-46](), [.github/workflows/build-test-osx-x86.yml:1-44](), [.github/workflows/build-test-osx-arm64.yml:1-41](), [.github/workflows/libs/semgrep.libsonnet:53-82]()

## 4. Artifact Flow

Artifacts are the primary mechanism for sharing build outputs between jobs:

```mermaid
graph TB
    BuildCore["build-test-core-x86"]
    BuildOSXx86["build-test-osx-x86"]
    BuildOSXarm64["build-test-osx-arm64"]
    
    ArtifactCore["semgrep-core-x86-artifact"]
    ArtifactOSXx86["semgrep-osx-${{github.sha}}"]
    ArtifactOSXarm64["semgrep-osx-arm64-${{github.sha}}"]
    
    TestCLI["test-cli"]
    TestQA["test-qa"]
    BenchLite["benchmarks-lite"]
    
    BuildCore -->|"actions/upload-artifact"| ArtifactCore
    BuildOSXx86 -->|"actions/upload-artifact"| ArtifactOSXx86
    BuildOSXarm64 -->|"actions/upload-artifact"| ArtifactOSXarm64
    
    ArtifactCore -->|"actions/download-artifact"| TestCLI
    ArtifactCore -->|"actions/download-artifact"| TestQA
    ArtifactCore -->|"actions/download-artifact"| BenchLite
    
    TestCLI -->|Install to /usr/bin| RunPytest["pytest tests"]
    TestQA -->|Install to /usr/bin| RunQA["pytest tests/qa"]
```

Artifacts contain the compiled `semgrep-core` binary packaged as `artifacts.tgz`. Consuming jobs download, extract, and install them before running tests.

Sources: [.github/workflows/tests.yml:17-41](), [.github/workflows/tests.yml:97-104](), [.github/workflows/tests.jsonnet:130-140]()

## 5. Quality Gates

### 5.1. Linting Workflow

The [.github/workflows/lint.yml]() workflow enforces code quality:

**Lint Jobs:**

| Job | Tool | Purpose | Workflow Step |
|-----|------|---------|---------------|
| **pre-commit** | pre-commit hooks | Run formatters, linters, semgrep rules | [lint.yml:26-50]() |
| **github-actions** | actionlint | Validate GHA workflow syntax | [lint.yml:3-13]() |
| **jsonnet-gha** | jsonnet + diff | Ensure `.yml` files match `.jsonnet` sources | [lint.yml:14-25]() |

The pre-commit job runs with `SKIP: check-opam-conflicts` to avoid false positives in CI that wouldn't occur locally.

Sources: [.github/workflows/lint.yml:1-65](), [.github/workflows/lint.jsonnet:1-109]()

### 5.2. Dogfooding

Semgrep analyzes its own codebase via [.github/workflows/semgrep.yml]():

```mermaid
graph LR
    Trigger["Pull Request Target"]
    
    Trigger --> SemgrepCI["semgrep-ci<br/>(container: semgrep/semgrep:canary)"]
    Trigger --> SemgrepCIOSS["semgrep-ci-oss<br/>(--oss-only)"]
    Trigger --> SemgrepCIDebug["semgrep-ci-debug<br/>(--debug)"]
    
    SemgrepCI -->|checkout| Run1["semgrep ci"]
    SemgrepCIOSS -->|checkout| Run2["semgrep ci --oss-only"]
    SemgrepCIDebug -->|checkout| Run3["semgrep ci --debug"]
```

This workflow uses `pull_request_target` to allow fork PRs to access secrets, and runs three variants to test different modes. The canary image is used to catch issues before stable releases.

Sources: [.github/workflows/semgrep.yml:1-45](), [.github/workflows/semgrep.jsonnet:1-61]()

## 6. Snapshot Testing

The CLI tests use pytest snapshots to verify output consistency. When tests fail due to intentional changes:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Test as test-cli Job
    participant Git as Git Repository
    participant PR as Pull Request
    
    Dev->>Test: Push commit
    Test->>Test: Run pytest with --snapshot-update
    Test->>Test: Tests fail (snapshots differ)
    
    Test->>Git: Detect snapshot changes
    Test->>Git: git config fetch.recurseSubmodules false
    Test->>Git: Create branch: snapshot-updates-${{run_id}}
    
    Test->>Git: Commit: cli/tests/default/e2e/snapshots
    Test->>Git: Push to branch
    
    Test->>PR: Comment with instructions
    PR->>Dev: "Accept snapshots with:<br/>git cherry-pick ..."
```

The snapshot update process is automated via [EndBug/add-and-commit]() action. Failed tests trigger automatic snapshot commits to a temporary branch, with instructions posted as PR comments.

Sources: [.github/workflows/tests.yml:113-156](), [.github/workflows/tests.jsonnet:31-93]()

## 4. CI/CD Infrastructure

### 4.1. GitHub Actions

All CI/CD workflows use GitHub Actions, with workflows defined in `.github/workflows`. These workflows are actually generated from `.jsonnet` templates for better maintainability.

The workflows use several patterns:
- Reusable workflows (with `workflow_call`)
- Matrix builds for testing on multiple platforms
- Artifact sharing between jobs
- Caching for faster builds

Sources: [.github/workflows/libs/semgrep.libsonnet](), [.github/workflows/libs/actions.libsonnet](), [.github/workflows/libs/gha.libsonnet]()

### 4.2. Self-Testing

Semgrep tests itself (dogfooding) in several ways:

1. Running `semgrep` on its own codebase via GitHub Actions
2. Using pre-commit hooks with Semgrep rules
3. Running `make check` that executes Semgrep on the codebase

This self-testing helps find bugs and ensures Semgrep works correctly on real-world code.

Sources: [.github/workflows/semgrep.yml](), [.pre-commit-config.yaml:215-308](), [Makefile:463-483]()

## 5. Benchmarking

Semgrep includes benchmarking infrastructure to monitor performance:

1. Basic benchmarks run on every PR to detect regressions
2. More extensive benchmarks run on merges to develop
3. Performance is tracked over time via metrics collection

```mermaid
flowchart TD
    PR["Pull Request"] --> Bench["benchmarks-lite"]
    Bench --> Run["Run Basic Benchmarks"]
    
    Merge["Merge to develop"] --> Full["Full Benchmarks"]
    Full --> RunFull["Run Extended Benchmarks"]
    RunFull --> Compare["Compare to Previous"]
    Compare --> Report["Report Performance Changes"]
```

Sources: [.github/workflows/tests.yml:279-316](), [Makefile:432-438]()

## 6. Building from Source

To build Semgrep from source:

```bash
# Install dependencies
make install-deps

# Build semgrep-core
make core

# Build the Python CLI
make copy-core-for-cli
cd cli && pipenv install --dev
```

Platform-specific notes:
- **MacOS**: Uses `brew` for dependencies
- **Linux**: Uses native package managers
- **Windows**: Requires special handling for dependencies

Docker builds follow a multi-stage process defined in the Dockerfile.

Sources: [Makefile:83-126](), [Dockerfile]()

## 7. Automated Testing Examples

Here's how the testing systems work together to validate a rule in the Semgrep test infrastructure:

```mermaid
flowchart TD
    Rule["Rule: eqeq.yaml"] --> TestEngine["Test Engine"]
    Target["Target File: eqeq.py"] --> TestEngine
    
    TestEngine --> ParseRule["Parse Rule"]
    TestEngine --> ParseTarget["Parse Target"]
    ParseRule --> FindPattern["Extract Patterns"]
    ParseTarget --> AST["Generate AST"]
    
    FindPattern --> Match["Pattern Matcher"]
    AST --> Match
    
    Match --> ActualMatches["Actual Matches"]
    
    Target --> Annotations["Parse Annotations"]
    Annotations --> ExpectedMatches["Expected Matches"]
    
    ActualMatches --> Compare["Compare Results"]
    ExpectedMatches --> Compare
    
    Compare --> Report["Generate Test Report"]
```

This testing approach allows rule authors to write tests for their rules by:

1. Creating a rule file (e.g., `useless-if.yaml`)
2. Creating a target file with the same name (e.g., `useless-if.py`)
3. Adding annotations in the target file that indicate where matches should occur
4. Running `semgrep test` to validate the rule

Sources: [src/osemgrep/cli_test/Test_subcommand.ml](), [src/osemgrep/cli_test/Test_annotation.ml]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/tests/default/e2e/rules/multi_config_fail/error.yaml](cli/tests/default/e2e/rules/multi_config_fail/error.yaml)
- [languages/bash/generic/Bash_to_generic.mli](languages/bash/generic/Bash_to_generic.mli)
- [languages/bash/tree-sitter/Parse_bash_tree_sitter.mli](languages/bash/tree-sitter/Parse_bash_tree_sitter.mli)
- [languages/dockerfile/ast/AST_dockerfile.ml](languages/dockerfile/ast/AST_dockerfile.ml)
- [languages/dockerfile/ast/AST_dockerfile_loc.ml](languages/dockerfile/ast/AST_dockerfile_loc.ml)
- [languages/dockerfile/ast/AST_dockerfile_loc.mli](languages/dockerfile/ast/AST_dockerfile_loc.mli)
- [languages/dockerfile/generic/Dockerfile_to_generic.ml](languages/dockerfile/generic/Dockerfile_to_generic.ml)
- [languages/dockerfile/generic/Dockerfile_to_generic.mli](languages/dockerfile/generic/Dockerfile_to_generic.mli)
- [languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.ml](languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.ml)
- [languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.mli](languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.mli)
- [languages/php/menhir/lexer_php.mll](languages/php/menhir/lexer_php.mll)
- [libs/lib_parsing/Parsing_helpers.ml](libs/lib_parsing/Parsing_helpers.ml)
- [libs/lib_parsing/Pos.ml](libs/lib_parsing/Pos.ml)
- [libs/lib_parsing/Pos.mli](libs/lib_parsing/Pos.mli)
- [libs/lib_parsing/Tok.ml](libs/lib_parsing/Tok.ml)
- [libs/lib_parsing/Tok.mli](libs/lib_parsing/Tok.mli)
- [libs/lib_parsing/Unit_tok.ml](libs/lib_parsing/Unit_tok.ml)
- [src/core/Core_error.ml](src/core/Core_error.ml)
- [src/core/Core_error.mli](src/core/Core_error.mli)
- [src/core/Core_result.ml](src/core/Core_result.ml)
- [src/core/Core_result.mli](src/core/Core_result.mli)
- [src/core_cli/Core_CLI.ml](src/core_cli/Core_CLI.ml)
- [src/core_cli/Core_CLI.mli](src/core_cli/Core_CLI.mli)
- [src/core_scan/Core_scan.ml](src/core_scan/Core_scan.ml)
- [src/core_scan/Core_scan.mli](src/core_scan/Core_scan.mli)
- [src/core_scan/Core_scan_config.ml](src/core_scan/Core_scan_config.ml)
- [src/engine/Match_env.ml](src/engine/Match_env.ml)
- [src/engine/Match_rules.ml](src/engine/Match_rules.ml)
- [src/engine/Match_rules.mli](src/engine/Match_rules.mli)
- [src/engine/Match_search_mode.ml](src/engine/Match_search_mode.ml)
- [src/engine/Match_search_mode.mli](src/engine/Match_search_mode.mli)
- [src/engine/tests/Test_compare_matches.ml](src/engine/tests/Test_compare_matches.ml)
- [src/engine/tests/Test_engine.ml](src/engine/tests/Test_engine.ml)
- [src/engine/tests/Unit_engine.ml](src/engine/tests/Unit_engine.ml)
- [src/metachecking/Check_rule.ml](src/metachecking/Check_rule.ml)
- [src/metachecking/Check_rule.mli](src/metachecking/Check_rule.mli)
- [src/metachecking/Test_metachecking.ml](src/metachecking/Test_metachecking.ml)
- [src/metachecking/Translate_rule.ml](src/metachecking/Translate_rule.ml)
- [src/metachecking/Unit_metachecking.ml](src/metachecking/Unit_metachecking.ml)
- [src/osemgrep/cli_scan/Scan_subcommand.ml](src/osemgrep/cli_scan/Scan_subcommand.ml)
- [src/osemgrep/core/Error.ml](src/osemgrep/core/Error.ml)
- [src/osemgrep/core/Error.mli](src/osemgrep/core/Error.mli)
- [src/osemgrep/core/Migration.ml](src/osemgrep/core/Migration.ml)
- [src/osemgrep/core/Migration.mli](src/osemgrep/core/Migration.mli)
- [src/osemgrep/core_runner/Core_runner.ml](src/osemgrep/core_runner/Core_runner.ml)
- [src/osemgrep/core_runner/Core_runner.mli](src/osemgrep/core_runner/Core_runner.mli)
- [src/parsing/Parse_rule.ml](src/parsing/Parse_rule.ml)
- [src/parsing/Parse_rule_formula.ml](src/parsing/Parse_rule_formula.ml)
- [src/parsing/Parse_rule_formula.mli](src/parsing/Parse_rule_formula.mli)
- [src/parsing/Parse_rule_helpers.ml](src/parsing/Parse_rule_helpers.ml)
- [src/parsing/Parse_rule_helpers.mli](src/parsing/Parse_rule_helpers.mli)
- [src/reporting/Core_json_output.ml](src/reporting/Core_json_output.ml)
- [src/reporting/Nosemgrep.ml](src/reporting/Nosemgrep.ml)
- [src/rule/Rule.ml](src/rule/Rule.ml)
- [tests/patterns/dockerfile/cmd-ellipsis.dockerfile](tests/patterns/dockerfile/cmd-ellipsis.dockerfile)
- [tests/patterns/dockerfile/cmd-ellipsis.sgrep](tests/patterns/dockerfile/cmd-ellipsis.sgrep)
- [tests/patterns/dockerfile/cmd-named-ellipsis.dockerfile](tests/patterns/dockerfile/cmd-named-ellipsis.dockerfile)
- [tests/patterns/dockerfile/cmd-named-ellipsis.sgrep](tests/patterns/dockerfile/cmd-named-ellipsis.sgrep)
- [tests/patterns/dockerfile/entrypoint-ellipsis.dockerfile](tests/patterns/dockerfile/entrypoint-ellipsis.dockerfile)
- [tests/patterns/dockerfile/healthcheck-ellipsis.dockerfile](tests/patterns/dockerfile/healthcheck-ellipsis.dockerfile)
- [tests/patterns/dockerfile/healthcheck-ellipsis.sgrep](tests/patterns/dockerfile/healthcheck-ellipsis.sgrep)
- [tests/patterns/dockerfile/healthcheck-options-cmd-ellipsis.dockerfile](tests/patterns/dockerfile/healthcheck-options-cmd-ellipsis.dockerfile)
- [tests/patterns/dockerfile/healthcheck-options-cmd-ellipsis.sgrep](tests/patterns/dockerfile/healthcheck-options-cmd-ellipsis.sgrep)
- [tests/patterns/dockerfile/strings.dockerfile](tests/patterns/dockerfile/strings.dockerfile)
- [tests/patterns/dockerfile/strings.sgrep](tests/patterns/dockerfile/strings.sgrep)

</details>



This document describes Semgrep's internal testing framework used to validate the engine implementation itself. This includes unit tests, integration tests, snapshot tests, and metachecker tests. For information about testing user-written Semgrep rules using `semgrep test`, see the CLI and Commands documentation.

## Purpose and Overview

The Semgrep testing framework is built around OCaml's testing infrastructure and uses the Testo testing library. It provides:
- Unit tests for core engine functionality (`Unit_engine.ml`)
- Helper functions for pattern matching tests (`Test_engine.ml`)
- Snapshot-based regression testing
- Metachecker validation tests (`Test_metachecking.ml`)
- Language-specific test suites organized by maturity level (GA, Beta, Experimental)

The tests are executed via dune and integrated into CI/CD workflows defined in GitHub Actions.

Sources: [src/engine/tests/Unit_engine.ml:1-34](), [src/metachecking/Test_metachecking.ml:1-30]()

## Test Framework Architecture

```mermaid
graph TD
    Dune["dune test"] --> TestRunner["Test Runner"]
    TestRunner --> UnitEngine["Unit_engine.tests()"]
    TestRunner --> TestMetachecking["Test_metachecking.tests()"]
    
    UnitEngine --> LanguageTests["pack_tests_for_lang"]
    LanguageTests --> PatternTests["Pattern Matching Tests"]
    LanguageTests --> TaintTests["Taint Analysis Tests"]
    LanguageTests --> AutofixTests["Autofix Tests"]
    
    PatternTests --> TestEngine["Test_engine.ml helpers"]
    TestEngine --> GenericMatch["generic_match_pattern"]
    TestEngine --> CompareMatches["Test_compare_matches.compare"]
    
    TestMetachecking --> CheckRule["Check_rule.ml validation"]
    CheckRule --> MetaruleTests["Metarule Pattern Tests"]
    
    UnitEngine --> TestoCreate["Testo.create"]
    TestMetachecking --> TestoCreate
    
    TestoCreate --> TestoRun["Testo.run"]
    TestoRun --> Results["Test Results"]
```

Sources: [src/engine/tests/Unit_engine.ml:22-34](), [src/engine/tests/Test_engine.ml:1-50](), [src/metachecking/Test_metachecking.ml:1-116]()

## Testo Testing Framework

Semgrep uses the Testo testing library for organizing and running tests. Testo provides a simple API for creating test suites with categorization and filtering capabilities.

### Test Creation

Tests are created using `Testo.create`:

```ocaml
let t = Testo.create
```

Each test is defined with:
- A descriptive name
- A test function that executes the test logic
- Optional tags for categorization

Tests are organized hierarchically using `Testo.categorize`, which groups related tests under a common category.

Sources: [src/engine/tests/Unit_engine.ml:22-23]()

### Test Organization Pattern

```mermaid
graph TD
    tests["tests function"] --> categorize["Testo.categorize"]
    categorize --> LanguageTests["Language-specific tests"]
    categorize --> FeatureTests["Feature tests (taint, autofix)"]
    categorize --> MaturityTests["Maturity level tests"]
    
    LanguageTests --> packTestsForLang["pack_tests_for_lang"]
    packTestsForLang --> langTestFn["lang_test_fn"]
    langTestFn --> individualTests["Individual test cases"]
    
    individualTests --> TestoCreate["Testo.create"]
    TestoCreate --> testFunction["() -> unit"]
```

Sources: [src/engine/tests/Unit_engine.ml:117-127](), [src/engine/tests/Unit_engine.ml:377-411]()

## Unit_engine.ml Test Organization

The `Unit_engine.ml` file serves as the main test suite for the Semgrep engine. It organizes tests by language, feature, and maturity level.

### Test Path Constants

Tests are located in specific directories:

| Constant | Path | Purpose |
|----------|------|---------|
| `tests_path` | `tests/` | Root test directory |
| `tests_path_patterns` | `tests/patterns/` | Pattern matching tests |
| `tests_path_autofix` | `tests/autofix/` | Autofix tests |
| `polyglot_pattern_path` | `tests/patterns/POLYGLOT/` | Shared patterns across languages |

Sources: [src/engine/tests/Unit_engine.ml:48-53]()

### Language Test Organization

Each language is tested using the `pack_tests_for_lang` function, which:
1. Takes a language triple: `(Lang.t, directory_name, file_extension)`
2. Finds all test files matching `tests/patterns/{directory}/*{extension}`
3. Generates test cases for each target file
4. Looks for corresponding pattern files (`.sgrep`) in the language directory or polyglot directory

Example language configurations:

```ocaml
let full_lang_info = [
  (Lang.Bash, "bash", ".bash");
  (Lang.Python, "python", ".py");
  (Lang.Js, "js", ".js");
  (Lang.Java, "java", ".java");
  (* ... *)
]
```

Sources: [src/engine/tests/Unit_engine.ml:56-94](), [src/engine/tests/Unit_engine.ml:117-127]()

### Language Test Creation Flow

```mermaid
graph TD
    fullLangInfo["full_lang_info list"] --> packTests["pack_tests_for_lang"]
    packTests --> langTestFn["lang_test_fn callback"]
    
    langTestFn --> findFiles["Common2.glob pattern files"]
    findFiles --> targetFiles["Target files (.py, .js, etc)"]
    
    targetFiles --> findPattern["Find .sgrep pattern"]
    findPattern --> langDir["Language directory"]
    findPattern --> polyglotDir["POLYGLOT directory"]
    
    targetFiles --> createTest["Create test case"]
    langDir --> createTest
    polyglotDir --> createTest
    
    createTest --> TestoCreate["Testo.create"]
    TestoCreate --> executeTest["Execute pattern match"]
    executeTest --> compareResults["Compare actual vs expected"]
```

Sources: [src/engine/tests/Unit_engine.ml:117-127]()

## Test_engine.ml Helper Functions

The `Test_engine.ml` module provides helper functions for writing pattern matching tests. These functions abstract common testing patterns and make test code more concise.

### Key Helper Functions

The module provides utilities for:
- Parsing patterns and target code
- Running pattern matches
- Comparing expected and actual results
- Formatting test output

Common test pattern:
1. Parse a pattern string (e.g., `foo($X)`)
2. Parse target code
3. Execute pattern matching via `Match_patterns.check`
4. Compare results using `Test_compare_matches.compare`

Sources: [src/engine/tests/Test_engine.ml:1-50]()

### Pattern Matching Test Flow

```mermaid
graph TD
    TestCase["Test Case Definition"] --> ParsePattern["Parse_pattern.parse_pattern"]
    TestCase --> ParseTarget["Parse_target.parse_program"]
    
    ParsePattern --> PatternAST["Pattern AST"]
    ParseTarget --> TargetAST["Target AST"]
    
    PatternAST --> MiniRule["Mini_rule.t creation"]
    TargetAST --> Xtarget["Xtarget.t creation"]
    
    MiniRule --> MatchPatterns["Match_patterns.check"]
    Xtarget --> MatchPatterns
    
    MatchPatterns --> ActualMatches["Core_match.t list"]
    TestCase --> ExpectedMatches["Expected match info"]
    
    ActualMatches --> Compare["Test_compare_matches.compare"]
    ExpectedMatches --> Compare
    
    Compare --> TestResult["Pass or Fail"]
```

Sources: [src/engine/tests/Test_engine.ml:1-50]()

## Language Maturity Testing

Semgrep categorizes language support by maturity level, and tests are organized accordingly. This helps track which languages are production-ready versus experimental.

### Maturity Levels

| Level | Description | Test Expectations |
|-------|-------------|-------------------|
| `GA` | Generally Available | Comprehensive test coverage, high stability |
| `Beta` | Beta quality | Good test coverage, some known limitations |
| `Experimental` | Experimental support | Basic test coverage, may have significant limitations |

The maturity level affects how test failures are interpreted and whether they block releases.

Sources: [src/engine/tests/Unit_engine.ml:136-137]()

### Maturity-Based Test Organization

```mermaid
graph TD
    tests["Unit_engine.tests()"] --> categorize["Testo.categorize by maturity"]
    
    categorize --> GA["GA Languages"]
    categorize --> Beta["Beta Languages"]
    categorize --> Experimental["Experimental Languages"]
    
    GA --> GATests["Strict test requirements"]
    Beta --> BetaTests["Moderate test requirements"]
    Experimental --> ExpTests["Basic test coverage"]
    
    GATests --> Languages1["Python, JavaScript, Java, Go, etc."]
    BetaTests --> Languages2["Kotlin, Swift, Scala, etc."]
    ExpTests --> Languages3["Ql, Move, Cairo, etc."]
```

Sources: [src/engine/tests/Unit_engine.ml:136-137]()

## Snapshot Testing

Semgrep uses snapshot testing for regression detection. Snapshot tests capture the output of the engine and compare it against saved "golden" snapshots. When the output changes, the test fails, and developers must review whether the change is intentional.

### Snapshot Test Locations

Snapshot test outputs are stored in:
- `tests/snapshots/semgrep-core/` - Core engine snapshots
- `cli/tests/default/e2e/snapshots/` - CLI snapshots

### Snapshot Test Workflow

```mermaid
graph TD
    RunTest["Run Test"] --> GenerateOutput["Generate Output"]
    GenerateOutput --> LoadSnapshot["Load Expected Snapshot"]
    
    LoadSnapshot --> Compare["Compare Output vs Snapshot"]
    
    Compare --> Match["Outputs Match"]
    Compare --> Differ["Outputs Differ"]
    
    Match --> Pass["Test Passes"]
    Differ --> ReviewChange["Review Change"]
    
    ReviewChange --> Intended["Change is Intended"]
    ReviewChange --> Bug["Change is a Bug"]
    
    Intended --> UpdateSnapshot["Update Snapshot File"]
    Bug --> FixCode["Fix Code"]
    
    UpdateSnapshot --> Pass
    FixCode --> RunTest
```

Snapshot updates are typically done by running tests with a special flag that overwrites the snapshot files with the new output.

Sources: [tests/snapshots/semgrep-core/]()

## Metachecker Tests

The metachecker validates Semgrep rules for correctness and best practices. `Test_metachecking.ml` contains tests for the metachecker itself.

### Metachecker Validation

The metachecker (`Check_rule.ml`) performs several types of validation:

1. **Pattern Validity**: Ensures patterns are syntactically valid for the target language
2. **Metavariable Usage**: Checks that metavariables used in conditions are defined in patterns
3. **Rule Structure**: Validates rule formula structure and composition
4. **Performance Hints**: Detects potentially slow patterns

Sources: [src/metachecking/Test_metachecking.ml:1-116](), [src/metachecking/Check_rule.ml:1-50]()

### Metachecker Test Structure

```mermaid
graph TD
    TestMetachecking["Test_metachecking.tests()"] --> LoadRules["Load Test Rules"]
    LoadRules --> ParseRules["Parse_rule.parse"]
    
    ParseRules --> ValidRules["Valid Rules"]
    ParseRules --> InvalidRules["Invalid Rules"]
    
    ValidRules --> CheckRule["Check_rule.check"]
    CheckRule --> NoErrors["No Errors Expected"]
    
    InvalidRules --> CheckRule2["Check_rule.check"]
    CheckRule2 --> ExpectErrors["Errors Expected"]
    
    NoErrors --> Pass["Test Pass"]
    ExpectErrors --> Pass
    
    CheckRule --> ActualErrors["Core_error.t list"]
    ActualErrors --> CompareErrors["Compare with Expected Errors"]
    CompareErrors --> Pass
```

Sources: [src/metachecking/Test_metachecking.ml:1-116](), [src/metachecking/Check_rule.ml:79-240]()

### Common Metachecker Test Cases

| Test Type | Description | Example |
|-----------|-------------|---------|
| Unknown Metavariable | Metavariable used but not defined | `metavariable-comparison` refers to undefined `$X` |
| Invalid Pattern | Pattern syntax error for language | Invalid regex in `pattern-regex` |
| Type Mismatch | Language-specific type checking | Using Python pattern on Java code |
| Performance Issue | Pattern that may be slow | Overly general patterns like `...` |

Sources: [src/metachecking/Check_rule.ml:82-240]()

## Running Tests

Tests are executed using dune:

```
dune test
```

This runs all tests in the repository, including:
- Engine unit tests (`Unit_engine.ml`)
- Helper function tests (`Test_engine.ml`)
- Metachecker tests (`Test_metachecking.ml`)

### Running Specific Tests

```
dune test src/engine/tests
dune test src/metachecking
```

### Test Output

Testo provides clear output showing:
- Test name and category
- Pass/fail status
- Failure details (when applicable)

Example output:
```
[ RUN      ] Python / patterns / basic-equality
[ OK       ] Python / patterns / basic-equality
[ RUN      ] JavaScript / taint / basic-flow
[ FAIL     ] JavaScript / taint / basic-flow
  Expected 2 matches, got 1
```

Sources: [src/engine/tests/Unit_engine.ml:22-23]()

## Integration with CI/CD

The testing framework is integrated into GitHub Actions workflows:

### Test Workflow Structure

```mermaid
graph TD
    GitHubActions[".github/workflows/tests.yml"] --> DuneTest["dune test"]
    
    DuneTest --> UnitEngine["Unit_engine.tests()"]
    DuneTest --> TestMetachecking["Test_metachecking.tests()"]
    DuneTest --> OtherTests["Other module tests"]
    
    UnitEngine --> PatternTests["Pattern matching tests"]
    UnitEngine --> TaintTests["Taint analysis tests"]
    UnitEngine --> AutofixTests["Autofix tests"]
    
    PatternTests --> Results["Test Results"]
    TaintTests --> Results
    AutofixTests --> Results
    TestMetachecking --> Results
    OtherTests --> Results
    
    Results --> Pass["All Pass - CI Success"]
    Results --> Fail["Any Fail - CI Failure"]
```

The test suite runs on every pull request and commit to ensure code quality and prevent regressions.

Sources: [src/tests/dune:1-42]()

### CI Test Execution

The CI pipeline executes tests in multiple environments:
- Different operating systems (Linux, macOS, Windows)
- Different architectures (x86, ARM64)
- Different OCaml versions

This ensures Semgrep works correctly across all supported platforms.

Sources: [src/tests/dune:1-42]()

## Best Practices for Rule Testing

1. **Create paired files**: For each rule file (e.g., `rule.yaml`), create a target file with the same name but appropriate extension (e.g., `rule.py`).
2. **Use appropriate annotations**: Mark expected matches with `ruleid:`, known false positives with `todook:`, and known false negatives with `todoruleid:`.
3. **Test edge cases**: Include both positive and negative test cases to ensure rules don't over-match.
4. **Test autofix**: For rules with `fix:` or `fix-regex:`, include `.fixed` files showing the expected result.
5. **Use engine-specific annotations**: For Pro users, use `proruleid:`, `prook:`, etc. to test behavior in different engines.
6. **Run with `--strict`**: Use strict mode to ensure complete test coverage.

## Conclusion

The Semgrep testing framework provides a powerful way to validate rule behavior. By using annotation comments, developers can clearly specify expected matches and non-matches, ensuring rules behave as intended across different engines and code patterns.

---

# Page: GitHub Actions Workflows

# GitHub Actions Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actionlint.yaml](.github/actionlint.yaml)
- [.github/workflows/.codemapignore](.github/workflows/.codemapignore)
- [.github/workflows/Makefile](.github/workflows/Makefile)
- [.github/workflows/build-test-core-x86.jsonnet](.github/workflows/build-test-core-x86.jsonnet)
- [.github/workflows/build-test-core-x86.yml](.github/workflows/build-test-core-x86.yml)
- [.github/workflows/build-test-docker.jsonnet](.github/workflows/build-test-docker.jsonnet)
- [.github/workflows/build-test-docker.yml](.github/workflows/build-test-docker.yml)
- [.github/workflows/build-test-osx-arm64.jsonnet](.github/workflows/build-test-osx-arm64.jsonnet)
- [.github/workflows/build-test-osx-arm64.yml](.github/workflows/build-test-osx-arm64.yml)
- [.github/workflows/build-test-osx-x86.jsonnet](.github/workflows/build-test-osx-x86.jsonnet)
- [.github/workflows/build-test-osx-x86.yml](.github/workflows/build-test-osx-x86.yml)
- [.github/workflows/libs/actions.libsonnet](.github/workflows/libs/actions.libsonnet)
- [.github/workflows/libs/docker.libsonnet](.github/workflows/libs/docker.libsonnet)
- [.github/workflows/libs/gha.libsonnet](.github/workflows/libs/gha.libsonnet)
- [.github/workflows/libs/semgrep.libsonnet](.github/workflows/libs/semgrep.libsonnet)
- [.github/workflows/libs/util.libsonnet](.github/workflows/libs/util.libsonnet)
- [.github/workflows/libs/windows.libsonnet](.github/workflows/libs/windows.libsonnet)
- [.github/workflows/lint.jsonnet](.github/workflows/lint.jsonnet)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/semgrep.jsonnet](.github/workflows/semgrep.jsonnet)
- [.github/workflows/semgrep.yml](.github/workflows/semgrep.yml)
- [.github/workflows/sync-with-PRO.jsonnet](.github/workflows/sync-with-PRO.jsonnet)
- [.github/workflows/sync-with-PRO.yml](.github/workflows/sync-with-PRO.yml)
- [.github/workflows/tests.jsonnet](.github/workflows/tests.jsonnet)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/trigger-semgrep-comparison-argo.jsonnet](.github/workflows/trigger-semgrep-comparison-argo.jsonnet)
- [.github/workflows/trigger-semgrep-comparison-argo.yml](.github/workflows/trigger-semgrep-comparison-argo.yml)

</details>



This document explains the GitHub Actions (GHA) workflow infrastructure for Semgrep, including how workflows are generated from Jsonnet sources, the main workflows that run on pull requests and releases, and the shared libraries that enable code reuse. For information about the CircleCI pipeline used for dogfooding and benchmarks, see [CircleCI Pipeline](#7.3). For details on E2E testing infrastructure, see [E2E Testing](#7.4).

## Overview

Semgrep's GitHub Actions workflows are **generated from Jsonnet** source files rather than written directly in YAML. This approach enables code reuse through shared libraries, type-safe configuration, and consistent patterns across multiple workflows. The workflows orchestrate multi-platform builds (Linux x86/ARM64, macOS x86/ARM64, Windows), run comprehensive test suites, validate Docker images, and perform code quality checks. All `.yml` files in [.github/workflows/]() are autogenerated and should not be edited directly.

## Workflow Generation System

### Jsonnet to YAML Compilation

The workflow generation system transforms `.jsonnet` source files into `.yml` GitHub Actions configuration files through a Makefile-based build process.

**Workflow Generation Flow**

```mermaid
graph TD
    subgraph "Source Files"
        TestsJson["tests.jsonnet"]
        LintJson["lint.jsonnet"]
        CoreJson["build-test-core-x86.jsonnet"]
        DockerJson["build-test-docker.jsonnet"]
    end
    
    subgraph "Shared Libraries"
        ActionsLib["actions.libsonnet<br/>Reusable steps"]
        SemgrepLib["semgrep.libsonnet<br/>Semgrep-specific config"]
        GHALib["gha.libsonnet<br/>GHA boilerplate"]
        DockerLib["docker.libsonnet<br/>Docker utilities"]
        UsesLib["uses.libsonnet<br/>Action versions"]
    end
    
    subgraph "Build System"
        Makefile["Makefile<br/>Orchestrates generation"]
        Converter["jsonnet_to_yaml.sh<br/>Jsonnet compiler"]
    end
    
    subgraph "Output Files"
        TestsYml["tests.yml<br/>AUTOGENERATED"]
        LintYml["lint.yml<br/>AUTOGENERATED"]
        CoreYml["build-test-core-x86.yml<br/>AUTOGENERATED"]
        DockerYml["build-test-docker.yml<br/>AUTOGENERATED"]
    end
    
    TestsJson --> Makefile
    LintJson --> Makefile
    CoreJson --> Makefile
    DockerJson --> Makefile
    
    ActionsLib --> TestsJson
    ActionsLib --> LintJson
    SemgrepLib --> TestsJson
    GHALib --> TestsJson
    DockerLib --> DockerJson
    UsesLib --> ActionsLib
    
    Makefile --> Converter
    Converter --> TestsYml
    Converter --> LintYml
    Converter --> CoreYml
    Converter --> DockerYml
```

**Sources:** [.github/workflows/Makefile:1-42](), [.github/workflows/tests.jsonnet:1-442](), [.github/workflows/libs/actions.libsonnet:1-346]()

The [Makefile](.github/workflows/Makefile:1-42) defines the transformation rules:

| Makefile Target | Input Pattern | Output Pattern | Script |
|----------------|---------------|----------------|--------|
| `all` | `*.jsonnet` | `*.yml` | [jsonnet_to_yaml.sh]() |
| `clean` | N/A | Removes all `.yml` | N/A |

Each generated `.yml` file includes the header `# AUTOGENERATED FROM <source>.jsonnet DO NOT MODIFY` to prevent manual editing. The CI workflow [lint.jsonnet:70-88]() validates that all YAML files are up-to-date by running `make clean && make` and checking for git diffs.

**Sources:** [.github/workflows/Makefile:26-31](), [.github/workflows/lint.jsonnet:70-88]()

## Main Workflows

### tests.yml Workflow

The `tests.yml` workflow is the primary CI pipeline that runs on every pull request and push to `develop`. It orchestrates platform-specific builds, runs test suites across multiple Python versions, validates Docker images, and runs QA tests against public repositories.

**tests.yml Job Dependency Graph**

```mermaid
graph TD
    subgraph "Build Jobs"
        BuildCoreX86["build-test-core-x86<br/>Reusable workflow<br/>Ubuntu Alpine container"]
        BuildOSXARM64["build-test-osx-arm64<br/>Reusable workflow<br/>macos-latest"]
        BuildOSXX86["build-test-osx-x86<br/>Reusable workflow<br/>macos-15-intel"]
        BuildDocker["build-test-docker<br/>Reusable workflow<br/>Depot multi-arch"]
    end
    
    subgraph "Test Jobs"
        TestSemgrepCore["test-semgrep-core<br/>OCaml unit tests<br/>Alpine container"]
        TestOSemgrep["test-osemgrep<br/>Known passing tests<br/>Alpine container"]
        TestCLI["test-cli<br/>Matrix: Python 3.10-3.14<br/>Pytest with snapshots"]
        TestQA["test-qa<br/>Matrix: 4 splits<br/>Public repos scan"]
        BenchmarksLite["benchmarks-lite<br/>Dummy benchmark validation"]
    end
    
    subgraph "Docker Variants"
        BuildPerfTests["build-test-docker-performance-tests<br/>Target: performance-tests"]
    end
    
    BuildCoreX86 --> TestCLI
    BuildCoreX86 --> TestQA
    BuildCoreX86 --> BenchmarksLite
    BuildDocker --> BuildPerfTests
```

**Sources:** [.github/workflows/tests.jsonnet:1-442](), [.github/workflows/tests.yml:1-296]()

#### Key Jobs

**build-test-core-x86**

This reusable workflow builds `semgrep-core` on Linux x86 and produces an artifact used by downstream jobs. It runs in an Alpine 3.23 container with OCaml 5.3.0.

| Step | Purpose | Implementation |
|------|---------|----------------|
| Checkout | Clone with submodules | [actions.checkout_with_submodules](.github/workflows/libs/actions.libsonnet:155-165) |
| Setup OCaml | Install opam and dependencies | [semgrep.opam_setup](.github/workflows/libs/semgrep.libsonnet:169-178) |
| Build | `opam exec -- make` | [semgrep.build_test_steps](.github/workflows/libs/semgrep.libsonnet:254-287) |
| Test | `opam exec -- make test` | [semgrep.build_test_steps](.github/workflows/libs/semgrep.libsonnet:283-286) |
| Artifact | Upload `bin/semgrep-core` | [actions.upload_artifact_step](.github/workflows/libs/actions.libsonnet:230-236) |

**Sources:** [.github/workflows/build-test-core-x86.jsonnet:1-47](), [.github/workflows/build-test-core-x86.yml:1-46]()

**test-cli**

Runs the Python CLI test suite across multiple Python versions (3.10-3.14) using pytest with snapshot testing. If snapshots change, the job automatically creates a PR to update them.

```mermaid
graph LR
    DownloadArtifact["Download<br/>semgrep-core-x86-artifact"] --> InstallArtifacts["sudo cp artifacts/* /usr/bin"]
    InstallArtifacts --> UVSync["uv sync<br/>Install Python deps"]
    UVSync --> RunPytest["pytest<br/>--snapshot-update"]
    RunPytest --> SnapshotCommit["If failed:<br/>Commit snapshots<br/>to new branch"]
    SnapshotCommit --> CommentPR["Comment on PR<br/>with update instructions"]
```

**Sources:** [.github/workflows/tests.jsonnet:150-195](), [.github/workflows/tests.yml:75-164]()

The snapshot update mechanism uses [EndBug/add-and-commit](.github/workflows/tests.jsonnet:58-64) action to automatically commit changes to a new branch `snapshot-updates-${{ github.run_id }}-${{ github.run_attempt }}` when tests fail. The [snapshot_update_pr_steps](.github/workflows/tests.jsonnet:31-93) function is reusable across workflows.

**test-qa**

Runs quality assurance tests against real public repositories, split into 4 parallel jobs for efficiency. Uses caching to avoid re-cloning repositories.

| Configuration | Value |
|--------------|-------|
| Strategy | `matrix.split: [1, 2, 3, 4]` |
| Test Command | `uv run pytest -n auto -vv --tb=short --splits 4 --group ${{ matrix.split }}` |
| Cache Key | `qa-public-repos-${{ hashFiles('semgrep/tests/qa/*public_repos*') }}-${{ matrix.split }}` |
| Cache Path | `~/.cache/qa-public-repos` |

**Sources:** [.github/workflows/tests.jsonnet:202-265](), [.github/workflows/tests.yml:205-254]()

**test-osemgrep**

Runs a subset of pytest tests known to pass with osemgrep (the OCaml-based CLI). This helps track migration progress from pysemgrep to osemgrep.

**Sources:** [.github/workflows/tests.jsonnet:109-116](), [.github/workflows/tests.yml:165-204]()

### lint.yml Workflow

The `lint.yml` workflow enforces code quality standards through pre-commit hooks, actionlint validation, and Jsonnet consistency checks.

**Lint Workflow Jobs**

```mermaid
graph TD
    PreCommit["pre-commit<br/>Runs .pre-commit-config.yaml<br/>Includes: Semgrep, mypy, black"]
    GithubActions["github-actions<br/>Runs actionlint<br/>Validates GHA syntax"]
    JsonnetGHA["jsonnet-gha<br/>Validates workflow generation<br/>make clean && make"]
    
    PreCommit:::lint
    GithubActions:::lint
    JsonnetGHA:::lint
    
    classDef lint fill:none,stroke:#333
```

**Sources:** [.github/workflows/lint.jsonnet:1-109](), [.github/workflows/lint.yml:1-65]()

**pre-commit Job**

Runs all pre-commit hooks defined in [.pre-commit-config.yaml](). The workflow explicitly skips `check-opam-conflicts` in CI because vendored dependencies are not present [.github/workflows/lint.jsonnet:35]().

Key steps:
1. Install OCaml and ocamlformat 0.27.0
2. Run `pre-commit/action@v4.0.0` with all files
3. Environment variable `SKIP=check-opam-conflicts` to avoid false positives

**Sources:** [.github/workflows/lint.jsonnet:14-46](), [.github/workflows/lint.yml:26-50]()

**jsonnet-gha Job**

Validates that all YAML workflow files are synchronized with their Jsonnet sources by running the Makefile generation and checking for uncommitted changes.

```bash
sudo apt-get update
sudo apt-get install jsonnet
cd .github/workflows
make clean
make
git diff --exit-code
```

If this job fails, it indicates that a `.jsonnet` file was modified without regenerating the corresponding `.yml` file.

**Sources:** [.github/workflows/lint.jsonnet:70-88](), [.github/workflows/lint.yml:14-25]()

### Platform-Specific Build Workflows

Semgrep builds on multiple platforms through reusable workflows that follow consistent patterns.

**Platform Build Matrix**

| Workflow | Runner | Container | Artifact Name | Reusable |
|----------|--------|-----------|---------------|----------|
| build-test-core-x86 | ubuntu-latest | alpine:3.23 | semgrep-core-x86-artifact | Yes |
| build-test-osx-x86 | macos-15-intel | Native | semgrep-osx-${{ github.sha }} | Yes |
| build-test-osx-arm64 | macos-latest | Native | semgrep-osx-arm64-${{ github.sha }} | Yes |

**Sources:** [.github/workflows/build-test-core-x86.jsonnet:1-47](), [.github/workflows/build-test-osx-x86.jsonnet:1-44](), [.github/workflows/build-test-osx-arm64.jsonnet:1-42]()

All platform builds follow the same step sequence defined by [semgrep.build_test_steps](.github/workflows/libs/semgrep.libsonnet:254-287):

1. `opam_setup()` - Configure OCaml environment with caching
2. `make install-deps` - Install OPAM dependencies
3. `make` - Build semgrep-core
4. `make test` - Run unit tests
5. Package and upload artifact

**macOS Runner Selection**

The macOS workflows use specific runner images based on architecture:
- **x86**: `macos-15-intel` (last Intel runner image available)
- **ARM64**: `macos-latest` (ARM-only starting with macOS 14)

**Sources:** [.github/workflows/build-test-osx-x86.jsonnet:15](), [.github/workflows/build-test-osx-arm64.jsonnet:11]()

### Docker Build Workflow

The `build-test-docker.yml` workflow builds multi-architecture Docker images using Depot.dev for efficient native ARM64 builds.

**Docker Build Architecture**

```mermaid
graph TD
    Input["Workflow Inputs<br/>docker-flavor, docker-tags<br/>artifact-name, target"]
    
    subgraph "Matrix Strategy"
        AMD64["Job: amd64<br/>Platform: linux/amd64"]
        ARM64["Job: arm64<br/>Platform: linux/arm64"]
    end
    
    subgraph "Build Steps"
        SetupQEMU["Setup QEMU<br/>if: architecture != 'amd64'"]
        SetupBuildx["docker/setup-buildx-action"]
        Metadata["docker/metadata-action<br/>Generate tags/labels"]
        DepotSetup["depot/setup-action"]
        DepotBuild["depot/build-push-action<br/>Output: /tmp/image.tar"]
    end
    
    subgraph "Validation"
        LoadImage["docker load --input /tmp/image.tar"]
        TestImage["./scripts/validate-docker-build.sh"]
    end
    
    Artifact["Upload artifact<br/>artifact-name-arch-architecture"]
    
    Input --> AMD64
    Input --> ARM64
    AMD64 --> SetupQEMU
    AMD64 --> SetupBuildx
    ARM64 --> SetupQEMU
    ARM64 --> SetupBuildx
    SetupBuildx --> Metadata
    Metadata --> DepotSetup
    DepotSetup --> DepotBuild
    DepotBuild --> LoadImage
    LoadImage --> TestImage
    TestImage --> Artifact
```

**Sources:** [.github/workflows/build-test-docker.jsonnet:1-155](), [.github/workflows/build-test-docker.yml:1-116]()

**Depot Integration**

Depot.dev provides fast native ARM64 builders and cross-platform caching. The workflow uses [depot/build-push-action](.github/workflows/build-test-docker.jsonnet:96) with:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `project` | `fhmxj6w9z8` | Depot project ID [semgrep.libsonnet:410]() |
| `platforms` | `linux/${{ matrix.architecture }}` | Per-job architecture |
| `outputs` | `type=docker,dest=/tmp/image.tar` | Export for testing |
| `buildx-fallback` | `false` | Fail fast on errors [build-test-docker.jsonnet:109]() |

The `buildx-fallback: false` setting is critical - when set to `true`, Depot errors would silently fallback to slow QEMU emulation (90+ minutes instead of 15 minutes). Setting it to `false` makes errors visible immediately.

**Sources:** [.github/workflows/build-test-docker.jsonnet:58-140](), [.github/workflows/libs/semgrep.libsonnet:409-410]()

### semgrep.yml (Dogfooding Workflow)

The `semgrep.yml` workflow runs `semgrep ci` on the Semgrep repository itself using the `semgrep/semgrep:canary` Docker image. This provides continuous validation that Semgrep can analyze its own codebase.

**Semgrep Dogfooding Jobs**

```mermaid
graph LR
    subgraph "Three Job Variants"
        SemgrepCI["semgrep-ci<br/>semgrep ci"]
        SemgrepCIOSS["semgrep-ci-oss<br/>semgrep ci --oss-only"]
        SemgrepCIDebug["semgrep-ci-debug<br/>semgrep ci --debug"]
    end
    
    Container["container:<br/>image: semgrep/semgrep:canary"]
    Secrets["env:<br/>SEMGREP_APP_TOKEN<br/>E2E_APP_TOKEN"]
    
    Container --> SemgrepCI
    Container --> SemgrepCIOSS
    Container --> SemgrepCIDebug
    Secrets --> SemgrepCI
    Secrets --> SemgrepCIOSS
    Secrets --> SemgrepCIDebug
```

**Sources:** [.github/workflows/semgrep.jsonnet:1-61](), [.github/workflows/semgrep.yml:1-45]()

**Trigger Conditions**

| Trigger | Behavior | Rationale |
|---------|----------|-----------|
| `pull_request_target` | Runs on PR from forks | Allows access to secrets safely [semgrep.jsonnet:35-38]() |
| `push` to `develop` | Full scan | Complete security analysis |
| `schedule: '50 15 * * *'` | Daily at random time | Regular validation, avoids GHA load spikes |
| `workflow_dispatch` | Manual trigger | Ad-hoc testing |

The workflow uses `pull_request_target` instead of `pull_request` to enable PRs from forks to access the `SEMGREP_APP_TOKEN` secret. However, this means workflow changes in PRs do not take effect until merged to `develop`.

**Sources:** [.github/workflows/semgrep.jsonnet:34-53](), [.github/workflows/semgrep.yml:37-44]()

## Shared Library Structure

The Jsonnet workflows depend on a set of shared libraries that provide reusable components, enforce consistency, and centralize configuration.

**Library Dependency Graph**

```mermaid
graph TD
    subgraph "Workflow Sources"
        TestsJsonnet["tests.jsonnet"]
        LintJsonnet["lint.jsonnet"]
        DockerWorkflow["build-test-docker.jsonnet"]
    end
    
    subgraph "Core Libraries"
        ActionsLib["actions.libsonnet<br/>Step factories"]
        SemgrepLib["semgrep.libsonnet<br/>Semgrep config"]
        GHALib["gha.libsonnet<br/>GHA boilerplate"]
        DockerLib["docker.libsonnet<br/>Docker utilities"]
    end
    
    subgraph "Supporting Libraries"
        UsesLib["uses.libsonnet<br/>Action version pins"]
        UtilLib["util.libsonnet<br/>Utility jobs"]
        WindowsLib["windows.libsonnet<br/>Windows-specific"]
    end
    
    TestsJsonnet --> ActionsLib
    TestsJsonnet --> SemgrepLib
    TestsJsonnet --> GHALib
    LintJsonnet --> ActionsLib
    LintJsonnet --> SemgrepLib
    DockerWorkflow --> DockerLib
    
    ActionsLib --> UsesLib
    SemgrepLib --> UsesLib
    SemgrepLib --> ActionsLib
    DockerLib --> ActionsLib
    DockerLib --> GHALib
    UtilLib --> UsesLib
```

**Sources:** [.github/workflows/libs/actions.libsonnet:1-346](), [.github/workflows/libs/semgrep.libsonnet:1-441](), [.github/workflows/libs/gha.libsonnet:1-133]()

### actions.libsonnet

Provides factory functions for common GitHub Actions steps with consistent configuration.

**Key Functions**

| Function | Return Type | Purpose | Example Usage |
|----------|-------------|---------|---------------|
| `checkout()` | Step array | Clone repository | [actions.libsonnet:146-152]() |
| `checkout_with_submodules()` | Step array | Clone with submodules + safety | [actions.libsonnet:155-165]() |
| `setup_python_step()` | Step object | Configure Python version | [actions.libsonnet:173-183]() |
| `uv_install_step` | Step object | Install uv 0.9.26 | [actions.libsonnet:190-193]() |
| `download_artifact_step()` | Step object | Download GHA artifact | [actions.libsonnet:5-13]() |
| `upload_artifact_step()` | Step object | Upload GHA artifact | [actions.libsonnet:230-236]() |
| `make_artifact_step()` | Step object | Package files for upload | [actions.libsonnet:219-229]() |

**checkout_with_submodules Implementation**

This function combines three steps to safely clone with submodules:
1. Configure git safedir [gha.libsonnet:87-90]()
2. Enable parallel fetch [gha.libsonnet:78-81]()
3. Checkout with `submodules: true` [actions.libsonnet:162]()

**Sources:** [.github/workflows/libs/actions.libsonnet:155-165](), [.github/workflows/libs/gha.libsonnet:76-90]()

**Python Version Management**

The library pins specific versions to prevent unexpected breakage:

```jsonnet
uv_version: '0.9.26',  // Also pinned in Dockerfile
default_python_version: '3.10',
python_version: '3.12',
```

**Sources:** [.github/workflows/libs/actions.libsonnet:189](), [.github/workflows/libs/semgrep.libsonnet:425-431]()

### semgrep.libsonnet

Contains Semgrep-specific configuration including OCaml setup, build steps, and deployment settings.

**Key Exports**

| Export | Type | Purpose |
|--------|------|---------|
| `opam_switch` | String | OCaml version: `'5.3.0'` |
| `opam_cache_version` | String | Cache invalidation key: `'v3'` |
| `opam_setup()` | Step object | Configure OCaml with caching |
| `build_test_steps()` | Step array | Standard build+test sequence |
| `build_wheel_steps()` | Step array | Package Python wheel |
| `depot_project_id` | String | Depot project: `'fhmxj6w9z8'` |
| `containers.ocaml_alpine` | Object | Alpine 3.23 container config |

**Sources:** [.github/workflows/libs/semgrep.libsonnet:53-82](), [.github/workflows/libs/semgrep.libsonnet:169-178](), [.github/workflows/libs/semgrep.libsonnet:254-287]()

**opam_setup Function**

Configures the OCaml environment using [semgrep/setup-ocaml](.github/workflows/libs/uses.libsonnet:33):

```jsonnet
local opam_setup = function(opam_switch='5.3.0') {
  uses: uses.semgrep.setup_ocaml,
  with: {
    'ocaml-compiler': opam_switch,
    'opam-pin': false,
    'save-opam-post-run': true,
    'cache-prefix': 'v3',
  },
};
```

The `cache-prefix` must be bumped when the compiler fork SHA changes to invalidate stale caches.

**Sources:** [.github/workflows/libs/semgrep.libsonnet:169-178](), [.github/workflows/libs/semgrep.libsonnet:156-162]()

**build_test_steps Function**

Generates the standard build and test sequence used across all platform builds:

```jsonnet
local build_test_steps(opam_switch='5.3.0', name='semgrep-core', time=false) = [
  opam_setup(opam_switch),
  { name: 'Install dependencies', run: 'opam exec -- make install-deps' },
  { name: 'Build %s' % name, run: 'opam exec -- make' },
] + (if time then [/* timed test steps */] else [
  { name: 'Test %s' % name, run: 'opam exec -- make test' },
])
```

When `time=true`, the function includes instrumentation to upload test duration metrics to `dashboard.semgrep.dev`.

**Sources:** [.github/workflows/libs/semgrep.libsonnet:254-287]()

**Slack Notification Helpers**

The library provides functions to post notifications to Slack's `#semgrep-cli-release` channel:

| Function | Purpose |
|----------|---------|
| `slack.notify_success_job()` | Post on workflow success |
| `slack.notify_failure_job()` | Post on workflow failure |

Both use `curl_notify()` helper to POST to `${{ secrets.NOTIFICATIONS_URL }}`.

**Sources:** [.github/workflows/libs/semgrep.libsonnet:119-151]()

### gha.libsonnet

Provides GitHub Actions boilerplate including trigger configurations, permission sets, and common patterns.

**Standard Trigger Configurations**

```jsonnet
{
  on_classic: {
    workflow_dispatch: null,
    pull_request: { types: ['opened', 'reopened', 'synchronize'] },
    push: { branches: ['develop', 'release-*'] },
  },
  
  on_dispatch_or_call: {
    workflow_dispatch: null,
    workflow_call: null,
  },
  
  on_schedule(cron): {
    workflow_dispatch: null,
    schedule: [{ cron: cron }],
  },
}
```

**Sources:** [.github/workflows/libs/gha.libsonnet:14-41]()

**Permission Sets**

| Permission Set | Use Case | Permissions |
|---------------|----------|-------------|
| `write_permissions` | Releases, S3 uploads | `id-token: write`, `contents: write` |
| `read_permissions` | Docker builds | `id-token: write`, `contents: read` |
| `pull_request_permissions` | Snapshot updates | `id-token: write`, `contents: write`, `pull-requests: write` |

**Sources:** [.github/workflows/libs/gha.libsonnet:42-61]()

**Git Configuration Helpers**

```jsonnet
{
  speedy_checkout_step: {
    name: 'Make checkout speedy',
    run: 'git config --global fetch.parallel 50',
  },
  
  git_safedir: {
    name: 'Configure git safedir properly',
    run: 'git config --global --add safe.directory $(pwd)',
  },
}
```

The `speedy_checkout_step` enables parallel git fetch to reduce checkout time in CI.

**Sources:** [.github/workflows/libs/gha.libsonnet:76-90]()

### docker.libsonnet

Provides utilities for building and pushing Docker images with Depot, including multi-architecture support and artifact extraction.

**Key Functions**

| Function | Purpose | Parameters |
|----------|---------|------------|
| `job()` | Complete Docker build job | `name`, `target`, `push`, `push_ecr`, `platforms` |
| `build_steps()` | Image build step sequence | `target`, `file`, `build_args`, `platforms` |
| `copy_from_docker_step()` | Extract files from image | `target`, `output_dir`, `platforms` |
| `retag_step()` | Retag existing image | `source_image`, `target_image`, `tag` |

**Sources:** [.github/workflows/libs/docker.libsonnet:1-534]()

**Depot Build Configuration**

The `build_steps()` function configures Depot builds with proper tagging:

```jsonnet
{
  id: 'build-%s-docker-image' % target,
  uses: uses.depot.build_push_action,
  with: {
    project: '${{ secrets.DEPOT_PROJECT_ID }}',
    context: '.',
    platforms: platforms,  // e.g., 'linux/amd64,linux/arm64'
    tags: '${{ steps.meta.outputs.tags }}',
    labels: '${{ steps.meta.outputs.labels }}',
    file: file,
    target: target,
    'build-args': '...',  // VCS refs, GitHub metadata
    'buildx-fallback': false,  // Fail fast on Depot errors
    push: push || push_ecr,
    load: load,
  },
}
```

**Sources:** [.github/workflows/libs/docker.libsonnet:310-376]()

**Docker Tag Strategy**

The metadata-action generates tags based on the event:

| Event | Tag Pattern | Example |
|-------|------------|---------|
| Pull request | `pr-<number>` | `pr-12345` |
| Branch push | `<branch>` | `develop` |
| Git tag | `<version>` | `1.87.0` |
| Any event | `sha-<commit>` | `sha-abc123` |

The `flavor` field controls prefixes/suffixes: `latest=false` prevents auto-tagging as `:latest`.

**Sources:** [.github/workflows/libs/docker.libsonnet:243-278]()

## Artifact Flow Between Jobs

GitHub Actions artifacts enable data transfer between jobs and workflow runs. Semgrep uses artifacts to pass compiled binaries, Docker images, and Python wheels.

**Artifact Dependencies in tests.yml**

```mermaid
graph TD
    BuildCoreX86["build-test-core-x86<br/>Produces: semgrep-core-x86-artifact<br/>Contents: bin/semgrep-core"]
    
    TestCLI["test-cli<br/>Downloads: semgrep-core-x86-artifact<br/>Extracts to: /usr/bin"]
    
    TestQA["test-qa<br/>Downloads: semgrep-core-x86-artifact<br/>Extracts to: /usr/bin"]
    
    BenchmarksLite["benchmarks-lite<br/>Downloads: semgrep-core-x86-artifact<br/>Extracts to: /usr/bin"]
    
    BuildDocker["build-test-docker<br/>Produces: semgrep-docker-image-artifact-arch-*<br/>Contents: /tmp/image.tar"]
    
    BuildPerfTests["build-test-docker-performance-tests<br/>Downloads: semgrep-docker-image-artifact (implicit)<br/>Target: performance-tests"]
    
    BuildCoreX86 --> TestCLI
    BuildCoreX86 --> TestQA
    BuildCoreX86 --> BenchmarksLite
    BuildDocker --> BuildPerfTests
```

**Sources:** [.github/workflows/tests.jsonnet:130-140](), [.github/workflows/build-test-core-x86.jsonnet:9]()

**Artifact Creation Pattern**

All build workflows follow this pattern:

```jsonnet
[
  // Build the binary
  { name: 'Build semgrep-core', run: 'opam exec -- make' },
  
  // Package for upload
  actions.make_artifact_step('bin/semgrep-core'),
  
  // Upload to GHA
  actions.upload_artifact_step('semgrep-core-x86-artifact'),
]
```

The [make_artifact_step](.github/workflows/libs/actions.libsonnet:219-229) function creates `artifacts.tgz`:

```bash
mkdir artifacts
cp <path> artifacts/
tar czf artifacts.tgz artifacts
rm -rf artifacts
```

**Sources:** [.github/workflows/libs/actions.libsonnet:219-236]()

**Artifact Download and Installation**

Consumers download and extract artifacts:

```jsonnet
local download_x86_artifacts = 
  actions.download_artifact_step('semgrep-core-x86-artifact');

local install_x86_artifacts = {
  name: 'Install artifacts',
  run: |||
    tar xf artifacts.tgz
    sudo cp artifacts/* /usr/bin
  |||,
};
```

This makes `semgrep-core` available in `$PATH` for subsequent steps.

**Sources:** [.github/workflows/tests.jsonnet:130-140]()

**Docker Artifact Persistence**

Docker builds produce `.tar` exports for validation:

```yaml
outputs: type=docker,dest=/tmp/image.tar
```

The image is then loaded for testing:

```bash
docker load --input /tmp/image.tar
./scripts/validate-docker-build.sh "$IMAGEID" linux/${{ matrix.architecture }}
```

**Sources:** [.github/workflows/build-test-docker.jsonnet:100](), [.github/workflows/build-test-docker.yml:34-42]()

## Workflow Reusability

Semgrep uses `workflow_call` triggers to create reusable workflows that can be invoked from other workflows.

**Reusable Workflow Pattern**

```jsonnet
{
  name: 'build-test-core-x86',
  on: gha.on_dispatch_or_call,  // Both manual and reusable
  jobs: { /* job definitions */ },
}
```

**Sources:** [.github/workflows/build-test-core-x86.jsonnet:38]()

**Calling Reusable Workflows**

The `tests.jsonnet` workflow calls multiple reusable workflows:

```jsonnet
{
  jobs: {
    'build-test-core-x86': {
      uses: './.github/workflows/build-test-core-x86.yml',
      secrets: 'inherit',
    },
    'build-test-osx-x86': {
      uses: './.github/workflows/build-test-osx-x86.yml',
      secrets: 'inherit',
    },
    'build-test-osx-arm64': {
      uses: './.github/workflows/build-test-osx-arm64.yml',
      secrets: 'inherit',
    },
    'build-test-docker': {
      uses: './.github/workflows/build-test-docker.yml',
      secrets: 'inherit',
      with: { /* workflow inputs */ },
    },
  }
}
```

The `secrets: 'inherit'` ensures called workflows can access secrets like `SEMGREP_APP_TOKEN`.

**Sources:** [.github/workflows/tests.jsonnet:424-435]()

## Container Execution

Several jobs run in Docker containers for consistency and access to pre-installed tools.

**Container Configuration**

```jsonnet
local containers = {
  ocaml_alpine: {
    opam_switch: '5.3.0',
    job(steps): {
      'runs-on': 'ubuntu-latest',
      container: 'alpine:3.23',
      env: { HOME: '/root' },  // GHA tampers with HOME
      steps: [
        { name: 'setup alpine',
          run: 'apk add --no-cache git git-lfs bash curl build-base make bubblewrap rsync',
        },
      ] + steps,
    },
  },
};
```

The `HOME: '/root'` override is necessary because GitHub Actions changes `HOME` in containers, which breaks opam.

**Sources:** [.github/workflows/libs/semgrep.libsonnet:56-81]()

**Jobs Using Containers**

| Job | Container | Rationale |
|-----|-----------|-----------|
| test-semgrep-core | alpine:3.23 | OCaml build environment |
| test-osemgrep | alpine:3.23 | OCaml build environment |
| build-test-core-x86 | alpine:3.23 | Consistent Linux build |
| semgrep-ci | semgrep/semgrep:canary | Dogfooding latest image |

**Sources:** [.github/workflows/tests.yml:255-282](), [.github/workflows/semgrep.yml:4-13]()

## OSS-to-Pro Synchronization

The `sync-with-PRO.yml` workflow enables importing external contributions from the public Semgrep repository into the private semgrep-proprietary repository.

**Sync Workflow Steps**

```mermaid
graph TD
    Input["Manual trigger<br/>Input: pr_number"]
    GetToken["Get JWT token<br/>semgrep-ci GitHub App"]
    GetToken2["Exchange for access token"]
    
    CheckoutOSS["Checkout OSS PR<br/>refs/pull/$pr_number/head"]
    CheckoutPRO["Checkout PRO<br/>semgrep/semgrep-proprietary"]
    
    GetInfo["Extract PR metadata<br/>title, body, author"]
    FindMergeBase["Find merge base with base branch"]
    GeneratePatches["git format-patch $MERGE_BASE..HEAD"]
    
    ApplyPatches["In PRO:<br/>git am --directory=OSS patches"]
    Push["Push to new branch<br/>sync-with-PRO-$run_id"]
    
    CreatePR["Create PRO PR<br/>with attribution"]
    CommentOSS["Comment on OSS PR<br/>with PRO PR link"]
    
    Input --> GetToken
    GetToken --> GetToken2
    GetToken2 --> CheckoutOSS
    CheckoutOSS --> CheckoutPRO
    CheckoutPRO --> GetInfo
    GetInfo --> FindMergeBase
    FindMergeBase --> GeneratePatches
    GeneratePatches --> ApplyPatches
    ApplyPatches --> Push
    Push --> CreatePR
    CreatePR --> CommentOSS
```

**Sources:** [.github/workflows/sync-with-PRO.jsonnet:1-170](), [.github/workflows/sync-with-PRO.yml:1-136]()

**Attribution Mechanism**

The workflow preserves original authorship through:

1. Extract first commit author: `git log "$MERGE_BASE..HEAD" --format='format:%aN <%aE>' | tail -n 1`
2. Add to PR body: `OSS-sync-author: John Doe <john@example.com>`
3. Later, the sync script uses this to attribute commits when syncing back to OSS

**Sources:** [.github/workflows/sync-with-PRO.jsonnet:73-81]()

**GitHub App Authentication**

The workflow uses a custom GitHub App (`semgrep-ci`) to access both repositories:

1. Generate JWT from app credentials [semgrep.libsonnet:12-22]()
2. Exchange JWT for installation access token [semgrep.libsonnet:23-42]()
3. Use token for git operations and `gh` commands

This approach is more secure than personal access tokens and provides better audit trails.

**Sources:** [.github/workflows/libs/semgrep.libsonnet:11-46](), [.github/workflows/sync-with-PRO.jsonnet:23-33]()

---

# Page: CircleCI Pipeline

# CircleCI Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [dev/optional.opam](dev/optional.opam)

</details>



## Purpose and Scope

This document describes the CircleCI configuration and pipeline used for the Semgrep project. CircleCI serves as a complementary continuous integration system alongside GitHub Actions, with three primary purposes: dogfooding Semgrep on its own codebase, validating builds on alternate CI platforms, and running scheduled jobs for benchmarks and statistics collection.

For general CI/CD infrastructure, see [Testing and CI/CD](#7). For GitHub Actions workflows, see [GitHub Actions Workflows](#7.2). For dogfooding strategy details, see [Dogfooding](#8.3). For benchmark execution details, see [Benchmarking](#7.5).

**Sources:** [.circleci/config.yml:1-11]()

## Overview and Design Philosophy

The CircleCI pipeline is intentionally minimal compared to the GitHub Actions infrastructure. It focuses on three strategic objectives:

| Objective | Rationale | Implementation |
|-----------|-----------|----------------|
| **Dogfooding** | Validates Semgrep works correctly by scanning its own codebase on every PR | `semgrep` job using experimental features |
| **Platform Validation** | Ensures Semgrep builds and runs on non-GitHub CI platforms | `build-ubuntu` job using Ubuntu-based Docker image |
| **Scheduled Monitoring** | Collects performance metrics and statistics without burdening PR workflows | Daily cron jobs for benchmarks and autofix stats |

The pipeline uses a Docker-based execution model where all jobs run inside pre-built containers. This differs from GitHub Actions' approach of installing dependencies on runner VMs, and serves as a validation that Semgrep's containerized distribution works correctly.

**Sources:** [.circleci/config.yml:1-11](), [.circleci/config.yml:19-22]()

## Job Definitions

### Job Architecture Diagram

```mermaid
graph TB
    subgraph "PR-Triggered Jobs"
        BuildUbuntu["build-ubuntu<br/>Docker: returntocorp/ocaml:ubuntu-2023-10-17<br/>Working Dir: /src"]
        SemgrepJob["semgrep<br/>Docker: returntocorp/semgrep:develop<br/>Working Dir: /src"]
    end
    
    subgraph "Scheduled Jobs (Cron)"
        BenchmarksJob["benchmarks<br/>Docker: returntocorp/semgrep:develop<br/>Daily 00:00 UTC"]
        AutofixStats["autofix-printing-stats<br/>Docker: ocaml/opam:ubuntu<br/>Daily 00:00 UTC"]
        PysemgrepLOC["pysemgrep-loc-stats<br/>Daily 12:00 UTC"]
    end
    
    subgraph "Build Steps"
        BuildUbuntu --> Checkout1["checkout"]
        Checkout1 --> GitSubmodule["git submodule update --init"]
        GitSubmodule --> OpamEnv["eval $(opam env)"]
        OpamEnv --> InstallDeps["make install-deps-for-semgrep-core<br/>make install-deps"]
        InstallDeps --> BuildCore["make core"]
    end
    
    subgraph "Dogfood Steps"
        SemgrepJob --> Checkout2["checkout"]
        Checkout2 --> RunSemgrep["semgrep --experimental<br/>--config semgrep.jsonnet<br/>--error --strict --verbose<br/>--exclude tests"]
    end
    
    subgraph "Benchmark Steps"
        BenchmarksJob --> Checkout3["checkout"]
        Checkout3 --> RunBench["cd perf<br/>./run-benchmarks --upload"]
    end
    
    subgraph "Autofix Stats Steps"
        AutofixStats --> Checkout4["checkout"]
        Checkout4 --> AptUpdate["apt-get install python3-pip jq"]
        AptUpdate --> PipInstall["pip3 install semgrep"]
        PipInstall --> AddPath["Add semgrep-core to PATH"]
        AddPath --> RunStats["opam exec --<br/>./stats/autofix-printing-stats/run --upload"]
    end
```

**Sources:** [.circleci/config.yml:18-99]()

### build-ubuntu

The `build-ubuntu` job validates that Semgrep's OCaml core builds successfully on Ubuntu using OPAM. This complements GitHub Actions' Alpine-based builds and provides an alternative platform validation.

**Configuration:**
- **Docker Image:** `returntocorp/ocaml:ubuntu-2023-10-17` (runs as root)
- **Working Directory:** `/src`
- **Execution:** On every PR except release branches

**Build Steps:**
1. Checkout repository: [.circleci/config.yml:29]()
2. Initialize git submodules: [.circleci/config.yml:30]()
3. Set up OPAM environment: `eval $(opam env)` [.circleci/config.yml:32]()
4. Install dependencies: `make install-deps-for-semgrep-core` and `make install-deps` [.circleci/config.yml:33-34]()
5. Build core: `make core` [.circleci/config.yml:35]()

The job provides redundancy with GitHub Actions workflows but uses a different base distribution (Ubuntu vs Alpine), which has caught platform-specific build issues in the past.

**Sources:** [.circleci/config.yml:23-36]()

### semgrep (Dogfooding)

The `semgrep` job runs Semgrep on its own codebase to detect regressions and validate that new features work correctly. This is the primary dogfooding mechanism in CircleCI.

**Configuration:**
- **Docker Image:** `returntocorp/semgrep:develop` (bleeding edge build)
- **Working Directory:** `/src`
- **Command:** `semgrep --experimental --config semgrep.jsonnet --error --strict --verbose --exclude tests`

**Key Flags:**
- `--experimental`: Enables experimental features being tested in production
- `--config semgrep.jsonnet`: Uses Jsonnet configuration format (coupling with `make check`)
- `--error`: Treats findings as errors, causing job failure
- `--strict`: Enforces strict parsing and validation
- `--verbose`: Provides detailed output for debugging
- `--exclude tests`: Skips test directories to focus on production code

**Branch Filtering:**
The job ignores branches created by semgrep-ci GitHub app to avoid "block-unregister-user" errors:
- `/release-.*/`
- `/update-semgrep-rules-.*/`

This filtering is necessary because the semgrep-ci GitHub app cannot be registered in CircleCI's environment.

**Sources:** [.circleci/config.yml:38-48](), [.circleci/config.yml:108-118]()

### benchmarks

The `benchmarks` job runs performance benchmarks and uploads results to the Semgrep dashboard. It executes daily on the `develop` branch as part of continuous performance monitoring.

**Configuration:**
- **Docker Image:** `returntocorp/semgrep:develop`
- **Schedule:** Daily at 00:00 UTC
- **Branch:** `develop` only
- **Timeout:** Default CircleCI timeout

**Execution:**
```bash
cd perf
./run-benchmarks --upload || true
```

The `|| true` suffix ensures the job always succeeds even if benchmark upload fails, preventing transient network issues from breaking the pipeline. Results are uploaded to:
- `https://dashboard.semgrep.dev/metrics`
- `https://metabase.corp.r2c.dev/collection/59-semgrep`

**Implementation Note:**
CircleCI disables Docker-in-Docker volume mounting, so benchmarks must run inside the `semgrep:develop` container rather than spawning a separate Semgrep container. This approach (Option B in the comments) ensures all utilities and dependencies are available in a single execution environment.

**Sources:** [.circleci/config.yml:49-68](), [.circleci/config.yml:134-149]()

### autofix-printing-stats

The `autofix-printing-stats` job collects statistics about autofix parsing and publishes them to the Semgrep dashboard. This job runs daily to monitor autofix feature health and regression detection.

**Configuration:**
- **Docker Image:** `ocaml/opam:ubuntu` (not `semgrep:develop` because OCaml is needed)
- **Schedule:** Daily at 00:00 UTC
- **Branch:** `develop` only
- **Timeout:** 60 minutes (specified due to potentially long execution)

**Setup Steps:**
1. Install system dependencies: `apt-get install -y python3-pip jq` [.circleci/config.yml:87-88]()
2. Install Semgrep via pip: `pip3 install semgrep --break-system-packages` [.circleci/config.yml:92]()
   - Uses `--break-system-packages` because apt doesn't provide Semgrep package
3. Add `semgrep-core` to PATH by parsing pip location output [.circleci/config.yml:97]()
4. Execute stats collection: `opam exec -- ./stats/autofix-printing-stats/run --upload` [.circleci/config.yml:98]()

**Design Note:**
This job uses a different base image than other scheduled jobs because it requires both OCaml tooling (for stats analysis) and the production Semgrep binary. A TODO comment suggests building a unified Docker image with both OCaml and semgrep-core in the future.

**Sources:** [.circleci/config.yml:71-98](), [.circleci/config.yml:151-164]()

### pysemgrep-loc-stats

The `pysemgrep-loc-stats` job is referenced in the scheduled workflows but has no corresponding job definition in the current configuration file. This appears to be a scheduled job for collecting lines-of-code statistics about the Python CLI.

**Configuration:**
- **Schedule:** Daily at 12:00 UTC
- **Branch:** `develop` only

The job definition is missing from the provided configuration, suggesting it may be defined elsewhere or is pending implementation.

**Sources:** [.circleci/config.yml:166-179]()

## Workflow Configuration

### Workflow Architecture

```mermaid
graph TB
    subgraph "PR Workflows"
        SemgrepWorkflow["semgrep<br/>Triggers: Every PR<br/>Excludes: /release-*/, /update-semgrep-rules-*/"]
        BuildWorkflow["build-and-check<br/>Triggers: Every PR<br/>Excludes: /release-*/, /update-semgrep-rules-*/"]
        
        SemgrepWorkflow --> SemgrepJobRun["Run: semgrep job"]
        BuildWorkflow --> BuildJobRun["Run: build-ubuntu job"]
    end
    
    subgraph "Scheduled Workflows (Cron)"
        BenchmarksWorkflow["benchmarks<br/>Schedule: 0 0 * * * (00:00 UTC)<br/>Branch: develop"]
        AutofixWorkflow["scheduled-autofix-printing-stats<br/>Schedule: 0 0 * * * (00:00 UTC)<br/>Branch: develop"]
        LOCWorkflow["scheduled-pysemgrep-loc-stats<br/>Schedule: 0 12 * * * (12:00 UTC)<br/>Branch: develop"]
        
        BenchmarksWorkflow --> BenchmarksJobRun["Run: benchmarks job"]
        AutofixWorkflow --> AutofixJobRun["Run: autofix-printing-stats job"]
        LOCWorkflow --> LOCJobRun["Run: pysemgrep-loc-stats job"]
    end
    
    Dashboard["dashboard.semgrep.dev/metrics<br/>metabase.corp.r2c.dev"]
    
    BenchmarksJobRun -.upload results.-> Dashboard
    AutofixJobRun -.upload stats.-> Dashboard
    LOCJobRun -.upload stats.-> Dashboard
```

**Sources:** [.circleci/config.yml:104-179]()

### PR-Triggered Workflows

#### semgrep Workflow

Runs the dogfooding `semgrep` job on every pull request to validate that Semgrep can analyze its own codebase without regressions.

**Branch Filters:**
- **Ignore:** `/release-.*/` and `/update-semgrep-rules-.*/` branches
- **Reason:** These branches are created by the semgrep-ci GitHub app, which cannot be registered in CircleCI's environment, causing authentication errors

**Sources:** [.circleci/config.yml:108-118]()

#### build-and-check Workflow

Runs the `build-ubuntu` job on every pull request to ensure OCaml core builds successfully on Ubuntu.

**Branch Filters:**
- **Ignore:** `/release-.*/` and `/update-semgrep-rules-.*/` branches
- **Reason:** Same as semgrep workflow - avoids conflicts with GitHub app branches

**Sources:** [.circleci/config.yml:120-127]()

### Scheduled Workflows (Crons)

CircleCI scheduled workflows use standard cron syntax (`minute hour day month weekday`) and run only on specified branches.

| Workflow | Schedule | Branch | Purpose |
|----------|----------|--------|---------|
| `benchmarks` | `0 0 * * *` (00:00 UTC) | `develop` | Upload performance benchmarks |
| `scheduled-autofix-printing-stats` | `0 0 * * *` (00:00 UTC) | `develop` | Collect autofix parsing statistics |
| `scheduled-pysemgrep-loc-stats` | `0 12 * * *` (12:00 UTC) | `develop` | Collect Python CLI LOC metrics |

All scheduled workflows run exclusively on the `develop` branch to ensure metrics reflect the latest development state rather than feature branches or releases.

**Sources:** [.circleci/config.yml:129-179]()

## Docker Images

CircleCI jobs use three different Docker images, each tailored to specific job requirements:

### Image Usage Matrix

| Image | Jobs | Purpose | Key Contents |
|-------|------|---------|--------------|
| `returntocorp/ocaml:ubuntu-2023-10-17` | `build-ubuntu` | OCaml compilation environment | OPAM, OCaml compiler, system build tools |
| `returntocorp/semgrep:develop` | `semgrep`, `benchmarks` | Latest Semgrep build | Semgrep binary, Python CLI, all runtime dependencies |
| `ocaml/opam:ubuntu` | `autofix-printing-stats` | OCaml + Python hybrid | OPAM, OCaml tooling, Ubuntu base (Semgrep installed via pip) |

### Image Selection Rationale

**returntocorp/ocaml:ubuntu-2023-10-17:**
- Provides stable OCaml compilation environment
- Tagged with specific date for reproducibility
- Used for build validation, not runtime execution

**returntocorp/semgrep:develop:**
- Contains bleeding-edge Semgrep build from `develop` branch
- Used for dogfooding to catch regressions early
- Preferred for benchmarks because all utilities are pre-installed

**ocaml/opam:ubuntu:**
- Community-maintained OCaml image
- Used when both OCaml tooling and Semgrep production binary are needed
- Requires manual Semgrep installation via pip (see autofix-printing-stats setup)

**Sources:** [.circleci/config.yml:24-25](), [.circleci/config.yml:40-41](), [.circleci/config.yml:61](), [.circleci/config.yml:80]()

## Integration with Monitoring Systems

CircleCI jobs upload results to two monitoring systems:

### Dashboard Integration Flow

```mermaid
sequenceDiagram
    participant CircleCI as CircleCI Job
    participant Script as Upload Script
    participant Dashboard as dashboard.semgrep.dev/metrics
    participant Metabase as metabase.corp.r2c.dev

    Note over CircleCI: Daily Cron at 00:00 UTC
    
    CircleCI->>Script: ./run-benchmarks --upload
    Script->>Script: Execute benchmarks
    Script->>Script: Collect metrics (time, memory, etc.)
    
    Script->>Dashboard: POST benchmark results
    Dashboard-->>Script: 200 OK
    
    Note over Dashboard,Metabase: Data synchronized
    
    Dashboard->>Metabase: Replicate metrics
    
    Note over Metabase: Collection 59: Semgrep Metrics
    
    CircleCI->>Script: ./stats/autofix-printing-stats/run --upload
    Script->>Script: Run autofix parsing
    Script->>Script: Compute success/failure rates
    
    Script->>Dashboard: POST autofix stats
    Dashboard-->>Script: 200 OK
```

**Sources:** [.circleci/config.yml:8-10](), [.circleci/config.yml:68](), [.circleci/config.yml:98]()

### Monitoring Endpoints

**dashboard.semgrep.dev/metrics:**
- Primary destination for CircleCI metrics uploads
- Displays performance trends and benchmark results
- Accessible to external users

**metabase.corp.r2c.dev/collection/59-semgrep:**
- Internal analytics dashboard
- Collection 59 contains Semgrep-specific metrics
- Used for deeper analysis and operational monitoring
- Corporate access only

### Upload Mechanisms

Both `benchmarks` and `autofix-printing-stats` jobs use `--upload` flags to transmit results:
- **benchmarks:** [.circleci/config.yml:68]() - Uploads via `./run-benchmarks --upload`
- **autofix-printing-stats:** [.circleci/config.yml:98]() - Uploads via `./stats/autofix-printing-stats/run --upload`

Upload failures are tolerated (`|| true` for benchmarks) to prevent transient network issues from breaking scheduled jobs.

**Sources:** [.circleci/config.yml:8-10](), [.circleci/config.yml:68](), [.circleci/config.yml:98]()

## Comparison with GitHub Actions

While GitHub Actions (see [GitHub Actions Workflows](#7.2)) serves as the primary CI/CD platform, CircleCI provides complementary capabilities:

| Aspect | GitHub Actions | CircleCI |
|--------|----------------|----------|
| **Primary Purpose** | PR validation, releases, multi-platform builds | Dogfooding, scheduled monitoring, platform validation |
| **Execution Model** | Runner VMs with installed dependencies | Docker containers only |
| **Build Matrix** | Multi-platform (Linux x86/ARM64, macOS, Windows) | Ubuntu only |
| **Test Coverage** | Unit tests, E2E tests, QA tests | Build validation only |
| **Scheduled Jobs** | Minimal | Primary use case (benchmarks, stats) |
| **Artifact Distribution** | PyPI, Docker Hub, GitHub Releases | None |

CircleCI's role is intentionally limited to avoid duplicating GitHub Actions' comprehensive test infrastructure. The dual-CI strategy validates that Semgrep works correctly across different CI platforms, which is important for users who may adopt Semgrep in non-GitHub environments.

**Sources:** [.circleci/config.yml:4-10](), [.circleci/config.yml:19-22]()

---

# Page: E2E Testing

# E2E Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/actionlint.yaml](.github/actionlint.yaml)
- [.github/workflows/.codemapignore](.github/workflows/.codemapignore)
- [.github/workflows/Makefile](.github/workflows/Makefile)
- [.github/workflows/build-test-core-x86.jsonnet](.github/workflows/build-test-core-x86.jsonnet)
- [.github/workflows/build-test-core-x86.yml](.github/workflows/build-test-core-x86.yml)
- [.github/workflows/build-test-docker.jsonnet](.github/workflows/build-test-docker.jsonnet)
- [.github/workflows/build-test-docker.yml](.github/workflows/build-test-docker.yml)
- [.github/workflows/build-test-osx-arm64.jsonnet](.github/workflows/build-test-osx-arm64.jsonnet)
- [.github/workflows/build-test-osx-arm64.yml](.github/workflows/build-test-osx-arm64.yml)
- [.github/workflows/build-test-osx-x86.jsonnet](.github/workflows/build-test-osx-x86.jsonnet)
- [.github/workflows/build-test-osx-x86.yml](.github/workflows/build-test-osx-x86.yml)
- [.github/workflows/libs/actions.libsonnet](.github/workflows/libs/actions.libsonnet)
- [.github/workflows/libs/docker.libsonnet](.github/workflows/libs/docker.libsonnet)
- [.github/workflows/libs/gha.libsonnet](.github/workflows/libs/gha.libsonnet)
- [.github/workflows/libs/semgrep.libsonnet](.github/workflows/libs/semgrep.libsonnet)
- [.github/workflows/libs/util.libsonnet](.github/workflows/libs/util.libsonnet)
- [.github/workflows/libs/windows.libsonnet](.github/workflows/libs/windows.libsonnet)
- [.github/workflows/lint.jsonnet](.github/workflows/lint.jsonnet)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/nightly.jsonnet](.github/workflows/nightly.jsonnet)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/semgrep.jsonnet](.github/workflows/semgrep.jsonnet)
- [.github/workflows/semgrep.yml](.github/workflows/semgrep.yml)
- [.github/workflows/sync-with-PRO.jsonnet](.github/workflows/sync-with-PRO.jsonnet)
- [.github/workflows/sync-with-PRO.yml](.github/workflows/sync-with-PRO.yml)
- [.github/workflows/test-e2e-semgrep-ci.jsonnet](.github/workflows/test-e2e-semgrep-ci.jsonnet)
- [.github/workflows/test-e2e-semgrep-ci.yml](.github/workflows/test-e2e-semgrep-ci.yml)
- [.github/workflows/tests.jsonnet](.github/workflows/tests.jsonnet)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/trigger-semgrep-comparison-argo.jsonnet](.github/workflows/trigger-semgrep-comparison-argo.jsonnet)
- [.github/workflows/trigger-semgrep-comparison-argo.yml](.github/workflows/trigger-semgrep-comparison-argo.yml)
- [.gitignore](.gitignore)
- [opam-lockfiles/semgrep.opam.linux-amd64.locked](opam-lockfiles/semgrep.opam.linux-amd64.locked)
- [opam-lockfiles/semgrep.opam.linux-arm64.locked](opam-lockfiles/semgrep.opam.linux-arm64.locked)
- [opam-lockfiles/semgrep.opam.mac-arm64.locked](opam-lockfiles/semgrep.opam.mac-arm64.locked)
- [opam-lockfiles/semgrep.opam.mac-x86.locked](opam-lockfiles/semgrep.opam.mac-x86.locked)
- [opam-lockfiles/semgrep.opam.windows-x86.locked](opam-lockfiles/semgrep.opam.windows-x86.locked)
- [perf/README.md](perf/README.md)
- [scripts/pick-lockfile.sh](scripts/pick-lockfile.sh)
- [scripts/release/bump](scripts/release/bump)
- [scripts/release/linuxbrew.Dockerfile](scripts/release/linuxbrew.Dockerfile)
- [src/configuring/dune](src/configuring/dune)

</details>



This page documents the end-to-end (E2E) testing infrastructure for `semgrep ci`, specifically the `test-e2e-semgrep-ci.yml` workflow. This workflow validates that the primary user-facing CI integration works correctly in realistic scenarios, including failure modes.

For unit and integration tests, see [Testing Framework](#7.1). For GitHub Actions workflow orchestration, see [GitHub Actions Workflows](#7.2). For performance testing, see [Benchmarking](#7.5).

## Overview

The E2E testing workflow runs daily via cron and can be triggered manually. It validates `semgrep ci` execution from Docker images against real-world scenarios including network failures and GitHub integration.

**Key Objectives:**
- Verify `semgrep ci` works from production Docker images (`semgrep/semgrep-nightly`)
- Test fail-open behavior when errors occur during scanning
- Validate differential scanning with real pull requests
- Ensure GitHub check integration functions correctly

**Workflow Structure:**

```mermaid
graph TB
    Input["get-inputs job<br/>Validate docker_tag input"]
    BasicTest["semgrep-ci job<br/>Basic semgrep ci execution"]
    FailOpenGit["semgrep-ci-fail-open job<br/>Test with git removed"]
    FailOpenBlocking["semgrep-ci-fail-open-blocking-findings job<br/>Test with blocking findings"]
    CreatePR["semgrep-ci-on-pr job<br/>Create PR in semgrep/e2e"]
    WaitChecks["wait-for-checks job<br/>Wait for GitHub checks"]
    Notify["notify-failure job<br/>Slack notification on failure"]
    
    Input --> BasicTest
    Input --> FailOpenGit
    Input --> FailOpenBlocking
    Input --> CreatePR
    CreatePR --> WaitChecks
    
    BasicTest --> Notify
    FailOpenGit --> Notify
    FailOpenBlocking --> Notify
    WaitChecks --> Notify
    
    style Notify fill:#fff,stroke:#666,stroke-dasharray: 5 5
```

**Sources:** [.github/workflows/test-e2e-semgrep-ci.jsonnet:1-181](), [.github/workflows/test-e2e-semgrep-ci.yml:1-198]()

## Workflow Jobs

### get-inputs Job

Validates and normalizes workflow inputs, defaulting to the `develop` docker tag when run via cron.

| Input | Default | Description |
|-------|---------|-------------|
| `docker_tag` | `develop` | Tag from `semgrep/semgrep-nightly` namespace |

The job outputs `docker_tag` for consumption by downstream jobs at `${{ needs.get-inputs.outputs.docker_tag }}`.

**Sources:** [.github/workflows/test-e2e-semgrep-ci.jsonnet:28-55](), [.github/workflows/test-e2e-semgrep-ci.yml:3-18]()

### Basic CI Test (semgrep-ci)

Executes a straightforward `semgrep ci` run to validate core functionality.

```mermaid
graph LR
    Container["semgrep/semgrep-nightly:TAG<br/>Docker container"]
    Checkout["Checkout code<br/>actions/checkout"]
    Run["semgrep ci<br/>Basic execution"]
    
    Container --> Checkout
    Checkout --> Run
```

**Configuration:**
- **Container:** `semgrep/semgrep-nightly:${{ needs.get-inputs.outputs.docker_tag }}`
- **Environment:** `SEMGREP_APP_TOKEN` set to `${{ secrets.SEMGREP_E2E_APP_TOKEN }}`
- **Command:** `semgrep ci`

This test validates that a basic scan completes successfully with platform integration.

**Sources:** [.github/workflows/test-e2e-semgrep-ci.jsonnet:60-71](), [.github/workflows/test-e2e-semgrep-ci.yml:42-51]()

### Fail-Open Tests

The workflow includes two fail-open tests to ensure `semgrep ci` doesn't block CI pipelines when encountering errors.

#### semgrep-ci-fail-open Job

Tests that Semgrep gracefully handles the absence of `git` by removing the binary before execution.

**Test Setup:**
1. Remove git binary: `rm /usr/bin/git`
2. Execute: `semgrep ci --suppress-errors`
3. Expected: Scan completes with exit code 0

**Environment:**
- `SEMGREP_APP_URL: https://staging.semgrep.dev`
- `SEMGREP_USER_AGENT_APPEND: semgrep-ci-e2e`

The `--suppress-errors` flag enables fail-open mode, preventing scan failures from blocking CI.

**Sources:** [.github/workflows/test-e2e-semgrep-ci.jsonnet:76-92](), [.github/workflows/test-e2e-semgrep-ci.yml:52-67]()

#### semgrep-ci-fail-open-blocking-findings Job

Tests that fail-open mode still exits with non-zero when blocking findings are present, even with `--suppress-errors`.

**Test Logic:**
1. Create test file with known violation:
   ```python
   import click
   click.echo(click.style("foo"))
   ```
2. Run `semgrep ci --suppress-errors`
3. **Expected behavior:** Command exits non-zero (blocking finding takes precedence)
4. **Test assertion:** If exit code is 0, test exits with code 2 to fail the job

This validates that `--suppress-errors` suppresses operational errors (networking, git failures) but not security findings.

**Sources:** [.github/workflows/test-e2e-semgrep-ci.jsonnet:97-119](), [.github/workflows/test-e2e-semgrep-ci.yml:68-92]()

### PR-Based Differential Scanning (semgrep-ci-on-pr)

Creates a real pull request in the `semgrep/e2e` repository to test differential scanning capabilities.

```mermaid
sequenceDiagram
    participant GHA as GitHub Actions
    participant Auth as GitHub App Auth
    participant E2E as semgrep/e2e repo
    participant PR as Pull Request
    
    GHA->>Auth: Request JWT token
    Auth-->>GHA: JWT
    GHA->>Auth: Exchange for installation token
    Auth-->>GHA: GitHub token
    
    GHA->>E2E: Checkout default branch
    GHA->>E2E: Create branch e2e-test-pr-{RUN_ID}
    GHA->>E2E: Update version in scripts/change-version.sh
    GHA->>E2E: Commit changes
    GHA->>E2E: Push branch
    
    GHA->>PR: Create PR via gh pr create
    PR-->>GHA: PR URL and number
    
    Note over GHA: Output pr-number for wait-for-checks
```

**Authentication Flow:**

The workflow uses the `semgrep-ci` GitHub App for authentication to bypass branch protection and rate limits.

1. **JWT Generation:** Uses `SEMGREP_CI_APP_ID` and `SEMGREP_CI_APP_KEY` secrets
2. **Token Exchange:** Converts JWT to installation access token via GitHub API
3. **Token Usage:** Authenticates git and GitHub CLI operations

**PR Creation Process:**

1. **Branch Creation:** `e2e-test-pr-${{ github.run_id }}`
2. **Version Update:** `scripts/change-version.sh "$DOCKER_TAG"`
3. **Commit:** "chore: Bump version to $DOCKER_TAG"
4. **PR Creation:** `gh pr create --title "chore: fake PR for $DOCKER_TAG" --body "Fake PR" --base "develop" --head "e2e-test-pr-${RUN_ID}"`

The PR number is extracted from the URL and output for the `wait-for-checks` job.

**Sources:** [.github/workflows/test-e2e-semgrep-ci.jsonnet:124-174](), [.github/workflows/test-e2e-semgrep-ci.yml:93-146](), [.github/workflows/libs/semgrep.libsonnet:11-46]()

## Wait-for-Checks Logic

The `wait-for-checks` job ensures GitHub checks complete on the PR before proceeding.

```mermaid
stateDiagram-v2
    [*] --> Authenticate
    Authenticate --> PollChecks: Get token
    
    PollChecks --> CheckExists: Query statusCheckRollup
    CheckExists --> Wait: length = 0
    Wait --> PollChecks: Sleep 30s
    
    CheckExists --> WatchChecks: length > 0
    WatchChecks --> CheckComplete: gh pr checks --watch
    CheckComplete --> [*]
```

**Implementation:**

**Step 1: Wait for Checks to Register**
```bash
LEN_CHECKS=$(gh pr -R semgrep/e2e view ${{ needs.semgrep-ci-on-pr.outputs.pr-number }} \
  --json statusCheckRollup --jq '.statusCheckRollup | length');
while [ ${LEN_CHECKS} = "0" ]; do
  echo "No checks available yet"
  sleep 30
  LEN_CHECKS=$(gh pr -R semgrep/e2e view ${{ needs.semgrep-ci-on-pr.outputs.pr-number }} \
    --json statusCheckRollup --jq '.statusCheckRollup | length');
done
```

This polling loop handles the delay between PR creation and GitHub registering check runs.

**Step 2: Wait for Checks to Complete**
```bash
gh pr -R semgrep/e2e checks ${{ needs.semgrep-ci-on-pr.outputs.pr-number }} \
  --interval 30 --watch
```

The `--watch` flag blocks until all checks reach a terminal state (success, failure, or cancelled).

**GitHub CLI Commands Used:**
- `gh pr view`: Retrieves PR status including `statusCheckRollup`
- `gh pr checks --watch`: Monitors check status with 30-second polling interval

**Sources:** [.github/workflows/test-e2e-semgrep-ci.jsonnet:179-201](), [.github/workflows/test-e2e-semgrep-ci.yml:147-187]()

## Workflow Scheduling and Inputs

### Trigger Configuration

| Trigger Type | Schedule/Configuration |
|--------------|------------------------|
| **Schedule (cron)** | `43 20 * * *` (8:43 PM UTC daily) |
| **Manual (workflow_dispatch)** | Via GitHub Actions UI with `docker_tag` input |

### Docker Tag Selection

The workflow supports testing different Semgrep versions by specifying tags from the `semgrep/semgrep-nightly` registry:

- **Default:** `develop` (tracks latest develop branch build)
- **Custom:** Any tag in `semgrep/semgrep-nightly` namespace (e.g., `canary`, specific commit SHAs)

**Tag Resolution Logic:**
```javascript
// Defined in get-inputs job
docker_tag = inputs.docker_tag || 'develop'
```

This allows testing release candidates or specific commits before promoting to `latest` or `canary`.

**Sources:** [.github/workflows/test-e2e-semgrep-ci.jsonnet:28-38](), [.github/workflows/test-e2e-semgrep-ci.yml:189-198]()

## Failure Notification

The `notify-failure` job sends alerts to Slack when any test fails.

**Notification Content:**
- Docker tag that failed
- PR number from `semgrep/e2e` repository
- Link to workflow run: `https://github.com/semgrep/semgrep/actions/workflows/test-e2e-semgrep-ci.yml`

**Slack Integration:**
- Webhook URL: `${{ secrets.NOTIFICATIONS_URL }}`
- Channel: `#semgrep-cli-release`
- Format: JSON payload with `text` field

**Job Dependencies:**
```yaml
needs:
  - semgrep-ci
  - semgrep-ci-on-pr
  - semgrep-ci-fail-open
  - semgrep-ci-fail-open-blocking-findings
  - wait-for-checks
  - get-inputs
```

The job runs with `if: failure()` condition, executing only when any dependency fails.

**Sources:** [.github/workflows/test-e2e-semgrep-ci.jsonnet:206-223](), [.github/workflows/test-e2e-semgrep-ci.yml:19-41](), [.github/workflows/libs/semgrep.libsonnet:119-151]()

## Test Repository Structure

The `semgrep/e2e` repository serves as the target for differential scanning tests.

**Key Components:**
- `scripts/change-version.sh`: Updates Docker image version references
- `.github/workflows/`: Contains Semgrep CI workflow that gets triggered on PRs
- Configuration files: Semgrep rules and policies applied during scans

**PR Lifecycle:**
1. Created by `semgrep-ci-on-pr` job
2. Triggers Semgrep CI checks in `semgrep/e2e`
3. `wait-for-checks` monitors completion
4. PR remains open for manual inspection (not automatically closed)

This approach provides realistic testing of how users integrate Semgrep into their CI/CD pipelines with pull request workflows.

**Sources:** [.github/workflows/test-e2e-semgrep-ci.jsonnet:124-174]()

---

# Page: Benchmarking

# Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.dockerignore](.dockerignore)
- [.github/workflows/nightly.jsonnet](.github/workflows/nightly.jsonnet)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/test-e2e-semgrep-ci.jsonnet](.github/workflows/test-e2e-semgrep-ci.jsonnet)
- [.github/workflows/test-e2e-semgrep-ci.yml](.github/workflows/test-e2e-semgrep-ci.yml)
- [.gitignore](.gitignore)
- [dev/optional.opam](dev/optional.opam)
- [opam-lockfiles/semgrep.opam.linux-amd64.locked](opam-lockfiles/semgrep.opam.linux-amd64.locked)
- [opam-lockfiles/semgrep.opam.linux-arm64.locked](opam-lockfiles/semgrep.opam.linux-arm64.locked)
- [opam-lockfiles/semgrep.opam.mac-arm64.locked](opam-lockfiles/semgrep.opam.mac-arm64.locked)
- [opam-lockfiles/semgrep.opam.mac-x86.locked](opam-lockfiles/semgrep.opam.mac-x86.locked)
- [opam-lockfiles/semgrep.opam.windows-x86.locked](opam-lockfiles/semgrep.opam.windows-x86.locked)
- [perf/README.md](perf/README.md)
- [scripts/pick-lockfile.sh](scripts/pick-lockfile.sh)
- [scripts/release/bump](scripts/release/bump)
- [scripts/release/linuxbrew.Dockerfile](scripts/release/linuxbrew.Dockerfile)
- [src/configuring/dune](src/configuring/dune)

</details>



## Purpose and Scope

The Semgrep benchmarking system provides continuous performance monitoring by running realistic workloads and tracking execution time and resource usage over time. Benchmarks run daily in CI and upload metrics to a centralized dashboard for regression detection and performance trend analysis.

This page covers the performance benchmarking infrastructure. For information about functional testing, see [Testing Framework](#7.1). For E2E testing of the CI workflow, see [E2E Testing](#7.4).

**Sources:** [perf/README.md:1-20]()

## System Architecture

The benchmarking system consists of three main components: benchmark configurations that define what to run, execution scripts that run the benchmarks and collect metrics, and a dashboard that stores and visualizes the results over time.

```mermaid
graph TB
    subgraph "Configuration"
        Configs["Benchmark Configs<br/>perf/configs/*.yaml"]
        Rules["Rule Sets<br/>perf/rules/*.yml"]
    end
    
    subgraph "Execution Environment"
        CircleCI["CircleCI Cron<br/>Daily at 00:00 UTC"]
        Docker["Docker Image<br/>returntocorp/semgrep:develop"]
        RunScript["perf/run-benchmarks<br/>Main execution script"]
        ComparePerf["perf/compare-perf<br/>Regression detection"]
        CompareFindings["perf/compare-bench-findings<br/>Finding validation"]
    end
    
    subgraph "Benchmark Workspace"
        BenchDir["perf/bench/<br/>(gitignored)"]
        InputDirs["input/<br/>repos + rules"]
        PrepDirs["prep/<br/>preparation artifacts"]
    end
    
    subgraph "Results Storage"
        Dashboard["Semgrep Dashboard<br/>dashboard.semgrep.dev/metrics"]
        Metabase["Metabase Visualization<br/>metabase.corp.r2c.dev"]
    end
    
    Configs --> RunScript
    Rules --> RunScript
    CircleCI --> Docker
    Docker --> RunScript
    
    RunScript --> BenchDir
    BenchDir --> InputDirs
    BenchDir --> PrepDirs
    
    RunScript --> ComparePerf
    ComparePerf --> Dashboard
    
    RunScript --> CompareFindings
    
    Dashboard --> Metabase
```

**Sources:** [perf/README.md:18-51](), [.circleci/config.yml:58-68](), [.gitignore:193-205]()

## Benchmark Execution Flow

Benchmarks execute in three sequential stages: running the benchmarks with multiple Semgrep variants, comparing performance metrics to detect regressions, and validating that findings match expected snapshots.

```mermaid
sequenceDiagram
    participant CircleCI
    participant RunBench as perf/run-benchmarks
    participant Semgrep as semgrep binary
    participant ComparePerf as perf/compare-perf
    participant CompareFind as perf/compare-bench-findings
    participant Dashboard as dashboard.semgrep.dev
    
    CircleCI->>RunBench: Trigger daily at 00:00 UTC
    
    Note over RunBench: Load configs from perf/configs/
    Note over RunBench: Clone target repos to perf/bench/
    
    loop For each benchmark
        loop For each variant
            RunBench->>Semgrep: Execute with variant options
            Semgrep-->>RunBench: Execution time, findings
        end
    end
    
    RunBench->>RunBench: Collect metrics:<br/>total-time, memory, etc.
    RunBench->>Dashboard: Upload metrics with --upload flag
    
    RunBench->>ComparePerf: Pass baseline and current metrics
    ComparePerf->>ComparePerf: Calculate percentage deviation
    Note over ComparePerf: Check if deviation exceeds threshold
    
    RunBench->>CompareFind: Pass findings output
    CompareFind->>CompareFind: Compare against snapshots
    Note over CompareFind: Verify finding consistency
```

**Sources:** [perf/README.md:82-96](), [.circleci/config.yml:64-68]()

## Benchmark Configuration

### Configuration File Format

Benchmarks are defined in YAML configuration files located in `perf/configs/`. Each configuration specifies target repositories, rule sets, and command-line options to pass to Semgrep.

| Field | Description | Example |
|-------|-------------|---------|
| `runs.name` | Benchmark identifier | `"zulip"` |
| `runs.repos` | Target repositories with commit hashes | `[{url: "...", commit_hash: "..."}]` |
| `runs.rule_configs` | Paths to rule YAML files | `["rules/zulip/semgrep.yml"]` |
| `runs.opts` | CLI options for this benchmark | `["--fast"]` |

**Example Configuration:**
```yaml
runs:
  - name: zulip
    repos:
      - url: https://github.com/zulip/zulip
        commit_hash: 829f9272d2c4299a0c0a37a09802248d8136c0a8
    rule_configs:
      - rules/zulip/semgrep.yml
    opts: [--fast]
```

**Sources:** [perf/README.md:98-115]()

### Variant System

The benchmarking system supports running multiple Semgrep variants to compare different optimization strategies. Variants can enable or disable specific features (e.g., `--matching-cache`, `--no-matching-cache`) or pass options to `semgrep-core`.

Variants are controlled by the `SEMGREP_VARIANTS` variable. When running with `--std-only`, only the standard variant executes. Without this flag, all configured variants run, enabling performance comparisons.

**Sources:** [perf/README.md:116-124]()

## Workspace Structure

The benchmark workspace is organized hierarchically with separate directories for each benchmark's inputs and preparation artifacts. The entire `perf/bench/` directory is gitignored to prevent checking in large target repositories.

```mermaid
graph TD
    Bench["perf/bench/<br/>(gitignored)"]
    
    Bench --> Dummy["dummy/"]
    Bench --> NJS["njs/"]
    Bench --> Other["(other benchmarks)"]
    
    Dummy --> DummyInput["input/"]
    Dummy --> DummyPrep["prep/"]
    
    DummyInput --> DummyDir["dummy/"]
    DummyInput --> DummyRules["rules/<br/>exec.yaml"]
    DummyInput --> DummyTargets["targets/<br/>hello.js, malformed.js"]
    
    NJS --> NJSInput["input/"]
    NJS --> NJSPrep["prep/"]
    
    NJSInput --> JuiceShop["juice-shop/<br/>(cloned repo)"]
    NJSInput --> NJSScan["njsscan/<br/>(cloned repo)"]
```

**Sources:** [perf/README.md:24-51](), [.gitignore:193-205]()

## Metrics and Dashboard Integration

### Metric Naming Convention

Benchmark metrics follow the naming pattern `semgrep.bench.<benchmark-name>.<variant>.<metric-type>`. For example:
- `semgrep.bench.njs.std.total-time` - Total execution time for the `njs` benchmark with standard variant
- `semgrep.bench.zulip.fast.total-time` - Total time for `zulip` benchmark with `--fast` option

**Sources:** [perf/README.md:52-56]()

### Dashboard Upload

When the `--upload` flag is provided to `perf/run-benchmarks`, metrics are sent to `dashboard.semgrep.dev/metrics`. This upload is typically enabled only in CI to maintain consistency in the execution environment.

The dashboard stores historical performance data, enabling trend analysis and regression detection. Semgrep employees can access visualizations at:
- Primary dashboard: `https://dashboard.semgrep.dev/metrics`
- Metabase queries: `https://metabase.corp.r2c.dev/question/560-semgrep-bench-all-history`

**Sources:** [perf/README.md:52-60](), [.circleci/config.yml:68]()

## Performance Regression Detection

The `perf/compare-perf` script compares benchmark results between baseline and current versions to detect performance regressions. It calculates percentage deviations and posts updates if metrics increase significantly.

**Deviation Thresholds:**
- **Large increase**: Alerts trigger when performance degrades beyond a high threshold
- **Small increase**: Warnings trigger for minor but notable performance changes

**Sources:** [perf/README.md:87-90]()

## Finding Validation

The `perf/compare-bench-findings` script validates that the findings produced by benchmarks match expected snapshots. This ensures that performance optimizations do not inadvertently change Semgrep's analysis behavior.

**Sources:** [perf/README.md:89-90]()

## Local Development

### Running Benchmarks Manually

Developers can run benchmarks locally using the Makefile or by invoking `./run-benchmarks` directly. Local runs do not upload results to the dashboard.

```bash
# Run all benchmarks with the local semgrep binary
cd perf/
make

# Or invoke run-benchmarks directly
./run-benchmarks
```

By default, local runs use the `semgrep` command available in `$PATH` and run with maximum CPU parallelism.

**Sources:** [perf/README.md:64-75]()

### Visual Comparison with Plotting

For local development with multiple variants, the `--plot-benchmarks` flag enables visual comparison of performance differences. This requires installing the `tk` package and Python libraries `matplotlib` and `pandas`.

```bash
./run-benchmarks --plot-benchmarks
```

**Sources:** [perf/README.md:122-124]()

### Reproducing CI Benchmarks

To reproduce the exact benchmarks run in CI, follow the workflow defined in `scripts/run-benchmarks.sh`:

1. **Install specific Semgrep version:** Install a baseline version via pip
2. **Run benchmarks:** Execute `perf/run-benchmarks` with both baseline and local versions
3. **Compare performance:** Run `perf/compare-perf` to detect regressions
4. **Validate findings:** Run `perf/compare-bench-findings` to check output consistency

**Note:** Running these scripts may modify `cli/Pipfile` and `cli/Pipfile.lock`. These changes should not be committed.

**Sources:** [perf/README.md:77-96]()

## CI Integration

### CircleCI Daily Cron

Benchmarks execute daily in CircleCI at 00:00 UTC on the `develop` branch. The job uses the `returntocorp/semgrep:develop` Docker image, which includes the latest development version of Semgrep.

**CircleCI Job Configuration:**
```yaml
benchmarks:
  docker:
    - image: returntocorp/semgrep:develop
  steps:
    - checkout
    - run:
        name: benchmarks
        command: |
          cd perf
          ./run-benchmarks --upload || true
```

The `|| true` suffix ensures the job always succeeds even if benchmarks fail, preventing CI pipeline blockage while still collecting metrics for investigation.

**Sources:** [.circleci/config.yml:58-68](), [.circleci/config.yml:133-149]()

### Benchmark Schedule Workflow

```mermaid
graph LR
    Cron["Daily Cron<br/>00:00 UTC"]
    Branch["develop branch"]
    DockerBuild["Docker Build<br/>returntocorp/semgrep:develop"]
    BenchJob["CircleCI benchmarks job"]
    Upload["Upload to Dashboard"]
    
    Cron --> Branch
    Branch --> DockerBuild
    DockerBuild --> BenchJob
    BenchJob --> Upload
    
    style Cron fill:#f9f9f9
    style Upload fill:#f9f9f9
```

**Sources:** [.circleci/config.yml:133-149]()

## Docker Image for CI

The `returntocorp/semgrep:develop` Docker image is used for benchmark execution. This image is automatically built and pushed to DockerHub whenever changes merge to the `develop` branch, ensuring benchmarks always test the latest code.

**Troubleshooting Local Docker Usage:**
```bash
# Update local image
docker pull returntocorp/semgrep:develop

# Start interactive shell
docker run -it returntocorp/semgrep:develop

# Mount local code for testing
docker run -v "$(pwd)"/my_stuff:/home/semgrep/my_stuff -it returntocorp/semgrep:develop
```

**Sources:** [perf/README.md:126-162]()

## Requirements

The benchmarking system requires:

- **Semgrep binary:** Available in `$PATH` or via Docker image
- **Git:** For cloning target repositories
- **Python 3:** For running benchmark scripts
- **Optional (for plotting):** `tk` package, `matplotlib`, `pandas`

**Sources:** [perf/README.md:10-16]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/nightly.jsonnet](.github/workflows/nightly.jsonnet)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/test-e2e-semgrep-ci.jsonnet](.github/workflows/test-e2e-semgrep-ci.jsonnet)
- [.github/workflows/test-e2e-semgrep-ci.yml](.github/workflows/test-e2e-semgrep-ci.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [changelog.d/uv.changed](changelog.d/uv.changed)
- [cli/Makefile](cli/Makefile)
- [cli/pyproject.toml](cli/pyproject.toml)
- [cli/setup.py](cli/setup.py)
- [cli/src/semgrep/__init__.py](cli/src/semgrep/__init__.py)
- [cli/tests/check-markers](cli/tests/check-markers)
- [cli/uv.lock](cli/uv.lock)
- [dune-project](dune-project)
- [opam-lockfiles/semgrep.opam.linux-amd64.locked](opam-lockfiles/semgrep.opam.linux-amd64.locked)
- [opam-lockfiles/semgrep.opam.linux-arm64.locked](opam-lockfiles/semgrep.opam.linux-arm64.locked)
- [opam-lockfiles/semgrep.opam.mac-arm64.locked](opam-lockfiles/semgrep.opam.mac-arm64.locked)
- [opam-lockfiles/semgrep.opam.mac-x86.locked](opam-lockfiles/semgrep.opam.mac-x86.locked)
- [opam-lockfiles/semgrep.opam.windows-x86.locked](opam-lockfiles/semgrep.opam.windows-x86.locked)
- [perf/README.md](perf/README.md)
- [release_changes.md](release_changes.md)
- [scripts/pick-lockfile.sh](scripts/pick-lockfile.sh)
- [scripts/release/bump](scripts/release/bump)
- [scripts/release/linuxbrew.Dockerfile](scripts/release/linuxbrew.Dockerfile)
- [semgrep.opam](semgrep.opam)
- [semgrep.opam.template](semgrep.opam.template)
- [setup.py](setup.py)
- [src/configuring/dune](src/configuring/dune)
- [src/core/Version.ml](src/core/Version.ml)

</details>



This document provides resources and information for developers working on the Semgrep codebase. It covers development environment setup, building, testing, debugging, and dogfooding practices. For more specific information on related topics, see [Development Environment](#6.1), [Metrics and Telemetry](#6.2), [Dogfooding](#6.3), and [Git Integration](#6.4).

## Development Environment Setup

Semgrep development is well-supported in Visual Studio Code with pre-configured tasks and debugging configurations to streamline the development workflow.

### VS Code Configuration

```mermaid
graph TD
    VSCodeIDE["VS Code IDE"] --> TasksJSON["tasks.json"]
    VSCodeIDE --> LaunchJSON["launch.json"]
    
    TasksJSON --> MakeCommand["make"]
    TasksJSON --> MakeCoreCommand["make core"]
    TasksJSON --> MakeCoreBCCommand["make core-bc"]
    TasksJSON --> MakeTestBCCommand["make test-bc"]
    TasksJSON --> MakeTestCommand["make test"]
    
    LaunchJSON --> OcamlEarlybird["type: ocaml.earlybird"]
    OcamlEarlybird --> SemgrepCoreConfig["name: Semgrep Core: Help"]
    OcamlEarlybird --> OSemgrepConfig["name: OSemgrep: Help"]
    OcamlEarlybird --> OSemgrepLSPConfig["name: OSemgrep: LSP"]
    OcamlEarlybird --> TestLSConfig["name: Test: LS"]
    
    SemgrepCoreConfig --> SemgrepCoreBCPath["program: bin/semgrep-core.bc"]
    OSemgrepConfig --> OSemgrepBCPath["program: bin/osemgrep.bc"]
    OSemgrepLSPConfig --> OSemgrepBCPath
    TestLSConfig --> TestBCPath["program: _build/default/src/tests/test.bc"]
```

Sources: [.vscode/tasks.json:1-47](), [.vscode/launch.json:1-37]()

### Build Tasks

VS Code is configured with the following build tasks in `tasks.json`:

| Task | Command | Description |
|------|---------|-------------|
| Build | `make` | Build the entire project |
| Build Core | `make core` | Build just the core engine |
| Build Core Bytecode | `make core-bc` | Build core as bytecode for debugging |
| Build Test Bytecode | `make test-bc` | Build tests as bytecode for debugging |
| Test | `make test` | Run the test suite |

Sources: [.vscode/tasks.json:5-46]()

## Build System

Semgrep uses a Make-based build system to build various components of the codebase. The build system compiles both native executables for regular use and bytecode versions for debugging.

```mermaid
graph TD
    BuildSystem["Build System"] --> MakeFile["Makefile"]
    MakeFile --> MakeAll["make (all targets)"]
    MakeFile --> MakeCore["make core (core engine only)"]
    MakeFile --> MakeCoreBytecode["make core-bc (bytecode for debugging)"]
    MakeFile --> MakeTestBytecode["make test-bc (test bytecode)"]
    
    MakeAll --> NativeArtifacts["Native Executables"]
    MakeAll --> BytecodeArtifacts["Bytecode Executables"]
    
    NativeArtifacts --> SemgrepCoreBin["bin/semgrep-core"]
    NativeArtifacts --> OSemgrepBin["bin/osemgrep"]
    
    BytecodeArtifacts --> SemgrepCoreBC["bin/semgrep-core.bc"]
    BytecodeArtifacts --> OSemgrepBC["bin/osemgrep.bc"]
    BytecodeArtifacts --> TestBC["_build/default/src/tests/test.bc"]
```

Sources: [.vscode/tasks.json:5-28]()

## Debugging

Semgrep can be debugged using VS Code's OCaml Earlybird debugger with pre-configured launch configurations.

### Debug Configurations

```mermaid
graph TD
    EarlybirdDebugger["ocaml.earlybird debugger"] --> BuildCoreBCTask["preLaunchTask: Build Core Bytecode"]
    EarlybirdDebugger --> BuildTestBCTask["preLaunchTask: Build Test Bytecode"]
    
    BuildCoreBCTask --> SemgrepCoreBinary["bin/semgrep-core.bc"]
    BuildCoreBCTask --> OSemgrepBinary["bin/osemgrep.bc"]
    BuildTestBCTask --> TestBinary["_build/default/src/tests/test.bc"]
    
    SemgrepCoreBinary --> HelpArgument["arguments: ['--help']"]
    OSemgrepBinary --> HelpArgument
    OSemgrepBinary --> LSPArgument["arguments: ['lsp', '--experimental']"]
    TestBinary --> LSTestArgument["arguments: ['test', 'Language Server']"]
```

VS Code is configured with the following debug configurations in `launch.json`:

| Configuration | Program | Arguments | Pre-Launch Task |
|---------------|---------|-----------|----------------|
| Semgrep Core: Help | `bin/semgrep-core.bc` | `--help` | Build Core Bytecode |
| OSemgrep: Help | `bin/osemgrep.bc` | `--help` | Build Core Bytecode |
| OSemgrep: LSP | `bin/osemgrep.bc` | `lsp --experimental` | Build Core Bytecode |
| Test: LS | `_build/default/src/tests/test.bc` | `test "Language Server"` | Build Test Bytecode |

Each configuration requires building the corresponding bytecode file before launching the debugger.

Sources: [.vscode/launch.json:1-37]()

## Dogfooding

Semgrep practices "dogfooding" (running Semgrep on itself) as part of its development and benchmarking process. This helps ensure quality and identify performance issues in real-world codebases.

### Dogfooding Preparation Script

```mermaid
graph TD
    DogfoodPrepScript["perf/bench/dogfood/prep script"] --> InputDir["mkdir -p input"]
    InputDir --> YmlExtract["gunzip -c semgrep_r_all.yml.gz > input/semgrep.yml"]
    YmlExtract --> InputCD["cd input"]
    InputCD --> ShallowCloneFunction["shallow_clone() bash function"]
    
    ShallowCloneFunction --> SemgrepAppRepo["name: semgrep-app"]
    ShallowCloneFunction --> SemgrepRepo["name: semgrep"]
    
    SemgrepAppRepo --> GitHubURL["url: git@github.com:returntocorp/semgrep-app.git"]
    SemgrepRepo --> GitHubURL2["url: git@github.com:returntocorp/semgrep-app.git"]
    
    SemgrepAppRepo --> CommitHash["commit: a660afb6bdb397862cab5b54221540a58698f55b"]
    SemgrepRepo --> CommitHash
    
    GitHubURL --> GitCommands["git commands (init, remote add, fetch, checkout)"]
    GitHubURL2 --> GitCommands
```

The `perf/bench/dogfood/prep` script prepares the environment for running Semgrep against its own codebase:

1. Creates an `input` directory
2. Extracts compressed ruleset (`semgrep_r_all.yml.gz`) to `input/semgrep.yml`
3. Defines a `shallow_clone` function for efficiently cloning specific commits
4. Clones the following repositories at specific commits:
   - `semgrep-app` from `git@github.com:returntocorp/semgrep-app.git` (commit: `a660afb6bdb397862cab5b54221540a58698f55b`)
   - `semgrep` from the same repository and commit

This preparation enables benchmarking Semgrep's performance when scanning its own codebase.

Sources: [perf/bench/dogfood/prep:1-44]()

## Development Workflow

Based on the provided configuration files, a typical Semgrep development workflow involves the following steps:

```mermaid
graph TD
    Development["Development Process"] --> MakeCommand["make (build all)"]
    MakeCommand --> MakeCoreCommand["make core (build core only)"]
    MakeCoreCommand --> MakeCoreBCCommand["make core-bc (build bytecode for debugging)"]
    MakeCoreBCCommand --> MakeTestCommand["make test (run tests)"]
    
    MakeTestCommand --> DebugComponents["Debug Components (if needed)"]
    DebugComponents --> EarlybirdSemgrepCore["Debug bin/semgrep-core.bc"]
    DebugComponents --> EarlybirdOSemgrep["Debug bin/osemgrep.bc"]
    DebugComponents --> EarlybirdTestBC["Debug test.bc"]
    
    MakeTestCommand --> DogfoodTesting["Dogfooding Testing"]
    DogfoodTesting --> PrepScript["perf/bench/dogfood/prep"]
    PrepScript --> SemgrepRun["Run Semgrep on Semgrep"]
    SemgrepRun --> AnalyzeResults["Analyze Results"]
    AnalyzeResults --> FixIssues["Fix Issues"]
    FixIssues --> MakeCommand
```

This development cycle involves:

1. Building components with Make commands
2. Testing functionality with `make test`
3. Debugging issues using bytecode compilation and the VS Code Earlybird debugger
4. Dogfooding by running Semgrep on itself
5. Iterating based on results

Sources: [.vscode/tasks.json:1-47](), [.vscode/launch.json:1-37](), [perf/bench/dogfood/prep:1-44]()

## Core Development Components

The Semgrep development environment centers around these key components:

| Component | File Path | Description |
|-----------|-----------|-------------|
| Semgrep Core | `bin/semgrep-core.bc` | Core pattern matching engine (OCaml bytecode) |
| OSemgrep | `bin/osemgrep.bc` | OCaml CLI implementation (bytecode) |
| Language Server | `bin/osemgrep.bc lsp --experimental` | Language Server Protocol implementation |
| Test Framework | `_build/default/src/tests/test.bc` | Test suite for Semgrep components |
| Dogfooding Script | `perf/bench/dogfood/prep` | Script for testing Semgrep on itself |

These components comprise the core building blocks of the Semgrep development ecosystem.

Sources: [.vscode/launch.json:1-37](), [.vscode/tasks.json:1-47](), [perf/bench/dogfood/prep:1-44]()

## Best Practices for Semgrep Development

Based on the configuration files and build system, several best practices emerge for Semgrep development:

1. **Use the provided VS Code tasks** for building and testing
2. **Build bytecode versions** (`make core-bc`, `make test-bc`) when debugging is needed
3. **Use the OCaml Earlybird debugger** for stepping through OCaml code
4. **Run the test suite** (`make test`) after making changes
5. **Test Semgrep against itself** using the dogfooding scripts to verify both functionality and performance

Following these practices ensures a smoother development experience and helps maintain code quality throughout the project.

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/actionlint.yaml](.github/actionlint.yaml)
- [.github/workflows/.codemapignore](.github/workflows/.codemapignore)
- [.github/workflows/Makefile](.github/workflows/Makefile)
- [.github/workflows/build-test-core-x86.jsonnet](.github/workflows/build-test-core-x86.jsonnet)
- [.github/workflows/build-test-core-x86.yml](.github/workflows/build-test-core-x86.yml)
- [.github/workflows/build-test-docker.jsonnet](.github/workflows/build-test-docker.jsonnet)
- [.github/workflows/build-test-docker.yml](.github/workflows/build-test-docker.yml)
- [.github/workflows/build-test-osx-arm64.jsonnet](.github/workflows/build-test-osx-arm64.jsonnet)
- [.github/workflows/build-test-osx-arm64.yml](.github/workflows/build-test-osx-arm64.yml)
- [.github/workflows/build-test-osx-x86.jsonnet](.github/workflows/build-test-osx-x86.jsonnet)
- [.github/workflows/build-test-osx-x86.yml](.github/workflows/build-test-osx-x86.yml)
- [.github/workflows/libs/actions.libsonnet](.github/workflows/libs/actions.libsonnet)
- [.github/workflows/libs/docker.libsonnet](.github/workflows/libs/docker.libsonnet)
- [.github/workflows/libs/gha.libsonnet](.github/workflows/libs/gha.libsonnet)
- [.github/workflows/libs/semgrep.libsonnet](.github/workflows/libs/semgrep.libsonnet)
- [.github/workflows/libs/util.libsonnet](.github/workflows/libs/util.libsonnet)
- [.github/workflows/libs/windows.libsonnet](.github/workflows/libs/windows.libsonnet)
- [.github/workflows/lint.jsonnet](.github/workflows/lint.jsonnet)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/nightly.jsonnet](.github/workflows/nightly.jsonnet)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/semgrep.jsonnet](.github/workflows/semgrep.jsonnet)
- [.github/workflows/semgrep.yml](.github/workflows/semgrep.yml)
- [.github/workflows/sync-with-PRO.jsonnet](.github/workflows/sync-with-PRO.jsonnet)
- [.github/workflows/sync-with-PRO.yml](.github/workflows/sync-with-PRO.yml)
- [.github/workflows/test-e2e-semgrep-ci.jsonnet](.github/workflows/test-e2e-semgrep-ci.jsonnet)
- [.github/workflows/test-e2e-semgrep-ci.yml](.github/workflows/test-e2e-semgrep-ci.yml)
- [.github/workflows/tests.jsonnet](.github/workflows/tests.jsonnet)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/trigger-semgrep-comparison-argo.jsonnet](.github/workflows/trigger-semgrep-comparison-argo.jsonnet)
- [.github/workflows/trigger-semgrep-comparison-argo.yml](.github/workflows/trigger-semgrep-comparison-argo.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [changelog.d/uv.changed](changelog.d/uv.changed)
- [cli/Makefile](cli/Makefile)
- [cli/pyproject.toml](cli/pyproject.toml)
- [cli/setup.py](cli/setup.py)
- [cli/src/semgrep/__init__.py](cli/src/semgrep/__init__.py)
- [cli/tests/check-markers](cli/tests/check-markers)
- [cli/uv.lock](cli/uv.lock)
- [dune-project](dune-project)
- [opam-lockfiles/semgrep.opam.linux-amd64.locked](opam-lockfiles/semgrep.opam.linux-amd64.locked)
- [opam-lockfiles/semgrep.opam.linux-arm64.locked](opam-lockfiles/semgrep.opam.linux-arm64.locked)
- [opam-lockfiles/semgrep.opam.mac-arm64.locked](opam-lockfiles/semgrep.opam.mac-arm64.locked)
- [opam-lockfiles/semgrep.opam.mac-x86.locked](opam-lockfiles/semgrep.opam.mac-x86.locked)
- [opam-lockfiles/semgrep.opam.windows-x86.locked](opam-lockfiles/semgrep.opam.windows-x86.locked)
- [perf/README.md](perf/README.md)
- [release_changes.md](release_changes.md)
- [scripts/pick-lockfile.sh](scripts/pick-lockfile.sh)
- [scripts/release/bump](scripts/release/bump)
- [scripts/release/linuxbrew.Dockerfile](scripts/release/linuxbrew.Dockerfile)
- [semgrep.opam](semgrep.opam)
- [semgrep.opam.template](semgrep.opam.template)
- [setup.py](setup.py)
- [src/configuring/dune](src/configuring/dune)
- [src/core/Version.ml](src/core/Version.ml)

</details>



## Purpose

This document covers the setup process for developing Semgrep, including `make setup` and `make dev-setup` targets, OPAM environment configuration, Python dependency management with `uv`, pre-commit hooks, and development dependencies. For overall architecture context, see [Product Architecture](1.1). For build and release processes, see [Build and Release](6).

## Prerequisites

Development requires:
- **Operating System**: Linux, macOS, or Windows (via WSL2)
- **Git**: Version control and submodule management
- **OCaml**: Version 5.3.0 (managed via OPAM)
- **Python**: Version 3.10 or later
- **OPAM**: OCaml package manager
- **uv**: Fast Python package installer (replaces pipenv)
- **Build tools**: gcc, make, bubblewrap, rsync

Sources: [Makefile:1-31](), [dune-project:61](), [cli/setup.py:46-51]()

## Quick Start

### Initial Setup

```bash
# Clone repository with submodules
git clone https://github.com/semgrep/semgrep.git
cd semgrep
git submodule update --init --recursive

# Run setup (installs OCaml dependencies)
make setup

# Optionally install development-only dependencies
make dev-setup
```

The `make setup` target performs:
1. Creates necessary symlinks via `scripts/make-symlinks`
2. Checks bash version compatibility
3. Selects appropriate OPAM lockfile for your platform
4. Installs OCaml dependencies for semgrep-core

The `make dev-setup` target additionally installs optional development dependencies defined in `dev/optional.opam`.

Sources: [Makefile:379-391]()

## OCaml Environment Setup

### OPAM Initialization

Semgrep requires OCaml 5.3.0 with a custom compiler fork:

```bash
# Initialize OPAM if not already done
opam init

# The setup process will create a switch and install dependencies
# This is handled by make setup, but manually:
opam switch create 5.3.0
eval $(opam env)
```

Sources: [Dockerfile:118](), [dune-project:61]()

### Compiler Fork

Semgrep uses a forked OCaml compiler for specific optimizations. The fork is pinned in `semgrep.opam.template`:

```ocaml
["ocaml-variants.5.3.0" "git+https://github.com/semgrep/ocaml.git#8521d35f98c3bbd7fdcb6678bf120b334b4b6a9c"]
```

The `make install-opam-deps` target (called by `make setup`) handles pinning this fork automatically.

Sources: [semgrep.opam.template:13](), [Makefile:281-292]()

### Platform-Specific Lockfiles

OPAM dependencies are locked per platform to ensure reproducible builds. The `scripts/pick-lockfile.sh` script selects the appropriate lockfile:

| Platform | Lockfile |
|----------|----------|
| Linux x86-64 | `opam-lockfiles/semgrep.opam.linux-amd64.locked` |
| Linux ARM64 | `opam-lockfiles/semgrep.opam.linux-arm64.locked` |
| macOS x86-64 | `opam-lockfiles/semgrep.opam.mac-x86.locked` |
| macOS ARM64 | `opam-lockfiles/semgrep.opam.mac-arm64.locked` |

The lockfile is symlinked to `semgrep.opam.locked` and used by OPAM's `--locked` flag during installation.

Sources: [Makefile:316-318](), [opam-lockfiles/semgrep.opam.linux-amd64.locked:1-10]()

### Dependency Installation

The `make install-deps-for-semgrep-core` target orchestrates dependency installation:

1. **Tree-sitter runtime**: Fetches, builds, and installs the tree-sitter C library locally
2. **Static libcurl**: Builds a static libcurl for networking (Alpine/Linux)
3. **OPAM packages**: Installs all OCaml dependencies from the lockfile

```bash
make install-deps-for-semgrep-core
```

The installation respects the `REQUIRED_DEPS` variable which includes:
- `./semgrep.opam` - Main package dependencies
- `./dev/required.opam` - Required development tools
- `$(EXTRA_OPAM_DEPS)` - Additional dependencies (e.g., for Pro repo)

Sources: [Makefile:246-253](), [Makefile:234-238]()

## Python Environment Setup

### Using uv

Semgrep has migrated from `pipenv` to `uv` for faster Python dependency management. The `uv` tool is a Rust-based package installer that is significantly faster than pip.

**Installation**:
```bash
# On macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Or via pip
pip install uv==0.9.26
```

**Usage**:
```bash
cd cli

# Install dependencies (creates/updates uv.lock)
uv sync

# Run commands in the uv environment
uv run semgrep --version
uv run pytest tests/
```

The `uv.lock` file in `cli/` locks all Python dependencies with exact versions and hashes for reproducibility.

Sources: [.github/workflows/tests.yml:14-16](), [.github/workflows/tests.yml:26](), [.github/workflows/libs/actions.libsonnet:186-196]()

### Python Version Requirements

Semgrep supports Python 3.10 through 3.14. The wheel build system produces wheels compatible with all these versions:

```python
python = "cp310.cp311.cp312.cp313.cp314.py310.py311.py312.py313.py314"
```

The minimum version constraint is enforced in `setup.py` via the `python_requires` field.

Sources: [cli/setup.py:46-51](), [cli/pyproject.toml:1-20]()

## Pre-commit Hooks

### Overview

Semgrep uses pre-commit hooks to enforce code quality and consistency. The configuration is in `.pre-commit-config.yaml` and runs automatically on `git commit` after installation.

**Installation**:
```bash
# Install pre-commit tool
pip install pre-commit

# Install git hooks
pre-commit install
```

### Hook Categories

The pre-commit configuration includes:

| Category | Hooks | Purpose |
|----------|-------|---------|
| **Standard Checks** | check-added-large-files, check-json, check-yaml, check-merge-conflict, trailing-whitespace | File integrity and formatting |
| **Python Formatting** | black, autoflake, reorder-python-imports | Code style enforcement |
| **Python Type Checking** | mypy | Static type checking |
| **Python Linting** | flake8 | Code quality checks |
| **OCaml Formatting** | lint-ocaml (via `scripts/lint-ocaml`) | OCaml code formatting with ocamlformat |
| **Shell Scripts** | shellcheck | Shell script validation |
| **Docker** | hadolint | Dockerfile linting |
| **YAML/JSON/Markdown** | prettier | Formatting |
| **Jsonnet** | jsonnet-format | Workflow file formatting |
| **Semgrep Dogfooding** | semgrep (Python, Bandit rules) | Running Semgrep on itself |

Sources: [.pre-commit-config.yaml:1-270]()

### Semgrep Dogfooding

Pre-commit runs Semgrep on the codebase itself with:
- Custom rules in `semgrep.jsonnet`
- Python security rules (p/python, p/bandit)
- Options: `--experimental`, `--error`, `--skip-unknown-extensions`, `--metrics=off`

The dogfooding hook uses `--config semgrep.jsonnet` which allows using Jsonnet for rule configuration.

Sources: [.pre-commit-config.yaml:219-269]()

### Mypy Configuration

Type checking uses two configurations:
- `mypy.ini` - Strict checking for source code
- `mypy-tests.ini` - Relaxed checking for test code

Additional type stubs are specified in the pre-commit config's `additional_dependencies`.

Sources: [.pre-commit-config.yaml:90-139]()

### Manual Pre-commit Stages

Some hooks run only in CI with `stages: [manual]`:
- Docker-based Semgrep scanning (slower but tests actual docker image)

Sources: [.pre-commit-config.yaml:287-310]()

## Development Dependencies

### OCaml Dependencies Structure

Dependencies are organized across multiple OPAM files:

```mermaid
graph LR
    subgraph "OPAM Files"
        Main["semgrep.opam"]
        Required["dev/required.opam"]
        Optional["dev/optional.opam"]
    end
    
    subgraph "Dependency Types"
        Core["Core Dependencies"]
        Build["Build Dependencies"]
        DevReq["Required Dev Tools"]
        DevOpt["Optional Dev Tools"]
    end
    
    Main --> Core
    Main --> Build
    Required --> DevReq
    Optional --> DevOpt
    
    subgraph "Installation Targets"
        Setup["make setup"]
        DevSetup["make dev-setup"]
    end
    
    Core --> Setup
    Build --> Setup
    DevReq --> Setup
    DevOpt --> DevSetup
```

Sources: [Makefile:234-240](), [Makefile:389-391]()

### Key OCaml Dependencies

The `semgrep.opam` file (generated from `dune-project`) defines all dependencies:

| Category | Key Packages | Purpose |
|----------|-------------|---------|
| **Build Tools** | dune (≥3.20), menhir (=20230608) | Build system and parser generator |
| **Core Libraries** | fpath, bos, fileutils | File system operations |
| **Parsing** | tree-sitter, semgrep-interfaces | Language parsing via tree-sitter |
| **Text Processing** | re, pcre, pcre2 | Regular expressions |
| **JSON/YAML** | yojson (≥2.2.2), yaml (≥3.2.0), atdgen (≥3.0.0) | Data serialization |
| **CLI** | cmdliner (≥1.3.0), ANSITerminal | Command-line interface |
| **PPX** | ppxlib (=0.35.0), ppx_deriving, visitors | Syntax extensions |
| **Concurrency** | lwt (≥5.9.2), eio (=1.2) | Async I/O |
| **Web** | cohttp (≥6.1.1), uri, tls-lwt | HTTP client with TLS |
| **Testing** | testo, alcotest | Unit testing |
| **Profiling** | pyro-caml-instruments, opentelemetry | Performance monitoring |

Sources: [dune-project:58-191](), [semgrep.opam:17-92]()

### Pinned Dependencies

Several dependencies are pinned to custom forks via `pin-depends` in `semgrep.opam.template`:

```ocaml
pin-depends: [
  ["ocaml-variants.5.3.0" "git+https://github.com/semgrep/ocaml.git#8521d35f..."]
  ["pcre2.dev" "git+https://github.com/semgrep/pcre2-ocaml.git#4e0a4448..."]
  ["tree-sitter.dev" "git+https://github.com/semgrep/ocaml-tree-sitter-core.git#abb14bfa..."]
  ["testo.dev" "git+https://github.com/semgrep/testo.git#df18ea54..."]
  ["obackward.dev" "git+https://github.com/semgrep/obackward.git#060ebb52..."]
  ["semgrep-interfaces.dev" "git+https://github.com/semgrep/semgrep-interfaces.git#533177d7..."]
  ["pyro-caml-instruments.dev" "git+https://github.com/semgrep/pyro-caml.git#af9d3a1a..."]
  ["opentelemetry.dev" "git+https://github.com/semgrep/ocaml-opentelemetry.git#3fbac328..."]
]
```

These pins ensure Semgrep uses specific versions with custom patches or features.

Sources: [semgrep.opam.template:4-32](), [semgrep.opam:110-141]()

### Python Dependencies

Python dependencies are managed through:
- `cli/pyproject.toml` - Package metadata and build configuration
- `cli/uv.lock` - Locked dependencies with exact versions
- `cli/setup.py` - Build-time configuration for wheel generation

Key Python dependencies include:
- `attrs`, `click`, `requests` - Core utilities
- `pydantic` - Data validation
- `rich` - Terminal formatting
- `opentelemetry-*` - Observability instrumentation
- `mcp` - Model Context Protocol support

Sources: [cli/pyproject.toml:1-100](), [cli/setup.py:1-74]()

## Build System

### Makefile Targets

The top-level `Makefile` coordinates builds across OCaml and Python:

| Target | Purpose | Details |
|--------|---------|---------|
| `make default` | Build semgrep-core | Equivalent to `make core` |
| `make all` | Build core and setup Python | Builds OCaml, copies binaries, runs `pipenv install` |
| `make core` | Build OCaml binaries | Builds `semgrep-core` and `osemgrep` via dune |
| `make copy-core-for-cli` | Copy binaries to Python package | Copies to `cli/src/semgrep/bin/` |
| `make test` | Run core tests | Executes OCaml test suite |
| `make test-all` | Run all tests | OCaml + Python + osemgrep tests |
| `make clean` | Remove build artifacts | Cleans `_build/` and other generated files |
| `make install` | Install to system | Installs semgrep globally via pip |
| `make uninstall` | Uninstall from system | Removes global semgrep installation |

Sources: [Makefile:82-148]()

### Dune Build System

OCaml code is built using Dune (version ≥3.20). Key dune features:

**Workspace Layout**:
- `dune-project` - Project configuration and OPAM file generation
- `dune` files - Per-directory build rules
- `_build/` - Build output directory
- `_build/default/install/` - Installation staging

**Environment Variables**:
The Makefile sources `libs/ocaml-tree-sitter-core/tree-sitter-config.mk` to set environment variables needed by Dune to locate tree-sitter C headers and libraries.

Sources: [Makefile:70-78](), [dune-project:1-13]()

### Python Build with uv

Python packaging uses `uv` for dependency management and `setuptools` for wheel building:

```bash
# Install dependencies
cd cli && uv sync

# Build wheel
python -m build

# Or use the script
./scripts/build-wheels.sh
```

The `cli/setup.py` customizes wheel generation with a `BdistWheel` class that:
- Sets platform tags (musllinux, manylinux2014)
- Declares support for Python 3.10-3.14
- Marks as non-pure (contains native binaries)

Sources: [cli/setup.py:34-66](), [Dockerfile:391]()

## Development Workflow Diagram

```mermaid
graph TD
    Clone["git clone + submodule update"] --> Setup["make setup"]
    Setup --> SetupDone["Environment Ready"]
    
    SetupDone --> DevLoop["Development Loop"]
    
    subgraph "Development Loop"
        Edit["Edit Code"]
        Edit --> BuildChoice{"What changed?"}
        
        BuildChoice -->|"OCaml code"| BuildCore["make core"]
        BuildChoice -->|"Python code"| NoBuild["No build needed"]
        
        BuildCore --> CopyBin["make copy-core-for-cli"]
        CopyBin --> TestCode["Run Tests"]
        NoBuild --> TestCode
        
        TestCode --> Verify["Verify Changes"]
        Verify -->|"Issues found"| Edit
        Verify -->|"All good"| PreCommit["git commit<br/>(runs pre-commit)"]
    end
    
    PreCommit --> PR["Push & Create PR"]
    PR --> CI["CI Runs:<br/>- tests.yml<br/>- lint.yml"]
```

Sources: [Makefile:82-99](), [.pre-commit-config.yaml:1-20]()

## Platform-Specific Notes

### Linux (Alpine)

Alpine Linux is the primary Docker environment. Special considerations:

**Static Dependencies**:
Alpine uses musl libc, which allows for fully static linking. The `semgrep.opam` includes Alpine-specific depexts:

```ocaml
depexts: [
    ["pcre-static"] {os-distribution = "alpine"}
    ["pcre2-static"] {os-distribution = "alpine"}
    ["gmp-static"] {os-distribution = "alpine"}
]
```

**Required Packages**:
```bash
apk add git git-lfs bash curl build-base make bubblewrap rsync opam
```

Sources: [Dockerfile:103-110](), [semgrep.opam:145-149]()

### macOS

**Homebrew Integration**:
For macOS, the `HOMEBREW_PREFIX` may need to be set in `LIBRARY_PATH` for OPAM to find libraries:

```bash
export LIBRARY_PATH="$(brew --prefix)/lib:$LIBRARY_PATH"
```

**Architecture-Specific Lockfiles**:
- Intel Macs: `semgrep.opam.mac-x86.locked`
- Apple Silicon: `semgrep.opam.mac-arm64.locked`

Sources: [Makefile:384](), [Makefile:289]()

### Windows (WSL2)

Windows development requires WSL2 (Windows Subsystem for Linux). The build process is similar to Linux but:

- Use WSL2 with Ubuntu or another supported distribution
- OCaml compiler support for native Windows is limited
- The `EXE` variable in Makefile adds `.exe` suffix for Windows binaries

Sources: [Makefile:97]()

## Troubleshooting

### OPAM Conflicts

If OPAM reports dependency conflicts:

```bash
# Regenerate .opam files from dune-project
dune build *.opam

# Check for conflicts
opam install --deps-only --dry-run ./semgrep.opam
```

The `make check-opam-conflicts` target automates this check.

Sources: [Makefile:203-211]()

### Lockfile Mismatch

If the wrong lockfile is selected:

```bash
# Force lockfile selection with strict checking
./scripts/pick-lockfile.sh --strict semgrep.opam

# Verify compiler SHA matches expectations
./scripts/validate-compiler-sha.sh
```

Sources: [Makefile:316](), [Dockerfile:155]()

### Tree-sitter Issues

If tree-sitter fails to build:

```bash
cd libs/ocaml-tree-sitter-core
./configure
./scripts/install-tree-sitter-lib
```

Sources: [Makefile:248-250]()

## VS Code Integration

The repository includes configuration files for Visual Studio Code that significantly improve the development experience.

### Visual Studio Code Tasks

Tasks defined in `.vscode/tasks.json` allow running common operations directly from VS Code:

| Task | Command | Description |
|------|---------|-------------|
| Build | `make` | Build the entire project |
| Build Core | `make core` | Build just the OCaml core |
| Build Core Bytecode | `make core-bc` | Build bytecode version (for debugging) |
| Build Test Bytecode | `make test-bc` | Build test bytecode |
| Test | `make test` | Run all tests |

Sources: [.vscode/tasks.json:4-46]()

### Debugging Configurations

Debug configurations in `.vscode/launch.json` support:

| Configuration | Program | Purpose |
|---------------|---------|---------|
| Semgrep Core: Help | `bin/semgrep-core.bc` | Debug the core engine |
| OSemgrep: Help | `bin/osemgrep.bc` | Debug the OCaml CLI |
| OSemgrep: LSP | `bin/osemgrep.bc lsp` | Debug the Language Server Protocol implementation |
| Test: LS | Test runner for Language Server | Debug Language Server tests |

Sources: [.vscode/launch.json:3-36]()

## Development Workflow

```mermaid
flowchart TD
    Clone["Clone Repository"] --> InstallDeps["Install Dependencies"]
    InstallDeps --> BuildSystem["Build System (make)"]
    BuildSystem --> MakeChanges["Make Code Changes"]
    
    MakeChanges --> Rebuild["Rebuild Components<br>(make, make core, etc.)"]
    Rebuild --> RunTests["Run Tests<br>(make test)"]
    RunTests --> VerifyChanges["Verify Changes"]
    
    VerifyChanges --> |"Changes work"| Commit["Commit and Push"]
    VerifyChanges --> |"Changes need fixes"| MakeChanges
    
    Commit --> PR["Create Pull Request"]
    
    subgraph "Development Loop"
        MakeChanges
        Rebuild
        RunTests
        VerifyChanges
    end
```

Sources: [.vscode/tasks.json:39-45]()

## Component-to-File Mapping

```mermaid
graph TD
    subgraph "Code Organization"
        CoreEngine["Core Scanning Engine"]
        CLI["Command Line Interface"]
        BuildSystem["Build System"]
        TestFramework["Testing Framework"]
        IDESupport["IDE Support"]
    end
    
    CoreEngine --> CoreImpl["semgrep-core/"]
    CoreEngine --> SemgrepCore["bin/semgrep-core.bc"]
    
    CLI --> PyCLI["cli/"]
    CLI --> OCamlCLI["bin/osemgrep.bc"]
    
    BuildSystem --> Makefile["Makefile"]
    BuildSystem --> DuneFiles["dune files"]
    BuildSystem --> SetupPy["setup.py"]
    
    TestFramework --> CoreTests["src/tests/"]
    TestFramework --> PyTests["tests/"]
    TestFramework --> RuleTests["tests/rule_tests/"]
    
    IDESupport --> VSCodeFiles[".vscode/"]
    VSCodeFiles --> TasksJson[".vscode/tasks.json"]
    VSCodeFiles --> LaunchJson[".vscode/launch.json"]
```

Sources: [.vscode/tasks.json](), [.vscode/launch.json]()

## Debugging Techniques

### OCaml Debugging

For debugging OCaml components:

1. Build with debugging information:
   ```bash
   make core-bc
   ```

2. Use VS Code's OCaml debugger:
   - Select the appropriate launch configuration from `.vscode/launch.json`
   - Set breakpoints in your OCaml code
   - Press F5 to start debugging

3. Alternatively, use OCaml's built-in debugger:
   ```bash
   ocamldebug _build/default/src/main.bc
   ```

### Python Debugging

For Python components:

1. Use VS Code's Python debugger:
   - Set breakpoints in Python code
   - Use the Debug Explorer to run Python scripts

2. Use Python's built-in debugger (`pdb`):
   ```python
   import pdb; pdb.set_trace()
   ```

## Common Development Tasks

### Task 1: Adding a New Core Feature

1. Locate the relevant OCaml files in the `semgrep-core` directory
2. Make your changes to the OCaml code
3. Build the core: `make core`
4. Run tests to verify your changes: `make test-core`
5. If the feature needs CLI exposure, update the Python CLI code

### Task 2: Extending the CLI

1. Locate the relevant Python files in the `cli` directory
2. Add or modify the CLI functionality
3. Test your changes: `make test-python`
4. Verify the end-to-end functionality

### Task 3: Testing Changes

1. Add tests for your changes:
   - OCaml unit tests for core changes
   - Python tests for CLI changes 
   - Integration tests for end-to-end functionality
2. Run the relevant test suite using `make test` or more specific test commands

## Best Practices

1. **Incremental Development**: Build and test changes incrementally rather than making large changes all at once.

2. **Follow Existing Patterns**: Maintain consistency with the existing codebase style and patterns.

3. **Comprehensive Testing**: Add tests for all new functionality.

4. **Documentation**: Update or add documentation for user-facing changes.

5. **Performance Consideration**: Be mindful of performance impacts, especially for core scanning engine changes.

Sources: [.vscode/tasks.json](), [.vscode/launch.json]()

---

# Page: Code Quality Tools

# Code Quality Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actionlint.yaml](.github/actionlint.yaml)
- [.github/workflows/.codemapignore](.github/workflows/.codemapignore)
- [.github/workflows/Makefile](.github/workflows/Makefile)
- [.github/workflows/build-test-core-x86.jsonnet](.github/workflows/build-test-core-x86.jsonnet)
- [.github/workflows/build-test-core-x86.yml](.github/workflows/build-test-core-x86.yml)
- [.github/workflows/build-test-docker.jsonnet](.github/workflows/build-test-docker.jsonnet)
- [.github/workflows/build-test-docker.yml](.github/workflows/build-test-docker.yml)
- [.github/workflows/build-test-osx-arm64.jsonnet](.github/workflows/build-test-osx-arm64.jsonnet)
- [.github/workflows/build-test-osx-arm64.yml](.github/workflows/build-test-osx-arm64.yml)
- [.github/workflows/build-test-osx-x86.jsonnet](.github/workflows/build-test-osx-x86.jsonnet)
- [.github/workflows/build-test-osx-x86.yml](.github/workflows/build-test-osx-x86.yml)
- [.github/workflows/libs/actions.libsonnet](.github/workflows/libs/actions.libsonnet)
- [.github/workflows/libs/docker.libsonnet](.github/workflows/libs/docker.libsonnet)
- [.github/workflows/libs/gha.libsonnet](.github/workflows/libs/gha.libsonnet)
- [.github/workflows/libs/semgrep.libsonnet](.github/workflows/libs/semgrep.libsonnet)
- [.github/workflows/libs/util.libsonnet](.github/workflows/libs/util.libsonnet)
- [.github/workflows/libs/windows.libsonnet](.github/workflows/libs/windows.libsonnet)
- [.github/workflows/lint.jsonnet](.github/workflows/lint.jsonnet)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/semgrep.jsonnet](.github/workflows/semgrep.jsonnet)
- [.github/workflows/semgrep.yml](.github/workflows/semgrep.yml)
- [.github/workflows/sync-with-PRO.jsonnet](.github/workflows/sync-with-PRO.jsonnet)
- [.github/workflows/sync-with-PRO.yml](.github/workflows/sync-with-PRO.yml)
- [.github/workflows/tests.jsonnet](.github/workflows/tests.jsonnet)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/trigger-semgrep-comparison-argo.jsonnet](.github/workflows/trigger-semgrep-comparison-argo.jsonnet)
- [.github/workflows/trigger-semgrep-comparison-argo.yml](.github/workflows/trigger-semgrep-comparison-argo.yml)
- [languages/bash/generic/Bash_to_generic.mli](languages/bash/generic/Bash_to_generic.mli)
- [languages/bash/tree-sitter/Parse_bash_tree_sitter.mli](languages/bash/tree-sitter/Parse_bash_tree_sitter.mli)
- [languages/dockerfile/ast/AST_dockerfile.ml](languages/dockerfile/ast/AST_dockerfile.ml)
- [languages/dockerfile/ast/AST_dockerfile_loc.ml](languages/dockerfile/ast/AST_dockerfile_loc.ml)
- [languages/dockerfile/ast/AST_dockerfile_loc.mli](languages/dockerfile/ast/AST_dockerfile_loc.mli)
- [languages/dockerfile/generic/Dockerfile_to_generic.ml](languages/dockerfile/generic/Dockerfile_to_generic.ml)
- [languages/dockerfile/generic/Dockerfile_to_generic.mli](languages/dockerfile/generic/Dockerfile_to_generic.mli)
- [languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.ml](languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.ml)
- [languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.mli](languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.mli)
- [languages/php/menhir/lexer_php.mll](languages/php/menhir/lexer_php.mll)
- [libs/lib_parsing/Parsing_helpers.ml](libs/lib_parsing/Parsing_helpers.ml)
- [libs/lib_parsing/Pos.ml](libs/lib_parsing/Pos.ml)
- [libs/lib_parsing/Pos.mli](libs/lib_parsing/Pos.mli)
- [libs/lib_parsing/Tok.ml](libs/lib_parsing/Tok.ml)
- [libs/lib_parsing/Tok.mli](libs/lib_parsing/Tok.mli)
- [libs/lib_parsing/Unit_tok.ml](libs/lib_parsing/Unit_tok.ml)
- [src/core/Core_error.ml](src/core/Core_error.ml)
- [src/core/Core_error.mli](src/core/Core_error.mli)
- [src/engine/tests/Test_compare_matches.ml](src/engine/tests/Test_compare_matches.ml)
- [src/engine/tests/Test_engine.ml](src/engine/tests/Test_engine.ml)
- [src/engine/tests/Unit_engine.ml](src/engine/tests/Unit_engine.ml)
- [src/metachecking/Check_rule.mli](src/metachecking/Check_rule.mli)
- [src/metachecking/Test_metachecking.ml](src/metachecking/Test_metachecking.ml)
- [src/metachecking/Unit_metachecking.ml](src/metachecking/Unit_metachecking.ml)
- [src/osemgrep/core/Error.ml](src/osemgrep/core/Error.ml)
- [src/osemgrep/core/Error.mli](src/osemgrep/core/Error.mli)
- [src/osemgrep/core/Migration.ml](src/osemgrep/core/Migration.ml)
- [src/osemgrep/core/Migration.mli](src/osemgrep/core/Migration.mli)
- [src/reporting/Nosemgrep.ml](src/reporting/Nosemgrep.ml)
- [tests/patterns/dockerfile/cmd-ellipsis.dockerfile](tests/patterns/dockerfile/cmd-ellipsis.dockerfile)
- [tests/patterns/dockerfile/cmd-ellipsis.sgrep](tests/patterns/dockerfile/cmd-ellipsis.sgrep)
- [tests/patterns/dockerfile/cmd-named-ellipsis.dockerfile](tests/patterns/dockerfile/cmd-named-ellipsis.dockerfile)
- [tests/patterns/dockerfile/cmd-named-ellipsis.sgrep](tests/patterns/dockerfile/cmd-named-ellipsis.sgrep)
- [tests/patterns/dockerfile/entrypoint-ellipsis.dockerfile](tests/patterns/dockerfile/entrypoint-ellipsis.dockerfile)
- [tests/patterns/dockerfile/healthcheck-ellipsis.dockerfile](tests/patterns/dockerfile/healthcheck-ellipsis.dockerfile)
- [tests/patterns/dockerfile/healthcheck-ellipsis.sgrep](tests/patterns/dockerfile/healthcheck-ellipsis.sgrep)
- [tests/patterns/dockerfile/healthcheck-options-cmd-ellipsis.dockerfile](tests/patterns/dockerfile/healthcheck-options-cmd-ellipsis.dockerfile)
- [tests/patterns/dockerfile/healthcheck-options-cmd-ellipsis.sgrep](tests/patterns/dockerfile/healthcheck-options-cmd-ellipsis.sgrep)
- [tests/patterns/dockerfile/strings.dockerfile](tests/patterns/dockerfile/strings.dockerfile)
- [tests/patterns/dockerfile/strings.sgrep](tests/patterns/dockerfile/strings.sgrep)

</details>



## Overview

This page documents the code quality enforcement infrastructure in the Semgrep repository. The quality tooling includes Python type checking with mypy, automated pre-commit hooks, GitHub Actions workflow validation with actionlint, and Jsonnet-to-YAML consistency validation. These tools run both locally during development and in CI via the [`lint.yml`](.github/workflows/lint.yml:1-65)() workflow.

For information about testing infrastructure, see [Testing Framework](#7.1). For the broader CI/CD system, see [GitHub Actions Workflows](#7.2).

## Code Quality Architecture

The following diagram shows how the different quality tools interact:

```mermaid
graph TB
    Developer["Developer<br/>Local machine"]
    GitCommit["git commit"]
    PreCommit["pre-commit<br/>.pre-commit-config.yaml"]
    
    subgraph "Pre-commit Hooks"
        Semgrep["semgrep<br/>Dogfooding"]
        MyPy["mypy<br/>Type checking"]
        OCamlFormat["ocamlformat<br/>Code formatting"]
        Black["black<br/>Python formatting"]
        OtherHooks["Other hooks<br/>trailing-whitespace, etc."]
    end
    
    subgraph "CI Workflow: lint.yml"
        PreCommitJob["pre-commit job<br/>Runs all hooks"]
        ActionlintJob["github-actions job<br/>Validates workflows"]
        JsonnetJob["jsonnet-gha job<br/>Validates Jsonnet → YAML"]
    end
    
    subgraph "Tools"
        ActionlintBin["actionlint<br/>github.com/rhysd/actionlint"]
        JsonnetBin["jsonnet<br/>System package"]
        MakeBin["make<br/>.github/workflows/Makefile"]
    end
    
    Developer -->|commits code| GitCommit
    GitCommit -->|triggers| PreCommit
    PreCommit -->|runs| Semgrep
    PreCommit -->|runs| MyPy
    PreCommit -->|runs| OCamlFormat
    PreCommit -->|runs| Black
    PreCommit -->|runs| OtherHooks
    
    Developer -->|opens PR| PreCommitJob
    Developer -->|opens PR| ActionlintJob
    Developer -->|opens PR| JsonnetJob
    
    PreCommitJob -->|installs & runs| PreCommit
    ActionlintJob -->|uses| ActionlintBin
    JsonnetJob -->|uses| JsonnetBin
    JsonnetJob -->|uses| MakeBin
```

**Sources:**
- [.github/workflows/lint.jsonnet:1-108]()
- [.github/workflows/lint.yml:1-65]()

## Pre-commit Hooks

Pre-commit hooks are automated checks that run before each git commit. The configuration is stored in `.pre-commit-config.yaml` at the repository root.

### Hook Execution Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as git commit
    participant PC as pre-commit
    participant Hooks as Individual Hooks
    participant Files as Staged Files
    
    Dev->>Git: git commit
    Git->>PC: Trigger pre-commit
    PC->>Files: Identify staged files
    PC->>Hooks: Run hooks on files
    
    alt All hooks pass
        Hooks-->>PC: Success
        PC-->>Git: Continue commit
        Git-->>Dev: Commit created
    else Any hook fails
        Hooks-->>PC: Failure
        PC-->>Git: Block commit
        Git-->>Dev: Commit blocked
        Note over Dev: Fix issues and retry
    end
```

**Sources:**
- [.github/workflows/lint.jsonnet:14-38]()

### CI Pre-commit Job

The `pre-commit` job in [`lint.yml`](.github/workflows/lint.yml:26-50)() runs all pre-commit hooks in CI:

| Step | Purpose | Implementation |
|------|---------|----------------|
| Checkout with submodules | Get full repository | `actions/checkout` with `submodules: true` |
| Setup Python | Install Python 3.11 | `actions/setup-python@...` |
| Setup OCaml | Install OCaml 5.3.0 | `semgrep/setup-ocaml@...` |
| Install ocamlformat | Format OCaml code | `opam install -y ocamlformat.0.27.0` |
| Run pre-commit | Execute all hooks | `pre-commit/action@...` |

The job skips the `check-opam-conflicts` hook in CI via the `SKIP` environment variable because vendored dependencies like tree-sitter are not available in CI but are expected in local development:

[.github/workflows/lint.jsonnet:23-37]()

```jsonnet
{
  uses: uses.pre_commit.action,
  env: {
    SKIP: 'check-opam-conflicts',
  },
}
```

### Common Pre-commit Hooks

The pre-commit configuration typically includes:

- **Semgrep**: Runs Semgrep rules on the codebase itself (dogfooding)
- **mypy**: Python type checking (see below)
- **black**: Python code formatting
- **ocamlformat**: OCaml code formatting
- **trailing-whitespace**: Removes trailing whitespace
- **end-of-file-fixer**: Ensures files end with newline
- **check-yaml**: Validates YAML syntax
- **check-added-large-files**: Prevents committing large files

**Sources:**
- [.github/workflows/lint.jsonnet:14-38]()
- [.github/workflows/lint.yml:26-50]()

## Python Type Checking with mypy

While the `mypy.ini` configuration file is not shown in the provided sources, mypy is referenced throughout the codebase as a critical type checking tool. The mypy configuration typically specifies:

- Strict mode settings for type checking
- Per-module overrides for legacy code
- Plugin configurations (e.g., for attrs, pydantic)
- Exclude patterns for generated or vendored code

Type checking enforcement happens through:
1. **Pre-commit hooks**: Runs on changed Python files before commit
2. **CI validation**: The `pre-commit` job in `lint.yml` runs mypy on all files

**Sources:**
- [.github/workflows/lint.jsonnet:15-16]() (references mypy via pre-commit)

## GitHub Actions Workflow Validation

### actionlint Tool

The `actionlint` tool validates GitHub Actions workflow YAML files for syntax errors, deprecated features, and common mistakes.

#### Installation and Execution

The `github-actions` job installs actionlint from source:

[.github/workflows/lint.jsonnet:49-67]()

```jsonnet
local action_lint_job(checkout_steps, dir='.github/workflows') = {
  'runs-on': 'ubuntu-latest',
  steps: checkout_steps + [
    {
      uses: uses.actions.setup_go,
      with: {
        'go-version': '1.24',
      },
    },
    {
      run: 'go install github.com/rhysd/actionlint/cmd/actionlint@v1.7.8',
    },
    {
      run: |||
        cd %(dir)s
        actionlint -shellcheck=''
      ||| % { dir: dir },
    },
  ],
};
```

The `-shellcheck=''` flag disables shellcheck integration to avoid dependency on that tool.

#### Configuration

The actionlint configuration in [.github/actionlint.yaml:1-10]() specifies custom self-hosted runner labels:

```yaml
self-hosted-runner:
  labels:
    - depot-ubuntu-24.04
    - depot-ubuntu-24.04-8
    - macos-15-intel
```

This tells actionlint which runner labels are valid for `runs-on` fields in workflow files.

**Sources:**
- [.github/workflows/lint.jsonnet:49-67]()
- [.github/workflows/lint.yml:2-13]()
- [.github/actionlint.yaml:1-10]()

## Jsonnet Workflow Generation Validation

Semgrep uses Jsonnet to generate GitHub Actions workflow YAML files. The `jsonnet-gha` job ensures that the committed YAML files match their Jsonnet source.

### Jsonnet Build System

The workflow generation system is defined in [.github/workflows/Makefile:1-42]():

```makefile
LIBS = \
	$(wildcard libs/*.libsonnet) \
	$(wildcard *.libsonnet) \
	libs/useslockfile.json

OBJS = \
  semgrep.yml lint.yml \
  build-test-core-x86.yml \
  ...

all: $(OBJS)

%.yml: %.jsonnet $(LIBS)
	echo "# AUTOGENERATED FROM $< DO NOT MODIFY" > $@
	../../scripts/jsonnet_to_yaml.sh $< >> $@ || { rm -f $@; exit 1; }
```

Each `.yml` workflow file is generated from a corresponding `.jsonnet` file. The generated files include a header comment indicating they are auto-generated.

### Validation Flow

```mermaid
graph LR
    JsonnetSrc["Jsonnet Source<br/>.github/workflows/*.jsonnet"]
    Make["make<br/>Regenerate YAML"]
    GeneratedYAML["Generated YAML<br/>.github/workflows/*.yml"]
    GitDiff["git diff --exit-code<br/>Check for changes"]
    
    JsonnetSrc -->|input to| Make
    Make -->|generates| GeneratedYAML
    GeneratedYAML -->|compared with| GitDiff
    
    GitDiff -->|no diff| Pass["✓ Validation passes"]
    GitDiff -->|diff found| Fail["✗ Validation fails<br/>Developer forgot to run make"]
```

**Sources:**
- [.github/workflows/Makefile:1-42]()

### CI Validation Job

The `jsonnet-gha` job verifies consistency:

[.github/workflows/lint.jsonnet:70-87]()

```jsonnet
local jsonnet_gha_job(checkout_steps, dir='.github/workflows') = {
  'runs-on': 'ubuntu-latest',
  steps: checkout_steps
         + [
           {
             name: 'Check GitHub workflow files are up to date',
             run: |||
               sudo apt-get update
               sudo apt-get install jsonnet
               cd %(dir)s
               make clean
               make
               git diff --exit-code
             ||| % { dir: dir },
           },
         ],
};
```

The process:
1. Install `jsonnet` system package
2. Run `make clean` to remove existing YAML files
3. Run `make` to regenerate YAML from Jsonnet
4. Run `git diff --exit-code` to verify no changes (exits non-zero if diff found)

If the check fails, it means a developer modified a `.jsonnet` file but forgot to regenerate the corresponding `.yml` file.

**Sources:**
- [.github/workflows/lint.jsonnet:70-87]()
- [.github/workflows/lint.yml:14-25]()
- [.github/workflows/Makefile:28-30]()

## The lint.yml Workflow

The main linting workflow orchestrates all quality checks. It is generated from [`lint.jsonnet`](.github/workflows/lint.jsonnet:1-108)() and runs on:

- **Pull requests**: On `opened`, `reopened`, or `synchronize` events (excluding Graphite base branches)
- **Push to develop**: On every push to the `develop` branch
- **Push to release branches**: On pushes to `release-*` branches
- **Manual trigger**: Via `workflow_dispatch`

[.github/workflows/lint.jsonnet:94-108]()

### Job Dependencies

```mermaid
graph TB
    PR["Pull Request<br/>or Push to develop"]
    
    subgraph "lint.yml Workflow"
        PreCommit["pre-commit<br/>Runs all pre-commit hooks"]
        ActionLint["github-actions<br/>Validates workflow syntax"]
        JsonnetGHA["jsonnet-gha<br/>Validates Jsonnet → YAML"]
    end
    
    PR -->|triggers all jobs in parallel| PreCommit
    PR -->|triggers all jobs in parallel| ActionLint
    PR -->|triggers all jobs in parallel| JsonnetGHA
    
    PreCommit -.->|all must pass| Success["✓ Lint checks pass"]
    ActionLint -.->|all must pass| Success
    JsonnetGHA -.->|all must pass| Success
```

All three jobs run in parallel with no dependencies between them. The workflow fails if any job fails.

**Sources:**
- [.github/workflows/lint.jsonnet:94-108]()
- [.github/workflows/lint.yml:36-65]()

## Best Practices for Developers

### Local Development Workflow

1. **Install pre-commit**: Run `pre-commit install` to set up git hooks
2. **Run hooks manually**: Use `pre-commit run --all-files` to check all files
3. **Regenerate workflows**: After modifying `.jsonnet` files, run `cd .github/workflows && make`
4. **Check before push**: Ensure all hooks pass before pushing to avoid CI failures

### Bypassing Hooks (Emergency Only)

Pre-commit hooks can be bypassed with `git commit --no-verify`, but this should only be used in emergencies as CI will still enforce all checks.

### Adding New Hooks

To add a new pre-commit hook:
1. Add the hook to `.pre-commit-config.yaml`
2. Test locally with `pre-commit run --all-files`
3. Commit both the config and any fixes needed
4. CI will automatically enforce the new hook

**Sources:**
- [.github/workflows/lint.jsonnet:14-38]()

## Error Examples and Resolution

### Common Errors

| Error | Cause | Resolution |
|-------|-------|------------|
| `pre-commit hook failed` | Code doesn't meet quality standards | Run `pre-commit run --all-files` and fix reported issues |
| `git diff --exit-code` fails in jsonnet-gha | YAML files don't match Jsonnet source | Run `cd .github/workflows && make` and commit generated files |
| `actionlint` reports workflow error | Workflow YAML syntax error | Fix the syntax in the `.jsonnet` file, regenerate, and commit |
| `mypy` type checking fails | Type annotations missing or incorrect | Add proper type hints or add `# type: ignore` comments |

### Debugging Pre-commit Issues

When pre-commit hooks fail in CI but pass locally, check:
1. **Submodules**: CI checks out submodules, local might not
2. **All files vs changed files**: CI runs on all files, local runs on staged files only
3. **Environment differences**: OCaml version, Python version, tool versions

[.github/workflows/lint.jsonnet:19-27]() explains the `--all` flag behavior in CI.

**Sources:**
- [.github/workflows/lint.jsonnet:14-38]()
- [.github/workflows/lint.yml:26-50]()

---

# Page: Dogfooding

# Dogfooding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/actionlint.yaml](.github/actionlint.yaml)
- [.github/workflows/.codemapignore](.github/workflows/.codemapignore)
- [.github/workflows/Makefile](.github/workflows/Makefile)
- [.github/workflows/build-test-core-x86.jsonnet](.github/workflows/build-test-core-x86.jsonnet)
- [.github/workflows/build-test-core-x86.yml](.github/workflows/build-test-core-x86.yml)
- [.github/workflows/build-test-docker.jsonnet](.github/workflows/build-test-docker.jsonnet)
- [.github/workflows/build-test-docker.yml](.github/workflows/build-test-docker.yml)
- [.github/workflows/build-test-osx-arm64.jsonnet](.github/workflows/build-test-osx-arm64.jsonnet)
- [.github/workflows/build-test-osx-arm64.yml](.github/workflows/build-test-osx-arm64.yml)
- [.github/workflows/build-test-osx-x86.jsonnet](.github/workflows/build-test-osx-x86.jsonnet)
- [.github/workflows/build-test-osx-x86.yml](.github/workflows/build-test-osx-x86.yml)
- [.github/workflows/libs/actions.libsonnet](.github/workflows/libs/actions.libsonnet)
- [.github/workflows/libs/docker.libsonnet](.github/workflows/libs/docker.libsonnet)
- [.github/workflows/libs/gha.libsonnet](.github/workflows/libs/gha.libsonnet)
- [.github/workflows/libs/semgrep.libsonnet](.github/workflows/libs/semgrep.libsonnet)
- [.github/workflows/libs/util.libsonnet](.github/workflows/libs/util.libsonnet)
- [.github/workflows/libs/windows.libsonnet](.github/workflows/libs/windows.libsonnet)
- [.github/workflows/lint.jsonnet](.github/workflows/lint.jsonnet)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/semgrep.jsonnet](.github/workflows/semgrep.jsonnet)
- [.github/workflows/semgrep.yml](.github/workflows/semgrep.yml)
- [.github/workflows/sync-with-PRO.jsonnet](.github/workflows/sync-with-PRO.jsonnet)
- [.github/workflows/sync-with-PRO.yml](.github/workflows/sync-with-PRO.yml)
- [.github/workflows/tests.jsonnet](.github/workflows/tests.jsonnet)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/trigger-semgrep-comparison-argo.jsonnet](.github/workflows/trigger-semgrep-comparison-argo.jsonnet)
- [.github/workflows/trigger-semgrep-comparison-argo.yml](.github/workflows/trigger-semgrep-comparison-argo.yml)
- [dev/optional.opam](dev/optional.opam)

</details>



This document explains how Semgrep runs on its own codebase to validate functionality and catch bugs before release. This practice, known as "dogfooding" (eating your own dog food), ensures that Semgrep developers experience the tool as users do and catch regressions early.

For information about general testing infrastructure, see [Testing Framework](#7.1). For pre-commit hook configuration details, see [Code Quality Tools](#8.2).

## Purpose and Scope

Dogfooding in the Semgrep project serves multiple purposes:
- **Continuous validation**: Detect regressions by scanning the codebase with every change
- **Feature testing**: Test new features and experimental functionality in a real-world context
- **CI/CD integration testing**: Validate `semgrep ci` behavior in actual CI environments
- **Rule quality assurance**: Test community rules against the codebase
- **Platform integration**: Verify Semgrep App platform integration works correctly

The dogfooding infrastructure runs in three primary contexts: CircleCI, GitHub Actions, and local pre-commit hooks.

## Dogfooding Architecture

```mermaid
graph TB
    subgraph "Code Changes"
        LocalCommit["Local Commit"]
        PRCreation["Pull Request Created"]
        MergeToDevelop["Merge to develop"]
    end
    
    subgraph "Pre-commit Hooks"
        PreCommitConfig[".pre-commit-config.yaml"]
        SemgrepHook["semgrep hook"]
        LocalScan["Local Semgrep Scan"]
    end
    
    subgraph "GitHub Actions Workflows"
        SemgrepYml["semgrep.yml workflow"]
        LintYml["lint.yml workflow"]
        
        subgraph "semgrep.yml Jobs"
            SemgrepCI["semgrep-ci job"]
            SemgrepCIDebug["semgrep-ci-debug job"]
            SemgrepCIOSS["semgrep-ci-oss job"]
        end
        
        subgraph "lint.yml Jobs"
            PreCommitJob["pre-commit job"]
        end
    end
    
    subgraph "CircleCI Pipeline"
        CircleCIConfig[".circleci/config.yml"]
        SemgrepJob["semgrep job"]
        SemgrepJsonnet["semgrep.jsonnet config"]
    end
    
    subgraph "Docker Images"
        CanaryImage["semgrep/semgrep:canary"]
        DevelopImage["returntocorp/semgrep:develop"]
    end
    
    subgraph "Configuration Sources"
        JsonnetConfig["semgrep.jsonnet"]
        AppConfig["Semgrep App Rules"]
        PreCommitRules["Pre-commit rule configs"]
    end
    
    LocalCommit --> PreCommitConfig
    PreCommitConfig --> SemgrepHook
    SemgrepHook --> LocalScan
    
    PRCreation --> SemgrepYml
    PRCreation --> LintYml
    
    SemgrepYml --> SemgrepCI
    SemgrepYml --> SemgrepCIDebug
    SemgrepYml --> SemgrepCIOSS
    
    SemgrepCI --> CanaryImage
    SemgrepCIDebug --> CanaryImage
    SemgrepCIOSS --> CanaryImage
    
    SemgrepCI --> AppConfig
    
    LintYml --> PreCommitJob
    PreCommitJob --> PreCommitRules
    
    MergeToDevelop --> CircleCIConfig
    CircleCIConfig --> SemgrepJob
    SemgrepJob --> DevelopImage
    SemgrepJob --> JsonnetConfig
```

**Sources:**
- [.circleci/config.yml:1-180]()
- [.github/workflows/semgrep.yml:1-45]()
- [.github/workflows/lint.yml:1-65]()
- [.github/workflows/semgrep.jsonnet:1-61]()
- [.github/workflows/lint.jsonnet:1-109]()

## CircleCI Dogfooding Job

CircleCI provides an alternate CI platform for dogfooding, ensuring Semgrep works correctly outside of GitHub Actions. The main dogfooding job runs on every pull request.

### Job Configuration

The CircleCI `semgrep` job uses the `develop` docker image and runs Semgrep with experimental features enabled:

```mermaid
graph LR
    Trigger["PR Created/Updated"] --> Job["semgrep job"]
    Job --> Checkout["checkout step"]
    Checkout --> Run["semgrep --experimental<br/>--config semgrep.jsonnet<br/>--error --strict --verbose<br/>--exclude tests"]
    
    Image["returntocorp/semgrep:develop<br/>docker image"] --> Job
    Config["semgrep.jsonnet<br/>configuration file"] --> Run
```

The command executed is:
```bash
semgrep --experimental --config semgrep.jsonnet --error --strict --verbose --exclude tests
```

**Key flags:**
- `--experimental`: Enables experimental features and osemgrep (OCaml implementation)
- `--config semgrep.jsonnet`: Uses Jsonnet configuration format (new syntax)
- `--error`: Treat findings as errors
- `--strict`: Fail on warnings
- `--verbose`: Detailed output for debugging
- `--exclude tests`: Skip test directories

### Branch Filtering

The CircleCI semgrep workflow excludes certain branches to avoid conflicts with the `semgrep-ci` GitHub App:

```
branches:
  ignore:
    - /release-.*/
    - /update-semgrep-rules-.*/
```

These branches are managed by automated tools that may not be compatible with CircleCI's authentication model.

**Sources:**
- [.circleci/config.yml:37-47]()
- [.circleci/config.yml:108-127]()

## GitHub Actions Dogfooding

GitHub Actions provides the primary dogfooding infrastructure with multiple job variants to test different execution modes.

### Workflow Triggers

The `semgrep.yml` workflow runs on multiple triggers:

| Trigger | Purpose | Scan Type |
|---------|---------|-----------|
| `pull_request_target` | PR from any fork | Differential scan |
| `push` to `develop` | Post-merge validation | Full scan |
| `schedule` (daily at 15:50 UTC) | Regular full scans | Full scan |
| `workflow_dispatch` | Manual execution | Configurable |

The workflow uses `pull_request_target` instead of `pull_request` to allow access to secrets (specifically `SEMGREP_APP_TOKEN`) for PRs from forks. This means workflow modifications in PRs don't take effect until merged to develop.

### Job Variants

```mermaid
graph TB
    Workflow["semgrep.yml workflow"]
    
    Workflow --> Job1["semgrep-ci job"]
    Workflow --> Job2["semgrep-ci-oss job"]
    Workflow --> Job3["semgrep-ci-debug job"]
    
    Job1 --> Cmd1["semgrep ci"]
    Job2 --> Cmd2["semgrep ci --oss-only"]
    Job3 --> Cmd3["semgrep ci --debug"]
    
    Image["semgrep/semgrep:canary"] --> Job1
    Image --> Job2
    Image --> Job3
    
    Secrets["SEMGREP_APP_TOKEN<br/>E2E_APP_TOKEN"] --> Job1
    Secrets --> Job2
    Secrets --> Job3
```

**Job Descriptions:**

1. **`semgrep-ci`**: Standard CI mode using Semgrep App platform
   - Command: `semgrep ci`
   - Uses platform rules and configurations
   - Uploads findings to Semgrep App
   - Tests full Pro feature set

2. **`semgrep-ci-oss`**: Community Edition mode
   - Command: `semgrep ci --oss-only`
   - Tests without Pro features
   - Validates open-source functionality
   - No platform communication

3. **`semgrep-ci-debug`**: Debug mode for troubleshooting
   - Command: `semgrep ci --debug`
   - Produces verbose output
   - Helps diagnose CI-specific issues
   - Useful for investigating failures

### Container Configuration

All jobs run in a containerized environment with the `canary` image:

```yaml
container:
  image: semgrep/semgrep:canary
```

The `canary` image is built from the `develop` branch and represents the bleeding edge of Semgrep functionality. This ensures dogfooding tests the latest unreleased changes.

### Dependabot Guard

All jobs include a guard to skip execution for Dependabot PRs:

```yaml
if: (github.actor != 'dependabot[bot]')
```

This prevents failures when Dependabot creates PRs, as it runs with restricted permissions.

**Sources:**
- [.github/workflows/semgrep.jsonnet:1-61]()
- [.github/workflows/semgrep.yml:1-45]()
- [.github/workflows/libs/semgrep.libsonnet:1-441]()

## Pre-commit Hook Integration

Pre-commit hooks provide immediate feedback during local development, running Semgrep before code is committed to the repository.

### Pre-commit Configuration

The `lint.yml` workflow runs pre-commit hooks on every PR, including Semgrep checks. The workflow executes in the `pre-commit` job:

```mermaid
graph TB
    LintWorkflow["lint.yml workflow"]
    
    LintWorkflow --> PreCommitJob["pre-commit job"]
    
    PreCommitJob --> Checkout["checkout with submodules"]
    PreCommitJob --> SetupPython["setup Python 3.11"]
    PreCommitJob --> SetupOCaml["setup OCaml + ocamlformat"]
    PreCommitJob --> RunHooks["pre-commit action"]
    
    PreCommitConfig[".pre-commit-config.yaml"] --> RunHooks
    
    RunHooks --> SemgrepCheck["Semgrep checks"]
    RunHooks --> MypyCheck["mypy type checking"]
    RunHooks --> BlackCheck["black formatting"]
    RunHooks --> OtherChecks["Other quality checks"]
    
    EnvVar["SKIP=check-opam-conflicts"] --> RunHooks
```

### CI vs Local Execution Differences

Pre-commit behaves differently in CI versus local development:

**CI Execution** (lint.yml workflow):
- Runs with `--all-files` flag automatically
- Scans entire repository, not just modified files
- Uses `SKIP=check-opam-conflicts` to exclude checks that fail in CI
- More comprehensive but slower

**Local Execution** (git hooks):
- Runs only on staged files by default
- Faster feedback loop
- All checks enabled by default
- Can use `--all-files` manually for full scans

This difference means pre-commit may pass locally but fail in CI if issues exist in unmodified files.

### Required Dependencies

The pre-commit job installs specific versions of tools to ensure consistency:

```yaml
- run: opam install -y ocamlformat.0.27.0
```

This pins `ocamlformat` to version 0.27.0 to avoid formatting changes between versions.

**Sources:**
- [.github/workflows/lint.jsonnet:1-109]()
- [.github/workflows/lint.yml:26-50]()
- [.github/workflows/libs/semgrep.libsonnet:1-441]()

## Configuration and Rule Sources

Semgrep dogfooding uses multiple configuration sources depending on the execution context.

### Configuration Hierarchy

```mermaid
graph TB
    subgraph "CircleCI"
        CircleCI["semgrep job"] --> JsonnetConfig["semgrep.jsonnet<br/>Local Jsonnet config"]
    end
    
    subgraph "GitHub Actions - semgrep.yml"
        SemgrepCI["semgrep-ci job"] --> AppRules["Semgrep App Platform<br/>Deployment config"]
        SemgrepCIOSS["semgrep-ci-oss job"] --> DefaultRules["Default OSS rules"]
    end
    
    subgraph "GitHub Actions - lint.yml"
        PreCommit["pre-commit job"] --> PreCommitConfig[".pre-commit-config.yaml<br/>Hook configurations"]
    end
    
    AppRules --> CodeRules["Code rules"]
    AppRules --> SupplyChain["Supply Chain rules"]
    AppRules --> Secrets["Secrets rules"]
```

### Semgrep App Platform Integration

The `semgrep-ci` job connects to the Semgrep App platform using the `SEMGREP_APP_TOKEN` secret. This provides:

- **Deployment-specific rules**: Rules configured for the Semgrep repository deployment
- **Findings management**: Results uploaded to the platform
- **Code rules**: SAST rules from the configured policy
- **Supply Chain rules**: Dependency vulnerability scanning
- **Secrets rules**: Secret detection patterns

The platform integration is tested using two separate tokens:
- `SEMGREP_APP_TOKEN`: Primary token for production deployment
- `E2E_APP_TOKEN`: Secondary token for E2E testing scenarios

### Jsonnet Configuration

CircleCI uses `semgrep.jsonnet` for configuration, which supports:
- Advanced rule composition
- Variable interpolation
- Code generation for rule sets
- More maintainable configuration than YAML

The use of Jsonnet in CircleCI specifically tests the new configuration syntax and experimental features.

**Sources:**
- [.circleci/config.yml:37-47]()
- [.github/workflows/semgrep.jsonnet:1-61]()
- [.github/workflows/libs/semgrep.libsonnet:390-397]()

## Continuous Validation with Scheduled Jobs

Beyond PR-triggered dogfooding, scheduled jobs provide continuous validation of the production deployment.

### Daily Full Scans

The `semgrep.yml` workflow includes a cron trigger for daily full scans:

```yaml
schedule:
  - cron: "50 15 * * *"  # Daily at 15:50 UTC
```

This scheduled scan:
- Runs against the `develop` branch
- Performs a full repository scan (not differential)
- Tests the `canary` image in production-like conditions
- Catches issues that may not appear in PR scans

### CircleCI Benchmark Integration

CircleCI also hosts a `benchmarks` workflow that runs daily:

```mermaid
graph LR
    Cron["Daily cron<br/>00:00 UTC"] --> BenchmarkJob["benchmarks job"]
    BenchmarkJob --> Checkout["checkout"]
    BenchmarkJob --> RunBenchmarks["perf/run-benchmarks --upload"]
    
    DevelopImage["returntocorp/semgrep:develop"] --> BenchmarkJob
    Dashboard["dashboard.semgrep.dev/metrics"] --> RunBenchmarks
```

The benchmarks job:
- Runs performance benchmarks using `perf/run-benchmarks`
- Uploads results to the metrics dashboard
- Uses `|| true` to continue even on benchmark failures
- Validates performance characteristics over time

### Autofix Printing Statistics

Another scheduled job tracks autofix functionality:

```bash
opam exec -- ./stats/autofix-printing-stats/run --upload
```

This job:
- Runs on the `develop` branch daily at 00:00 UTC
- Tests autofix parsing capabilities
- Uploads statistics to the dashboard
- Uses the production Semgrep installation from pip

**Sources:**
- [.github/workflows/semgrep.jsonnet:43-53]()
- [.circleci/config.yml:59-68]()
- [.circleci/config.yml:71-99]()
- [.circleci/config.yml:134-165]()

## Build and Test Integration

Dogfooding is integrated into the broader build and test infrastructure to ensure comprehensive validation.

### Test Workflow Integration

The `tests.yml` workflow doesn't directly run dogfooding, but provides artifacts used by other workflows:

```mermaid
graph LR
    TestsWorkflow["tests.yml"] --> BuildCore["build-test-core-x86"]
    BuildCore --> Artifact["semgrep-core-x86-artifact"]
    
    Artifact --> CLITests["test-cli job"]
    Artifact --> QATests["test-qa job"]
    Artifact --> Benchmarks["benchmarks-lite job"]
    
    CLITests --> Pytests["pytest suite"]
    QATests --> PublicRepos["Public repo scans"]
```

These test jobs indirectly perform dogfooding by:
- Running Semgrep against test fixtures
- Scanning public repositories (QA tests)
- Executing benchmark suites

### Docker Image Dogfooding

The `build-test-docker.yml` workflow validates docker images:

```yaml
steps:
  - name: Test Image
    run: ./scripts/validate-docker-build.sh "$IMAGEID" linux/${{ matrix.architecture }}
```

This script likely includes running Semgrep within the container to verify functionality.

**Sources:**
- [.github/workflows/tests.yml:1-296]()
- [.github/workflows/tests.jsonnet:1-442]()
- [.github/workflows/build-test-docker.yml:1-116]()

## Dogfooding Workflow Execution Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Local as Local Git
    participant GHA as GitHub Actions
    participant CircleCI as CircleCI
    participant Platform as Semgrep App
    participant Dashboard as Metrics Dashboard
    
    Dev->>Local: git commit
    Local->>Local: pre-commit hook runs<br/>Semgrep + other checks
    
    Dev->>GHA: git push (create PR)
    
    par GitHub Actions Workflows
        GHA->>GHA: semgrep-ci job<br/>semgrep ci
        GHA->>Platform: Upload findings
        Platform-->>GHA: Block decision
        
        GHA->>GHA: semgrep-ci-oss job<br/>semgrep ci --oss-only
        
        GHA->>GHA: semgrep-ci-debug job<br/>semgrep ci --debug
        
        GHA->>GHA: lint.yml pre-commit job<br/>Run all pre-commit hooks
    end
    
    par CircleCI Workflows
        CircleCI->>CircleCI: semgrep job<br/>semgrep --experimental
        Note over CircleCI: Uses semgrep.jsonnet config
    end
    
    Dev->>GHA: Merge to develop
    
    Note over GHA,Dashboard: Scheduled Jobs (Daily)
    
    GHA->>GHA: Full scan on develop
    GHA->>Platform: Upload findings
    
    CircleCI->>CircleCI: Run benchmarks
    CircleCI->>Dashboard: Upload metrics
    
    CircleCI->>CircleCI: Autofix stats
    CircleCI->>Dashboard: Upload statistics
```

**Sources:**
- [.circleci/config.yml:1-180]()
- [.github/workflows/semgrep.jsonnet:1-61]()
- [.github/workflows/lint.jsonnet:1-109]()

## Monitoring and Observability

Dogfooding results are visible through multiple channels:

| Channel | Information | Access |
|---------|-------------|--------|
| GitHub Actions UI | Job status, logs, findings | Public repository |
| CircleCI Dashboard | Build status, test results | Requires account |
| Semgrep App | Finding details, trends | Authenticated users |
| Metrics Dashboard | Performance metrics, statistics | `dashboard.semgrep.dev` |
| Metabase | Detailed analytics | `metabase.corp.r2c.dev` |

### Failure Handling

Dogfooding failures are treated as blocking issues:

- **`--error` flag**: Treats findings as errors in CircleCI
- **`--strict` flag**: Fails on warnings in CircleCI
- **CI job failures**: Block PR merges in GitHub Actions
- **Platform block decisions**: Can override local exit codes

The `benchmarks` job uses `|| true` to continue on failure, as benchmark regressions shouldn't block PRs.

**Sources:**
- [.circleci/config.yml:1-180]()
- [.github/workflows/semgrep.yml:1-45]()
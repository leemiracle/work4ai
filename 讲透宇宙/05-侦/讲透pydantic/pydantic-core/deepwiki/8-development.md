<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-core · page 8 Development · fetched 2026-11-25 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codspeed.yml](.github/workflows/codspeed.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Makefile](Makefile)
- [README.md](README.md)
- [build.rs](build.rs)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document provides a guide for developers working on the pydantic-core codebase. It covers the build system, testing procedures, CI/CD pipeline, and performance optimization workflows. For information about the overall architecture, see [Architecture](#2). For details on specific subsystems like validators or serializers, see [Validators](#5) and [Serialization](#7).

## Build System Overview

pydantic-core uses a hybrid Rust/Python build system centered around `maturin`, which compiles the Rust code into a Python extension module and packages it with pure Python modules. The build system is configured through `Cargo.toml` for Rust dependencies and `pyproject.toml` for Python packaging.

```mermaid
graph TB
    subgraph "Build Configuration Files"
        CARGO["Cargo.toml<br/>Rust package config<br/>80+ dependencies"]
        PYPROJECT["pyproject.toml<br/>Python package config<br/>maturin backend"]
        BUILD_RS["build.rs<br/>Compile-time setup<br/>pyo3_build_config"]
    end
    
    subgraph "Build Tools"
        UV["uv<br/>Python dependency manager<br/>uv.lock"]
        MATURIN["maturin<br/>Hybrid build tool<br/>PEP 517 backend"]
        CARGO_BUILD["cargo build<br/>Rust compiler<br/>rustc"]
    end
    
    subgraph "Makefile Targets"
        BUILD_DEV["make build-dev<br/>Fast iteration"]
        BUILD_PROD["make build-prod<br/>Optimized release"]
        BUILD_PGO["make build-pgo<br/>Profile-guided optimization"]
        BUILD_COV["make build-coverage<br/>Instrumented build"]
        BUILD_WASM["make build-wasm<br/>WebAssembly target"]
    end
    
    subgraph "Output Artifacts"
        SO["_pydantic_core.*.so<br/>Compiled extension<br/>python/pydantic_core/"]
        WHEEL["*.whl<br/>Binary wheel<br/>dist/"]
        SDIST["*.tar.gz<br/>Source distribution<br/>dist/"]
    end
    
    CARGO --> BUILD_RS
    PYPROJECT --> MATURIN
    BUILD_RS --> CARGO_BUILD
    UV --> MATURIN
    CARGO_BUILD --> MATURIN
    
    MATURIN --> BUILD_DEV
    MATURIN --> BUILD_PROD
    MATURIN --> BUILD_PGO
    MATURIN --> BUILD_COV
    MATURIN --> BUILD_WASM
    
    BUILD_DEV --> SO
    BUILD_PROD --> WHEEL
    BUILD_PROD --> SDIST
    BUILD_WASM --> WHEEL
    
    style MATURIN fill:#e1ffe1
    style MAKEFILE fill:#e1f5ff
```

**Sources**: [Cargo.toml:1-107](), [pyproject.toml:1-172](), [build.rs:1-17](), [Makefile:1-138]()

### Core Build Components

The build system consists of three primary configuration files:

**Cargo.toml Configuration**
- Package metadata: name `pydantic-core`, version, license (MIT), Rust MSRV 1.75
- Library type: `cdylib` (C-compatible dynamic library) and `rlib` (Rust library)
- Key dependencies: `pyo3` 0.26 (Python bindings), `jiter` 0.11.1 (JSON parsing), `serde` 1.0 (serialization)
- Release profile: LTO enabled (`lto = "fat"`), single codegen unit, stripped binaries
- Clippy lints: pedantic level with specific allows for false positives

**pyproject.toml Configuration**
- Build backend: `maturin` as PEP 517 backend requiring version >=1.9.4
- Python source directory: `python-source = "python"`
- Module name: `module-name = "pydantic_core._pydantic_core"`
- Dependency groups: `dev`, `testing`, `linting`, `wasm`, `codspeed`
- Python version requirement: `>=3.9`

**build.rs Compile-Time Setup**
- Calls `pyo3_build_config::use_pyo3_cfgs()` for PyO3 configuration
- Detects coverage attribute support via `version_check`
- Detects PGO profile-use flag in `RUSTFLAGS`
- Exports build profile to environment variable

**Sources**: [Cargo.toml:1-25](), [Cargo.toml:27-49](), [Cargo.toml:51-69](), [pyproject.toml:1-3](), [pyproject.toml:96-99](), [build.rs:1-17]()

## Building Locally

### Quick Start Commands

```mermaid
graph LR
    INSTALL["make install<br/>Install all deps + pre-commit"]
    BUILD["make build-dev<br/>Fast debug build"]
    TEST["make test<br/>Run pytest"]
    LINT["make lint<br/>Check code quality"]
    ALL["make all<br/>format + build + lint + test"]
    
    INSTALL --> BUILD
    BUILD --> TEST
    BUILD --> LINT
    TEST --> ALL
    LINT --> ALL
    
    style ALL fill:#e1ffe1
```

The `Makefile` provides convenient targets for common development tasks:

**Installation**: `make install` - Runs `uv sync --frozen --group all` to install all dependencies and sets up pre-commit hooks

**Development Build**: `make build-dev` - Removes existing `.so` files and runs `uv run maturin develop --uv` for fast iteration without optimizations

**Testing**: `make test` - Executes `uv run pytest` to run the full test suite

**Linting**: `make lint` - Runs both Python linting (`ruff`, `griffe`, `mypy.stubtest`) and Rust linting (`cargo fmt --check`, `cargo clippy`)

**Clean**: `make clean` - Removes all build artifacts, caches, and compiled extensions

**Sources**: [Makefile:17-20](), [Makefile:35-38](), [Makefile:100-102](), [Makefile:93-94](), [Makefile:116-131]()

### Build Variants

```mermaid
graph TB
    subgraph "Development Builds"
        DEV["build-dev<br/>maturin develop<br/>No optimizations<br/>Fast compilation"]
        DEBUG["Debug mode<br/>RUSTFLAGS: default<br/>Strip: false"]
    end
    
    subgraph "Release Builds"
        PROD["build-prod<br/>maturin develop --release<br/>Full optimizations<br/>LTO + strip"]
        PROFILING["build-profiling<br/>Profile: profiling<br/>Debug symbols + optimized"]
    end
    
    subgraph "Instrumented Builds"
        COV["build-coverage<br/>RUSTFLAGS: -C instrument-coverage<br/>For llvm-cov"]
        PGO_PROFILE["build-pgo Step 1<br/>RUSTFLAGS: -Cprofile-generate<br/>Generate profdata"]
        PGO_USE["build-pgo Step 2<br/>RUSTFLAGS: -Cprofile-use<br/>Use profdata for optimization"]
    end
    
    subgraph "WASM Build"
        WASM["build-wasm<br/>Target: wasm32-unknown-emscripten<br/>Python 3.12 only"]
    end
    
    DEV --> DEBUG
    PROD -.optimized for.-> "Production deployment"
    PROFILING -.used for.-> "Performance analysis"
    COV -.used for.-> "Coverage reporting"
    PGO_PROFILE --> "Run pytest tests/benchmarks"
    "Run pytest tests/benchmarks" --> "llvm-profdata merge"
    "llvm-profdata merge" --> PGO_USE
    PGO_USE -.produces.-> "PGO-optimized wheel"
    WASM -.produces.-> "Pyodide-compatible wheel"
    
    style PGO_USE fill:#e1ffe1
    style WASM fill:#ffe1e1
```

**Sources**: [Makefile:35-48](), [Makefile:50-64](), [Makefile:67-71](), [Cargo.toml:55-69]()

#### Development Build (`build-dev`)

The fastest build for local development:
- Command: `uv run maturin develop --uv`
- Optimization level: 0 (debug)
- Compilation time: ~30 seconds on modern hardware
- Use case: Rapid iteration during development

**Sources**: [Makefile:35-38]()

#### Production Build (`build-prod`)

Fully optimized release build:
- Command: `uv run maturin develop --uv --release`
- Optimization level: 3 with LTO
- Link-time optimization: `lto = "fat"` (whole-program optimization)
- Codegen units: 1 (maximum optimization, slower compilation)
- Binary stripping: enabled (`strip = true`)
- Compilation time: ~5 minutes on modern hardware

**Sources**: [Makefile:40-43](), [Cargo.toml:55-58]()

#### Profiling Build (`build-profiling`)

Release build with debug symbols for performance profiling:
- Command: `uv run maturin develop --uv --profile profiling`
- Profile configuration: `inherits = "release"`, `debug = true`, `strip = false`
- Use case: Performance analysis with tools like `perf`, `flamegraph`
- Debug symbols: preserved for readable stack traces

**Sources**: [Makefile:45-48](), [Cargo.toml:66-69]()

#### Coverage Build (`build-coverage`)

Instrumented build for code coverage analysis:
- Command: `RUSTFLAGS='-C instrument-coverage' uv run maturin develop --uv --release`
- Instrumentation: LLVM source-based coverage
- Use case: Generating coverage reports with `cargo llvm-cov`
- Integration: Python coverage via `coverage.py`, Rust coverage via `llvm-cov`

**Sources**: [Makefile:50-53]()

#### PGO Build (`build-pgo`)

Profile-Guided Optimization build (two-phase process):

**Phase 1 - Profile Generation**:
```bash
RUSTFLAGS='-Cprofile-generate=$(PROFDATA)' uv run maturin develop --uv --release
pytest tests/benchmarks
```
- Generates `.profraw` files during benchmark execution
- Collects runtime profile data

**Phase 2 - Profile Use**:
```bash
$(LLVM_PROFDATA) merge -o $(PROFDATA)/merged.profdata $(PROFDATA)
RUSTFLAGS='-Cprofile-use=$(PROFDATA)/merged.profdata' uv run maturin develop --uv --release
```
- Merges profile data with `llvm-profdata`
- Recompiles with profile-guided optimizations
- Performance improvement: typically 10-20% over standard release builds
- Used for official PyPI releases

**Sources**: [Makefile:55-64]()

#### WASM Build (`build-wasm`)

WebAssembly build for browser environments:
- Command: `uv run maturin build --release --target wasm32-unknown-emscripten --out dist -i 3.12`
- Target triple: `wasm32-unknown-emscripten`
- Python version: 3.12 only (Pyodide compatibility)
- Emscripten version: 3.1.58 (matches Pyodide)
- Output: wheels compatible with Pyodide runtime

**Sources**: [Makefile:67-71](), [.github/workflows/ci.yml:315-364]()

## Testing

### Local Testing

```mermaid
graph TB
    subgraph "Python Tests"
        PYTEST["pytest<br/>Command: uv run pytest<br/>Directory: tests/"]
        PYTEST_COV["pytest with coverage<br/>coverage run -m pytest"]
        PYTEST_BENCH["pytest benchmarks<br/>tests/benchmarks/<br/>--benchmark-only"]
    end
    
    subgraph "Rust Tests"
        CARGO_TEST["cargo test<br/>Unit tests in src/**/*.rs<br/>#[test] functions"]
    end
    
    subgraph "Type Checking"
        PYRIGHT["pyright<br/>Type checking<br/>python/pydantic_core/"]
        MYPY["mypy.stubtest<br/>Stub validation<br/>_pydantic_core.pyi"]
    end
    
    subgraph "Docstring Tests"
        DOCTEST["pytest-examples<br/>Validates docstring examples<br/>tests/test_docstrings.py"]
    end
    
    BUILD_DEV["make build-dev"] --> PYTEST
    BUILD_DEV --> CARGO_TEST
    BUILD_DEV --> PYRIGHT
    BUILD_COV["make build-coverage"] --> PYTEST_COV
    PYTEST_COV --> "coverage.py report"
    PYTEST_COV --> "llvm-cov report"
    BUILD_PROD --> PYTEST_BENCH
    
    style PYTEST fill:#e1ffe1
    style CARGO_TEST fill:#ffe1e1
```

**Sources**: [Makefile:100-102](), [Makefile:104-111](), [Makefile:96-98](), [pyproject.toml:120-141]()

### Test Configuration

**pytest Configuration** (pyproject.toml):
- Test paths: `testpaths = 'tests'`
- Timeout: 30 seconds per test (`timeout = 30`)
- Strict xfail: `xfail_strict = true`
- Benchmark settings: min/mean/stddev/outliers/rounds/iterations columns
- Benchmarks disabled by default, enabled with `make benchmark`

**Test Filters**:
- Error filtering: errors become failures except for specific deprecation warnings
- Python 3.9-specific: allows implicit float-to-int conversion warnings

**Coverage Configuration** (pyproject.toml):
- Source: `source = ['pydantic_core']`
- Branch coverage: `branch = true`
- Precision: 2 decimal places
- Exclusions: `pragma: no cover`, `if TYPE_CHECKING:`, `@overload`, `raise NotImplementedError`

**Sources**: [pyproject.toml:120-141](), [pyproject.toml:142-154]()

### Test Matrix

The test suite validates compatibility across:
- **Python versions**: 3.9, 3.10, 3.11, 3.12, 3.13, 3.14, 3.14t (free-threaded)
- **Python implementations**: CPython, PyPy 3.10-3.11, GraalPy 3.11-3.12
- **Operating systems**: Linux, macOS, Windows
- **Architectures**: x86_64, aarch64, i686, armv7, ppc64le, s390x

**Sources**: [.github/workflows/ci.yml:60-112](), [.github/workflows/ci.yml:114-146]()

## CI/CD Pipeline

### Workflow Overview

```mermaid
graph TB
    subgraph "Triggers"
        PUSH["Push to main"]
        TAG["Tag: v*"]
        PR["Pull Request"]
    end
    
    subgraph "Quality Checks"
        COVERAGE["coverage job<br/>llvm-cov + coverage.py<br/>Upload to codecov"]
        LINT["lint job<br/>ruff + mypy + pyright<br/>clippy + rustfmt"]
        TEST_PY["test-python matrix<br/>11 Python versions<br/>ubuntu-latest"]
        TEST_OS["test-os matrix<br/>linux, macos, windows"]
        TEST_DEBUG["test-debug<br/>Debug build validation"]
        BENCH["bench job<br/>cargo bench<br/>Rust benchmarks"]
    end
    
    subgraph "Build Jobs"
        BUILD_SDIST["build-sdist<br/>maturin sdist"]
        BUILD["build matrix<br/>Platform-specific wheels<br/>maturin build"]
        BUILD_PGO["build-pgo matrix<br/>PGO-optimized wheels<br/>7 Python versions × 4 OS"]
        BUILD_WASM["build-wasm-emscripten<br/>Pyodide wheels"]
    end
    
    subgraph "Testing Builds"
        TEST_ARCH["test-builds-arch<br/>armv7, s390x, ppc64le, aarch64<br/>QEMU emulation"]
        TEST_OS_BUILD["test-builds-os<br/>Install + test wheels"]
    end
    
    subgraph "Release"
        CHECK["check job<br/>alls-green<br/>Branch protection"]
        RELEASE["release job<br/>Trusted publishing<br/>PyPI + GitHub"]
    end
    
    PUSH --> COVERAGE
    PUSH --> LINT
    PUSH --> TEST_PY
    TAG --> BUILD
    TAG --> BUILD_PGO
    
    BUILD --> TEST_ARCH
    BUILD_PGO --> TEST_OS_BUILD
    BUILD_SDIST --> TEST_OS_BUILD
    
    COVERAGE --> CHECK
    TEST_PY --> CHECK
    TEST_OS --> CHECK
    TEST_DEBUG --> CHECK
    LINT --> CHECK
    BENCH --> CHECK
    BUILD_WASM --> CHECK
    
    CHECK --> RELEASE
    TEST_ARCH --> RELEASE
    TEST_OS_BUILD --> RELEASE
    
    RELEASE -.publishes to.-> "PyPI"
    RELEASE -.uploads to.-> "GitHub Releases"
    
    style RELEASE fill:#e1ffe1
    style CHECK fill:#ffe1e1
```

**Sources**: [.github/workflows/ci.yml:1-730]()

### Main CI Workflow (ci.yml)

**Coverage Job** (`coverage`):
- Runner: `ubuntu-latest`
- Rust toolchain: nightly (for `#[coverage(off)]` attribute)
- Steps:
  1. Install `cargo-llvm-cov` via `taiki-e/install-action`
  2. Build with coverage: `RUSTFLAGS="-C instrument-coverage" make build-dev`
  3. Run tests: `uv run coverage run -m pytest`
  4. Generate reports: `cargo llvm-cov --codecov --output-path=codecov.json`
  5. Upload to Codecov via `codecov/codecov-action@v5`

**Sources**: [.github/workflows/ci.yml:16-59]()

**Test Python Matrix** (`test-python`):
- Matrix dimensions: 11 Python versions
  - CPython: 3.9, 3.10, 3.11, 3.12, 3.13, 3.14, 3.14t
  - PyPy: 3.10, 3.11
  - GraalPy: 3.11, 3.12
- Runner: `ubuntu-latest`
- Environment: `HYPOTHESIS_PROFILE=slow` for thorough testing
- Special handling: free-threaded Python 3.14t runs with `--parallel-threads=2`

**Sources**: [.github/workflows/ci.yml:60-113]()

**Lint Job** (`lint`):
- Python linting: `uv run ruff check`, `uv run ruff format --check`, `uv run griffe dump`
- Stub validation: `mypy.stubtest pydantic_core._pydantic_core`
- Rust linting: `cargo fmt --all -- --check`, `cargo clippy --tests -- -D warnings`
- JavaScript linting: `npm install && npm run lint` (for WASM tests)

**Sources**: [.github/workflows/ci.yml:260-293]()

**Build Job** (`build`):
- Trigger: only on tags (`refs/tags/`) or main branch or PR with "Full Build" label
- Matrix: OS × target × manylinux variant
  - Linux: x86_64, aarch64, i686, armv7, ppc64le, s390x (manylinux + musllinux)
  - macOS: x86_64, aarch64
  - Windows: x86_64, i686, aarch64
- Interpreter matrix: `3.9 3.10 3.11 3.12 3.13 3.14 3.14t pypy3.10 pypy3.11`
- Tool: `PyO3/maturin-action@v1` with `--release --out dist`
- Validation: `twine check --strict dist/*`

**Sources**: [.github/workflows/ci.yml:404-517]()

**PGO Build Job** (`build-pgo`):
- Matrix: 4 platforms × 7 Python versions (excluding 3.9 on macOS arm)
- Platforms:
  - `linux`: `ubuntu-latest`
  - `linux_aarch64`: `ubuntu-24.04-arm`
  - `windows`: `windows-latest`
  - `macos`: `macos-latest`
- Custom action: `./.github/actions/build-pgo-wheel`
- Steps:
  1. Install Rust with `llvm-tools` component
  2. Phase 1: Build with profile generation, run benchmarks
  3. Phase 2: Merge profdata, rebuild with profile use

**Sources**: [.github/workflows/ci.yml:518-568]()

**WASM Build Job** (`build-wasm-emscripten`):
- Rust toolchain: `nightly-2025-02-17` with `rust-src` and `wasm32-unknown-emscripten` target
- Emscripten: version 3.1.58 (matches Pyodide platform)
- Build: `make build-wasm` produces wheels for Python 3.12
- Testing: Node.js 18 with Pyodide integration tests via `npm run test`
- Artifact: uploaded as `wasm_wheels` for GitHub release

**Sources**: [.github/workflows/ci.yml:315-364]()

### Test Builds Jobs

**Architecture Testing** (`test-builds-arch`):
- Uses QEMU emulation via `uraimo/run-on-arch-action@v3.0.1`
- Targets: armv7, s390x, ppc64le (ubuntu22.04), aarch64 (alpine_latest)
- Steps:
  1. Download artifacts from build job
  2. Install Python via apt-get (Debian) or apk (Alpine)
  3. Install uv: `curl -LsSf https://astral.sh/uv/install.sh | sh`
  4. Sync dependencies: `uv sync --frozen --group testing --no-install-project`
  5. Install wheel: `uv pip install pydantic-core --no-index --find-links dist`
  6. Run tests: `uv run pytest --ignore=tests/test_docstrings.py`

**Sources**: [.github/workflows/ci.yml:600-651]()

**OS Testing** (`test-builds-os`):
- Matrix: linux, linux_aarch64, windows, windows_aarch64, macos
- Verifies wheels work on actual hardware (not emulated)
- Downloads all artifacts (both regular and PGO builds)
- Tests installation and runs pytest

**Sources**: [.github/workflows/ci.yml:652-685]()

### Release Process

**Check Job** (`check`):
- Uses `re-actors/alls-green@release/v1` for aggregate status
- Required for branch protection
- Allows `coverage` job to fail (marked as `allowed-failures`)
- Runs always: `if: always()`

**Sources**: [.github/workflows/ci.yml:366-385]()

**Release Job** (`release`):
- Trigger: only on tags (`refs/tags/`)
- Requires: `test-builds-arch`, `test-builds-os`, `build-sdist`, `check` jobs
- Environment: `release` (GitHub environment with protection rules)
- Permissions: `id-token: write` (OIDC), `contents: write` (GitHub Releases)

**Release Steps**:
1. **Version Check**: `uv run .github/check_version.py` validates tag matches package version
2. **Download Artifacts**: all `pypi_files_*` artifacts merged
3. **Integrity Check**: `for whl in dist/*.whl; do unzip -qt "$whl"; done`
4. **PyPI Upload**: `uv publish --trusted-publishing always` (no credentials needed)
5. **WASM Upload**: downloads `wasm_wheels`, uploads to GitHub release via `softprops/action-gh-release@v2`

**Trusted Publishing**:
- Uses OpenID Connect (OIDC) token from GitHub Actions
- No PyPI credentials stored in repository
- Configured at PyPI: https://pypi.org/manage/account/publishing/

**Sources**: [.github/workflows/ci.yml:686-730]()

## Performance Testing

### Benchmarking System

```mermaid
graph TB
    subgraph "Benchmark Execution"
        PYTEST_BENCH["pytest<br/>tests/benchmarks/<br/>--benchmark-only"]
        CODSPEED["CodSpeed instrumentation<br/>pytest-codspeed<br/>--codspeed"]
    end
    
    subgraph "PGO Workflow"
        PGO_GEN["Profile Generation<br/>RUSTFLAGS: -Cprofile-generate<br/>Run benchmarks"]
        PGO_MERGE["Profile Merge<br/>llvm-profdata merge"]
        PGO_USE["Profile Use<br/>RUSTFLAGS: -Cprofile-use<br/>Rebuild with optimization"]
    end
    
    subgraph "CI Integration"
        CODSPEED_CI["codspeed.yml workflow<br/>Python 3.13<br/>ubuntu-22.04"]
        PGO_CI["build-pgo job in ci.yml<br/>7 Python versions<br/>4 platforms"]
    end
    
    subgraph "Results"
        LOCAL["Local benchmarks<br/>pytest-benchmark output<br/>JSON results"]
        CODSPEED_WEB["CodSpeed Dashboard<br/>Performance tracking<br/>Regression detection"]
    end
    
    PYTEST_BENCH --> LOCAL
    PYTEST_BENCH --> PGO_GEN
    PGO_GEN --> PGO_MERGE
    PGO_MERGE --> PGO_USE
    
    CODSPEED --> CODSPEED_CI
    CODSPEED_CI --> CODSPEED_WEB
    
    PGO_USE --> PGO_CI
    PGO_CI -.produces.-> "Optimized release wheels"
    
    style PGO_USE fill:#e1ffe1
    style CODSPEED_WEB fill:#ffe1e1
```

**Sources**: [.github/workflows/codspeed.yml:1-67](), [Makefile:55-64]()

### Local Benchmarking

**pytest-benchmark Configuration**:
- Benchmark directory: `tests/benchmarks/`
- Default: benchmarks disabled (`--benchmark-disable` in pytest addopts)
- Enable: run `pytest tests/benchmarks --benchmark-only`
- Output columns: min, mean, stddev, outliers, rounds, iterations
- Grouping: by `group` attribute
- Warmup: enabled (`--benchmark-warmup on`)

**Benchmark Organization**:
- Tests use `@pytest.mark.benchmark` decorator
- Benchmark fixtures track operations per second
- Results saved to `.benchmark/` directory (gitignored)

**Sources**: [pyproject.toml:120-141]()

### CodSpeed Integration

**Workflow** (codspeed.yml):
- Trigger: push to main, pull requests, workflow_dispatch
- Runner: `ubuntu-22.04` (stable kernel for consistent performance)
- Python: 3.13
- Environment: `UV_FROZEN=true`, `UV_PYTHON=3.13`

**Build Process**:
1. Install dependencies: `uv sync --group testing`
2. Adjust packages: `uv pip uninstall pytest-speed`, `uv pip install pytest-benchmark==4.0.0 pytest-codspeed`
3. Build PGO wheel: uses `./.github/actions/build-pgo-wheel` custom action
4. Environment variables:
   - `CARGO_PROFILE_RELEASE_DEBUG: "line-tables-only"` (preserve line info)
   - `CARGO_PROFILE_RELEASE_STRIP: false` (keep debug symbols)

**Execution**:
- Action: `CodSpeedHQ/action@v4` with `mode: instrumentation`
- Command: `uv run --group=codspeed pytest tests/benchmarks/ --codspeed`
- Results: automatically uploaded to CodSpeed dashboard

**Sources**: [.github/workflows/codspeed.yml:1-67]()

### PGO Optimization Process

**Profile-Guided Optimization Workflow**:

1. **Profile Generation Phase**:
   ```bash
   RUSTFLAGS='-Cprofile-generate=$(PROFDATA)' maturin develop --release
   pytest tests/benchmarks
   ```
   - Creates temporary directory for `.profraw` files
   - Executes benchmarks to generate runtime profile
   - Captures hot paths, branch predictions, cache patterns

2. **Profile Merging**:
   ```bash
   $(LLVM_PROFDATA) merge -o $(PROFDATA)/merged.profdata $(PROFDATA)
   ```
   - Locates `llvm-profdata` tool from Rust toolchain
   - Merges all `.profraw` files into single `.profdata` file
   - Resolves `llvm-profdata` path: `$RUSTUP_HOME/toolchains/$RUSTUP_TOOLCHAIN/lib/rustlib/$(rustc -Vv | grep host)/bin/llvm-profdata`

3. **Optimized Compilation**:
   ```bash
   RUSTFLAGS='-Cprofile-use=$(PROFDATA)/merged.profdata' maturin develop --release
   ```
   - Recompiles with profile data
   - Compiler applies optimizations:
     - Inline hot functions
     - Optimize branch predictions
     - Improve instruction cache locality
     - Dead code elimination for cold paths

**Performance Impact**:
- Typical speedup: 10-20% over non-PGO release builds
- Most benefit in validators with complex branching
- Used for all official PyPI releases

**Sources**: [Makefile:55-64](), [.github/workflows/ci.yml:518-568]()

### Rust Benchmarks

**Cargo Bench Workflow**:
- Job: `bench` in ci.yml
- Rust toolchain: nightly (required for `#[bench]` attribute)
- Command: `cargo bench`
- Setup: installs `typing_extensions` for Python integration

**Benchmark Organization**:
- Located in Rust source with `#[bench]` attributes
- Measures core validation/serialization performance
- Independent of Python overhead

**Sources**: [.github/workflows/ci.yml:294-314]()

## Development Workflow Summary

**Typical Development Cycle**:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Make as Makefile
    participant UV as uv
    participant Maturin as maturin
    participant Cargo as cargo
    participant PyTest as pytest
    
    Dev->>Make: make install
    Make->>UV: uv sync --group all
    UV-->>Make: Dependencies installed
    Make->>Dev: pre-commit hooks installed
    
    Dev->>Make: make build-dev
    Make->>Maturin: maturin develop --uv
    Maturin->>Cargo: cargo build
    Cargo-->>Maturin: _pydantic_core.so
    Maturin-->>Make: Extension installed
    
    Dev->>Make: make test
    Make->>PyTest: uv run pytest
    PyTest-->>Make: Test results
    
    Dev->>Make: make lint
    Make->>Make: ruff + mypy + clippy
    Make-->>Dev: Lint results
    
    Dev->>Dev: Edit code
    Dev->>Make: make all
    Make->>Make: format + build + lint + test
    Make-->>Dev: All checks passed
```

**Quick Reference Commands**:

| Command | Purpose | Time |
|---------|---------|------|
| `make install` | Initial setup | ~2 min |
| `make build-dev` | Fast debug build | ~30 sec |
| `make build-prod` | Optimized build | ~5 min |
| `make build-pgo` | PGO optimized | ~10 min |
| `make test` | Run all tests | ~2 min |
| `make lint` | Check code quality | ~30 sec |
| `make all` | Format + build + lint + test | ~3 min |
| `make clean` | Remove artifacts | ~5 sec |

**Sources**: [Makefile:1-138]()

---


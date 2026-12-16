<!-- source: DeepWiki mcp.deepwiki.com · repo rerun-io/rerun · page 6 Development and Build System · fetched 2026-11-19 -->

# Development and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/contrib_checks.yml](.github/workflows/contrib_checks.yml)
- [.github/workflows/contrib_rerun_py.yml](.github/workflows/contrib_rerun_py.yml)
- [.github/workflows/labels.yml](.github/workflows/labels.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/on_pull_request.yml](.github/workflows/on_pull_request.yml)
- [.github/workflows/on_push_main.yml](.github/workflows/on_push_main.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/reusable_bench.yml](.github/workflows/reusable_bench.yml)
- [.github/workflows/reusable_build_and_upload_rerun_c.yml](.github/workflows/reusable_build_and_upload_rerun_c.yml)
- [.github/workflows/reusable_build_and_upload_rerun_cli.yml](.github/workflows/reusable_build_and_upload_rerun_cli.yml)
- [.github/workflows/reusable_build_and_upload_wheels.yml](.github/workflows/reusable_build_and_upload_wheels.yml)
- [.github/workflows/reusable_build_examples.yml](.github/workflows/reusable_build_examples.yml)
- [.github/workflows/reusable_build_js.yml](.github/workflows/reusable_build_js.yml)
- [.github/workflows/reusable_build_web.yml](.github/workflows/reusable_build_web.yml)
- [.github/workflows/reusable_bundle_and_upload_rerun_cpp.yml](.github/workflows/reusable_bundle_and_upload_rerun_cpp.yml)
- [.github/workflows/reusable_checks.yml](.github/workflows/reusable_checks.yml)
- [.github/workflows/reusable_checks_cpp.yml](.github/workflows/reusable_checks_cpp.yml)
- [.github/workflows/reusable_checks_python.yml](.github/workflows/reusable_checks_python.yml)
- [.github/workflows/reusable_checks_rust.yml](.github/workflows/reusable_checks_rust.yml)
- [.github/workflows/reusable_deploy_docs.yml](.github/workflows/reusable_deploy_docs.yml)
- [.github/workflows/reusable_publish_js.yml](.github/workflows/reusable_publish_js.yml)
- [.github/workflows/reusable_publish_web.yml](.github/workflows/reusable_publish_web.yml)
- [.github/workflows/reusable_publish_wheels.yml](.github/workflows/reusable_publish_wheels.yml)
- [.github/workflows/reusable_release_crates.yml](.github/workflows/reusable_release_crates.yml)
- [.github/workflows/reusable_run_notebook.yml](.github/workflows/reusable_run_notebook.yml)
- [.github/workflows/reusable_sync_release_assets.yml](.github/workflows/reusable_sync_release_assets.yml)
- [.github/workflows/reusable_test_wheels.yml](.github/workflows/reusable_test_wheels.yml)
- [.github/workflows/reusable_track_size.yml](.github/workflows/reusable_track_size.yml)
- [.github/workflows/reusable_upload_web.yml](.github/workflows/reusable_upload_web.yml)
- [.typos.toml](.typos.toml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [RELEASES.md](RELEASES.md)
- [clippy.toml](clippy.toml)
- [crates/viewer/re_ui/src/list_item/list_item.rs](crates/viewer/re_ui/src/list_item/list_item.rs)
- [crates/viewer/re_viewer/src/native.rs](crates/viewer/re_viewer/src/native.rs)
- [examples/python/human_pose_tracking/human_pose_tracking.py](examples/python/human_pose_tracking/human_pose_tracking.py)
- [examples/python/ocr/README.md](examples/python/ocr/README.md)
- [examples/python/ocr/ocr.py](examples/python/ocr/ocr.py)
- [examples/python/ocr/pyproject.toml](examples/python/ocr/pyproject.toml)
- [pixi.lock](pixi.lock)
- [pixi.toml](pixi.toml)
- [rerun_py/.gitignore](rerun_py/.gitignore)
- [rerun_py/build.rs](rerun_py/build.rs)
- [rerun_py/pyproject.toml](rerun_py/pyproject.toml)
- [rerun_py/rerun_sdk/rerun_cli/__main__.py](rerun_py/rerun_sdk/rerun_cli/__main__.py)
- [scripts/ci/bundle_macos_app.py](scripts/ci/bundle_macos_app.py)
- [scripts/ci/crates.py](scripts/ci/crates.py)
- [scripts/ci/dag.py](scripts/ci/dag.py)
- [scripts/ci/fetch_artifact.py](scripts/ci/fetch_artifact.py)
- [scripts/ci/macos/Info.plist](scripts/ci/macos/Info.plist)
- [scripts/ci/render_bench.py](scripts/ci/render_bench.py)
- [scripts/ci/rust_checks.py](scripts/ci/rust_checks.py)
- [scripts/ci/sync_release_assets.py](scripts/ci/sync_release_assets.py)
- [scripts/ci/templates/benchmark.html](scripts/ci/templates/benchmark.html)
- [scripts/clippy_wasm/clippy.toml](scripts/clippy_wasm/clippy.toml)
- [scripts/generate_changelog.py](scripts/generate_changelog.py)
- [scripts/highlight_issues.py](scripts/highlight_issues.py)
- [scripts/lint.py](scripts/lint.py)
- [scripts/run_all.py](scripts/run_all.py)
- [scripts/run_python_e2e_test.py](scripts/run_python_e2e_test.py)
- [scripts/screenshot_compare/assets/static/index.css](scripts/screenshot_compare/assets/static/index.css)
- [scripts/screenshot_compare/assets/templates/example.html](scripts/screenshot_compare/assets/templates/example.html)
- [scripts/screenshot_compare/assets/templates/index.html](scripts/screenshot_compare/assets/templates/index.html)

</details>



The Rerun build system supports multi-language development (Rust, Python, C++) with cross-platform compilation (Linux, macOS, Windows, WebAssembly). The infrastructure uses [Pixi](https://pixi.sh/) for task orchestration, Cargo for Rust workspace management, and GitHub Actions for CI/CD.

## System Overview

### Core Development Tools

| Tool | Purpose | Configuration |
|------|---------|---------------|
| **Pixi** | Task runner and dependency manager | [pixi.toml:1-104]() |
| **Cargo** | Rust workspace and build system | [pixi.toml:131-159]() |
| **Maturin** | Python wheel builder (PyO3 bindings) | [rerun_py/pyproject.toml:1-4]() |
| **uv** | Python environment and dependency manager | [pixi.toml:12-18]() |
| **CMake** | C++ SDK build system | [pixi.toml:36-36]() |

### High-Level Build Flow

```mermaid
graph TB
    PIXI["pixi.toml"]
    CARGO["Cargo.toml workspace"]
    CODEGEN["re_types_builder"]
    
    RUST_CRATES["Rust crates<br/>(crates/*/Cargo.toml)"]
    PY_BINDINGS["rerun_py/Cargo.toml<br/>(PyO3 + Maturin)"]
    CPP_SDK["rerun_cpp/<br/>(CMake + rerun_c)"]
    JS_PACKAGES["rerun_js/<br/>(TypeScript + npm)"]
    
    CLI_BIN["rerun-cli binary<br/>(target/release/rerun)"]
    PY_WHEEL["rerun-sdk wheel<br/>(dist/*.whl)"]
    CPP_ARCHIVE["rerun_c archive<br/>(rerun_cpp_sdk.zip)"]
    WASM_VIEWER["re_viewer.wasm<br/>(web_viewer/)"]
    
    PIXI --> CODEGEN
    CODEGEN --> RUST_CRATES
    CODEGEN --> PY_BINDINGS
    CODEGEN --> CPP_SDK
    
    PIXI --> CARGO
    CARGO --> RUST_CRATES
    
    RUST_CRATES --> CLI_BIN
    RUST_CRATES --> WASM_VIEWER
    RUST_CRATES --> PY_BINDINGS
    RUST_CRATES --> CPP_SDK
    
    PY_BINDINGS --> PY_WHEEL
    CPP_SDK --> CPP_ARCHIVE
    JS_PACKAGES --> WASM_VIEWER
    
    CLI_BIN -.embeds.- WASM_VIEWER
```

**Diagram: Build System Architecture**

Sources: [pixi.toml:1-104](), [rerun_py/pyproject.toml:1-4]()

## Development Workflow

### Common Development Tasks

Pixi provides pre-configured tasks for common operations. Key tasks from [pixi.toml:124-200]():

| Command | Purpose | Invokes |
|---------|---------|---------|
| `pixi run check-env` | Validate environment setup | `python scripts/check_env.py` |
| `pixi run codegen` | Regenerate type definitions | `cargo run --package re_types_builder` |
| `pixi run rerun` | Build and run native viewer | `cargo run --package rerun-cli` |
| `pixi run py-build` | Build Python SDK (dev mode) | `maturin develop` with PyO3 |
| `pixi run rs-check` | Run Rust lints and tests | `python scripts/ci/rust_checks.py` |
| `pixi run toml-fmt` | Format all TOML files | `taplo format` |

### Build Artifact Generation

```mermaid
graph LR
    SRC_RS["Rust source<br/>(crates/*/src/)"]
    SRC_PY["Python source<br/>(rerun_py/)"]
    SRC_CPP["C++ source<br/>(rerun_cpp/)"]
    
    BUILD_RS["cargo build<br/>--package rerun-cli"]
    BUILD_PY["maturin develop<br/>--manifest-path rerun_py/Cargo.toml"]
    BUILD_WASM["cargo run -p re_dev_tools<br/>-- build-web-viewer"]
    
    OUT_CLI["target/release/rerun"]
    OUT_WHEEL[".venv/lib/python3.11/site-packages/rerun"]
    OUT_WASM["web_viewer/re_viewer_bg.wasm"]
    
    SRC_RS --> BUILD_RS
    SRC_RS --> BUILD_WASM
    SRC_PY --> BUILD_PY
    
    BUILD_RS --> OUT_CLI
    BUILD_PY --> OUT_WHEEL
    BUILD_WASM --> OUT_WASM
```

**Diagram: Build Artifact Paths**

Sources: [pixi.toml:124-159](), [rerun_py/pyproject.toml:1-4]()

### Environment Configuration

The repository supports multiple development environments [pixi.toml:97-118]():

| Environment | Purpose | Activated Features |
|-------------|---------|-------------------|
| `default` | Rust-only development | Base tools (Rust, Cargo) |
| `cpp` | C++ SDK development | Adds C/C++ system compilers and CMake |

Python dependencies are managed separately via `uv` in a `.venv/` directory. This dual-layer strategy allows Pixi to handle system-level build tools while `uv` manages the Python runtime environment [pixi.toml:12-19]().

**Activation Scripts**: Pixi uses activation scripts to set up the environment, including `scripts/pixi/activate.sh` [pixi.toml:55]() and `scripts/pixi/activate.bat` [pixi.toml:81](). These scripts configure `pyo3-build.cfg` and the `uv` shim.

Sources: [pixi.toml:97-118](), [pixi.toml:10-19](), [pixi.toml:55-81]()

## Subsystems

This section provides high-level pointers to detailed documentation. For implementation details, see the child pages.

### Build Infrastructure (→ Page 6.1)

The build infrastructure manages:
- **Pixi task orchestration** - [pixi.toml:124-200]() defines core development tasks.
- **Cargo workspace** - The root Cargo configuration handles shared dependencies and feature flags.
- **WASM build pipeline** - Tasks for compiling the viewer to WebAssembly for web distribution [pixi.toml:142-163]().

See [Build Infrastructure](#6.1) for details on workspace structure and dependency management.

### CI/CD Pipeline (→ Page 6.2)

GitHub Actions workflows in [.github/workflows/]() orchestrate:
- **Multi-platform builds** - Linux, macOS, and Windows testing [.github/workflows/reusable_checks_rust.yml:139-151]().
- **Quality gates** - [.github/workflows/reusable_checks.yml:68-109]() runs lints and format checks.
- **Software Rasterizer** - Setup for headless GPU testing using Vulkan and Lavapipe [.github/workflows/reusable_checks_rust.yml:109-120]().

See [CI/CD Pipeline](#6.2) for workflow details and artifact management.

### Release Process (→ Page 6.3)

Release automation handles:
- **Versioning** - [scripts/ci/crates.py:104-151]() manages lockstep versioning across all SDKs and crates.
- **Publishing** - Topologically-ordered crate publishing to crates.io and wheels to PyPI [.github/workflows/release.yml:42-48]().
- **Changelog** - Automated generation from PR labels via `scripts/generate_changelog.py` [RELEASES.md:114-114]().

See [Release Process](#6.3) for versioning strategy and publishing mechanics.

### Code Quality (→ Page 6.4)

Quality enforcement includes:
- **Linting** - Ruff (Python) [rerun_py/pyproject.toml:92-197](), Clippy (Rust), and typos (spelling) [.github/workflows/contrib_checks.yml:233-243]().
- **Custom Lints** - Custom validation rules for code patterns, URLs, and documentation [scripts/lint.py:34-73]().
- **Testing** - Unit, integration, and e2e testing infrastructure using `nextest` [.github/workflows/reusable_checks_rust.yml:122-124]().

See [Code Quality and Testing](#6.4) for linting configuration and test harnesses.

### Documentation (→ Page 6.5)

Documentation generation uses:
- **Python API** - mkdocs [.github/workflows/reusable_deploy_docs.yml:81-83]().
- **C++ API** - Doxygen [.github/workflows/reusable_deploy_docs.yml:150-151]().
- **Snippet Management** - Centralized snippet management and roundtrip validation [rerun_py/pyproject.toml:155-165]().

See [Documentation and Examples](#6.5) for the snippet system and documentation generation pipeline.

Sources: [pixi.toml:124-200](), [scripts/ci/rust_checks.py:1-150](), [.github/workflows/reusable_checks_rust.yml:139-151](), [scripts/lint.py:1-73]()

## Key Implementation Details

### Pixi Task Execution Model

Pixi tasks are defined as shell commands or structured objects with dependencies [pixi.toml:124-200](). Example task structure:

```toml
[tasks]
# Simple command
codegen = "cargo run --package re_types_builder -- "

# Command with dependencies
codegen-protos = { cmd = "cargo run --package re_protos_builder && cargo fmt -p re_protos", depends-on = [] }
```

### Rust Checks Orchestrator

The `rust_checks.py` script acts as the primary entry point for CI and local Rust validation [scripts/ci/rust_checks.py:1-21](). It groups checks into logical units like `base_checks`, `wasm`, and `tests` [scripts/ci/rust_checks.py:138-150]().

```mermaid
graph TD
    USER["Developer / CI"]
    RS_CHECK["scripts/ci/rust_checks.py"]
    
    RS_CHECK --> BASE["base_checks<br/>(clippy, fmt)"]
    RS_CHECK --> WASM["wasm<br/>(clippy wasm32)"]
    RS_CHECK --> TESTS["tests<br/>(cargo test)"]
    RS_CHECK --> DOCS["docs<br/>(cargo doc)"]
    
    BASE --> CARGO["cargo clippy"]
    WASM --> CARGO_WASM["cargo clippy --target wasm32"]
    TESTS --> NEXTEST["cargo nextest"]
```

**Diagram: Rust Check Orchestration**

Sources: [pixi.toml:124-200](), [scripts/ci/rust_checks.py:1-150]()

### Release Versioning Logic

Rerun uses lockstep versioning for all crates and SDKs [RELEASES.md:30-30](). The `scripts/ci/crates.py` tool is used for version manipulation and checking dependency trees [.github/workflows/reusable_checks_rust.yml:82-84]():

```bash
# Get current version
pixi run python scripts/ci/crates.py get-version

# Check dependency tree for cycles
pixi run python scripts/ci/crates.py check-dependency-tree
```

This ensures that the Rust crates, Python `rerun-sdk`, and C++ headers stay in sync.

Sources: [.github/workflows/reusable_checks_rust.yml:82-84](), [RELEASES.md:21-36]()

---


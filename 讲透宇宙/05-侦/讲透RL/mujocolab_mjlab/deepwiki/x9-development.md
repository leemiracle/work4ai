<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Development · fetched 2026-12-07 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.json](.claude/settings.json)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [RELEASING.md](RELEASING.md)
- [src/mjlab/rl/vecenv_wrapper.py](src/mjlab/rl/vecenv_wrapper.py)
- [tests/smoke_test.py](tests/smoke_test.py)
- [tests/test_observation_nan_handling.py](tests/test_observation_nan_handling.py)

</details>



This page provides an overview of the development workflow, build system, and tooling for contributors to mjlab. It covers environment setup, daily development tasks, code organization, and quality assurance processes.

For detailed information about specific development topics, see:
- Development environment configuration: [Development Setup](#5.1)
- Dependency management and build system: [Build System and Dependencies](#5.2)
- Test suite and testing practices: [Testing](#5.3)
- Performance measurement infrastructure: [Benchmarking System](#5.4)

---

## Development Environment Overview

mjlab uses `uv` as its primary package manager and build tool, providing fast dependency resolution and reproducible environments [.github/workflows/ci.yml:32-36](). The development workflow centers around three key tools: `uv` for package management, `ruff` for linting and formatting, and `pytest` for testing [CLAUDE.md:1-20]().

### Development Tools Architecture

```mermaid
graph TB
    subgraph "Package Management"
        uv["uv<br/>(Package Manager)"]
        pyproject["pyproject.toml<br/>[build-system]"]
        uvlock["uv.lock<br/>(Lock File)"]
    end
    
    subgraph "Code Quality"
        precommit[".pre-commit-config.yaml"]
        ruff["ruff<br/>(Linter + Formatter)"]
        pyright["pyright<br/>(Type Checker)"]
        ty["ty<br/>(Type Verifier)"]
    end
    
    subgraph "Testing & CI"
        pytest["pytest<br/>(Test Runner)"]
        ci["GitHub Actions<br/>.github/workflows/ci.yml"]
        smoke["tests/smoke_test.py"]
    end
    
    subgraph "Build & Release"
        make["Makefile"]
        build["uv build"]
        publish["uv publish"]
    end
    
    uv --> pyproject
    pyproject --> uvlock
    uv --> ruff
    uv --> pyright
    uv --> pytest
    
    precommit --> ruff
    ci --> pytest
    ci --> pyright
    ci --> ty
    
    make --> build
    build --> smoke
    build --> publish
```

**Sources:** [.github/workflows/ci.yml:27-110](), [CLAUDE.md:1-31](), [Makefile:1-75](), [.pre-commit-config.yaml:1-11]()

---

## Build System Configuration

The build system leverages `uv` to manage complex dependencies across different hardware architectures.

### Dependency Management

mjlab manages dependencies using several specialized indices to ensure the correct versions of GPU-accelerated libraries are installed [Makefile:3-7]().

| Index/Extra | Usage |
|------------|-------|
| `cu128` | PyTorch and MuJoCo dependencies for CUDA 12.8 [Makefile:3]() |
| `cpu` | Dependencies for environments without GPUs (e.g., CI, macOS) [Makefile:7]() |
| `dev` | Development tools (ruff, pyright, pytest) [Makefile:3]() |
| `docs` | Documentation tools (sphinx, sphinx-multiversion) [Makefile:54]() |

**Sources:** [Makefile:1-63](), [.github/workflows/ci.yml:72-109]()

---

## Common Development Commands

The project includes a `Makefile` to bundle common development commands for convenience [CLAUDE.md:22-31]().

### Setup and Code Quality

```bash
# Install with dev dependencies (GPU)
make sync

# Install with dev dependencies (CPU)
make sync-cpu

# Format code and lint
make format

# Combined format, lint, and type check
make check
```

**Sources:** [Makefile:1-24](), [CLAUDE.md:9-31]()

### Testing

```bash
# Run all tests
make test

# Run fast tests only (skip slow integration tests)
make test-fast

# Run tests in CPU-only mode
make test-cpu
```

**Sources:** [Makefile:27-40](), [CLAUDE.md:13-29]()

---

## CI/CD and Quality Assurance

The project maintains high code quality through rigorous automated checks in GitHub Actions.

### Continuous Integration Pipeline

```mermaid
graph LR
    subgraph "Static Analysis"
        lint["lint-format<br/>(ruff)"]
        pyright_job["pyright<br/>(Type Checking)"]
        ty_check["ty-check<br/>(Type Verification)"]
    end
    
    subgraph "Functional Testing"
        unit_tests["tests<br/>(pytest)"]
        smoke_test["smoke-test<br/>(Wheel/Sdist Import)"]
    end
    
    subgraph "Maintenance"
        stubs["stubs<br/>(MuJoCo Stubs)"]
        nightly["nightly<br/>(Latest Deps)"]
    end
    
    push["git push"] --> lint
    push --> pyright_job
    push --> ty_check
    push --> unit_tests
    push --> smoke_test
    push --> stubs
```

**Sources:** [.github/workflows/ci.yml:1-157](), [.github/workflows/nightly.yml:1-38]()

### MuJoCo Type Stubs
Because MuJoCo's Python bindings are often difficult for static analyzers to parse, mjlab maintains a custom stub generation script `typings/generate_mujoco_stubs.sh` [.github/workflows/ci.yml:123](). CI ensures these stubs are up to date with the installed MuJoCo version [.github/workflows/ci.yml:124-129]().

---

## Testing Philosophy

mjlab uses `pytest` and follows a functional testing approach [CLAUDE.md:57-61]().

- **No Test Classes**: Tests should use functions and fixtures rather than classes [CLAUDE.md:58]().
- **Smoke Testing**: A dedicated `tests/smoke_test.py` verifies that the package can be built, installed, and a basic environment (like `unitree_go1_flat_env_cfg`) can be instantiated without crashing [tests/smoke_test.py:15-27]().
- **Integration Tests**: The `RslRlVecEnvWrapper` is often tested to ensure compatibility with training libraries like `rsl_rl` [src/mjlab/rl/vecenv_wrapper.py:9-21]().

**Sources:** [CLAUDE.md:57-61](), [tests/smoke_test.py:1-37](), [src/mjlab/rl/vecenv_wrapper.py:1-49]()

---

## Release Process

Releases are automated via GitHub Actions when a version tag (e.g., `v1.2.3`) is pushed [.github/workflows/release.yml:3-6]().

1. **Version Bump**: Update version in `pyproject.toml` [RELEASING.md:5]().
2. **Tagging**: Create an annotated git tag [RELEASING.md:8-13]().
3. **Verification**: `make build` runs `uv build` and executes the smoke test against the resulting wheel and source distribution [Makefile:46-51]().
4. **Publication**: The `Publish` workflow uploads the artifacts to PyPI [.github/workflows/release.yml:37-38]().

**Sources:** [RELEASING.md:1-77](), [.github/workflows/release.yml:1-39](), [Makefile:46-70]()

---

## Next Steps

For more detailed information about specific development topics:

- **Environment setup**: See [Development Setup](#5.1) for detailed installation and configuration.
- **Dependencies**: See [Build System and Dependencies](#5.2) for dependency management details.
- **Testing**: See [Testing](#5.3) for test suite organization and writing new tests.
- **Benchmarking**: See [Benchmarking System](#5.4) for performance measurement infrastructure.

---


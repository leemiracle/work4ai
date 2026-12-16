<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Build System and Dependencies · fetched 2026-12-07 -->

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CITATION.cff](CITATION.cff)
- [Makefile](Makefile)
- [RELEASING.md](RELEASING.md)
- [docs/source/changelog.rst](docs/source/changelog.rst)
- [pyproject.toml](pyproject.toml)
- [src/mjlab/rl/vecenv_wrapper.py](src/mjlab/rl/vecenv_wrapper.py)
- [tests/smoke_test.py](tests/smoke_test.py)
- [tests/test_observation_nan_handling.py](tests/test_observation_nan_handling.py)
- [uv.lock](uv.lock)

</details>



This page documents mjlab's build system, dependency management, and package configuration. It covers the structure of `pyproject.toml`, the role of the `uv` package manager, dependency sources from multiple indices, and the lock file mechanism.

---

## Overview

mjlab uses **`uv`** as its primary package manager and build tool. The project configuration is defined in `pyproject.toml`, which specifies package metadata, entry points, and dependencies from multiple specialized package indices (PyPI, NVIDIA, PyTorch).

The lock file `uv.lock` pins exact versions and hashes of all dependencies across multiple Python versions and platforms to ensure reproducible builds and consistent environments for researchers.

**Sources:** [pyproject.toml:1-169](), [uv.lock:1-41]()

---

## Package Manager: uv

mjlab is built around `uv`, a high-performance Python package manager. Unlike traditional tools, `uv` provides universal resolution, creating a single lock file that satisfies constraints for all supported Python versions (3.10 through 3.13) and platforms (Linux x86_64 and macOS arm64).

### Build Backend Configuration

The project uses the `uv_build` backend to handle package creation and source distribution.

```toml
[build-system]
requires = ["uv_build>=0.8.19,<0.9.0"]
build-backend = "uv_build"
```

**Sources:** [pyproject.toml:1-3](), [pyproject.toml:32-32]()

---

## Project Metadata and Scripts

### Basic Information

| Field | Value |
|-------|-------|
| Name | `mjlab` |
| Version | `1.5.1` |
| License | Apache-2.0 |
| Python Version | `>=3.10,<3.14` |
| Description | Isaac Lab API, powered by MuJoCo-Warp, for RL and robotics research |

**Sources:** [pyproject.toml:6-32](), [CITATION.cff:37-37](), [docs/source/changelog.rst:21-21]()

### Command-Line Entry Points

mjlab defines several command-line scripts for common workflows:

```toml
[project.scripts]
train = "mjlab.scripts.train:main"
play = "mjlab.scripts.play:main"
demo = "mjlab.scripts.demo:main"
list-envs = "mjlab.scripts.list_envs:main"
viz-nan = "mjlab.scripts.nan_viz:main"
export-scene = "mjlab.scripts.export_scene:main"
```

**Sources:** [pyproject.toml:62-68]()

---

## Dependency Architecture

### Multiple Package Indices

mjlab leverages four different package indices to access specialized builds of core libraries. Indices are marked as `explicit = true`, requiring specific mapping in the `sources` section. Note that as of version 1.5.0, the custom MuJoCo nightly index was dropped in favor of pinned PyPI releases.

```mermaid
graph TD
    mjlab["mjlab project"]
    
    pypi["PyPI Index<br/>(pypi.org/simple)"]
    nvidia["NVIDIA Index<br/>(pypi.nvidia.com)"]
    pytorch_cu["PyTorch CUDA 12.8 Index<br/>(download.pytorch.org/whl/cu128)"]
    pytorch_cpu["PyTorch CPU Index<br/>(download.pytorch.org/whl/cpu)"]
    
    mjlab --> pypi
    mjlab --> nvidia
    mjlab --> pytorch_cu
    mjlab --> pytorch_cpu
    
    pypi --> deps["prettytable, tqdm, tyro<br/>trimesh, viser, mediapy<br/>tensordict, rsl-rl-lib<br/>tensorboard, wandb<br/>mujoco, mujoco-warp"]
    
    nvidia --> warp["warp-lang>=1.14.0<br/>(Linux only)"]
    pytorch_cu --> torch_cu["torch>=2.7.0<br/>(CUDA 12.8 build)"]
    pytorch_cpu --> torch_cpu["torch>=2.7.0<br/>(CPU build)"]
```

**Sources:** [pyproject.toml:113-130](), [pyproject.toml:131-136](), [docs/source/changelog.rst:91-93]()

### Dependency Source Mapping

The `[tool.uv.sources]` section maps specific packages to their respective indices:

| Package | Source | Constraints / Markers |
|---------|--------|-----------------------|
| `warp-lang` | NVIDIA Index | `sys_platform != 'darwin'` |
| `torch` | PyTorch cu128 | `extra == 'cu128'`, `sys_platform != 'darwin'` |
| `torch` | PyTorch CPU | `extra == 'cpu'`, `sys_platform != 'darwin'` |

**Sources:** [pyproject.toml:131-136]()

---

## Dependency Groups

### Core Dependencies
Required for basic simulation and RL workflows.
- **Physics**: `mujoco~=3.10.0`, `mujoco-warp>=3.10.0.2`, `warp-lang>=1.14.0`
- **RL/ML**: `torch>=2.7.0`, `tensordict`, `rsl-rl-lib==5.4.0`, `onnxscript>=0.5.4`
- **Visualization**: `viser>=1.0.27`, `mjviser>=0.0.14`, `mediapy>=1.2.6`, `imageio-ffmpeg`
- **Utilities**: `numpy<2.5` (capped for `mediapy` compatibility), `prettytable`, `tqdm`, `tyro`

**Sources:** [pyproject.toml:33-56](), [docs/source/changelog.rst:38-40, 90-91]()

### Development Group (`dev`)
Tools for code quality and testing.
- `ruff>=v0.14.14`: Linter and formatter
- `pyright>=1.1.408` & `ty>=v0.0.14`: Static type checking
- `pytest>=v9.0.3`: Test suite runner
- `ipdb`: Debugging
- `pre-commit`: Hook management

**Sources:** [pyproject.toml:70-79]()

### Documentation Group (`docs`)
Tools for building the Sphinx-based documentation.
- `sphinx`, `myst-parser`, `sphinx-book-theme`, `sphinx-multiversion`, `autodocsumm`

**Sources:** [pyproject.toml:80-94]()

---

## Lock File and Resolution

The `uv.lock` file ensures reproducible environments by pinning exact revisions and hashes for all dependencies across 32 distinct resolution markers.

```mermaid
flowchart TD
    start["User runs:<br/>uv sync"]
    
    read_cfg["Read pyproject.toml"]
    parse_markers["Evaluate Platform Markers<br/>(Linux x86_64 vs macOS arm64)"]
    
    resolve_idx["Resolve Indices<br/>(nvidia, pytorch-cu128, pytorch-cpu)"]
    
    check_conflicts["Check Conflicts:<br/>extra 'cu128' vs 'cpu'"]
    
    compute_tree["Compute Resolved Tree<br/>(32 resolution-markers)"]
    
    write_lock["Write uv.lock<br/>(with SHA256 hashes)"]
    
    start --> read_cfg
    read_cfg --> parse_markers
    parse_markers --> resolve_idx
    resolve_idx --> check_conflicts
    check_conflicts --> compute_tree
    compute_tree --> write_lock
```

**Sources:** [uv.lock:1-37](), [pyproject.toml:100-111]()

---

## Build and Release Automation

The build process is managed by `uv build`, which generates both wheel and source distribution artifacts.

### Release Process
Releases are triggered by pushing tags matching `v*`. The GitHub Action `.github/workflows/release.yml` performs the following steps:
1. **Setup**: Installs `uv` and Python 3.13. [[.github/workflows/release.yml:19-22]]()
2. **Build**: Executes `uv build`. [[.github/workflows/release.yml:24-24]]()
3. **Smoke Test**: Runs `tests/smoke_test.py` against both the generated `.whl` and `.tar.gz` artifacts in isolated environments. [[.github/workflows/release.yml:25-36]]()
4. **Publish**: Uploads the verified artifacts to PyPI using `uv publish`. [[.github/workflows/release.yml:37-38]]()

**Sources:** [.github/workflows/release.yml:1-39](), [RELEASING.md:1-57]()

---

## CI Integration

The `.github/workflows/ci.yml` workflow automates dependency installation and testing:
1. **Environment Setup**: Uses `astral-sh/setup-uv` with caching enabled and a fixed version `0.9.27`. [[.github/workflows/ci.yml:32-36]]()
2. **Warp Cache**: Persists the Warp kernel cache (`~/.cache/warp`) across runs to speed up JIT compilation during tests. [[.github/workflows/ci.yml:63-69]]()
3. **Execution**: Runs `uv run --extra cpu pytest` to verify functionality on CPU-only runners across Python 3.10-3.13. [[.github/workflows/ci.yml:70-78]]()
4. **Static Analysis**: Executes `ruff` for linting/formatting and `pyright`/`ty` for type checking. [[.github/workflows/ci.yml:37-41, 79-110]]()
5. **Stub Verification**: Regenerates MuJoCo type stubs and fails if they have drifted from the repository version. [[.github/workflows/ci.yml:111-129]]()

**Sources:** [.github/workflows/ci.yml:1-157](), [Makefile:1-75]()

---


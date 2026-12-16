<!-- source: DeepWiki mcp.deepwiki.com · repo google/brax · page 7 Development and Deployment · fetched 2026-11-13 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [docs/release-notes/v0.12.4.md](docs/release-notes/v0.12.4.md)
- [docs/release-notes/v0.12.5.md](docs/release-notes/v0.12.5.md)
- [docs/release-notes/v0.13.0.md](docs/release-notes/v0.13.0.md)
- [docs/release-notes/v0.14.0.md](docs/release-notes/v0.14.0.md)
- [docs/release-notes/v0.14.1.md](docs/release-notes/v0.14.1.md)
- [pyproject.toml](pyproject.toml)

</details>



This page is the section introduction for the tooling that supports Brax's development lifecycle: the package build configuration, dependency declarations, automated test execution, and the release publishing pipeline. For detailed reference, see:

- [Package Structure and Configuration (7.1)](#7.1) — `pyproject.toml`, `MANIFEST.in`, and release history
- [Continuous Integration and Deployment (7.2)](#7.2) — GitHub Actions CI and PyPI workflows

This section does **not** cover runtime physics, environments, or training logic. For those topics, see [Core Physics System (2)](#2), [Environments (3)](#3), and [Reinforcement Learning (4)](#4).

---

## Overview

Brax is distributed as the `brax` PyPI package, built with the [hatchling](https://hatch.pypa.io/) backend. Two GitHub Actions workflows handle automated quality assurance and release publishing. The diagram below shows how these systems connect.

**Brax Development and Deployment Pipeline**

```mermaid
flowchart TD
    src["brax/ source tree"]
    pyproject["pyproject.toml\n(hatchling build config)"]
    ci_workflow[".github/workflows/ci.yml\n(CI workflow)"]
    pypi_workflow[".github/workflows/pypi.yml\n(PyPI release workflow)"]
    pytest["pytest\n(--ignore=brax/v1)"]
    build["python -m build\n(sdist + wheel)"]
    twine["twine upload\n(PyPI)"]
    gh_release["GitHub Release\n(from release-notes file)"]
    vtag["v* git tag"]

    src --> pyproject
    pyproject --> ci_workflow
    pyproject --> pypi_workflow
    ci_workflow --> pytest
    vtag --> pypi_workflow
    pypi_workflow --> gh_release
    pypi_workflow --> build
    build --> twine
```

Sources: [pyproject.toml:1-107](), [.github/workflows/ci.yml:1-29]()

---

## Current Package Identity

| Field | Value |
|---|---|
| Package name | `brax` |
| Current version | `0.14.1` |
| Build backend | `hatchling` |
| Python requirement | `>=3.10` |
| License | Apache 2.0 |
| Development status | Beta (classifier `4 - Beta`) |
| Homepage | `http://github.com/google/brax` |

Sources: [pyproject.toml:5-31]()

---

## Dependency Groups

Brax declares two distinct dependency groups in `pyproject.toml`.

### Runtime Dependencies

These are required for any use of the package.

| Dependency | Notes |
|---|---|
| `jax>=0.4.6`, `jaxlib>=0.4.6` | Core computation backend |
| `mujoco`, `mujoco-mjx` | Physics simulation |
| `flax` | Neural network parameter handling |
| `optax` | Gradient-based optimization |
| `orbax-checkpoint>=0.11.22` | Checkpoint save/load |
| `numpy`, `scipy` | Numerical utilities |
| `Pillow` | Image rendering output |
| `trimesh` | 3D mesh handling |
| `flask`, `flask_cors`, `jinja2` | Web-based HTML viewer serving |
| `tensorboardX` | Training metric logging |
| `absl-py`, `etils`, `jaxopt`, `ml_collections`, `typing-extensions` | Utilities |

Sources: [pyproject.toml:32-54]()

### Development (Optional) Dependencies

Installed via `pip install -e .[develop]`.

| Dependency | Purpose |
|---|---|
| `pytest` | Test runner |
| `transforms3d` | Rotation math testing utilities |
| `gym` | `GymWrapper` / `VectorGymWrapper` tests |
| `dm_env` | `DmEnvWrapper` tests |

Sources: [pyproject.toml:56-62]()

---

## CI Workflow at a Glance

**CI Trigger and Test Matrix**

```mermaid
flowchart LR
    push_main["push to main"]
    pr_main["pull_request to main"]
    ci[".github/workflows/ci.yml"]
    py310["Python 3.10\nubuntu-latest"]
    py311["Python 3.11\nubuntu-latest"]
    install["pip install -e .[develop]"]
    test["pytest --ignore=brax/v1"]

    push_main --> ci
    pr_main --> ci
    ci --> py310
    ci --> py311
    py310 --> install --> test
    py311 --> install --> test
```

The `--ignore=brax/v1` flag excludes the legacy v1 directory, which was removed in `v0.12.4` but the path may still exist in some checkouts.

Sources: [.github/workflows/ci.yml:1-29]()

---

## Release History Summary

The table below summarizes notable changes across recent releases. Full notes are under `docs/release-notes/`.

| Version | File | Key Changes |
|---|---|---|
| `0.14.1` | [docs/release-notes/v0.14.1.md]() | Fix issue #653; add soft-sign clipping in policy network |
| `0.14.0` | [docs/release-notes/v0.14.0.md]() | Custom activation checkpointing; value function coefficient in PPO; adaptive LR; `bootstrap_on_timeout`; `clipping_epsilon_value`; `normalize_observations_mode`; `donate_argnums` for MJX-Warp |
| `0.13.0` | [docs/release-notes/v0.13.0.md]() | Pin `orbax-checkpoint>=0.11.22` to fix breaking change |
| `0.12.5` | [docs/release-notes/v0.12.5.md]() | Fix JSON serialization in checkpointing; fix domain randomization wrapper tracer bug; parametrized normal distribution for PPO; optional pmap disable for PPO reset |
| `0.12.4` | [docs/release-notes/v0.12.4.md]() | MJX API compatibility fix; remove `brax/v1`; deprecation warning in `brax.io.mjcf` pointing users to MJX and MuJoCo Playground |

Sources: [docs/release-notes/v0.14.1.md:1-4](), [docs/release-notes/v0.14.0.md:1-14](), [docs/release-notes/v0.13.0.md:1-3](), [docs/release-notes/v0.12.5.md:1-5](), [docs/release-notes/v0.12.4.md:1-12]()

---

## Subsection Map

```mermaid
graph TD
    dev["7 - Development and Deployment\n(this page)"]
    pkg["7.1 - Package Structure and Configuration\npyproject.toml · MANIFEST.in · release history"]
    cicd["7.2 - Continuous Integration and Deployment\nci.yml (pytest) · pypi.yml (twine)"]

    dev --> pkg
    dev --> cicd
```

- **[7.1 Package Structure and Configuration](#7.1)** covers the full `pyproject.toml` build configuration (hatchling targets, excluded directories, `isort`/`pyink` formatter config), `MANIFEST.in` directives for non-Python assets (XML environment models, STL/OBJ/URDF meshes, CSV data, visualizer JS files), and the release history.

- **[7.2 Continuous Integration and Deployment](#7.2)** covers the `ci.yml` test workflow and the `pypi.yml` release workflow in full detail, including how GitHub Releases are created from `docs/release-notes/` files and how the wheel is built and uploaded with `twine`.

---


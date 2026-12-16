<!-- source: DeepWiki mcp.deepwiki.com · repo onnxsim/onnxsim · page 7 CI/CD and Deployment · fetched 2026-11-17 -->

# CI/CD and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-and-test.yml](.github/workflows/build-and-test.yml)
- [.github/workflows/static.yml](.github/workflows/static.yml)
- [scripts/onnx-simplifier/pyproject.toml](scripts/onnx-simplifier/pyproject.toml)

</details>



This page describes the two GitHub Actions workflows that automate building, testing, and deploying the onnxsim project. It covers what events trigger each workflow, what artifacts they produce, and how the workflows relate to each other.

For build system internals (CMake options, `setup.py` command chains, `build_wasm.sh`), see [Building from Source](#6). For test suite details, see [Testing](#8). Detailed documentation of each workflow is in the sub-pages:

- [Build and Test Pipeline](#7.1) — wheel builds, sdist, PyPI uploads
- [Web App Deployment](#7.2) — WASM build, GitHub Pages deployment

---

## Workflows at a Glance

There are two workflow files, each responsible for a distinct artifact and deployment target.

| Workflow file | Name | Primary output | Deploy target |
|---|---|---|---|
| `.github/workflows/build-and-test.yml` | Build and Test | Python wheels + sdist | PyPI / Test PyPI |
| `.github/workflows/static.yml` | Deploy static content to Pages | WASM module + web app | GitHub Pages |

Sources: [.github/workflows/build-and-test.yml:1-10](), [.github/workflows/static.yml:1-10]()

---

## Trigger Matrix

The two workflows use different trigger sets, so they run independently.

**Workflow: `build-and-test.yml`**

| Event | Condition | Effect |
|---|---|---|
| `push` | branches `main` or `master` | Builds all wheels + sdist, uploads to **Test PyPI** |
| `pull_request` | any | Builds and tests wheels + sdist, no upload |
| `release: published` | tag matching `refs/tags/v*` | Builds all wheels + sdist, uploads to **PyPI** |

**Workflow: `static.yml`**

| Event | Condition | Effect |
|---|---|---|
| `push` | branches `master` or `pages` | Builds WASM, deploys to GitHub Pages |
| `workflow_dispatch` | manual | Builds WASM, **does not** deploy to GitHub Pages |

Sources: [.github/workflows/build-and-test.yml:3-10](), [.github/workflows/static.yml:6-11](), [.github/workflows/static.yml:78-79]()

---

## Workflow Overview Diagram

The diagram below maps triggers to jobs and final deployment destinations.

**Diagram: CI/CD Trigger and Job Map**

```mermaid
flowchart TD
    subgraph "Triggers: build-and-test.yml"
        T1["push to main/master"]
        T2["pull_request"]
        T3["release: published (refs/tags/v*)"]
    end

    subgraph "Triggers: static.yml"
        T4["push to master/pages"]
        T5["workflow_dispatch"]
    end

    subgraph "build-and-test.yml Jobs"
        BW["build_wheels\n4 OS × 3 Python versions\n(cibuildwheel)"]
        BS["build_sdist\nonnxsim sdist\n+ onnx-simplifier sdist"]
        UP["upload_pypi\npypa/gh-action-pypi-publish"]
    end

    subgraph "static.yml Jobs"
        DEP["deploy\nEmscripten build\n+ actions/deploy-pages"]
    end

    subgraph "Outputs"
        WHL["*.whl wheels\n(wheelhouse/)"]
        SDIST["*.tar.gz sdists\n(dist/)"]
        TPYPI["Test PyPI\n(push to master)"]
        PYPI["PyPI\n(release tag)"]
        GHPAGES["GitHub Pages\nscripts/convertmodel/"]
    end

    T1 --> BW
    T2 --> BW
    T3 --> BW
    T1 --> BS
    T2 --> BS
    T3 --> BS
    BW --> WHL
    BS --> SDIST
    WHL --> UP
    SDIST --> UP
    UP -->|"github.ref == refs/heads/master"| TPYPI
    UP -->|"startsWith(github.ref, refs/tags/v)"| PYPI
    T4 --> DEP
    T5 --> DEP
    DEP -->|"event == push"| GHPAGES
```

Sources: [.github/workflows/build-and-test.yml:1-138](), [.github/workflows/static.yml:1-80]()

---

## Artifact Lineage Diagram

This diagram shows the source files consumed by each workflow and the artifacts produced, mapped to the relevant code and configuration files.

**Diagram: Source-to-Artifact Flow**

```mermaid
flowchart LR
    subgraph "Source"
        SRC_PY["onnxsim/*.py"]
        SRC_CPP["onnxsim/onnxsim.cpp\ncpp2py_export.cc\nbin/onnxsim_bin.cpp"]
        SRC_WASM["scripts/convertmodel/interface.cpp"]
        THIRD["third_party/onnx-optimizer"]
        SETUP["setup.py"]
        ALIAS["scripts/onnx-simplifier/pyproject.toml"]
    end

    subgraph "build-and-test.yml"
        CIBW["cibuildwheel\n(build_wheels job)"]
        BUILD_SDIST["pipx run build --sdist\n(build_sdist job)"]
    end

    subgraph "static.yml"
        EMCMAKE["emcmake cmake\n+ build_wasm.sh"]
    end

    subgraph "Artifacts"
        WHL["onnxsim-*.whl\npython-dist-{os}-{pyver}"]
        ONNXSIM_SDIST["onnxsim-*.tar.gz\npython-dist-sdist"]
        ALIAS_SDIST["onnx_simplifier-*.tar.gz\n(removed before upload)"]
        WASM["onnxsim.js\nonnxsim.wasm\n(build-wasm-node-OFF/)"]
        PAGES["scripts/convertmodel/\n(GitHub Pages artifact)"]
    end

    SRC_PY --> CIBW
    SRC_CPP --> CIBW
    THIRD --> CIBW
    SETUP --> CIBW
    CIBW --> WHL

    SRC_PY --> BUILD_SDIST
    SETUP --> BUILD_SDIST
    ALIAS --> BUILD_SDIST
    BUILD_SDIST --> ONNXSIM_SDIST
    BUILD_SDIST --> ALIAS_SDIST

    SRC_CPP --> EMCMAKE
    SRC_WASM --> EMCMAKE
    THIRD --> EMCMAKE
    EMCMAKE --> WASM
    WASM --> PAGES
```

Sources: [.github/workflows/build-and-test.yml:13-62](), [.github/workflows/build-and-test.yml:64-109](), [.github/workflows/static.yml:54-79](), [scripts/onnx-simplifier/pyproject.toml:1-4]()

---

## Shared Infrastructure

Both workflows use compiler caching to reduce build times, but via different tools.

| Workflow | Cache tool | Configuration |
|---|---|---|
| `build-and-test.yml` | `sccache` (via `mozilla-actions/sccache-action@v0.0.9`) | `SCCACHE_GHA_ENABLED=on`, `CMAKE_CXX_COMPILER_LAUNCHER=sccache` |
| `static.yml` | `ccache` (via `actions/cache@v5` on `.ccache` dir) | `CCACHE_DIR`, `CCACHE_MAXSIZE=500M`, `_EMCC_CCACHE=1` |

The `build-and-test.yml` workflow also requires the MSVC toolchain on Windows, activated via `ilammy/msvc-dev-cmd@v1` with `arch: amd64` [.github/workflows/build-and-test.yml:45-48]().

Sources: [.github/workflows/build-and-test.yml:26-27](), [.github/workflows/build-and-test.yml:39-40](), [.github/workflows/static.yml:43-61]()

---

## Package Publishing Logic

The `upload_pypi` job in `build-and-test.yml` uses trusted publishing (`id-token: write`) and applies conditional logic to select the registry:

- **Test PyPI** — when `github.ref == 'refs/heads/master'` (every push to master)
- **PyPI** — when `github.ref` starts with `refs/tags/v` (release tags only)

The `onnx-simplifier` alias sdist (from `scripts/onnx-simplifier/pyproject.toml`) is built and smoke-tested locally but is **removed** before the upload step [.github/workflows/build-and-test.yml:103-104](), so only the canonical `onnxsim` package is published.

Sources: [.github/workflows/build-and-test.yml:111-138](), [.github/workflows/build-and-test.yml:99-104]()

---

For detailed documentation of the build matrix, `cibuildwheel` configuration, and ABI3 audit steps, see [Build and Test Pipeline](#7.1). For the Emscripten build sequence and GitHub Pages deployment details, see [Web App Deployment](#7.2).

---


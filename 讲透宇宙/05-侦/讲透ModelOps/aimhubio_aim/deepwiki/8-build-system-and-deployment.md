<!-- source: DeepWiki mcp.deepwiki.com · repo aimhubio/aim · page 8 Build System and Deployment · fetched 2026-11-28 -->

# Build System and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/override-version.sh](.github/scripts/override-version.sh)
- [.github/workflows/create-docker-image.yml](.github/workflows/create-docker-image.yml)
- [.github/workflows/nightly-release.yml](.github/workflows/nightly-release.yml)
- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [aim/pytorch_ignite.py](aim/pytorch_ignite.py)
- [aim/storage/proxy.py](aim/storage/proxy.py)
- [aim/web/ui/src/utils/app/alignMetricData.ts](aim/web/ui/src/utils/app/alignMetricData.ts)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/build-wheels.sh](docker/build-wheels.sh)
- [docker/create-docker-image.sh](docker/create-docker-image.sh)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/quick_start/setup.md](docs/source/quick_start/setup.md)
- [pyproject.toml](pyproject.toml)
- [requirements.dev.txt](requirements.dev.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page describes how Aim is built, packaged, and deployed. It covers the package structure, Cython compilation, CI/CD pipeline, and distribution channels. Detailed subsections are at [Package Structure](#8.1) and [CI/CD Pipeline](#8.2). For running Aim in production see [Remote Tracking](#9).

## Overview

The `aim` package is distributed as pre-compiled binary wheels for Linux and macOS. Binary wheels are necessary because the storage layer includes Cython-compiled C++ extensions that bind to RocksDB. Building from source requires `Cython==3.0.10` and `aimrocks`. The web UI is built and published as a separate `aim-ui` package, then declared as a version-pinned dependency of `aim`.

**Release channels:**

| Channel | Install Command | Version Format |
|---|---|---|
| Stable (PyPI) | `pip install aim` | `3.x.y` |
| Nightly (PyPI pre-release) | `pip install --pre aim` | `3.x.0.devYYYYMMDD` |
| Docker Hub | `docker pull aimstack/aim` | `aimstack/aim:latest`, `aimstack/aim:nightly` |

Sources: [setup.py:1-212](), [aim/VERSION](), [.github/scripts/override-version.sh:1-11]()

## Package Structure

The following diagram maps the top-level distribution components to their source locations and key `setup.py` symbols.

**Package assembly — `setup.py` view**

```mermaid
flowchart TB
    setuppy["setup.py"]
    version["aim/VERSION"]
    pyproject["pyproject.toml"]

    setuppy -->|"reads"| version
    pyproject -->|"build-system requires:\nsetuptools, cython==3.0.10,\naimrocks==0.5.*"| setuppy

    subgraph "find_packages result"
        aimSDK["aim/sdk/"]
        aimWeb["aim/web/"]
        aimStorage["aim/storage/"]
        aimCLI["aim/cli/"]
        aimExt["aim/ext/"]
    end

    setuppy -->|"find_packages()"| aimSDK
    setuppy -->|"find_packages()"| aimWeb
    setuppy -->|"find_packages()"| aimStorage
    setuppy -->|"find_packages()"| aimCLI
    setuppy -->|"find_packages()"| aimExt

    subgraph "package_data"
        migrations["aim/web/migrations/"]
        storagemig["aim/storage/migrations/"]
        notifier["aim/ext/notifier/"]
    end

    setuppy -->|"package_files()"| migrations
    setuppy -->|"package_files()"| storagemig
    setuppy -->|"package_files()"| notifier

    subgraph "console_scripts entry_points"
        aim_ep["aim → aim.cli.cli:cli_entry_point"]
        watcher_ep["aim-watcher → aim.cli.watcher_cli:cli_entry_point"]
    end

    setuppy --> aim_ep
    setuppy --> watcher_ep

    subgraph "ext_modules — cytonize_extensions()"
        cython_exts["CYTHON_SCRIPTS compiled via\nconfigure_extension()"]
    end

    setuppy --> cython_exts
```

Sources: [setup.py:14-18](), [setup.py:27-46](), [setup.py:131-176](), [setup.py:180-212](), [pyproject.toml:1-3]()

### Core Package Components

| Source Path | Purpose |
|---|---|
| `aim/sdk/` | Python SDK — `Run`, `Repo`, `Sequence` |
| `aim/web/` | FastAPI app, web UI static assets, DB migrations |
| `aim/storage/` | RocksDB container, encoding, hashing (mostly Cython) |
| `aim/cli/` | Click-based CLI commands |
| `aim/ext/` | Remote transport, framework adapters, notifier |
| `aim/VERSION` | Single source-of-truth for the version string |

The `aim-ui` React bundle is built and published as a separate PyPI package. `setup.py` pins the dependency as `aim-ui=={__version__}` [setup.py:57](), enforcing exact version alignment.

**External runtime dependencies** declared in `setup.py` `REQUIRED`:

| Dependency | Role |
|---|---|
| `aimrocks==0.5.*` | RocksDB Python bindings |
| `aimrecords==0.0.7` | Record serialization |
| `aim-ui=={version}` | Pre-built web UI static bundle |
| `fastapi`, `uvicorn` | Web API server |
| `SQLAlchemy`, `alembic` | Structured metadata DB |
| `Cython==3.0.10` | Build-time only (in `setup_requires`) |
| `boto3` | S3 artifact storage |
| `websockets` | Remote tracking transport |
| `astunparse` | Python < 3.9 only (query AST) |

Sources: [setup.py:51-85](), [pyproject.toml:1-3]()

## Build Process

**Build flow from source to published wheel**

```mermaid
flowchart TD
    subgraph "aim-ui-dist job"
        npminstall["npm i --legacy-peer-deps\n(aim/web/ui)"]
        npmbuild["CI=false npm run build"]
        uisdist["python setup.py sdist\n→ aim-ui PyPI package"]
        npminstall --> npmbuild --> uisdist
    end

    subgraph "linux-dist job (docker/build-wheels.sh)"
        docker["docker run quay.io/pypa/manylinux*"]
        pybuild["python -m build\n→ dist/*.whl"]
        auditwheel["auditwheel repair\n--exclude LIBS_BUNDLED\n--wheel-dir multilinux_dist/"]
        docker --> pybuild --> auditwheel
    end

    subgraph "macos-dist job"
        archbuild["arch -arm64|-x86_64 python -m build\n→ dist/*.whl"]
    end

    uisdist -->|"aim-ui on PyPI\n(needed by linux-dist/macos-dist)"| docker
    uisdist --> archbuild

    auditwheel -->|"twine upload multilinux_dist/*"| PyPI["PyPI"]
    archbuild -->|"twine upload dist/*.whl"| PyPI
    archbuild -->|"sdist (arm64/3.10 only)\ntwine upload dist/*.tar.gz"| PyPI
```

Sources: [.github/workflows/python-package.yml:19-208](), [docker/build-wheels.sh:1-27]()

### Cython Extensions

The `CYTHON_SCRIPTS` list in `setup.py` defines every module compiled to C++. The `configure_extension()` function wraps each into a `setuptools.Extension` with RocksDB include/lib paths from `aimrocks.lib_utils`. `cytonize_extensions()` then passes all extensions through `Cython.Build.cythonize`.

**Compile flags applied to every extension** [setup.py:134]():
`-std=c++11 -O3 -Wall -Wextra -Wconversion -fno-strict-aliasing -fno-rtti -fPIC`

**Cython modules in `CYTHON_SCRIPTS`** [setup.py:135-153]():

| Module | Source File | Notes |
|---|---|---|
| `aim.storage.hashing.c_hash` | `c_hash.pyx` | Native hash implementation |
| `aim.storage.hashing.hashing` | `hashing.py` | Cythonized Python |
| `aim.storage.encoding.encoding_native` | `encoding_native.pyx` | Native encoder |
| `aim.storage.encoding.encoding` | `encoding.pyx` | Main encoding |
| `aim.storage.treeutils` | `treeutils.pyx` | Tree utilities |
| `aim.storage.rockscontainer` | `rockscontainer.pyx` | RocksDB wrapper |
| `aim.storage.union` | `union.pyx` | RocksUnionContainer |
| `aim.storage.arrayview` | `arrayview.py` | Cythonized Python |
| `aim.storage.treearrayview` | `treearrayview.py` | Cythonized Python |
| `aim.storage.treeview` | `treeview.py` | Cythonized Python |
| `aim.storage.container` | `container.py` | Cythonized Python |
| `aim.storage.containertreeview` | `containertreeview.py` | Cythonized Python |
| `aim.storage.inmemorytreeview` | `inmemorytreeview.py` | Cythonized Python |
| `aim.storage.prefixview` | `prefixview.py` | Cythonized Python |
| `aim.storage.utils` | `utils.py` | Cythonized Python |

Sources: [setup.py:131-176]()

### Linux Wheel Repair

On Linux, `docker/build-wheels.sh` uses a forked `auditwheel` to produce `manylinux`-compatible wheels. The RocksDB shared libraries bundled inside `aimrocks` are intentionally excluded from repair via `--exclude $LIBS_BUNDLED`, preventing double-bundling.

Sources: [docker/build-wheels.sh:1-27]()

### UI Build

The `aim-ui` package is built first (in the `aim-ui-dist` job) because the main `aim` package lists it as a runtime dependency. The UI build steps inside `aim/web/ui`:

1. `npm i --legacy-peer-deps`
2. `CI=false npm run build`
3. `python setup.py sdist` — produces the `aim-ui` distribution
4. Publish to PyPI via `twine`

Sources: [.github/workflows/python-package.yml:19-59]()

## CI/CD Pipeline

Three GitHub Actions workflows drive the release process.

**GitHub Actions workflow relationships**

```mermaid
flowchart TD
    subgraph "nightly-release.yml (cron 20:00 UTC)"
        NV["version-override job\n.github/scripts/override-version.sh\n→ writes 3.x+1.0.devYYYYMMDD to aim/VERSION"]
        NV -->|"triggers via uses:"| PKG["python-package.yml\n(aim packaging pipeline)"]
    end

    subgraph "python-package.yml (workflow_call / workflow_dispatch)"
        UI["aim-ui-dist job\nbuild aim/web/ui + publish aim-ui to PyPI"]
        LX["linux-dist job\nmanylinux2014_x86_64\nmanylinux_2_24_x86_64\nmanylinux_2_28_x86_64"]
        MAC["macos-dist job\narm64 + x86_64\nPy 3.7–3.12"]
        DK["Build & Push aim image\n(manylinux_2_24 only)\ndocker/create-docker-image.sh"]
        UI -->|"needs:"| LX
        UI -->|"needs:"| MAC
        LX --> DK
    end

    subgraph "create-docker-image.yml (workflow_dispatch)"
        DKMANUAL["docker-image job\ndocker/create-docker-image.sh\nmanual version input"]
    end

    PKG --> UI
    DK -->|"push aimstack/aim:VERSION\naimstack/aim:latest|nightly"| DockerHub["Docker Hub\naimstack/aim"]
    DKMANUAL --> DockerHub
    LX -->|"twine upload multilinux_dist/*"| PyPI["PyPI"]
    MAC -->|"twine upload dist/*.whl"| PyPI
```

Sources: [.github/workflows/python-package.yml:1-208](), [.github/workflows/nightly-release.yml:1-71](), [.github/workflows/create-docker-image.yml:1-36](), [docker/create-docker-image.sh:1-20]()

### Workflow: `python-package.yml`

The main packaging workflow runs as `workflow_call` (triggered by `nightly-release.yml`) or `workflow_dispatch`. It is gated to run only for commits by named maintainers or on schedule [.github/workflows/python-package.yml:20]().

**Jobs summary:**

| Job | Runner | Key Action |
|---|---|---|
| `aim-ui-dist` | ubuntu-latest | Build React UI, publish `aim-ui` to PyPI |
| `linux-dist` | ubuntu-latest | Build manylinux wheels via Docker for 3 platform variants, publish to PyPI, push Docker image |
| `macos-dist` | m1 (self-hosted) | Build wheels for arm64 and x86_64, 6 Python versions, publish to PyPI |

Sources: [.github/workflows/python-package.yml:18-208]()

### Workflow: `nightly-release.yml`

Runs on cron `0 20 * * *`. Steps:

1. **`version-override` job**: Checks out the `nightly` branch, merges from `main`, then runs `.github/scripts/override-version.sh` to compute the nightly version string and write it to `aim/VERSION`.
2. **`run-checks` job**: Runs `ruff check`, `ruff format --check`, and `pytest tests` against the `nightly` branch.
3. **`trigger-packaging-workflow`**: Calls `python-package.yml` with `branch: nightly`.

The version override script [.github/scripts/override-version.sh:1-11]() produces versions of the form `MAJOR.(MINOR+1).0.devYYYYMMDD`.

Sources: [.github/workflows/nightly-release.yml:1-71](), [.github/scripts/override-version.sh:1-11]()

### Workflow: `create-docker-image.yml`

A `workflow_dispatch`-only workflow that accepts a `pkg_version` input and calls `docker/create-docker-image.sh` to rebuild and push a specific version's Docker image to Docker Hub without rebuilding the Python package.

Sources: [.github/workflows/create-docker-image.yml:1-36]()

## Multi-platform Support

**Build matrix — Python versions per platform**

| Platform / Tag | cp37 | cp38 | cp39 | cp310 | cp311 | cp312 |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| `manylinux2014_x86_64` | — | ✓ | ✓ | ✓ | ✓ | — |
| `manylinux_2_24_x86_64` | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| `manylinux_2_28_x86_64` | — | ✓ | ✓ | ✓ | ✓ | ✓ |
| macOS arm64 | — | ✓ | ✓ | ✓ | ✓ | ✓ |
| macOS x86_64 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

`setup.py` classifiers declare support for CPython 3.7–3.12 and PyPy [setup.py:192-203]().

### Linux Builds

Each Linux build runs inside `quay.io/pypa/<manylinux-version>` via `docker run`. The script `docker/build-wheels.sh` runs inside the container:

1. Sets `PATH` to the target CPython ABI (`cp37-cp37m`, `cp38-cp38`, etc.)
2. Runs `python -m build` (invokes `setup.py` → `cytonize_extensions()`)
3. Installs the produced wheel to verify it loads
4. Runs `auditwheel repair --exclude $LIBS_BUNDLED` to produce a self-contained manylinux wheel in `multilinux_dist/`

The `LIBS_BUNDLED` variable is computed from the RocksDB `.so` files in `aimrocks`'s lib directory, preventing them from being bundled twice [docker/build-wheels.sh:14-22]().

Sources: [docker/build-wheels.sh:1-27](), [.github/workflows/python-package.yml:98-152]()

### macOS Builds

macOS builds run on a self-hosted M1 runner. The `PYTHON` variable points to a Conda environment for each version/arch combination. The `arch` command selects the target architecture:

```
arch -arm64  $PYTHON -m build
arch -x86_64 $PYTHON -m build
```

`MACOSX_DEPLOYMENT_TARGET=10.14` is set for all macOS builds [.github/workflows/python-package.yml:182]().

Sources: [.github/workflows/python-package.yml:168-208]()

## Distribution Channels

### PyPI

The `linux-dist` and `macos-dist` jobs upload wheels via `twine`. The sdist (source tarball) is published once, from the `macos-dist` job when `python-version == 3.10` and `arch == arm64` [.github/workflows/python-package.yml:197-202]().

Install commands:

```
pip install aim            # latest stable
pip install --pre aim      # latest nightly
pip install aim==3.x.0.devYYYYMMDD   # specific nightly build
```

### Docker Image

`docker/Dockerfile` [docker/Dockerfile:1-11]() produces the `aimstack/aim` image:

- Base: `python:3.9.10-slim`
- Installs `Cython==3.0.10` and `aim==$AIM_VERSION` from PyPI
- Runs `aim init` to pre-create a repository at `/opt/aim`
- `ENTRYPOINT ["aim"]`, `CMD ["up"]`

`docker/create-docker-image.sh` tags the image as both `aimstack/aim:$AIM_VERSION` and `aimstack/aim:latest` (or `nightly`) before pushing all tags [docker/create-docker-image.sh:1-20]().

Default port mapping for each service:

| Command | Default Port |
|---|---|
| `aim up` (web UI) | 43800 |
| `aim server` (remote tracking) | 53800 |

```
docker run --publish 43800:43800 aimstack/aim          # web UI
docker run --publish 53800:53800 aimstack/aim server   # tracking server
```

Sources: [docker/Dockerfile:1-11](), [docker/create-docker-image.sh:1-20](), [.github/workflows/python-package.yml:154-166]()

## Dependency Management

Aim has several categories of dependencies:

| Type | Purpose | File |
|------|---------|------|
| Runtime | Required for normal operation | setup.py |
| Build | Required to build the package | pyproject.toml |
| Development | Used for development | requirements.dev.txt |
| Test | Required for testing | tests/requirements.txt |
| Documentation | Required for docs | docs/requirements.txt |

Key dependencies include:
- **aimrocks**: RocksDB bindings
- **aimrecords**: Record handling
- **Cython**: For compiled extensions
- **aim-ui**: UI component

Sources: [setup.py:51-85](), [pyproject.toml:1-3](), [requirements.dev.txt:1-4](), [tests/requirements.txt:1-14]()

## Performance Testing

Aim includes a performance testing system to ensure consistent performance across releases.

1. Tests are run against baseline performance metrics
2. Results are compared with allowed deviation (typically 5%)
3. New baselines can be established for significant changes

This system helps prevent performance regressions during development.

Sources: [performance_tests/base.py:1-39](), [performance_tests/BASELINE:1-21](), [.github/workflows/pull-request.yml:69-94]()

## Documentation Build

Aim's documentation is built using Sphinx and hosted on Read the Docs:

1. Documentation source is in the `docs/` directory
2. Built using Sphinx with Read the Docs theme
3. Automatically deployed on new releases

The documentation build configuration is separate from the main package build process.

Sources: [docs/requirements.txt:1-7](), [.readthedocs.yaml:1-28]()

## Community Contribution Process

Aim follows an open contribution model:

1. Contributors follow the guidelines in `CONTRIBUTING.md`
2. Pull requests are subject to automated checks
3. Maintainers review and approve changes
4. Changes are included in the next release

The project has a defined governance structure and release cycle.

Sources: [CONTRIBUTING.md:1-152](), [CODE_OF_CONDUCT.md:1-75]()

---


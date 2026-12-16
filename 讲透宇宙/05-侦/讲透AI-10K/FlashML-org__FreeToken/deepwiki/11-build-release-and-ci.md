<!-- source: DeepWiki mcp.deepwiki.com · repo FlashML-org/FreeToken · page 11 Build, Release, and CI · fetched 2026-11-19 -->

# Build, Release, and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/nightly-wheels.yml](.github/workflows/nightly-wheels.yml)
- [.github/workflows/promote-beta.yml](.github/workflows/promote-beta.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [docs/install.md](docs/install.md)
- [freetoken-kernel-cache/build_backend.py](freetoken-kernel-cache/build_backend.py)
- [scripts/build-release-wheels.sh](scripts/build-release-wheels.sh)
- [scripts/ci/fetch-nightly-pair.sh](scripts/ci/fetch-nightly-pair.sh)
- [scripts/ci/manylinux-build.sh](scripts/ci/manylinux-build.sh)
- [scripts/publish-wheels.sh](scripts/publish-wheels.sh)

</details>



FreeToken utilizes a sophisticated build pipeline to produce high-performance Python wheels for the inference engine and its pre-compiled kernels. The system is designed to provide `manylinux_2_28` compatible binaries that integrate seamlessly with the PyTorch ecosystem while maintaining strict version provenance.

## Wheel Architecture

FreeToken is distributed as two distinct wheel packages:

1.  **Runtime Wheel (`freetoken`)**: Contains the Python inference engine, CLI tools, and compiled C++/CUDA extension modules for core logic (e.g., CPU MoE, O_DIRECT loading).
2.  **Kernel-Cache Wheel (`freetoken-kernel-cache`)**: A companion wheel containing pre-compiled kernels for specific GPU architectures (e.g., `8.0`, `8.6`, `8.9`, `9.0`, `10.0`, `12.0`) [freetoken-kernel-cache/build_backend.py:115](). This wheel is marked as `py3-none-any` because it contains no Python-version-specific extensions, only architecture-specific binary blobs [scripts/build-release-wheels.sh:21-23]().

### Version Stamping and Provenance
To ensure traceability, wheels are stamped during the build process:
*   **Nightly/Dev Builds**: Versioned as `<version>+g<sha>` or `<version>.dev<run_id>` [scripts/build-release-wheels.sh:18-20](), [scripts/build-release-wheels.sh:122-128]().
*   **Release Builds**: Versioned as a bare PEP 440 version (e.g., `0.1.0`) to satisfy PyPI requirements [scripts/build-release-wheels.sh:146-152]().
*   **Kernel Cache**: Appends the CUDA version (e.g., `+cu130`) to the base version. If the runtime version already has a local segment like `+g<sha>`, it merges them into `0.1.1+cu130.g<sha>` [freetoken-kernel-cache/build_backend.py:55-66]().

**Sources:** [freetoken-kernel-cache/build_backend.py:32-67](), [scripts/build-release-wheels.sh:1-40](), [scripts/build-release-wheels.sh:122-152]()

---

## Build Pipeline Implementation

The build process is centered around `scripts/build-release-wheels.sh`, which orchestrates the compilation and packaging logic.

### Manylinux Docker Environment
To ensure a `glibc 2.28` floor (matching PyTorch's `cu130` wheels), all production wheels are built inside the `pytorch/manylinux2_28-builder:cuda13.0` container [scripts/ci/manylinux-build.sh:3-5]().

### Build Workflow Logic
The `manylinux-build.sh` script re-execs itself inside the container, setting up a persistent `uv` cache to accelerate builds [scripts/ci/manylinux-build.sh:33-58](). It iterates through the `FT_PYTHON_MATRIX` (e.g., `cp310 cp311 cp312 cp313`) to generate ABI-specific runtime wheels [scripts/ci/manylinux-build.sh:82-94]().

### Binary Optimization: `strip_wheel`
The runtime wheels contain large C++ extensions. To reduce distribution size, the build script implements `strip_wheel`, which:
1.  Unpacks the generated `.whl` using `wheel_cli unpack` [scripts/build-release-wheels.sh:95]().
2.  Runs `strip --strip-unneeded` on all `.so` files to remove debug symbols while preserving `.dynsym` for CPython resolution [scripts/build-release-wheels.sh:96-98]().
3.  Repacks the wheel using `wheel_cli pack` and updates the `RECORD` file [scripts/build-release-wheels.sh:100-104]().

### Platform Retagging
Because `setuptools` often tags wheels generically as `linux_x86_64`, the `scripts/ci/retag-manylinux.py` utility is used to upgrade these tags to the specific `manylinux` policy detected by `auditwheel` [scripts/ci/manylinux-build.sh:118-121](). It specifically checks `sym_policy` (glibc symbols) and `machine_policy` (ISA extensions) [scripts/ci/retag-manylinux.py:60-65]().

### Build System Entity Mapping

| System Name | Code Entity | Role |
| :--- | :--- | :--- |
| **Orchestrator** | `scripts/build-release-wheels.sh` | Main entry point for local and CI builds. |
| **Container Driver** | `scripts/ci/manylinux-build.sh` | Manages Docker lifecycle and Python matrix iterations. |
| **Custom Backend** | `freetoken-kernel-cache/build_backend.py` | Handles kernel compilation and version merging for the cache wheel. |
| **Tagging Utility** | `scripts/ci/retag-manylinux.py` | Uses `auditwheel` to safely upgrade `linux_x86_64` tags. |

**Sources:** [scripts/build-release-wheels.sh:1-120](), [scripts/ci/manylinux-build.sh:1-129](), [scripts/ci/retag-manylinux.py:1-107](), [freetoken-kernel-cache/build_backend.py:126-140]()

---

## Continuous Integration (GitHub Actions)

FreeToken uses two primary GitHub Action workflows to manage the lifecycle of the software. Both utilize a self-hosted EC2 runner (labeled `engine-build`) for GPU-accelerated kernel compilation and large-scale binary processing.

### Nightly Wheels Workflow
Triggered daily or manually via `workflow_dispatch` [.github/workflows/nightly-wheels.yml:24-27]().
1.  **Check Phase**: Compares the current `HEAD` SHA against the last published asset in the `nightly` release. If identical, the build is skipped [.github/workflows/nightly-wheels.yml:62-76]().
2.  **Build Phase**: Runs `manylinux-build.sh` on the self-hosted node [.github/workflows/nightly-wheels.yml:81-92]().
3.  **Publish Phase**: Uploads wheels to the `nightly` tag of the `FlashML-org/FreeToken` repository using `scripts/publish-wheels.sh` [.github/workflows/nightly-wheels.yml:133-139]().

### Release Wheels Workflow
Triggered by `v*` tags [.github/workflows/release.yml:35-36]().
1.  **Rehearsal Mode**: Supports `testpypi_rehearsal` via manual dispatch, which stamps wheels with `.dev<run_id>` and uploads to TestPyPI [.github/workflows/release.yml:81-89]().
2.  **Production Release**: Builds the full matrix (cp310-cp313), retags to `manylinux`, and prepares artifacts for PyPI and GitHub Releases [.github/workflows/release.yml:90-92]().
3.  **Security**: Deployment to PyPI is gated by a `pypi` environment with required reviewers [.github/workflows/release.yml:147-150]().

### CI Data Flow and Entity Mapping

FreeToken CI Data Flow:
```mermaid
graph TD
    subgraph "GitHub Actions Space"
        NW[".github/workflows/nightly-wheels.yml"]
        RW[".github/workflows/release.yml"]
        CHECK["check job"]
        PROMOTE[".github/workflows/promote-beta.yml"]
        FETCH_NIGHTLY["scripts/ci/fetch-nightly-pair.sh"]
    end

    subgraph "Runner Space (Self-Hosted)"
        MLB["scripts/ci/manylinux-build.sh"]
        BRW["scripts/build-release-wheels.sh"]
        DOCKER["pytorch/manylinux2_28-builder"]
    end

    subgraph "Distribution Space"
        PYPI["PyPI (Runtime Wheels)"]
        GHR_NIGHTLY["GitHub Releases (FlashML-org/FreeToken:nightly)"]
        GHR_RELEASE["GitHub Releases (FlashML-org/FreeToken:v*)"]
        GHR_BETA["GitHub Releases (FlashML-org/FreeToken-Web:beta)"]
    end

    NW -- "schedule / workflow_dispatch" --> CHECK
    CHECK -- "build required" --> MLB
    RW -- "push: tags v* / workflow_dispatch" --> MLB
    MLB -- "exec" --> DOCKER
    DOCKER -- "runs" --> BRW
    BRW -- "output" --> WHL[".whl files"]

    WHL -- "publish" --> GHR_NIGHTLY
    WHL -- "publish (runtime)" --> PYPI
    WHL -- "publish (kernel-cache + runtime)" --> GHR_RELEASE

    PROMOTE -- "workflow_dispatch" --> FETCH_NIGHTLY
    FETCH_NIGHTLY -- "fetches from" --> GHR_NIGHTLY
    FETCH_NIGHTLY -- "output" --> PROMO_WHL["fetched .whl files"]
    PROMO_WHL -- "publish" --> GHR_BETA

    style GHR_NIGHTLY fill:#f9f,stroke:#333,stroke-width:2px
    style GHR_RELEASE fill:#f9f,stroke:#333,stroke-width:2px
    style GHR_BETA fill:#f9f,stroke:#333,stroke-width:2px
```
**Sources:** [.github/workflows/nightly-wheels.yml:1-119](), [.github/workflows/release.yml:1-153](), [.github/workflows/promote-beta.yml:1-99](), [scripts/ci/fetch-nightly-pair.sh:1-108]()

---

## The Kernel-Cache Companion Wheel

The `freetoken-kernel-cache` package is a critical component for providing an "out-of-the-box" fast experience without requiring users to have a full CUDA toolkit for JIT compilation.

### Build Backend
The wheel uses a custom build backend `freetoken-kernel-cache/build_backend.py`. During the build, it:
1.  Verifies the toolchain via `_check_toolchain()` which calls `module.check_nvcc_matches_torch()` [freetoken-kernel-cache/build_backend.py:22-30]().
2.  Compiles Triton/CUDA kernels for target architectures using `compile_and_package_kernels` from the `freetoken.kernel.aot` module [freetoken-kernel-cache/build_backend.py:77-123]().
3.  Packages the resulting cubins/ptx into the `jit_cache` directory within the wheel [freetoken-kernel-cache/build_backend.py:80]().

### Architecture Support
The backend defaults to a multi-arch fatbin including Ampere (8.0, 8.6), Ada (8.9), Hopper (9.0), and Blackwell (10.0, 12.0) [freetoken-kernel-cache/build_backend.py:103-116](). This can be narrowed via the `FREETOKEN_KERNEL_CACHE_ARCHES` environment variable [freetoken-kernel-cache/build_backend.py:115]().

**Sources:** [freetoken-kernel-cache/build_backend.py:1-143](), [scripts/build-release-wheels.sh:57-70]()

---

## Promotion and Publishing Pipeline

The FreeToken project employs a structured promotion and publishing pipeline to manage the distribution of its wheels across different channels.

### `scripts/publish-wheels.sh`
This script is central to publishing wheels to GitHub Releases. It handles:
*   **Targeting**: Publishes to either a rolling `nightly` prerelease (on `FlashML-org/FreeToken`) or a curated channel like `beta` (on `FlashML-org/FreeToken-Web`) [scripts/publish-wheels.sh:9-10]().
*   **Atomicity**: Deletes previous wheels for a given platform before uploading new ones to prevent serving stale assets [scripts/publish-wheels.sh:15-19]().
*   **Manifests**: After upload, it writes an `engine-<platform>.json` manifest containing URLs, SHA256, and sizes for the wheel pair, allowing consumers to resolve assets with a single static download [scripts/publish-wheels.sh:22-26]().
*   **Validation**: Ensures a complete and consistent wheel pair (runtime + kernel-cache) with matching build stamps before any assets are deleted [scripts/publish-wheels.sh:81-113]().

### `scripts/ci/fetch-nightly-pair.sh`
This script is used to fetch a specific nightly wheel pair, either from the latest `nightly` release or from a `nightly-wheels` workflow run artifact. It performs critical verification steps:
*   **Source Verification**: Checks the `engine-linux_x86_64.json` manifest for the commit SHA and asset details [scripts/ci/fetch-nightly-pair.sh:68-71]().
*   **Integrity Checks**: Verifies downloaded wheels against SHA256 hashes and sizes specified in the manifest [scripts/ci/fetch-nightly-pair.sh:89-93]().
*   **Stamp Agreement**: Confirms that the filename build stamp (`+g<sha>`) matches the source commit, regardless of how the wheels were fetched [scripts/ci/fetch-nightly-pair.sh:101-105]().

### `promote-beta.yml` Workflow
This GitHub Actions workflow is responsible for promoting a selected nightly build to the `FlashML-org/FreeToken-Web` `beta` release.
*   **No Rebuild**: Crucially, this workflow does not rebuild anything. It copies wheels byte-for-byte from the `nightly` release or a specific `nightly-wheels` run artifact [promote-beta.yml:3-5]().
*   **Trigger**: It is `workflow_dispatch` only, requiring explicit manual triggering [promote-beta.yml:21-22]().
*   **Security**: The `release` environment holds the `FREETOKEN_WEB_TOKEN` for cross-repository publishing, and this job runs on a hosted runner, not the self-hosted build node [promote-beta.yml:78-80]().

### Publishing Pipeline Diagram

```mermaid
graph TD
    subgraph "Build & Nightly Release"
        A[".github/workflows/nightly-wheels.yml"] --> B{Build Wheels}
        B --> C[Upload to FlashML-org/FreeToken:nightly]
        C -- "Creates/Updates" --> D[engine-linux_x86_64.json Manifest]
    end

    subgraph "Promotion to Beta"
        E[".github/workflows/promote-beta.yml"] --> F{Fetch Nightly Pair}
        F -- "Uses" --> D
        F -- "Uses (optional)" --> G[Nightly-wheels Run Artifact]
        F --> H{Verify Wheels}
        H --> I[Upload to FlashML-org/FreeToken-Web:beta]
    end

    subgraph "Release to PyPI & GitHub"
        J[".github/workflows/release.yml"] --> K{Build Release Wheels}
        K --> L[Publish Runtime to PyPI]
        K --> M[Publish Kernel-Cache + Runtime to FlashML-org/FreeToken:v*]
    end

    style C fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style L fill:#f9f,stroke:#333,stroke-width:2px
    style M fill:#f9f,stroke:#333,stroke-width:2px
```

**Sources:** [scripts/publish-wheels.sh:1-147](), [scripts/ci/fetch-nightly-pair.sh:1-108](), [.github/workflows/promote-beta.yml:1-99]()

---

For detailed information on the wheel build process, including `build-release-wheels.sh`, `manylinux-build.sh`, `retag-manylinux.py`, `setup.py` C++ extensions, and the `freetoken-kernel-cache` package build backend, see [Wheel Build Pipeline and Kernel Cache](#11.1).

For an in-depth look at the `nightly-wheels.yml` check/build/publish jobs, `publish-wheels.sh` gating and manifests, `fetch-nightly-pair.sh` verification, and the `promote-beta.yml` workflow, refer to [Nightly, Release, and Promotion Workflows](#11.2).

---


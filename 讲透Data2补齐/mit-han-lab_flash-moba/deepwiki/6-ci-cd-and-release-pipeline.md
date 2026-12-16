<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/flash-moba · page 6 CI/CD and Release Pipeline · fetched 2026-11-22 -->

# CI/CD and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_build.yml](.github/workflows/_build.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)

</details>



The FlashMoBA codebase employs a robust CI/CD infrastructure based on GitHub Actions to handle the complex requirements of compiling CUDA extensions across multiple environments. The pipeline automates the generation of pre-compiled binaries (wheels) for various combinations of Python, PyTorch, and CUDA versions, ensuring broad compatibility and ease of installation.

### Workflow Architecture Overview

The automation is divided into three primary components: a reusable build template, a manual dispatch workflow for testing/ad-hoc builds, and a tag-triggered release pipeline.

#### System Flow: Code to Release
```mermaid
graph TD
    subgraph "Trigger Space"
        A["git tag v*"] -- "Triggers" --> P["publish.yml"]
        B["Manual Dispatch"] -- "Triggers" --> BW["build.yml"]
    end

    subgraph "Workflow Space"
        P --> SR["setup_release"]
        SR --> MATRIX["Matrix Strategy<br/>(Py 3.9-3.13 x Torch 2.4-2.8)"]
        MATRIX --> BT["_build.yml (Reusable Template)"]
        BW --> BT
    end

    subgraph "Execution Space (Code Entities)"
        BT --> C["actions/cache/restore"]
        C --> SETUP["setup.py build_ext"]
        SETUP --> WHL["Wheel Renaming & Packaging"]
        WHL --> REL["Upload to GitHub Release"]
    end

    subgraph "Distribution Space"
        REL --> PYPI["twine upload (sdist)"]
    end
```
**Sources:**
- [.github/workflows/publish.yml:10-13]()
- [.github/workflows/build.yml:4-36]()
- [.github/workflows/_build.yml:4-44]()

---

### Reusable Build Template (`_build.yml`)

The core logic for compiling the FlashMoBA CUDA extension resides in a reusable workflow template. This template handles the environmental intricacies of CUDA toolkit installation and PyTorch compatibility.

Key features include:
*   **CUDA Compatibility Mapping**: Dynamically determines the correct PyTorch wheel index (e.g., `cu118` vs `cu124`) based on the requested PyTorch and CUDA version matrix [`.github/workflows/_build.yml:100-104`]().
*   **Build Caching**: Implements a `build.tar` mechanism using `actions/cache` to recover from the 6-hour GitHub Actions timeout, allowing large builds to resume across attempts [`.github/workflows/_build.yml:121-145`]().
*   **Resource Management**: Configures swap space and disk cleanup to accommodate the heavy memory footprint of NVCC compilations [`.github/workflows/_build.yml:63-77`]().

For details, see [Wheel Build Workflow](#6.1).

**Sources:**
- [.github/workflows/_build.yml:78-89]()
- [.github/workflows/_build.yml:121-128]()

---

### Release and Distribution (`publish.yml`)

The release pipeline is triggered by version tags (e.g., `v1.0.0`). It manages a large matrix of over 25 build combinations to ensure the library works across the modern AI ecosystem.

| Component | Supported Versions |
| :--- | :--- |
| **Python** | 3.9, 3.10, 3.11, 3.12, 3.13 |
| **PyTorch** | 2.4.0, 2.5.1, 2.6.0, 2.7.1, 2.8.0 |
| **CUDA** | 12.9.1 |
| **C++ ABI** | TRUE (nvcr compatibility), FALSE (standard PyTorch) |

The pipeline performs a decoupled distribution:
1.  **Binary Wheels**: Compiled for specific CUDA/Torch/Python versions and uploaded as GitHub Release assets [`.github/workflows/publish.yml:39-70`]().
2.  **Source Distribution (sdist)**: A CPU-only package (skipping CUDA build via `FLASH_MOBA_SKIP_CUDA_BUILD`) is published to PyPI via `twine` [`.github/workflows/publish.yml:87-97`]().

For details, see [Publish & Release Workflow](#6.2).

**Sources:**
- [.github/workflows/publish.yml:44-55]()
- [.github/workflows/publish.yml:88-91]()

---

### Component Interaction Diagram

This diagram maps the high-level workflow steps to the specific environment variables and flags defined in the build system.

```mermaid
graph LR
    subgraph "Build Environment"
        ENV["Environment Variables"]
        ENV --> |"Skip NVCC"| SKIP["FLASH_MOBA_SKIP_CUDA_BUILD"]
        ENV --> |"ABI Selection"| ABI["-D_GLIBCXX_USE_CXX11_ABI"]
    end

    subgraph "Action Logic"
        STEP1["Install CUDA Toolkit"] --> STEP2["Install PyTorch"]
        STEP2 --> STEP3["python setup.py bdist_wheel"]
    end

    subgraph "Artifacts"
        STEP3 --> W1["flash_moba-*.whl"]
        SKIP --> S1["flash_moba-*.tar.gz (sdist)"]
    end

    ABI -.-> STEP3
```

**Sources:**
- [.github/workflows/_build.yml:78-120]()
- [.github/workflows/publish.yml:51-54]()
- [.github/workflows/publish.yml:88-91]()

---


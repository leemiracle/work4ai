<!-- source: DeepWiki mcp.deepwiki.com · repo inclusionAI/AReno · page 9 Packaging and Release · fetched 2026-11-13 -->

# Packaging and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [MANIFEST.in](MANIFEST.in)
- [RELEASE.md](RELEASE.md)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



AReno is distributed as a source-only Python package that compiles its high-performance CUDA extensions on the target machine during installation. This strategy ensures compatibility across various NVIDIA GPU architectures and CUDA toolkit versions without requiring the maintainers to ship a combinatorial explosion of pre-compiled wheels.

## Distribution Policy: sdist-only

AReno strictly follows a **Source Distribution (sdist) only** policy [RELEASE.md:15-15](). No binary wheels (`.whl`) are published to PyPI.

The rationale for this design is that `areno.accel` (the CUDA acceleration layer) must be compiled against the specific version of PyTorch and the CUDA Toolkit present on the user's system [RELEASE.md:75-77](). By shipping only the source, AReno allows `pip` to trigger a local build that matches the host's ABI and GPU capabilities.

To support this, the `MANIFEST.in` file explicitly includes all C++ and CUDA source files required for the build [MANIFEST.in:1-1]().

### Package Structure and Metadata
The package metadata is defined in `pyproject.toml`, which specifies the build system and dependencies:
*   **Build System**: Uses `setuptools` with the `build_meta` backend [pyproject.toml:1-3]().
*   **Dependencies**: Requires `torch>=2.6` and `flash-linear-attention>=0.2` as core requirements [pyproject.toml:40-41]().
*   **Optional Dependencies**: The `flash` extra provides `flash-attn>=2.7` for optimized attention backends [pyproject.toml:55-58]().
*   **Entry Points**: The `areno` command-line interface is mapped to `areno.cli.main:main` [pyproject.toml:89-90]().

**Sources:** [pyproject.toml:1-91](), [MANIFEST.in:1-1](), [RELEASE.md:15-15]()

## Version Synchronization

AReno uses a "Git Tag as Truth" model for versioning. The workflow ensures that the version string in the Python package remains in lockstep with Git release tags.

| Entity | Format | Example |
| :--- | :--- | :--- |
| **Git Tag** | `vMAJOR.MINOR.PATCH` | `v0.0.2` |
| **Package Version** | PEP 440 (no leading `v`) | `0.0.2` |

The release workflow [RELEASE.md:11-13]() automatically strips the leading `v` from the Git tag to populate the `version` field in `pyproject.toml` during the build process [.github/workflows/publish-pypi.yml:52-52]().

### Release Data Flow
The following diagram illustrates how a version travels from a developer's Git command to the final PyPI artifact.

**Release Version Propagation**
```mermaid
graph TD
    subgraph "Developer Environment"
        A["git tag vX.Y.Z"] --> B["git push origin vX.Y.Z"]
    end

    subgraph "GitHub Actions: publish-pypi.yml"
        B --> C["workflow_dispatch(tag='vX.Y.Z')"]
        C --> D["Validate Tag Format (regex 'v...')"]
        D --> E["Extract RELEASE_VERSION (strip 'v')"]
        E --> F["Rewrite pyproject.toml 'version'"]
        F --> G["python -m build --sdist"]
    end

    subgraph "PyPI"
        G --> H["areno-X.Y.Z.tar.gz"]
    end

    style D stroke-width:2px
    style F stroke-width:2px
```
**Sources:** [.github/workflows/publish-pypi.yml:31-52](), [RELEASE.md:11-13]()

## Build Configuration and Environment Variables

The `setup.py` script manages the complex logic of detecting the environment and configuring the `CUDAExtension` build. It relies on several environment variables to control the build behavior.

### Key Environment Variables

*   **`ARENO_BUILD_EXT`**: Controls whether to build the CUDA extension. Defaults to `"1"`. Set to `"0"` for metadata-only installs or documentation builds [setup.py:22-24]().
*   **`TORCH_CUDA_ARCH_LIST`**: Specifies which NVIDIA GPU architectures to target (e.g., `8.0;8.6;9.0`). If not set, `setup.py` attempts to detect the architectures of currently visible GPUs [setup.py:126-147]().
*   **`MAX_JOBS`**: (Inherited from PyTorch's `BuildExtension`) Controls the number of parallel compilation jobs.

### Build Logic Flow
The build process performs several safety checks before invoking `nvcc`.

**Build Pre-flight and Extension Logic**
```mermaid
graph TD
    Start["setup.py execution"] --> IsMeta{"_metadata_only_command()?"}
    IsMeta -- "Yes" --> NoExt["Return empty ext_modules"]
    IsMeta -- "No" --> CheckEnv{"ARENO_BUILD_EXT == '0'?"}
    
    CheckEnv -- "Yes" --> NoExt
    CheckEnv -- "No" --> CheckPlatform["_check_supported_build_platform()"]
    
    CheckPlatform --> ReqTorch["_require_torch()"]
    ReqTorch --> CheckTorchVer["_check_torch_version() >= 2.6"]
    CheckTorchVer --> CheckCUDA["_check_cuda_torch()"]
    
    CheckCUDA --> SetArch["_set_default_cuda_arch_list()"]
    SetArch --> FindNVCC["Locate nvcc via CUDA_HOME"]
    
    FindNVCC --> Build["Define CUDAExtension('areno.accel._areno_accel')"]
```

**Sources:** [setup.py:19-76](), [setup.py:126-155]()

## The `publish-pypi` Workflow

The GitHub Actions workflow [.github/workflows/publish-pypi.yml]() automates the release process to ensure consistency.

1.  **Tag Validation**: Verifies the tag follows the `v*` pattern [line 39]().
2.  **Reachability Check**: Ensures the tag is reachable from the `main` branch to prevent releasing unmerged experimental code [lines 47-50]().
3.  **Metadata Injection**: Dynamically updates `pyproject.toml` with the version derived from the tag [lines 71-77]().
4.  **Sdist Build**: Executes `python -m build --sdist` while explicitly setting `ARENO_BUILD_EXT=0` [lines 80-84](). This ensures the source distribution itself does not attempt to compile CUDA kernels on the GitHub runner.
5.  **Verification**: Runs `twine check` on the resulting `.tar.gz` [line 89]().
6.  **Publication**: Uploads the artifact to PyPI using a secure token [lines 91-95]().

### Compilation of `areno_accel`
The `areno.accel._areno_accel` extension includes a variety of performance-critical kernels. The `setup.py` maps the following source files to the extension:
*   **Core**: `extension.cpp` [line 59]()
*   **Ops**: `activation.cu`, `attention.cu`, `linear.cu`, `normalization.cu` [lines 60-67]()
*   **MoE**: `moe_align_kernel.cu`, `moe_permute.cu`, `router.cu` [lines 65-68]()
*   **Utils**: `embedding.cu`, `topk.cu`, `conv.cu` [lines 63-69]()

**Sources:** [.github/workflows/publish-pypi.yml:1-96](), [setup.py:55-75]()

---


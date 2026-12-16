<!-- source: DeepWiki mcp.deepwiki.com · repo jamiepine/voicebox · page 6 Build System and Distribution · fetched 2026-11-19 -->

# Build System and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [app/package.json](app/package.json)
- [backend/__init__.py](backend/__init__.py)
- [backend/build_binary.py](backend/build_binary.py)
- [backend/requirements-mlx.txt](backend/requirements-mlx.txt)
- [backend/requirements.txt](backend/requirements.txt)
- [backend/tests/test_audioop_python313.py](backend/tests/test_audioop_python313.py)
- [backend/tests/test_mlx_smoke.py](backend/tests/test_mlx_smoke.py)
- [backend/voicebox-server.spec](backend/voicebox-server.spec)
- [justfile](justfile)
- [landing/package.json](landing/package.json)
- [package.json](package.json)
- [tauri/package.json](tauri/package.json)
- [tauri/src-tauri/Cargo.toml](tauri/src-tauri/Cargo.toml)
- [tauri/src-tauri/tauri.conf.json](tauri/src-tauri/tauri.conf.json)
- [web/package.json](web/package.json)

</details>



Voicebox is a cross-platform desktop application that integrates a complex Python-based AI backend with a native Rust/Tauri frontend. The build system is designed to handle the challenges of packaging large machine learning dependencies (PyTorch, Transformers, MLX) while maintaining a seamless user experience for updates and installation.

The distribution strategy relies on two primary artifacts:
1.  **The Server Binary**: A standalone Python executable created via PyInstaller.
2.  **The Desktop Bundle**: A native installer (DMG, MSI, AppImage) created by Tauri that embeds the server binary as a sidecar.

### System Architecture Overview

The following diagram illustrates how the build process transforms source code into distributed entities and how those entities map to the codebase.

**Build Artifact Mapping**
```mermaid
graph TD
    subgraph "Source_Space"
        B_SRC["backend/"]
        T_SRC["tauri/src-tauri/"]
        A_SRC["app/"]
    end

    subgraph "Build_Entities"
        PYI["PyInstaller (build_binary.py)"]
        TC["Tauri CLI (tauri build)"]
        BB["scripts/build-server.sh"]
    end

    subgraph "Distribution_Space"
        SB["voicebox-server (Sidecar)"]
        APP["Voicebox.app / .exe"]
        CUDA["CUDA Libs (External)"]
        ROCM["ROCm Libs (External)"]
        MCP["voicebox-mcp (Shim)"]
    end

    B_SRC --> BB
    BB --> PYI
    PYI --> SB
    PYI --> MCP
    
    A_SRC --> TC
    T_SRC --> TC
    SB --> TC
    MCP --> TC
    
    TC --> APP
    PYI -.->|"if --cuda"| CUDA
    PYI -.->|"if --rocm"| ROCM
```
**Sources:** [backend/build_binary.py:25-48](), [.github/workflows/release.yml:126-127]()

---

### PyInstaller Server Binary
The Python backend is packaged into a standalone binary to remove the requirement for a local Python installation on the user's machine. 

*   **Packaging Modes**: The system uses `--onefile` for standard CPU builds to simplify distribution, but switches to `--onedir` for CUDA and ROCm builds to facilitate a split-binary strategy where heavy GPU libraries are managed separately [backend/build_binary.py:47-52]().
*   **Runtime Hooks**: Custom hooks like `pyi_rth_numpy_compat.py` (which fixes ABI mismatches between NumPy 2.x and Torch) and `pyi_rth_torch_compiler_disable.py` (which stubs `torch.compiler.disable` to prevent crashes during module load) are used to patch library behaviors at runtime [backend/build_binary.py:73-80](), [backend/voicebox-server.spec:72-72]().
*   **Hidden Imports**: The build script manually tracks complex dependencies like `spacy_pkuseg`, `lazy_loader` (used by `librosa`), `chatterbox`, and `zipvoice` that standard analysis tools often miss [backend/build_binary.py:154-165](), [backend/voicebox-server.spec:8-61]().
*   **Python 3.13 Compatibility**: The build system explicitly bundles `audioop-lts` on Python 3.13+ to replace the removed `audioop` standard library [backend/requirements.txt:56-56]().
*   **Platform Specifics**: On Apple Silicon, the build includes `mlx`, `mlx_audio`, and `mlx_lm` via `--collect-all` to bundle `.dylib` and `.metallib` files [backend/build_binary.py:218-223]().

For details, see [PyInstaller Server Binary](#6.1).

**Sources:** [backend/build_binary.py:47-80](), [backend/voicebox-server.spec:8-72](), [backend/requirements.txt:56-56]()

---

### GPU Backend Packaging and Runtime Management
To avoid multi-gigabyte installer sizes, Voicebox uses a "thin" server binary for GPU-capable systems. The heavy GPU-specific libraries (NVIDIA CUDA or AMD ROCm) are packaged into separate archives and downloaded on-demand.

*   **Split Strategy**: `scripts/package_cuda.py` identifies NVIDIA-specific DLLs (e.g., `cublas`, `cudnn`) based on `NVIDIA_DLL_PREFIXES` and moves them from the core binary into a `cuda-libs` archive [scripts/package_cuda.py:28-43](), [scripts/package_cuda.py:156-160]().
*   **ROCm Support**: Similar logic applies to AMD GPUs, with the `justfile` detecting Navi 4 or other architectures to select the correct ROCm PyTorch index [justfile:51-60]().
*   **Verification**: The backend uses dedicated services to verify the SHA-256 integrity of downloaded archives before extraction into the `backends/` directory.
*   **UI Integration**: Users can trigger these downloads via the `GpuAcceleration` UI, which monitors progress via dedicated SSE endpoints.

For details, see [GPU Backend Packaging and Runtime Management](#6.2).

**Sources:** [scripts/package_cuda.py:28-43](), [scripts/package_cuda.py:156-160](), [justfile:51-60]()

---

### CI/CD Release Pipeline
Voicebox uses GitHub Actions to automate the creation of signed and notarized releases for macOS (Intel/ARM) and Windows.

*   **Matrix Strategy**: The workflow runs a matrix across `macos-latest` (ARM64/MLX), `macos-15-intel` (x86_64/PyTorch), and `windows-latest` (x86_64/PyTorch) [.github/workflows/release.yml:15-29]().
*   **Dependency Management**: The pipeline handles environment-specific logic, such as installing `torch` with CPU-only indices for Linux runners to save disk space, and `mlx-audio` with `--no-deps` to resolve version conflicts with the transformers cap [.github/workflows/release.yml:76-80](), [.github/workflows/release.yml:89-103]().
*   **Disk Management**: The Ubuntu/Linux runners reclaim ~25 GB of space by pruning unused toolchains to accommodate the large ML dependencies during the build [.github/workflows/release.yml:40-55]().
*   **Signing and Notarization**: macOS builds undergo Apple's official notarization process within the pipeline using imported certificates and API keys [.github/workflows/release.yml:147-162]().

For details, see [CI/CD Release Pipeline](#6.3).

**Sources:** [.github/workflows/release.yml:15-29](), [.github/workflows/release.yml:40-55](), [.github/workflows/release.yml:76-103](), [.github/workflows/release.yml:147-162]()

---

### Docker Deployment
For users who prefer running Voicebox as a headless server or on Linux servers without a GUI, a Docker-based distribution is supported.

*   **Multi-Stage Build**: The process separates frontend compilation from Python environment setup to minimize the final image size.
*   **Headless Usage**: The server can be run as a standalone FastAPI application using `uvicorn` on port 17493, as defined in the development entry points [justfile:133-139]().
*   **GPU Support**: Specific Docker configurations (e.g., `docker-compose.rocm.yml`) are used to pass through hardware acceleration to the container.

For details, see [Docker Deployment](#6.4).

**Sources:** [justfile:133-139](), [package.json:15-15]()

---

### Versioning and Updates
The application uses a unified versioning scheme managed across the monorepo, with independent tracking for GPU library versions.

| File | Role |
| :--- | :--- |
| `tauri/src-tauri/tauri.conf.json` | Version reported to the Tauri auto-updater [tauri/src-tauri/tauri.conf.json:4-4]() |
| `backend/services/cuda.py` | Tracks the independent `CUDA_LIBS_VERSION` (e.g., `cu128-v1`) [backend/services/cuda.py:36-36]() |
| `.bumpversion.cfg` | Orchestrates synchronized version updates across all files [.bumpversion.cfg:1-40]() |

**Sources:** [tauri/src-tauri/tauri.conf.json:4-4](), [backend/services/cuda.py:36-36](), [.bumpversion.cfg:1-40]()

---


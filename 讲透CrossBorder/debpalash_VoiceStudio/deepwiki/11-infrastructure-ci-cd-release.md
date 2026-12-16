<!-- source: DeepWiki mcp.deepwiki.com · repo debpalash/VoiceStudio · page 11 Infrastructure, CI/CD & Release · fetched 2026-11-17 -->

# Infrastructure, CI/CD & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-omnivoice-tts.yml](.github/workflows/build-omnivoice-tts.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/electron-build.yml](.github/workflows/electron-build.yml)
- [.github/workflows/electron-release.yml](.github/workflows/electron-release.yml)
- [backend/engines/omnivoice_gguf/README.md](backend/engines/omnivoice_gguf/README.md)
- [backend/engines/omnivoice_gguf/__init__.py](backend/engines/omnivoice_gguf/__init__.py)
- [backend/engines/omnivoice_gguf/hardware_probe.py](backend/engines/omnivoice_gguf/hardware_probe.py)
- [backend/engines/omnivoice_gguf/quant_map.json](backend/engines/omnivoice_gguf/quant_map.json)
- [bin/README.md](bin/README.md)
- [docs/RELEASING.md](docs/RELEASING.md)
- [docs/adr/SPIKE-01-gguf-research.md](docs/adr/SPIKE-01-gguf-research.md)
- [docs/adr/SPIKE-01-gguf.md](docs/adr/SPIKE-01-gguf.md)
- [docs/engines/omnivoice-gguf.md](docs/engines/omnivoice-gguf.md)
- [docs/install/script.md](docs/install/script.md)
- [electron/electron-builder.config.mjs](electron/electron-builder.config.mjs)
- [electron/tests/powershell-installer.ps1](electron/tests/powershell-installer.ps1)
- [scripts/build-omnivoice-tts.sh](scripts/build-omnivoice-tts.sh)
- [scripts/check_electron_release_assets.py](scripts/check_electron_release_assets.py)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/prepare_electron_release.py](scripts/prepare_electron_release.py)
- [tests/test_electron_rehearsal_runtime.py](tests/test_electron_rehearsal_runtime.py)
- [tests/test_electron_release_assets.py](tests/test_electron_release_assets.py)
- [tests/test_electron_transition.py](tests/test_electron_transition.py)
- [tests/test_gguf_source_build_runtime_1348.py](tests/test_gguf_source_build_runtime_1348.py)

</details>



This section provides a technical overview of the VoiceStudio build, test, and release infrastructure. The system is designed to maintain high quality across multiple desktop platforms (macOS ARM/Intel, Windows, Linux) and headless Docker environments while ensuring a reliable and smooth "first-run that actually works" experience [CLAUDE.md:8-10]().

---

## System Overview

The VoiceStudio infrastructure connects source code to user-ready artifacts through a structured multi-stage pipeline:

- **Backend Freezing:** The Python backend is packaged using PyInstaller into a standalone executable [backend.spec:1-7]().
- **Frontend:** Bundled into an Electron desktop shell with React renderer and Rust native helpers, coordinated through `electron-builder` [electron/electron-builder.config.mjs:1-139]().
- **Release Channels:** Stable releases are tagged and published as multi-platform installers, while preview builds track the `main` branch.
- **Docker Images:** Headless deployment images are provided supporting CPU, NVIDIA CUDA, and AMD ROCm hardware profiles, optimized via multi-stage Docker builds [deploy/Dockerfile]().

### Infrastructure Entity Map

This diagram bridges high-level infrastructure components and their respective code entities, enabling easy lookup for developers:

```mermaid
graph TD
    subgraph "CI & Quality"
        CI_WORKFLOW[".github/workflows/ci.yml"]
        PYTEST["pytest tests/"]
        VITEST["bun run test (frontend)"]
        ELECTRON_SMOKE["electron/tests/packaged-smoke.mjs"]
    end

    subgraph "Release & Packaging"
        ELECTRON_RELEASE[".github/workflows/electron-release.yml"]
        PYINSTALLER["backend.spec"]
        ELECTRON_BUILDER_CONFIG["electron/electron-builder.config.mjs"]
        INSTALL_SCRIPTS["scripts/install.sh / install.ps1"]
    end

    subgraph "Docker Deployment"
        DOCKER_RELEASE[".github/workflows/docker.yml"]
        DOCKERFILE["deploy/Dockerfile"]
        DOCKER_COMPOSE["deploy/docker-compose.yml"]
    end

    CI_WORKFLOW --> PYTEST
    CI_WORKFLOW --> VITEST
    CI_WORKFLOW --> ELECTRON_SMOKE

    ELECTRON_RELEASE --> PYINSTALLER
    ELECTRON_RELEASE --> ELECTRON_BUILDER_CONFIG
    ELECTRON_RELEASE --> INSTALL_SCRIPTS

    DOCKER_RELEASE --> DOCKERFILE
    DOCKER_RELEASE --> DOCKER_COMPOSE
```

**Sources:**  
[.github/workflows/ci.yml:1-162](), [.github/workflows/electron-release.yml:1-157](), [backend.spec:1-7](), [electron/electron-builder.config.mjs:1-139](), [scripts/install.ps1:1-115](), [deploy/Dockerfile](), [.github/workflows/docker.yml]() 

---

## CI Pipeline & Testing Overview

Every Pull Request to `main` is gated by an extensive Continuous Integration (CI) pipeline defined in `.github/workflows/ci.yml`. It covers backend API, frontend unit and smoke tests, and power shell installer validation. Key highlights:

- **Backend Testing:**  
  Uses `pytest` with dependencies installed via `uv` package manager. The environment variable `HF_HUB_OFFLINE=1` prevents silent model downloads during test runs, ensuring hermetic execution [`.github/workflows/ci.yml`:72-125]().

- **Frontend Testing:**  
  Uses `bun` and `Vitest` to run unit tests on React and frontend modules. Smoke tests launch the Electron packaged app to verify that the production build mounts in the DOM and displays the expected elements, catching regressions like "blank screens" early [`.github/workflows/ci.yml`:142-165]().

- **Shell Installer Tests:**  
  PowerShell scripts (`electron/tests/powershell-installer.ps1`) mock download and build flows to verify Windows installer integrity without launching actual setups [electron/tests/powershell-installer.ps1:1-123]().

- **Drift & Security Checks:**  
  Automated `docs-drift` tests reconcile installation docs (`scripts/install.sh`) with actual scripts and binaries to prevent user-facing drift. Gitleaks and CLA checks enforce contributor compliance [`.github/workflows/ci.yml`:36-60]().

For full technical details, see the child page [CI Pipeline & Testing Strategy](#11.1).

**Sources:**  
[.github/workflows/ci.yml:36-165](), [electron/tests/powershell-installer.ps1:1-123]()  

---

## Desktop Release Pipeline Summary

The release pipeline is orchestrated through `.github/workflows/electron-release.yml` and produces multi-platform installers for macOS (arm64 and x64), Windows (x64 and arm64 experimental), and Linux x64.

- **Versioning Single Source of Truth (SSOT):**  
  The root `package.json` defines the app version which electron-builder consumes. Backend version mirrors and metadata keep all components aligned. Manual version bumps are gatekept to prevent drift [docs/RELEASING.md:30-44]().

- **Build Steps:**  
  Electron shell and native helpers are compiled with pinned rust toolchain targets matching their platforms; `bun` builds frontend assets; native dependencies for Linux are installed on runners [`.github/workflows/electron-build.yml:1-148`](), [electron/electron-builder.config.mjs:1-139]().

- **Signing and Notarization:**  
  macOS and Windows installers are signed using stored credentials (certificate links and passwords in GitHub secrets). macOS builds are notarized and stapled before upload. A strict gate verifies that only the repo owner can opt-out of signing [docs/RELEASING.md:6-28](), [.github/workflows/electron-release.yml:40-150]().

- **Release Validation:**  
  After uploading, a Python script (`scripts/check_electron_release_assets.py`) validates that all platform-specific manifests and installers are present, correctly sized, and properly signed to avoid broken update channels [scripts/check_electron_release_assets.py:1-148]().

- **Packaging:**  
  The PyInstaller frozen Python backend is included as a resource. The Linux AppImage uses a custom `AppRun` script that detects host WebKitGTK versions and applies compatibility fixups [frontend/src-tauri/appimage/AppRun:4-16]().

- **Installers and Uninstallers:**  
  Official install scripts (`scripts/install.sh` for Unix, `install.ps1` for Windows) manage installations, including fallbacks on ARM64 Windows devices and preserve user data on uninstall [scripts/install.ps1:1-115](), [docs/install/script.md:1-137]().

For detailed technicalities, see [Desktop Release Pipeline](#11.2).

**Sources:**  
[.github/workflows/electron-release.yml:1-157](), [.github/workflows/electron-build.yml:1-147](), [docs/RELEASING.md:1-132](), [scripts/check_electron_release_assets.py:1-148](), [scripts/install.ps1:1-115]()

---

## Docker & Headless Deployment

VoiceStudio offers official Docker images optimized for different compute hardware supporting CPU-only, NVIDIA CUDA GPUs, and AMD ROCm GPUs:

- **Multi-Stage Dockerfile:**  
  The `deploy/Dockerfile` builds frontend assets and backend dependencies separately to produce minimal runtime images. This improves caching and reduces image size [deploy/Dockerfile]().

- **Profiles & Variants:**  
  Docker Compose files define profiles for GPU types (`cpu`, `gpu`, and `rocm`) to facilitate selective deployment and environment setup [deploy/docker-compose.yml]().

- **Torch Version Pinning:**  
  The images pin PyTorch and related dependencies to specific compatible versions for stability across GPU architectures [docs/install/docker.md:143-146]().

- **Server Mode:**  
  When running in server mode (`OMNIVOICE_SERVER_MODE=1`), security gate checks are relaxed to allow UI access from other machines on the network, which is often necessary inside Docker containers [docs/install/docker.md:143-146]().

- **Publishing:**  
  Docker images are published to GitHub Container Registry (GHCR) and mirrored on Docker Hub with tags matching application versions and hardware variants [.github/workflows/docker.yml]().

For a full description, see [Docker & Headless Deployment](#11.3).

**Sources:**  
[deploy/Dockerfile](), [deploy/docker-compose.yml](), [.github/workflows/docker.yml](), [docs/install/docker.md:143-146]()

---

## Scripts, Tools & Analytics

VoiceStudio's `scripts/` directory contains tooling to support automation, release preparation, and developer productivity:

- **Setup & Build Scripts:**  
  Scripts like `setup.py`, `dev-backend.mjs`, and `build-omnivoice-tts.sh` provide local development environment provisioning, native runtime building, and model compilation automation.

- **Release Prep:**  
  Automation scripts verify changelog style, contributor license agreements, and generate prepared release notes [scripts/prepare_electron_release.py]().

- **Agents & Skills:**  
  Custom agent scripts in `.claude` and `.agents` extend the interaction model with additional capabilities.

- **Bundled Binaries:**  
  The `bin/` directory includes prebuilt runtime binaries including the OmniVoice GGUF binary built separately by dedicated workflows.

- **Logging Utilities and Analytics:**  
  Logging_utils help maintain consistent runtime logging; opt-in PostHog analytics track lifecycle events in a privacy-conscious manner [docs/RELEASING.md:18-21]().

For more, see the detailed Scripts, Tooling & Analytics page [Scripts, Tooling & Analytics](#11.4).

---

## Hardware Compatibility Gating

Hardware capability detection is centralized in the module responsible for probing GPU and CPU features, which informs routing and model loading decisions:

```mermaid
graph LR
    subgraph "Hardware Detection"
        DEVICE_PROBE["backend/core/device_caps.py"]
        CUDA_CHECK["cuda_build_covers()"]
        ROCM_OVERRIDES["ROCM_GFX_OVERRIDES"]
    end

    subgraph "Engine Routing & Loading"
        ENGINE_ROUTER["backend/core/engine_routing.py"]
        MODEL_MANAGER["backend/services/model_manager.py"]
    end

    DEVICE_PROBE -->|Host capabilities| ENGINE_ROUTER
    DEVICE_PROBE -->|Compute Capability / VRAM| MODEL_MANAGER
    CUDA_CHECK --> DEVICE_PROBE
    ROCM_OVERRIDES --> DEVICE_PROBE
```

This ensures that the GPU is only utilized if it is supported by the installed version of PyTorch and hardware capabilities match, preventing kernel launch failures and runtime crashes [backend/core/device_caps.py:118-135](), [backend/core/device_caps.py:57-79]().

---

# Summary

VoiceStudio’s build, test, and release infrastructure is designed for platform consistency, strict gating, and deployment flexibility. It spans:

- Thorough CI for code quality and cross-platform correctness.
- Multi-platform Electron desktop packaging with signing and notarization.
- Dedicated Docker builds for headless environments supporting complex hardware variants.
- Installer scripting supporting automated installs and uninstalls on Windows, macOS, and Linux.
- Automated release validation to ensure seamless updater experience.
- Hardware-aware backend routing for robust performance.

For detailed technical guidance, see the linked child pages:

- [CI Pipeline & Testing Strategy](#11.1)  
- [Desktop Release Pipeline](#11.2)  
- [Docker & Headless Deployment](#11.3)  
- [Scripts, Tooling & Analytics](#11.4)  

**Sources:**  
[.github/workflows/ci.yml:1-162](), [.github/workflows/electron-release.yml:1-157](), [.github/workflows/electron-build.yml:1-147](), [docs/RELEASING.md:1-132](), [scripts/install.ps1:1-115](), [electron/electron-builder.config.mjs:1-139](), [scripts/check_electron_release_assets.py:1-148](), [deploy/Dockerfile](), [.github/workflows/docker.yml](), [electron/tests/powershell-installer.ps1:1-123](), [backend/core/device_caps.py:1-135]()

---


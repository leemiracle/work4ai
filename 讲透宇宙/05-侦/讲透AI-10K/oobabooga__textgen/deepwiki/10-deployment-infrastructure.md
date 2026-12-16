<!-- source: DeepWiki mcp.deepwiki.com · repo oobabooga/textgen · page 10 Deployment & Infrastructure · fetched 2026-11-19 -->

# Deployment & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-portable-release-cuda.yml](.github/workflows/build-portable-release-cuda.yml)
- [.github/workflows/build-portable-release-rocm.yml](.github/workflows/build-portable-release-rocm.yml)
- [.github/workflows/build-portable-release-vulkan.yml](.github/workflows/build-portable-release-vulkan.yml)
- [.github/workflows/build-portable-release.yml](.github/workflows/build-portable-release.yml)
- [cmd_linux.sh](cmd_linux.sh)
- [cmd_macos.sh](cmd_macos.sh)
- [cmd_windows.bat](cmd_windows.bat)
- [docker/amd/Dockerfile](docker/amd/Dockerfile)
- [docker/cpu/Dockerfile](docker/cpu/Dockerfile)
- [docker/intel/Dockerfile](docker/intel/Dockerfile)
- [docker/nvidia/Dockerfile](docker/nvidia/Dockerfile)
- [start_linux.sh](start_linux.sh)
- [start_macos.sh](start_macos.sh)
- [start_windows.bat](start_windows.bat)

</details>



The `text-generation-webui` project provides a robust infrastructure designed for cross-platform portability and ease of use. The deployment system is built around three primary pillars: a "One-Click" installer for local environments, Docker containers for isolated or server-side deployment, and a CI/CD pipeline that generates pre-compiled "portable" releases for various hardware backends.

### Deployment Architecture Overview

The following diagram illustrates the relationship between the entry point scripts, the installation environment, and the underlying hardware-specific requirements.

**Installation & Execution Flow**
```mermaid
graph TD
    subgraph "Entry Points"
        WIN["start_windows.bat"]
        LIN["start_linux.sh"]
        MAC["start_macos.sh"]
    end

    subgraph "Environment Management"
        PORT["portable_env"]
        CONDA["installer_files/env (Conda)"]
        ONE_CLICK["one_click.py"]
    end

    subgraph "Backend Requirements"
        CUDA["requirements/portable/requirements.txt"]
        ROCM["requirements/portable/requirements_amd.txt"]
        VULKAN["requirements/portable/requirements_vulkan.txt"]
        CPU["requirements/portable/requirements_cpu_only.txt"]
    end

    WIN -->|Checks for| PORT
    LIN -->|Checks for| PORT
    MAC -->|Checks for| PORT

    WIN -->|If no portable, init| CONDA
    LIN -->|If no portable, init| CONDA
    MAC -->|If no portable, init| CONDA

    CONDA -->|Calls| ONE_CLICK
    ONE_CLICK -->|Installs| CUDA
    ONE_CLICK -->|Installs| ROCM
    ONE_CLICK -->|Installs| VULKAN
    ONE_CLICK -->|Installs| CPU

    PORT -->|Launches| SERVER["server.py --portable"]
```
Sources: [start_windows.bat:12-16](), [start_linux.sh:10-14](), [start_macos.sh:10-14](), [start_windows.bat:103-103](), [.github/workflows/build-portable-release-cuda.yml:140-144]()

---

### One-Click Installer & Launch Scripts
The primary method for end-users to deploy the application is through the platform-specific launch scripts. These scripts perform environment isolation by unsetting global Python variables [start_windows.bat:4-8]() and managing a localized Miniforge/Conda installation within the `installer_files` directory [start_windows.bat:37-39]().

If a `portable_env` directory is detected, the scripts bypass the standard Conda logic and execute the server in a fully self-contained mode [start_linux.sh:11-14](). For manual environment management, `cmd_windows.bat`, `cmd_linux.sh`, and `cmd_macos.sh` provide a shell pre-configured with the internal environment's paths and variables [cmd_windows.bat:28-32]().

For details, see [One-Click Installer & Launch Scripts](#10.1).

### Docker Deployment
The codebase includes Docker support for various hardware accelerators, including NVIDIA (CUDA), AMD (ROCm), Intel (OneAPI), and CPU-only configurations. The Dockerfiles leverage the existing `start_linux.sh` logic to perform internal installation while exposing the necessary ports for the Gradio UI and the OpenAI-compatible API [docker/nvidia/Dockerfile:16-20]().

**Docker Entity Mapping**
```mermaid
graph LR
    subgraph "Docker Space"
        D_NV["docker/nvidia/Dockerfile"]
        D_AMD["docker/amd/Dockerfile"]
        D_INTEL["docker/intel/Dockerfile"]
        D_CPU["docker/cpu/Dockerfile"]
    end

    subgraph "Script Space"
        SL["start_linux.sh"]
        OC["one_click.py"]
    end

    D_NV -->|RUN| SL
    D_AMD -->|RUN| SL
    D_INTEL -->|RUN| SL
    D_CPU -->|RUN| SL
    SL -->|Executes| OC
```
Sources: [docker/nvidia/Dockerfile:16-16](), [docker/intel/Dockerfile:15-15](), [start_linux.sh:77-77]()

For details, see [Docker Deployment](#10.2).

### Dependency Management & Requirements
Dependencies are strictly managed through the `requirements/` directory, which differentiates between standard installations and "portable" builds. The system branches requirements based on hardware:
*   **CUDA:** Uses `requirements.txt` or `requirements_cuda131.txt` [.github/workflows/build-portable-release-cuda.yml:141-143]().
*   **ROCm:** Uses `requirements_amd.txt` [.github/workflows/build-portable-release-rocm.yml:137-137]().
*   **Vulkan:** Uses `requirements_vulkan.txt` [.github/workflows/build-portable-release-vulkan.yml:137-137]().
*   **Apple Silicon/Intel:** Uses `requirements_apple_silicon.txt` or `requirements_apple_intel.txt` [.github/workflows/build-portable-release.yml:157-159]().

For details, see [Dependency Management & Requirements](#10.3).

### CI/CD & GitHub Workflows
The project utilizes GitHub Actions to automate the creation of portable releases. These workflows define a build matrix covering Windows, Linux, and macOS [.github/workflows/build-portable-release.yml:59-62](). The build process involves:
1.  Downloading a standalone Python distribution via `python-build-standalone` [.github/workflows/build-portable-release-cuda.yml:119-126]().
2.  Installing targeted requirements into a `portable_env` [.github/workflows/build-portable-release-cuda.yml:148-148]().
3.  Stripping unnecessary files (e.g., `.git`, `docker`, `requirements/`) to reduce package size [.github/workflows/build-portable-release-cuda.yml:151-151]().
4.  Archiving the result for distribution as a GitHub Release [.github/workflows/build-portable-release-cuda.yml:165-172]().

For details, see [CI/CD & GitHub Workflows](#10.4).

---

### Child Pages
*   [One-Click Installer & Launch Scripts](#10.1)
*   [Docker Deployment](#10.2)
*   [Dependency Management & Requirements](#10.3)
*   [CI/CD & GitHub Workflows](#10.4)

---


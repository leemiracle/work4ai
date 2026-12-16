<!-- source: DeepWiki mcp.deepwiki.com · repo carla-simulator/carla · page 2 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMake/Toolchain.cmake](CMake/Toolchain.cmake)
- [CMakePresets.json](CMakePresets.json)
- [CarlaSetup.bat](CarlaSetup.bat)
- [CarlaSetup.sh](CarlaSetup.sh)
- [Docs/adv_recorder.md](Docs/adv_recorder.md)
- [Docs/adv_rendering_options.md](Docs/adv_rendering_options.md)
- [Docs/adv_synchrony_timestep.md](Docs/adv_synchrony_timestep.md)
- [Docs/adv_traffic_manager.md](Docs/adv_traffic_manager.md)
- [Docs/build_carla.md](Docs/build_carla.md)
- [Docs/build_devcontainer.md](Docs/build_devcontainer.md)
- [Docs/build_docker.md](Docs/build_docker.md)
- [Docs/build_linux_ue5.md](Docs/build_linux_ue5.md)
- [Docs/build_windows_ue5.md](Docs/build_windows_ue5.md)
- [Docs/camera_postprocess_presets.md](Docs/camera_postprocess_presets.md)
- [Docs/img/map_customization/BP_Weather.jpg](Docs/img/map_customization/BP_Weather.jpg)
- [Docs/img/vehicle_telemetry.png](Docs/img/vehicle_telemetry.png)
- [Docs/ros_documentation.md](Docs/ros_documentation.md)
- [Docs/start_quickstart.md](Docs/start_quickstart.md)
- [Docs/tuto_D_contribute_assets.md](Docs/tuto_D_contribute_assets.md)
- [Docs/tuto_G_control_vehicle_physics.md](Docs/tuto_G_control_vehicle_physics.md)
- [README.md](README.md)
- [Util/Docker/.gitignore](Util/Docker/.gitignore)
- [Util/Docker/Base.Dockerfile](Util/Docker/Base.Dockerfile)
- [Util/Docker/Development.Dockerfile](Util/Docker/Development.Dockerfile)
- [Util/Docker/build.sh](Util/Docker/build.sh)
- [Util/Docker/run.sh](Util/Docker/run.sh)
- [Util/SetupUtils/InstallPrerequisites.bat](Util/SetupUtils/InstallPrerequisites.bat)
- [Util/SetupUtils/InstallPrerequisites.sh](Util/SetupUtils/InstallPrerequisites.sh)

</details>



This document provides comprehensive instructions for installing and setting up CARLA Simulator from source on Linux and Windows platforms. It covers system requirements, prerequisites, environment configuration, build processes, and common setup workflows.

For information about the CMake build system architecture and build targets, see [CMake Build System](#2.3). For building from source after initial setup, see [Building from Source](#2.2).

---

## System Requirements

CARLA Simulator built on Unreal Engine 5.5 has specific minimum hardware and software requirements that must be met for successful installation and operation.

### Minimum Hardware Requirements

| Component | Requirement |
|-----------|-------------|
| **CPU** | Intel i7 gen 9-11 / Intel i9 gen 9-11 / AMD Ryzen 7 / AMD Ryzen 9 |
| **RAM** | 32 GB minimum |
| **GPU** | NVIDIA RTX 3070/3080/3090/4090 or better |
| **VRAM** | 16 GB minimum |
| **Disk Space** | 130 GB+ (Packaged) / 225 GB+ (Source Build) |

### Operating System Requirements

| Platform | Version | Notes |
|----------|---------|-------|
| **Linux** | Ubuntu 22.04 | Earlier versions not supported |
| **Windows** | Windows 11 | Windows 10 and earlier not supported; Developer Mode must be enabled |

**Important Constraints:**
- CARLA cannot be built on external disks due to OS permission limitations [Docs/build_linux_ue5.md:65-65]().
- Windows Developer Mode must be active for successful builds [Docs/build_windows_ue5.md:31-31]().
- NVIDIA drivers version **550+ (Linux)** or **560+ (Windows)** are required [Docs/start_quickstart.md:19-19]().

Sources: [README.md:22-31](), [Docs/build_windows_ue5.md:31-32](), [Docs/build_linux_ue5.md:3-4](), [Docs/start_quickstart.md:16-20]()

---

## Prerequisites and Dependencies

### Overview of Required Software

```mermaid
graph TB
    subgraph "Core Build Tools"
        CMake["CMake 3.28+"]
        Ninja["Ninja Build System"]
        Git["Git + Git LFS"]
    end
    
    subgraph "Compilers and SDKs"
        VS["Visual Studio 2022<br/>(Windows only)"]
        Clang["Clang/LLVM<br/>(from UE5 sysroot)"]
    end
    
    subgraph "Runtime Dependencies"
        Python["Python 3.8/3.9/3.10"]
        UE5["Unreal Engine 5.5<br/>(CARLA fork)"]
        Content["Content Assets<br/>(Bitbucket ue5-dev)"]
    end
    
    subgraph "Platform Libraries"
        VulkanLib["libvulkan1"]
        PNGLib["libpng-dev"]
        TIFFLib["libtiff5-dev"]
        XMLLib["libxml2-dev"]
    end
    
    CMake --> Ninja
    Ninja --> VS
    Ninja --> Clang
    Python --> Content
    UE5 --> Content
    Git --> UE5
    Git --> Content
    
    VulkanLib --> UE5
    PNGLib --> UE5
    TIFFLib --> UE5
    XMLLib --> UE5
```

### Linux Prerequisites

The `InstallPrerequisites.sh` script installs all required packages on Ubuntu 22.04:

**System Packages** (via apt-get):
- `build-essential`, `make`, `ninja-build` [Util/SetupUtils/InstallPrerequisites.sh:34-36]()
- `libvulkan1`, `libpng-dev`, `libtiff5-dev`, `libjpeg-dev` [Util/SetupUtils/InstallPrerequisites.sh:37-40]()
- `libxml2-dev`, `git`, `git-lfs` [Util/SetupUtils/InstallPrerequisites.sh:46-48]()
- `libnss3-dev`, `libatk-bridge2.0-dev`, `libxkbcommon-dev` [Util/SetupUtils/InstallPrerequisites.sh:49-51]()
- `python3`, `python3-dev`, `python3-pip` [Util/SetupUtils/InstallPrerequisites.sh:58-60]()

**CMake Installation:**
The script checks for CMake >= 3.28.0 and downloads CMake 3.28.3 if not found [Util/SetupUtils/InstallPrerequisites.sh:94-100]().

Sources: [Util/SetupUtils/InstallPrerequisites.sh:33-109]()

### Windows Prerequisites

The `InstallPrerequisites.bat` script handles Windows-specific setup:

**Visual Studio 2022:**
Requires VS 2022 with C++ Desktop Development and Game Development workloads [Util/SetupUtils/InstallPrerequisites.bat:9-21]().

**Python:**
CARLA supports Python 3.8, 3.9, and 3.10 on Windows [Docs/build_windows_ue5.md:25-25]().

Sources: [Util/SetupUtils/InstallPrerequisites.bat:9-108](), [Docs/build_windows_ue5.md:25-25]()

---

## Environment Configuration

### Critical Environment Variables

CARLA requires specific environment variables to locate dependencies:

| Variable | Purpose | Set By |
|----------|---------|--------|
| `CARLA_UNREAL_ENGINE_PATH` | Location of CARLA's UE5 fork | `CarlaSetup.sh/bat` [CarlaSetup.sh:115-116]() |
| `GIT_LOCAL_CREDENTIALS` | GitHub credentials for unattended setup | User [CarlaSetup.sh:110-110]() |

**Linux Example** (.bashrc):
```bash
export CARLA_UNREAL_ENGINE_PATH=/home/user/UnrealEngine5_carla
export GIT_LOCAL_CREDENTIALS=username@github_token
```

Sources: [CarlaSetup.sh:110-116](), [CarlaSetup.bat:112-113]()

### Toolchain Configuration

```mermaid
graph LR
    subgraph "CMake Toolchain Resolution"
        EnvVar["$CARLA_UNREAL_ENGINE_PATH"]
        Fallback["$UE_ROOT"]
        CMakeVar["CARLA_UNREAL_ENGINE_PATH<br/>(CMake variable)"]
        
        EnvVar --> Toolchain
        Fallback --> Toolchain
        CMakeVar --> Toolchain
    end
    
    Toolchain["CMake/Toolchain.cmake"]
    
    subgraph "Derived Paths"
        Sysroot["UE_SYSROOT<br/>(Clang toolchain)"]
        ThirdParty["UE_THIRD_PARTY<br/>(Engine/Source/ThirdParty)"]
    end
    
    Toolchain --> Sysroot
    Toolchain --> ThirdParty
```

Sources: [CMake/Toolchain.cmake:13-26]()

---

## Setup Workflow

### Automated Setup Process

The setup scripts automate content cloning, Unreal Engine installation, and CARLA compilation.

```mermaid
flowchart TD
    Start["Run CarlaSetup.sh/bat"]
    Prereq["Install Prerequisites<br/>InstallPrerequisites.*"]
    CloneContent["Clone CARLA Content<br/>bitbucket.org/carla-simulator/carla-content.git"]
    CloneUE5["Clone UE5 Fork<br/>github.com/CarlaUnreal/UnrealEngine.git"]
    BuildUE5["Build UE5 Engine<br/>Setup.sh/bat & GenerateProjectFiles.sh/bat"]
    BuildCarla["Build CARLA & Python API<br/>cmake --build Build"]
    
    Start --> Prereq
    Prereq --> CloneContent
    CloneContent --> CloneUE5
    CloneUE5 --> BuildUE5
    BuildUE5 --> BuildCarla
```

Sources: [CarlaSetup.sh:1-148](), [CarlaSetup.bat:1-148]()

---

## Build Presets

CARLA uses CMake presets for standardized configurations [CMakePresets.json:9-48]().

| Preset | Build Type | Purpose |
|--------|------------|---------|
| `Debug` | Debug | Full debug symbols, no optimization [CMakePresets.json:40-47]() |
| `Development` | RelWithDebInfo | Optimized with symbols [CMakePresets.json:23-30]() |
| `Release` | Release | Maximum optimization [CMakePresets.json:32-38]() |

**Usage:**
```bash
cmake --preset Linux-Development
cmake --build Build/Linux-Development --target launch
```

Sources: [CMakePresets.json:1-49](), [Docs/build_linux_ue5.md:137-152]()

---

## Troubleshooting

- **UE5 Access:** You must link your GitHub account to Epic Games to clone the UE5 repository [README.md:90-91]().
- **External Disks:** Build will fail on external disks due to lack of execution permissions [Docs/build_linux_ue5.md:65-65]().
- **Python Version:** Use `--python-root` if targeting a specific virtual environment [CarlaSetup.sh:103-104]().

Sources: [README.md:90-104](), [Docs/build_linux_ue5.md:65-65]()

---


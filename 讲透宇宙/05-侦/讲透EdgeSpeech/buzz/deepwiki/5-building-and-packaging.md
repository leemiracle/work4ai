<!-- source: DeepWiki mcp.deepwiki.com · repo chidiwilliams/buzz · page 5 Building and Packaging · fetched 2026-11-25 -->

# Building and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [Buzz.spec](Buzz.spec)
- [Makefile](Makefile)
- [buzz/__version__.py](buzz/__version__.py)
- [main.py](main.py)
- [pyproject.toml](pyproject.toml)

</details>



This page documents the build system and distribution strategy for Buzz. It covers how the application is compiled from source, bundled into standalone executables, and deployed via CI/CD. Buzz employs a hybrid build approach to manage its Python core and high-performance C++ transcription backends.

## Overview

Buzz's build system is designed to produce high-performance binaries while maintaining a cross-platform Python codebase. The process involves compiling native whisper.cpp libraries with hardware acceleration (CUDA, Vulkan, CoreML), bundling them with a Python runtime via PyInstaller, and creating platform-specific installers.

### Build System Architecture

```mermaid
flowchart TD
    subgraph "Source Space"
        [main.py] --> [buzz/buzz.py]
        [pyproject.toml]
        [whisper.cpp/]
        [Buzz.spec]
    end

    subgraph "Build Phase"
        [uv] -- "syncs" --> Deps["Python Dependencies"]
        [cmake] -- "compiles" --> [buzz/whisper_cpp/]
        [polib] -- "compiles" --> [buzz/locale/]
    end

    subgraph "Bundling Phase"
        [pyinstaller] -- "uses" --> [Buzz.spec]
        [Buzz.spec] -- "collects" --> [main.py]
        [Buzz.spec] -- "collects" --> [buzz/whisper_cpp/]
        [Buzz.spec] -- "collects" --> Deps
    end

    subgraph "Packaging Phase"
        [PyInstaller Output] --> [installer.iss] -- "Windows" --> WinExe["Buzz-x.x.x.exe"]
        [PyInstaller Output] -- "macOS" --> [create-dmg] --> MacDMG["Buzz-x.x.x.dmg"]
        [PyInstaller Output] -- "Linux" --> [fpm] --> AppImage["Buzz.AppImage"]
    end
```
Sources: [pyproject.toml:1-115](), [Makefile:1-114](), [Buzz.spec:1-162](), [main.py:1-4]()

## Dependencies Management

Buzz uses the `uv` package manager to manage Python dependencies and environment isolation. The `pyproject.toml` file defines complex version pinning and platform-specific markers to ensure compatibility with various hardware accelerators like NVIDIA GPUs (CUDA 12.9) and Apple Silicon (CoreML).

For details, see [Dependencies Management](#5.1).

| Component | Role | Source |
|-----------|------|--------|
| `uv` | Fast dependency resolution and lockfile management | [pyproject.toml:117-154]() |
| `torch` | Deep learning backend, pinned for CUDA/CPU compatibility | [pyproject.toml:36-46]() |
| `whisper.cpp` | Native C++ port of Whisper, included as a submodule | [Makefile:60-113]() |

Sources: [pyproject.toml:1-154](), [Makefile:43-48]()

## Build System

The build system is orchestrated via a `Makefile` that handles everything from compiling C++ code to generating translation binaries. The final bundling is performed by `pyinstaller` using a detailed `Buzz.spec` configuration that ensures all native libraries (like `libwhisper.so` or `ffmpeg`) are correctly mapped into the application bundle.

For details, see [Build System](#5.2).

```mermaid
flowchart LR
    subgraph "Native Compilation (Makefile)"
        direction TB
        C1["cmake -DGGML_VULKAN=1"] --> WinLinux["Windows/Linux Vulkan Binaries"]
        C2["cmake -DWHISPER_COREML=1"] --> MacARM["macOS ARM CoreML Binaries"]
    end

    subgraph "PyInstaller Bundling (Buzz.spec)"
        direction TB
        B1["Analysis class"] -- "collects" --> B2["Binaries & Datas"]
        B2 -- "includes" --> B3["buzz/whisper_cpp/*"]
        B2 -- "includes" --> B4["ffmpeg/ffprobe"]
    end

    WinLinux --> B3
    MacARM --> B3
```
Sources: [Makefile:60-113](), [Buzz.spec:103-132](), [Buzz.spec:84-96]()

## CI/CD Pipeline

Buzz utilizes GitHub Actions to automate testing and building across a matrix of five platforms: Windows, macOS (Intel & ARM), and Ubuntu. The pipeline handles complex environment setups, including installing the Vulkan SDK and specific Xcode versions, before running the `Makefile` targets to produce release artifacts.

For details, see [CI/CD Pipeline](#5.3).

- **Triggers**: Pushes to `main` and version tags (`*`). [ .github/workflows/ci.yml:2-8]()
- **Matrix Strategy**: Covers `macos-15-intel`, `macos-latest`, `windows-latest`, and `ubuntu-latest`. [ .github/workflows/ci.yml:104-109]()
- **Hardware Support**: Explicit steps to install Vulkan SDK for Linux/Windows builds. [ .github/workflows/ci.yml:127-133]()

Sources: [.github/workflows/ci.yml:1-216]()

## Distribution Packages

Buzz is distributed through four primary channels to reach users on different platforms. Each channel has a specific build process defined in the `Makefile` or CI workflows.

For details, see [Distribution Packages](#5.4).

| Channel | Format | Build Tool | Target |
|---------|--------|------------|--------|
| **macOS** | DMG | `create-dmg` | `make dmg_mac` [Makefile:119-134]() |
| **Windows** | EXE | `Inno Setup (iscc)` | `make bundle_windows` [Makefile:8-12]() |
| **Linux** | AppImage/Snap | `fpm` / `build-appimage.sh` | `make bundle_appimage` [Makefile:18-19]() |
| **Python** | Wheel | `hatchling` | `pyproject.toml` [pyproject.toml:183-185]() |

Sources: [Makefile:1-158](), [pyproject.toml:169-185](), [.github/workflows/ci.yml:202-205]()

---


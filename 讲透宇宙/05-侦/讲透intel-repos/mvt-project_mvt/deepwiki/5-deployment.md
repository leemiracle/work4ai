<!-- source: DeepWiki mcp.deepwiki.com · repo mvt-project/mvt · page 5 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Dockerfile.android](Dockerfile.android)
- [Dockerfile.ios](Dockerfile.ios)
- [docs/command_completion.md](docs/command_completion.md)
- [docs/index.md](docs/index.md)
- [docs/install.md](docs/install.md)
- [docs/introduction.md](docs/introduction.md)
- [docs/iocs.md](docs/iocs.md)
- [src/mvt/common/completion.py](src/mvt/common/completion.py)
- [tests/test_completion.py](tests/test_completion.py)

</details>



This page provides an overview of Mobile Verification Toolkit (MVT) deployment options, including native installation via `pip` or `pipx`, containerized execution through Docker, and system requirements for iOS and Android analysis workflows. 

As a parent page, this section outlines the high-level deployment architecture and options. For detailed implementation steps, platform-specific package lists, and configuration guides, refer to the child pages linked below.

Sources: [docs/install.md:1-5](), [Dockerfile:1-5]()

## 5.1 Installation

Native installation allows running MVT directly on host operating systems such as Linux and macOS, or via Windows Subsystem for Linux (WSL). MVT requires Python 3.6+ (with Python 3.10+ recommended) and leverages packaging tools like `pipx` or virtual environments (`venv`) to isolate dependencies [docs/install.md:3-30]().

When deploying natively, platform-specific dependencies must be configured depending on whether the analyst targets iOS, Android, or both:
- **iOS Analysis**: Requires the `libimobiledevice` ecosystem (`libplist`, `libusbmuxd`, etc.) to communicate with devices and decrypt backups [docs/install.md:33-51]().
- **Android Analysis**: Requires Android SDK Platform Tools (`adb`) and a Java Runtime Environment (JRE) for the Android Backup Extractor (`abe.jar`) [docs/install.md:31-32](), [Dockerfile:120-154]().
- **Shell Integration**: MVT supports tab-completion configuration for Bash, Zsh, and Fish shells via `src/mvt/common/completion.py` [src/mvt/common/completion.py:15-38]().

```mermaid
graph TB
    subgraph "Installation Methods"
        pipx_inst["pipx install mvt<br/>[docs/install.md:61-65]()"]
        venv_inst["venv + pip install mvt<br/>[docs/install.md:69-86]()"]
        git_inst["pipx install git+...<br/>[docs/install.md:89-94]()"]
    end
    
    subgraph "Entry Points & Modules"
        cli_entry["mvt, mvt-ios, mvt-android<br/>[src/mvt/common/completion.py:52]()"]
        completion["Completion Script Generator<br/>[src/mvt/common/completion.py:89-108]()"]
    end
    
    pipx_inst --> cli_entry
    venv_inst --> cli_entry
    git_inst --> cli_entry
    cli_entry --> completion
```

**Native Installation and CLI Mapping**

For detailed instructions on Python version requirements, package manager commands for Linux and macOS, toolchain configuration, and shell completion setup, see [Installation](#5.1).

Sources: [docs/install.md:1-104](), [src/mvt/common/completion.py:15-108]()

## 5.2 Docker Deployment

For isolated or reproducible forensic environments, MVT provides containerized deployment options. The project maintains three distinct container configurations optimized for general use or platform-specific triage [Dockerfile:1-168](), [Dockerfile.android:1-37](), [Dockerfile.ios:1-138]():
- **General Image (`Dockerfile`)**: Built on Ubuntu 24.04, bundling full iOS (`libimobiledevice` multi-stage build) and Android (`adb`, `abe.jar`) toolchains [Dockerfile:1-168]().
- **iOS-Only Image (`Dockerfile.ios`)**: Built on Alpine 3.20 with multi-stage compiled `libimobiledevice` libraries, exposing the `mvt-ios` entry point [Dockerfile.ios:1-138]().
- **Android-Only Image (`Dockerfile.android`)**: Built on Alpine 3.20, bundling `android-tools`, OpenJDK, and exposing the `mvt-android` entry point [Dockerfile.android:1-37]().

```mermaid
graph TB
    subgraph "Docker Source Files"
        docker_general["Dockerfile<br/>[Dockerfile:1-168]()"]
        docker_ios["Dockerfile.ios<br/>[Dockerfile.ios:1-138]()"]
        docker_android["Dockerfile.android<br/>[Dockerfile.android:1-37]()"]
    end
    
    subgraph "Containerized Runtimes"
        ubuntu_main["Ubuntu 24.04 Runtime<br/>[Dockerfile:106]()"]
        alpine_ios["Alpine 3.20 iOS Runtime<br/>[Dockerfile.ios:107]()"]
        alpine_android["Alpine 3.20 Android Runtime<br/>[Dockerfile.android:2]()"]
    end
    
    subgraph "Device Access"
        usb_passthrough["USB Passthrough<br/>--privileged / --device"]
    end
    
    docker_general --> ubuntu_main
    docker_ios --> alpine_ios
    docker_android --> alpine_android
    
    ubuntu_main --> usb_passthrough
    alpine_ios --> usb_passthrough
    alpine_android --> usb_passthrough
```

**Docker Image Architecture Mapping**

For complete details on container build stages, ABE integration, USB passthrough configuration on Linux hosts, and execution patterns, see [Docker Deployment](#5.2).

Sources: [Dockerfile:1-168](), [Dockerfile.ios:1-138](), [Dockerfile.android:1-37]()

## 5.3 Update and Maintenance System

MVT incorporates automated workflows to track upstream changes, manage releases, and ensure code quality. This includes automated tracking of iOS versions via Apple RSS feeds (`ios_versions.json` / `ios_models.json`), continuous integration pipelines enforcing code standards (`ruff`, `mypy`, `pytest`), and release automation for PyPI and container registries.

For details on the automated maintenance workflows, release pipelines, and version check mechanisms, see [Update and Maintenance System](#5.3).

Sources: [docs/install.md:1-104]()

---


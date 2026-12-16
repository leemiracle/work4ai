<!-- source: DeepWiki mcp.deepwiki.com · repo ViRb3/magisk-frida · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [base/README.md](base/README.md)
- [build.py](build.py)

</details>



## Purpose and Scope

MagiskFrida is an automated system that creates and distributes Magisk modules containing the latest Frida server binaries. The system monitors Frida releases, automatically builds cross-architecture modules, and deploys frida-server to run on boot across multiple Android root solutions.

This document provides a high-level overview of the MagiskFrida system architecture, including its automated build pipeline and runtime components. For detailed installation instructions, see [Installation](#2.1). For comprehensive build system documentation, see [Build System](#3). For module runtime architecture details, see [Module Architecture](#4).

## System Architecture Overview

MagiskFrida consists of two primary subsystems: an automated build pipeline that creates module releases, and runtime components that manage frida-server on Android devices.

### High-Level System Components

```mermaid
graph TB
    subgraph "Build Pipeline"
        main_py["main.py<br/>Version Monitor"]
        build_py["build.py<br/>Module Builder"]
        github_actions["GitHub Actions<br/>CI/CD"]
    end
    
    subgraph "External Dependencies"
        frida_releases["Frida GitHub Releases"]
        github_releases["GitHub Releases API"]
    end
    
    subgraph "Module Runtime"
        customize_sh["customize.sh<br/>Installation Logic"]
        service_sh["service.sh<br/>Boot Service"]
        action_sh["action.sh<br/>Control Interface"]
        utils_sh["utils.sh<br/>Core Functions"]
    end
    
    subgraph "Target Environment"
        android_device["Android Device"]
        root_solutions["Magisk/KernelSU/APatch"]
        frida_server["frida-server Binary"]
    end
    
    frida_releases -->|"Monitor"| main_py
    main_py -->|"Trigger"| build_py
    build_py -->|"Download Binaries"| frida_releases
    build_py -->|"Package Module"| github_actions
    github_actions -->|"Publish"| github_releases
    
    github_releases -->|"Download ZIP"| customize_sh
    customize_sh -->|"Install"| root_solutions
    root_solutions -->|"Execute"| service_sh
    service_sh -->|"Use"| utils_sh
    utils_sh -->|"Start"| frida_server
    action_sh -->|"Control"| utils_sh
```

Sources: [README.md:1-42](), [build.py:1-145](), [base/README.md:1-12]()

## Key Components

### Automated Build System

The build system consists of two main Python modules that work together to create releases:

| Component | File | Purpose |
|-----------|------|---------|
| Version Monitor | `main.py` | Tracks Frida releases and triggers builds |
| Module Builder | `build.py` | Downloads binaries and packages modules |
| CI/CD Pipeline | `.github/workflows/` | Automates builds and releases |

The system supports four Android architectures: `arm`, `arm64`, `x86`, and `x86_64`, downloading the appropriate `frida-server` binary for each platform from Frida's GitHub releases.

### Runtime Module Components

The runtime system consists of shell scripts that integrate with Android's boot process:

| Component | File | Purpose |
|-----------|------|---------|
| Installation Logic | `customize.sh` | Detects architecture and installs binaries |
| Boot Service | `service.sh` | Starts frida-server on device boot |
| Control Interface | `action.sh` | Provides start/stop functionality |
| Core Utilities | `utils.sh` | Shared functions for server management |

Sources: [build.py:132-142](), [README.md:15-17](), [base/README.md:6-7]()

## Build Pipeline Data Flow

The automated build pipeline follows a specific sequence to ensure users always have access to the latest Frida server versions:

### Build Process Flow

```mermaid
sequenceDiagram
    participant frida as "Frida Releases"
    participant main as "main.py"
    participant build as "build.py"
    participant download as "download_file()"
    participant extract as "extract_file()"
    participant package as "package_module()"
    participant ci as "GitHub Actions"
    
    frida->>main: "Check latest release tag"
    main->>main: "Compare with project tags"
    
    alt "New version detected"
        main->>build: "do_build(frida_tag, project_tag)"
        
        loop "For each architecture"
            build->>download: "Download frida-server-{arch}.xz"
            download->>frida: "GET binary from releases"
            build->>extract: "Extract to files/frida-server-{arch}"
        end
        
        build->>package: "Create MagiskFrida-{version}.zip"
        build->>build: "create_updater_json()"
        
        build->>ci: "Upload build artifacts"
        ci->>ci: "Create GitHub release"
    end
```

The `do_build()` function in [build.py:126-144]() orchestrates the entire process, using concurrent execution to download binaries for all supported architectures simultaneously through `fill_module()` calls.

Sources: [build.py:78-92](), [build.py:126-144](), [build.py:28-40](), [build.py:42-53]()

## Module Runtime Architecture

Once installed on an Android device, the module integrates with the root solution's boot process to automatically start frida-server:

### Runtime Component Interaction

```mermaid
graph LR
    subgraph "Boot Process"
        boot["Device Boot"]
        post_fs["post-fs-data.sh"]
        service["service.sh"]
    end
    
    subgraph "Module Logic" 
        utils["utils.sh"]
        wait_boot["wait_for_boot()"]
        start_frida["start_frida()"]
        check_up["check_frida_is_up()"]
    end
    
    subgraph "User Control"
        action["action.sh"]
        toggle["toggle_frida()"]
        module_prop["module.prop"]
    end
    
    subgraph "File System"
        frida_bin["system/bin/frida-server"]
        logs["logs/frida.log"]
        disable["disable"]
    end
    
    boot --> post_fs
    post_fs --> service
    service --> utils
    utils --> wait_boot
    wait_boot --> start_frida
    start_frida --> frida_bin
    start_frida --> check_up
    
    action --> utils
    action --> toggle
    toggle --> module_prop
    toggle --> disable
    
    utils --> logs
```

The `service.sh` script sources `utils.sh` and calls `wait_for_boot()` followed by `start_frida()` to ensure the server starts after the system is fully initialized. The `action.sh` script provides user control through the `toggle_frida()` function.

Sources: [build.py:55-66](), [README.md:11-13](), [base/README.md:1-12]()

## Supported Platforms

MagiskFrida supports multiple root solutions and Android architectures:

### Root Solutions
- **Magisk**: Traditional systemless root solution
- **KernelSU**: Kernel-level root management  
- **APatch**: Alternative root implementation

### Android Architectures
- **arm64**: 64-bit ARM (most modern devices)
- **arm**: 32-bit ARM (legacy devices)
- **x86_64**: 64-bit x86 (emulators, some tablets)
- **x86**: 32-bit x86 (older emulators)

The `fill_module()` function in [build.py:78-92]() downloads the appropriate `frida-server-{frida_tag}-android-{arch}.xz` binary for each architecture, ensuring compatibility across diverse Android environments.

Sources: [README.md:11-17](), [build.py:82-91](), [base/README.md:6-7]()

## Update Mechanism

MagiskFrida implements an automated update system that keeps frida-server current with upstream releases. The system generates an `updater.json` file containing version information and download URLs, enabling seamless updates through supported root solution managers.

The `create_updater_json()` function in [build.py:94-106]() creates update metadata that points to the latest release ZIP file, ensuring users receive notifications when new Frida versions are available.

Sources: [build.py:94-106](), [README.md:25-27](), [CHANGELOG.md:1]()

---


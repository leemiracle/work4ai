# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [base/README.md](base/README.md)
- [base/customize.sh](base/customize.sh)

</details>



This page provides an overview of MagiskFrida setup and installation process. It covers the essential steps to get Frida server running automatically on your rooted Android device. For detailed installation instructions specific to your root solution, see [Installation](#2.1). For platform compatibility information, see [Supported Platforms](#2.2).

## What is MagiskFrida

MagiskFrida is an automated module that runs `frida-server` on boot for rooted Android devices. It eliminates the need to manually start Frida server after each reboot by integrating with the device's boot process through root management frameworks.

The module automatically downloads and packages the latest Frida server binaries for all supported Android architectures, ensuring users always have access to the most current Frida release without manual intervention.

**Sources:** [README.md:7-9](), [base/README.md:1-4]()

## Prerequisites

Before installing MagiskFrida, ensure your device meets these requirements:

| Requirement | Details |
|-------------|---------|
| **Root Solution** | Magisk, KernelSU, or APatch installed and functioning |
| **Architecture** | Device must be `arm64`, `arm`, `x86`, or `x86_64` |
| **Installation Method** | Must install through root management app (not recovery) |
| **Network Access** | Required for downloading release packages |

**Sources:** [README.md:11-17](), [base/customize.sh:147-171]()

## Installation Flow Overview

The following diagram shows how the installation process maps from user actions to the underlying code components:

### Installation Process Architecture

```mermaid
flowchart TD
    USER["User"] --> DOWNLOAD["Download MagiskFrida.zip"]
    DOWNLOAD --> INSTALL["Install via Root Manager"]
    
    subgraph "Root Manager Integration"
        INSTALL --> BOOTMODE["BOOTMODE Detection"]
        BOOTMODE --> ROOTDETECT["Root Solution Detection"]
        ROOTDETECT --> ARCHDETECT["Architecture Detection"]
    end
    
    subgraph "customize.sh Processing"
        ARCHDETECT --> FARCH["F_ARCH Mapping"]
        FARCH --> EXTRACT["Extract frida-server Binary"]
        EXTRACT --> MODPATH["Copy to MODPATH/system/bin/"]
        MODPATH --> PERMS["set_permissions()"]
    end
    
    subgraph "File System Changes"
        PERMS --> FRIDABIN["frida-server Executable"]
        PERMS --> LOGS["logs/ Directory"]
        PERMS --> MODULEPROP["module.prop Updates"]
    end
    
    subgraph "Root Solutions"
        MAGISK["Magisk Manager"] --> INSTALL
        KSU["KernelSU"] --> INSTALL  
        APATCH["APatch"] --> INSTALL
    end
    
    subgraph "Architecture Mapping"
        ARM64["arm64"] --> FARCH
        ARM["arm"] --> FARCH
        X64["x64 → x86_64"] --> FARCH
        X86["x86"] --> FARCH
    end
```

**Sources:** [base/customize.sh:146-181](), [base/customize.sh:187-193]()

## Runtime Architecture

After installation, the module integrates with the device boot process through several key components:

### Module Runtime Components

```mermaid
graph TB
    subgraph "Boot Integration"
        BOOTPROCESS["Android Boot"] --> ROOTMANAGER["Root Manager"]
        ROOTMANAGER --> SERVICESH["service.sh"]
    end
    
    subgraph "Module Components"
        SERVICESH --> UTILSSH["utils.sh"]
        ACTIONSH["action.sh"] --> UTILSSH
        UTILSSH --> FRIDASERVER["frida-server Binary"]
    end
    
    subgraph "File System Structure"
        MODPATH["Module Directory"] --> SYSTEMBIN["system/bin/"]
        SYSTEMBIN --> FRIDASERVER
        MODPATH --> LOGSDIR["logs/"]
        MODPATH --> DISABLEFILE["disable File"]
    end
    
    subgraph "State Management"
        DISABLEFILE --> ACTIONSH
        UTILSSH --> LOGSDIR
        ACTIONSH --> MODULEPROP["module.prop"]
    end
    
    subgraph "External Access"
        FRIDASERVER --> FRIDACLIENTS["Frida Clients"]
        LOGSDIR --> DEBUGGING["Debug Information"]
    end
```

**Sources:** [base/customize.sh:123-127](), [base/customize.sh:174-181](), [base/customize.sh:199-202]()

## What Happens During Installation

The installation process performs several automated steps:

1. **Architecture Detection**: The `customize.sh` script detects your device architecture using the `$ARCH` variable and maps it to the appropriate Frida binary naming convention
2. **Root Solution Identification**: Detects whether you're using Magisk, KernelSU, or APatch through environment variables
3. **Binary Extraction**: Extracts the correct `frida-server` binary for your architecture from the module package
4. **File Placement**: Copies the binary to `$MODPATH/system/bin/frida-server` with proper permissions
5. **Logging Setup**: Creates a `logs/` directory for debugging and operational logging

**Sources:** [base/customize.sh:147-181]()

## Post-Installation Verification

After successful installation, the module will:

- Start `frida-server` automatically on each device boot
- Update the module description in `module.prop` to reflect the running status
- Create log files in the module's `logs/` directory for troubleshooting
- Make Frida server accessible to client applications on the standard port

The module status can be monitored through the root manager interface, which will show whether Frida server started successfully.

**Sources:** [base/customize.sh:199-202]()

## Next Steps

Once MagiskFrida is installed:

- For detailed installation instructions specific to your root solution, see [Installation](#2.1)
- For troubleshooting common issues, see [Troubleshooting](#6)
- For understanding the module's architecture and components, see [Module Architecture](#4)
- For information about supported platforms and requirements, see [Supported Platforms](#2.2)

**Sources:** [README.md:29-31]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [base/META-INF/com/google/android/update-binary](base/META-INF/com/google/android/update-binary)
- [base/README.md](base/README.md)
- [base/customize.sh](base/customize.sh)

</details>



This document covers the installation process for MagiskFrida modules on Android devices. It details how the `MagiskFrida.zip` package is installed through supported root solutions and explains the architecture detection, file extraction, and permission configuration that occurs during installation.

For information about supported platforms and system requirements, see [Supported Platforms](#2.2). For troubleshooting installation issues, see [Troubleshooting](#6).

## Prerequisites

Before installing MagiskFrida, ensure you have:

- An Android device with one of the supported root solutions installed
- Access to install modules through the root solution's management interface
- The latest `MagiskFrida.zip` file from the project releases

The installation process requires one of the following root solutions:
- **Magisk** v20.4 or higher
- **KernelSU** with module support
- **APatch** with Magisk compatibility

## Installation Methods

### Standard Installation

Download the `MagiskFrida.zip` file and install it through your root solution's module management interface:

1. **Magisk**: Install via Magisk Manager → Modules → Install from storage
2. **KernelSU**: Install via KernelSU Manager → Modules → Install from storage  
3. **APatch**: Install via APatch Manager → Modules → Install from storage

> **Important**: Do not use the legacy Magisk modules repository, as it contains an obsolete version that no longer receives updates.

Sources: [README.md:21-23](), [base/customize.sh:157-171]()

## Installation Process Flow

The installation process follows a standardized flow that detects the device architecture, identifies the root solution, and extracts the appropriate Frida server binary.

**Installation Flow Diagram**
```mermaid
flowchart TD
    ZIP["MagiskFrida.zip"] --> INSTALLER["update-binary"]
    INSTALLER --> UTIL["util_functions.sh"]
    UTIL --> CUSTOMIZE["customize.sh"]
    
    CUSTOMIZE --> PRINT["print_modname()"]
    PRINT --> INSTALL["on_install()"]
    
    INSTALL --> ARCH_DETECT["Architecture Detection"]
    ARCH_DETECT --> ARM64["arm64 → F_ARCH=arm64"]
    ARCH_DETECT --> ARM["arm → F_ARCH=arm"]
    ARCH_DETECT --> X64["x64 → F_ARCH=x86_64"]
    ARCH_DETECT --> X86["x86 → F_ARCH=x86"]
    
    ARM64 --> ROOT_DETECT["Root Solution Detection"]
    ARM --> ROOT_DETECT
    X64 --> ROOT_DETECT
    X86 --> ROOT_DETECT
    
    ROOT_DETECT --> KSU_CHECK["KSU variable check"]
    ROOT_DETECT --> APATCH_CHECK["APATCH variable check"]
    ROOT_DETECT --> MAGISK_CHECK["MAGISK_VER_CODE check"]
    
    KSU_CHECK --> EXTRACT["File Extraction"]
    APATCH_CHECK --> EXTRACT
    MAGISK_CHECK --> EXTRACT
    
    EXTRACT --> UNZIP["busybox unzip frida-server-$F_ARCH"]
    UNZIP --> RENAME["mv to frida-server"]
    RENAME --> PERMS["set_permissions()"]
    
    PERMS --> COMPLETE["Installation Complete"]
```

Sources: [base/customize.sh:135-197](), [base/META-INF/com/google/android/update-binary:32]()

## Architecture Detection Logic

The installer automatically detects the device architecture and maps it to the appropriate Frida server binary using the `on_install()` function.

**Architecture Mapping Process**
```mermaid
flowchart LR
    ARCH_VAR["$ARCH variable"] --> CASE_CHECK["case $ARCH in"]
    
    CASE_CHECK --> ARM64_CASE["arm64"]
    CASE_CHECK --> ARM_CASE["arm"]
    CASE_CHECK --> X64_CASE["x64"]
    CASE_CHECK --> X86_CASE["x86"]
    CASE_CHECK --> UNSUPPORTED["*"]
    
    ARM64_CASE --> F_ARCH_ARM64["F_ARCH=arm64"]
    ARM_CASE --> F_ARCH_ARM["F_ARCH=arm"]
    X64_CASE --> F_ARCH_X86_64["F_ARCH=x86_64"]
    X86_CASE --> F_ARCH_X86["F_ARCH=x86"]
    UNSUPPORTED --> ABORT["abort with error"]
    
    F_ARCH_ARM64 --> BINARY_SELECT["frida-server-$F_ARCH"]
    F_ARCH_ARM --> BINARY_SELECT
    F_ARCH_X86_64 --> BINARY_SELECT
    F_ARCH_X86 --> BINARY_SELECT
```

The architecture detection handles the mapping between Magisk's architecture naming (`x64`) and Frida's naming convention (`x86_64`) at [base/customize.sh:147-153]().

Sources: [base/customize.sh:147-153]()

## Root Solution Detection

The installer identifies which root solution is being used and displays appropriate version information during installation.

| Root Solution | Detection Method | Version Display |
|---------------|------------------|-----------------|
| **KernelSU** | `$KSU` variable present | `$KSU_KERNEL_VER_CODE` (kernel) + `$KSU_VER_CODE` (ksud) |
| **APatch** | `$APATCH` variable present | `$APATCH_VER_CODE` + `$MAGISK_VER_CODE` |
| **Magisk** | `$MAGISK_VER_CODE` present | `$MAGISK_VER_CODE` (`$MAGISK_VER`) |

The installer requires installation through the root solution's app interface and will abort if recovery installation is attempted at [base/customize.sh:167-171]().

Sources: [base/customize.sh:157-171]()

## File Structure Created

During installation, the `customize.sh` script creates the following file structure within the module directory (`$MODPATH`):

**Module Directory Structure**
```mermaid
graph TD
    MODPATH["$MODPATH (Module Directory)"] --> LOGS["logs/"]
    MODPATH --> SYSTEM["system/"]
    
    LOGS --> CUSTOM_LOG["custom.log"]
    
    SYSTEM --> BIN["bin/"]
    BIN --> FRIDA_SERVER["frida-server"]
    
    MODPATH --> MODULE_PROP["module.prop"]
    MODPATH --> SERVICE_SH["service.sh"]
    MODPATH --> ACTION_SH["action.sh"]
    MODPATH --> UTILS_SH["utils.sh"]
    MODPATH --> DISABLE_FILE["disable (optional)"]
```

Key files and directories created:

- **`logs/`**: Directory for installation and runtime logs, created at [base/customize.sh:123]()
- **`system/bin/frida-server`**: The architecture-specific Frida server binary, extracted and renamed at [base/customize.sh:179-180]()
- **`custom.log`**: Installation log capturing the `customize.sh` execution, configured at [base/customize.sh:126]()

Sources: [base/customize.sh:123](), [base/customize.sh:174-180]()

## Permission Configuration

The `set_permissions()` function configures appropriate file permissions and SELinux contexts for the installed files.

**Permission Settings Applied**

| Path | Owner | Group | Permissions | SELinux Context |
|------|-------|-------|-------------|-----------------|
| `$MODPATH` (recursive) | root (0) | root (0) | 0755 (dirs), 0644 (files) | Default |
| `system/bin/frida-server` | root (0) | system (2000) | 0755 | `u:object_r:system_file:s0` |

The Frida server binary requires execute permissions and system group ownership to function properly as a system service. The SELinux context `u:object_r:system_file:s0` allows it to be executed as a system binary.

Sources: [base/customize.sh:187-193]()

## Installation Status Handling

The installer updates the module description in `module.prop` to reflect the installation status. If a `disable` file exists (indicating a failed previous installation), the module description is updated to show a failure status at [base/customize.sh:199-202]().

This status mechanism allows users to quickly identify module state through the root solution's module management interface.

Sources: [base/customize.sh:199-202]()

---

# Page: Supported Platforms

# Supported Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [base/README.md](base/README.md)
- [base/customize.sh](base/customize.sh)

</details>



This document outlines the Android architectures, root solutions, and system requirements supported by MagiskFrida. It covers the platform detection mechanisms used during module installation and explains how the module adapts to different device configurations.

For installation procedures specific to each platform, see [Installation](#2.1). For troubleshooting platform-specific issues, see [Troubleshooting](#6).

## Android Architectures

MagiskFrida supports all major Android CPU architectures through architecture-specific Frida server binaries. The module automatically detects the device architecture during installation and selects the appropriate binary.

### Supported Architecture Matrix

| Magisk `$ARCH` | Frida Binary | Target Platform |
|---------------|--------------|-----------------|
| `arm64` | `frida-server-arm64` | 64-bit ARM (most modern Android devices) |
| `arm` | `frida-server-arm` | 32-bit ARM (older Android devices) |
| `x64` | `frida-server-x86_64` | 64-bit x86 (Android-x86, emulators) |
| `x86` | `frida-server-x86` | 32-bit x86 (older Android-x86, emulators) |

### Architecture Detection Flow

```mermaid
flowchart TD
    Start["customize.sh on_install()"] --> GetArch["Read $ARCH variable"]
    GetArch --> CheckArch{"Architecture Type"}
    
    CheckArch -->|"arm64"| SetArm64["F_ARCH=arm64"]
    CheckArch -->|"arm"| SetArm["F_ARCH=arm"] 
    CheckArch -->|"x64"| SetX64["F_ARCH=x86_64"]
    CheckArch -->|"x86"| SetX86["F_ARCH=x86"]
    CheckArch -->|"other"| AbortUnsupported["abort: Unsupported architecture"]
    
    SetArm64 --> ExtractBinary["Extract frida-server-$F_ARCH"]
    SetArm --> ExtractBinary
    SetX64 --> ExtractBinary
    SetX86 --> ExtractBinary
    
    ExtractBinary --> RenameBinary["Rename to frida-server"]
    RenameBinary --> SetPerms["Set permissions 0755"]
    SetPerms --> Complete["Installation Complete"]
```

**Sources:** [base/customize.sh:147-153](), [base/customize.sh:179-180]()

## Root Solutions

MagiskFrida supports three major Android root solutions, each with different installation methods and management interfaces.

### Supported Root Solutions

| Root Solution | Minimum Version | Detection Method | Installation Path |
|--------------|----------------|------------------|-------------------|
| **Magisk** | Not specified | `$MAGISK_VER_CODE` variable | Magisk Manager |
| **KernelSU** | Not specified | `$KSU` variable | KernelSU app |
| **APatch** | Not specified | `$APATCH` variable | APatch app |

### Root Solution Detection Logic

```mermaid
flowchart TD
    InstallCheck["Installation in BOOTMODE"] --> CheckKSU{"$KSU variable set?"}
    
    CheckKSU -->|"Yes"| DetectKSU["KernelSU Detected"]
    CheckKSU -->|"No"| CheckAPatch{"$APATCH variable set?"}
    
    CheckAPatch -->|"Yes"| DetectAPatch["APatch Detected"] 
    CheckAPatch -->|"No"| CheckMagisk{"$MAGISK_VER_CODE set?"}
    
    CheckMagisk -->|"Yes"| DetectMagisk["Magisk Detected"]
    CheckMagisk -->|"No"| AbortRecovery["Abort: Recovery install not supported"]
    
    DetectKSU --> ShowKSUInfo["Display KSU_KERNEL_VER_CODE + KSU_VER_CODE"]
    DetectAPatch --> ShowAPatchInfo["Display APATCH_VER_CODE + MAGISK_VER_CODE"]
    DetectMagisk --> ShowMagiskInfo["Display MAGISK_VER_CODE + MAGISK_VER"]
    
    ShowKSUInfo --> ProceedInstall["Proceed with installation"]
    ShowAPatchInfo --> ProceedInstall
    ShowMagiskInfo --> ProceedInstall
```

**Sources:** [base/customize.sh:157-171]()

## System Requirements

### Installation Requirements

- **Boot Mode Installation Required**: The module must be installed through the root solution's app interface, not through custom recovery
- **Supported Android Versions**: No explicit minimum Android version, but depends on root solution compatibility
- **Architecture Support**: Device must use one of the four supported CPU architectures

### Runtime Requirements

- **Root Access**: Active root solution (Magisk, KernelSU, or APatch) with module support enabled
- **System Partition Access**: Module requires ability to mount files in `/system/bin/` path
- **Boot Script Support**: Root solution must support late-start service scripts (`LATESTARTSERVICE=true`)

**Sources:** [base/customize.sh:35](), [base/customize.sh:167-170]()

## Platform Detection Implementation

### Installation-Time Detection

The platform detection occurs in the `on_install()` function within `customize.sh`. This function performs several critical detection steps:

1. **Architecture Mapping**: Converts Magisk's architecture variable to Frida's naming convention
2. **Root Solution Identification**: Determines which root framework is performing the installation  
3. **Version Validation**: Displays version information for debugging and compatibility tracking

### Binary Path Configuration

The module configures its execution environment to work across different root solutions by adding multiple binary paths:

```bash
PATH=$PATH:/data/adb/ap/bin:/data/adb/magisk:/data/adb/ksu/bin
```

This ensures compatibility with:
- `/data/adb/magisk` - Magisk binary path
- `/data/adb/ksu/bin` - KernelSU binary path  
- `/data/adb/ap/bin` - APatch binary path

**Sources:** [base/customize.sh:129](), [base/customize.sh:146-181]()

### Architecture Binary Selection

The build system packages architecture-specific Frida server binaries, and the installation script selects the correct one based on the detected platform:

```mermaid
graph LR
    ZipFile["MagiskFrida.zip"] --> Contains["Contains all architectures"]
    Contains --> Arm64["files/frida-server-arm64"]
    Contains --> Arm["files/frida-server-arm"] 
    Contains --> X86_64["files/frida-server-x86_64"]
    Contains --> X86["files/frida-server-x86"]
    
    DetectedArch["$F_ARCH detection"] --> SelectBinary["Select matching binary"]
    SelectBinary --> Extract["Extract to system/bin/"]
    Extract --> Rename["Rename to frida-server"]
```

**Sources:** [base/customize.sh:179-180](), [base/customize.sh:174-175]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [build.py](build.py)
- [main.py](main.py)
- [util.py](util.py)

</details>



The build system is an automated pipeline that monitors Frida releases and creates MagiskFrida module packages. It handles version management, multi-architecture binary downloads, module packaging, and release artifact generation. The system operates through three main Python scripts that orchestrate the entire build process from Frida version detection to final module distribution.

For information about the CI/CD pipeline that executes this build system, see [CI/CD Pipeline](#3.3). For details about the runtime module components that get packaged by this system, see [Runtime Components](#4.1).

## Build System Architecture

The build system consists of three interconnected Python modules that handle different aspects of the build process:

```mermaid
graph TB
    subgraph "Build System Components"
        main["main.py<br/>Build Orchestrator"]
        util["util.py<br/>Version & Git Utilities"]
        build["build.py<br/>Module Builder"]
    end
    
    subgraph "External APIs"
        frida_api["GitHub API<br/>frida/frida releases"]
        frida_releases["GitHub Releases<br/>Frida binaries"]
    end
    
    subgraph "Build Artifacts"
        new_tag["NEW_TAG.txt<br/>Release trigger"]
        module_zip["MagiskFrida-{tag}.zip<br/>Module package"]
        updater_json["updater.json<br/>Update metadata"]
    end
    
    subgraph "Input Sources"
        base_module["base/<br/>Module template"]
        git_tags["Git tags<br/>Version history"]
    end
    
    main --> util
    main --> build
    util --> frida_api
    util --> git_tags
    build --> frida_releases
    build --> base_module
    
    main --> new_tag
    build --> module_zip
    build --> updater_json
    
    util --> main
    build --> main
```

**Build Orchestration Flow**

```mermaid
sequenceDiagram
    participant main as "main.py"
    participant util as "util.py" 
    participant build as "build.py"
    participant github as "GitHub API"
    participant git as "Git Repository"
    
    main->>util: "get_last_frida_tag()"
    util->>github: "GET /repos/frida/frida/releases/latest"
    github-->>util: "latest release tag"
    util-->>main: "frida_tag"
    
    main->>util: "get_last_project_tag()"
    util->>git: "git tag -l"
    git-->>util: "project tags"
    util-->>main: "project_tag"
    
    main->>main: "Compare versions"
    
    alt "Update needed"
        main->>util: "get_next_revision(frida_tag)"
        util-->>main: "new_project_tag"
        main->>main: "Write NEW_TAG.txt"
    else "No update needed"
        main->>main: "new_project_tag = '0'"
    end
    
    main->>build: "do_build(frida_tag, new_project_tag)"
    build->>build: "Multi-arch build process"
    build-->>main: "Build complete"
```

Sources: [main.py:22-42](), [util.py:20-31](), [build.py:126-144]()

## Version Management System

The version management system automatically tracks Frida releases and determines when new MagiskFrida releases are needed. It uses a sophisticated tagging strategy that combines Frida version numbers with revision suffixes.

**Version Decision Logic**

```mermaid
flowchart TD
    start["main() entry point"] --> get_versions["Get version information"]
    
    get_versions --> frida_tag["get_last_frida_tag()<br/>Latest Frida release"]
    get_versions --> project_tag["get_last_project_tag()<br/>Latest MagiskFrida tag"]
    get_versions --> commit_tag["get_last_commit_tag()<br/>Current commit tag"]
    
    frida_tag --> compare["Compare versions"]
    project_tag --> compare
    commit_tag --> compare
    
    compare --> version_check{"frida_tag != strip_revision(project_tag)"}
    compare --> manual_check{"Manual release?<br/>commit_tag != frida_tag && commit_message == 'release'"}
    
    version_check -->|"Yes"| need_update["Update needed"]
    manual_check -->|"Yes"| need_update
    version_check -->|"No"| manual_check
    manual_check -->|"No"| no_update["No update needed"]
    
    need_update --> next_rev["get_next_revision(frida_tag)<br/>Generate new tag"]
    next_rev --> write_tag["Write NEW_TAG.txt"]
    write_tag --> build_new["do_build(frida_tag, new_tag)"]
    
    no_update --> build_placeholder["do_build(frida_tag, '0')"]
    
    build_new --> end_process["Build complete"]
    build_placeholder --> end_process
```

The system implements two update triggers:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `get_last_frida_tag()` | Fetch latest Frida release | GitHub API call to `/repos/frida/frida/releases/latest` |
| `get_last_project_tag()` | Get current MagiskFrida version | Git command `git tag -l` with tag sorting |
| `strip_revision()` | Extract base version from tag | Split on `-` to separate version from revision number |
| `get_next_revision()` | Generate new revision tag | Increment revision suffix (e.g., `16.1.4-1`, `16.1.4-2`) |

Sources: [main.py:23-33](), [util.py:6-31](), [util.py:69-77]()

## Multi-Architecture Build Process

The build system downloads and packages Frida server binaries for all supported Android architectures using concurrent processing to improve build performance.

**Architecture Download and Packaging**

```mermaid
graph TB
    subgraph "do_build() orchestration"
        setup["Setup build directories<br/>PATH_DOWNLOADS, PATH_BUILD"]
        create_mod["create_module(project_tag)<br/>Copy base module template"]
        concurrent["Concurrent architecture processing"]
        package["package_module(project_tag)<br/>Create ZIP archive"]
        updater["create_updater_json(project_tag)<br/>Generate update metadata"]
    end
    
    subgraph "fill_module() for each arch"
        arm["fill_module('arm', frida_tag, project_tag)"]
        arm64["fill_module('arm64', frida_tag, project_tag)"]
        x86["fill_module('x86', frida_tag, project_tag)"]
        x86_64["fill_module('x86_64', frida_tag, project_tag)"]
    end
    
    subgraph "Per-architecture processing"
        download["download_file()<br/>Get frida-server-{tag}-android-{arch}.xz"]
        extract["extract_file()<br/>Decompress LZMA archive"]
        place["Place in files/frida-server-{arch}"]
    end
    
    setup --> create_mod
    create_mod --> concurrent
    concurrent --> arm
    concurrent --> arm64
    concurrent --> x86
    concurrent --> x86_64
    
    arm --> download
    arm64 --> download
    x86 --> download
    x86_64 --> download
    
    download --> extract
    extract --> place
    
    place --> package
    package --> updater
```

**Build Directory Structure**

| Path | Purpose | Created By |
|------|---------|------------|
| `PATH_DOWNLOADS/` | Cache for downloaded Frida binaries | `do_build()` |
| `PATH_BUILD_TMP/` | Temporary module assembly area | `create_module()` |
| `PATH_BUILD_TMP/files/` | Architecture-specific Frida binaries | `fill_module()` |
| `PATH_BUILD/MagiskFrida-{tag}.zip` | Final module package | `package_module()` |
| `PATH_BUILD/updater.json` | Update metadata for module managers | `create_updater_json()` |

The concurrent processing is implemented using `concurrent.futures.ProcessPoolExecutor` to download and extract all four architecture binaries in parallel, significantly reducing build time.

Sources: [build.py:126-144](), [build.py:78-92](), [build.py:132-140]()

## Module Assembly Process

The build system assembles the final module by combining the base module template with architecture-specific Frida binaries and generated metadata files.

**Module Creation Pipeline**

```mermaid
flowchart LR
    subgraph "Input Components"
        base_template["base/<br/>Module template files"]
        arch_binaries["files/<br/>frida-server-{arch}"]
        version_info["project_tag<br/>Version string"]
    end
    
    subgraph "Assembly Process"
        copy_base["shutil.copytree(PATH_BASE_MODULE, PATH_BUILD_TMP)"]
        create_prop["create_module_prop()<br/>Generate module.prop"]
        add_binaries["Add architecture binaries<br/>to files/ directory"]
        filter_files["Filter placeholder files<br/>during ZIP creation"]
    end
    
    subgraph "Output Artifacts"
        module_prop["module.prop<br/>Module metadata"]
        final_zip["MagiskFrida-{tag}.zip<br/>Complete module"]
        updater_meta["updater.json<br/>Update configuration"]
    end
    
    base_template --> copy_base
    version_info --> create_prop
    arch_binaries --> add_binaries
    
    copy_base --> create_prop
    create_prop --> add_binaries
    add_binaries --> filter_files
    
    create_prop --> module_prop
    filter_files --> final_zip
    version_info --> updater_meta
```

**Generated module.prop Structure**

The `create_module_prop()` function generates the module metadata file with the following template:

```
id=magisk-frida
name=MagiskFrida
version={project_tag}
versionCode={numeric_version}
author=ViRb3 & enovella
updateJson=https://github.com/ViRb3/magisk-frida/releases/latest/download/updater.json
description=Run frida-server on boot
```

The `versionCode` is computed by removing dots and dashes from the version string, creating a numeric identifier for version comparison.

Sources: [build.py:55-66](), [build.py:68-76](), [build.py:108-124]()

## Release Artifact Generation

The build system produces two primary artifacts for distribution: the module ZIP file and update metadata for automatic update systems.

**Updater.json Configuration**

```mermaid
graph LR
    subgraph "create_updater_json() inputs"
        proj_tag["project_tag<br/>Version string"]
        repo_url["GitHub repository<br/>Release URL pattern"]
        changelog["CHANGELOG.md<br/>Update notes reference"]
    end
    
    subgraph "JSON structure"
        version_field["version: project_tag"]
        code_field["versionCode: numeric conversion"]
        zip_url["zipUrl: GitHub release download"]
        change_url["changelog: Raw GitHub URL"]
    end
    
    subgraph "Output"
        updater_file["updater.json<br/>Update metadata"]
    end
    
    proj_tag --> version_field
    proj_tag --> code_field
    proj_tag --> zip_url
    repo_url --> zip_url
    changelog --> change_url
    
    version_field --> updater_file
    code_field --> updater_file
    zip_url --> updater_file
    change_url --> updater_file
```

The updater.json file enables automatic updates in Magisk Manager and compatible module managers by providing:

- Current version information for comparison
- Direct download URL for the module ZIP
- Changelog reference for update notes
- Numeric version code for proper version ordering

**Build Output Summary**

| Artifact | Purpose | Consumer |
|----------|---------|----------|
| `MagiskFrida-{tag}.zip` | Installable module package | Magisk/KernelSU/APatch |
| `updater.json` | Automatic update metadata | Module managers |
| `NEW_TAG.txt` | CI/CD release trigger | GitHub Actions workflow |

Sources: [build.py:94-106](), [build.py:108-124](), [main.py:35-37]()

---

# Page: Build Process

# Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [build.py](build.py)

</details>



This page documents the core build process implemented in `build.py`, which downloads Frida server binaries and packages them into installable MagiskFrida modules. The build process is architecture-aware, creating multi-platform modules that can automatically select the correct Frida binary for the target device.

For information about automated version detection and tagging, see [Version Management](#3.2). For details about the CI/CD automation that triggers builds, see [CI/CD Pipeline](#3.3).

## Overview

The build system is implemented as a single Python script that orchestrates the entire module creation process. The `do_build` function serves as the main entry point, coordinating parallel downloads of Frida binaries for multiple Android architectures and packaging them into a distributable ZIP file.

**Build Flow**
```mermaid
flowchart TD
    START["do_build(frida_tag, project_tag)"] --> SETUP["Setup directories"]
    SETUP --> CREATE["create_module(project_tag)"]
    CREATE --> PARALLEL["Parallel architecture processing"]
    
    subgraph ARCH_LOOP ["For each architecture"]
        FILL["fill_module(arch, frida_tag, project_tag)"]
        DOWNLOAD["download_file(frida_url, local_path)"] 
        EXTRACT["extract_file(xz_path, binary_path)"]
        FILL --> DOWNLOAD
        DOWNLOAD --> EXTRACT
    end
    
    PARALLEL --> ARCH_LOOP
    ARCH_LOOP --> PACKAGE["package_module(project_tag)"]
    PACKAGE --> UPDATER["create_updater_json(project_tag)"]
    UPDATER --> END["Build complete"]
    
    CREATE --> COPY["Copy PATH_BASE_MODULE to PATH_BUILD_TMP"]
    CREATE --> PROP["create_module_prop(PATH_BUILD_TMP, project_tag)"]
```

Sources: [build.py:126-144]()

## Directory Structure and Paths

The build system uses several predefined paths to organize input templates, temporary files, downloads, and build outputs:

| Path Variable | Purpose | Example Content |
|---------------|---------|-----------------|
| `PATH_BASE_MODULE` | Template module files | Shell scripts, placeholder files |
| `PATH_BUILD_TMP` | Temporary build directory | Working copy during build |
| `PATH_DOWNLOADS` | Downloaded Frida binaries | XZ compressed server binaries |
| `PATH_BUILD` | Final build outputs | ZIP modules, updater.json |

**Directory Transformation During Build**
```mermaid
flowchart LR
    subgraph INPUT ["Input Sources"]
        BASE["PATH_BASE_MODULE<br/>(base/)"]
        REMOTE["Frida GitHub Releases<br/>frida-server-*.xz"]
    end
    
    subgraph TEMP ["Temporary Processing"]
        TMP["PATH_BUILD_TMP<br/>(build/tmp/)"]
        DOWN["PATH_DOWNLOADS<br/>(downloads/)"]
    end
    
    subgraph OUTPUT ["Build Artifacts"]
        ZIP["MagiskFrida-{tag}.zip"]
        JSON["updater.json"]
    end
    
    BASE -->|"shutil.copytree"| TMP
    REMOTE -->|"download_file"| DOWN
    DOWN -->|"extract_file"| TMP
    TMP -->|"package_module"| ZIP
    TMP -->|"create_updater_json"| JSON
```

Sources: [build.py:14-18](), [build.py:71-75]()

## Multi-Architecture Download Process

The build system downloads Frida server binaries for all supported Android architectures in parallel using `concurrent.futures.ProcessPoolExecutor`. Each architecture is processed by a separate `fill_module` worker that downloads and extracts the appropriate binary.

### Supported Architectures

The system supports four Android architectures defined in the `archs` list:

- `arm` - 32-bit ARM (legacy devices)
- `arm64` - 64-bit ARM (modern devices) 
- `x86` - 32-bit x86 (emulators, some tablets)
- `x86_64` - 64-bit x86 (emulators, some tablets)

### Download and Extraction Flow

Each architecture follows the same download pattern:

1. **URL Construction**: `https://github.com/frida/frida/releases/download/{frida_tag}/frida-server-{frida_tag}-android-{arch}.xz`
2. **Download**: Binary is downloaded to `PATH_DOWNLOADS` if not already cached
3. **Extraction**: XZ archive is decompressed using `lzma.open`
4. **Placement**: Extracted binary is saved as `files/frida-server-{arch}` in the module

**Parallel Architecture Processing**
```mermaid
sequenceDiagram
    participant MAIN as "do_build"
    participant EXEC as "ProcessPoolExecutor"
    participant ARM as "fill_module(arm)"
    participant ARM64 as "fill_module(arm64)" 
    participant X86 as "fill_module(x86)"
    participant X86_64 as "fill_module(x86_64)"
    participant GITHUB as "Frida Releases"
    
    MAIN->>EXEC: "Submit 4 fill_module tasks"
    
    par Parallel Downloads
        EXEC->>ARM: "Process arm architecture"
        ARM->>GITHUB: "download_file(frida-server-*-android-arm.xz)"
        ARM->>ARM: "extract_file to files/frida-server-arm"
    and
        EXEC->>ARM64: "Process arm64 architecture"  
        ARM64->>GITHUB: "download_file(frida-server-*-android-arm64.xz)"
        ARM64->>ARM64: "extract_file to files/frida-server-arm64"
    and
        EXEC->>X86: "Process x86 architecture"
        X86->>GITHUB: "download_file(frida-server-*-android-x86.xz)"
        X86->>X86: "extract_file to files/frida-server-x86"
    and
        EXEC->>X86_64: "Process x86_64 architecture"
        X86_64->>GITHUB: "download_file(frida-server-*-android-x86_64.xz)"
        X86_64->>X86_64: "extract_file to files/frida-server-x86_64"
    end
    
    MAIN->>MAIN: "Wait for all futures to complete"
```

Sources: [build.py:78-92](), [build.py:132-140]()

## Module Creation and Packaging

### Module Property Generation

The `create_module_prop` function generates the `module.prop` file that defines the module metadata for Magisk/KernelSU/APatch:

```
id=magisk-frida
name=MagiskFrida  
version={project_tag}
versionCode={project_tag.replace(".", "").replace("-", "")}
author=ViRb3 & enovella
updateJson=https://github.com/ViRb3/magisk-frida/releases/latest/download/updater.json
description=Run frida-server on boot
```

The `versionCode` is generated by removing dots and hyphens from the version string to create a numeric identifier required by the module framework.

Sources: [build.py:55-65]()

### ZIP Packaging

The `package_module` function creates the final distributable ZIP file using `zipfile.ZipFile` with `ZIP_DEFLATED` compression. The packaging process:

1. **Archive Creation**: Creates `MagiskFrida-{project_tag}.zip` in `PATH_BUILD`
2. **File Walking**: Recursively walks `PATH_BUILD_TMP` directory
3. **Filtering**: Excludes placeholder files (`placeholder`, `.gitkeep`)
4. **Path Mapping**: Preserves directory structure using relative paths
5. **Cleanup**: Removes temporary directory after packaging

Sources: [build.py:108-124]()

## Build Artifacts

### Primary Module ZIP

The main build artifact is `MagiskFrida-{project_tag}.zip` containing:

- `module.prop` - Module metadata and configuration
- Shell scripts from `base/` directory (installation and runtime logic)  
- `files/frida-server-{arch}` - Frida binaries for each architecture
- Other module files and directories from the base template

### Updater Metadata

The `create_updater_json` function generates an `updater.json` file that enables automatic module updates through supported module managers:

```json
{
    "version": "{project_tag}",
    "versionCode": {numeric_version},
    "zipUrl": "https://github.com/ViRb3/magisk-frida/releases/download/{project_tag}/MagiskFrida-{project_tag}.zip",
    "changelog": "https://raw.githubusercontent.com/ViRb3/magisk-frida/master/CHANGELOG.md"
}
```

This metadata allows module managers to check for updates and automatically download newer versions.

Sources: [build.py:94-105]()

## Error Handling and Logging

The build system implements comprehensive logging using Python's `logging` module with thread-aware formatting. Each architecture download runs in its own thread/process and logs progress with the thread name as a prefix.

### Download Caching

The `download_file` function implements basic caching by checking if the target file already exists before attempting download. This prevents redundant downloads during development and testing.

### Exception Propagation

The parallel processing system captures exceptions from worker processes and re-raises them in the main thread to ensure build failures are properly reported.

Sources: [build.py:20-25](), [build.py:28-39](), [build.py:137-139]()

---

# Page: Version Management

# Version Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [release.txt](release.txt)
- [util.py](util.py)

</details>



This document covers the automated version management system that synchronizes MagiskFrida releases with upstream Frida releases. The system automatically detects when new Frida versions are available and creates corresponding project tags to trigger new builds.

For information about the actual build process that follows version management, see [Build Process](#3.1). For details about the CI/CD automation that uses these version decisions, see [CI/CD Pipeline](#3.3).

## Version Strategy

MagiskFrida uses a revision-based versioning scheme that tracks Frida releases while allowing for multiple project releases per Frida version. The version format follows the pattern `{frida_version}-{revision}`, where the revision number increments for each project release based on the same Frida version.

| Component | Example | Description |
|-----------|---------|-------------|
| Frida Version | `16.1.4` | Upstream Frida release tag |
| Project Tag | `16.1.4-1` | First MagiskFrida release for Frida 16.1.4 |
| Next Revision | `16.1.4-2` | Subsequent release if needed |

The system maintains this synchronization through automated checks that compare the latest Frida release against existing project tags, ensuring users always have access to the most current Frida server binaries.

Sources: [main.py:1-46](), [util.py:6-8](), [util.py:69-77]()

## Decision Logic Flow

The version management system implements a two-stage decision process that determines whether a new release is needed and what tag should be assigned.

```mermaid
flowchart TD
    start["main()"] --> fetch["get_last_frida_tag()"]
    fetch --> proj["get_last_project_tag()"]
    proj --> commit["get_last_commit_tag()"]
    
    commit --> check1{"last_frida_tag != strip_revision(last_project_tag)?"}
    check1 -->|Yes| need_tag["Need new tag"]
    check1 -->|No| check2{"last_frida_tag != strip_revision(last_commit_tag) AND commit_message == 'release'?"}
    
    check2 -->|Yes| need_tag
    check2 -->|No| no_tag["No tag needed"]
    
    need_tag --> generate["get_next_revision(last_frida_tag)"]
    generate --> write_file["Write NEW_TAG.txt"]
    write_file --> build["do_build(last_frida_tag, new_project_tag)"]
    
    no_tag --> build_placeholder["do_build(last_frida_tag, '0')"]
    
    build --> end["End"]
    build_placeholder --> end
```

**Version Decision Logic**

The system evaluates two conditions to determine if a new release is required:

1. **Frida Version Mismatch**: When `last_frida_tag` differs from the base version of `last_project_tag` (after stripping revision)
2. **Manual Release Trigger**: When the current commit has a different Frida version than its tag and the commit message is exactly "release"

Sources: [main.py:22-41](), [util.py:21-24](), [util.py:28-31](), [util.py:35-38]()

## Tag Management Components

The version management system relies on several utility functions that interact with Git and GitHub APIs to track and generate version information.

```mermaid
graph TB
    subgraph "External APIs"
        github["GitHub API<br/>frida/frida/releases/latest"]
    end
    
    subgraph "Git Repository"
        tags["Git Tags"]
        commits["Git Commits"]
        head["HEAD Commit"]
    end
    
    subgraph "util.py Functions"
        get_last_frida_tag["get_last_frida_tag()"]
        get_last_project_tag["get_last_project_tag()"]
        get_last_commit_tag["get_last_commit_tag()"]
        get_commit_message["get_commit_message()"]
        strip_revision["strip_revision()"]
        get_next_revision["get_next_revision()"]
        sort_tags["sort_tags()"]
    end
    
    subgraph "Output Files"
        new_tag_file["NEW_TAG.txt"]
        release_file["release.txt"]
    end
    
    github --> get_last_frida_tag
    tags --> get_last_project_tag
    tags --> get_last_commit_tag
    head --> get_last_commit_tag
    head --> get_commit_message
    
    get_last_project_tag --> sort_tags
    get_last_commit_tag --> sort_tags
    get_last_frida_tag --> get_next_revision
    tags --> get_next_revision
    
    get_last_frida_tag --> strip_revision
    get_last_project_tag --> strip_revision
    get_last_commit_tag --> strip_revision
    
    get_next_revision --> new_tag_file
```

**Core Version Management Functions**

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `get_last_frida_tag()` | Fetches latest Frida release from GitHub API | [util.py:21-24]() |
| `get_last_project_tag()` | Gets most recent project tag using Git | [util.py:28-31]() |
| `get_last_commit_tag()` | Gets tag pointing to current commit | [util.py:35-38]() |
| `strip_revision()` | Removes revision suffix from tag | [util.py:7-8]() |
| `get_next_revision()` | Generates next available revision number | [util.py:70-77]() |
| `sort_tags()` | Sorts version tags numerically | [util.py:42-46]() |

Sources: [util.py:12-78](), [main.py:23-25]()

## Revision Number Generation

The system generates revision numbers by incrementing from 1 until it finds an unused tag. This approach ensures unique tags even when multiple releases are needed for the same Frida version.

```mermaid
sequenceDiagram
    participant main as "main.py"
    participant util as "get_next_revision()"
    participant git as "Git Repository"
    
    main->>util: "get_next_revision('16.1.4')"
    util->>util: "i = 1"
    
    loop "Find unused revision"
        util->>util: "new_tag = '16.1.4-{i}'"
        util->>git: "get_last_tag(['16.1.4-1'])"
        git-->>util: "Check if tag exists"
        
        alt "Tag exists"
            util->>util: "i += 1"
        else "Tag not found"
            util-->>main: "Return '16.1.4-1'"
        end
    end
```

The `get_next_revision()` function constructs candidate tags in the format `{frida_version}-{i}` and uses `get_last_tag()` to verify availability. This ensures that revision numbers are assigned sequentially without gaps or conflicts.

Sources: [util.py:69-77](), [util.py:50-53]()

## Integration with Build System

The version management system creates a control file that signals the CI/CD pipeline whether a new release should be published.

| File | Purpose | Created When |
|------|---------|--------------|
| `NEW_TAG.txt` | Contains new tag for release | Version update needed |
| `release.txt` | Tracks current release number | Manual maintenance |

When `main.py` determines that a new release is required, it writes the calculated tag to `NEW_TAG.txt`. The CI/CD pipeline checks for this file's existence to decide whether to create a GitHub release after the build completes.

```mermaid
flowchart LR
    subgraph "Version Management"
        main_py["main.py"]
        decision{"New version needed?"}
        write_tag["Write NEW_TAG.txt"]
    end
    
    subgraph "Build System"
        build_py["build.py"]
        artifacts["Build Artifacts"]
    end
    
    subgraph "CI/CD Pipeline"
        ci_check{"NEW_TAG.txt exists?"}
        github_release["Create GitHub Release"]
        skip_release["Skip Release"]
    end
    
    main_py --> decision
    decision -->|Yes| write_tag
    decision -->|No| build_py
    write_tag --> build_py
    build_py --> artifacts
    artifacts --> ci_check
    ci_check -->|Yes| github_release
    ci_check -->|No| skip_release
```

This design ensures that builds always occur (for testing purposes) but releases are only created when actual version updates are detected.

Sources: [main.py:36-37](), [main.py:41](), [release.txt:1]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [main.py](main.py)
- [util.py](util.py)

</details>



This page documents the automated Continuous Integration and Continuous Deployment (CI/CD) pipeline that builds and releases MagiskFrida modules. The pipeline automatically monitors Frida releases, builds updated modules when needed, and publishes releases to GitHub.

For detailed information about the build process itself, see [Build Process](#3.1). For version management logic, see [Version Management](#3.2). For developer-focused release workflows, see [Release Process](#5.3).

## Overview

The CI/CD pipeline is implemented using GitHub Actions and orchestrates the entire release lifecycle through automated triggers, conditional builds, and smart version management. The system ensures that new MagiskFrida releases are automatically created whenever a new Frida version is detected or when manual releases are triggered.

**Pipeline Workflow**

```mermaid
flowchart TD
    subgraph "Triggers"
        PUSH["push to master"]
        MANUAL["workflow_dispatch"]
        REPO["repository_dispatch"]
    end
    
    subgraph "Environment Setup"
        CHECKOUT["actions/checkout@v4"]
        UV["astral-sh/setup-uv@v4"]
        PYTHON["actions/setup-python@v5"]
    end
    
    subgraph "Build Process"
        MAIN["uv run python3 main.py"]
        NEWTAG["NEW_TAG.txt generation"]
        BUILD["build.py execution"]
    end
    
    subgraph "Artifact Management"
        UPLOAD["actions/upload-artifact@v4"]
        ARTIFACTS["build/ directory"]
    end
    
    subgraph "Release Decision"
        CHECK{"hashFiles('NEW_TAG.txt') != ''"}
        RELEASE["ncipollo/release-action@v1"]
        SKIP["Skip release"]
    end
    
    PUSH --> CHECKOUT
    MANUAL --> CHECKOUT  
    REPO --> CHECKOUT
    
    CHECKOUT --> UV
    UV --> PYTHON
    PYTHON --> MAIN
    
    MAIN --> NEWTAG
    MAIN --> BUILD
    NEWTAG --> UPLOAD
    BUILD --> UPLOAD
    UPLOAD --> ARTIFACTS
    
    ARTIFACTS --> CHECK
    CHECK -->|"NEW_TAG.txt exists"| RELEASE
    CHECK -->|"No NEW_TAG.txt"| SKIP
```

Sources: [.github/workflows/main.yml:1-42]()

## Workflow Configuration

The GitHub Actions workflow is defined in `.github/workflows/main.yml` and uses several key configuration elements:

| Component | Configuration | Purpose |
|-----------|--------------|---------|
| **Triggers** | `push`, `workflow_dispatch`, `repository_dispatch` | Multiple activation methods |
| **Runner** | `ubuntu-latest` | Consistent Linux environment |
| **Python** | Version 3.13 | Modern Python runtime |
| **Package Manager** | `uv` | Fast Python package management |
| **Git Depth** | `fetch-depth: 0` | Full history for version comparisons |

The workflow supports three trigger types:
- **Push to master**: Automatic builds on code changes
- **Manual dispatch**: Developer-initiated builds  
- **Repository dispatch**: External API-triggered builds

Sources: [.github/workflows/main.yml:3-16]()

## Build Orchestration

The core build logic is handled by `main.py`, which implements a sophisticated version checking and tagging system:

**Version Decision Logic**

```mermaid
flowchart TD
    START["main.py execution"]
    
    subgraph "Version Checking"
        FRIDA["get_last_frida_tag()"]
        PROJECT["get_last_project_tag()"]
        COMMIT["get_last_commit_tag()"]
    end
    
    subgraph "Decision Logic"
        COMPARE["Compare Frida vs Project tags"]
        RELEASE_CHECK["Check commit message == 'release'"]
        DECISION{"Tag update needed?"}
    end
    
    subgraph "Tagging Process"
        NEXT["get_next_revision()"]
        WRITE["Write NEW_TAG.txt"]
        BUILD["build.do_build()"]
    end
    
    START --> FRIDA
    START --> PROJECT  
    START --> COMMIT
    
    FRIDA --> COMPARE
    PROJECT --> COMPARE
    COMMIT --> RELEASE_CHECK
    
    COMPARE --> DECISION
    RELEASE_CHECK --> DECISION
    
    DECISION -->|"Yes"| NEXT
    DECISION -->|"No"| BUILD
    
    NEXT --> WRITE
    WRITE --> BUILD
```

The system creates new tags when either:
1. The latest Frida tag doesn't match the project's latest tag
2. The current commit has a "release" message but no matching Frida tag

Sources: [main.py:22-42](), [util.py:21-31]()

## Environment Variables and Artifacts

The pipeline manages several key data flows:

**Environment Variable Setup**
```bash
echo "NEW_TAG=$(cat NEW_TAG.txt)" >> $GITHUB_ENV
```

This command at [.github/workflows/main.yml:28]() extracts the generated tag and makes it available to subsequent workflow steps.

**Artifact Configuration**

| Artifact Type | Path Pattern | Purpose |
|---------------|-------------|---------|
| **Build Directory** | `build/` | Complete build output |
| **Module Archive** | `build/*.zip` | Installable module files |
| **Update Metadata** | `build/updater.json` | Version information |

The workflow uploads all build artifacts regardless of whether a release is created, enabling debugging and manual distribution.

Sources: [.github/workflows/main.yml:30-33](), [.github/workflows/main.yml:39]()

## Conditional Release Logic

The release mechanism uses a sophisticated conditional check:

**Release Decision Flow**

```mermaid
flowchart LR
    MAIN["main.py completes"]
    CHECK["hashFiles('NEW_TAG.txt')"]
    
    subgraph "Release Action"
        ACTION["ncipollo/release-action@v1"]
        TAG["tag: ${{ env.NEW_TAG }}"]
        ARTIFACTS["artifacts: build/*.zip,build/updater.json"]
        BODY["body: frida releases link"]
    end
    
    MAIN --> CHECK
    CHECK -->|"!= ''"| ACTION
    CHECK -->|"== ''"| SKIP["No release created"]
    
    ACTION --> TAG
    ACTION --> ARTIFACTS  
    ACTION --> BODY
```

The `hashFiles('NEW_TAG.txt') != ''` condition at [.github/workflows/main.yml:36]() ensures releases are only created when `main.py` determines a version update is necessary.

**Release Configuration**
- **Tag Source**: Environment variable from `NEW_TAG.txt` content
- **Artifacts**: All `.zip` files and `updater.json` from build directory
- **Release Body**: Links to upstream Frida releases for context

Sources: [.github/workflows/main.yml:35-42]()

## Integration Points

The CI/CD pipeline integrates with several other system components:

| Integration | Component | Interface |
|-------------|-----------|-----------|
| **Version Management** | `util.py` functions | Git commands and GitHub API |
| **Build System** | `build.do_build()` | Module packaging and artifact generation |
| **GitHub Releases** | `ncipollo/release-action` | Automated release publishing |
| **Dependency Management** | `uv` and `pyproject.toml` | Python environment setup |

The pipeline serves as the orchestration layer that coordinates these components into a cohesive automated workflow.

Sources: [main.py:18-19](), [main.py:41](), [.github/workflows/main.yml:18-24]()

---

# Page: Module Architecture

# Module Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [base/action.sh](base/action.sh)
- [base/service.sh](base/service.sh)
- [base/utils.sh](base/utils.sh)

</details>



This document describes the runtime architecture of the MagiskFrida module and how its components operate on Android devices. It covers the shell scripts that manage the Frida server lifecycle, state management, and integration with root frameworks.

For information about building and packaging the module, see [Build System](#3). For installation procedures, see [Getting Started](#2).

## Runtime Component Overview

The MagiskFrida module consists of three primary shell scripts that handle different aspects of the Frida server lifecycle. These components work together to provide automated Frida server management with persistent state tracking.

### Core Component Interaction

```mermaid
graph TB
    subgraph "Root Framework Integration"
        MAGISK["Magisk/KernelSU/APatch"] --> LATESTART["late_start service mode"]
        LATESTART --> SERVICESH["service.sh"]
    end
    
    subgraph "Runtime Scripts"
        SERVICESH --> UTILSSH["utils.sh"]
        ACTIONSH["action.sh"] --> UTILSSH
        UTILSSH --> WAITBOOT["wait_for_boot()"]
        UTILSSH --> CHECKFRIDA["check_frida_is_up()"]
    end
    
    subgraph "Process Management"
        SERVICESH --> FRIDASTART["frida-server -D"]
        ACTIONSH --> FRIDATOGGLE["Start/Stop frida-server"]
        FRIDASTART --> FRIDAPROC["frida-server process"]
        FRIDATOGGLE --> FRIDAPROC
    end
    
    subgraph "State Management"
        CHECKFRIDA --> MODULEPROP["module.prop updates"]
        ACTIONSH --> DISABLEFILE["disable file check"]
        UTILSSH --> LOGFILES["logs/*.log"]
    end
    
    subgraph "External Interface"
        FRIDAPROC --> FRIDACLIENTS["Frida clients"]
        MODULEPROP --> ROOTUI["Root manager UI"]
        LOGFILES --> DEBUGGING["Debug information"]
    end
```

Sources: [base/service.sh:1-17](), [base/action.sh:1-32](), [base/utils.sh:1-45]()

## Process Lifecycle Management

The module implements a sophisticated process lifecycle management system that handles boot integration, process monitoring, and state persistence.

### Boot Sequence and Service Startup

```mermaid
sequenceDiagram
    participant BOOT as "Android Boot"
    participant ROOT as "Root Framework"
    participant SERVICE as "service.sh"
    participant UTILS as "utils.sh"
    participant FRIDA as "frida-server"
    participant PROP as "module.prop"
    
    BOOT->>ROOT: "Boot completed"
    ROOT->>SERVICE: "Execute late_start service"
    SERVICE->>UTILS: "Source utils.sh"
    SERVICE->>UTILS: "wait_for_boot()"
    
    loop "Boot completion check"
        UTILS->>UTILS: "getprop sys.boot_completed"
        alt "Boot not complete"
            UTILS->>UTILS: "sleep 3"
        else "Boot complete"
            UTILS->>SERVICE: "Return"
        end
    end
    
    SERVICE->>FRIDA: "frida-server -D"
    SERVICE->>UTILS: "check_frida_is_up()"
    
    loop "Process verification"
        UTILS->>UTILS: "busybox pgrep frida-server"
        alt "Process found"
            UTILS->>PROP: "Update description (active)"
        else "Process not found"
            UTILS->>UTILS: "sleep 1.5, increment counter"
        end
    end
    
    alt "Timeout reached"
        UTILS->>PROP: "Update description (failed)"
    end
```

Sources: [base/service.sh:9-15](), [base/utils.sh:33-43](), [base/utils.sh:9-31]()

The `wait_for_boot()` function ensures the Frida server only starts after the Android system is fully initialized. It polls the `sys.boot_completed` property with 3-second intervals until the boot process completes.

### Manual Control Interface

The `action.sh` script provides manual control capabilities for users to start or stop the Frida server through root manager interfaces.

```mermaid
flowchart TD
    USER["User action"] --> ACTIONSH["action.sh"]
    ACTIONSH --> DISABLECHECK{"disable file exists?"}
    
    DISABLECHECK -->|Yes| SETDISABLED["Set description: failed"]
    DISABLECHECK -->|No| PROCCHECK["busybox pgrep frida-server"]
    
    PROCCHECK --> RUNNING{"Process running?"}
    RUNNING -->|Yes| KILLPROC["busybox kill -9 $result"]
    RUNNING -->|No| STARTPROC["frida-server -D"]
    
    KILLPROC --> VERIFY["check_frida_is_up(1)"]
    STARTPROC --> VERIFY
    SETDISABLED --> EXIT["exit 0"]
    VERIFY --> UPDATEPROP["Update module.prop"]
```

Sources: [base/action.sh:11-17](), [base/action.sh:19-26](), [base/action.sh:30]()

## State Management System

The module implements file-based state management to provide persistence across reboots and real-time status updates.

### State Tracking Components

| Component | File Path | Purpose | Update Trigger |
|-----------|-----------|---------|----------------|
| Module Status | `module.prop` | User-visible status in root manager | Process state changes |
| Disable State | `disable` | Manual disable flag | User action |
| Service Logs | `logs/service.log` | Boot sequence debugging | Service execution |
| Action Logs | `logs/action.log` | Manual control debugging | User actions |
| Utils Logs | `logs/utils.log` | Utility function debugging | Function calls |

Sources: [base/utils.sh:6](), [base/action.sh:6](), [base/service.sh:6](), [base/action.sh:11](), [base/utils.sh:30]()

### Status Description Updates

The `check_frida_is_up()` function dynamically updates the module description visible in root manager interfaces:

```mermaid
graph LR
    CHECKFUNC["check_frida_is_up()"] --> PGREP["busybox pgrep frida-server"]
    PGREP --> PROCFOUND{"Process found?"}
    
    PROCFOUND -->|Yes| ACTIVEDESC["description=Run frida-server on boot: ✅ (active)"]
    PROCFOUND -->|No| TIMEOUT{"Timeout reached?"}
    
    TIMEOUT -->|Yes| FAILEDDESC["description=Run frida-server on boot: ❌ (failed)"]
    TIMEOUT -->|No| RETRY["Sleep 1.5s, retry"]
    
    ACTIVEDESC --> SEDUPDATE["sed -i update module.prop"]
    FAILEDDESC --> SEDUPDATE
    RETRY --> PGREP
```

Sources: [base/utils.sh:9-31]()

## Integration with Root Frameworks

The module achieves compatibility across multiple root solutions through standardized path management and execution contexts.

### Multi-Root Framework Support

```mermaid
graph TB
    subgraph "Path Configuration"
        PATHVAR["PATH variable"] --> APATCH["/data/adb/ap/bin"]
        PATHVAR --> MAGISK["/data/adb/magisk"]
        PATHVAR --> KSU["/data/adb/ksu/bin"]
    end
    
    subgraph "Execution Contexts"
        LATESTART["late_start service"] --> SERVICESH["service.sh"]
        USERINTERFACE["User interface"] --> ACTIONSH["action.sh"]
        BOTH["Both contexts"] --> UTILSSH["utils.sh"]
    end
    
    subgraph "Framework Detection"
        SERVICESH --> BINPATH["Binary path resolution"]
        ACTIONSH --> BINPATH
        BINPATH --> FRIDAEXEC["frida-server execution"]
        BINPATH --> BUSYBOX["busybox utilities"]
    end
    
    subgraph "Logging System"
        SERVICESH --> SERVICELOG["logs/service.log"]
        ACTIONSH --> ACTIONLOG["logs/action.log"]  
        UTILSSH --> UTILSLOG["logs/utils.log"]
    end
```

Sources: [base/utils.sh:3](), [base/action.sh:3](), [base/service.sh:1-2]()

The `PATH` variable configuration at [base/utils.sh:3]() ensures compatibility with Magisk, KernelSU, and APatch by including all relevant binary directories. This allows the scripts to locate `busybox`, `frida-server`, and other utilities regardless of the root framework in use.

The module operates in two primary execution contexts:
- **Service context**: Automated execution during boot via `service.sh`
- **Action context**: Manual user control via `action.sh`

Both contexts share the utility functions in `utils.sh`, providing consistent behavior and logging across all operations.

---

# Page: Runtime Components

# Runtime Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [base/action.sh](base/action.sh)
- [base/utils.sh](base/utils.sh)

</details>



This document covers the core runtime shell scripts that manage the Frida server lifecycle and provide system integration functionality on Android devices. These components handle process management, status monitoring, and user control interfaces for the running Frida server instance.

For information about how these components integrate with the Android boot process, see [Boot Process Integration](#4.2). For details about the overall file organization, see [File Structure](#4.3).

## Component Architecture

The runtime system consists of two primary shell scripts that work together to provide comprehensive Frida server management:

```mermaid
graph TB
    subgraph "Runtime Components"
        utils[utils.sh] 
        action[action.sh]
    end
    
    subgraph "Core Functions"
        check_frida["check_frida_is_up()"]
        wait_boot["wait_for_boot()"]
        start_stop["Start/Stop Logic"]
    end
    
    subgraph "System Integration"
        modprop[module.prop]
        disable[disable file]
        logs[logs/]
        fridabin["frida-server binary"]
    end
    
    subgraph "External Tools"
        busybox[busybox]
        getprop[getprop]
        pgrep[pgrep]
    end
    
    action -->|sources| utils
    utils --> check_frida
    utils --> wait_boot
    action --> start_stop
    
    check_frida -->|updates| modprop
    start_stop -->|checks| disable
    start_stop -->|manages| fridabin
    
    utils -->|logs to| logs
    action -->|logs to| logs
    
    check_frida -->|uses| pgrep
    start_stop -->|uses| busybox
    wait_boot -->|uses| getprop
```

**Sources:** [base/utils.sh:1-46](), [base/action.sh:1-33]()

## Core Utility Functions

The `utils.sh` script provides foundational functions used throughout the runtime system:

### Process Monitoring

The `check_frida_is_up()` function implements a polling-based approach to verify Frida server status:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `$1` | Timeout in seconds | 4 |

The function uses a counter-based loop [base/utils.sh:11-24]() that:
- Polls `busybox pgrep 'frida-server'` every 1.5 seconds
- Updates `module.prop` with status indicators (✅ active or ❌ failed)
- Provides visual feedback with emoji status messages

### Boot Synchronization

The `wait_for_boot()` function ensures operations only occur after Android system initialization:

```mermaid
sequenceDiagram
    participant WB as wait_for_boot()
    participant GP as getprop
    participant SYS as Android System
    
    loop "Until boot complete"
        WB->>GP: "getprop sys.boot_completed"
        GP->>SYS: "Check boot status"
        SYS->>GP: "Return value"
        GP->>WB: "0 or 1"
        
        alt "boot_completed != 1"
            WB->>WB: "sleep 3"
        else "boot_completed == 1"
            WB->>WB: "break loop"
        end
    end
```

**Sources:** [base/utils.sh:33-43]()

## Action Management System

The `action.sh` script implements the primary user interface for controlling Frida server state:

### State-Based Execution

The script follows a decision tree based on current system state:

```mermaid
flowchart TD
    start[action.sh execution] --> disable_check{"disable file exists?"}
    
    disable_check -->|Yes| disable_exit["Set failed status<br/>Exit"]
    disable_check -->|No| proc_check{"frida-server running?"}
    
    proc_check -->|Yes| stop_server["busybox kill -9 $result<br/>Stop server"]
    proc_check -->|No| start_server["frida-server -D<br/>Start server"]
    
    stop_server --> verify["check_frida_is_up 1"]
    start_server --> verify
    
    verify --> update_prop["Update module.prop status"]
    
    disable_exit --> end_script[Script end]
    update_prop --> end_script
```

**Sources:** [base/action.sh:11-31]()

### Process Management

The script uses `busybox` utilities for reliable process control:

| Operation | Command | Purpose |
|-----------|---------|---------|
| Process detection | `busybox pgrep 'frida-server'` | Find running Frida processes |
| Process termination | `busybox kill -9 $result` | Force-stop Frida server |
| Process startup | `frida-server -D` | Start Frida in daemon mode |

## Runtime Execution Flow

The complete runtime flow integrates both components in a coordinated sequence:

```mermaid
sequenceDiagram
    participant User as User/System
    participant AS as action.sh
    participant US as utils.sh
    participant FS as frida-server
    participant MP as module.prop
    participant LOG as logs/
    
    User->>AS: "Execute action.sh"
    AS->>LOG: "exec 2> action.log"
    AS->>US: "source utils.sh"
    US->>LOG: "exec 2> utils.log"
    
    AS->>AS: "Check disable file"
    
    alt "Not disabled"
        AS->>AS: "busybox pgrep frida-server"
        
        alt "Server running"
            AS->>FS: "busybox kill -9"
            AS->>LOG: "Stopping Frida-server..."
        else "Server not running"
            AS->>FS: "frida-server -D"
            AS->>LOG: "Starting Frida server..."
        end
        
        AS->>US: "check_frida_is_up 1"
        US->>US: "busybox pgrep frida-server"
        US->>MP: "Update description status"
        US->>LOG: "Status check results"
        
    else "Disabled"
        AS->>MP: "Set failed status"
        AS->>LOG: "Frida-server is disable"
    end
```

**Sources:** [base/action.sh:1-33](), [base/utils.sh:9-31]()

## State Management

The runtime components maintain system state through file-based mechanisms:

### Status Persistence

The `module.prop` file serves as the primary state indicator [base/utils.sh:30]():

```
description=Run frida-server on boot: ✅ (active)
description=Run frida-server on boot: ❌ (failed)
```

### Control Mechanisms

| File | Purpose | Location |
|------|---------|----------|
| `disable` | User control flag | `$MODPATH/disable` |
| `module.prop` | Status display | `$MODPATH/module.prop` |
| `utils.log` | Function logging | `$MODPATH/logs/utils.log` |
| `action.log` | Action logging | `$MODPATH/logs/action.log` |

### Environment Configuration

Both scripts establish consistent execution environments [base/utils.sh:2-3](), [base/action.sh:2-3]():

- `MODPATH` resolution from script location
- Extended `PATH` for multiple root solution compatibility
- Comprehensive logging redirection with `set -x`

**Sources:** [base/utils.sh:2-7](), [base/action.sh:2-7]()

---

# Page: Boot Process Integration

# Boot Process Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [base/post-fs-data.sh](base/post-fs-data.sh)
- [base/service.sh](base/service.sh)
- [base/utils.sh](base/utils.sh)

</details>



This document explains how MagiskFrida integrates with Android's boot process to automatically start the Frida server when the device boots. It covers the two-phase boot hook system, boot synchronization mechanisms, and status reporting. For information about the runtime management and control of the Frida server after boot, see [Runtime Components](#4.1).

## Boot Phase Overview

MagiskFrida leverages the standard Magisk module boot hook system, which provides two distinct execution phases during Android startup. The module uses both phases to ensure reliable Frida server initialization.

### Boot Integration Architecture

```mermaid
graph TB
    subgraph AndroidBoot["Android Boot Process"]
        BootStart["Android Boot Start"]
        PostFSData["post-fs-data Phase"]
        LateStart["late_start Phase"]
        BootComplete["Boot Complete<br/>(sys.boot_completed=1)"]
    end
    
    subgraph MagiskHooks["Magisk Boot Hooks"]
        PostFSScript["post-fs-data.sh"]
        ServiceScript["service.sh"]
    end
    
    subgraph ModuleExecution["Module Execution"]
        LogSetup["Logging Setup"]
        UtilsSource["Source utils.sh"]
        WaitBoot["wait_for_boot()"]
        StartFrida["frida-server -D"]
        CheckStatus["check_frida_is_up()"]
        UpdateProp["Update module.prop"]
    end
    
    BootStart --> PostFSData
    PostFSData --> PostFSScript
    PostFSScript --> LogSetup
    
    PostFSData --> LateStart
    LateStart --> ServiceScript
    ServiceScript --> UtilsSource
    UtilsSource --> WaitBoot
    
    WaitBoot --> BootComplete
    BootComplete --> StartFrida
    StartFrida --> CheckStatus
    CheckStatus --> UpdateProp
```

Sources: [base/post-fs-data.sh:1-8](), [base/service.sh:1-17](), [base/utils.sh:33-43]()

## Post-FS-Data Phase

The `post-fs-data.sh` script executes during the early post-fs-data phase of Android boot. This phase occurs after the filesystem is mounted but before most system services are started.

### Post-FS-Data Execution

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Script Path | `$MODPATH/post-fs-data.sh` | Magisk standard hook |
| Logging | Error redirection to `logs/post-fs-data.log` | [base/post-fs-data.sh:5]() |
| Execution Mode | Debug mode with `set -x` | [base/post-fs-data.sh:6]() |
| Primary Function | Logging setup only | Minimal implementation |

The post-fs-data phase is intentionally minimal in this module, serving primarily to establish logging infrastructure for debugging purposes.

Sources: [base/post-fs-data.sh:1-8]()

## Service Phase

The `service.sh` script executes during the late_start service phase, which occurs after the Android system has largely completed initialization. This is where the main Frida server startup logic resides.

### Service Phase Execution Flow

```mermaid
sequenceDiagram
    participant Magisk as "Magisk Framework"
    participant ServiceSh as "service.sh"
    participant UtilsSh as "utils.sh"
    participant Android as "Android System"
    participant FridaServer as "frida-server"
    participant ModuleProp as "module.prop"
    
    Magisk->>ServiceSh: "Execute in late_start mode"
    ServiceSh->>ServiceSh: "Setup logging to logs/service.log"
    ServiceSh->>UtilsSh: "Source utils.sh"
    ServiceSh->>UtilsSh: "Call wait_for_boot()"
    
    loop "Boot Waiting Loop"
        UtilsSh->>Android: "getprop sys.boot_completed"
        Android->>UtilsSh: "Return property value"
        alt "sys.boot_completed != 1"
            UtilsSh->>UtilsSh: "sleep 3"
        else "sys.boot_completed == 1"
            UtilsSh->>ServiceSh: "Boot complete, return"
        end
    end
    
    ServiceSh->>FridaServer: "frida-server -D"
    FridaServer->>FridaServer: "Start in daemon mode"
    ServiceSh->>UtilsSh: "Call check_frida_is_up()"
    
    loop "Status Check Loop"
        UtilsSh->>Android: "busybox pgrep 'frida-server'"
        Android->>UtilsSh: "Return process count"
        alt "Process found"
            UtilsSh->>ModuleProp: "Update description=✅ (active)"
        else "Max retries reached"
            UtilsSh->>ModuleProp: "Update description=❌ (failed)"
        end
    end
```

Sources: [base/service.sh:1-17](), [base/utils.sh:9-31](), [base/utils.sh:33-43]()

## Boot Synchronization

The `wait_for_boot()` function provides critical synchronization to ensure Frida server starts only after Android has fully completed its boot sequence.

### Boot Waiting Mechanism

```mermaid
flowchart TD
    WaitStart["wait_for_boot() called"]
    GetProp["getprop sys.boot_completed"]
    CheckError{"`getprop` exit code != 0?"}
    CheckValue{"`sys.boot_completed` == '1'?"}
    Sleep["sleep 3"]
    ExitError["exit 1"]
    BootReady["Return to caller"]
    
    WaitStart --> GetProp
    GetProp --> CheckError
    CheckError -->|"Yes"| ExitError
    CheckError -->|"No"| CheckValue
    CheckValue -->|"No"| Sleep
    Sleep --> GetProp
    CheckValue -->|"Yes"| BootReady
```

### Boot Synchronization Implementation

| Function | `wait_for_boot()` |
|----------|-------------------|
| Location | [base/utils.sh:33-43]() |
| Property | `sys.boot_completed` |
| Success Value | `"1"` |
| Poll Interval | 3 seconds |
| Error Handling | Exit with code 1 if `getprop` fails |

The function continuously polls the `sys.boot_completed` system property until it reaches the value `"1"`, indicating that Android has finished its boot process.

Sources: [base/utils.sh:33-43]()

## Status Management

After starting the Frida server, the module verifies its operational status and updates the module description to reflect the current state.

### Status Verification Process

The `check_frida_is_up()` function performs process verification and module property updates:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `timeout` | 4 iterations | Maximum check attempts |
| `counter` | 0 | Current attempt counter |
| `sleep` | 1.5 seconds | Delay between checks |

### Status Check Implementation

```mermaid
flowchart TD
    CheckStart["check_frida_is_up() called"]
    SetTimeout["Set timeout (default: 4)"]
    InitCounter["counter = 0"]
    
    LoopCheck["counter < timeout?"]
    PgrepFrida["`busybox pgrep 'frida-server'`"]
    ProcessFound{"`result > 0`?"}
    
    SetActive["`description=✅ (active)`"]
    IncrementCounter["counter++"]
    SleepWait["sleep 1.5"]
    
    TimeoutReached{"`counter >= timeout`?"}
    SetFailed["`description=❌ (failed)`"]
    
    UpdateProp["`sed -i` update module.prop"]
    
    CheckStart --> SetTimeout
    SetTimeout --> InitCounter
    InitCounter --> LoopCheck
    
    LoopCheck -->|"Yes"| PgrepFrida
    LoopCheck -->|"No"| TimeoutReached
    
    PgrepFrida --> ProcessFound
    ProcessFound -->|"Yes"| SetActive
    ProcessFound -->|"No"| IncrementCounter
    
    IncrementCounter --> SleepWait
    SleepWait --> LoopCheck
    
    TimeoutReached -->|"Yes"| SetFailed
    TimeoutReached -->|"No"| UpdateProp
    
    SetActive --> UpdateProp
    SetFailed --> UpdateProp
```

### Module Property States

| Status | Description String | Indicator |
|--------|-------------------|-----------|
| Active | `Run frida-server on boot: ✅ (active)` | Process found |
| Failed | `Run frida-server on boot: ❌ (failed)` | Timeout reached |

The status is written to `$MODPATH/module.prop` using `sed` to replace the existing description line.

Sources: [base/utils.sh:9-31]()

---

# Page: File Structure

# File Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [base/customize.sh](base/customize.sh)
- [base/system/placeholder](base/system/placeholder)
- [base/utils.sh](base/utils.sh)

</details>



This document describes the organization and purpose of files within the MagiskFrida codebase. It covers both the development-time file structure used for building releases and the runtime file structure installed on Android devices. For information about the build process that creates these files, see [Build Process](#3.1). For details about how these files operate during runtime, see [Runtime Components](#4.1).

## Overall File Organization

The MagiskFrida project is organized into distinct layers that serve different phases of the module lifecycle: development, build, and runtime execution.

### Project Structure Overview

```mermaid
graph TB
    subgraph "Repository Root"
        subgraph "Build System"
            BP["build.py<br/>Binary Downloader"]
            MP["main.py<br/>Version Manager"]
            PT["pyproject.toml<br/>Python Config"]
            RT["release.txt<br/>Version Tracking"]
        end
        
        subgraph "Module Base"
            BASE["base/<br/>Module Template"]
            CUST["base/customize.sh<br/>Installation Script"]
            UTILS["base/utils.sh<br/>Runtime Utilities"]
            SYS["base/system/<br/>System Files"]
            PLACE["base/system/placeholder<br/>Git Placeholder"]
        end
        
        subgraph "Generated Artifacts"
            BUILD["build/<br/>Build Output"]
            ZIP["build/MagiskFrida.zip<br/>Module Package"]
            JSON["build/updater.json<br/>Update Metadata"]
        end
        
        subgraph "Documentation"
            README["README.md<br/>User Guide"]
            TROUBLE["TROUBLESHOOTING.md<br/>Debug Guide"]
        end
        
        subgraph "CI/CD"
            GHA[".github/workflows/<br/>GitHub Actions"]
        end
    end
    
    MP -->|"Creates"| RT
    BP -->|"Downloads to"| BUILD
    BASE -->|"Packaged into"| ZIP
    CUST -->|"Included in"| ZIP
    UTILS -->|"Included in"| ZIP
```

**Sources:** [base/customize.sh:1-204](), [base/utils.sh:1-46](), [base/system/placeholder:1-2]()

## Build System Files

The build system files manage version tracking, binary downloads, and module packaging. These files operate during development and CI/CD but are not included in the final module.

| File | Purpose | Key Functions |
|------|---------|---------------|
| `main.py` | Version management and release coordination | Tag comparison, NEW_TAG.txt generation |
| `build.py` | Frida binary download and module packaging | Multi-architecture download, ZIP creation |
| `pyproject.toml` | Python project configuration | Dependencies, tool settings |
| `release.txt` | Release version tracking | Version history maintenance |

### Build Output Structure

```mermaid
graph TB
    subgraph "build/ Directory"
        subgraph "Downloaded Binaries"
            ARM64["frida-server-arm64<br/>ARM64 Binary"]
            ARM["frida-server-arm<br/>ARM Binary"]
            X86["frida-server-x86<br/>x86 Binary"]
            X86_64["frida-server-x86_64<br/>x86_64 Binary"]
        end
        
        subgraph "Module Package"
            ZIP["MagiskFrida.zip<br/>Installable Module"]
            JSON["updater.json<br/>Update Metadata"]
        end
        
        subgraph "Archive Structure"
            META["META-INF/<br/>Module Metadata"]
            FILES["files/<br/>Architecture Binaries"]
            CUST["customize.sh<br/>Installation Logic"]
            MODPROP["module.prop<br/>Module Properties"]
            UTILS["utils.sh<br/>Runtime Functions"]
        end
    end
    
    ARM64 -->|"Packaged into"| FILES
    ARM -->|"Packaged into"| FILES
    X86 -->|"Packaged into"| FILES
    X86_64 -->|"Packaged into"| FILES
    
    FILES -->|"Part of"| ZIP
    META -->|"Part of"| ZIP
    CUST -->|"Part of"| ZIP
    MODPROP -->|"Part of"| ZIP
    UTILS -->|"Part of"| ZIP
```

**Sources:** Referenced from build system architecture diagrams and module packaging process

## Module Base Files

The `base/` directory contains the template files that form the core of the installable module. These files are packaged into the final ZIP and deployed to Android devices.

### Installation Script

The `customize.sh` script handles module installation and architecture detection:

- **Architecture Detection**: Maps Magisk architecture variables to Frida binary names [base/customize.sh:147-153]()
- **Root Solution Detection**: Identifies Magisk, KernelSU, or APatch environments [base/customize.sh:157-171]()
- **Binary Extraction**: Extracts architecture-specific frida-server binary [base/customize.sh:179-180]()
- **Permission Setting**: Configures executable permissions for frida-server [base/customize.sh:192]()

### Runtime Utilities

The `utils.sh` script provides core runtime functions:

- **Process Monitoring**: `check_frida_is_up()` function monitors frida-server status [base/utils.sh:9-31]()
- **Boot Synchronization**: `wait_for_boot()` ensures system readiness [base/utils.sh:33-43]()
- **Status Updates**: Updates module.prop description based on server status [base/utils.sh:17-18,27-28]()
- **Logging**: Redirects stderr to `logs/utils.log` [base/utils.sh:6]()

### System Files Directory

The `base/system/` directory is structured to mirror Android's system hierarchy:

- Contains placeholder file for git tracking [base/system/placeholder:1-2]()
- During installation, populated with `bin/frida-server` executable [base/customize.sh:174-180]()
- Maintains proper SELinux contexts and permissions [base/customize.sh:176-177]()

**Sources:** [base/customize.sh:1-204](), [base/utils.sh:1-46](), [base/system/placeholder:1-2]()

## Installed Module Structure

After installation on an Android device, the module creates a specific directory structure within the root solution's module directory.

### Runtime File Layout

```mermaid
graph TB
    subgraph "Module Directory (/data/adb/modules/MagiskFrida/)"
        subgraph "Core Files"
            MODPROP["module.prop<br/>Module Metadata"]
            CUST["customize.sh<br/>Installation Script"]
            UTILS["utils.sh<br/>Runtime Utilities"]
            SERVICE["service.sh<br/>Boot Service"]
            ACTION["action.sh<br/>Control Interface"]
        end
        
        subgraph "System Mirror"
            SYSBIN["system/bin/<br/>System Binary Path"]
            FRIDA["system/bin/frida-server<br/>Executable Binary"]
        end
        
        subgraph "Runtime Data"
            LOGS["logs/<br/>Log Directory"]
            UTILSLOG["logs/utils.log<br/>Utility Logs"]
            CUSTOMLOG["logs/custom.log<br/>Installation Logs"]
            DISABLE["disable<br/>Disable Flag"]
        end
        
        subgraph "Control Files"
            SKIP["skip_mount<br/>Mount Override"]
            UPDATE["update<br/>Update Flag"]
        end
    end
    
    UTILS -->|"Logs to"| UTILSLOG
    CUST -->|"Logs to"| CUSTOMLOG
    SERVICE -->|"Sources"| UTILS
    ACTION -->|"Sources"| UTILS
    UTILS -->|"Manages"| FRIDA
    ACTION -->|"Checks"| DISABLE
    UTILS -->|"Updates"| MODPROP
```

### File Purposes and Relationships

| File/Directory | Purpose | Created By | Used By |
|----------------|---------|------------|---------|
| `module.prop` | Module metadata and status display | Installation | Root solution UI |
| `system/bin/frida-server` | Frida server executable | `customize.sh` | `utils.sh`, system |
| `logs/` | Runtime logging directory | `customize.sh`, `utils.sh` | Debugging |
| `disable` | Module disable flag | User/`action.sh` | Boot scripts |
| `utils.sh` | Runtime utility functions | Installation | `service.sh`, `action.sh` |

### Log Management

The module implements comprehensive logging for troubleshooting:

- **Installation Logs**: Written to `logs/custom.log` during module installation [base/customize.sh:126]()
- **Runtime Logs**: Utility functions log to `logs/utils.log` [base/utils.sh:6]()
- **Log Directory Creation**: Automatically created if missing [base/customize.sh:123]()

**Sources:** [base/customize.sh:123-127,174-180,199-202](), [base/utils.sh:6,30]()

## File Dependencies and Flow

The following diagram illustrates how files interact during different phases of the module lifecycle:

### Installation and Runtime Flow

```mermaid
sequenceDiagram
    participant ZIP as "MagiskFrida.zip"
    participant CUST as "customize.sh"
    participant UTILS as "utils.sh"
    participant SYS as "system/bin/frida-server"
    participant LOGS as "logs/"
    participant PROP as "module.prop"
    
    Note over ZIP,CUST: Installation Phase
    ZIP->>CUST: Extract and execute
    CUST->>LOGS: Create logs/ directory
    CUST->>SYS: Extract architecture-specific binary
    CUST->>SYS: Set permissions (0755)
    CUST->>PROP: Update status if disabled
    
    Note over UTILS,PROP: Runtime Phase
    UTILS->>LOGS: Redirect stderr to utils.log
    UTILS->>SYS: Check frida-server process
    UTILS->>PROP: Update description with status
    SYS->>UTILS: Return process status
    
    Note over CUST,PROP: Configuration Phase
    CUST->>UTILS: Include in module package
    UTILS->>PROP: Provide status update function
```

**Sources:** [base/customize.sh:123-127,174-181,199-202](), [base/utils.sh:6,9-31]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [pyproject.toml](pyproject.toml)
- [util.py](util.py)

</details>



This document provides guidance for developers who want to contribute to or modify MagiskFrida. It covers the development environment setup, core development workflow, and the automated version management system that powers the project.

For information about the broader build system architecture, see [Build System](#3). For details about the CI/CD automation, see [CI/CD Pipeline](#3.3). For comprehensive setup instructions, see [Development Setup](#5.1).

## Development Environment

MagiskFrida uses Python 3.12+ with minimal dependencies to maintain a lightweight development experience. The project is configured using modern Python tooling with `pyproject.toml`.

### Core Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| `requests` | >=2.32.3 | GitHub API interactions for Frida releases |
| `ruff` | >=0.8.2 | Code linting and formatting (dev only) |

The project requires Python 3.12 or higher and uses `requests` for HTTP calls to the GitHub API when checking Frida releases.

**Sources:** [pyproject.toml:1-9]()

## Development Workflow

The development workflow centers around the automated version management system implemented in `main.py` and supporting utilities in `util.py`. The system automatically detects when Frida releases new versions and triggers builds accordingly.

### Core Development Flow

```mermaid
flowchart TD
    DEV["Developer"] --> COMMIT["git commit"]
    COMMIT --> TRIGGER["main.py execution"]
    
    subgraph "Version Detection"
        TRIGGER --> get_last_frida_tag["get_last_frida_tag()"]
        TRIGGER --> get_last_project_tag["get_last_project_tag()"]
        TRIGGER --> get_last_commit_tag["get_last_commit_tag()"]
    end
    
    subgraph "Decision Logic"
        get_last_frida_tag --> COMPARE["Compare versions"]
        get_last_project_tag --> COMPARE
        get_last_commit_tag --> COMPARE
        COMPARE --> CHECK_RELEASE["Check commit message"]
    end
    
    subgraph "Build Trigger"
        CHECK_RELEASE --> DECISION{"Need new tag?"}
        DECISION -->|Yes| get_next_revision["get_next_revision()"]
        DECISION -->|No| BUILD_PLACEHOLDER["Build with placeholder"]
        get_next_revision --> WRITE_TAG["Write NEW_TAG.txt"]
        WRITE_TAG --> do_build["build.do_build()"]
        BUILD_PLACEHOLDER --> do_build
    end
    
    do_build --> ARTIFACTS["Build artifacts"]
```

**Sources:** [main.py:22-45]()

### Function Relationships

The codebase maintains clean separation between version management logic and utility functions:

```mermaid
graph TB
    subgraph "main.py"
        main_func["main()"]
    end
    
    subgraph "util.py - GitHub API"
        get_last_github_tag["get_last_github_tag(project_name)"]
        get_last_frida_tag["get_last_frida_tag()"]
    end
    
    subgraph "util.py - Git Operations"
        exec_git_command["exec_git_command(command_with_args)"]
        get_last_tag["get_last_tag(filter_args)"]
        get_last_project_tag["get_last_project_tag()"]
        get_last_commit_tag["get_last_commit_tag()"]
        get_commit_message["get_commit_message()"]
    end
    
    subgraph "util.py - Version Processing"
        strip_revision["strip_revision(tag)"]
        sort_tags["sort_tags(tags)"]
        get_next_revision["get_next_revision(current_tag)"]
    end
    
    subgraph "build.py"
        do_build["do_build(frida_tag, project_tag)"]
    end
    
    %% Main function calls
    main_func --> get_last_frida_tag
    main_func --> get_last_project_tag
    main_func --> get_last_commit_tag
    main_func --> strip_revision
    main_func --> get_next_revision
    main_func --> get_commit_message
    main_func --> do_build
    
    %% Utility function relationships
    get_last_frida_tag --> get_last_github_tag
    get_last_project_tag --> get_last_tag
    get_last_commit_tag --> get_last_tag
    get_last_tag --> exec_git_command
    get_last_tag --> sort_tags
    get_commit_message --> exec_git_command
    get_next_revision --> get_last_tag
```

**Sources:** [main.py:18-44](), [util.py:1-78]()

## Version Management System

The automated version management system is the core innovation of MagiskFrida, enabling zero-maintenance tracking of Frida releases.

### Version Decision Logic

The system implements sophisticated logic to determine when new releases are needed:

| Condition | Action | Trigger File |
|-----------|--------|--------------|
| Frida tag ≠ Project tag | Create new release | `NEW_TAG.txt` |
| Commit message = "release" AND no matching tag | Create new release | `NEW_TAG.txt` |
| All versions match | Build without release | None |

### Tag Format and Revision System

MagiskFrida uses a revision-based tagging system to handle multiple releases for the same Frida version:

```
Frida Version: 16.1.4
MagiskFrida Tags: 16.1.4-1, 16.1.4-2, 16.1.4-3, ...
```

The `get_next_revision()` function implements an incremental search to find the next available revision number.

**Sources:** [main.py:28-37](), [util.py:69-78]()

### GitHub API Integration

The system queries the GitHub API to retrieve the latest Frida release information:

```python
# util.py implementation pattern
releases_url = f"https://api.github.com/repos/{project_name}/releases/latest"
releases = requests.get(releases_url).json()
last_release = releases["tag_name"]
```

**Sources:** [util.py:12-17]()

## Local Development and Testing

### Running the Version Check

Execute the main script to test version detection logic:

```bash
python main.py
```

This will:
1. Check current Frida version via GitHub API
2. Compare with local project tags
3. Determine if a new release is needed
4. Create `NEW_TAG.txt` if tagging is required
5. Trigger the build process

### Development Dependencies

Install development dependencies for code quality:

```bash
pip install -e .[dev]
```

This installs `ruff` for linting and code formatting.

### Git Requirements

The version management system requires `git` to be available in the system PATH. The following git operations are used:

| Operation | Purpose |
|-----------|---------|
| `git tag -l` | List all project tags |
| `git tag -l --points-at HEAD` | Get tags for current commit |
| `git log --format=%B -n 1 HEAD` | Get current commit message |

**Sources:** [main.py:15](), [util.py:51-66]()

## Key Development Concepts

### NEW_TAG.txt Mechanism

The `NEW_TAG.txt` file serves as a communication mechanism between the version management system and the CI/CD pipeline. When this file exists, it signals that a new GitHub release should be created.

### Revision Stripping

The `strip_revision()` function removes the revision suffix (`-1`, `-2`, etc.) to compare base Frida versions, enabling proper version matching logic.

### Tag Sorting

The `sort_tags()` function implements version-aware sorting using regex splitting and integer comparison, ensuring that `1.11` correctly sorts after `1.9`.

**Sources:** [util.py:6-8](), [util.py:41-46](), [main.py:35-37]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document provides instructions for setting up a local development environment for the MagiskFrida project. It covers Python dependency installation, development tooling configuration, and basic workflow setup for contributors and maintainers.

For information about the overall project structure and codebase organization, see [Project Structure](#5.2). For details about how releases are created and managed, see [Release Process](#5.3).

## Prerequisites

The MagiskFrida project requires Python 3.12 or higher, as specified in the project configuration. This requirement ensures compatibility with modern Python features used throughout the codebase.

**System Requirements:**
- Python >= 3.12
- `uv` package manager (recommended) or `pip`
- Git for version control

Sources: [pyproject.toml:4]()

## Package Management

The project uses `uv` as the preferred package manager, evidenced by the presence of a `uv.lock` file that contains resolved dependency versions. The `uv` tool provides faster dependency resolution and installation compared to traditional `pip`.

### Development Environment Setup Flow

```mermaid
flowchart TD
    START["Developer Machine"] --> PYTHON["Python >=3.12 Installed"]
    PYTHON --> UV["Install uv Package Manager"]
    UV --> CLONE["git clone magisk-frida"]
    CLONE --> INSTALL["uv sync"]
    INSTALL --> DEPS["Dependencies Installed"]
    DEPS --> RUFF["ruff Available for Linting"]
    DEPS --> REQUESTS["requests Available for HTTP"]
    RUFF --> READY["Development Environment Ready"]
    REQUESTS --> READY
    
    READY --> DEV1["Run main.py"]
    READY --> DEV2["Run build.py"]
    READY --> DEV3["Run ruff check"]
```

Sources: [pyproject.toml:1-9](), [uv.lock:1-128]()

## Dependencies

The project maintains two categories of dependencies defined in the project configuration:

### Core Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `requests` | >= 2.32.3 | HTTP client for GitHub API interactions |

### Development Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `ruff` | >= 0.8.2 | Python linting and code formatting |

### Dependency Resolution Tree

```mermaid
graph TB
    PROJECT["magisk-frida Project"] --> REQUESTS["requests >=2.32.3"]
    PROJECT --> RUFF["ruff >=0.8.2 (dev)"]
    
    REQUESTS --> CERTIFI["certifi 2024.8.30"]
    REQUESTS --> CHARSET["charset-normalizer 3.4.0"]
    REQUESTS --> IDNA["idna 3.10"]
    REQUESTS --> URLLIB3["urllib3 2.2.3"]
    
    subgraph "Runtime Dependencies"
        CERTIFI
        CHARSET
        IDNA
        URLLIB3
    end
    
    subgraph "Development Tools"
        RUFF
    end
```

Sources: [pyproject.toml:5,8](), [uv.lock:62-76,81-93,96-118]()

## Installation Steps

### Using uv (Recommended)

1. **Install uv package manager:**
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

2. **Clone the repository:**
   ```bash
   git clone https://github.com/ViRb3/magisk-frida.git
   cd magisk-frida
   ```

3. **Install dependencies:**
   ```bash
   uv sync
   ```

This command reads both `pyproject.toml` and `uv.lock` to install exact dependency versions, ensuring reproducible builds across development environments.

### Using pip (Alternative)

If `uv` is not available, traditional `pip` installation is supported:

```bash
pip install -e ".[dev]"
```

This installs the project in editable mode with development dependencies.

Sources: [pyproject.toml:1-9](), [uv.lock:1-3]()

## Development Tools Configuration

### Code Quality with ruff

The project uses `ruff` for Python code linting and formatting. After dependency installation, `ruff` commands become available:

**Lint checking:**
```bash
ruff check .
```

**Automatic formatting:**
```bash
ruff format .
```

The `ruff` configuration can be added to `pyproject.toml` if custom rules are needed, though the project currently uses default settings.

### Project Structure Integration

The development environment integrates with the build system components:

```mermaid
graph LR
    DEV["Development Environment"] --> MAIN["main.py Execution"]
    DEV --> BUILD["build.py Execution"]
    DEV --> LINT["ruff Linting"]
    
    MAIN --> REQUESTS_LIB["requests Library"]
    BUILD --> REQUESTS_LIB
    
    REQUESTS_LIB --> GITHUB_API["GitHub API Calls"]
    LINT --> CODE_QUALITY["Code Quality Checks"]
    
    subgraph "External Services"
        GITHUB_API
    end
    
    subgraph "Quality Assurance"
        CODE_QUALITY
    end
```

Sources: [pyproject.toml:5,8]()

## Verification

After completing the setup, verify the development environment by running core components:

**Test version management:**
```bash
python main.py
```

**Test build system:**
```bash
python build.py
```

**Verify linting:**
```bash
ruff check --version
```

These commands should execute without import errors, confirming that all dependencies are properly installed and the development environment is functional.

Sources: [pyproject.toml:1-9]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [build.py](build.py)
- [pyproject.toml](pyproject.toml)

</details>



This document explains the organization of the MagiskFrida codebase and development workflow. It covers the repository structure, core Python components, and how the various files work together to create an automated Frida deployment system. For information about the runtime module components that run on Android devices, see [Module Architecture](#4). For details about setting up a development environment, see [Development Setup](#5.1).

## Repository Structure Overview

The MagiskFrida project follows a clean separation between development tooling and runtime components. The repository root contains Python build scripts and configuration files, while the Android module components are organized in a separate directory structure.

```mermaid
graph TD
    subgraph "Repository Root"
        build_py["build.py<br/>Build Orchestrator"]
        main_py["main.py<br/>Version Manager"]
        pyproject["pyproject.toml<br/>Python Config"]
        gitignore[".gitignore<br/>VCS Config"]
        changelog["CHANGELOG.md<br/>Release Notes"]
    end
    
    subgraph "Generated Artifacts"
        downloads["downloads/<br/>Frida Binaries"]
        build_dir["build/<br/>Module Packages"]
        build_tmp["build/tmp/<br/>Staging Area"]
    end
    
    subgraph "Module Components"
        base["base/<br/>Shell Scripts"]
        files["files/<br/>Architecture Binaries"]
        module_prop["module.prop<br/>Magisk Metadata"]
    end
    
    subgraph "CI/CD Integration"
        actions[".github/workflows/<br/>GitHub Actions"]
        release_txt["NEW_TAG.txt<br/>Release Trigger"]
        updater["updater.json<br/>Update Metadata"]
    end
    
    build_py -->|"Creates"| build_dir
    build_py -->|"Downloads to"| downloads
    build_py -->|"Stages in"| build_tmp
    main_py -->|"Generates"| release_txt
    base -->|"Copied to"| build_tmp
    pyproject -->|"Configures"| build_py
    actions -->|"Executes"| main_py
    build_py -->|"Generates"| updater
```

**Sources:** [build.py:14-18](), [pyproject.toml:1-8](), [.gitignore:1-5]()

## Core Development Components

The project's core functionality is implemented in Python scripts that handle version management and build automation. These components work together to monitor Frida releases and package updated modules.

### Python Build System

```mermaid
graph LR
    subgraph "Build Pipeline"
        download_file["download_file()<br/>HTTP Client"]
        extract_file["extract_file()<br/>LZMA Extractor"]
        fill_module["fill_module()<br/>Architecture Handler"]
        create_module["create_module()<br/>Base Copier"]
        package_module["package_module()<br/>ZIP Creator"]
    end
    
    subgraph "Configuration Management"
        create_module_prop["create_module_prop()<br/>Metadata Generator"]
        create_updater_json["create_updater_json()<br/>Update Config"]
    end
    
    subgraph "Path Constants"
        PATH_BASE["PATH_BASE<br/>Project Root"]
        PATH_BUILD["PATH_BUILD<br/>Output Directory"]
        PATH_DOWNLOADS["PATH_DOWNLOADS<br/>Cache Directory"]
        PATH_BUILD_TMP["PATH_BUILD_TMP<br/>Staging Directory"]
    end
    
    subgraph "Orchestration"
        do_build["do_build()<br/>Main Controller"]
        executor["ProcessPoolExecutor<br/>Parallel Downloader"]
    end
    
    do_build -->|"Calls"| create_module
    do_build -->|"Submits to"| executor
    executor -->|"Executes"| fill_module
    fill_module -->|"Uses"| download_file
    fill_module -->|"Uses"| extract_file
    create_module -->|"Uses"| create_module_prop
    do_build -->|"Calls"| package_module
    do_build -->|"Calls"| create_updater_json
    
    PATH_BASE -->|"Defines"| PATH_BUILD
    PATH_BASE -->|"Defines"| PATH_DOWNLOADS
    PATH_BUILD -->|"Contains"| PATH_BUILD_TMP
```

**Sources:** [build.py:28-40](), [build.py:55-66](), [build.py:126-144]()

## Build System Architecture

The build system processes multiple Android architectures in parallel and packages them into a single module. The architecture detection and binary selection happens at runtime on the target device.

### Multi-Architecture Build Process

| Component | Function | Input | Output |
|-----------|----------|-------|--------|
| `download_file()` | Downloads Frida binaries | GitHub release URLs | Compressed archives |
| `extract_file()` | Decompresses archives | LZMA files | Raw binaries |
| `fill_module()` | Per-architecture processing | Architecture string | Staged binary |
| `package_module()` | Creates final ZIP | Staged files | Module package |

```mermaid
sequenceDiagram
    participant do_build as "do_build()"
    participant executor as "ProcessPoolExecutor"
    participant fill_module as "fill_module()"
    participant download_file as "download_file()"
    participant extract_file as "extract_file()"
    
    note over do_build: "Initialize build environment"
    do_build->>do_build: "create_module(project_tag)"
    
    note over do_build,executor: "Parallel architecture processing"
    loop "for arch in ['arm', 'arm64', 'x86', 'x86_64']"
        do_build->>executor: "submit(fill_module, arch, frida_tag, project_tag)"
        executor->>fill_module: "execute with threading.setName(arch)"
        fill_module->>download_file: "frida-server-{frida_tag}-android-{arch}.xz"
        download_file-->>fill_module: "cached or downloaded file"
        fill_module->>extract_file: "archive_path, dest_path"
        extract_file-->>fill_module: "extracted binary"
    end
    
    note over do_build: "Package and finalize"
    do_build->>do_build: "package_module(project_tag)"
    do_build->>do_build: "create_updater_json(project_tag)"
```

**Sources:** [build.py:78-92](), [build.py:132-139](), [build.py:108-123]()

## Configuration and Dependencies

The project uses modern Python packaging standards with `pyproject.toml` for dependency management and development tooling configuration.

### Project Configuration Structure

```mermaid
graph TD
    subgraph "pyproject.toml Configuration"
        project["[project]<br/>name, version, python_req"]
        deps["dependencies<br/>requests>=2.32.3"]
        dev_deps["[dependency-groups]<br/>dev: ruff>=0.8.2"]
    end
    
    subgraph "Runtime Dependencies"
        requests["requests<br/>HTTP library"]
        stdlib["stdlib<br/>pathlib, threading, zipfile"]
    end
    
    subgraph "Development Dependencies"
        ruff["ruff<br/>Code linting"]
        python_ver["Python >=3.12<br/>Language version"]
    end
    
    project -->|"Requires"| deps
    project -->|"Dev requires"| dev_deps
    deps -->|"Imports"| requests
    project -->|"Uses"| stdlib
    dev_deps -->|"Configures"| ruff
    project -->|"Enforces"| python_ver
```

**Sources:** [pyproject.toml:1-8]()

## Development Workflow Integration

The codebase is designed to integrate seamlessly with CI/CD pipelines while supporting local development. File organization supports both automated and manual build processes.

### Build Output Management

The build system creates a structured output directory that supports both development testing and production releases:

```mermaid
graph TB
    subgraph "Build Outputs"
        PATH_BUILD["build/<br/>Output Directory"]
        module_zip["MagiskFrida-{version}.zip<br/>Release Package"]
        updater_json["updater.json<br/>Update Metadata"]
        PATH_BUILD_TMP["build/tmp/<br/>Staging (Temporary)"]
    end
    
    subgraph "Download Cache"
        PATH_DOWNLOADS["downloads/<br/>Cached Binaries"]
        frida_archives["frida-server-*.xz<br/>Architecture Binaries"]
    end
    
    subgraph "Version Control"
        gitignore_build[".gitignore<br/>Excludes build/"]
        gitignore_downloads[".gitignore<br/>Excludes downloads/"]
    end
    
    PATH_BUILD -->|"Contains"| module_zip
    PATH_BUILD -->|"Contains"| updater_json
    PATH_BUILD -->|"Contains"| PATH_BUILD_TMP
    PATH_DOWNLOADS -->|"Contains"| frida_archives
    gitignore_build -->|"Excludes"| PATH_BUILD
    gitignore_downloads -->|"Excludes"| PATH_DOWNLOADS
```

**Sources:** [build.py:14-18](), [.gitignore:2-3](), [build.py:111-123]()

The project structure demonstrates a clear separation of concerns between development tooling, build artifacts, and runtime components. The Python build system handles complex multi-architecture packaging while maintaining a simple interface for CI/CD integration. File organization follows Python community standards and supports both automated and manual development workflows.

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [main.py](main.py)
- [release.txt](release.txt)
- [util.py](util.py)

</details>



This document covers the automated release management system that monitors Frida releases and creates corresponding MagiskFrida releases. The system automatically detects new Frida versions, creates appropriate project tags, and publishes releases through GitHub Actions.

For information about the build system that packages the releases, see [Build System](#3). For details about setting up the development environment, see [Development Setup](#5.1).

## Release Workflow Overview

The MagiskFrida release process operates on a fully automated pipeline that monitors the upstream Frida project and creates releases when new versions are detected. The system uses a sophisticated tagging strategy to track both Frida versions and project revisions.

### Automated Release Pipeline

```mermaid
flowchart TD
    subgraph "Trigger Events"
        PUSH["Git Push to master"] 
        DISPATCH["workflow_dispatch"]
        REPO_DISPATCH["repository_dispatch"]
    end
    
    subgraph "Version Detection"
        MAIN_PY["main.py"]
        GET_FRIDA["get_last_frida_tag()"]
        GET_PROJECT["get_last_project_tag()"] 
        GET_COMMIT["get_last_commit_tag()"]
        CHECK_RELEASE["Check commit message == 'release'"]
    end
    
    subgraph "Tagging Decision"
        COMPARE["Compare versions"]
        NEED_TAG{"Need new tag?"}
        NEXT_REV["get_next_revision()"]
        NEW_TAG_TXT["Write NEW_TAG.txt"]
    end
    
    subgraph "Build & Deploy"
        BUILD["build.do_build()"]
        CI_CHECK{"NEW_TAG.txt exists?"}
        GITHUB_RELEASE["Create GitHub Release"]
        UPLOAD["Upload artifacts"]
    end
    
    PUSH --> MAIN_PY
    DISPATCH --> MAIN_PY
    REPO_DISPATCH --> MAIN_PY
    
    MAIN_PY --> GET_FRIDA
    MAIN_PY --> GET_PROJECT
    MAIN_PY --> GET_COMMIT
    MAIN_PY --> CHECK_RELEASE
    
    GET_FRIDA --> COMPARE
    GET_PROJECT --> COMPARE
    GET_COMMIT --> COMPARE
    CHECK_RELEASE --> COMPARE
    
    COMPARE --> NEED_TAG
    NEED_TAG -->|Yes| NEXT_REV
    NEED_TAG -->|No| BUILD
    NEXT_REV --> NEW_TAG_TXT
    NEW_TAG_TXT --> BUILD
    
    BUILD --> CI_CHECK
    CI_CHECK -->|Yes| GITHUB_RELEASE
    CI_CHECK -->|No| UPLOAD
    GITHUB_RELEASE --> UPLOAD
```

**Sources:** [main.py:1-46](), [.github/workflows/main.yml:1-42](), [util.py:1-78]()

## Version Detection Logic

The release system implements a dual-condition check to determine when new releases are needed. The logic in `main.py` evaluates both Frida version alignment and manual release triggers.

### Version Comparison Algorithm

The system compares three key version points:

| Version Type | Function | Purpose |
|--------------|----------|---------|
| Frida Version | `get_last_frida_tag()` | Latest upstream Frida release |
| Project Version | `get_last_project_tag()` | Latest MagiskFrida release |
| Commit Version | `get_last_commit_tag()` | Tag on current commit |

The release decision logic [main.py:28-31]() triggers a new release when either:

1. **Version Mismatch**: `last_frida_tag != strip_revision(last_project_tag)`
2. **Manual Release**: `last_frida_tag != strip_revision(last_commit_tag)` AND commit message equals "release"

### Tag Format and Revision System

MagiskFrida uses a revision-based tagging system to handle multiple releases for the same Frida version:

```mermaid
graph LR
    subgraph "Frida Versions"
        F1["16.1.4"]
        F2["16.1.5"] 
        F3["16.1.6"]
    end
    
    subgraph "MagiskFrida Tags"
        P1["16.1.4-1"]
        P2["16.1.4-2"]
        P3["16.1.5-1"]
        P4["16.1.6-1"]
        P5["16.1.6-2"]
    end
    
    F1 --> P1
    F1 --> P2
    F2 --> P3
    F3 --> P4
    F3 --> P5
```

The `get_next_revision()` function [util.py:69-77]() automatically increments the revision number to handle multiple releases for the same Frida version.

**Sources:** [main.py:22-42](), [util.py:6-8](), [util.py:69-77]()

## GitHub API Integration

The version detection system relies heavily on GitHub API calls to monitor upstream releases and manage project tags.

### API Functions

```mermaid
classDiagram
    class UtilityFunctions {
        +get_last_github_tag(project_name)
        +get_last_frida_tag()
        +get_last_project_tag()
        +get_last_commit_tag()
        +strip_revision(tag)
        +sort_tags(tags)
        +get_next_revision(current_tag)
    }
    
    class GitCommands {
        +exec_git_command(command_with_args)
        +get_commit_message()
        +get_last_tag(filter_args)
    }
    
    class ExternalAPIs {
        GitHub_API: "api.github.com/repos/{project}/releases/latest"
        Frida_Releases: "frida/frida"
    }
    
    UtilityFunctions --> GitCommands
    UtilityFunctions --> ExternalAPIs
```

The `get_last_github_tag()` function [util.py:11-17]() makes REST API calls to GitHub's releases endpoint, specifically targeting `https://api.github.com/repos/frida/frida/releases/latest` for Frida version monitoring.

**Sources:** [util.py:11-24](), [util.py:49-66]()

## CI/CD Pipeline Integration

The GitHub Actions workflow [.github/workflows/main.yml:1-42]() orchestrates the entire release process through a series of automated steps.

### Workflow Execution Steps

```mermaid
sequenceDiagram
    participant GHA as "GitHub Actions"
    participant MAIN as "main.py"
    participant UTIL as "util.py"
    participant BUILD as "build.py"
    participant GH as "GitHub Releases"
    
    Note over GHA: Workflow triggered
    GHA->>GHA: "Install uv & Python 3.13"
    GHA->>MAIN: "uv run python3 main.py"
    
    MAIN->>UTIL: "get_last_frida_tag()"
    UTIL-->>MAIN: "16.1.6"
    MAIN->>UTIL: "get_last_project_tag()"
    UTIL-->>MAIN: "16.1.5-1"
    
    alt Version mismatch detected
        MAIN->>MAIN: "Create NEW_TAG.txt"
        Note over MAIN: "16.1.6-1"
    end
    
    MAIN->>BUILD: "do_build(frida_tag, project_tag)"
    BUILD-->>MAIN: "Build artifacts created"
    
    GHA->>GHA: "Upload build/ artifacts"
    
    alt NEW_TAG.txt exists
        GHA->>GH: "Create release with tag"
        Note over GH: "Upload *.zip and updater.json"
    end
```

### Environment Variable Handling

The workflow extracts the new tag from `NEW_TAG.txt` [.github/workflows/main.yml:28]() and sets it as the `NEW_TAG` environment variable for use in the release step [.github/workflows/main.yml:40]().

**Sources:** [.github/workflows/main.yml:25-42]()

## Manual Release Process

While the system operates automatically, developers can trigger manual releases through specific commit patterns and workflow dispatch events.

### Manual Trigger Methods

| Method | Trigger | Use Case |
|--------|---------|-----------|
| Commit Message | Commit with message "release" | Force release without Frida version change |
| Workflow Dispatch | GitHub UI manual trigger | On-demand build without code changes |
| Repository Dispatch | External API trigger | Integration with external systems |

### Manual Release Workflow

When a commit message equals "release" [main.py:30](), the system bypasses the normal version comparison and forces tag creation. This allows for:

- Hotfixes to existing Frida versions
- Build system improvements
- Module configuration updates

The manual release still follows the revision numbering system, ensuring proper version progression.

**Sources:** [main.py:28-31](), [.github/workflows/main.yml:6-8]()

## Release Artifacts and Distribution

The release process generates standardized artifacts that are uploaded to GitHub Releases for distribution to end users.

### Artifact Structure

The CI workflow [.github/workflows/main.yml:39]() uploads specific artifacts from the `build/` directory:

- `*.zip` files containing the packaged Magisk module
- `updater.json` providing metadata for update managers

### Release Metadata

Each GitHub release includes:
- **Tag**: Generated project version (e.g., `16.1.6-1`)
- **Body**: Link to upstream Frida releases (`https://github.com/frida/frida/releases`)
- **Artifacts**: Module ZIP and updater JSON

The release body [.github/workflows/main.yml:41]() automatically links to the Frida project releases page, helping users understand the underlying Frida version changes.

**Sources:** [.github/workflows/main.yml:35-42]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
- [base/META-INF/com/google/android/updater-script](base/META-INF/com/google/android/updater-script)
- [base/utils.sh](base/utils.sh)

</details>



This document provides diagnostic procedures and solutions for common MagiskFrida issues. It covers installation problems, runtime failures, and methods for collecting diagnostic information. For installation instructions, see [Installation](#2.1). For understanding the module architecture, see [Module Architecture](#4).

## Overview of Common Issues

MagiskFrida troubleshooting typically falls into several categories based on the system's architecture:

```mermaid
flowchart TD
    START["MagiskFrida Issue"] --> INSTALL{{"Installation Failed?"}}
    START --> RUNTIME{{"Runtime Failed?"}}
    START --> DETECTION{{"Detection Failed?"}}
    
    INSTALL -->|"Yes"| ARCH["Architecture Mismatch"]
    INSTALL -->|"Yes"| PERM["Permission Issues"]
    INSTALL -->|"Yes"| ROOT["Root Framework Issues"]
    
    RUNTIME -->|"Yes"| BOOT["Boot Integration Failed"]
    RUNTIME -->|"Yes"| FRIDAPROC["frida-server Process Issues"]
    RUNTIME -->|"Yes"| WAITBOOT["wait_for_boot Timeout"]
    
    DETECTION -->|"Yes"| ADB["ADB Connection Issues"]
    DETECTION -->|"Yes"| FRIDACLIENT["Frida Client Connection"]
    
    ARCH --> LOGS["Check logs/utils.log"]
    PERM --> LOGS
    ROOT --> LOGS
    BOOT --> LOGS
    FRIDAPROC --> CHECKUP["check_frida_is_up function"]
    WAITBOOT --> BOOTPROP["sys.boot_completed property"]
    ADB --> EXTERNAL["External Tools"]
    FRIDACLIENT --> EXTERNAL
    
    LOGS --> SOLUTION["Apply Solution"]
    CHECKUP --> SOLUTION
    BOOTPROP --> SOLUTION
    EXTERNAL --> SOLUTION
```

**Troubleshooting Flow Diagram**

Sources: [base/utils.sh:9-31](), [base/utils.sh:33-43]()

## Initial Diagnostic Steps

Before investigating specific issues, perform these baseline checks from the existing troubleshooting guide:

| Check | Command | Expected Result |
|-------|---------|----------------|
| ADB connectivity | `adb devices` | Device listed |
| ADB shell access | `adb shell` | Working shell prompt |
| Manual frida-server | Run frida-server via ADB | Process starts successfully |
| Root framework | Check Magisk/KernelSU status | Framework active and stable |
| ROM compatibility | Verify AOSP-based ROM | Compatible Android variant |

Additional checks specific to MagiskFrida:

| Component | Check Location | Purpose |
|-----------|----------------|---------|
| Module status | Magisk/KernelSU manager | Module enabled |
| Architecture match | Module logs | Correct binary selected |
| Boot completion | `getprop sys.boot_completed` | System fully booted |
| Process status | `pgrep frida-server` | frida-server running |

Sources: [TROUBLESHOOTING.md:3-9]()

## Runtime Diagnostic Functions

The module includes built-in diagnostic functions that provide detailed status information:

```mermaid
sequenceDiagram
    participant BOOT as "Android Boot"
    participant SERVICE as "service.sh"
    participant UTILS as "utils.sh"
    participant PROP as "module.prop"
    participant LOG as "logs/utils.log"
    
    BOOT->>SERVICE: "Boot process starts"
    SERVICE->>UTILS: "Source utils.sh"
    UTILS->>UTILS: "wait_for_boot()"
    
    loop "Boot completion check"
        UTILS->>BOOT: "getprop sys.boot_completed"
        BOOT-->>UTILS: "0 or 1"
        alt "Boot not complete"
            UTILS->>UTILS: "sleep 3"
        else "Boot complete"
            UTILS->>UTILS: "break loop"
        end
    end
    
    UTILS->>UTILS: "Start frida-server"
    UTILS->>UTILS: "check_frida_is_up()"
    
    loop "Process verification"
        UTILS->>UTILS: "busybox pgrep frida-server"
        alt "Process found"
            UTILS->>PROP: "Update: active status"
            UTILS->>LOG: "Log: Frida-server running"
        else "Process not found"
            UTILS->>UTILS: "counter++"
            UTILS->>UTILS: "sleep 1.5"
        end
    end
    
    alt "Timeout reached"
        UTILS->>PROP: "Update: failed status"
        UTILS->>LOG: "Log: Status check timeout"
    end
```

**Runtime Diagnostic Sequence**

### check_frida_is_up Function

The primary diagnostic function monitors frida-server process status:

```bash
# Function parameters
check_frida_is_up [timeout_seconds]
```

Function behavior from [base/utils.sh:9-31]():
- Default timeout: 4 seconds
- Check interval: 1.5 seconds  
- Uses `busybox pgrep 'frida-server'` for process detection
- Updates `module.prop` description field with status
- Logs all operations to `logs/utils.log`

Status indicators:
- Success: "Run frida-server on boot: ✅ (active)"
- Failure: "Run frida-server on boot: ❌ (failed)"

### wait_for_boot Function

Ensures Android system is fully initialized before starting frida-server:

Function behavior from [base/utils.sh:33-43]():
- Monitors `sys.boot_completed` property
- 3-second check intervals
- Exits with code 1 if property access fails
- Continues until property value equals "1"

Sources: [base/utils.sh:9-43]()

## Log Collection and Analysis

### Primary Log Location

All module operations log to: `$MODPATH/logs/utils.log`

Log configuration from [base/utils.sh:5-7]():
```bash
exec 2> $MODPATH/logs/utils.log
set -x
```

This redirects stderr and enables command tracing for comprehensive debugging.

### Log Analysis Patterns

| Log Pattern | Meaning | Action |
|-------------|---------|---------|
| "Frida-server is running" | Process started successfully | Normal operation |
| "Checking Frida-server status: N" | Startup in progress | Wait for completion |
| "getprop" errors | Boot detection issues | Check Android system state |
| Permission denied | Binary execution failed | Verify file permissions |
| Architecture mismatch | Wrong binary selected | Check device architecture |

### Diagnostic Commands

```bash
# Check module path and logs
ls -la /data/adb/modules/MagiskFrida/
cat /data/adb/modules/MagiskFrida/logs/utils.log

# Verify frida-server binary
ls -la /data/adb/modules/MagiskFrida/system/bin/frida-server
file /data/adb/modules/MagiskFrida/system/bin/frida-server

# Check process status
pgrep frida-server
ps | grep frida

# Verify boot completion
getprop sys.boot_completed
```

Sources: [base/utils.sh:5-7]()

## Architecture and Compatibility Issues

### Architecture Detection Problems

MagiskFrida packages multiple architecture binaries. Installation selects the appropriate binary based on device architecture. Common issues:

| Architecture | Binary Location | Common Problems |
|-------------|-----------------|-----------------|
| arm64 | `system/bin/frida-server` | Most common, usually works |
| arm | `system/bin/frida-server` | Legacy devices |
| x86_64 | `system/bin/frida-server` | Emulator compatibility |
| x86 | `system/bin/frida-server` | Old emulator support |

### Root Framework Compatibility

The module supports multiple root solutions. Path configuration from [base/utils.sh:3]():

```bash
PATH=$PATH:/data/adb/ap/bin:/data/adb/magisk:/data/adb/ksu/bin
```

This adds paths for:
- `/data/adb/ap/bin` - APatch
- `/data/adb/magisk` - Magisk
- `/data/adb/ksu/bin` - KernelSU

### Boot Integration Issues

```mermaid
flowchart LR
    BOOTSTART["Android Boot Start"] --> INITRC["init.rc Processing"]
    INITRC --> MAGISK["Magisk/KernelSU Init"]
    MAGISK --> POSTFS["post-fs-data.sh"]
    MAGISK --> SERVICE["service.sh"]
    
    SERVICE --> UTILS["utils.sh sourced"]
    UTILS --> WAITBOOT["wait_for_boot()"]
    WAITBOOT --> BOOTCHECK["sys.boot_completed check"]
    
    BOOTCHECK -->|"Property = 1"| STARTFRIDA["Start frida-server"]
    BOOTCHECK -->|"Property = 0"| SLEEP["sleep 3"]
    SLEEP --> BOOTCHECK
    
    STARTFRIDA --> CHECKUP["check_frida_is_up()"]
    CHECKUP --> PGREP["busybox pgrep"]
    PGREP -->|"Process found"| SUCCESS["Update module.prop: active"]
    PGREP -->|"No process"| RETRY["Increment counter"]
    RETRY --> TIMEOUT{{"Timeout reached?"}}
    TIMEOUT -->|"No"| PGREP
    TIMEOUT -->|"Yes"| FAILURE["Update module.prop: failed"]
```

**Boot Integration Flow**

Common boot integration failures:
- `wait_for_boot()` timeout: Android system not completing boot process
- Property access failure: Root framework integration issues  
- frida-server startup failure: Binary execution or permission problems

Sources: [base/utils.sh:33-43](), [base/utils.sh:9-31]()

## Advanced Troubleshooting

### Manual Process Management

For debugging runtime issues, manually control frida-server:

```bash
# Stop any running instance
pkill frida-server

# Start manually with debugging
/data/adb/modules/MagiskFrida/system/bin/frida-server &

# Check startup logs
logcat | grep frida
```

### Module State Inspection

Check module activation state:

```bash
# Verify module is enabled
cat /data/adb/modules/MagiskFrida/module.prop

# Check for disable file
ls -la /data/adb/modules/MagiskFrida/disable

# Verify system integration
ls -la /data/adb/modules/MagiskFrida/system/bin/
```

### Network and Client Connection

Test frida-server accessibility:

```bash
# Check listening ports
netstat -ln | grep 27042

# Test local connection
frida-ps -U

# Test remote connection (if applicable)
frida-ps -H device_ip:27042
```

Sources: [base/utils.sh:1-46](), [TROUBLESHOOTING.md:1-12]()

## Recovery Procedures

### Complete Module Reset

1. Remove module: Delete `/data/adb/modules/MagiskFrida/`
2. Clear logs: Remove any cached log files
3. Reboot device
4. Reinstall fresh module package
5. Verify installation via module manager

### Selective Component Reset

1. Stop frida-server: `pkill frida-server`
2. Clear logs: `rm /data/adb/modules/MagiskFrida/logs/utils.log`
3. Remove disable file: `rm /data/adb/modules/MagiskFrida/disable`
4. Restart module services
5. Monitor new log output

Sources: [base/utils.sh:5-7]()
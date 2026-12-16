<!-- source: DeepWiki mcp.deepwiki.com · repo kpwn/iOSRE · page 5 Development Environment Setup · fetched 2026-11-16 -->

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/scripts/Install Commonly Used Utilities/Installer.sh](resources/scripts/Install Commonly Used Utilities/Installer.sh)
- [resources/scripts/Install XPwn/build_xpwn.sh](resources/scripts/Install XPwn/build_xpwn.sh)
- [resources/scripts/Install libimobiledevice/libinstaller.sh](resources/scripts/Install libimobiledevice/libinstaller.sh)

</details>



This section covers the automated installation scripts and setup procedures for establishing iOS reverse engineering and development environments. The scripts provide a comprehensive toolkit installation covering disassemblers, debugging utilities, device communication tools, and development frameworks necessary for iOS research and reverse engineering work.

For information about using specific tools after installation, see [Reverse Engineering Techniques](#4). For details about the iOS system components these tools analyze, see [iOS System Internals](#3).

## Setup Overview

The repository provides three primary automated setup scripts targeting different aspects of iOS reverse engineering environments. Each script handles specific toolchains and can be run independently based on project requirements.

### Setup Process Flow

```mermaid
flowchart TD
    Start["Developer Setup"] --> Platform{"Platform Detection"}
    
    Platform --> macOS["macOS Environment"]
    Platform --> Linux["Linux Environment"]
    
    macOS --> CommonUtils["Install Commonly Used Utilities<br/>Installer.sh"]
    macOS --> LibMobile["Install libimobiledevice<br/>libinstaller.sh"]
    
    Linux --> LibMobileLinux["Install libimobiledevice<br/>libinstaller.sh"]
    Linux --> XPwn["Build XPwn Tools<br/>build_xpwn.sh"]
    
    CommonUtils --> XcodeTools["Xcode Command Line Tools"]
    CommonUtils --> Homebrew["Homebrew Package Manager"]
    CommonUtils --> Theos["Theos Development Framework"]
    CommonUtils --> ReverseTools["Reverse Engineering Applications"]
    
    LibMobile --> DeviceComm["iOS Device Communication"]
    LibMobile --> FirmwareAnalysis["Firmware Analysis Tools"]
    
    XPwn --> FirmwareUtils["Firmware Manipulation Utilities"]
    
    XcodeTools --> Complete["Environment Ready"]
    Homebrew --> Complete
    Theos --> Complete
    ReverseTools --> Complete
    DeviceComm --> Complete
    FirmwareAnalysis --> Complete
    FirmwareUtils --> Complete
```

Sources: [resources/scripts/Install Commonly Used Utilities/Installer.sh:1-80](), [resources/scripts/Install libimobiledevice/libinstaller.sh:220-227](), [resources/scripts/Install XPwn/build_xpwn.sh:18-21]()

## Common Utilities Installation

The primary setup script `Installer.sh` automates the installation of essential development and reverse engineering tools for macOS environments. The script performs dependency checking and installs tools only if they are not already present.

### Core Development Tools

| Tool | Purpose | Installation Method |
|------|---------|-------------------|
| Xcode Command Line Tools | System development utilities | `xcode-select --install` |
| Homebrew | Package manager for macOS | Ruby installation script |
| dpkg | Debian package management | Homebrew package |
| ldid | Code signing utility | Homebrew package |
| wget | File download utility | Homebrew package |

### Theos Framework Setup

The script configures the Theos development framework for iOS tweak development:

```mermaid
graph LR
    TheosCheck["Check /opt/theos"] --> TheosExists{"Directory Exists?"}
    TheosExists -->|No| CloneTheos["git clone theos/theos.git"]
    TheosExists -->|Yes| Skip["Skip Installation"]
    
    CloneTheos --> CloneHeaders["git clone theos/headers.git"]
    CloneHeaders --> CopyHeaders["Copy Headers to include/"]
    CopyHeaders --> SetEnv["Set THEOS environment variable"]
    
    SetEnv --> Complete["Theos Ready"]
    Skip --> Complete
```

Sources: [resources/scripts/Install Commonly Used Utilities/Installer.sh:28-41]()

### Reverse Engineering Applications

The script automatically downloads and installs specialized reverse engineering applications:

- **Reveal.app**: UI inspection and debugging tool downloaded from `revealapp.com`  
- **Hopper Disassembler v3**: Binary disassembly and analysis application
- **class-dump**: Objective-C runtime information extraction utility

Additional utilities include `debugserver.py` for debugging setup and compilation of `class-dump` from source.

Sources: [resources/scripts/Install Commonly Used Utilities/Installer.sh:51-79]()

## Platform-Specific Setup

### macOS Environment (`libinstaller.sh`)

The libimobiledevice installation script provides comprehensive package management for macOS using Homebrew:

```mermaid
graph TD
    BrewCheck["Check brew command"] --> BrewExists{"Homebrew Installed?"}
    BrewExists -->|No| InstallBrew["Install Homebrew"]
    BrewExists -->|Yes| UpdateBrew["brew update"]
    
    InstallBrew --> UpdateBrew
    UpdateBrew --> UpgradeBrew["brew upgrade"]
    
    UpgradeBrew --> CoreUtils["Install GNU Core Utilities"]
    CoreUtils --> DevPackages["Install Development Packages"]
    DevPackages --> SecurityTools["Install Security Tools"]
    SecurityTools --> BuildLibs["Build libimobiledevice Suite"]
    
    BuildLibs --> Complete["Setup Complete"]
```

The script installs development packages including `libxml2`, `libzip`, `libplist`, `openssl`, and `usbmuxd` through Homebrew, followed by security analysis tools like `binwalk`, `nmap`, `sqlmap`, and `john`.

Sources: [resources/scripts/Install libimobiledevice/libinstaller.sh:70-172]()

### Linux Environment 

For Linux distributions, the script uses `apt-get` to install system dependencies before building libimobiledevice from source:

The `autobuild()` function compiles the complete libimobiledevice ecosystem:

```mermaid
graph LR
    LibArray["libs array definition"] --> BuildLoop["For each library"]
    BuildLoop --> GitClone["git clone library"]
    GitClone --> AutoGen["./autogen.sh"]
    AutoGen --> Configure["./configure"]  
    Configure --> Make["make && sudo make install"]
    Make --> NextLib["Next library"]
    NextLib --> BuildLoop
    NextLib --> Complete["All libraries built"]
```

The build order follows dependency requirements: `libplist` → `libusbmuxd` → `libimobiledevice` → `usbmuxd` → `libirecovery` → `ideviceinstaller` → `libideviceactivation` → `idevicerestore` → `sbmanager` → `ifuse`.

Sources: [resources/scripts/Install libimobiledevice/libinstaller.sh:174-218]()

## XPwn Tools Installation

The `build_xpwn.sh` script provides Linux-specific installation of XPwn firmware analysis tools:

### Build Process

```mermaid
flowchart TD
    RootCheck["Verify root privileges"] --> LinuxCheck["Verify Linux platform"]
    LinuxCheck --> InstallDeps["Install build dependencies"]
    
    InstallDeps --> CloneXPwn["git clone xerub/xpwn.git"]
    CloneXPwn --> CreateBuild["mkdir ~/build"]
    CreateBuild --> CMake["cmake ~/xpwn"] 
    CMake --> Make["make && make package"]
    Make --> ExtractTar["tar xvjf XPwn-0.5.8-Linux.tar.bz2"]
    ExtractTar --> CopyBinaries["Copy binaries to /usr/local/bin/"]
    
    CopyBinaries --> Complete["XPwn tools installed"]
```

### Installed Utilities

The script installs these firmware manipulation utilities to `/usr/local/bin/`:

| Utility | Function |
|---------|----------|
| `dmg` | DMG file manipulation |
| `hdutil` | HFS+ utilities |
| `hfsplus` | HFS+ filesystem tools |
| `ipsw` | IPSW firmware processing |
| `ticket` | APTicket handling |
| `xpwntool` | Primary XPwn manipulation tool |
| `validate` | Firmware validation |

Sources: [resources/scripts/Install XPwn/build_xpwn.sh:13-51]()

## Script Dependencies and Integration

### Cross-Script Tool Relationships

```mermaid
graph TB
    subgraph "Installer.sh Output"
        Xcode["Xcode Command Line Tools"]
        Homebrew["Homebrew"]
        Theos["Theos Framework"]
        ClassDump["class-dump"]
        DebugServer["debugserver setup"]
    end
    
    subgraph "libinstaller.sh Output"  
        LibIMD["libimobiledevice suite"]
        DeviceTools["ideviceinstaller, ifuse"]
        SecurityTools["binwalk, nmap, sqlmap"]
    end
    
    subgraph "build_xpwn.sh Output"
        XPwnTools["dmg, ipsw, xpwntool"]
        FirmwareUtils["hdutil, hfsplus, validate"]
    end
    
    Homebrew --> LibIMD
    Xcode --> LibIMD
    Theos --> ClassDump
    
    LibIMD --> DeviceAnalysis["iOS Device Analysis"]
    XPwnTools --> FirmwareAnalysis["Firmware Analysis"]
    SecurityTools --> NetworkAnalysis["Network Security Analysis"]
    
    DeviceAnalysis --> ReverseEngineering["Complete RE Environment"]
    FirmwareAnalysis --> ReverseEngineering
    NetworkAnalysis --> ReverseEngineering
```

The scripts are designed to work independently but create complementary toolchains. The `Installer.sh` script establishes the foundation with development tools, while `libinstaller.sh` and `build_xpwn.sh` add specialized capabilities for device communication and firmware analysis respectively.

Sources: [resources/scripts/Install Commonly Used Utilities/Installer.sh:1-80](), [resources/scripts/Install libimobiledevice/libinstaller.sh:1-227](), [resources/scripts/Install XPwn/build_xpwn.sh:1-51]()

---


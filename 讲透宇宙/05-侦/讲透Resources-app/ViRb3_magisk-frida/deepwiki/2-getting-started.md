<!-- source: DeepWiki mcp.deepwiki.com · repo ViRb3/magisk-frida · page 2 Getting Started · fetched 2026-11-16 -->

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


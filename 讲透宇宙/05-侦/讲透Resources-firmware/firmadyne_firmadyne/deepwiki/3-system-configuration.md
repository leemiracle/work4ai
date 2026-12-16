<!-- source: DeepWiki mcp.deepwiki.com · repo firmadyne/firmadyne · page 3 System Configuration · fetched 2026-11-16 -->

# System Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [firmadyne.config](firmadyne.config)

</details>



## Purpose and Scope

This document describes FIRMADYNE's system configuration mechanism, which centralizes all environment settings, directory paths, and architecture-specific parameters. The configuration system is implemented through the `firmadyne.config` file and provides a unified interface for all FIRMADYNE components to access system paths, validate inputs, and retrieve architecture-specific settings.

For information about the initial setup process, see [Installation and Setup](#2). For details about how configuration affects the firmware processing workflow, see [Firmware Processing Pipeline](#4).

## Configuration File Structure

The FIRMADYNE configuration system is implemented as a shell script that defines global variables and utility functions. All FIRMADYNE scripts source this configuration to maintain consistent behavior across the system.

```mermaid
graph TD
    CONFIG["firmadyne.config"]
    
    subgraph "Directory Variables"
        FIRMWARE_DIR["FIRMWARE_DIR"]
        BINARY_DIR["BINARY_DIR"]
        TARBALL_DIR["TARBALL_DIR"]
        SCRATCH_DIR["SCRATCH_DIR"]
        SCRIPT_DIR["SCRIPT_DIR"]
    end
    
    subgraph "Validation Functions"
        CHECK_ARCH["check_arch()"]
        CHECK_NUMBER["check_number()"]
        CHECK_ROOT["check_root()"]
    end
    
    subgraph "Path Resolver functions"
        GET_CONSOLE["get_console()"]
        GET_FS["get_fs()"]
        GET_KERNEL["get_kernel()"]
        GET_QEMU["get_qemu()"]
        GET_SCRATCH["get_scratch()"]
    end
    
    CONFIG --> FIRMWARE_DIR
    CONFIG --> CHECK_ARCH
    CONFIG --> GET_CONSOLE
    
    FIRMWARE_DIR --> BINARY_DIR
    FIRMWARE_DIR --> TARBALL_DIR
    FIRMWARE_DIR --> SCRATCH_DIR
    FIRMWARE_DIR --> SCRIPT_DIR
```

**Configuration File Structure Overview** 

Sources: [firmadyne.config:1-188]()

## Directory Structure Configuration

The configuration system establishes a standardized directory hierarchy for FIRMADYNE operations. Each directory serves a specific purpose in the firmware analysis pipeline.

| Directory Variable | Purpose | Default Relative Path |
|-------------------|---------|----------------------|
| `FIRMWARE_DIR` | Root directory for FIRMADYNE installation | User-specified |
| `BINARY_DIR` | Architecture-specific binaries (kernels, console, libnvram) | `${FIRMWARE_DIR}/binaries/` |
| `TARBALL_DIR` | Extracted firmware images storage | `${FIRMWARE_DIR}/images/` |
| `SCRATCH_DIR` | Temporary working directories for image processing | `${FIRMWARE_DIR}/scratch/` |
| `SCRIPT_DIR` | FIRMADYNE utility scripts location | `${FIRMWARE_DIR}/scripts/` |

The base `FIRMWARE_DIR` must be manually configured by uncommenting and setting the path in the configuration file [firmadyne.config:3-4](). All other directories are computed relative to this base path [firmadyne.config:7-10]().

Sources: [firmadyne.config:3-10]()

## Architecture Support Framework

FIRMADYNE supports three target architectures through a centralized architecture validation and mapping system. The architecture configuration determines which QEMU emulator, kernel, and binary components are used for firmware emulation.

```mermaid
graph LR
    subgraph "Supported Architectures"
        ARMEL["armel"]
        MIPSEB["mipseb"] 
        MIPSEL["mipsel"]
    end
    
    subgraph "Architecture Validation"
        CHECK_ARCH_FUNC["check_arch()"]
    end
    
    subgraph "QEMU Configuration"
        QEMU_ARM["qemu-system-arm"]
        QEMU_MIPS["qemu-system-mips"]
        QEMU_MIPSEL["qemu-system-mipsel"]
    end
    
    subgraph "Machine Types"
        VIRT["virt"]
        MALTA["malta"]
    end
    
    subgraph "Kernel Images"
        ZIMAGE["zImage.armel"]
        VMLINUX_EB["vmlinux.mipseb"]
        VMLINUX_EL["vmlinux.mipsel"]
    end
    
    ARMEL --> CHECK_ARCH_FUNC
    MIPSEB --> CHECK_ARCH_FUNC
    MIPSEL --> CHECK_ARCH_FUNC
    
    ARMEL --> QEMU_ARM
    MIPSEB --> QEMU_MIPS
    MIPSEL --> QEMU_MIPSEL
    
    ARMEL --> VIRT
    MIPSEB --> MALTA
    MIPSEL --> MALTA
    
    ARMEL --> ZIMAGE
    MIPSEB --> VMLINUX_EB
    MIPSEL --> VMLINUX_EL
```

**Architecture-to-Component Mapping**

The `check_arch()` function validates architecture strings against the supported set [firmadyne.config:14-33](). Architecture-specific components are resolved through dedicated getter functions:

- **QEMU Emulator Selection**: `get_qemu()` maps architectures to QEMU system emulators [firmadyne.config:109-129]()
- **Machine Type Configuration**: `get_qemu_machine()` returns appropriate QEMU machine types [firmadyne.config:153-173]()
- **Kernel Image Resolution**: `get_kernel()` determines the correct kernel binary path [firmadyne.config:78-98]()
- **Disk Device Mapping**: `get_qemu_disk()` provides architecture-specific device paths [firmadyne.config:131-151]()

Sources: [firmadyne.config:14-33](), [firmadyne.config:78-98](), [firmadyne.config:109-173]()

## Validation and Utility Functions

The configuration system provides several validation and utility functions that ensure input correctness and compute derived paths. These functions are used throughout the FIRMADYNE codebase to maintain consistent error handling and path resolution.

### Input Validation Functions

| Function | Purpose | Return Value |
|----------|---------|--------------|
| `check_arch()` | Validates architecture string against supported architectures | 0 for invalid, 1 for valid |
| `check_number()` | Validates numeric image identifiers | 0 for invalid, 1 for valid |
| `check_root()` | Checks if running with root privileges | 0 for non-root, 1 for root |

### Path Resolution Functions

| Function | Purpose | Example Output |
|----------|---------|----------------|
| `get_console()` | Returns console binary path for architecture | `${BINARY_DIR}/console.armel` |
| `get_fs()` | Returns filesystem image path for image ID | `${SCRATCH_DIR}/${IID}/image.raw` |
| `get_fs_mount()` | Returns filesystem mount point path | `${SCRATCH_DIR}/${IID}/image/` |
| `get_nvram()` | Returns NVRAM library path for architecture | `${BINARY_DIR}/libnvram.so.armel` |
| `get_scratch()` | Returns scratch directory for image ID | `${SCRATCH_DIR}/${IID}/` |
| `get_device()` | Parses kpartx output to extract device path | `/dev/mapper/loop0p1` |

The validation functions use shell return codes where 1 indicates success and 0 indicates failure [firmadyne.config:35-49](). Path resolution functions output the computed path to stdout and exit with error codes for invalid inputs.

Sources: [firmadyne.config:35-49](), [firmadyne.config:51-187]()

## Configuration Integration Across Components

The configuration system is integrated throughout FIRMADYNE components through shell sourcing. This creates a consistent environment where all scripts and tools access the same paths and validation logic.

```mermaid
graph TD
    subgraph "Configuration Core"
        CONFIG_FILE["firmadyne.config"]
    end
    
    subgraph "Firmware Processing"
        EXTRACTOR["extractor.py"]
        GETARCH["getArch.sh"]
        TAR2DB["tar2db.py"]
        MAKEIMAGE["makeImage.sh"]
        FIXIMAGE["fixImage.sh"]
    end
    
    subgraph "Network Configuration"
        INFERNET["inferNetwork.sh"]
        MAKENET["makeNetwork.py"]
    end
    
    subgraph "Emulation Scripts"
        RUN_ARM["run.armel.sh"]
        RUN_MIPSEB["run.mipseb.sh"]
        RUN_MIPSEL["run.mipsel.sh"]
        DEBUG_SCRIPTS["debug.*.sh"]
    end
    
    subgraph "System Management"
        MOUNT_SH["mount.sh"]
        UMOUNT_SH["umount.sh"]
        DELETE_SH["delete.sh"]
        STARTUP_SH["startup.sh"]
    end
    
    CONFIG_FILE -.-> EXTRACTOR
    CONFIG_FILE -.-> GETARCH
    CONFIG_FILE -.-> TAR2DB
    CONFIG_FILE -.-> MAKEIMAGE
    CONFIG_FILE -.-> FIXIMAGE
    CONFIG_FILE -.-> INFERNET
    CONFIG_FILE -.-> MAKENET
    CONFIG_FILE -.-> RUN_ARM
    CONFIG_FILE -.-> RUN_MIPSEB
    CONFIG_FILE -.-> RUN_MIPSEL
    CONFIG_FILE -.-> DEBUG_SCRIPTS
    CONFIG_FILE -.-> MOUNT_SH
    CONFIG_FILE -.-> UMOUNT_SH
    CONFIG_FILE -.-> DELETE_SH
    CONFIG_FILE -.-> STARTUP_SH
```

**Configuration Usage Pattern Across FIRMADYNE**

Shell scripts source the configuration file directly, typically with a line like:
```bash
source ${FIRMADYNE_DIR}/firmadyne.config
```

Python scripts access configuration through subprocess calls to shell functions or by parsing the configuration file directly. The configuration ensures that:

- All components use consistent directory structures
- Architecture-specific binaries are correctly located
- Input validation follows the same patterns
- Path computation is standardized across the system

This centralized configuration approach eliminates hardcoded paths and provides a single point of control for system-wide settings.

Sources: [firmadyne.config:1-188]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo pr0v3rbs/FirmAE · page 4 Architecture-Specific Emulation · fetched 2026-11-16 -->

# Architecture-Specific Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run.armel.sh](scripts/run.armel.sh)
- [scripts/run.mipseb.sh](scripts/run.mipseb.sh)
- [scripts/run.mipsel.sh](scripts/run.mipsel.sh)

</details>



## Purpose and Scope

This document explains how FirmAE handles the emulation of different CPU architectures found in embedded devices. It covers the architecture-specific components, configuration parameters, and execution processes that enable FirmAE to support multiple hardware platforms. This page focuses on the core architecture detection and selection mechanisms, while detailed specifics for individual architectures can be found in [ARM Architecture Support](#4.1) and [MIPS Architecture Support](#4.2).

## Supported Architectures

FirmAE currently supports the following architectures:

| Architecture | Endianness     | QEMU System Command      | Script                |
|--------------|----------------|--------------------------|----------------------|
| ARM          | Little-endian  | qemu-system-arm          | run.armel.sh         |
| MIPS         | Big-endian     | qemu-system-mips         | run.mipseb.sh        |
| MIPS         | Little-endian  | qemu-system-mipsel       | run.mipsel.sh        |

Sources: [scripts/run.armel.sh](), [scripts/run.mipseb.sh](), [scripts/run.mipsel.sh]()

## Architecture Detection and Selection Flow

FirmAE incorporates an automated architecture detection process to determine the appropriate emulation strategy for a given firmware image.

```mermaid
flowchart TD
    start["Firmware Image"] --> extract["Extract Firmware (extractor.py)"]
    extract --> detect["Detect Architecture (getArch.py)"]
    
    detect --> arch_decision{"Architecture Type?"}
    
    arch_decision -->|"ARM (Little-Endian)"| armel["run.armel.sh"]
    arch_decision -->|"MIPS (Big-Endian)"| mipseb["run.mipseb.sh"]
    arch_decision -->|"MIPS (Little-Endian)"| mipsel["run.mipsel.sh"]
    
    armel --> qemu_arm["qemu-system-arm"]
    mipseb --> qemu_mips["qemu-system-mips"]
    mipsel --> qemu_mipsel["qemu-system-mipsel"]
    
    qemu_arm --> emulation["Firmware Emulation"]
    qemu_mips --> emulation
    qemu_mipsel --> emulation
```

Sources: [scripts/run.armel.sh](), [scripts/run.mipseb.sh](), [scripts/run.mipsel.sh]()

## Architecture-Specific Components

### QEMU Machine Configuration

Each architecture requires specific QEMU machine configurations and parameters. FirmAE retrieves these settings through helper functions defined in the `firmae.config` file.

```mermaid
classDiagram
    class QEMUConfig {
        get_kernel(arch, kimg)
        get_qemu_machine(arch)
        get_qemu_disk(arch)
    }
    
    class ArchConfig {
        ARCH: string
        QEMU_MACHINE: string
        QEMU_ROOTFS: string
        KERNEL_PATH: string
    }
    
    class ARMELConfig {
        ARCH: "armel"
        QEMU_MACHINE: from get_qemu_machine()
        QEMU_ROOTFS: from get_qemu_disk()
        KERNEL_PATH: from get_kernel()
    }
    
    class MIPSEBConfig {
        ARCH: "mipseb"
        QEMU_MACHINE: from get_qemu_machine()
        QEMU_ROOTFS: from get_qemu_disk()
        KERNEL_PATH: from get_kernel()
    }
    
    class MIPSELConfig {
        ARCH: "mipsel"
        QEMU_MACHINE: from get_qemu_machine()
        QEMU_ROOTFS: from get_qemu_disk()
        KERNEL_PATH: from get_kernel()
    }
    
    QEMUConfig <|-- ArchConfig
    ArchConfig <|-- ARMELConfig
    ArchConfig <|-- MIPSEBConfig
    ArchConfig <|-- MIPSELConfig
```

Sources: [scripts/run.armel.sh:23-26](), [scripts/run.mipseb.sh:23-26](), [scripts/run.mipsel.sh:23-26]()

### Architecture-Specific Execution Scripts

FirmAE uses dedicated scripts for each supported architecture. These scripts initialize the environment and launch QEMU with the appropriate configuration.

#### Common Structure

All architecture-specific scripts follow a similar structure:

1. Source configuration from `firmae.config`
2. Accept an image ID and QEMU initialization parameters
3. Set up working directory and image paths
4. Retrieve architecture-specific kernel and QEMU parameters
5. Configure networking options
6. Launch QEMU with appropriate parameters

Sources: [scripts/run.armel.sh:6-20](), [scripts/run.mipseb.sh:6-20](), [scripts/run.mipsel.sh:6-20]()

## Architecture-Specific QEMU Configuration

Different architectures require distinct QEMU configurations, particularly for storage and network devices.

### Storage Device Configuration

```mermaid
graph TD
    subgraph "ARM Storage Configuration"
        arm_fs["Image File"] -->|"format=raw,id=rootfs"| arm_drive["Drive Configuration"]
        arm_drive -->|"if=none"| arm_dev["virtio-blk-device"]
    end
    
    subgraph "MIPS Storage Configuration"
        mips_fs["Image File"] -->|"format=raw,file={IMAGE}"| mips_drive["Drive Configuration"]
        mips_drive -->|"if=ide"| mips_dev["IDE Device"]
    end
```

Sources: [scripts/run.armel.sh:34](), [scripts/run.mipseb.sh:34](), [scripts/run.mipsel.sh:34]()

### Network Device Configuration

```mermaid
graph TD
    subgraph "ARM Network Configuration"
        arm_net["QEMU_NETWORK"] -->|"FIRMAE_NET=true"| arm_net_user["virtio-net-device with user networking"]
        arm_net -->|"FIRMAE_NET=false"| arm_net_socket["virtio-net-device with socket networking"]
    end
    
    subgraph "MIPS Network Configuration"
        mips_net["QEMU_NETWORK"] -->|"FIRMAE_NET=true"| mips_net_user["e1000 with user networking"]
        mips_net -->|"FIRMAE_NET=false"| mips_net_socket["e1000 with socket networking"]
    end
```

Sources: [scripts/run.armel.sh:28-32](), [scripts/run.mipseb.sh:28-32](), [scripts/run.mipsel.sh:28-32]()

## Architecture-Specific Command Line Parameters

Each architecture requires specific command line parameters for proper emulation. Below is a comparison of the key QEMU command structures for each supported architecture:

### ARM (Little-Endian)

```
qemu-system-arm -m 256 -M ${QEMU_MACHINE} -kernel ${KERNEL} 
-drive if=none,file=${IMAGE},format=raw,id=rootfs 
-device virtio-blk-device,drive=rootfs 
-append "firmadyne.syscall=1 root=${QEMU_ROOTFS} console=ttyS0 ... ${QEMU_INIT} ..."
```

Sources: [scripts/run.armel.sh:34]()

### MIPS (Big-Endian)

```
qemu-system-mips -m 256 -M ${QEMU_MACHINE} -kernel ${KERNEL} 
-drive if=ide,format=raw,file=${IMAGE} 
-append "firmadyne.syscall=1 root=${QEMU_ROOTFS} console=ttyS0 ... ${QEMU_INIT} ..."
```

Sources: [scripts/run.mipseb.sh:34]()

### MIPS (Little-Endian)

```
qemu-system-mipsel -m 256 -M ${QEMU_MACHINE} -kernel ${KERNEL} 
-drive if=ide,format=raw,file=${IMAGE} 
-append "firmadyne.syscall=1 root=${QEMU_ROOTFS} console=ttyS0 ... ${QEMU_INIT} ..."
```

Sources: [scripts/run.mipsel.sh:34]()

## End-to-End Architecture-Specific Emulation Process

The following diagram illustrates the complete flow of architecture-specific emulation in FirmAE, from firmware extraction to successful emulation:

```mermaid
flowchart TD
    start["Start Emulation Process"] --> extract["Extract Firmware Components"]
    extract --> arch_detect["Architecture Detection"]
    
    arch_detect --> get_arch["get_architecture()"]
    get_arch --> select_comp["Select Architecture Components"]
    
    select_comp --> get_kernel["get_kernel(arch, kimg)"]
    select_comp --> get_machine["get_qemu_machine(arch)"]
    select_comp --> get_rootfs["get_qemu_disk(arch)"]
    
    get_kernel --> kernel["Architecture-Specific Kernel"]
    get_machine --> machine["Architecture-Specific QEMU Machine"]
    get_rootfs --> rootfs["Architecture-Specific Root FS Path"]
    
    kernel --> run_script["Run Architecture-Specific Script"]
    machine --> run_script
    rootfs --> run_script
    
    run_script -->|"ARM"| run_armel["run.armel.sh"]
    run_script -->|"MIPS-BE"| run_mipseb["run.mipseb.sh"]
    run_script -->|"MIPS-LE"| run_mipsel["run.mipsel.sh"]
    
    run_armel --> qemu_arm["qemu-system-arm"]
    run_mipseb --> qemu_mips["qemu-system-mips"]
    run_mipsel --> qemu_mipsel["qemu-system-mipsel"]
    
    qemu_arm --> emulation["Firmware Emulation"]
    qemu_mips --> emulation
    qemu_mipsel --> emulation
    
    emulation --> test["Test Emulation Success"]
    test -->|"Success"| analysis["Proceed to Analysis"]
    test -->|"Failure"| debug["Debug Emulation Issues"]
```

Sources: [scripts/run.armel.sh](), [scripts/run.mipseb.sh](), [scripts/run.mipsel.sh]()

## Common Configuration Parameters

All architecture-specific scripts share common kernel command line parameters:

| Parameter | Purpose |
|-----------|---------|
| firmadyne.syscall=1 | Enable syscall instrumentation |
| root=${QEMU_ROOTFS} | Specify root filesystem location |
| console=ttyS0 | Set serial console |
| nandsim.parts=64,64,64,64,64,64,64,64,64,64 | Configure NAND flash simulation parameters |
| rw | Mount root filesystem read-write |
| debug ignore_loglevel print-fatal-signals=1 | Enable debug output |
| FIRMAE_NET=${FIRMAE_NET} | Pass networking configuration |
| FIRMAE_NVRAM=${FIRMAE_NVRAM} | Pass NVRAM configuration |
| FIRMAE_KERNEL=${FIRMAE_KERNEL} | Pass kernel configuration |
| FIRMAE_ETC=${FIRMAE_ETC} | Pass etc directory configuration |
| user_debug=31 | Enable user-space debugging |

Sources: [scripts/run.armel.sh:34](), [scripts/run.mipseb.sh:34](), [scripts/run.mipsel.sh:34]()

## Conclusion

FirmAE's architecture-specific emulation system is designed to handle various CPU architectures commonly found in embedded devices. By using dedicated scripts and configuration parameters for each supported architecture (ARM, MIPS big-endian, and MIPS little-endian), FirmAE ensures proper emulation of firmware images regardless of their original hardware platform. The modular approach allows for easy extension to support additional architectures in the future.

---


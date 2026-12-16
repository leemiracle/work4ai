<!-- source: DeepWiki mcp.deepwiki.com · repo firmadyne/firmadyne · page 5 Firmware Emulation · fetched 2026-11-16 -->

# Firmware Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run.armel-debug.sh](scripts/run.armel-debug.sh)
- [scripts/run.mipseb-debug.sh](scripts/run.mipseb-debug.sh)
- [scripts/run.mipseb.sh](scripts/run.mipseb.sh)
- [scripts/run.mipsel-debug.sh](scripts/run.mipsel-debug.sh)
- [scripts/run.mipsel.sh](scripts/run.mipsel.sh)

</details>



This document covers FIRMADYNE's firmware emulation capabilities, which execute processed firmware images in QEMU virtual machines across different CPU architectures. The emulation system provides the runtime environment where extracted and prepared firmware runs for dynamic analysis and testing.

For information about preparing firmware for emulation, see [Firmware Processing Pipeline](#4). For details about network configuration used during emulation, see [Network Configuration](#4.3). For analysis tools that operate on running emulated firmware, see [Analysis and Testing Tools](#6).

## Architecture Support Overview

FIRMADYNE supports firmware emulation across multiple CPU architectures using architecture-specific QEMU emulation scripts. The system provides both standard and debug execution modes for each supported architecture.

```mermaid
graph TB
    subgraph "Emulation Entry Points"
        IID["Image ID Input"]
    end
    
    subgraph "Architecture Detection"
        ARCH_DETECT["get_kernel() function<br/>Architecture Selection"]
    end
    
    subgraph "MIPS Emulation"
        MIPSEL["run.mipsel.sh<br/>qemu-system-mipsel<br/>Malta Machine"]
        MIPSEB["run.mipseb.sh<br/>qemu-system-mips<br/>Malta Machine"]
        MIPSEL_DEBUG["run.mipsel-debug.sh<br/>Debug Mode"]
        MIPSEB_DEBUG["run.mipseb-debug.sh<br/>Debug Mode"]
    end
    
    subgraph "ARM Emulation"
        ARMEL_DEBUG["run.armel-debug.sh<br/>qemu-system-arm<br/>Virt Machine"]
    end
    
    subgraph "QEMU Configuration"
        KERNEL["Kernel Image<br/>get_kernel()"]
        FILESYSTEM["Root Filesystem<br/>get_fs()"]
        WORKDIR["Working Directory<br/>get_scratch()"]
    end
    
    subgraph "Network Infrastructure"
        NET_SOCKETS["Socket Network Devices<br/>Ports 2000-2003"]
        ETH_DEVICES["Ethernet Interfaces<br/>e1000/virtio-net"]
    end
    
    IID --> ARCH_DETECT
    ARCH_DETECT --> MIPSEL
    ARCH_DETECT --> MIPSEB
    ARCH_DETECT --> ARMEL_DEBUG
    
    MIPSEL --> MIPSEL_DEBUG
    MIPSEB --> MIPSEB_DEBUG
    
    KERNEL --> MIPSEL
    KERNEL --> MIPSEB
    KERNEL --> ARMEL_DEBUG
    
    FILESYSTEM --> MIPSEL
    FILESYSTEM --> MIPSEB  
    FILESYSTEM --> ARMEL_DEBUG
    
    WORKDIR --> MIPSEL
    WORKDIR --> MIPSEB
    WORKDIR --> ARMEL_DEBUG
    
    NET_SOCKETS --> ETH_DEVICES
    ETH_DEVICES --> MIPSEL
    ETH_DEVICES --> MIPSEB
    ETH_DEVICES --> ARMEL_DEBUG
```

**Sources:** [scripts/run.mipsel.sh:1-26](), [scripts/run.mipseb.sh:1-26](), [scripts/run.armel-debug.sh:1-26]()

## Emulation Script Structure

All emulation scripts follow a standardized structure for configuration loading, parameter validation, and QEMU execution. The scripts use helper functions from `firmadyne.config` to resolve file paths and system configuration.

### Configuration Loading

Each script loads the FIRMADYNE configuration using a hierarchical search pattern:

```mermaid
flowchart TD
    START["Script Execution"] --> CHECK_LOCAL{"./firmadyne.config<br/>exists?"}
    CHECK_LOCAL -->|Yes| LOAD_LOCAL["source ./firmadyne.config"]
    CHECK_LOCAL -->|No| CHECK_PARENT{"../firmadyne.config<br/>exists?"}
    CHECK_PARENT -->|Yes| LOAD_PARENT["source ../firmadyne.config"]
    CHECK_PARENT -->|No| ERROR["Error: Could not find<br/>'firmadyne.config'!<br/>exit 1"]
    LOAD_LOCAL --> VALIDATE
    LOAD_PARENT --> VALIDATE
    VALIDATE["check_number $1<br/>Validate Image ID"]
    VALIDATE --> RESOLVE["get_scratch(), get_fs(),<br/>get_kernel() Resolution"]
    RESOLVE --> QEMU_EXEC["QEMU System Execution"]
```

**Sources:** [scripts/run.mipsel.sh:6-18](), [scripts/run.mipseb.sh:6-18](), [scripts/run.armel-debug.sh:6-18]()

### Resource Resolution

The scripts use configuration helper functions to resolve runtime resources:

| Function | Purpose | Usage |
|----------|---------|-------|
| `get_scratch ${IID}` | Working directory for image ID | Serial logs, temporary files |
| `get_fs ${IID}` | Filesystem image path | QEMU disk image |
| `get_kernel "arch"` | Architecture kernel path | QEMU kernel parameter |
| `check_number $1` | Parameter validation | Image ID validation |

**Sources:** [scripts/run.mipsel.sh:21-23](), [scripts/run.mipseb.sh:21-23](), [scripts/run.armel-debug.sh:21-23]()

## QEMU Configuration Parameters

The emulation system configures QEMU with architecture-specific parameters optimized for firmware analysis and network connectivity.

### MIPS Emulation Configuration

MIPS emulation uses the Malta machine type with IDE storage and e1000 network devices:

```mermaid
graph LR
    subgraph "MIPS QEMU Parameters"
        MEMORY["-m 256<br/>256MB RAM"]
        MACHINE["-M malta<br/>Malta Board"]
        KERNEL_PARAM["-kernel ${KERNEL}<br/>Linux Kernel"]
        STORAGE["-drive if=ide,format=raw<br/>IDE Storage Interface"]
        APPEND["Kernel Command Line<br/>firmadyne.syscall=1<br/>root=/dev/sda1<br/>rdinit=/firmadyne/preInit.sh"]
    end
    
    subgraph "Network Configuration"
        NET0["-netdev socket,id=s0,listen=:2000<br/>-device e1000,netdev=s0"]
        NET1["-netdev socket,id=s1,listen=:2001<br/>-device e1000,netdev=s1"]
        NET2["-netdev socket,id=s2,listen=:2002<br/>-device e1000,netdev=s2"]
        NET3["-netdev socket,id=s3,listen=:2003<br/>-device e1000,netdev=s3"]
    end
    
    subgraph "Control Interfaces"
        SERIAL_LOG["-serial file:${WORK_DIR}/<br/>qemu.initial.serial.log"]
        SERIAL_UNIX["-serial unix:/tmp/qemu.${IID}.S1<br/>server,nowait"]
        MONITOR["-monitor unix:/tmp/qemu.${IID}<br/>server,nowait"]
    end
```

**Sources:** [scripts/run.mipsel.sh:25](), [scripts/run.mipseb.sh:25]()

### ARM Emulation Configuration  

ARM emulation uses the virt machine type with virtio devices for improved performance:

```mermaid
graph LR
    subgraph "ARM QEMU Parameters"
        MEMORY["-m 256<br/>256MB RAM"]
        MACHINE["-M virt<br/>ARM Virt Board"]
        KERNEL_PARAM["-kernel ${KERNEL}<br/>Linux Kernel"]
        STORAGE["-drive if=none,format=raw<br/>-device virtio-blk-device"]
        APPEND["Kernel Command Line<br/>firmadyne.syscall=0<br/>root=/dev/vda1<br/>rdinit=/firmadyne/preInit.sh"]
    end
    
    subgraph "Virtio Network Devices"
        VNET1["-device virtio-net-device,netdev=net1<br/>-netdev socket,listen=:2000,id=net1"]
        VNET2["-device virtio-net-device,netdev=net2<br/>-netdev socket,listen=:2001,id=net2"]
        VNET3["-device virtio-net-device,netdev=net3<br/>-netdev socket,listen=:2002,id=net3"]  
        VNET4["-device virtio-net-device,netdev=net4<br/>-netdev socket,listen=:2003,id=net4"]
    end
```

**Sources:** [scripts/run.armel-debug.sh:25]()

## Network Device Configuration

FIRMADYNE emulation provides four network interfaces per virtual machine, implemented using QEMU socket networking. Each interface listens on consecutive ports starting from 2000.

### Network Interface Mapping

| Interface | Port | Device Type | Purpose |
|-----------|------|-------------|---------|
| eth0 | 2000 | e1000/virtio-net | Primary network interface |
| eth1 | 2001 | e1000/virtio-net | Secondary network interface |
| eth2 | 2002 | e1000/virtio-net | Additional network interface |
| eth3 | 2003 | e1000/virtio-net | Additional network interface |

The socket-based networking allows external tools to connect to emulated firmware network services by establishing socket connections to the corresponding ports.

**Sources:** [scripts/run.mipsel.sh:25](), [scripts/run.mipseb.sh:25](), [scripts/run.armel-debug.sh:25]()

## Debug vs Production Modes

FIRMADYNE provides separate debug scripts with enhanced logging and different syscall interception settings for debugging firmware emulation issues.

### Key Differences

| Aspect | Production Mode | Debug Mode |
|--------|----------------|------------|
| Display | `-display none` | `-nographic` |
| Syscall Interception | `firmadyne.syscall=1` | `firmadyne.syscall=0` |
| Network Implementation | netdev socket | net nic/socket (MIPS) |
| Additional Logging | Standard kernel messages | `user_debug=31` (ARM) |

### Debug Mode Network Configuration

Debug scripts use different network device configurations:

```mermaid
graph TB
    subgraph "MIPS Debug Networking"
        MIPS_NET0["-net nic,vlan=0<br/>-net socket,vlan=0,listen=:2000"]
        MIPS_NET1["-net nic,vlan=1<br/>-net socket,vlan=1,listen=:2001"]
        MIPS_NET2["-net nic,vlan=2<br/>-net socket,vlan=2,listen=:2002"]
        MIPS_NET3["-net nic,vlan=3<br/>-net socket,vlan=3,listen=:2003"]
    end
    
    subgraph "ARM Debug Networking"
        ARM_NET["Same as production:<br/>virtio-net-device configuration"]
    end
```

**Sources:** [scripts/run.mipseb-debug.sh:25](), [scripts/run.mipsel-debug.sh:25](), [scripts/run.armel-debug.sh:25]()

## Control and Monitoring Interfaces

Emulated firmware instances provide multiple interfaces for monitoring and control during execution.

### Serial Console Access

Each emulated instance creates serial console endpoints for system monitoring:

- **Initial Boot Log**: `${WORK_DIR}/qemu.initial.serial.log` - Captures initial boot sequence
- **Runtime Console**: `unix:/tmp/qemu.${IID}.S1` - Interactive serial console access

### QEMU Monitor Interface  

The QEMU monitor provides low-level virtual machine control:

- **Monitor Socket**: `unix:/tmp/qemu.${IID}` - QEMU monitor commands for VM control

These interfaces enable external tools to monitor firmware boot progress, interact with firmware consoles, and control virtual machine execution state.

**Sources:** [scripts/run.mipsel.sh:25](), [scripts/run.mipseb.sh:25]()

## Kernel Command Line Parameters

The emulation system configures firmware kernels with specific command line parameters to enable FIRMADYNE functionality:

### Core Parameters

| Parameter | Purpose |
|-----------|---------|
| `firmadyne.syscall=0/1` | Enable/disable syscall interception |
| `root=/dev/sda1` (MIPS) or `/dev/vda1` (ARM) | Root filesystem device |
| `console=ttyS0` | Serial console configuration |
| `rdinit=/firmadyne/preInit.sh` | Custom initialization script |
| `rw` | Mount root filesystem read-write |
| `debug ignore_loglevel` | Enable debug logging |
| `print-fatal-signals=1` | Print fatal signal information |

### NAND Simulation

All architectures configure NAND flash simulation: `nandsim.parts=64,64,64,64,64,64,64,64,64,64`

This provides ten 64MB NAND partitions for firmware that expects NAND flash storage.

**Sources:** [scripts/run.mipsel.sh:25](), [scripts/run.mipseb.sh:25](), [scripts/run.armel-debug.sh:25]()

---


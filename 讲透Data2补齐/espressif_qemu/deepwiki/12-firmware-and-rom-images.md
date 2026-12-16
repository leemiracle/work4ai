<!-- source: DeepWiki mcp.deepwiki.com · repo espressif/qemu · page 12 Firmware and ROM Images · fetched 2026-11-24 -->

# Firmware and ROM Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [docs/specs/ppc-spapr-hcalls.rst](docs/specs/ppc-spapr-hcalls.rst)
- [docs/system/confidential-guest-support.rst](docs/system/confidential-guest-support.rst)
- [docs/system/i386/amd-memory-encryption.rst](docs/system/i386/amd-memory-encryption.rst)
- [docs/system/ppc/pseries.rst](docs/system/ppc/pseries.rst)
- [hw/core/loader.c](hw/core/loader.c)
- [hw/nvram/fw_cfg.c](hw/nvram/fw_cfg.c)
- [include/elf.h](include/elf.h)
- [include/hw/loader.h](include/hw/loader.h)
- [include/hw/nvram/fw_cfg.h](include/hw/nvram/fw_cfg.h)
- [pc-bios/QEMU,tcx.bin](pc-bios/QEMU,tcx.bin)
- [pc-bios/README](pc-bios/README)
- [pc-bios/linuxboot.bin](pc-bios/linuxboot.bin)
- [pc-bios/openbios-ppc](pc-bios/openbios-ppc)
- [pc-bios/openbios-sparc32](pc-bios/openbios-sparc32)
- [pc-bios/openbios-sparc64](pc-bios/openbios-sparc64)
- [pc-bios/optionrom/linuxboot.S](pc-bios/optionrom/linuxboot.S)
- [pc-bios/optionrom/optionrom.h](pc-bios/optionrom/optionrom.h)
- [pc-bios/qboot.rom](pc-bios/qboot.rom)
- [pc-bios/s390-ccw/Makefile](pc-bios/s390-ccw/Makefile)
- [pc-bios/s390-ccw/bootmap.c](pc-bios/s390-ccw/bootmap.c)
- [pc-bios/s390-ccw/bootmap.h](pc-bios/s390-ccw/bootmap.h)
- [pc-bios/s390-ccw/cio.c](pc-bios/s390-ccw/cio.c)
- [pc-bios/s390-ccw/cio.h](pc-bios/s390-ccw/cio.h)
- [pc-bios/s390-ccw/dasd-ipl.c](pc-bios/s390-ccw/dasd-ipl.c)
- [pc-bios/s390-ccw/dasd-ipl.h](pc-bios/s390-ccw/dasd-ipl.h)
- [pc-bios/s390-ccw/helper.h](pc-bios/s390-ccw/helper.h)
- [pc-bios/s390-ccw/iplb.h](pc-bios/s390-ccw/iplb.h)
- [pc-bios/s390-ccw/jump2ipl.c](pc-bios/s390-ccw/jump2ipl.c)
- [pc-bios/s390-ccw/main.c](pc-bios/s390-ccw/main.c)
- [pc-bios/s390-ccw/menu.c](pc-bios/s390-ccw/menu.c)
- [pc-bios/s390-ccw/netmain.c](pc-bios/s390-ccw/netmain.c)
- [pc-bios/s390-ccw/s390-arch.h](pc-bios/s390-ccw/s390-arch.h)
- [pc-bios/s390-ccw/s390-ccw.h](pc-bios/s390-ccw/s390-ccw.h)
- [pc-bios/s390-ccw/s390-time.h](pc-bios/s390-ccw/s390-time.h)
- [pc-bios/s390-ccw/sclp.c](pc-bios/s390-ccw/sclp.c)
- [pc-bios/s390-ccw/sclp.h](pc-bios/s390-ccw/sclp.h)
- [pc-bios/s390-ccw/scsi.h](pc-bios/s390-ccw/scsi.h)
- [pc-bios/s390-ccw/start.S](pc-bios/s390-ccw/start.S)
- [pc-bios/s390-ccw/virtio-blkdev.c](pc-bios/s390-ccw/virtio-blkdev.c)
- [pc-bios/s390-ccw/virtio-net.c](pc-bios/s390-ccw/virtio-net.c)
- [pc-bios/s390-ccw/virtio-scsi.c](pc-bios/s390-ccw/virtio-scsi.c)
- [pc-bios/s390-ccw/virtio-scsi.h](pc-bios/s390-ccw/virtio-scsi.h)
- [pc-bios/s390-ccw/virtio.c](pc-bios/s390-ccw/virtio.c)
- [pc-bios/s390-ccw/virtio.h](pc-bios/s390-ccw/virtio.h)
- [pc-bios/slof.bin](pc-bios/slof.bin)
- [roms/Makefile](roms/Makefile)
- [roms/config.seabios-128k](roms/config.seabios-128k)
- [roms/config.seabios-256k](roms/config.seabios-256k)
- [roms/configure-seabios.sh](roms/configure-seabios.sh)
- [tests/tcg/arm/hello-arm.c](tests/tcg/arm/hello-arm.c)

</details>



This page documents the infrastructure for guest firmware, the `pc-bios/` directory containing pre-built images, the `roms/` build system for re-generating those images, and the `fw_cfg` mechanism used to communicate configuration data from QEMU to the guest environment.

## Overview of `pc-bios/`

The `pc-bios/` directory serves as the repository for all guest-executable code that is not part of the QEMU host binary. This includes full BIOS/UEFI implementations, bootloaders, and hardware-specific ROMs.

### Key Firmware Components
| Component | Implementation | Description |
| :--- | :--- | :--- |
| **x86 BIOS** | SeaBIOS (`bios.bin`) | Default 16-bit x86 BIOS for PC machines [pc-bios/README:1-2](). |
| **VGA BIOS** | LGPL VGABIOS | Provides VESA BIOS Extensions (VBE) for various display adapters [pc-bios/README:4-5](). |
| **Open Firmware** | OpenBIOS / SLOF | Used for PowerPC, SPARC, and IBM POWER (pseries) targets [pc-bios/README:7-17](). |
| **UEFI** | EDK2 (`edk2-*.fd`) | Platform firmware and variable store templates for x86 and ARM [pc-bios/README:49-53](). |
| **RISC-V SBI** | OpenSBI | Reference implementation of the Supervisor Binary Interface [pc-bios/README:62-67](). |
| **Option ROMs** | iPXE / custom | Network boot ROMs (PXE) and Linux boot shims [pc-bios/README:23-32](). |

Sources: [pc-bios/README:1-84](), [roms/Makefile:2-22]()

---

## The `roms/` Build System

QEMU uses a submodule-based system in the `roms/` directory to build firmware from source. The `roms/Makefile` automates cross-compilation for various architectures.

### Build Targets and Tooling
The Makefile detects cross-compilers on the host system using the `find-cross-prefix` function [roms/Makefile:31-35](). It supports building:
* **SeaBIOS**: Via `make bios` which triggers configurations for 128k, 256k, and microvm variants [roms/Makefile:77-83]().
* **iPXE**: Builds network ROMs using specific Vendor/Device IDs (VID/DID) [roms/Makefile:109-125]().
* **EDK2**: Uses `edk2-build.py` to compile UEFI images and `EfiRom` to package them [roms/Makefile:160-172]().

### Firmware Build Flow
```mermaid
graph TD
    subgraph "Host Build Environment"
        M["roms/Makefile"]
        CFG["config.seabios-*"]
        CROSS["Cross-Compiler (gcc/ld)"]
    end

    subgraph "Submodules"
        SB["seabios/"]
        IPXE["ipxe/"]
        EDK2["edk2/"]
    end

    M -->|make bios| SB
    M -->|make pxerom| IPXE
    M -->|make efi| EDK2
    CFG --> SB
    CROSS --> SB
    CROSS --> IPXE

    SB -->|cp| PCB["pc-bios/bios.bin"]
    IPXE -->|cp| PCB
    EDK2 -->|bzip2| PCB
```
Sources: [roms/Makefile:25-43](), [roms/Makefile:77-105](), [roms/Makefile:165-172]()

---

## S390-CCW Firmware

The `s390-ccw` firmware is a specialized bootloader for the `s390x` architecture. It handles the Initial Program Load (IPL) process, specifically for VirtIO devices.

### Boot Process Implementation
1. **Entry**: Execution starts in `start.S` [pc-bios/s390-ccw/start.S]().
2. **Setup**: `main()` initializes the Channel I/O (CIO) subsystem via `css_setup()` [pc-bios/s390-ccw/main.c:177-184]().
3. **Device Discovery**: `find_subch()` iterates through subchannels to find a bootable device [pc-bios/s390-ccw/main.c:135-150]().
4. **Bootmap Interpretation**: `zipl_load()` (called from `main`) uses `bootmap.c` to interpret the zIPL structures on the disk [pc-bios/s390-ccw/bootmap.c:158-226]().
5. **Jump**: Once the kernel is loaded, `jump_to_low_kernel()` transfers control [pc-bios/s390-ccw/main.c:208-212]().

### S390-CCW Logic Flow
```mermaid
sequenceDiagram
    participant S as start.S
    participant M as main.c
    participant V as virtio.c
    participant B as bootmap.c

    S->>M: main()
    M->>M: css_setup()
    M->>M: find_boot_device()
    M->>V: virtio_setup()
    M->>B: zipl_load()
    B->>V: virtio_read(blk, bprs)
    B->>M: jump_to_low_kernel()
```
Sources: [pc-bios/s390-ccw/main.c:135-212](), [pc-bios/s390-ccw/bootmap.c:167-170](), [pc-bios/s390-ccw/s390-ccw.h:70-82]()

---

## Firmware Configuration (`fw_cfg`)

The `fw_cfg` device is a generic interface for passing data from QEMU to the guest firmware. It uses a simple selector/data register interface.

### Data Structures and Key Entities
* **`FWCfgState`**: The main device state, containing an array of `FWCfgEntry` [hw/nvram/fw_cfg.c:62-69]().
* **`FWCfgEntry`**: Stores the length, data pointer, and optional callbacks for a specific configuration key [hw/nvram/fw_cfg.c:62-69]().
* **`fw_cfg_add_file()`**: Registers a named file in the `fw_cfg` directory, allowing the guest to look up items by name [hw/nvram/fw_cfg.c:200-202]().

### Implementation Details
* **Selector Keys**: Keys are 16-bit values. Well-known keys include `FW_CFG_SIGNATURE`, `FW_CFG_ID`, and `FW_CFG_RAM_SIZE` [hw/nvram/fw_cfg.c:81-95]().
* **DMA Interface**: Modern `fw_cfg` supports DMA transfers via `FW_CFG_VERSION_DMA` to speed up large data transfers (e.g., kernel images) [hw/nvram/fw_cfg.c:51-60]().
* **Splash Screen**: The device can pass a bootsplash image to the firmware via `fw_cfg_bootsplash()` [hw/nvram/fw_cfg.c:181-224]().

### Loader Integration
The `hw/core/loader.c` utility functions interact with `fw_cfg` to register ROMs and images.
* **`rom_add_file()`**: Loads a file from the host filesystem and registers it as a ROM blob [hw/core/loader.c:126-141]().
* **`load_image_targphys()`**: Loads an image directly into guest physical memory [hw/core/loader.c:119-123]().

Sources: [hw/nvram/fw_cfg.c:47-118](), [hw/core/loader.c:72-141](), [include/hw/loader.h:5-44]()

---

## Data Flow: From Host File to Guest Memory

The following diagram illustrates how a firmware image (like `bios.bin`) is loaded by the QEMU engine and presented to the guest.

```mermaid
graph LR
    subgraph "Host Filesystem"
        FILE["pc-bios/bios.bin"]
    end

    subgraph "QEMU Core (hw/core/loader.c)"
        LDR["load_image_mr()"]
        ROM["rom_add_file_mr()"]
    end

    subgraph "Guest Memory Space"
        MR["MemoryRegion (RAM/ROM)"]
    end

    subgraph "Firmware Interface"
        FWCFG["hw/nvram/fw_cfg.c"]
    end

    FILE --> LDR
    LDR --> ROM
    ROM --> MR
    ROM -.->|Register| FWCFG
    FWCFG -->|Select/Read| GUEST["Guest Firmware (SeaBIOS)"]
```

Sources: [hw/core/loader.c:143-163](), [hw/nvram/fw_cfg.c:200-224](), [include/hw/loader.h:67-78]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo open-sdr/openwifi · page 3 Building and Deployment · fetched 2026-11-19 -->

# Building and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernel_boot/72113-files.zip](kernel_boot/72113-files.zip)
- [kernel_boot/build_boot_bin.sh](kernel_boot/build_boot_bin.sh)
- [kernel_boot/build_zynqmp_boot_bin.sh](kernel_boot/build_zynqmp_boot_bin.sh)
- [user_space/boot_bin_gen.sh](user_space/boot_bin_gen.sh)
- [user_space/drv_and_fpga_package_gen.sh](user_space/drv_and_fpga_package_gen.sh)
- [user_space/sdcard_boot_update.sh](user_space/sdcard_boot_update.sh)
- [user_space/update_sdcard.sh](user_space/update_sdcard.sh)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the OpenWiFi build and deployment workflow, from compiling kernel sources and FPGA bitstreams to provisioning bootable SD cards and performing runtime updates. The material covers the orchestration scripts that automate the multi-step process of creating a complete operational system.

For details on individual build phases, see:
- Kernel compilation and patching: [Kernel Preparation](#3.1)
- BOOT.BIN creation process: [Boot Binary Generation](#3.2)
- Complete SD card setup: [SD Card Provisioning](#3.3)
- Runtime driver and FPGA updates: [Runtime Driver Loading](#3.4)

For post-deployment configuration and control, see [Configuration and Control](#4).

---

## Build and Deployment Pipeline Overview

The OpenWiFi system requires coordinated compilation of multiple components across different architectures. The build pipeline transforms hardware designs (XSA files from Vivado) and software sources (Linux kernel, drivers) into bootable images and runtime-loadable modules.

### Supported Hardware Platforms

OpenWiFi supports multiple Xilinx Zynq-based platforms, divided into two architecture families:

| Platform Family | Architecture | Boards | Kernel Dir |
|----------------|--------------|---------|------------|
| **Zynq-7000** | 32-bit ARM Cortex-A9 | `sdrpi`, `antsdr`, `antsdr_e200`, `e310v2`, `zc706_fmcs2`, `zc702_fmcs2`, `zed_fmcs2`, `adrv9361z7035`, `adrv9364z7020`, `neptunesdr` | `adi-linux` |
| **Zynq UltraScale+** | 64-bit ARM Cortex-A53 | `zcu102_fmcs2`, `zcu102_9371` | `adi-linux-64` |

The dual-architecture support requires separate kernel builds but uses the same driver source code, with architecture-specific compilation controlled by the `ARCH_BIT` parameter (32 or 64).

**Sources:** [user_space/update_sdcard.sh:29-33](), [user_space/update_sdcard.sh:90-91](), [user_space/boot_bin_gen.sh:60-72]()

---

## Complete Build and Deployment Workflow

The following diagram illustrates the end-to-end process from hardware design to an operational system:

```mermaid
flowchart TD
    subgraph HW["Hardware Design (Vivado)"]
        Vivado["Vivado FPGA Design<br/>openwifi-hw project"]
        Vivado -->|export| XSA["system_top.xsa<br/>Hardware specification<br/>+ bitstream"]
    end
    
    subgraph SW["Software Build"]
        direction TB
        KernelSrc32["adi-linux<br/>(32-bit kernel source)"]
        KernelSrc64["adi-linux-64<br/>(64-bit kernel source)"]
        DriverSrc["driver/ directory<br/>sdr.c, xpu/, tx_intf/, etc."]
        
        KernelSrc32 -->|prepare_kernel.sh 32| Kernel32["uImage<br/>kernel modules (*.ko)"]
        KernelSrc64 -->|prepare_kernel.sh 64| Kernel64["Image<br/>kernel modules (*.ko)"]
        DriverSrc -->|make_all.sh 32| Drv32["openwifi32/*.ko<br/>sdr.ko, xpu.ko, etc."]
        DriverSrc -->|make_all.sh 64| Drv64["openwifi64/*.ko<br/>sdr.ko, xpu.ko, etc."]
    end
    
    subgraph Boot["Boot Binary Generation"]
        XSA -->|boot_bin_gen.sh| BootProc["Boot Binary Process"]
        BootProc -->|build_boot_bin.sh<br/>or build_zynqmp_boot_bin.sh| BootBIN["BOOT.BIN<br/>FSBL + bitstream + U-Boot<br/>(+ ATF for ZynqMP)"]
        BootProc -->|bootgen -process_bitstream| BitBin["system_top.bit.bin<br/>(runtime reload)"]
    end
    
    subgraph Provision["SD Card Provisioning"]
        BootBIN --> UpdateSD["update_sdcard.sh"]
        BitBin --> UpdateSD
        Kernel32 --> UpdateSD
        Kernel64 --> UpdateSD
        Drv32 --> UpdateSD
        Drv64 --> UpdateSD
        UserScripts["user_space/<br/>wgd.sh, fosdem.sh, etc."] --> UpdateSD
        
        UpdateSD -->|copies to| SDBOOT["BOOT partition<br/>openwifi/BOARD_NAME/<br/>BOOT.BIN, *.dtb, *.bit.bin"]
        UpdateSD -->|copies to| SDRootFS["rootfs partition<br/>openwifi/, openwifi32/, openwifi64/<br/>kernel_modules32/, kernel_modules64/"]
    end
    
    subgraph Alt["Alternative: Portable Package"]
        Drv32 -.->|drv_and_fpga_package_gen.sh| Package["drv_and_fpga.tar.gz"]
        BitBin -.-> Package
        Package -.->|FTP transfer| Runtime["Runtime Update<br/>wgd.sh remote"]
    end
    
    subgraph Target["Target Board Boot"]
        SDBOOT --> BootSeq["Boot Sequence:<br/>FSBL → ATF → U-Boot → Linux"]
        SDRootFS --> BootSeq
        Runtime -.-> OpSys["Operational System<br/>WiFi functionality"]
        BootSeq --> OpSys
    end
    
    style UpdateSD fill:#f9f9f9
    style BootProc fill:#f9f9f9
    style OpSys fill:#f9f9f9
```

**Sources:** [user_space/update_sdcard.sh:1-199](), [user_space/boot_bin_gen.sh:1-96](), [user_space/drv_and_fpga_package_gen.sh:1-125]()

---

## Key Build Artifacts and Directory Structure

### Build Outputs

The build process generates multiple artifact types, each serving a specific role in the deployment:

| Artifact Type | Location Pattern | Purpose |
|--------------|------------------|---------|
| **BOOT.BIN** | `kernel_boot/boards/BOARD_NAME/output_boot_bin/BOOT.BIN` | Primary boot binary containing FSBL, FPGA bitstream, U-Boot, and optionally ATF |
| **Device Tree** | `kernel_boot/boards/BOARD_NAME/devicetree.dtb` (32-bit)<br/>`kernel_boot/boards/BOARD_NAME/system.dtb` (64-bit) | Hardware description for Linux kernel |
| **Kernel Image** | `adi-linux/arch/arm/boot/uImage` (32-bit)<br/>`adi-linux-64/arch/arm64/boot/Image` (64-bit) | Bootable Linux kernel |
| **Kernel Modules** | `adi-linux/**/*.ko`<br/>`adi-linux-64/**/*.ko` | Loadable kernel modules (networking, USB, etc.) |
| **OpenWiFi Drivers** | `driver/sdr.ko`<br/>`driver/xpu/xpu.ko`<br/>`driver/tx_intf/tx_intf.ko`<br/>`driver/rx_intf/rx_intf.ko`<br/>`driver/openofdm_tx/openofdm_tx.ko`<br/>`driver/openofdm_rx/openofdm_rx.ko`<br/>`driver/side_ch/side_ch.ko` | OpenWiFi-specific kernel drivers |
| **FPGA Bitstream (Runtime)** | `system_top.bit.bin` | Binary format for runtime FPGA reconfiguration |
| **User Scripts** | `user_space/*.sh` | Management and configuration scripts |

**Sources:** [user_space/update_sdcard.sh:114-130](), [user_space/update_sdcard.sh:162-179]()

### SD Card Directory Structure

The `update_sdcard.sh` script organizes the SD card with a specific structure supporting multiple boards:

```
SDCARD_DIR/
├── BOOT/                          # FAT32 boot partition
│   ├── Image                      # 64-bit kernel (ZynqMP boards)
│   ├── uImage                     # 32-bit kernel (Zynq boards)
│   └── openwifi/                  # Board-specific boot files
│       ├── sdrpi/
│       │   ├── BOOT.BIN           # Boot binary for SDRPI
│       │   ├── devicetree.dtb     # Device tree blob
│       │   └── system_top.bit.bin # Runtime FPGA image
│       ├── antsdr/
│       ├── zcu102_fmcs2/
│       │   ├── BOOT.BIN
│       │   ├── system.dtb         # ZynqMP uses system.dtb
│       │   └── system_top.bit.bin
│       └── ...                    # Other boards
└── rootfs/                        # ext4 root filesystem
    └── root/
        ├── openwifi/              # User-space scripts and tools
        │   ├── wgd.sh
        │   ├── fosdem.sh
        │   ├── sdrctl
        │   └── ...
        ├── openwifi_BOOT/         # Copy of BOOT/openwifi/ for runtime access
        ├── openwifi32/            # 32-bit OpenWiFi drivers
        │   ├── sdr.ko
        │   ├── xpu.ko
        │   └── ...
        ├── openwifi64/            # 64-bit OpenWiFi drivers
        ├── kernel_modules32/      # 32-bit kernel modules
        │   ├── *.ko
        │   ├── Module.symvers
        │   ├── modules.builtin
        │   ├── modules.builtin.modinfo
        │   └── modules.order
        └── kernel_modules64/      # 64-bit kernel modules
```

**Sources:** [user_space/update_sdcard.sh:102-130](), [user_space/update_sdcard.sh:133-186]()

---

## Build Script Architecture

### Primary Build Orchestration: `update_sdcard.sh`

The `update_sdcard.sh` script is the main entry point for complete system deployment. It orchestrates all build phases:

```mermaid
flowchart TD
    Start["update_sdcard.sh invocation<br/>Args: OPENWIFI_HW_IMG_DIR<br/>XILINX_DIR SDCARD_DIR<br/>[SKIP_FLAGS] [BOARD_LIST]"]
    
    Start --> ValidateArgs["Validate arguments<br/>Check directories exist:<br/>OPENWIFI_DIR/LICENSE<br/>XILINX_DIR/Vitis<br/>OPENWIFI_HW_IMG_DIR/boards/<br/>SDCARD_DIR/BOOT/<br/>SDCARD_DIR/rootfs/"]
    
    ValidateArgs --> ParseSkip["Parse SKIP flags (arg 4):<br/>bit 0: SKIP_KERNEL_BUILD<br/>bit 1: SKIP_BOOT<br/>bit 2: SKIP_rootfs"]
    
    ParseSkip --> ParseBoards["Parse BOARD_NAME_ALL (arg 5)<br/>Default: all 11 boards"]
    
    ParseBoards --> KernelPhase{"SKIP_KERNEL_BUILD<br/>== 0?"}
    
    KernelPhase -->|Yes| BuildKernel["Build kernels:<br/>prepare_kernel.sh 32<br/>prepare_kernel.sh 64"]
    KernelPhase -->|No| BootPhase
    BuildKernel --> BootPhase
    
    BootPhase{"SKIP_BOOT<br/>== 0?"}
    
    BootPhase -->|Yes| BootLoop["For each BOARD_NAME in BOARD_NAME_ALL:<br/>1. boot_bin_gen.sh<br/>2. dtc compile .dts → .dtb<br/>3. Copy to BOOT/openwifi/BOARD_NAME/"]
    BootPhase -->|No| RootFSPhase
    BootLoop --> CopyKernels["Copy Image and uImage<br/>to BOOT/"]
    CopyKernels --> RootFSPhase
    
    RootFSPhase{"SKIP_rootfs<br/>== 0?"}
    
    RootFSPhase -->|Yes| CopyUserSpace["Copy user_space/ scripts<br/>to rootfs/root/openwifi/"]
    RootFSPhase -->|No| Sync
    
    CopyUserSpace --> CopyBootToRootFS["Copy BOOT/openwifi/<br/>to rootfs/root/openwifi_BOOT/"]
    
    CopyBootToRootFS --> ArchLoop["For ARCH in (32, 64):<br/>1. make_all.sh ARCH<br/>2. Copy *.ko → openwifiARCH/<br/>3. Copy kernel modules<br/>4. Copy Module.symvers, etc."]
    
    ArchLoop --> Sync["sync (2x)<br/>Flush filesystem buffers"]
    
    Sync --> Unmount["Unmount:<br/>SDCARD_DIR/BOOT/<br/>SDCARD_DIR/rootfs/"]
    
    Unmount --> End["Complete"]
    
    style BuildKernel fill:#f9f9f9
    style BootLoop fill:#f9f9f9
    style ArchLoop fill:#f9f9f9
```

**Sources:** [user_space/update_sdcard.sh:10-27](), [user_space/update_sdcard.sh:93-99](), [user_space/update_sdcard.sh:101-130](), [user_space/update_sdcard.sh:132-188]()

### Script Parameter Structure

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `$1` | Required | `OPENWIFI_HW_IMG_DIR` - Path to openwifi-hw-img repository | N/A |
| `$2` | Required | `XILINX_DIR` - Xilinx tool installation directory | N/A |
| `$3` | Required | `SDCARD_DIR` - SD card mount point | N/A |
| `$4` | Optional | Skip flags bitmask (3 bits) | `0` (build all) |
| `$5` | Optional | Space-separated board list | All 11 supported boards |

Skip flags bitmask encoding (from [user_space/update_sdcard.sh:16-27]()):
- Bit 0 (`SKIP_KERNEL_BUILD`): Skip kernel compilation
- Bit 1 (`SKIP_BOOT`): Skip BOOT.BIN and device tree generation
- Bit 2 (`SKIP_rootfs`): Skip rootfs population

**Sources:** [user_space/update_sdcard.sh:10-33]()

---

## Boot Binary Generation Process

### Architecture-Specific Boot Flows

The boot binary generation differs significantly between Zynq-7000 and Zynq UltraScale+ platforms:

```mermaid
flowchart LR
    subgraph Input
        XSA["system_top.xsa<br/>(Vivado export)"]
    end
    
    subgraph Detect["Platform Detection<br/>(boot_bin_gen.sh)"]
        CheckBoard{"Board type?"}
    end
    
    subgraph Zynq["Zynq-7000 (32-bit)<br/>build_boot_bin.sh"]
        CreateFSBL32["xsct create_fsbl_project.tcl<br/>Generate FSBL ELF"]
        ExtractBit32["Extract system_top.bit<br/>from XSA"]
        Bootgen32["bootgen -arch zynq<br/>Components:<br/>1. fsbl.elf (bootloader)<br/>2. system_top.bit (PL config)<br/>3. u-boot.elf (bootloader)"]
        
        CreateFSBL32 --> Bootgen32
        ExtractBit32 --> Bootgen32
    end
    
    subgraph ZynqMP["Zynq UltraScale+ (64-bit)<br/>build_zynqmp_boot_bin.sh"]
        CreateFSBL64["xsct create_fsbl_project.tcl<br/>Generate FSBL + PMUFW"]
        CloneATF["Clone/build ARM Trusted Firmware<br/>xilinx/arm-trusted-firmware<br/>Tag: xilinx-vYYYY.N"]
        BuildATF["make PLAT=zynqmp<br/>RESET_TO_BL31=1<br/>Output: bl31.elf"]
        ExtractBit64["Extract system_top.bit"]
        Bootgen64["bootgen -arch zynqmp<br/>Components:<br/>1. fsbl.elf (a53-0)<br/>2. pmufw.elf<br/>3. system_top.bit (PL)<br/>4. bl31.elf (EL-3, trustzone)<br/>5. u-boot.elf (EL-2)"]
        
        CreateFSBL64 --> Bootgen64
        CloneATF --> BuildATF
        BuildATF --> Bootgen64
        ExtractBit64 --> Bootgen64
    end
    
    subgraph Output
        BootBIN["BOOT.BIN<br/>(boot binary)"]
        BitBin["system_top.bit.bin<br/>(runtime FPGA reload)"]
    end
    
    XSA --> CheckBoard
    CheckBoard -->|"zcu102_*"| ZynqMP
    CheckBoard -->|"All others"| Zynq
    
    Bootgen32 --> BootBIN
    Bootgen64 --> BootBIN
    
    Zynq -.->|"bootgen<br/>-process_bitstream bin"| BitBin
    ZynqMP -.-> BitBin
    
    style Bootgen32 fill:#f9f9f9
    style Bootgen64 fill:#f9f9f9
    style BuildATF fill:#f9f9f9
```

**Sources:** [user_space/boot_bin_gen.sh:60-72](), [kernel_boot/build_boot_bin.sh:1-95](), [kernel_boot/build_zynqmp_boot_bin.sh:1-147]()

### FSBL Generation via XSCT

Both boot flows use Xilinx Software Command-Line Tool (`xsct`) to generate the First Stage Boot Loader (FSBL) from the hardware specification:

**For Zynq-7000 platforms** ([kernel_boot/build_boot_bin.sh:46-65]()):
```tcl
hsi open_hw_design system_top.xsa
set cpu_name [lindex [hsi get_cells -filter {IP_TYPE==PROCESSOR}] 0]
platform create -name hw0 -hw system_top.xsa -os standalone -out ./build/sdk -proc $cpu_name
platform generate
```

**For Zynq UltraScale+ platforms** ([kernel_boot/build_zynqmp_boot_bin.sh:104-108]()):
```tcl
hsi open_hw_design system_top.xsa
set cpu_name [lindex [hsi get_cells -filter {IP_TYPE==PROCESSOR}] 0]
platform create -name hw0 -hw system_top.xsa -os standalone -out ./build/sdk -proc $cpu_name
platform generate
```

The generated outputs include:
- `fsbl.elf` - First Stage Boot Loader
- `pmufw.elf` - Platform Management Unit Firmware (ZynqMP only)
- `system_top.bit` - FPGA bitstream extracted from XSA

**Sources:** [kernel_boot/build_boot_bin.sh:46-65](), [kernel_boot/build_zynqmp_boot_bin.sh:104-112]()

### ARM Trusted Firmware Integration (ZynqMP)

Zynq UltraScale+ platforms require ARM Trusted Firmware (ATF) for secure boot. The `build_zynqmp_boot_bin.sh` script automatically determines the required ATF version based on the installed Vitis version:

**Version mapping** ([kernel_boot/build_zynqmp_boot_bin.sh:49-61]()):

| Vitis Version | ATF Tag | Git Commit |
|---------------|---------|------------|
| 2021.2 | `xilinx-v2021.2` | 799131a3b063 |
| 2022.2 | `xilinx-v2022.2` | 5ebf70ea38e4 |
| 2023.1 | `xilinx-v2023.1` | c7385e021c0b |
| 2023.2 | `xilinx-v2023.2` | 04013814718e |

The ATF build process ([kernel_boot/build_zynqmp_boot_bin.sh:76-84]()):
```bash
git clone https://github.com/Xilinx/arm-trusted-firmware.git
cd arm-trusted-firmware
git checkout $atf_version
make CROSS_COMPILE=aarch64-linux-gnu- PLAT=zynqmp RESET_TO_BL31=1 ZYNQMP_CONSOLE=cadence0
```

**Sources:** [kernel_boot/build_zynqmp_boot_bin.sh:43-61](), [kernel_boot/build_zynqmp_boot_bin.sh:66-92]()

### Bootgen BIF Files

The `bootgen` tool uses BIF (Boot Image Format) files to specify the components and their attributes:

**Zynq-7000 BIF** ([kernel_boot/build_boot_bin.sh:67-73]()):
```
the_ROM_image:
{
[bootloader] fsbl.elf
system_top.bit
u-boot.elf
}
```

**Zynq UltraScale+ BIF** ([kernel_boot/build_zynqmp_boot_bin.sh:114-121]()):
```
the_ROM_image:
{
[bootloader,destination_cpu=a53-0] fsbl.elf
[pmufw_image] pmufw.elf
[destination_device=pl] system_top.bit
[destination_cpu=a53-0,exception_level=el-3,trustzone] bl31.elf
[destination_cpu=a53-0, exception_level=el-2] u-boot.elf
}
```

The boot order and exception levels for ZynqMP ensure proper privilege separation: FSBL runs first, configures the FPGA, loads ATF into EL-3 (secure world), then transfers control to U-Boot at EL-2 (hypervisor mode).

**Sources:** [kernel_boot/build_boot_bin.sh:67-73](), [kernel_boot/build_zynqmp_boot_bin.sh:114-121]()

---

## Runtime FPGA Bitstream Generation

For dynamic FPGA reconfiguration without rebooting, the build process generates a runtime-loadable bitstream binary using `bootgen`:

**Process** ([user_space/boot_bin_gen.sh:87-95]()):
```bash
# Generate BIF file for bitstream conversion
echo "all:" > ./fpga_bit_to_bin.bif
echo "{" >> ./fpga_bit_to_bin.bif
echo "$BIT_FILE_BASENAME /* Bitstream file name */" >> ./fpga_bit_to_bin.bif
echo "}" >> ./fpga_bit_to_bin.bif

# Extract .bit from XSA
unzip -o $XSA_FILE

# Convert to .bin format
bootgen -image fpga_bit_to_bin.bif -arch $ARCH -process_bitstream bin -w
```

This produces `system_top.bit.bin`, which can be loaded at runtime via:
```bash
cat system_top.bit.bin > /dev/xdevcfg  # Zynq-7000
# or
fpgautil -b system_top.bit.bin         # ZynqMP with fpga-manager
```

**Sources:** [user_space/boot_bin_gen.sh:80-96](), [user_space/drv_and_fpga_package_gen.sh:70-75]()

---

## Portable Package Generation

The `drv_and_fpga_package_gen.sh` script creates a standalone tarball containing drivers and FPGA bitstream for rapid deployment without full SD card reprogramming:

### Package Contents

```mermaid
flowchart TD
    Script["drv_and_fpga_package_gen.sh<br/>Args: OPENWIFI_HW_IMG_DIR<br/>XILINX_DIR BOARD_NAME"]
    
    Script --> ExtractXSA["Extract XSA:<br/>unzip system_top.xsa<br/>Get system_top.bit"]
    
    ExtractXSA --> ConvertBit["bootgen -process_bitstream bin<br/>Output: system_top.bit.bin"]
    
    Script --> BuildDrivers["make_all.sh ARCH_BIT<br/>(32 or 64 based on board)"]
    
    ConvertBit --> Collect["Collect into drv_and_fpga/:<br/>- system_top.bit.bin<br/>- side_ch.ko<br/>- tx_intf.ko<br/>- rx_intf.ko<br/>- openofdm_tx.ko<br/>- openofdm_rx.ko<br/>- xpu.ko<br/>- sdr.ko"]
    
    BuildDrivers --> Collect
    
    Script --> GitInfo["Append git metadata:<br/>- openwifi branch<br/>- openwifi commit log<br/>- hw-img git_info.txt"]
    
    GitInfo --> Collect
    
    Script --> DriverTar["Create driver.tar<br/>from git ls-files ../driver/"]
    
    DriverTar --> Collect
    
    Collect --> Package["tar -zcvf drv_and_fpga.tar.gz<br/>drv_and_fpga/"]
    
    Package --> Output["drv_and_fpga.tar.gz<br/>(portable deployment package)"]
    
    style Collect fill:#f9f9f9
    style Package fill:#f9f9f9
```

**Sources:** [user_space/drv_and_fpga_package_gen.sh:42-95]()

### Package Architecture Detection

The script automatically determines the target architecture ([user_space/drv_and_fpga_package_gen.sh:59-65]()):

```bash
if [ "$BOARD_NAME" == "zcu102_fmcs2" ] || [ "$BOARD_NAME" == "zcu102_9371" ]; then
    ARCH="zynqmp"
    ARCH_BIT=64
else
    ARCH="zynq"
    ARCH_BIT=32
fi
```

This package can be transferred via FTP and extracted on the target board, enabling quick driver and FPGA updates during development without SD card manipulation. See [Runtime Driver Loading](#3.4) for deployment procedures.

**Sources:** [user_space/drv_and_fpga_package_gen.sh:59-65](), [user_space/drv_and_fpga_package_gen.sh:78-96]()

---

## Deployment Methods Summary

### Method 1: Complete SD Card Provisioning

**Use case:** Initial board setup, major version updates, multi-board SD cards

**Procedure:**
1. Mount SD card with BOOT (FAT32) and rootfs (ext4) partitions
2. Execute `update_sdcard.sh OPENWIFI_HW_IMG_DIR XILINX_DIR SDCARD_DIR [SKIP_FLAGS] [BOARD_LIST]`
3. Wait for kernel builds (both 32/64), BOOT.BIN generation (all boards), driver compilation
4. Unmount and insert SD card into target board

**Time:** 1-2 hours (full build), 5-10 minutes (with skip flags)

**Sources:** [user_space/update_sdcard.sh:1-199]()

### Method 2: Portable Package Deployment

**Use case:** Iterative development, driver/FPGA updates without kernel changes

**Procedure:**
1. Generate package: `drv_and_fpga_package_gen.sh OPENWIFI_HW_IMG_DIR XILINX_DIR BOARD_NAME`
2. Transfer `drv_and_fpga.tar.gz` to board via FTP
3. Extract and load with `wgd.sh remote` (see [Runtime Driver Loading](#3.4))

**Time:** 2-5 minutes (build), instant (load)

**Sources:** [user_space/drv_and_fpga_package_gen.sh:1-125]()

### Method 3: On-Board Boot Update

**Use case:** Boot component updates (BOOT.BIN, kernel, device tree) on a running system

**Procedure:**
1. On target board, run `sdcard_boot_update.sh BOARD_NAME`
2. Script downloads components from FTP server (192.168.10.1):
   - `BOOT.BIN` from `kernel_boot/boards/BOARD_NAME/output_boot_bin/`
   - Kernel image from `adi-linux` or `adi-linux-64`
   - Device tree from `kernel_boot/boards/BOARD_NAME/`
3. Mounts `/dev/mmcblk0p1`, copies files, syncs, reboots

**Time:** 1-2 minutes + reboot

**Sources:** [user_space/sdcard_boot_update.sh:1-93]()

---

## Multi-Board Support Mechanism

A single SD card can support all 11 OpenWiFi boards through board-specific subdirectories. At boot time, the U-Boot script selects the correct files:

**Directory organization** ([user_space/update_sdcard.sh:119-123]()):
```
BOOT/openwifi/
├── sdrpi/          → BOOT.BIN, devicetree.dtb, system_top.bit.bin
├── antsdr/         → BOOT.BIN, devicetree.dtb, system_top.bit.bin
├── zcu102_fmcs2/   → BOOT.BIN, system.dtb, system_top.bit.bin
└── ...
```

**Architecture-specific drivers** ([user_space/update_sdcard.sh:148-186]()):
```
rootfs/root/
├── openwifi32/     → 32-bit drivers (sdr.ko, xpu.ko, ...)
├── openwifi64/     → 64-bit drivers (sdr.ko, xpu.ko, ...)
├── kernel_modules32/ → 32-bit kernel modules
└── kernel_modules64/ → 64-bit kernel modules
```

The `wgd.sh` driver loading script automatically detects the architecture and loads the appropriate driver set. See [Runtime Driver Loading](#3.4) for details.

**Sources:** [user_space/update_sdcard.sh:104-124](), [user_space/update_sdcard.sh:148-186]()

---

## Build Environment Requirements

### Tool Dependencies

| Tool | Minimum Version | Purpose | Validation |
|------|----------------|---------|------------|
| **Xilinx Vitis** | 2022.2 | FPGA toolchain, `xsct`, `bootgen` | `$XILINX_DIR/Vitis/2022.2/settings64.sh` |
| **Cross-compiler (32-bit)** | arm-linux-gnueabihf-gcc | Zynq-7000 kernel/driver build | `ARCH=arm CROSS_COMPILE=arm-linux-gnueabihf-` |
| **Cross-compiler (64-bit)** | aarch64-linux-gnu-gcc | ZynqMP kernel/driver build | `ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu-` |
| **dtc** | Any | Device tree compiler (.dts → .dtb) | `dtc -I dts -O dtb` |

**Sources:** [user_space/update_sdcard.sh:51-56](), [user_space/boot_bin_gen.sh:28-36]()

### Directory Structure Assumptions

The build scripts expect a specific repository layout:

```
workspace/
├── openwifi/                    # Main repository
│   ├── LICENSE
│   ├── driver/                  # Kernel drivers
│   │   ├── sdr.c
│   │   ├── make_all.sh
│   │   ├── xpu/
│   │   ├── tx_intf/
│   │   └── ...
│   ├── kernel_boot/             # Boot-related files
│   │   ├── build_boot_bin.sh
│   │   ├── build_zynqmp_boot_bin.sh
│   │   └── boards/
│   │       ├── sdrpi/
│   │       │   ├── u-boot.elf
│   │       │   ├── devicetree.dts
│   │       │   └── output_boot_bin/
│   │       └── zcu102_fmcs2/
│   │           ├── u-boot_xilinx_zynqmp_zcu102_revA.elf
│   │           ├── bl31.elf
│   │           └── system.dts
│   ├── user_space/              # Scripts and utilities
│   │   ├── update_sdcard.sh
│   │   ├── boot_bin_gen.sh
│   │   ├── prepare_kernel.sh
│   │   ├── wgd.sh
│   │   └── ...
│   ├── adi-linux/               # 32-bit kernel (git submodule)
│   └── adi-linux-64/            # 64-bit kernel (git submodule)
├── openwifi-hw-img/             # Hardware images (separate repo)
│   └── boards/
│       ├── sdrpi/
│       │   └── sdk/
│       │       ├── system_top.xsa
│       │       └── git_info.txt
│       └── ...
└── Xilinx/                      # Xilinx tools installation
    └── Vitis/2022.2/
        └── settings64.sh
```

**Validation checks** in `update_sdcard.sh` ([user_space/update_sdcard.sh:44-82]()):
- `OPENWIFI_DIR/LICENSE` exists
- `XILINX_DIR/Vitis` directory exists
- `OPENWIFI_HW_IMG_DIR/boards/` directory exists
- `SDCARD_DIR/BOOT/` and `SDCARD_DIR/rootfs/` are mounted

**Sources:** [user_space/update_sdcard.sh:39-82](), [user_space/boot_bin_gen.sh:16-50]()

---

## Build Time Optimization

### Skip Flags for Incremental Builds

The `update_sdcard.sh` script supports selective build phase execution via a bitmask parameter:

**Example usage:**
```bash
# Skip kernel build (bit 0 = 1), build everything else
./update_sdcard.sh $HW_IMG $XILINX $SD 1

# Skip BOOT generation (bit 1 = 1), build kernel and rootfs
./update_sdcard.sh $HW_IMG $XILINX $SD 2

# Skip rootfs (bit 2 = 1), only build BOOT components
./update_sdcard.sh $HW_IMG $XILINX $SD 4

# Skip kernel and BOOT (bits 0,1 = 1), only update rootfs
./update_sdcard.sh $HW_IMG $XILINX $SD 3

# Skip all builds (bits 0,1,2 = 1), only copy existing files
./update_sdcard.sh $HW_IMG $XILINX $SD 7
```

**Typical build times** (approximate, depends on host CPU):

| Configuration | Time | Use Case |
|--------------|------|----------|
| Full build (no skip) | 90-120 min | Initial setup |
| Skip kernel (flag=1) | 15-20 min | FPGA/driver changes only |
| Skip BOOT (flag=2) | 60-80 min | Kernel changes only |
| Skip rootfs (flag=4) | 10-15 min | BOOT changes only |
| Skip all (flag=7) | 2-3 min | File reorganization |

**Sources:** [user_space/update_sdcard.sh:16-27](), [user_space/update_sdcard.sh:93-99](), [user_space/update_sdcard.sh:101-130](), [user_space/update_sdcard.sh:132-188]()

### Selective Board Building

To reduce build time, specify only the required boards:

```bash
# Build only for ANTSDR
./update_sdcard.sh $HW_IMG $XILINX $SD 0 "antsdr"

# Build for multiple specific boards
./update_sdcard.sh $HW_IMG $XILINX $SD 0 "sdrpi antsdr zcu102_fmcs2"
```

The default board list includes all 11 platforms ([user_space/update_sdcard.sh:29]()):
```bash
BOARD_NAME_ALL="sdrpi antsdr antsdr_e200 e310v2 zc706_fmcs2 zed_fmcs2 zc702_fmcs2 adrv9361z7035 adrv9364z7020 zcu102_fmcs2 neptunesdr"
```

**Sources:** [user_space/update_sdcard.sh:29-33](), [user_space/update_sdcard.sh:104-124]()

---

## Summary of Build Scripts

| Script | Purpose | Key Outputs | Invoked By |
|--------|---------|-------------|------------|
| `update_sdcard.sh` | Master orchestrator for complete SD card provisioning | Populated BOOT and rootfs partitions | User (manual) |
| `prepare_kernel.sh` | Compile adi-linux kernel with OpenWiFi patches | `uImage` or `Image`, kernel modules | `update_sdcard.sh` |
| `boot_bin_gen.sh` | Generate BOOT.BIN and runtime bitstream for one board | `BOOT.BIN`, `system_top.bit.bin`, `.dtb` | `update_sdcard.sh` |
| `build_boot_bin.sh` | Zynq-7000 specific boot binary creation | `BOOT.BIN` (FSBL+bitstream+U-Boot) | `boot_bin_gen.sh` |
| `build_zynqmp_boot_bin.sh` | ZynqMP specific boot binary with ATF | `BOOT.BIN` (FSBL+PMUFW+bitstream+ATF+U-Boot) | `boot_bin_gen.sh` |
| `make_all.sh` | Compile all OpenWiFi kernel drivers | `sdr.ko`, `xpu.ko`, `tx_intf.ko`, etc. | `update_sdcard.sh`, `drv_and_fpga_package_gen.sh` |
| `drv_and_fpga_package_gen.sh` | Create portable driver/FPGA tarball | `drv_and_fpga.tar.gz` | User (manual, development) |
| `sdcard_boot_update.sh` | On-board boot component update via FTP | Updated BOOT partition, reboot | User (on target board) |

**Sources:** [user_space/update_sdcard.sh:1-199](), [user_space/boot_bin_gen.sh:1-96](), [user_space/drv_and_fpga_package_gen.sh:1-125](), [user_space/sdcard_boot_update.sh:1-93]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo open-sdr/openwifi · page 1 OpenWiFi Overview · fetched 2026-11-19 -->

# OpenWiFi Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/README.md](doc/README.md)
- [doc/known_issue/notter.md](doc/known_issue/notter.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the OpenWiFi project, an open-source IEEE 802.11 Software Defined Radio (SDR) implementation. OpenWiFi is a Linux mac80211 compatible full-stack WiFi design that enables research and development in wireless communications by providing direct access to both hardware (FPGA) and software (Linux driver) layers.

OpenWiFi bridges commercial WiFi functionality with research capabilities, offering standard WiFi operations (AP mode, client mode, ad-hoc, monitor) alongside advanced features for academic research such as Channel State Information (CSI) extraction, raw IQ sample capture, and packet injection/fuzzing.

For detailed information on specific subsystems:
- System architecture details: see [System Architecture](#2)
- Building and deployment procedures: see [Building and Deployment](#3)  
- Runtime configuration and control: see [Configuration and Control](#4)
- Research capabilities and advanced features: see [Research Capabilities](#6)

Sources: [README.md:1-84](), [doc/README.md:1-23]()

---

## System Architecture Overview

OpenWiFi implements a layered architecture spanning from user-space applications down to RF hardware. The system consists of five primary layers:

```mermaid
graph TB
    subgraph "User Space Layer"
        Apps["Applications<br/>hostapd, wpa_supplicant<br/>Network services"]
        Tools["Control Tools<br/>sdrctl utility<br/>Management scripts"]
        Analysis["Analysis Tools<br/>iq_capture.py<br/>side_info_display.py<br/>MATLAB scripts"]
    end
    
    subgraph "Linux Kernel Layer"
        Mac80211["mac80211 Subsystem<br/>WiFi MAC framework"]
        NL80211["nl80211/cfg80211<br/>Netlink interface"]
        
        subgraph "OpenWiFi Drivers"
            SdrKo["sdr.ko<br/>Main WiFi driver<br/>ieee80211_ops implementation"]
            XpuKo["xpu.ko<br/>MAC controller driver"]
            TxIntfKo["tx_intf.ko<br/>TX interface driver"]
            RxIntfKo["rx_intf.ko<br/>RX interface driver"]
            OfdmTxKo["openofdm_tx.ko<br/>TX OFDM driver"]
            OfdmRxKo["openofdm_rx.ko<br/>RX OFDM driver"]
            SideChKo["side_ch.ko<br/>Side channel driver"]
        end
        
        DmaDriver["xilinx_dma.ko"]
        Ad9361Drv["AD9361 Driver"]
    end
    
    subgraph "FPGA Hardware Layer"
        XpuMod["XPU Module<br/>CSMA/CA MAC<br/>Packet filtering<br/>TSF timer"]
        TxIntfMod["TX Interface<br/>PHY header gen<br/>DMA control<br/>IQ FIFO"]
        RxIntfMod["RX Interface<br/>Timestamp capture<br/>RSSI measurement<br/>DMA control"]
        OfdmTxMod["OpenOFDM TX<br/>Modulation<br/>Scrambling<br/>Encoding"]
        OfdmRxMod["OpenOFDM RX<br/>Demodulation<br/>Channel estimation<br/>Viterbi decoding"]
        SideChMod["Side Channel<br/>IQ capture<br/>CSI extraction"]
    end
    
    subgraph "RF Frontend Layer"
        Ad9361["AD9361 Transceiver<br/>70 MHz - 6 GHz<br/>2x2 MIMO capable"]
    end
    
    subgraph "Hardware Platform"
        Soc["Xilinx Zynq/ZynqMP SoC<br/>ARM CPU + FPGA fabric"]
    end
    
    Apps --> Mac80211
    Tools --> NL80211
    Analysis --> SideChKo
    
    NL80211 --> Mac80211
    Mac80211 <--> SdrKo
    
    SdrKo --> XpuKo
    SdrKo --> TxIntfKo
    SdrKo --> RxIntfKo
    SdrKo --> OfdmTxKo
    SdrKo --> OfdmRxKo
    SdrKo --> DmaDriver
    SdrKo --> Ad9361Drv
    
    XpuKo <--> XpuMod
    TxIntfKo <--> TxIntfMod
    RxIntfKo <--> RxIntfMod
    OfdmTxKo <--> OfdmTxMod
    OfdmRxKo <--> OfdmRxMod
    SideChKo <--> SideChMod
    
    DmaDriver <--> TxIntfMod
    DmaDriver <--> RxIntfMod
    Ad9361Drv <--> Ad9361
    
    TxIntfMod --> OfdmTxMod
    RxIntfMod --> OfdmRxMod
    OfdmTxMod --> Ad9361
    Ad9361 --> OfdmRxMod
    
    XpuMod -.part of.-> Soc
    TxIntfMod -.part of.-> Soc
    RxIntfMod -.part of.-> Soc
```

**Figure 1: OpenWiFi System Architecture Layers**

### Layer Descriptions

**User Space Layer**: Standard Linux WiFi applications (`hostapd`, `wpa_supplicant`) operate through the mac80211 framework. OpenWiFi-specific control is provided via the `sdrctl` utility and shell scripts. Research analysis tools capture and process side channel data (IQ samples, CSI).

**Linux Kernel Layer**: The `sdr.ko` driver implements the `ieee80211_ops` API defined by the Linux mac80211 subsystem. It coordinates multiple specialized drivers (`xpu.ko`, `tx_intf.ko`, `rx_intf.ko`, `openofdm_tx.ko`, `openofdm_rx.ko`) that interface with corresponding FPGA modules. The `side_ch.ko` driver provides a parallel monitoring path for research data collection.

**FPGA Hardware Layer**: Time-critical WiFi MAC/PHY functions are implemented in FPGA programmable logic. The XPU module implements CSMA/CA MAC timing (including 10μs SIFS), TX/RX interface modules handle DMA and PHY header generation, and OpenOFDM modules perform OFDM modulation/demodulation with channel estimation and Viterbi decoding.

**RF Frontend Layer**: The AD9361 is a wideband RF transceiver covering 70 MHz to 6 GHz. It operates in FDD mode with real-time Tx lo (local oscillator) control via FPGA SPI interface to achieve self-interference-free operation.

**Hardware Platform**: Xilinx Zynq-7000 (32-bit ARM Cortex-A9) or Zynq UltraScale+ (64-bit ARM Cortex-A53) SoCs provide tight integration between the ARM processor running Linux and FPGA fabric implementing WiFi functions.

Sources: [README.md:8-11](), [doc/README.md:8-11](), [doc/README.md:24-53]()

---

## Supported Hardware Platforms

OpenWiFi supports multiple hardware platforms based on Xilinx Zynq SoCs paired with Analog Devices AD9361 RF transceivers. The platforms are divided into two families based on the processor architecture:

| Board Name | Description | ARM Architecture | Vivado License Required |
|------------|-------------|------------------|------------------------|
| **Zynq-7000 Family (32-bit)** |
| `zc706_fmcs2` | Xilinx ZC706 + FMCOMMS2/3/4 | Cortex-A9 | Yes |
| `zed_fmcs2` | Xilinx ZED + FMCOMMS2/3/4 | Cortex-A9 | No |
| `zc702_fmcs2` | Xilinx ZC702 + FMCOMMS2/3/4 | Cortex-A9 | No |
| `adrv9361z7035` | ADRV9361-Z7035 + ADRV1CRR-BOB/FMC | Cortex-A9 | Yes |
| `adrv9364z7020` | ADRV9364-Z7020 + ADRV1CRR-BOB | Cortex-A9 | No |
| `antsdr` | MicroPhase ANTSDR (enhanced ADALM-PLUTO) | Cortex-A9 | No |
| `antsdr_e200` | MicroPhase ANTSDR E200 (smaller/cheaper) | Cortex-A9 | No |
| `e310v2` | MicroPhase E310v2 | Cortex-A9 | No |
| `sdrpi` | HexSDR SDRPI (Raspberry Pi size) | Cortex-A9 | No |
| `neptunesdr` | Low-cost Zynq 7020 + AD9361 (unofficial) | Cortex-A9 | No |
| **Zynq UltraScale+ Family (64-bit)** |
| `zcu102_fmcs2` | Xilinx ZCU102 + FMCOMMS2/3/4 | Cortex-A53 | Yes |

All platforms share the same FPGA design from the `openwifi-hw` repository and driver source code. Board-specific configurations are handled through the `BOARD_NAME` variable and corresponding files in `kernel_boot/boards/$BOARD_NAME/`.

### Common Platform Architecture

```mermaid
graph TB
    subgraph "Processing System - PS"
        CPU["ARM CPU<br/>Cortex-A9 (Zynq-7000)<br/>Cortex-A53 (ZynqMP)"]
        Memory["DDR Memory<br/>512MB - 2GB"]
        Peripherals["Peripherals<br/>Ethernet, USB, UART<br/>SD card, GPIO"]
    end
    
    subgraph "Programmable Logic - PL"
        FpgaDesign["FPGA Design<br/>openwifi-hw"]
        XpuLogic["XPU Module"]
        TxLogic["TX Interface<br/>+ OpenOFDM TX"]
        RxLogic["RX Interface<br/>+ OpenOFDM RX"]
        DmaLogic["AXI DMA Engine"]
        SpiLogic["SPI Controller"]
        SideChLogic["Side Channel"]
    end
    
    subgraph "RF Frontend"
        Ad9361Chip["AD9361<br/>RF Transceiver<br/>70 MHz - 6 GHz<br/>56 MHz bandwidth"]
        RfFrontend["RF Components<br/>Filters, amplifiers<br/>RF switches"]
        Antennas["Antennas<br/>RX1, RX2<br/>TX1, TX2"]
    end
    
    CPU <--> Memory
    CPU <--> Peripherals
    CPU <--> DmaLogic
    
    FpgaDesign --> XpuLogic
    FpgaDesign --> TxLogic
    FpgaDesign --> RxLogic
    FpgaDesign --> DmaLogic
    FpgaDesign --> SpiLogic
    FpgaDesign --> SideChLogic
    
    DmaLogic <--> TxLogic
    DmaLogic <--> RxLogic
    
    SpiLogic --> Ad9361Chip
    TxLogic --> Ad9361Chip
    Ad9361Chip --> RxLogic
    
    Ad9361Chip <--> RfFrontend
    RfFrontend <--> Antennas
```

**Figure 2: Common Platform Architecture**

The dual-core architecture (PS + PL) enables a clear separation of responsibilities: the ARM CPU handles high-level protocol stack and configuration, while the FPGA implements time-critical operations requiring microsecond-level timing precision (CSMA/CA, SIFS timing, ACK generation).

Sources: [README.md:51-70](), [kernel_boot/boards/]()

---

## Key Features and Capabilities

### IEEE 802.11 Standards Support

OpenWiFi implements IEEE 802.11a/g/n (WiFi 4) standards with the following specifications:

| Feature | Specification |
|---------|--------------|
| Standards | 802.11a/g/n |
| Bandwidth | 20 MHz (configurable: 2 MHz for 802.11ah, 10 MHz for 802.11p) |
| Frequency Range | 70 MHz - 6 GHz |
| Modulation | OFDM only (no 802.11b CCK/DSSS) |
| Data Rates | 6, 9, 12, 18, 24, 36, 48, 54 Mbps (11a/g)<br/>MCS 0-7 with 20MHz bandwidth (11n) |
| MIMO | 2x2 MIMO with CSD, diversity (11n) |
| Aggregation | AMPDU (experimental feature) |

### Operating Modes

- **AP (Access Point)**: Implemented via `hostapd` userspace daemon
- **Client/Station**: Implemented via `wpa_supplicant`
- **Ad-hoc (IBSS)**: Peer-to-peer networking
- **Monitor**: Promiscuous packet capture including frames with invalid FCS

### Low MAC Features

Time-critical MAC layer operations are implemented in FPGA to achieve precise timing:

- **CSMA/CA**: Full collision avoidance with exponential backoff
- **Timing Control**: 10μs SIFS, configurable DIFS/EIFS, slot time, contention window
- **ACK Handling**: Automatic ACK transmission/reception with configurable timeout
- **RTS/CTS**: Optional request-to-send / clear-to-send mechanism
- **CTS-to-Self**: Self-protection mechanism for mixed-mode networks
- **NAV (Network Allocation Vector)**: Virtual carrier sensing

### Configurable Parameters

OpenWiFi allows runtime configuration of parameters typically hidden in commercial WiFi chips:

| Parameter Category | Configurable Settings |
|-------------------|----------------------|
| Channel Access | CCA threshold, DIFS, EIFS, slot time, CW min/max |
| TX Control | Power, gain, antenna selection, rate override, retry limits |
| RX Control | Sensitivity threshold, gain (manual/auto AGC), antenna selection |
| Timing | SIFS/ACK delays for 2.4GHz and 5GHz bands |
| Filtering | Frame type filtering, address matching, FCS requirement |

### Research and Monitoring Capabilities

**CSI (Channel State Information)**: Extraction of 52-subcarrier channel response with frequency offset measurement. See [CSI Extraction and Analysis](#5.2).

**IQ Sample Capture**: Real-time capture of up to 8187 I/Q samples from both TX and RX paths, dual-antenna support, configurable trigger conditions. See [IQ Sample Capture](#5.1).

**Packet Injection and Fuzzing**: Direct 802.11 frame injection, CSI fuzzer for artificial channel response generation.

**Time Slicing**: MAC address-based time gating for scheduled transmission from multiple queues.

**Performance Monitoring**: Real-time statistics via sysfs interface, FPGA watchdog counters, per-packet TX/RX status reporting.

### Performance Metrics

**Best case performance (with AMPDU aggregation enabled)**:
- TCP throughput: 40-50 Mbps
- UDP throughput: 50 Mbps
- EVM: -38 dB
- Sensitivity: MCS0 -92 dBm, MCS7 -73 dBm (FMCOMMS2 at 2.4 GHz)

Sources: [README.md:26-49](), [doc/README.md:28-46](), [doc/app_notes/]()

---

## Software Component Overview

### Driver Architecture

```mermaid
graph LR
    subgraph "mac80211 API"
        Ops["ieee80211_ops<br/>Defined by Linux"]
    end
    
    subgraph "sdr.ko Main Driver"
        TxFunc["openwifi_tx()<br/>Packet transmission"]
        TxIntFunc["openwifi_tx_interrupt()<br/>TX completion"]
        RxIntFunc["openwifi_rx_interrupt()<br/>RX packet processing"]
        ConfigFunc["openwifi_config()<br/>Channel tuning"]
        FilterFunc["openwifi_configure_filter()<br/>Frame filtering"]
        BssFunc["openwifi_bss_info_changed()<br/>BSS parameters"]
        ConfTxFunc["openwifi_conf_tx()<br/>Queue parameters"]
        AmpduFunc["openwifi_ampdu_action()<br/>Aggregation control"]
        TestFunc["openwifi_testmode_cmd()<br/>sdrctl interface"]
    end
    
    subgraph "Component Drivers"
        XpuApi["xpu_api<br/>xpu.c"]
        TxIntfApi["tx_intf_api<br/>tx_intf.c"]
        RxIntfApi["rx_intf_api<br/>rx_intf.c"]
        OfdmTxApi["openofdm_tx_api<br/>openofdm_tx.c"]
        OfdmRxApi["openofdm_rx_api<br/>openofdm_rx.c"]
    end
    
    subgraph "FPGA Modules"
        XpuHw["XPU<br/>xpu.v"]
        TxIntfHw["TX Interface<br/>tx_intf.v"]
        RxIntfHw["RX Interface<br/>rx_intf.v"]
        OfdmTxHw["OpenOFDM TX<br/>openofdm_tx.v"]
        OfdmRxHw["OpenOFDM RX<br/>openofdm_rx.v"]
    end
    
    Ops --> TxFunc
    Ops --> TxIntFunc
    Ops --> RxIntFunc
    Ops --> ConfigFunc
    Ops --> FilterFunc
    Ops --> BssFunc
    Ops --> ConfTxFunc
    Ops --> AmpduFunc
    Ops --> TestFunc
    
    TxFunc --> XpuApi
    TxFunc --> TxIntfApi
    ConfigFunc --> XpuApi
    FilterFunc --> XpuApi
    
    TxIntFunc --> TxIntfApi
    RxIntFunc --> RxIntfApi
    
    XpuApi <--> XpuHw
    TxIntfApi <--> TxIntfHw
    RxIntfApi <--> RxIntfHw
    OfdmTxApi <--> OfdmTxHw
    OfdmRxApi <--> OfdmRxHw
```

**Figure 3: Driver Component Relationships**

The `sdr.ko` driver implements the `ieee80211_ops` interface defined by Linux mac80211. Key operations include:

- **openwifi_tx()**: Called by mac80211 to transmit packets. Configures FPGA registers based on packet requirements and initiates DMA transfer.
- **openwifi_tx_interrupt()**: Handles TX completion interrupts from FPGA, reports transmission status (ACK received, retry count) to mac80211 via `ieee80211_tx_status_irqsafe()`.
- **openwifi_rx_interrupt()**: Processes received packets from DMA buffer, extracts metadata (RSSI, timestamp, MCS), delivers to mac80211 via `ieee80211_rx_irqsafe()`.
- **openwifi_config()**: Handles channel/frequency changes, calls `ad9361_rf_set_channel()` to tune RF frontend and adjust FPGA timing parameters.
- **openwifi_configure_filter()**: Configures FPGA packet filtering rules based on operating mode (monitor, AP, client).
- **openwifi_testmode_cmd()**: Provides nl80211 testmode interface for `sdrctl` utility to access driver and FPGA registers.

Sources: [driver/sdr.c](), [doc/README.md:24-53]()

### User Space Tools

**sdrctl**: Primary control utility for OpenWiFi-specific operations. Communicates with the driver via nl80211 testmode commands.

```mermaid
graph LR
    User["User Command"]
    Sdrctl["sdrctl utility<br/>sdrctl_src/sdrctl.c"]
    NL80211["nl80211<br/>Netlink socket"]
    Cfg80211["cfg80211"]
    Mac80211["mac80211"]
    TestMode["openwifi_testmode_cmd()<br/>sdrctl_intf.c"]
    Registers["FPGA Registers<br/>Driver Variables"]
    
    User --> Sdrctl
    Sdrctl --> NL80211
    NL80211 --> Cfg80211
    Cfg80211 --> Mac80211
    Mac80211 --> TestMode
    TestMode --> Registers
```

**Figure 4: sdrctl Control Flow**

Common `sdrctl` operations:
- Register access: `sdrctl dev sdr0 get/set reg module_name reg_idx [value]`
- Slice configuration: `sdrctl dev sdr0 get/set slice_idx/slice_total/slice_start/slice_end`
- TSF timer control: `sdrctl dev sdr0 get/set tsf`

**Management Scripts**: Shell scripts in `user_space/` directory provide convenient operations:
- `wgd.sh`: Load driver modules and FPGA image
- `fosdem.sh`: Configure AP mode with hostapd
- `monitor_ch.sh`: Set monitor mode
- `set_lbt_th.sh`, `nav_disable.sh`, `cw_max_min_cfg.sh`: MAC parameter configuration
- `tx_stat_show.sh`, `rx_stat_show.sh`: Display statistics from sysfs

Sources: [user_space/sdrctl_src/](), [doc/README.md:55-85](), [user_space/*.sh]()

---

## FPGA Hardware Overview

### Module Organization

OpenWiFi FPGA design (in `openwifi-hw` repository) consists of specialized modules for different WiFi functions:

| Module | Source File | Driver Interface | Primary Functions |
|--------|-------------|------------------|-------------------|
| **XPU** | `xpu.v` | `xpu.c` / `xpu.ko` | CSMA/CA state machine, TSF timer, packet filtering, ACK handling, queue arbitration |
| **TX Interface** | `tx_intf.v` | `tx_intf.c` / `tx_intf.ko` | PHY header generation, DMA from Linux, TX IQ FIFO, CTS-to-self, CSI fuzzer |
| **RX Interface** | `rx_intf.v` | `rx_intf.c` / `rx_intf.ko` | Timestamp capture, RSSI measurement, DMA to Linux, packet length validation |
| **OpenOFDM TX** | `openofdm_tx.v` | `openofdm_tx.c` / `openofdm_tx.ko` | Scrambling, convolutional encoding, interleaving, OFDM modulation |
| **OpenOFDM RX** | `openofdm_rx.v` | `openofdm_rx.c` / `openofdm_rx.ko` | Sync short/long, channel estimation, equalization, Viterbi decoding, demodulation |
| **Side Channel** | `side_ch.v` | `side_ch.c` / `side_ch.ko` | IQ sample capture, CSI extraction, performance counters |

### Data Flow

**TX Path**:
```mermaid
graph LR
    Linux["Linux<br/>mac80211"]
    DmaTx["DMA<br/>xilinx_dma"]
    TxQueue["TX Interface<br/>Packet queues (0-3)<br/>PHY header gen"]
    Xpu["XPU<br/>CSMA/CA<br/>Queue arbiter"]
    OfdmTx["OpenOFDM TX<br/>Encoding<br/>Modulation"]
    Ad9361Tx["AD9361 TX<br/>DAC, upconverter"]
    
    Linux -->|"openwifi_tx()"| DmaTx
    DmaTx --> TxQueue
    TxQueue --> Xpu
    Xpu -->|"Channel idle"| OfdmTx
    OfdmTx -->|"IQ samples"| Ad9361Tx
    Ad9361Tx -->|"RF signal"| Air["Air Interface"]
```

**RX Path**:
```mermaid
graph LR
    Air["Air Interface"]
    Ad9361Rx["AD9361 RX<br/>Downconverter, AGC"]
    OfdmRx["OpenOFDM RX<br/>Demodulation<br/>Viterbi decode"]
    Filter["Packet Filter<br/>FCS check<br/>Address match"]
    RxIntf["RX Interface<br/>Timestamp<br/>RSSI"]
    DmaRx["DMA<br/>xilinx_dma"]
    Linux["Linux<br/>mac80211"]
    
    Air --> Ad9361Rx
    Ad9361Rx -->|"IQ samples"| OfdmRx
    OfdmRx --> Filter
    Filter -->|"Valid packet"| RxIntf
    RxIntf --> DmaRx
    DmaRx -->|"RX interrupt"| Linux
```

### Register Interface

Each FPGA module exposes configuration registers (slv_regX in Verilog) accessible from Linux drivers. Register addresses are defined in `hw_def.h` and mapped to hardware addresses via Xilinx address editor during FPGA build.

Example register categories:
- **XPU registers**: CSMA parameters (CCA threshold, DIFS, slot time, CW), TSF timer, BSSID/MAC address filtering, queue time slicing
- **TX Interface registers**: PHY header config, antenna selection, DMA control, queue status, CTS-to-self timing
- **RX Interface registers**: Gain control, IQ source selection, DMA timeout, antenna selection
- **OpenOFDM RX registers**: Power trigger threshold, FFT window, equalizer monitoring, watchdog control

Sources: [openwifi-hw/ip/](), [doc/README.md:80-235]()

---

## Development and Deployment Workflow

### Build Process Overview

```mermaid
graph TB
    subgraph "FPGA Build"
        Vivado["Vivado Design<br/>openwifi-hw"]
        XSA["system_top.xsa<br/>Hardware definition"]
    end
    
    subgraph "Kernel Build"
        AdiLinux["adi-linux kernel<br/>Git submodule"]
        Patches["Kernel patches<br/>AD9361, HDMI, AGC"]
        PrepKernel["prepare_kernel.sh"]
        KernelImg["Kernel image<br/>uImage (32-bit)<br/>Image (64-bit)"]
    end
    
    subgraph "Driver Build"
        DriverSrc["Driver source<br/>driver/*.c"]
        MakeAll["make_all.sh"]
        DriverKo["Driver modules<br/>sdr.ko, xpu.ko, etc."]
    end
    
    subgraph "Boot Binary"
        BootGen["boot_bin_gen.sh"]
        FSBL["FSBL"]
        Bitstream["FPGA bitstream"]
        UBoot["U-Boot"]
        ATF["ARM Trusted Firmware<br/>(ZynqMP only)"]
        BootBin["BOOT.BIN"]
        BitBin["system_top.bit.bin<br/>Runtime reload"]
    end
    
    subgraph "SD Card"
        UpdateSD["update_sdcard.sh"]
        SDCard["SD Card<br/>BOOT partition<br/>rootfs partition"]
    end
    
    Vivado --> XSA
    
    AdiLinux --> PrepKernel
    Patches --> PrepKernel
    PrepKernel --> KernelImg
    
    DriverSrc --> MakeAll
    MakeAll --> DriverKo
    
    XSA --> BootGen
    FSBL --> BootGen
    Bitstream --> BootGen
    UBoot --> BootGen
    ATF --> BootGen
    BootGen --> BootBin
    BootGen --> BitBin
    
    BootBin --> UpdateSD
    BitBin --> UpdateSD
    KernelImg --> UpdateSD
    DriverKo --> UpdateSD
    UpdateSD --> SDCard
```

**Figure 5: Build and Deployment Workflow**

### Key Build Scripts

**prepare_kernel.sh**: Prepares Analog Devices Linux kernel
- Clones `adi-linux` repository as git submodule
- Applies patches for AD9361 API export, AXI HDMI fix, AGC tuning
- Configures kernel with `arch/arm/configs/zynq_xcomm_adv7511_defconfig` (32-bit) or equivalent for 64-bit
- Builds kernel image and modules
- Usage: `./prepare_kernel.sh $XILINX_DIR ARCH_BIT` (ARCH_BIT: 32 or 64)

**make_all.sh**: Builds OpenWiFi driver modules
- Compiles all driver modules against prepared kernel source
- Supports conditional compilation via additional arguments (converted to `#define` in `pre_def.h`)
- Usage: `./make_all.sh $XILINX_DIR ARCH_BIT [EXTRA_FLAGS...]`

**boot_bin_gen.sh**: Generates boot binary
- Extracts FSBL, bitstream from XSA file using Xilinx `xsct` tool
- Combines FSBL, bitstream, ARM Trusted Firmware (ZynqMP), U-Boot into `BOOT.BIN`
- Generates `system_top.bit.bin` for runtime FPGA reload
- Usage: `./boot_bin_gen.sh $XILINX_DIR $BOARD_NAME $XSA_FILE`

**update_sdcard.sh**: Provisions SD card
- Copies board-specific files to BOOT and rootfs partitions
- Supports multi-board configurations (files organized by `$BOARD_NAME`)
- Sets up network configuration, kernel modules, user space tools
- Usage: `./update_sdcard.sh`

### Runtime Updates

**wgd.sh**: Load/reload driver and FPGA
- Unloads existing driver modules
- Loads FPGA image if `system_top.bit.bin` present in current directory
- Loads driver modules in correct order: `side_ch.ko`, `tx_intf.ko`, `rx_intf.ko`, `openofdm_tx.ko`, `openofdm_rx.ko`, `xpu.ko`, `sdr.ko`
- Supports remote update via FTP: `./wgd.sh remote` downloads files from 192.168.10.1
- Supports AMPDU aggregation: `./wgd.sh 1` enables experimental aggregation

For detailed information, see [Build and Deployment](#3) and [Runtime Driver Loading](#3.4).

Sources: [user_space/prepare_kernel.sh](), [user_space/boot_bin_gen.sh](), [user_space/update_sdcard.sh](), [user_space/wgd.sh](), [driver/make_all.sh]()

---

## Quick Start Summary

1. **Download pre-built SD card image**: `openwifi-1.5.0-shahecheng.img.xz` (≥16GB SD card)
2. **Flash SD card**: Use `dd` command or disk imaging tool
3. **Configure BOOT partition**: Copy files from `BOOT/openwifi/$BOARD_NAME` to BOOT partition root
4. **Boot the board**: Insert SD card, configure for SD boot mode, connect Ethernet (board IP: 192.168.10.122, PC: 192.168.10.1)
5. **SSH login**: `ssh root@192.168.10.122` (password: `openwifi`)
6. **First-time setup**: `./openwifi/setup_once.sh` (reboot after)
7. **Load driver and start AP**: 
   ```bash
   cd openwifi
   ./wgd.sh
   ./fosdem.sh
   ```
8. **Connect client**: Look for "openwifi" SSID, connect (auto-assigned 192.168.13.x IP)
9. **Access web interface**: Browse to 192.168.13.1 from connected client

**Important Notes**:
- Xilinx Evaluation License: Viterbi decoder halts after ~2 hours. Reload FPGA or power cycle to recover.
- Check `./sdrctl dev sdr0 get reg rx 20` - if value doesn't change, decoder has halted
- For internet access from WiFi clients, configure routing/NAT on PC
- Default channel: 44 (5.22 GHz). If client doesn't support 5GHz, modify `hostapd-openwifi.conf` and restart

For troubleshooting, see [Known Issues](doc/known_issue/notter.md).

Sources: [README.md:85-125]()

---

## Licensing and Contributions

OpenWiFi has dual licensing:
- **AGPL v3.0**: Open source license for academic and research use
- **Commercial/Non-opensource license**: Available via https://openwifi.tech for commercial applications and advanced features (WiFi 6 OFDMA, TSN/RT-WiFi, etc.)

The project leverages third-party modules (Linux kernel, Analog Devices HDL, Xilinx tools) - users must check and comply with those licenses according to their usage.

**Contributing**: See [CONTRIBUTING.md](https://github.com/open-sdr/openwifi/blob/master/CONTRIBUTING.md) for contribution guidelines.

**Spectrum Regulation**: Users are responsible for complying with local spectrum regulations. Use cable connections, attenuators, or shielded chambers for testing to avoid over-the-air interference.

Sources: [README.md:24-25](), [README.md:264-267](), [LICENSE]()

---

## Further Resources

- **Project Documentation**: [doc/README.md](doc/README.md) - Detailed technical documentation
- **Application Notes**: [doc/app_notes/README.md](doc/app_notes/README.md) - Guides for specific features
- **Publications**: See [Publications and Research](#1.1) for academic papers and how to cite OpenWiFi
- **Videos**: [doc/videos.md](doc/videos.md) - Tutorial and demonstration videos
- **Mailing List**: https://lists.ugent.be/wws/subscribe/openwifi
- **GitHub Repository**: https://github.com/open-sdr/openwifi
- **Hardware Repository**: https://github.com/open-sdr/openwifi-hw
- **Pre-built Images**: https://github.com/open-sdr/openwifi-hw-img

**Funding**: This project received funding through the ORCA project (EU Horizon2020, grant 732174) and NGI Zero Core (NLnet with European Commission Next Generation Internet support).

Sources: [README.md:18-23](), [README.md:268-273]()

---

